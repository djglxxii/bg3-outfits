"""Kunoichi Outfit, stage 3: the stirrup leggings and the flat thong sandals (HUM_F), one camp-shoes item.

Rebuilt 2026-12-05 to source 1 (the user picked option A: "go with A, find an example first"). The examples
(docs/developer-handbook.md, 2026-12-05, "Vanilla examples for a toeless stirrup stocking and a slingback sandal"):
the game's own toeless stockings, `HUM_F_CLT_Mizora_Footwear_A` (heel, sole and toes cut away, its edge folded back) and
`HUM_F_ARM_Robe_Umberlee_A_Footwear_A` (a stirrup under the arch), worn over the bare foot; the Deva camp sandal
(`HUM_F_CLT_Camp_Deva_A_Footwear`: one strap up the back of the heel to the ankle strap, straps running into the sole);
the Harlequin boots' buckle (a flat frame with a middle bar on the strap, passed in game).

The objects, each built as what it is:
- KN_Legging, a knit stocking, skin tight (close-fitting.md): the body's own leg faces (thighs below the top, knees,
  shins, feet), Phong-tessellated once (`ml.skin_piece`) and welded; its three openings are flat cuts (modelling.md,
  "First: what object is it?"): the top, a plane rising to the outside; the toes, a vertical plane along the toes'
  bases; the heel, a plane slanting forward from the ankle strap to the sole, stopped by the strap's own plane. Two
  faces, OFF_IN and OFF_OUT off the skin (a knit 1 mm thick), closed at every edge by a rolled edge; at the toes and
  the heel the edge is turned in as a hem (HEM_W wide, its outer face HEM_UP proud), as on Mizora's stocking. It keeps
  the body's weights, so it moves exactly as the leg does. Faces carry KN_Side: 0 outer, 1 inner, 2 the rolled edge.
- KN_LegPiping (the name kept for the export and texture stages): since 2026-12-05 not a cord but the flat white band
  bound over the legging's top edge, BAND_H deep on each face, BAND_T thick, with an elastic in it (the grip). The
  legging's two faces are lifted TOP_SHIFT under it, so the band's inner half lies between them and the skin.
- KN_FootSkin, the body's feet and shins lifted LIFT onto the sole (footwear.md §3, "Build a flat sandal as the game
  builds its own"), the lift fading out by LIFT_TO. The item masks feet, shins and knees; the legging covers all of
  them but the toes and the heel.
- KN_Sandals: a platform sole (white rim, a red footbed); a toe post up between the big toe and the second, capped
  where the thong's two flat bands meet over it; each band down over the foot to the footbed and into the sole (a
  slot); one flat strap from inside the sole up the back of the bare heel, under the ankle strap and folded back down
  over it (a keeper loop), as the Deva sandal's; a flat ankle strap round the legging, its end lapping over itself on
  the outside of the ankle and closed by a buckle (tag 6, metal). Face tags: 2 straps, 3 sole, 4 footbed, 5 thong,
  6 buckle.
Left foot first (+x), mirrored; the legging and the skin piece are made whole from the body.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_footwear.py -- [--save]

Numbers: [pack] the painted views (objects.md, "Edge table", heights above the bare sole, here converted to world z by
- SOLE), [source] source 1, [example] a piece that passed in game or a vanilla one, [measured] the body, [mine] my
choice.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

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
OFF_IN, OFF_OUT = .0008, .0018                 # the legging's two faces off the skin: a knit 1 mm thick [mine; the old single face sat at 2 mm, the Harlequin stockings']
HEM_W, HEM_UP = .004, .0004                    # the turned hem at the toes and the heel: 4 mm deep, its outer face 0.4 mm proud [mine, after Mizora's folded edge]
BAND_H, BAND_T, BAND_GAP = .010, .0007, .0004  # the top band: 10 mm on each face, 0.7 mm thick, 0.4 mm off the knit [source: a flat white band; sizes mine]
TOP_SHIFT = .0006                              # the knit lifted under the band, so the band's inner half has room against the skin [mine]
TOP_MID, TOP_SLOPE, TOP_XC = .7765 - SOLE, .15, .111     # top cut: z at the leg's middle (x .111), rising .15 per m to the outside [pack: 77.5-78.0 front and back, 78-79.5 at the side]
TOE_LINE = ((.085, .102), (.150, .080))       # the toe cut, along the toes' bases on the left foot (x, y) [measured: toe web at y .116, toe joint at .065]
HEEL_LOW, HEEL_HIGH = (-.041, .010), (-.072, .125)       # the heel opening's front edge in side view (y, z): at the sole and under the strap [pack: left view]
STRAP_BACK, STRAP_FRONT = 13.1 - SOLE * 100, 14.7 - SOLE * 100     # ankle strap middle, cm [pack: back 12.6-13.6, front 14.3-15.2]
STRAP_W, STRAP_T = .009, .0018                # [pack: the white band 8-10 mm tall; thickness mine]
BACK_W, BACK_T = .008, .0016                  # the strap up the heel [source: as wide as the thong; mine]
TAIL_DEG, BUCKLE_DEG = 30.0, 4.0              # the ankle strap's end laps 30 degrees past the buckle, which sits 4 degrees in [mine]
BK_L, BK_W, BK_B, BK_H = .012, .013, .0015, .0015        # the buckle: 12 mm along the strap (slots wide enough for the end to climb through), 13 across, wire bars 1.5 x 1.5 mm [mine; the Harlequin boots' 15 x 17 on a 12 mm strap]
LIFT, LIFT_FROM, LIFT_TO = .016, .045, .200   # the skin lifted onto the sole, fading out over the ankle [mine; the game's: 12 mm over .060-.095]
SOLE_LOW, SOLE_TOP, SOLE_OUT = -.002, .012, .008         # the sole's underside, its top, and how much wider than the foot [pack: 0.3-2.0 cm; game's sandals 8-10 mm thick, 8 mm wider]
SLOT = .004                                   # how far the thong and the heel strap run down into the sole [mine]
WEB = (.090, .116)                            # the gap between the big toe and the second [example: Mulhorandi sandals, measured]
THONG_W, THONG_T = .008, .0018                # [source: flat bands about as wide as the toe; mine]
THONG_RIM = ((.150, .006), (.055, .060))      # where the thong meets the sole's rim, outer and inner side (x, y) [pack: left view; inner mine: by the ball of the big toe, where the foot meets the footbed (at y .032 it ran under the arch)]
NA = 180
ANG = 2 * np.pi * np.arange(NA) / NA
TAG_LEG, TAG_STRAP, TAG_SOLE, TAG_BED, TAG_THONG, TAG_BUCKLE = 1, 2, 3, 4, 5, 6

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


def face_attr(o, name, values):
    a = o.data.attributes.get(name) or o.data.attributes.new(name, "INT", "FACE")
    a.data.foreach_set("value", np.asarray(values, np.int32))


# --- flat bands: a rounded section (its long edges half-round) swept along a path -------------------------------------
def band_section(w, t):
    """(across, out) points of a flat band's section, w wide and t thick, its two long edges semicircles."""
    r, c = t / 2, w / 2 - t / 2
    pts = [(c + r * math.cos(a), r * math.sin(a)) for a in np.radians(np.linspace(-90, 90, 5))]
    pts += [(0.0, r)]
    pts += [(-c + r * math.cos(a), r * math.sin(a)) for a in np.radians(np.linspace(90, 270, 5))]
    pts += [(0.0, -r)]
    return pts


def band(path, outs, w, t, tag, closed=False, widths=None):
    """A flat band along `path` (its middle), its face turned toward `outs`; open ends capped flat."""
    n = len(path)
    if closed:
        sts = []
        for i, c in enumerate(path):
            along = (path[(i + 1) % n] - path[i - 1]).normalized()
            out = outs[i] - along * outs[i].dot(along)
            out.normalize()
            sts.append(dict(c=c, out=out, side=along.cross(out), along=along))
    else:
        sts = kl.frames(path, outs)
    V, F = [], []
    for i, s_ in enumerate(sts):
        sec = band_section(w * (widths[i] if widths is not None else 1.0), t)
        V += [s_["c"] + s_["side"] * a + s_["out"] * b for a, b in sec]
    m = len(band_section(w, t))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        cen = (sts[i]["c"] + sts[j]["c"]) / 2
        for k in range(m):
            q = [i * m + k, i * m + (k + 1) % m, j * m + (k + 1) % m, j * m + k]
            F.append(ml.orient(V, q, sum((V[x] for x in q), Vector()) / 4 - cen))
    if not closed:
        for i, o in ((0, 1), (n - 1, n - 2)):
            V.append(sts[i]["c"])
            c_ = len(V) - 1
            for k in range(m):
                q = [i * m + k, i * m + (k + 1) % m, c_]
                F.append(ml.orient(V, q, sts[i]["c"] - sts[o]["c"]))
    p = ml.Part()
    p.add(V, F, [tag] * len(F))
    return p


def tree_of(part):
    return BVHTree.FromPolygons([tuple(v) for v in part.verts], part.faces)


def even(P, step):
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, s[-1], max(int(s[-1] / step), 3) + 1)
    return np.array([[np.interp(x, s, P[:, k]) for k in range(3)] for x in u])


def smooth_open(P, k):
    P = np.array(P, float)
    for _ in range(k):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P


def smooth_closed(P, k=3):
    for _ in range(k):
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    return P


# --- the feet: a skin piece, lifted -----------------------------------------------------------------------------------
FOOT, F0, F1, FINFO = ml.skin_piece(body, "KN_FootSkin", (150, 36), weight, reshape=lift, codes=CODE, collection=COLL)
FOOT["part"] = "skin"
FOOT.data.materials.clear()
FOOT.data.materials.append(bpy.data.materials.get(MAT_SKIN) or bpy.data.materials.new(MAT_SKIN))
FT = BVHTree.FromPolygons([tuple(q) for q in F1], [tuple(p.vertices) for p in FOOT.data.polygons])
print(f"OUT skin piece: {FINFO['vertices']} v, {FINFO['triangles']} t; join {[(j['z'], j['moved_mm']) for j in FINFO['join']]}")

# --- the legging: the body's leg faces, welded, cut -----------------------------------------------------------------------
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
V = V + N * OFF_OUT                                               # the cuts are placed on the outer face, as before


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
N = vnormals(V, F)
S = V - N * OFF_OUT                                               # the skin-side base the two faces are offset from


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


LOOPS = boundary_loops(F)
TOPS = {side: max((lp for lp in LOOPS if np.sign(V[lp, 0].mean()) == side), key=lambda lp: V[lp, 2].mean()) for side in (1, -1)}
top_ids = set(TOPS[1]) | set(TOPS[-1])
for lp in LOOPS:
    if V[lp, 0].mean() > 0:
        print(f"OUT edge loop: {len(lp)} v, z {V[lp, 2].min():.3f}..{V[lp, 2].max():.3f}, y {V[lp, 1].min():.3f}..{V[lp, 1].max():.3f}"
              f"{' (top)' if lp[0] in top_ids else ''}")


def dist_to(loops):
    """Each base vertex's distance to the nearest of these edge loops, the loops sampled every 0.5 mm (their vertices
    alone lie up to 10 mm apart on the top)."""
    pts = []
    for lp in loops:
        P = S[lp + lp[:1]]
        for p0, p1 in zip(P[:-1], P[1:]):
            n = max(int(np.linalg.norm(p1 - p0) / .0005), 1)
            pts += [p0 + (p1 - p0) * k / n for k in range(n)]
    kd = KDTree(len(pts))
    for k, q in enumerate(pts):
        kd.insert(Vector(q), k)
    kd.balance()
    return np.array([kd.find(Vector(q))[2] for q in S])


D_HEM = dist_to([lp for lp in LOOPS if lp[0] not in top_ids])
D_TOP = dist_to([TOPS[1], TOPS[-1]])
# the toe and heel openings' edges bridge narrow hollows, as an elastic edge would: each loop point moved out in the
# loop's plane to the convex hull of the edge within 12 mm of it, across the clefts between the toes and the dips by
# the ankle bone (1.0.0.17's review: the toe edge dipped into each cleft, the heel edge zigzagged), at most 2.5 mm,
# faded in above the sole; the knit behind it follows, fading out 8-16 mm from the edge [mine]
HULL_WIN, HULL_MAX = {True: .025, False: .012}, {True: .004, False: .0025}   # toe opening, heel opening [mine]                                 # an elastic edge bridges a narrow hollow (a cleft between toes),
                                                                  # not a broad one: the whole section's hull stood the heel edge 4.2 mm
                                                                  # off behind the ankle bone as a fin (1.0.0.17's third look) [mine]


def hull2(Q):
    """The convex hull of 2D points, counter-clockwise (monotone chain)."""
    pts = sorted(map(tuple, Q))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])     # noqa: E731
    lo, hi = [], []
    for p_ in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p_) <= 0:
            lo.pop()
        lo.append(p_)
    for p_ in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p_) <= 0:
            hi.pop()
        hi.append(p_)
    return np.array(lo[:-1] + hi[:-1])


def to_hull(q, H):
    best, bd = q, 1e9
    for h0, h1 in zip(H, np.roll(H, -1, axis=0)):
        e = h1 - h0
        t = np.clip(np.dot(q - h0, e) / max(np.dot(e, e), 1e-18), 0, 1)
        c = h0 + e * t
        d = np.linalg.norm(q - c)
        if d < bd:
            best, bd = c, d
    return best


D_TOE = dist_to([lp for lp in LOOPS if lp[0] not in top_ids])
_wt = 1 - ss(.008, .016, D_TOE)
_d = np.zeros_like(S)
_fix = np.zeros(len(S), bool)
for lp in LOOPS:
    if lp[0] in top_ids:
        continue
    P = S[lp]
    c = P.mean(0)
    e1, e2 = np.linalg.svd(P - c)[2][:2]
    Q = np.c_[(P - c) @ e1, (P - c) @ e2]
    zlo = P[:, 2].min()
    toe = bool(P[:, 1].mean() > 0)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
    tot = arc[-1]
    Hg = hull2(Q)
    raw = np.zeros((len(lp), 3))
    for k, a_ in enumerate(lp):
        _fix[a_] = True
        if toe:                                                    # the toes: the whole section's hull, upward only, so the
            dq = to_hull(Q[k], Hg) - Q[k]                          # edge spans the clefts and stays on the big and little toes' sides
        else:                                                      # the heel: the edge within 12 mm only, the broad hollow
            dk = np.abs(arc[:-1] - arc[k])                         # behind the ankle bone is not bridged
            dq = to_hull(Q[k], hull2(Q[np.minimum(dk, tot - dk) < HULL_WIN[toe]])) - Q[k]
        dv = dq[0] * e1 + dq[1] * e2
        n_ = np.linalg.norm(dv)
        if n_ < 1e-9:
            continue
        w_ = max(0.0, dv[2] / n_) ** 2 if toe else 1.0
        raw[k] = dv * min(1.0, HULL_MAX[toe] / n_) * w_ * ss(.003, .012, P[k, 2] - zlo)    # faded in above the sole
    for _ in range(4 if not toe else 0):                           # smooth along the heel edge: no step between neighbours
        raw = (np.roll(raw, 1, 0) + 2 * raw + np.roll(raw, -1, 0)) / 4
    for k, a_ in enumerate(lp):
        _d[a_] = raw[k]
_nb = [set() for _ in range(len(S))]
for f in F:
    for a_ in f:
        _nb[a_] |= set(f) - {a_}
_nb = [list(x) for x in _nb]
_reg = [i for i in np.flatnonzero(_wt > 0) if not _fix[i]]
for _ in range(80):
    for i in _reg:
        _d[i] = _d[_nb[i]].mean(0) * _wt[i]
_lift = np.einsum("ij,ij->i", _d, N)
_d -= N * np.minimum(_lift, 0)[:, None]                            # never into the skin
S = S + _d
V = S + N * OFF_OUT
_m = np.linalg.norm(_d, axis=1)
print(f"OUT toe and heel edges on the hull: most {_m.max() * 1000:.1f} mm moved, {int((_m > .0003).sum())} points")
HEM = HEM_UP * (1 - ss(HEM_W * .6, HEM_W, D_HEM))
SHIFT = TOP_SHIFT * (1 - ss(.025, .035, D_TOP))                  # the leg's faces are 10-15 mm: lifted to 25 mm down, so the band's 10 mm lies on lifted knit everywhere [mine]
O_OUT, O_IN = OFF_OUT + HEM + SHIFT, OFF_IN + SHIFT
nV = len(S)

# each boundary vertex: the direction in the surface out of the cloth across the edge
Bdir = np.zeros_like(S)
for lp in LOOPS:
    for k, a in enumerate(lp):
        b, z = lp[(k + 1) % len(lp)], lp[k - 1]
        for e0, e1 in ((a, b), (z, a)):
            t = S[e1] - S[e0]
            Bdir[a] += np.cross(t, N[a])                          # faces wound outward: the cloth is left of the walk, so t x N points off it
Bdir /= np.maximum(np.linalg.norm(Bdir, axis=1, keepdims=True), 1e-12)
_ins = np.array([V[list(f)].mean(0) for f in F])
_kd = KDTree(len(_ins))
for k, q in enumerate(_ins):
    _kd.insert(Vector(q), k)
_kd.balance()
for lp in LOOPS:                                                  # calm along the edge: at the cut's corners and slivers the
    for _ in range(6):                                            # rolled edge's quads folded over (40 folded UV triangles)
        Bl = Bdir[lp]
        Bl = (np.roll(Bl, 1, 0) + 2 * Bl + np.roll(Bl, -1, 0)) / 4
        Bl -= N[lp] * np.sum(Bl * N[lp], axis=1, keepdims=True)
        Bdir[lp] = Bl / np.maximum(np.linalg.norm(Bl, axis=1, keepdims=True), 1e-12)
_lp0 = LOOPS[0][0]
if np.dot(Bdir[_lp0], V[_lp0] - _ins[_kd.find(Vector(V[_lp0]))[1]]) < 0:
    Bdir = -Bdir
    print("OUT boundary direction flipped")

ROLL = 4                                                          # rows across the rolled edge, outer to inner
REACH = np.ones(len(S))                                           # how far the roll reaches past the cut, of its radius:
for lp in LOOPS:                                                  # little at a sharp corner of the cut, where it folded
    n_ = len(lp)                                                  # over itself (the toe cut's corners: 12 folded quads)
    for k, a_ in enumerate(lp):
        t1 = S[a_] - S[lp[(k - 3) % n_]]
        t2 = S[lp[(k + 3) % n_]] - S[a_]
        c_ = np.dot(t1, t2) / max(np.linalg.norm(t1) * np.linalg.norm(t2), 1e-12)
        if c_ < math.cos(math.radians(40)):
            for j in range(-2, 3):
                REACH[lp[(k + j) % n_]] = .15
PV = [Vector(q) for q in S + N * O_OUT[:, None]] + [Vector(q) for q in S + N * O_IN[:, None]]
PW = [W, W]
PF = [tuple(f) for f in F] + [tuple(nV + i for i in reversed(f)) for f in F]
PSIDE = [0] * len(F) + [1] * len(F)
roll_row = {}
for lp in LOOPS:
    for a in lp:
        mid, rad = (O_OUT[a] + O_IN[a]) / 2, (O_OUT[a] - O_IN[a]) / 2
        rows = [a]
        for r in range(1, ROLL):
            phi = math.pi / 2 - math.pi * r / ROLL                # +90 (outer) .. -90 (inner)
            PV.append(Vector(S[a] + N[a] * (mid + rad * math.sin(phi)) + Bdir[a] * (rad * REACH[a] * math.cos(phi))))
            rows.append(len(PV) - 1)
        rows.append(nV + a)
        roll_row[a] = rows
        PW.append(np.repeat(W[a:a + 1], ROLL - 1, axis=0))
    for k, a in enumerate(lp):
        b = lp[(k + 1) % len(lp)]
        for r in range(ROLL):
            q = [roll_row[a][r], roll_row[b][r], roll_row[b][r + 1], roll_row[a][r + 1]]
            cen = Vector(S[a] + S[b]) / 2 + Vector(N[a] + N[b]) / 2 * float((O_OUT[a] + O_IN[a]) / 2)
            PF.append(ml.orient(PV, q, sum((PV[x] for x in q), Vector()) / 4 - cen))
            PSIDE.append(2)
PWa = np.vstack(PW)
LEG = ml.Part()
LEG.add(PV, PF, [TAG_LEG] * len(PF))
LEG_OBJ, leg_tris = ml.make_object("KN_Legging", LEG, COLL, MAT, tag_attr="KN_Region")
face_attr(LEG_OBJ, "KN_Side", PSIDE)
weight(LEG_OBJ, PWa)
LT = tree_of(LEG)
LT_M = BVHTree.FromPolygons([(-v[0], v[1], v[2]) for v in LEG.verts], [tuple(reversed(f)) for f in LEG.faces])
                                                                  # the other leg mirrored: the sandal is built on one side and
                                                                  # mirrored, and the legs are not quite symmetric
LEG_V = np.array([tuple(v) for v in PV])
print(f"OUT legging: {len(PV)} v, {leg_tris} t; two faces {OFF_IN * 1000:.1f} and {OFF_OUT * 1000:.1f} mm off the skin, "
      f"hem {HEM_UP * 1000:.1f} mm proud over {HEM_W * 1000:.0f} mm; top z {V[:, 2].max():.4f}, strap plane z {Z_BACK:.3f} (back y {Y_BACK:.3f}) .. {Z_FRONT:.3f} (front y {Y_FRONT:.3f})")

# --- the top band, bound over the legging's top edge ------------------------------------------------------------------------
STREE = BVHTree.FromPolygons([tuple(q) for q in S], F)


def surf(q):
    """The nearest point on the knit's skin-side base and its smooth normal there (the facets' own normals jump)."""
    c, _, fi, _ = STREE.find_nearest(Vector(q))
    f = F[fi]
    d = np.array([np.linalg.norm(S[i] - np.array(c)) for i in f])
    w = 1 / np.maximum(d, 1e-6)
    n = (N[list(f)] * w[:, None]).sum(0)
    return c, Vector(n / np.linalg.norm(n))


def band_profile():
    """The band's section in (u up the edge, n off the skin), a closed loop: outer face down, round the top, inner face."""
    n_o = OFF_OUT + TOP_SHIFT + BAND_GAP + BAND_T / 2
    n_i = OFF_IN + TOP_SHIFT - BAND_GAP - BAND_T / 2
    nc, R, uc = (n_o + n_i) / 2, (n_o - n_i) / 2, .0002
    mid = [(-BAND_H, n_o), (-BAND_H * .5, n_o), (uc, n_o)]
    mid += [(uc + R * math.cos(a), nc + R * math.sin(a)) for a in np.radians(np.linspace(60, -60, 5))]
    mid += [(uc, n_i), (-BAND_H * .5, n_i), (-BAND_H, n_i)]
    mid = np.array(mid)
    nr = []
    for k in range(len(mid)):
        t = mid[min(k + 1, len(mid) - 1)] - mid[max(k - 1, 0)]
        nr.append(np.array((t[1], -t[0])) / np.linalg.norm(t))     # to the right of the walk: out of the U
    nr = np.array(nr)
    outer = mid + nr * BAND_T / 2
    inner = (mid - nr * BAND_T / 2)[::-1]
    return np.vstack([outer, [(-BAND_H - BAND_T * .4, n_i)], inner, [(-BAND_H - BAND_T * .4, n_o)]])[::-1]


PROF = band_profile()
PIPE = ml.Part()
for side in (1, -1):                                              # each leg its own: the body isn't quite symmetric
    lp = TOPS[side]
    pts = []                                                      # the cut's own corners, and every 4 mm between: a station
    P = S[lp + lp[:1]]                                            # between two corners lays a chord across the fold under it
    for p0, p1 in zip(P[:-1], P[1:]):
        n = max(int(np.ceil(np.linalg.norm(p1 - p0) / .004)), 1)
        pts += [p0 + (p1 - p0) * k / n for k in range(n)]
    keep_ = [0] + [k for k in range(1, len(pts)) if np.linalg.norm(pts[k] - pts[k - 1]) > .0012]
    pts = np.array([pts[k] for k in keep_ if k == 0 or np.linalg.norm(pts[k] - pts[0]) > .0012])     # the cut leaves slivers: no stations closer than 1.2 mm
    st = []
    for q in pts:
        st.append(surf(q))
    m, nst = len(PROF), len(st)
    Vb, Fb = [], []
    for i, (c, nn) in enumerate(st):
        t = (st[(i + 1) % nst][0] - st[i - 1][0]).normalized()
        b = t.cross(nn).normalized()
        if b.z < 0:
            b = -b                                                # up, off the cloth across the top edge
        for u, n_ in PROF:
            if u > 0:
                Vb.append(c + b * u + nn * n_)
            else:                                                 # down the leg each point follows the knit's own surface
                cu, nu = surf(c + b * u)
                Vb.append(cu + nu * n_)
    cen_of = lambda i: st[i][0] + st[i][1] * ((OFF_OUT + OFF_IN) / 2 + TOP_SHIFT)     # noqa: E731
    for i in range(nst):
        j = (i + 1) % nst
        cen = (cen_of(i) + cen_of(j)) / 2
        for k in range(m):
            q = [i * m + k, i * m + (k + 1) % m, j * m + (k + 1) % m, j * m + k]
            Fb.append(ml.orient(Vb, q, sum((Vb[x] for x in q), Vector()) / 4 - cen))
    PIPE.add(Vb, Fb, [TAG_STRAP] * len(Fb))
print(f"OUT top band: {BAND_H * 1000:.0f} mm on each face, {BAND_T * 1000:.1f} mm thick, {len(PIPE.verts)} v")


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
SOLE_P = sole_part()
SANDAL.extend(SOLE_P)
ST = tree_of(SOLE_P)


def rim_point(x, y):
    i = np.argmin(np.hypot(RING[:, 0] - x, RING[:, 1] - y))
    return np.array((RING[i, 0], RING[i, 1], SOLE_TOP - .0005))


def settle(path, outs, w, t, trees, fixed, step=.00015, rounds=60):
    """Lift each station of a band whose faces cut anything in `trees`, out along its `outs`, smoothly; stations in
    `fixed` (the ends that go in by design) stay. Returns the lifted path, rounds, faces still cutting."""
    lifts = np.zeros(len(path))
    for rnd in range(rounds + 1):
        P_ = [q + o * l_ for q, o, l_ in zip(path, outs, lifts)]
        b_ = band(P_, outs, w + .0004, t + .0004, 0)
        tt = tree_of(b_)
        m = len(band_section(w, t))
        bad = {i for tr in trees for i, _ in tt.overlap(tr)}
        stations = {min(f_ // m, len(path) - 2) for f_ in bad if f_ < m * (len(path) - 1)}
        stations = {k for k in stations if k not in fixed and k + 1 not in fixed}
        if not stations or rnd == rounds:
            break
        for k in stations:
            lifts[k] += step
            lifts[k + 1] += step
        for _ in range(3):
            lifts[1:-1] = np.maximum(lifts[1:-1], (lifts[:-2] + 2 * lifts[1:-1] + lifts[2:]) / 4)
    return P_, rnd, len(stations), lifts.max()


# --- the toe post and the thong's two bands ---------------------------------------------------------------------------
def top_of(x, y):
    hits = [t.ray_cast(Vector((x, y, .30)), Vector((0, 0, -1)), .4)[0] for t in (FT, LT)]
    return max(h.z for h in hits if h is not None)


web_floor = top_of(*WEB)
web_z = max(top_of(WEB[0] + dx, WEB[1] + dy) for dx in np.linspace(-.008, .008, 9) for dy in np.linspace(-.008, .004, 7)) + .001
                                                                  # the bands meet level with the toes' tops beside the web, as on a real thong
post_top = np.array((WEB[0], WEB[1], web_z))
SANDAL.extend(kl.cord([Vector((WEB[0], WEB[1] + .002, SOLE_TOP - SLOT)), Vector((WEB[0], WEB[1] + .001, (SOLE_TOP + web_z) / 2)),
                       Vector(post_top - np.array((0, 0, .002)))], .0022, 8, TAG_THONG, outs=[Vector((1, 0, 0))] * 3))
cap = ml.sphere(Vector(post_top) + Vector((0, 0, .0004)), .0042, n=14, m=8, tag=TAG_THONG)
for v in cap.verts:                                               # the bands' joined ends over the post: a flat rounded boss
    v.z = post_top[2] + .0004 + (v.z - post_top[2] - .0004) * .55
SANDAL.extend(cap)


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
    hits, fs = hits[:cut + 1], fs[:cut + 1]                        # down the foot's side to the footbed
    P_ = smooth_open([tuple(q) for q, _ in hits], 4)
    hits = [laid(q, f, sx) for q, f in zip(P_, fs)]
    path = []
    for q, _ in hits:                                              # out of the boss it falls no faster than 1 in 1.5, over the web's dip
        dxy = math.hypot(q.x - post_top[0], q.y - post_top[1])
        path.append(Vector((q.x, q.y, max(q.z, web_z - dxy / 1.5))))
    N_ = np.array([tuple(n) for _, n in hits])
    path[0] = Vector(post_top)
    last = path[-1]
    path.append(Vector((last.x + sx * .002, last.y, SOLE_TOP - SLOT)))     # down through the footbed's slot into the sole
    N_ = np.vstack([N_, N_[-1:]])
    A = even([tuple(q) for q in path], .003)
    arc_o = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([tuple(q) for q in path]), axis=0), axis=1))]
    arc_n = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))] * arc_o[-1] / max(np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))][-1], 1e-9)
    N2 = np.array([[np.interp(x, arc_o, N_[:, k]) for k in range(3)] for x in arc_n])
    A = smooth_open(A, 2)
    N2 = smooth_open(N2, 8)
    path = [Vector(q) for q in A]
    outs = [Vector(n).normalized() for n in N2]
    _t = (path[-1] - path[-4]).normalized()                       # into the slot: the band's face level and outward, square to
    _o = Vector((sx, 0, 0)) - _t * _t.x * sx                       # its path (the foot's side normal there runs along the path and
    _o.normalize()                                                 # pinched the band flat)
    for k, f_ in ((-1, 1), (-2, 1), (-3, 1), (-4, .66), (-5, .33)):
        outs[k] = (outs[k] * (1 - f_) + _o * f_).normalized()
    fixed = {0, len(path) - 1, len(path) - 2}
    path, rnd, left, most = settle(path, outs, THONG_W, THONG_T, (FT, LT, LT_M), fixed)
    SANDAL.extend(band(path, outs, THONG_W, THONG_T, TAG_THONG))
    print(f"OUT thong band to ({rx}, {ry}): {len(path)} stations, settled in {rnd} rounds (still cutting {left}), most lift {most * 1000:.2f} mm")

# --- the strap up the back of the heel: from inside the sole, under the ankle strap, folded back down over it -----------
heel_pts = F1[(F1[:, 0] > 0) & (F1[:, 2] < .05)]
HX = heel_pts[heel_pts[:, 1] < heel_pts[:, 1].min() + .015, 0].mean()       # the heel's middle, seen from behind [measured]
z_top = Z_BACK + STRAP_W / 2 + .004
zs = np.linspace(SOLE_TOP + .001, z_top, 40)
hp, hn = [], []
for z in zs:
    best = None
    for t in (FT, LT):
        h, nn, _, dist = t.ray_cast(Vector((HX, -.30, z)), Vector((0, 1, 0)), .5)
        if h is not None and (best is None or dist < best[2]):
            best = (h, nn, dist)
    hp.append(best[0])
    hn.append(best[1])
o1 = .0006 + BACK_T / 2
inner = smooth_open([tuple(q + n * o1) for q, n in zip(hp, hn)], 6)
hn_s = smooth_open([tuple(n) for n in hn], 10)
_k0 = int(np.searchsorted(np.array(inner)[:, 2], SOLE_TOP + .004))       # from 4 mm over the footbed, the strap runs on down
inner, hn_s = inner[_k0:], hn_s[_k0:]                              # its own line into the sole (a kink there folded the band)
_heel = F1
_near = _heel[(np.abs(_heel[:, 0] - HX) < BACK_W / 2 + .002) & (_heel[:, 2] > SOLE_TOP - .001) & (_heel[:, 2] < inner[0][2] + .002)]
y_rear = min(_near[:, 1].min() - o1, inner[0][1]) if len(_near) else inner[0][1]   # no step back at its foot (1.0.0.17's review)
                                                                  # the heel's rearmost point within the band's width above the
                                                                  # footbed [measured]: the start runs behind it, not through it
start = Vector((inner[0][0], y_rear, SOLE_TOP - SLOT))            # straight down behind the heel's curve (along the
BACK_IN = [start, Vector((inner[0][0], y_rear, SOLE_TOP + .001))] + [Vector(q) for q in inner]   # curve's tangent it cut the heel)
BACK_IN_OUT = [Vector((0, -1, 0))] * 2 + [Vector((n[0], n[1], 0)).normalized() for n in hn_s]   # level all the way up: the
                                                                  # heel's normal points down at its foot and twisted the band into a tab
for _k, _f in ((2, .66), (3, .33)):                               # (the heel's normal there points down and sheared it into a tab)
    BACK_IN_OUT[_k] = (BACK_IN_OUT[_k] * (1 - _f) + Vector((0, -1, 0)) * _f).normalized()
BACK_IN, _r, _left, _most = settle(BACK_IN, BACK_IN_OUT, BACK_W, BACK_T, (FT, LT, LT_M), {0, 1})
inner = np.array([tuple(q) for q in BACK_IN[2:]])
print(f"OUT heel strap settled in {_r} rounds (still cutting {_left}), most lift {_most * 1000:.2f} mm")
back_in_part = band(BACK_IN, BACK_IN_OUT, BACK_W, BACK_T, TAG_STRAP)

# --- the ankle strap: a flat band round the legging (and the heel strap), in the strap's plane, lapped and buckled ------
ankle, knee = (np.array(rig.matrix_world @ rig.data.bones[b].head_local) for b in ("Ankle_L", "Knee_L"))
ax = (knee - ankle) / np.linalg.norm(knee - ankle)
mid_y = (Y_BACK + Y_FRONT) / 2
centre = ankle + ax * ((Z_BACK + STRAP_SLOPE * (mid_y - Y_BACK) - ankle[2]) / ax[2])
e1 = np.array((1.0, 0, 0))
e2 = np.array((0, 1.0, STRAP_SLOPE))
e2 /= np.linalg.norm(e2)
pn = np.cross(e1, e2)                                             # the plane's normal, up the leg
UNDER = [LT, tree_of(back_in_part)]


def section_r(c):
    r = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = math.cos(t) * e1 + math.sin(t) * e2
        best = 0
        for tr in UNDER:
            h = tr.ray_cast(Vector(c + d * .12), Vector(-d), .12)[0]
            if h is not None:
                best = max(best, np.linalg.norm(np.array(h) - c))
        r[i] = best
    return r


secs = [section_r(centre + pn * h) for h in np.linspace(-STRAP_W / 2 - .001, STRAP_W / 2 + .001, 9)]
rb = ml.hull_radii(np.max(secs, axis=0), ANG)
_rs = smooth_closed(rb, 12)
rb = _rs + max(0.0, float((rb - _rs).max()))                      # smooth (the section hull's straight sides met in corners that showed,
                                                                  # 1.0.0.17's third look), lifted until never in over the heel strap
L1, L2 = .0006 + STRAP_T / 2, .0006 + STRAP_T * 1.5 + .0003           # the strap's middle off what it wraps; the lapped end over it


def ring_at(deg, off):
    t = math.radians(deg) % (2 * math.pi)
    r = np.interp(t, np.r_[ANG, 2 * math.pi], np.r_[rb, rb[:1]])
    d = math.cos(t) * e1 + math.sin(t) * e2
    return Vector(centre + d * (r + off)), Vector(d)


ring = [ring_at(d, L1) for d in np.arange(0, 360, 2.0)]
SANDAL.extend(band([p for p, _ in ring], [o for _, o in ring], STRAP_W, STRAP_T, TAG_STRAP, closed=True))
# the strap's end threads the buckle (1.0.0.17's review: it lay under the whole frame, so the buckle held nothing): up
# out of the strap through the frame's near slot, over the middle bar, down under the far bar, then lying on the strap
# along the outside of the ankle to its rounded end
GAP = .0002
F_LO = L2 + STRAP_T / 2 + GAP                                     # the frame's underside, clear of the end where it lies on the strap
L_OVER = F_LO + BK_H + GAP + STRAP_T / 2                          # the end's middle over the middle bar
_r_b = float(np.interp(math.radians(BUCKLE_DEG) % (2 * math.pi), np.r_[ANG, 2 * math.pi], np.r_[rb, rb[:1]])) + L2
deg_of = lambda m: math.degrees(m / _r_b)                         # noqa: E731
h_, bd_ = deg_of(BK_L / 2), deg_of(BK_B)
L_IN = L1 - .0003                                                  # its start lies inside the strap, coming up out of it
keys = [(BUCKLE_DEG - h_ - 3, L_IN), (BUCKLE_DEG - h_ + bd_ + .3, L_IN), (BUCKLE_DEG - bd_ / 2 - .4, L_OVER),
        (BUCKLE_DEG + bd_ / 2 + .4, L_OVER), (BUCKLE_DEG + h_ - bd_ - .3, L2), (TAIL_DEG, L2)]
tail_deg = np.arange(keys[0][0], TAIL_DEG + .01, .5)
_ko = np.interp(tail_deg, [k for k, _ in keys], [o for _, o in keys])
_ko = np.convolve(np.r_[[_ko[0]] * 3, _ko, [_ko[-1]] * 3], np.ones(7) / 7, mode="valid")   # rounded over the bars
tail = [ring_at(d, o) for d, o in zip(tail_deg, _ko)]
widths = [1.0 if d < TAIL_DEG - 6 else .55 + .45 * math.cos(math.radians((d - TAIL_DEG + 6) / 6 * 90)) ** .5 for d in tail_deg]
SANDAL.extend(band([p for p, _ in tail], [o for _, o in tail], STRAP_W, STRAP_T, TAG_STRAP, widths=widths))
STRAP_TREE = tree_of(SANDAL)

# the buckle: a flat frame with a middle bar, on the strap where the end comes out of it (the Harlequin boots' frame)
Cb, Nb = ring_at(BUCKLE_DEG, L2 + STRAP_T / 2)
Tb = (ring_at(BUCKLE_DEG + 2, L2)[0] - ring_at(BUCKLE_DEG - 2, L2)[0]).normalized()
Nb = (Nb - Tb * Nb.dot(Tb)).normalized()
Bb = Tb.cross(Nb).normalized()


def buckle_frame(C, T, B, Nn, lift_):
    A_ = [-BK_L / 2, -BK_L / 2 + BK_B, -BK_B / 2, BK_B / 2, BK_L / 2 - BK_B, BK_L / 2]
    W_ = [-BK_W / 2, -BK_W / 2 + BK_B, BK_W / 2 - BK_B, BK_W / 2]
    solid = lambda ia, ic: 0 <= ia < 5 and 0 <= ic < 3 and not (ia in (1, 3) and ic == 1)     # noqa: E731
    idx_, Vv, Ff = {}, [], []

    def node(ia, ic, lv):
        if (ia, ic, lv) not in idx_:
            idx_[ia, ic, lv] = len(Vv)
            Vv.append(C + T * A_[ia] + B * W_[ic] + Nn * (lift_ + lv * BK_H))
        return idx_[ia, ic, lv]
    for ia in range(5):
        for ic in range(3):
            if not solid(ia, ic):
                continue
            Ff.append(ml.orient(Vv, [node(ia, ic, 1), node(ia + 1, ic, 1), node(ia + 1, ic + 1, 1), node(ia, ic + 1, 1)], Nn))
            Ff.append(ml.orient(Vv, [node(ia, ic, 0), node(ia + 1, ic, 0), node(ia + 1, ic + 1, 0), node(ia, ic + 1, 0)], -Nn))
            for (da, dc), q0, q1, out in (((-1, 0), (ia, ic), (ia, ic + 1), -T), ((1, 0), (ia + 1, ic), (ia + 1, ic + 1), T),
                                          ((0, -1), (ia, ic), (ia + 1, ic), -B), ((0, 1), (ia, ic + 1), (ia + 1, ic + 1), B)):
                if not solid(ia + da, ic + dc):
                    Ff.append(ml.orient(Vv, [node(*q0, 0), node(*q1, 0), node(*q1, 1), node(*q0, 1)], out))
    return Vv, Ff


bk_lift = F_LO - (L2 + STRAP_T / 2)                              # Cb is on the end's top face
BV_, BF_ = buckle_frame(Cb, Tb, Bb, Nb, bk_lift)
_bt, _ = ml.tree_any(BV_, BF_)
print(f"OUT buckle crossings: strap and end {len(_bt.overlap(STRAP_TREE))}, legging {len(_bt.overlap(LT))}")
SANDAL.add(BV_, BF_, [TAG_BUCKLE] * len(BF_))
print(f"OUT ankle strap: middle z {Z_BACK:.3f} back .. {Z_FRONT:.3f} front, {2000 * rb.mean():.0f} mm across, {STRAP_W * 1000:.0f} mm wide; "
      f"its end laps {TAIL_DEG:.0f} deg; buckle {BK_L * 1000:.0f} x {BK_W * 1000:.0f} mm, {bk_lift * 1000:.1f} mm over the strap")

# the heel strap's keeper: up over the ankle strap's top edge and back down its outside face
RING_TREE = tree_of(band([p for p, _ in ring], [o for _, o in ring], STRAP_W, STRAP_T, 0, closed=True))
top_in = Vector(inner[-1])
_iz, _iy = np.array(inner)[:, 2], np.array(inner)[:, 1]
gap = 0.0
for z in np.linspace(Z_BACK - STRAP_W * .6, Z_BACK + STRAP_W * .6, 9):   # how far behind the heel strap the ankle strap's face lies, across the strap's width
    for dx in np.linspace(-BACK_W * .6, BACK_W * .6, 5):
        h = RING_TREE.ray_cast(Vector((HX + dx, -.30, z)), Vector((0, 1, 0)), .5)[0]
        if h is not None:
            gap = max(gap, np.interp(z, _iz, _iy) - h.y)
o2 = gap + BACK_T / 2 + .0004                                     # the outside run's middle, behind the inside run's
z_lo = Z_BACK - STRAP_W / 2 - .0008
r_ = o2 / 2
cen_ = Vector((top_in.x, top_in.y - r_, top_in.z))
fold = [cen_ + Vector((0, r_ * math.cos(a), r_ * math.sin(a))) for a in np.radians(np.linspace(15, 165, 7))]
outer_run = [Vector((top_in.x, np.interp(z, _iz, _iy) - o2, z)) for z in np.linspace(top_in.z, z_lo, 10)]
keep_path = BACK_IN + fold + outer_run
keep_outs = BACK_IN_OUT + [(cen_ - q).normalized() for q in fold] + [Vector((0, 1, 0))] * len(outer_run)     # the band's one face stays the one face: it faces off the heel going up, into the turn over the top, and back toward the leg coming down
SANDAL.extend(band(keep_path, keep_outs, BACK_W, BACK_T, TAG_STRAP))
print(f"OUT heel strap: from {SLOT * 1000:.0f} mm into the sole at y {start.y:.3f} up to z {z_top:.3f}, folded {o2 * 1000:.1f} mm out over the ankle strap, down to z {z_lo:.3f}")

# --- mirror, objects, weights ----------------------------------------------------------------------------------------------
both = ml.pair(SANDAL)
SAN_OBJ, san_tris = ml.make_object("KN_Sandals", both, COLL, MAT, tag_attr="KN_Region", sharp_angle=50)
PIPE_OBJ, pipe_tris = ml.make_object("KN_LegPiping", PIPE, COLL, MAT, tag_attr="KN_Region")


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
POST = [np.array((sx_ * post_top[0], post_top[1], post_top[2])) for sx_ in (1, -1)]


def where(p):
    if p[2] < SOLE_TOP + .002:
        return "in the sole"
    if min(np.linalg.norm(p[:2] - q[:2]) for q in POST) < .010 and p[2] < post_top[2] + .010:
        return "at the post"
    if abs(strap_d(p[None])[0]) < STRAP_W:
        return "at the ankle strap"
    if p[1] < -.03 and p[2] < z_top + .01:
        return "heel strap"
    return "other"


def sorted_crossings(a, b_):
    Pa, Ta, ta = trees[a]
    Pb, Tb, tb = trees[b_]
    out = {}
    for i, j in ta.overlap(tb):
        if a == b_ and (i == j or set(Ta[i]) & set(Ta[j])):
            continue
        c = (Pa[list(Ta[i])].mean(0) + Pb[list(Tb[j])].mean(0)) / 2
        out.setdefault(where(c), []).append(c)
    for k in ("other", "at the ankle strap", "heel strap"):
        if k in out:
            v = np.array(out[k])
            v = v[v[:, 0] > 0] if (v[:, 0] > 0).any() else v
            if len(v):
                print(f"OUT   {a} x {b_} {k} samples", np.round(v[::max(1, len(v) // 10)], 4).tolist())
    return {k: len(v) for k, v in out.items()}


for a, b_ in (("KN_Legging", "KN_Sandals"), ("KN_FootSkin", "KN_Sandals"), ("KN_Sandals", "KN_Sandals"), ("KN_LegPiping", "KN_Legging"),
              ("KN_Legging", "KN_Legging"), ("KN_LegPiping", "KN_LegPiping"), ("KN_FootSkin", "KN_Legging")):
    print(f"OUT where {a} x {b_}: {sorted_crossings(a, b_)}")
_P, _T, _t = trees["KN_Legging"]
_side = np.zeros(len(LEG_OBJ.data.polygons), int)
LEG_OBJ.data.attributes["KN_Side"].data.foreach_get("value", _side)
_tri_side = [_side[t.polygon_index] for t in LEG_OBJ.data.loop_triangles]
_pairs = {}
for i, j in _t.overlap(_t):
    if i < j and not set(_T[i]) & set(_T[j]):
        k = tuple(sorted((_tri_side[i], _tri_side[j])))
        _pairs[k] = _pairs.get(k, 0) + 1
print(f"OUT legging self-crossings by side (0 outer, 1 inner, 2 roll): {_pairs}")
P, _, _ = trees["KN_Legging"]
off = []
for q in P[::3]:
    c, nn, *_ = FT.find_nearest(Vector(q))
    if c is not None and (Vector(q) - c).length < .03:
        off.append((Vector(q) - c).dot(nn))
off = np.array(off)
print(f"OUT legging to the lifted skin: least {1000 * off.min():.2f} mm, p5 {1000 * np.percentile(off, 5):.2f}, under 0: {(off < 0).sum()} of {len(off)}")
Pp, _, _ = trees["KN_LegPiping"]
d_b = np.array([(Vector(q) - BT.find_nearest(Vector(q))[0]).dot(BT.find_nearest(Vector(q))[1]) for q in Pp[::2]])
print(f"OUT top band to the body: least {1000 * d_b.min():.2f} mm, median {1000 * np.median(d_b):.2f}")
legP = P[P[:, 2] > LIFT_TO + .01]
d_body = np.array([(Vector(q) - BT.find_nearest(Vector(q))[0]).dot(BT.find_nearest(Vector(q))[1]) for q in legP[::4]])
print(f"OUT legging to the body above z {LIFT_TO + .01:.2f}: least {1000 * d_body.min():.2f} mm, median {1000 * np.median(d_body):.2f}")
print(f"OUT sole {1000 * np.ptp(RING[:, 0]):.0f} x {1000 * np.ptp(RING[:, 1]):.0f} mm (foot {1000 * np.ptp(FOOTPTS[:, 0]):.0f} x {1000 * np.ptp(FOOTPTS[:, 1]):.0f}), z {SOLE_LOW}..{SOLE_TOP}; "
      f"lowest lifted skin {F1[:, 2].min():.4f}; post: web floor z {web_floor:.4f}, boss z {web_z:.4f}")
print(f"OUT triangles: legging {leg_tris}, top band {pipe_tris}, sandals {san_tris}, skin piece {FINFO['triangles']}")

if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
