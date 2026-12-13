"""Tangerine Tide tee, clay stage (MD pass 1): the accepted Marvelous Designer drape v6c (drape-v6c-1200.obj) brought into
the tee's own copy of the workbench as TT_Tee, with thickness, turned edges, seam grooves and a game density. No
skinning, UVs, textures or export.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-tee.blend --python-exit-code 1
      --python tools/import_tangerine_tide_md_tee.py -- [--save] [stop=remesh|outer]

Refuses to save any file but reference/game/workbench/tangerine-tide-tee.blend (another agent writes the main
workbench; the orchestrator merges TT_Tee into it).

How the drape becomes the mesh (everything about the tee lives in the one object TT_Tee):
1. Remesh in the pattern. MD writes each drape vertex's flat place as its UV; render_tangerine_tide_md_tee.fit_uv maps
   it onto the drafted outline in tee.json (mm), so each piece is a map flat -> 3D. TT_Tee is triangulated in that flat
   space (Blender's constrained Delaunay) and every vertex mapped onto the drape: an even lattice (H, grain-true rows),
   the drafted edges sampled at an even 3D spacing, the seams sampled once and shared by both pieces (welded), and a
   row GROOVE_HALF inside each seam on both sides (the groove's shoulders). Where the drape is curved more than the
   lattice follows (TOL), its own vertices are added. One half is triangulated (her right: front and back flat x of
   the side that maps to her right, sleeve_R) and mirrored in the pattern for her left, so the two halves have the
   same topology; each vertex takes its 3D place from its own side of the drape (the drape is not mirror-symmetric
   within 1 mm, so the positions are not mirrored: see the log's left_right).
2. Seams: the seam lines are edge loops; the line is pressed GROOVE_D into the outer face only (eased to nothing over
   GROOVE_EASE at the hem, the neck and the sleeve hems), its shoulders stay on the drape.
3. Under the waistband (TT_SkirtBand): the outer face must lie BAND_GAP inside the band's inner face; where it does not,
   that zone is pressed in (full to z 118.5, nothing by 119.5) and the move is logged.
4. Thickness inward (T_TEE), the outer face the drape itself; thinner where the skin is close (inner face KEEP off the
   skin); every open edge (V and back neck, both sleeve hems, the body hem) closed in one half-round turned edge,
   mitred at the V's point so the point stays sharp.

Attributes: TT_Piece (face: 1 front, 2 back, 3 sleeve_L, 4 sleeve_R), TT_Side (face: 0 outer, 1 inner, 2 turned edge),
UV layer "pattern" (per face corner: the piece's drafted pattern coordinates in tee.json, mm / 1000, each piece in its
own frame; with TT_Piece it locates every point on the pattern, e.g. the painted neck band's polylines), TT_SeamLine
(point, INT: the seam id of an outer seam-line vertex, 0 elsewhere), edges on the seams marked as UV seams.
Numbers: [brief] the orchestrator's brief; [pattern] tee.json / tee-construction.md; [mine] this script's own choice.
Axes: Blender metres, +x her left (the rig's _L side), +y front, z up; heights in cm above the sole.
Writes projects/tangerine-tide-clothes/review/tee-build.json; the measurements are tools/measure_tangerine_tide_tee.py's.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform, delaunay_2d_cdt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import render_tangerine_tide_md_tee as rt  # noqa: E402  (fit_uv, NAMES)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
SAVE = "--save" in ARGS
DRAPE = ROOT / "reference/game/tangerine-tide/md/tee/drape-v6c-1200.obj"
PAT = ROOT / "projects/tangerine-tide/pattern/tee.json"
LOG = ROOT / "projects/tangerine-tide-clothes/review/tee-build.json"
BLEND_OK = "tangerine-tide-tee.blend"
COLL, MAT = "TT_ClothesItem", "TT_Tee"
MM = 0.001
SOLE = -0.00676                      # workbench sole, world z [pattern tee-measurements.json]
C0 = (0.0, -0.010)                   # the torso's axis (x, y), m [render_tangerine_tide_md_tee.py YC]
PIECE_ID = {"front": 1, "back": 2, "sleeve_L": 3, "sleeve_R": 4}

H = float(OPT.get("h", 11.0))        # mm: the lattice's spacing (equilateral triangles) [mine]
H_SEAM = 5.0                         # mm: seam samples, 3D arc [mine]
H_EDGE = 5.5                         # mm: open-edge samples (hem, V, neck, sleeve hems) [mine]
TOL = float(OPT.get("tol", 0.40))    # mm: drape vertex off the remeshed surface (along its normal) that adds it [mine]
MAX_TRI = int(OPT.get("max_tri", 15000))   # outer triangles, both halves: refinement stops here [mine]
GROOVE_D, GROOVE_HALF = 0.18 * MM, 1.2     # seam groove depth [pass 2 brief 0.15-0.2], half width in mm [mine]
GROOVE_ROW = 0.33                    # the groove's shoulder rows go down by this share of its depth: a soft V [mine]
GROOVE_EASE = 6.0                    # mm along the seam from an open edge over which the groove fades in [mine]
GROOVE_JUNC = (10.0, 16.0)           # mm from a junction of 3+ seams: no groove before the first, full after the second
                                     # [pass 2 brief: fading out 10 mm before the junction; the 6 mm ease mine]
MIN_SPACING = float(OPT.get("min_sp", 3.0))                   # mm: no inserted point nearer another than this (slivers made nicks) [mine]
JUNC_CLEAR = 9.0                     # mm: no groove rows this near a junction of 3+ seams [mine; the groove is 0 there]
HEM_Z = 116.9                        # cm: the turned hem, 10 mm inside the waistband [pass 2 brief]
SEAM_FIT = (3.0, 12.0, 8.0)          # mm: the seam's two sides fitted from 3 to 12 across, within 8 along [mine]
SEAM_RELAX_R = 10.0                  # mm across over which a seam's step between its sides is shared out [mine]
JUNC_R = 14.0                        # mm round a junction of 3+ seams relaxed (the drape's pucker) [mine]
RELAX_CAP = float(OPT.get("relax_cap", 1.5)) * MM                 # the most any relaxation moves a vertex [pass 2 brief: within about 1.5 mm]
ZONE_CAP = 0.6 * MM                  # the lower back's and belly's relaxation: at most this [mine]
RELAX_ITERS = int(OPT.get("relax_iters", 24))   # Taubin steps (12 pairs) [mine]
T_TEE = 2.0 * MM                     # outer + inner, total [brief]
KEEP = 0.7 * MM                      # the inner face at least this off the true skin [brief]
T_MIN = 1.5 * MM                     # thinnest the cloth may be, where the skin is close [pass 2 brief]
T_MIN_BAND = T_MIN                   # the same under the waistband [pass 2 brief: do not thin below 1.5 mm]
PRESS_ALLOW = 0.5 * MM               # the press's smoothing may move a vertex this much past its own need [mine]
EXTRA_STEP = 0.25 * MM               # after the first press, the face checks move a vertex at most this much a round [mine]
LIP = 4                              # steps in each half-round turned edge
BAND_GAP = 0.3 * MM                  # least gap, tee outer face to the band's inner face [brief]
BAND_AIM = 0.5 * MM                  # what a press aims for [mine]
BAND_FLOOR = 0.35 * MM               # the least it aims for where the room is short (a margin over BAND_GAP) [mine]
PRESS_Z = (118.5, 119.5)             # cm: the press full up to the first, nothing above the second [brief]

log = {"about": __doc__.split("\n\n")[0], "drape": str(DRAPE.relative_to(ROOT)), "choices_mine": dict(
    lattice_mm=H, seam_samples_mm=H_SEAM, edge_samples_mm=H_EDGE, refine_tol_mm=TOL, max_outer_triangles=MAX_TRI,
    groove_half_width_mm=GROOVE_HALF, groove_ease_mm=GROOVE_EASE, t_min_mm=T_MIN / MM, t_min_under_band_mm=T_MIN_BAND / MM, band_aim_mm=BAND_AIM / MM,
    band_floor_mm=BAND_FLOOR / MM, press_allow_mm=PRESS_ALLOW / MM, extra_step_mm=EXTRA_STEP / MM)}


def out(*a):
    print("OUT", *a, flush=True)


def zcm(z):
    return (z - SOLE) * 100


def zw(cm):
    return SOLE + cm / 100


assert Path(bpy.data.filepath).name == BLEND_OK, f"run on {BLEND_OK}, not {bpy.data.filepath}"


def save(step):
    if SAVE:
        assert Path(bpy.data.filepath).name == BLEND_OK
        bpy.ops.wm.save_mainfile()
        out("saved after", step, bpy.data.filepath)


# ============================================================================================ scene, body
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BF = [tuple(p.vertices) for p in body.data.polygons]
BT = BVHTree.FromPolygons(BV, BF)
for nm in ("TT_Tee", "TT_TeeNeckBand", "TT_TeeHemBand"):
    o = bpy.data.objects.get(nm)
    if o is not None:
        bpy.data.objects.remove(o, do_unlink=True)
        out("removed old", nm)

# the skirt as it is now in the main workbench (read only: appended, never saved there) [pass 2 brief]
MAIN = ROOT / "reference/game/workbench/tangerine-tide.blend"
SKIRT_PARTS = ["TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops", "TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2"]
if "keep_skirt" not in ARGS:
    import time
    for attempt in range(6):
        try:
            with bpy.data.libraries.load(str(MAIN), link=False) as (src, dst):
                names = [n for n in SKIRT_PARTS if n in src.objects]
            break
        except Exception as e:                    # another agent may be saving it: wait and retry
            out("main workbench not readable yet:", e)
            time.sleep(20)
    else:
        raise SystemExit("could not read the main workbench")
    homes = {}
    for nm in names:
        o = bpy.data.objects.get(nm)
        if o is not None:
            homes[nm] = [c.name for c in o.users_collection]
            me_old = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if me_old.users == 0:
                bpy.data.meshes.remove(me_old)
    with bpy.data.libraries.load(str(MAIN), link=False) as (src, dst):
        dst.objects = list(names)
    for o in dst.objects:
        for cn in homes.get(o.name, ["TT_ClothesItem"]):
            bpy.data.collections[cn].objects.link(o) if cn in bpy.data.collections else bpy.context.scene.collection.objects.link(o)
    rig0 = bpy.data.objects["Armature"]
    extra_rigs = set()
    for o in dst.objects:                        # point them at this file's own rig, not the copy that came along
        if o.parent is not None and o.parent is not rig0:
            extra_rigs.add(o.parent)
            mw = o.matrix_world.copy()
            o.parent = rig0
            o.matrix_world = mw
        for m in o.modifiers:
            if m.type == "ARMATURE" and m.object is not None and m.object is not rig0:
                extra_rigs.add(m.object)
                m.object = rig0
    for r_ in extra_rigs:
        if r_.name != "Armature" and r_.users_collection == ():
            arm = r_.data
            bpy.data.objects.remove(r_, do_unlink=True)
            if arm.users == 0:
                bpy.data.armatures.remove(arm)
    bpy.context.view_layer.update()
    log["skirt_from"] = dict(file=str(MAIN.relative_to(ROOT)), modified=__import__("time").ctime(MAIN.stat().st_mtime), parts=names)
    out("skirt appended fresh from the main workbench:", names, log["skirt_from"]["modified"])

# ============================================================================================ 1. the drape as maps
pat = json.loads(PAT.read_text())
PCS = {p["name"]: p for p in pat["pieces"]}
OUTL = {n: np.array(p["points"], float)[:, :2] for n, p in PCS.items()}
V, pieces, UV = mdlib.read_obj(str(DRAPE), uv=True)
PD = {}
for mdname, faces in pieces:
    if mdname.startswith("Hold"):                  # the hem holders: simulation aids, not the tee [tee-drape-v1.json]
        continue
    name = rt.NAMES[mdname]
    used = sorted({i for f in faces for i in f})
    idx = {v: j for j, v in enumerate(used)}
    tris = []
    for f in faces:
        g = [idx[i] for i in f]
        tris += [(g[0], g[k], g[k + 1]) for k in range(1, len(g) - 1)]
    ec = defaultdict(int)
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            ec[(min(a, b), max(a, b))] += 1
    bnd = sorted({v for e, c in ec.items() if c == 1 for v in e})
    Fl, res_mean, res_max, choice = rt.fit_uv(UV[used], bnd, OUTL[name])
    P3 = [Vector(p) for p in V[used]]
    F2 = [Vector((p[0], p[1], 0.0)) for p in Fl]
    PD[name] = dict(P3=P3, F2=F2, Fl=Fl, T=tris, bf=BVHTree.FromPolygons(F2, tris), b3=BVHTree.FromPolygons(P3, tris),
                    fit=(round(res_mean, 3), round(res_max, 2), choice))
log["drape_in"] = {n: dict(triangles=len(d["T"]), vertices=len(d["P3"]), uv_fit_mean_max_mm=d["fit"][:2]) for n, d in PD.items()}
log["drape_in"]["total_triangles"] = sum(len(d["T"]) for d in PD.values())
out("drape:", {n: len(d["T"]) for n, d in PD.items()}, "triangles")

UNIT_PIECE = {"front": ("front", "front"), "back": ("back", "back"), "sleeve": ("sleeve_R", "sleeve_L")}   # (R, L)


def piece_of(pc, side):
    """A unit's piece on a side: front and back are one piece, the sleeves two."""
    return {"sleeve_R": ("sleeve_R", "sleeve_L")}.get(pc, (pc, pc))[0 if side == "R" else 1]


def mir(q):
    return (-q[0], q[1])


def to3d(pc, q):
    """Pattern point q (mm, the piece's own frame) -> the drape's 3D point (m)."""
    d = PD[pc]
    loc, _, fi, _ = d["bf"].find_nearest(Vector((q[0], q[1], 0.0)))
    t = d["T"][fi]
    return barycentric_transform(loc, d["F2"][t[0]], d["F2"][t[1]], d["F2"][t[2]], d["P3"][t[0]], d["P3"][t[1]], d["P3"][t[2]])


def to_flat(pc, P):
    """3D point near piece pc -> its pattern coordinates (mm) and the distance to the piece (m)."""
    d = PD[pc]
    loc, _, fi, dist = d["b3"].find_nearest(P)
    t = d["T"][fi]
    q = barycentric_transform(loc, d["P3"][t[0]], d["P3"][t[1]], d["P3"][t[2]], d["F2"][t[0]], d["F2"][t[1]], d["F2"][t[2]])
    return (q.x, q.y), dist


_EDGE_BVH = {}


def to_flat_near(pc, P, poly, reach=12.0):
    """to_flat restricted to the piece's triangles within `reach` mm (in the pattern) of the flat polyline `poly`: a
    seam point lies on both pieces' triangles, and on a piece sewn to itself (a sleeve's underarm) on both its edges."""
    key = (pc, poly.tobytes())
    if key not in _EDGE_BVH:
        d = PD[pc]
        cen = np.array([(d["Fl"][t[0]] + d["Fl"][t[1]] + d["Fl"][t[2]]) / 3 for t in d["T"]])
        Dn = densify(poly, 2.0)
        near = np.zeros(len(cen), bool)
        for c0 in range(0, len(cen), 2000):
            dd = np.sqrt(((cen[c0:c0 + 2000, None, :] - Dn[None]) ** 2).sum(2)).min(1)
            near[c0:c0 + 2000] = dd < reach
        sel = [d["T"][k] for k in np.flatnonzero(near)]
        _EDGE_BVH[key] = (BVHTree.FromPolygons(d["P3"], sel), sel)
    bvh, sel = _EDGE_BVH[key]
    d = PD[pc]
    loc, _, fi, dist = bvh.find_nearest(P)
    t = sel[fi]
    q = barycentric_transform(loc, d["P3"][t[0]], d["P3"][t[1]], d["P3"][t[2]], d["F2"][t[0]], d["F2"][t[1]], d["F2"][t[2]])
    return (q.x, q.y), dist


def M(pc, side, q):
    """Unit flat q (her-right frame) -> 3D on the given side."""
    return to3d(piece_of(pc, side), q if side == "R" else mir(q))


# which flat side of each piece is her right: front flat +x -> body -x [measured below], back flat -x, sleeve_R all
FRONT_R_SIGN = 1 if to3d("front", (150.0, 200.0)).x < 0 else -1
BACK_R_SIGN = 1 if to3d("back", (150.0, 200.0)).x < 0 else -1
assert FRONT_R_SIGN == 1 and BACK_R_SIGN == -1, (FRONT_R_SIGN, BACK_R_SIGN)
assert to3d("sleeve_R", (0.0, 70.0)).x < 0 < to3d("sleeve_L", (0.0, 70.0)).x


# ============================================================================================ 2. the pattern's edges
def walk(pc, i, j):
    idx, k = [], i
    while True:
        idx.append(k)
        if k == j:
            break
        k = (k + 1) % len(OUTL[pc])
    return idx


def edge_poly(pc, name):
    P = OUTL[pc][walk(pc, *PCS[pc]["edges"][name])]
    keep = [0] + [k for k in range(1, len(P)) if np.linalg.norm(P[k] - P[k - 1]) > 1e-6]
    return P[keep]


def cut_hem(pc):
    """The body hem raised in the pattern until the drape stands at HEM_Z there: each side seam cut where it reaches
    HEM_Z, its lower points moved onto the cut, and each hem point moved straight up the grain (its x rescaled between
    the two new ends) to where the drape reaches HEM_Z. A straight trim of the drafted tee, about 10 mm."""
    P = OUTL[pc]
    E = PCS[pc]["edges"]
    i, j = E["hem"]
    before = next(nm for nm, (a, b) in E.items() if b == i)
    after = next(nm for nm, (a, b) in E.items() if a == j)

    def crossing(idx):
        D = densify(P[idx], 0.5)
        z = [zcm(to3d(pc, tuple(q)).z) for q in D]
        for k in range(1, len(D)):
            if z[k - 1] < HEM_Z <= z[k]:
                t = (HEM_Z - z[k - 1]) / (z[k] - z[k - 1])
                c = D[k - 1] + t * (D[k] - D[k - 1])
                low = [m for m in idx if zcm(to3d(pc, tuple(P[m])).z) < HEM_Z]
                return c, low
        raise AssertionError((pc, "side seam never reaches", HEM_Z))
    ci, low_b = crossing(walk(pc, *E[before])[::-1])
    cj, low_a = crossing(walk(pc, *E[after]))
    Q = P.copy()
    hem = walk(pc, i, j)
    xi, xj = P[i][0], P[j][0]
    moved = []
    for k in hem:
        t = (P[k][0] - xi) / (xj - xi)
        x = ci[0] + t * (cj[0] - ci[0])
        lo, hi = P[k][1] - 5.0, P[k][1] + 40.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if zcm(to3d(pc, (x, mid)).z) < HEM_Z:
                lo = mid
            else:
                hi = mid
        Q[k] = (x, (lo + hi) / 2)
        moved.append(Q[k][1] - P[k][1])
    for k in low_b:
        Q[k] = ci
    for k in low_a:
        Q[k] = cj
    Q[i], Q[j] = ci, cj
    OUTL[pc] = Q
    return float(np.median(moved)), float(np.min(moved)), float(np.max(moved))


def centre_hem_y(pc):
    hem = OUTL[pc][walk(pc, *PCS[pc]["edges"]["hem"])]
    o = np.argsort(hem[:, 0])
    return float(np.interp(0.0, hem[o, 0], hem[o, 1]))




def split_at_x0(Q, keep):
    """The part of polyline Q with sign(x) == keep (+1 / -1), the point at x = 0 interpolated."""
    out_ = []
    for a, b in zip(Q[:-1], Q[1:]):
        if keep * a[0] >= -1e-9:
            out_.append(a)
        if (a[0] * b[0] < 0) and abs(a[0]) > 1e-9 and abs(b[0]) > 1e-9:
            s = a[0] / (a[0] - b[0])
            out_.append(a + s * (b - a))
    if keep * Q[-1][0] >= -1e-9:
        out_.append(Q[-1])
    R = [out_[0]]
    for p in out_[1:]:
        if np.linalg.norm(p - R[-1]) > 1e-6:
            R.append(p)
    R = np.array(R)
    R[np.abs(R[:, 0]) < 1e-6, 0] = 0.0
    return R


def densify(Q, step=0.5):
    out_ = [Q[0]]
    for a, b in zip(Q[:-1], Q[1:]):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        for k in range(1, n + 1):
            out_.append(a + (b - a) * k / n)
    return np.array(out_)


def sample_even(pc, Q, h):
    """Points along flat polyline Q (her-right frame of unit piece pc) at an even 3D spacing near h (her right's drape);
    both ends kept."""
    Dn = densify(Q)
    P = [M(pc, "R", q) for q in Dn]
    L = np.concatenate([[0.0], np.cumsum([(P[k + 1] - P[k]).length / MM for k in range(len(P) - 1)])])
    n = max(1, int(round(L[-1] / h)))
    s = np.linspace(0, L[-1], n + 1)
    return np.stack([np.interp(s, L, Dn[:, 0]), np.interp(s, L, Dn[:, 1])], 1), float(L[-1])


HEM_CUT = {pc: cut_hem(pc) for pc in ("front", "back")}
HEM_UP = {pc: centre_hem_y(pc) for pc in ("front", "back")}
log["hem_cut_flat_mm_median_min_max"] = {pc: [round(x, 2) for x in v] for pc, v in HEM_CUT.items()}
out("hem raised in the pattern by (median, min, max mm)", log["hem_cut_flat_mm_median_min_max"])


# her right's units: (piece, [segments in the outline's own order]); a segment is (kind, name, flat polyline)
fh = split_at_x0(edge_poly("front", "hem"), +1)
bh = split_at_x0(edge_poly("back", "hem"), -1)
bn = split_at_x0(edge_poly("back", "neck"), -1)
V_PT = edge_poly("front", "v_R")[-1]
CB_TOP = bn[0]
assert abs(V_PT[0]) < 1e-6 and abs(CB_TOP[0]) < 1e-6, (V_PT, CB_TOP)
ROW = H * math.sqrt(3) / 2


def mirror_line(y0, y1):
    ys = [y for y in np.arange(ROW, max(y0, y1), ROW) if min(y0, y1) + 0.45 * ROW < y < max(y0, y1) - 0.45 * ROW]
    ys = [min(y0, y1)] + ys + [max(y0, y1)]
    if y0 > y1:
        ys = ys[::-1]
    return np.array([[0.0, y] for y in ys])


UNITS = {
    "front": ("front", [("open", "front_hem", fh), ("seam", "side_lower_R", None), ("seam", "side_upper_R", None),
                        ("seam", "armhole_R", None), ("seam", "shoulder_R", None), ("open", "v_R", edge_poly("front", "v_R")),
                        ("mirror", "cf", mirror_line(V_PT[1], HEM_UP["front"]))]),
    "back": ("back", [("mirror", "cb", mirror_line(HEM_UP["back"], CB_TOP[1])), ("open", "back_neck", bn), ("seam", "shoulder_R", None),
                      ("seam", "armhole_R", None), ("seam", "side_upper_R", None), ("seam", "side_lower_R", None),
                      ("open", "back_hem", bh)]),
    "sleeve": ("sleeve_R", [("open", "sleeve_hem", edge_poly("sleeve_R", "hem")), ("seam", "underarm_back", None),
                            ("seam", "cap_back", None), ("seam", "cap_front", None), ("seam", "underarm_front", None)]),
}
# the seams on her right: (id, A piece and its edges, B piece and its edges, each in its own outline order)
SEAMS = [("side", "front", ["side_lower_R", "side_upper_R"], "back", ["side_upper_R", "side_lower_R"]),
         ("shoulder", "front", ["shoulder_R"], "back", ["shoulder_R"]),
         ("armhole_front", "front", ["armhole_R"], "sleeve_R", ["cap_front"]),
         ("armhole_back", "back", ["armhole_R"], "sleeve_R", ["cap_back"]),
         ("sleeve", "sleeve_R", ["underarm_front"], "sleeve_R", ["underarm_back"])]
SEAM_NUM = {s[0]: k + 1 for k, s in enumerate(SEAMS)}           # TT_SeamLine: her right 1..5, her left 6..10
OPEN_ENDS = {"side": "start", "shoulder": "end", "sleeve": "end"}  # which end of each seam (A's order) is at an open edge
for un, (pc, segs) in UNITS.items():
    for k, (kind, nm, Q) in enumerate(segs):
        if kind == "seam":
            segs[k] = (kind, nm, edge_poly(pc, nm))
# the sleeves: sleeve_L's outline is sleeve_R's mirrored (x -> -x) edge for edge [checked]
for nm in ("hem", "cap_front", "cap_back", "underarm_front", "underarm_back"):
    a, b = edge_poly("sleeve_R", nm), edge_poly("sleeve_L", nm)
    if len(a) == len(b):
        dd = np.abs(a * [-1, 1] - b).max() if np.abs(a * [-1, 1] - b).max() < np.abs(a * [-1, 1] - b[::-1]).max() else \
            np.abs(a * [-1, 1] - b[::-1]).max()
        assert dd < 1e-3, (nm, dd)

# ---- junctions: every segment end, clustered in 3D (both pieces of a seam, the side notch, the underarm's four corners)
corners = []                                     # (unit, seg index, 'start'/'end', flat)
for un, (pc, segs) in UNITS.items():
    for k, (kind, nm, Q) in enumerate(segs):
        corners.append((un, k, "start", Q[0]))
        corners.append((un, k, "end", Q[-1]))
cl = []                                          # [ [3D R, members] ]
for c in corners:
    pc = UNITS[c[0]][0]
    P = M(pc, "R", c[3])
    for g in cl:
        if (g[0] - P).length < 0.004:
            g[1].append(c)
            break
    else:
        cl.append([P, [c]])
JUNC = {}                                        # (unit, seg, end) -> junction id
for gi, (P, mem) in enumerate(cl):
    for c in mem:
        JUNC[(c[0], c[1], c[2])] = gi
log["junctions"] = len(cl)
SEG_SID = {}
for sid_, pa_, ea_, pb_, eb_ in SEAMS:
    for nm_ in ea_:
        SEG_SID[(pa_, nm_)] = sid_
    for nm_ in eb_:
        SEG_SID[(pb_, nm_)] = sid_
J3 = [P for P, mem in cl if len({SEG_SID.get((UNITS[c[0]][0], UNITS[c[0]][1][c[1]][1])) for c in mem} - {None}) >= 3]
out("junctions of 3+ seams (her right):", len(J3))
out("junctions:", len(cl), "sizes", sorted(len(g[1]) for g in cl))
J_SHARED = set()                                 # junctions on the centre line: one vertex for both halves
for gi, (P, mem) in enumerate(cl):
    if all(abs(c[3][0]) < 1e-6 and UNITS[c[0]][0] in ("front", "back") for c in mem):
        J_SHARED.add(gi)


def jkey(gi, side):
    return ("J", gi) if gi in J_SHARED else ("J", gi, side)


# ---- the global vertices on the unit boundaries: key -> 3D per side; per (unit, side) the flat of each boundary point
P3 = {}                                          # key -> Vector (keys carry the side, apart from the centre line's)
FLAT_OVR = {}                                    # (unit, side, key) -> flat in the piece's own frame (B side of a seam)
for gi, (P, mem) in enumerate(cl):
    c = mem[0]
    pc = UNITS[c[0]][0]
    for side in ("R", "L"):
        P3[jkey(gi, side)] = M(pc, side, c[3])
SEG_PTS = {}                                     # (unit, seg) -> (flats (n, 2), keys per side {"R": [...], "L": [...]})
seam_len = {}
SEAM_LINES = {}                                  # seam id -> {side: [keys along A's edges]}
for sid, pa, ea, pb, eb in SEAMS:
    ua = next(u for u, (pc, _) in UNITS.items() if pc == pa)
    ub = next(u for u, (pc, _) in UNITS.items() if pc == pb)
    lines = {"R": [], "L": []}
    for k_e, (na, nb) in enumerate(zip(ea, eb[::-1])):
        ka = next(i for i, s in enumerate(UNITS[ua][1]) if s[0] == "seam" and s[1] == na)
        kb = next(i for i, s in enumerate(UNITS[ub][1]) if s[0] == "seam" and s[1] == nb)
        Qa = UNITS[ua][1][ka][2]
        Fa, L = sample_even(pa, Qa, H_SEAM)
        seam_len[f"{sid} {na}"] = round(L, 1)
        keys = {}
        for side in ("R", "L"):
            ks = [jkey(JUNC[(ua, ka, "start")], side)]
            for i in range(1, len(Fa) - 1):
                key = ("S", sid, k_e, i, side)
                P3[key] = M(pa, side, Fa[i])
                ks.append(key)
            ks.append(jkey(JUNC[(ua, ka, "end")], side))
            keys[side] = ks
            # the B piece's flats: the same 3D points found on B's own drape
            pcb = piece_of(pb, side)
            Qb = UNITS[ub][1][kb][2] * ([1, 1] if side == "R" else [-1, 1])
            for key in ks:
                q, dist = to_flat_near(pcb, P3[key], Qb)
                FLAT_OVR[(ub, side, key)] = q
                assert dist < 0.0025, (sid, side, key, dist)
        SEG_PTS[(ua, ka)] = (Fa, keys)
        Fb = np.array([FLAT_OVR[(ub, "R", key)] for key in keys["R"][::-1]])
        assert JUNC[(ub, kb, "start")] == JUNC[(ua, ka, "end")] and JUNC[(ub, kb, "end")] == JUNC[(ua, ka, "start")], (sid, na, nb)
        SEG_PTS[(ub, kb)] = (Fb, {s: keys[s][::-1] for s in keys})
        for s in ("R", "L"):
            lines[s] += keys[s] if not lines[s] else keys[s][1:]
    SEAM_LINES[sid] = lines
log["seam_lengths_mm_her_right"] = seam_len
for un, (pc, segs) in UNITS.items():
    for k, (kind, nm, Q) in enumerate(segs):
        if kind == "seam":
            continue
        if kind == "open":
            Fq, _ = sample_even(pc, Q, H_EDGE)
        else:
            Fq = Q
        keys = {}
        for side in ("R", "L"):
            ks = [jkey(JUNC[(un, k, "start")], side)]
            for i in range(1, len(Fq) - 1):
                key = ("E", un, nm, i) if kind == "mirror" else ("E", un, nm, i, side)
                if key not in P3:
                    P3[key] = M(pc, side, Fq[i])
                ks.append(key)
            ks.append(jkey(JUNC[(un, k, "end")], side))
            keys[side] = ks
        SEG_PTS[(un, k)] = (Fq, keys)


# ============================================================================================ 3. triangulate each unit
def point_in_poly(P, poly):
    x, y = P[:, 0][:, None], P[:, 1][:, None]
    x1, y1 = poly[:, 0][None], poly[:, 1][None]
    x2, y2 = np.roll(poly[:, 0], -1)[None], np.roll(poly[:, 1], -1)[None]
    c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / np.where(y2 - y1 == 0, 1e-12, y2 - y1) + x1)
    return c.sum(1) % 2 == 1


def dist_to_segs(P, A, B):
    e = B - A
    ll = np.maximum((e ** 2).sum(1), 1e-12)
    t = np.clip(((P[:, None, :] - A[None]) * e[None]).sum(2) / ll[None], 0, 1)
    Q = A[None] + t[..., None] * e[None]
    return np.sqrt(((P[:, None, :] - Q) ** 2).sum(2)).min(1)


UNIT_DATA = {}
for un, (pc, segs) in UNITS.items():
    loop_flat, loop_keys = [], {"R": [], "L": []}
    groove = []                                  # rows: list of (flats, boundary indices they hang from)
    for k in range(len(segs)):
        Fq, keys = SEG_PTS[(un, k)]
        base = len(loop_flat)
        loop_flat += [tuple(q) for q in Fq[:-1]]
        for s in ("R", "L"):
            loop_keys[s] += keys[s][:-1]
        if segs[k][0] == "seam":
            groove.append((Fq, list(range(base, base + len(Fq)))))
    n_b = len(loop_flat)
    loop = np.array(loop_flat)
    # orientation of the loop (CCW in the flat), for the groove rows' inward side
    area = 0.5 * np.sum(loop[:, 0] * np.roll(loop[:, 1], -1) - np.roll(loop[:, 0], -1) * loop[:, 1])
    sgn = 1.0 if area > 0 else -1.0
    pts, kinds, extra_edges = [tuple(q) for q in loop], ["B"] * n_b, []
    rows = []
    cand = []                                    # (row number, position along it, flat, boundary index)
    for r_, (Fq, bidx) in enumerate(groove):
        for i in range(1, len(Fq) - 1):
            # no groove rows near a junction of 3+ seams: the groove has faded out there, and the rows' rungs made a fan
            # of slivers round the junction's vertex [pass 2]
            Pq = P3[loop_keys["R"][bidx[i] % n_b]]
            if any((Pq - J).length < JUNC_CLEAR * MM for J in J3):
                continue
            t = Fq[i + 1] - Fq[i - 1]
            t = t / np.linalg.norm(t)
            nrm = sgn * np.array([-t[1], t[0]])
            cand.append((r_, i, Fq[i] + nrm * GROOVE_HALF, bidx[i] % n_b))
    CQ = np.array([c[2] for c in cand])
    dB = dist_to_segs(CQ, loop, np.roll(loop, -1, axis=0))
    ok = dB > 0.85 * GROOVE_HALF                 # nearer another edge than its own: a corner; dropped
    rr = np.array([c[0] for c in cand])
    DD = np.sqrt(((CQ[:, None, :] - CQ[None]) ** 2).sum(2))
    ok &= ~((DD < 1.5) & (rr[:, None] != rr[None])).any(1)
    dropped = int((~ok).sum())
    by_row = defaultdict(list)
    for c, k_ in zip(cand, ok):
        if k_:
            pts.append(tuple(c[2]))
            kinds.append("G")
            by_row[c[0]].append((c[1], len(pts) - 1))
            extra_edges.append((c[3], len(pts) - 1))                # the rung across the strip
    for r_, items in by_row.items():
        for (i1, a), (i2, b) in zip(items[:-1], items[1:]):
            if i2 == i1 + 1:
                extra_edges.append((a, b))
        rows.append([b for _, b in items])
    GR = np.array([pts[i] for r in rows for i in r]) if rows else np.zeros((0, 2))
    # the lattice: equilateral, rows along the grain (flat x), the centre line on a column
    lo, hi = loop.min(0), loop.max(0)
    lat = []
    for j in range(1, int((hi[1] - lo[1]) / ROW) + 2):
        y = lo[1] + j * ROW if un == "sleeve" else j * ROW
        off = (j % 2) * H / 2
        for i in range(int((lo[0] - off) / H) - 1, int((hi[0] - off) / H) + 2):
            lat.append((off + i * H, y))
    lat = np.array(lat)
    lat = lat[point_in_poly(lat, loop)]
    A_, B_ = loop, np.roll(loop, -1, axis=0)
    keep = dist_to_segs(lat, A_, B_) > 0.5 * H
    if len(GR):
        keep &= np.sqrt(((lat[:, None, :] - GR[None]) ** 2).sum(2)).min(1) > 0.5 * H
    lat = lat[keep]
    for q in lat:
        pts.append(tuple(q))
        kinds.append("M")
    UNIT_DATA[un] = dict(pc=pc, n_b=n_b, loop_keys=loop_keys, pts=pts, kinds=kinds, extra=extra_edges, rows=rows,
                         loop=loop, GR=GR)
    out(f"unit {un}: boundary {n_b}, groove {len(GR)} ({dropped} dropped at corners), lattice {len(lat)}")


def cdt(u):
    pts = u["pts"]
    edges = [(i, (i + 1) % u["n_b"]) for i in range(u["n_b"])] + u["extra"]
    vco = [Vector(p) for p in pts]
    ov, oe, of, orig_v, orig_e, orig_f = delaunay_2d_cdt(vco, edges, [list(range(u["n_b"]))], 1, 1e-4, True)
    assert len(ov) == len(pts), (len(ov), len(pts))
    m = [ids[0] for ids in orig_v]
    assert all(len(ids) >= 1 for ids in orig_v)
    return [tuple(m[i] for i in f) for f in of]


def unit_3d(u, side):
    """Per unit point, its 3D place on a side: boundary points from the shared keys, the rest mapped."""
    out_ = []
    for i, q in enumerate(u["pts"]):
        if i < u["n_b"]:
            out_.append(P3[u["loop_keys"][side][i]])
        else:
            out_.append(M(u["pc"], side, q))
    return out_


def unit_errors(u, tris, side):
    """Per drape vertex of the unit's piece on `side` that falls in the unit: (triangle, error mm, flat in the unit)."""
    F2 = [Vector((p[0], p[1], 0.0)) for p in u["pts"]]
    bvh = BVHTree.FromPolygons(F2, tris)
    U3 = unit_3d(u, side)
    d = PD[piece_of(u["pc"], side)]
    res = []
    for k, q in enumerate(d["Fl"]):
        qq = (q[0], q[1]) if side == "R" else mir(q)
        loc, _, fi, dist = bvh.find_nearest(Vector((qq[0], qq[1], 0.0)))
        if dist > 1e-3:
            continue
        t = tris[fi]
        pred = barycentric_transform(loc, F2[t[0]], F2[t[1]], F2[t[2]], U3[t[0]], U3[t[1]], U3[t[2]])
        n = (U3[t[1]] - U3[t[0]]).cross(U3[t[2]] - U3[t[0]])
        if n.length < 1e-14:
            continue
        n.normalize()
        res.append((fi, abs((d["P3"][k] - pred).dot(n)) / MM, qq))
    return res


refine_log = []
for rnd in range(12):
    total = 0
    tri_of = {}
    for un, u in UNIT_DATA.items():
        tri_of[un] = cdt(u)
        total += 2 * len(tri_of[un])
    worst = {}
    for un, u in UNIT_DATA.items():
        cand = {}
        errs_all = []
        for side in ("R", "L"):
            for fi, e, qq in unit_errors(u, tri_of[un], side):
                errs_all.append(e)
                if e > TOL and (fi not in cand or e > cand[fi][0]):
                    cand[fi] = (e, qq)
        worst[un] = (round(float(np.max(errs_all)), 3), round(float(np.percentile(errs_all, 99)), 3), len(cand))
        if "debug" in ARGS and cand:
            top = sorted(cand.values(), key=lambda c: -c[0])[:6]
            out(f"   {un} worst: " + "; ".join(f"{e:.2f} at flat ({q[0]:.0f},{q[1]:.0f}) edge {dist_to_segs(np.array([q]), u['loop'], np.roll(u['loop'], -1, axis=0))[0]:.1f} mm" for e, q in top))
        if total >= MAX_TRI:
            continue
        P = np.array(u["pts"])
        added = 0
        for fi, (e, qq) in sorted(cand.items(), key=lambda kv: -kv[1][0]):
            q = np.array(qq)
            d_all = np.sqrt(((P - q) ** 2).sum(1))
            if dist_to_segs(q[None], u["loop"], np.roll(u["loop"], -1, axis=0))[0] < 3.0:
                continue
            if len(u["GR"]) and np.sqrt(((u["GR"] - q) ** 2).sum(1)).min() < 3.0:
                continue
            near = [i for i in np.argsort(d_all)[:3] if u["kinds"][i] == "M" and d_all[i] < 0.3 * H]
            if not near and d_all.min() < MIN_SPACING:          # too near a point already placed: a sliver [pass 2]
                continue
            if near:                                             # move a lattice point onto it rather than add a sliver
                u["pts"][near[0]] = tuple(q)
                u["kinds"][near[0]] = "I"
            else:
                u["pts"].append(tuple(q))
                u["kinds"].append("I")
            P = np.array(u["pts"])
            added += 1
        u["added"] = u.get("added", 0) + added
    refine_log.append(dict(round=rnd, outer_triangles=total, worst_max_p99_candidates=worst))
    out(f"refine {rnd}: {total} outer triangles; per unit (max, p99, over tol): {worst}")
    if all(w[2] == 0 for w in worst.values()) or total >= MAX_TRI:
        break
log["refine"] = refine_log
if OPT.get("stop") == "remesh":
    LOG.write_text(json.dumps(log, indent=1))
    raise SystemExit(0)

# ============================================================================================ 4. one welded sheet
GV, GKEY, FACES, FPIECE, FUV = [], {}, [], [], []


def gidx(key, P):
    if key not in GKEY:
        GKEY[key] = len(GV)
        GV.append(P.copy())
    return GKEY[key]


UNIT_SIDE_FACES = {}
GKIND = {}                                       # global vertex -> B boundary, G groove row, M lattice, I inserted
for un, u in UNIT_DATA.items():
    tris = cdt(u)
    for side in ("R", "L"):
        pc = piece_of(u["pc"], side)
        U3 = unit_3d(u, side)
        ids = []
        for i in range(len(u["pts"])):
            key = u["loop_keys"][side][i] if i < u["n_b"] else ("U", un, i, side)
            ids.append(gidx(key, U3[i]))
            GKIND[ids[-1]] = "B" if i < u["n_b"] else u["kinds"][i]
        flats = []
        for i, q in enumerate(u["pts"]):
            key = u["loop_keys"][side][i] if i < u["n_b"] else None
            if key is not None and (un, side, key) in FLAT_OVR:
                flats.append(FLAT_OVR[(un, side, key)])
            else:
                flats.append(tuple(q) if side == "R" else mir(q))
        f0 = len(FACES)
        for t in tris:
            FACES.append(tuple(ids[i] for i in t))
            FPIECE.append(PIECE_ID[pc])
            FUV.append([flats[i] for i in t])
        UNIT_SIDE_FACES[(un, side)] = (f0, len(FACES))
# face winding: each unit-side turned to face away from the body (MD-style per-piece decision, mdlib.garment)
flips = {}
for (un, side), (a, b) in UNIT_SIDE_FACES.items():
    s = 0.0
    for fi in range(a, b):
        A_, B_, C_ = (GV[i] for i in FACES[fi])
        n = (B_ - A_).cross(C_ - A_)
        c = (A_ + B_ + C_) / 3
        q = BT.find_nearest(c)[0]
        s += n.dot((c - q).normalized())
    flips[f"{un} {side}"] = s < 0
    if s < 0:
        for fi in range(a, b):
            FACES[fi] = FACES[fi][::-1]
            FUV[fi] = FUV[fi][::-1]
log["flipped_unit_sides"] = [k for k, v in flips.items() if v]
open_e = mdlib.open_edges(FACES)
cnt = defaultdict(int)
for f in FACES:
    for k in range(3):
        a, b = f[k], f[(k + 1) % 3]
        cnt[(min(a, b), max(a, b))] += 1
assert max(cnt.values()) == 2, "non-manifold edge"
dcnt = defaultdict(int)
for f in FACES:
    for k in range(3):
        dcnt[(f[k], f[(k + 1) % 3])] += 1
assert max(dcnt.values()) == 1, f"faces wound against each other: {sum(1 for v in dcnt.values() if v > 1)} edges; flips {flips}"
loops = mdlib.edge_loops(open_e)
log["outer_sheet"] = dict(vertices=len(GV), triangles=len(FACES), open_edge_loops=len(loops),
                          loop_sizes=sorted(len(lp) for lp in loops))
out(f"sheet: {len(GV)} vertices, {len(FACES)} triangles, open loops {sorted(len(lp) for lp in loops)}")
assert len(loops) == 4, "expected 4 open edges: neck, two sleeve hems, body hem"
DRAPE_SHEET = [Vector(p) for p in GV]            # the remeshed drape, before any press

# the seam lines as global vertex chains, per side
SEAM_CHAIN = {}
for sid, lines in SEAM_LINES.items():
    for side in ("R", "L"):
        SEAM_CHAIN[(sid, side)] = [GKEY[k] for k in lines[side]]
SEAM_V = defaultdict(set)
for (sid, side), ch in SEAM_CHAIN.items():
    for i in ch:
        SEAM_V[i].add((sid, side))
nb = defaultdict(set)
for f in FACES:
    for k in range(3):
        nb[f[k]].add(f[(k + 1) % 3])
        nb[f[(k + 1) % 3]].add(f[k])


def normals(V_, rounds=4):
    N = mdlib.vertex_normals(V_, FACES)
    for _ in range(rounds):
        N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() for i in range(len(N))]
    return N


# ---- how MD left each seam line: per seam vertex, its height over the cloth either side (a quadratic in (across,
# along) with a crease term |across|, fitted to the sheet 3-12 mm across, within 8 mm along: the ridge), and its
# sideways step off its two neighbours' mid point (the line's own zigzag in the surface)
from mathutils.kdtree import KDTree  # noqa: E402
N0 = normals(GV, 2)
KDG = KDTree(len(GV))
for i, p in enumerate(GV):
    KDG.insert(p, i)
KDG.balance()
SEAM_ALL = set(SEAM_V)


def seam_profile(V_, ch):
    ridge, side_step = [], []
    for k in range(len(ch)):
        i = ch[k]
        a, b = ch[max(k - 1, 0)], ch[min(k + 1, len(ch) - 1)]
        T = (V_[b] - V_[a]).normalized()
        N = N0[i]
        A = N.cross(T).normalized()
        U, W, Hh = [], [], []
        for co, j, d in KDG.find_range(DRAPE_SHEET[i], 0.014):
            if j in SEAM_ALL:
                continue
            dv = V_[j] - V_[i]
            u, v = dv.dot(A) / MM, dv.dot(T) / MM
            if 3.0 <= abs(u) <= 12.0 and abs(v) <= 8.0:
                U.append(u)
                W.append(v)
                Hh.append(dv.dot(N) / MM)
        U, W, Hh = np.array(U), np.array(W), np.array(Hh)
        if len(U) < 8 or (U > 0).sum() < 3 or (U < 0).sum() < 3:
            ridge.append(np.nan)
        else:
            Bm = np.stack([np.ones_like(U), U, W, U * U, np.abs(U), W * W, U * W], 1)
            c, *_ = np.linalg.lstsq(Bm, Hh, rcond=None)
            ridge.append(-c[0])
        if 0 < k < len(ch) - 1:
            side_step.append((V_[i] - (V_[a] + V_[b]) / 2).dot(A) / MM)
        else:
            side_step.append(0.0)
    return np.array(ridge), np.array(side_step)


def summarize_seams(V_):
    res = {}
    for (sid, side), ch in SEAM_CHAIN.items():
        rg, ss = seam_profile(V_, ch)
        L = np.concatenate([[0.0], np.cumsum([(V_[ch[k + 1]] - V_[ch[k]]).length / MM for k in range(len(ch) - 1)])])
        ok = ~np.isnan(rg)
        sm = np.array([np.sum(np.exp(-(L[ok] - L[k]) ** 2 / (2 * 10.0 ** 2)) * rg[ok]) / np.sum(np.exp(-(L[ok] - L[k]) ** 2 / (2 * 10.0 ** 2)))
                       for k in range(len(ch))])
        hf = (rg - sm)[ok]
        res[f"{sid} {side}"] = dict(ridge_p50=round(float(np.nanmedian(rg)), 2), ridge_min_max=[round(float(np.nanmin(rg)), 2), round(float(np.nanmax(rg)), 2)],
                                    ridge_zigzag_p95=round(float(np.percentile(np.abs(hf), 95)), 2),
                                    sideways_zigzag_p95=round(float(np.percentile(np.abs(ss), 95)), 2))
    return res


log["seam_lines_as_draped_mm"] = summarize_seams(GV)
out("seam lines as draped (mm):", log["seam_lines_as_draped_mm"])
if OPT.get("stop") == "outer":
    LOG.write_text(json.dumps(log, indent=1))
    raise SystemExit(0)

# ============================================================================================ 4b. local relaxations [pass 2]
# Where the drape itself leaves a fault the review saw (a seam's step or ridge between its two sides, the crumpled
# knot where four seams meet under the arm, the pucker where the shoulder seam meets the sleeve head, the lower back's
# and belly's blotches), the drape is relaxed there only: along the normal, umbrella steps (Taubin, no shrinking) weighted
# by a field that is 1 at the fault and 0 a short way off, each vertex's total move capped. Open-edge vertices move half.
OPEN_V = {i for lp in loops for i in lp}
CH_ENDS = defaultdict(set)
for (sid, side), ch in SEAM_CHAIN.items():
    CH_ENDS[ch[0]].add((sid, side))
    CH_ENDS[ch[-1]].add((sid, side))
JUNC_V = sorted(i for i, ss in CH_ENDS.items() if len(SEAM_V[i]) >= 3)
log["seam_junctions"] = [dict(z_cm=round(zcm(GV[i].z), 2), x_mm=round(GV[i].x / MM, 1), seams=sorted(f"{a} {b}" for a, b in SEAM_V[i])) for i in JUNC_V]
out("junctions of 3+ seams:", log["seam_junctions"])
SEAM_PTS = sorted(SEAM_V)
KDS = KDTree(len(SEAM_PTS))
for k, i in enumerate(SEAM_PTS):
    KDS.insert(GV[i], k)
KDS.balance()


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def zone_w(p):
    """The lower back's and the belly's blotches [pass 2 brief, point 6]: 1 inside, eased out over 30 mm."""
    zc_ = zcm(p.z)
    th = math.degrees(math.atan2(p.x - C0[0], p.y - C0[1]))
    wz = smooth01((zc_ - 117.5) / 2.0) * smooth01((136.0 - zc_) / 3.0)
    wa = max(smooth01((55.0 - abs(th)) / 15.0), smooth01((abs(th) - 125.0) / 15.0))
    return wz * wa


W_RELAX, CAP_V = {}, {}
for i, p in enumerate(GV):
    w, cap = 0.0, 0.0
    _, k, d = KDS.find(p)                        # the seams: 1 within 4 mm, nothing past SEAM_RELAX_R
    ws = smooth01((SEAM_RELAX_R - d / MM) / (SEAM_RELAX_R - 4.0))
    if ws > 0:
        w, cap = ws, RELAX_CAP
    for j in JUNC_V:                             # the junctions: 1 within JUNC_R / 2, nothing past JUNC_R
        dj = (p - GV[j]).length / MM
        wj = smooth01((JUNC_R - dj) / (JUNC_R / 2))
        if wj > w:
            w, cap = wj, RELAX_CAP
    wz = zone_w(p)
    if wz > 0 and wz > w:
        w, cap = max(w, wz), max(cap, ZONE_CAP)
    if w > 0:
        W_RELAX[i] = w * (0.5 if i in OPEN_V else 1.0)
        CAP_V[i] = cap
RELAX_N = normals(GV, 2)
RELAX = {i: Vector() for i in W_RELAX}
for it in range(RELAX_ITERS):
    lam = 0.5 if it % 2 == 0 else -0.53
    upd = {}
    for i, w in W_RELAX.items():
        L = sum((GV[j] for j in nb[i]), Vector()) / len(nb[i]) - GV[i]
        upd[i] = RELAX_N[i] * (L.dot(RELAX_N[i]) * lam * w)
    for i, dv in upd.items():
        t = RELAX[i] + dv
        if t.length > CAP_V[i]:
            t = t * (CAP_V[i] / t.length)
        GV[i] = GV[i] + (t - RELAX[i])
        RELAX[i] = t


def relax_stats(sel):
    m = np.array([RELAX[i].length for i in sel if i in RELAX] or [0.0]) / MM
    return dict(vertices=int((m > 0.01).sum()), max_mm=round(float(m.max()), 2), p99_mm=round(float(np.percentile(m, 99)), 2))


SEL_J = [i for i in RELAX if any((GV[i] - GV[j]).length < JUNC_R * MM for j in JUNC_V)]
SEL_S = [i for i in RELAX if i not in SEL_J and KDS.find(GV[i])[2] < SEAM_RELAX_R * MM]
SEL_Z = [i for i in RELAX if i not in SEL_J and i not in SEL_S]
log["relaxation"] = dict(iterations=RELAX_ITERS, cap_mm=RELAX_CAP / MM, zone_cap_mm=ZONE_CAP / MM,
                         seam_radius_mm=SEAM_RELAX_R, junction_radius_mm=JUNC_R,
                         junctions=relax_stats(SEL_J), seams=relax_stats(SEL_S), back_belly=relax_stats(SEL_Z),
                         all=relax_stats(list(RELAX)))
out("relaxation:", log["relaxation"])
log["seam_lines_after_relaxing_mm"] = summarize_seams(GV)
out("seam lines after relaxing (mm):", log["seam_lines_after_relaxing_mm"])
RELAX_SHEET = [Vector(p) for p in GV]

# ============================================================================================ 5. the hem inside the waistband
band = bpy.data.objects["TT_SkirtBand"]
bme = band.data
bside = [0] * len(bme.polygons)
bme.attributes["TT_Side"].data.foreach_get("value", bside)
BBV = [band.matrix_world @ v.co for v in bme.vertices]
B_IN = [tuple(p.vertices) for p in bme.polygons if bside[p.index] == 1]
B_IN_T = BVHTree.FromPolygons(BBV, B_IN)
B_ALL_T = BVHTree.FromPolygons(BBV, [tuple(p.vertices) for p in bme.polygons])
BAND_TOP = max(v.z for v in BBV)


def band_gap(p):
    """Signed gap (m) from a tee point to the band's inner face: + inside (toward the body)."""
    q, n, _, d = B_IN_T.find_nearest(p)
    return (p - q).dot(n) if q is not None else None


def ray_r(tree, z, th):
    """Distance (m) from the torso's axis at height z, outward at angle th (deg, 0 front, + her left), to the first hit."""
    d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0.0))
    o = Vector((C0[0], C0[1], z))
    h = tree.ray_cast(o, d, 0.4)
    return None if h[0] is None else (h[0] - o).length


def sheet_tree():
    return BVHTree.FromPolygons(GV, FACES)


zone = [i for i, p in enumerate(GV) if zw(115.5) <= p.z <= BAND_TOP + 0.0005]
gaps0 = {i: band_gap(GV[i]) for i in zone}
gv = np.array([g for g in gaps0.values() if g is not None]) / MM
log["band_fit_before"] = dict(vertices=len(gaps0), min_mm=round(float(gv.min()), 2), p5_mm=round(float(np.percentile(gv, 5)), 2),
                              median_mm=round(float(np.median(gv)), 2), under_aim=int((gv < BAND_AIM / MM).sum()))
out("band gap before:", log["band_fit_before"])
# The press, per vertex: under the band's top each vertex's radius from the torso's axis is brought to `aim` inside the
# band's first surface at its own angle and height (the band's inner face, and its top edge's turn). `aim` is BAND_AIM,
# less where the room between skin and band is short (never under BAND_GAP; the cloth thins there instead, to
# T_MIN_BAND, section 6).
# Above the band's top the press holds the band top's value (by angle, 1 degree) to z 118.5 and fades out by 119.5
# [brief]. The press is then smoothed over the mesh (a mean of the neighbours, 6 rounds), never below what a vertex
# needs and never past its cap (the outer face no nearer the skin, radially, than KEEP + T_MIN_BAND + 0.05 mm). Repeated
# until every vertex is in and no face crosses the band. Each vertex moves horizontally toward the axis.
press = {}
room_short = []
B_ALL_FACES = [tuple(p.vertices) for p in bme.polygons]


def vertex_need(i):
    p = GV[i]
    th = math.degrees(math.atan2(p.x - C0[0], p.y - C0[1]))
    rb, rs = ray_r(B_ALL_T, p.z, th), ray_r(BT, p.z, th)
    if rb is None or rs is None:
        return None, None
    room = (rb - rs) / MM
    aim = min(BAND_AIM / MM, max(BAND_FLOOR / MM, room - KEEP / MM - T_MIN_BAND / MM)) * MM
    r = math.hypot(p.x - C0[0], p.y - C0[1])
    return max(0.0, r - (rb - aim)), room


def cap_of(i):
    """How far vertex i may move in (horizontally, toward the axis) before its nearest distance to the skin drops under
    KEEP + T_MIN_BAND + 0.02 mm: the nearest distance shrinks by the move times the cosine between the move and the
    skin's normal there."""
    p = GV[i]
    q, n, _, g = BT.find_nearest(p)
    if q is None:
        return 1.0
    g = g if (p - q).dot(n) > 0 else -g
    r = Vector((p.x - C0[0], p.y - C0[1], 0)).normalized()
    c = max(0.3, abs(r.dot(n)))
    return max(0.0, (g - (KEEP + T_MIN_BAND + 0.02 * MM)) / c)


def ray_needs():
    """Rays from the axis every 0.5 degree and 1 mm under the band's top: where the tee's outer face (its outermost
    surface) lies less than the aim inside the band's first surface, the face it hits needs that much more."""
    ST = BVHTree.FromPolygons(GV, FACES)
    need = {}
    short = 0
    for zc_ in np.arange(zcm(min(p.z for p in GV)) + 0.02, zcm(BAND_TOP) - 0.01, 0.1):
        z = zw(zc_)
        for th in np.arange(-180.0, 180.0, 0.5):
            d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0.0))
            o = Vector((C0[0], C0[1], z))
            h = ST.ray_cast(o + d * 0.4, -d, 0.4)
            if h[0] is None:
                continue
            rt_ = 0.4 - h[3]
            rb, rs = ray_r(B_ALL_T, z, th), ray_r(BT, z, th)
            if rb is None or rs is None:
                continue
            room = (rb - rs) / MM
            aim = min(BAND_AIM / MM, max(BAND_GAP / MM + 0.02, room - KEEP / MM - T_MIN_BAND / MM)) * MM
            if rb - rt_ < aim - 0.01 * MM:
                short += 1
                for i in FACES[h[2]]:
                    need[i] = max(need.get(i, 0.0), aim - (rb - rt_) + 0.03 * MM)
    return need, short


ZONE_V = [i for i, p in enumerate(GV) if p.z <= zw(PRESS_Z[1]) + 0.002]
clamp_rounds = []
for it in range(16):
    need, cap = {}, {}
    top_by_deg = np.zeros(360)
    for i in ZONE_V:
        p = GV[i]
        cap[i] = cap_of(i)
        if p.z <= BAND_TOP + 0.0002:
            n_, room = vertex_need(i)
            if n_ is None:
                continue
            if it == 0 and room - KEEP / MM - T_MIN_BAND / MM < BAND_FLOOR / MM:
                room_short.append((round(zcm(p.z), 1), round(math.degrees(math.atan2(p.x - C0[0], p.y - C0[1]))), round(room, 2)))
            need[i] = n_
            if p.z >= BAND_TOP - 0.003:
                d_ = int(math.degrees(math.atan2(p.x - C0[0], p.y - C0[1])) % 360)
                top_by_deg[d_] = max(top_by_deg[d_], n_)
    hits = BVHTree.FromPolygons(GV, FACES).overlap(B_ALL_T)
    for fi, _ in hits:
        for i in FACES[fi]:
            need[i] = max(need.get(i, 0.0), 0.15 * MM)
    # round 0 presses each vertex by its own need; the face checks (rays, nearest distances) come after it, in small
    # steps (EXTRA_STEP a round): a face's need given to all its corners from the drape as it was pressed a whole flare
    # (17 mm) into its neighbours
    short = 0
    if it == 0:
        rn = {}
    else:
        rn, short = ray_needs()
    for i, v_ in rn.items():
        need[i] = max(need.get(i, 0.0), min(v_, EXTRA_STEP))
    # the nearest distance both ways (the rays are horizontal; the band's inner face leans): each tee vertex under the
    # band top to the band, each band vertex to the tee's outer face
    ST_ = BVHTree.FromPolygons(GV, FACES)
    for i, p in enumerate(GV):
        if p.z > BAND_TOP + 0.0002:
            continue
        q, n, _, dn = B_ALL_T.find_nearest(p)
        if q is not None and dn < BAND_GAP + 0.03 * MM:
            r = Vector((p.x - C0[0], p.y - C0[1], 0)).normalized()
            if it:
                need[i] = max(need.get(i, 0.0), min(EXTRA_STEP, (BAND_GAP + 0.03 * MM - dn) / max(0.5, abs(r.dot(n)))))
            short += 1
    for q0 in BBV:
        if q0.z < min(p.z for p in GV) - 0.002:
            continue
        q, n, fi, dn = ST_.find_nearest(q0)
        if q is not None and dn < BAND_GAP + 0.03 * MM:
            if it:
                for i in FACES[fi]:
                    need[i] = max(need.get(i, 0.0), min(EXTRA_STEP, BAND_GAP + 0.03 * MM - dn))
            short += 1
    clamp_rounds.append((sum(1 for v in need.values() if v > 1e-6), len(hits), short))
    if not any(v > 1e-6 for v in need.values()):
        break
    if it == 15:
        break
    top_by_deg = np.maximum.reduce([np.roll(top_by_deg, k) for k in range(-2, 3)])
    for i in ZONE_V:                          # above the band: the band top's press, held to 118.5, gone by 119.5
        p = GV[i]
        if p.z > BAND_TOP + 0.0002:
            zc_ = zcm(p.z)
            f = 1.0 if zc_ <= PRESS_Z[0] else max(0.0, 0.5 * (1 + math.cos(math.pi * (zc_ - PRESS_Z[0]) / (PRESS_Z[1] - PRESS_Z[0]))))
            need[i] = top_by_deg[int(math.degrees(math.atan2(p.x - C0[0], p.y - C0[1])) % 360)] * f
    if it == 0:
        # the first press as one smooth field [pass 2: per-vertex presses left blocky facets just above the band]: the
        # need at the band's top per degree, spread +-3 degrees and eased (Gaussian, 3 degrees), held to PRESS_Z[0] and
        # faded out by PRESS_Z[1]; under the band's top (hidden) each vertex also gets at least its own need
        D_ = np.maximum.reduce([np.roll(top_by_deg, k) for k in range(-3, 4)])
        ker = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2)
        ker /= ker.sum()
        D_ = np.array([np.sum(ker * np.roll(D_, -k)[np.arange(-9, 10) % 360]) for k in range(360)])
        D_ = np.maximum(D_, top_by_deg)
        d = {}
        for i in ZONE_V:
            p = GV[i]
            a_ = math.degrees(math.atan2(p.x - C0[0], p.y - C0[1])) % 360
            k0 = int(a_) % 360
            Dv = D_[k0] + (D_[(k0 + 1) % 360] - D_[k0]) * (a_ - int(a_))
            zc_ = zcm(p.z)
            f = 1.0 if zc_ <= PRESS_Z[0] else max(0.0, 0.5 * (1 + math.cos(math.pi * min(1.0, (zc_ - PRESS_Z[0]) / (PRESS_Z[1] - PRESS_Z[0])))))
            v_ = Dv * f
            if p.z <= BAND_TOP + 0.0002:
                v_ = max(v_, need.get(i, 0.0))
            d[i] = min(cap[i], v_)
    else:
        # smoothed, but never more than PRESS_ALLOW past what a vertex needs, never past its cap
        d = {i: min(need.get(i, 0.0), cap[i]) for i in ZONE_V}
        for _ in range(6):
            d = {i: min(cap[i], need.get(i, 0.0) + PRESS_ALLOW, max(need.get(i, 0.0), 0.5 * d[i] + 0.5 * float(np.mean([d.get(j, 0.0) for j in nb[i]]))))
                 for i in ZONE_V}
    for i, di in d.items():
        if di <= 1e-7:
            continue
        p = GV[i]
        r = Vector((p.x - C0[0], p.y - C0[1], 0)).normalized()
        GV[i] = p - r * di
        press[i] = press.get(i, 0.0) + di
    out(f"band press round {it}: {clamp_rounds[-1][0]} vertices short, {clamp_rounds[-1][1]} faces crossing, {clamp_rounds[-1][2]} rays short; "
        f"moved up to {max(d.values()) / MM:.2f} mm")
log["band_press_rounds"] = clamp_rounds
gaps1 = np.array([band_gap(GV[i]) for i in zone]) / MM
log["band_room_short_of_keep_tmin_gap"] = dict(cells=len(room_short), least_room_mm=min((r[2] for r in room_short), default=None),
                                               where=sorted(room_short, key=lambda r: r[2])[:12])
if press:
    pm = np.array(list(press.values())) / MM
    imax = max(press, key=press.get)
    log["band_press"] = dict(vertices=len(press), move_mm_max=round(float(pm.max()), 2), move_mm_p95=round(float(np.percentile(pm, 95)), 2),
                             move_mm_median=round(float(np.median(pm)), 2),
                             max_at=dict(z_cm=round(zcm(GV[imax].z), 2), angle_deg=round(math.degrees(math.atan2(GV[imax].x - C0[0], GV[imax].y - C0[1])), 1)),
                             z_range_cm=[round(min(zcm(GV[i].z) for i in press), 2), round(max(zcm(GV[i].z) for i in press), 2)],
                             vertex_gap_after_min_mm=round(float(gaps1.min()), 2))
    out("band press:", log["band_press"])
else:
    log["band_press"] = "none needed"

# ============================================================================================ 6. the grooves and the thickness
NS = normals(GV, 4)
seam_arc = {}                                    # vertex -> least distance (mm, along its seam) to an open edge
for (sid, side), ch in SEAM_CHAIN.items():
    if sid not in OPEN_ENDS:
        continue
    L = np.concatenate([[0.0], np.cumsum([(GV[ch[k + 1]] - GV[ch[k]]).length / MM for k in range(len(ch) - 1)])])
    for k, i in enumerate(ch):
        d = L[k] if OPEN_ENDS[sid] == "start" else L[-1] - L[k]
        seam_arc[i] = min(seam_arc.get(i, 1e9), d)
junc_arc = {}                                    # vertex -> least distance (mm, along its seam) to a junction of 3+ seams
JSET = set(JUNC_V)
for (sid, side), ch in SEAM_CHAIN.items():
    L = np.concatenate([[0.0], np.cumsum([(GV[ch[k + 1]] - GV[ch[k]]).length / MM for k in range(len(ch) - 1)])])
    for k, i in enumerate(ch):
        for end, Lend in ((ch[0], 0.0), (ch[-1], L[-1])):
            if end in JSET:
                junc_arc[i] = min(junc_arc.get(i, 1e9), abs(L[k] - Lend))
GROOVE = {}
for i in SEAM_V:
    d = seam_arc.get(i, 1e9)
    f = 0.5 - 0.5 * math.cos(math.pi * min(1.0, d / GROOVE_EASE))
    f *= smooth01((junc_arc.get(i, 1e9) - GROOVE_JUNC[0]) / (GROOVE_JUNC[1] - GROOVE_JUNC[0]))
    if f > 0:
        GROOVE[i] = GROOVE_D * f
# the groove's shoulder rows go down by GROOVE_ROW of their seam vertex's depth: a soft V, not a cut
for i, k in GKIND.items():
    if k != "G" or i in GROOVE:
        continue
    seam_n = [j for j in nb[i] if j in SEAM_V]
    if seam_n:
        g = max(GROOVE.get(j, 0.0) for j in seam_n) * GROOVE_ROW
        if g > 0:
            GROOVE[i] = g
OUTER_PRE_GROOVE = [p.copy() for p in GV]
for i, dg in GROOVE.items():
    GV[i] = GV[i] - NS[i] * dg
log["seams"] = dict(lines={f"{k[0]} {k[1]}": len(v) for k, v in SEAM_CHAIN.items()}, groove_depth_mm=GROOVE_D / MM,
                    groove_strip_mm=2 * GROOVE_HALF, shoulder_rows_share=GROOVE_ROW, eased_in_mm=GROOVE_EASE,
                    junction_fade_mm=GROOVE_JUNC, groove_vertices=len(GROOVE))

gap = []
for i, p in enumerate(GV):
    q, n, _, d = BT.find_nearest(p)
    g = d if (p - q).dot(n) > 0 else -d
    hit = BT.ray_cast(p - NS[i] * 1e-5, -NS[i], 0.05)
    if hit[0] is not None:
        g = min(g, hit[3])
    gap.append(g)
TMIN_V = [T_MIN_BAND if p.z <= BAND_TOP + 0.002 else T_MIN for p in GV]
THICK = np.array([min(T_TEE, max(TMIN_V[i], g - KEEP)) for i, g in enumerate(gap)])
for _ in range(3):
    THICK = np.array([min(THICK[i], (THICK[i] + sum(THICK[j] for j in nb[i]) / max(len(nb[i]), 1)) / 2) for i in range(len(GV))])
for i, dg in GROOVE.items():                     # the groove in the outer face only: the inner face stays where it was
    THICK[i] = max(TMIN_V[i], THICK[i] - dg)
# the inner face where it will be: thinner by what it lacks of KEEP off the skin (nearest), a few rounds
for _ in range(4):
    short_keep = 0
    for i, p in enumerate(GV):
        if THICK[i] <= TMIN_V[i] + 1e-7:
            continue
        pi = p - NS[i] * THICK[i]
        q, n, _, d = BT.find_nearest(pi)
        g = d if (pi - q).dot(n) > 0 else -d
        if g < KEEP + 0.01 * MM:
            THICK[i] = max(TMIN_V[i], THICK[i] - (KEEP + 0.02 * MM - g))
            short_keep += 1
    if not short_keep:
        break
thin0 = [(round(zcm(GV[i].z), 1), round(GV[i].x / MM), round(THICK[i] / MM, 2)) for i in range(len(GV)) if THICK[i] < T_TEE - 0.05 * MM
         and i not in GROOVE]


def thick_shell(V_, F_, T_, thick, normals_, lip=LIP):
    """The sheet V_/F_ (faces out) as the OUTER face, a copy `thick` inward along normals_ the inner face, every open
    edge closed by a half round (lip steps). A corner of an open edge (the V's point) is mitred: its lip reaches out
    by r / cos(half the turn), capped at 2.5 r, so the point stays sharp. Returns (part, side per face 0/1/2)."""
    n = len(V_)
    tk = [float(t) for t in thick]
    o = ml.Part()
    o.verts = [Vector(v) for v in V_] + [V_[i] - normals_[i] * tk[i] for i in range(n)]
    side, src = [], []
    for fi, (f, t) in enumerate(zip(F_, T_)):
        o.faces.append(tuple(f))
        o.tags.append(t)
        side.append(0)
        src.append(fi)
    for fi, (f, t) in enumerate(zip(F_, T_)):
        o.faces.append(tuple(i + n for i in reversed(f)))
        o.tags.append(t)
        side.append(1)
        src.append(fi)
    count, owner = {}, {}
    for fi, f in enumerate(F_):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            key = (min(a, b), max(a, b))
            count[key] = count.get(key, 0) + 1
            owner[key] = (a, b, fi)
    edges = [owner[k] for k, c in count.items() if c == 1]
    outs = defaultdict(list)
    for a, b, fi in edges:
        t = V_[b] - V_[a]
        for i in (a, b):
            outs[i].append(t.cross(normals_[i]))   # out of the sheet, in its plane (faces wound outward)
    ring = {}
    for i, es in outs.items():
        e = sum(es, Vector())
        e = (e - normals_[i] * e.dot(normals_[i])).normalized()
        m = 1.0
        if len(es) == 2:
            u1 = (es[0] - normals_[i] * es[0].dot(normals_[i])).normalized()
            u2 = (es[1] - normals_[i] * es[1].dot(normals_[i])).normalized()
            m = min(2.5, 1.0 / max(0.4, math.cos(0.5 * math.acos(max(-1.0, min(1.0, u1.dot(u2)))))))
        r = tk[i] / 2
        ids = [i]
        for k in range(1, lip):
            th = math.pi * k / lip
            o.verts.append(V_[i] - normals_[i] * (r - r * math.cos(th)) + e * (m * r * math.sin(th)))
            ids.append(len(o.verts) - 1)
        ids.append(i + n)
        ring[i] = ids
    for a, b, fi in edges:
        ra, rb = ring[a], ring[b]
        for k in range(lip):
            o.faces.append((rb[k], ra[k], ra[k + 1], rb[k + 1]))
            o.tags.append(T_[fi])
            side.append(2)
            src.append(fi)
    o.src = src
    return o, side


def self_pairs(V_, F_):
    tri = [tuple(f) for f in F_]
    t = BVHTree.FromPolygons(V_, tri, all_triangles=True)
    sets = ml.keyed(V_, tri)
    return [(p, q) for p, q in t.overlap(t) if p < q and not (sets[p] & sets[q])]


rounds = []
for rnd in range(8):
    PART, SIDE = thick_shell(GV, FACES, FPIECE, THICK, NS)
    tri = []
    for f in PART.faces:
        tri += [(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else [tuple(f)]
    pairs = self_pairs(PART.verts, tri)
    body_hits = BT.overlap(BVHTree.FromPolygons(PART.verts, tri))
    rounds.append((len(pairs), len(body_hits)))
    out(f"thickness round {rnd}: {len(pairs)} crossing pairs, {len(body_hits)} with the body")
    if not pairs and not body_hits:
        break
    n0 = len(GV)
    hit = set()
    for a, b in pairs:
        for ti in (a, b):
            hit |= {i % n0 for i in tri[ti] if i < 2 * n0}
    for _, ti in body_hits:
        hit |= {i % n0 for i in tri[ti] if i < 2 * n0}
    grow = set(hit)
    for _ in range(2):
        for i in list(grow):
            grow |= nb[i]
    for i in grow:
        THICK[i] = max(T_MIN, THICK[i] * 0.7)
thinned = sorted({i for i in range(len(GV)) if THICK[i] < T_TEE - 0.05 * MM and i not in GROOVE})
log["thickness"] = dict(total_mm=T_TEE / MM, keep_off_skin_mm=KEEP / MM, crossing_rounds=rounds,
                        thickness_mm_p5_p50_min_max=[round(float(x) / MM, 2) for x in (np.percentile(THICK, 5), np.median(THICK), THICK.min(), THICK.max())],
                        thinned_vertices=len(thinned),
                        thinned_where_z_cm=sorted({round(zcm(GV[i].z)) for i in thinned}),
                        thinned_by_skin_first=len(thin0))
out("thickness:", log["thickness"])

# ============================================================================================ 6b. the neck band's guide [pass 2]
# TT_NeckDist: per vertex, mm from the neck's turned edge measured on the worn surface (the straight 3D distance to the
# edge line, sampled every 0.5 mm: within 20 mm of the edge the chest curves too little for it to differ from the
# distance along the surface by more than a few hundredths of a mm). Its 20 mm line is the painted band's lower edge;
# where the V's two edges meet it makes the mitre by itself.
NECK_LOOP = max(loops, key=lambda lp: sum(GV[i].z for i in lp) / len(lp))
NL = [GV[i] for i in NECK_LOOP] + [GV[NECK_LOOP[0]]]
NLD = []
for a, b in zip(NL[:-1], NL[1:]):
    n_ = max(1, int((b - a).length / (0.5 * MM)))
    NLD += [a.lerp(b, k / n_) for k in range(n_)]
KDN = KDTree(len(NLD))
for k, q in enumerate(NLD):
    KDN.insert(q, k)
KDN.balance()
NECK_DIST = [min(500.0, KDN.find(p)[2] / MM) for p in GV]
log["neck_dist"] = dict(note="TT_NeckDist, mm from the neck edge (straight 3D distance to the edge line)",
                        neck_loop_vertices=len(NECK_LOOP))

# ============================================================================================ 7. the object
obj, tris = ml.make_object("TT_Tee", PART, COLL, MAT, tag_attr=None, provisional_uv=False)
me = obj.data
mdlib.write_int_attribute(obj, "TT_Piece", PART.tags)
mdlib.write_int_attribute(obj, "TT_Side", SIDE)
# the pattern coordinates per face corner: the outer face's own; the inner face its outer face's (reversed corners); a
# turned edge's corners its edge's ends
uvl = me.uv_layers.new(name="pattern")
n0 = len(GV)
corner_uv = []
vuv = {}                                          # per (sheet face, sheet vertex) -> uv
for fi, (f, uvs) in enumerate(zip(FACES, FUV)):
    for i, q in zip(f, uvs):
        vuv[(fi, i)] = (q[0] * MM, q[1] * MM)
for poly, s, src in zip(me.polygons, SIDE, PART.src):
    f = FACES[src]
    for li in poly.loop_indices:
        v = me.loops[li].vertex_index
        if v < n0:
            base = v
        elif v < 2 * n0:
            base = v - n0
        else:                                     # a lip vertex: its edge vertex (the ring's owner)
            base = None
        if base is None or (src, base) not in vuv:
            # nearest corner of the source face
            P = PART.verts[v]
            base = min(f, key=lambda i: (GV[i] - P).length)
        uvl.data[li].uv = vuv[(src, base)]
seamline = [0] * len(me.vertices)
for (sid, side), ch in SEAM_CHAIN.items():
    for i in ch:
        seamline[i] = SEAM_NUM[sid] + (0 if side == "R" else 5)
att = me.attributes.new("TT_SeamLine", "INT", "POINT")
att.data.foreach_set("value", seamline)
# TT_NeckDist on every vertex: outer its own, inner its outer vertex's, a turned edge's its nearest outer vertex's
KDV = KDTree(n0)
for i, p in enumerate(GV):
    KDV.insert(p, i)
KDV.balance()
nd = []
for v in range(len(me.vertices)):
    if v < n0:
        nd.append(NECK_DIST[v])
    elif v < 2 * n0:
        nd.append(NECK_DIST[v - n0])
    else:
        nd.append(NECK_DIST[KDV.find(PART.verts[v])[1]])
att = me.attributes.new("TT_NeckDist", "FLOAT", "POINT")
att.data.foreach_set("value", nd)
seam_edges = set()
for ch in SEAM_CHAIN.values():
    for a, b in zip(ch[:-1], ch[1:]):
        seam_edges |= {(min(a, b), max(a, b)), (min(a, b) + n0, max(a, b) + n0)}
for e in me.edges:
    a, b = e.vertices
    if (min(a, b), max(a, b)) in seam_edges:
        e.use_seam = True
# split the shading where a face meets its turned edge (the skirt's raking-light lesson: the lip's normals bled into
# the last row of the face)
faces_of = defaultdict(list)
for poly in me.polygons:
    for k in poly.edge_keys:
        faces_of[k].append(poly.index)
sharp = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
flags = [False] * len(me.edges)
for e in me.edges:
    fs = faces_of.get(e.key, ())
    if len(fs) == 2 and sorted((SIDE[fs[0]], SIDE[fs[1]])) in ([0, 2], [1, 2]):
        flags[e.index] = True
sharp.data.foreach_set("value", flags)
obj["tt_build"] = json.dumps(dict(drape=DRAPE.name, piece_ids=PIECE_ID, seam_ids={k: v for k, v in SEAM_NUM.items()},
                                  seam_ids_note="her right 1-5, her left +5", pattern_uv="tee.json mm / 1000, per TT_Piece"))
log["object"] = dict(name="TT_Tee", triangles=tris, vertices=len(me.vertices), outer_triangles=len(FACES))
out(f"TT_Tee: {tris} triangles ({len(FACES)} outer), {len(me.vertices)} vertices")

# the remeshed drape (before groove and press) for the measure script: the drape-to-mesh movement is measured there
np.savez(ROOT / "reference/game/tangerine-tide/md/tee/tee-clay-sheet.npz", outer=np.array([tuple(p) for p in DRAPE_SHEET]),
         pressed=np.array([tuple(p) for p in GV]), faces=np.array(FACES), groove=np.array(sorted(GROOVE)),
         press=np.array(sorted(press)) if press else np.zeros(0, int),
         relaxed=np.array([tuple(p) for p in RELAX_SHEET]), relax_ids=np.array(sorted(RELAX)),
         relax_cat=np.array([0 if i in SEL_J else 1 if i in SEL_S else 2 for i in sorted(RELAX)]),
         neck_dist=np.array(NECK_DIST))
LOG.write_text(json.dumps(log, indent=1))
save("tee")
