"""Kunoichi Outfit, stage 3: the stirrup leggings and the flat thong sandals (HUM_F), one camp-shoes item.

The objects (projects/kunoichi/reference/pack/objects.md, #11 and #12), each built as what it is:
- The legging is skin tight (close-fitting.md): the body's own leg faces (thighs below the top, knees, shins, feet),
  Phong-tessellated once (`ml.skin_piece`), welded, and pushed OFF out along their smooth normals. It keeps the
  body's weights, so it moves exactly as the leg does. Its three openings are flat cuts (modelling.md, "First: what
  object is it?"): the top, a plane rising to the outside; the toes, a vertical plane along the toes' bases; the
  heel, a plane slanting forward from the ankle strap to the sole, stopped by the strap's own plane.
- The feet are a skin piece, as on the game's own sandals and the Mulhorandi sandals (footwear.md §3, "Build a flat
  sandal as the game builds its own"): the body's feet and shins lifted LIFT onto the sole, the lift fading out by
  LIFT_TO, so the join with the knees doesn't move. The shins come too because the heel opening shows the back of
  the ankle above the feet region. The item masks feet, shins and knees; the legging covers all of them but the toes
  and the heel.
- The sandal: a platform sole (white, its top a red footbed), a toe post up between the big toe and the second, a
  Y-thong from the post to the sole's rim on each side, a flat ankle strap round the legging, and a white edge along
  each side of the heel opening from the sole up to the strap (the source's white line; it also ties the strap to the
  sole: footwear.md §3, "Straps belong to the foot and to the sole").
- White piping round the legging's top.
Left foot first (+x), mirrored; the legging and the skin piece are made whole from the body.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_footwear.py -- [--save]

Numbers: [pack] the painted views (objects.md, "Edge table", heights above the bare sole, here converted to world z by
- SOLE), [example] a piece that passed in game, [measured] the body, [mine] my choice.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import kunoichi_lib as kl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
COLL, MAT, MAT_SKIN = "KN_Footwear", "KN_Footwear", "KN_FootSkin"
SOLE = .0068
MM = .001

# --- numbers ------------------------------------------------------------------------------------------------------------
OFF = .0020                                   # the legging off the skin [example: the Harlequin stockings, 2 mm]
TOP_MID, TOP_SLOPE, TOP_XC = .7765 - SOLE, .15, .111     # top cut: z at the leg's middle (x .111), rising .15 per m to the outside [pack: 77.5-78.0 front and back, 78-79.5 at the side]
TOE_LINE = ((.085, .102), (.150, .080))       # the toe cut, along the toes' bases on the left foot (x, y) [measured: toe web at y .116, toe joint at .065]
HEEL_LOW, HEEL_HIGH = (-.041, .010), (-.072, .125)       # the heel opening's front edge in side view (y, z): at the sole and under the strap [pack: left view]
STRAP_BACK, STRAP_FRONT = 13.1 - SOLE * 100, 14.7 - SOLE * 100     # ankle strap middle, cm [pack: back 12.6-13.6, front 14.3-15.2]
STRAP_W, STRAP_T = .009, .0016                # [pack: the white band 8-10 mm tall; thickness mine]
LIFT, LIFT_FROM, LIFT_TO = .016, .045, .200   # the skin lifted onto the sole, fading out over the ankle [mine; the game's: 12 mm over .060-.095]
SOLE_LOW, SOLE_TOP, SOLE_OUT = -.002, .012, .008         # the sole's underside, its top, and how much wider than the foot [pack: 0.3-2.0 cm; game's sandals 8-10 mm thick, 8 mm wider]
WEB = (.090, .116)                            # the gap between the big toe and the second [example: Mulhorandi sandals, measured]
THONG_W, THONG_T = .006, .0018                # [pack: 5-7 mm; thickness mine]
THONG_RIM = ((.150, .006), (.062, .032))      # where the thong meets the sole's rim, outer and inner side (x, y) [pack: left view; inner mine]
PIPE_R = .0022                                # the top piping and the heel opening's edges [as the skirt's piping, 2 mm; pack 3-5 mm white]
NA = 180
ANG = 2 * np.pi * np.arange(NA) / NA
TAG_LEG, TAG_PIPE, TAG_SOLE, TAG_BED, TAG_THONG = 1, 2, 3, 4, 5

# --- the body -----------------------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
GROUPS = [g.name for g in body.vertex_groups]
CODE = ml.body_region_codes(body)
ss = ml.smoothstep_array
for n in ("KN_Legging", "KN_FootSkin", "KN_Sandals", "KN_LegPiping", "KN_LegTmp"):
    if n in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)


def weight(o, W):
    W = np.array(W, float)
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W[W < .004] = 0
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(GROUPS):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig


def lift(P):
    P = P.copy()
    P[:, 2] += LIFT * (1 - ss(LIFT_FROM, LIFT_TO, P[:, 2]))
    return P


# --- the feet: a skin piece, lifted -----------------------------------------------------------------------------------
FOOT, F0, F1, FINFO = ml.skin_piece(body, "KN_FootSkin", (150, 36), weight, reshape=lift, codes=CODE, collection=COLL)
FOOT["part"] = "skin"
FOOT.data.materials.clear()
FOOT.data.materials.append(bpy.data.materials.get(MAT_SKIN) or bpy.data.materials.new(MAT_SKIN))
FT = BVHTree.FromPolygons([tuple(q) for q in F1], [tuple(p.vertices) for p in FOOT.data.polygons])
print(f"OUT skin piece: {FINFO['vertices']} v, {FINFO['triangles']} t; join {[(j['z'], j['moved_mm']) for j in FINFO['join']]}")

# --- the legging: the body's leg faces, welded and pushed out ------------------------------------------------------------
_w = {}
TMP, L0, L1, _ = ml.skin_piece(body, "KN_LegTmp", (150, 36, 15, 185), lambda o, W: _w.setdefault("W", W), reshape=lift, codes=CODE)
TF = [tuple(p.vertices) for p in TMP.data.polygons]
bpy.data.objects.remove(TMP, do_unlink=True)
keys, idx = {}, []
for p in L0:
    idx.append(keys.setdefault(tuple(np.round(p, 5)), len(keys)))
idx = np.array(idx)
V = np.zeros((len(keys), 3))
W = np.zeros((len(keys), len(GROUPS)))
V[idx] = L1
W[idx] = _w["W"]
F = [tuple(idx[list(f)]) for f in TF]
F = [f for f in F if len(set(f)) == 3]


def vnormals(V, F):
    Fa = np.array(F)
    n = np.cross(V[Fa[:, 1]] - V[Fa[:, 0]], V[Fa[:, 2]] - V[Fa[:, 0]])
    acc = np.zeros_like(V)
    for j in range(3):
        np.add.at(acc, Fa[:, j], n)
    return acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)


N = vnormals(V, F)
probe = (V[:, 2] > .4) & (V[:, 2] < .6)
axis_x = np.sign(V[probe, 0]) * .099
if np.mean(N[probe, 0] * (V[probe, 0] - axis_x)) < 0:            # the body's faces wind outward; make sure
    F = [f[::-1] for f in F]
    N = -N
V = V + N * OFF


def split(V, W, F, d):
    """Cut every triangle the plane d = 0 crosses (d per vertex, linear in space), both sides kept."""
    V, W, d = list(V), list(W), list(np.where(np.abs(d) < 1e-9, 1e-9, d))
    cache, out = {}, []

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            t = d[a] / (d[a] - d[b])
            V.append(V[a] + (V[b] - V[a]) * t)
            W.append(W[a] + (W[b] - W[a]) * t)
            d.append(0.0)
            cache[k] = len(V) - 1
        return cache[k]
    for f in F:
        s = [d[i] >= 0 for i in f]
        if all(s) or not any(s):
            out.append(f)
            continue
        for r in range(3):
            if s[r] != s[(r + 1) % 3] and s[r] != s[(r + 2) % 3]:
                break
        a, b, c = f[r], f[(r + 1) % 3], f[(r + 2) % 3]
        ab, ac = mid(a, b), mid(a, c)
        out += [(a, ab, ac), (ab, b, c), (ab, c, ac)]
    return np.array(V), np.array(W), out


def top_d(P):
    return TOP_MID + TOP_SLOPE * (np.abs(P[:, 0]) - TOP_XC) - P[:, 2]          # > 0 below the top


(tx0, ty0), (tx1, ty1) = TOE_LINE
TOE_N = np.array((ty1 - ty0, -(tx1 - tx0)))                                   # the toe line's normal, pointing back
TOE_N /= np.linalg.norm(TOE_N)
if TOE_N[1] > 0:
    TOE_N = -TOE_N


def toe_d(P):
    return (np.abs(P[:, 0]) - tx0) * TOE_N[0] + (P[:, 1] - ty0) * TOE_N[1]        # > 0 behind the toes


def heel_d(P):
    (y0, z0), (y1, z1) = HEEL_LOW, HEEL_HIGH
    return P[:, 1] - (y0 + (y1 - y0) * (P[:, 2] - z0) / (z1 - z0))            # > 0 in front of the edge


# the strap's plane through the leg: z = strap_z(y), through its back and front middles
SEC = V[(np.abs(V[:, 2] - .135) < .006) & (V[:, 0] > 0)]
Y_BACK, Y_FRONT = SEC[:, 1].min(), SEC[:, 1].max()
Z_BACK, Z_FRONT = STRAP_BACK / 100, STRAP_FRONT / 100
STRAP_SLOPE = (Z_FRONT - Z_BACK) / (Y_FRONT - Y_BACK)


def strap_d(P):
    return P[:, 2] - (Z_BACK + STRAP_SLOPE * (P[:, 1] - Y_BACK))                  # > 0 above the strap's middle


for fn in (top_d, toe_d, heel_d, strap_d):
    V, W, F = split(V, W, F, fn(V))
C = np.array([V[list(f)].mean(0) for f in F])
keep = (top_d(C) > 0) & (toe_d(C) > 0) & ((heel_d(C) > 0) | (strap_d(C) > 0))
F = [f for f, k in zip(F, keep) if k]
used = np.unique(np.array(F).ravel())
remap = -np.ones(len(V), int)
remap[used] = np.arange(len(used))
V, W = V[used], W[used]
F = [tuple(remap[list(f)]) for f in F]
LEG = ml.Part()
LEG.add([Vector(v) for v in V], F, [TAG_LEG] * len(F))
LEG_OBJ, leg_tris = ml.make_object("KN_Legging", LEG, COLL, MAT, tag_attr="KN_Region")
weight(LEG_OBJ, W)
LT = BVHTree.FromPolygons([tuple(v) for v in V], F)
LN = vnormals(V, F)
print(f"OUT legging: {len(V)} v, {leg_tris} t; top z {V[:, 2].max():.4f}, strap plane z {Z_BACK:.3f} (back y {Y_BACK:.3f}) .. {Z_FRONT:.3f} (front y {Y_FRONT:.3f})")


# --- the legging's edges --------------------------------------------------------------------------------------------------
def boundary_loops(F):
    cnt = {}
    for f in F:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            cnt[(a, b)] = cnt.get((a, b), 0) + 1
    nxt = {a: b for (a, b) in cnt if (b, a) not in cnt}
    loops, seen = [], set()
    for s in nxt:
        if s in seen:
            continue
        lp, v = [], s
        while v not in seen:
            seen.add(v)
            lp.append(v)
            v = nxt[v]
        loops.append(lp)
    return loops


def resample_closed(P, step):
    P = np.vstack([P, P[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(int(s[-1] / step), 8)
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.array([[np.interp(u, s, P[:, k]) for k in range(3)] for u in t])


def resample_open(P, step):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(int(s[-1] / step), 3)
    t = np.linspace(0, s[-1], n + 1)
    return np.array([[np.interp(u, s, P[:, k]) for k in range(3)] for u in t])


def nrm_at(q):
    c, n, *_ = LT.find_nearest(Vector(q))
    return Vector(n)


def smooth_closed(P, k=3):
    for _ in range(k):
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    return P


LOOPS = boundary_loops(F)
left_loops = [np.array([V[i] for i in lp]) for lp in LOOPS if np.mean(V[lp, 0]) > 0]
for lp in left_loops:
    print(f"OUT edge loop: {len(lp)} v, z {lp[:, 2].min():.3f}..{lp[:, 2].max():.3f}, y {lp[:, 1].min():.3f}..{lp[:, 1].max():.3f}")
top_loop = max(left_loops, key=lambda a: a[:, 2].mean())
heel_loop = min((lp for lp in left_loops if lp[:, 1].mean() < 0), key=lambda a: a[:, 1].mean())

PIPE = ml.Part()
all_loops = [np.array([V[i] for i in lp]) for lp in LOOPS]
for side in (1, -1):                                              # each leg its own: the body isn't quite symmetric
    top_loop = max((lp for lp in all_loops if np.sign(lp[:, 0].mean()) == side), key=lambda a: a[:, 2].mean())
    pts = smooth_closed(resample_closed(top_loop, .004))
    pts = [LT.find_nearest(Vector(q))[0] for q in pts]            # smoothing pulls a convex loop in: back onto the cloth
    outs = [nrm_at(q) for q in pts]
    pts = [Vector(q) + o * (PIPE_R + .0006) for q, o in zip(pts, outs)]
    PIPE.extend(kl.loop_tube(pts, PIPE_R, 8, TAG_PIPE, outs))


# --- the sole ------------------------------------------------------------------------------------------------------------
def sole_ring():
    foot = F1[(F1[:, 2] < .035 + LIFT) & (F1[:, 0] > 0)]
    cx, cy = foot[:, 0].mean(), foot[:, 1].mean()
    a = np.arctan2(foot[:, 1] - cy, foot[:, 0] - cx)
    r = np.hypot(foot[:, 0] - cx, foot[:, 1] - cy)
    rmax = np.zeros(NA)
    np.maximum.at(rmax, np.round((a % (2 * math.pi)) / (2 * math.pi) * NA).astype(int) % NA, r)
    hull = ml.hull_radii(rmax, ANG) + SOLE_OUT
    for _ in range(10):
        hull = np.maximum(ml.hull_radii(rmax, ANG) + SOLE_OUT * .5, (np.roll(hull, 1) + 2 * hull + np.roll(hull, -1)) / 4)
    ring = np.array([(cx + h * math.cos(t), cy + h * math.sin(t)) for h, t in zip(hull, ANG)])
    return ring, (cx, cy), foot


RING, (CX, CY), FOOTPTS = sole_ring()
EDGE_R = .003                                                 # the sole's rounded top and bottom edges [mine]


def sole_part():
    """A plate with rounded edges: rows inset from the outline at the bottom and top, a fan over each face."""
    c = np.array((CX, CY))
    rows = []                                                  # (inset, z) from the bottom up the wall to the top
    for k in range(5):
        t = k / 4 * math.pi / 2
        rows.append((EDGE_R * (1 - math.sin(t)), SOLE_LOW + EDGE_R * (1 - math.cos(t))))
    for k in range(5):
        t = k / 4 * math.pi / 2
        rows.append((EDGE_R * (1 - math.cos(t)), SOLE_TOP - EDGE_R * (1 - math.sin(t))))
    p = ml.Part()
    Vs = []
    for ins, z in rows:
        for q in RING:
            d = q - c
            dl = np.linalg.norm(d)
            Vs.append(Vector((*(c + d * (dl - ins) / dl), z)))
    nr = len(rows)
    Fs, Ts = [], []
    for j in range(nr - 1):
        for i in range(NA):
            Fs.append((j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i))
            Ts.append(TAG_SOLE)
    Vs += [Vector((CX, CY, SOLE_LOW)), Vector((CX, CY, SOLE_TOP))]
    b, t_ = len(Vs) - 2, len(Vs) - 1
    for i in range(NA):
        Fs.append(((i + 1) % NA, i, b))
        Ts.append(TAG_SOLE)
        Fs.append(((nr - 1) * NA + i, (nr - 1) * NA + (i + 1) % NA, t_))
        Ts.append(TAG_BED)
    Fs = [ml.orient(Vs, f, (sum((Vs[i] for i in f), Vector()) / len(f)) - Vector((CX, CY, (SOLE_LOW + SOLE_TOP) / 2))) for f in Fs]
    p.add(Vs, Fs, Ts)
    return p


SANDAL = ml.Part()
SANDAL.extend(sole_part())


def rim_point(x, y):
    i = np.argmin(np.hypot(RING[:, 0] - x, RING[:, 1] - y))
    return np.array((RING[i, 0], RING[i, 1], SOLE_TOP - .0005))


def out_of(q, gap):
    """q pushed out of the foot and the legging to `gap` off whichever is outermost."""
    q = Vector(q)
    for _ in range(3):
        for t in (FT, LT):
            c, nn, *_ = t.find_nearest(q)
            if c is not None and (q - c).dot(nn) < gap:
                q = c + nn * gap
    return q


# --- the heel opening's edges: from the sole up to the strap, each side -----------------------------------------------
hl = heel_loop
under = strap_d(hl) < -STRAP_W * .3                              # below the strap's band
above_sole = hl[:, 2] > SOLE_TOP + .002
sel = under & above_sole
# the loop runs round: take the two runs of selected points (outer and inner side)
runs, cur = [], []
for k in range(len(hl)):
    if sel[k]:
        cur.append(hl[k])
    elif cur:
        runs.append(cur)
        cur = []
if cur:
    if runs and sel[0]:
        runs[0] = cur + runs[0]
    else:
        runs.append(cur)
runs = [np.array(r) for r in runs if len(r) > 3]
print(f"OUT heel opening edges: {len(runs)} runs, {[len(r) for r in runs]} v")
for r in runs:
    if r[0, 2] > r[-1, 2]:
        r = r[::-1]
    r = resample_open(r, .003)
    lo = r[0].copy()
    lo[2] = SOLE_TOP - .001                                       # into the footbed
    r = np.vstack([lo, r])
    outs = [nrm_at(q) for q in r]
    path = np.array([tuple(Vector(q) + o * (PIPE_R + .0003)) for q, o in zip(r, outs)])
    for _ in range(14):                                           # the cut runs across the faces' facets: smooth it
        path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    path = [out_of(q, PIPE_R + .0003) for q in path]
    path[0] = Vector(r[0])
    SANDAL.extend(kl.cord(path, PIPE_R, 8, TAG_PIPE, outs=outs, tip=.5))


# --- the ankle strap: a flat band round the legging, in the strap's plane ---------------------------------------------
ankle, knee = (np.array(rig.matrix_world @ rig.data.bones[b].head_local) for b in ("Ankle_L", "Knee_L"))
ax = (knee - ankle) / np.linalg.norm(knee - ankle)
mid_y = (Y_BACK + Y_FRONT) / 2
centre = ankle + ax * ((Z_BACK + STRAP_SLOPE * (mid_y - Y_BACK) - ankle[2]) / ax[2])
e1 = np.array((1.0, 0, 0))
e2 = np.array((0, 1.0, STRAP_SLOPE))
e2 /= np.linalg.norm(e2)
pn = np.cross(e1, e2)                                             # the plane's normal, up the leg


def section_r(c):
    r = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = math.cos(t) * e1 + math.sin(t) * e2
        h = LT.ray_cast(Vector(c + d * .12), Vector(-d), .12)[0]
        r[i] = np.linalg.norm(np.array(h) - c) if h else 0
    return r


secs = [section_r(centre + pn * h) for h in np.linspace(-STRAP_W / 2 - .001, STRAP_W / 2 + .001, 9)]
rb = ml.hull_radii(np.max(secs, axis=0), ANG)
hs = np.linspace(-STRAP_W / 2, STRAP_W / 2, 5)
cols = list(range(0, NA, 2))
n, m = len(cols), len(hs)
Vb = [Vector(centre + pn * h + (math.cos(ANG[i]) * e1 + math.sin(ANG[i]) * e2) * (rb[i] + off)) for off in (STRAP_T + .0008, .0008) for h in hs for i in cols]
b = n * m
Fb = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
Fb += [(b + j * n + i, b + (j + 1) * n + i, b + (j + 1) * n + (i + 1) % n, b + j * n + (i + 1) % n) for j in range(m - 1) for i in range(n)]
Fb += [(e * n + i, b + e * n + i, b + e * n + (i + 1) % n, e * n + (i + 1) % n) for e in (0, m - 1) for i in range(n)]
Fb = [ml.orient(Vb, f, (sum((Vb[i] for i in f), Vector()) / 4) - Vector(centre + pn * (sum((Vb[i] for i in f), Vector()) / 4 - Vector(centre)).dot(Vector(pn)))) for f in Fb]
SANDAL.add(Vb, Fb, [TAG_PIPE] * len(Fb))
print(f"OUT ankle strap: middle z {Z_BACK:.3f} back .. {Z_FRONT:.3f} front, {2000 * rb.mean():.0f} mm across, {STRAP_W * 1000:.0f} mm wide")


# --- the toe post and the Y-thong ----------------------------------------------------------------------------------------
def top_of(x, y):
    hits = [t.ray_cast(Vector((x, y, .30)), Vector((0, 0, -1)), .4)[0] for t in (FT, LT)]
    return max(h.z for h in hits if h is not None)


web_floor = top_of(*WEB)
web_z = max(top_of(WEB[0] + dx, WEB[1] + dy) for dx in np.linspace(-.008, .008, 9) for dy in np.linspace(-.008, .004, 7)) + .001
                                                                  # the post's knot level with the toes' tops beside the web, as on a real thong
post_top = np.array((WEB[0], WEB[1], web_z))
SANDAL.extend(kl.cord([Vector((WEB[0], WEB[1] + .002, SOLE_TOP - .002)), Vector((WEB[0], WEB[1] + .001, (SOLE_TOP + web_z) / 2)), Vector(post_top)],
                      .0022, 8, TAG_THONG, outs=[Vector((1, 0, 0))] * 3))
SANDAL.extend(ml.sphere(Vector(post_top) + Vector((0, 0, .0010)), .0036, n=12, m=8, tag=TAG_THONG))
SOLE_P = sole_part()
ST = BVHTree.FromPolygons([tuple(v) for v in SOLE_P.verts], SOLE_P.faces)


def laid(q, f, sx):
    """The surface under q seen from outside: a ray from above that tilts out to the side as the strap runs down it."""
    d = Vector((sx * 1.4 * f, 0, 1)).normalized()
    o = Vector(q) + d * .2
    best = None
    for t in (FT, LT, ST):
        h, nn, _, dist = t.ray_cast(o, -d, .4)
        if h is not None and (best is None or dist < best[2]):
            best = (h, nn, dist)
    return best[0] + best[1] * (THONG_T / 2 + .0006), best[1]


for rx, ry in THONG_RIM:
    end = rim_point(rx, ry)
    sx = 1 if rx > CX else -1
    fs = np.linspace(0, 1, 60)
    hits = [laid(post_top + (end - post_top) * f, f, sx) for f in fs]
    cut = next((k for k, (q, _) in enumerate(hits) if q.z < SOLE_TOP + .0035), len(hits) - 1)
    hits, fs = hits[:cut + 1], fs[:cut + 1]                        # down the foot's side to the footbed, not out to the rim
    P_ = np.array([tuple(q) for q, _ in hits])
    for _ in range(4):
        P_[1:-1] = (P_[:-2] + 2 * P_[1:-1] + P_[2:]) / 4
    hits = [laid(q, f, sx) for q, f in zip(P_, fs)]                # back onto the surface by the same rays (a nearest point would gather them on the legging's cut edge)
    path = []
    for q, _ in hits:                                              # out of the knot it falls no faster than 1 in 1.5, over the web's dip
        dxy = math.hypot(q.x - post_top[0], q.y - post_top[1])
        path.append(Vector((q.x, q.y, max(q.z, web_z - dxy / 1.5))))
    N_ = np.array([tuple(n) for _, n in hits])
    for _ in range(4):
        N_[1:-1] = (N_[:-2] + 2 * N_[1:-1] + N_[2:]) / 4
    path[0] = Vector(post_top)
    path[-1] = Vector((path[-1].x, path[-1].y, SOLE_TOP - .001))   # into the footbed
    A = np.array([tuple(q) for q in path])                         # even stations, 3 mm apart, and calm normals
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
    u = np.linspace(0, arc[-1], max(int(arc[-1] / .003), 4) + 1)
    A = np.array([[np.interp(x, arc, A[:, k]) for k in range(3)] for x in u])
    N2 = np.array([[np.interp(x, arc, N_[:, k]) for k in range(3)] for x in u])
    for _ in range(2):
        A[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
    for _ in range(8):
        N2[1:-1] = (N2[:-2] + 2 * N2[1:-1] + N2[2:]) / 4
    path = [Vector(q) for q in A]
    outs = [Vector(n).normalized() for n in N2]
    outs[-1] = outs[-2] = (outs[-3] + Vector((sx, 0, 0))).normalized()
    lifts = np.zeros(len(path))
    for rnd in range(60):                                          # settle: lift every station whose faces cut the foot or the legging
        st = kl.frames([q + o * l_ for q, o, l_ in zip(path, outs, lifts)], outs)
        Vt, Ft = [], []
        corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for s_ in st:
            Vt += [s_["c"] + s_["side"] * (sw * THONG_W / 2) + s_["out"] * (sn * THONG_T / 2) for sw, sn in corners]
        mm_ = len(st)
        for k_ in range(mm_ - 1):
            mid = (st[k_]["c"] + st[k_ + 1]["c"]) / 2
            for k in range(4):
                q = [4 * k_ + k, 4 * k_ + (k + 1) % 4, 4 * (k_ + 1) + (k + 1) % 4, 4 * (k_ + 1) + k]
                Ft.append(ml.orient(Vt, q, sum((Vt[i] for i in q), Vector()) / 4 - mid))
        for k_, o in ((0, 1), (mm_ - 1, mm_ - 2)):
            Ft.append(ml.orient(Vt, [4 * k_ + k for k in range(4)], st[k_]["c"] - st[o]["c"]))
        tt = BVHTree.FromPolygons([tuple(v) for v in Vt], Ft)
        bad = {i for t in (FT, LT) for i, _ in tt.overlap(t)}
        stations = {min(f_ // 4, mm_ - 2) for f_ in bad if f_ < 4 * (mm_ - 1)}
        stations = {k for k in stations if 1 <= k < mm_ - 2}           # the post and the end go in by design
        if not stations:
            break
        for k in stations:
            lifts[k] += .00015
            lifts[k + 1] += .00015
        for _ in range(3):                                         # a smooth lift, no kinks
            lifts[1:-1] = np.maximum(lifts[1:-1], (lifts[:-2] + 2 * lifts[1:-1] + lifts[2:]) / 4)
    sx_pairs = [(i, j) for i, j in tt.overlap(tt) if i != j and not set(Ft[i]) & set(Ft[j])]
    self_x = len(sx_pairs)
    if sx_pairs:
        print("OUT   self-crossing stations", sorted({min(i // 4, mm_ - 1) for i, _ in sx_pairs}), "of", mm_)
    print(f"OUT thong to rim ({rx}, {ry}): {mm_} stations, settled in {rnd} rounds, most lift {1000 * lifts.max():.2f} mm; crosses itself {self_x}")
    SANDAL.add(Vt, Ft, [TAG_THONG] * len(Ft))

# --- mirror, objects, weights ----------------------------------------------------------------------------------------------
both = ml.pair(SANDAL)
SAN_OBJ, san_tris = ml.make_object("KN_Sandals", both, COLL, MAT, tag_attr="KN_Region", sharp_angle=50)
pipe_both = PIPE
PIPE_OBJ, pipe_tris = ml.make_object("KN_LegPiping", pipe_both, COLL, MAT, tag_attr="KN_Region")


def near_weights(P, Q, Wq, sigma=.010):
    out = np.zeros((len(P), Wq.shape[1]))
    for i, q in enumerate(P):
        d = np.linalg.norm(Q - q, axis=1)
        g = np.exp(-((d - d.min()) / sigma) ** 2 / 2)
        out[i] = g @ Wq / g.sum()
    return out


for o in (SAN_OBJ, PIPE_OBJ):
    P = np.array([tuple(v.co) for v in o.data.vertices])
    weight(o, near_weights(P, V, W))

# --- checks ----------------------------------------------------------------------------------------------------------------
def tri_tree(o):
    P = np.array([tuple(v.co) for v in o.data.vertices])
    o.data.calc_loop_triangles()
    T_ = [tuple(t.vertices) for t in o.data.loop_triangles]
    return P, T_, BVHTree.FromPolygons([tuple(p) for p in P], T_)


BT = BVHTree.FromPolygons([tuple(v) for v in BV], [tuple(p.vertices) for p in body.data.polygons])
trees = {o.name: tri_tree(o) for o in (LEG_OBJ, SAN_OBJ, PIPE_OBJ, FOOT)}
for a in trees:
    for b_ in trees:
        if a < b_:
            print(f"OUT crossings {a} x {b_}: {len(trees[a][2].overlap(trees[b_][2]))}")
    print(f"OUT self-crossings {a}: {len(trees[a][2].overlap(trees[a][2])) - 0}")
POST = [np.array((sx_ * post_top[0], post_top[1], post_top[2])) for sx_ in (1, -1)]


def where(p):
    if p[2] < SOLE_TOP + .005:
        return "in the sole"
    if min(np.linalg.norm(p[:2] - q[:2]) for q in POST) < .010 and p[2] < post_top[2] + .010:
        return "at the post"
    if abs(strap_d(p[None])[0]) < STRAP_W:
        return "at the strap"
    return "other"


def sorted_crossings(a, b_):
    Pa, Ta, ta = trees[a]
    Pb, Tb, tb = trees[b_]
    out = {}
    for i, j in ta.overlap(tb):
        if a == b_ and (i == j or set(Ta[i]) & set(Ta[j])):
            continue
        c = (Pa[list(Ta[i])].mean(0) + Pb[list(Tb[j])].mean(0)) / 2
        k = where(c)
        out.setdefault(k, []).append(c)
    if "other" in out or "at the strap" in out:
        for k in ("other", "at the strap"):
            if k in out:
                v = np.array(out[k])
                print(f"OUT   {a} x {b_} {k} samples", np.round(v[v[:, 0] > 0][::max(1, len(v) // 12)], 3).tolist())
    return {k: (len(v), np.round(np.array(v).min(0), 3).tolist(), np.round(np.array(v).max(0), 3).tolist()) for k, v in out.items()}


for a, b_ in (("KN_Legging", "KN_Sandals"), ("KN_FootSkin", "KN_Sandals"), ("KN_Sandals", "KN_Sandals"), ("KN_LegPiping", "KN_Legging")):
    print(f"OUT where {a} x {b_}: {sorted_crossings(a, b_)}")
P, _, _ = trees["KN_Legging"]
off = []
for q in P[::3]:
    c, nn, *_ = FT.find_nearest(Vector(q))
    if c is not None and (Vector(q) - c).length < .03:
        off.append((Vector(q) - c).dot(nn))
off = np.array(off)
print(f"OUT legging to the lifted skin: least {1000 * off.min():.2f} mm, p5 {1000 * np.percentile(off, 5):.2f}, under 0: {(off < 0).sum()} of {len(off)}")
legP = P[P[:, 2] > LIFT_TO + .01]
d_body = []
for q in legP[::4]:
    c, nn, *_ = BT.find_nearest(Vector(q))
    d_body.append((Vector(q) - c).dot(nn))
d_body = np.array(d_body)
print(f"OUT legging to the body above z {LIFT_TO + .01:.2f}: least {1000 * d_body.min():.2f} mm, median {1000 * np.median(d_body):.2f}")
print(f"OUT sole {1000 * np.ptp(RING[:, 0]):.0f} x {1000 * np.ptp(RING[:, 1]):.0f} mm (foot {1000 * np.ptp(FOOTPTS[:, 0]):.0f} x {1000 * np.ptp(FOOTPTS[:, 1]):.0f}), z {SOLE_LOW}..{SOLE_TOP}; "
      f"lowest lifted skin {F1[:, 2].min():.4f}; post: web floor z {web_floor:.4f}, knot z {web_z:.4f}")
print(f"OUT triangles: legging {leg_tris}, piping {pipe_tris}, sandals {san_tris}, skin piece {FINFO['triangles']}")

if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
