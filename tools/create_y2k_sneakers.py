"""Y2K chunky sneakers for HUM_F (camp shoes item, projects/y2k-jeans): stage 3a's outer form with stage 3d's detail.

Reference: projects/y2k-jeans/art/source/reference/y2k-turnaround.png (0/90/180/270 degree views, the Sneakers tile and
the bottom view). Plan: projects/y2k/review/stage1-plan.md sections 4.3 and 14.

The sheet's shoe, in px at 4.59 mm [measured]: 77-78 px long; sole 11 px at the toe and 14 px at the heel; toe box top
24 px, 10-12 px behind the tip; the instep 34 px where the hem covers it, 25 px behind the tip; 30 px wide. Its length is
set to 288 mm (plan: 285-290, as our other shoes), so 1 px = 3.7 mm here: toe box top about 90 mm, instep 125 mm, sole
41-52 mm, width 112 mm. The collar, heel and tongue top never show on the sheet; they are plain low-top forms [mine].

Stage 3d, traced from the tile:
- the toe box is lower and slopes more than 3a's, and the sole's wall rides up the upper: a toe bumper (+7.6 mm), a fin
  beside the ball of the foot (+20 mm) with an oval dip, and a lip 2-7 mm over the upper's bottom edge elsewhere
- flowing ridges on the midsole's wall, traced; the wall is triangulated round their edges (shoelib.mesh_strip); lug notches
- a suede mudguard, and a suede throat band that runs into the eyestays and down between toe and straps, cut into the
  upper at their own height (shoelib.terrace)
- laid strips: white side straps with suede edges, a white tab beside the first lace row
- flat white laces, criss-crossed: each strand comes out from under one eyestay and ends on the other one's suede
The tracing (2026-11-24): the tile's camera solved on the sole's outline (66 degrees round, 9 up, rolled 4.3), then rays
from the tile's lines onto the model, read as (unrolled y, height) on the wall and (girth, length) on the upper.
The instep is 5 mm lower under the hem than in 3a, which leaves the laces room under it.

The method is scripts/shoelib.py (the Aerobics sneakers'). The shell is built as a mid-top and cut along a low collar
line (COLLAR), with a rolled edge on the cut. Feet are masked and the shins are drawn, so the collar stays over z 0.11.

Objects (collection Y2K_Sneakers, material Y2K_Jeans, face attribute Y2K_Region), both shoes each:
  Y2K_SneakerUpper   toe 40, mesh 47, tongue 46 (base); suede 41; strap 44 with its edge under 45; tab 43; step 42; collar 2
  Y2K_SneakerSole    midsole 3, outsole 4, footbed 5, inside 6 (the wall's hidden inner face)
  Y2K_SneakerLaces   lace 49

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/create_y2k_sneakers.py -- [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review/stage3d-sneakers.json"))
MM = ml.MM
ss = ml.smoothstep
COLL, MAT, ATTR = "Y2K_Sneakers", "Y2K_Jeans", "Y2K_Region"
REGIONS = dict(none=0, upper=1, collar=2, midsole=3, outsole=4, footbed=5, inside=6, toe=40, suede=41, step=42, loop=43,
               strap=44, under=45, tongue=46, mesh=47, heel=48, lace=49, overlay=41)

sl.configure(
    REGIONS=REGIONS,
    # the sole's top line and underside: toe 41 mm, ball 38, heel 52; arch cut 11 mm; toe spring 15 mm
    ZI_CTRL=((-0.125, 0.056), (-0.100, 0.0530), (-0.060, 0.0525), (-0.020, 0.0535), (0.010, 0.0515), (0.045, 0.0440),
             (0.080, 0.0390), (0.110, 0.0380), (0.135, 0.0390), (0.155, 0.0415), (0.180, 0.0460)),
    ZB_CTRL=((-0.125, 0.0130), (-0.112, 0.0060), (-0.092, 0.0005), (-0.080, 0.0), (-0.019, 0.0), (-0.010, 0.004),
             (0.003, 0.0110), (0.017, 0.0110), (0.029, 0.0040), (0.039, 0.0), (0.090, 0.0), (0.112, 0.0012),
             (0.135, 0.0048), (0.160, 0.0110), (0.180, 0.0170)),
    XC_CTRL=((-0.10, 0.0955), (-0.04, 0.0985), (0.02, 0.1030), (0.08, 0.1055), (0.12, 0.1020), (0.160, 0.0930)),
    A_CTRL=((-0.10, 0.0330), (-0.06, 0.0370), (-0.02, 0.0390), (0.02, 0.0420), (0.06, 0.0470), (0.09, 0.0485),
            (0.12, 0.0475), (0.14, 0.0450), (0.16, 0.0415)),
    ZT_CTRL=((-0.10, 0.128), (-0.03, 0.142), (0.00, 0.143), (0.02, 0.140), (0.04, 0.134), (0.06, 0.1255), (0.072, 0.1200),
             (0.085, 0.1105), (0.100, 0.0980), (0.118, 0.0865), (0.135, 0.0795), (0.160, 0.0735)),
    Y_FOOT_BACK=-0.107, Y_HC=-0.065, Y_TC=0.116, Y_TIP=0.159, PT=0.55, PT_H=0.42, NT=2.5, K_FILLET=0.024, FILLET_FADE=0.040,
    SHAFT_OFF=lambda z: 6.0 * MM + 2.0 * MM * ml.smoothstep(0.11, 0.17, z),
    COLLAR_BACK=0.176, COLLAR_FRONT=0.178, Z_SPINE_TOP=0.172, Z_ARC=0.150, COLLAR_PAD=0.0, TONGUE=0.0, FRONT_FULL=8 * MM,
    OVER_T=1.5 * MM, SHAFT_Z0=0.100, SHAFT_N=24, COLS=96, RING_STEP_FOOT=0.0050, RING_STEP_ARC_OUT=0.0065, TOE_STEP=0.0045,
    SOLE_STEP=3.2 * MM, ARC_STEP=3.0 * MM, ACROSS=8, LACE_W=4.2 * MM, LACE_T=0.6 * MM, LACE_CLEAR=0.2 * MM, LACE_END_W=1.0)

# the low-top collar line by angle round the spine (0 back, pi front; the same both sides) [mine]
COLLAR = ml.pchip(((0.0, 0.128), (0.45, 0.124), (1.15, 0.1135), (1.75, 0.118), (2.20, 0.140), (2.45, 0.155),
                   (2.75, 0.161), (math.pi, 0.162)))
ROLL = ((1.2 * MM, 1.6 * MM), (0.4 * MM, 3.4 * MM), (-1.6 * MM, 3.6 * MM), (-3.2 * MM, 1.8 * MM), (-3.6 * MM, -8.0 * MM))
# midsole profile: the wall stands LIP_W out of the upper's bottom edge, bulges BULGE at mid-height and flares at the base
LIP_W, BULGE, FLARE, FLARE_HEEL, BEV, OUT_BAND = 3.0 * MM, 2.5 * MM, 3.0 * MM, 5.5 * MM, 2.5 * MM, 7.0 * MM
WALL_N, LIP_T = 21, 2.4 * MM                                       # rows on the wall; its thickness at the lip
H = dict(suede=1.3 * MM)

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_T = ml.world_mesh(body, triangles=True)
LEG = BVHTree.FromPolygons(BODY_V, [t for t in BODY_T if all(BODY_V[i].x > 0.02 and BODY_V[i].z < 0.40 for i in t)],
                           all_triangles=True)
_g = np.zeros(len(BODY_V))
for loop_ in body.data.loops:
    _g[loop_.vertex_index] = body.data.color_attributes[0].data[loop_.index].color[1] * 255
BODY_FEET = np.abs(_g - 150.5) < 2.5

solid = sl.Solid(LEG)
uv, uf, ut, rows, spine, info_u = sl.build_upper(solid)
keep = [i for i, t in enumerate(ut) if t != REGIONS["collar"]]              # drop the mid-top's own collar
uf, ut = [uf[i] for i in keep], [ut[i] for i in keep]
chart = sl.Chart(rows)


def phi_of(p):
    return abs(math.atan2(p.x - spine[0], -(p.y - spine[1])))


def clip_collar(vs, fs, snap=0.5 * MM):
    """Keep the shell under the collar line, cut exactly on it."""
    g_of = lambda p: COLLAR(phi_of(p)) - p.z if p.y < spine[1] + 0.045 else 1.0
    vs = [v.copy() for v in vs]
    g = [g_of(v) for v in vs]
    for i, v in enumerate(vs):
        if abs(g[i]) < snap:
            v.z += g[i]
            g[i] = 0.0
    cut = {}

    def on_edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in cut:
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if (g_of(vs[a].lerp(vs[b], mid)) > 0) == (g[a] > 0):
                    lo = mid
                else:
                    hi = mid
            cut[key] = len(vs)
            vs.append(vs[a].lerp(vs[b], (lo + hi) / 2))
            g.append(0.0)
        return cut[key]
    out = []
    for f in fs:
        poly = []
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            if g[a] >= 0:
                poly.append(a)
            if g[a] * g[b] < 0:
                poly.append(on_edge(a, b))
        poly = [p for k, p in enumerate(poly) if p != poly[k - 1]]
        if len(set(poly)) >= 3 and any(g[p] > 0 for p in poly):
            out.append(tuple(poly))
    used = sorted({i for f in out for i in f})
    remap = {o: n for n, o in enumerate(used)}
    return [vs[i] for i in used], [tuple(remap[i] for i in f) for f in out], {remap[i] for i in used if g[i] == 0.0}


uv, uf, rim = clip_collar(uv, uf)

# ================================================================================ the sole's unrolled outline
OL = sl.Outline(sl.smooth_closed(sl.footprint(solid, sl.OVER_T), 2))
_ys = [p[1] for p in OL.p]
Y_H, Y_T = min(_ys) + sl.HEEL_ARC, max(_ys) - sl.TOE_ARC
S_A, S_B = (OL.cross(Y_T, 1), OL.cross(Y_T, -1))                   # where the toe's arc begins, outer and inner side
S_C, S_D = (OL.cross(Y_H, 1), OL.cross(Y_H, -1))                   # the heel's
TOE_HALF = ((S_B - S_A) % OL.L) / 2
HEEL_HALF = ((S_C - S_D) % OL.L) / 2


def yy_of(s):
    """Arc length s on the outline to (a unrolled y in mm: the toe tip near +205, the heel's back near -150; side)."""
    s %= OL.L
    d = (s - S_A) % OL.L
    if d < 2 * TOE_HALF:
        return (Y_T + min(d, 2 * TOE_HALF - d)) / MM, 1 if d < TOE_HALF else -1
    d = (s - S_D) % OL.L
    if d < 2 * HEEL_HALF:
        return (Y_H - min(d, 2 * HEEL_HALF - d)) / MM, -1 if d < HEEL_HALF else 1
    (x, y), (nx, _) = OL.at(s)
    return y / MM, 1 if nx > 0 else -1


from mathutils.kdtree import KDTree  # noqa: E402
_kd = KDTree(OL.n)
for i_, (x_, y_) in enumerate(OL.p):
    _kd.insert((x_, y_, 0.0), i_)
_kd.balance()


def side_at(p):
    """(unrolled y, height over the sole line) in mm of a point on the upper."""
    i_ = _kd.find((p.x, p.y, 0.0))[1]
    return yy_of(i_ * OL.ds)[0], (p.z - sl.z_i(p.y)) / MM


YY_TIP, YY_BACK = yy_of(S_A + TOE_HALF)[0], yy_of(S_D + HEEL_HALF)[0]

# ================================================================================ the panels' shapes
# half chart: (girth from the top centre line, length from the toe's sole line) in mm, the same both sides. The sole is at
# girth 82 by the toe box (l 60), 92 at l 85, 102 at l 108, 110 at l 130-146. The hem starts at l 108 on the centre.
GAP = ml.pchip(((60, 17.0), (84, 19.0), (110, 22.0), (150, 25.0), (200, 25.0)))          # the throat's half width
ROWS_L = (94.0, 107.5, 121.0, 134.5)                                                     # the lace rows, at the eyelets; the hem covers the rest
EYE_A = 44.5                                                                              # the eyelets' girth
L_THROAT = 64.0
# the mudguard's height over the sole line, by unrolled y
MUD = ml.pchip(((74, 5.0), (80, 9.5), (86, 16.0), (90, 20.0), (94, 23.0), (98, 25.3), (103, 26.6), (112, 27.0), (126, 27.0), (142, 26.4), (165, 24.8),
                (190, 24.3), (215, 24.3)))
# the throat band, eyestay and the piece between the toe and the straps (half chart), traced
EYE = sl.rounded([(-14, 64), (0, 64), (16, 64.5), (29, 67.5), (38, 72.5), (44, 79), (47.5, 85), (53, 88.5), (60, 90.5), (66, 91.2), (69.6, 88), (71.6, 83.5),
                  (75, 78), (90, 73), (118, 78), (118, 129), (106, 126.5), (99, 127.5), (90, 126), (84, 124), (79, 123), (76, 126), (75, 131),
                  (73, 136), (69, 140), (63, 143), (57, 145), (53, 149), (49, 154), (30, 155), (-14, 155)], 2)
# the side straps' middle lines: from the eyestay, down and back, under the sole's wall
STRAPS = (((61.0, 112.0), (66.0, 115.2), (72.0, 119.6), (80.0, 125.0), (88.0, 129.2), (96.0, 132.2), (106.0, 135.2), (118.0, 138.0)),
          ((57.2, 128.0), (61.5, 133.4), (66.5, 140.2), (73.7, 146.4), (82.4, 151.0), (91.5, 155.0), (101.6, 159.0), (115.6, 164.0)))
STRAP_W = (6.2, 5.8)                                               # half widths of the white
PIPE = 1.6                                                         # and how far its suede edge stands out


def strip_outline(pts, w):
    P_ = np.array(pts, float)
    t_ = np.gradient(P_, axis=0)
    t_ /= np.linalg.norm(t_, axis=1)[:, None]
    n_ = np.stack([-t_[:, 1], t_[:, 0]], 1)
    return [tuple(q) for q in P_ + n_ * w] + [tuple(q) for q in (P_ - n_ * w)[::-1]]


def smax(a, b, k):
    return -sl.smin(-a, -b, k)


def g_mud(p):
    yy, hz = side_at(p)
    if yy < 60 or hz > 40:
        return 1.0
    return max(hz - MUD(min(max(yy, 74.0), 215.0)), 74.0 - yy) * MM


def g_eye(p):
    l, c = chart.at(p)
    l, a = l / MM, abs(c) / MM
    if l < 40 or l > 190:
        return 1.0
    # the throat: the eyestays' inner edges meet in a round end 11 mm behind the band's front edge
    l_u = L_THROAT + 11.0 + GAP(84)
    inside = GAP(84) - math.hypot(a, l_u - l) if l < l_u else GAP(l) - a
    return smax(sl.sd_polygon(a, l, EYE), inside, 2.0) * MM


def g_suede(p):
    return min(g_mud(p), g_eye(p))


def in_strap(p, grow=3.0):
    """Within `grow` mm of a side strap's suede edge (what the sole's wall must clear)."""
    l, c = chart.at(p)
    a = abs(c) / MM
    return 20 < a and 0.07 < l < 0.20 and any(sl.sd_polygon(a, l / MM, strip_outline(q, w + PIPE + grow)) < 0 for q, w in zip(STRAPS, STRAP_W))


def g_tongue(p):
    l, c = chart.at(p)
    l, a = l / MM, abs(c) / MM
    return 1.0 if l < L_THROAT + 8 or a > 45 else (a - GAP(min(l, 200))) * MM


def base_tag(p):
    l, c = chart.at(p)
    l, a = l / MM, abs(c) / MM
    if a < GAP(min(max(l, 60), 200)) and l > L_THROAT + 8:
        return REGIONS["tongue"]
    return REGIONS["toe"] if l < 93 and a < 75 and side_at(p)[0] > 80 else REGIONS["mesh"]


FIELDS = [(REGIONS["suede"], H["suede"], g_suede), (REGIONS["tongue"], 0.0, g_tongue)]
normal = lambda p: sl.surface_normal(solid, p)
base_v, base_f = [v.copy() for v in uv], list(uf)
ut_, done_ = [REGIONS["upper"]] * len(uf), set()
for g_ in (g_mud, g_eye):                                          # each outline cut on its own first: the corner where two meet gets a vertex
    for off_ in (0.0, 0.9 * MM):
        uv = [v.copy() for v in uv]
        sl.pull_to_line(uv, uf, lambda p: g_(p) + off_, normal, done_)
        n_ = len(uv)
        uv, uf, ut_, _ = sl.split_field(uv, uf, ut_, lambda p: g_(p) + off_)
        done_ |= set(range(n_, len(uv)))
tv, tf, tt, th, tat = sl.terrace(uv, uf, ut_, FIELDS, normal, base_tag, REGIONS["step"])


def height_at(p):
    """How far the panels stand off the upper at p."""
    h = next((h for _, h, g in FIELDS if g(p) < 0.6 * MM), 0.0)
    return max(h, 2.5 * MM) if in_strap(p) else h


# ---------------------------------------------------------------------------------- the collar's rolled edge
edge = {}
for f in tf:
    for a, b in zip(f, f[1:] + f[:1]):
        edge[(a, b)] = True
nxt = {b: a for (a, b) in edge if (b, a) not in edge and tv[a].z > sl.z_i(tv[a].y) + 0.03 and tv[b].z > sl.z_i(tv[b].y) + 0.03
       and abs(COLLAR(phi_of(tv[a])) - tv[a].z) < 1.5 * MM and abs(COLLAR(phi_of(tv[b])) - tv[b].z) < 1.5 * MM}
start = next(iter(nxt))
loop = [start]
while nxt[loop[-1]] != start:
    loop.append(nxt[loop[-1]])
assert len(loop) > 24 and len(loop) == len(nxt), f"collar loop of {len(loop)} of {len(nxt)} vertices"
loop.reverse()                                                   # as the shell's faces run along it
nrm = [Vector() for _ in tv]
for f in tf:
    n = ml.newell(tv, f)
    for i in f:
        nrm[i] += n
row = [tv[i] for i in loop]
n_l = len(row)
out_dir = []
for k, i in enumerate(loop):
    t = (row[(k + 1) % n_l] - row[k - 1]).normalized()
    n = nrm[i].normalized()
    out_dir.append((n - t * n.dot(t)).normalized())
for _ in range(6):
    out_dir = [(out_dir[k - 1] + out_dir[k] * 2 + out_dir[(k + 1) % n_l]).normalized() for k in range(n_l)]
upper = ml.Part()
V, F, T = list(tv), list(tf), list(tt)
prev = list(loop)
for (o, h) in ROLL:
    cur = []
    for k in range(n_l):
        d = out_dir[k]
        flat = Vector((d.x, d.y, 0)).normalized()
        cur.append(len(V))
        V.append(row[k] + flat * o + Vector((0, 0, 1)) * h)
    for k in range(n_l):
        k1 = (k + 1) % n_l
        F.append((prev[k], prev[k1], cur[k1], cur[k]))
        T.append(REGIONS["collar"])
    prev = cur
probe = F[len(tf)]
if ml.newell(V, list(probe)).dot(out_dir[0]) < 0:
    F[len(tf):] = [tuple(reversed(f)) for f in F[len(tf):]]
upper.add(V, F, T)

# ================================================================================ the sole
LIP_UP = ml.pchip(((-150, 2.0), (-100, 2.5), (-60, 4.0), (-20, 5.5), (0, 6.5), (17, 7.2), (32, 6.8), (40, 5.2), (46, 3.8), (51, 3.6), (53.5, 5.0), (55.5, 9.5),
                   (58.5, 14.2), (62.5, 17.4), (67.5, 19.4), (74, 20.2), (80, 18.6), (87, 15.0), (92, 11.0), (96.5, 7.2), (101, 4.7), (106, 3.8), (118, 3.6),
                   (136, 3.6), (141, 3.8), (145, 5.6), (149, 7.4), (156, 7.6), (215, 7.6)))
NOTCHES = (121.0, 102.0, 82.0, 62.0, 47.0, -32.0, -56.0, -78.0)      # y of the lug notches along the bottom edge (mm) [traced]
NOTCH_W, NOTCH_D, NOTCH_H = 2.3, 4.5 * MM, 4.2 * MM
# the wall's lines, traced: (points (unrolled y, z) in mm, height of the step in mm, how far it fades on the raised side, the
# left of the walk). L1 the lip's underside, L3 the long sweep, L4-L7 the fan over the arch, R1-R3 the heel's, F1-F2 the fin's.
LINES = (
    ("L1", [(-34, 50.6), (-20, 51.2), (-7, 51.4), (3.5, 51.2), (14, 50.0), (24, 47.8), (33, 44.6), (42, 40.5), (51, 35.5), (61, 33.0), (70, 32.2), (82, 32.0),
            (94, 32.2), (105, 33.3), (123, 35.6), (134, 36.8), (142, 38.2), (149, 40.6), (157, 42.2), (172, 43.0), (185, 43.2), (215, 43.3)], 1.3, 8.0),
    ("L3", [(-24, 47.4), (-18, 48.0), (-6, 48.2), (3.6, 47.4), (14.4, 45.2), (25, 41.6), (35, 37.6), (45.6, 32.6), (56, 28.0), (66, 25.2), (73, 23.4), (79, 22.0),
             (86.5, 20.2), (95.6, 18.8), (102, 19.4), (108, 22.0), (114, 24.4), (121, 26.6), (130, 30.6), (135, 32.4), (141, 34.6), (149, 37.2), (162, 39.6), (172, 40.4),
             (185, 40.8), (215, 41.0)], 1.5, 8.0),
    ("L4", [(95.5, 4.5), (93.6, 8.0), (92.1, 11.0), (89.5, 14.5), (85.0, 16.8), (78.5, 18.6), (70.5, 21.4), (62.0, 24.0), (53.0, 27.0), (43.0, 31.4), (33.0, 35.6),
            (22.0, 40.0), (10.0, 43.6), (-4.0, 45.0)], 1.9, 8.0),
    ("L5", [(62.5, 5.0), (61.0, 10.0), (59.2, 16.0), (56.8, 21.0), (52.5, 24.0), (46.0, 26.6), (38.0, 29.8), (27.0, 34.6), (16.0, 39.0), (6.0, 41.4), (-6.0, 42.2)], 1.7, 7.0),
    ("L6", [(51.5, 6.0), (49.7, 13.0), (48.2, 18.1), (45.0, 22.0), (40.0, 25.0), (33.0, 28.6), (24.5, 33.2), (17.0, 36.4), (8.0, 38.6), (-2.0, 39.2)], 1.5, 6.5),
    ("L7", [(33.0, 20.5), (29.4, 25.2), (25.0, 28.6), (17.7, 32.4), (8.0, 35.0), (-3.2, 35.8)], 1.2, 6.0),
    ("A1", [(35.0, 14.0), (29.7, 20.5), (24.0, 23.6), (17.0, 25.0), (8.0, 25.0), (0.0, 22.8), (-6.0, 18.0)], 1.0, 6.0),
    ("W8", [(134.5, 29.0), (131.0, 22.5), (125.7, 17.0), (119.0, 13.0)], 0.9, 4.0),
    ("R1", [(-8.0, 16.0), (-10.5, 21.8), (-14.5, 26.8), (-20.6, 32.1), (-28.0, 36.6), (-34, 40.2), (-39.5, 43.4), (-46, 46.2), (-54, 48.4), (-64, 49.6)], 1.5, 9.0),
    ("R2", [(-20.5, 8.0), (-22.5, 13.5), (-26.0, 18.5), (-32, 24.6), (-37, 29.4), (-41.5, 33.0), (-46.5, 35.6), (-53, 36.6), (-61, 36.4), (-70, 36.8), (-78, 38.2), (-88, 40.6),
            (-100, 43.0), (-115, 44.4), (-160, 45.4)], 1.9, 8.0),
    ("R3", [(-49.0, 5.5), (-50.2, 9.5), (-52.2, 15.8), (-54.2, 21.8), (-56.4, 26.4), (-60.0, 28.6), (-66, 28.0), (-71.0, 25.6), (-75.0, 24.2), (-80.6, 25.0), (-88, 28.0),
            (-98, 31.8), (-112, 34.6), (-160, 35.6)], 1.6, 7.0),
    ("F1", [(53.6, 45.6), (58.0, 43.6), (63.0, 42.2), (69.0, 41.4), (77.0, 41.2), (86.0, 41.4), (95.0, 41.6), (104.0, 41.8)], 1.5, 6.0),
    ("F2", [(96.5, 43.2), (93.5, 45.4), (90.0, 48.2), (85.0, 51.8), (79.0, 54.4), (73.5, 55.4), (68.0, 54.8), (63.0, 52.4), (59.5, 48.6), (57.8, 45.4)], 0.9, 12.0),
)
FOOT, CREST, BAND = -0.8, 1.2, 1.5                                            # where a step starts and ends across its line (mm)
ENDS = dict(L1=(24.0, 9.0), L3=(24.0, 9.0), L4=(9.0, 22.0), L5=(9.0, 22.0), L6=(9.0, 18.0), L7=(9.0, 14.0))     # how far each end takes to fade in (mm)
WL = [(nm, sl.Line2(pts if nm != "F2" else pts[::-1]), amp, fade) for nm, pts, amp, fade in LINES]


def waves(yy, z):
    """Height (m) of the wall's ridges at (unrolled y, z) in mm."""
    out = 0.0
    for nm, ln, amp, fade in WL:
        d, s, _ = ln.at(yy, z)
        if d < FOOT or d > 3.5 * fade:
            continue
        wrap = abs(ln.P[-1][0]) > 150
        e0, e1 = ENDS.get(nm, (9.0, 9.0))
        end = ss(0.0, e0, s) * (1.0 if wrap else ss(0.0, e1, ln.L - s))
        out += amp * MM * ss(FOOT, CREST, d) * math.exp(-(max(d - CREST, 0.0) / fade) ** 2) * end
    return out


def upper_off(px, py, nx, ny, z, d0=-0.034, d1=0.016):
    """Offset along the outline's normal, at (px, py), of the upper's surface at height z."""
    lo, hi = d1, d1
    while solid.f(Vector((px + nx * lo, py + ny * lo, z))) > 0 and lo > d0:
        hi, lo = lo, lo - 0.0015
    for _ in range(22):
        mid = (lo + hi) / 2
        if solid.f(Vector((px + nx * mid, py + ny * mid, z))) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


# how thick a layer the sole's lip covers, round the outline: the thickest within 5 mm, smoothed
THICK_S = np.linspace(0.0, OL.L, 300, endpoint=False)
THICK = []
for s_ in THICK_S:
    (px_, py_), (nx_, ny_) = OL.at(s_)
    z0_ = sl.z_i(py_)
    zl_ = z0_ + LIP_UP(min(max(yy_of(s_)[0], -150.0), 215.0)) * MM
    THICK.append(max([H["suede"]] + [height_at(Vector((px_ + nx_ * d_, py_ + ny_ * d_, z_)))
                                     for z_ in np.linspace(z0_, zl_ + 2 * MM, 4) for d_ in (upper_off(px_, py_, nx_, ny_, z_),)]))
_w = int(round(5.0 * MM / (OL.L / 300)))
THICK = np.array([max(THICK[(k + o) % 300] for o in range(-_w, _w + 1)) for k in range(300)])
for _ in range(10):
    THICK = np.maximum((np.roll(THICK, 1) + 2 * THICK + np.roll(THICK, -1)) / 4, 0)
THICK_S, THICK = np.append(THICK_S, OL.L), np.append(THICK, THICK[0])
STATIONS = []                                                      # per station: the unrolled y and the outward direction


def sole_profile(px, py, nx, ny, top, s, L):
    """Footbed edge, the wall's inner face up the upper, a rounded lip, the sculpted wall, the notched outsole, its bevel."""
    yy, side = yy_of(s)
    out = []

    def surf(z):
        return upper_off(px, py, nx, ny, z)

    def P(d, z):
        x, y = px + nx * d, py + ny * d
        out.append(Vector((x, y, z(y) if callable(z) else z)))
    z0 = sl.z_i(py)
    z_lip = z0 + LIP_UP(min(max(yy, -150.0), 215.0)) * MM
    thick = float(np.interp(s % OL.L, THICK_S, THICK))
    out_wrap = lambda z: surf(z) + thick + 1.0 * MM + LIP_T
    P(-2.5 * MM, top)
    P(0.35 * MM, top)
    inner, zs = [], [z0 + 0.4 * MM] + [z0 + (z_lip - 0.7 * MM - z0) * k / 3 for k in (1, 2, 3)]
    for z in zs:                                                   # up the upper, clear of its panels
        d = surf(z)
        h = 0.0
        for dz in (-1.5 * MM, 0.0, 1.5 * MM):
            for off in (-2.5 * MM, 0.0, 2.5 * MM):
                q = Vector((px + nx * d - ny * off, py + ny * d + nx * off, z + dz))
                h = max(h, height_at(q))
        inner.append(min(d + (h * 1.15 + 0.7 * MM if h > 0 else 1.3 * MM), out_wrap(z) - 0.7 * MM))
    for d, z in zip(inner, zs):
        P(d, z)
    d_top = max(out_wrap(z_lip - 1.0 * MM), inner[-1] + 1.6 * MM)
    flare = FLARE + (FLARE_HEEL - FLARE) * ss(-50, -130, yy)
    z_base = sl.z_b(py + ny * (LIP_W + flare)) + OUT_BAND

    def wall(z):
        t = (z0 - 2.0 * MM - z) / (z0 - 2.0 * MM - z_base)
        low = LIP_W + BULGE * math.sin(math.pi * min(max(t, 0.0), 1.0)) ** 1.2 + flare * min(max(t, 0.0), 1.0)
        if z < z0 - 3 * MM:
            return low
        up = max(out_wrap(min(z, z_lip - 1.0 * MM)), 0.0 if z < z0 + 1 * MM else -1.0)
        return low + (up - low) * ss(z0 - 3 * MM, z0 + 4 * MM, z)
    P(inner[-1] + 0.35 * MM, z_lip - 0.15 * MM)
    P((inner[-1] + d_top) / 2, z_lip)
    P(d_top - 0.35 * MM, z_lip - 0.4 * MM)
    for k in range(WALL_N):
        z = z_lip - 1.3 * MM + (z_base - z_lip + 1.3 * MM) * k / (WALL_N - 1)
        P(wall(z), z)
    notch = max(ss(NOTCH_W + 0.45, NOTCH_W + 0.05, abs(yy - n)) for n in NOTCHES) * NOTCH_D
    zb = sl.z_b
    e0 = LIP_W + flare
    P(e0 + 0.2 * MM, lambda y: zb(y) + 5.6 * MM)
    P(e0 + 0.3 * MM, lambda y: zb(y) + NOTCH_H)
    P(e0 + 0.4 * MM, lambda y: zb(y) + BEV)
    P(e0 - 0.2 * BEV, lambda y: zb(y) + 0.3 * BEV)
    P(e0 - BEV, zb)
    for q in out[-4:]:
        q.x -= notch * (1 if nx > 0 else -1)
    STATIONS.append((yy, nx, ny, None, s))
    return out


BANDS = ["footbed"] + ["inside"] * 4 + ["midsole"] * 3 + ["midsole"] * WALL_N + ["outsole"] * 5
EDGE_OUT = 12
extra = [(n + o) * MM for n in NOTCHES for o in (-NOTCH_W - 0.5, -NOTCH_W, NOTCH_W, NOTCH_W + 0.5)]
extra += [y * MM for y in (51.0, 53.2, 55.0, 57.0, 59.0, 92.0, 95.0, 98.0) if min(abs(y * MM - e) for e in extra) > 1.4 * MM]
sole, sole_outline, info_s, lm_s = sl.build_sole(solid, uv, uf, sole_profile, BANDS, EDGE_OUT, extra_y=extra, ref_span=14)
# the ridges: triangulate the wall again round each one's foot and crest, then raise it
K_S, K0 = len(BANDS) + 1, 9                                        # points of a station, and the wall's first
n_st = len(STATIONS)
seam = min(range(n_st), key=lambda j: STATIONS[j][0])              # the heel's back
order = [(seam + j) % n_st for j in range(n_st)]
RING = [st[4] for st in STATIONS]
cols = [((RING[j] - RING[seam]) % OL.L) / MM for j in order] + [OL.L / MM]
W_H = 44.0
gp = lambda j, k: sole.verts[order[j % n_st] * K_S + K0 + k]
z_top = np.array([gp(j, 0).z / MM for j in range(n_st + 1)])
z_bot = np.array([gp(j, WALL_N - 1).z / MM for j in range(n_st + 1)])
fine = np.linspace(0, OL.L / MM, 2400, endpoint=False)
yy_f = np.array([yy_of(RING[seam] + u * MM)[0] for u in fine])
tip = int(yy_f.argmax())
u_outer = lambda yy: float(np.interp(yy, yy_f[:tip + 1], fine[:tip + 1]))
u_inner = lambda yy: float(np.interp(yy, yy_f[tip:][::-1], fine[tip:][::-1]))
w_of = lambda u, z: W_H * (np.interp(u, cols, z_top) - z) / (np.interp(u, cols, z_top) - np.interp(u, cols, z_bot))
lines = []
for nm, ln, amp, fade in WL:
    tn = np.gradient(ln.P, axis=0)
    tn /= np.linalg.norm(tn, axis=1)[:, None]
    others = [l2 for n2, l2, _, _ in WL if n2 != nm]
    for off in (FOOT - BAND, FOOT, CREST, CREST + BAND):
        q = ln.P + np.stack([-tn[:, 1], tn[:, 0]], 1) * off
        free = [True] * len(q)
        if off in (FOOT - BAND, CREST + BAND):                     # the bands give way to another line's edges
            for k_, (yy, z) in enumerate(q):
                for l2 in others:
                    d, s, ins = l2.at(yy, z)
                    if ins and FOOT - 0.9 < d < CREST + 0.9:
                        free[k_] = False
        for u_of in (u_outer, u_inner):
            run = []
            for (yy, z), ok_ in zip(q, free):
                u = u_of(yy) if ok_ and yy_f.min() + 0.5 < yy < yy_f.max() - 0.2 else None
                w = None if u is None else float(w_of(u, z))
                if w is not None and 1.2 < w < W_H - 1.2:
                    run.append((u, w))
                elif len(run) > 2:
                    lines.append(run)
                    run = []
                else:
                    run = []
            if len(run) > 2:
                lines.append(run)
P2, REF2, TRI2 = sl.mesh_strip(cols, WALL_N, W_H, lines)
keep = [i for i in range(len(sole.faces)) if not (len(sole.faces[i]) == 4 and max(sole.faces[i]) < n_st * K_S
                                                  and all(K0 <= v % K_S <= K0 + WALL_N - 1 for v in sole.faces[i]))]
sole.faces, sole.tags = [sole.faces[i] for i in keep], [sole.tags[i] for i in keep]
new_id, seam_new = [], {}
for (u, w), r in zip(P2, REF2):
    if r is not None:
        new_id.append(order[r[0]] * K_S + K0 + r[1])
        continue
    if u < 1e-3 or u > cols[-1] - 1e-3:
        key = round(w, 3)
        if key in seam_new:
            new_id.append(seam_new[key])
            continue
        seam_new[key] = len(sole.verts)
    j = max(0, min(n_st - 1, int(np.searchsorted(cols, u, side="right")) - 1))
    a = (u - cols[j]) / (cols[j + 1] - cols[j])
    f = w / W_H * (WALL_N - 1)
    k = max(0, min(WALL_N - 2, int(f)))
    b = f - k
    q = gp(j, k).lerp(gp(j, k + 1), b).lerp(gp(j + 1, k).lerp(gp(j + 1, k + 1), b), a)
    new_id.append(len(sole.verts))
    sole.verts.append(q)
height, dirs = {}, {}
for (u, w), i in zip(P2, new_id):
    z = sole.verts[i].z
    zt, zb_ = np.interp(u, cols, z_top) * MM, np.interp(u, cols, z_bot) * MM
    j = max(0, min(n_st - 1, int(np.searchsorted(cols, u, side="right")) - 1))
    a = (u - cols[j]) / (cols[j + 1] - cols[j])
    sa, sb = STATIONS[order[j]], STATIONS[order[(j + 1) % n_st]]
    dirs[i] = Vector((sa[1] * (1 - a) + sb[1] * a, sa[2] * (1 - a) + sb[2] * a, 0.0)).normalized()
    yy = float(np.interp(u, fine, yy_f))
    height[i] = waves(yy, z / MM) * ss(0.0, 1.8 * MM, zt - z) * ss(0.0, 2.0 * MM, z - zb_)
for f in TRI2:
    g = tuple(new_id[i] for i in f)
    c = sum((dirs[i] for i in g), Vector())
    if len(set(g)) == 3:
        sole.faces.append(g if ml.newell(sole.verts, list(g)).dot(c) > 0 else tuple(reversed(g)))
        sole.tags.append(REGIONS["midsole"])
for i, h in height.items():
    sole.verts[i] = sole.verts[i] + dirs[i] * h

# ================================================================================ laid strips: side straps, lace loops
base_tree = BVHTree.FromPolygons(base_v, base_f)
top_tree, _ = ml.tree_any(V, F)


def lay_strip(path, half, profile, tags, front=0.0, back=0.0, step=3.2, name=""):
    """A strip laid on the upper along a path in the half chart [(a, l) mm], on one side of the shoe. profile: [(offset from
    the edge of the half width `half` in mm, height in mm)] from the outer foot to the middle; tags per span; front, back:
    the radius of a rounded end. Heights ride on the highest surface under the strip there, so it bridges steps."""
    P_ = np.array(path, float)
    for _ in range(3):                                             # densify and smooth
        cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))])
        u_ = np.linspace(0, cum[-1], int(cum[-1] / 0.5) + 1)
        P_ = np.stack([np.interp(u_, cum, P_[:, 0]), np.interp(u_, cum, P_[:, 1])], 1)
        for _ in range(12):
            P_[1:-1] = (P_[:-2] + 2 * P_[1:-1] + P_[2:]) / 4
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))])
    T_ = np.gradient(P_, cum, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    full = half + max(o for o, _ in profile)

    def rail(s, off):
        a, l = (np.interp(s, cum, P_[:, k]) for k in (0, 1))
        tx, ty = (np.interp(s, cum, T_[:, k]) for k in (0, 1))
        return a - ty * off, l + tx * off

    def rail_end(off):                                             # where it comes to 1.8 mm over the sole line, inside the wall
        for s in cum:
            a, l = rail(s, off)
            q = chart.point(l * MM, a * MM)
            if q.z - sl.z_i(q.y) < 1.8 * MM:
                return float(s)
        return float(cum[-1])
    prof = list(profile) + [(-half, profile[-1][1] + 0.15)] + [(o, h) for o, h in reversed(profile)]
    offs = [(-1 if m < len(profile) else (0 if m == len(profile) else 1)) * (half + o) for m, (o, _) in enumerate(prof)]
    ends = [rail_end(o) for o in offs]
    cut = min(ends) < cum[-1]
    S_all = max(ends)
    s_stop = max(min(ends) - 8.0, 0.0) if cut else S_all
    n = max(4, int(round(S_all / step)))
    s_ = np.linspace(0, S_all, n + 1)
    for r_, at0 in ((front, 0.0), (back, S_all)):                  # extra stations round an end
        if r_ > 0:
            s_ = np.concatenate([s_, [abs(at0 - r_ * k) for k in (0.03, 0.1, 0.22, 0.4, 0.62, 0.85)]])
    s_ = np.unique(np.round(np.clip(s_, 0, S_all), 3))
    s_ = np.array([s for k, s in enumerate(s_) if k == 0 or s - s_[k - 1] > 0.12])
    secs, hs = [], []
    for k, s in enumerate(s_):
        w = 1.0
        for r_, e in ((front, s), (back, S_all - s)):
            if r_ > 0 and e < r_:
                w = min(w, max(math.sqrt(max(1 - (1 - e / r_) ** 2, 0.0)), 0.16))
        sec, hh = [], []
        for m, off in enumerate(offs):
            sm = s if s <= s_stop else s_stop + (s - s_stop) / (S_all - s_stop) * (ends[m] - s_stop)
            a, l = rail(sm, off * w)
            q = chart.point(l * MM, a * MM)
            sec.append((q, normal(q), off * w))
            hh.append(ml.top_of([top_tree], q, sec[-1][1], above=0.008, below=0.004))
        secs.append(sec)
        hs.append(hh)
    hs = np.array(hs)
    env = hs.copy()                                                # ride on the highest nearby, then smooth over the steps
    for _ in range(2):
        e2 = env.copy()
        e2[1:] = np.maximum(e2[1:], env[:-1])
        e2[:-1] = np.maximum(e2[:-1], env[1:])
        e2[:, 1:] = np.maximum(e2[:, 1:], env[:, :-1])
        e2[:, :-1] = np.maximum(e2[:, :-1], env[:, 1:])
        env = e2
    for _ in range(2):
        e2 = env.copy()
        e2[1:-1] = (env[:-2] + 2 * env[1:-1] + env[2:]) / 4
        env = np.maximum(e2, hs)
    part_v, part_f, part_t = [], [], []
    m_ = len(prof)
    lift = np.zeros(len(s_))
    for _ in range(12):
        part_v = []
        for k, sec in enumerate(secs):
            for m, (q, n_, _) in enumerate(sec):
                part_v.append(q + n_ * (env[k, m] + lift[k] + prof[m][1] * MM))
        part_f = [(k * m_ + m, k * m_ + m + 1, (k + 1) * m_ + m + 1, (k + 1) * m_ + m) for k in range(len(s_) - 1) for m in range(m_ - 1)]
        t_, owner = ml.tree_any(part_v, part_f)
        bad = {owner[i_] // (m_ - 1) for i_, _ in t_.overlap(top_tree)}
        if not bad:
            break
        for k in bad:
            lift[k] += 0.12 * MM
            lift[k + 1] += 0.12 * MM
    sp = tags + tags[::-1]
    part_t = [sp[m] for k in range(len(s_) - 1) for m in range(m_ - 1)]
    ref = sum((secs[len(s_) // 2][m_ // 2][1] for _ in range(1)), Vector())
    k = (len(s_) // 2) * (m_ - 1) + m_ // 2
    if ml.newell(part_v, list(part_f[k])).dot(ref) < 0:
        part_f = [tuple(reversed(f)) for f in part_f]
    for k, o in ((0, 1),) if cut else ((0, 1), (len(s_) - 1, len(s_) - 2)):     # close the ends with a wall down to the surface
        base = len(part_v)
        d = secs[k][m_ // 2][0] - secs[o][m_ // 2][0]
        for m, (q, n_, _) in enumerate(secs[k]):
            part_v.append(q + n_ * (min(env[k, m] + 0.15 * MM, env[k, m] + prof[m][1] * MM)) + d.normalized() * 0.15 * MM)
        for m in range(1, m_ - 2):
            q = [k * m_ + m, k * m_ + m + 1, base + m + 1, base + m]
            part_f.append(tuple(q) if ml.newell(part_v, q).dot(d) > 0 else tuple(reversed(q)))
            part_t.append(tags[-1])
    laid[name] = round(max(lift) / MM, 2)
    return part_v, part_f, part_t


laid = {}
R_ = REGIONS
STRAP_PROFILE = [(PIPE, 0.2), (PIPE, 0.75), (PIPE - 0.35, 1.0), (0.05, 1.05), (0.0, 1.05), (-0.1, 1.75), (-0.8, 2.1)]
STRAP_TAGS = [R_["under"], R_["under"], R_["under"], R_["under"], R_["strap"], R_["strap"], R_["strap"]]
LOOP_PROFILE = [(0.0, 0.15), (0.0, 1.0), (-0.5, 1.5), (-1.4, 1.75)]
LOOP_TAGS = [R_["loop"]] * 4
strips = ml.Part()
for sg in (1, -1):
    flip = lambda pts: [(a * sg, l) for a, l in pts]
    for k, (pts, w) in enumerate(zip(STRAPS, STRAP_W)):
        strips.add(*lay_strip(flip(pts), w, STRAP_PROFILE, STRAP_TAGS, front=w, name=f"strap {k} {sg:+d}"))
    strips.add(*lay_strip(flip([(50.5, 94.8), (55.0, 97.0), (60.5, 99.6)]), 3.6, LOOP_PROFILE, LOOP_TAGS, front=1.5, back=1.5, step=1.6, name=f"tab {sg:+d}"))
upper.add(strips.verts, strips.faces, strips.tags)
strip_tree, _ = ml.tree_any(strips.verts, strips.faces)

# ================================================================================ laces
laces = ml.Part()
settled = {}


def add_lace(a, b, name, slack=0.0, bend=0.0):
    """One strand between two chart places (l, c) in mm, laid over everything under it."""
    pts = [chart.point(((1 - k / 8) * a[0] + k / 8 * b[0] + bend * math.sin(math.pi * k / 8)) * MM, ((1 - k / 8) * a[1] + k / 8 * b[1]) * MM)
           for k in range(9)]
    trees = [top_tree, strip_tree] + ([ml.tree_any(laces.verts, laces.faces)[0]] if laces.faces else [])
    path, total = sl.lace_path(trees, base_tree, pts, sl.LACE_W, n_dense=32)
    idx = [0, 1] + list(range(2, 31, 2)) + [31, 32]
    n = len(idx)
    sts = sl.lace_stations(path, total, idx, [0.0] * n, False)
    h = np.array([(st["c"] - path[i_][0]).dot(path[i_][1]) for st, i_ in zip(sts, idx)])
    e = h.copy()                                                   # a taut strap: no dips between what it lies on
    for _ in range(6):
        e[1:-1] = np.maximum(e[1:-1], (e[:-2] + e[2:]) / 2)
    e[1:-1] = np.maximum((e[:-2] + 2 * e[1:-1] + e[2:]) / 4, h[1:-1])
    arch = np.array([slack * math.sin(math.pi * j / (n - 1)) for j in range(n)]) + (e - h)
    extra_ = [0.0] * n
    for _ in range(24):
        sts = sl.lace_stations(path, total, idx, [p + q for p, q in zip(arch, extra_)], False)
        for st, i_ in zip(sts, idx):                               # drawn together toward the eyelets, with rounded tips
            e = min(path[i_][5], total - path[i_][5])
            st["w"] *= (0.68 + 0.32 * ss(5.0 * MM, 24.0 * MM, e)) * max(math.sqrt(max(1 - (1 - min(e / (3.2 * MM), 1.0)) ** 2, 0.0)), 0.5)
        LV, LF = sl.flat_tube(sts)
        t, owner = ml.tree_any(LV, LF)
        bad = {owner[i] for tr in trees for i, _ in t.overlap(tr)}
        if not bad:
            break
        for fi in bad:
            seg = (fi // sl.LACE_SIDES if fi < sl.LACE_SIDES * (n - 1) else (0 if fi < sl.LACE_SIDES * n else n - 2))
            extra_[seg] += 0.15 * MM
            extra_[seg + 1] += 0.15 * MM
    settled[name] = round(max(extra_) / MM, 2)
    laces.add(LV, LF, [REGIONS["lace"]] * len(LF))


eye = lambda i, sg, off: (ROWS_L[i] + off, sg * EYE_A)               # arriving strands end in front of the eyelet's middle, leaving ones behind it
add_lace(eye(0, -1, -3.1), eye(0, 1, -3.1), "bar 0", slack=0.2 * MM, bend=-6.0)
N_X = len(ROWS_L) - 1
for i in range(N_X):
    for a, b in (((-1, 1), (1, -1)) if i % 2 == 0 else ((1, -1), (-1, 1))):
        if i < N_X - 1:
            add_lace(eye(i, a, 3.1), eye(i + 1, b, -3.1), f"cross {i} {a:+d}", bend=-4.0)
        else:                                                      # the last pair goes in under the hem: its halves lie side by side
            add_lace(eye(i, a, 3.1), (ROWS_L[i] + 2.6, a * 4.0), f"half {i} {a:+d}", bend=-1.0)
            add_lace(eye(i + 1, a, -3.1), (ROWS_L[i + 1] - 2.0, a * 4.0), f"half {i + 1} {a:+d}", bend=-1.0)
print("OUT strips lifted (mm)", {k: v for k, v in laid.items() if v > 0.2})

# ================================================================================ objects and checks
PIECES = {"Y2K_SneakerUpper": (upper, None), "Y2K_SneakerSole": (sole, 72), "Y2K_SneakerLaces": (laces, None)}
tris = {}
for name, (part, sharp) in PIECES.items():
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
me_ = bpy.data.objects["Y2K_SneakerSole"].data
tag_ = [d.value for d in me_.attributes[ATTR].data]
by_edge = {}
for pl in me_.polygons:
    for ek in pl.edge_keys:
        by_edge.setdefault(ek, []).append(pl.index)
for ed in me_.edges:                                               # the wall shades smoothly: its ridges are meshed
    if ed.use_edge_sharp and all(tag_[i] == REGIONS["midsole"] for i in by_edge[ed.key]):
        ed.use_edge_sharp = False
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}
own, pairs = ml.crossings(meshes)
print("OUT tris", tris, sum(tris.values()), "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
for (a, b) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b))
    Va, Fa = meshes[a]
    cen = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in ta.overlap(tb)})
    print(f"OUT   {a} x {b} at", [c for c in cen if c[0] > 0][:40])
allz = [v.z for V_, _ in meshes.values() for v in V_]


def in_poly(x, y, poly):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            c = not c
    return c


foot = [BODY_V[i] for i in range(len(BODY_V)) if BODY_FEET[i] and BODY_V[i].x > 0.02]
outside = [p for p in foot if p.z >= sl.z_b(p.y)
           and not (solid.f(p) < 0 or (p.z <= sl.z_i(p.y) and in_poly(p.x, p.y, sole_outline)))]
shin = [BODY_V[i] for i in range(len(BODY_V)) if abs(_g[i] - 36) < 2.5 and BODY_V[i].x > 0.02 and BODY_V[i].z < 0.20]
shin_out = [p for p in shin if p.z < COLLAR(phi_of(p)) and solid.f(p) > 0]
print(f"OUT ground {min(allz):.5f} top {max(allz):.4f}; bare foot {len(foot)}, outside the shoe {len(outside)}; "
      f"shin under the collar line outside the shoe {len(shin_out)} of {len(shin)}")
for nm in own:
    if own[nm]:
        Va, Fa = meshes[nm]
        _t = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
        _k = ml.keyed(Va, Fa)
        _x = [tuple(round(c, 3) for c in sum((Va[k] for k in Fa[p]), Vector()) / 3) for p, q in _t.overlap(_t) if p < q and not (_k[p] & _k[q])]
        print(f"OUT   {nm} self crossings at", sorted({x for x in _x if x[0] > 0})[:16])
jeans = bpy.data.objects.get("Y2K_Jeans")
with_jeans = {}
if jeans is not None:
    JV, JF = ml.world_mesh(jeans, triangles=True)
    jt = BVHTree.FromPolygons(JV, JF, all_triangles=True)
    for nm, (Va, Fa) in meshes.items():
        hit = {i for i, _ in BVHTree.FromPolygons(Va, Fa, all_triangles=True).overlap(jt)}
        near = min(jt.find_nearest(v)[3] for v in Va if v.x > 0 and v.y < 0.11)
        if hit:
            print("OUT   ", nm, "x jeans at", sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i in hit if Va[Fa[i][0]].x > 0})[:24])
        with_jeans[nm] = dict(crossings=len(hit), nearest_mm=round(near / MM, 2))
        print(f"OUT {nm} x jeans: {len(hit)} crossings, nearest {near / MM:.2f} mm")
print("OUT upper", info_u)
print("OUT sole", info_s)
print("OUT laces settle (mm)", {k: v for k, v in settled.items() if v > 0.4})
print("OUT collar loop", n_l, "lowest collar z", round(min(v.z for v in row), 4), "toe and heel yy", round(YY_TIP, 1), round(YY_BACK, 1))
report = dict(tris=tris, crossings_self=own, crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()}, sole=info_s,
              lowest_z=round(min(allz), 5), bare_foot=dict(vertices=len(foot), outside=len(outside)), jeans=with_jeans)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
