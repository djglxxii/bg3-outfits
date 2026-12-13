"""Tangerine Tide boots, clay pass 3 (2026-12-12): mid-calf suede boots on a block heel, for HUM_F (Body Type 1).

Pass 3 (a fresh-eyes review of pass 2): the shaft lasted, narrowest at the ankle bend and about a finger off the calf at
the top; pass 2's two ring-shaped sags replaced by two shallow diagonal creases at the front of the ankle bend and a
soft sag at the back; smooth tables (no ridges round the heel counter); an engineer toe, its top high until near the
front; 30 mm straps on smaller roller buckles, the prong from a hole in the tongue by the hinge bar to its tip on the
roller; the straps held by flat leather loops sewn to the shaft (the top strap at the back and the inner side, the
ankle strap at the back-outer) and the ankle strap by the 46 mm ring's tab, folded through the ring and pressed flat on
the boot at the inner ankle behind the zip; the zip strip lapped over the top edge and run under both straps to 2 cm
over the welt; block cleats across the tread, plain flat heel walls with square notches at the foot, a square breast.
Earlier passes' notes follow and still describe the method.

Pass 2 rebuilt the design numbers to the user's source picture (reference/source/outfit.png; proportions read against the
boot's own height, ground to shaft top = 29.5 cm, written in boots-clay.json "source_proportions"), and the pack's
profile (pack/left.png) where the source is foreshortened. Pass 1's notes below still describe the method.

Route (agreed with the user): our own recipe re-run with new numbers. A copy of tools/create_mosh_pit_boots.py (the Mosh Pit
Buckle Boots, passed in game: a boot built as its own object, a lugged slab sole, the upper as stacked oval rings, straps
made flat and worn round the boot's outer face on a plumb axis, cast buckles). What is new here, and where it comes from:
- a block heel under a flat game foot (references/footwear.md, "A heel under a flat game foot"; the Harlequin riding boots
  carried the same 35 mm rise): the body's foot stays flat and is hidden (the `feet` region); the boot's footbed rises from
  20 mm under the ball to 55 mm under the heel, the upper's lower rings sheared up at the back to meet it (faded out by
  H_FREE), the sole a 20 mm slab following that line, and a lugged block under the heel. Nothing of the leg is reshaped:
  everything below the feet region's top (z 10.6 cm) is hidden, and the shaft holds the visible leg above it.
- a buckled band round the top of the shaft and a buckled ankle strap, each continuous: its start folded round the
  buckle's centre bar, round the boot, its tongue in under the buckle's end bar, up through the frame, over the centre
  bar, through a keeper, to a square tip (as tools/create_harlequin_boots.py made its strap: start under the buckle, tongue
  up through the frame, prong through it, a keeper); square brass buckles with a centre bar and one prong;
- the ankle strap threaded through a harness ring on the inner side (under its front rim, over its back rim); the ring held
  by a tab folded round its lower rim, both ends stitched to the boot's foot below it;
- the inner zip under a thin suede strip (the zip itself is drawn in the texture later), from the shaft's top to the ankle
  strap's top edge; the top strap rides over the strip, loose.
- no tongue, no toe cap, no padded collar (a pull-on boot with a zip); the top is turned in 4 mm and lined 40 mm down.

Construction: projects/tangerine-tide/reference/pack/pieces.json (pieces boot_shaft ... boot_zip, stations boot_top,
top_strap_centre, ankle_strap_centre, harness_ring_centre, boot_zip). Numbers marked [mine] are my choices; [pieces] from
pieces.json; [pack] read from the pack's side view (pack/left.png, about 13.5 px a cm, placed by the leg's back).

Objects (collection TT_BootsItem, material TT_Boots, tags in TT_Region), each holding both boots (left built, right its
mirror): TT_BootFoot 79, TT_BootShaft 80 (turned top 81, lining 82), TT_BootSole 83 (tread 84), TT_BootHeel 85 (tread 84),
TT_BootTopStrap 86 (keeper 87), TT_BootAnkleStrap 86 (keeper 87), TT_BootBuckles 88, TT_BootRing 89, TT_BootRingTab 90,
TT_BootZipStrip 91.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots.blend --python-exit-code 1
      --python tools/create_tangerine_tide_boots.py -- [--save]
Writes projects/tangerine-tide-boots/review/boots-clay.json.
"""
import json
import math
import sys
import time
from pathlib import Path as FsPath

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = FsPath(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/tangerine-tide-boots/review"
COLL, MAT, ATTR = "TT_BootsItem", "TT_Boots", "TT_Region"
report = {}
Z = lambda h_cm: h_cm * CM - H0                                  # noqa: E731  heights above the ground (cm) to world z
ss = ml.smoothstep

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
CODE = ml.body_region_codes(body)
HIDDEN = np.abs(CODE - 150) <= 2                                   # the feet region, masked by the boots
VIS_F = [f for f in BF if not any(HIDDEN[i] for i in f)]
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], VIS_F, all_triangles=True)
_feet = np.array([tuple(BV[i]) for i in range(len(BV)) if HIDDEN[i] and BV[i].x > 0])
report["hidden_region"] = dict(name="feet", codes="150-152", top_cm=round(float(_feet[:, 2].max() + H0) * 100, 1),
                               note="the boot masks only `feet`: the shins region runs to 37.8 cm, above the 29.5 cm shaft top")

# ---- the upper: rings by nominal height h (cm) ----------------------------------------------------------------------
# [pack] and [mine]: the toe 16.2 cm in front of the body's mid line (the bare toes end at 14.6), the heel 11.3 behind
# (the bare heel 10.2); the shaft's top 12.1 deep and 10.8 wide round a calf 10.8 x 9.4 there (standing about 8 mm off);
# the ankle kept roomy as a stiff engineer shaft is (half width 4.5, the leg's 2.7), the instep running straight up
# into the shaft's front (footwear.md: no hump at the instep)
# Pass 2 [source/pack, mine where marked]: the leg at the top (29.5 cm) is x 5.40..14.77, y -11.29..-0.66; the shell
# stands 16 mm off at the sides and front and 22 at the back (12 and 18 inside the 4 mm turned-in lining); at the ankle
# (14-16 cm) half 5.55-5.65 against the leg's 2.7: a stiff, nearly straight shaft, a little wider at the top (12.6 against
# 11.2 cm across); the toe 14.4 cm ahead of the mid line (the bare toes 14.6, hidden), the toe box 6 cm high [pack: 6.0]
# Pass 3 [mine, after the fresh-eyes review]: a lasted leather shaft, narrowest at the ankle bend and flaring to the
# calf; air about 10 mm at the sides and front (11-15 at the back) from the leg's own sections (h 12.5-29.5), measured
# from the shell below the lining and from the lining above it; an engineer toe, its top line staying high (6.3-7.3 cm)
# from y 13 back to 8 and then turning down to a blunt round front; the tables smooth (pass 2's lumps at the heel
# counter came from wobbles in the low half/back values)
KEYS = dict(
    z=[3.0, 3.8, 4.6, 5.3, 5.9, 6.3, 6.6, 6.9, 7.3, 8.0, 9.0, 10.0, 11.0, 12.5, 14.0, 16.0, 20.0, 24.0, 26.0, 28.0, 29.5],
    half=[5.35, 5.45, 5.45, 5.42, 5.38, 5.32, 5.25, 5.15, 5.0, 4.75, 4.45, 4.2, 3.98, 3.8, 3.72, 3.85, 4.2, 4.85, 5.42, 5.82, 6.08],
    front=[12.25, 12.65, 12.75, 12.7, 12.55, 12.3, 11.9, 11.4, 10.6, 9.0, 7.0, 4.9, 3.0, 1.0, -0.15, -0.6, -0.6, -0.25, 0.0, 0.35, 0.74],
    back=[-11.3, -11.4, -11.45, -11.45, -11.45, -11.45, -11.44, -11.43, -11.4, -11.33, -11.2, -11.03, -10.85, -10.62, -10.52, -10.68, -11.15, -11.75, -12.15, -12.65, -13.09],
    cx=[10.5, 10.5, 10.45, 10.4, 10.35, 10.3, 10.25, 10.2, 10.15, 10.05, 9.9, 9.8, 9.72, 9.67, 9.66, 9.68, 9.77, 9.97, 10.03, 10.08, 10.09],
    wide=[3.0, 2.8, 2.4, 1.9, 1.3, 0.9, 0.5, 0.0, -0.5, -1.3, -2.3, -3.2, -3.9, -4.6, -5.2, -5.6, -5.85, -6.0, -6.07, -6.15, -6.17],
)
F = {k: ml.pchip(tuple(zip(KEYS["z"], v))) for k, v in KEYS.items() if k != "z"}
H_B, H_FREE, TOP_H = 3.0, 14.0, 29.5                               # forefoot sole top [source/pack: 30 mm]; shear fades out [mine]; rim [pieces]
SOLE_T, LUG = 3.0, 0.8                                             # cm: the sole [source ~30 mm at the ball], its square lugs [mine, deep]
HEEL_TOP = 6.0                                                     # cm: ground to the sole's top at the heel [pack 5.8, coordinator 6-6.5]
# the footbed (the sole's top) by y (cm forward of the body's mid line): flat under the ball, rising over the arch to the
# heel seat, which is flat as far forward as the longer block's breast [mine]
ZT = ml.pchip(((-20.0, HEEL_TOP), (-3.2, HEEL_TOP), (-2.0, 5.6), (0.0, 4.6), (2.2, 3.6), (4.2, 3.05), (5.2, H_B), (30.0, H_B)))
BREAST_TOP, BREAST_LOW = -3.2, -4.4                                # cm: the block's front at its top and on the ground [pack: 6.5 cm long at the ground; mine 7.2]
# the slouch [pass 3, mine]: two shallow diagonal creases at the front of the ankle bend (cm: height at the front, rise
# per radian round, mm deep) and a soft sag at the back above the heel counter; nothing runs all the way round
CREASES = ((12.4, 0.9, 1.1), (13.6, -0.7, 0.8))
BACK_SAG = (12.9, 1.3)                                             # cm, mm
NR = 96
ZS = list(np.linspace(H_B, 10.0, 25)) + list(np.linspace(10.5, 15.0, 14)) + list(np.linspace(15.5, TOP_H, 25))   # finer over the ankle bend
K_SEAM = 24                                                        # row index of h 10.0: the foot below, the shaft above
CLEAR = 6.0                                                        # mm between the boot and the visible leg [Mosh Pit's]


def ring_point(h, th):
    """A point of the upper's ring at nominal height h (cm); th 0 is the front, a quarter turn the outer side. The ring
    is sheared up where the footbed rises (toward the heel), fading out by H_FREE."""
    n = 2.2 + 0.5 * (1 - ss(9.0, 13.0, h))                       # a boxier oval at the foot (a blunt toe), eased into the shaft's
    u, v = math.sin(th), math.cos(th)
    x = F["cx"](h) + F["half"](h) * math.copysign(abs(u) ** (2 / n), u)
    yc = F["wide"](h)
    y = yc + ((F["front"](h) - yc) if v >= 0 else (yc - F["back"](h))) * math.copysign(abs(v) ** (2 / n), v)
    lift = (ZT(y) - H_B) * (1 - ss(H_B, H_FREE, h))
    return Vector((x * CM, y * CM, Z(h + lift)))


TH = [math.tau * j / NR for j in range(NR)]
rings = [[ring_point(h, th) for th in TH] for h in ZS]
cent = [sum(r, Vector()) / NR for r in rings]
hdir = lambda p, c: Vector((p.x - c.x, p.y - c.y, 0.0)).normalized()     # noqa: E731
for i, h in enumerate(ZS):
    for j, th in enumerate(TH):
        tw = math.atan2(math.sin(th), math.cos(th))                # -pi..pi, 0 the front
        s = 0.0
        for h0, rise, a in CREASES:                                 # diagonal, fading out round the sides
            s += a * math.exp(-0.5 * ((h - h0 - rise * tw) / 0.32) ** 2) * math.exp(-(tw / 0.85) ** 2)
        tb = math.atan2(math.sin(th - math.pi), math.cos(th - math.pi))
        s += BACK_SAG[1] * math.exp(-0.5 * ((h - BACK_SAG[0]) / 0.6) ** 2) * math.exp(-(tb / 0.75) ** 2)
        if s > 0.01:
            rings[i][j] = rings[i][j] - hdir(rings[i][j], cent[i]) * (s * MM)
push = np.zeros((len(ZS), NR))
for i in range(len(ZS)):
    for j in range(NR):
        p, d = rings[i][j], hdir(rings[i][j], cent[i])
        for _ in range(60):
            hit = SKIN.find_nearest(p + d * push[i, j])
            # the visible skin's nearest point only counts within reach: below the feet region's cut every point of the
            # foot rows lies 'behind' the cut edge's faces, far off, and was let out for nothing
            if hit[0] is None or hit[3] > 0.03 or (p + d * push[i, j] - hit[0]).dot(hit[1]) >= CLEAR * MM:
                break
            push[i, j] += 1.0 * MM
need = push.copy()
sm = push.copy()
for _ in range(40):
    sm = (sm + np.roll(sm, 1, 1) + np.roll(sm, -1, 1) + np.vstack([sm[:1], sm[:-1]]) + np.vstack([sm[1:], sm[-1:]])) / 5
short = float(np.max(need - sm))
reach = sm / max(float(sm.max()), 1e-9)
push = sm + short * np.clip(reach * 3.0, 0, 1)
for i in range(len(ZS)):
    for j in range(NR):
        rings[i][j] = rings[i][j] + hdir(rings[i][j], cent[i]) * push[i, j]
_iw, _jw = np.unravel_index(int(np.argmax(need)), need.shape)
report["let_out_for_the_leg_mm"] = dict(most=round(float(need.max() / MM), 1), rings=int((need.max(1) > 0).sum()),
                                        where=dict(h_cm=round(float(ZS[_iw]), 1), deg_from_front_toward_outer=round(float(np.degrees(TH[_jw])))),
                                        rows_h_cm=[round(float(ZS[i]), 1) for i in range(len(ZS)) if need[i].max() > 0])

foot, shaft = ml.Part(), ml.Part()
for i in range(len(ZS) - 1):
    part, tag = (foot, 79) if i < K_SEAM else (shaft, 80)
    for j in range(NR):
        k = (j + 1) % NR
        ob.quad(part, [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], rings[i][j] - cent[i], tag)
# the top: cut level, turned in for the suede's thickness, lined 40 mm down; the lining's lower edge is sewn to the shell
LIP, INSIDE = 4.0, 40.0                                            # mm [pieces: 2 layers, 4 mm; the top folded]
top, ctop = rings[-1], cent[-1]
rows_in = [i for i in range(len(ZS) - 1, -1, -1) if ZS[i] >= TOP_H - INSIDE / 10]
inner = [[p - hdir(p, cent[i]) * (LIP * MM) for p in rings[i]] for i in rows_in]
i_low = rows_in[-1]
seam_row = [p - hdir(p, cent[i_low]) * (0.6 * MM) for p in rings[i_low]]
for j in range(NR):
    k = (j + 1) % NR
    ob.quad(shaft, [top[j], top[k], inner[0][k], inner[0][j]], Vector((0, 0, 1)), 81)
    for r in range(len(inner) - 1):
        ob.quad(shaft, [inner[r][j], inner[r][k], inner[r + 1][k], inner[r + 1][j]], ctop - inner[r][j], 82)
    ob.quad(shaft, [inner[-1][j], inner[-1][k], seam_row[k], seam_row[j]], cent[i_low] - inner[-1][j], 82)

# ---- the sole: a 20 mm slab under the footbed, lugs cut in its side under the forefoot ---------------------------------
WELT, SIDE_OUT, GROOVE_IN, CORE_IN = 4.0, 1.0, 6.0, 6.0          # mm [mine; the welt proud of the upper, the source]
TOOTH, GAP_T = 9.0, 6.0                                            # mm along the edge [mine; square lugs, the source]
SUB = 3                                                            # the sole's edge 3 x finer than the upper's ring: square lugs [pass 2]
NS = NR * SUB
T_ = [rings[0][j // SUB].lerp(rings[0][(j // SUB + 1) % NR], (j % SUB) / SUB) - Vector((0, 0, 0.1 * MM)) for j in range(NS)]   # 0.1 mm under the upper's edge
c0 = cent[0]
out_dir = [hdir(p, c0) for p in T_]
T_ = [p - d * (0.8 * MM) for p, d in zip(T_, out_dir)]   # the welt's inner edge 0.8 mm under the upper: no slit shows through
ycm = [p.y / CM for p in T_]
zb = [ZT(y) - SOLE_T for y in ycm]                                 # cm: the sole's underside, lugs included
edge = [p + d * ((WELT + 0.8) * MM) for p, d in zip(T_, out_dir)]
side = [Vector((p.x, p.y, Z(z + LUG))) + d * (SIDE_OUT * MM) for p, d, z in zip(edge, out_dir, zb)]
zone = ["fore" if y > 2.0 else "heel" if y <= BREAST_TOP else "arch" for y in ycm]
arc_s = np.concatenate([[0.0], np.cumsum([(side[(j + 1) % NS] - side[j]).length for j in range(NS)])]) / MM
is_tooth = lambda a: (a % (TOOTH + GAP_T)) < TOOTH                  # noqa: E731
NOTCH = 0.6                                                        # cm: the rim's notches, square, 6 of the lugs' 8 mm [mine]
CLEAT_P, CLEAT_W, CLEAT_RECESS = 15.0, 9.0, 0.5                    # mm, mm, cm: block cleats across the tread [mine]
cleat = lambda y: 0.0 if ((y / MM) % CLEAT_P) < CLEAT_W else CLEAT_RECESS   # noqa: E731
B, C_ = [], []
for j in range(NS):
    p, d = side[j], out_dir[j]
    if zone[j] == "fore":                                           # square notches in the rim [pass 3]
        B.append(Vector((p.x, p.y, Z(zb[j] + (0.0 if is_tooth(arc_s[j]) else NOTCH)))))
        q = p - d * ((GROOVE_IN + CORE_IN) * MM)
        C_.append(Vector((q.x, q.y, Z(zb[j]))))
    else:
        q = p - d * (1.5 * MM)
        B.append(Vector((q.x, q.y, p.z)))
        q = p - d * (6.0 * MM)
        C_.append(Vector((q.x, q.y, p.z)))
for j in range(NS):                                                # the cleats: by each rung's mean y, so a rung stays level across
    if zone[j] == "fore":
        C_[j] = C_[j] + Vector((0, 0, cleat((C_[j].y + C_[(NS - j) % NS].y) / 2) * CM))
sole = ml.Part()
for j in range(NS):
    k = (j + 1) % NS
    ob.quad(sole, [T_[j], T_[k], edge[k], edge[j]], Vector((0, 0, 1)), 83)                  # the welt
    ob.quad(sole, [edge[j], edge[k], side[k], side[j]], out_dir[j], 83)                       # the slab's side
    tg = 84 if zone[j] == "fore" or zone[k] == "fore" else 83
    ob.quad(sole, [side[j], side[k], B[k], B[j]], out_dir[j] - Vector((0, 0, 0.5)), tg)      # the lugs (or a chamfer)
    ob.quad(sole, [B[j], B[k], C_[k], C_[j]], Vector((0, 0, -1)), tg)


def ladder(part, ring, want, tag):
    """Close a ring's underside by rungs across it: point j pairs with NS - j (the same y before the let-out)."""
    for j in range(NS // 2):
        a, b, c, d = ring[j], ring[j + 1], ring[NS - j - 1], ring[(NS - j) % NS]
        pts = [a, b, c] if j == 0 else [a, b, d] if j == NS // 2 - 1 else [a, b, c, d]
        ob.quad(part, pts, want, tag)


ladder(sole, C_, Vector((0, 0, -1)), 84)
report["sole_cm"] = dict(length=round((max(p.y for p in side) - min(p.y for p in side)) / CM, 1),
                         width=round((max(p.x for p in side) - min(p.x for p in side)) / CM, 1),
                         thickness_forefoot=SOLE_T, lugs=LUG, top_at_ball=H_B, top_at_heel=HEEL_TOP)

# ---- the block heel: the sole's outline behind the breast, straight down to the ground, lugged underneath -------------
jb = min(j for j in range(NS) if zone[j] == "heel")                # the first heel point (inner side of the pairs: j, NS - j)
assert zone[NS - jb] == "heel" and all(zone[j] == "heel" for j in range(jb, NS - jb + 1))
chain = list(range(jb, NS - jb + 1))
y_back = min(p.y for p in side)
heel_cx = c0.x
K_LOW = (y_back - BREAST_LOW * CM) / (y_back - side[jb].y)         # the breast leans back to BREAST_LOW at the ground


def heel_ring(z_world, k_y, k_x, inset=0.0, tooth=False):
    out = {}
    for j in chain:
        p = side[j]
        q = Vector((heel_cx + (p.x - heel_cx) * k_x, y_back + (p.y - y_back) * k_y, z_world)) - out_dir[j] * (inset * MM)
        out[j] = q
    return out


L0 = heel_ring(Z(HEEL_TOP - SOLE_T + LUG) - 0.1 * MM, 1.0, 1.0)
L1 = heel_ring(Z(LUG), 1.0, 1.0)                                    # pass 3: plain vertical walls, the breast square
_arc_h = np.concatenate([[0.0], np.cumsum([(L1[chain[n + 1]] - L1[chain[n]]).length for n in range(len(chain) - 1)])]) / MM
L2, L3 = {}, {}
for n, j in enumerate(chain):
    p = Vector((L1[j].x, L1[j].y, 0.0))
    front_end = n <= 2 * SUB or n >= len(chain) - 1 - 2 * SUB     # whole lugs at the breast's corners
    L2[j] = Vector((p.x, p.y, Z(0.0 if (is_tooth(_arc_h[n]) or front_end) else NOTCH)))
    q = p - out_dir[j] * ((GROOVE_IN + CORE_IN) * MM)
    L3[j] = Vector((q.x, q.y, Z(0.0)))
y_breast = min(L2[chain[0]].y, L2[chain[-1]].y)
_xs = [L2[j].x for j in chain]
_hx, _hy = (max(_xs) - min(_xs)) / 2, (y_breast - y_back) / 2
_cxh, _cyh = (max(_xs) + min(_xs)) / 2, (y_breast + y_back) / 2
_k = (GROOVE_IN + CORE_IN) * MM
for j in chain:                                                     # the underside's inner edge: the outline scaled in, 12 mm all round,
    L3[j] = Vector((_cxh + (L2[j].x - _cxh) * (1 - _k / _hx), _cyh + (L2[j].y - _cyh) * (1 - _k / _hy), L3[j].z))   # the breast included
for n, j in enumerate(chain):
    jj = chain[-1 - n]
    L3[j] = L3[j] + Vector((0, 0, cleat((L3[j].y + L3[jj].y) / 2) * CM))
heel = ml.Part()
levels = [L0, L1, L2, L3]
for a, b in zip(levels, levels[1:]):
    for n in range(len(chain) - 1):
        j, k = chain[n], chain[n + 1]
        ob.quad(heel, [a[j], a[k], b[k], b[j]], out_dir[j] - Vector((0, 0, 0.3 if b is L3 else 0.0)), 85 if b is L1 else 84)
    j, k = chain[0], chain[-1]                                      # the breast (the block's front face)
    ob.quad(heel, [a[j], a[k], b[k], b[j]], Vector((0, 1, 0)), 85 if b is L1 else 84)
for lev, want in ((L0, Vector((0, 0, 1))), (L3, Vector((0, 0, -1)))):  # its hidden top, glued under the sole; its underside
    for n in range(len(chain) // 2):
        j, k = chain[n], chain[n + 1]
        jj, kk = chain[-1 - n], chain[-2 - n]
        pts = [lev[j], lev[k], lev[kk], lev[jj]] if k != kk else [lev[j], lev[k], lev[jj]]
        ob.quad(heel, pts, want, 85 if lev is L0 else 84)
report["heel_cm"] = dict(block_height=round((L0[chain[0]].z - Z(0.0)) / CM, 2),
                         breast_y_top=round(side[jb].y / CM, 1), breast_y_ground=round(L2[chain[0]].y / CM, 1),
                         back_y=round(y_back / CM, 1))

# ---- the zip strip on the inner side ---------------------------------------------------------------------------------
up_outer = ml.Part()
up_outer.extend(foot)
up_outer.extend(shaft)
BOOT = BVHTree.FromPolygons([tuple(v) for v in up_outer.verts], [f for f, t in zip(up_outer.faces, up_outer.tags) if t in (79, 80)])
_c = Vector((F["cx"](20.0) * CM, (F["front"](20.0) + F["back"](20.0)) / 2 * CM, 0.0))      # the shaft's plumb axis
W_S, T_S, G_S = 30.0, 3.0, 0.3                                      # mm: strap width [pass 3: 30, the source read 29-38], thickness [pieces], gap off the boot [mine]
TOP_C = 24.0                                                        # cm: the top strap's middle [source: 5.5 cm below the rim; pieces 25.2]
ANKLE_MID, ANKLE_TILT = 15.5, 0.5                                   # cm: the ankle strap's middle, 16.0 at the back to 15.0 at the front [source]
hc_ankle = lambda ph: ANKLE_MID - ANKLE_TILT * math.cos(ph)         # noqa: E731  ph 0 the front
STRIP_W, STRIP_T = 15.0, 2.0                                        # mm [pieces]
d_in = Vector((-1.0, 0.0, 0.0))                                     # her left boot's inner side
STRIP_LOW = ZT(_c.y / CM) + 2.0                                     # cm: 2 cm over the welt [coordinator, pass 3]
LAP_IN = 5.0                                                        # mm the strip's lap reaches down inside the lining [mine]
Z_TOP = Z(TOP_H)
zs_strip = list(np.arange(STRIP_LOW, TOP_H - 0.1, 0.25)) + [TOP_H - 0.1]
s_top, s_bot = [], []
paths = []
for kk, k in enumerate(np.linspace(-STRIP_W / 2, STRIP_W / 2, 5)):
    o = Vector((_c.x, _c.y + k * MM, Z(TOP_H - 0.05))) + d_in * 0.2
    P0 = BOOT.ray_cast(o, -d_in, 0.25)[0]
    P0 = Vector((P0.x, P0.y, Z_TOP))
    cu = []                                                         # the strip's middle line: (mm out from the shell's top edge, mm above the top)
    for zc in zs_strip:
        o = Vector((_c.x, _c.y + k * MM, Z(zc))) + d_in * 0.2
        h_ = BOOT.ray_cast(o, -d_in, 0.25)[0]
        assert h_ is not None
        cu.append(((h_ - P0).dot(d_in) / MM + 0.35 + STRIP_T / 2, (h_.z - Z_TOP) / MM))
    rr = 0.35 + STRIP_T / 2                                          # over the top edge, along the 4 mm turned top, down inside
    cu += [(rr * math.cos(a_), rr * math.sin(a_)) for a_ in np.radians(np.linspace(0, 90, 6))]
    cu += [(-LIP * u_, rr) for u_ in np.linspace(0.25, 0.75, 3)]
    cu += [(-LIP + rr * math.cos(a_), rr * math.sin(a_)) for a_ in np.radians(np.linspace(90, 180, 6))]
    cu += [(-LIP - rr - 0.7 * u_, -LAP_IN * u_) for u_ in np.linspace(0.25, 1.0, 4)]   # the lining narrows downward
    C2 = np.array(cu)
    t2 = np.gradient(C2, axis=0)
    t2 /= np.linalg.norm(t2, axis=1, keepdims=True)
    nr = np.stack([t2[:, 1], -t2[:, 0]], 1)                         # the right-hand normal: away from the shell
    h2 = STRIP_T / 2 - (0.5 if kk in (0, 4) else 0.0)
    w = lambda u_, z_: P0 + d_in * (u_ * MM) + Vector((0, 0, z_ * MM))   # noqa: E731
    paths.append(([w(*(c_ + n_ * h2)) for c_, n_ in zip(C2, nr)], [w(*(c_ - n_ * STRIP_T / 2)) for c_, n_ in zip(C2, nr)]))
s_top = [[paths[k][0][r] for k in range(5)] for r in range(len(paths[0][0]))]
s_bot = [[paths[k][1][r] for k in range(5)] for r in range(len(paths[0][0]))]
zipstrip = ob.slab(s_top, s_bot, 91, 91)
zipstrip.extend(ob.slab(s_bot, s_top, 91, 91, walls=""))
report["zip_strip"] = dict(width_mm=STRIP_W, thick_mm=STRIP_T, from_cm=round(STRIP_LOW, 2), to_cm=TOP_H, lapped_over_the_top_and_down_inside_mm=LAP_IN, under_both_straps=True)

# ---- straps, roller buckles, the harness ring and its tab: made in a strap's own frame, worn round the boot -----------
# Pass 2's buckle: a rectangular wire frame [source: one opening, about 44 x 32 mm], its hinge bar at x 0 inside the
# strap's folded start (the start skived to 1.5 mm where it folds, as a leather worker does, so the stack stays under
# about 9 mm), a roller on the far bar; the tongue in UNDER the roller, up through the frame, the prong through it, over
# the folded start, through a keeper, ending 20 mm past it [coordinator: a short way past]
SHAFT = ob.Limb(BOOT, [Vector((_c.x, _c.y, Z(h))) for h in (29.0, 8.0)])
PHI_B = math.radians(75.0)                                          # the buckles: the outer side, a little forward [mine]
GAP = 0.15                                                          # mm between touching parts [mine]
T_C = 1.2                                                           # mm: the skived start [mine]
ZC0 = G_S + T_S / 2                                                 # the strap's middle where it lies on the boot
ZCC = G_S + T_C / 2                                                 # the skived start's bottom layer
BK_ACROSS, BK_ALONG, BK_ROD = 38.0, 27.0, 1.1                       # mm: frame outside across the strap and along it [pass 3: in proportion to 30 mm], wire radius [mine]
ROLL_R = 1.6                                                        # mm: the roller [mine]
FOLD_R = BK_ROD + GAP + T_C / 2
BAR_Z = ZCC + FOLD_R                                                # the hinge bar's middle over the boot
X_ROLL = -(BK_ALONG - 2 * BK_ROD)                                   # the roller bar's middle, mm
ROLL_Z = ZC0 + T_S / 2 + GAP + ROLL_R                               # the roller sits on the tongue
Y_SIDE = BK_ACROSS / 2 - BK_ROD
KEEP_X, KEEP_W, KEEP_T = 26.0, 8.0, 1.5                             # mm: keeper centre past the hinge, width [pieces], thick [mine]
TIP_X = KEEP_X + KEEP_W / 2 + 20.0                                  # the tongue's square tip, 20 mm past the keeper
TOP_FOLD = BAR_Z + FOLD_R + T_C / 2                                 # the fold's top face
Z_ON_START = ZCC + T_C + GAP + T_C / 2                              # the fold's upper layer lying on the lower
# the tongue's middle over the boot by x (mm) about the hinge bar: on the boot under the roller, up through the frame,
# over the fold, down onto the start, through the keeper
Z_TOP_T = TOP_FOLD + GAP + T_S / 2
Z_ON_T = Z_ON_START + T_C / 2 + GAP + T_S / 2
TONGUE = ml.pchip(((-48.0, ZC0), (X_ROLL - ROLL_R - 1.0, ZC0), (X_ROLL + ROLL_R + 1.5, ZC0 + 0.5), (-17.0, 3.7), (-11.0, Z_TOP_T - 1.6),
                   (-5.0, Z_TOP_T - 0.25), (0.0, Z_TOP_T), (3.0, Z_TOP_T - 0.35), (6.5, Z_ON_T + 0.4), (9.5, Z_ON_T),
                   (14.0, Z_ON_T), (22.0, ZC0 + T_S + GAP), (TIP_X + 5, ZC0 + T_S + GAP)))
FOLD = ml.pchip(((0.0, BAR_Z + FOLD_R), (2.0, BAR_Z + FOLD_R - 0.1), (4.5, Z_ON_START + 0.7), (7.0, Z_ON_START), (12.0, Z_ON_START)))
FOLD_TIP = 12.0
SKIVE = (14.0, 20.0)                                                # mm: the start's thickness rises from 1.5 to 3 here


def start_z(x):
    return ZCC + (ZC0 - ZCC) * ss(*SKIVE, x)


def start_t(x):
    return T_C + (T_S - T_C) * ss(*SKIVE, x)


def strap_line(L, bump):
    """The strap's middle line in its own (x along the path, z out from the boot) plane, mm, with its thickness at each
    point: from the folded start's tip round the hinge bar, round the boot (bump(x): extra lift, the zip strip or the
    harness ring), to the tongue's tip."""
    pts = [(x, FOLD(x), T_C) for x in np.linspace(FOLD_TIP, 0.5, 12)]
    pts += [(FOLD_R * math.cos(a), BAR_Z + FOLD_R * math.sin(a), T_C) for a in np.radians(np.linspace(90, 270, 19))]
    xs = sorted(set(np.round(np.concatenate([np.arange(0.5, 24.0, 1.5), np.arange(24.0, L - 50.0, 4.0),
                                             np.arange(L - 50.0, L + 30.0, 1.5), np.arange(L + 30.0, L + TIP_X - 0.01, 3.0), [L + TIP_X]]), 4)))
    for x in xs:
        if x >= L - 48.0:
            pts.append((x, TONGUE(x - L) + bump(x), T_S))
        else:
            pts.append((x, start_z(x) + bump(x), start_t(x)))
    return pts


def ribbon(line, wear, width, thick, tag, ease=0.4):
    """A strap of `width` (mm) along a middle line in its own plane, its thickness per point (or `thick`), worn by
    wear(x, y, z) (mm in, world out)."""
    P = np.array([(p[0], p[1]) for p in line], float)
    TK = [p[2] if len(p) > 2 else thick for p in line]
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    ks = np.linspace(-width / 2, width / 2, 5)
    up, dn = [], []
    for (x, z), (nx, nz), tk in zip(P, n, TK):
        ru, rd = [], []
        for kk, y in enumerate(ks):
            h = tk / 2 - (min(ease, tk / 4) if kk in (0, 4) else 0.0)
            ru.append(wear(x + nx * h, y, z + nz * h))
            rd.append(wear(x - nx * h, y, z - nz * h))
        up.append(ru)
        dn.append(rd)
    part = ob.slab(up, dn, tag, tag)
    part.extend(ob.slab(dn, up, tag, tag, walls=""))
    return part


def keeper(wear, x0, tag):
    """A fixed suede loop over the tongue where it lies on the strap's start, its sides down past the start's edges."""
    yi, yo = W_S / 2 + 0.5, W_S / 2 + 0.5 + KEEP_T
    zi = ZC0 + T_S / 2 + GAP + T_S + GAP                             # over the tongue
    path_o = [(-yo, 1.0), (-yo, zi + KEEP_T), (yo, zi + KEEP_T), (yo, 1.0)]
    path_i = [(-yi, 1.0), (-yi, zi), (yi, zi), (yi, 1.0)]

    def fine(pp):
        out = [pp[0]]
        for (a0, b0), (a1, b1) in zip(pp, pp[1:]):
            m = 8 if abs(a1 - a0) > 1 else 2
            out += [(a0 + (a1 - a0) * s, b0 + (b1 - b0) * s) for s in np.linspace(0, 1, m + 1)[1:]]
        return out
    po, pi = fine(path_o), fine(path_i)
    top_, bot_ = [], []
    for (ya, za), (yb, zb_) in zip(po, pi):
        top_.append([wear(x, ya, za) for x in np.linspace(x0 - KEEP_W / 2, x0 + KEEP_W / 2, 4)])
        bot_.append([wear(x, yb, zb_) for x in np.linspace(x0 - KEEP_W / 2, x0 + KEEP_W / 2, 4)])
    part = ob.slab(top_, bot_, tag, tag)
    part.extend(ob.slab(bot_, top_, tag, tag, walls=""))
    return part


def tube(line, radius, sides, wear, tag, caps=True, closed=False):
    """A round rod along a line of (x, y, z) mm points (radius per point or one), worn; capped, or closed into a loop."""
    P = np.array(line, float)
    if closed:
        t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    rings_ = []
    for i, (p, d) in enumerate(zip(P, t)):
        ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
        a = np.cross(d, ref)
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        r = radius[i] if hasattr(radius, "__len__") else radius
        rings_.append([wear(*(p + r * (math.cos(s) * a + math.sin(s) * b))) for s in np.linspace(0, math.tau, sides, endpoint=False)])
    part = ml.Part()
    m_ = len(rings_)
    for i in range(m_ if closed else m_ - 1):
        i2 = (i + 1) % m_
        cc = (wear(*P[i]) + wear(*P[i2])) / 2
        for k in range(sides):
            m = (k + 1) % sides
            ob.quad(part, [rings_[i][k], rings_[i2][k], rings_[i2][m], rings_[i][m]], (rings_[i][k] + rings_[i2][m]) / 2 - cc, tag)
    if caps and not closed:
        for ring_, p, sgn in ((rings_[0], P[0], -1), (rings_[-1], P[-1], 1)):
            cc = wear(*p)
            want = (wear(*(P[-1])) - wear(*(P[0]))) * sgn
            for k in range(sides):
                ob.quad(part, [cc, ring_[k], ring_[(k + 1) % sides]], want, tag)
    return part


def frame_z(x):
    """The frame's wire middle height by x: the hinge bar in the fold, the roller bar on the tongue (a straight tilt)."""
    return BAR_Z + (ROLL_Z - BAR_Z) * (x / X_ROLL)


def buckle(wear, seed):
    """A rectangular wire roller buckle [source]: the frame a rounded rectangle of wire, its hinge bar (x 0) inside the
    strap's folded start, a roller on the far bar over the tongue, and a prong from where it comes up out of the tongue
    (its hole is painted) to its tip resting on the roller."""
    rc = 3.0                                                        # mm: corner radius [mine]
    xa, xb = X_ROLL, 0.0
    # walk the rectangle: right side (+y) from the hinge to the roller, the roller bar, left side back, the hinge bar
    def arc(cx_, cy_, a0, a1, n=5):
        return [(cx_ + rc * math.cos(a), cy_ + rc * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
    pts2 = []
    pts2 += [(x, Y_SIDE) for x in np.linspace(xb - rc, xa + rc, 9)][:-1]
    pts2 += arc(xa + rc, Y_SIDE - rc, 90, 180)[:-1]
    pts2 += [(xa, y) for y in np.linspace(Y_SIDE - rc, -Y_SIDE + rc, 13)][:-1]
    pts2 += arc(xa + rc, -Y_SIDE + rc, 180, 270)[:-1]
    pts2 += [(x, -Y_SIDE) for x in np.linspace(xa + rc, xb - rc, 9)][:-1]
    pts2 += arc(xb - rc, -Y_SIDE + rc, 270, 360)[:-1]
    pts2 += [(xb, y) for y in np.linspace(-Y_SIDE + rc, Y_SIDE - rc, 13)][:-1]
    pts2 += arc(xb - rc, Y_SIDE - rc, 0, 90)[:-1]
    loop = [(x, y, frame_z(x)) for x, y in pts2]
    ry = Y_SIDE - rc - 0.6
    # the roller: the far bar's wire thickened over its straight run (a sleeve turning on it, made as one surface)
    rad = [BK_ROD + (ROLL_R - BK_ROD) * (ss(ry + 0.6, ry - 0.6, abs(y)) if abs(x - X_ROLL) < 0.01 else 0.0) for x, y, z in loop]
    loop = [(x, y, z + (r - BK_ROD) * 0.0) for (x, y, z), r in zip(loop, rad)]
    part = tube(loop, rad, 10, wear, 88, closed=True)
    # the prong [pass 3]: hinged on the bar the strap folds round (inside the fold, not made), up through the tongue at a
    # hole near the hinge (where it comes out of the strap's surface), lying across the frame to its tip on the roller
    PR = 0.6
    x_hole = -5.0                                                    # the hole: just inside the hinge bar, the tongue over the fold [mine]
    tip = (X_ROLL - 0.3, ROLL_Z + ROLL_R + PR + 0.05)
    z_hole = TONGUE(x_hole) + T_S / 2 + PR + 0.05
    line = []
    for s_ in np.linspace(0, 1, 14):
        x = x_hole + (tip[0] - x_hole) * s_
        z = z_hole + (tip[1] - z_hole) * s_
        line.append((x, 0.0, max(z, TONGUE(x) + T_S / 2 + PR + GAP)))
    part.extend(tube(line, list(np.linspace(PR, 0.5, 14)), 8, wear, 88))
    return part


def wear_on(path, x0=0.0):
    """(x along the path, y UP across it, z out from the boot), mm, to the world. The path's own 'across' runs down the
    boot, so y is turned over here. A strap is stiff across its width but cannot cut into the boot: where the boot's face
    stands out past the strap's straight line across (the instep running into the shaft, the heel counter), the strap is
    let out there; pass 2 lets the whole width out as a straight line across (it tilts, it does not bend: pass 1's
    point-by-point let-out flared the ankle strap's lower edge at the instep)."""
    ys = np.linspace(-W_S / 2 - 1.0, W_S / 2 + 1.0, 7)
    cache = {}

    def lift_line(x):
        """The raised line across, smoothed along the strap [pass 3]: sampled every 2 mm, each sample the mean of its
        neighbours over 8 mm, linear between (the raw per-point fit jumps as its highest sample changes, which bent
        the ring's and tab's rims by different amounts)."""
        g = math.floor(x / 2.0)
        (s0, i0), (s1, i1) = smooth_at(g), smooth_at(g + 1)
        t = x / 2.0 - g
        return s0 + (s1 - s0) * t, i0 + (i1 - i0) * t

    scache = {}

    def smooth_at(g):
        if g not in scache:
            vals = [raw_line(2.0 * (g + k)) for k in (-2, -1, 0, 1, 2)]
            sa = sum(v[0] for v in vals) / 5                          # the mean slope; the line raised to clear every neighbour's
            scache[g] = (sa, max(v[1] + abs(v[0] - sa) * (W_S / 2 + 1.0) for v in vals))
        return scache[g]

    def raw_line(x):
        key = round(x, 2)
        if key not in cache:
            c, ac, o = path.at((x0 + x) * MM)
            d = []
            for y in ys:
                q0 = c - ac * (y * MM)
                hit = BOOT.ray_cast(q0 + o * 0.03, -o, 0.06)[0]
                d.append(max(0.0, (hit - q0).dot(o)) / MM if hit is not None else 0.0)
            d = np.array(d)
            b = np.polyfit(ys, d, 1)                                 # a straight line across, raised over every sample
            k = float(np.max(d - np.polyval(b, ys)))
            cache[key] = (float(b[0]), float(b[1]) + max(k, 0.0))
        return cache[key]

    def f(x, y, z):
        c, ac, o = path.at((x0 + x) * MM)
        q0 = c - ac * (y * MM)
        s, i0 = lift_line(x)
        return q0 + o * ((z + max(0.0, s * y + i0)) * MM)
    return f


def bump_profile(ctrl):
    f = ml.pchip(ctrl)
    lo, hi = ctrl[0][0], ctrl[-1][0]
    return lambda x: f(x) if lo <= x <= hi else 0.0


def x_facing(path, d):
    """Where along the path (mm) the boot faces direction d."""
    i = max(range(len(path.c)), key=lambda i: path.out[i].dot(d))
    return float(path.arc[i] / MM)


# the harness ring [mine, sized to the 35 mm strap; the source's ring about 1.5 straps across]: a flat-section ring,
# 54 outside, 44 inside, its rim 5 wide and 3 thick, bent to the boot as the strap is; it tilts so the strap passes over
# its back rim (lifted about 4 mm) and under its front rim; a 1.5 mm tab 10 wide folded round its lower rim holds it
RR, RW, RT, RC = 20.5, 2.5, 1.25, 1.0                               # mm: 46 outside, 36 inside [pass 3, in proportion to the 30 mm strap]


def rrect(hw, hh, r, n):
    """A rounded rectangle's outline (half width hw, half height hh, corner radius r), counter-clockwise from (hw, 0)."""
    out = []
    for cx_, cy_, a0 in ((hw - r, hh - r, 0), (-(hw - r), hh - r, 90), (-(hw - r), -(hh - r), 180), (hw - r, -(hh - r), 270)):
        out += [(cx_ + r * math.cos(a), cy_ + r * math.sin(a)) for a in np.radians(np.linspace(a0, a0 + 90, n + 1))]
    return out


def half_loop(hw, hh, r, n=5):
    """The inner half of a rounded rectangle (dr <= 0), from its bottom middle (0, -hh) round to its top middle (0, hh)."""
    out = [(0.0, -hh), (-(hw - r), -hh)]
    out += [(-(hw - r) + r * math.cos(a), -(hh - r) + r * math.sin(a)) for a in np.radians(np.linspace(270, 180, n + 1))[1:]]
    out += [(-hw, hh - r)]
    out += [(-(hw - r) + r * math.cos(a), (hh - r) + r * math.sin(a)) for a in np.radians(np.linspace(180, 90, n + 1))[1:]]
    out += [(0.0, hh)]
    return out
TAB_W, TAB_T = 10.0, 1.2                                            # mm [mine; pieces 18 wide: the fold must clear the strap's edge]
TAB_OFF = 0.35 + TAB_T / 2                                          # the tab's fold round the rim: its middle line off the rim's section
TAB_ZMIN = G_S + TAB_T + TAB_OFF + RT - TAB_T / 2 + 0.0             # the ring's lowest middle height over the tab's row ends
# the least tilt that lets the strap pass under the front rim (its top 0.15 mm under the rim at the strap's edges) with
# the rim's lowest point at the tab (x -TAB_W/2) at TAB_ZMIN: the least lift over the back rim [solved]
X_IN = math.sqrt((RR - RW) ** 2 - (W_S / 2) ** 2)                   # where the strap's edges cross the rim's inner edge
B_R = (G_S + T_S + GAP + RT - TAB_ZMIN) / (X_IN + TAB_W / 2)
A_R = TAB_ZMIN + TAB_W / 2 * B_R
ring_z = lambda x: A_R + B_R * x                                    # noqa: E731
OVER = ring_z(-X_IN) + RT + GAP + T_S / 2 - ZC0                     # the strap's lift over the back rim

LOOP_W, LOOP_T = 10.0, 1.5                                          # mm [mine]


def shaft_loop(wear, x0, lift):
    """A flat leather loop over the strap, its two legs down past the strap's edges onto the shaft, sewn there."""
    yi, yo = W_S / 2 + 0.5, W_S / 2 + 0.5 + LOOP_T
    zi = ZC0 + lift + T_S / 2 + GAP
    path_o = [(-yo, 0.35), (-yo, zi + LOOP_T), (yo, zi + LOOP_T), (yo, 0.35)]
    path_i = [(-yi, 0.35), (-yi, zi), (yi, zi), (yi, 0.35)]

    def fine(pp):
        out = [pp[0]]
        for (a0, b0), (a1, b1) in zip(pp, pp[1:]):
            m = 8 if abs(a1 - a0) > 1 else 2
            out += [(a0 + (a1 - a0) * s_, b0 + (b1 - b0) * s_) for s_ in np.linspace(0, 1, m + 1)[1:]]
        return out
    top_, bot_ = [], []
    for (ya, za), (yb, zb_) in zip(fine(path_o), fine(path_i)):
        top_.append([wear(x, ya, za) for x in np.linspace(x0 - LOOP_W / 2, x0 + LOOP_W / 2, 4)])
        bot_.append([wear(x, yb, zb_) for x in np.linspace(x0 - LOOP_W / 2, x0 + LOOP_W / 2, 4)])
    part = ob.slab(top_, bot_, 92, 92)
    part.extend(ob.slab(bot_, top_, 92, 92, walls=""))
    return part


class SmoothAcross:
    """A strap path whose 'across' direction is averaged over 12 mm along it [pass 3]: the tilted ankle path's own
    across direction twists by up to 4 degrees in 2 mm near the buckle (it follows the narrower ankle's sampling), which
    shears the strap's edges into its folded start."""

    def __init__(self, path, win=6.0, n=7):
        self.p, self.win, self.n = path, win, n
        self.length, self.arc, self.c, self.out = path.length, path.arc, path.c, path.out
        self._cache = {}

    def at(self, s):
        key = round(s / MM, 3)
        if key not in self._cache:
            c, ac, o = self.p.at(s)
            acc = Vector()
            for d in np.linspace(-self.win, self.win, self.n):
                acc += self.p.at(s + d * MM)[1]
            acc = acc - o * acc.dot(o)
            self._cache[key] = (c, acc.normalized(), o)
        return self._cache[key]


straps = {}
buckles, ring_part, tab_part, loops_part = ml.Part(), ml.Part(), ml.Part(), ml.Part()
info = {}
for name in ("top", "ankle"):
    if name == "top":
        s_fix = SHAFT.s_at_z(Z(TOP_C))
        path = ob.Path(SHAFT, lambda ph, s_fix=s_fix: s_fix, phi0=PHI_B, per_turn=360)
        hz = TOP_C
    else:
        path = SmoothAcross(ob.Path(SHAFT, lambda ph: SHAFT.s_at_z(Z(hc_ankle(ph))), phi0=PHI_B, per_turn=360))
        hz = hc_ankle(math.radians(270))
    L = path.length / MM
    _zm = BOOT.ray_cast(Vector((_c.x, _c.y, Z(hz))) + d_in * 0.2, -d_in, 0.25)[0]
    x_zip = float(path.arc[min(range(len(path.c)), key=lambda i: (path.c[i] - _zm).length)] / MM)
    wear = wear_on(path)
    if name == "top":                                               # over the zip strip, loose [pieces]
        lift = STRIP_T + 0.2 + 0.2 - G_S
        a, b = STRIP_W / 2 + 3.0, STRIP_W / 2 + 11.0
        bump = bump_profile(((x_zip - b, 0.0), (x_zip - a, lift), (x_zip + a, lift), (x_zip + b, 0.0)))
    else:                                                           # through the harness ring: over its back rim, under its front
        x_r = x_zip - STRIP_W / 2 - RR - RW - 12.0                   # pass 3: the inner ankle behind the zip [pieces.json]; ahead of it the instep
                                                                    # bulges 9 mm under the ring's lower rim
        lift = STRIP_T + 0.2 + 0.2 - G_S
        a, b = STRIP_W / 2 + 3.0, STRIP_W / 2 + 11.0
        bz = bump_profile(((x_zip - b, 0.0), (x_zip - a, lift), (x_zip + a, lift), (x_zip + b, 0.0)))   # over the zip strip too
        br = bump_profile(((x_r - RR - RW - 12.0, 0.0), (x_r - RR - RW - 1.5, OVER - 0.9), (x_r - RR, OVER), (x_r - X_IN, OVER),
                           (x_r - X_IN + 5.0, OVER * 0.72), (x_r + 3.0, OVER * 0.22), (x_r + X_IN - 2.0, 0.0)))
        bump = lambda x, bz=bz, br=br: max(bz(x), br(x))            # noqa: E731
        rwear0 = wear_on(path, x_r)
        # below the strap's edge the boot's face (the instep curving out) stands past the strap's straight line across:
        # the ring and its tab are let out there together, by height alone (so the two stay clear of each other)
        _ys = np.linspace(-RR - 22.0, -W_S / 2, 30)
        _need = []
        for yy in _ys:
            m = 0.0
            for xx in np.linspace(-RR - RW, RR + RW, 15):
                o_ = path.at((x_r + xx) * MM)[2]
                q_ = rwear0(xx, yy, 0.0)
                h_ = BOOT.ray_cast(q_ + o_ * 0.03, -o_, 0.06)[0]
                if h_ is not None:
                    m = max(m, (h_ - q_).dot(o_) / MM)
            _need.append(m)
        _need = np.array(_need)
        _env = np.array([max(n_ - 0.35 * abs(y_ - yy) for n_, y_ in zip(_need, _ys)) for yy in _ys])
        _env = np.maximum(_env, 0.0) * np.array([ss(-W_S / 2 - 1.5, -W_S / 2 - 5.0, yy) for yy in _ys])
        e_lift = lambda y: float(np.interp(y, _ys, _env))           # noqa: E731

        def rwear(x, y, z, x_r=x_r, path=path):
            return rwear0(x, y, z) + path.at((x_r + x) * MM)[2] * (e_lift(y) * MM)
        tor = ml.Part()
        NU = 60
        NV = len(rrect(RW, RT, RC, 2))

        us = np.linspace(0, math.tau, NU, endpoint=False)
        SEC = rrect(RW, RT, RC, 2)                                  # the rim's flat section, a rounded rectangle
        grid, cen = [], []
        for u in us:
            row = []
            for dr, dz in SEC:
                x, y = (RR + dr) * math.cos(u), (RR + dr) * math.sin(u)
                row.append(rwear(x, y, ring_z(RR * math.cos(u)) + dz))
            grid.append(row)
            cen.append(rwear(RR * math.cos(u), RR * math.sin(u), ring_z(RR * math.cos(u))))
        for a_ in range(NU):
            b_ = (a_ + 1) % NU
            for c_ in range(NV):
                d_ = (c_ + 1) % NV
                ob.quad(tor, [grid[a_][c_], grid[b_][c_], grid[b_][d_], grid[a_][d_]], grid[a_][c_] - cen[a_], 89)
        ring_part.extend(tor)
        TAB_LOW = -RR - 20.0                                        # stitched flat below the ring, 20 mm [mine]

        def drape(x, y, z, x_r=x_r, path=path):
            """Below the ring the tab is stitched flat to the boot's own face: from y -RR - 4 down it follows the face both
            ways."""
            o = path.at((x_r + x) * MM)[2]
            q0 = rwear(x, y, 0.0)                                   # worn as the ring is round it,
            hit = BOOT.ray_cast(q0 + o * 0.03, -o, 0.06)[0]
            d = (hit - q0).dot(o) if hit is not None else 0.0
            f = ss(-RR - 4.0, -RR - 17.0, y)                       # pressed onto the face, eased over 13 mm
            a = rwear(x, y, z)
            return a.lerp(hit + o * (z * MM), f) if hit is not None else a   # and on the face below
        lines = []
        z_lo = G_S + TAB_T / 2
        z_hi = z_lo + TAB_T + GAP
        for x in np.linspace(-TAB_W / 2, TAB_W / 2, 7):
            yc = -math.sqrt(RR * RR - x * x)
            zc = ring_z(x)
            off = TAB_OFF                                           # the loop's middle: the rim's section offset outward
            ay, az = RW + off, RT + off
            seg = [(y, z_lo) for y in np.linspace(TAB_LOW, yc - 4.0, 16)]
            seg += [(yc - 2.0, (z_lo + zc - az) / 2), (yc - 0.6, zc - az)]
            seg += [(yc - dr, zc + dz) for dr, dz in half_loop(ay, az, RC + off)][1:]
            rc2 = RC + off                                          # on over the rim's outer corner, then down
            seg += [(yc + (ay - rc2) + rc2 * math.cos(a), zc + (az - rc2) + rc2 * math.sin(a)) for a in np.radians(np.linspace(90, 0, 6))[1:]][:0]
            seg += [(yc - (ay - rc2) - rc2 * math.sin(a), zc + (az - rc2) + rc2 * math.cos(a)) for a in np.radians(np.linspace(0, 90, 6))[1:]]
            seg += [(yc - ay - 1.5, zc + az - rc2 - 1.2), (yc - ay - 4.5, z_hi + 0.5), (yc - ay - 7.0, z_hi)]
            seg += [(y, z_hi) for y in np.linspace(yc - ay - 9.0, TAB_LOW + 3.0, 12)]
            lines.append((x, seg))
        cnt = 64
        rs = []
        for x, seg in lines:
            S = np.array(seg)
            dd = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
            u = np.linspace(0, dd[-1], cnt)
            rs.append((x, np.stack([np.interp(u, dd, S[:, 0]), np.interp(u, dd, S[:, 1])], 1)))
        up, dn = [], []
        for i in range(cnt):
            ru, rd = [], []
            for x, S in rs:
                t = S[min(i + 1, cnt - 1)] - S[max(i - 1, 0)]
                t /= np.linalg.norm(t)
                n2 = np.array([-t[1], t[0]])
                h = TAB_T / 2
                ru.append(drape(x, S[i, 0] + n2[0] * h, S[i, 1] + n2[1] * h))
                rd.append(drape(x, S[i, 0] - n2[0] * h, S[i, 1] - n2[1] * h))
            up.append(ru)
            dn.append(rd)
        tab = ob.slab(up, dn, 90, 90)
        tab.extend(ob.slab(dn, up, 90, 90, walls=""))
        tab_part.extend(tab)
        _o = path.at(x_r * MM)[2]
        info["ring"] = dict(x_from_buckle_mm=round(x_r, 1), mm_ahead_of_zip=round(x_r - x_zip, 1),
                            faces_deg_from_front_toward_outer=round(math.degrees(math.atan2(_o.x, _o.y)), 1),
                            outer_mm=2 * (RR + RW), inner_mm=2 * (RR - RW), rim_width_mm=2 * RW, rim_thick_mm=2 * RT,
                            tilt_mm_per_mm=B_R, strap_lift_over_back_rim_mm=round(OVER, 2))
        info["ring_centre_world"] = list(rwear(0.0, 0.0, ring_z(0.0)))
        info["tab_world"] = list(rwear(0.0, -RR - 10.0, z_lo))
    line = strap_line(L, bump)
    st = ribbon(line, wear, W_S, T_S, 86)
    st.extend(keeper(wear, L + KEEP_X, 87))
    # the strap held to the shaft [pass 3, mine]: flat leather loops sewn to the shaft, the strap through them (their
    # stitching painted): the top strap at the back and on the inner side behind the zip, the ankle strap at the back
    x_back = x_facing(path, Vector((0.0, -1.0, 0.0)))
    loop_xs = [x_back, x_zip - STRIP_W / 2 - 22.0] if name == "top" else [x_back - 16.0]   # the ankle's a little toward the outer side, clear of the ring
    for xl in loop_xs:
        loops_part.extend(shaft_loop(wear, xl, bump(xl)))
    info.setdefault("shaft_loops_world", []).extend(list(wear(xl, 0.0, 0.0)) for xl in loop_xs)
    straps[name] = st
    buckles.extend(buckle(wear, seed=3 if name == "top" else 7))
    info[name] = dict(height_cm=(TOP_C if name == "top" else dict(front=hc_ankle(0.0), back=hc_ankle(math.pi), inner=hz)),
                      round_boot_mm=round(L, 1), strap_length_mm=round(L + TIP_X + FOLD_TIP + math.pi * FOLD_R, 1),
                      zip_at_mm=round(x_zip, 1), buckle_world=list(wear(0.0, 0.0, BAR_Z)), frame_mid_world=list(wear(X_ROLL / 2, 0.0, BAR_Z)),
                      out_world=list(path.at(0.0)[2]),
                      zip_world=list(wear(x_zip, 0.0, 0.0)))
report["straps"] = info

# ---- paint guides: the U seams of the side panels below the ankle strap [source; drawn in the texture later] ----------
guides = []
for side_deg in (45.0, -45.0):                                      # front-outer and front-inner quarters [source]
    pts = []
    top_h = ANKLE_MID - ANKLE_TILT * math.cos(math.radians(side_deg)) - W_S / 20 - 0.3
    half_deg, bot_h = 17.0, 8.0                                      # [mine]
    curve = [(side_deg - half_deg, h) for h in np.linspace(top_h, bot_h + 1.6, 8)]
    curve += [(side_deg - half_deg * math.cos(a), bot_h + 1.6 - 1.6 * math.sin(a)) for a in np.radians(np.linspace(0, 180, 13))[1:-1]]
    curve += [(side_deg + half_deg, h) for h in np.linspace(bot_h + 1.6, top_h, 8)]
    for deg, h in curve:
        ph = math.radians(deg)
        d = Vector((math.sin(ph), math.cos(ph), 0.0))
        o = Vector((F["cx"](h) * CM, F["wide"](h) * CM, Z(h))) + d * 0.25
        hit = BOOT.ray_cast(o, -d, 0.3)[0]
        if hit is not None:
            pts.append([round(c, 5) for c in hit])
    guides.append(dict(name="side panel U seam", quarter="front-outer" if side_deg > 0 else "front-inner", points_left_boot=pts))
report["paint_guides"] = guides

# ---- objects: the left boot, then the same mirrored ----------------------------------------------------------------
PIECES = (("TT_BootFoot", foot, None), ("TT_BootShaft", shaft, None), ("TT_BootSole", sole, 50), ("TT_BootHeel", heel, 50),
          ("TT_BootTopStrap", straps["top"], 60), ("TT_BootAnkleStrap", straps["ankle"], 60), ("TT_BootBuckles", buckles, 50),
          ("TT_BootRing", ring_part, None), ("TT_BootRingTab", tab_part, 60), ("TT_BootZipStrip", zipstrip, 60),
          ("TT_BootStrapLoops", loops_part, 60))
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
made, tris = {}, {}
def tri_split(part):
    """Split the quads of a hard solid into two triangles each, here, so the left boot and its mirror are split alike: left
    to the exporter, a twisted quad on the heel's breast split one way on the left and the other on the right (3 crossings)."""
    faces, tags = [], []
    for f, t in zip(part.faces, part.tags):
        if len(f) == 4:
            faces += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
            tags += [t, t]
        else:
            faces.append(f)
            tags.append(t)
    part.faces, part.tags = faces, tags


for name, part, sharp in PIECES:
    ob.weld(part)
    if name in ("TT_BootSole", "TT_BootHeel"):
        tri_split(part)
    both = ml.Part()
    both.extend(part)
    both.extend(part.mirrored())
    ob.weld(both)
    ml.tidy(both)
    o, n = ml.make_object(name, both, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
    made[name], tris[name] = both, n
report["tris"] = tris
report["tris_total"] = sum(tris.values())
report["mosh_pit_tris_total"] = 30968 + 2074 + 10112 + 11904

# ---- checks ---------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
vis_tree = SKIN
report["crossings_with_visible_body"] = {n: len(BVHTree.FromPolygons(V, Fc, all_triangles=True).overlap(vis_tree)) for n, (V, Fc) in meshes.items()}
hid_tree = BVHTree.FromPolygons([tuple(v) for v in BV], [f for f in BF if all(HIDDEN[i] for i in f)], all_triangles=True)
report["crossings_with_hidden_feet_info"] = {n: len(BVHTree.FromPolygons(V, Fc, all_triangles=True).overlap(hid_tree)) for n, (V, Fc) in meshes.items()}


def open_edges(V, faces):
    cnt = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    return [k for k, c in cnt.items() if c == 1]


trees = {n: BVHTree.FromPolygons(*meshes[n], all_triangles=True) for n in made}
raw = {}
_shell = {n: BVHTree.FromPolygons([tuple(v) for v in made[n].verts], [f for f, t in zip(made[n].faces, made[n].tags) if t in (79, 80)])
          for n in ("TT_BootShaft",)}
for n in made:
    V, Fp = ml.world_mesh(bpy.data.objects[n], False)
    edges_ = open_edges(V, [tuple(f) for f in Fp])
    loose = own_shell = 0
    for a, b in edges_:
        m = (V[a] + V[b]) / 2
        near = min(((m - trees[o].find_nearest(m)[0]).length for o in made if o != n), default=1.0)
        if near > 1.0 * MM:
            if n in _shell and (m - _shell[n].find_nearest(m)[0]).length <= 1.0 * MM:
                own_shell += 1
            else:
                loose += 1
    raw[n] = dict(open_edges=len(edges_), sewn_to_its_own_shell=own_shell, not_against_anything=loose)
report["open_edges"] = raw

# the shaft's top: height, and the gap from its inner face (turned-in lip) to the calf all round, by side
top_in = [p - hdir(p, ctop) * (LIP * MM) for p in top]
gaps = []
for p in top_in:
    hit = SKIN.find_nearest(p)
    gaps.append((p - hit[0]).length / MM)
gaps = np.array(gaps)
sect = {}
for nm_, lo, hi in (("front", 330, 30), ("outer", 60, 120), ("back", 150, 210), ("inner", 240, 300)):
    a_ = np.degrees(TH) % 360
    s_ = (a_ >= lo) & (a_ < hi) if lo < hi else (a_ >= lo) | (a_ < hi)
    sect[nm_] = [round(float(gaps[s_].min()), 1), round(float(gaps[s_].max()), 1)]
report["shaft_top"] = dict(height_cm=round((max(p.z for p in top) + H0) / CM, 2), inner_gap_to_leg_mm=[round(float(gaps.min()), 1), round(float(gaps.max()), 1)],
                           by_side_mm=sect, opening_cm=dict(across=round((max(p.x for p in top) - min(p.x for p in top)) / CM, 1),
                                                           front_to_back=round((max(p.y for p in top) - min(p.y for p in top)) / CM, 1)))
# the upper's nearest approach to the visible leg, and the footbed
_up = [v for v in made["TT_BootShaft"].verts + made["TT_BootFoot"].verts if v.x > 0]
_cl = [(v - SKIN.find_nearest(v)[0]).length / MM for v in _up if SKIN.find_nearest(v)[0] is not None]
report["upper_nearest_visible_skin_mm"] = round(min(_cl), 1)
report["heel_as_built_cm"] = dict(sole_top_at_heel=round(max(p.z for p in T_ if p.y < BREAST_TOP * CM) / CM + H0 / CM, 2),
                                  sole_top_at_ball=round(min(p.z for p in T_ if p.y > 4 * CM) / CM + H0 / CM, 2),
                                  sole_slab_mm=round((SOLE_T - LUG) * 10, 1), lugs_mm=LUG * 10,
                                  block_with_lugs_mm=round((HEEL_TOP - SOLE_T + LUG) * 10, 1),
                                  lowest_z_above_ground_mm=round((min(v.z for v in made["TT_BootHeel"].verts + made["TT_BootSole"].verts) - Z(0)) / MM, 2))


# straps: clearance to the shaft (their faces nearest the boot), thickness, widths
def nearest_mm(part, tree, sel=lambda v: True):
    d = [(v - tree.find_nearest(v)[0]).length / MM for v in part.verts if v.x > 0 and sel(v)]
    return round(min(d), 2), round(float(np.median(d)), 2)


report["strap_to_shaft_mm_min_median"] = {n: nearest_mm(made[n], BOOT) for n in ("TT_BootTopStrap", "TT_BootAnkleStrap", "TT_BootZipStrip", "TT_BootRingTab")}
_rv = np.array([tuple(v) for v in made["TT_BootRing"].verts if v.x > 0])
_bk = np.array([tuple(v) for v in made["TT_BootBuckles"].verts if v.x > 0])
def stack_mm(centre, radius=0.035):
    """How far the buckle, strap and keeper stand off the boot within `radius` (m) of a point: the deepest vertex."""
    c = Vector(centre)
    best = 0.0
    for n in ("TT_BootBuckles", "TT_BootTopStrap", "TT_BootAnkleStrap", "TT_BootRing"):
        for v in made[n].verts:
            if v.x > 0 and (v - c).length < radius:
                best = max(best, (v - BOOT.find_nearest(v)[0]).length / MM)
    return round(best, 2)


_ring_c = Vector(info["ring_centre_world"])
_ank = [v for v in made["TT_BootAnkleStrap"].verts if v.x > 0 and (v - _ring_c).length < 0.03]
report["hardware_mm"] = dict(ring_outer_measured=round(float(np.max(np.linalg.norm(_rv - _rv.mean(0), axis=1)) * 2 / MM), 1),
                             ring_stands_off_boot_max=round(max((Vector(tuple(v)) - BOOT.find_nearest(Vector(tuple(v)))[0]).length for v in _rv) / MM, 2),
                             ankle_strap_near_ring_off_boot_max=round(max((v - BOOT.find_nearest(v)[0]).length for v in _ank) / MM, 2),
                             strap_top_off_boot_where_flat=G_S + T_S,
                             buckle=dict(frame_across=BK_ACROSS, frame_along=BK_ALONG, wire_d=2 * BK_ROD, roller_d=2 * ROLL_R,
                                         start_skived_to=T_C),
                             buckle_stack_off_boot=dict(top=stack_mm(info["top"]["buckle_world"]), ankle=stack_mm(info["ankle"]["buckle_world"])),
                             strap=dict(width=W_S, thick=T_S, keeper_w=KEEP_W, keeper_t=KEEP_T, tip_past_keeper=TIP_X - KEEP_X - KEEP_W / 2),
                             tab=dict(width=TAB_W, thick=TAB_T), zip_strip=dict(width=STRIP_W, thick=STRIP_T))


def mirror_diff(n):
    V = [v for v in made[n].verts]
    L_ = [v for v in V if v.x > 1e-6]
    R_ = [v for v in V if v.x < -1e-6]
    kd = KDTree(len(R_))
    for i, v in enumerate(R_):
        kd.insert(v, i)
    kd.balance()
    return round(max(kd.find(Vector((-v.x, v.y, v.z)))[2] for v in L_) / MM, 4), len(L_), len(R_)


report["mirror_diff_mm_left_right_counts"] = {n: mirror_diff(n) for n in made}
# the source's proportions (pass 2), read against the boot's own height (ground to shaft top = 29.5 cm): the user's source
# (reference/source/outfit.png, her right boot about three-quarter front, her left nearly frontal, both foreshortened by
# a camera above) and, for what only a profile shows, the pack's side view (pack/left.png, 13.9 px a cm); pass 1 and pass 2
# measured on the built mesh the same way (shaft sections at 29 and 15 cm, the toe box 3 cm behind the tip)
report["source_proportions"] = {
    "shaft_across_top_cm": dict(source=11.6, how="rim 1.24 x the leg in the frontal view", pack_depth=12.2, pass1=11.4, pass2=12.6, pass3=12.0),
    "shaft_across_ankle_cm": dict(source="narrower than the top (lasted)", pack_depth=11.9, pass1=9.0, pass2=11.2, pass3="7.5 across x 10.2 deep at 15 cm"),
    "air_inside_top_mm": dict(source="about 10 at the sides and back", coordinator="pass 3: 8-12, a little more at the back", pass1=[3.6, 16.7], pass2=[10.5, 21.9], pass3="see shaft_top"),
    "strap_width_mm": dict(source=[29, 38], pack=[26, 29], coordinator=30, pass1=25, pass2=35, pass3=W_S),
    "sole_at_ball_mm": dict(source=[29, 33], pack=31, pass1=20, pass2=30, pass3=SOLE_T * 10),
    "heel_ground_to_sole_top_mm": dict(source="not readable: her heel is lifted mid-stride", pack=58, pieces=55, pass1=55, pass2=60, pass3=HEEL_TOP * 10),
    "sole_length_cm": dict(pack=24.3, pass1=27.8, pass2=25.9, pass3=report["sole_cm"]["length"]),
    "foot_ahead_of_shaft_front_cm": dict(pack=12.3, pass1=15.5, pass2=12.9, pass3=13.4),
    "toe_box_height_cm_3cm_behind_tip": dict(pack=6.0, coordinator="pass 3: a tall blunt engineer box", pass1=7.4, pass2=6.1, pass3=7.6),
    "top_strap_centre_cm": dict(source=[23.5, 25.5], pack=27.2, pieces=25.2, pass1=25.2, pass2=24.0, pass3=TOP_C),
    "ankle_strap_centre_cm": dict(source=[14.6, 17.1], pack=17.3, pieces=12.0, pass1=12.0, pass2=dict(front=15.0, back=16.0), pass3=dict(front=15.0, back=16.0)),
    "buckle_mm": dict(source="about 42-45 tall, one opening", pass1="34 square, centre bar", pass2="44 x 32 wire roller", pass3=f"{BK_ACROSS:.0f} x {BK_ALONG:.0f} wire roller"),
    "ring": dict(source="about 1.5 strap widths across, front-inner quarter", pieces="inner ankle, tab 20 mm behind the zip's line", pass1="40 outside, inner side",
                 pass2="54 outside, front-inner", pass3="46 outside, inner side behind the zip (the instep bulges 9 mm under a front-inner ring)"),
}
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "boots-clay.json").write_text(json.dumps(report, indent=1, default=lambda v: [round(x, 5) for x in v]) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
