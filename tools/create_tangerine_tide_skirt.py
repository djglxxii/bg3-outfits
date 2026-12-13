"""Tangerine Tide skirt, clay stage, pass 5 (seams painted): the Marvelous Designer drape v5 (frame 900) brought into the
workbench with its facing, a contour waistband lying over the tucked tee, four flat steel rings and their cloth loops.
No skinning, textures or export.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/create_tangerine_tide_skirt.py -- [--save] [debug] [stop=moves|reduce|skirt]

Pass 5 (the user: "paint the seams on the skirt"): no modelled seam detail. The outer face is the approved drape's own
surface with exactly two local changes, each harmonic or Hermite so nothing beside it is disturbed, and each logged:
  (a) the slits: both edges of each slit brought onto one smooth surface fitted to the cloth 18-60 mm either side
      (the drape laps the front edge 3.6-4.3 mm proud of the side edge) and to one straight-ish line with an even gap,
      the hem corner with them; the move spread harmonically into the cloth round it (zero 50 mm off the slit line and
      35 mm above the bar tack).
  (b) the join under the band: over the top 18 mm the cloth's stand-off off the skin taken on a cubic from the drape's
      own (4.5-5 mm) to the band's outer face at the seam, which takes out the ease bubble the drape gathers under the
      seam (6-8.4 mm off at z 113.5); the top row then exactly onto the band's outer face, so the two meet flush.
Then reduced to a game density with every seam, dart, slit, hem and waist vertex held (so edge loops run along every
seam and dart for the painted lines), and given its full facing, bagged at the hem and slits.

Writes, in collection TT_ClothesItem (BLK_Skirt and the BLK_Ring_* block-out rings hidden; TT_TeeY2K read only):
- TT_Skirt: outer face (the drape), facing T_SKIRT inside it, closed turned edges at the hem and slits, squared seam
  edge at the top. UV "pattern" (per corner: the piece's drafted pattern position, skirt.json mm / 1000, each piece
  in its own frame), TT_Piece (face: 1 centre front, 2 side L, 3 back L, 4 side R, 5 back R), TT_Side (face: 0 outer,
  1 facing, 2 turned edge), TT_SeamLine (point, FLOAT: mm to the nearest seam or dart line), TT_DartLine (point,
  FLOAT: mm to the nearest dart line), TT_SeamId (point, INT: that nearest line, SEAM_IDS); seam edges marked.
- TT_SkirtBand: a contour band: its inner face LIES on the high hip (SKIN_OFF off the skin's tape line) and, over
  the tucked tee, TEE_OFF off the tee's outer face, easing between over EASE below the tee's hem; 2 layers seamed
  at the top (z 117.9); its lower edge seamed to the skirt's top; at the centre back the left end ends on the line
  and the right end runs on under it as an underlap, both layers half thickness there so the outside is flush.
- TT_SkirtRing_L1/L2/R1/R2 and TT_SkirtLoops as pass 4 (sections 7-9), re-seated on the new surface.

Numbers: [brief] the orchestrator's brief; [pattern] projects/tangerine-tide/pattern; [mine] this script's own choice.
Axes: Blender metres, +x the rig's _L side, +y front, z up; heights in cm above the sole.
Writes projects/tangerine-tide-clothes/review/skirt-build.json; measurements are tools/measure_tangerine_tide_skirt.py's.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
from render_tangerine_tide_md_tee import fit_uv  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
SAVE = "--save" in ARGS
DRAPE = ROOT / "reference/game/tangerine-tide/md/drape-v5-900.obj"
PATTERN = ROOT / "projects/tangerine-tide/pattern/skirt.json"
LOG = ROOT / "projects/tangerine-tide-clothes/review/skirt-build.json"
COLL, MAT_CLOTH, MAT_RING = "TT_ClothesItem", "TT_Skirt", "TT_SkirtRing"
TEE = "TT_TeeY2K"
MM = 0.001
SOLE = -0.00676                      # workbench sole, world z [pattern measurements.json]
C0 = (0.0001, -0.0199)               # the hips' centre [pattern body-sections.json]
PANELS = ["Centre front", "Side L", "Back L", "Side R", "Back R"]
PATTERN_NAME = {"Centre front": "centre_front", "Side L": "side_L", "Back L": "back_L", "Side R": "side_R", "Back R": "back_R"}
PIECE_ID = {n: k + 1 for k, n in enumerate(PANELS)}   # TT_Piece: 1..5 the panels, 6 the band, 7 rings, 8 loops
SEAM_NAMES = {(3, 5): "centre back", (1, 2): "front L", (1, 4): "front R", (2, 3): "side L", (4, 5): "side R",
              (3,): "dart L", (5,): "dart R"}
SEAM_IDS = {"centre back": 1, "front L": 2, "front R": 3, "side L": 4, "side R": 5, "dart L": 6, "dart R": 7}

T_SKIRT = 2.0 * MM                   # outer + facing [brief]
KEEP = 0.7 * MM                      # the facing's inner face at least this off the skin [mine]
T_MIN = 0.5 * MM                     # thinnest the cloth may be thinned to clear a crossing [mine]
LIP = 4                              # steps in each half-round edge
REDUCE = int(OPT.get("reduce", 9000))  # sheet triangles kept [mine, as pass 4]
SEAM_SHAPE = (0.45, 0.45)            # a seam's edge: squared, reaching 0.45 x half the thickness past the line [mine]
SEAM_GAP = 0.05 * MM                 # the skirt's top edge to the band's lower edge: a hairline seam [mine]

# (a) the slits [mine unless marked]
SLIT_FIT_A = (18.0, 60.0)            # mm across from the slit line: the cloth the smooth surface is fitted to
SLIT_FIT_UP = 30.0                   # mm above the tack: fitted at every |across| above this
SLIT_ZONE_A, SLIT_ZONE_UP = 50.0, 35.0   # the harmonic zone: zero move past 50 mm across or 35 mm above the tack
SLIT_GAP = 2.4                       # mm between the two edges' outer faces (each turned edge reaches t/2 past it)
SLIT_TAPER = 15.0                    # mm below the tack over which the gap (and the thickness) close to the tack
SLIT_CLEAR = 0.3                     # mm: an edge's thickness is at most the gap less this
SLIT_TIP = 0.1 * MM                  # the thickness at the tack, where the two turned edges meet
# (b) the join under the band [mine]
JOIN_FULL, JOIN_NONE = 12.0, 18.0    # mm below the seam: the stand-off on the cubic within 12, the drape's own past 18 [mine]
JOIN_TH = (45.0, 60.0, 140.0, 155.0)  # |theta|: the cubic only round the sides, where the drape gathers its bubble (none at the
                                     # front and back, where the drape runs smoothly into the seam; at the back the stand-off cubic left ledges) [mine]
JOIN_RES_SIGMA = 6.0                 # degrees: the drape's narrow relief (dart ridges) kept over the smooth cubic, fading to none at the seam [mine]
JOIN_SIGMA = 4.0                     # degrees: the cubic's ends smoothed round the skirt
TOP_FIT = (2.0, 8.0)                 # mm below the seam: the top row's last difference to the band, fully within 2, none past 8
# the band [brief unless marked]
T_BAND = 2.5 * MM                    # [brief: about 2.5]
TOP_Z = 117.90                       # the band's top [brief]
TEE_OFF = 0.6 * MM                   # inner face off the tee's outer face [brief: 0.4-0.8]
SKIN_OFF = 1.0 * MM                  # inner face off the skin's tape line below the tee [brief: 0.7-1.5]
EASE = 8.0                           # mm of height below the tee's hem over which the band eases in [brief: about 8]
TEE_MARGIN = 0.3                     # mm: the ease starts this far below the tee's lowest point [mine]
BAND_SIGMA = 2.0                     # degrees: the contour smoothed round the band [mine]
LAP = 15.0                           # mm: the right end's underlap under the left end [pass 1 brief]
LAP_GAP = 0.15 * MM                  # between the two half layers in the lap [mine]
T_HALF = (T_BAND - LAP_GAP) / 2      # each layer's thickness in the lap, so the outside is flush [mine]
LEFT_END = 0.45                      # mm: the left end's edge line past the centre back [mine]
RIGHT_STEP = (2.5, 0.3)              # mm before the centre back: the right end steps down to the underlap [mine]
LEFT_STEP = (0.8, 2.5)               # mm past the underlap's end: the left end back to full thickness [mine]

# the rings and loops: unchanged from pass 4 (sections 7-9)
RING_RO, RING_RI, RING_T, RING_EDGE = 25.0, 14.0, 2.0, 0.5    # mm [pieces.json v9: 50 outer, 28 hole, 2 thick]
RING_Z = (108.8, 96.9)               # centres, cm [pieces.json v9 stations]
RING_FWD = 40.0                      # mm along the cloth in front of the side line [pieces.json v9]
RING_SEG = 48
LOOP_W, LOOP_T = 12.0, 0.8           # mm [brief pass 2]
G0, G1, GS = 0.15, 0.15, 0.15        # mm: cloth to loop, loop to ring, stacked loop layers [mine]
W_I = G0 + LOOP_T / 2                # the inner layer's centre off the cloth
W_S = W_I + LOOP_T + GS              # a layer stacked on the inner layer
LOOP_CLEAR = G0 + LOOP_T + G1        # a ring's underside off the cloth where a loop passes under it
RING_GAP = 0.15                      # mm: a ring's least gap to the cloth elsewhere [mine]
TAB_END = RING_RO + 20.0             # a loop's folded end 20 mm past the rim [pattern]

log = {"about": __doc__.split("\n\n")[0], "drape": str(DRAPE.relative_to(ROOT)), "pass": 5, "choices_mine": {}}


def out(*a):
    print("OUT", *a, flush=True)


def zcm(z):
    return (z - SOLE) * 100


def zw(cm):
    return SOLE + cm / 100


def theta(p):
    return math.degrees(math.atan2(p[0] - C0[0], p[1] - C0[1]))


def rad(p):
    return math.hypot(p[0] - C0[0], p[1] - C0[1])


def polar_pt(th_deg, r, z):
    t = math.radians(th_deg)
    return Vector((C0[0] + r * math.sin(t), C0[1] + r * math.cos(t), z))


def save(step):
    if SAVE:
        bpy.ops.wm.save_mainfile()
        out("saved after", step, bpy.data.filepath)


def neighbours(faces):
    nb = defaultdict(set)
    for f in faces:
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            nb[a].add(b)
            nb[b].add(a)
    return nb


def smooth_normals(verts, faces, rounds=4):
    N = mdlib.vertex_normals(verts, faces)
    nb = neighbours(faces)
    for _ in range(rounds):
        N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() if nb[i] else N[i]
             for i in range(len(N))]
    return N


def self_pairs(V, F):
    tri, owner = [], []
    for fi, f in enumerate(F):
        for k in range(1, len(f) - 1):
            tri.append((f[0], f[k], f[k + 1]))
            owner.append(fi)
    t = BVHTree.FromPolygons(V, tri, all_triangles=True)
    sets = ml.keyed(V, tri)
    return [(owner[p], owner[q]) for p, q in t.overlap(t) if p < q and not (sets[p] & sets[q])]



def sharp_at_turns(ob, sides):
    """Split the shading where a face (side 0 or 1) meets its turned edge (side 2): smooth across it, the lip's
    downward normals bled into the last row of the face and showed as blotches along the hem under raking light."""
    me = ob.data
    faces_of = {}
    for poly in me.polygons:
        for k in poly.edge_keys:
            faces_of.setdefault(k, []).append(poly.index)
    sharp = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    flags = [False] * len(me.edges)
    n = 0
    for e in me.edges:
        fs = faces_of.get(e.key, ())
        if len(fs) == 2 and sorted((sides[fs[0]], sides[fs[1]])) in ([0, 2], [1, 2]):
            flags[e.index] = True
            n += 1
    sharp.data.foreach_set("value", flags)
    return n

def signed_volume(V, F):
    s = 0.0
    for f in F:
        a = V[f[0]]
        for k in range(1, len(f) - 1):
            s += a.dot(V[f[k]].cross(V[f[k + 1]]))
    return s / 6


def thick_shell(part, thick, normals, shape=None, aim=None, lip=LIP, pinch=()):
    """meshlib.thick_sheet with two more controls per open-edge vertex: shape[i] = (p, k) makes its turned edge a
    squared half round (p < 1) reaching k * thick / 2 past the edge (k < 1: a seam edge, close to its neighbour's);
    aim[i] overrides the direction the edge turns out (a slit's bar tack). Same layout and return as thick_sheet."""
    V, F, T = part.verts, part.faces, part.tags
    N = normals
    n = len(V)
    tk = [float(thick)] * n if np.ndim(thick) == 0 else [float(t) for t in thick]
    shape, aim = shape or {}, aim or {}
    o = ml.Part()
    o.verts = [Vector(v) for v in V] + [V[i] + N[i] * tk[i] for i in range(n)]
    side, src = [], list(range(len(F))) * 2
    for f, t in zip(F, T):
        o.faces.append(tuple(i + n for i in f))
        o.tags.append(t)
        side.append(0)
    for f, t in zip(F, T):
        o.faces.append(tuple(reversed(f)))
        o.tags.append(t)
        side.append(1)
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
        e = aim.get(i, e)
        e = (e - N[i] * e.dot(N[i])).normalized()
        r = tk[i] / 2
        p_, k_ = shape.get(i, (1.0, 1.0))
        ids = [i + n]
        if i in pinch:                   # pass 4: a bar tack: the turned edges meet in the tack's own vertex
            ring[i] = ids + [i] * lip
            continue
        for k in range(1, lip):
            th = math.pi * k / lip
            c_, s_ = math.cos(th), math.sin(th)
            c_ = math.copysign(abs(c_) ** p_, c_)
            s_ = abs(s_) ** p_
            o.verts.append(V[i] + N[i] * (r + r * c_) + e * (k_ * r * s_))
            ids.append(len(o.verts) - 1)
        ids.append(i)
        ring[i] = ids
    for a, b, fi in edges:
        ra, rb = ring[a], ring[b]
        for k in range(lip):
            q_ = []
            for x in (rb[k], ra[k], ra[k + 1], rb[k + 1]):
                if x not in q_:
                    q_.append(x)
            if len(q_) < 3:
                continue
            pk = next((j for j, x in enumerate(q_) if x in pinch), 0)   # a fan from the tack: every piece touches it
            q_ = q_[pk:] + q_[:pk]
            o.faces.append(tuple(q_))
            o.tags.append(T[fi])
            side.append(2)
            src.append(fi)
    o.src = src
    return o, side, ring


def fade(x, lim):
    """1 up to lim[0], 0 from lim[1], a half cosine between (smooth at both ends)."""
    if x <= lim[0]:
        return 1.0
    if x >= lim[1]:
        return 0.0
    return 0.5 * (1 + math.cos(math.pi * (x - lim[0]) / (lim[1] - lim[0])))


def smooth01(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def wrap180(d):
    return (d + 180.0) % 360.0 - 180.0


def gauss_wrap(y, sigma):
    """Gaussian smoothing of a 1-degree periodic series (sigma in degrees)."""
    k = np.arange(-int(3 * sigma) - 1, int(3 * sigma) + 2)
    w = np.exp(-k ** 2 / (2 * sigma ** 2))
    w /= w.sum()
    n = len(y)
    return np.array([sum(w[j] * y[(i + k[j]) % n] for j in range(len(k))) for i in range(n)])


# ============================================================================================ scene
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
ARMG = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula"))}
IS_ARM = [sum(e.weight for e in v.groups if e.group in ARMG) > 0.5 for v in body.data.vertices]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
TRUNK_F = [tuple(p.vertices) for p in body.data.polygons if not any(IS_ARM[i] for i in p.vertices)]
BTT = BVHTree.FromPolygons(BV, TRUNK_F)
for o in bpy.data.objects:
    if o.name == "BLK_Skirt" or o.name.startswith("BLK_Ring_"):
        o.hide_render = True
        o.hide_set(True)
tee = bpy.data.objects[TEE]
TEE_V = [tee.matrix_world @ v.co for v in tee.data.vertices]
TEE_F = [tuple(p.vertices) for p in tee.data.polygons]
TEE_BVH = BVHTree.FromPolygons(TEE_V, TEE_F)
TEE_BOTTOM = min(p.z for p in TEE_V)
log["tee"] = dict(object=TEE, lowest_z_cm=round(zcm(TEE_BOTTOM), 2))

# ============================================================================================ 1. the drape
V, pieces, UVMD = mdlib.read_obj(DRAPE, uv=True)
SHEET, pix, NAMES, flipped, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in pix]
log["drape_in"] = dict(md_vertices=len(V), welded_vertices=len(SHEET.verts), triangles=len(SHEET.faces),
                       per_piece=dict(Counter(PIECE)))
pan = [(f, n) for f, n in zip(SHEET.faces, PIECE) if n != "Waistband"]
used = sorted({i for f, _ in pan for i in f})
remap = {v: k for k, v in enumerate(used)}
PV = [SHEET.verts[i].copy() for i in used]
PF = [tuple(remap[i] for i in f) for f, _ in pan]
PP = [PIECE_ID[n] for _, n in pan]
SEAM_V = {remap[i] for e in SEAMS for i in e if i in remap}            # seams between panels, darts, the centre back
APPROVED = [p.copy() for p in PV]                                    # the approved drape's panels, untouched
E = [(PV[f[k]] - PV[f[(k + 1) % 3]]).length / MM for f in PF for k in range(3)]
log["drape_in"]["panel_edge_mm_p5_p50_p95"] = [round(float(x), 2) for x in np.percentile(E, [5, 50, 95])]
out(f"drape: {len(PV)} panel vertices, {len(PF)} panel triangles, edges {log['drape_in']['panel_edge_mm_p5_p50_p95']} mm")

# the pattern position of every drape vertex in each piece it belongs to (MD writes each vertex's flat place as its
# UV; fitted to the drafted outline as the tee import does)
pat = json.loads(PATTERN.read_text())
OUTL = {p["name"]: np.array(p["points"], float)[:, :2] for p in pat["pieces"]}
key_of = {}                          # the welded index of each MD position, rebuilt exactly as mdlib.garment welds
for p in V:
    key_of.setdefault(tuple(np.round(p, 5)), len(key_of))
FLAT = defaultdict(dict)             # piece id -> {PV index: (x, y) mm}
uv_fit = {}
for mdname, faces in pieces:
    if mdname not in PIECE_ID:
        continue
    us = sorted({i for f in faces for i in f})
    idx = {v: j for j, v in enumerate(us)}
    ec = Counter()
    for f in faces:
        g = [idx[i] for i in f]
        for k in range(len(g)):
            a_, b_ = g[k], g[(k + 1) % len(g)]
            ec[(min(a_, b_), max(a_, b_))] += 1
    bnd = sorted({v for e, c in ec.items() if c == 1 for v in e})
    Fl, res_mean, res_max, choice = fit_uv(UVMD[us], bnd, OUTL[PATTERN_NAME[mdname]])
    uv_fit[mdname] = dict(boundary_residual_mm_mean=round(res_mean, 2), max=round(res_max, 2), choice=[bool(choice[0]), choice[1], choice[2]])
    pid = PIECE_ID[mdname]
    for j, i in enumerate(us):
        w = key_of.get(tuple(np.round(V[i], 5)))
        if w is not None and w in remap:
            FLAT[pid][remap[w]] = (float(Fl[j, 0]), float(Fl[j, 1]))
log["pattern_uv"] = dict(source=str(PATTERN.relative_to(ROOT)), fit=uv_fit)
out("pattern fit:", uv_fit)

# ============================================================================================ 2. the drape's structure
open_e = mdlib.open_edges(PF)
open_v = {i for e in open_e for i in e}
z_hem = min(p.z for p in PV)
nbP = neighbours(PF)
vpP = defaultdict(set)
for f, pid in zip(PF, PP):
    for i in f:
        vpP[i].add(pid)
nbo = defaultdict(list)
for a_, b_ in open_e:
    nbo[a_].append(b_)
    nbo[b_].append(a_)
TACKS_P = [i for i in open_v if len(vpP[i]) > 1 and zw(88) < PV[i].z < zw(104)]
assert len(TACKS_P) == 2, TACKS_P
top_e = [e for e in open_e if PV[e[0]].z > zw(113) and PV[e[1]].z > zw(113)]
loops_ = mdlib.edge_loops(top_e)
assert len(loops_) == 1, [len(L_) for L_ in loops_]
TOP = loops_[0]
seam_row = set(TOP)
st = np.array([theta(PV[i]) for i in TOP])
sz = np.array([PV[i].z for i in TOP])
o_ = np.argsort(st)
st, sz = st[o_], sz[o_]
st_w = np.concatenate([st - 360, st, st + 360])
sz_w = np.concatenate([sz, sz, sz])


def z_seam(th_deg):
    return float(np.interp(th_deg, st_w, sz_w))


ef_p = defaultdict(set)
for f, pid in zip(PF, PP):
    for k in range(3):
        a_, b_ = f[k], f[(k + 1) % 3]
        ef_p[(min(a_, b_), max(a_, b_))].add(pid)
groups_ = defaultdict(list)
for a_, b_ in SEAMS:
    if a_ not in remap or b_ not in remap:
        continue
    a_, b_ = remap[a_], remap[b_]
    if a_ in seam_row and b_ in seam_row:
        continue                                      # the waist seam: the band's
    groups_[tuple(sorted(ef_p[(min(a_, b_), max(a_, b_))]))].append((a_, b_))
assert set(groups_) == set(SEAM_NAMES), sorted(groups_)


def chain_of(edges):
    adj = defaultdict(list)
    for a_, b_ in edges:
        adj[a_].append(b_)
        adj[b_].append(a_)
    ends = [i for i in adj if len(adj[i]) == 1]
    assert len(ends) == 2, ends
    ch = [max(ends, key=lambda i: PV[i].z)]
    prev = None
    while True:
        nx = [j for j in adj[ch[-1]] if j != prev]
        if not nx:
            break
        prev = ch[-1]
        ch.append(nx[0])
    assert len(ch) == len(adj), (len(ch), len(adj))
    return ch


SEAM_CHAINS = {SEAM_NAMES[k]: chain_of(v) for k, v in groups_.items()}
log["seam_lines"] = {nm: dict(vertices=len(ch), top_z_cm=round(zcm(PV[ch[0]].z), 1), bottom_z_cm=round(zcm(PV[ch[-1]].z), 1))
                     for nm, ch in SEAM_CHAINS.items()}


# ============================================================================================ 3. the band's contour
# The band's inner face, as a radius round the hips' centre by angle (1 degree) and height (1 mm): the skin's tape line
# (the convex hull of the trunk's horizontal section: the band bridges the spine's groove as a tape measure does) out
# by SKIN_OFF; over the tee, the hull of the tee's outer face out by TEE_OFF; easing from one to the other over EASE
# below the tee's lowest point at that angle. Each hull is offset along its own normal, then smoothed round.
TG = np.arange(-180.0, 180.0, 1.0)
ZG = np.arange(112.5, 118.65, 0.1)


def section_r(bvh, z, ths=TG):
    """Radius of the first surface met from outside, by angle; nan where missed."""
    r = np.full(len(ths), np.nan)
    for k, t in enumerate(ths):
        d = Vector((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
        o = Vector((C0[0], C0[1], z))
        h = bvh.ray_cast(o + d * 0.6, -d, 0.6)
        if h[0] is not None:
            r[k] = (h[0] - o).length
    return r


def hull_offset_r(r, off):
    """The convex hull of the section points (radius r by TG), offset outward by `off` (m) along its normal, as a
    radius by TG."""
    m = ~np.isnan(r)
    t = np.radians(TG[m])
    P = np.stack([np.sin(t) * r[m], np.cos(t) * r[m]], 1)
    o = np.lexsort((P[:, 1], P[:, 0]))
    P = P[o]

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in P[::-1]:
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    H = np.array(lo[:-1] + up[:-1])                       # counter-clockwise
    seg = np.linalg.norm(np.roll(H, -1, 0) - H, axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    s = np.arange(0, L[-1], 0.0005)                         # 0.5 mm along the hull
    Hc = np.vstack([H, H[:1]])
    Q = np.stack([np.interp(s, L, Hc[:, 0]), np.interp(s, L, Hc[:, 1])], 1)
    D = np.roll(Q, -4, 0) - np.roll(Q, 4, 0)
    N = np.stack([D[:, 1], -D[:, 0]], 1)
    N /= np.linalg.norm(N, axis=1)[:, None]
    if (N * Q).sum(1).mean() < 0:
        N = -N
    Q = Q + N * off
    a = np.degrees(np.arctan2(Q[:, 0], Q[:, 1]))
    rr = np.linalg.norm(Q, axis=1)
    o = np.argsort(a)
    a, rr = a[o], rr[o]
    a = np.concatenate([a - 360, a, a + 360])
    rr = np.concatenate([rr, rr, rr])
    return np.interp(TG, a, rr)


SKIN_C = np.array([gauss_wrap(hull_offset_r(section_r(BTT, zw(z)), SKIN_OFF), BAND_SIGMA) for z in ZG])
TEE_RAW = np.array([section_r(TEE_BVH, zw(z)) for z in ZG])
hit = ~np.isnan(TEE_RAW)
z_tb = np.array([ZG[np.flatnonzero(hit[:, k])[0]] if hit[:, k].any() else np.nan for k in range(len(TG))])
assert not np.isnan(z_tb).any(), "the tee does not reach round"
full_rows = np.flatnonzero(hit.all(1))
k_full = int(full_rows[0])
Z_FULL = float(ZG[k_full])
TEE_C = np.full_like(SKIN_C, np.nan)
for k in range(k_full, len(ZG)):
    # pass 5, second try: the tee at this height only (ZG rows are 1 mm apart; the first try took +-5 rows, +-5 mm,
    # which held the band 2-3 mm off the tee at the sides, where the tee tapers 6 mm per cm); the band's rows over
    # the tee are about 1 mm apart, so its chords do not cut into the tee
    TEE_C[k] = gauss_wrap(hull_offset_r(TEE_RAW[k], TEE_OFF), BAND_SIGMA)
# below the full row: the tee's widest radius from its lowest point up to 2 mm above the full row, held (the first try
# took 16 rows, 16 mm, and stood the band out over the tee's hem at the front)
win = TEE_RAW[:min(k_full + 3, len(ZG))]
FROZEN = gauss_wrap(hull_offset_r(np.nanmax(win, 0), TEE_OFF), BAND_SIGMA)
Z_EASE_TOP = gauss_wrap(z_tb, 3.0) - TEE_MARGIN / 10                  # cm, by angle: the ease ends here, going up
log["band_contour"] = dict(tee_lowest_cm=dict(min=round(float(z_tb.min()), 2), max=round(float(z_tb.max()), 2)),
                           tee_full_round_from_cm=round(Z_FULL, 2), skin_offset_mm=SKIN_OFF / MM, tee_offset_mm=TEE_OFF / MM,
                           ease_mm=EASE, smoothed_deg=BAND_SIGMA)


def _interp_t(arr, th):
    """arr by TG (periodic), at angle th."""
    f = (wrap180(th) + 180.0) % 360.0
    k0 = int(math.floor(f)) % 360
    u = f - math.floor(f)
    return arr[k0] * (1 - u) + arr[(k0 + 1) % 360] * u


def _interp_tz(tab, th, zcm_):
    f = (zcm_ - ZG[0]) / 0.1
    k0 = min(max(int(math.floor(f)), 0), len(ZG) - 2)
    u = min(max(f - k0, 0.0), 1.0)
    a = _interp_t(tab[k0], th)
    b = _interp_t(tab[k0 + 1], th)
    return a * (1 - u) + b * u


def r_in(th, zcm_):
    """The band's inner face: radius (m) at angle th (deg) and height zcm_ (cm)."""
    skin = _interp_tz(SKIN_C, th, zcm_)
    ze = _interp_t(Z_EASE_TOP, th)
    if zcm_ >= Z_FULL:
        tee_r = _interp_tz(TEE_C, th, zcm_)
        tee_r = tee_r + (_interp_t(FROZEN, th) - tee_r) * (1 - smooth01((zcm_ - Z_FULL) / 0.2))   # 2 mm blend
    else:
        tee_r = _interp_t(FROZEN, th)
    if zcm_ >= ze:
        return max(tee_r, skin)
    w = smooth01((zcm_ - (ze - EASE / 10)) / (EASE / 10))
    return max(skin, skin + (tee_r - skin) * w)


def P_in(th, zcm_):
    return polar_pt(th, r_in(th, zcm_), zw(zcm_))


def n_in(th, zcm_):
    """The inner face's outward normal (finite differences: 0.5 degree round, 0.5 mm up)."""
    a = P_in(th + 0.5, zcm_) - P_in(th - 0.5, zcm_)
    b = P_in(th, zcm_ + 0.05) - P_in(th, zcm_ - 0.05)
    n = b.cross(a).normalized()
    radial = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
    return n if n.dot(radial) > 0 else -n


def P_out(th, zcm_, t=T_BAND):
    return P_in(th, zcm_) + n_in(th, zcm_) * t


def out_r_at(th, z_world, t=T_BAND):
    """Radius of the band's outer face at world height z_world (the inner point found so its offset lands there)."""
    zc = zcm(z_world)
    for _ in range(3):
        q = P_out(th, zc, t)
        zc -= (q.z - z_world) / 0.01
    q = P_out(th, zc, t)
    return rad(q)


# ============================================================================================ 4. the two local changes
SNAP = {"drape": [tuple(p) for p in PV]}
# (a) the slits
slit_log = {}
TACK_INFO = {}
for t in TACKS_P:
    T = PV[t]
    side = "L" if theta(T) > 0 else "R"
    sidep = 2 if side == "L" else 4
    front_seam = SEAM_CHAINS["front " + side]
    # the reference line: the front seam's angle by height above the tack, carried straight on below it
    fz = np.array([PV[i].z for i in front_seam if PV[i].z > T.z])
    fth = np.array([theta(PV[i]) for i in front_seam if PV[i].z > T.z])
    m_ = fz < T.z + 0.06
    c_ref = np.polyfit((fz[m_] - T.z) / MM, fth[m_] - theta(T), 1)

    def th_ref(z):
        return theta(T) + float(np.polyval(c_ref, (z - T.z) / MM)) * (1.0 if z > T.z else 0.0)

    def across(p):
        return math.radians(wrap180(theta(p) - th_ref(p.z))) * rad(p) / MM

    A = np.array([across(p) for p in PV])
    H = np.array([(p.z - T.z) / MM for p in PV])
    R = np.array([rad(p) for p in PV]) / MM
    # the two edges (open edges walked down from the tack)
    edges = {}
    for n0 in nbo[t]:
        path = [t, n0]
        while True:
            nx = [j for j in nbo[path[-1]] if j != path[-2]]
            if not nx:
                break
            d = PV[nx[0]] - PV[path[-1]]
            if abs(d.z) < 0.5 * math.hypot(d.x, d.y):
                break
            path.append(nx[0])
        pid = (vpP[path[1]] - {0}).pop() if len(vpP[path[1]]) == 1 else None
        edges[pid] = path[1:]
    assert set(edges) == {1, sidep}, edges.keys()
    # the smooth surface across the slit: radius as a cubic in (across, up) with a crease term along the line (pass 5:
    # tried without the crease: the fit missed the drape by 1.3-1.5 mm rms and moved the slit cloth up to 11.7 mm; the
    # crease stays, so near the tack the two panels keep the seam's angle)
    fit = [i for i in range(len(PV)) if abs(A[i]) < SLIT_FIT_A[1] and H[i] < SLIT_FIT_UP + 30 and H[i] > (z_hem - T.z) / MM - 1
           and (abs(A[i]) > SLIT_FIT_A[0] or H[i] > SLIT_FIT_UP)]

    def basis(a, h):
        aa = np.abs(a)
        return np.stack([np.ones_like(a), a, h, a * a, a * h, h * h, aa, aa * h, a ** 3, h ** 3, a * a * h, a * h * h], -1)
    cS, *_ = np.linalg.lstsq(basis(A[fit], H[fit]), R[fit], rcond=None)
    res = R[fit] - basis(A[fit], H[fit]) @ cS
    # the edges' middle line and the gap: the line a quadratic through the tack, fitted to the drape edges' middle
    ef, es = edges[1], edges[sidep]
    hf, af = H[ef], A[ef]
    hs, as_ = H[es], A[es]
    hh = np.linspace(max(hf.min(), hs.min()), -1.0, 40)
    mid = (np.interp(hh, hf[::-1], af[::-1]) + np.interp(hh, hs[::-1], as_[::-1])) / 2
    cl, *_ = np.linalg.lstsq(np.stack([hh, hh * hh], 1), mid, rcond=None)
    sgn_f = 1.0 if af.mean() > as_.mean() else -1.0

    def gap(h):
        return SLIT_GAP * smooth01(-h / SLIT_TAPER)

    before_step = [float(np.interp(h_, hf[::-1], R[ef][::-1]) - np.interp(h_, hs[::-1], R[es][::-1])) for h_ in hh]
    DISP = [Vector() for _ in PV]
    fixed = set()
    targets = []
    for pid, path in ((1, ef), (sidep, es)):
        s_ = sgn_f if pid == 1 else -sgn_f
        for i in path:
            h = H[i]
            a_t = cl[0] * h + cl[1] * h * h + s_ * gap(h) / 2
            r_t = float(basis(np.array([a_t]), np.array([h]))[0] @ cS) * MM
            th_t = th_ref(PV[i].z) + math.degrees(a_t * MM / r_t)
            q = polar_pt(th_t, r_t, PV[i].z)
            DISP[i] = q - PV[i]
            fixed.add(i)
            targets.append((pid, i))
    r_t = float(basis(np.array([0.0]), np.array([0.0]))[0] @ cS) * MM
    DISP[t] = polar_pt(theta(T), r_t, T.z) - T
    fixed.add(t)
    free = [i for i in range(len(PV)) if i not in fixed and abs(A[i]) < SLIT_ZONE_A and H[i] < SLIT_ZONE_UP]
    for it in range(4000):
        dmax = 0.0
        for i in free:
            new = sum((DISP[j] for j in nbP[i]), Vector()) / len(nbP[i])
            dmax = max(dmax, (new - DISP[i]).length)
            DISP[i] = new
        if dmax < 2e-8:
            break
    mv = np.array([DISP[i].length for i in free + sorted(fixed)]) / MM
    # the hem corner behind the slit: the side edge's lowest vertex against the cloth 30-45 mm behind it [brief pass 1]
    corner = es[-1]

    def standoff_behind(Pos, i):
        p = Pos[i]
        ring_ = [j for j in range(len(PV)) if abs(PV[j].z - PV[i].z) < 0.004 and 30 < abs(A[j] - A[i]) < 45
                 and np.sign(A[j] - A[i]) == np.sign(A[i] - cl[0] * H[i])]
        return (rad(p) - float(np.mean([rad(Pos[j]) for j in ring_]))) / MM if ring_ else None
    c_before = standoff_behind(PV, corner)
    r_fit_c = float(basis(np.array([A[corner]]), np.array([H[corner]]))[0] @ cS)
    c_res_before = R[corner] - r_fit_c
    for i in range(len(PV)):
        PV[i] = PV[i] + DISP[i]
    c_after = standoff_behind(PV, corner)
    after_step = [float(np.interp(h_, hf[::-1], np.array([rad(PV[i]) for i in ef])[::-1] / MM)
                        - np.interp(h_, hs[::-1], np.array([rad(PV[i]) for i in es])[::-1] / MM)) for h_ in hh]
    TACK_INFO[side] = dict(z=T.z, line=[float(x) for x in cl], th_ref=[float(x) for x in c_ref], sgn_front=sgn_f)
    slit_log[side] = dict(tack_z_cm=round(zcm(T.z), 2), slit_length_mm=round((T.z - min(PV[i].z for i in ef + es)) / MM, 1),
                          surface_fit_rms_mm=round(float(np.sqrt((res ** 2).mean())), 2), fit_points=len(fit),
                          front_edge_proud_of_side_mm=dict(before_max=round(max(before_step), 2), after_max_abs=round(max(abs(x) for x in after_step), 2)),
                          gap_mm=dict(full=SLIT_GAP, taper_mm=SLIT_TAPER), vertices_moved=len(free) + len(fixed), iterations=it + 1,
                          move_mm=dict(max=round(float(mv.max()), 2), p99=round(float(np.percentile(mv, 99)), 2)),
                          hem_corner_off_the_smooth_surface_mm=dict(before=round(float(c_res_before), 2),
                                                                    after=round(rad(PV[corner]) / MM - float(basis(np.array([A[corner]]), np.array([H[corner]]))[0] @ cS), 2)),
                          hem_corner_radius_vs_cloth_30_45mm_behind_mm=dict(before=None if c_before is None else round(c_before, 2),
                                                                            after=None if c_after is None else round(c_after, 2)))
    out(f"slit {side}: {slit_log[side]}")
log["slits"] = slit_log
SNAP["slits"] = [tuple(p) for p in PV]

# (b) the join under the band. The drape stands an even 4.5-5 mm off the skin up to about 12 mm under the seam, then
# bulges out (6-8.4 mm off at z 113.5, theta 60-135: the waist's ease gathered under the seam) and turns in sharply to
# the seam row [measured: stand-off profiles, pass 5]. Over the top JOIN_NONE the stand-off is taken on a cubic
# (Hermite in height, per 1-degree column, smoothed round) from the drape's own stand-off and slope at JOIN_NONE to the
# band's outer face's at the seam, each vertex moved along the radius (by the change over the radius's share of the
# skin's normal), the move faded in from JOIN_NONE to JOIN_FULL; then the top row exactly onto the band's outer face.
# (A cubic in radius carried 40 mm down, pass 5's first try, moved the cloth up to 10.8 mm toward the skin over the
# high hip's own shelf.)
below = np.array([(z_seam(theta(p)) - p.z) / MM for p in PV])
TH = np.array([theta(p) for p in PV])
zone_j = np.flatnonzero(below < JOIN_NONE + 6)
SO = np.full(len(PV), np.nan)
for i in zone_j:
    SO[i] = BTT.find_nearest(PV[i])[3] / MM
da, sa = np.zeros(360), np.zeros(360)
for k, t_ in enumerate(TG):
    for wth in (2.0, 4.0, 8.0):
        m_ = (np.abs((TH - t_ + 180) % 360 - 180) < wth) & (below > JOIN_NONE - 4) & (below < JOIN_NONE + 4)
        if m_.sum() >= 4:
            break
    c = np.polyfit(-below[m_], SO[m_], 1)
    sa[k], da[k] = c[0], np.polyval(c, -JOIN_NONE)
da, sa = gauss_wrap(da, JOIN_SIGMA), gauss_wrap(sa, JOIN_SIGMA)
dS, sS = np.zeros(360), np.zeros(360)
for k, t_ in enumerate(TG):
    zs_ = zw(zcm(z_seam(t_)))
    v_ = [BTT.find_nearest(polar_pt(t_, out_r_at(t_, zs_ + dz), zs_ + dz))[3] / MM for dz in (-0.001, 0.0, 0.001)]
    dS[k], sS[k] = v_[1], (v_[2] - v_[0]) / 2.0
dS, sS = gauss_wrap(dS, JOIN_SIGMA), gauss_wrap(sS, JOIN_SIGMA)


def so_target(th_, b_):
    x = (JOIN_NONE - max(b_, 0.0)) / JOIN_NONE
    p0, m0, p1, m1 = _interp_t(da, th_), _interp_t(sa, th_) * JOIN_NONE, _interp_t(dS, th_), _interp_t(sS, th_) * JOIN_NONE
    return (2 * x ** 3 - 3 * x ** 2 + 1) * p0 + (x ** 3 - 2 * x ** 2 + x) * m0 + (-2 * x ** 3 + 3 * x ** 2) * p1 + (x ** 3 - x ** 2) * m1


# the drape's narrow relief (a dart's ridge, the gathers' ripples): its stand-off less its own mean round the skirt
# (Gaussian, JOIN_RES_SIGMA, within 1.5 mm of height); kept over the cubic in full at JOIN_NONE, none at the seam, so
# a dart's ridge tapers out into the band (cut off at 12-18 mm, it ended in a bump: pass 5's first try)
RES = {}
zj = [i for i in zone_j if below[i] < JOIN_NONE]
ZJ = np.array([PV[i].z for i in zone_j])
for i in zj:
    m_ = (np.abs(ZJ - PV[i].z) < 0.0015)
    dth = (TH[zone_j][m_] - TH[i] + 180) % 360 - 180
    g = np.exp(-dth ** 2 / (2 * JOIN_RES_SIGMA ** 2)) * (np.abs(dth) < 3 * JOIN_RES_SIGMA)
    RES[i] = SO[i] - float((g * SO[zone_j][m_]).sum() / g.sum())
JD = {}
for rnd_ in range(3):                # the move along the radius changes the stand-off by its share of the normal: 3 rounds
    for i in zone_j:
        b_ = below[i]
        if b_ >= JOIN_NONE:
            continue
        q, n_, _, d_ = BTT.find_nearest(PV[i])
        u = Vector((PV[i].x - C0[0], PV[i].y - C0[1], 0)).normalized()
        w_ = fade(b_, (JOIN_FULL, JOIN_NONE)) * smooth01((abs(TH[i]) - JOIN_TH[0]) / (JOIN_TH[1] - JOIN_TH[0])) * \
            smooth01((JOIN_TH[3] - abs(TH[i])) / (JOIN_TH[3] - JOIN_TH[2]))
        tgt = (so_target(TH[i], b_) + RES[i] * (max(b_, 0.0) / JOIN_NONE)) * w_ + SO[i] * (1 - w_)
        dd = tgt - d_ / MM
        step = dd / max(0.4, u.dot(n_))
        PV[i] = PV[i] + u * (step * MM)
        JD[i] = JD.get(i, 0.0) + step
jd = np.array(list(JD.values()))
log["join_standoff"] = dict(vertices=len(JD), full_within_mm=JOIN_FULL, none_past_mm=JOIN_NONE, smoothed_deg=JOIN_SIGMA,
                            radial_move_mm=dict(inward_max=round(float(-jd.min()), 2), outward_max=round(float(jd.max()), 2),
                                                p99_abs=round(float(np.percentile(np.abs(jd), 99)), 2)),
                            band_seam_standoff_mm=dict(min=round(float(dS.min()), 2), max=round(float(dS.max()), 2)))
out("join stand-off:", log["join_standoff"])
RR = np.array([rad(p) for p in PV]) / MM
top_th = np.array([theta(PV[i]) for i in TOP])
top_d = np.array([out_r_at(theta(PV[i]), PV[i].z) / MM - RR[i] for i in TOP])
o_ = np.argsort(top_th)
tt_w = np.concatenate([top_th[o_] - 360, top_th[o_], top_th[o_] + 360])
td_w = np.concatenate([top_d[o_]] * 3)
join_moves = []
for i in range(len(PV)):
    b_ = below[i]
    if b_ >= TOP_FIT[1]:
        continue
    dr = (float(np.interp(TH[i], tt_w, td_w)) if i not in seam_row else float(top_d[list(TOP).index(i)])) * fade(b_, TOP_FIT)
    if abs(dr) > 1e-6:
        d = Vector((PV[i].x - C0[0], PV[i].y - C0[1], 0)).normalized()
        PV[i] = PV[i] + d * (dr * MM)
        join_moves.append(dr)
jm = np.abs(np.array(join_moves))
log["join"] = dict(vertices=len(join_moves), full_within_mm=TOP_FIT[0], none_past_mm=TOP_FIT[1],
                   top_row_to_band_mm=dict(min=round(float(top_d.min()), 2), max=round(float(top_d.max()), 2)),
                   radial_move_mm=dict(max=round(float(jm.max()), 2), p99=round(float(np.percentile(jm, 99)), 2),
                                       median=round(float(np.median(jm)), 2), inward_max=round(float(-min(join_moves)), 2),
                                       outward_max=round(float(max(join_moves)), 2)))
out("join:", log["join"])
SNAP["moved"] = [tuple(p) for p in PV]
mv_all = np.array([(PV[i] - APPROVED[i]).length for i in range(len(PV))]) / MM
log["moved_from_drape_dense_mm"] = dict(max=round(float(mv_all.max()), 2), p99=round(float(np.percentile(mv_all, 99)), 2),
                                        over_1mm=int((mv_all > 1).sum()), of=len(PV))
if OPT.get("stop") == "moves":
    raise SystemExit(0)

# ============================================================================================ 5. a game density: collapse, then even
held0 = open_v | SEAM_V | seam_row
FULL = PV
FULL_BVH = BVHTree.FromPolygons(FULL, PF)
FKD = KDTree(len(FULL))
for i, p in enumerate(FULL):
    FKD.insert(p, i)
FKD.balance()


def reduce(held):
    """Edge collapse to REDUCE triangles with `held` (drape vertex ids) kept, then evened: each free vertex toward
    its neighbours' middle within its tangent plane, back onto the drape. Returns the kept sheet and its numbers."""
    me_r = bpy.data.meshes.new("TT_reduce")
    me_r.from_pydata([tuple(p) for p in PV], [], PF)
    me_r.update()
    att = me_r.attributes.new("tt_piece", "INT", "FACE")
    att.data.foreach_set("value", PP)
    ob_r = bpy.data.objects.new("TT_reduce", me_r)
    bpy.context.scene.collection.objects.link(ob_r)
    vg = ob_r.vertex_groups.new(name="free")
    vg.add([i for i in range(len(PV)) if i not in held], 1.0, "REPLACE")
    md_ = ob_r.modifiers.new("dec", "DECIMATE")
    md_.decimate_type = "COLLAPSE"
    md_.ratio = min(1.0, REDUCE / len(PF))
    md_.vertex_group = "free"
    md_.vertex_group_factor = 1000.0
    md_.use_collapse_triangulate = True
    ev = ob_r.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mr = ev.to_mesh()
    pv = [0] * len(mr.polygons)
    mr.attributes["tt_piece"].data.foreach_get("value", pv)
    SV = [Vector(v.co) for v in mr.vertices]
    SF = [tuple(p.vertices) for p in mr.polygons]
    SP = list(pv)
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob_r)
    bpy.data.meshes.remove(me_r)
    kd = KDTree(len(SV))
    for i, p in enumerate(SV):
        kd.insert(p, i)
    kd.balance()
    HELD, SEAM_ROW, lost = set(), set(), 0
    for i in held:
        co, j, d = kd.find(PV[i])
        if d < 1e-7:
            HELD.add(j)
            if i in seam_row:
                SEAM_ROW.add(j)
        else:
            lost += 1
    nbS = neighbours(SF)
    free = [i for i in range(len(SV)) if i not in HELD]
    for _ in range(6):
        N = mdlib.vertex_normals(SV, SF)
        new = {}
        for i in free:
            avg = sum((SV[j] for j in nbS[i]), Vector()) / len(nbS[i])
            d = (avg - SV[i]) * 0.5
            d -= N[i] * d.dot(N[i])
            q = FULL_BVH.find_nearest(SV[i] + d)[0]
            new[i] = q if q is not None else SV[i] + d
        for i, q in new.items():
            SV[i] = q
    RED_BVH = BVHTree.FromPolygons(SV, SF)
    d1 = np.array([(p - RED_BVH.find_nearest(p)[0]).length for p in FULL]) / MM
    return SV, SF, SP, HELD, SEAM_ROW, lost, d1, nbS


held = set(held0)
for attempt in range(6):
    SV, SF, SP, HELD, SEAM_ROW, held_lost, d1, nbS = reduce(held)
    bad = np.flatnonzero(d1 > 0.45)
    folds = self_pairs(SV, SF)
    out(f"reduce {attempt}: {len(SF)} triangles, held {len(HELD)} ({held_lost} lost); drape off it: max {d1.max():.2f} mm, "
        f"{len(bad)} points over 0.45; {len(folds)} folds")
    if not len(bad) and not folds:
        break
    for k in bad:                                  # keep the drape's own vertices round each point it strayed from
        for co, j, d in FKD.find_range(FULL[k], 0.008):
            held.add(j)
    for a_, b_ in folds:                           # and round each fold
        for co, j, d in FKD.find_range(sum((SV[i] for i in SF[a_]), Vector()) / 3, 0.010):
            held.add(j)
log["density"] = dict(drape_panel_triangles=len(PF), kept_sheet_triangles=len(SF),
                      held_vertices=len(HELD), held_lost=held_lost, reduce_attempts=attempt + 1,
                      held_for_shape=len(held - held0))
E = [(SV[f[k]] - SV[f[(k + 1) % 3]]).length / MM for f in SF for k in range(3)]
log["density"]["kept_edge_mm_p5_p50_p95"] = [round(float(x), 2) for x in np.percentile(E, [5, 50, 95])]
log["density"]["drape_to_kept_surface_mm"] = dict(p99=round(float(np.percentile(d1, 99)), 3), max=round(float(d1.max()), 3))
out(f"kept surface: edges {log['density']['kept_edge_mm_p5_p50_p95']} mm; drape to it p99 {np.percentile(d1, 99):.3f} max {d1.max():.3f} mm")
# vertices within 0.1 mm of a bar tack are welded to it (a sliver at the tack crossed the other edge, pass 4)
_bm = bmesh.new()
_lay = _bm.faces.layers.int.new("piece")
_bv = [_bm.verts.new(p) for p in SV]
for f, pid in zip(SF, SP):
    _bm.faces.new([_bv[i] for i in f])[_lay] = pid
_open = {i for e in mdlib.open_edges(SF) for i in e}
_vp = defaultdict(set)
for f, pid in zip(SF, SP):
    for i in f:
        _vp[i].add(pid)
_tk_ids = [i for i in _open if len(_vp[i]) > 1 and zw(88) < SV[i].z < zw(104)]
_near = {i for i in range(len(SV)) for t in _tk_ids if i != t and (SV[i] - SV[t]).length < 0.0001}
if _near:
    _map = {_bv[i]: _bv[min(_tk_ids, key=lambda t: (SV[t] - SV[i]).length)] for i in _near}
    bmesh.ops.weld_verts(_bm, targetmap=_map)
    _bm.verts.index_update()
    _old = list(SV)
    SV = [v.co.copy() for v in _bm.verts]
    SF = [tuple(v.index for v in f.verts) for f in _bm.faces]
    SP = [f[_lay] for f in _bm.faces]
    _kd = KDTree(len(SV))
    for i, p in enumerate(SV):
        _kd.insert(p, i)
    _kd.balance()
    SEAM_ROW = {_kd.find(_old[i])[1] for i in SEAM_ROW}
    HELD = {_kd.find(_old[i])[1] for i in HELD}
    nbS = neighbours(SF)
_bm.free()
log["density"]["welded_at_tacks"] = len(_near)
if OPT.get("stop") == "reduce":
    raise SystemExit(0)

# ============================================================================================ 6. pattern UVs and the paint lines
kdS = KDTree(len(SV))
for i, p in enumerate(SV):
    kdS.insert(p, i)
kdS.balance()
SV_CHAINS = {}
for nm, ch in SEAM_CHAINS.items():
    m_ = []
    for i in ch:
        co, j, d = kdS.find(PV[i])
        assert d < 0.0002, (nm, d)
        m_.append(j)
    SV_CHAINS[nm] = m_
nb_S0 = neighbours(SF)
for nm, m_ in SV_CHAINS.items():                      # every seam and dart line is a run of the mesh's own edges
    for a_, b_ in zip(m_, m_[1:]):
        assert a_ == b_ or b_ in nb_S0[a_], (nm, a_, b_)
# per piece, the moved drape's triangles with their pattern corners: each kept vertex's pattern place in each piece
# it belongs to, barycentric in the nearest triangle of that piece
PBVH = {}
for pid in PIECE_ID.values():
    fl = [f for f, p in zip(PF, PP) if p == pid]
    PBVH[pid] = (BVHTree.FromPolygons(PV, fl), fl)
vpS = defaultdict(set)
for f, pid in zip(SF, SP):
    for i in f:
        vpS[i].add(pid)
SFLAT = {}
for i, p in enumerate(SV):
    for pid in vpS[i]:
        bv_, fl = PBVH[pid]
        q, _, fi, _ = bv_.find_nearest(p)
        a, b, c = fl[fi]
        w_ = barycentric_transform(q, PV[a], PV[b], PV[c], Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
        FA, FB, FC = (FLAT[pid].get(j) for j in (a, b, c))
        assert None not in (FA, FB, FC), (pid, a, b, c)
        SFLAT[(pid, i)] = (FA[0] * w_.x + FB[0] * w_.y + FC[0] * w_.z, FA[1] * w_.x + FB[1] * w_.y + FC[1] * w_.z)


def seg_dist(P, Q):
    """Distance (mm) from each point of P (n, 3) to the polyline Q (m, 3)."""
    A, B = Q[:-1], Q[1:]
    e = B - A
    ll = np.maximum((e ** 2).sum(1), 1e-18)
    out_ = np.full(len(P), np.inf)
    for s in range(0, len(P), 2000):
        Pc = P[s:s + 2000]
        t = np.clip(((Pc[:, None, :] - A[None]) * e[None]).sum(2) / ll[None], 0, 1)
        X = A[None] + t[..., None] * e[None]
        out_[s:s + 2000] = np.sqrt(((Pc[:, None, :] - X) ** 2).sum(2)).min(1)
    return out_ / MM


SVa = np.array([tuple(p) for p in SV])
DIST = {nm: seg_dist(SVa, np.array([tuple(SV[i]) for i in m_])) for nm, m_ in SV_CHAINS.items()}
names_ = list(DIST)
Dm = np.stack([DIST[n] for n in names_], 1)
SEAM_D = Dm.min(1)
SEAM_ID = np.array([SEAM_IDS[names_[k]] for k in Dm.argmin(1)])
DART_D = np.minimum(DIST["dart L"], DIST["dart R"])

# ============================================================================================ 7. the facing: thickness inward
NS = smooth_normals(SV, SF, 4)
gap_ = []
for i, p in enumerate(SV):
    q, n, _, d = BTT.find_nearest(p)
    g = d if (p - q).dot(n) > 0 else -d
    hit_ = BTT.ray_cast(p - NS[i] * 1e-5, -NS[i], 0.05)
    if hit_[0] is not None:
        g = min(g, hit_[3])
    gap_.append(g)
THICK = np.array([min(T_SKIRT, max(T_MIN, g - KEEP)) for g in gap_])
for i in SEAM_ROW:                   # the band's seam row takes this thickness 1-2 mm higher, where the waist is nearer
    up_ = Vector((0, 0, 1)) - NS[i] * NS[i].z
    for k_ in (1.0, 2.0):
        q_ = SV[i] + up_.normalized() * (k_ * MM)
        g2 = BTT.find_nearest(q_)[3]
        hit2 = BTT.ray_cast(q_ - NS[i] * 1e-5, -NS[i], 0.05)
        if hit2[0] is not None:
            g2 = min(g2, hit2[3])
        THICK[i] = min(THICK[i], max(T_MIN, g2 - KEEP))
vp_ = defaultdict(set)
for f, pid in zip(SF, SP):
    for i in f:
        vp_[i].add(pid)
open_S = {i for e in mdlib.open_edges(SF) for i in e}
TACK_IDS = [i for i in open_S if len(vp_[i]) > 1 and zw(88) < SV[i].z < zw(104)]
assert len(TACK_IDS) == 2, TACK_IDS
# the slit edges: thickness at most the gap less SLIT_CLEAR, so the two turned edges never meet but at the tack; the
# cloth within 4 mm of an edge takes its thickness, full again by 12 mm [mine]
slit_edge = {}
for t in TACK_IDS:
    T = SV[t]
    side = "L" if theta(T) > 0 else "R"
    slit_edge[t] = [j for j in open_S if j != t and SV[j].z < T.z and abs(wrap180(theta(SV[j]) - theta(T))) < 8
                    and SV[j].z > z_hem + 0.0015]
for t, ej in slit_edge.items():
    T = SV[t]
    for i, p in enumerate(SV):
        if p.z > T.z + 0.002 or abs(wrap180(theta(p) - theta(T))) > 12:
            continue
        dt = (p - T).length / MM
        if p.z > T.z - 0.0005:                        # at and just above the tack: the turned edges meet in it
            THICK[i] = min(THICK[i], SLIT_TIP + (T_SKIRT - SLIT_TIP) * smooth01(dt / SLIT_TAPER))
            continue
        dmin, jb = min(((p - SV[j]).length / MM, j) for j in ej + [t])
        h = (SV[jb].z - T.z) / MM
        t_edge = min(T_SKIRT, max(SLIT_TIP, (SLIT_GAP * smooth01(-h / SLIT_TAPER) - SLIT_CLEAR) * MM))
        THICK[i] = min(THICK[i], t_edge + (T_SKIRT - t_edge) * smooth01((dmin - 4.0) / 8.0))
for _ in range(2):
    THICK = np.array([min(THICK[i], (THICK[i] + sum(THICK[j] for j in nbS[i]) / max(len(nbS[i]), 1)) / 2) for i in range(len(SV))])
REV = ml.Part()
REV.verts, REV.faces, REV.tags = SV, [tuple(reversed(f)) for f in SF], list(SP)
NIN = [-n for n in NS]
log["facing"] = {"slit_tacks_cm": [round(zcm(SV[i].z), 2) for i in TACK_IDS]}
nb_open = defaultdict(list)
for a_, b_ in mdlib.open_edges(SF):
    nb_open[a_].append(b_)
    nb_open[b_].append(a_)
AIM = {}
for i in TACK_IDS:                   # a bar tack's turned edge points down the slit, not up into the seam above
    AIM[i] = sum(((SV[j] - SV[i]).normalized() for j in nb_open[i]), Vector())
SHAPE = {i: SEAM_SHAPE for i in SEAM_ROW & open_S}
rounds = []
for rnd in range(12):
    PART, SIDE0, LIPS = thick_shell(REV, list(THICK), NIN, SHAPE, AIM, pinch=set(TACK_IDS))
    pairs = self_pairs(PART.verts, PART.faces)
    body_hits = BTT.overlap(BVHTree.FromPolygons(PART.verts, PART.faces))
    rounds.append((len(pairs), len(body_hits)))
    out(f"thickness round {rnd}: {len(pairs)} crossing pairs, {len(body_hits)} with the body")
    if not pairs and not body_hits:
        break
    if "debug" in ARGS:
        for a, b in pairs[:20]:
            c = sum((PART.verts[i] for i in PART.faces[a]), Vector()) / len(PART.faces[a])
            out(f"  x z {zcm(c.z):.1f} th {theta(c):.0f} sides {SIDE0[a]},{SIDE0[b]} piece {PART.tags[a]},{PART.tags[b]}")
    n0 = len(SV)
    hit_ = set()
    for a, b in pairs:
        for fi in (a, b):
            hit_ |= {i % n0 for i in PART.faces[fi] if i < 2 * n0}
    for _, fi in body_hits:
        hit_ |= {i % n0 for i in PART.faces[fi] if i < 2 * n0}
    grow = set(hit_)
    for _ in range(2 + rnd // 2):
        for i in list(grow):
            grow |= nbS[i]
    for i in grow:
        floor = 0.03 * MM if min((SV[i] - SV[q]).length for q in TACK_IDS) < SLIT_TAPER * MM else T_MIN * 0.5
        THICK[i] = max(floor, THICK[i] * 0.6)
SIDE = [{0: 1, 1: 0, 2: 2}[s] for s in SIDE0]          # TT_Side: 0 outer (the drape), 1 facing, 2 the turned edge
log["facing"].update(thickness_mm_p5_p50_max=[round(float(x) / MM, 2) for x in (np.percentile(THICK, 5), np.median(THICK), THICK.max())],
                     crossing_rounds=rounds, slit_gap_mm=SLIT_GAP, slit_taper_mm=SLIT_TAPER)
skirt, tris = ml.make_object("TT_Skirt", PART, COLL, MAT_CLOTH, tag_attr=None, provisional_uv=False)
mdlib.write_int_attribute(skirt, "TT_Piece", [PART.tags[k] for k in range(len(PART.faces))])
mdlib.write_int_attribute(skirt, "TT_Side", SIDE)
log.setdefault("shading", {})["TT_Skirt_sharp_edges_at_turns"] = sharp_at_turns(skirt, SIDE)
# every shell vertex's sheet vertex: outer i, facing i + n, a turned edge's vertices the edge vertex they turn from
nS = len(SV)
BASE = list(range(nS)) + list(range(nS)) + [None] * (len(PART.verts) - 2 * nS)
for i, ids in LIPS.items():
    for v in ids:
        if v >= 2 * nS:
            BASE[v] = i
assert None not in BASE
me = skirt.data
for nm_, vals, typ in (("TT_SeamLine", [float(SEAM_D[b]) for b in BASE], "FLOAT"), ("TT_DartLine", [float(DART_D[b]) for b in BASE], "FLOAT"),
                       ("TT_SeamId", [int(SEAM_ID[b]) for b in BASE], "INT")):
    if nm_ in me.attributes:
        me.attributes.remove(me.attributes[nm_])
    at_ = me.attributes.new(nm_, typ, "POINT")
    at_.data.foreach_set("value", vals)
uvl = me.uv_layers.new(name="pattern")
srcs = PART.src
for poly in me.polygons:
    pid = SP[srcs[poly.index]]
    for li in poly.loop_indices:
        b = BASE[me.loops[li].vertex_index]
        u, v = SFLAT[(pid, b)]
        uvl.data[li].uv = (u * MM, v * MM)
me.uv_layers.active = uvl
# the seams marked on the mesh's edges (between faces of different pieces), as the tee does
faces_of = defaultdict(list)
for poly in me.polygons:
    for k in poly.edge_keys:
        faces_of[k].append(PART.tags[poly.index])
for e in me.edges:
    t_ = faces_of.get(e.key, ())
    e.use_seam = len(set(t_)) > 1
vol = signed_volume(PART.verts, PART.faces)
log["skirt"] = dict(triangles=tris, vertices=len(PART.verts), signed_volume_positive=vol > 0,
                    attributes=["TT_Piece", "TT_Side", "TT_SeamLine", "TT_DartLine", "TT_SeamId", "UV pattern"],
                    seam_ids=SEAM_IDS)
out(f"TT_Skirt: {tris} triangles, volume {'+' if vol > 0 else '-'}")
OUTER_V, OUTER_F = SV, SF                                       # the outer face is the reduced drape itself
skirt["tt_build"] = json.dumps(dict(held=len(HELD), seam_lines={nm: [int(i) for i in m_] for nm, m_ in SV_CHAINS.items()},
                                    tacks=[int(i) for i in TACK_IDS], pass_=6))
save("skirt")
if OPT.get("stop") == "skirt":
    raise SystemExit(0)


# ============================================================================================ 8. the waistband
# Pass 5: a contour band lying on the high hip over the tucked tee. Its lower edge is seamed to the skirt's top edge
# (outer faces flush: the join brought the skirt's top to the band's outer face); above it every column follows the
# contour of section 3: inner face SKIN_OFF off the skin's tape line, easing out over EASE below the tee's lowest point
# to TEE_OFF off the tee's outer face, up to the top fold at TOP_Z. At the centre back the left end ends on the line
# (LEFT_END past it) and the right end steps down (RIGHT_STEP) to an underlap under it, LAP long: in the lap each layer
# is T_HALF thick, the underlap's inner face on the contour and the left end's outer face flush with the band.
top_open = [e for e in mdlib.open_edges(SF) if e[0] in SEAM_ROW and e[1] in SEAM_ROW]
adj = defaultdict(list)
for a_, b_ in top_open:
    adj[a_].append(b_)
    adj[b_].append(a_)
cbv = SV_CHAINS["centre back"][0]
assert cbv in SEAM_ROW and len(adj[cbv]) == 2, cbv
chain_ = [cbv, next(j for j in adj[cbv] if SV[j].x > SV[cbv].x)]
while True:
    nx = [j for j in adj[chain_[-1]] if j != chain_[-2]]
    if nx[0] == cbv:
        break
    chain_.append(nx[0])
chain_.append(cbv)
assert len(chain_) == len(adj) + 1, (len(chain_), len(adj))
NC = len(chain_)


def up_dir(k):
    """The skirt's surface direction straight out of its top edge at chain index k (the way its turned edge points)."""
    v = chain_[k]
    t_ = SV[chain_[k + 1 if k < NC - 1 else 1]] - SV[chain_[k - 1 if k > 0 else NC - 2]]
    e = t_.cross(NIN[v])
    e -= NIN[v] * e.dot(NIN[v])
    e.normalize()
    return e if e.z > 0 else -e


UPS = [up_dir(k) for k in range(NC)]
TKS = [float(THICK[v]) for v in chain_]


def base_row(seam_gap):
    Bs = [SV[v] + UPS[k] * (SEAM_SHAPE[1] * TKS[k] + seam_gap[k]) for k, v in enumerate(chain_)]
    s = [0.0]
    for k in range(1, NC):
        s.append(s[-1] + (Bs[k] - Bs[k - 1]).length / MM)
    return Bs, np.array(s)


def at_s(Bs, S, s):
    """The row-0 point, the skirt's thickness and the chain index nearest at s mm along the row (wrapped)."""
    L_ = S[-1]
    s = s % L_
    j = int(np.searchsorted(S, s))
    j = min(max(j, 1), NC - 1)
    f_ = (s - S[j - 1]) / max(S[j] - S[j - 1], 1e-9)
    return Bs[j - 1].lerp(Bs[j], f_), TKS[j - 1] + (TKS[j] - TKS[j - 1]) * f_, (j - 1 if f_ < 0.5 else j)


def column_plan(S):
    """[(s, thickness, lowered)] in the grid's order: the left end at the centre back, round her left, the front and
    her right, the right end's step down at the centre back, then the underlap on under the left end."""
    L_ = S[-1]
    plan = []
    left_lap = list(np.arange(LEFT_END, LAP + LEFT_STEP[0], 2.5)) + [LAP + LEFT_STEP[0]]
    ramp_l = [LAP + LEFT_STEP[0] + (LEFT_STEP[1] - LEFT_STEP[0]) * j / 3 for j in (1, 2, 3)]
    for s in left_lap:
        plan.append((s, T_HALF, False))
    for k, s in enumerate(ramp_l):
        plan.append((s, T_HALF + (T_BAND - T_HALF) * smooth01((k + 1) / 3), False))
    for s in S[1:-1]:
        if LAP + LEFT_STEP[1] + 1.0 < s < L_ - RIGHT_STEP[0] - 1.0:
            plan.append((float(s), T_BAND, False))
    for j in range(6):
        s = L_ - RIGHT_STEP[0] + (RIGHT_STEP[0] - RIGHT_STEP[1]) * j / 5
        plan.append((s, T_BAND - (T_BAND - T_HALF) * smooth01(j / 5), True))
    for d in [0.0] + list(np.arange(1.0, LAP, 2.0)) + [LAP]:
        plan.append((L_ + d, T_HALF, True))
    return plan


def rows_z(th, zb, t, lowered=False):
    """The rows' heights (cm) of one column: the seam row, two rows up to the ease, the ease in four steps, five
    rows over the tee to the top (the top row half the thickness below TOP_Z, less the global correction); pass 5: ten
    rows over the tee, about 1 mm apart, so the band follows the tee's taper at the sides."""
    ze = _interp_t(Z_EASE_TOP, th)
    za = ze - EASE / 10
    # pass 6: the outer face's top at one height for every column on the outside (the left end's thinner lips reach up
    # to TOP_Z); the right end's step-down and underlap keep their own (their lips are not lengthened: they twisted
    # into each other on the step)
    zt = TOP_Z - (T_BAND / 2) / 0.01 - TOPC[0]
    return [zb, zb + (za - zb) / 3, zb + 2 * (za - zb) / 3, za] + [za + (ze - za) * j / 4 for j in (1, 2, 3, 4)] + \
        [ze + (zt - ze) * j / OVER_TEE for j in range(1, OVER_TEE + 1)]


OVER_TEE = 10
BAND_ROWS = 8 + OVER_TEE
TEE_ROW0 = 7                    # rows_z: index of the ease's top (just under the tee's hem)


def build_band(seam_gap):
    Bs, S = base_row(seam_gap)
    cols = []
    for s, t, lowered in column_plan(S):
        B, tk, j = at_s(Bs, S, s)
        th = theta(B)
        zs = rows_z(th, zcm(B.z), t, lowered)
        pts, ns, tt = [], [], []
        for r_, z in enumerate(zs):
            n = n_in(th, z)
            if r_ == 0:
                # pass 6: the step-down's seam point moved in level (horizontally), so its lower edge runs level
                nh_ = Vector((n.x, n.y, 0)).normalized()
                p = B - nh_ * ((T_BAND - t) / max(n.dot(nh_), 0.5)) if lowered else B
                tt.append(min(t, tk))
            else:
                p = P_in(th, z) + n * (t if lowered else T_BAND)
                tt.append(t)
            pts.append(p)
            ns.append(n)
        cols.append(dict(pts=pts, n=ns, t=tt, s=s, th=th, j=j, lowered=lowered))
    straighten(cols, S)
    return cols, S


BAND_SLACK = 0.15 * MM          # pass 6: the straight face may stand this much inside the contour (tee gap 0.45, skin 0.85) [mine]
PUSH_SPREAD, PUSH_SIGMA = 8.0, 4.0   # mm along the band: each column's top push spread to its neighbours, then smoothed [mine]


def straighten(cols, S):
    """Pass 6: the outer face of every column one straight line in section, from its seam point (row 0, unchanged, so
    the skirt's top stays flush) to its top row, the top pushed out along its normal just far enough that the line
    stands nowhere inside the contour's outer face (less BAND_SLACK). The thickness stays each column's own (T_BAND,
    or T_HALF in the lap), so the inner face is straight too: it clears the tee and leaves a hidden hollow below the
    tee's hem where the old contour eased in to the skin."""
    L_ = S[-1]
    need = []
    for c in cols:
        P0, Pt = c["pts"][0], c["pts"][-1]
        worst = 0.0
        for r_ in range(1, BAND_ROWS - 1):
            f_ = (c["pts"][r_].z - P0.z) / (Pt.z - P0.z)
            if f_ < 0.12:
                continue
            q = P0.lerp(Pt, f_)
            d_ = (c["pts"][r_] - c["n"][r_] * BAND_SLACK - q).dot(c["n"][r_])
            worst = max(worst, d_ / f_)
        need.append(worst)
    pos = np.array([c["s"] % L_ for c in cols])
    need = np.array(need)
    # the lap: the left end (s < LAP + ramp) and the underlap at the same place take the larger of the two
    spread = np.array([need[(np.abs(((pos - x + L_ / 2) % L_) - L_ / 2) <= PUSH_SPREAD)].max() for x in pos])
    dd = np.abs(((pos[:, None] - pos[None, :] + L_ / 2) % L_) - L_ / 2)
    w = np.exp(-dd ** 2 / (2 * PUSH_SIGMA ** 2))
    push = (w * spread[None, :]).sum(1) / w.sum(1)
    push = np.maximum(push, need)
    STRAIGHT_LOG["top_push_mm"] = dict(max=round(float(push.max()) / MM, 2), p50=round(float(np.median(push)) / MM, 2))
    for c, pu in zip(cols, push):
        nominal = c["t"][-1] if c["lowered"] else T_BAND            # the outer face's offset from the contour
        P_req = [c["pts"][r_] - c["n"][r_] * nominal for r_ in range(BAND_ROWS)]   # the contour (inner face) as built
        P0 = c["pts"][0]
        Pt = c["pts"][-1] + c["n"][-1] * float(pu)
        z0, zt_ = c["pts"][0].z, c["pts"][-1].z
        u_ = (Pt - P0).normalized()
        for r_ in range(1, BAND_ROWS):
            f_ = (c["pts"][r_].z - z0) / (zt_ - z0)
            c["pts"][r_] = P0.lerp(Pt, f_)
        # every row's normal square to the straight line, keeping its own sideways lean (so the inner face is a
        # straight line too, parallel to the outer, and the step-down's normals do not twist)
        for r_ in range(BAND_ROWS):                 # (the seam row too: kept as it was, the lips crossed the skirt's)
            n_ = c["n"][r_]
            c["n"][r_] = (n_ - u_ * n_.dot(u_)).normalized()
        # the inner face takes up the difference over the tee (rows from the ease's top up): it stays on the contour,
        # TEE_OFF off the tee, so the band's top meets the tee without a gap ring; below, it stays parallel to the outer
        # face (a hidden hollow off the skin). Not in the left end's lap, whose inner face lies on the underlap.
        if c["lowered"] or c["t"][-1] >= T_BAND - 1e-9:
            for r_ in range(TEE_ROW0, BAND_ROWS):
                c["t"][r_] = max(c["t"][r_], (c["pts"][r_] - P_req[r_]).dot(c["n"][r_]))


STRAIGHT_LOG = {}


def grid_part(cols):
    bp = ml.Part()
    for c in cols:
        bp.verts += c["pts"]
    for c in range(len(cols) - 1):
        for r_ in range(BAND_ROWS - 1):
            a, b = c * BAND_ROWS + r_, (c + 1) * BAND_ROWS + r_
            bp.faces.append((a, b, b + 1, a + 1))
            bp.tags.append(6)
    nv = mdlib.vertex_normals(bp.verts, bp.faces)
    if sum(1 for i, p in enumerate(bp.verts) if nv[i].dot(Vector((p.x - C0[0], p.y - C0[1], 0))) < 0) > len(bp.verts) / 2:
        bp.faces = [tuple(reversed(f)) for f in bp.faces]
    return bp


seam_gap = [SEAM_GAP] * NC
TOPC = [0.0]
SK_BVH = BVHTree.FromPolygons(PART.verts, PART.faces)
for rnd in range(10):
    cols, S_ROW = build_band(seam_gap)
    bp = grid_part(cols)
    REVb = ml.Part()
    REVb.verts, REVb.faces, REVb.tags = bp.verts, [tuple(reversed(f)) for f in bp.faces], list(bp.tags)
    tkb = [t for c in cols for t in c["t"]]
    nin_b = [-n for c in cols for n in c["n"]]
    shp = {c * BAND_ROWS: SEAM_SHAPE for c in range(len(cols))}                    # the seam to the skirt
    for ci, c in enumerate(cols):                  # pass 6: every top lip reaches its column's nominal half thickness
        nom = T_BAND                                                              # (so the apexes run level)
        k_ = nom / c["t"][-1]
        if abs(k_ - 1) > 0.001:
            shp[ci * BAND_ROWS + BAND_ROWS - 1] = (1.0, k_)
        if not c["lowered"] and c["t"][0] < T_BAND - 1e-9:           # the left end's lower lip as far as the band's
            shp[ci * BAND_ROWS] = (SEAM_SHAPE[0], SEAM_SHAPE[1] * T_BAND / max(c["t"][0], 1e-6))
    shp.update({r_: (0.5, 0.6) for r_ in range(BAND_ROWS)})                        # the left end: its edge on the line
    BPART, BSIDE, _ = thick_shell(REVb, tkb, nin_b, shp)
    hits = SK_BVH.overlap(BVHTree.FromPolygons(BPART.verts, BPART.faces))
    own = self_pairs(BPART.verts, BPART.faces)
    tee_hits = TEE_BVH.overlap(BVHTree.FromPolygons(BPART.verts, BPART.faces))
    body_hits = BTT.overlap(BVHTree.FromPolygons(BPART.verts, BPART.faces))
    apex = max(p.z for p in BPART.verts)
    out(f"band round {rnd}: {len(hits)} x skirt, {len(own)} within, {len(tee_hits)} x tee, {len(body_hits)} x body; top {zcm(apex):.3f}")
    if "debug" in ARGS:
        for a, b in own[:10]:
            c = sum((BPART.verts[i] for i in BPART.faces[a]), Vector()) / len(BPART.faces[a])
            nb2 = len(bp.verts)
            out(f"  band x z {zcm(c.z):.2f} th {theta(c):.1f} sides {BSIDE[a]},{BSIDE[b]}",
                [[((i % nb2) // BAND_ROWS, (i % nb2) % BAND_ROWS, i // nb2) for i in BPART.faces[f_] if i < 2 * nb2] for f_ in (a, b)])
        for _, fb in hits[:10]:
            c = sum((BPART.verts[i] for i in BPART.faces[fb]), Vector()) / len(BPART.faces[fb])
            out(f"  band x skirt z {zcm(c.z):.2f} th {theta(c):.1f} side {BSIDE[fb]}")
    if abs(zcm(apex) - TOP_Z) > 0.005:
        TOPC[0] += (apex - zw(TOP_Z)) / 0.01
        continue
    if not hits:
        break
    nb_ = len(bp.verts)
    bad = set()
    for _, fb in hits:
        for i in BPART.faces[fb]:
            if i < 2 * nb_:
                bad.add(cols[(i % nb_) // BAND_ROWS]["j"])
    for c in bad:
        for k in range(-2, 3):
            if 0 <= c + k < NC:
                seam_gap[c + k] += 0.1 * MM
band, btris = ml.make_object("TT_SkirtBand", BPART, COLL, MAT_CLOTH, provisional_uv=False)
BSIDE = [{0: 1, 1: 0, 2: 2}[x] for x in BSIDE]                   # TT_Side: 0 outer, 1 inner, 2 turned edge
log.setdefault("shading", {})["TT_SkirtBand_sharp_edges_at_turns"] = sharp_at_turns(band, list(BSIDE))
mdlib.write_int_attribute(band, "TT_Piece", [6] * len(BPART.faces))
mdlib.write_int_attribute(band, "TT_Side", BSIDE)
# a working UV for the band ("pattern": mm along its lower edge from the left end, mm up from the seam row, / 1000)
nbv = len(bp.verts)
buv = []
for c in cols:
    z0 = c["pts"][0].z
    for p in c["pts"]:
        buv.append((c["s"] * MM, (p.z - z0)))
bme = band.data
uvb = bme.uv_layers.new(name="pattern")
for poly in bme.polygons:
    for li in poly.loop_indices:
        vi = bme.loops[li].vertex_index
        uvb.data[li].uv = buv[vi % nbv] if vi < 2 * nbv else buv[0]
uv_lip = {}
for i, p in enumerate(BPART.verts[2 * nbv:], start=2 * nbv):
    best, bd = 0, 1e9
    for c_i in range(len(cols)):
        for r_ in (0, BAND_ROWS - 1):
            d = (cols[c_i]["pts"][r_] - p).length_squared
            if d < bd:
                bd, best = d, c_i * BAND_ROWS + r_
    uv_lip[i] = buv[best]
for poly in bme.polygons:
    for li in poly.loop_indices:
        vi = bme.loops[li].vertex_index
        if vi in uv_lip:
            uvb.data[li].uv = uv_lip[vi]
band["tt_band"] = json.dumps(dict(columns=len(cols), rows=BAND_ROWS, skirt_top_chain=chain_, lap_mm=LAP,
                                  lowered=[bool(c["lowered"]) for c in cols], s_mm=[round(c["s"], 2) for c in cols]))
top_z = max(zcm(p.z) for p in BPART.verts)
log["band"] = dict(triangles=btris, columns=len(cols), rows=BAND_ROWS, top_z_cm=round(top_z, 3),
                   seam_gap_mm=dict(min=round(min(seam_gap) / MM, 2), max=round(max(seam_gap) / MM, 2)),
                   lap=dict(underlap_mm=LAP, layer_mm=round(T_HALF / MM, 3), gap_mm=LAP_GAP / MM, left_end_past_cb_mm=LEFT_END,
                            right_step_mm=list(RIGHT_STEP), left_step_mm=list(LEFT_STEP)),
                   crossings_last_round=dict(skirt=len(hits), within=len(own), tee=len(tee_hits), body=len(body_hits)),
                   straight=STRAIGHT_LOG, slack_mm=BAND_SLACK / MM,
                   uv="pattern: mm along the lower edge from the left end, mm up from the seam row (a working map, not the draft)")
out(f"TT_SkirtBand: {btris} triangles; top z {top_z:.3f}")
save("band")


# ============================================================================================ 7. the chart round the side line
OUT_BVH = BVHTree.FromPolygons(OUTER_V, OUTER_F)
NSm = smooth_normals(OUTER_V, OUTER_F, 6)


def ray_outer(th_deg, z):
    d = Vector((math.sin(math.radians(th_deg)), math.cos(math.radians(th_deg)), 0))
    return ray_from(Vector((C0[0], C0[1], z)) + d * 0.6, -d)


def ray_from(o, d, dist=0.6):
    h = OUT_BVH.ray_cast(o, d, dist)
    if h[0] is None:
        return None, None
    f = OUTER_F[h[2]]
    a, b, c = (OUTER_V[i] for i in f)
    v0, v1, v2 = b - a, c - a, h[0] - a
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    w1 = (d11 * d20 - d01 * d21) / den
    w2 = (d00 * d21 - d01 * d20) / den
    n = (NSm[f[0]] * (1 - w1 - w2) + NSm[f[1]] * w1 + NSm[f[2]] * w2).normalized()
    return h[0], n


class Chart:
    """(across, up) in mm on the skirt's outer face round one side line: up = arc length along the side line from the
    hem, across = horizontal arc (positive toward the front). Returns (point, normal)."""

    def __init__(self, sg):
        self.sg = sg
        zs = np.arange(z_hem + 0.0015, min(p.z for p in (OUTER_V[i] for i in SEAM_ROW)) - 0.0015, 0.0005)
        Q = [ray_outer(90.0 * sg, z)[0] for z in zs]
        keep = [k for k, q in enumerate(Q) if q is not None]
        self.z = zs[keep]
        Q = [Q[k] for k in keep]
        self.r = np.array([rad(q) for q in Q])
        s = [0.0]
        for k in range(1, len(Q)):
            s.append(s[-1] + (Q[k] - Q[k - 1]).length / MM)
        self.h = np.array(s)
        self.z0, self.cache, self.frames = float(self.z[0]), {}, []

    def h_of_zcm(self, cm):
        return float(np.interp(zw(cm), self.z, self.h))

    def section(self, k):
        """At chart level k: the horizontal section's arc length (mm) from the side line, by angle (0.2 deg steps),
        so 'across' is true arc on the cloth (a flatter or rounder hip than a circle round c0 would stretch it)."""
        if k not in self.cache:
            z = self.z0 + k * 0.00025
            ths = np.arange(-30.0, 30.01, 0.2)
            Q = [ray_outer(self.sg * (90.0 - t), z)[0] for t in ths]
            s = [0.0]
            for j in range(1, len(Q)):
                s.append(s[-1] + ((Q[j] - Q[j - 1]).length / MM if Q[j] is not None and Q[j - 1] is not None else
                                  math.radians(0.2) * self.r.mean() / MM))
            s = np.array(s)
            s -= float(np.interp(0.0, ths, s))
            self.cache[k] = (ths, s)
        return self.cache[k]

    def at(self, a, h):
        z = float(np.interp(h, self.h, self.z))
        f = (z - self.z0) / 0.00025
        k0 = int(math.floor(f))
        t = []
        for k in (k0, k0 + 1):
            ths, s = self.section(k)
            t.append(float(np.interp(a, s, ths)))
        th = self.sg * (90.0 - (t[0] + (t[1] - t[0]) * (f - k0)))
        return ray_outer(th, z)

    def put(self, a, h, w):
        """Near the rings the chart is each ring's tangent plane, put on the cloth along the ring's normal (a flat
        disc bent onto the hip keeps its size and stays round: the (across, up) chart alone stretched the upper ring
        to 73.5 x 66.8 mm on the sloping hip); between the two rings the two planes' points are blended by height."""
        if not self.frames:
            p, n = self.at(a, h)
            self.last_n = n
            return p + n * (w * MM)
        (h1, *_), (h2, *_) = self.frames[0], self.frames[-1]
        lo, hi = sorted((h1, h2))
        reach = RING_RO + 1.0                         # each ring's own plane out to its rim; blended between
        if h <= lo + reach:
            wts = [(self.frame_of(lo), 1.0)]
        elif h >= hi - reach:
            wts = [(self.frame_of(hi), 1.0)]
        else:
            t = (h - (lo + reach)) / ((hi - reach) - (lo + reach))
            t = t * t * (3 - 2 * t)
            wts = [(self.frame_of(lo), 1 - t), (self.frame_of(hi), t)]
        P, N = Vector(), Vector()
        for (hk, Pk, Nk, Uk, Vk), wt in wts:
            X = Pk + Uk * (a * MM) + Vk * ((h - hk) * MM)
            q, n = ray_from(X + Nk * 0.03, -Nk)
            P += q * wt
            N += n * wt
        q, n, _, _ = OUT_BVH.find_nearest(P)
        self.last_n = N.normalized()
        return q + self.last_n * (w * MM)

    def frame_of(self, hk):
        return next(f for f in self.frames if f[0] == hk)

    def set_frames(self, hs):
        """Each ring's tangent plane: 'up' points along the cloth toward the other ring (the line the loops run on),
        'across' toward the front."""
        at = [(hk, *self.at(RING_FWD, hk)) for hk in hs]
        self.frames = []
        for k, (hk, Pk, Nk) in enumerate(at):
            other = at[1 - k][1]
            D = other - Pk
            D -= Nk * D.dot(Nk)
            Vk = D.normalized()
            if Vk.z < 0:
                Vk = -Vk
            Uk = Nk.cross(Vk).normalized()
            if Uk.y < 0:
                Uk = -Uk
            self.frames.append((hk, Pk, Nk, Uk, Vk))


CH = {"L": Chart(1), "R": Chart(-1)}
for ch_ in CH.values():
    ch_.set_frames([ch_.h_of_zcm(cm) for cm in RING_Z])


def closed_tube(rows, tag, close_ends=False, flat_caps=None):
    """rows: lists of points (one profile each, same count). A tube: a ring of quads between consecutive profiles,
    closed round the profile; the ends closed when close_ends (flat_caps: pairs of profile indices bridged straight
    across, a clean squared end; else a fan), else the rows wrap (a torus)."""
    p = ml.Part()
    m = len(rows[0])
    for row in rows:
        p.verts += row
    nrow = len(rows)
    last = nrow - 1 if close_ends else nrow
    for k in range(last):
        k1 = (k + 1) % nrow
        for j in range(m):
            j1 = (j + 1) % m
            p.faces.append((k * m + j, k * m + j1, k1 * m + j1, k1 * m + j))
            p.tags.append(tag)
    if close_ends:
        for k, rev in ((0, True), (nrow - 1, False)):
            if flat_caps:
                for f in flat_caps:
                    f = tuple(k * m + j for j in f)
                    p.faces.append(tuple(reversed(f)) if rev else f)
                    p.tags.append(tag)
                continue
            c = sum(rows[k], Vector()) / m
            p.verts.append(c)
            ci = len(p.verts) - 1
            for j in range(m):
                j1 = (j + 1) % m
                f = (ci, k * m + j1, k * m + j) if rev else (ci, k * m + j, k * m + j1)
                p.faces.append(f)
                p.tags.append(tag)
    if signed_volume(p.verts, p.faces) < 0:
        p.faces = [tuple(reversed(f)) for f in p.faces]
    return p


# ============================================================================================ 8. the rings
# Pass 2: rigid FLAT steel rings. Each lies in the skirt's tangent plane at its centre (the frame the chart uses:
# normal Nk, 'up' Vk along the cloth toward the other ring, 'across' Uk toward the front), lifted off the cloth just
# enough that nothing crosses: RING_GAP everywhere, LOOP_CLEAR where a loop passes under its rim.
def ring_profile():
    """(rho, w) round the rim's section, mm: flat faces, the four edges rounded to RING_EDGE."""
    e, s = RING_EDGE, math.sin(math.radians(45))
    ri, ro, t = RING_RI, RING_RO, RING_T
    mid = (ri + ro) / 2
    return [(ri + e, 0), (mid, 0), (ro - e, 0), (ro - e + e * s, e - e * s), (ro, e), (ro, t - e), (ro - e + e * s, t - e + e * s),
            (ro - e, t), (mid, t), (ri + e, t), (ri + e - e * s, t - e + e * s), (ri, t - e), (ri, e), (ri + e - e * s, e - e * s)]


PROF = ring_profile()
WRAP_Y = math.sqrt(RING_RI ** 2 - (LOOP_W / 2 + 0.3) ** 2)    # a loop wraps the hole's edge here: clear of it across its width
RW = RING_T / 2 + G1 + LOOP_T / 2                              # the wrap's radius (to the strip's middle)


def frame(side, k):
    ch = CH[side]
    hk = ch.h_of_zcm(RING_Z[k])
    return ch.frame_of(hk)


def cloth_h(fr, a, y):
    """The cloth's height above ring frame fr's plane (along Nk) at (across a, up y) mm; negative where it curves away."""
    hk, Pk, Nk, Uk, Vk = fr
    X = Pk + Uk * (a * MM) + Vk * (y * MM)
    q, _ = ray_from(X + Nk * 0.03, -Nk)
    return (q - Pk).dot(Nk) / MM


RINGS = {}
rings = {}
for side in ("L", "R"):
    for k in range(2):
        fr = frame(side, k)
        hk, Pk, Nk, Uk, Vk = fr
        need = []                                          # (required underside height, where)
        for ph in np.linspace(0, 2 * math.pi, 96, endpoint=False):
            for rho in np.linspace(RING_RI, RING_RO, 6):
                a, y = rho * math.cos(ph), rho * math.sin(ph)
                need.append(cloth_h(fr, a, y) + RING_GAP)
        for y in np.arange(WRAP_Y - RW - LOOP_T / 2, RING_RO + 3.01, 0.5):   # both loops' paths under the rims
            for a in np.linspace(-LOOP_W / 2 - 0.5, LOOP_W / 2 + 0.5, 7):
                for sg in (1, -1):
                    need.append(cloth_h(fr, a, sg * y) + LOOP_CLEAR)
        w0 = max(need)
        top_off, gaps = [], []
        for ph in np.linspace(0, 2 * math.pi, 96, endpoint=False):
            for rho in np.linspace(RING_RI, RING_RO, 6):
                hcl = cloth_h(fr, rho * math.cos(ph), rho * math.sin(ph))
                top_off.append(w0 + RING_T - hcl)
                gaps.append(w0 - hcl)
        rows_ = []
        for s_ in range(RING_SEG):
            ph = 2 * math.pi * s_ / RING_SEG
            c_, s2 = math.cos(ph), math.sin(ph)
            rows_.append([Pk + Uk * (rho * c_ * MM) + Vk * (rho * s2 * MM) + Nk * ((w0 + w) * MM) for rho, w in PROF])
        part = closed_tube(rows_, 7)
        name = f"TT_SkirtRing_{side}{k + 1}"
        ob, rt = ml.make_object(name, part, COLL, MAT_RING, provisional_uv=False)
        mdlib.write_int_attribute(ob, "TT_Piece", [7] * len(part.faces))
        RINGS[name] = dict(frame=fr, w0=w0)
        rings[name] = dict(triangles=rt, centre_z_cm=RING_Z[k], underside_over_plane_mm=round(w0, 2),
                           height_off_cloth_mm=dict(max=round(max(top_off), 2), min=round(min(top_off), 2)),
                           gap_to_cloth_mm=dict(min=round(min(gaps), 2), max=round(max(gaps), 2)),
                           normal=[round(x, 3) for x in Nk])
        out(f"{name}: underside {w0:.2f} mm over its plane; top {min(top_off):.2f}-{max(top_off):.2f} mm off the cloth")
log["rings"] = rings
log["choices_mine"].update(ring_gap_mm=RING_GAP, loop_clearance_mm=LOOP_CLEAR)
save("rings")


# ============================================================================================ 9. the loops
# Pass 2, LOOP_W x LOOP_T strips (rounded long edges, squared ends). Per side:
# - top loop: one strip folded round the upper ring's top rim: its under layer lies on the skirt from its end up to
#   the rim, passes under the rim, wraps the hole's edge, comes back over the ring and down onto itself; the two ends
#   lie one on the other TAB_END from the ring's centre (the upper end 1 mm short), stitched through to the skirt.
# - bottom loop: the same under the lower ring.
# - middle strap: ONE strip: its middle stitched flat to the skirt between the rings; each end passes under the
#   nearer ring's rim, up through the hole, over the ring and back onto the strap, ending stacked on it RING_RO +
#   JOIN_OVER from that ring's centre (turned under and stitched through): folded round both rims, stitched to itself
#   and the skirt.
JOIN_OVER = 16.0                     # mm past the rim where the strap's folded ends stop [mine]
WC_BASE = G0 + LOOP_T / 2            # a layer on the cloth (its middle, off the cloth)
WC_STACK = W_S                       # a layer on that layer
END_UNDER = 4.0                      # mm: a loop's under layer stops short of the outer layer's folded end (pass 4) [mine]


def ring_seg(name):
    """Stations (yo out from the ring's centre, w on cloth, w over the ring's plane, blend 0 cloth .. 1 ring) from the
    under layer on the cloth beside the rim, under the rim, round the hole's edge, over the ring, down onto the stack."""
    w0 = RINGS[name]["w0"]
    st = []
    for yo in np.linspace(RING_RO + 3, RING_RO - 1, 5):
        st.append((yo, WC_BASE, w0 - G1 - LOOP_T / 2, smooth01((RING_RO + 3 - yo) / 4)))
    for yo in np.linspace(RING_RO - 1, WRAP_Y, 5)[1:]:
        st.append((yo, WC_BASE, w0 - G1 - LOOP_T / 2, 1.0))
    for b in np.linspace(0, math.pi, 11)[1:-1]:
        st.append((WRAP_Y - RW * math.sin(b), WC_BASE, w0 + RING_T / 2 - RW * math.cos(b), 1.0))
    for yo in np.linspace(WRAP_Y, RING_RO + 1, 5):
        st.append((yo, WC_STACK, w0 + RING_T + G1 + LOOP_T / 2, 1.0))
    for yo in np.linspace(RING_RO + 1, RING_RO + 8, 7)[1:]:
        st.append((yo, WC_STACK, w0 + RING_T + G1 + LOOP_T / 2, 1.0 - smooth01((yo - RING_RO - 1) / 7)))
    return st


def flat_run(y0, y1, w, step=1.5):     # pass 5: 1.5 mm (4 mm chords cut into the drape's convex turn under the band)
    n = max(1, int(math.ceil(abs(y1 - y0) / step)))
    return [(y0 + (y1 - y0) * k / n, w, 0.0, 0.0) for k in range(n + 1)]


def chain_st(*parts):
    pts = []
    for p in parts:
        for q in p:
            if not pts or abs(pts[-1][0] - q[0]) > 1e-6 or abs(pts[-1][3] - q[3]) > 1e-6:
                pts.append(q)
    return pts


def loop_profile():
    """(across, through) mm round the strip's section: flat faces, the long edges rounded (folded)."""
    hw, ht = LOOP_W / 2, LOOP_T / 2
    s = math.sin(math.radians(45))
    e = hw - ht
    bottom = [(-e, -ht), (-e / 2, -ht), (0, -ht), (e / 2, -ht), (e, -ht)]
    right = [(e + ht * s, -ht * s), (hw, 0), (e + ht * s, ht * s)]
    top = [(e, ht), (e / 2, ht), (0, ht), (-e / 2, ht), (-e, ht)]
    left = [(-e - ht * s, ht * s), (-hw, 0), (-e - ht * s, -ht * s)]
    return bottom + right + top + left


LPROF = loop_profile()
CAPS = [(0, 1, 11, 12), (1, 2, 10, 11), (2, 3, 9, 10), (3, 4, 8, 9), (4, 5, 6, 7, 8), (12, 13, 14, 15, 0)]


def place(side, h, wc, wr, t, name):
    """The strip's middle at chart height h: on the cloth (wc off it) blended (t) with ring `name`'s plane (wr over
    it); with the across direction (the ring's across, laid on the cloth where the strip lies on it)."""
    ch = CH[side]
    fr = RINGS[name]["frame"]
    hk, Pk, Nk, Uk, Vk = fr
    q = ch.put(0.0, h, wc)
    n = ch.last_n
    Ac = (Uk - n * Uk.dot(n)).normalized()
    R = Pk + Vk * ((h - hk) * MM) + Nk * (wr * MM)
    return q.lerp(R, t), Ac.lerp(Uk, t).normalized()


def sweep(side, stations):
    """stations: (h, wc, wr, t, ring name). Each gets the strip's section: across along its across direction,
    through along the path's normal (kept continuous round the wraps)."""
    C, A = [], []
    for h, wc, wr, t, name in stations:
        p, a = place(side, h, wc, wr, t, name)
        C.append(p)
        A.append(a)
    rows_, prev, frames = [], None, []
    for k in range(len(C)):
        T_ = C[min(k + 1, len(C) - 1)] - C[max(k - 1, 0)]
        Nn = T_.cross(A[k]).normalized()
        if prev is not None and Nn.dot(prev) < 0:
            Nn = -Nn
        prev = Nn
        Ak = Nn.cross(T_).normalized()
        if Ak.dot(A[k]) < 0:
            Ak = -Ak
        rows_.append([C[k] + Ak * (a * MM) + Nn * (tt * MM) for a, tt in LPROF])
        frames.append((Ak, Nn))
    # pass 4: each end rounded over, as a folded edge is: rows past the end, the section's thickness closing on a
    # quarter circle of radius LOOP_T / 2 (to 75 degrees, then the small end closed flat)
    for end in (0, len(C) - 1):
        Ak, Nn = frames[end]
        T_ = (C[end] - C[1 if end == 0 else end - 1]).normalized() if end == 0 else (C[end] - C[end - 1]).normalized()
        if end == 0:
            T_ = (C[0] - C[1]).normalized()
        cap = []
        for b in (math.radians(25), math.radians(50), math.radians(75)):
            cap.append([C[end] + T_ * (LOOP_T / 2 * math.sin(b) * MM) + Ak * (a * MM) + Nn * (tt * math.cos(b) * MM) for a, tt in LPROF])
        rows_ = (list(reversed(cap)) + rows_) if end == 0 else (rows_ + cap)
    # pass 5: no row below the cloth: where the drape turns (the cloth's curve under the band) a straight strip's
    # corners met it; each row is lifted along the cloth's normal until its lowest point is G0 off, the lifts spread
    # over the two rows either side so the strip bends smoothly
    lifts, dirs = [], []
    for row in rows_:
        lo_, nsum = 1.0, Vector()
        for v in row:
            q, n, _, _ = OUT_BVH.find_nearest(v)
            if n.dot(Vector((q.x - C0[0], q.y - C0[1], 0))) < 0:
                n = -n
            lo_ = min(lo_, (v - q).dot(n))
            nsum += n
        lifts.append(max(0.0, G0 * MM - lo_))
        dirs.append(nsum.normalized())
    ctr = [sum(row, Vector()) / len(row) for row in rows_]          # both layers where they lie one on the other
    sm = [max([0.0] + [lifts[j] * (1 - (ctr[j] - ctr[k]).length / (3 * MM)) for j in range(len(rows_))
                       if lifts[j] > 0 and (ctr[j] - ctr[k]).length < 3 * MM]) for k in range(len(rows_))]
    LIFTED.append(max(sm) / MM)
    rows_ = [[v + dirs[k] * sm[k] for v in row] for k, row in enumerate(rows_)]
    return closed_tube(rows_, 8, close_ends=True, flat_caps=CAPS)


LIFTED = []


LOOPS = ml.Part()
loop_info = {}
for side in ("L", "R"):
    ch = CH[side]
    up, lo = f"TT_SkirtRing_{side}1", f"TT_SkirtRing_{side}2"
    hu, hl = RINGS[up]["frame"][0], RINGS[lo]["frame"][0]

    def at(name, sgn, sts):
        hk = RINGS[name]["frame"][0]
        return [(hk + sgn * yo, wc, wr, t, name) for yo, wc, wr, t in sts]
    seg_u_top, seg_l_bot = ring_seg(up), ring_seg(lo)
    # pass 4: the ends turned under: every end of every strip closes in a rounded fold (sweep, round_ends), not a
    # square cut; on the top and bottom loops the under layer stops END_UNDER short, under the outer layer's folded end.
    # (A hairpin fold back under the strip was tried first: 0.075 mm inside radius, it crossed itself on the left top loop.)
    # past the under layer's end the outer layer steps down onto the cloth (it ended 0.8 mm up in the air, pass 4)
    y_dn0 = TAB_END - END_UNDER + 0.8
    y_dn1 = TAB_END - 0.8
    step_dn = [(y_dn0 + (y_dn1 - y_dn0) * k / 6, WC_STACK + (WC_BASE - WC_STACK) * smooth01(k / 6), 0.0, 0.0) for k in range(1, 7)]
    outer_end = flat_run(RING_RO + 8, y_dn0, WC_STACK) + step_dn + [(TAB_END, WC_BASE, 0.0, 0.0)]
    top = at(up, 1, chain_st(flat_run(TAB_END - END_UNDER, RING_RO + 3, WC_BASE), seg_u_top, outer_end))
    bottom = at(lo, -1, chain_st(flat_run(TAB_END - END_UNDER, RING_RO + 3, WC_BASE), seg_l_bot, outer_end))
    strap_end = flat_run(RING_RO + 8, RING_RO + JOIN_OVER, WC_STACK)
    s_up = at(up, -1, list(reversed(chain_st(ring_seg(up), strap_end))))
    mid = [(h, WC_BASE, 0.0, 0.0, up if h > (hu + hl) / 2 else lo)
           for h in np.linspace(hu - RING_RO - 3, hl + RING_RO + 3, max(2, int((hu - hl - 2 * RING_RO - 6) / 4)) + 1)[1:-1]]
    s_lo = at(lo, 1, chain_st(ring_seg(lo), strap_end))
    strap = s_up + mid + s_lo
    for nm, path in (("top", top), ("strap", strap), ("bottom", bottom)):
        part = sweep(side, path)
        base = len(LOOPS.verts)
        LOOPS.extend(part)
        loop_info[f"{side}_{nm}"] = dict(vertices=[base, len(LOOPS.verts)], stations=len(path),
                                         ends_h_mm=[round(path[0][0], 1), round(path[-1][0], 1)],
                                         ends_w_mm=[round(path[0][1], 2), round(path[-1][1], 2)])
if "debug" in ARGS:
    lp = self_pairs(LOOPS.verts, LOOPS.faces)
    out(f"loops: {len(lp)} self pairs")
    for a, b in lp[:16]:
        va, vb = LOOPS.faces[a][0], LOOPS.faces[b][0]
        na = next(k for k, v in loop_info.items() if v["vertices"][0] <= va < v["vertices"][1])
        nb2 = next(k for k, v in loop_info.items() if v["vertices"][0] <= vb < v["vertices"][1])
        m = len(LPROF)
        out(f"  {na} row {(va - loop_info[na]['vertices'][0]) // m} x {nb2} row {(vb - loop_info[nb2]['vertices'][0]) // m}")
log["loops_lifted_off_the_cloth_mm"] = [round(x, 2) for x in LIFTED]
lob, ltris = ml.make_object("TT_SkirtLoops", LOOPS, COLL, MAT_CLOTH, provisional_uv=False)
mdlib.write_int_attribute(lob, "TT_Piece", [8] * len(LOOPS.faces))
lob["tt_loops"] = json.dumps(loop_info)
log["loops"] = dict(triangles=ltris, parts=loop_info, construction="top and bottom: one strip each folded round its rim, ends "
                    "stacked and stitched; middle: one strap stitched between the rings, each end folded round a rim and "
                    "stitched back on the strap")
log["choices_mine"].update(loop_gaps_mm=dict(cloth_to_loop=G0, loop_to_ring=G1, stacked=GS), join_over_mm=JOIN_OVER,
                           seam_gap_mm=SEAM_GAP / MM, band_lap_gap_mm=LAP_GAP / MM, band_left_end_past_cb_mm=LEFT_END,
                           facing_keep_off_skin_mm=KEEP / MM, reduce_triangles=REDUCE)
out(f"TT_SkirtLoops: {ltris} triangles")
save("loops")

# ============================================================================================ crossings at rest
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in
          ["TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops"] + sorted(rings)}
own, pairs_ = ml.crossings(meshes)
meshes_t = dict(meshes)
meshes_t[TEE] = ml.world_mesh(tee, True)
_, pt = ml.crossings(meshes_t, against=[TEE])
meshes_b = dict(meshes)
meshes_b["body_trunk"] = (BV, [f for f in TRUNK_F if len(f) == 3] + [t for f in TRUNK_F if len(f) == 4 for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])
_, pb = ml.crossings(meshes_b, against=["body_trunk"])
log["crossings_at_rest"] = dict(self=own, between={"+".join(k): v for k, v in pairs_.items()},
                                with_tee={"+".join(k): v for k, v in pt.items()},
                                with_body_trunk={"+".join(k): v for k, v in pb.items()})
out("crossings self", own, "between", pairs_, "tee", pt, "body", pb)
LOG.parent.mkdir(parents=True, exist_ok=True)
LOG.write_text(json.dumps(log, indent=1) + "\n", encoding="utf-8")
out("wrote", LOG)
