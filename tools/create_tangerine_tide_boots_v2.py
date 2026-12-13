"""Tangerine Tide boots v2, clay 1 (2026-12-12): mid-calf boots for HUM_F (Body Type 1), our own mesh, sized and built to
the structure of a measured example.

Route (the user, 2026-12-12): the Phantom of Ruins boot (HUM_F_Phan_Boots, by Obscen1ty) has the right size and sole for
us; "we do not want to outright copy their work. use it for study and craft our own". tools/study_tangerine_tide_phan_boots.py
measured it as an object (projects/tangerine-tide-boots/review/phan-study.json, numbers only); nothing of its vertices,
UVs or weights is used here. The tables below are those measurements smoothed and fitted by hand [example], or my own
choices [mine]. The generator is our own pass-3 method (tools/create_tangerine_tide_boots.py: the upper as stacked
superellipse rings let out 6 mm from the visible leg, a top turned in and lined, a swept sole); what changed:
- proportions from the example: a 27 cm boot (its lining collar top 27.06, shaft 26.39), the shaft narrowest at 16-17 cm
  and flaring to the top (11.4 cm across there), a tall round toe box with a flat top at 10.2 cm and a long low vamp;
- the example's sole: a lugged platform, no separate block heel: the welt's top 52 mm over the ground at the ball and
  68 at the heel, deep lugs all round (its ten ~40 mm wedge lugs; ours square, [mine]), the underside rising to the toe;
- the ground at z 0 (modelling.md: footwear's lowest point at z 0; pass 3 stood on the body's sole at -6.8 mm);
- no laces: a closed front; the source's U seams on the side panels and an inner-side zip are paint guides (no geometry;
  a closed shaft 31-33 cm round at the ankle cannot pass a heel);
- the straps after section 4 of the brief: the roller buckle's prong pivots on the hinge bar (its eye in a slot of the
  folded chape) and passes through a hole in the tail to rest on the roller; a closed keeper hugging the tail and the
  chape, its bottom run sewn between the chape's layers; flat loops with rounded corners whose feet lie on the shaft; a
  3 mm flat ring on a folded tab at the front-inner ankle.
Not skinned yet (next stage).

Objects (collection TT_BootsItem, material TT_Boots, tags in TT_Region), both boots in each (left built, right its mirror):
TT_BootUpper: foot 79, shaft 80 (turned top 81, lining 82), TT_BootSole 83 (lugs and tread 84), TT_BootTopStrap 86,
TT_BootAnkleStrap 86, TT_BootKeepers 87, TT_BootBuckles 88 (prongs 93), TT_BootRing 89, TT_BootRingTab 90,
TT_BootStrapLoops 92.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots.blend --python-exit-code 1
      --python tools/create_tangerine_tide_boots_v2.py -- [--save]
Opens the pass-3 workbench for its body, armature and scene, removes its TT_Boot* objects, builds, and with --save writes
reference/game/workbench/tangerine-tide-boots-v2.blend (save as: the pass-3 file is never written).
Writes projects/tangerine-tide-boots/review/boots-v2-clay.json.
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
RING_DEG = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("ring=")), 45.0))   # where the ring faces, degrees from the front toward the inner side [mine]
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0
REVIEW = ROOT / "projects/tangerine-tide-boots/review"
OUT_BLEND = ROOT / "reference/game/workbench/tangerine-tide-boots-v2.blend"
STUDY = json.loads((REVIEW / "phan-study.json").read_text(encoding="utf-8"))
COLL, MAT, ATTR = "TT_BootsItem", "TT_Boots", "TT_Region"
report = {}
Z = lambda h_cm: h_cm * CM - H0                                  # noqa: E731  heights above the ground (cm) to world z
ss = ml.smoothstep
for _o in [o for o in bpy.data.objects if o.name.startswith("TT_Boot")]:    # pass 3's boots: not ours to keep in v2
    bpy.data.objects.remove(_o, do_unlink=True)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
CODE = ml.body_region_codes(body)
HIDDEN = np.abs(CODE - 150) <= 2                                   # the feet region, masked by the boots
VIS_F = [f for f in BF if not any(HIDDEN[i] for i in f)]
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], VIS_F, all_triangles=True)
_feet = np.array([tuple(BV[i]) for i in range(len(BV)) if HIDDEN[i] and BV[i].x > 0])
report["hidden_region"] = dict(name="feet", codes="150-152", top_cm=round(float(_feet[:, 2].max() + H0) * 100, 1),
                               note="the boot masks only `feet` (as the example does): the shins region runs to 37.8 cm, above the 27 cm top")

# ---- the upper: rings by nominal height h (cm) ----------------------------------------------------------------------
# [example] phan-study.json rings_upper_outer (the taut section of shaft + inner boot every cm) and the top line along
# the foot's middle, smoothed by hand, at the example's heights (its welt top 5.24 cm at the ball). Clay 2 (the user: this
# shaft and toe, a lower sole and a block heel as the source's): the foot rows move down with the sole (2.24 cm) and the
# shaft rows stay where they are on the leg; between 11.2 and 14 cm (the example's) the instep is stretched to join them
KEYS_EX = dict(
    z=[5.24, 6.2, 7.2, 8.2, 9.0, 9.6, 10.0, 10.3, 10.7, 11.2, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0],
    half=[4.78, 4.82, 4.84, 4.86, 4.88, 4.89, 4.90, 4.90, 4.89, 4.86, 4.79, 4.64, 4.49, 4.38, 4.32, 4.35, 4.43, 4.55, 4.69, 4.83, 4.98, 5.15, 5.34, 5.53, 5.71, 5.80],
    front=[15.15, 15.35, 15.25, 14.85, 14.15, 13.25, 12.1, 10.45, 7.7, 5.95, 4.35, 3.7, 3.15, 2.4, 1.72, 1.17, 0.82, 0.52, 0.32, 0.1, -0.05, 0.0, 0.1, 0.15, 0.1, 0.05],
    back=[-12.5, -12.55, -12.55, -12.5, -12.42, -12.33, -12.25, -12.18, -12.07, -11.92, -11.6, -11.15, -10.9, -10.7, -10.56, -10.5, -10.47, -10.48, -10.54, -10.67, -10.87, -11.18, -11.55, -11.9, -12.2, -12.35],
    cx=[10.3, 10.3, 10.3, 10.32, 10.34, 10.36, 10.38, 10.38, 10.36, 10.32, 10.22, 10.13, 10.12, 10.18, 10.26, 10.31, 10.31, 10.3, 10.29, 10.28, 10.28, 10.25, 10.21, 10.17, 10.14, 10.13],
    wide=[2.0, 2.0, 2.0, 2.0, 1.6, 0.9, 0.2, -0.6, -1.7, -2.9, -4.0, -4.2, -4.3, -4.6, -4.85, -5.2, -5.4, -5.5, -5.6, -5.7, -5.8, -6.1, -6.3, -6.4, -6.5, -6.6],
)
H_B = 3.0                                                          # cm: sole top at the ball [source 29-33 mm]
EX_B, J0, J1 = 5.24, 11.2, 14.0                                    # cm: the example's welt top at the ball; the instep's stretch, example heights
KF = 0.68                                                          # the foot rows' heights over the sole, scaled [mine: the toe box's top 6.2 cm, the
                                                                   # source's proportion about 6.0 over a 3 cm sole (boots-clay.json); the reviewer: not bulbous]


J0 = 10.0                                                          # clay 3: the blend starts over the toe box's top (the example's 10 cm)


def h_new(z):
    """The example's height (cm) to ours: the foot rows down onto the lower sole and a little flatter, the shaft rows
    where they are on the leg, blended between by a smootherstep [clay 3]. Clay 2's map was straight pieces meeting at
    corners (11.2 and 14 cm): every profile turned abruptly there, which drew the throat's shelf at the front of the
    instep and the band pinching the heel counter just above the sole (found by the columns' radii, pass 3)."""
    foot_ = H_B + (z - EX_B) * KF
    t = min(max((z - J0) / (J1 - J0), 0.0), 1.0)
    w = t * t * t * (t * (6 * t - 15) + 10)
    return foot_ * (1 - w) + z * w


# clay 3: the back kept straight down to the welt (the example's tucked in 1.5 mm over its last 1 cm; under our bulging
# counter and over the welt's lip that read as a groove pinching the back just above the sole [coordinator])
KEYS = dict(KEYS_EX, z=[h_new(z) for z in KEYS_EX["z"]])
F = {k: ml.pchip(tuple(zip(KEYS["z"], v))) for k, v in KEYS.items() if k != "z"}
# the sole and heel [pass 3's design, which passed review; the source's proportions, boots-clay.json source_proportions]
HEEL_TOP, TOP_H = 6.0, 27.0                                        # cm: sole top at the heel [pack 5.8, pass 3 6.0]; the rim
H_FREE = 12.0                                                      # cm: the footbed's rise sheared out of the rings by here [mine; footwear.md: over about 9 cm]
SOLE_T, LUG = 3.0, 0.75                                            # cm: the sole at the ball, lugs included [source]; the lugs [clay 3: bolder, coordinator ~7 mm]
# the footbed (the sole's top) by y (cm forward of the body's mid line): flat under the ball, rising over the arch to the
# heel seat, flat as far forward as the block's breast [pass 3's curve, the breast moved to this longer foot]
BREAST_TOP = -4.2                                                  # cm: the heel block's front [mine: 0.28 of the sole's length, coordinator 0.27-0.29]
ZT0 = ml.pchip(((-20.0, HEEL_TOP), (BREAST_TOP, HEEL_TOP), (-3.2, 5.65), (-1.0, 4.65), (1.4, 3.65), (3.6, 3.07), (4.8, H_B), (30.0, H_B)))
# clay 3: a toe spring, the sole's front rising 6 mm [mine; coordinator 5-8] from behind the ball to the tip
TOE_SPRING, Y_SPR0, Y_TIP = 0.6, 8.0, 15.6                        # cm


def SPRING(y):
    return TOE_SPRING * min(max((y - Y_SPR0) / (Y_TIP - Y_SPR0), 0.0), 1.0) ** 2


def ZT(y):
    return float(ZT0(y)) + SPRING(y)


# clay 3: the plan cut to a last [coordinator]: a waist under the arch, narrowed more on the inner side, and the toe set
# toward the inner side, so the inner edge runs straighter and the outer one curves; it fades out up the ankle [mine]
WAIST_IN, WAIST_OUT, Y_WAIST, S_WAIST = 0.24, 0.10, -0.8, 3.0      # share of the half-width; cm
TOE_IN, Y_BALL = 0.8, 5.0                                          # cm
NR = 84
CLEAR = 6.0                                                        # mm between the boot and the visible leg [Mosh Pit's]


def ring_point(h, th):
    """A point of the upper's ring at nominal height h (cm); th 0 is the front, a quarter turn the outer side. The ring
    is sheared up where the footbed rises (toward the heel), fading out by H_FREE, and at the toe by the spring."""
    u, v = math.sin(th), math.cos(th)
    lo = 1 - ss(7.0, 11.5, h)
    n = 2.2 - 0.2 * lo if v >= 0 else 2.2                         # clay 3: a round toe (the source's) and a round heel cup
    cx = F["cx"](h)
    x = cx + F["half"](h) * math.copysign(abs(u) ** (2 / n), u)
    yc = F["wide"](h)
    y = yc + ((F["front"](h) - yc) if v >= 0 else (yc - F["back"](h))) * math.copysign(abs(v) ** (2 / n), v)
    wpl = 1 - ss(8.0, 12.0, h)
    if wpl > 0:
        # the waist is the sole's (and the welt's): the upper flares out from it over the arch within 2.5 cm, as a lasted
        # upper does [clay 3: carried up to the ankle it pressed the inner side in under the ankle bone]
        side_ = 0.5 + 0.5 * math.tanh((x - cx) / 0.6)              # 0 inner, 1 outer, smooth across the middle line
        waist = (WAIST_IN + (WAIST_OUT - WAIST_IN) * side_) * math.exp(-((y - Y_WAIST) / S_WAIST) ** 2) * (1 - ss(H_B, H_B + 2.5, h))
        x = cx + (x - cx) * (1 - waist) - TOE_IN * wpl * ss(Y_BALL, Y_TIP, y)
    lift = (float(ZT0(y)) - H_B) * (1 - ss(H_B, H_FREE, h)) + SPRING(y) * (1 - ss(H_B, 7.5, h))
    return Vector((x * CM, y * CM, Z(h + lift)))


# the rows: about 3 mm apart on the toe box, 2 mm over the vamp and the throat, 4 mm round the ankle, 7 on the shaft,
# the spacing changing gradually (clay 3: a sudden change of spacing showed as a line round the toe box) [mine]
_SP = ml.pchip(((H_B, 3.1), (5.0, 3.0), (6.2, 2.0), (10.0, 2.0), (11.4, 3.6), (15.2, 3.9), (17.0, 6.4), (TOP_H, 6.8)))
_hh = np.linspace(H_B, TOP_H, 4001)
_s = np.concatenate([[0.0], np.cumsum(np.diff(_hh) / np.array([float(_SP(h)) for h in _hh[:-1]]) * 10)])
ZS = list(np.interp(np.linspace(0, _s[-1], 62), _s, _hh))
K_SEAM = next(i for i, h in enumerate(ZS) if h >= 10.5)            # the foot's tags below, the shaft's above (one piece now)


TH = [math.tau * j / NR for j in range(NR)]
rings = [[ring_point(h, th) for th in TH] for h in ZS]
# clay 3: the foot faired (Taubin's smoothing: shrink-free) up to the ankle [mine]: the rings are cut from the example's
# outlines, and where the vamp's front recedes fast the forefoot's side wall stood straight up to the toe box's top and
# turned onto it in one row (a crease along the side, 20 degrees in a row against 12 round it), and the heel counter's
# bump turned in over two rows (the band across its back) [found by the bend between neighbouring faces, pass 3]
_FW = np.array([0.0] + [1 - ss(9.5, 12.5, h) for h in ZS[1:]])
for _ in range(60):
    for lam in (0.5, -0.53):
        new_ = [list(r) for r in rings]
        for i in range(1, len(ZS) - 1):
            if _FW[i] <= 0:
                continue
            for j in range(NR):
                avg = (rings[i - 1][j] + rings[i + 1][j] + rings[i][j - 1] + rings[i][(j + 1) % NR]) / 4
                new_[i][j] = rings[i][j] + (avg - rings[i][j]) * (lam * _FW[i])
        rings = new_
cent = [sum(r, Vector()) / NR for r in rings]
hdir = lambda p, c: Vector((p.x - c.x, p.y - c.y, 0.0)).normalized()     # noqa: E731


def smooth(a):
    return (a + np.roll(a, 1, 1) + np.roll(a, -1, 1) + np.vstack([a[:1], a[:-1]]) + np.vstack([a[1:], a[-1:]])) / 5


# clay 3 [the coordinator: "rubber wellington" a third time]: the cause, measured (boots-v2-clay.json
# lining_gap_to_leg_by_height_mm): our lining already sat closer to the leg than the example's at every height but the
# back at 20-24 cm, and the example's own shaft stands well clear of the leg; the source's shaft, in its front view, is
# only about 6 mm a side wider than the leg at the top (92-97 px over 81-85 px, about 0.95 mm a px). So the shaft above
# the ankle is taken in to the leg: the outer face SHAFT_OFF from the leg along the ring's own direction, the most a
# smooth field allows (never closer), fading in over 15-18 cm so the ankle's taper is kept [mine]
SHAFT_OFF = 8.0                                                     # mm: outer face to leg; the lining 4 mm off it [mine]
want_in = np.zeros((len(ZS), NR))
for i, h in enumerate(ZS):
    w_ = ss(15.0, 18.0, h)
    if w_ <= 0:
        continue
    for j in range(NR):
        p, d = rings[i][j], hdir(rings[i][j], cent[i])
        hit = SKIN.ray_cast(p, -d, 0.1)
        if hit[0] is not None:
            want_in[i, j] = max(0.0, hit[3] - SHAFT_OFF * MM) * w_
pull = want_in.copy()
for _ in range(400):
    pull = np.minimum(smooth(pull), want_in)
for _ in range(8):
    pull = smooth(pull)
for i in range(len(ZS)):
    for j in range(NR):
        rings[i][j] = rings[i][j] - hdir(rings[i][j], cent[i]) * pull[i, j]
cent = [sum(r, Vector()) / NR for r in rings]
report["shaft_taken_in_mm"] = dict(most=round(float(pull.max() / MM), 1), mean_above_18cm=round(float(pull[[i for i, h in enumerate(ZS) if h >= 18]].mean() / MM), 1),
                                   outer_face_to_leg_target=SHAFT_OFF)
# clay 2: no creases or sag (the reviewer read them as lumps and a kink; the straps cover the ankle bend anyway); clay 3:
# still smooth: the suede's slouch and the creases at the ankle bend are left to the painted texture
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
            push[i, j] += 0.5 * MM
need = push.copy()
sm = need.copy()                                                    # clay 2: the smallest smooth let-out over what is needed
for _ in range(300):                                                # (clay 1's single blur left broad lumps on the back)
    sm = np.maximum(smooth(sm), need)
for _ in range(25):
    sm = smooth(sm)
short = float(np.max(need - sm))
reach = sm / max(float(sm.max()), 1e-9)
push = sm + short * np.clip(reach * 3.0, 0, 1)
for i in range(len(ZS)):
    for j in range(NR):
        rings[i][j] = rings[i][j] + hdir(rings[i][j], cent[i]) * push[i, j] * (0.0 if "noletout" in ARGS else 1.0)
# clay 3: the let-out over the inner ankle (up to 4 mm below 6.5 cm) ended in a crease along its top row; the foot is
# faired again after it, lightly (Taubin, 20 rounds) [mine]
for _ in range(20):
    for lam in (0.5, -0.53):
        new_ = [list(r) for r in rings]
        for i in range(1, len(ZS) - 1):
            if _FW[i] <= 0:
                continue
            for j in range(NR):
                avg = (rings[i - 1][j] + rings[i + 1][j] + rings[i][j - 1] + rings[i][(j + 1) % NR]) / 4
                new_[i][j] = rings[i][j] + (avg - rings[i][j]) * (lam * _FW[i])
        rings = new_
if "debug" in ARGS:
    print("DBG need", [(i, round(ZS[i], 2), int(np.argmax(need[i])), round(float(need[i].max() / MM), 1), round(float(push[i].max() / MM), 1)) for i in range(len(ZS)) if need[i].max() > 0])
    for jb in range(NR // 2 - 21, NR // 2 + 1, 3):
        rr = [((rings[i][jb].to_2d() - Vector((0.103, -0.08))).length * 1000, rings[i][jb].z * 1000) for i in range(0, 24)]
        print("DBG col", jb, round(360 * jb / NR), " ".join("%.1f@%.0f" % t for t in rr))
if "debug" in ARGS:
    def _qn(i, j):
        a_, b_, c_, d_ = rings[i][j], rings[i][(j + 1) % NR], rings[i + 1][(j + 1) % NR], rings[i + 1][j]
        return (c_ - a_).cross(d_ - b_).normalized()
    _NQ = [[_qn(i, j) for j in range(NR)] for i in range(len(ZS) - 1)]
    _bend_r = np.array([[math.degrees(_NQ[i - 1][j].angle(_NQ[i][j], 0.0)) for j in range(NR)] for i in range(1, len(ZS) - 1)])
    _bend_c = np.array([[math.degrees(_NQ[i][j - 1].angle(_NQ[i][j], 0.0)) for j in range(NR)] for i in range(len(ZS) - 1)])
    for nm_, B_, off in (("rowbend", _bend_r, 1), ("colbend", _bend_c, 0)):
        ex_ = B_ - (np.roll(B_, 1, 0) + np.roll(B_, -1, 0) + np.roll(B_, 1, 1) + np.roll(B_, -1, 1)) / 4
        ex_[0, :] = ex_[-1, :] = 0
        idx = np.dstack(np.unravel_index(np.argsort(-ex_.ravel())[:14], ex_.shape))[0]
        print("DBG", nm_, [(int(i) + off, int(j), round(ZS[int(i) + off], 2), round(float(B_[i, j]), 1), round(float(ex_[i, j]), 1),
                             [round(v * 1000) for v in rings[int(i) + off][int(j)]]) for i, j in idx])
_iw, _jw = np.unravel_index(int(np.argmax(need)), need.shape)
report["let_out_for_the_leg_mm"] = dict(most=round(float(need.max() / MM), 1), rings=int((need.max(1) > 0).sum()),
                                        where=dict(h_cm=round(float(ZS[_iw]), 1), deg_from_front_toward_outer=round(float(np.degrees(TH[_jw])))),
                                        rows_h_cm=[round(float(ZS[i]), 1) for i in range(len(ZS)) if need[i].max() > 0])

def folded():
    out = []
    for i in range(len(ZS) - 1):
        for j in range(NR):
            k = (j + 1) % NR
            a_, b_, c_, d_ = rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]
            h_ = hdir(a_, cent[i])
            if (b_ - a_).cross(d_ - a_).dot(h_) >= 0 or (c_ - b_).cross(d_ - b_).dot(h_) >= 0 \
                    or (b_ - a_).cross(c_ - a_).dot(h_) >= 0 or (c_ - a_).cross(d_ - a_).dot(h_) >= 0:
                out.append((i, j))
    return out


# clay 2: where the heel's shear meets the toe box's first rows (h 6.2-6.6, inner side) two quads folded over (a dark
# slit in the clay); relax those rows' points toward their column neighbours until none is folded [mine]
_f0 = folded()
report["upper_folded_quads_fixed"] = len(_f0)
if "debug" in ARGS:
    print("DBG fold0", len(_f0), [(i, j, round(ZS[i], 2), [round(v * 1000, 1) for v in rings[i][j]]) for i, j in _f0[:30]])
for _ in range(20):
    bad = folded()
    if not bad:
        break
    for i, j in bad:
        for ii in (i, i + 1):
            if 0 < ii < len(ZS) - 1:
                for jj in (j - 1, j, (j + 1) % NR, (j + 2) % NR):
                    rings[ii][jj] = (rings[ii - 1][jj] + rings[ii + 1][jj] + rings[ii][jj] * 2) / 4
_flip = [(i, j, round(ZS[i], 2), [round(v * 1000, 1) for v in rings[i][j]]) for i, j in folded()]
report["upper_folded_quads"] = dict(count=len(_flip), first=_flip[:12])
if "debug" in ARGS:
    print("DBG flip", len(_flip), _flip[:20])
# clay 4 [coordinator: a groove round the back above the counter, ending in a dimple each side]: the cause, measured on
# the rings (DBG back): the footbed's rise is sheared out of the rings over h 3-12 cm, which squeezes the heel's rows to
# half their spacing round h 7.5 (dz/dh 0.5), so the counter's turn-in, drawn over h, came out over one centimetre of
# z at the back (slope -0.6 at z 82-86 mm, +5 degrees a row convex, then -3.6 a row concave at 86-88: the groove), and
# at the back corners it alternated (+-5 degrees, the dimples). Each back column's profile r(z) is now remade as the
# smallest smooth line outside it (taut, never inward: a stiffened counter bridges the hollow), z 6-16 cm [mine]
_AX = Vector((0.103, -0.08))
_zg = np.arange(55.0, 175.0, 1.0)
for j in range(NR):
    wc = ss(0.1, 0.5, -math.cos(TH[j]))
    if wc <= 0:
        continue
    zc_ = np.array([rings[i][j].z * 1000 for i in range(len(ZS))])
    rc_ = np.array([(rings[i][j].to_2d() - _AX).length * 1000 for i in range(len(ZS))])
    sel = zc_ < 200
    r0 = np.interp(_zg, zc_[sel], rc_[sel])
    rg = r0.copy()
    for _ in range(700):
        sm_ = rg.copy()
        sm_[1:-1] = (rg[:-2] + rg[1:-1] + rg[2:]) / 3
        rg = np.maximum(sm_, r0)
    for _ in range(40):
        rg[1:-1] = (rg[:-2] + rg[1:-1] + rg[2:]) / 3
    for i in range(len(ZS)):
        z_ = zc_[i]
        if z_ < _zg[0] or z_ > _zg[-1]:
            continue
        wz = 1 - ss(150.0, 172.0, z_)
        dr = (float(np.interp(z_, _zg, rg)) - rc_[i]) * wc * wz
        p_ = rings[i][j]
        d2 = (p_.to_2d() - _AX).normalized()
        rings[i][j] = Vector((p_.x + d2.x * dr * MM, p_.y + d2.y * dr * MM, p_.z))
# ... and round the boot: the profiles above, remade column by column with a weight that fades in over the back
# corners, left a ridge between two hollows there in plan (rings turned +3, -15, +3 degrees over columns 24-30 and
# 54-60 at z 63-100, and +7.7 at columns 23 and 61, read by each point's own height: the pinched dimples at each side).
# Each ring's radius round the heel is now faired across the columns (Taubin, so it neither shrinks nor swells), every
# row above the welt's up to 17 cm, full from 81 degrees off the front round the back [mine]
_cw = np.array([ss(-0.5, -0.15, -math.cos(TH[j])) for j in range(NR)])   # full round the back from 81 degrees off the front
for i in range(1, len(ZS)):
    zp = np.array([rings[i][j].z * 1000 for j in range(NR)])
    if zp.min() > 172.0:
        continue
    w_ = _cw * ss(0.0, 3.0, float(i)) * (1 - np.array([ss(150.0, 172.0, z) for z in zp]))   # the welt's row (0) stays
    pts = [rings[i][j] for j in range(NR)]
    d2 = [(p_.to_2d() - _AX) for p_ in pts]
    r_ = np.array([d.length for d in d2])
    r0_ = r_.copy()
    for k in range(80):
        lap = (np.roll(r_, 1) + np.roll(r_, -1)) / 2 - r_
        r_ = r_ + (0.5 if k % 2 == 0 else -0.53) * lap * w_
    for j in range(NR):
        dr = r_[j] - r0_[j]
        if abs(dr) < 1e-9:
            continue
        u = d2[j].normalized()
        rings[i][j] = Vector((pts[j].x + u.x * dr, pts[j].y + u.y * dr, pts[j].z))
# ... and last (the plan fairing runs along rows that slant up to 5 mm at the back corners, so it can leave a hollow
# in height there), where the counter's top runs forward along the sides (it ends there, below the ankle bones), the same
# squeezed turn-in left a groove 0.2 mm deep at z 79-84 (measured on the mesh: the most concave vertices of the upper,
# x +-46 mm off the boot's middle, y -37 to -63). Each column's r(z) there is smoothed over z (a gaussian, 4 mm), z
# 60-108 mm, from 40 degrees off the front round the back: a groove a centimetre wide goes, the ankle's long waist stays [mine]
_zs = np.arange(40.0, 130.0, 0.5)
_gk = np.exp(-0.5 * (np.arange(-16, 17) * 0.5 / 4.0) ** 2)
_gk /= _gk.sum()
for j in range(NR):
    wc = ss(-0.85, -0.6, -math.cos(TH[j]))
    if wc <= 0:
        continue
    zc_ = np.array([rings[i][j].z * 1000 for i in range(len(ZS))])
    rc_ = np.array([(rings[i][j].to_2d() - _AX).length * 1000 for i in range(len(ZS))])
    sel = zc_ < 200
    r0 = np.interp(_zs, zc_[sel], rc_[sel])
    rg = np.convolve(np.pad(r0, 16, mode="edge"), _gk, mode="valid")
    for i in range(1, len(ZS)):
        z_ = zc_[i]
        wz = ss(58.0, 66.0, z_) * (1 - ss(100.0, 108.0, z_))
        if wz <= 0:
            continue
        dr = (float(np.interp(z_, _zs, rg)) - rc_[i]) * wc * wz
        p_ = rings[i][j]
        d2 = (p_.to_2d() - _AX).normalized()
        rings[i][j] = Vector((p_.x + d2.x * dr * MM, p_.y + d2.y * dr * MM, p_.z))
# ... and the crease those left along the sides (measured on the rings: a horizontal hollow at z 78-86, 60-90 /m, from
# the back corners forward to y -30 mm, where the counter's top meets the wall flaring out under the ankle bones: the
# dimples). The surface round the heel is read as a height field r(angle about the heel's axis, z) and each vertical
# line of it is made taut (the smallest smooth line outside it, as the back's above), z 55-135 mm, on the sides (fading
# in over 22-75 degrees off the front about the heel's axis, out over 115-150: the back's done above); the points move out along their radius only. Picked from the render, the dimple was the
# underside of the ankle bone's bulge (149, -67, 86 mm, its face turned 33 degrees down): suede hangs straight from the
# ankle bone to the counter and bridges the hollow under it (up to 6 mm there) [mine]
_PG = np.arange(20.0, 340.01, 1.5)
_ZG = np.arange(48.0, 142.01, 1.0)
_rows = []
for i in range(1, len(ZS)):
    ph_ = np.array([math.degrees(math.atan2(v.x - _AX.x, v.y - _AX.y)) % 360.0 for v in rings[i]])
    r_ = np.array([(v.to_2d() - _AX).length * 1000 for v in rings[i]])
    z_ = np.array([v.z * 1000 for v in rings[i]])
    sel = (ph_ > 4.0) & (ph_ < 356.0)
    o_ = np.argsort(ph_[sel])
    _rows.append((np.interp(_PG, ph_[sel][o_], r_[sel][o_]), np.interp(_PG, ph_[sel][o_], z_[sel][o_])))
_RR = np.array([a for a, _ in _rows])                               # rows x angles
_RZ = np.array([b for _, b in _rows])
_DR = np.zeros((len(_ZG), len(_PG)))
for k in range(len(_PG)):
    zz, rr = _RZ[:, k], _RR[:, k]
    o_ = np.argsort(zz)
    r0 = np.interp(_ZG, zz[o_], rr[o_])
    rg = r0.copy()
    for _ in range(700):
        sm_ = rg.copy(); sm_[1:-1] = (rg[:-2] + rg[1:-1] + rg[2:]) / 3; rg = np.maximum(sm_, r0)
    for _ in range(40):
        rg[1:-1] = (rg[:-2] + rg[1:-1] + rg[2:]) / 3
    rg = np.maximum(rg, r0)
    _a = min(_PG[k], 360.0 - _PG[k])                               # degrees off the front, either side
    wph = ss(22.0, 75.0, _a) * (1 - ss(115.0, 150.0, _a))          # the sides only: the back is already taut (above)
    _DR[:, k] = (rg - r0) * wph * np.array([ss(55.0, 63.0, z) * (1 - ss(125.0, 135.0, z)) for z in _ZG])
_dmax = 0.0
for i in range(1, len(ZS)):
    for j in range(NR):
        v = rings[i][j]
        ph = math.degrees(math.atan2(v.x - _AX.x, v.y - _AX.y)) % 360.0
        z = v.z * 1000
        if not (_PG[0] <= ph <= _PG[-1] and _ZG[0] <= z <= _ZG[-1]):
            continue
        a = (ph - _PG[0]) / 1.5
        b = z - _ZG[0]
        a0, b0 = min(int(a), len(_PG) - 2), min(int(b), len(_ZG) - 2)
        ta, tb = a - a0, b - b0
        dr = ((_DR[b0, a0] * (1 - ta) + _DR[b0, a0 + 1] * ta) * (1 - tb) + (_DR[b0 + 1, a0] * (1 - ta) + _DR[b0 + 1, a0 + 1] * ta) * tb)
        if dr <= 1e-6:
            continue
        _dmax = max(_dmax, dr)
        d2 = (v.to_2d() - _AX).normalized()
        rings[i][j] = Vector((v.x + d2.x * dr * MM, v.y + d2.y * dr * MM, v.z))
report["heel_sides_taut_max_fill_mm"] = round(_dmax, 2)
if "debug" in ARGS:
    _big = [(int(_PG[k]), int(_ZG[m]), round(float(_DR[m, k]), 1)) for m in range(0, len(_ZG), 4) for k in range(0, len(_PG), 6) if _DR[m, k] > 0.6]
    print("DBG fill", _big[:120])
# ... and the mesh's own lines: at z 78-86 each ring changes from the foot's (round the whole foot) to the leg's, and
# the columns, spaced round each ring, swing back along the sides over 7 mm of height (column 28: y -58 to -70 mm
# between rows 7 and 13), so the quads there pinch and the shading shows a dimple at each back corner though the
# surface is smooth. Each column's place along its ring (the arc-length fraction) is now eased over height (a gaussian,
# 7 mm), z 55-140 mm, and the points re-set on their own rings (Catmull-Rom, so the rings keep their shape) [mine]
def _ring_arc(R):
    P = [Vector(v) for v in R]
    d = [0.0]
    for k in range(1, len(P) + 1):
        d.append(d[-1] + (P[k % len(P)] - P[k - 1]).length)
    return P, d


def _ring_at(P, d, s_):
    n = len(P)
    S = d[-1]
    s_ = s_ % S
    k = max(0, min(n - 1, int(np.searchsorted(d, s_, side="right")) - 1))
    t = (s_ - d[k]) / max(d[k + 1] - d[k], 1e-12)
    p0, p1, p2, p3 = P[(k - 1) % n], P[k], P[(k + 1) % n], P[(k + 2) % n]
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def _phi(v):
    return math.atan2(v.x - _AX.x, v.y - _AX.y)


_PH = np.array([[_phi(rings[i][j]) for j in range(NR)] for i in range(len(ZS))])
_PH = np.unwrap(_PH, axis=1)
_Z = np.array([[rings[i][j].z * 1000 for j in range(NR)] for i in range(len(ZS))])
_cwu = np.array([ss(-0.6, -0.3, -math.cos(TH[j])) for j in range(NR)])
_new = {}
for j in range(NR):
    if _cwu[j] <= 0:
        continue
    for i in range(1, len(ZS)):
        z_ = _Z[i, j]
        wz = ss(55.0, 63.0, z_) * (1 - ss(130.0, 140.0, z_))
        if wz <= 0:
            continue
        g = np.exp(-0.5 * ((_Z[:, j] - z_) / 7.0) ** 2)
        g[0] = 0.0
        f_ = float((g * _PH[:, j]).sum() / g.sum())
        _new[(i, j)] = _PH[i, j] + (f_ - _PH[i, j]) * wz * _cwu[j]
_moved = []
for (i, j), f_ in _new.items():
    ph = _PH[i]
    P = [Vector(v) for v in rings[i]]
    k = j
    while k > 0 and ph[k] > f_:
        k -= 1
    while k < NR - 2 and ph[k + 1] < f_:
        k += 1
    if not (ph[k] <= f_ <= ph[k + 1]):
        continue
    t = (f_ - ph[k]) / max(ph[k + 1] - ph[k], 1e-12)
    p0, p1, p2, p3 = P[(k - 1) % NR], P[k], P[(k + 1) % NR], P[(k + 2) % NR]
    q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    _moved.append((q - rings[i][j]).length)
    _new[(i, j)] = q
for (i, j), q in _new.items():
    if isinstance(q, Vector):
        rings[i][j] = Vector((q.x, q.y, q.z))
report["heel_columns_eased_max_mm"] = round(max(_moved) * 1000, 2) if _moved else 0.0
cent = [sum(r, Vector()) / NR for r in rings]
report["heel_counter_profile_taut_mm"] = "back columns' r(z) remade taut over z 55-172 mm"
if "debug" in ARGS:                                                 # curvature along rows and columns (1/m; >0 a hollow)
    out_ = []
    for i in range(1, 40):
        for j in range(NR):
            P = rings[i][j]
            ti = rings[i + 1][j] - rings[i - 1][j]
            tj = rings[i][(j + 1) % NR] - rings[i][j - 1]
            n_ = tj.cross(ti).normalized()
            if n_.to_2d().dot(P.to_2d() - cent[i].to_2d()) < 0:
                n_ = -n_
            hv = ((rings[i + 1][j] - P).length + (rings[i - 1][j] - P).length) / 2
            hh = ((rings[i][(j + 1) % NR] - P).length + (rings[i][j - 1] - P).length) / 2
            kv = (rings[i + 1][j] + rings[i - 1][j] - 2 * P).dot(n_) / hv ** 2
            kh = (rings[i][(j + 1) % NR] + rings[i][j - 1] - 2 * P).dot(n_) / hh ** 2
            if 40 < P.z * 1000 < 130 and (kv > 8 or kh > 8):
                out_.append((i, j, round(P.x * 1000), round(P.y * 1000), round(P.z * 1000), round(kv), round(kh)))
    print("DBG curv", out_[:60])
    for j in (28, 42):
        print("DBG col", j, [(i, round(rings[i][j].x * 1000, 2), round(rings[i][j].y * 1000, 2), round(rings[i][j].z * 1000, 2),
                               round((rings[i][j].to_2d() - _AX).length * 1000, 2)) for i in range(2, 14)])
if "debug" in ARGS:                                                 # the rings' turn in plan (negative: a hollow round the boot)
    for i in range(len(ZS)):
        z_ = rings[i][NR // 2].z * 1000
        if not 40 <= z_ <= 125:
            continue
        tl = []
        for j in range(NR):
            a_ = (rings[i][j] - rings[i][j - 1]).to_2d()
            b_ = (rings[i][(j + 1) % NR] - rings[i][j]).to_2d()
            tl.append(math.degrees(math.atan2(a_.cross(b_), a_.dot(b_))))
        print("DBG plan", i, round(z_), [(j, round(t, 1), round(rings[i][j].z * 1000)) for j, t in enumerate(tl) if 14 <= j <= 70 and (t > 0.2 or t < -9)])
if "debug" in ARGS:
    # pass 4: the back's profile, column by column: outward distance from the ring's own centre line (the
    # nominal axis at the heel), and the profile's turn at each row (+ convex, - concave), welt to 12 cm
    for jb in (30, 34, 36, 38, 40, 42):
        prof = []
        for i in range(len(ZS)):
            if ZS[i] > float(ARGS_KV.get("prof_top", 12.5)) if "ARGS_KV" in globals() else ZS[i] > 22.0:
                break
            p_ = rings[i][jb]
            prof.append(((p_.to_2d() - Vector((0.103, -0.08))).length * 1000, p_.z * 1000))
        turns = []
        for k in range(1, len(prof) - 1):
            a0 = math.atan2(prof[k][1] - prof[k - 1][1], prof[k][0] - prof[k - 1][0])
            a1 = math.atan2(prof[k + 1][1] - prof[k][1], prof[k + 1][0] - prof[k][0])
            turns.append(math.degrees((a1 - a0 + math.pi) % math.tau - math.pi))
        print("DBG back", jb, " ".join("%d:%.1f@%.0f/%+.1f" % (k + 1, prof[k + 1][0], prof[k + 1][1], t) for k, t in enumerate(turns)))
upper = ml.Part()                                                   # clay 3: foot and shaft one piece, flush (a seam, if any, painted)
foot = shaft = upper
for i in range(len(ZS) - 1):
    part, tag = (foot, 79) if i < K_SEAM else (shaft, 80)
    for j in range(NR):
        k = (j + 1) % NR
        ob.quad(part, [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], rings[i][j] - cent[i], tag)
# the top: cut level, turned in for the suede's thickness; the lining runs from there all the way down to the insole
# [clay 2, the reviewer: clay 1's lining stopped 40 mm down and the strap showed through the wall from above], 4 mm in
# from the shell (horizontally in the top 40 mm, along the surface's normal below); every row near the top, every third
# on the shaft and every second on the foot (it is seen only from above, through the opening) [mine]
LIP, INSIDE = 4.0, 40.0                                            # mm [pieces: 2 layers, 4 mm; the top folded]
top, ctop = rings[-1], cent[-1]
NI = len(ZS)


def normal_in(i, j):
    a = rings[min(i + 1, NI - 1)][j] - rings[max(i - 1, 0)][j]
    b = rings[i][(j + 1) % NR] - rings[i][j - 1]
    n = b.cross(a).normalized()
    return n if n.dot(hdir(rings[i][j], cent[i])) > 0 else -n


# clay 3: every row on the shaft and the foot's sides, every second in the dense band over the vamp (2 mm apart there)
rows_in = [i for i in range(NI - 1, -1, -1) if not (6.0 < ZS[i] < 10.4 and (i % 2))]
_N = {(i, j): normal_in(i, j) for i in range(NI) for j in range(NR)}


def n_smooth(i, j):                                                 # the inward normal, averaged over its neighbours
    acc = Vector()
    for di in (-2, -1, 0, 1, 2):
        for dj in (-2, -1, 0, 1, 2):
            acc += _N[(min(max(i + di, 0), NI - 1), (j + dj) % NR)]
    return acc.normalized()


inner = [[(rings[i][j] - hdir(rings[i][j], cent[i]) * (LIP * MM)) if ZS[i] >= TOP_H - INSIDE / 10
          else (rings[i][j] - hdir(rings[i][j], cent[i]) * (LIP * MM) + Vector((0, 0, 0.6 * MM))) if i == 0
          else (rings[i][j] - n_smooth(i, j) * (LIP * MM)) for j in range(NR)] for i in rows_in]
LINING_GIRTH_MM = []                                                # the opening's girth at each lining row (the zip question)
for r, i in enumerate(rows_in):
    pts2 = [(p.x, p.y) for p in inner[r]]
    LINING_GIRTH_MM.append((round(ZS[i], 2), round(sum(math.dist(pts2[k], pts2[k - 1]) for k in range(NR)) / MM, 1)))
for j in range(NR):
    k = (j + 1) % NR
    ob.quad(shaft, [top[j], top[k], inner[0][k], inner[0][j]], Vector((0, 0, 1)), 81)
# below the top's 40 mm the lining is seen only from above, through the opening: every second column there [mine]
fine_in = [ZS[i] >= TOP_H - INSIDE / 10 or i == 0 for i in rows_in]


lining = ml.Part()                                                  # its own piece [clay 2]: sewn in at the top fold and the insole


def band(A, B, a_fine, b_fine, want_c, tag):
    for j in range(0, NR, 2):
        j1, j2 = j + 1, (j + 2) % NR
        if a_fine and b_fine:
            for u, v in ((j, j1), (j1, j2)):
                ob.quad(lining, [A[u], A[v], B[v], B[u]], want_c - A[u], tag)
        elif a_fine and not b_fine:
            ob.quad(lining, [A[j], A[j1], B[j]], want_c - A[j], tag)
            ob.quad(lining, [A[j1], A[j2], B[j2], B[j]], want_c - A[j1], tag)
        elif b_fine and not a_fine:
            ob.quad(lining, [A[j], B[j1], B[j]], want_c - A[j], tag)
            ob.quad(lining, [A[j], A[j2], B[j2], B[j1]], want_c - A[j], tag)
        else:
            ob.quad(lining, [A[j], A[j2], B[j2], B[j]], want_c - A[j], tag)


for r in range(len(inner) - 1):
    band(inner[r], inner[r + 1], fine_in[r], fine_in[r + 1], cent[rows_in[r]], 82)
band(inner[-1], [p_ - Vector((0, 0, 1)) * 0.0 for p_ in rings[0]], fine_in[-1], True, cent[0] + Vector((0, 0, 0.5)), 82)   # sewn to the shell at the insole


# ---- the sole and the block heel [pass 3's design, fitted to this foot] --------------------------------------------------
# A slab under the footbed with a welt ledge proud of the upper, square lugs in its rim under the forefoot with block
# cleats across the tread, a plain chamfered underside under the arch (the arch gap), and a separate block heel with flat
# walls, square notches at its foot and a square breast
WELT_Y = ml.pchip(((-20.0, 0.8), (-6.0, 0.8), (-3.0, 3.0), (0.0, 4.0), (30.0, 4.0)))   # mm proud by y cm [pass 3: 4; footwear.md: 0.6-1 round the heel block]
SIDE_OUT, GROOVE_IN, CORE_IN = 1.0, 6.0, 6.0                       # mm [pass 3]
TOOTH, GAP_T = 9.0, 6.0                                            # mm along the edge: square lugs [pass 3]
SUB = 3                                                            # the sole's edge 3 x finer than the upper's ring: square lugs
NS = NR * SUB
T_ = [rings[0][j // SUB].lerp(rings[0][(j // SUB + 1) % NR], (j % SUB) / SUB) - Vector((0, 0, 0.1 * MM)) for j in range(NS)]   # 0.1 mm under the upper's edge
c0 = cent[0]
out_dir = [hdir(p, c0) for p in T_]
T_ = [p - d * (0.8 * MM) for p, d in zip(T_, out_dir)]             # the welt's inner edge 0.8 mm under the upper: no slit shows through
ycm = [p.y / CM for p in T_]
zb = [float(ZT((ycm[j] + ycm[(NS - j) % NS]) / 2)) - SOLE_T for j in range(NS)]   # cm: the sole's underside (the tread one plane); clay 4: by the rung's mean y
edge = [p + d * ((float(WELT_Y(y)) + 0.8) * MM) for p, d, y in zip(T_, out_dir, ycm)]
side = [Vector((p.x, p.y, Z(z + LUG))) + d * (SIDE_OUT * MM) for p, d, z in zip(edge, out_dir, zb)]
# clay 4 [coordinator: daylight through the sole from below]: the cause, found from below: the plan cut to a last made the
# rim's two sides differ in y by up to 3 mm, so a rung of the underside's ladder (point j with NS - j) could have one
# end in the "fore" zone (on the ground) and the other in the "arch" zone (7 mm up); that rung twisted and its far
# triangle faced up (culled from below: the slit at the ball's back edge, y 4.9 cm). Zones are now read from each
# rung's mean y, so both ends of a rung always agree
ycm_pair = [(ycm[j] + ycm[(NS - j) % NS]) / 2 for j in range(NS)]
zone = ["fore" if y > 4.9 else "heel" if y <= BREAST_TOP else "arch" for y in ycm_pair]   # lugs only where the footbed is flat: coplanar [reviewer]
arc_s = np.concatenate([[0.0], np.cumsum([(side[(j + 1) % NS] - side[j]).length for j in range(NS)])]) / MM
is_tooth = lambda a: (a % (TOOTH + GAP_T)) < TOOTH                  # noqa: E731
NOTCH = 0.70                                                       # cm: the rim's square notches, as deep from the side [coordinator ~7 mm]
CLEAT_P, CLEAT_W, CLEAT_RECESS = 15.0, 9.0, 0.6                    # mm, mm, cm: block cleats across the tread [pass 3]
cleat = lambda y: 0.0 if ((y / MM) % CLEAT_P) < CLEAT_W else CLEAT_RECESS   # noqa: E731
B, C_ = [], []
for j in range(NS):
    p, d = side[j], out_dir[j]
    if zone[j] == "fore":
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
for j in range(NS):                                                # a rung's two ends at one height (the rocker and the arch by y)
    jj = (NS - j) % NS
    if jj != j and zone[j] == zone[jj]:
        zz = max(C_[j].z, C_[jj].z)
        C_[j] = Vector((C_[j].x, C_[j].y, zz))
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
ladder(sole, T_, Vector((0, 0, 1)), 83)                             # the footbed (insole): no looking down into the tread

# the block heel: the sole's outline behind the breast, straight down to the ground, notched at its foot
jb = min(j for j in range(NS) if zone[j] == "heel")
assert zone[NS - jb] == "heel" and all(zone[j] == "heel" for j in range(jb, NS - jb + 1))
chain = list(range(jb, NS - jb + 1))
y_back = min(p.y for p in side)


def heel_level(z_world):
    return {j: Vector((side[j].x, side[j].y, z_world)) for j in chain}


L0 = heel_level(Z(HEEL_TOP - SOLE_T + LUG) - 0.1 * MM)             # its top, glued under the slab
L1 = heel_level(Z(LUG))                                            # flat walls, the breast square
_arc_h = np.concatenate([[0.0], np.cumsum([(L1[chain[n + 1]] - L1[chain[n]]).length for n in range(len(chain) - 1)])]) / MM
L2, L3 = {}, {}
for n, j in enumerate(chain):
    p = Vector((L1[j].x, L1[j].y, 0.0))
    front_end = n <= 2 * SUB or n >= len(chain) - 1 - 2 * SUB     # whole lugs at the breast's corners
    L2[j] = Vector((p.x, p.y, Z(0.0 if (is_tooth(_arc_h[n]) or front_end) else NOTCH)))
y_breast = min(L2[chain[0]].y, L2[chain[-1]].y)
_xs = [L2[j].x for j in chain]
_hx, _hy = (max(_xs) - min(_xs)) / 2, (y_breast - y_back) / 2
_cxh, _cyh = (max(_xs) + min(_xs)) / 2, (y_breast + y_back) / 2
_k = (GROOVE_IN + CORE_IN) * MM
for j in chain:                                                    # the underside's inner edge: the outline scaled in 12 mm all round
    L3[j] = Vector((_cxh + (L2[j].x - _cxh) * (1 - _k / _hx), _cyh + (L2[j].y - _cyh) * (1 - _k / _hy), Z(0.0)))
for n, j in enumerate(chain):
    jj = chain[-1 - n]
    L3[j] = L3[j] + Vector((0, 0, cleat((L3[j].y + L3[jj].y) / 2) * CM))
heel = ml.Part()
levels = [L0, L1, L2, L3]
for a, b in zip(levels, levels[1:]):
    for n in range(len(chain) - 1):
        j, k = chain[n], chain[n + 1]
        ob.quad(heel, [a[j], a[k], b[k], b[j]], out_dir[j] - Vector((0, 0, 0.3 if b is L3 else 0.0)), 85 if b is L1 else 84)
    j, k = chain[0], chain[-1]                                     # the breast (the block's front face)
    ob.quad(heel, [a[j], a[k], b[k], b[j]], Vector((0, 1, 0)), 85 if b is L1 else 84)
for lev, want in ((L0, Vector((0, 0, 1))), (L3, Vector((0, 0, -1)))):
    for n in range(len(chain) // 2):
        j, k = chain[n], chain[n + 1]
        jj, kk = chain[-1 - n], chain[-2 - n]
        pts = [lev[j], lev[k], lev[kk], lev[jj]] if k != kk else [lev[j], lev[k], lev[jj]]
        ob.quad(heel, pts, want, 85 if lev is L0 else 84)
_yb, _yf = min(p.y for p in side), max(p.y for p in side)
report["sole_cm"] = dict(length=round((_yf - _yb) / CM, 1), width=round((max(p.x for p in side) - min(p.x for p in side)) / CM, 1),
                         thickness_at_ball_lugs_included=SOLE_T, lugs=LUG, top_at_ball=H_B, top_at_heel=HEEL_TOP)
report["heel_cm"] = dict(block_height=round((L0[chain[0]].z - Z(0.0)) / CM, 2), breast_y=round(y_breast / CM, 2),
                         back_y=round(y_back / CM, 2), block_length=round((y_breast - y_back) / CM, 2),
                         block_share_of_sole_length=round((y_breast - y_back) / (_yf - _yb), 3),
                         block_width=round((max(_xs) - min(_xs)) / CM, 2),
                         arch_gap_cm_at_y0=round(float(ZT(0.0)) - SOLE_T + LUG, 2))

# ---- the surface the straps lie on, and the strap paths ---------------------------------------------------------------
up_outer = ml.Part()
up_outer.extend(upper)
BOOT = BVHTree.FromPolygons([tuple(v) for v in up_outer.verts], [f for f, t in zip(up_outer.faces, up_outer.tags) if t in (79, 80)])
yc_ = lambda h: (F["front"](h) + F["back"](h)) / 2                 # noqa: E731
# clay 2: each strap round a plumb axis (the shaft's middle at its own height), so the rings it is laid on are level:
# clay 1's axis leaned with the shaft and the top strap slanted round the inner side [the user, via the coordinator]
_plumb = lambda h: [Vector((F["cx"](h) * CM, yc_(h) * CM, Z(z_))) for z_ in (TOP_H + 0.5, H_B + 6.0)]   # noqa: E731
SHAFT_T = ob.Limb(BOOT, _plumb(21.0))
SHAFT_A = ob.Limb(BOOT, _plumb(14.75))
SHAFT = SHAFT_T
W_S, T_S, G_S = 30.0, 3.0, 0.3                                      # mm: strap [brief 28-30 x 3], gap off the boot [brief 0.3-0.6]
TOP_C = 21.0                                                        # cm: the top strap's middle [clay 4, coordinator: one strap width lower, as the source; mine]
ANKLE_MID, ANKLE_TILT = 14.75, 0.375                                # cm: the ankle strap over the bend [mine]; clay 4: the tilt halved (14.4 front, 15.1 back) [coordinator]
hc_ankle = lambda ph: ANKLE_MID - ANKLE_TILT * math.cos(ph)         # noqa: E731  ph 0 the front
PHI_B = math.radians(55.0)                                          # the buckles: front-outer, 35 degrees forward of the outer side [source, reviewer]
GAP = 0.15                                                          # mm between touching parts [mine]
T_C = 1.2                                                           # mm: the chape skived [mine]
ZC0 = G_S + T_S / 2                                                 # the strap's middle where it lies on the boot
ZCC = G_S + T_C / 2                                                 # the skived start's bottom layer
BK_ACROSS, BK_ALONG, BK_ROD = 38.0, 27.0, 1.1                       # mm: frame outside [brief ~38 x 27], wire radius [mine]
ROLL_R = 1.6                                                        # mm: the roller [mine]
FOLD_R = BK_ROD + GAP + T_C / 2
BAR_Z = ZCC + FOLD_R                                                # the hinge bar's middle over the boot
X_ROLL = -(BK_ALONG - 2 * BK_ROD)                                   # the roller bar's middle, mm
ROLL_Z = ZC0 + T_S / 2 + 0.4 + ROLL_R                               # the roller just over the tail [mine: 0.4, the ankle path twists]
Y_SIDE = BK_ACROSS / 2 - BK_ROD
# the chape (the start, folded round the hinge bar and sewn back on itself) with the keeper's bottom run sewn between its
# two layers; the tail goes up through the frame, over the hinge bar and the chape, through the keeper [mine]
FOLD_TIP = 27.0                                                     # mm: the chape's skived end [clay 3: 22]
KEEP_X, KEEP_W, KEEP_T = 13.0, 8.0, 1.2
KEEP_SIDE = 0.6
KEEP_RUN = (KEEP_X - KEEP_W / 2 - 0.6, KEEP_X + KEEP_W / 2 + 0.6)
# clay 3: the lower layer thickens from 1.2 to 3 mm UNDER the chape's end, which is skived to a feather edge over the same
# run, so the stack's top rises a little and never dips; clay 2's chape ended at 22 mm and the layer under it thickened
# only from 24 to 30, a 2 mm trough the tail bridged and dipped into (the reviewer's waves) [mine]
TAIL_GAP = 0.30                                                     # mm: the tail over the layer under it [coordinator 0.2-0.4]
Z_KB = ZCC + T_C / 2 + GAP + KEEP_T / 2                             # the keeper's bottom run on the lower layer
Z_CH_K = Z_KB + KEEP_T / 2 + GAP + T_C / 2                          # the chape over the keeper's bottom run


# clay 4 [coordinator: zigzag kinks in both layers just past the keeper]: the cause, read from the layers (DBG layer):
# past the keeper the chape stepped down onto the thin lower layer (its top 4.2 -> 3.0 mm at 21 mm) before the lower
# layer thickened under it (to 3.6 at 27 mm): a 0.6 mm dip and rise that the tail, following it, drew as waves. Now
# the stack's top falls once, smoothly, from the keeper (4.2) to the plain strap with the feathered chape on it (3.6),
# the chape skived over the same run, and the strap body (the lower layer) thickens from 1.2 to 3 mm right where the
# keeper's bottom run ends (17-18.4 mm), filling under the chape as a strap skived for its buckle does [mine]
X_KE = KEEP_X + KEEP_W / 2                                          # the keeper's bottom run ends here
_s4 = lambda x: ss(KEEP_RUN[1], FOLD_TIP, x)                        # noqa: E731
T_STACK0, T_STACK1 = Z_CH_K + T_C / 2, ZC0 + T_S / 2 + GAP + 0.15


def chape_t(x):
    return T_C - (T_C - 0.15) * _s4(x)


def stack_top(x):
    return T_STACK0 - (T_STACK0 - T_STACK1) * _s4(x)


def lower_top(x):
    lt0 = ZCC + T_C / 2                                             # 1.5: the skived start under the keeper
    if x >= FOLD_TIP:
        return ZC0 + T_S / 2
    tgt = stack_top(max(x, KEEP_RUN[1])) - chape_t(max(x, KEEP_RUN[1])) - GAP
    w = ss(X_KE, X_KE + 3.5, x)                                     # skived up over 3.5 mm, not stepped [clay 4]
    return lt0 * (1 - w) + max(tgt, lt0) * w


def start_z(x):
    return (G_S + lower_top(x)) / 2


def start_t(x):
    return lower_top(x) - G_S


_FOLD_K = ml.pchip(((0.0, BAR_Z + FOLD_R), (2.0, BAR_Z + FOLD_R - 0.1), (5.0, Z_CH_K + 0.2), (KEEP_RUN[0] - 0.4, Z_CH_K),
                    (KEEP_RUN[1] - 0.6, Z_CH_K)))


def FOLD(x):
    """The chape's middle over the boot, mm past the hinge bar: over the fold, on the keeper's bottom run, then its top
    falling smoothly to the feathered end [clay 4]."""
    if x <= KEEP_RUN[1] - 0.6:
        return float(_FOLD_K(x))
    return stack_top(x) - chape_t(x) / 2


Z_TOP_T = BAR_Z + FOLD_R + T_C / 2 + TAIL_GAP + T_S / 2             # the tail over the fold
Z_T_K = Z_CH_K + T_C / 2 + TAIL_GAP + T_S / 2                       # the tail over the chape on the keeper
TAIL_END = KEEP_RUN[1] + 30.0                                       # mm past the hinge: 30 past the keeper [brief 25-35], rounded
PR = 0.6                                                            # mm: the prong's wire radius [mine]
PRONG_PAST = 1.5                                                    # mm: the prong's tip past the roller's middle [coordinator 1-2]
HOLE = (-3.8, 0.6)                                                  # mm about the hinge bar: the tail's hole the prong comes up through [mine]
SLOT_X = 3.6                                                        # mm: the chape's slot for the prong's eye reaches this far past the bar [mine]
LANES = [-15.0, -7.5, -1.6, 1.6, 7.5, 15.0]                         # mm across: the middle lane is the slot and the hole [clay 2: 5, was 7]
K_MID = LANES.index(-1.6)


def under_top(xr):
    """The top of what the tail lies on, mm past the hinge: the chape (folded over the bar, on the keeper, feathered),
    or the lower layer past the chape's end."""
    t = start_z(xr) + start_t(xr) / 2
    if 0.0 <= xr <= FOLD_TIP:
        t = max(t, FOLD(xr) + chape_t(xr) / 2)
    return t


# clay 3 [coordinator: buckled leather lies flat on itself]: the tail follows the layer under it at TAIL_GAP, read from
# the layers themselves (smoothed over 0.6 mm and never below them) instead of clay 2's hand-set heights, which wandered
_UG = np.arange(0.0, TAIL_END + 6.0, 0.25)
_U = np.array([under_top(x) for x in _UG])
_kg = np.exp(-0.5 * (np.arange(-8, 9) * 0.25 / 0.9) ** 2)
_US = np.maximum(np.convolve(np.pad(_U, 8, mode="edge"), _kg / _kg.sum(), mode="valid"), _U)
_USD = np.gradient(_US, _UG)
# the strap's thickness is laid along its own normal (ribbon2), so where the layer under it slopes, the tail's middle
# stands off it by gap + half its thickness measured square to that slope, not straight up
_TZ = _US + (TAIL_GAP + T_S / 2) * np.sqrt(1 + _USD ** 2)
TAIL_K = ml.pchip(((-48.0, ZC0), (X_ROLL - ROLL_R - 1.0, ZC0), (X_ROLL + ROLL_R + 1.5, ZC0 + 0.5), (-17.0, 3.5), (-11.0, Z_TOP_T - 2.1),
                   (-5.0, Z_TOP_T - 0.5), (0.0, Z_TOP_T), (1.0, float(np.interp(1.0, _UG, _TZ))), (2.5, float(np.interp(2.5, _UG, _TZ)))))


def tail_z(xr):
    return float(np.interp(xr, _UG, _TZ)) if xr > 0 else float(TAIL_K(xr))


def tail_gap(xr):
    """The tail's lower face over the layer under it, square to the tail (mm)."""
    s_ = (tail_z(xr + 0.1) - tail_z(xr - 0.1)) / 0.2
    n_ = np.array([-s_, 1.0]) / math.hypot(s_, 1.0)
    bx, bz = xr - n_[0] * T_S / 2, tail_z(xr) - n_[1] * T_S / 2
    return bz - under_top(bx)


def span(a, b, step):
    n = max(1, int(math.ceil(abs(b - a) / step)))
    return list(np.linspace(a, b, n + 1))


def chape_pts():
    pts = [(x, FOLD(x), chape_t(x), "chape") for x in span(FOLD_TIP, 17.0, 1.5)[:-1] + span(17.0, 4.0, 3.0)[:-1] + span(4.0, 0.5, 1.0)]
    pts += [(FOLD_R * math.cos(a), BAR_Z + FOLD_R * math.sin(a), T_C, "arc") for a in np.radians(np.linspace(90, 270, 11))[1:-1]]
    return pts


def tail_xs(L):
    return (span(L - 50.0, L - 6.0, 3.0)[:-1] + span(L - 6.0, L + HOLE[0], 0.6)[:-1] + span(L + HOLE[0], L + HOLE[1], 0.4)[:-1]
            + span(L + HOLE[1], L + 3.0, 0.8)[:-1] + span(L + 3.0, L + 16.0, 2.0)[:-1]
            + span(L + 16.0, L + 31.0, 1.5)[:-1] + span(L + 31.0, L + TAIL_END - 15.0, 3.0)
            + list(L + TAIL_END - 15.0 + 15.0 * np.sin(np.linspace(0, math.pi / 2, 7))[1:] - 0.3))


def strap_line(L, bump, fine=()):
    """The strap's middle line in its own plane, mm: (x along the path, z out from the boot, thickness, label): from the
    chape's tip to the hinge bar, round the bar, round the boot (bump(x): lift over the ring), and the tail to its tip.
    Sampled every 1 mm over the skives and in the `fine` windows (a, b, step), 8 mm on the long runs."""
    pts = chape_pts()
    grid = [span(0.5, 4.0, 1.0), span(4.0, 17.0, 3.0), span(17.0, 32.0, 1.5), span(32.0, L - 50.0, 8.0)]
    grid += [span(max(a, 32.0), min(b, L - 50.0), st) for a, b, st in fine if min(b, L - 50.0) > max(a, 32.0)]
    xs = sorted(set(round(float(x), 3) for g in grid for x in g))
    keep = [xs[0]]
    for x in xs[1:]:
        if x - keep[-1] >= 0.45:
            keep.append(x)
    for x in keep[:-1] + tail_xs(L):
        if x >= L - 48.0:
            pts.append((x, tail_z(x - L) + bump(x), T_S, "tail"))
        else:
            pts.append((x, start_z(x) + bump(x), start_t(x), "lower"))
    return pts


# the ring [clay 3, the coordinator after the source: round]: a plain round flat-section ring 42 mm outside, 33 inside,
# 3 mm thick, lying on the boot at the front-inner ankle (bent to it, as the strap is); the ankle strap is one piece
# again and passes the simple way, under the ring's rear rim and over its front rim. A rigid flat ring has to tilt for
# that: its rear rim rests on the strap where the opening's edge crosses the strap's edges, its front rim lies on the
# boot, and the strap rises through the opening and over the front rim
R_MID, RW, RT, RC = 19.75, 2.25, 1.5, 0.8                           # mm: the bar's middle radius, half its width and thickness, its corners
# [coordinator: about 42 outside, 33 inside; built 44 / 35: inside 33 the tab folded round the ring's lower side stood
# into the strap's edge where it passes through the opening (1.5 mm a side); 35 leaves it 0.5 mm, and the strap a gentler rise]
R_IN, R_OUT = R_MID - RW, R_MID + RW
X_IN = math.sqrt(R_IN ** 2 - (W_S / 2) ** 2)                        # mm either side of the middle where the strap's edges cross the opening
ZU_REAR = G_S + T_S + GAP                                           # the ring's underside on the strap's top at the rear rim
K_T = (ZU_REAR - G_S) / (R_OUT + X_IN)                              # its tilt: on the boot (0.3 mm off) at the front rim's edge


def ring_under(xl):
    """The ring's underside over the boot, mm, at xl mm along the strap from its middle (+ toward the front rim)."""
    return ZU_REAR - K_T * (xl + X_IN)


def ribbon2(line, wear, tag, L, ease=0.4):
    """A strap along its middle line, LANES across, with real walls round every edge: its sides, its two ends, the slot
    in the chape for the prong's eye and the hole in the tail the prong comes up through; the tail's tip rounded."""
    P = np.array([(p[0], p[1]) for p in line], float)
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    lab = [p[3] for p in line]
    xs = [p[0] for p in line]

    def scale(i):                                                   # the tail's rounded tip
        if lab[i] != "tail":
            return 1.0
        u = (xs[i] - L) - (TAIL_END - W_S / 2)
        return math.sqrt(max(0.0, 1.0 - (u / (W_S / 2)) ** 2)) if u > 0 else 1.0

    def in_cut(i):
        if lab[i] == "arc":
            return True
        if lab[i] in ("chape", "lower"):
            return xs[i] <= SLOT_X
        return lab[i] == "tail" and HOLE[0] - 1e-6 <= xs[i] - L <= HOLE[1] + 1e-6

    nk = len(LANES)
    up, dn = [], []
    for i, ((x, z), (nx, nz)) in enumerate(zip(P, n)):
        tk, sc = line[i][2], max(scale(i), 0.04)
        ru, rd = [], []
        hole_w = None                                               # clay 4: the tail's prong hole an oval, not a square [coordinator]
        if lab[i] == "tail" and HOLE[0] - 1e-6 <= xs[i] - L <= HOLE[1] + 1e-6:
            u_ = ((xs[i] - L) - (HOLE[0] + HOLE[1]) / 2) / ((HOLE[1] - HOLE[0]) / 2)
            hole_w = max(0.25, LANES[K_MID + 1] * math.sqrt(max(0.0, 1.0 - u_ * u_)))
        for kk, y in enumerate(LANES):
            if hole_w is not None and kk in (K_MID, K_MID + 1):
                y = math.copysign(hole_w, y)
            h = tk / 2 - (min(ease, tk / 4) if kk in (0, nk - 1) else 0.0)
            ru.append(wear(x + nx * h, y * sc, z + nz * h))
            rd.append(wear(x - nx * h, y * sc, z - nz * h))
        up.append(ru)
        dn.append(rd)
    ni = len(up)
    gone = lambda i, k: k == K_MID and 0 <= i < ni - 1 and in_cut(i) and in_cut(i + 1)    # noqa: E731
    part = ml.Part()
    for i in range(ni - 1):
        for k in range(nk - 1):
            if gone(i, k):
                continue
            a, b, c, d = up[i][k], up[i + 1][k], up[i + 1][k + 1], up[i][k + 1]
            want = (up[i][k] - dn[i][k]) + (up[i + 1][k + 1] - dn[i + 1][k + 1])
            ob.quad(part, [a, b, c, d], want, tag)
            ob.quad(part, [dn[i][k], dn[i + 1][k], dn[i + 1][k + 1], dn[i][k + 1]], -want, tag)
            if k == 0 or gone(i, k - 1):
                ob.quad(part, [up[i][k], up[i + 1][k], dn[i + 1][k], dn[i][k]], up[i][k] - up[i][k + 1], tag)
            if k + 1 == nk - 1 or gone(i, k + 1):
                ob.quad(part, [up[i][k + 1], up[i + 1][k + 1], dn[i + 1][k + 1], dn[i][k + 1]], up[i][k + 1] - up[i][k], tag)
            if i == 0 or gone(i - 1, k):
                ob.quad(part, [up[i][k], up[i][k + 1], dn[i][k + 1], dn[i][k]], up[i][k] - up[i + 1][k], tag)
            if i + 1 == ni - 1 or gone(i + 1, k):
                ob.quad(part, [up[i + 1][k], up[i + 1][k + 1], dn[i + 1][k + 1], dn[i + 1][k]], up[i + 1][k] - up[i][k], tag)
    return part


def tube(line, radius, sides, wear, tag, caps=True, closed=False):
    """A round rod along a line of (x, y, z) mm points (radius per point or one), worn; capped, or closed into a loop."""
    P = np.array(line, float)
    t = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    rings_ = []
    a = None
    for i, (p, d) in enumerate(zip(P, t)):
        if a is None:                                               # the first frame; then carried along (parallel transport): no twist
            ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
            a = np.cross(d, ref)
        a = a - d * a.dot(d)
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
            want = (wear(*(P[-1])) - wear(*(P[0]))) * sgn if sgn > 0 else (wear(*P[0]) - wear(*P[1]))
            if sgn > 0:
                want = wear(*P[-1]) - wear(*P[-2])
            for k in range(sides):
                ob.quad(part, [cc, ring_[k], ring_[(k + 1) % sides]], want, tag)
    return part


def frame_z(x):
    """The frame's wire middle height by x: the hinge bar in the fold, the roller bar on the tail (a straight tilt)."""
    return BAR_Z + (ROLL_Z - BAR_Z) * (x / X_ROLL)


def chaikin(pts, rounds=3):
    P = [np.array(p, float) for p in pts]
    for _ in range(rounds):
        Q = [P[0]]
        for a, b in zip(P, P[1:]):
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1])
        P = Q
    return P


PRONG_ON = (X_ROLL, ROLL_Z + ROLL_R + PR + 0.05)                     # the prong's axis over the roller's top


def buckle(wear):
    """A rectangular roller buckle [brief: about 38 x 27]: the frame a rounded rectangle of wire, its hinge bar (x 0)
    inside the chape's fold, a roller sleeve on the far bar. Its prong is a separate rod (prong())."""
    rc = 3.0
    xa, xb = X_ROLL, 0.0

    def arc(cx_, cy_, a0, a1, n=4):
        return [(cx_ + rc * math.cos(a), cy_ + rc * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
    pts2 = []
    pts2 += [(x, Y_SIDE) for x in np.linspace(xb - rc, xa + rc, 6)][:-1]
    pts2 += arc(xa + rc, Y_SIDE - rc, 90, 180)[:-1]
    pts2 += [(xa, y) for y in np.linspace(Y_SIDE - rc, -Y_SIDE + rc, 9)][:-1]
    pts2 += arc(xa + rc, -Y_SIDE + rc, 180, 270)[:-1]
    pts2 += [(x, -Y_SIDE) for x in np.linspace(xa + rc, xb - rc, 6)][:-1]
    pts2 += arc(xb - rc, -Y_SIDE + rc, 270, 360)[:-1]
    pts2 += [(xb, y) for y in np.linspace(-Y_SIDE + rc, Y_SIDE - rc, 7)][:-1]
    pts2 += arc(xb - rc, Y_SIDE - rc, 0, 90)[:-1]
    loop = [(x, y, frame_z(x)) for x, y in pts2]
    ry = Y_SIDE - rc - 0.6
    rad = [BK_ROD + (ROLL_R - BK_ROD) * (ss(ry + 0.6, ry - 0.6, abs(y)) if abs(x - X_ROLL) < 0.01 else 0.0) for x, y, z in loop]
    return tube(loop, rad, 8, wear, 88, closed=True)


def prong(wear):
    """The prong [brief]: its eye curled 250 degrees round the hinge bar inside the chape's slot (it pivots there), up
    through the hole in the tail, then a straight rod [clay 3: clay 2's run was laid along the strap's curve, so it arced
    off the frame] whose tip rests on the roller and ends PRONG_PAST mm past its middle. Built in the world (metres)."""
    eye = [(FOLD_R * math.cos(a), 0.0, BAR_Z + FOLD_R * math.sin(a)) for a in np.radians(np.linspace(200, 450, 10))]
    rise = [(-0.6, 0.0, BAR_Z + FOLD_R + 0.12), (-1.05, 0.0, 5.15), (-1.4, 0.0, 5.9), (-1.65, 0.0, 6.9), (-1.95, 0.0, 7.9), (-2.45, 0.0, 8.75),
            (-3.3, 0.0, 9.8)]
    bent = [wear(*p) for p in eye[:-1]] + [wear(*p) for p in chaikin([eye[-1]] + rise, 1)]
    a_, c_ = bent[-1], wear(PRONG_ON[0], 0.0, PRONG_ON[1])
    dirr = (c_ - a_).normalized()
    tip = c_ + dirr * (PRONG_PAST * MM)
    # the bend from the rise into the run: a quadratic Bezier from 1.5 mm back up the rise to 3 mm along the run (a
    # bend tighter than the wire's radius folds the tube on itself)
    acc, k = 0.0, len(bent) - 1
    while k > 0 and acc < 1.5 * MM:
        acc += (bent[k] - bent[k - 1]).length
        k -= 1
    p2 = a_ + dirr * (3.0 * MM)
    bez = [bent[k] * (1 - t) ** 2 + a_ * (2 * t * (1 - t)) + p2 * (t * t) for t in np.linspace(0, 1, 6)]
    run = [p2.lerp(tip, s_) for s_ in np.linspace(0, 1, 6)[1:]]
    line = [tuple(v) for v in bent[:k] + bez + run]
    r = [PR * MM] * len(line)
    r[-2:] = [0.55 * MM, 0.48 * MM]
    ident = lambda x, y, z: Vector((x, y, z))                       # noqa: E731
    return tube(line, r, 6, ident, 93), dict(contact=c_, tip=tip, start=a_)


def wear_on(path, x0=0.0, span=26.0, period=None, taut=False):
    """(x along the path, y UP across it, z out from the boot), mm, to the world. Leather bends round the shaft across
    its width: z is measured from the boot's face at every y (sampled every ~4 mm across, the highest of the samples
    within 4 mm along taken, so it never dips into a hollow it cannot follow) [v2; pass 3 kept the strap straight
    across, which stood its edges up to 2.5 mm off the round shaft]."""
    ys = np.array(sorted(set(np.round(np.linspace(-span, span, int(round(2 * span / 4.0)) + 1), 3)) | set(LANES)))   # the strap's lanes read exactly [clay 3]
    cache, scache = {}, {}

    def raw(x):
        key = round(x, 2)
        if key not in cache:
            c, ac, o = path.at((x0 + x) * MM)
            d = []
            for y in ys:
                q0 = c - ac * (y * MM)
                hit = BOOT.ray_cast(q0 + o * 0.03, -o, 0.06)[0]
                d.append((hit - q0).dot(o) / MM if hit is not None else 0.0)
            d = np.array(d)
            cache[key] = d
        return cache[key]

    # (tried in clay 2 and dropped: bridging every hollow across the width stood the ankle strap 1-2 mm off all round;
    # the shaft is waisted at the ankle and a buckled strap pulls the suede in under it)
    # clay 2: round the boot (period L) the profile is read on a fine grid, smoothed along the strap (gaussian, sigma
    # 5 mm) and lifted by the most the smoothing cut into the boot, so it never dips in; clay 1's highest-within-4-mm
    # envelope left 0.05-0.1 mm stair-steps every 2 mm that shaded as ripples on the ankle strap
    G = max(8, int(round(period / 2.0))) if period else None
    hgrid = period / G if period else 2.0
    sm_tab = None
    if period:
        R_ = np.array([raw(k * hgrid) for k in range(G)])           # G x len(ys)
        # clay 4 [coordinator: the ankle strap's edges rippled across the front]: the taut ankle strap is smoothed over
        # 10 mm along (5 before), so each edge runs in a clean line instead of following the boot's small hollows
        sig = (7.0 if taut else 5.0) / hgrid
        ks = np.arange(-int(3 * sig) - 1, int(3 * sig) + 2)
        w_ = np.exp(-0.5 * (ks / sig) ** 2)
        w_ /= w_.sum()
        if taut:                                                    # the smallest smooth surface over the boot (along and across)
            S_ = R_.copy()
            for _ in range(int(3 * sig * sig)):
                Sm = (np.roll(S_, 1, 0) + S_ + np.roll(S_, -1, 0)) / 3
                Sm[:, 1:-1] = (Sm[:, :-2] + 2 * Sm[:, 1:-1] + Sm[:, 2:]) / 4
                S_ = np.maximum(Sm, R_)
            for _ in range(4):
                S_ = (np.roll(S_, 1, 0) + S_ + np.roll(S_, -1, 0)) / 3
            S_ = S_ + max(0.0, float(np.max(R_ - S_)))
        else:
            S_ = sum(w_[i] * np.roll(R_, -k, axis=0) for i, k in enumerate(ks))
            S_ = S_ + max(0.0, float(np.max(R_ - S_)))
        sm_tab = S_

    def smooth_at(g):
        if sm_tab is not None:
            return sm_tab[g % G]
        if g not in scache:
            scache[g] = np.max([raw(2.0 * (g + k)) for k in (-2, -1, 0, 1, 2)], axis=0)
        return scache[g]

    def f(x, y, z):
        c, ac, o = path.at((x0 + x) * MM)
        q0 = c - ac * (y * MM)
        xl = x % period if period else x                            # the tail over the chape: the same lift as the layers under it
        g = math.floor(xl / hgrid)
        t = xl / hgrid - g
        a0, a1 = np.interp(y, ys, smooth_at(g)), np.interp(y, ys, smooth_at(g + 1))
        return q0 + o * ((z + a0 + (a1 - a0) * t) * MM)
    return f


def bump_profile(ctrl):
    f = ml.pchip(ctrl)
    lo, hi = ctrl[0][0], ctrl[-1][0]
    return lambda x: f(x) if lo <= x <= hi else 0.0


def x_facing(path, d):
    """Where along the path (mm) the boot faces direction d."""
    i = max(range(len(path.c)), key=lambda i: path.out[i].dot(d))
    return float(path.arc[i] / MM)


def rrect_line(hw, hh, r, zc, n=5, m=6):
    """A closed rounded rectangle in (y, z) about (0, zc), counter-clockwise from its right side: corners of n steps,
    each straight run m steps (the same count for any size, so an inner and an outer outline pair up)."""
    cs = ((hw - r, hh - r, 0), (-(hw - r), hh - r, 90), (-(hw - r), -(hh - r), 180), (hw - r, -(hh - r), 270))
    out = []
    for i, (cy, cz, a0) in enumerate(cs):
        arc = [(cy + r * math.cos(a), zc + cz + r * math.sin(a)) for a in np.radians(np.linspace(a0, a0 + 90, n + 1))]
        out += arc
        ny_, nz_, na = cs[(i + 1) % 4]
        nxt = (ny_ + r * math.cos(math.radians(na)), zc + nz_ + r * math.sin(math.radians(na)))
        out += [(arc[-1][0] + (nxt[0] - arc[-1][0]) * s, arc[-1][1] + (nxt[1] - arc[-1][1]) * s) for s in np.linspace(0, 1, m + 1)[1:-1]]
    return out


def keeper(wear, lift):
    """A closed leather keeper round the tail and the chape [brief: hugs the strap, rounded, no gap]: its bottom run lies
    on the lower layer and is sewn in under the chape; its inner face 0.15 mm off the stack all round."""
    zt_in = Z_T_K + lift + T_S / 2 + GAP                            # its inside face over the tail
    zb_in = Z_KB + lift + KEEP_T / 2                                # its bottom run's upper face, under the chape's top layer
    zc, hh_i = (zt_in + zb_in) / 2, (zt_in - zb_in) / 2
    hw_i, r_i = W_S / 2 + KEEP_SIDE, 1.2                            # the sides 0.6 off the strap's edges so the turn clears its eased corners [mine]
    inner = rrect_line(hw_i, hh_i, r_i, zc, n=3, m=6)
    outer = rrect_line(hw_i + KEEP_T, hh_i + KEEP_T, r_i + KEEP_T, zc, n=3, m=6)
    xs = np.linspace(KEEP_X - KEEP_W / 2, KEEP_X + KEEP_W / 2, 4)
    top_ = [[wear(x, y, z) for x in xs] for y, z in outer]
    bot_ = [[wear(x, y, z) for x in xs] for y, z in inner]
    part = ob.slab(top_, bot_, 87, 87, closed=True, walls="01")
    part.extend(ob.slab(bot_, top_, 87, 87, closed=True, walls=""))
    return part


LOOP_W, LOOP_T, LOOP_FOOT = 10.0, 1.5, 7.0                          # mm [mine]


def surf_on(path):
    """(x along, y up across, z out), mm, to the world measured from the boot's own face under each point (no smoothing):
    for what lies directly on the shaft [clay 3: the loops' feet]."""
    def f(x, y, z):
        c, ac, o = path.at(x * MM)
        q0 = c - ac * (y * MM)
        hit = BOOT.ray_cast(q0 + o * 0.03, -o, 0.06)[0]
        return (hit if hit is not None else q0) + o * (z * MM)
    return f


def shaft_loop(wear, surf, x0, lift, feet_out):
    """A flat leather loop holding the strap to the shaft [brief]: a band over the strap (its inner face 0.15 mm off it)
    whose two ends turn down past the strap's edges and lie flat on the shaft for LOOP_FOOT mm, 0.3 mm off it, following
    its surface (clay 3: they are placed from the shaft's own face, not the strap's lifted one, which stood them off with
    an air gap), stitched there (painted)."""
    zf = 0.2 + LOOP_T / 2                                           # the feet's middle (their lower face 0.2 mm off the boot) [clay 4]
    zt = ZC0 + lift + T_S / 2 + GAP + LOOP_T / 2                    # the top run's middle
    yl = W_S / 2 + GAP + LOOP_T / 2
    rb, rt = 1.3, 1.6                                               # the turn at the foot, the top corners (middle line) [mine]
    pts = [(-(yl + rb + LOOP_FOOT), zf), (-(yl + rb + LOOP_FOOT / 2), zf), (-(yl + rb), zf)]
    pts += [(-(yl + rb) + rb * math.sin(a), zf + rb - rb * math.cos(a)) for a in np.radians(np.linspace(0, 90, 4))[1:]]
    pts += [(-yl, zt - rt)]
    pts += [(-yl + rt - rt * math.cos(a), zt - rt + rt * math.sin(a)) for a in np.radians(np.linspace(0, 90, 4))[1:]]
    pts += [(y, zt) for y in np.linspace(-yl + rt, 0.0, 3)[1:-1]]
    pts = pts + [(0.0, zt)] + [(-p[0], p[1]) for p in pts[::-1]]
    S = np.array(pts)
    t = np.gradient(S, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)                          # left of the walk: away from the strap and the boot
    if nrm[len(nrm) // 2][1] < 0:
        nrm = -nrm
    xs = np.linspace(x0 - LOOP_W / 2, x0 + LOOP_W / 2, 3)

    def at(x, y, z):                                                # the feet and the turn on the shaft's face; the band on the strap's
        w = ss(zf + rb * 0.5, zt - rt, z)
        return surf(x, y, z).lerp(wear(x, y, z), w)
    top_ = [[at(x, *(p + q * LOOP_T / 2)) for x in xs] for p, q in zip(S, nrm)]
    bot_ = [[at(x, *(p - q * LOOP_T / 2)) for x in xs] for p, q in zip(S, nrm)]
    for (y, z), q, row in zip(S, nrm, bot_):
        if abs(z - zf) < 1e-6 and abs(y) >= yl + rb:
            feet_out.extend(row)
    part = ob.slab(top_, bot_, 92, 92)
    part.extend(ob.slab(bot_, top_, 92, 92, walls=""))
    return part


def smooth_path(path, keep=24):
    """Low-pass a closed path's centre line and across direction round the boot (its lowest `keep` harmonics) [clay 2]:
    the tilted ankle path crosses a new taut ring of the limb every step, and the rings' own fits differ by hundredths of
    a millimetre, which waved the strap's edge and shaded as ripples."""
    m = len(path.c)

    def lp(vs):
        A = np.array([tuple(v) for v in vs])
        F_ = np.fft.rfft(A, axis=0)
        F_[keep + 1:] = 0
        return [Vector(tuple(r)) for r in np.fft.irfft(F_, n=m, axis=0)]
    path.c = lp(path.c)
    acs = lp(path.acr)
    for i in range(m):
        t = (path.c[(i + 1) % m] - path.c[i - 1]).normalized()
        ac = (acs[i] - t * acs[i].dot(t)).normalized()
        o = t.cross(ac)
        path.acr[i] = ac
        path.out[i] = o if o.dot(path.out[i]) > 0 else -o
    seg = [(path.c[(i + 1) % m] - path.c[i]).length for i in range(m)]
    path.arc = np.concatenate([[0.0], np.cumsum(seg)])
    path.length = float(path.arc[-1])
    return path


class SmoothAcross:
    """A strap path whose 'across' direction is averaged over 12 mm along it [pass 3's]: the tilted ankle path's own
    across direction twists near the buckle, which shears the strap's edges into its folded start."""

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


def rrect(hw, hh, r, n):
    out = []
    for cx_, cy_, a0 in ((hw - r, hh - r, 0), (-(hw - r), hh - r, 90), (-(hw - r), -(hh - r), 180), (hw - r, -(hh - r), 270)):
        out += [(cx_ + r * math.cos(a), cy_ + r * math.sin(a)) for a in np.radians(np.linspace(a0, a0 + 90, n + 1))]
    return out


def half_loop(hw, hh, r, n=5):
    out = [(0.0, -hh), (-(hw - r), -hh)]
    out += [(-(hw - r) + r * math.cos(a), -(hh - r) + r * math.sin(a)) for a in np.radians(np.linspace(270, 180, n + 1))[1:]]
    out += [(-hw, hh - r)]
    out += [(-(hw - r) + r * math.cos(a), (hh - r) + r * math.sin(a)) for a in np.radians(np.linspace(180, 90, n + 1))[1:]]
    out += [(0.0, hh)]
    return out


TAB_W, TAB_T = 8.0, 1.2                                             # mm: the ring's tab [pass 3: 10; clay 3: 8, it folds round a curved side]
TAB_OFF = 0.5 + TAB_T / 2                                        # clay 4: 0.5 clear round the flat ring (0.35)


def wear_inverse(path, wear, x_lo, x_hi):
    """World point -> (x along, y across, z over the boot) in the strap's wear frame, mm, near x_lo..x_hi [clay 4]."""
    X = np.arange(x_lo, x_hi, 0.25)
    C = np.array([tuple(path.at(x * MM)[0]) for x in X])
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)

    def inv(P):
        f = ((np.array(tuple(P)) - C) * T).sum(1)
        k = int(np.argmin(np.abs(f)))
        k0 = k if (k + 1 < len(X) and f[k] * f[k + 1] <= 0) else max(k - 1, 0)
        k1 = min(k0 + 1, len(X) - 1)
        t_ = f[k0] / (f[k0] - f[k1]) if f[k0] != f[k1] else 0.0
        x = float(X[k0] + (X[k1] - X[k0]) * t_)
        c, ac, o = path.at(x * MM)
        y = (P - c).dot(-ac) / MM
        z = (P - wear(x, y, 0.0)).dot(o) / MM
        return x, y, z
    return inv


def ring_plane(path, wear, x_r, inv):
    """clay 4 [coordinator: a true flat rigid ring, a planar annulus tilted to sit as close as it can; clay 3's was bent
    to the boot through the strap's wear frame, 3.65 mm out of plane]: the plane z = a + b x + c y over the boot's
    tangent plane at the ring's middle, chosen on a grid to sit closest (the most and the mean clearance) while the bar
    clears the boot by 0.3 mm, the strap under the rear rim and the tab under the lower side [mine]."""
    O = wear(x_r, 0.0, 0.0)
    c, ac, o = path.at(x_r * MM)
    t = (path.at((x_r + 0.5) * MM)[0] - path.at((x_r - 0.5) * MM)[0]).normalized()
    ez = o.normalized()
    ex = (t - ez * t.dot(ez)).normalized()
    ey = ez.cross(ex)
    if ey.dot(-ac) < 0:
        ey = -ey

    def depth(x, y):
        q = O + (ex * x + ey * y) * MM
        hit = BOOT.ray_cast(q + ez * 0.03, -ez, 0.09)[0]
        return -((hit - O).dot(ez)) / MM if hit is not None else 0.0
    P_ = []
    for k in range(48):
        a_ = math.tau * k / 48
        for dr in (-RW, -RW / 2, 0.0, RW / 2, RW):
            x, y = (R_MID + dr) * math.cos(a_), (R_MID + dr) * math.sin(a_)
            req = G_S
            if x < 0 and abs(y) <= W_S / 2 + 0.8:                  # the strap passes under the rear rim, on its own (smoothed) face
                dp = depth(x, y)
                zf = inv(O + (ex * x + ey * y) * MM - ez * (dp * MM))[2]
                req = G_S + T_S + GAP + 0.15 - min(zf, 0.0)
            if y < 0 and abs(x) <= TAB_W / 2 + 1.5:
                req = max(req, G_S + TAB_T + TAB_OFF - TAB_T / 2 + 0.1)   # the tab folds under the lower side
            P_.append((x, y, req, depth(x, y)))
    P_ = np.array(P_)
    best = None
    for b in np.linspace(-0.3, 0.3, 121):
        for c_ in np.linspace(-0.3, 0.3, 61):
            lin = b * P_[:, 0] + c_ * P_[:, 1] + P_[:, 3]
            a = float(np.max(P_[:, 2] - lin))
            h = a + lin - P_[:, 2]
            score = float(h.max() + 0.2 * h.mean())
            if best is None or score < best[0]:
                best = (score, a, b, c_)
    _, a, b, c_ = best
    e1 = (ex + ez * b).normalized()
    e2 = ey + ez * c_
    e2 = (e2 - e1 * e2.dot(e1)).normalized()
    n_p = e1.cross(e2).normalized()
    if n_p.dot(ez) < 0:
        n_p = -n_p
    C0 = O + ez * (a * MM)
    world = lambda r, th, dz: C0 + (e1 * math.cos(th) + e2 * math.sin(th)) * (r * MM) + n_p * ((RT + dz) * MM)   # noqa: E731
    return dict(a=a, b=b, c=c_, C0=C0, n=n_p, e1=e1, e2=e2, world=world)


def build_ring(wear, x_r, info, RP, inv):
    """The ring [clay 4]: round, flat-section (4.5 wide x 3 thick, outside 44, opening 35), rigid and truly flat (a
    planar annulus, RP); and its tab (pass 3's: folded round the ring's lower side, both layers laid flat on the boot
    below it, stitched there), wrapped round the bar where the flat ring actually is."""
    rw = lambda x, y, z: wear(x_r + x, y, z)                         # noqa: E731
    SEC = rrect(RW, RT, RC, 1)
    NT = 48
    tor = ml.Part()
    grid, cen = [], []
    for k in range(NT):
        th = math.tau * k / NT
        grid.append([RP["world"](R_MID + dr, th, dz) for dr, dz in SEC])
        cen.append(RP["world"](R_MID, th, 0.0))
    NV = len(SEC)
    for a_ in range(NT):
        b_ = (a_ + 1) % NT
        for c_ in range(NV):
            d_ = (c_ + 1) % NV
            ob.quad(tor, [grid[a_][c_], grid[b_][c_], grid[b_][d_], grid[a_][d_]], grid[a_][c_] - cen[a_], 89)
    # planarity, measured on what was built: every vertex's distance from the mid plane less its own section height
    dev = max(abs((v - RP["C0"]).dot(RP["n"]) / MM - (RT + dz)) for row in grid for v, (dr, dz) in zip(row, SEC))
    # the tab, folded round the ring's lower side (the bar there runs along the strap), its two layers down the boot
    TAB_LOW = -R_MID - 20.0
    z_lo = G_S + TAB_T / 2
    z_hi = z_lo + TAB_T + GAP
    lines = []
    for x in np.linspace(-TAB_W / 2, TAB_W / 2, 5):
        th = math.atan2(-math.sqrt(R_MID ** 2 - x ** 2), x)
        xw, yc, zc = inv(RP["world"](R_MID, th, 0.0))
        xl_ = xw - x_r
        y0_, z0_ = yc, zc
        ay, az = RW + TAB_OFF, RT + TAB_OFF
        rc2 = RC + TAB_OFF
        seg = [(y, z_lo) for y in np.linspace(TAB_LOW, yc - 4.0, 8)]
        seg += [(yc - 2.0, (z_lo + zc - az) / 2), (yc - 0.6, zc - az)]
        seg += [(yc - dr, zc + dz) for dr, dz in half_loop(ay, az, rc2, n=3)][1:]
        seg += [(yc - (ay - rc2) - rc2 * math.sin(a), zc + (az - rc2) + rc2 * math.cos(a)) for a in np.radians(np.linspace(0, 90, 4))[1:]]
        seg += [(yc - ay - 1.5, zc + az - rc2 - 1.2), (yc - ay - 4.5, z_hi + 0.5), (yc - ay - 7.0, z_hi)]
        seg += [(y, z_hi) for y in np.linspace(yc - ay - 9.0, TAB_LOW + 3.0, 6)]
        # the bar's section as it lies in the strap's (y, z) frame here: the flat ring is tilted against that frame, and
        # the frame's z is read from the boot's (smoothed) face, so the bar shows tilted and sheared (12 degrees at its
        # underside); the wrap is mapped onto the bar's real section, from its four corners, so it hugs it [clay 4]
        ib, ob_, ot, it = [np.array(inv(RP["world"](R_MID + dr, th, dz))[1:]) for dr, dz in ((-RW, -RT), (RW, -RT), (RW, RT), (-RW, RT))]
        Ux = ((ob_ + ot) / 2 - (ib + it) / 2) / (2 * RW)
        Vx = ((it + ot) / 2 - (ib + ob_) / 2) / (2 * RT)
        ctr = (ib + ob_ + ot + it) / 4
        yc, zc = float(ctr[0]), float(ctr[1])
        seg2 = []
        for (y_, z_) in seg:
            dr_, dz_ = y0_ - y_, z_ - z0_
            m_ = ctr + Ux * dr_ + Vx * dz_
            w_ = 1.0 - ss(5.0, 7.5, math.hypot(dr_, dz_))
            seg2.append((y_ + (m_[0] - y_) * w_, z_ + (m_[1] - z_) * w_))
        lines.append((xl_, seg2))
    cnt = 36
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
            ru.append(rw(x, S[i, 0] + n2[0] * h, S[i, 1] + n2[1] * h))
            rd.append(rw(x, S[i, 0] - n2[0] * h, S[i, 1] - n2[1] * h))
        up.append(ru)
        dn.append(rd)
    tab = ob.slab(up, dn, 90, 90)
    tab.extend(ob.slab(dn, up, 90, 90, walls=""))
    off_free, off_strap, off_all = [], [], []                       # the ring's underside over the boot, square to the ring
    for k in range(NT):
        th = math.tau * k / NT
        for dr in (-RW, 0.0, RW):
            q = RP["world"](R_MID + dr, th, -RT)
            hit = BOOT.ray_cast(q, -RP["n"], 0.03)[0]
            d_ = (q - hit).length / MM if hit is not None else 30.0
            xw, yw, _ = inv(q)
            off_all.append(d_)
            (off_strap if abs(yw) <= W_S / 2 + 0.5 else off_free).append(d_)
    info["ring"] = dict(shape="round, flat bar, rigid and truly flat (a planar annulus)", outside_mm=2 * R_OUT, opening_mm=2 * R_IN, bar_mm=[2 * RW, 2 * RT],
                        planarity_max_dev_mm=round(dev, 4),
                        plane_over_tangent_mm=dict(a=round(RP["a"], 2), b=round(RP["b"], 4), c=round(RP["c"], 4)),
                        tilt_deg=dict(along=round(math.degrees(math.atan(RP["b"])), 1), across=round(math.degrees(math.atan(RP["c"])), 1)),
                        underside_off_boot_mm=[round(min(off_all), 2), round(max(off_all), 2)],
                        underside_off_boot_beside_strap_mm=[round(min(off_free), 2), round(max(off_free), 2)],
                        underside_off_boot_over_strap_mm=[round(min(off_strap), 2), round(max(off_strap), 2)],
                        strap="one piece: under the rear rim, up through the opening, over the front rim")
    info["ring_centre_world"] = list(RP["C0"] + RP["n"] * (RT * MM))
    info["ring_out_world"] = list(RP["n"])
    info["ring"]["faces_deg_from_front_toward_outer"] = round(math.degrees(math.atan2(RP["n"].x, RP["n"].y)), 1)
    info["tab_world"] = list(rw(0.0, -R_MID - 10.0, z_lo))
    info["ring_frame_dbg"] = [list(RP["C0"]), list(RP["e1"]), list(RP["e2"]), list(RP["n"])]
    return tor, tab


def ring_bump2(RP, inv, x_r):
    """The ankle strap's lift over the boot by x along it [clay 4]: flat under the flat ring's rear rim, one smooth rise
    through the opening, level over the front rim (0.15 mm clear), and straight back down onto the boot past it, as
    steeply as 3 mm leather bends (its middle line's radius at least 1.8 mm: about sqrt(10.4 x the lift) mm) [mine]."""
    under, over = [], []
    for k in range(96):
        th = math.tau * k / 96
        for dr in np.linspace(-RW, RW, 5):
            xu, yu, zu = inv(RP["world"](R_MID + dr, th, -RT))
            xo, yo, zo = inv(RP["world"](R_MID + dr, th, RT))
            if xu < x_r and abs(yu) <= W_S / 2 + 0.6:
                under.append((xu, zu - GAP - T_S - G_S))           # the most the strap may lift here (the rim over it)
            if xo > x_r and abs(yo) <= W_S / 2 + 0.6:
                over.append((xo, zo + GAP - G_S + 0.05))           # the least it must lift (it over the rim)
    xa = max(x for x, _ in under)
    xb = min(x for x, _ in over)
    xc = max(x for x, _ in over)
    H = max(v for _, v in over)
    # clay 5 [coordinator: the strap crossed the ring in two knife-sharp steps; thick leather ramps gently, an S-ramp
    # about 12-15 mm each side of the rim, curvature continuous, back onto the shaft over the same length]: one quintic
    # ease up through the opening (from the rear rim's edge to the front rim's, 15 mm) and one down past the front rim
    # over 14 mm [mine], level only over the rim itself; the quintic's curvature is zero at both its ends, so the strap's
    # surface has no crease line where a ramp meets the level or the shaft
    D = 14.0

    def S5(u):
        u = min(1.0, max(0.0, u))
        return u * u * u * (u * (6 * u - 15) + 10)

    def f(x):
        if x <= xa or x >= xc + D:
            return 0.0
        if x < xb:
            return H * S5((x - xa) / (xb - xa))
        if x <= xc:
            return H
        return H * (1.0 - S5((x - xc) / D))
    clash = [(round(x - x_r, 1), round(v - f(x), 2)) for x, v in under if f(x) > v] + [(round(x - x_r, 1), round(f(x) - v, 2)) for x, v in over if f(x) < v]
    return f, H, dict(rise_from_mm=round(xa - x_r, 1), level_from_mm=round(xb - x_r, 1), front_rim_edge_mm=round(xc - x_r, 1),
                      down_by_mm=round(xc + D - x_r, 1), back_on_boot_past_front_rim_mm=round(D, 1), clashes=clash[:8]), (xa, xb, xc, D)


if "debug" in ARGS:
    _ln = strap_line(300.0, lambda x: 0.0)
    for lab_ in ("chape", "lower", "tail"):
        rows_ = [(round(x if lab_ != "tail" else x - 300.0, 2), round(z - t / 2, 3), round(z + t / 2, 3)) for x, z, t, l in _ln if l == lab_
                 and 12.0 <= (x if lab_ != "tail" else x - 300.0) <= 30.0]
        print("DBG layer", lab_, rows_)
straps, keepers, prongs = {}, ml.Part(), ml.Part()
buckles, ring_part, tab_part, loops_part = ml.Part(), ml.Part(), ml.Part(), ml.Part()
info = {}
standoff, bridging = {}, {}
for name in ("top", "ankle"):
    if name == "top":                                               # level round a plumb axis
        s_fix = SHAFT_T.s_at_z(Z(TOP_C))
        path = ob.Path(SHAFT_T, lambda ph, s_fix=s_fix: s_fix, phi0=PHI_B, per_turn=360)
    else:                                                           # evenly tilted, lower at the front [source]
        path = SmoothAcross(smooth_path(ob.Path(SHAFT_A, lambda ph: SHAFT_A.s_at_z(Z(hc_ankle(ph))), phi0=PHI_B, per_turn=360)))
    L = path.length / MM
    wear = wear_on(path, span=(26.0 if name == "top" else 42.0), period=L, taut=(name == "ankle"))   # the ankle's wider: the ring's tab hangs below the strap
    surf = surf_on(path)
    x_zip = x_facing(path, Vector((-1.0, 0.0, 0.0)))
    x_back = x_facing(path, Vector((0.0, -1.0, 0.0)))
    skip = []                                                       # (from, to) mm along the strap where it does not lie on the boot itself
    if name == "ankle":                                             # one piece through the ring, front-inner [source; clay 3]
        x_r = x_facing(path, Vector((-math.sin(math.radians(RING_DEG)), math.cos(math.radians(RING_DEG)), 0.0)))
        inv = wear_inverse(path, wear, x_r - 40.0, x_r + 40.0)
        RP = ring_plane(path, wear, x_r, inv)
        tor, tab = build_ring(wear, x_r, info, RP, inv)
        ring_part.extend(tor)
        tab_part.extend(tab)
        info["ring"]["x_from_buckle_mm"] = round(x_r, 1)
        bump, lift_max, binfo, (xa_, xb_, xc_, D_) = ring_bump2(RP, inv, x_r)
        info["ring"]["strap_lift_over_front_rim_mm"] = round(lift_max, 2)
        info["ring"]["strap_path"] = binfo
        # clay 4 [coordinator: a ridge across the strap at the ring and its edges rippling]: over the ring the strap
        # lies on the flat ring's top plane, not at one height over the boot. clay 5: the plane is tilted across the
        # strap too (up to 5 mm lower at one edge than the level the ramps reached), and blending to it over the
        # ramps made creases; now each lane's ramp climbs to that lane's own height on the plane (taken at the rim's
        # middle), with the same quintic ease, and only over the rim does it follow the plane exactly [mine]
        top_c, n_ = RP["C0"] + RP["n"] * (2 * RT * MM), RP["n"]
        x_ref = (xb_ + xc_) / 2

        def _h(x, y, _w=wear):
            p0 = _w(x, y, 0.0)
            od = _w(x, y, 1.0) - p0
            den = od.dot(n_)
            return (top_c - p0).dot(n_) / den + GAP - G_S + 0.05 if abs(den) > 1e-9 else lift_max

        _P = {}

        def _Py(y):
            k = round(y, 3)
            if k not in _P:
                _P[k] = _h(x_ref, y)
            return _P[k]
        P0 = _Py(0.0)
        bump_c = lambda x, _b=bump, _H=lift_max: _b(x) / _H * P0      # noqa: E731  the middle lane's ramps

        def _extra(x, y, _b=bump, _H=lift_max):
            w = _b(x) / _H
            if w <= 0.0:
                return 0.0
            v = min(ss(xb_ - 4.0, xb_, x), 1.0 - ss(xc_, xc_ + 4.0, x))
            tgt = _Py(y) if v <= 0.0 else (1 - v) * _Py(y) + v * _h(x, y)
            return w * tgt - bump_c(x)

        def wear_r(x, y, z, _w=wear):
            return _w(x, y, z + _extra(x, y))
        bump = bump_c
        straps[name] = ribbon2(strap_line(L, bump, fine=[(xa_ - 3.0, xc_ + D_ + 3.0, 0.6)]), wear_r, 86, L)
        skip.append((x_r - R_OUT - 2.0, xc_ + D_ + 2.0))
        loop_xs = [x_back - 16.0]
    else:
        straps[name] = ribbon2(strap_line(L, lambda x: 0.0), wear, 86, L)
        loop_xs = [x_back, x_zip - 26.0, L - 62.0]                  # clay 2: a third loop front-outer, ahead of the buckle [reviewer]
    keepers.extend(keeper(wear, 0.0))
    pr, pinfo = prong(wear)
    prongs.extend(pr)
    buckles.extend(buckle(wear))
    feet = []
    for xl in loop_xs:
        loops_part.extend(shaft_loop(wear, surf, xl, 0.0, feet))
    feet_off = [(q - BOOT.find_nearest(q)[0]).length / MM for q in feet]
    # the strap's lower face over the boot where it lies on it (away from the buckle, the ring and the loops), every 4 mm
    ds, hi_ = [], []
    for x in np.arange(SLOT_X + 30.0, L - 52.0, 4.0):
        if any(a_ <= x <= b_ for a_, b_ in skip) or any(abs(x - xl) < LOOP_W for xl in loop_xs):
            continue
        for y in LANES:
            q = wear(x, y, ZC0 - T_S / 2)
            hit = BOOT.find_nearest(q)[0]
            ds.append((q - hit).length / MM)
            if ds[-1] > 1.0:
                hi_.append((round(x), y))
    if hi_:
        _o = [path.at(x_ * MM)[2] for x_, _ in hi_]
        _deg = sorted(round(math.degrees(math.atan2(o_.x, o_.y))) for o_ in _o)
        bridging[name] = dict(samples_over_1mm=len(hi_), lanes=sorted(set(y for _, y in hi_)),
                              facing_deg_from_front_toward_outer=[_deg[0], _deg[-1]])
    if "debug" in ARGS and name == "ankle":
        P_ = [wear(x, -15.0, 0.0) for x in np.arange(x_r + 15.0, x_r + 75.0, 1.0)]
        print("DBG edge z mm", [round(p_.z / MM, 2) for p_ in P_])
        print("DBG edge 2nd diff", [round(((P_[i - 1] + P_[i + 1]) / 2 - P_[i]).length / MM, 3) for i in range(1, len(P_) - 1)])
        for x in np.arange(x_r - 80.0, x_r + 81.0, 3.0):
            row = []
            for y in (-15.0, -7.5, 0.0, 7.5, 15.0):
                q = wear(x, y, 0.0)
                row.append(round((q - BOOT.find_nearest(q)[0]).length / MM, 2))
            c_, ac_, o_ = path.at(x * MM)
            print("DBG ank", round(x - x_r, 1), row, [round(v, 3) for v in ac_], [round(v, 3) for v in o_])
    standoff[name] = dict(min=round(min(ds), 2), max=round(max(ds), 2), p95=round(float(np.percentile(ds, 95)), 2), samples=len(ds))
    tl = [tail_gap(xr) for xr in np.arange(0.5, TAIL_END - W_S / 2, 0.25)]
    _roll_top = wear(X_ROLL, 0.0, ROLL_Z + ROLL_R)
    info[name] = dict(height_cm=(TOP_C if name == "top" else dict(front=hc_ankle(0.0), back=hc_ankle(math.pi))),
                      round_boot_mm=round(L, 1),
                      buckle_world=list(wear(0.0, 0.0, BAR_Z)), frame_mid_world=list(wear(X_ROLL / 2, 0.0, BAR_Z)),
                      keeper_world=list(wear(KEEP_X, 0.0, Z_T_K)), tail_tip_world=list(wear(L + TAIL_END - 1.0, 0.0, tail_z(TAIL_END - 1.0))),
                      out_world=list(path.at(0.0)[2]), zip_world=list(wear(x_zip, 0.0, 0.0)),
                      loops_world=[list(wear(xl, 0.0, 0.0)) for xl in loop_xs], back_world=list(wear(x_back, 0.0, 0.0)),
                      tail_gap_over_layer_under_it_mm=[round(min(tl), 2), round(max(tl), 2)],
                      prong=dict(underside_over_roller_top_mm=round(((pinfo["contact"] - _roll_top).length / MM) - PR, 2),
                                 tip_past_roller_middle_mm=PRONG_PAST, straight_run_mm=round((pinfo["tip"] - pinfo["start"]).length / MM, 1)),
                      loop_feet_off_shaft_mm=[round(min(feet_off), 2), round(max(feet_off), 2)], loop_foot_mm=LOOP_FOOT)
    zs_ = [wear(x, 0.0, ZC0).z for x in np.arange(0.0, L, 5.0)]
    info[name]["middle_height_cm_min_max"] = [round(min(zs_) / CM, 2), round(max(zs_) / CM, 2)]
report["straps"] = info
report["strap_standoff_from_shaft_mm"] = standoff
report["strap_bridging_hollows_over_1mm"] = bridging

# ---- paint guides: the side panels' U seams below the ankle strap [source] and the inner zip [the closed shaft] ---------
guides = []


def on_boot(deg, h):
    ph = math.radians(deg)
    d = Vector((math.sin(ph), math.cos(ph), 0.0))
    o = Vector((F["cx"](h) * CM, yc_(h) * CM, Z(h))) + d * 0.25
    hit = BOOT.ray_cast(o, -d, 0.3)[0]
    return [round(c, 5) for c in hit] if hit is not None else None


for side_deg in (50.0, -50.0):                                      # front-outer and front-inner quarters [source]
    top_h = hc_ankle(math.radians(side_deg)) - W_S / 20 - 0.4
    half_deg, bot_h = 17.0, 8.6                                     # [mine]: the U's bottom 2 cm over the welt
    curve = [(side_deg - half_deg, h) for h in np.linspace(top_h, bot_h + 1.6, 8)]
    curve += [(side_deg - half_deg * math.cos(a), bot_h + 1.6 - 1.6 * math.sin(a)) for a in np.radians(np.linspace(0, 180, 13))[1:-1]]
    curve += [(side_deg + half_deg, h) for h in np.linspace(bot_h + 1.6, top_h, 8)]
    pts = [p for p in (on_boot(d_, h_) for d_, h_ in curve) if p]
    pts = [[round(float(c), 5) for c in q] for q in chaikin(pts, 3)]   # clay 2: a smooth curve [reviewer: wobbly]
    pts = [list(BOOT.find_nearest(Vector(q))[0]) for q in pts]      # back onto the surface
    guides.append(dict(name="side panel U seam", quarter="front-outer" if side_deg > 0 else "front-inner", points_left_boot=pts))
zip_pts = [p for p in (on_boot(-90.0, h) for h in np.linspace(TOP_H - 0.5, 8.0, 40)) if p]
guides.append(dict(name="inner zip (painted: tape, teeth, pull)", quarter="inner", points_left_boot=zip_pts,
                   why="a closed shaft 31-33 cm round at the ankle [measured below] cannot pass a heel; the source shows a zip strip on the inner side"))
report["paint_guides"] = guides

# ---- objects: the left boot, then the same mirrored ----------------------------------------------------------------
PIECES = (("TT_BootUpper", upper, None), ("TT_BootLining", lining, None), ("TT_BootSole", sole, 50), ("TT_BootHeel", heel, 50),
          ("TT_BootTopStrap", straps["top"], 60), ("TT_BootAnkleStrap", straps["ankle"], 60), ("TT_BootKeepers", keepers, 60),
          ("TT_BootBuckles", buckles, 50), ("TT_BootProngs", prongs, 50), ("TT_BootRing", ring_part, None),
          ("TT_BootRingTab", tab_part, 60), ("TT_BootStrapLoops", loops_part, 60))
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
made, tris = {}, {}


def tri_split(part):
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
report["vertices"] = {n: len(made[n].verts) for n in made}
report["new_vertices"] = dict(total=sum(len(made[n].verts) for n in made),
                              note="every vertex is generated by this script; nothing of the example's vertices, UVs or weights is used")
report["front_and_zip"] = ("closed front, one shell from toe to top, no laces and no opening; the side panels' U seams and an inner-side "
                           "zip (tape, teeth, pull) are paint guides only: the shaft is 31-33 cm round at the ankle and could not pass a heel without it")
report["skinning"] = "not yet: left for the next stage (weights from the body by the pipeline's transfer); no pose check run"
report["example_tris_total_without_laces"] = sum(STUDY["parts"][k]["triangles_pair"] for k in ("inner", "sole", "shaft", "tread"))

# ---- checks ---------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
if "debug" in ARGS:
    _tr = {n: BVHTree.FromPolygons(V, Fc, all_triangles=True) for n, (V, Fc) in meshes.items()}
    _sets = {n: ml.keyed(*meshes[n]) for n in meshes}

    def _where(n, i):
        V, Fc = meshes[n]
        c = sum((Vector(V[k]) for k in Fc[i]), Vector()) / len(Fc[i])
        return [round(c.x * 1000, 1), round(c.y * 1000, 1), round(c.z * 1000, 1)]
    for n in meshes:
        hits = [(p, q) for p, q in _tr[n].overlap(_tr[n]) if p < q and not (_sets[n][p] & _sets[n][q])]
        if hits:
            print("DBG self", n, [(_where(n, p), _where(n, q)) for p, q in hits[:10]])
    _fr = [Vector(v) for v in info["ring_frame_dbg"]]

    def _loc(n, i):
        V, Fc = meshes[n]
        c = sum((Vector(V[k]) for k in Fc[i]), Vector()) / len(Fc[i])
        d = (c - _fr[0]) / MM
        return [round(d.dot(_fr[1]), 1), round(d.dot(_fr[2]), 1), round(d.dot(_fr[3]), 2)]
    if ("TT_BootAnkleStrap", "TT_BootRing") in pairs:
        hits = [(p, q) for p, q in _tr["TT_BootAnkleStrap"].overlap(_tr["TT_BootRing"]) if _where("TT_BootRing", q)[0] > 0]
        print("DBG ringlocal", [(_loc("TT_BootAnkleStrap", p), _loc("TT_BootRing", q)) for p, q in hits[:30]])
    for (a, b), v in pairs.items():
        hits = _tr[a].overlap(_tr[b])
        print("DBG pair", a, b, [(_where(a, p), _where(b, q)) for p, q in hits[:8]])
report["crossings_with_visible_body"] = {n: len(BVHTree.FromPolygons(V, Fc, all_triangles=True).overlap(SKIN)) for n, (V, Fc) in meshes.items()}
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
for n in made:
    V, Fp = ml.world_mesh(bpy.data.objects[n], False)
    edges_ = open_edges(V, [tuple(f) for f in Fp])
    loose = 0
    for a, b in edges_:
        m = (V[a] + V[b]) / 2
        near = min(((m - trees[o].find_nearest(m)[0]).length for o in made if o != n), default=1.0)
        if n == "TT_BootUpper":
            mm_ = Vector((abs(m.x), m.y, m.z))
            near = min(near, (mm_ - BOOT.find_nearest(mm_)[0]).length)
        loose += near > 1.0 * MM
    raw[n] = dict(open_edges=len(edges_), not_against_another_piece=loose)
report["open_edges"] = raw

# the top: its height, and the gap from the turned-in lip to the leg all round, by side
top_in = [p - hdir(p, ctop) * (LIP * MM) for p in top]
gaps = np.array([(p - SKIN.find_nearest(p)[0]).length / MM for p in top_in])
sect = {}
for nm_, lo, hi in (("front", 330, 30), ("outer", 60, 120), ("back", 150, 210), ("inner", 240, 300)):
    a_ = np.degrees(TH) % 360
    s_ = (a_ >= lo) & (a_ < hi) if lo < hi else (a_ >= lo) | (a_ < hi)
    sect[nm_] = [round(float(gaps[s_].min()), 1), round(float(gaps[s_].max()), 1)]
report["shaft_top"] = dict(height_cm=round((max(p.z for p in top) + H0) / CM, 2), inner_gap_to_leg_mm=[round(float(gaps.min()), 1), round(float(gaps.max()), 1)],
                           by_side_mm=sect, example_lining_gap_mm=STUDY["top_edge"]["lining_gap_to_leg_mm"])
_up = [v for v in made["TT_BootUpper"].verts if v.x > 0]
report["upper_nearest_visible_skin_mm"] = round(min((v - SKIN.find_nearest(v)[0]).length / MM for v in _up), 1)
_sv = [v for v in made["TT_BootSole"].verts + made["TT_BootHeel"].verts if v.x > 0]
_ball, _heel = 7.0, -8.5                                            # cm: the study's stations


def _col(y_cm, names):                                              # the lowest and highest z of a piece about y (cm), within 6 mm
    vs = [v for n_ in names for v in made[n_].verts if v.x > 0 and abs(v.y / CM - y_cm) < 0.6]
    return (min(v.z for v in vs) / MM, max(v.z for v in vs) / MM) if vs else (None, None)


_b = _col(_ball, ["TT_BootSole"])
_h = _col(_heel, ["TT_BootSole", "TT_BootHeel"])
_arch = [v for v in made["TT_BootSole"].verts if v.x > 0 and BREAST_TOP + 0.5 < v.y / CM < 2.0]
report["sole_as_built_mm"] = dict(footbed_top_at_ball=round(float(ZT(_ball)) * 10, 1), underside_at_ball=round(_b[0], 1),
                                  thick_at_ball_lugs_included=round(float(ZT(_ball)) * 10 - _b[0], 1),
                                  footbed_top_at_heel=round(float(ZT(_heel)) * 10, 1), underside_at_heel=round(_h[0], 1),
                                  heel_lift_over_ball=round((float(ZT(_heel)) - float(ZT(_ball))) * 10, 1),
                                  arch_gap_to_ground_min=round(min(v.z for v in _arch) / MM, 1) if _arch else None,
                                  lowest_z_mm=round(min(v.z for v in _sv) / MM, 2))


def stack_mm(centre, radius=0.035):
    c = Vector(centre)
    best = 0.0
    for n in ("TT_BootBuckles", "TT_BootProngs", "TT_BootTopStrap", "TT_BootAnkleStrap", "TT_BootKeepers"):
        for v in made[n].verts:
            if v.x > 0 and (v - c).length < radius:
                best = max(best, (v - BOOT.find_nearest(v)[0]).length / MM)
    return round(best, 2)


_rv = np.array([tuple(v) for v in made["TT_BootRing"].verts if v.x > 0])
report["hardware_mm"] = dict(ring_span_measured=round(float(max(np.max(np.linalg.norm(_rv - v, axis=1)) for v in _rv)) / MM, 1),
                             ring_top_off_boot_max=round(max((Vector(tuple(v)) - BOOT.find_nearest(Vector(tuple(v)))[0]).length for v in _rv) / MM, 2),
                             ring_underside_off_boot_beside_strap=info["ring"]["underside_off_boot_beside_strap_mm"],
                             buckle=dict(frame_across=BK_ACROSS, frame_along=BK_ALONG, wire_d=2 * BK_ROD, roller_d=2 * ROLL_R, chape_skived_to=T_C,
                                         prong_d=2 * PR, prong_eye_wrap_deg=250, tail_hole_mm=[round(HOLE[1] - HOLE[0], 1), LANES[K_MID + 1] - LANES[K_MID]],
                                         chape_slot_mm=LANES[K_MID + 1] - LANES[K_MID]),
                             buckle_stack_off_boot=dict(top=stack_mm(info["top"]["buckle_world"]), ankle=stack_mm(info["ankle"]["buckle_world"])),
                             strap=dict(width=W_S, thick=T_S, gap=G_S, chape_length=FOLD_TIP, keeper_w=KEEP_W, keeper_t=KEEP_T,
                                        tail_past_keeper=TAIL_END - KEEP_RUN[1], tip="rounded"),
                             loops=dict(width=LOOP_W, thick=LOOP_T, feet=LOOP_FOOT), tab=dict(width=TAB_W, thick=TAB_T))


def mirror_diff(n):
    V = list(made[n].verts)
    L_ = [v for v in V if v.x > 1e-6]
    R_ = [v for v in V if v.x < -1e-6]
    kd = KDTree(len(R_))
    for i, v in enumerate(R_):
        kd.insert(v, i)
    kd.balance()
    return round(max(kd.find(Vector((-v.x, v.y, v.z)))[2] for v in L_) / MM, 4), len(L_), len(R_)


report["mirror_diff_mm_left_right_counts"] = {n: mirror_diff(n) for n in made}


# ---- the shaft's stand-off from the leg by height, beside the example's (phan-study.json gap_lining_to_leg) -------------
def leg_gaps(level_cm):
    """The lining's gap to the visible leg (mm) at a height, by side: rays from the leg's middle at that height."""
    z_ = Z(level_cm)
    sk = [Vector(tuple(v)) for v in _BVA if v[0] > 0.02 and abs(v[2] - z_) < 0.008]
    if len(sk) < 8:
        return None
    lc = sum(sk, Vector()) / len(sk)
    lc.z = z_
    Lt = BVHTree.FromPolygons(*ml.world_mesh(bpy.data.objects["TT_BootLining"], True), all_triangles=True)
    out = {}
    for nm_, deg in (("front", 0), ("outer", 90), ("back", 180), ("inner", 270)):
        best = None
        for dd in range(-20, 21, 5):
            a_ = math.radians(deg + dd)
            d_ = Vector((math.sin(a_), math.cos(a_), 0.0))
            h_leg = SKIN.ray_cast(lc, d_, 0.2)
            h_lin = Lt.ray_cast(lc, d_, 0.25)
            if h_leg[0] is not None and h_lin[0] is not None:
                g_ = (h_lin[3] - h_leg[3]) / MM
                best = g_ if best is None else min(best, g_)
        out[nm_] = round(best, 1) if best is not None else None
    return out


_BVA = np.array([tuple(v) for v in BV])
_exg = {r["z_cm"]: r["lining_to_leg_mm"] for r in STUDY["gap_lining_to_leg"]}
report["lining_gap_to_leg_by_height_mm"] = {str(h_): dict(ours=leg_gaps(h_), example={k: (round(v, 1) if v is not None else None) for k, v in _exg.get(h_, {}).items()
                                                                                    if k in ("front", "outer", "back", "inner")})
                                              for h_ in range(12, 28)}

# ---- the zip question: can the foot pass the shaft without an opening? ----------------------------------------------
def body_girth(origin, normal):
    """The taut girth (convex hull perimeter, mm) of the body's left leg and foot cut by a plane."""
    o, n = np.array(origin), np.array(normal) / np.linalg.norm(normal)
    V = np.array([tuple(v) for v in BV])
    d = (V - o) @ n
    pts = []
    for f in BF:
        for a_, b_ in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            if d[a_] * d[b_] < 0 and V[a_][0] > 0.02 and V[b_][0] > 0.02:
                t_ = d[a_] / (d[a_] - d[b_])
                pts.append(V[a_] + (V[b_] - V[a_]) * t_)
    if len(pts) < 3:
        return None
    P = np.array(pts)
    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.cross(n, e1)
    q = [(float(p @ e1), float(p @ e2)) for p in P]
    h = ob.hull2d(q)
    return sum(math.dist(h[i], h[i - 1]) for i in range(len(h))) / MM


_Vb = np.array([tuple(v) for v in BV])
_lf = _Vb[(_Vb[:, 0] > 0.02) & (_Vb[:, 2] < 0.04)]
_heel_pt = _lf[np.argmin(_lf[:, 1])]                                # the back of the heel, low
best_g = None
for ang in range(25, 71, 2):                                        # planes through the heel's back, across the foot, tilted up to the instep
    a_ = math.radians(ang)
    g_ = body_girth(_heel_pt, (0.0, -math.sin(a_), math.cos(a_)))
    if g_ and (best_g is None or g_ < best_g[0]):
        best_g = (round(g_, 1), ang)
_shaft_rows = [g for z_, g in LINING_GIRTH_MM if z_ > 9.0]
_narrow = min(_shaft_rows)
report["zip_question_mm"] = dict(
    shaft_opening_girth_narrowest=_narrow, at_h_cm=next(z_ for z_, g in LINING_GIRTH_MM if g == _narrow),
    top_opening_girth=LINING_GIRTH_MM[0][1],
    body_heel_to_instep_girth=best_g[0], plane_tilt_deg=best_g[1],
    verdict=("the foot passes: no zip needed" if _narrow >= best_g[0] + 10 else
             "the foot cannot pass the narrowest shaft row: an inner-side zip (paint guide) is needed"),
    rows=LINING_GIRTH_MM)

# ---- the comparison with the example, measured the same way (tools/boot_measure.py) --------------------------------------
import boot_measure as bmz  # noqa: E402


def arr(names):
    Vs, Es, nn = [], [], 0
    for n_ in names:
        V, E = bmz.mesh_arrays(bpy.data.objects[n_], select=lambda V: V[:, 0] > 0)
        Vs.append(V)
        Es.append(E + nn)
        nn += len(V)
    return np.concatenate(Vs), np.concatenate(Es)


VU, EU = arr(["TT_BootUpper"])
VB_, EB_ = arr(["TT_BootUpper", "TT_BootSole", "TT_BootHeel"])
ours = [r for r in (bmz.ring(VU, EU, zc / 100) for zc in range(1, 28)) if r]
ex = STUDY["rings_upper_outer"]
cmp_ = {}
for key in ("width_mm", "depth_mm", "girth_mm"):
    c = bmz.compare_tables(ex, [r for r in ours if r["z_cm"] >= 11.0], key)
    cmp_[key + "_shaft_11_to_27cm"] = c
for key in ("width_mm",):
    cmp_[key + "_foot_6_to_10cm"] = bmz.compare_tables(ex, [r for r in ours if r["z_cm"] < 11.0], key)
rad = []
exd = {r["z_cm"]: r for r in ex}
for r in ours:
    if r["z_cm"] >= 11 and r["z_cm"] in exd:
        for a in ("0", "90", "180", "270"):
            if r["radii_mm"][a] and exd[r["z_cm"]]["radii_mm"][a]:
                rad.append(r["radii_mm"][a] - exd[r["z_cm"]]["radii_mm"][a])
cmp_["radii_front_outer_back_inner_about_own_centre_mm"] = dict(max_abs=round(float(np.max(np.abs(rad))), 1), mean=round(float(np.mean(rad)), 1))
zs = np.arange(0.001, TOP_H * CM + 0.0005, 0.002)
ys = np.arange(-0.135, 0.165, 0.005)
xs = np.arange(0.04, 0.17, 0.002)
side_sil = bmz.side_silhouette(VB_, EB_, zs, ys)
front_sil = bmz.front_silhouette(VB_, EB_, zs, xs)
report["side_silhouette_mm"] = side_sil
report["front_silhouette_mm"] = front_sil


def sil_diff(a_rows, b_rows, cols):
    ad = {r[0]: r for r in a_rows}
    out = {c: [] for c in cols}
    for r in b_rows:
        if r[0] in ad:
            for ci, c in enumerate(cols):
                out[c].append(r[ci + 1] - ad[r[0]][ci + 1])
    return {c: dict(max_abs=round(float(np.max(np.abs(v))), 1), mean=round(float(np.mean(v)), 1)) for c, v in out.items() if v}


exs, exf = STUDY["side_silhouette_mm"], STUDY["front_silhouette_mm"]
cmp_["side_back_front_y_by_height_mm"] = sil_diff(exs["by_height_z_yback_yfront"], side_sil["by_height_z_yback_yfront"], ("back_y", "front_y"))
cmp_["side_top_z_by_y_mm"] = sil_diff([r[:2] for r in exs["by_y_ztop_zbottom"]], [r[:2] for r in side_sil["by_y_ztop_zbottom"]], ("top_z",))
cmp_["front_x_by_height_mm"] = sil_diff(exf["by_height_z_xin_xout"], front_sil["by_height_z_xin_xout"], ("inner_x", "outer_x"))
_tip = float(VU[:, 1].max())
_PT = bmz.cut(VU, EU, 1, _tip - 0.03)
cmp_["toe_box_top_cm_3cm_behind_upper_tip"] = dict(ours=round(float(_PT[:, 2].max()) * 100, 2), example=STUDY["toe"]["toe_box_top_cm_3cm_behind_upper_tip"])
cmp_["upper_tip_y_cm"] = dict(ours=round(_tip * 100, 2), example=STUDY["toe"]["upper_tip_y_cm"])
cmp_["boot_length_mm"] = dict(ours=round(float(VB_[:, 1].max() - VB_[:, 1].min()) * 1000, 1), example=STUDY["size"]["length_mm"])
cmp_["boot_y_range_mm"] = dict(ours=[round(float(VB_[:, 1].min()) * 1000, 1), round(float(VB_[:, 1].max()) * 1000, 1)], example=STUDY["size"]["y_mm"])
cmp_["boot_width_mm"] = dict(ours=round(float(VB_[:, 0].max() - VB_[:, 0].min()) * 1000, 1), example=STUDY["size"]["width_mm"])
cmp_["height_mm"] = dict(ours=round(float(VB_[:, 2].max()) * 1000, 1), example=STUDY["size"]["height_mm"], example_shaft=STUDY["top_edge"]["shaft_top_cm"] * 10)
_exs = STUDY["sole_plan"]
_e_ball = next(p for p in _exs if p["y_mm"] == 65)
_e_heel = next(p for p in _exs if p["y_mm"] == -85)
cmp_["sole_and_heel_against_the_source"] = dict(
    sole_at_ball_mm=dict(ours=report["sole_as_built_mm"]["thick_at_ball_lugs_included"], source="29-33 [pack, boots-clay.json pass 3]"),
    heel_ground_to_footbed_mm=dict(ours=report["sole_as_built_mm"]["footbed_top_at_heel"], source="58-60"),
    heel_block_share_of_sole_length=dict(ours=report["heel_cm"].get("block_share_of_sole_length"), source="0.27-0.29"),
    toe_box_top_cm=dict(ours=round(float(_PT[:, 2].max()) * 100, 2), source=6.0), sole_length_cm=dict(ours=report["sole_cm"]["length"], pack=24.3))
cmp_["sole_mm_example_platform"] = dict(ours=report["sole_as_built_mm"],
                       example=dict(welt_top_at_ball=_e_ball["sole_top_mm"], welt_top_at_heel=_e_heel["sole_top_mm"],
                                    tread_bottom_at_ball=STUDY["sole"]["tread_bottom_at_ball_mm"], tread_bottom_at_heel=STUDY["sole"]["tread_bottom_at_heel_mm"],
                                    thick_at_ball=round(_e_ball["sole_top_mm"] - (STUDY["sole"]["tread_bottom_at_ball_mm"] or 0), 1),
                                    thick_at_heel=round(_e_heel["sole_top_mm"] - (STUDY["sole"]["tread_bottom_at_heel_mm"] or 0), 1),
                                    heel_lift_over_ball=round(_e_heel["sole_top_mm"] - _e_ball["sole_top_mm"], 1)))
cmp_["rings_ours"] = [{k: r[k] for k in ("z_cm", "width_mm", "depth_mm", "girth_mm", "centre_cm")} for r in ours]
cmp_["rings_example"] = [{k: r[k] for k in ("z_cm", "width_mm", "depth_mm", "girth_mm", "centre_cm")} for r in ex]
report["comparison"] = cmp_
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "boots-v2-clay.json").write_text(json.dumps(report, indent=1, default=lambda v: [round(x, 5) for x in v]) + "\n", encoding="utf-8")
for k, v in report.items():
    if k not in ("side_silhouette_mm", "front_silhouette_mm", "paint_guides"):
        print(f"OUT {k}: {json.dumps(v, default=lambda v: [round(x, 5) for x in v])[:1500]}")
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print("OUT saved", bpy.data.filepath)
