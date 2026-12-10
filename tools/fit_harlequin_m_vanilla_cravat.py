"""Harlequin Outfit, Body Type 2 (HUM_M): the cravat cut from two of Larian's garments and fitted into the workbench
(2026-12-09; route agreed with the user the same day, after the Marvelous Designer knot failed seven drapes).

- The band: the stand band of Lady Whitburn's outfit (HUM_M_CLT_MiddleClass_Body_A_2, object ..._Collar_Mesh, the four
  40-triangle islands round the neck: a folded strip, two layers meeting at its lower edge, in two halves whose ends
  meet at the front and the back). Its 21 columns a half keep their azimuths; each column is re-seated on the
  Harlequin shirt's standing collar (HQM_Collar): its lower edge tucked under the waistcoat's neck edge (or just under
  the collar's base where nothing covers it), a row at the collar's top, and its upper edge closing on the neck above
  the collar. Welded at the back and at the front (the two ends butt there, behind the jabot). Given real thickness
  with closed rolled edges (meshlib.thick_sheet). Weights: the collar's under each column, the top row half the
  neck's.
- The jabot: Magpie Davys's (HUM_M_CLT_MiddleClass_Body_A_1, the loose island 0 of ..._Mesh: 563 vertices, 1,024
  triangles, a single sheet). Left where Larian put it on the same HUM_M body and rig (the bind poses agree: Neck_M's
  head at (0, -21.2, 1658.1) mm in both), then: pushed out, as smooth whole-frill moves, wherever it lies closer than
  1 mm to the band, the shirt, the collar or the neck; its lower part, where the waistcoat's fronts lie over it, laid
  between the shirt and the fronts' inner face (a depth squeeze, faded in over the last centimetre of the V); given
  real thickness with a closed rolled edge. Weights: Larian's, handed to the band's near the band (it hangs from the
  band) and to the waistcoat's under the fronts (it moves with them).
- Left out (the route): Whitburn's scalloped tiered frill and her other collar islands; Magpie's collar points and
  coat.

The old, code-made cravat is kept hidden as v1_HQM_Cravat_code (collection of the same name); the new one is
HQM_Cravat in HQM_Neck, so tools/export_harlequin_m.py and tools/texture_harlequin_m.py (Cloth_Tertiary, the black
silk) need no change. UVs: tools/uv_harlequin_m.py afterwards.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\harlequin-m.blend --python-exit-code 1
      --python tools\\fit_harlequin_m_vanilla_cravat.py -- build [--save]
  ... -- measure [tag=<name>]    read only: cover, stand-off, jaw, jabot centring and cover, hull depth, the hidden
                                 part's clearances, crossings at rest as the exporter joins them, triangle counts
Evidence: reference/game/harlequin-bt2/vanilla-cravat/ (git-ignored). Numbers marked [mine] are my choices,
[measured] off the meshes, [brief] from the task.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
MODE = next((a for a in ARGS if "=" not in a and not a.startswith("--")), "measure")
SAVE = "--save" in ARGS
EVID = ROOT / "reference/game/harlequin-bt2/vanilla-cravat"
SRC = ROOT / "reference/game/vanilla/ftcc-cravat"
NECK = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
MM = 0.001
CY = -0.006                 # the neck's centre (y, m) at the collar [measured: md-cravat/body.json, neck_centre_y]
NAME, OLD, OLD_COLL = "HQM_Cravat", "v1_HQM_Cravat_code", "v1_HQM_Cravat_code"
COLLAR, COLLAR_SRC = "HQM_Collar", "v2_HQM_Collar_whole"   # r2 (the user, 2026-12-09): the band is the collar; the
                            # shirt's collar under it is cut to the faces still seen. The whole collar, with its original
                            # weights, is kept hidden (unparented, no modifier) as the band's form and weight source
BAND = OPT.get("band", "0") == "1"     # r2 (the user, 2026-12-09, "Yes go ahead"): the collar is the band; Whitburn's
                            # band is dropped, HQM_Collar stays as in 1.0.0.25 and takes the cravat's black satin
COLLAR_MODE = OPT.get("collar", "remove" if BAND else "keep")
SEEN_AZ = range(0, 360, 15)                 # the views a collar face must be hidden from to be removed: every 15 degrees
SEEN_EL = tuple(int(x) for x in OPT.get("seen_el", "-15,0,15,30,45,60").split(","))   # round, from 15 below (a
                            # dialogue camera at chest height) to 60 above, and straight down: the views the game has [mine]
BODY_MASK = (50, 30, 65, 80, 110, 130)      # the body regions the top masks in game (tools/check_harlequin_m_poses.py)
REGION_BAND, REGION_JABOT = 40, 41

# ---- the band [mine unless marked]
BAND_GAP = float(OPT.get("gap", 0.6)) * MM         # the band's inner face off the collar's outer face, along the section's normal
GAP_FACE = float(OPT.get("gap_face", 1.0)) * MM         # r2: the rows on the collar's face and over its top this far out (radially; the face leans
                            # in 35 degrees and a 10-degree chord sags 0.27 mm into it: 0.6 crossed it) [mine]
BASE_ROW = OPT.get("base_row", "0") == "1"   # r2 trial t37: a row on the collar's base corner; it pushed the
                            # hem into the waistcoat at rest (2 columns unfixed), so off [mine]
HEM_MIN_GAP = 0.4 * MM      # r2: the hem never closer than this to the collar [mine]
TOP_WIN = 5                 # degrees each side for the top's highest point [mine]
GAP_IN = float(OPT.get("gap_in", 1.0)) * MM   # r2: the turned-in edge this far in from the collar's inner face (0.6
                            # radially left 0.25 mm along the face's normal, and it crossed in every idle frame) [mine]
BAND_THICK = 1.0 * MM       # folded silk: within the 1-4 mm of well-made dresses (handbook 2026-12-04); Larian's 0.5
BAND_LIP = 3                # steps round each rolled edge
TUCK = 3.0 * MM             # the lower edge this far under the waistcoat's neck edge, where it lies over the collar,
WC_ROOM = 0.6 * MM          # ... if its outer face stays this far off the waistcoat's inner face (else less far)
HEM_ABOVE = float(OPT.get("hem_above", 0.3)) * MM  # a tucked lower edge at least this far above the collar's base
TUCK_MIN = float(OPT.get("tuck_min", 0.7)) * MM    # ... and this far under the waistcoat's edge, else it goes below the
                            # base. The defaults are r1's rule. Tried for the posed crossings (2026-12-09), not enough:
                            # hem_above=2.5 tuck_min=1.5 (the collar's weights change from the chest's to the neck's in its
                            # lowest 0.2 mm, and a hem on that hinge is swept by it; lifted, the rest crossings came back)
BELOW = 3.0 * MM            # ... else this far below the collar's base (1 mm let the base show from below, r1)
H_UP = 8.0 * MM             # the upper edge this far above the collar's top: the wrap closes on the neck ...
H_UP_FRONT = 1.5 * MM       # ... but only this far at the front (|azimuth| <= 25), rising to H_UP by 60 degrees: the
                            # jabot's top (162.0-162.3 cm at the centre, measured) has to cover the band's front join
NECK_GAP = 2.0 * MM         # ... standing this far off the largest of the 32 male necks
SMOOTH_DEG = 4.0            # Gaussian along the band (degrees)
BAND_MID = int(OPT.get("mid", 3))   # rows between the hem and the collar's top, on the collar's face, each with the
                            # collar's weights there, so the band bends as the collar does (r2) [mine]
IN_MID = int(OPT.get("in_mid", 2)) if COLLAR_MODE == "remove" else 0   # r2: rows down the inner layer, on the collar's
                            # inner face (the band's inner layer now goes down to the collar's base: it is the collar) [mine]
NR = BAND_MID + 5 + IN_MID  # rows per column: the hem A, the middle ones, B near the collar's top, T over it, Ti at its
                            # inner corner, the inner middle ones and C down the inner face
RB, RT, RTI = BAND_MID + 1, BAND_MID + 2, BAND_MID + 3   # the row numbers of B, T and Ti
TOP_DOWN = 1.0 * MM         # r2: B this far under the collar's top, on its outer face; T over the top; C turned in
FOLD_IN = 3.0 * MM          # ... this far down the collar's inner face, so its inner lip is covered from every view [mine]
HEM_BASE = COLLAR_MODE == "remove" and OPT.get("hem", "r1") == "base"   # r2 (trial t43-44, off): the hem over the collar's base; the waistcoat left no room at az 89-126
HEM_BASE_BELOW = float(OPT.get("hem_below", 1.0)) * MM    # ... this far below it, where the waistcoat leaves room [mine]
FOLD_BASE = 1.5 * MM        # r2, collar removed: C instead this far over the collar's base on its inner face [mine]
C_THICK = 0.6 * MM          # ... the turned-in edge thinner, between the collar and the neck [mine]
C_NECK_MIN = 0.8 * MM       # ... and its neck side at least this far off the largest of the 32 necks [mine]
COLLAR_THROUGH = OPT.get("through", "1") == "1"   # r2: the collar's two faces take one set of weights per height
SUBCOL = int(OPT.get("subcol", 2))   # r2: band columns per Larian column [mine]
COLLAR_RAMP = 5.0 * MM      # r2: the collar's weights ramp from its base's over this height (they changed from the
                            # chest's to the neck's within 0.2 mm of its base; the coordinator's "about 5 mm", 2026-12-09)
WC_SHARE = (3.0 * MM, 8.0 * MM)   # under the waistcoat the band takes its share of the waistcoat's weights by where it
                            # lies between the collar and the waistcoat, fading out from the first distance to the second [mine]

# ---- the jabot [mine unless marked]
JAB_THICK = 0.8 * MM
JAB_LIP = 1                 # a flat bound edge: a half round (3 steps) at the frills' wavy, folded edges crossed
                            # itself and its neighbours (129 crossings against 44 on Larian's sheet, measured)
CREASE = 0.3                # where a vertex's normal is within this cosine of edge-on to a face round it (a frill
                            # folded flat), the thickness tapers to 0: an offset there passes through the fold
                            # whatever the thickness (330 crossings at 0.3 mm and 315 at 0.8 on Larian's sheet)
CLEAR_UNDER = 1.0 * MM      # the jabot's inner face off the band, shirt, collar and neck
CLEAR_WC = 1.3 * MM         # the hidden part's outer face off the waistcoat's inner face [brief: at least 1 mm; 1.0 measured 0.75]
TRIM = 6.0 * MM             # the jabot is cut off where it lies further than this under the fronts: never seen,
PRESSED = 0.15              # ... and where, under them, its frills are pressed to less than this of their depth
EDGE_MARGIN = 3.0 * MM      # the narrowed jabot's widest frill this far inside the V's edge, seen from the front
WIDTH_BAND = 4.0 * MM       # the jabot's width read over this height either side
WIDTH_MIN = 0.6             # narrowed by no more than this factor; the rest goes under the fronts
EDGE_IN = 0.0 * MM          # laid between shirt and fronts from this far outside the fronts' edge in ...
RAMP = 3.0 * MM             # ... rising to Larian's own depth over this, outside it
V_SHUT = (10.0 * MM, 18.0 * MM)   # where the V is narrower than the first (half-width), the fronts all but meet:
                            # the jabot's end is laid under them whole, fading out by the second
PUSH_REACH = 6.0 * MM       # a push spreads as a running max over this, then a Gaussian of PUSH_SIGMA
PUSH_SIGMA = 4.0 * MM
DEPTH_REACH = 5.0 * MM      # the frill's local depth (front to back) read over this, across the surface
JAB_LIFT = float(OPT.get("lift", 4.0)) * MM   # r2: the jabot raised this far (front opening from 30 degrees above) [mine]
SOFTEN = int(OPT.get("soften", 20))             # r2: Taubin rounds on the squeezed tip and pressed frills [mine]
WING_X, WING_Z = float(OPT.get("wing_x", 999)) * MM, 1.60   # r2 trial: the top's side wings cut off past this
                                               # half-width above this height; it left more ragged ends, so off
WING_SOFT = (float(OPT.get("wing_soft", 35)) * MM, 1.60)   # r2: the top's side wings (past this half-width, above this
                                               # height) softened as the tip is: flat slivers there (reviewer) [mine]
TIP_CUT = float(OPT.get("tip_cut", 1.432))      # r2: the tucked tip cut off below this height (m): its narrowed last
                                               # frills drew to a needle under the fronts; about 1 cm stays tucked [mine]
SOFT_Z = (1.51, 1.46)                          # ... weight 0 above the first height, 1 below the second, and (1 - the
                                               # squeeze's depth factor) anywhere it is pressed [mine]
BAND_HOLD = (3.0 * MM, 12.0 * MM)   # the jabot takes the band's weights within the first distance, its own past the second
NECK_FROM = 1.60            # the largest neck counts as an under-layer from this height up (m)
DILATE = [(dz * MM, da * MM) for dz in (-4, -2, 0, 2, 4) for da in (-4, 0, 4)]   # (height, arc) offsets of the rays

PIECES = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons"]
STAGES = {}                 # the jabot's sheet after each step, for stages=1


def hem_sheet(part, thick, width, lip=2, normals=None):
    """A single sheet with a turned hem on its open edges: at every edge vertex the cloth rolls round (a half round of
    `thick`, `lip` steps) to the back face and runs `width` back in under itself. The sheet's own faces are kept as
    they are (one layer, drawn from both sides by the two-sided shader); the hem is what gives the edge its thickness.
    Returns (part, side): side 0 sheet, 2 roll, 3 the hem's back strip; part.src as thick_sheet's."""
    V, F, T = part.verts, part.faces, part.tags
    N = normals or ml.sheet_normals(V, F)
    tk = [float(thick)] * len(V) if np.ndim(thick) == 0 else [float(t) for t in thick]
    out = ml.Part()
    out.verts = [Vector(v) for v in V]
    out.faces = [tuple(f) for f in F]
    out.tags = list(T)
    side, src = [0] * len(F), list(range(len(F)))
    count, owner = {}, {}
    for fi, f in enumerate(F):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            key = (min(a, b), max(a, b))
            count[key] = count.get(key, 0) + 1
            owner[key] = (a, b, fi)
    edges = [owner[k] for k, c in count.items() if c == 1]
    E = {}
    for a, b, fi in edges:
        t = V[b] - V[a]
        for i in (a, b):
            E[i] = E.get(i, Vector()) + t.cross(N[i])
    ring = {}
    for i, e in E.items():
        e = (e - N[i] * e.dot(N[i])).normalized()
        r = tk[i] / 2
        ids = [i]
        for k in range(1, lip + 1):                     # from the front face round the edge to the back face
            th = math.pi * k / lip
            out.verts.append(V[i] - N[i] * (r - r * math.cos(th)) + e * (r * math.sin(th)))
            ids.append(len(out.verts) - 1)
        out.verts.append(V[i] - N[i] * tk[i] - e * width)   # the hem's turned-in edge, behind the sheet
        ids.append(len(out.verts) - 1)
        ring[i] = ids
    for a, b, fi in edges:
        ra, rb = ring[a], ring[b]
        for k in range(len(ra) - 1):
            out.faces.append((rb[k], ra[k], ra[k + 1], rb[k + 1]))   # wound against the sheet face at the edge
            out.tags.append(T[fi])
            side.append(2 if k < lip else 3)
            src.append(fi)
    out.src = src
    return out, side


def tris_of(faces):
    return [(f[0], f[k], f[k + 1]) for f in faces for k in range(1, len(f) - 1)]


def part_self_crossings(part):
    V = [Vector(v) for v in part.verts]
    T3 = [(f[0], f[k], f[k + 1]) for f in part.faces for k in range(1, len(f) - 1)]
    return ml.crossings({"x": (V, T3)})[0]["x"]
EXPORT_BODY = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]


def say(*a):
    print("OUT", *a, flush=True)


# ============================================================================================ geometry helpers
def wtris(o):
    me = o.data
    me.calc_loop_triangles()
    V = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    F = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=int)
    return V, F


def tree(V, F):
    return BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in f) for f in F], all_triangles=True)


def az_of(P, cy=CY):
    return np.degrees(np.arctan2(P[..., 0], P[..., 1] - cy))


def islands(bm):
    seen, isl = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        st, comp = [f], []
        seen.add(f.index)
        while st:
            x = st.pop()
            comp.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen:
                        seen.add(y.index)
                        st.append(y)
        isl.append(comp)
    return sorted(isl, key=lambda c: -len(c))


def import_larian(stem, obj_suffix, keep):
    """Larian's mesh from the glTF extract: for each kept island (by size order), its vertices (world, m), faces
    (local indices) and per-vertex weights {bone: w}. The imported objects are removed again."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC / stem / f"{stem}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    o = bpy.data.objects[stem + obj_suffix]
    arm = next(x for x in new if x.type == "ARMATURE")
    bones = {b.name: (tuple(b.head_local)) for b in arm.data.bones if b.name in ("Neck_M", "Chest_M")}
    vg = {g.index: g.name for g in o.vertex_groups}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    isl = islands(bm)
    out = []
    for k in keep:
        vs = sorted({v.index for f in isl[k] for v in f.verts})
        idx = {v: i for i, v in enumerate(vs)}
        P = np.array([tuple(o.matrix_world @ bm.verts[v].co) for v in vs])
        F = [tuple(idx[v.index] for v in f.verts) for f in isl[k]]
        W = [{vg[g.group]: g.weight for g in o.data.vertices[v].groups if g.weight > 0} for v in vs]
        out.append(dict(P=P, F=F, W=W))
    bm.free()
    for x in new:
        data = x.data
        bpy.data.objects.remove(x, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Armature):
                bpy.data.armatures.remove(data)
    return out, bones


def neck_mesh(NF, z0=NECK_FROM):
    """The largest of the 32 male heads' necks as a tube (tools/harlequin_m_md_cravat.py's avatar), for rays: from z0
    up, where the body's own neck has stopped (lower, the heads' rims flare past the body: 92.5 mm against the body's
    85 at azimuth 25, z 1.585 [measured])."""
    zs = [float(z) for z in NF.Z if z0 <= z <= 1.72]
    nn = 72
    V = [tuple(NF.point(z, 360 * k / nn, NF.rad_at(z, 360 * k / nn))) for z in zs for k in range(nn)]
    F = []
    for i in range(len(zs) - 1):
        for k in range(nn):
            a, b = i * nn + k, i * nn + (k + 1) % nn
            F += [(a, b, b + nn), (a, b + nn, a + nn)]
    return np.array(V), np.array(F)


# ============================================================================================ the band
def collar_sections(cV, cF):
    """Per whole degree: the collar's radial section about (0, CY): its base and top heights, the straight line its
    outer face lies on (r = r0 + s (z - zm), raised to touch the face from outside), or None in the front opening."""
    out = {}
    for a in range(360):
        d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])
        nrm = np.array([d[1], -d[0]])
        s = (cV[:, :2] - [0, CY]) @ nrm
        pts = []
        for f in cF:
            sf = s[f]
            if sf.min() > 0 or sf.max() < 0:
                continue
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if sf[i] * sf[j] < 0:
                    q = cV[f[i]] + (cV[f[j]] - cV[f[i]]) * (sf[i] / (sf[i] - sf[j]))
                    r = (q[:2] - [0, CY]) @ d
                    if r > 0:
                        pts.append((r, q[2]))
        if len(pts) < 6:
            out[a] = None
            continue
        S = np.array(pts)
        zb, zt = float(S[:, 1].min()), float(S[:, 1].max())
        bins = np.round(S[:, 1] / (0.5 * MM))
        outer = np.array([(S[bins == k][:, 0].max(), S[bins == k][:, 1].mean()) for k in np.unique(bins)])
        m = (outer[:, 1] > zb + 1.5 * MM) & (outer[:, 1] < zt - 1.5 * MM)
        zm = float(outer[m, 1].mean())
        sl_, r0 = np.polyfit(outer[m, 1] - zm, outer[m, 0], 1)
        r0 += max(0.0, float((outer[:, 0] - (r0 + sl_ * (outer[:, 1] - zm))).max()))   # touches the face from outside
        o_ = outer[np.argsort(outer[:, 1])]
        inner = np.array([(S[bins == k][:, 0].min(), S[bins == k][:, 1].mean()) for k in np.unique(bins)])
        i_ = inner[np.argsort(inner[:, 1])]
        top = S[np.argmax(S[:, 1])]
        out[a] = dict(zb=zb, zt=zt, zm=zm, r0=float(r0), s=float(sl_), r_in_top=float(S[S[:, 1] > zt - 2 * MM][:, 0].min()),
                      prof_z=o_[:, 1].tolist(), prof_r=o_[:, 0].tolist(), in_z=i_[:, 1].tolist(), in_r=i_[:, 0].tolist(),
                      r_top=float(top[0]))
    return out


def waistcoat_over(sec, wV, wF):
    """Per degree: the waistcoat's neck edge where it lies over the collar's base (its highest face within 12 mm of
    the collar's outer line, below the collar's top), or None."""
    C = wV[wF].mean(1)
    aw = az_of(C) % 360
    rw = np.hypot(C[:, 0], C[:, 1] - CY)
    out = {}
    for a, c in sec.items():
        if c is None:
            out[a] = None
            continue
        m = (np.abs((aw - a + 180) % 360 - 180) < 1.5) & (C[:, 2] < c["zt"]) & (C[:, 2] > c["zb"] - 15 * MM)
        line = c["r0"] + c["s"] * (C[:, 2] - c["zm"])
        m &= rw < line + 12 * MM
        out[a] = float(C[m, 2].max()) if m.any() else None
    return out


def gsmooth_ring(y, sigma_deg):
    n = len(y)
    a = np.arange(n)
    out = np.empty_like(y)
    for i in range(n):
        d = (a - i + n / 2) % n - n / 2
        w = np.exp(-0.5 * (d / sigma_deg) ** 2)
        out[i] = (w[:, None] * y).sum(0) / w.sum() if y.ndim > 1 else (w * y).sum() / w.sum()
    return out


def radius_hit(tree_, a, z, inward=True, r_from=0.35):
    """The radius (about (0, CY)) where a horizontal ray at azimuth a, height z first meets the surface: cast inward
    from r_from, or outward from r_from."""
    u = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0))
    o = Vector((0.0, CY, z)) + u * r_from
    h = tree_.ray_cast(o, -u if inward else u, 0.4)
    return None if h[0] is None else math.hypot(h[0].x, h[0].y - CY)


def band_targets(sec, wc_edge, NF, Tsh, Twc, Tco):
    """Per whole degree, the band's four rows (its sheet, the face toward the collar) as (r about CY, z): A its lower
    edge, B on the collar's outer face just under its top, T over the top, C turned in down the collar's inner face
    (r2: the collar's inner lip showed inside the band). Returns arrays (360, 4, 2) and notes."""
    T = np.full((360, 5, 2), np.nan)
    how = {}
    for a, c in sec.items():
        if c is None:
            continue
        pz, pr = np.array(c["prof_z"]), np.array(c["prof_r"])

        def line(z, pz=pz, pr=pr, c=c, a=a):          # the collar's own outer face at z, by a ray from outside (r2: the
            r_ = collar_r(Tco, a, z)                  # binned section's max mixed in the inner face where a bin had
            if r_ is not None:                        # no outer point, and B went 1 mm into the collar); below its
                return r_                             # base, its slope on
            if z < pz[0]:
                return float(pr[0] + c["s"] * (z - pz[0]))
            return float(np.interp(z, pz, pr))
        n = np.array([1.0, -c["s"]]) / math.hypot(1.0, c["s"])          # (r, z): out of the cone and up
        e = wc_edge[a]
        if e is not None and e - TUCK_MIN > c["zb"] + HEM_ABOVE:
            zA = max(c["zb"] + HEM_ABOVE, e - TUCK)    # on the collar: below its base the shirt fills the room
            if HEM_BASE:                               # r2, the collar removed: down over its base, so none of it shows
                zA = c["zb"] - HEM_BASE_BELOW
            while zA < e:                                # room under the waistcoat for the band's thickness?
                A = np.array([line(zA), zA]) + n * BAND_GAP
                rw = radius_hit(Twc, a, float(A[1]), inward=False, r_from=float(A[0]))
                if rw is None or rw - A[0] >= BAND_THICK + WC_ROOM:
                    break
                zA += 0.25 * MM
            how[a] = f"tucked {round((e - zA) / MM, 1)} mm"
        else:
            zA = c["zb"] - BELOW
            how[a] = "below base"
        # the hem off the collar's face round it too (its rolled edge reaches 0.5 mm under it; the collar's base flares)
        A = np.array([max(line(z) for z in np.linspace(zA - 1.5 * MM, zA + 2.0 * MM, 15)) + BAND_GAP, zA])
        rs = radius_hit(Tsh, a, float(A[1]))              # never inside the shirt below the collar
        if rs is not None and A[0] < rs + BAND_GAP and zA < c["zb"]:
            A[0] = rs + BAND_GAP
        # B on the outer face under the top (the middle rows, in build_band, follow the face from A to B); T over the
        # top; C down the inner face, never nearer the largest neck than C_NECK_MIN plus its thickness
        zB = c["zt"] - TOP_DOWN
        B = np.array([line(zB) + GAP_FACE, zB])
        def rin_(z, a=a, c=c):                        # the inner face at z, by a ray from the axis outward
            r_ = radius_hit(Tco, a, z, inward=False, r_from=0.025)
            return r_ if r_ is not None else float(np.interp(z, c["in_z"], c["in_r"]))
        ztop = max(sec[(a + k) % 360]["zt"] for k in range(-TOP_WIN, TOP_WIN + 1) if sec[(a + k) % 360] is not None)
        Tt = np.array([(line(zB) + rin_(zB)) / 2, ztop + GAP_FACE])   # over the top's highest point nearby (r2: the
        # top rises 0.8 mm a degree at the front sides, and T at its own section's top lay 0.1 mm off it between columns)
        neck = lambda z: math.hypot(*(lambda q: (q.x, q.y - CY))(NF.point(z, a, NF.rad_at(z, a) + C_NECK_MIN + C_THICK)))  # noqa: E731
        Ti = np.array([max(rin_(zB) - GAP_IN, neck(zB)), zB])
        zC = c["zt"] - FOLD_IN if COLLAR_MODE != "remove" else min(c["zb"] + FOLD_BASE, c["zt"] - FOLD_IN)
        T[a] = [A, B, Tt, Ti, (max(rin_(zC) - GAP_IN, neck(zC)), zC)]
    have = ~np.isnan(T[:, 0, 0])
    idx = np.flatnonzero(have)
    for a in np.flatnonzero(~have):                     # the front opening: straight across from the collar's two ends
        lo = idx[idx < a].max() if (idx < a).any() else idx.max() - 360
        hi = idx[idx > a].min() if (idx > a).any() else idx.min() + 360
        t = (a - lo) / (hi - lo)
        T[a] = T[lo % 360] * (1 - t) + T[hi % 360] * t
        how[int(a)] = "across the opening"
    raw = T.copy()
    S = gsmooth_ring(T.reshape(360, 10), SMOOTH_DEG).reshape(360, 5, 2)
    S[:, :2, 0] = np.maximum(S[:, :2, 0], raw[:, :2, 0])  # A and B never inside the collar's line
    S[:, 2, 1] = np.maximum(S[:, 2, 1], raw[:, 2, 1])     # T never under the collar's top
    S[:, 3:, 0] = np.minimum(S[:, 3:, 0], raw[:, 3:, 0])  # Ti and C never out in the collar
    for a in range(360):                                # never inside the largest neck
        for k in range(5):
            gap = NECK_GAP if k < 3 else C_NECK_MIN + C_THICK
            p = NF.point(S[a, k, 1], a, NF.rad_at(S[a, k, 1], a) + gap)
            S[a, k, 0] = max(S[a, k, 0], math.hypot(p.x, p.y - CY))
    return S, how


def larian_band():
    """Whitburn's band: per half (his right x<0, his left x>0) the inner layer's 21 columns (azimuth, bottom and top
    points, weights) from the front to the back; the facts."""
    isl, bones = import_larian("HUM_M_CLT_MiddleClass_Body_A_2", "_Collar_Mesh", [4, 5, 6, 7])
    facts = dict(islands=[dict(verts=len(i["P"]), tris=len(i["F"])) for i in isl], bind_bones=bones)
    halves = {}
    for i in isl:
        side = "R" if i["P"][:, 0].mean() < 0 else "L"
        halves.setdefault(side, []).append(i)
    cols = {}
    for side, pair in halves.items():
        pair.sort(key=lambda i: np.hypot(i["P"][:, 0], i["P"][:, 1] - CY).mean())
        inner, outer = pair
        P = inner["P"]
        a = np.abs(az_of(P))
        order = np.argsort(a)
        cl = []
        for k in range(0, len(order), 2):
            u, v = order[k], order[k + 1]
            lo_, hi_ = (u, v) if P[u, 2] < P[v, 2] else (v, u)
            cl.append(dict(az=float((az_of(P[lo_]) + az_of(P[hi_])) / 2), lo=P[lo_], hi=P[hi_],
                           w_lo=inner["W"][lo_], w_hi=inner["W"][hi_]))
        cols[side] = cl
        Q = outer["P"]
        sep = np.array([np.linalg.norm(Q - p, axis=1).min() for p in P]) / MM
        facts[f"layers_{side}"] = dict(sep_mm_min_med_max=[round(float(sep.min()), 2), round(float(np.median(sep)), 2),
                                                            round(float(sep.max()), 2)],
                                       note="the two layers share the lower edge (a fold) and stand apart at the top")
        facts[f"columns_{side}"] = [round(c["az"], 1) for c in cl]
        facts[f"height_mm_{side}"] = [round(float(c["hi"][2] - c["lo"][2]) / MM, 1) for c in cl]
        facts[f"radius_lo_mm_{side}"] = [round(float(np.hypot(c["lo"][0], c["lo"][1] - CY)) / MM, 1) for c in cl]
    fr = [np.linalg.norm(cols["R"][0][k] - cols["L"][0][k]) / MM for k in ("lo", "hi")]
    bk = [np.linalg.norm(cols["R"][-1][k] - cols["L"][-1][k]) / MM for k in ("lo", "hi")]
    facts["halves_meet_mm"] = dict(front=[round(float(x), 3) for x in fr], back=[round(float(x), 3) for x in bk],
                                   note="end columns at the same place, not welded: a closed ring in two pieces")
    tot = {}
    for i in isl:
        for w in i["W"]:
            sl.add(tot, w)
    s = sum(tot.values())
    facts["weights"] = {b: round(x / s, 3) for b, x in sorted(tot.items(), key=lambda bx: -bx[1])}
    return cols, facts


def collar_r(Tco, a, z):
    """The collar's outer radius at azimuth a, height z (a ray from outside stopped 25 mm short of the axis), or None."""
    u = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0))
    h = Tco.ray_cast(Vector((0.0, CY, z)) + u * 0.2, -u, 0.2 - 0.025)
    return None if h[0] is None else math.hypot(h[0].x, h[0].y - CY)


def build_band(cols, S, collar_src, body_src, dzA=None, dgap=None, dgapA=None, Tco=None, wc=None, dgapC=None, dzC=None):
    """The band's sheet (its inner face): a ring of the 40 column positions (his left from the front to the back, his
    right back to the front; the halves' shared ends welded), three rows; then its weights per sheet vertex.
    dzA, dgap: per column, the lower edge raised and rows A and B stood further out (m), where a first try crossed."""
    ring = [c["az"] for c in cols["L"]] + [c["az"] for c in reversed(cols["R"][1:-1])]
    ring = [a % 360 for a in ring]
    ring[0], ring[len(cols["L"]) - 1] = 0.0, 180.0
    if SUBCOL > 1:                                     # r2: each of Larian's columns split, so a chord round the collar's
        fine = []                                      # curve sags into it less (0.27 mm at 10 degrees)
        for i, a in enumerate(ring):
            b = ring[(i + 1) % len(ring)]
            span = (b - a) % 360
            fine += [(a + span * k / SUBCOL) % 360 for k in range(SUBCOL)]
        ring = fine
    dzA = np.zeros(len(ring)) if dzA is None else dzA
    dgap = np.zeros(len(ring)) if dgap is None else dgap
    dgapA = np.zeros(len(ring)) if dgapA is None else dgapA
    dgapC = np.zeros(len(ring)) if dgapC is None else dgapC
    dzC = np.zeros(len(ring)) if dzC is None else dzC
    part = ml.Part()
    V = []
    for c, a in enumerate(ring):
        rz = []
        for k in range(5):
            r = np.interp(a, np.arange(361), np.r_[S[:, k, 0], S[0, k, 0]])
            r += (dgap[c] + (dgapA[c] if k == 0 else 0.0)) if k < 2 else 0.0 if k == 2 else -dgapC[c]
            z = np.interp(a, np.arange(361), np.r_[S[:, k, 1], S[0, k, 1]]) + (dzA[c] if k == 0 else 0.0)
            z += dgap[c] if k == 2 else 0.0             # T stands off upward
            z += dzC[c] if k == 4 else 0.0              # C raised where it met the shirt inside the collar
            rz.append((r, z))
        (rA, zA), (rB, zB) = rz[0], rz[1]
        mids = []
        z_lo, r_lo, m0 = zA, rA, 1
        if BASE_ROW and Tco is not None and BAND_MID > 1 and collar_r(Tco, a, zA) is None:   # the hem under the collar's base: one
            lo, hi = zA, zB                            # row on the base's corner (r2: a face from the hem to a row 4 mm
            for _ in range(12):                        # up bridged the corner, and it came through in the run)
                mid_ = (lo + hi) / 2
                lo, hi = (lo, mid_) if collar_r(Tco, a, mid_) is not None else (mid_, hi)
            zc = hi + 0.3 * MM
            rc_ = max((collar_r(Tco, a, z_) or 0.0) for z_ in np.linspace(hi, hi + 2.0 * MM, 9))
            z_lo, r_lo, m0 = zc, max(rc_ + GAP_FACE + dgap[c], rA + (rB - rA) * (zc - zA) / max(zB - zA, 1e-6)), 2
            mids.append((r_lo, z_lo))
        for m in range(m0, BAND_MID + 1):
            t = (m - m0 + 1) / (BAND_MID - m0 + 2)
            z = z_lo + t * (zB - z_lo)
            r = r_lo + t * (rB - r_lo)
            rc = collar_r(Tco, a, z) if Tco is not None else None
            if rc is not None:                          # on the collar's face (r2: it stood up to 6.9 mm off a hollow)
                r = rc + GAP_FACE + dgap[c]
            mids.append((r, z))
        inner = []
        for m in range(1, IN_MID + 1):                 # down the collar's inner face, GAP_IN in from it
            t = m / (IN_MID + 1)
            z = rz[3][1] + t * (rz[4][1] - rz[3][1])
            r = rz[3][0] + t * (rz[4][0] - rz[3][0])
            ri = radius_hit(Tco, a, z, inward=False, r_from=0.025) if Tco is not None else None
            if ri is not None:
                r = ri - GAP_IN - dgapC[c]
            inner.append((r, z))
        for r, z in [rz[0]] + mids + rz[1:4] + inner + [rz[4]]:
            V.append(Vector((r * math.sin(math.radians(a)), CY + r * math.cos(math.radians(a)), z)))
    n = len(ring)
    F = []
    for i in range(n):
        j = (i + 1) % n
        for k in range(NR - 1):
            q = (i * NR + k, j * NR + k, j * NR + k + 1, i * NR + k + 1)
            F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]   # triangles: both faces of the cloth split alike
    out = sum(ml.newell(V, f).dot(Vector((V[f[0]].x, V[f[0]].y - CY, 0))) for f in F
              if all(i % NR <= RB for i in f))           # judged on the outer part only (A to B)
    if out < 0:
        F = [tuple(reversed(f)) for f in F]
    part.add(V, F, [REGION_BAND] * len(F))
    W = []
    for i, a in enumerate(ring):
        for k in range(NR):                            # the collar's, by nearest surface: one layer with it
            p = V[i * NR + k]
            w_ = collar_src.weights_at(p)
            if wc is not None:                         # ... and, under the waistcoat's edge, its share of the way out
                q, _, _, d = wc[0].find_nearest(p, WC_SHARE[1])   # to it: the waistcoat closes on the collar by
                if q is not None:                      # 2.6 mm (median) in the loops, and the band between them has to
                    qc, _, _, dc = Tco.find_nearest(p) # move in proportion (r2)
                    mid = p + (q - p).normalized() * (0.5 * BAND_THICK) if d > 0.5 * BAND_THICK else p
                    dw_ = max((q - mid).length, 1e-5)
                    dc_ = max((mid - qc).length, 1e-5)
                    t = dc_ / (dc_ + dw_) * (1.0 - ml.smoothstep_array(WC_SHARE[0], WC_SHARE[1], d).item())
                    if t > 0:
                        w_ = sl.add(sl.add({}, w_, 1 - t), wc[1].weights_at(p), t)
            W.append(sl.finish(w_))
    return part, W, ring


# ============================================================================================ the jabot
def jabot_fit(J, under_tree, wc_tree, report):
    """Larian's jabot moved as little as the fit needs. J: (n, 3) positions, returns new positions and per vertex the
    squeeze weight (0 visible, 1 under the fronts) and the fields used."""
    P = J.copy()
    n = len(P)

    def radial(p):
        u = np.array([p[0], p[1] - CY, 0.0])
        return u / max(np.linalg.norm(u), 1e-9)

    def kdtree(P):
        kd = KDTree(n)
        for i, p in enumerate(P):
            kd.insert(Vector(p), i)
        kd.balance()
        return kd

    def under_r(p, u):
        """The radius (about CY at p's height) of the outermost under-layer surface below p and round it (DILATE: a
        jabot face spans 3-5 mm, and one corner past the band's lower edge let the face cut through it): cast from 35 mm
        outside inward; None if nothing within 0.2 m."""
        best = None
        a0 = math.degrees(math.atan2(p[0], p[1] - CY))
        r0 = math.hypot(p[0], p[1] - CY)
        for dz, da in DILATE:
            a = math.radians(a0 + math.degrees(da / max(r0, 0.03)))
            uu = Vector((math.sin(a), math.cos(a), 0.0))
            o = Vector((0.0, CY, p[2] + dz)) + uu * (r0 + 0.035)
            h = under_tree.ray_cast(o, -uu, 0.2)
            if h[0] is not None:
                r = math.hypot(h[0].x, h[0].y - CY)
                best = r if best is None else max(best, r)
        return best

    # the grid over (azimuth, height): the under-layer, the waistcoat over it, how far under the fronts
    A = np.arange(-75.0, 75.01, 0.5)
    Z = np.arange(1.385, 1.660, 0.001)
    rU = np.full((len(A), len(Z)), np.nan)
    rW = np.full((len(A), len(Z)), np.nan)
    for i, a in enumerate(A):
        u = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0])
        for k, z in enumerate(Z):
            o = np.array([0.0, CY, z]) + u * 0.35
            h = under_tree.ray_cast(Vector(o), Vector(-u), 0.35)
            if h[0] is None:
                continue
            r = math.hypot(h[0].x, h[0].y - CY)
            rU[i, k] = r
            hw = wc_tree.ray_cast(h[0] + Vector(u) * 0.0002, Vector(u), 0.06)
            if hw[0] is not None:
                rW[i, k] = math.hypot(hw[0].x, hw[0].y - CY)
    cov = ~np.isnan(rW)
    # signed distance to the covered region's edge (mm, + inside), arc length at the under-layer's radius
    rr = np.where(np.isnan(rU), np.nanmedian(rU), rU)
    X = np.radians(A)[:, None] * rr / MM
    Y = np.broadcast_to(Z[None, :] / MM, X.shape)
    pin = np.c_[X[cov], Y[cov]]
    pout = np.c_[X[~cov], Y[~cov]]
    from mathutils.kdtree import KDTree as KD
    kin, kout = KD(len(pin)), KD(len(pout))
    for i, p in enumerate(pin):
        kin.insert((p[0], p[1], 0), i)
    for i, p in enumerate(pout):
        kout.insert((p[0], p[1], 0), i)
    kin.balance()
    kout.balance()
    SD = np.empty(X.shape)
    WF = rW.copy()
    cov_idx = np.argwhere(cov)
    for i in range(len(A)):
        for k in range(len(Z)):
            q = (X[i, k], Y[i, k], 0)
            if cov[i, k]:
                SD[i, k] = kout.find(q)[2]
            else:
                co, j, d = kin.find(q)
                SD[i, k] = -d
                ii, kk = cov_idx[j]
                WF[i, k] = rW[ii, kk]

    def field(F_, a, z):
        fi = np.clip((a - A[0]) / 0.5, 0, len(A) - 1.001)
        fk = np.clip((z - Z[0]) / 0.001, 0, len(Z) - 1.001)
        i, k = int(fi), int(fk)
        ti, tk = fi - i, fk - k
        return (F_[i, k] * (1 - ti) * (1 - tk) + F_[i + 1, k] * ti * (1 - tk) + F_[i, k + 1] * (1 - ti) * tk
                + F_[i + 1, k + 1] * ti * tk)

    # 1. the width: where the frills reach past the V's edge onto the fronts, the jabot is narrowed toward its centre
    # line, side by side and height by height (x scaled, depth kept), by the measured ratio of the V's half-width seen
    # from the front (less EDGE_MARGIN) to the jabot's; never below WIDTH_MIN: what is left goes under the fronts
    ZE = np.arange(1.385, 1.665, 0.001)
    edgeL = np.full(len(ZE), np.nan)
    edgeR = np.full(len(ZE), np.nan)
    dn = Vector((0.0, -1.0, 0.0))
    for k, z in enumerate(ZE):
        for side, arr in ((1, edgeL), (-1, edgeR)):
            for x in np.arange(0.0, 0.12, 0.0005):
                o = Vector((side * x, 0.40, z))
                hw = wc_tree.ray_cast(o, dn, 0.6)
                if hw[0] is None:
                    continue
                hu = under_tree.ray_cast(o, dn, 0.6)
                if hu[0] is None or hw[0].y > hu[0].y:
                    arr[k] = x
                    break
    sL = np.ones(len(ZE))
    sR = np.ones(len(ZE))
    for k, z in enumerate(ZE):
        m = np.abs(P[:, 2] - z) < WIDTH_BAND
        if not m.any():
            continue
        jl, jr = P[m, 0].max(), P[m, 0].min()
        if np.isfinite(edgeL[k]) and jl > 0:
            sL[k] = np.clip((edgeL[k] - EDGE_MARGIN) / jl, WIDTH_MIN, 1.0)
        if np.isfinite(edgeR[k]) and jr < 0:
            sR[k] = np.clip((edgeR[k] - EDGE_MARGIN) / -jr, WIDTH_MIN, 1.0)

    def runmin(v, r):                                 # so the smoothed factor never lets a frill past the edge
        return np.array([v[max(0, i - r): i + r + 1].min() for i in range(len(v))])
    kern = np.exp(-0.5 * (np.arange(-18, 19) / 6.0) ** 2)        # 6 mm Gaussian over height
    kern /= kern.sum()
    sL = np.convolve(np.pad(runmin(sL, 18), 18, mode="edge"), kern, "valid")
    sR = np.convolve(np.pad(runmin(sR, 18), 18, mode="edge"), kern, "valid")
    fac = np.where(P[:, 0] > 0, np.interp(P[:, 2], ZE, sL), np.interp(P[:, 2], ZE, sR))
    P = P.copy()
    P[:, 0] *= fac
    report["width"] = dict(by_height=[(round(float(z), 3), round(float(np.interp(z, ZE, sR)), 3), round(float(np.interp(z, ZE, sL)), 3),
                                       round(float(np.interp(z, ZE, np.nan_to_num(edgeR, nan=-1))) / MM, 1),
                                       round(float(np.interp(z, ZE, np.nan_to_num(edgeL, nan=-1))) / MM, 1))
                                      for z in np.arange(1.40, 1.665, 0.02)],
                           note="(height m, factor his right, factor his left, V half-width his right mm, his left mm, "
                                "-1: not covered): the jabot's x scaled toward its centre line")
    STAGES["narrowed"] = P.copy()

    # 2. pushes: whole frills move out where they lie closer than CLEAR_UNDER to what is under them
    pushes = np.zeros(n)
    for rnd in range(8):
        U = np.array([radial(p) for p in P])
        R = np.hypot(P[:, 0], P[:, 1] - CY)
        deficit = np.zeros(n)
        for i in range(n):
            ru = under_r(P[i], U[i])
            if ru is not None:                            # the sheet's offset face may face in: room for it too
                deficit[i] = max(0.0, ru + CLEAR_UNDER + JAB_THICK - R[i])
        if deficit.max() < 0.02 * MM:
            break
        # spread over (arc length, height), not 3D: every layer of a frill at one place moves the same, so a stack of
        # folds keeps its order (spread in 3D, an inner fold pushed further than the one over it passed through it)
        Aq = az_of(P)
        Q = np.c_[np.radians(Aq) * 0.10, P[:, 2], np.zeros(n)]      # arc length at a fixed 100 mm radius
        kd = kdtree(Q)
        run = np.array([max(deficit[j] for _, j, _ in kd.find_range(Vector(Q[i]), PUSH_REACH)) for i in range(n)])
        sm = np.empty(n)
        for i in range(n):
            nb = kd.find_range(Vector(Q[i]), 2 * PUSH_SIGMA)
            w = np.array([math.exp(-0.5 * (d / PUSH_SIGMA) ** 2) for _, _, d in nb])
            sm[i] = (w * run[[j for _, j, _ in nb]]).sum() / w.sum()
        move = sm * 1.05                                  # what a round leaves, the next round takes
        P += U * move[:, None]
        pushes += move
        report.setdefault("push_rounds", []).append(dict(round=rnd, max_deficit_mm=round(float(deficit.max() / MM), 2),
                                                         moved=int((move > 1e-5).sum())))
    STAGES["pushed"] = P.copy()
    report["push_mm"] = dict(median_of_moved=round(float(np.median(pushes[pushes > 1e-5]) / MM), 2) if (pushes > 1e-5).any() else 0,
                             max=round(float(pushes.max() / MM), 2), moved=int((pushes > 1e-5).sum()), of=n)

    def dilate(F_, rad, fn):                          # max (or min) over +-rad cells: a face's corners agree on it
        G = np.where(np.isnan(F_), -np.inf if fn is np.maximum else np.inf, F_)
        for ax in (0, 1):
            H_ = G.copy()
            for s in range(1, rad + 1):
                H_ = fn(H_, np.roll(G, s, axis=ax))
                H_ = fn(H_, np.roll(G, -s, axis=ax))
            G = H_
        return np.where(np.isfinite(G), G, np.nan)
    # 3. the squeeze: what still lies under the fronts is laid between the shirt and them
    vhalf = np.where(np.isfinite(edgeL) & np.isfinite(edgeR), (np.nan_to_num(edgeL) + np.nan_to_num(edgeR)) / 2, 1.0)
    field1 = lambda F_, z: float(np.interp(z, ZE, F_))  # noqa: E731
    rU_f = dilate(rU, 4, np.maximum)
    rU_f = np.where(np.isnan(rU_f), np.nanmedian(rU), rU_f)
    WF = dilate(WF, 4, np.minimum)
    R = np.hypot(P[:, 0], P[:, 1] - CY)
    Aa = az_of(P)
    # the frill's own depth as two smooth fields over (azimuth, height): its innermost and outermost radius near each
    # cell (DEPTH_REACH round it), then Gaussian-smoothed. One mapping r -> r' per cell, the same for every layer
    # there, so stacked frills keep their order (a per-vertex squeeze folded them through each other: 1,087 crossings)
    ARC = 100.0                                       # arc length (mm) at one fixed radius: the same for every layer
    Q2 = np.c_[np.radians(Aa) * ARC, P[:, 2] / MM]
    X2 = np.broadcast_to(np.radians(A)[:, None] * ARC, X.shape)
    k2 = KDTree(n)
    for i, q in enumerate(Q2):
        k2.insert((q[0], q[1], 0), i)
    k2.balance()
    LO = np.full(X.shape, np.nan)
    HI = np.full(X.shape, np.nan)
    for i in range(len(A)):
        for k in range(len(Z)):
            nb = [j for _, j, _ in k2.find_range((X2[i, k], Y[i, k], 0), DEPTH_REACH / MM)]
            if nb:
                LO[i, k], HI[i, k] = R[nb].min(), R[nb].max()
    have = ~np.isnan(LO)

    def extreme(F_, rad, fn):
        """min or max over a square of +-rad cells (empty cells ignored): so the smoothed bound below stays a bound."""
        G = np.where(have, F_, np.inf if fn is np.minimum else -np.inf)
        for ax in (0, 1):
            H_ = G.copy()
            for s in range(1, rad + 1):
                H_ = fn(H_, np.roll(G, s, axis=ax))
                H_ = fn(H_, np.roll(G, -s, axis=ax))
            G = H_
        return np.where(np.isfinite(G), G, np.nan)
    LO = extreme(LO, 12, np.minimum)
    HI = extreme(HI, 12, np.maximum)
    have = ~np.isnan(LO)

    def gsmooth2(F_, sig_cells):
        from math import exp
        r = int(3 * sig_cells)
        ker = np.array([exp(-0.5 * (t / sig_cells) ** 2) for t in range(-r, r + 1)])
        G = np.where(have, F_, 0.0)
        Wt = have.astype(float)
        for ax in (0, 1):
            G = np.apply_along_axis(lambda v: np.convolve(v, ker, "same"), ax, G)
            Wt = np.apply_along_axis(lambda v: np.convolve(v, ker, "same"), ax, Wt)
        return np.where(Wt > 1e-6, G / np.maximum(Wt, 1e-6), np.nan)
    LO = gsmooth2(LO, 4.0)          # cells: 0.5 degree (about 1.3 mm here) by 1 mm
    HI = gsmooth2(HI, 4.0)
    LO = np.where(np.isnan(LO), 0.0, LO)
    HI = np.where(np.isnan(HI), 0.0, HI)
    w = np.zeros(n)
    kf = np.ones(n)
    sdv = np.zeros(n)
    newR = R.copy()
    for i in range(n):
        sd = field(SD, Aa[i], P[i, 2]) * MM
        sdv[i] = sd
        w[i] = ml.smoothstep_array(-RAMP, -EDGE_IN, sd).item() if sd < -EDGE_IN else 1.0
        w[i] = max(w[i], ml.smoothstep_array(V_SHUT[1], V_SHUT[0], field1(vhalf, P[i, 2])).item())
        if w[i] <= 0:
            continue
        lo, hi = field(LO, Aa[i], P[i, 2]), field(HI, Aa[i], P[i, 2])
        L = field(rU_f, Aa[i], P[i, 2]) + CLEAR_UNDER + JAB_THICK
        H = field(WF, Aa[i], P[i, 2]) - CLEAR_WC - JAB_THICK
        if H - L < 0.3 * MM:                         # too tight for both clearances: halfway between the two
            mid = (L + H) / 2
            L, H = mid - 0.15 * MM, mid + 0.15 * MM
        room = max(H - L, 0.3 * MM)
        k = min(1.0, room / max(hi - lo, 1e-6))
        if k >= 1:                                       # fits: moved only as far as it must be
            rc = R[i] + max(L - lo, 0.0) - max(hi - H, 0.0)
        else:                                            # pressed: the frill's depth scaled into the room there
            rc = L + (R[i] - lo) * k
        rc = min(max(rc, L), max(H, L))
        kf[i] = 1 - w[i] + w[i] * k
        newR[i] = R[i] + w[i] * (rc - R[i])
    U = np.array([radial(p) for p in P])
    P = P + U * (newR - R)[:, None]
    report["squeeze"] = dict(vertices_under_or_near=int((w > 0).sum()), fully=int((w >= 1).sum()),
                             depth_factor_min_median=[round(float(kf[w > 0].min()), 3), round(float(np.median(kf[w > 0])), 3)] if (w > 0).any() else None,
                             moved_mm_max=round(float(np.abs(newR - R).max() / MM), 2),
                             covered_cells=int(cov.sum()))
    STAGES["vhalf"] = np.array([field1(vhalf, z) for z in P[:, 2]])
    return P, w, kf, sdv


def soften_tips(P, F, kf):
    """Taubin smoothing (lambda 0.5, mu -0.53) on the jabot's sheet, weighted per vertex by max(how far the squeeze
    pressed it, 1 - kf; the lower tip, by height SOFT_Z): rounds the frill tips the squeeze sharpened without
    shrinking the cloth. Returns the new positions and how far they moved."""
    n = len(P)
    nb = [set() for _ in range(n)]
    ecount = {}
    for f in F:
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            nb[a].add(b)
            nb[b].add(a)
            e = (min(a, b), max(a, b))
            ecount[e] = ecount.get(e, 0) + 1
    bnb = [set() for _ in range(n)]                   # an edge vertex is smoothed along the edge only (over its
    for (a, b), c in ecount.items():                  # neighbours inside, a narrow tip drew in to a needle)
        if c == 1:
            bnb[a].add(b)
            bnb[b].add(a)
    nb = [list(bnb[i]) if bnb[i] else list(x) for i, x in enumerate(nb)]
    w = np.maximum(1.0 - np.clip(kf, 0, 1), ml.smoothstep_array(SOFT_Z[0], SOFT_Z[1], P[:, 2]))
    w = np.maximum(w, ml.smoothstep_array(WING_SOFT[0], WING_SOFT[0] + 10 * MM, np.abs(P[:, 0]))
                   * ml.smoothstep_array(WING_SOFT[1] - 5 * MM, WING_SOFT[1], P[:, 2]))[:, None]
    Q = P.copy()
    for _ in range(SOFTEN):
        for lam in (0.5, -0.53):
            L = np.array([Q[x].mean(0) - Q[i] if x else np.zeros(3) for i, x in enumerate(nb)])
            Q = Q + lam * w * L
    d = np.linalg.norm(Q - P, axis=1) / MM
    return Q, dict(rounds=SOFTEN, weighted=int((w[:, 0] > 0.01).sum()), moved_mm_max=round(float(d.max()), 2),
                   moved_mm_p95=round(float(np.percentile(d[w[:, 0] > 0.01], 95)), 2) if (w > 0.01).any() else 0)


def larian_jabot():
    isl, bones = import_larian("HUM_M_CLT_MiddleClass_Body_A_1", "_Mesh", [0])
    j = isl[0]
    tot = {}
    for w in j["W"]:
        sl.add(tot, w)
    s = sum(tot.values())
    facts = dict(verts=len(j["P"]), tris=len(j["F"]), bind_bones=bones,
                 bbox_mm=[(j["P"].min(0) / MM).round(1).tolist(), (j["P"].max(0) / MM).round(1).tolist()],
                 weights={b: round(x / s, 3) for b, x in sorted(tot.items(), key=lambda bx: -bx[1])})
    return j, facts


# ============================================================================================ build
def lip_owner(part, n_sheet):
    """For every vertex of a thick_sheet part, the sheet vertex it was made from (inner: itself, outer: i - n, lip:
    nearest sheet vertex)."""
    owner = list(range(n_sheet)) + list(range(n_sheet))
    sk = KDTree(n_sheet)
    for i in range(n_sheet):
        sk.insert(part.verts[i], i)
    sk.balance()
    for v in part.verts[2 * n_sheet:]:
        owner.append(sk.find(v)[1])
    return owner


def heads_list():
    """The 32 male heads, each its own (name, V, F) from z 1.55 up."""
    import harlequin_m_md_cravat as hc
    src = (ROOT / "tools/measure_y2k_heads.py").read_text(encoding="utf-8")
    ns = {"__file__": str(ROOT / "tools/measure_y2k_heads.py")}
    exec(src[:src.index("def tree(")], ns)
    out = []
    for f in sorted(hc.HEADS.glob("*_M_NKD_Head_*.gltf")):
        M = ns["load"](f)
        P, I = M["Mesh"] if "Mesh" in M else M[""]
        P = np.asarray(P, float)
        I = np.asarray(I, int)
        out.append((f.stem, P, I[(P[I][:, :, 2] > 1.55).all(1)]))
    return out


def heads_tree():
    """The 32 male heads joined in one tree (tools/harlequin_m_md_cravat.py's set), for the turned-in edge."""
    import harlequin_m_md_cravat as hc
    src = (ROOT / "tools/measure_y2k_heads.py").read_text(encoding="utf-8")
    ns = {"__file__": str(ROOT / "tools/measure_y2k_heads.py")}
    exec(src[:src.index("def tree(")], ns)
    VV, FF, n = [], [], 0
    for f in sorted(hc.HEADS.glob("*_M_NKD_Head_*.gltf")):
        M = ns["load"](f)
        P, I = M["Mesh"] if "Mesh" in M else M[""]
        P = np.asarray(P, float)
        keep = P[:, 2] > 1.55
        VV.append(P)
        FF.append(np.asarray(I, int)[keep[np.asarray(I, int)].all(1)] + n)
        n += len(P)
    return tree(np.vstack(VV), np.vstack(FF))


def band_thickness(n, thinA, thinC=None):
    """Per band sheet vertex: BAND_THICK, the hem pressed thinner where it is pinched (thinA per column), the turned-in
    edge C_THICK."""
    out = []
    for i in range(n):
        k = i % NR
        out.append(BAND_THICK * thinA[i // NR] if k == 0 else C_THICK * (1.0 if thinC is None else thinC[i // NR])
                   if k >= RTI else BAND_THICK)
    return out


def collar_weight_ramp(collar, cV, cF):
    """r2: every step in the collar's weights up its height ramped over COLLAR_RAMP: a vertex takes the mean of the
    collar's own weights on its outer face, at its azimuth, over the COLLAR_RAMP below it, the base's weights standing
    in under the base. The base row keeps the shirt's weights; a change within 0.2 mm of the base (az 121) or between
    two rows 3 mm apart higher up (az 100, 13 mm up) now takes 5 mm. Then, with COLLAR_THROUGH, its two faces take one
    set per height. The originals are kept in EVID/collar-weights-original.json and the ramp is always made from them.
    Only the weights change; it reports how far they moved."""
    path = EVID / "collar-weights-original.json"
    gn = {g.index: g.name for g in collar.vertex_groups}
    if not path.exists():
        orig = [{gn[g.group]: g.weight for g in v.groups if g.weight > 0} for v in collar.data.vertices]
        path.write_text(json.dumps(orig), encoding="utf-8")
    orig = json.loads(path.read_text(encoding="utf-8"))
    assert len(orig) == len(collar.data.vertices), "the collar's vertices changed since its weights were kept"

    def write(W):
        for name in {b for w in W for b in w}:
            if collar.vertex_groups.get(name) is None:
                collar.vertex_groups.new(name=name)
        for g in collar.vertex_groups:
            g.remove(list(range(len(collar.data.vertices))))
        for i, w in enumerate(W):
            for b, x in w.items():
                collar.vertex_groups[b].add([i], x, "REPLACE")

    write(orig)
    src = sl.SkinSource(collar)
    sec = collar_sections(cV, cF)
    have = np.array([sec[a] is not None for a in range(360)])
    zb = np.array([sec[a]["zb"] if sec[a] is not None else np.nan for a in range(360)])
    idx = np.flatnonzero(have)
    zb = np.interp(np.arange(360), idx, zb[idx], period=360)
    Tc = tree(cV, cF)
    P = [collar.matrix_world @ v.co for v in collar.data.vertices]
    new, moved = [], []
    for i, p in enumerate(P):
        a = math.degrees(math.atan2(p.x, p.y - CY)) % 360
        z0 = float(np.interp(a, np.arange(361), np.r_[zb, zb[0]]))
        u = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0))
        hb = Tc.ray_cast(Vector((0.0, CY, z0 + 0.2 * MM)) + u * 0.2, -u, 0.2 - 0.025)
        acc, n = {}, 0
        for d in np.linspace(0.0, COLLAR_RAMP, 11):    # the mean over the COLLAR_RAMP below, on the outer face;
            z = p.z - d                                # under the base, the base's weights
            h = Tc.ray_cast(Vector((0.0, CY, max(z, z0 + 0.2 * MM))) + u * 0.2, -u, 0.2 - 0.025)
            h = h if h[0] is not None else (hb if z < z0 + 0.2 * MM else h)
            if h[0] is None:
                continue
            sl.add(acc, src.weights_at(h[0]), 1.0)
            n += 1
        w = sl.finish({b: x / n for b, x in acc.items()}) if n else sl.finish(orig[i])
        new.append(w)
    write(new)
    if COLLAR_THROUGH:                                 # its two faces as one cloth: the mean of the outer and inner
        src = sl.SkinSource(collar)                    # face's weights at each height (r2: at the front sides the outer
        through = []                                   # face was on the chest's thirds, the inner on neck 0.5, and the
        for i, p in enumerate(P):                      # band folded over its top crossed it in the run)
            a = math.degrees(math.atan2(p.x, p.y - CY)) % 360
            u = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0))
            ho = Tc.ray_cast(Vector((0.0, CY, p.z)) + u * 0.2, -u, 0.2 - 0.025)
            hi = Tc.ray_cast(Vector((0.0, CY, p.z)) + u * 0.025, u, 0.2)
            if ho[0] is None or hi[0] is None or (ho[0] - hi[0]).length > 6 * MM:
                through.append(new[i])
                continue
            through.append(sl.finish(sl.add(sl.add({}, src.weights_at(ho[0]), 0.5), src.weights_at(hi[0]), 0.5)))
        new = through
        write(new)
    for i in range(len(P)):
        moved.append(sum(abs(new[i].get(b, 0) - orig[i].get(b, 0)) for b in set(new[i]) | set(orig[i])))
    moved = np.array(moved)
    return dict(vertices=len(P), changed=int((moved > 0.01).sum()), l1_max=round(float(moved.max()), 3),
                l1_p95=round(float(np.percentile(moved, 95)), 3), ramp_mm=COLLAR_RAMP / MM, original=str(path.relative_to(ROOT)))


def collar_whole():
    """The whole collar: COLLAR_SRC if it is there, else made from HQM_Collar (which is whole until the first r2 build),
    with the original weights from EVID/collar-weights-original.json put back."""
    src = bpy.data.objects.get(COLLAR_SRC)
    if src is not None:
        return src
    col = bpy.data.objects[COLLAR]
    src = col.copy()
    src.data = col.data.copy()
    src.name = src.data.name = COLLAR_SRC
    mw = col.matrix_world.copy()
    src.parent = None
    src.matrix_world = mw
    for m in list(src.modifiers):
        src.modifiers.remove(m)
    src["home"] = col.users_collection[0].name
    path = EVID / "collar-weights-original.json"
    if path.exists():
        orig = json.loads(path.read_text(encoding="utf-8"))
        assert len(orig) == len(src.data.vertices), "the collar's vertices changed since its weights were kept"
        for g in src.vertex_groups:
            g.remove(list(range(len(src.data.vertices))))
        for i, w in enumerate(orig):
            for b, x in w.items():
                (src.vertex_groups.get(b) or src.vertex_groups.new(name=b)).add([i], x, "REPLACE")
    coll = bpy.data.collections.get(COLLAR_SRC) or bpy.data.collections.new(COLLAR_SRC)
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(src)
    src.hide_render = True
    src.hide_set(True)
    coll.hide_render = True
    return src


def visible_body_tris(body):
    """The body's triangles less the regions the top masks in game (a face goes when all its corners are masked)."""
    V, F = wtris(body)
    code = ml.body_region_codes(body, BODY_MASK[0])
    hid = np.array([any(abs(c - h) <= 2.5 for h in BODY_MASK) for c in code])
    keep = ~hid[F].all(1)
    return V, F[keep], F[~keep]


def view_dirs():
    out = [np.array([0.0, 0.0, 1.0])]
    for el in SEEN_EL:
        for az in SEEN_AZ:
            out.append(np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)),
                                 math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))]))
    return out


def collar_faces_seen(src, occluders, heads=()):
    """Per face of the whole collar: the views it is seen from. Seen = any of 7 points on it (the centre, its corners
    pulled a fifth of the way in, and two edge midpoints) faces the view and its ray to the viewer meets none of the
    occluders (the cravat, waistcoat, shirt, buttons, the visible body) nor one of the heads (seen with any one of the
    32 male heads on: a thin neck leaves more room than a thick one). One-sided faces."""
    HT = [tree(V_, F_) for _, V_, F_ in heads]
    OV, OF = [], []
    for V_, F_ in occluders:
        OF.append(np.asarray(F_) + sum(len(x) for x in OV))
        OV.append(np.asarray(V_))
    T = tree(np.vstack(OV), np.vstack(OF))
    mw = src.matrix_world
    V = np.array([tuple(mw @ v.co) for v in src.data.vertices])
    dirs = view_dirs()
    seen = []
    for poly in src.data.polygons:
        idx = list(poly.vertices)
        P = V[idx]
        c = P.mean(0)
        n = np.array(ml.newell([Vector(p) for p in P], list(range(len(idx)))).normalized())
        pts = [c] + [p + 0.2 * (c - p) for p in P] + [(P[0] + P[1]) / 2 * 0.8 + c * 0.2, (P[1] + P[2]) / 2 * 0.8 + c * 0.2]
        views = []
        for k, d in enumerate(dirs):
            if n @ d <= 0.02:
                continue
            for q in pts:
                o = Vector(q + d * 0.0003)
                if T.ray_cast(o, Vector(d), 2.0)[0] is None and (not HT or any(h.ray_cast(o, Vector(d), 2.0)[0] is None for h in HT)):
                    views.append(k)
                    break
        seen.append(views)
    return seen


def trim_collar(src, keep_faces, rig):
    """HQM_Collar becomes the whole collar's faces in keep_faces (same weights, UVs, material); removed when none."""
    col = bpy.data.objects.get(COLLAR)
    if not keep_faces:
        if col is not None:
            bpy.data.objects.remove(col, do_unlink=True)
        return None
    me = src.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    keep = set(keep_faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    if col is None:
        col = bpy.data.objects.new(COLLAR, me)
        bpy.data.collections[src["home"]].objects.link(col)
        col.parent = rig
        col.matrix_world = src.matrix_world.copy()
        mod = col.modifiers.new("Armature", "ARMATURE")
        mod.object = rig
        for g in src.vertex_groups:
            col.vertex_groups.new(name=g.name)
    else:
        old = col.data
        col.data = me
        bpy.data.meshes.remove(old)
    me.name = COLLAR
    return col


def build():
    EVID.mkdir(parents=True, exist_ok=True)
    report = {}
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
    collar = collar_whole() if COLLAR_MODE == "remove" else bpy.data.objects[COLLAR]
    wc = bpy.data.objects["HQM_Waistcoat"]
    shirt = bpy.data.objects["HQM_Shirt"]
    NF = ml.NeckField(NECK)
    cV, cF = wtris(collar)
    wV, wF = wtris(wc)
    sV, sF = wtris(shirt)
    bV, bF = wtris(body)
    nV, nFc = neck_mesh(NF)

    # ---- the band
    if BAND:                                          # r1 and the r2 band tries only
        cols, bfacts = larian_band()
        report["larian_band"] = bfacts
        sec = collar_sections(cV, cF)
        wce = waistcoat_over(sec, wV, wF)
        S, how = band_targets(sec, wce, NF, tree(sV, sF), tree(wV, wF), tree(cV, cF))
        report["collar_weights"] = (collar_weight_ramp(collar, cV, cF) if COLLAR_MODE == "ramp" else
                                    "original (r2: the collar under the band is removed; the band takes its weights)")
        collar_src = sl.SkinSource(collar)
        body_src = sl.SkinSource(body, keep=lambda t, c: c.z > 1.58 and abs(c.x) < 0.12)
        # first tries, then columns whose band faces cross the waistcoat (lower edge raised) or the collar (stood off)
        Twc_, Tco_ = tree(wV, wF), tree(cV, cF)
        WCS = (Twc_, sl.SkinSource(wc)) if OPT.get("wcshare", "1") == "1" else None
        ncol = (len(cols["L"]) + len(cols["R"]) - 2) * SUBCOL
        dzA, dgap, dgapA, dgapC = np.zeros(ncol), np.zeros(ncol), np.zeros(ncol), np.zeros(ncol)
        thinC = np.ones(ncol)
        dzC = np.zeros(ncol)
        Tsh_ = tree(sV, sF)
        Thd = heads_tree()
        thinA = np.ones(ncol)                             # the hem's thickness, where it is pinched under the edge
        fixes = []
        _, _, ring0 = build_band(cols, S, collar_src, body_src, Tco=tree(cV, cF))
        zA0 = np.array([np.interp(a, np.arange(361), np.r_[S[:, 0, 1], S[0, 0, 1]]) for a in ring0])
        edge = np.array([wce[int(round(a)) % 360] if wce[int(round(a)) % 360] is not None else np.inf for a in ring0])
        cap = np.maximum(edge - 0.3 * MM - zA0, 0.0)       # the hem never rises past the waistcoat's edge
        for attempt in range(16):
            band, bandW, ring = build_band(cols, S, collar_src, body_src, dzA, dgap, dgapA, Tco=Tco_, wc=WCS, dgapC=dgapC, dzC=dzC)
            btk = band_thickness(len(band.verts), thinA, thinC)
            bt, _ = ml.thick_sheet(band, btk, lip=BAND_LIP)
            own = lip_owner(bt, len(band.verts))
            BV = np.array([tuple(v) for v in bt.verts])
            BF = tris_of(bt.faces)
            Tb = tree(BV, np.array(BF))
            hit_w = {own[BF[p][0]] // NR for p, _ in Tb.overlap(Twc_)}
            hit_c, hit_in = set(), set()
            for p_, _ in Tb.overlap(Tco_):                # the turned-in edge moves in; the rest stands off
                rws = {own[v] % NR for v in BF[p_]}
                (hit_in if any(r_ >= RTI for r_ in rws) else hit_c).add(own[BF[p_][0]] // NR)
            hit_h = {own[BF[p_][0]] // NR for p_, _ in Tb.overlap(Thd)}   # the 32 heads' necks: the turned-in edge
            hit_s = set()                                  # the inner layer's foot against the shirt inside the collar
            for p_, _ in Tb.overlap(Tsh_):
                if all(own[v] % NR >= RTI for v in BF[p_]):
                    hit_s.add(own[BF[p_][0]] // NR)
            fixes.append(dict(attempt=attempt, waistcoat_columns=sorted(hit_w), collar_columns=sorted(hit_c),
                              turned_in_columns=sorted(hit_in)))
            if attempt == 0:
                rows_hit = {}
                for p_, _ in Tb.overlap(Tco_):
                    key = tuple(sorted({own[v] % NR for v in BF[p_]}))
                    rows_hit[str(key)] = rows_hit.get(str(key), 0) + 1
                report["band_first_try_collar_hits_by_rows"] = rows_hit
                nb_ = len(band.verts)
                dist = {}
                for vi, v in enumerate(bt.verts[:2 * nb_]):
                    q, nrm, _, _ = Tco_.find_nearest(v, 0.02)
                    if q is None:
                        continue
                    key = f"{'sheet' if vi < nb_ else 'offset'}-{vi % nb_ % NR}"
                    dist.setdefault(key, []).append((v - q).dot(nrm) / MM)
                report["band_first_try_signed_mm"] = {k: [round(float(np.min(x)), 2), round(float(np.median(x)), 2)]
                                                      for k, x in sorted(dist.items())}
                if OPT.get("nofix") == "1":
                    break
            fixes[-1]["head_columns"] = sorted(hit_h)
            fixes[-1]["inner_shirt_columns"] = sorted(hit_s)
            if not hit_w and not hit_c and not hit_in and not hit_h and not hit_s:
                break
            for c in hit_s:
                for cc, s_ in ((c, 1.0), ((c + 1) % ncol, 0.5), ((c - 1) % ncol, 0.5)):
                    dzC[cc] = min(dzC[cc] + 0.5 * MM * s_, 8.0 * MM)
            for c in hit_w:                                # a face spans two columns: raise both neighbours a little too
                for cc, s in ((c, 1.0), ((c + 1) % ncol, 0.5), ((c - 1) % ncol, 0.5)):
                    if dzA[cc] < cap[cc]:
                        dzA[cc] = min(dzA[cc] + 0.5 * MM * s, cap[cc])
                    elif thinA[cc] > 0.3:                  # at the edge: its two layers pressed thinner there (r2: before
                        thinA[cc] = max(thinA[cc] - 0.2 * s, 0.3)   # closer in, which left 0.15 mm to the collar)
                    elif dgapA[cc] > -(BAND_GAP - HEM_MIN_GAP):    # and last, the hem closer in on the collar
                        dgapA[cc] = max(dgapA[cc] - 0.1 * MM * s, -(BAND_GAP - HEM_MIN_GAP))
            for c in hit_c:
                for cc, s in ((c, 1.0), ((c + 1) % ncol, 0.5), ((c - 1) % ncol, 0.5)):
                    dgap[cc] += 0.3 * MM * s
            for c in hit_in:
                for cc, s in ((c, 1.0), ((c + 1) % ncol, 0.5), ((c - 1) % ncol, 0.5)):
                    dgapC[cc] += 0.2 * MM * s
            for c in hit_h:                                # out toward the collar (keeping 0.2 mm), then thinner
                for cc, s in ((c, 1.0), ((c + 1) % ncol, 0.5), ((c - 1) % ncol, 0.5)):
                    if dgapC[cc] > -(BAND_GAP - 0.2 * MM):
                        dgapC[cc] = max(dgapC[cc] - 0.15 * MM * s, -(BAND_GAP - 0.2 * MM))
                    else:
                        thinC[cc] = max(thinC[cc] - 0.2 * s, 0.4)
        report["band_fixes"] = dict(rounds=fixes, raised_mm={round(ring[c], 1): round(dzA[c] / MM, 2) for c in range(ncol) if dzA[c]},
                                    stood_off_mm={round(ring[c], 1): round(dgap[c] / MM, 2) for c in range(ncol) if dgap[c]},
                                    hem_closer_mm={round(ring[c], 1): round(dgapA[c] / MM, 2) for c in range(ncol) if dgapA[c]},
                                    turned_in_thickness_mm={round(ring[c], 1): round(C_THICK * thinC[c] / MM, 2) for c in range(ncol) if thinC[c] < 1},
                                    turned_in_mm={round(ring[c], 1): round(dgapC[c] / MM, 2) for c in range(ncol) if dgapC[c]},
                                    inner_foot_raised_mm={round(ring[c], 1): round(dzC[c] / MM, 2) for c in range(ncol) if dzC[c]},
                                    hem_thickness_mm={round(ring[c], 1): round(BAND_THICK * thinA[c] / MM, 2) for c in range(ncol) if thinA[c] < 1})
        rows = []
        for i, a in enumerate(ring):
            vA, vB, vC = band.verts[i * NR], band.verts[i * NR + RB], band.verts[i * NR + RT]   # A, B, T (the top)
            L = next((c for c in cols["L"] + cols["R"] if abs((c["az"] % 360) - a) < 0.6), None)
            lh = float(L["hi"][2] - L["lo"][2]) if L else None
            rows.append(dict(az=round(a, 1), how=how[int(round(a)) % 360], zA=round(vA.z, 4), zB=round(vB.z, 4), zC=round(vC.z, 4),
                             height_mm=round((vC.z - vA.z) / MM, 1), larian_height_mm=round(lh / MM, 1) if lh else None,
                             vertical_factor=round((vC.z - vA.z) / lh, 2) if lh else None,
                             larian_r_lo_mm=round(float(np.hypot(L["lo"][0], L["lo"][1] - CY)) / MM, 1) if L else None,
                             r_A_mm=round(math.hypot(vA.x, vA.y - CY) / MM, 1)))
        report["band_columns"] = rows
        vf = [r["vertical_factor"] for r in rows if r["vertical_factor"]]
        report["band_vertical_factor"] = dict(min=min(vf), median=float(np.median(vf)), max=max(vf))
        nb = len(band.verts)
        bthick, bside = ml.thick_sheet(band, btk, lip=BAND_LIP)
        bown = lip_owner(bthick, nb)
        bW = [bandW[o] for o in bown]
        say("band sheet", nb, "verts; thick", len(bthick.verts), "verts", len(bthick.faces), "faces")

    # ---- the jabot
    jab, jfacts = larian_jabot()
    report["larian_jabot"] = jfacts
    J = jab["P"].copy()
    if JAB_LIFT:                                      # r2: the whole jabot up, so its top covers the collar's front
        J[:, 2] += JAB_LIFT                           # opening from 30 degrees above too (0.855 at r2's first try)
    # under-layers for the jabot: the band (both faces, when there is one), shirt, collar, body, the largest neck
    UV, UF = [], []
    unders = [(sV, sF), (cV, cF), (bV, bF), (nV, nFc)]
    if BAND:
        unders.insert(0, (np.array([tuple(v) for v in bthick.verts]), np.array(tris_of(bthick.faces))))
    for V_, F_ in unders:
        UF.append(F_ + sum(len(x) for x in UV))
        UV.append(V_)
    under_tree = tree(np.vstack(UV), np.vstack(UF))
    wc_tree = tree(wV, wF)
    jrep = {}
    J2, wsq, kf, sdv = jabot_fit(J, under_tree, wc_tree, jrep)
    if SOFTEN:                                        # r2: the frill tips the squeeze sharpened, softened (Taubin)
        J2, jrep["soften"] = soften_tips(J2, jab["F"], kf)
    report["jabot_fit"] = jrep
    moved = np.linalg.norm(J2 - J, axis=1) / MM
    report["jabot_moved_mm"] = dict(median=round(float(np.median(moved)), 2), p95=round(float(np.percentile(moved, 95)), 2),
                                    max=round(float(moved.max()), 2), unmoved_share=round(float((moved < 0.01).mean()), 3))
    # the part deep under the fronts is cut off (whole faces, all corners past TRIM)
    keepF = [f for f in jab["F"] if not (all(sdv[i] > TRIM for i in f) or all(J2[i][2] < TIP_CUT for i in f)
                                          or all(J2[i][2] > WING_Z and abs(J2[i][0]) > WING_X for i in f)
                                          or all(kf[i] < PRESSED and (sdv[i] > 0 or STAGES["vhalf"][i] < V_SHUT[0]) for i in f))]
    used = sorted({i for f in keepF for i in f})
    remap = {v: k for k, v in enumerate(used)}
    report["jabot_trim"] = dict(faces_kept=len(keepF), of=len(jab["F"]), verts_kept=len(used), of_verts=len(J2),
                                note=f"faces wholly more than {TRIM / MM:.0f} mm under the waistcoat's fronts, or under them (or in the V's shut end) and pressed to under {PRESSED} of their depth, removed")
    J2, wsq, kf = J2[used], wsq[used], kf[used]
    jWsrc = [jab["W"][i] for i in used]
    jF = [tuple(remap[i] for i in f) for f in keepF]
    jp = ml.Part()
    out = sum(ml.newell([Vector(p) for p in J2], f).dot(Vector((J2[f[0]][0], J2[f[0]][1] - CY, 0))) for f in jF)
    if out < 0:
        jF = [tuple(reversed(f)) for f in jF]
    report["jabot_faces_reversed"] = bool(out < 0)
    jp.add([Vector(p) for p in J2], jF, [REGION_JABOT] * len(jF))
    nj = len(jp.verts)
    # thickness: tapered to 0 at the folds pressed flat (CREASE) and with the squeeze under the fronts
    N = ml.sheet_normals(jp.verts, jp.faces)
    fn = [ml.newell(jp.verts, f).normalized() for f in jp.faces]
    vf = {}
    for fi, f in enumerate(jp.faces):
        for i in f:
            vf.setdefault(i, []).append(fi)
    mind = np.array([min(N[i].dot(fn[f]) for f in vf[i]) for i in range(nj)])
    tk = JAB_THICK * np.clip(mind / CREASE, 0, 1) * np.clip(kf, 0, 1)   # pressed with the frill's depth
    tk[tk < 0.02 * MM] = 0.0                          # the faces meet: welded, so the crossing test sees one cloth
    report["jabot_thickness"] = dict(full=int((tk >= JAB_THICK * 0.999).sum()),
                                     tapered=int(((tk > 0) & (tk < JAB_THICK * 0.999)).sum()),
                                     zero_at_folds=int((tk == 0).sum()), of=nj)
    jthick, jside = ml.thick_sheet(jp, list(tk), lip=JAB_LIP, normals=N)
    # where the cloth is pressed flat (every corner of a face at thickness 0) its two faces would lie on each other:
    # one face is kept there (the two-sided shader draws it from both sides); a doubled face folds the UV layout
    flat = {fi for fi, f in enumerate(jp.faces) if all(tk[i] == 0 for i in f)}
    keep = [k for k in range(len(jthick.faces)) if not (jside[k] == 0 and k in flat)]
    jthick.faces = [jthick.faces[k] for k in keep]
    jthick.tags = [jthick.tags[k] for k in keep]
    jthick.src = [jthick.src[k] for k in keep]
    jside = [jside[k] for k in keep]
    report["jabot_pressed_single"] = dict(faces=len(flat), note="outer copies dropped where the face is pressed flat")
    jown = lip_owner(jthick, nj)
    if OPT.get("stages") == "1":                      # where the jabot's own crossings come from
        st = {}
        for nm, PP in (("larian", J[used]), ("narrowed", STAGES["narrowed"][used]), ("pushed", STAGES["pushed"][used]), ("fitted", J2)):
            sp = ml.Part()
            sp.add([Vector(p) for p in PP], jF, [REGION_JABOT] * len(jF))
            Ns = ml.sheet_normals(sp.verts, sp.faces)
            th_, _ = ml.thick_sheet(sp, list(tk), lip=JAB_LIP, normals=Ns)
            th0, _ = ml.thick_sheet(sp, list(np.where(tk <= 0.05 * MM, 0.0, tk)), lip=JAB_LIP, normals=Ns)
            hm, _ = hem_sheet(sp, JAB_THICK, 1.5 * MM, normals=Ns)
            hm1, _ = hem_sheet(sp, 0.6 * MM, 1.0 * MM, lip=1, normals=Ns)
            st[nm] = dict(sheet=part_self_crossings(sp), thick=part_self_crossings(th_), thick_zero_at_folds=part_self_crossings(th0),
                          hem=part_self_crossings(hm), hem_06_lip1=part_self_crossings(hm1))
        report["jabot_stages_self_crossings"] = st
        say("stages", st)

    # ---- jabot weights: Larian's; the band's near the band; the waistcoat's under the fronts
    if BAND:
        band_obj_tree = tree(np.array([tuple(v) for v in bthick.verts]),
                             np.array(tris_of(bthick.faces)))
        bverts = [Vector(v) for v in bthick.verts]
        btris = tris_of(bthick.faces)
    else:                                             # r2: the collar holds the jabot's top
        band_obj_tree = tree(cV, cF)
        coll_src = sl.SkinSource(collar)
    wc_src = sl.SkinSource(wc)
    jW = []
    held = []
    for i in range(nj):
        p = Vector(J2[i])
        w = dict(jWsrc[i])
        q, _, k, d = band_obj_tree.find_nearest(p)
        kb = sl.smooth((BAND_HOLD[1] - d) / (BAND_HOLD[1] - BAND_HOLD[0]))
        if kb > 0:
            wb = sl.interp(q, btris[k], bverts, bW) if BAND else coll_src.weights_at(q)
            w = sl.add(sl.add({}, w, 1 - kb), wb, kb)
        held.append(kb)
        if wsq[i] > 0:
            w = sl.add(sl.add({}, w, 1 - wsq[i]), wc_src.weights_at(p), wsq[i])
        jW.append(sl.finish(w))
    jWall = [jW[o] for o in jown]
    report["jabot_weights"] = dict(held_by_band=int((np.array(held) > 0).sum()), under_fronts=int((wsq > 0).sum()))

    # ---- one object: band then jabot
    part = ml.Part()
    if BAND:
        part.extend(bthick)
    else:
        bW = []
    part.extend(jthick)
    W = bW + jWall
    before = [Vector(v) for v in part.verts]
    dropped = ml.tidy(part)
    report["tidy"] = dict(vertices_welded_or_dropped=dropped[0], flat_triangles=dropped[1],
                          note="the jabot's two faces meet at the folds pressed flat (thickness 0 there): welded")
    if dropped != (0, 0):                             # weights follow the vertex at the same place (welded ones agree)
        kb = KDTree(len(before))
        for i, v in enumerate(before):
            kb.insert(v, i)
        kb.balance()
        far = 0
        W2 = []
        for v in part.verts:
            co, j, d = kb.find(v)
            far = max(far, d)
            W2.append(W[j])
        if far > 1e-6:
            raise RuntimeError(f"tidy moved a vertex {far * 1000:.4f} mm: the weights are per vertex")
        W = W2
    old = bpy.data.objects.get(NAME)
    if old is not None:
        coll = bpy.data.collections.get(OLD_COLL) or bpy.data.collections.new(OLD_COLL)
        if coll.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(coll)
        if bpy.data.objects.get(OLD) is None:
            for c in list(old.users_collection):
                c.objects.unlink(old)
            coll.objects.link(old)
            old.name = OLD
            old.hide_render = True
            old.hide_set(True)
            coll.hide_render = True
            say("old cravat kept as", OLD)
        else:
            bpy.data.objects.remove(old, do_unlink=True)          # a previous build of this script
    obj, tris = ml.make_object(NAME, part, "HQM_Neck", "HQM_Suit", tag_attr="HQM_Region")
    sl.bind(obj, rig, W)
    say(sl.summary(obj, W))
    oldo = bpy.data.objects.get(OLD)
    if oldo is not None:
        oldo.data.calc_loop_triangles()
    if COLLAR_MODE == "remove":                       # the collar's faces the band (and the rest) hide from every view
        oV, oF = wtris(obj)
        bvis, bF_vis, _ = visible_body_tris(body)
        occ = [(oV, oF), (wV, wF), (sV, sF), wtris(bpy.data.objects["HQM_Buttons"]), (bvis, bF_vis)]
        seen = collar_faces_seen(collar, occ, heads_list() if OPT.get("heads", "1") == "1" else ())
        keepf = [i for i, v in enumerate(seen) if v]
        posed = set()
        if OPT.get("posekeep", "0") == "1":          # and the faces seen first in any loop frame (neck_gap's rays)
            posed = neck_gap(collect=True) - set(keepf)
            keepf = sorted(set(keepf) | posed)
        dirs = view_dirs()
        mw = collar.matrix_world
        kept = []
        sides = {}
        for i in keepf:
            c = mw @ collar.data.polygons[i].center
            nrm = (mw.to_3x3() @ collar.data.polygons[i].normal).normalized()
            a_ = math.degrees(math.atan2(c.x, c.y - CY)) % 360
            ur = nrm.x * math.sin(math.radians(a_)) + nrm.y * math.cos(math.radians(a_))
            side = "outer" if ur > 0.2 else "inner" if ur < -0.2 else "top" if nrm.z > 0 else "base"
            els = [round(math.degrees(math.asin(max(-1.0, min(1.0, float(dirs[k][2])))))) for k in seen[i]]
            how_ = "rest, from above or level" if els and max(els) >= 0 else "rest, from below only" if els else "in a loop frame only"
            key = f"{side}: {how_}"
            sides.setdefault(key, dict(faces=0, az=[999, -999], z=[9, -9]))
            e_ = sides[key]
            e_["faces"] += 1
            e_["az"] = [min(e_["az"][0], round(a_)), max(e_["az"][1], round(a_))]
            e_["z"] = [min(e_["z"][0], round(c.z, 3)), max(e_["z"][1], round(c.z, 3))]
            kept.append(dict(face=i, az=round(a_, 1), z=round(c.z, 4), side=side, views=len(seen[i]), seen=how_))
        col = trim_collar(collar, keepf, rig)
        report["collar_trim"] = dict(faces=len(seen), kept=len(keepf), kept_for_poses=len(posed), removed=len(seen) - len(keepf),
                                     object="removed" if col is None else COLLAR, kept_by_side=sides, kept_faces=kept,
                                     views=len(dirs), note="kept: seen from at least one view with the cravat, waistcoat, shirt, buttons and the visible body in front")
        say("collar trim", json.dumps({k: v for k, v in report["collar_trim"].items() if k != "kept_faces"}))
    report["triangles"] = dict(total=tris, band=sum(len(f) - 2 for f in bthick.faces) if BAND else 0,
                               jabot=sum(len(f) - 2 for f in jthick.faces),
                               old_cravat=len(oldo.data.loop_triangles) if oldo else None)
    shares = {}
    for w in W[:len(bW)]:
        sl.add(shares, w)
    s = sum(shares.values()) or 1.0
    report["band_weights"] = {b: round(x / s, 3) for b, x in sorted(shares.items(), key=lambda bx: -bx[1])}
    shares = {}
    for w in jWall:
        sl.add(shares, w)
    s = sum(shares.values())
    report["jabot_weights_final"] = {b: round(x / s, 3) for b, x in sorted(shares.items(), key=lambda bx: -bx[1])}
    (EVID / "build.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    say("tris", report["triangles"], "band vertical factor", report.get("band_vertical_factor"))
    say("jabot", json.dumps(jrep)[:600])
    say("moved", report["jabot_moved_mm"])
    if SAVE:
        bpy.ops.wm.save_mainfile()
        say("saved", bpy.data.filepath)
    elif "copy" in OPT:                                   # a trial copy to look at; the workbench is left as it was
        bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
        say("trial copy", OPT["copy"])


# ============================================================================================ measure
def measure():
    import harlequin_m_md_cravat as hc
    tag = OPT.get("tag", "r1")
    out_dir = EVID / f"measure-{tag}"
    out_dir.mkdir(parents=True, exist_ok=True)
    R = {}
    cr = bpy.data.objects[NAME]
    me = cr.data
    me.calc_loop_triangles()
    reg = np.array([d.value for d in me.attributes["HQM_Region"].data])
    V = np.array([tuple(cr.matrix_world @ v.co) for v in me.vertices])
    Ft = np.array([tuple(t.vertices) for t in me.loop_triangles])
    tri_reg = reg[[t.polygon_index for t in me.loop_triangles]]
    bandv = np.unique(Ft[tri_reg == REGION_BAND])
    jabv = np.unique(Ft[tri_reg == REGION_JABOT])
    R["triangles"] = dict(total=len(Ft), band=int((tri_reg == REGION_BAND).sum()), jabot=int((tri_reg == REGION_JABOT).sum()))
    old = bpy.data.objects.get(OLD)
    if old is not None:
        old.data.calc_loop_triangles()
        R["triangles"]["old_cravat"] = len(old.data.loop_triangles)
    collar, wc, shirt, body = (bpy.data.objects[n] for n in ("HQM_Collar", "HQM_Waistcoat", "HQM_Shirt", "HUM_M_NKD_Body_A_Mesh"))
    cV, cF = wtris(collar)
    wV, wF = wtris(wc)
    sV, sF = wtris(shirt)
    bV, bF = wtris(body)
    NF = ml.NeckField(NECK)
    nV, nFc = neck_mesh(NF)
    Tcol = tree(cV, cF)

    if bandv.size:                                  # r1 and the band tries only
        # 1. the band over the collar (hc.band_cover / band_gap_to_collar on this collar's sections)
        sec = collar_sections(cV, cF)
        bodyj = dict(neck_centre_y=CY, collar=[])
        for a in range(0, 360, 5):
            c = sec[a]
            if c is None:
                bodyj["collar"].append(dict(a=a))
            else:
                bodyj["collar"].append(dict(a=a, z_base=round(c["zb"], 4), z_top=round(c["zt"], 4),
                                            r_out_base_mm=round((c["r0"] + c["s"] * (c["zb"] - c["zm"])) / MM, 1)))
        rows, worst, named = hc.band_cover(V[bandv], bodyj, wV, wF, np.zeros(len(wF), int), ["waistcoat"])
        R["band_cover"] = dict(worst=worst, named=named, rows=rows)
        R["band_gap_to_collar_mm"] = hc.band_gap_to_collar(V[bandv], bodyj, Tcol)
        # the band's height and top, per azimuth (inner face's top and bottom)
        Pb = V[bandv]
        ab = az_of(Pb) % 360
        hts = {}
        for a in (0, 30, 60, 90, 135, 180, 225, 270, 300, 330):
            m = np.abs((ab - a + 180) % 360 - 180) < 3
            hts[a] = dict(z_lo=round(float(Pb[m, 2].min()), 4), z_hi=round(float(Pb[m, 2].max()), 4),
                          height_mm=round(float(Pb[m, 2].max() - Pb[m, 2].min()) / MM, 1),
                          collar_top=bodyj["collar"][a // 5].get("z_top"), above_collar_top_mm=round(
                              (float(Pb[m, 2].max()) - bodyj["collar"][a // 5]["z_top"]) / MM, 1) if "z_top" in bodyj["collar"][a // 5] else None)
        R["band_heights"] = hts

        # 2. is any of the collar seen? collar points facing each view, rays to the viewer through every other layer
        occl = [(V, Ft), (wV, wF), (sV, sF), (bV, bF), (nV, nFc)]
        bo = bpy.data.objects["HQM_Buttons"]
        occl.append(wtris(bo))
        OV, OF = [], []
        for V_, F_ in occl:
            OF.append(F_ + sum(len(x) for x in OV))
            OV.append(V_)
        Tocc = tree(np.vstack(OV), np.vstack(OF))
        collar.data.calc_normals_split() if hasattr(collar.data, "calc_normals_split") else None
        CN = np.array([tuple((collar.matrix_world.to_3x3() @ v.normal).normalized()) for v in collar.data.vertices])
        CP = np.array([tuple(collar.matrix_world @ v.co) for v in collar.data.vertices])
        views = {}
        for el in (-15, 0, 30, 60):
            for azv in range(0, 360, 45):
                d = np.array([math.sin(math.radians(azv)) * math.cos(math.radians(el)), math.cos(math.radians(azv)) * math.cos(math.radians(el)),
                              math.sin(math.radians(el))])
                facing = (CN @ d) > 0.05
                seen = []
                for p in CP[facing]:
                    h = Tocc.ray_cast(Vector(p + d * 0.0004), Vector(d), 2.0)
                    if h[0] is None:
                        seen.append(p)
                views[f"az{azv}_el{el}"] = dict(facing=int(facing.sum()), seen=len(seen),
                                                where=[[round(float(c), 3) for c in q] for q in seen[:3]])
        d = np.array([0, 0, 1.0])
        facing = (CN @ d) > 0.05
        seen = [p for p in CP[facing] if Tocc.ray_cast(Vector(p + d * 0.0004), Vector(d), 2.0)[0] is None]
        views["from_above"] = dict(facing=int(facing.sum()), seen=len(seen), where=[[round(float(c), 3) for c in q] for q in seen[:3]])
        R["collar_seen"] = {k: v for k, v in views.items()}
        R["collar_seen_total"] = sum(v["seen"] for v in views.values())

    # 3. the jaw of every male head
    R["jaw"] = hc.jaw_clearance({"cravat": (V, Ft)})

    # 4. the jabot: centring, cover of the band's front join, hull depth of its visible part, the hidden part
    Pj = V[jabv]
    top = Pj[Pj[:, 2] > Pj[:, 2].max() - 25 * MM]
    R["jabot_centre_x_mm"] = dict(top_25mm=round(float((top[:, 0].min() + top[:, 0].max()) / 2) / MM, 2),
                                  whole=round(float((Pj[:, 0].min() + Pj[:, 0].max()) / 2) / MM, 2),
                                  by_height=[(round(z, 3), round(float((Pj[np.abs(Pj[:, 2] - z) < 0.005, 0].min() + Pj[np.abs(Pj[:, 2] - z) < 0.005, 0].max()) / 2) / MM, 1))
                                             for z in np.arange(1.42, 1.63, 0.03) if (np.abs(Pj[:, 2] - z) < 0.005).any()])
    jtree = tree(Pj, np.searchsorted(jabv, Ft[tri_reg == REGION_JABOT]))
    VIEWS5 = (("front", (0, 1, 0)), ("his_left_45", (0.707, 0.707, 0)), ("his_right_45", (-0.707, 0.707, 0)),
              ("front_above_30", (0, 0.866, 0.5)), ("front_below_30", (0, 0.866, -0.5)))
    if bandv.size:
        join = Pb[(np.abs(Pb[:, 0]) < 0.004) & (Pb[:, 1] > 0)]          # the band's front join
        cover = {}
        for nm, dvec in VIEWS5:
            dv = Vector(dvec)
            hit = [jtree.ray_cast(Vector(p) + dv * 0.0003, dv, 0.5)[0] is not None for p in join]
            cover[nm] = round(float(np.mean(hit)), 3) if hit else None
        R["band_join_covered_by_jabot"] = dict(points=len(join), z=[round(float(join[:, 2].min()), 4), round(float(join[:, 2].max()), 4)],
                                               share_by_view=cover)
    # r2: the collar's front opening (between its two front edges, from their foot to their top): what shows there,
    # seen from the front, is sampled on the shirt, body and largest neck; each sample is covered in a view when its ray
    # to the viewer meets the jabot (and, second figure, any worn piece: the jabot, collar, waistcoat or buttons)
    ca = (np.degrees(np.arctan2(cV[:, 0], cV[:, 1] - CY)) + 180) % 360 - 180
    edges = {}
    for sd in (1, -1):
        m = np.sign(cV[:, 0]) == sd
        k = m & (np.abs(ca) < np.abs(ca[m]).min() + 2)
        edges[sd] = (float(np.abs(cV[k, 0]).min()), float(cV[k, 2].min()), float(cV[k, 2].max()))
    xo = min(edges[1][0], edges[-1][0])
    z_lo, z_hi = min(edges[1][1], edges[-1][1]), max(edges[1][2], edges[-1][2])
    if "opening" in OPT:                            # 1.0.0.28: the collar closed at the front; the opening as it was
        xo, z_lo, z_hi = (float(v) for v in OPT["opening"].split(","))   # (half-width m, base, top), to compare
        xo *= MM
    Tbehind = tree(*(lambda VV, FF: (np.vstack(VV), np.vstack(FF)))(
        [sV, bV, nV], [sF, bF + len(sV), nFc + len(sV) + len(bV)]))
    bo_ = bpy.data.objects["HQM_Buttons"]
    worn = [(V, Ft), (cV, cF), (wV, wF), wtris(bo_)]
    WVa, WFa = [], []
    for V_, F_ in worn:
        WFa.append(np.asarray(F_) + sum(len(x) for x in WVa))
        WVa.append(np.asarray(V_))
    Tworn = tree(np.vstack(WVa), np.vstack(WFa))
    pts = []
    for x in np.arange(-xo + 1 * MM, xo - 1 * MM + 1e-9, 2 * MM):
        for z in np.arange(z_lo, z_hi + 1e-9, 2 * MM):
            h = Tbehind.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)), 0.6)
            if h[0] is not None:
                pts.append(h[0])
    oc = {}
    for nm, dvec in VIEWS5:
        dv = Vector(dvec)
        hj = [jtree.ray_cast(p + dv * 0.0003, dv, 0.5)[0] is not None for p in pts]
        ha = [Tworn.ray_cast(p + dv * 0.0003, dv, 0.5)[0] is not None for p in pts]
        oc[nm] = dict(jabot=round(float(np.mean(hj)), 3), any_worn=round(float(np.mean(ha)), 3))
    R["collar_opening_covered"] = dict(points=len(pts), half_width_mm=round(xo / MM, 1), z=[round(z_lo, 4), round(z_hi, 4)],
                                       by_view=oc)
    import mdsew
    torso = np.vstack([bV[(np.abs(bV[:, 0]) < 0.17)], sV[(np.abs(sV[:, 0]) < 0.17)]])
    # visible part: jabot points not behind the waistcoat seen from the front
    Twc = tree(wV, wF)
    vis = np.array([Twc.ray_cast(Vector(p) + Vector((0, 0.0003, 0)), Vector((0, 1, 0)), 0.3)[0] is None for p in Pj])
    hd = mdsew.hull_depth(Pj / MM, torso / MM)
    hang = vis & (Pj[:, 2] < 1.56)
    R["jabot_hull_depth_mm"] = dict(visible_below_1560=dict(n=int(hang.sum()), max=round(float(hd[hang].max()), 2),
                                                            p95=round(float(np.percentile(hd[hang], 95)), 2),
                                                            over_5=int((hd[hang] > 5).sum())),
                                    visible_above_1560=dict(n=int((vis & ~hang).sum()), max=round(float(hd[vis & ~hang].max()), 2) if (vis & ~hang).any() else None))
    # hidden part: between the shirt and the waistcoat's inner face
    Tsh = tree(sV, sF)
    hid = ~vis
    dw, ds = [], []
    for p in Pj[hid]:
        dw.append(Twc.find_nearest(Vector(p))[3])
        ds.append(Tsh.find_nearest(Vector(p))[3])
    dw, ds = np.array(dw) / MM, np.array(ds) / MM
    R["jabot_hidden"] = dict(n=int(hid.sum()), to_waistcoat_mm=dict(min=round(float(dw.min()), 2), p5=round(float(np.percentile(dw, 5)), 2)) if len(dw) else None,
                             to_shirt_mm=dict(min=round(float(ds.min()), 2), p5=round(float(np.percentile(ds, 5)), 2)) if len(ds) else None,
                             z=[round(float(Pj[hid, 2].min()), 4), round(float(Pj[hid, 2].max()), 4)] if hid.any() else None)
    # 5. crossings at rest: each piece, the cravat against each, and the Body mesh joined as the exporter joins it
    objs = {n: bpy.data.objects[n] for n in EXPORT_BODY}
    meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
    own, pairs = ml.crossings(meshes)
    R["crossings_rest"] = dict(own={k: v for k, v in own.items()}, pairs={f"{a} x {b}": v for (a, b), v in pairs.items()})
    for nm, nmesh in (("HQM_Cravat", NAME), ("old", OLD)):
        if bpy.data.objects.get(nmesh) is None:
            continue
        cs = []
        for n in EXPORT_BODY:
            src = bpy.data.objects[nmesh if n == NAME else n]
            c = src.copy()
            c.data = src.data.copy()
            bpy.context.scene.collection.objects.link(c)
            cs.append(c)
        for o in bpy.context.view_layer.objects:
            o.select_set(o in cs)
        bpy.context.view_layer.objects.active = cs[0]
        bpy.ops.object.join()
        j = bpy.context.view_layer.objects.active
        jo, _ = ml.crossings({"Body": ml.world_mesh(j, True)})
        R.setdefault("crossings_joined_body", {})[nm] = jo["Body"]
        bpy.data.objects.remove(j, do_unlink=True)
    # cravat region pairs in its own crossings
    T = tree(V, Ft)
    key = [(round(v[0], 6), round(v[1], 6), round(v[2], 6)) for v in V]
    sets = [{key[i] for i in f} for f in Ft]
    rp = {}
    for p_, q_ in T.overlap(T):
        if p_ < q_ and not (sets[p_] & sets[q_]):
            k = "-".join(str(x) for x in sorted((int(tri_reg[p_]), int(tri_reg[q_]))))
            rp[k] = rp.get(k, 0) + 1
    R["cravat_self_by_region"] = rp
    (out_dir / "measure.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf-8")
    for k in ("triangles", "band_gap_to_collar_mm", "band_cover", "collar_seen_total", "jaw", "jabot_centre_x_mm",
              "band_join_covered_by_jabot", "collar_opening_covered", "jabot_hull_depth_mm", "jabot_hidden", "crossings_rest", "crossings_joined_body",
              "cravat_self_by_region", "band_heights"):
        say(k, json.dumps(R.get(k), default=float)[:900])
    say("wrote", out_dir / "measure.json")


def band_poses():
    """The band (region 40) alone against the collar, the waistcoat and the shirt in every loop frame of both rigs'
    sets (anim_poses.loop_files, 8 frames each, as tools/check_harlequin_m_poses.py samples them): per frame the
    crossing pairs and the deepest band vertex behind the other surface (mm). Writes EVID/band-poses-<tag>.json."""
    from mathutils import Quaternion
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    tag = OPT.get("tag", "r2")
    rig = bpy.data.objects["Armature"]
    cr = bpy.data.objects[NAME]
    reg = [d.value for d in cr.data.attributes["HQM_Region"].data]

    def ev(o):
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        V = [o.matrix_world @ v.co for v in m.vertices]
        T = [tuple(t.vertices) for t in m.loop_triangles]
        P = [t.polygon_index for t in m.loop_triangles]
        e.to_mesh_clear()
        return V, T, P

    def set_pose(moves):
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if moves:
            anim_poses.apply(rig, moves)
        bpy.context.view_layer.update()

    rig.data.pose_position = "POSE"
    skel = anim_poses.Skeleton("HUM_M")
    frames = [("rest", None)]
    for _label, tg, rg, path in anim_poses.loop_files("HUM_M"):
        an = anim_poses.Animation(path)
        for k in range(8):
            t = an.length * k / 8
            frames.append((f"{rg}:{tg}-{t:.2f}", anim_poses.world_deltas(skel, an, t)))
    out, where = {}, {}
    set_pose(None)
    R0, _, _ = ev(cr)
    try:
        for name, moves in frames:
            set_pose(moves)
            V, T, P = ev(cr)
            bt = [t for t, p in zip(T, P) if reg[p] == REGION_BAND]
            tb = BVHTree.FromPolygons(V, bt, all_triangles=True)
            row = {}
            for other in ("HQM_Collar", "HQM_Waistcoat", "HQM_Shirt"):
                if bpy.data.objects.get(other) is None:
                    row[other[4:]] = [0, 0.0]
                    continue
                oV, oT, _ = ev(bpy.data.objects[other])
                to = BVHTree.FromPolygons(oV, oT, all_triangles=True)
                pr = tb.overlap(to)
                deep = 0.0
                for a, b in pr:
                    for i in bt[a]:
                        q, nrm, _, _ = to.find_nearest(V[i], 0.006)
                        if q is not None:
                            deep = max(deep, -(V[i] - q).dot(nrm))
                    for i in oT[b]:                    # and the other's vertices behind the band
                        q, nrm, _, _ = tb.find_nearest(oV[i], 0.006)
                        if q is not None:
                            deep = max(deep, -(oV[i] - q).dot(nrm))
                row[other[4:]] = [len(pr), round(deep / MM, 2)]
                for a, _ in pr:                        # where on the band (rest azimuth to 10 degrees, height to 2 mm)
                    c = sum((R0[i] for i in bt[a]), Vector()) / 3
                    key = f"{other[4:]} az{round(math.degrees(math.atan2(c.x, c.y - CY)) % 360 / 10) * 10} z{round(c.z * 500) * 2}"
                    where[key] = where.get(key, 0) + 1
            out[name] = row
    finally:
        set_pose(None)
    path = EVID / f"band-poses-{tag}.json"
    path.write_text(json.dumps(dict(frames=out, where=where), indent=1), encoding="utf-8")
    summ = {}
    for other in ("Collar", "Waistcoat", "Shirt"):
        hit = {n: r[other] for n, r in out.items() if r[other][0]}
        summ[other] = dict(frames_hit=len(hit), of=len(out), worst_mm=max([v[1] for v in hit.values()], default=0.0),
                           frames={n: v for n, v in sorted(hit.items(), key=lambda e: -e[1][1])[:12]})
    say("band_poses", json.dumps(summ))
    say("band_poses_where", json.dumps(dict(sorted(where.items(), key=lambda e: -e[1])[:20])))
    say("wrote", path)


def neck_gap(collect=False):
    """r2, the collar under the band removed: does anything open at the neck? In rest and every loop frame of both rigs,
    rays from 37 views (every 30 degrees round at 0, 30 and 60 degrees up, and straight down) to the centre of every
    face of the whole collar, posed. Each ray's first hit is sorted: worn (a garment's outside, the visible body), the
    collar, or open: the inside of a garment (its back face), a masked body region (not drawn in game) or nothing. Run
    twice, with the whole collar bound as it was and with HQM_Collar as cut; a ray that met something worn or the
    collar before and meets an opening after is a gap. No heads (they are not posed here): a ray from above into the
    neck counts, which is stricter than the game. Writes EVID/neck-gap-<tag>.json. With collect, returns instead the
    whole collar's faces any of those rays meets first in any frame (the build keeps them)."""
    from mathutils import Quaternion
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    tag = OPT.get("tag", "r2")
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
    whole = bpy.data.objects[COLLAR_SRC]
    bound = whole.copy()
    bound.data = whole.data.copy()
    bpy.context.scene.collection.objects.link(bound)
    bound.hide_set(False)
    mod = bound.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    _, _, Fmask = visible_body_tris(body)
    masked = {tuple(sorted(f)) for f in Fmask.tolist()}

    def ev(o):
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        V = np.array([tuple(o.matrix_world @ v.co) for v in m.vertices])
        T = np.array([tuple(t.vertices) for t in m.loop_triangles], dtype=int)
        P = [t.polygon_index for t in m.loop_triangles]
        e.to_mesh_clear()
        return V, T, P

    def set_pose(moves):
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if moves:
            anim_poses.apply(rig, moves)
        bpy.context.view_layer.update()

    dirs = [np.array([0.0, 0.0, 1.0])] + [np.array([math.sin(math.radians(a)) * math.cos(math.radians(e)),
                                                    math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))])
                                          for e in (0, 30, 60) for a in range(0, 360, 30)]
    rig.data.pose_position = "POSE"
    skel = anim_poses.Skeleton("HUM_M")
    frames = [("rest", None)]
    for _label, tg, rg, path in anim_poses.loop_files("HUM_M"):
        an = anim_poses.Animation(path)
        for k in range(8):
            t = an.length * k / 8
            frames.append((f"{rg}:{tg}-{t:.2f}", anim_poses.world_deltas(skel, an, t)))
    worn = [n for n in (NAME, "HQM_Waistcoat", "HQM_Shirt", "HQM_Buttons") if bpy.data.objects.get(n)]
    out, where = {}, {}
    hit_faces = set()
    try:
        for name, moves in frames:
            set_pose(moves)
            parts = {n: ev(bpy.data.objects[n])[:2] for n in worn}
            BV, BT, _ = ev(body)
            mk = np.array([tuple(sorted(f)) in masked for f in BT.tolist()])
            WV, WT, WP = ev(bound)
            CV, CT, _ = ev(bpy.data.objects[COLLAR]) if bpy.data.objects.get(COLLAR) and not collect else (np.zeros((0, 3)), np.zeros((0, 3), int), [])

            def scene(collar_V, collar_T, collar_P=None):
                VV, FF, cat, src = [], [], [], []
                for nm, (V_, T_) in list(parts.items()) + [("body", (BV, BT)), ("collar", (collar_V, collar_T))]:
                    if not len(T_):
                        continue
                    FF.append(T_ + sum(len(x) for x in VV))
                    VV.append(V_)
                    if nm == "body":
                        cat += ["masked" if m_ else "body" for m_ in mk]
                    else:
                        cat += [nm] * len(T_)
                    src += list(collar_P) if (nm == "collar" and collar_P is not None) else [-1] * len(T_)
                V_ = np.vstack(VV)
                F_ = np.vstack(FF)
                return BVHTree.FromPolygons([Vector(v) for v in V_], F_.tolist(), all_triangles=True), (cat, src)

            def first(Tr, cs, o, d, rec=False):
                cat, src = cs
                h = Tr.ray_cast(o, d, 1.0)
                if h[0] is None:
                    return "open:nothing"
                c = cat[h[2]]
                if rec and c == "collar" and h[1].dot(d) <= 0:
                    hit_faces.add(src[h[2]])
                if c in ("masked",):
                    return "open:masked body"
                if c != "body" and h[1].dot(d) > 0:     # the hit face faces away from the viewer: its inside
                    return f"open:inside {c}"
                return c
            Tb, cb = scene(WV, WT, WP)
            Ta, ca = scene(CV, CT)
            targets = np.array([WV[t].mean(0) for t in WT])
            gaps, seen_before = 0, 0
            for d in dirs:
                dv = Vector(d)
                for p in targets:
                    o = Vector(p + d * 0.5)
                    b = first(Tb, cb, o, -dv, rec=collect)
                    if b.startswith("open") or collect:
                        continue
                    seen_before += b == "collar"
                    a_ = first(Ta, ca, o, -dv)
                    if a_.startswith("open"):
                        gaps += 1
                        az = round(math.degrees(math.atan2(p[0], p[1] - CY)) % 360 / 10) * 10
                        key = f"{a_} az{az} z{round(p[2] * 500) * 2} view_el{round(math.degrees(math.asin(min(1, d[2]))))}"
                        where[key] = where.get(key, 0) + 1
            out[name] = dict(gaps=gaps, collar_seen_before=seen_before)
    finally:
        set_pose(None)
        bpy.data.objects.remove(bound, do_unlink=True)
    if collect:
        return hit_faces
    path = EVID / f"neck-gap-{tag}.json"
    path.write_text(json.dumps(dict(frames=out, where=where), indent=1), encoding="utf-8")
    hit = {n: r["gaps"] for n, r in out.items() if r["gaps"]}
    say("neck_gap", json.dumps(dict(frames_with_gaps=len(hit), of=len(out), rays=sum(hit.values()),
                                    worst=sorted(hit.items(), key=lambda e: -e[1])[:10])))
    say("neck_gap_where", json.dumps(dict(sorted(where.items(), key=lambda e: -e[1])[:25])))
    say("wrote", path)


if __name__ == "__main__":
    {"build": build, "measure": measure, "bandposes": band_poses, "neckgap": neck_gap}[MODE]()
