"""Gladiatrix mini skirt: the Marvelous Designer drape (tools/gladiatrix_md_mini.py, drape f, 9 mm particles) brought into the workbench
with real thickness, the waistband closed at her right side and a lapped placket at her left.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/import_gladiatrix_md_mini.py -- [obj=reference/game/gladiatrix/md-mini/drape-f-600.obj] [--save]

GX_Mini (collection GX_CostumeItem, material GX_Costume), one welded sheet given thickness (meshlib.thick_sheet: the
drape is the inner face):
- the waistband (MD's two frozen halves): T_BAND, cloth folded over its interfacing. MD's halves stop GAP/2 short of
  each side line; their ends are drawn out to it, stopping a lip's half-thickness short, so the two bound ends meet:
  at her right as a seam, at her left as the placket's top, closed by a hook and eye (painted).
- the skirt (front and back panels, gathered into the band by the seam): T_PANEL. Its left side seam is open from the
  band's top for PLACKET (the placket): its two edges bound and meeting edge to edge on the side line, closed by hooks
  and eyes (painted), the sewn seam below.
- every open edge (the band's top, the placket's edges, the hem) closed by thick_sheet's rounded lip, 3 mm: bound.
Face tags in GX_Region: gathers 80, hem band 81 (within HEMBAND of the hem: painted at stage 6), lining 82 (the inner
face), edge 83 (lips), waistband 84; GX_Piece (0 band front, 1 skirt front, 2 band back, 3 skirt back), GX_Side.

Numbers [mine]: T_PANEL 1.5 mm and T_BAND 3 mm (the Kunoichi top's, passed in game); HEMBAND 22 mm [measured, edges.json].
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import mdsew  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
D = ROOT / "reference/game/gladiatrix/md-mini"
OBJ = Path(OPT.get("obj", str(D / "drape-l-600.obj")))
OBJ = OBJ if OBJ.is_absolute() else ROOT / OBJ
NAME, COLL, MAT, ATTR = "GX_Mini", "GX_CostumeItem", "GX_Costume", "GX_Region"
TAGS = dict(gathers=80, hemband=81, lining=82, edge=83, waistband=84, gathertop=85)
BANDS, PANELS = ["Waistband front", "Waistband back"], ["Skirt front", "Skirt back"]
T_PANEL, T_BAND, LIP = .0015, .003, 4
GAP = .008                     # tools/gladiatrix_md_mini.py
BAND_D = .025                  # the band's depth (tools/gladiatrix_md_mini.py BAND)
PLACKET, HEMBAND = .100, .022
REPORT = ROOT / "projects/gladiatrix-costume/review/stage3-mini-md.json"

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
DRAFT = json.loads((D / "draft.json").read_text())
CY, SOLE = DRAFT["CY"], DRAFT["SOLE"]


def out(*a):
    print("OUT", *a, flush=True)


V, pieces = mdlib.read_obj(OBJ)
assert {n for n, _ in pieces} == set(BANDS + PANELS), [n for n, _ in pieces]
SHEET, piece_ix, NAMES, flipped, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in piece_ix]
out(f"drape {OBJ.name}: {len(SHEET.verts)} welded vertices, {len(SHEET.faces)} faces; turned: {flipped}")

# --- reduce: a fine drape (5 mm particles, rounded folds) collapsed to the game's budget -----------------------------
# The 9 mm drape's folds were faceted and pitted in raking light (mini-md1..md5); MD at 5 mm forms them round. Collapse
# decimation keeps their shape where it is flat-ish and spends faces in the folds; the open edges and every vertex on a
# seam between pieces are held (vertex group weight 0), so the seams, the placket and the band stay exact [mine: 12,500
# faces, the 9 mm drape's count]
REDUCE = int(OPT.get("reduce", 12500))
if len(SHEET.faces) > REDUCE * 1.2:
    from collections import Counter
    vcount = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            vcount[i].add(n)
    held = {i for i, s in vcount.items() if len(s) > 1} | {i for e in mdlib.open_edges(SHEET.faces) for i in e}
    me_r = bpy.data.meshes.new("GX_reduce")
    me_r.from_pydata([tuple(q) for q in SHEET.verts], [], [tuple(f) for f in SHEET.faces])
    att = me_r.attributes.new("gx_piece", "INT", "FACE")
    att.data.foreach_set("value", [NAMES.index(n) for n in PIECE])
    ob_r = bpy.data.objects.new("GX_reduce", me_r); bpy.context.scene.collection.objects.link(ob_r)
    vg = ob_r.vertex_groups.new(name="free")
    vg.add([i for i in range(len(SHEET.verts)) if i not in held], 1.0, "REPLACE")
    md_ = ob_r.modifiers.new("dec", "DECIMATE"); md_.decimate_type = "COLLAPSE"
    md_.ratio = REDUCE / len(SHEET.faces); md_.vertex_group = "free"; md_.vertex_group_factor = 1000.0
    md_.use_collapse_triangulate = True
    ev = ob_r.evaluated_get(bpy.context.evaluated_depsgraph_get()); mr = ev.to_mesh()
    pv = [0] * len(mr.polygons); mr.attributes["gx_piece"].data.foreach_get("value", pv)
    n0 = len(SHEET.faces)
    SHEET.verts = [Vector(v.co) for v in mr.vertices]
    SHEET.faces = [tuple(pl.vertices) for pl in mr.polygons]
    PIECE = [NAMES[k] for k in pv]; SHEET.tags = [0] * len(SHEET.faces)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob_r); bpy.data.meshes.remove(me_r)
    out(f"reduced: {n0} faces to {len(SHEET.faces)} ({len(held)} seam and edge vertices held); pieces {dict(Counter(PIECE))}")


def ang(q):
    """0 at her left side, pi/2 the centre front, pi her right, 3pi/2 the centre back (0..2pi)."""
    return math.atan2(q.y - CY, q.x) % (2 * math.pi)


def rad(q):
    return math.hypot(q.x, q.y - CY)


def vert_pieces():
    vp = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            vp[i].add(n)
    return vp


VP = vert_pieces()
is_band = [bool(VP[i] & set(BANDS)) and not (VP[i] & set(PANELS)) for i in range(len(SHEET.verts))]
is_back = [("Waistband back" in VP[i] or "Skirt back" in VP[i]) for i in range(len(SHEET.verts))]


def along(i, s):
    """Move vertex i by s metres along the ring (positive: toward increasing angle)."""
    q = SHEET.verts[i]
    a, r = ang(q) + s / max(rad(q), .05), rad(q)
    SHEET.verts[i] = Vector((r * math.cos(a), CY + r * math.sin(a), q.z))


# --- the waistband's ends drawn out to the side lines ----------------------------------------------------------------
# MD placed the halves GAP apart at each side line; each end moves GAP/2 to the line, fading over FADE
FADE = .030
band_ids = [i for i in range(len(SHEET.verts)) if is_band[i] or VP[i] & set(BANDS)]
for i in band_ids:
    if not (VP[i] & set(BANDS)):
        continue
    q = SHEET.verts[i]
    a, r = ang(q), rad(q)
    for side in (0.0, math.pi, 2 * math.pi):
        d = (a - side) * r                       # arc from the side line, m
        if abs(d) < FADE + GAP and abs(d) > 1e-6:
            w = max(0.0, 1 - max(abs(d) - GAP / 2, 0) / FADE)
            lip = 0.0      # both sides to the line: her right stitched, her left parted by PULL with the skirt (mini-md2: a jog)
            along(i, -math.copysign(GAP / 2 - lip, d) * w)
# MD remeshed each half, so their end vertices don't line up: at her right the two ends, drawn to the side line, are
# stitched by a strip of faces between their end edges (a zipper by height), so the band is closed cloth there; the
# seam itself is painted. (Drape f's first import stopped them short: the reviewer saw a slit, 2026-12-10.)
oe_b = mdlib.open_edges(SHEET.faces)
ends = {"Waistband front": [], "Waistband back": []}
for e in oe_b:
    for i in e:
        q = SHEET.verts[i]
        if abs(ang(q) - math.pi) * rad(q) < .004:
            for n in ends:
                if VP[i] & {n} and i not in ends[n]:
                    ends[n].append(i)
A = sorted(ends["Waistband front"], key=lambda i: SHEET.verts[i].z)
B = sorted(ends["Waistband back"], key=lambda i: SHEET.verts[i].z)
strip = []
ia = ib = 0
while ia < len(A) - 1 or ib < len(B) - 1:
    if ib >= len(B) - 1 or (ia < len(A) - 1 and SHEET.verts[A[ia + 1]].z <= SHEET.verts[B[ib + 1]].z):
        strip.append((A[ia], A[ia + 1], B[ib])); ia += 1
    else:
        strip.append((A[ia], B[ib + 1], B[ib])); ib += 1
# wind the strip as its neighbours: a face of the front half's end gives the order of its end edge
def winding_ok(f):
    for g in SHEET.faces:
        if f[0] in g and f[1] in g:
            k = g.index(f[0]); return g[(k + 1) % len(g)] != f[1]
    return True
if strip and not winding_ok(strip[0]):
    strip = [(f[0], f[2], f[1]) for f in strip]
SHEET.faces = list(SHEET.faces) + strip
PIECE = list(PIECE) + ["Waistband front"] * len(strip)
out(f"waistband: ends drawn to the side lines; her right stitched by {len(strip)} faces ({len(A)} + {len(B)} end vertices)")

# --- the placket: the left side seam opened from the band's top for PLACKET, the back half lapped over -------------------
ZTOP0 = max(q.z for i, q in enumerate(SHEET.verts) if VP[i] & set(BANDS) and abs(math.sin(ang(q))) < .1 and math.cos(ang(q)) > 0)
Z_PL = ZTOP0 - PLACKET
FRONTS, BACKS = {"Skirt front", "Waistband front"}, {"Skirt back", "Waistband back"}
left_seam = [i for i in range(len(SHEET.verts))
             if VP[i] & FRONTS and VP[i] & BACKS and math.cos(ang(SHEET.verts[i])) > 0 and SHEET.verts[i].z > Z_PL + .004]
# (from 4 mm over the foot: a seam vertex 1 mm over it split into two copies that couldn't part, drape h)
dup = {}
for i in left_seam:
    dup[i] = len(SHEET.verts)
    SHEET.verts.append(SHEET.verts[i].copy())
    VP[dup[i]] = VP[i] & BACKS
    VP[i] = VP[i] & FRONTS
    is_back.append(True)
SHEET.faces = [tuple(dup.get(i, i) for i in f) if n in BACKS else f for f, n in zip(SHEET.faces, PIECE)]
out(f"placket: the left side seam split for {len(left_seam)} vertices above {100 * (Z_PL - SOLE):.1f} cm")

# the two edges of the opening meet on the side line, each bound: each draws back its lip's half-thickness, fading over
# 15 mm (a lapped back edge, 2.3 mm out and 12 mm over the front, crossed the front's gathers 200 times: drape f's import)
EDGE_FADE = .015
PULL = T_BAND / 2 + .0005    # each edge back from the line by its lip's half-thickness: the bound edges butt (mini-md2: 2.2 mm stood 5 mm apart)
near_split = set()
for i, q in enumerate(SHEET.verts):
    a_ = ang(q)
    if math.cos(a_) <= 0 or q.z < Z_PL - .004:
        continue
    d = (2 * math.pi - a_) * rad(q) if a_ > math.pi else -a_ * rad(q)      # arc behind her left side line (m)
    if abs(d) > EDGE_FADE + .004:
        continue
    near_split.add(i)
    w = max(0.0, 1 - abs(d) / EDGE_FADE) * float(np.clip((q.z - Z_PL) / .004, 0, 1))   # the foot, a welded vertex: a bar tack; every split vertex (4 mm up) fully parted
    back = is_back[i] and not (VP[i] & {"Skirt front", "Waistband front"})
    along(i, (-1 if back else 1) * PULL * w)
out(f"placket: the opening's two edges drawn {1000 * PULL:.1f} mm back from the side line; "
    f"{len(near_split)} vertices within {1000 * EDGE_FADE:.0f} mm of it")

# --- thickness ---------------------------------------------------------------------------------------------------------
def neighbours(part):
    nb = defaultdict(set)
    for f in part.faces:
        for k in range(len(f)):
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    return nb


# and both corners where band, panels and side seam meet (her right as well): within 20 mm of a side line, from the
# band's top to 30 mm under its seam (drape f: 19 crossings there that no thinning cleared)
for i, q in enumerate(SHEET.verts):
    a_ = ang(q)
    for side in (0.0, math.pi, 2 * math.pi):
        if abs(a_ - side) * rad(q) < .020 and q.z > ZTOP0 - BAND_D - .030 - (.0 if side else 0):
            near_split.add(i)
    if math.cos(a_) > 0 and min(a_, 2 * math.pi - a_) * rad(q) < .020 and abs(q.z - Z_PL) < .020:
        near_split.add(i)                            # the placket's foot
nb0 = neighbours(SHEET)
for _ in range(4):                                   # MD crumples a corner where seams meet (references/marvelous-designer.md §8)
    for i in near_split:
        if nb0[i] and i not in {j for e in mdlib.open_edges(SHEET.faces) for j in e}:
            SHEET.verts[i] = SHEET.verts[i].lerp(sum((SHEET.verts[j] for j in nb0[i]), Vector()) / len(nb0[i]), .5)
seam_ids = [i for i in range(len(SHEET.verts)) if VP[i] & set(BANDS) and VP[i] & set(PANELS)]
# the band's back on the tape line. MD's collider, its cleft filled to each slice's hull, overshot at the band's height
# (mini-md3: the band 3.8 cm off the centre back at its seam, 1.3 at its top; a tape round her hips stands 2.0-2.8 cm
# off there, 0.7 at the top). Each band vertex in the back half moves in along its radius to the body's own slice hull
# (2D convex hull of the body's horizontal cut, every 5 mm) plus the band's thickness and 1 mm; the seam row moves with
# it and the panels follow the seam, fading over 50 mm below it. Never outward.
import bmesh as _bm
_dg = bpy.context.evaluated_depsgraph_get(); _me = body.evaluated_get(_dg).to_mesh()
def _hull2d(P):
    P = sorted(set(P))
    def half(seq):
        h = []
        for p_ in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p_[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p_[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p_)
        return h
    lo, up = half(P), half(P[::-1])
    return lo[:-1] + up[:-1]
SLICES = {}
for k in range(int((ZTOP0 + .01 - (ZTOP0 - .08)) / .005) + 1):
    z = ZTOP0 - .08 + k * .005
    bm_ = _bm.new(); bm_.from_mesh(_me); bm_.transform(body.matrix_world)
    r_ = _bm.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    P = [(round(v.co.x, 5), round(v.co.y, 5)) for v in r_["geom_cut"] if isinstance(v, _bm.types.BMVert) and abs(v.co.x) < .25]
    bm_.free()
    if len(P) > 10:
        SLICES[z] = _hull2d(P)
def hull_r(a, z):
    """Radius from (0, CY) along angle a to the body's slice hull at the slice nearest z."""
    zz = min(SLICES, key=lambda s: abs(s - z)); H = SLICES[zz]
    d = (math.cos(a), math.sin(a)); best = 0.0
    for k in range(len(H)):
        (x1, y1), (x2, y2) = H[k], H[(k + 1) % len(H)]
        y1 -= CY; y2 -= CY
        den = d[0] * (y2 - y1) - d[1] * (x2 - x1)
        if abs(den) < 1e-12:
            continue
        s = (x1 * (y2 - y1) - y1 * (x2 - x1)) / den
        u = (x1 * d[1] - y1 * d[0]) / den
        if s > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = max(best, s)
    return best
DISP = {}
for i, q in enumerate(SHEET.verts):
    if not (VP[i] & set(BANDS)):
        continue
    a_ = ang(q); back = float(np.clip((-math.sin(a_) - .2) / .3, 0, 1))
    if back <= 0:
        continue
    rt = hull_r(a_, q.z)
    if rt <= 0:
        continue
    r = rad(q); target = rt + T_BAND + .001
    if r > target:
        DISP[i] = (target - r) * back
seam_list = [i for i in seam_ids if i in DISP]
contoured = len(DISP)
for i, dr in DISP.items():
    q = SHEET.verts[i]; a_ = ang(q); r = rad(q) + dr
    SHEET.verts[i] = Vector((r * math.cos(a_), CY + r * math.sin(a_), q.z))
if seam_list:
    SA = np.array([ang(SHEET.verts[i]) for i in seam_list]); SZ = np.array([SHEET.verts[i].z for i in seam_list])
    SD = np.array([DISP[i] for i in seam_list])
    for i, q in enumerate(SHEET.verts):
        if VP[i] & set(BANDS) or not (VP[i] & set(PANELS)):
            continue
        a_ = ang(q); dd = np.abs((SA - a_ + np.pi) % (2 * np.pi) - np.pi) * rad(q)
        k = int(np.argmin(dd))
        if dd[k] > .01:
            continue
        w = max(0.0, 1 - (SZ[k] - q.z) / .050)
        if w > 0:
            r = rad(q) + SD[k] * w
            SHEET.verts[i] = Vector((r * math.cos(a_), CY + r * math.sin(a_), q.z))
out(f"waistband back: {contoured} vertices moved in to the body's slice hull (max {-1000 * min(DISP.values(), default=0):.0f} mm), the panels following")

# the gathering seam: MD crushes 1.5x the band's length into it as pits and slits that every review flagged (code
# v1-v3, mini-md1, mini-md2). The user chose (2026-12-10) to smooth the gathers' top and paint them: within GSEAM under
# the seam the panels' radius is smoothed toward its ring average (fully at the seam, fading out), so the folds start
# as real shape below it; the faces there are tagged gathertop for the painted gathers (stage 6) [mine: 30 mm, 30 rounds]
GSEAM = .045   # 45 mm: at 30 the fold heads just under it pitted (mini-md4)
seam_ids = [i for i in range(len(SHEET.verts)) if VP[i] & set(BANDS) and VP[i] & set(PANELS)]
SP = np.array([tuple(SHEET.verts[i]) for i in seam_ids])
edge0 = {j for e in mdlib.open_edges(SHEET.faces) for j in e}
DSEAM = {}
wgs = {}
for i, q in enumerate(SHEET.verts):
    if VP[i] & set(BANDS) or not nb0.get(i):
        continue
    d = float(np.min(np.linalg.norm(SP - np.array(tuple(q)), axis=1)))
    DSEAM[i] = d
    if d < GSEAM and i not in edge0:
        wgs[i] = (1 - d / GSEAM) ** .5
for _ in range(40):
    new_pos = {}
    for i, w in wgs.items():
        q = SHEET.verts[i]
        avg = sum((SHEET.verts[j] for j in nb0[i]), Vector()) / len(nb0[i])
        r_avg = sum(rad(SHEET.verts[j]) for j in nb0[i]) / len(nb0[i])
        r = rad(q) + (r_avg - rad(q)) * .6 * w
        a_ = ang(q)
        z = q.z + (avg.z - q.z) * .3 * w
        new_pos[i] = Vector((r * math.cos(a_), CY + r * math.sin(a_), z))
    for i, q in new_pos.items():
        SHEET.verts[i] = q
# nothing pulled inside the skin by it: each smoothed vertex kept 3 mm off the body along its outward radius
lifted = 0
for i in wgs:
    q = SHEET.verts[i]
    loc, nrm, _, dist = BT.find_nearest(q)
    if loc is not None and (dist < .003 or (q - loc).dot(nrm) < 0):
        out_dir = Vector((q.x, q.y - CY, 0)).normalized()
        for _ in range(20):
            q = q + out_dir * .001
            loc, nrm, _, dist = BT.find_nearest(q)
            if dist >= .003 and (q - loc).dot(nrm) > 0:
                break
        SHEET.verts[i] = q; lifted += 1
out(f"gathers' top smoothed: {len(wgs)} vertices within {1000 * GSEAM:.0f} mm under the seam, {lifted} kept off the skin")

# the panels' small creases: MD left knife-edge creases in the fold valleys (dark slits in raking light), pits where
# the folds meet the smoothed top, a stepped hem. Taubin smoothing (no shrink) over the panels, the seam row held; the
# open edges smoothed along themselves only [mine: 12 rounds, 0.5 / -0.53]
nbe = defaultdict(set)
for e in mdlib.open_edges(SHEET.faces):
    e = tuple(e)
    for k in range(len(e) - 1):
        nbe[e[k]].add(e[k + 1]); nbe[e[k + 1]].add(e[k])
panel_free = [i for i in range(len(SHEET.verts)) if VP[i] & set(PANELS) and not (VP[i] & set(BANDS)) and nb0.get(i)]
for _ in range(24):
    for lam in (.5, -.53):
        new_pos = {}
        for i in panel_free:
            nn = nbe[i] if i in edge0 else nb0[i]
            if not nn:
                continue
            avg = sum((SHEET.verts[j] for j in nn), Vector()) / len(nn)
            new_pos[i] = SHEET.verts[i] + (avg - SHEET.verts[i]) * lam
        for i, q in new_pos.items():
            SHEET.verts[i] = q
out(f"panels smoothed: {len(panel_free)} vertices, Taubin 24 rounds (12 left sawtooth fold valleys, mini-md4)")
# the band near both side lines: nubs at its top edge's ends and a pimple at her right seam (mini-md3); smoothed the
# same way, the seam row held, the top edge along itself, 30 mm either side of each side line
band_ends = [i for i in range(len(SHEET.verts)) if VP[i] & set(BANDS) and not (VP[i] & set(PANELS)) and nb0.get(i)
             and min(ang(SHEET.verts[i]), abs(ang(SHEET.verts[i]) - math.pi), 2 * math.pi - ang(SHEET.verts[i])) * rad(SHEET.verts[i]) < .030]
for _ in range(10):
    for lam in (.5, -.53):
        new_pos = {}
        for i in band_ends:
            nn = nbe[i] if i in edge0 else nb0[i]
            if nn:
                new_pos[i] = SHEET.verts[i] + (sum((SHEET.verts[j] for j in nn), Vector()) / len(nn) - SHEET.verts[i]) * lam
        for i, q in new_pos.items():
            SHEET.verts[i] = q
seam_set = set(seam_ids)
seam_ends = [i for i in seam_ids if min(ang(SHEET.verts[i]), abs(ang(SHEET.verts[i]) - math.pi), 2 * math.pi - ang(SHEET.verts[i])) * rad(SHEET.verts[i]) < .030]
for _ in range(10):
    for lam in (.5, -.53):
        new_pos = {}
        for i in seam_ends:
            nn = [j for j in nb0[i] if j in seam_set]
            if len(nn) == 2:
                new_pos[i] = SHEET.verts[i] + (sum((SHEET.verts[j] for j in nn), Vector()) / 2 - SHEET.verts[i]) * lam
        for i, q in new_pos.items():
            SHEET.verts[i] = q
out(f"band ends smoothed: {len(band_ends)} vertices; the seam row along itself near the side lines: {len(seam_ends)} (mini-md4: a pimple at her right seam)")

# the hem's corners: MD's side seams drag a point 1.5-2 cm below the hem at each side (mini-md2). Each hem vertex
# lower than the hem round it (the median over 20 degrees, the 8 degrees at the side lines left out) is lifted to it,
# the lift fading over 40 mm up the panel
hem0 = [i for i in edge0 if not (VP[i] & set(BANDS)) and SHEET.verts[i].z < ZTOP0 - .08]
HA = np.array([ang(SHEET.verts[i]) for i in hem0]); HZ = np.array([SHEET.verts[i].z for i in hem0])
def angd(a, b):
    return np.abs((a - b + np.pi) % (2 * np.pi) - np.pi)
side_d = np.minimum(angd(HA, 0.0), angd(HA, np.pi))
lift = {}
for k, i in enumerate(hem0):
    m = (angd(HA, HA[k]) < math.radians(20)) & (side_d > math.radians(8))
    if m.sum() < 3:
        continue
    target = float(np.median(HZ[m]))
    if HZ[k] < target - .003 and math.sin(HA[k]) < .5:        # the sides and back only: the front V slopes on purpose
        lift[k] = target - HZ[k]
lifted_v = 0
if lift:
    LK = np.array(list(lift)); LA = HA[LK]; LZ = HZ[LK]; LL = np.array([lift[k] for k in LK])
    for i, q in enumerate(SHEET.verts):
        if VP[i] & set(BANDS) or not (VP[i] & set(PANELS)):
            continue
        a_ = ang(q); d = angd(LA, a_) * rad(q)
        k = int(np.argmin(d))
        if d[k] > .012:
            continue
        w = max(0.0, 1 - (q.z - LZ[k]) / .040) * (1 - d[k] / .012)
        if w > 0:
            SHEET.verts[i] = Vector((q.x, q.y, q.z + LL[k] * w)); lifted_v += 1
out(f"hem corners: {len(lift)} hem vertices below the hem round them lifted (max {1000 * max(lift.values(), default=0):.0f} mm), {lifted_v} vertices moved")
ulog = mdlib.untangle(SHEET)
out(f"sheet untangled: {ulog if not isinstance(ulog, tuple) else ulog[0][-3:]}")
used = sorted({i for f in SHEET.faces for i in f})
open_v = {i for e in mdlib.open_edges(SHEET.faces) for i in e}
seam_v = {i for i in used if VP[i] & set(BANDS) and VP[i] & set(PANELS)}
THICK = np.array([T_BAND if (VP[i] & set(BANDS) or i in open_v or i in seam_v) else T_PANEL
                  for i in range(len(SHEET.verts))])
N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
nb = neighbours(SHEET)
for _ in range(4):
    N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() if nb[i] else N[i]
         for i in range(len(N))]
HEM_V = {i for i in open_v if not (VP[i] & set(BANDS)) and SHEET.verts[i].z < ZTOP0 - .08}
hem_pts = np.array([tuple(SHEET.verts[i]) for i in HEM_V])


def face_tag(f, n):
    if n in BANDS:
        return TAGS["waistband"]
    c = sum((SHEET.verts[i] for i in f), Vector()) / len(f)
    d = np.min(np.linalg.norm(hem_pts - np.array(tuple(c)), axis=1))
    if d < HEMBAND:
        return TAGS["hemband"]
    ds = float(np.min(np.linalg.norm(SP - np.array(tuple(c)), axis=1)))
    return TAGS["gathertop"] if ds < GSEAM else TAGS["gathers"]


SHEET.tags = [face_tag(f, n) for f, n in zip(SHEET.faces, PIECE)]
def crossing_sheet_verts(part):
    """The sheet vertices (inner face index) behind each pair of crossing faces of a thick part."""
    tree = BVHTree.FromPolygons(part.verts, part.faces)
    n0, hit = len(SHEET.verts), set()
    pairs = [(a, b) for a, b in tree.overlap(tree) if a < b and not set(part.faces[a]) & set(part.faces[b])]
    for a, b in pairs:
        for f in (part.faces[a], part.faces[b]):
            for i in f:
                hit.add(i % n0 if i < 2 * n0 else -1)
    hit.discard(-1)
    return pairs, hit


# where the outer face crosses back through a tight fold, or two bound edges' lips meet, the cloth is thinner there:
# thin it round each crossing (to 60% a round, 0.5 mm at least) and thicken again [mine]
for rnd in range(8):
    PART, SIDE = ml.thick_sheet(SHEET, THICK, LIP, normals=N)
    pairs, hit = crossing_sheet_verts(PART)
    out(f"thickness round {rnd}: {len(pairs)} crossing pairs")
    if not pairs:
        break
    grow = set(hit)
    for _ in range(2):
        for i in list(grow):
            grow |= nb[i]
    for i in grow:
        THICK[i] = max(.0005, THICK[i] * .6)
    if rnd >= 2:                                     # what thinning doesn't clear is a tiny pleat MD folded flat: smooth it out
        edge_v = {j for e in mdlib.open_edges(SHEET.faces) for j in e}
        for _ in range(6):
            for i in grow:
                if nb[i] and i not in edge_v:
                    SHEET.verts[i] = SHEET.verts[i].lerp(sum((SHEET.verts[j] for j in nb[i]), Vector()) / len(nb[i]), .5)
        N2 = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
        for i in grow:
            N[i] = N2[i]
PART.tags = [TAGS["edge"] if s == 2 else (TAGS["lining"] if s == 1 and t != TAGS["waistband"] else t)
             for t, s in zip(PART.tags, SIDE)]
PIECE_IX = [NAMES.index(PIECE[k]) for k in PART.src]
# the underlap: the front panel's extension behind the opening (a placket's underlap), UNDER_W either side of the
# side line from the band's foot down to the placket's end, 1 mm inside the skirt's inner face; hidden from outside,
# it backs the opening so no skin shows between its edges [mine]
UNDER_W, UNDER_IN = .012, .002   # 2 mm inside the inner face: at 1 mm the joined strip crossed the bound edges' rims (26 pairs)
und = ml.Part()
sel = [k for k, f in enumerate(SHEET.faces)
       if PIECE[k] in PANELS and all(SHEET.verts[i].z > Z_PL - .004 for i in f)
       and all(abs(((ang(SHEET.verts[i]) + math.pi) % (2 * math.pi) - math.pi) * rad(SHEET.verts[i])) < UNDER_W for i in f)]
# one strip across the opening: each split pair (the seam vertex and its copy on the back edge) is one underlap
# vertex, between the two (mini-md4's section: two strips, one behind each edge, the gap open behind the opening)
undup = {v: k for k, v in dup.items()}
vmap = {}
for k in sel:
    for i in SHEET.faces[k]:
        key = undup.get(i, i)
        if key not in vmap:
            vmap[key] = len(und.verts)
            if key in dup:
                j = dup[key]
                q = (SHEET.verts[key] + SHEET.verts[j]) / 2
                nn = (N[key] + N[j]).normalized(); tk = max(float(THICK[key]), float(THICK[j]))
                und.verts.append(q - nn * (tk + UNDER_IN))
            else:
                q, nn, tk = SHEET.verts[key], N[key], float(THICK[key])
                # behind the back panel it lies on the back panel's inner face (sewn to it there, mini-md4: "loose");
                # behind the front edge, UNDER_IN clear of it
                on_back = math.sin(ang(q)) < 0 and ang(q) > math.pi
                und.verts.append(q - nn * (tk + (.0004 if on_back else UNDER_IN)))
    und.faces.append(tuple(vmap[undup.get(i, i)] for i in SHEET.faces[k]))
    und.tags.append(TAGS["lining"])
UPART, USIDE = ml.thick_sheet(und, T_PANEL * .6, LIP, normals=[(N[i] + N[dup[i]]).normalized() if i in dup else N[i] for i in sorted(vmap, key=vmap.get)])
nU = len(PART.verts)
PART.verts += UPART.verts
PART.faces += [tuple(i + nU for i in f) for f in UPART.faces]
PART.tags += [TAGS["lining"]] * len(UPART.faces)
SIDE = list(SIDE) + [1] * len(UPART.faces)
PIECE_IX += [1] * len(UPART.faces)
out(f"underlap: {len(und.faces)} faces of the opening's surround, {1000 * UNDER_IN:.1f} mm inside")

used_all = sorted({i for f in PART.faces for i in f})
out(f"thick: {len(PART.verts)} vertices, {len(PART.faces)} faces; bound edges {len(open_v)} v, band {sum(1 for i in used if VP[i] & set(BANDS))} v")

# --- the object ---------------------------------------------------------------------------------------------------------
old = bpy.data.objects.get(NAME)
if old is not None:                                 # the code-built skirt (mini-v3), kept hidden
    keep = bpy.data.collections.get("v3_GX_Mini") or bpy.data.collections.new("v3_GX_Mini")
    if keep.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(keep)
    if "v3_GX_Mini" in bpy.data.objects:
        bpy.data.objects.remove(old)
    else:
        for c in list(old.users_collection):
            c.objects.unlink(old)
        keep.objects.link(old)
        old.name = "v3_GX_Mini"
        old.hide_render = old.hide_viewport = True
    keep.hide_render = keep.hide_viewport = True
o, tris = ml.make_object(NAME, PART, COLL, MAT, tag_attr=ATTR)
for attr, vals in (("GX_Piece", PIECE_IX), ("GX_Side", SIDE)):
    a = o.data.attributes.get(attr) or o.data.attributes.new(attr, "INT", "FACE")
    a.data.foreach_set("value", vals)
o.parent = rig
o.modifiers.new("Armature", "ARMATURE").object = rig
out(f"{NAME}: {tris} triangles")

# --- checks -------------------------------------------------------------------------------------------------------------
me = {NAME: ml.world_mesh(o, True), "body": ml.world_mesh(body, True)}
own, pairs = ml.crossings(me)
out(f"crossings: self {own}; with the body {pairs}")
if OPT.get("where") and own.get(NAME):
    _V, _F = me[NAME]
    _t = BVHTree.FromPolygons(_V, _F, all_triangles=True); _s = ml.keyed(_V, _F)
    for p_, q_ in _t.overlap(_t):
        if p_ < q_ and not (_s[p_] & _s[q_]):
            c = sum((Vector(_V[i]) for i in _F[p_]), Vector()) / 3
            out(f"self-crossing at x {100 * c.x:+.1f} y {100 * (c.y - CY):+.1f} z {100 * (c.z - SOLE):.1f} cm, angle {math.degrees(ang(c)):.0f}")
P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
off = ml.skin_offsets([Vector(p) for p in P], BT)
out(f"off the skin mm: min {off.min():.1f}, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")
arm = np.array([any(g.group in {vg.index for vg in body.vertex_groups if any(s in vg.name for s in
               ("Shoulder", "Elbow", "Wrist", "Finger", "ArmRoll", "Hand"))} and g.weight > 0.5 for g in v.groups)
               for v in body.data.vertices])
B = np.array([tuple(v) for v in BV])[~arm] * 1000
outer = np.array(sorted({i for f, s in zip(PART.faces, SIDE) if s == 0 for i in f}))
hd = mdsew.hull_depth(P[outer] * 1000, B)
out(f"outer face inside the body's hull mm: max {hd.max():.1f}, points deeper than 5 mm: {int((hd > 5).sum())} of {len(outer)}")
zs = (P[:, 2] - SOLE) * 100
out(f"height {zs.min():.1f}-{zs.max():.1f} cm above the sole")
REPORT.write_text(json.dumps(dict(drape=OBJ.name, triangles=tris, crossings_self=own, crossings_body={'+'.join(k): v for k, v in pairs.items()},
                                  skin_min_mm=round(float(off.min()), 2), hull_depth_max_mm=round(float(hd.max()), 1),
                                  placket_cm=[round(100 * (Z_PL - SOLE), 1), round(100 * (ZTOP0 - SOLE), 1)]), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
if "where" in OPT:
    import collections
    Vt, Ft = PART.verts, PART.faces
    tree = BVHTree.FromPolygons(Vt, Ft)
    cnt = collections.Counter()
    zs_ = []
    for a, b in tree.overlap(tree):
        if a < b and not set(Ft[a]) & set(Ft[b]):
            c = sum((Vector(Vt[i]) for i in Ft[a]), Vector()) / len(Ft[a])
            dg = math.degrees(ang(c))
            loc = "left" if (dg < 25 or dg > 335) else "right" if 155 < dg < 205 else f"{int(dg // 30) * 30}"
            cnt[(loc, PIECE_IX[a], SIDE[a], PIECE_IX[b], SIDE[b])] += 1
            zs_.append((Vector(Vt[Ft[a][0]]).z - SOLE) * 100)
    out("crossing pairs by (piece, side) x (piece, side):", cnt.most_common(12))
    if zs_:
        out("their heights cm p5/p50/p95:", np.percentile(zs_, [5, 50, 95]).round(1))
