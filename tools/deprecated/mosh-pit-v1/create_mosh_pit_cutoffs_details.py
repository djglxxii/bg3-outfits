"""Mosh Pit stage 3a, step 2: the cutoffs' details, laid on the shell.

Runs tools/create_mosh_pit_cutoffs.py (the shell, step 1) and adds:
- the scoop pockets' front edges: the front panel's turned edge stands 1.3 mm over the pocket facing [spec: 0.13 cm
  denim], for 5 mm, then fades over 9 mm (references/modelling.md, "A raised edge");
- the coin pocket on the wearer's right, on the facing above the right scoop;
- the fly on the wearer's left: 1.3 mm at the centre front edge, 0.45 mm at the J [Y2K jeans];
- the back yoke: a flat-felled seam, the yoke's edge 1.0 mm over the seat for 4 mm, fading over 5 mm [mine];
- two back patch pockets, 1.3 mm, their mouths gaping 0.8 mm [mine];
- five belt loops, 11 mm wide [spec], 1.8 mm thick [Y2K], 4.5 mm past each edge of the belt, standing off the shorts
  over the belt's stack (the band 1.5 mm off, 3.5 mm thick; at her left front loop the tail too) and 0.5 mm of room;
- the two pocket bags, single sheets hung inside the front panel from the pocket openings, 2.8 mm inside the shell
  (at least 2.8 off the skin) and coming in to 4.0 mm off the skin below the hem [mine; spec 0.35-0.55 cm];
- fringe cards along both raw hems, 20 mm long [spec: up to 2.0 cm; the texture draws shorter threads], hanging half
  down the leg and half straight down [mine], at least 2 mm off the skin [spec] and 1 mm over the bags.

Positions are traced off the body fit diagram (reference/game/mosh-pit/01-body-fit-diagram.png, 1 px = 1 mm, heights
over the bare sole, H0 under z 0) in its front or back view, so each outline is a polygon or line in (x, h) seen along
y; spec.md's table agrees within 2-5 mm. Where the drawn loops at the front stand 5 mm higher than the belt allows,
they're centred on the belt as at the back [mine]. The detail photos show rivets; the spec adds none, so none.

The shell isn't mirror-exact (upper back: 0.14 mm median, 2.2 mm at most), so each side's details are cut from that
side's own faces: unique UVs, no left-first pairing.

Objects (collection MP_Top, material MP_Top): MP_PocketEdges, MP_CoinPocket, MP_Fly, MP_Yoke, MP_BackPockets,
MP_Loops, MP_PocketBags, MP_Fringe. Region tags (MP_Region): pocket edge 10 (wall 11), coin pocket 12 (13), fly 14
(15), yoke 16 (17), back pocket 18 (19), loop 20, bag 21, fringe 22.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_cutoffs_details.py -- [--save]

To save a change, run tools/create_mosh_pit_belt.py -- --save, which runs this script and then rebuilds the belt
loops over the belt; saved from here, the loops cross the belt and the export refuses them.
"""
import json
import math
import runpy
import sys
import time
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
SAVE = "--save" in ARGS
sys.argv = ["blender", "--"] + [a for a in ARGS if a != "--save"]
G = runpy.run_path(str(ROOT / "tools/create_mosh_pit_cutoffs.py"))
T0 = time.time()
MM, H0, LIFT = ml.MM, G["H0"], ml.LIFT
ss = ml.smoothstep
shorts, bvh, legs, hem_rings = G["shorts"], G["bvh"], G["legs"], G["hem_rings"]
hem_at, leg_axis, pelvis_axis, front_weight = G["hem_at"], G["leg_axis"], G["pelvis_axis"], G["front_weight"]
TAGS = dict(edge=10, edge_wall=11, coin=12, coin_wall=13, fly=14, fly_wall=15, yoke=16, yoke_wall=17, pocket=18,
            pocket_wall=19, loop=20, bag=21, fringe=22)
REVIEW = ROOT / "projects/mosh-pit-top/review"
made, tris, report = {}, {}, {}

# the outer shell only (waistband, body, legs): panels are cut from these faces
OUTER = [f for f, t in zip(shorts.faces, shorts.tags) if t in (1, 2, 3)]
SHELL = sl.ShellPanels(shorts.verts, OUTER)


def hm(p):
    """Height over the bare sole, mm (the diagram's h)."""
    return (p.z + H0) / MM


def zof(h):
    return h * MM - H0


def side_of(p):
    return 1 if p.x >= 0 else -1


def hem_h(p):
    """The hem's height (mm over the sole) in p's column round its leg."""
    s = side_of(p)
    la = leg_axis(p.z, s)
    return (hem_at(s, math.atan2(s * (p.x - la.x), -(p.y - la.y))) + H0) / MM


# --- the belt's edges [diagram: the red line's centre per 10 mm column, front and back views; spec 103.6/107.9 at the
# centre front, 106.3/110.6 at the back]: (|x| mm, h mm)
BELT_FRONT_LOW = ((0, 1036), (50, 1040.3), (60, 1041.5), (70, 1043), (90, 1047), (100, 1049), (110, 1051), (120, 1054.5),
                  (130, 1058.3), (140, 1062.8), (150, 1068.5), (160, 1074.5), (175, 1080))
BELT_FRONT_UP = ((0, 1079), (50, 1083), (60, 1084), (70, 1085.8), (80, 1087.3), (110, 1093), (120, 1096.8), (130, 1102),
                 (140, 1108.5), (150, 1116.5), (175, 1121))
BELT_BACK_LOW = ((0, 1063), (40, 1062.5), (60, 1062), (70, 1061), (110, 1061), (130, 1066), (150, 1070.5), (160, 1075),
                 (175, 1080))
BELT_BACK_UP = ((0, 1106), (90, 1106.5), (110, 1107), (120, 1109), (130, 1110.8), (140, 1114.3), (150, 1117.5), (175, 1121))


def table(t, x):
    return float(np.interp(abs(x), [a for a, _ in t], [b for _, b in t]))


def belt_edges(p):
    """(lower, upper) edge of the belt in p's column, mm, front and back blended round the side."""
    a = pelvis_axis(1.10)
    w = front_weight(Vector((p.x, p.y - a.y, 0.0)).normalized().y)
    x = p.x / MM
    return (w * table(BELT_FRONT_LOW, x) + (1 - w) * table(BELT_BACK_LOW, x),
            w * table(BELT_FRONT_UP, x) + (1 - w) * table(BELT_BACK_UP, x))


def under_belt_fade(p, h=None):
    """1 below the belt, 0 from 5 mm under its lower edge."""
    low = belt_edges(p)[0]
    return 1 - ss(low - 2, low + 5, hm(p) if h is None else h)


def chaikin(pts, passes=3):
    pts = [np.array(q, float) for q in pts]
    for _ in range(passes):
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            out += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        out.append(pts[-1])
        pts = out
    return [tuple(q) for q in pts]


def on_shell(x_mm, h_mm, view):
    """The shell's point seen at (x, h) in the front (+y) or back (-y) view."""
    d = Vector((0.0, 1.0 if view == "front" else -1.0, 0.0))
    o = Vector((x_mm * MM, 0.0, zof(h_mm))) + d * 0.4
    loc, _, _, _ = SHELL.tree.ray_cast(o, -d, 0.8)
    return loc


def curve3d(keys, view):
    """A drawn line [(x mm, h mm)] smoothed and laid on the shell: (3D points, 2D points)."""
    pts2 = chaikin(keys, 4)
    pts3 = [on_shell(x, h, view) for x, h in pts2]
    keep = [(a, b) for a, b in zip(pts3, pts2) if a is not None]
    return [a for a, _ in keep], [b for _, b in keep]


def dist3(p, pts):
    best = 1e9
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-18)))
        best = min(best, (p - (a + ab * t)).length)
    return best


def make(name, part, sharp=None):
    dropped, flat = ml.tidy(part)                 # loose vertices and zero-area faces: the exporter refuses them
    if dropped or flat:
        report.setdefault("tidy", {})[name] = dict(vertices_dropped=dropped, flat_triangles=flat)
    obj, n = ml.make_object(name, part, "MP_Top", "MP_Top", tag_attr="MP_Region", sharp_angle=sharp)
    obj["mp_step"] = 2
    made[name], tris[name] = obj, n
    return obj


# ====================================================================== the scoop pockets' front edges
# The edge as drawn: the solid line's top in each 4 mm column of the front view, the topstitch below it and the coin
# pocket's and hem's lines left out; it runs on under the belt at the top, as drawn, and meets the hem's top at the
# side seam. (|x| mm, h mm) per side: -1 the wearer's right, +1 her left.
SCOOP = {
    -1: ((72, 1056), (82, 1046), (86, 1042.5), (94, 1034.5), (98, 1032), (102, 1029), (106, 1026.5), (110, 1024.5),
         (122, 1020), (130, 1017.5), (138, 1015.5), (150, 1015), (160, 1016), (166, 1016.5), (172, 1018)),
    1: ((72, 1056), (80, 1047), (84, 1043.5), (92, 1035.5), (96, 1032.5), (100, 1029.5), (104, 1027), (108, 1025),
        (112, 1023), (116, 1021.5), (120, 1020), (124, 1019), (128, 1017.5), (132, 1016.5), (136, 1016), (140, 1014.5),
        (144, 1014), (148, 1013.5), (152, 1012), (156, 1011.5), (160, 1010.5), (168, 1008.5), (172, 1009.5))}
EDGE_H, EDGE_FLAT, EDGE_W = 1.3 * MM, 5 * MM, 14 * MM
# Each edge fades over its last 12 mm to the side seam, the drawn line's end (|x| 172). Until 2026-11-28 the diagram's
# hem rose to within 6 mm of it at the side and the edges stopped at |x| 158 and 156 (past that the strip pinched
# between the two lines and crossed itself); the turnaround's hem stands 2.5-3.5 cm under it there.
EDGE_END = {-1: 172.0, 1: 172.0}
scoop3, scoop2 = {}, {}
for s, keys in SCOOP.items():
    scoop3[s], scoop2[s] = curve3d([(s * x, h) for x, h in keys], "front")


def scoop_sd(p, s):
    """Signed distance to the scoop's edge on the shell, negative on the front panel's side (below the line)."""
    if side_of(p) != s or p.y < -0.03:
        return 0.05
    xs = [abs(x) for x, _ in scoop2[s]]
    hs = [h for _, h in scoop2[s]]
    o = np.argsort(xs)
    above = hm(p) - float(np.interp(abs(p.x) / MM, np.array(xs)[o], np.array(hs)[o]))
    d = dist3(p, scoop3[s])
    return d if above > 0 else -d


def edge_height(p, s):
    d = abs(scoop_sd(p, s))
    h = EDGE_H * (1 - ss(EDGE_FLAT, EDGE_W, d))
    h *= under_belt_fade(p) * ss(2, 9, hm(p) - hem_h(p)) * (1 - ss(EDGE_END[s] - 12, EDGE_END[s], abs(p.x) / MM))
    return max(0.15 * MM, h)


edges = ml.Part()
for s in (-1, 1):
    part = SHELL.panel(
        [lambda p, s=s: scoop_sd(p, s),
         lambda p, s=s: abs(scoop_sd(p, s)) - EDGE_W,
         lambda p: (hm(p) - (belt_edges(p)[0] + 8)) * MM,
         lambda p: (hem_h(p) + 1.5 - hm(p)) * MM,
         lambda p, s=s: (abs(p.x) / MM - EDGE_END[s]) * MM],
        lambda p, s=s: side_of(p) == s and p.y > -0.03 and 0.065 < abs(p.x) < 0.19 and 0.99 < p.z < 1.07,
        lambda p, s=s: edge_height(p, s), TAGS["edge"], TAGS["edge_wall"], subdiv=2)
    edges.extend(part)
make("MP_PocketEdges", edges)

# ====================================================================== the coin pocket (wearer's right)
# Its top edge at 104.6 from x -159.5 to -115.5, the sides down into the scoop [diagram dashes; spec 104.6, 4.4 wide],
# on the facing: cut 0.8 mm short of the scoop's edge, whose wall stands over its lower end [mine].
COIN = sl.filleted([(-159.5, 1046.5), (-115.5, 1046.5), (-115.5, 1000.0), (-159.5, 1000.0)], 2.0)   # 2 mm corners [mine]
COIN_T = 1.0 * MM


def coin_g(p):
    if p.x > -0.08 or p.y < -0.03:
        return 0.05
    return sl.sd_polygon(p.x / MM, hm(p), COIN) * MM


coin = SHELL.panel([coin_g, lambda p: 0.8 * MM - scoop_sd(p, -1)],
                   lambda p: -0.175 < p.x < -0.10 and p.y > -0.03 and 1.0 < p.z < 1.05,
                   lambda p: COIN_T + 0.3 * MM * (1 - ss(3, 6, 1046.5 - hm(p))), TAGS["coin"], TAGS["coin_wall"], subdiv=2)
make("MP_CoinPocket", coin)

# ====================================================================== the fly (wearer's left)
# The fly's edge 2 mm past the centre line, the J at x 30 from under the belt to 99.2, round to the centre at 97.4
# [diagram; spec 103.7-97.3, 3.3 wide].
# Its bottom stops 2-3 mm over the drawn 97.4, where the centre seam turns under into the crotch crease [mine].
FLY = [(-2.0, 1060.0), (30.0, 1060.0)] + chaikin([(30.0, 992.0), (29.0, 984.0), (22.0, 979.0), (10.0, 976.5), (3.0, 976.5)], 3)     + [(-1.5, 977.0)]
FLY_T = 1.3 * MM


def fly_g(p):
    if p.y < 0.02:
        return 0.05
    return sl.sd_polygon(p.x / MM, hm(p), FLY) * MM


fly = SHELL.panel([fly_g, lambda p: (hm(p) - (belt_edges(p)[0] + 8)) * MM],
                  lambda p: p.y > 0.02 and -0.012 < p.x < 0.045 and 0.95 < p.z < 1.07,
                  lambda p: max(0.15 * MM, FLY_T * (1 - 0.65 * ss(3, 26, p.x / MM)) * under_belt_fade(p)),
                  TAGS["fly"], TAGS["fly_wall"], subdiv=2)
make("MP_Fly", fly)

# ====================================================================== the back yoke
# The dashed seam line [diagram, back view, every 5 mm]: h = 1049 + 0.075 |x| + 0.0003 x^2 (within 1 mm of the trace;
# spec 104.8 at the centre, 106.8 at the sides). The yoke lies over the seat: its edge at the line. It stops at |x| 150
# [mine]: nearer the side seam the back view grazes the hip and the traced line folds; the texture carries the seam on.
YOKE_H, YOKE_FLAT, YOKE_W, YOKE_END = 1.0 * MM, 4 * MM, 9 * MM, 150.0
# With --fit=sugewa the hips stand 11 mm off and the back view grazes them sooner: ended at 150 the yoke's end folded
# over itself at h 107.5 (7 crossings, 2026-11-28); it ends at 140 there [mine].
if "--fit=sugewa" in ARGS:
    YOKE_END = 140.0


def yoke_line(x):
    return 1049.0 + 0.075 * abs(x) + 0.0003 * x * x


yoke3, _ = curve3d([(x, yoke_line(x)) for x in np.arange(-160, 161, 10)], "back")


def yoke_sd(p):
    if p.y > 0.0:
        return 0.05
    d = dist3(p, yoke3)
    return -d if hm(p) > yoke_line(p.x / MM) else d


yoke = SHELL.panel(
    [yoke_sd, lambda p: -yoke_sd(p) - YOKE_W, lambda p: (abs(p.x) / MM - YOKE_END) * MM,
     lambda p: (hm(p) - (belt_edges(p)[0] + 8)) * MM],
    lambda p: p.y < 0.0 and abs(p.x) < 0.17 and 1.03 < p.z < 1.08,
    lambda p: max(0.15 * MM, YOKE_H * (1 - ss(YOKE_FLAT, YOKE_W, -yoke_sd(p))) * under_belt_fade(p)
                  * (1 - ss(YOKE_END - 12, YOKE_END, abs(p.x) / MM))),
    TAGS["yoke"], TAGS["yoke_wall"], subdiv=2)
make("MP_Yoke", yoke)

# ====================================================================== back patch pockets
# Outline per pocket, since 2026-11-28 the turnaround's (reference/images/03-turnaround.png, back view, read by eye on a
# 9x crop with a 10 x 5 mm grid; px to mm as the hems in create_mosh_pit_cutoffs.py): top 104.6-104.8 from |x| 40 to
# 147, the outer side down to 98.4 at 146, the point at 95.8 (|x| 98), the inner side from 97.6 at 55; 10.7 wide, 8.8
# deep. The top is set at 104.6, 6.5 mm under the yoke's line at the inner corner [mine]. The diagram's (top 104.1
# from |x| 35 to 133, point 97.5 at 87; 9.8 x 6.6) read small and high against the turnaround at scale.
POCKET = [(40.0, 1046.0), (147.0, 1046.0), (146.0, 984.0), (98.0, 958.0), (55.0, 976.0)]
# With --hem=sugewa the leg openings rise 2-4 cm higher from |x| 60 out (97.9 at the point's |x| 98, 100.0 at 146), and
# that outline would hang 1.6-2.1 cm below the hem. Lifted so its point and outer corner clear the hem by 1 cm, the
# inner corner kept 1.8 cm over the point (as on the turnaround), and the top following the yoke 6.5 mm under it to
# the outer corner, 1.4 cm higher there: 10.7 wide, 6.5 deep at the point [all mine, 2026-11-28].
# --pockets=original keeps the turnaround's outline under that hem, for a back arc lowered with --hem-back-rise.
if "--hem=sugewa" in ARGS and "--pockets=original" not in ARGS:
    POCKET = [(40.0, 1046.0), (147.0, 1060.0), (146.0, 1010.0), (98.0, 989.0), (55.0, 1007.0)]
# --pocket-raise=<mm>: the outline's three bottom points raised, its top kept (a shorter pocket of the same width).
POCKET_RAISE = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--pocket-raise=")), "0"))
POCKET = POCKET[:2] + [(x, h + POCKET_RAISE) for x, h in POCKET[2:]]


def pocket_top(x):
    """The pocket's top edge (h, mm) at |x| (mm), along its top side."""
    (x0, h0), (x1, h1) = POCKET[0], POCKET[1]
    return h0 + (h1 - h0) * min(1.0, max(0.0, (abs(x) - x0) / (x1 - x0)))


PK_T, PK_GAPE = 1.3 * MM, 0.8 * MM
pockets = ml.Part()
for s in (-1, 1):
    poly = sl.filleted([(s * x, h) for x, h in POCKET], 3.0)        # sewn corners, 3 mm round [mine]

    def pk_g(p, poly=poly, s=s):
        if p.y > 0.0 or side_of(p) != s:
            return 0.05
        return sl.sd_polygon(p.x / MM, hm(p), poly) * MM
    pockets.extend(SHELL.panel([pk_g], lambda p, s=s: p.y < 0.0 and side_of(p) == s and 0.030 < abs(p.x) < 0.155
                               and 0.945 < p.z < 1.06,
                               lambda p: PK_T + PK_GAPE * (1 - ss(0, 18, pocket_top(p.x / MM) - hm(p))), TAGS["pocket"],
                               TAGS["pocket_wall"], subdiv=2))
make("MP_BackPockets", pockets)

# ====================================================================== belt loops
# Two at the front (|x| 95.5), one at the centre back, one at each rear quarter (|x| 132.5) [diagram: the bars'
# centres; spec "two clear on the front, one centre back and one near each rear quarter"], 11 wide [spec] and 1.8
# thick [Y2K]. Each spans the belt and 4.5 mm past both its edges (52 mm over the 43 mm belt, the spec's 5.2 cm), its
# top kept 2 mm under the shorts' top edge [mine]. Where the belt's top comes within 4.5 mm of that limit the top end
# has no room to come back down (at the rear quarters it stood out as a tab, stage 3b sheet): it ends 0.5 mm past the
# belt's top edge instead.
# Each loop lies in an upright plane square to the waist (through its middle, along the shorts' level normal there),
# and its centreline in that plane is the outer envelope of the shorts' profile (with their raised details) offset by
# FLAT and the belt's profile (tools/create_mosh_pit_belt.py: band, and the tail at her left front loop) offset by
# LOOP_ROOM + LOOP_T / 2, each offset as a true circle so the strip wraps the belt's rounded edges, the inside corners
# rounded LOOP_BEND [mine]. Without the belt (this script alone) the belt is the plan's stack: the band BELT_GAP off the
# shorts [plan §5.2] and BELT_T thick [spec], the tail TAIL_GAP over it and TAIL_T thick.
# Laid station by station along the shorts' normal instead, the strip cut the band's lower edge at the rear quarters,
# where that edge rests on the hip's shelf, and the settling lifted its end 3-5 mm off the shorts (2026-11-28).
LOOP_W, LOOP_T = 11 * MM, 1.8 * MM
BELT_GAP, BELT_T = 1.5 * MM, 3.5 * MM               # the band: off the shorts, thick
TAIL_GAP, TAIL_T = 0.3 * MM, 3.5 * MM               # the tail over the band [mine; spec thickness]
LOOP_ROOM = 0.5 * MM
LOOP_BEND = 1.5 * MM                                # the strip's inside corners, rounded [mine]
LOOP_STEP = 1.5 * MM                                # stations along the strip [mine]
TAIL_LOOP = (95.5, "front")                         # the loop the tail goes through [diagram: holes to her left]
FLAT = LIFT + LOOP_T / 2 + 0.3 * MM                 # the strip's centre off the shorts: clear of the check's box [mine]
TREES = [SHELL.tree] + [ml.tree_any(*ml.world_mesh(made[n]))[0] for n in made]
DETAIL_TREES = list(TREES)                          # the shorts and their raised details, under the loops
top_row = [shorts.verts[i] for i in [G["pelvis"][0][c] for c in range(G["C2"])]]


def shell_top_h(x_mm, view):
    sgn = 1 if view == "front" else -1
    cands = [q for q in top_row if q.y * sgn > 0]
    q = min(cands, key=lambda q: abs(q.x / MM - x_mm))
    return hm(q)


def _dilate(H, R, rad):
    """Offset a profile R(H) (H mm, R m; nan = nothing there) outward by a circle of radius rad (m): the most of
    R_j + sqrt(rad^2 - dh^2) over the samples within rad."""
    out = np.full(len(H), -np.inf)
    k = int(rad / MM / (H[1] - H[0])) + 1
    ok = ~np.isnan(R)
    for i in range(len(H)):
        j = np.arange(max(0, i - k), min(len(H), i + k + 1))
        j = j[ok[j]]
        dh = (H[j] - H[i]) * MM
        m = np.abs(dh) <= rad
        if m.any():
            out[i] = np.max(R[j[m]] + np.sqrt(rad * rad - dh[m] ** 2))
    return out


def _erode(H, R, rad):
    out = np.full(len(H), np.inf)
    k = int(rad / MM / (H[1] - H[0])) + 1
    for i in range(len(H)):
        j = np.arange(max(0, i - k), min(len(H), i + k + 1))
        dh = (H[j] - H[i]) * MM
        m = (np.abs(dh) <= rad) & np.isfinite(R[j])
        if m.any():
            out[i] = np.min(R[j[m]] - np.sqrt(rad * rad - dh[m] ** 2))
    return out


def loop(x_mm, view, belt_tree=None):
    """One loop at x (mm) in the front or back view, over the belt in belt_tree (or the plan's stack without it)."""
    low, up = belt_edges(on_shell(x_mm, 1080, view))
    stack = BELT_GAP + BELT_T + ((TAIL_GAP + TAIL_T) if (x_mm, view) == TAIL_LOOP else 0.0)
    h_bot, h_top = low - 4.5, min(up + 4.5, shell_top_h(x_mm, view) - 2.0)
    flush = h_top - up < 4.5
    if flush:
        h_top = up + 0.5
    o = on_shell(x_mm, (low + up) / 2, view)
    n0 = SHELL.normal_at(o)
    nh = Vector((n0.x, n0.y, 0.0)).normalized()
    side = Vector((0.0, 0.0, 1.0)).cross(nh).normalized()
    base = o - nh * 0.05                            # the plane's reference line, 5 cm inside

    def at(h, r):
        return Vector((base.x, base.y, zof(h))) + nh * r

    def profile(trees, h):
        best = np.nan
        for dx in (-(LOOP_W / 2 + 0.3 * MM), 0.0, LOOP_W / 2 + 0.3 * MM):
            a = at(h, 0.15) + side * dx
            for t in trees:
                loc, _, _, d = t.ray_cast(a, -nh, 0.2)
                if loc is not None and not (0.15 - d <= best):
                    best = 0.15 - d
        return best

    H = np.arange(h_bot - 4.0, h_top + 4.0 + 1e-6, 0.25)
    S = np.array([profile(DETAIL_TREES, h) for h in H])
    if belt_tree is not None:
        B = np.array([profile([belt_tree], h) for h in H])
    else:
        B = np.where((H >= low) & (H <= up), S + stack, np.nan)
    need = np.maximum(_dilate(H, S, FLAT), _dilate(H, B, LOOP_ROOM + LOOP_T / 2))
    C = _erode(H, _dilate(H, need, LOOP_BEND), LOOP_BEND)       # closing: the inside corners rounded
    C = np.maximum(C, need)
    keep = (H >= h_bot) & (H <= h_top)
    pts = [at(h, r) for h, r in zip(H[keep], C[keep])]
    arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    n_st = max(8, int(round(arc[-1] / LOOP_STEP)) + 1)
    path = []
    for s in np.linspace(0.0, arc[-1], n_st):
        i = min(int(np.searchsorted(arc, s, side="right")) - 1, len(pts) - 2)
        t = (s - arc[i]) / max(arc[i + 1] - arc[i], 1e-12)
        path.append(pts[i].lerp(pts[i + 1], t))
    stations = []
    for i, c in enumerate(path):
        tan = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        stations.append((c, side.cross(tan).normalized(), 0.0))
    settled, rounds, bad = ml.settle_box_strap(stations, side, LOOP_W, LOOP_T, TREES, rounds=20)
    assert not bad, ("loop still cuts", x_mm, view, bad)
    V, F = ml.round_strap(settled, side, LOOP_W, LOOP_T)
    part = ml.Part()
    part.add(V, F, [TAGS["loop"]] * len(F))
    on = (H >= low) & (H <= up) & np.isfinite(S)
    return part, dict(x=x_mm, view=view, from_cm=round(h_bot / 10, 1), to_cm=round(h_top / 10, 1),
                      belt_cm=[round(low / 10, 1), round(up / 10, 1)],
                      over_mm=round(float(np.max(C[on] - S[on])) / MM, 2), stations=len(path), lifts=rounds,
                      top="flush" if flush else "bent")


loops = ml.Part()
report["loops"] = []
for x_mm, view in ((-95.5, "front"), (95.5, "front"), (0.0, "back"), (-132.5, "back"), (132.5, "back")):
    part, info = loop(x_mm, view)
    loops.extend(part)
    report["loops"].append(info)
make("MP_Loops", loops, sharp=40)

# ====================================================================== pocket bags
# A pocket bag is a real pocket: it hangs inside the front panel from the pocket's opening, and the rips over it show
# it (the user, 2026-11-28: "the exposed pockets are underneath the tears in the jeans and aren't just attached at the
# bottom"; spec: "skin shows through open tears away from the bags"). Outlines (|x| mm, h mm over the sole), front view:
# - the top runs 8 mm over the scoop's edge (SCOOP), where the bag is sewn to the facing [mine], from |x| 80-82 to the
#   side seam;
# - below that, the turnaround's outline at its own heights (reference/images/03-turnaround.png, front view, read on 8x
#   crops 2026-11-28; px to mm h = 1063.8 - 2.339 (py - 347), x = 2.220 (px - 330.5), the body's half width at z
#   0.92-0.96 over the turnaround's): the bags hang to 92.0 (her right) and 90.6 cm (her left), their tips near the
#   inner side, the bottom edges slanting up to the outer side. This was A on the sheet projects/mosh-pit-top/review/
#   stage3a-pocket-bags-ab.png; the user picked B then (the same run stretched under the diagram's hem, 3 cm higher at
#   the side, where A left a 3 cm straight edge showing); the hem is the turnaround's now, so its outline is too.
BAG_TOP_OVER_SCOOP = 8.0
# Her left bag is her right's outline mirrored. The user, of the v2 shape (2026-11-28): "shorter the left exposed pocket
# (model's left) to be approximately the same as the other side. it's a bit too long." The turnaround's left hung 1.4 cm
# lower, to 90.6 (tip at |x| 93, the bottom edge 1-2 cm under the right's): BAG_LOW_TURNAROUND_LEFT.
BAG_LOW_TURNAROUND_LEFT = [(176.0, 990.0), (177.6, 974.9), (177.6, 967.9), (174.2, 953.9), (167.6, 945.7), (154.3, 934.0),
                           (132.1, 922.3), (109.9, 911.8), (93.2, 906.2), (85.5, 928.1), (83.2, 949.2), (83.5, 975.0)]
BAG_LOW = {-1: [(-172.0, 1000.0), (-167.0, 987.0), (-165.4, 979.6), (-156.5, 960.9), (-145.4, 949.2), (-134.3, 939.8),
                (-112.1, 928.1), (-101.0, 920.0), (-94.3, 934.0), (-88.8, 951.5), (-87.7, 958.5), (-88.5, 975.0)]}
BAG_LOW[1] = [(-x, h) for x, h in BAG_LOW[-1]]
BAGS = {s: [(s * x, h + BAG_TOP_OVER_SCOOP) for x, h in SCOOP[s] if x >= 80] + BAG_LOW[s] for s in (-1, 1)}
# Off the skin: under the shorts the bag lies BAG_UNDER inside the shell (the hem's lip is 2 mm thick), at least BAG_IN
# off the skin; below the hem it comes in to BAG_OUT over BAG_EASE [all mine].
BAG_IN, BAG_OUT, BAG_UNDER, BAG_EASE = 2.8 * MM, 4.0 * MM, 2.8 * MM, 12.0
BAG_STEP = 2.5 * MM
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = G["BV"], G["BF"]
BN = [Vector() for _ in BV]
for f in BF:
    n = ml.newell(BV, list(f))
    for i in f:
        BN[i] += n
BN = [n.normalized() for n in BN]


def skin_smooth(p):
    """The body's point nearest p and its smooth normal."""
    loc, _, k, _ = bvh.find_nearest(p)
    a, b, c = BF[k]
    A, B, C = BV[a], BV[b], BV[c]
    v0, v1, v2 = B - A, C - A, loc - A
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    w1, w2 = ((d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den) if abs(den) > 1e-18 else (0.0, 0.0)
    return loc, (BN[a] * (1 - w1 - w2) + BN[b] * w1 + BN[c] * w2).normalized()


bags = ml.Part()
bag_min = {}
for s, poly2 in BAGS.items():
    poly = sl.filleted(poly2, 6.0)          # a bag's sewn corners, 6 mm round [mine]
    xs, hs = [x for x, _ in poly2], [h for _, h in poly2]
    gx = np.arange(min(xs) - 3, max(xs) + 3.01, BAG_STEP / MM)
    gh = np.arange(min(hs) - 3, max(hs) + 3.01, BAG_STEP / MM)
    vs = [Vector((x * MM, h * MM, 0.0)) for h in gh for x in gx]
    nx = len(gx)
    fs = [(r * nx + c, r * nx + c + 1, (r + 1) * nx + c + 1, (r + 1) * nx + c) for r in range(len(gh) - 1) for c in range(nx - 1)]
    vs, fs, _, ins = sl.split_field(vs, fs, [0] * len(fs), lambda q, poly=poly: sl.sd_polygon(q.x / MM, q.y / MM, poly) * MM)
    fs = [f for f, i in zip(fs, ins) if i]
    used = sorted({i for f in fs for i in f})
    re = {i: k for k, i in enumerate(used)}
    P = []
    for i in used:
        x, h = vs[i].x / MM, vs[i].y / MM
        o = Vector((x * MM, 0.4, zof(h)))
        hit = bvh.ray_cast(o, Vector((0, -1, 0)), 0.8)[0]
        if hit is None:                                               # past the hip's edge in the front view
            hit = bvh.find_nearest(Vector((x * MM, 0.0, zof(h))))[0]
        loc, n = skin_smooth(hit)
        below = hem_h(loc) - hm(loc)                                  # mm under the hem in this column
        shell_d = (SHELL.tree.find_nearest(loc)[0] - loc).length      # the shell (its hem, below it) off this point
        inside = max(BAG_IN, shell_d - BAG_UNDER)
        P.append(loc + n * (inside + (BAG_OUT - inside) * ss(0, BAG_EASE, below)))
    fs = [tuple(re[i] for i in f) for f in fs]
    fs = [q for f in fs for q in sl.ngon_quads(f, P)]
    fs = [ml.orient(P, f, skin_smooth(sum((P[i] for i in f), Vector()) / len(f))[1]) for f in fs]
    bags.add(P, fs, [TAGS["bag"]] * len(fs))
    bag_min[s] = round(float(min(ml.skin_offsets(P, bvh))), 2)
make("MP_PocketBags", bags)
report["bag_skin_min_mm"] = bag_min
BAG_T, _ = ml.tree_any(*ml.world_mesh(made["MP_PocketBags"]))

# ====================================================================== fringe cards
FR_LEN, FR_ROWS, FR_MIN, FR_OVER_BAG = 20 * MM, 4, 2.0 * MM, 1.0 * MM
FR_BAG_R = 6 * MM          # how far the bag test reaches: a card's faces spanned 8 mm where one crossed the right bag's side [mine]
verts = shorts.verts
fringe = ml.Part()
fr_min = {}
for s in (-1, 1):
    rows = legs[s]
    ring = hem_rings[s][0]                                        # the hem's rounded edge ring
    n = len(ring)
    cols = []
    for j in range(n):
        e, above = verts[rows[-1][j]], verts[rows[-2][j]]
        down_leg = (e - above).normalized()
        d = (down_leg * 0.5 + Vector((0.0, 0.0, -1.0)) * 0.5).normalized()
        p = verts[ring[j]] + down_leg * 0.3 * MM
        col = [p.copy()]
        for k in range(FR_ROWS):
            p = p + d * (FR_LEN / FR_ROWS)
            loc, nrm = skin_smooth(p)
            dd = (p - loc).dot(nrm)
            if dd < FR_MIN:
                p = p + nrm * (FR_MIN - dd)
            hit = BAG_T.find_nearest(p, FR_BAG_R)        # the bag near this point, edges included: a card spans 5-8 mm
            if hit[0] is not None:
                bn = hit[1] if hit[1].dot(nrm) > 0 else -hit[1]
                have = (p - hit[0]).dot(bn)
                if have < FR_OVER_BAG:
                    p = p + bn * (FR_OVER_BAG - have)
            if s * p.x < G["CENTRE_GAP"]:
                p.x = s * G["CENTRE_GAP"]
            col.append(p.copy())
        cols.append(col)
    base = len(fringe.verts)
    P = [p for col in cols for p in col]
    m = FR_ROWS + 1
    fs = []
    for j in range(n):
        j1 = (j + 1) % n
        for k in range(FR_ROWS):
            f = (j * m + k, j1 * m + k, j1 * m + k + 1, j * m + k + 1)
            c = sum((P[i] for i in f), Vector()) / 4
            out = c - leg_axis(c.z, s)
            out.z = 0.0
            fs.append(ml.orient(P, f, out))
    # Settle: a card face that still cuts a bag (the vertex test misses a face spanning the bag's corner) lifts its
    # free vertices off the bag 0.3 mm at a time, along the bag's normal there.
    for r in range(30):
        t, owner = ml.tree_any(P, fs)
        bad = {owner[i] for i, _ in t.overlap(BAG_T)}
        if not bad:
            break
        for i in {i for fi in bad for i in fs[fi] if i % m}:
            loc, _ = skin_smooth(P[i])
            hit = BAG_T.find_nearest(P[i], FR_BAG_R * 2)
            nrm = (P[i] - loc).normalized()
            bn = hit[1] if hit[1].dot(nrm) > 0 else -hit[1]
            P[i] = P[i] + bn * 0.3 * MM
    report.setdefault("fringe_settle_rounds", {})[s] = r
    fringe.add(P, fs, [TAGS["fringe"]] * len(fs))
    fr_min[s] = round(float(min(ml.skin_offsets(P, bvh))), 2)
make("MP_Fringe", fringe)
report["fringe_skin_min_mm"] = fr_min

# ====================================================================== checks
meshes = {"MP_Cutoffs": ml.world_mesh(G["obj"], triangles=True)}
meshes.update({n: ml.world_mesh(o, triangles=True) for n, o in made.items()})
own, between = ml.crossings(meshes)
report["tris"] = dict(tris, MP_Cutoffs=G["tris"])
report["tris_total"] = sum(report["tris"].values())
report["crossings_self"] = {k: v for k, v in own.items() if v}
report["crossings_between"] = {" x ".join(k): v for k, v in between.items()}
tri_tree = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in meshes.items()}


def centre(V, f):
    return sum((V[k] for k in f), Vector()) / len(f)


for (a, b) in between:                                   # where they cross, for the review
    Va, Fa = meshes[a]
    report.setdefault("crossing_sites", {})[f"{a} x {b}"] = [
        [round(x, 4) for x in centre(Va, Fa[i])] for i, _ in tri_tree[a].overlap(tri_tree[b])[:4]]
for name, cnt in own.items():
    if cnt:
        Va, Fa = meshes[name]
        sets = ml.keyed(Va, Fa)
        hits = [i for i, j in tri_tree[name].overlap(tri_tree[name]) if i < j and not (sets[i] & sets[j])]
        report.setdefault("crossing_sites_self", {})[name] = [[round(x, 4) for x in centre(Va, Fa[i])] for i in hits[:8]]
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3a-cutoffs-details.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
