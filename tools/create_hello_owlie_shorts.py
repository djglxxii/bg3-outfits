"""Mosh Pit stage 3a, step 1: the cutoffs' shell, low-rise, with raw diagonal leg openings.

The plan (projects/mosh-pit/review/stage1-plan.md §4.2) and the fit diagram (reference/game/mosh-pit/
01-body-fit-diagram.png, 1 px = 1 mm on HUM_F; heights there are over the bare sole, which sits H0 under z 0):
- low-rise waist: 108.2 cm at the front centre, rising to 112.3 at the sides, 111.0 at the back [diagram, the
  outline's centre per 10 mm column]
- raw leg openings cut on a diagonal, rising to the outer thigh: since 2026-11-28 the turnaround's (03), front
  93.5-99.3, back 93.0-97.6 (HEM below); the diagram's (102.0 outer, 94.5 inner) put the outer side 2.5-3 cm high
  and read, with the tight seat, as "a bikini" to the user.
- crotch at 96.0 (z 0.953) [diagram].
- denim, not knit (the user, 2026-11-28: "the material is jean material so they need to have more thickness to them
  ... jeans aren't that type of material"): --fit=denim eases the shell off the skin, and below the seat and the
  belly the cloth falls nearly plumb (meshlib.fall_floor) instead of following the skin in, so the seat's hem bridges
  the gluteal fold. The raw edge's lip is 2 mm thick.

Built as the Derethee shorts (tools/create_dorothy_shorts.py, passed in game): a pelvis tube from the waistband to
a hip ring, a U-shaped crotch seam on x = 0, and per leg an annulus from [half the hip ring + the seam] down to the
hem; every free vertex relaxes as a taut membrane along its own ray, against the body at its offset. What's new:
- the hip ring isn't level. The outer hems (z 1.003-1.013) stand above Derethee's ring (1.00), so the ring rises
  from 1.00 at the front and back centre, where the seam ends, to 1.00 + RING_RISE at the sides [mine].
- the waist and the hems are read from the diagram per x, front and back, and solved onto the skin point by point
  (the height depends on where the ray meets the skin, the point on the height).
- offsets (FITS): --fit=denim (the default since 2026-11-28; waistband 6 mm, its top 5; hips 7, seat 9, leg openings
  7, the hem up to 25 off the skin, plus the fall), --fit=plan, the plan's table (waistband 5 mm, its top 4.5; hips 6,
  seat 7, leg openings 5), or --fit=tight, the spec's ease (waist top 2.5, 3 elsewhere, openings 3.5).
- the raw edge is a lip: 2 mm thick, turned 4 mm in, no hem. The waistband's top is turned as Derethee's.
- left first, the right half's faces mirrored face for face; the right half's own hem heights move its vertices
  but not the topology, so the backs can share mirrored UVs (plan §5.5).

Not yet: pockets, coin pocket, fly, yoke, loops, fringe, pocket bags (step 2, after this shell's review).

Objects (HO_Top): HO_Cutoffs (material HO_Top). Region tags (HO_Region): waistband 1, seat and front 2, legs 3,
waist facing 4, hem lip 5.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_cutoffs.py -- [--fit=plan|tight] [--save]

To save a change, run tools/create_mosh_pit_belt.py -- --save, which runs this script and then rebuilds the belt
loops over the belt; saved from here, the loops cross the belt and the export refuses them.
"""
import json
import math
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
# The shell the user approved on 2026-11-29 ("yes, save the shell and move on to the details") is the default: the
# Sugewa fit's offsets, the leg openings as one flat cut through each leg's tube and the waist, both measured from
# the reference pack's four painted views (docs/reference-pack-workflow.md), and the seat of the S4 cut. Since
# later that day the waist is a flat cut too (--waist=plane; --waist=pack is the traced one). An option
# given on the command line wins; the earlier shells are --fit=denim --hem=turnaround --waist=diagram
# --hem-max-back=25 --seam-slab-back=35 (A), or --hem=sugewa (S4).
for _d in ("--fit=sugewa", "--hem=pack", "--waist=plane", "--hem-max-back=4", "--seam-slab-back=12"):
    if not any(a.startswith(_d.split("=")[0] + "=") for a in ARGS):
        ARGS.append(_d)
MM = 0.001
T0 = time.time()
REVIEW = ROOT / "projects/hello-owlie-top/review"

H0 = 0.0068              # the bare sole's depth under z 0 [measured]: diagram height h (m) is at z = h - H0
Z_HIP = 1.000            # the hip ring at the front and back centre, where the crotch seam meets it [Derethee v1]
RING_RISE = 0.040        # ... and this much higher at the sides, 2.7 cm over the right outer hem [mine]
NH = 48                  # columns on each half of the pelvis, front centre .. back centre
C2 = 2 * NH
WB_MM = (0.0, 4.0, 9.0, 18.0, 29.0, 40.0)   # waistband rows under its top (mm): a 40 mm band under the 43 mm belt [mine]
BODY_ROWS = 8            # waistband seam .. hip ring: rows of 4.5 mm at the front, 8 at the back
LEG_ROWS = 8
HEM_EVEN = 25            # smoothing rounds for the hem's angular steps [Derethee]
HEM_ARC = 0.6            # how far the hem's angles follow the top ring's arc length [Derethee]
SEAM_SPACING = 10 * MM
# Offsets off the skin (mm): waistband top, waistband, hips and front, seat, leg openings, the most at the hem.
# --fit=plan: the plan's table (stage1-plan.md §5.2), the first sheet, which the user liked ("your example sketches
# above looked good", 2026-11-27). --fit=tight: the spec's ease (waist 2.5, openings 2.5-4.5) and the Aerobics
# leotard's 3 mm, after the user's note that the shorts are "rather skin tight" (2026-11-27). Same method for both.
# --fit=denim (2026-11-28, after the user's "too high up and tight around the buttocks ... jeans aren't that type of
# material"): the Y2K jeans' ease off the hull (7 mm, the seat 9; passed in game) with a mm more at the waistband, and
# the hem free to stand off the thigh where the fall below holds it out [all mine].
# --fit=sugewa (2026-11-28, the user: "I think the structure of Sugewa is exactly what we want but use our texture and
# tear tufts"): set from Sugewa's ease off the same body, measured along the body's normals to the first hit on its
# shorts (docs/third-party-mod-study.md, Sugewa, "The seat and leg openings"): hips 10.0 and front 12.4 (median), the
# seat's crests 5.6, the lower seat 3.0, the leg openings 2.4-2.9 behind and 3.6-5.6 elsewhere. Ours, so measured, comes
# out about 0.5 under its target at the hips (the fairing) and 0.7 over it in front (the membrane): hips and front 11,
# seat 6, openings 4, the hem's cap 7. The waistband keeps denim's 5 / 6, which the belt is fitted to [targets mine].
FITS = dict(denim=(5.0, 6.0, 7.0, 9.0, 7.0, 25.0), plan=(4.5, 5.0, 6.0, 7.0, 5.0, 9.0), tight=(2.5, 3.0, 3.0, 3.0, 3.5, 6.0),
            sugewa=(5.0, 6.0, 11.0, 6.0, 4.0, 7.0))
FIT = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--fit=")), "denim")
WAIST_OFF, BAND_OFF, OFF, SEAT_OFF, HEM_OFF, HEM_MAX = (v * MM for v in FITS[FIT])
# How fast the cloth may draw in below whatever is above it in its column (m in per m down), by the ray's direction:
# front, outer side, back, and the inner thigh (free). The Y2K jeans: front 0.10, sides 0, back 0.075, for a leg that
# hangs to the shoe; shorts end at the top of the thigh and their hem has to close round it, so more [mine]. Only with
# --fit=denim. --fit=sugewa lets the back draw in freely (3.0), as Sugewa's hem tucks into the crease under the seat
# (2.4-2.9 mm off the thigh behind) [mine, from H, 2026-11-28].
FALL = dict(denim=dict(front=0.25, side=0.20, back=0.15, inner=5.0),
            sugewa=dict(front=0.25, side=0.20, back=3.0, inner=5.0)).get(FIT)
# The back of each leg opening: how far its hem may stand off the thigh under the seat (HEM_MAX elsewhere), and the
# half width of the slab of rays that sets the crotch seam behind (the farthest hit across it bridges the cleft between
# the cheeks' crests). Options for one run: --hem-max-back=<mm>, --seam-slab-back=<mm>.
HEM_MAX_BACK = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--hem-max-back=")), FITS[FIT][5])) * MM
SEAM_SLAB_BACK = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--seam-slab-back=")), "35")) * MM
# At the hip ring the seam meets the yoke's centre column, which the membrane holds across the cleft: the slab widens
# back to SEAM_SLAB_TOP over the seam's top SEAM_TOP_FADE degrees (2 cm), or the seam's top point sits in the cleft
# under a bridged column and dents the cloth at 100 cm (seen at 8 and 15 mm, 2026-11-28) [mine].
SEAM_SLAB_TOP, SEAM_TOP_FADE = 35 * MM, 12.0
for _a in ARGS:                    # --fall-back=0.3 etc.: try a rate for one run
    if FALL and _a.startswith("--fall-") and "=" in _a:
        FALL[_a[len("--fall-"):].split("=")[0]] = float(_a.split("=", 1)[1])
INSEAM_MIN = 10 * MM     # the hem stays this far under the leg's top (the crotch seam) [mine]
INIT_OFF = 15 * MM
ITERS = 900
LEG_ITERS = 300
LAM = 0.5
CENTRE_GAP = 1.5 * MM    # each leg's fabric stays this far off the midline [Derethee]
# Fairing: denim is stiffer than the leotard's knit (the user, 2026-11-27), so the shell mustn't copy the skin's
# facets. Taubin rounds over the free shell vertices; a vertex that sinks more than FAIR_TOL under its target comes
# back to target - FAIR_TOL [both mine]. --fair=0 turns it off.
FAIR_ROUNDS = int(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--fair=")), "20"))
FAIR_TOL = 1.0 * MM
SEAM_C = Vector((0.0, -0.02, Z_HIP))
WAIST_TURN = dict(thick=1.5 * MM, depth=8 * MM, round=0.6 * MM)    # turned waistband top [Derethee]
HEM_TURN = dict(thick=2.0 * MM, depth=4.0 * MM, round=0.6 * MM)    # the raw edge's lip, denim's bulk [mine; 1 / 3.5 to 2026-11-28]
REGION = dict(band=1, body=2, leg=3, waist_facing=4, hem_lip=5)

# --- outlines from the fit diagram (cm over the bare sole, by |x| in mm) ------------------------------------
# Waist: the outline's centre in each 10 mm column of the front and back views; 112.3 at the sides [plan §4.2].
WAIST_FRONT = ((0, 108.2), (20, 108.25), (40, 108.6), (60, 108.9), (80, 109.4), (110, 110.2), (120, 110.55),
               (130, 111.1), (140, 111.7), (150, 112.05), (165, 112.3))
WAIST_BACK = ((0, 111.05), (50, 110.9), (100, 110.95), (110, 111.05), (120, 111.2), (130, 111.6), (140, 111.95),
              (150, 112.05), (165, 112.3))
# Hems, per leg (side +1 the wearer's left, -1 the right): the cut line in the front and back views, read every
# 25 mm on 4x crops with a 5 mm grid, the keys drawn back over the line to check them; a trace of the continuous
# line (skipping fringe strokes) agrees within 1-3 mm away from the pocket and bag lines. The spec's back
# midpoints (right 96.2, left 95.8) fall on these curves. The side view puts the side of the hem near 97.7,
# against 101-102 here: the spec reads the openings as "outer high hip to just below crotch" and the side view as
# inferred, so the front and back views win (noted in the review).
# The back keys were re-read 2026-11-27 every 12.5 mm from a trace of the line every 2.5 mm (fringe strokes and pocket
# lines dropped, then a 5 mm local fit; within 1.4 mm of the trace): a misread key (95.9 at |x| 100 on her left, the
# line is at 96.35) had kinked the hem, which the user spotted in the back view, and her right's keys sat 4-6 mm
# under the line at 125-150.
# Those diagram keys are kept as HEM_DIAGRAM (--hem=diagram). Since 2026-11-28 the hems are the turnaround's (reference/
# images/03-turnaround.png, front and back views, the cut line read every 25 mm by eye on 6x crops with a 5 mm grid,
# fringe tips left out): px to mm h = 1063.8 - 2.339 (py - 347), x = 2.220 (px - centre), the centres 330.5 (front)
# and 1154.0 (back), the x scale the body's half width at z 0.92-0.96 over the turnaround's [measured for the bags].
# Its outer side stands 2.5-4 cm under the diagram's, its middle 0.5-1 cm.
HEM = {
    -1: dict(front=((5, 93.6), (25, 94.3), (50, 95.0), (75, 95.8), (100, 97.0), (125, 98.0), (150, 98.8), (175, 99.3)),
             back=((5, 93.0), (25, 93.3), (50, 93.8), (75, 94.4), (100, 95.0), (125, 95.6), (150, 96.3), (175, 97.5))),
    1: dict(front=((5, 93.5), (25, 94.0), (50, 95.0), (75, 96.3), (100, 97.3), (125, 98.0), (150, 98.5), (175, 98.8)),
            back=((5, 93.0), (25, 93.3), (50, 94.0), (75, 94.6), (100, 95.3), (125, 96.0), (150, 96.6), (175, 97.6))),
}
HEM_DIAGRAM = {
    -1: dict(front=((5, 94.5), (25, 94.9), (50, 95.4), (75, 96.6), (100, 98.2), (125, 99.8), (150, 100.6), (175, 101.9)),
             back=((5, 94.58), (12.5, 94.70), (25, 94.92), (37.5, 95.13), (50, 95.33), (62.5, 95.54), (75, 95.71),
                   (87.5, 95.95), (100, 96.37), (112.5, 97.07), (125, 97.83), (137.5, 98.74), (150, 99.75), (162.5, 100.84), (175, 101.90))),
    1: dict(front=((5, 93.9), (25, 94.1), (50, 94.7), (75, 96.4), (100, 98.0), (125, 99.4), (150, 100.4), (175, 100.9)),
            back=((5, 93.88), (12.5, 93.98), (25, 94.15), (37.5, 94.38), (50, 94.64), (62.5, 94.96), (75, 95.37),
                  (87.5, 95.81), (100, 96.36), (112.5, 97.07), (125, 97.90), (137.5, 98.73), (150, 99.51), (162.5, 100.21), (175, 100.90))),
}
# --hem=sugewa: Sugewa's leg openings (AYU_BDO_Sugewa, the HUM_F shorts the game loads; docs/third-party-mod-study.md),
# each boundary loop split at its centre's y into front and back, h read by |x| and the two legs averaged (its front
# differs by up to 1.6 cm between the legs, its back by 0.5): a 3 cm arc from the inseam to the outer side, against the
# turnaround's 4 cm in front and 4.5 cm behind, but 1-3.5 cm higher from |x| 60 out [measured 2026-11-28].
_SUG_FRONT = ((5, 93.8), (12, 93.9), (20, 94.1), (30, 94.6), (40, 95.1), (50, 95.6), (60, 96.1), (70, 96.6), (80, 97.1),
              (90, 97.6), (100, 98.0), (110, 98.4), (120, 98.8), (130, 99.1), (140, 99.5), (150, 99.8), (160, 100.2),
              (170, 100.5), (175, 100.7))
_SUG_BACK = ((5, 93.7), (12, 93.7), (20, 93.9), (30, 94.4), (40, 95.0), (50, 95.6), (60, 96.1), (70, 96.6), (80, 97.1),
             (90, 97.5), (100, 98.0), (110, 98.4), (120, 98.9), (130, 99.4), (140, 99.8), (150, 100.2), (160, 100.5),
             (170, 100.8), (175, 101.0))
HEM_SUGEWA = {s: dict(front=_SUG_FRONT, back=_SUG_BACK) for s in (-1, 1)}
PACK_HEM = None
if "--hem=diagram" in ARGS:
    HEM = HEM_DIAGRAM
elif "--hem=sugewa" in ARGS:
    HEM = HEM_SUGEWA
elif "--hem=pack" in ARGS:
    # --hem=pack: the hem measured from the reference pack's four painted views and joined round the thigh
    # (docs/reference-pack-workflow.md; tools/refpack_hem3d.py, refpack_hem_keys.py). One smooth curve by angle, read
    # by |x| on the front and back halves, which end on the same point at the outer side: no step where they blend.
    # Her left leg's curve serves both legs [mine: her right's side view is hidden by the glove and the wrap].
    import json as _json
    _keys = _json.load(open(ROOT / next((a.split("=", 1)[1] for a in ARGS if a.startswith("--hem-keys=")),
                                        "projects/hello-owlie/reference/pack/hem-shorts-keys.json")))
    HEM = {s: dict(front=tuple(map(tuple, _keys["front"])), back=tuple(map(tuple, _keys["back"]))) for s in (-1, 1)}
    # The generator reads this hem BY ANGLE round the leg (hem_solve), not by |x|: near the outer side many angles
    # share one |x|, and blending a front and a back key there by direction dropped the hem 4 cm in a few centimetres
    # of arc, the dip the user circled in the side view on 2026-11-29 (and the source of the earlier kinks).
    PACK_HEM = dict(plane=_keys.get("plane_cm_per_mm"), centre=(_keys["centre_mm"][0] * MM, _keys["centre_mm"][1] * MM),
                    deg=np.array([a for a, _ in _keys["by_angle"]]), cm=np.array([h for _, h in _keys["by_angle"]]))
# --hem-back-rise=<k>: the back keys' rise over their centre height scaled by k, so the back arc keeps its curve and
# comes down by (1 - k) of its rise, most at the outer side (the user, 2026-11-28, of the Sugewa cut: "for the rear
# portion could we incrementally lower it a bit to accommodate the original back pockets? But it's important to keep
# the same smooth arc"). The front keys stay.
HEM_BACK_RISE = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--hem-back-rise=")), "1"))
if HEM_BACK_RISE != 1.0:
    HEM = {s: dict(t, back=tuple((x, t["back"][0][1] + HEM_BACK_RISE * (h - t["back"][0][1])) for x, h in t["back"]))
           for s, t in HEM.items()}
if "--waist=pack" in ARGS:
    # --waist=pack: the waist's top edge traced in the reference pack's front and back views (tools/refpack_hem.py
    # --down, refpack_waist_keys.py): 112 cm at the front centre, 116 at the back, 115 at the sides, against the
    # diagram's 108.2 / 111 / 112.3 (the user, 2026-11-29: "match the waist to the new pictures").
    import json as _json
    _w = _json.load(open(ROOT / next((a.split("=", 1)[1] for a in ARGS if a.startswith("--waist-keys=")),
                                     "projects/hello-owlie/reference/pack/waist-shorts-keys.json")))
    WAIST_FRONT, WAIST_BACK = tuple(map(tuple, _w["front"])), tuple(map(tuple, _w["back"]))
waist_f, waist_b = ml.pchip(WAIST_FRONT), ml.pchip(WAIST_BACK)
hem_f = {s: (ml.pchip(t["front"]), ml.pchip(t["back"])) for s, t in HEM.items()}


def front_weight(dy):
    """How far a point whose ray points along dy (its y, front +) reads from the front view, not the back."""
    return ml.smoothstep(-0.35, 0.35, dy)


# --waist=plane (the default since 2026-11-29): the waist edge is the pelvis tube cut by one tilted plane, as each leg
# opening is. The user, of a belt that followed the traced waist: "What is a belt? Its an elliptical cylindrical
# band ... The belt looks like its arcing up at the bottom." The pack's belt reads as a plane within 2 mm: its top
# is 112.2 cm at the centre front, 114.0-114.2 at the sides and 115.7 at the centre back [details-shorts.md]. The
# waist edge is that plane 6 mm higher [mine], so a band a fixed distance under the edge is a flat, even belt:
# height = WAIST_PLANE[0] + WAIST_PLANE[1] * y (cm; y in mm, forward positive): 112.8 at y +120, 116.3 at y -65.
WAIST_PLANE = (117.9, -0.0083) if "--waist=plane" in ARGS else None


def waist_z(x, dy, y=None):
    if WAIST_PLANE and y is not None:
        return (WAIST_PLANE[0] + WAIST_PLANE[1] * y / MM) / 100 - H0
    w = front_weight(dy)
    return (w * waist_f(abs(x) / MM) + (1 - w) * waist_b(abs(x) / MM)) / 100 - H0


def hem_z(side, x, dy):
    f, b = hem_f[side]
    w = front_weight(dy)
    return (w * f(abs(x) / MM) + (1 - w) * b(abs(x) / MM)) / 100 - H0


def z_ring(psi):
    return Z_HIP + RING_RISE * math.sin(psi) ** 2


body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
SECTIONS = ml.BodySections(body)

# --hem-back=crease: the back of each leg opening follows the crease under the cheek (meshlib.crease_line), the user,
# 2026-11-28, over a clay render of the bare body: "look at the model of the naked butt. the lower jeans need to follow
# that structure". The turnaround's back line rose straight from 93.0 at the centre to 95.0 at |x| 100; the crease runs
# 94.9 beside the cleft, 93.2-93.5 under the middle of each cheek, and fades into the thigh past 110. Crease (3-key
# running mean) to CREASE_FULL, the turnaround's keys from CREASE_OUT, smoothstep between; the cut CREASE_DROP under the
# crease [all mine].
HEM_BACK = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--hem-back=")), "turnaround")
CREASE_FULL, CREASE_OUT, CREASE_DROP = 100.0, 150.0, 0.0
if HEM_BACK == "crease":
    CX = np.array([15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150], float)
    for side in sorted(hem_f):
        cz, cs = ml.crease_line(bvh, side * CX * MM, 0.90, 0.975)
        assert not np.isnan(cz).any(), (side, cz)
        cz = np.convolve(np.pad(cz, 1, mode="edge"), np.ones(3) / 3, mode="valid")
        h_cm = (cz + H0) * 100 - CREASE_DROP / 10
        turn = hem_f[side][1]
        keys = [(5.0, float(h_cm[0]))]
        for x, h in zip(CX, h_cm):
            w = ml.smoothstep(CREASE_FULL, CREASE_OUT, x)
            keys.append((float(x), float((1 - w) * h + w * turn(x))))
        keys.append((175.0, float(turn(175.0))))
        hem_f[side] = (hem_f[side][0], ml.pchip(keys))
        print(f"OUT hem back from the crease, side {side}:", [(int(x), round(h, 1)) for x, h in keys])


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def ldir(phi, side):
    """Around a leg: 0 back, 90 outer, 180 front, 270 inner."""
    return Vector((side * math.sin(phi), -math.cos(phi), 0.0))


def leg_axis(z, side):
    sfx = "_L" if side > 0 else "_R"
    hip, knee = joint("Hip" + sfx), joint("Knee" + sfx)
    c = hip.lerp(knee, (hip.z - z) / (hip.z - knee.z))
    c.z = z
    return c


def skin(origin, d, maxd=0.4):
    hit = bvh.ray_cast(origin, d, maxd)
    if hit[0] is None:
        raise RuntimeError(f"no skin from {tuple(round(c, 3) for c in origin)} toward {tuple(round(c, 2) for c in d)}")
    return hit[0], hit[3]


_axes = {}


def pelvis_axis(z):
    key = round(z, 3)
    if key not in _axes:
        _axes[key] = SECTIONS.axis(key, xlim=0.24)
    return Vector((0.0, _axes[key].y, z))


def midline_fall(thetas, pts):
    """The fall (FALL) on the crotch seam, which is fixed through the relaxation: below the belly and the seat each seam
    point comes forward (back) at its own height to where cloth falling from the body's front (back) above it would
    stand: its offset (OFF in front, SEAT_OFF behind) off the most forward (rearward) point within the slab of the
    seam's rays, less FALL * the drop. Without it the seam stayed on the mons and in the cleft while the cloth beside it
    fell plumb: a groove down the centre front (98-102 cm, where the fly then crossed the shell). Only on the seam's
    steep runs, the front face and the back face (full to 12 deg from the front and from 160, none past 24 and 145)
    [mine]: under the crotch the seam runs nearly level, and there the rule took the inner thighs in the slab for the
    front and moved it 5 cm. Moved along the seam's own rays, which point steeply down there, it sagged under the hem."""
    if not FALL:
        return pts
    zs = np.arange(0.90, 1.14, 0.002)
    prof = {}
    for name, sgn, half in (("front", 1, 0.025), ("back", -1, SEAM_SLAB_BACK)):
        ys = []
        for z in zs:
            best = np.nan
            for x in np.linspace(-half, half, 9):
                hit = bvh.ray_cast(Vector((x, sgn * 0.4, z)), Vector((0.0, -sgn, 0.0)), 0.8)[0]
                if hit is not None and (np.isnan(best) or sgn * hit.y > sgn * best):
                    best = hit.y
            ys.append(best)
        prof[name] = np.array(ys)
    out = []
    for th, p in zip(thetas, pts):
        p = p.copy()
        if math.cos(th) > 0:
            name, off, fall, w = "front", OFF, FALL["front"], 1 - ml.smoothstep(math.radians(12), math.radians(24), th)
        else:
            name, off, fall, w = "back", SEAT_OFF, FALL["back"], ml.smoothstep(math.radians(145), math.radians(160), th)
        sgn = 1 if name == "front" else -1
        above = (zs > p.z + 1 * MM) & np.isfinite(prof[name])
        if w > 0 and above.any():
            reach = np.max(sgn * prof[name][above] + off - fall * (zs[above] - p.z))   # how far out, along sgn y
            if reach > sgn * p.y:
                p.y += sgn * w * (reach - sgn * p.y)
        out.append(p)
    moved = [(round(math.degrees(th)), round(p.z, 3), round((q.y - p.y) / MM, 1)) for th, p, q in zip(thetas, pts, out)]
    print("OUT seam fall (deg, z, mm):", [m for m in moved if abs(m[2]) >= 0.5][::3])
    return out


def seam_profile():
    """Crotch seam on the midline, front at the hip ring, under the crotch, back to the hip ring [Derethee v1]. Each
    ray takes the farthest hit over a slab of parallel rays: across the mons in front and the cleft behind
    [Derethee]. With --fit=tight also +-8 mm under the crotch, so the seam rests on the labia rather than in the groove
    between them (the leotard's gusset is 16 mm wide there; close-fitting.md section 3)."""
    thetas = np.linspace(0.0, math.pi, 181)
    radii = []
    for th in thetas:
        d = Vector((0.0, math.cos(th), -math.sin(th)))
        wf = 0.025 * max(0.0, 1 - th / math.radians(70))
        wb = SEAM_SLAB_BACK * min(1.0, max(0.0, (th - math.radians(110)) / math.radians(40)))
        wb += (max(wb, SEAM_SLAB_TOP) - wb) * ml.smoothstep(math.radians(180 - SEAM_TOP_FADE), math.pi, th)
        w = max(wf, wb, 0.008 if FIT == "tight" else 0.0)
        ks = (0.004, 0.008, 0.012, 0.018, 0.025, 0.035) if FIT == "tight" else (0.006, 0.012, 0.018, 0.025, 0.035)
        offsets = [0.0] + [s * k for k in ks if k <= w + 1e-9 for s in (1, -1)]
        best = 0.0
        for x in offsets:
            hit = bvh.ray_cast(SEAM_C + Vector((x, 0.0, 0.0)), d, 0.4)
            if hit[0] is not None:
                best = max(best, hit[3])
        radii.append(best)
    r = np.array(radii)
    k = 9
    smooth = np.convolve(np.pad(r, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
    r = np.maximum(r, smooth)
    pts = midline_fall(thetas, [SEAM_C + Vector((0.0, math.cos(th), -math.sin(th))) * (rr + OFF) for th, rr in zip(thetas, r)])
    out = ml.resample(pts, max(4, round(sum((b - a).length for a, b in zip(pts, pts[1:])) / SEAM_SPACING)))
    for p in out:
        p.x = 0.0
    return out


# =============================================================================== topology
verts = []
MIR = {}     # vertex -> its mirror vertex (centre vertices map to themselves)


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


R = len(WB_MM) + BODY_ROWS


def even_psis():
    """Column angles round the pelvis axis, c=0 front centre, NH back centre, the left (+x) between, the right
    mirrored: evenly spaced along the hip ring's hull [Derethee]."""
    a = pelvis_axis(Z_HIP)
    hull = ml.hull2d(SECTIONS.section(Z_HIP, xlim=0.24)[:, :2])
    fine = np.linspace(math.pi, 0.0, 721)
    pts = []
    for psi in fine:
        d = ml.pdir(psi)
        t = ml.ray_poly((a.x, a.y), (d.x, d.y), hull)
        pts.append((a.x + d.x * t, a.y + d.y * t))
    cum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.array(pts), axis=0).T))])
    left_half = np.interp(np.linspace(0.0, cum[-1], NH + 1), cum, fine)
    return [float(left_half[c]) if c <= NH else -float(left_half[C2 - c]) for c in range(C2)]


psis = even_psis()

# Waist top per column: the height at the point where the ray meets the skin, solved by iterating, then the
# waist's convex hull (bridging the spine groove) + WAIST_OFF.
A_WAIST = pelvis_axis(1.10)
z_top = []
hits = []
for psi in psis:
    d = ml.pdir(psi)
    z = 1.10
    for _ in range(10):
        h = skin(Vector((0.0, A_WAIST.y, z)), d)[0]
        z_new = waist_z(h.x, d.y, h.y)
        if abs(z_new - z) < 1e-5:
            break
        z = z_new
    z_top.append(z)
    hits.append(skin(Vector((0.0, A_WAIST.y, z)), d)[0])
waist_hull = ml.hull2d([(h.x, h.y) for h in hits])
pelvis = [[None] * C2 for _ in range(R)]
for c, psi in enumerate(psis):
    d = ml.pdir(psi)
    t = ml.ray_poly((0.0, A_WAIST.y), (d.x, d.y), waist_hull) + WAIST_OFF
    pelvis[0][c] = add(Vector((d.x * t, A_WAIST.y + d.y * t, z_top[c])))


def row_z(r, c):
    zt = z_top[c]
    if r < len(WB_MM):
        return zt - WB_MM[r] * MM
    zs = zt - WB_MM[-1] * MM
    return zs + (z_ring(psis[c]) - zs) * (r - len(WB_MM) + 1) / BODY_ROWS


seam = seam_profile()
S = [add(p) for p in seam]                                 # front .. back
for s in S:
    MIR[s] = s
for r in range(1, R):
    for c, psi in enumerate(psis):
        if r == R - 1 and c in (0, NH):
            pelvis[r][c] = S[0] if c == 0 else S[-1]
            continue
        d = ml.pdir(psi)
        pelvis[r][c] = add(skin(pelvis_axis(row_z(r, c)), d)[0] + d * INIT_OFF)
for r in range(R):
    for c in range(C2):
        MIR[pelvis[r][c]] = pelvis[r][(C2 - c) % C2]


def hem_solve(phi, side):
    """The hem's height at angle phi round the leg: the diagram's height at the x where it meets the skin. The
    search starts under the crotch: from higher up, a ray toward the inner thigh runs through the pelvis to the
    other hip. A hit past the midline reads as the inner edge."""
    d = ldir(phi, side)
    z = 0.94
    for _ in range(12):
        h = skin(leg_axis(z, side), d, 0.3)[0]
        x = h.x if side * h.x > 3 * MM else side * 3 * MM
        if PACK_HEM:
            if PACK_HEM["plane"]:
                # A flat cut through the leg's tube: the hem is the oval where one tilted plane meets the cloth
                # (refpack_hem_keys.py, order -2). The point's own place in space gives its height.
                pa, pb, pc = PACK_HEM["plane"]
                q = h + d * HEM_OFF
                z_new = (pa + pb * (side * q.x) / MM + pc * q.y / MM) / 100 - H0
            else:
                cx, cy = PACK_HEM["centre"]                  # her left leg's ring centre; mirrored for her right
                ang = math.degrees(math.atan2(side * x - cx, h.y - cy)) % 360.0
                z_new = float(np.interp(ang, PACK_HEM["deg"], PACK_HEM["cm"], period=360.0)) / 100 - H0
        else:
            z_new = hem_z(side, x, d.y)
        if abs(z_new - z) < 1e-5:
            break
        z = z_new
    return z, d


def soften_clamp(z, cap, spread=4):
    """z lowered to at most cap, the drop spread over `spread` columns either side (periodic) so the hem doesn't kink."""
    drop = np.maximum(0.0, z - cap)
    k = np.exp(-0.5 * (np.arange(-3 * spread, 3 * spread + 1) / spread) ** 2)
    wide = np.zeros_like(drop)
    for o, w in zip(range(-3 * spread, 3 * spread + 1), k):
        wide = np.maximum(wide, w * np.roll(drop, o))
    return z - wide


legs = {}
hem_table = {}
hem_lowered = {}
for side in (1, -1):
    half = list(range(0, NH + 1)) if side > 0 else [0] + list(range(C2 - 1, NH - 1, -1))
    top = [pelvis[R - 1][c] for c in half] + S[-2:0:-1]   # front, round the outside, back, seam to front
    A = leg_axis(0.95, side)
    phis = np.unwrap([math.atan2(side * (verts[v].x - A.x), -(verts[v].y - A.y)) for v in top])
    turn = math.tau if phis[-1] > phis[0] else -math.tau
    ring = [verts[v] for v in top]
    cum = np.cumsum([0.0] + [(ring[(j + 1) % len(ring)] - ring[j]).length for j in range(len(ring))])
    phis = (1 - HEM_ARC) * phis + HEM_ARC * (phis[0] + turn * cum[:-1] / cum[-1])
    steps = np.append(np.diff(phis), phis[0] + turn - phis[-1])
    for _ in range(HEM_EVEN):
        steps = steps + 0.5 * (0.5 * (np.roll(steps, 1) + np.roll(steps, -1)) - steps)
    phis = phis[0] + np.concatenate([[0.0], np.cumsum(steps[:-1])])
    solved = [hem_solve(phi, side) for phi in phis]
    z_drawn = np.array([z for z, _ in solved])
    # At the inner back the drawn hem meets the crotch seam, which bridges the cleft at the buttocks' underside
    # (z 0.939-0.949): the hem stays INSEAM_MIN under the column's top, so the leg keeps rows there.
    z_cut = soften_clamp(z_drawn, np.array([verts[v].z for v in top]) - INSEAM_MIN)
    hem_lowered[side] = float(np.max(z_drawn - z_cut))
    hem = []
    for (_, d), z in zip(solved, z_cut):
        hem.append(add(skin(leg_axis(float(z), side), d, 0.3)[0] + d * HEM_OFF))
    hem_table[side] = (np.mod(phis, math.tau), np.array([verts[v].z for v in hem]))
    rows = [top]
    for i in range(1, LEG_ROWS):
        row = []
        for j in range(len(top)):
            p = verts[top[j]].lerp(verts[hem[j]], i / LEG_ROWS)
            a = leg_axis(p.z, side)
            d = p - a
            d.z = 0.0
            dist = d.length
            d.normalize()
            hit = bvh.ray_cast(a, d, 0.3)
            if hit[0] is not None and dist < hit[3] + OFF:
                p = hit[0] + d * OFF
            row.append(add(p))
        rows.append(row)
    rows.append(hem)
    legs[side] = rows
for i in range(1, LEG_ROWS + 1):
    for vl, vr in zip(legs[1][i], legs[-1][i]):
        MIR[vl], MIR[vr] = vr, vl
n_leg = len(legs[1][0])
leg_drop = {s: min(verts[legs[s][0][j]].z - verts[legs[s][-1][j]].z for j in range(n_leg)) for s in legs}
for s in legs:
    for j in range(n_leg):
        t, h = verts[legs[s][0][j]], verts[legs[s][-1][j]]
        if t.z - h.z < 8 * MM:
            print(f"OUT short column side {s} j {j}/{n_leg} top {tuple(round(c, 3) for c in t)} hem {tuple(round(c, 3) for c in h)} "
                  f"phi {math.degrees(hem_table[s][0][j]):.0f}")
assert min(leg_drop.values()) > 8 * MM, f"a hem comes within {min(leg_drop.values()) / MM:.1f} mm of the hip ring"


def hem_at(side, phi):
    """The hem's height at angle phi round the leg (periodic)."""
    ph, zz = hem_table[side]
    order = np.argsort(ph)
    return float(np.interp(phi % math.tau, ph[order], zz[order], period=math.tau))


def shell_faces():
    left, left_tags = [], []
    for r in range(R - 1):
        for c in range(NH):
            left.append((pelvis[r][c], pelvis[r][c + 1], pelvis[r + 1][c + 1], pelvis[r + 1][c]))
            left_tags.append(REGION["band"] if r < len(WB_MM) - 1 else REGION["body"])
    for i in range(LEG_ROWS):
        for j in range(n_leg):
            j1 = (j + 1) % n_leg
            rows = legs[1]
            left.append((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]))
            left_tags.append(REGION["leg"])
    return left, left_tags


left, left_tags = shell_faces()


def mirrored(faces):
    return [tuple(reversed([MIR[i] for i in f])) for f in faces]


shell = left + mirrored(left)

# =============================================================================== relaxation
# Each free vertex moves only along its own horizontal ray out from the pelvis axis or its leg's axis, at a
# fixed height: a radial height field, so rows can't fold or slide, and the umbrella tension bridges hollows.
nv = len(verts)
fixed = np.zeros(nv, bool)
xlock = np.zeros(nv, bool)
hemv = np.zeros(nv, bool)
sidev = np.zeros(nv, int)
target = np.full(nv, OFF)
AX = np.zeros((nv, 3))
fixed[[pelvis[0][c] for c in range(C2)]] = True
fixed[S] = True
xlock[S] = True
for r in range(R):
    for c in range(C2):
        v = pelvis[r][c]
        AX[v] = tuple(pelvis_axis(verts[v].z))
        if 1 <= r < len(WB_MM):
            target[v] = BAND_OFF
        if c in (0, NH):
            xlock[v] = True
        else:
            sidev[v] = 1 if c < NH else -1
for side, rows in legs.items():
    hemv[rows[-1]] = True
    for row in rows[1:]:
        for v in row:
            AX[v] = tuple(leg_axis(verts[v].z, side))
            sidev[v] = side
P = np.array([tuple(v) for v in verts])
H = P - AX
H[:, 2] = 0.0
H[xlock, 0] = 0.0
RAD = np.linalg.norm(H, axis=1)
U = H / np.maximum(RAD, 1e-9)[:, None]
# The seat: rays pointing back below the waistband take SEAT_OFF, fading in over the back quarter.
for v in range(nv):
    if target[v] == OFF:
        target[v] = OFF + (SEAT_OFF - OFF) * ml.smoothstep(0.35, 0.75, -U[v, 1])
# Toward the hem, each leg column stands off at HEM_OFF over the lip's depth and 2 mm more, then back to its own
# target over 8 mm, by distance up the column.
for side, rows in legs.items():
    for j in range(n_leg):
        length = (verts[rows[0][j]] - verts[rows[-1][j]]).length
        for i in range(1, LEG_ROWS + 1):
            up = (LEG_ROWS - i) / LEG_ROWS * length
            f = min(1.0, max(0.0, (up - HEM_TURN["depth"] - 2 * MM) / (8 * MM)))
            v = rows[i][j]
            target[v] = HEM_OFF + (target[v] - HEM_OFF) * f
HEM_CAP = HEM_MAX + (HEM_MAX_BACK - HEM_MAX) * np.maximum(-U[:, 1], 0) ** 2    # by the ray's direction
RMAX = np.full(nv, np.inf)
for v in range(nv):     # rays heading for the midline stop CENTRE_GAP short of it
    if sidev[v] and sidev[v] * U[v, 0] < -1e-6:
        RMAX[v] = (sidev[v] * AX[v, 0] - CENTRE_GAP) / (-sidev[v] * U[v, 0])
RAD = np.minimum(RAD, RMAX)
movable = np.flatnonzero(~fixed)
P[movable] = AX[movable] + U[movable] * RAD[movable, None]

# The fall (FALL): each column runs from the waist's top down the pelvis, and on into its leg column; a leg column
# that starts on the crotch seam starts there.
col_of = {pelvis[R - 1][c]: c for c in range(C2)}
columns = [[pelvis[r][c] for r in range(R)] for c in range(C2)]
for side, rows in legs.items():
    for j in range(n_leg):
        above = columns[col_of[rows[0][j]]] if rows[0][j] in col_of else [rows[0][j]]
        columns.append(above + [rows[i][j] for i in range(1, LEG_ROWS + 1)])
PAIRS = ml.column_pairs(columns)
FALL_RATE = np.full(nv, 1e3)
if FALL:
    wf, wb = np.maximum(U[:, 1], 0) ** 2, np.maximum(-U[:, 1], 0) ** 2
    inner = (sidev != 0) & (sidev * U[:, 0] < 0)
    ws = np.clip(1 - wf - wb, 0, 1)
    FALL_RATE = FALL["front"] * wf + FALL["back"] * wb + np.where(inner, FALL["inner"], FALL["side"]) * ws
FLOOR = np.full(nv, -np.inf)
fall_hits = 0


def apply_floor(P, every_free=None, slack=0.0):
    """Moves the given vertices out along their rays to the fall's floor (less slack); returns how many moved."""
    if not FALL:
        return 0
    idx = movable if every_free is None else every_free
    fl = ml.fall_floor(P, AX, U, PAIRS, FALL_RATE)[idx] - slack
    have = np.einsum("ij,ij->i", (P[idx] - AX[idx])[:, :2], U[idx, :2])
    lack = fl - have
    lift = np.flatnonzero(lack > 0)
    P[idx[lift]] += U[idx[lift]] * lack[lift, None]
    return len(lift)

edges = set()
for f in shell:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)


def radial_step(i, amount, nrm):
    """Radius change that moves vertex i by `amount` along the skin normal, bounded per step [Derethee]."""
    return min(0.003, amount / max(0.2, Vector(U[i]).dot(nrm)))


for it in range(ITERS):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    RAD[movable] += LAM * np.einsum("ij,ij->i", avg[movable] - P[movable], U[movable])
    np.minimum(RAD, RMAX, out=RAD)
    for i in movable:
        p = Vector(AX[i] + U[i] * RAD[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < target[i]:
            RAD[i] = min(RMAX[i], RAD[i] + radial_step(i, target[i] - dd, nrm))
        elif hemv[i] and dd > HEM_CAP[i]:
            RAD[i] -= radial_step(i, dd - HEM_CAP[i], nrm)
    P[movable] = AX[movable] + U[movable] * RAD[movable, None]
    if FALL and it % 3 == 2:          # the fall wins over the membrane's pull and the hem's cap
        FLOOR = ml.fall_floor(P, AX, U, PAIRS, FALL_RATE)
        RAD[movable] = np.minimum(RMAX[movable], np.maximum(RAD[movable], FLOOR[movable]))
        P[movable] = AX[movable] + U[movable] * RAD[movable, None]
verts = [Vector(p) for p in P]

# Second pass, the legs' inner rows in full 3D: under the crotch the leg axis's horizontal rays run nearly along
# the skin, so those vertices move to their neighbours' centroid and out along the skin normal [Derethee].
free3d = [v for side in legs for row in legs[side][1:-1] for v in row]
is3d = np.zeros(nv, bool)
is3d[free3d] = True
nbrs = [set() for _ in range(nv)]
for a, b in E:
    nbrs[a].add(b)
    nbrs[b].add(a)
for it in range(LEG_ITERS):
    moved = {}
    for i in free3d:
        c = sum((verts[j] for j in nbrs[i]), Vector()) / len(nbrs[i])
        p = verts[i].lerp(c, LAM)
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < target[i]:
            p += nrm * (target[i] - dd)
        if sidev[i] * p.x < CENTRE_GAP:
            p.x = sidev[i] * CENTRE_GAP
        moved[i] = p
    for i, p in moved.items():
        verts[i] = p
    if FALL and it % 3 == 2:
        P3 = np.array([tuple(v) for v in verts])
        apply_floor(P3, np.array(free3d))
        for i in free3d:
            verts[i] = Vector(P3[i])
print(f"OUT relaxed {ITERS} + {LEG_ITERS} steps in {time.time() - T0:.0f} s")

# Fairing (FAIR_ROUNDS): the relax holds each vertex at its target off the nearest skin face, so in contact the shell
# takes the faceted body's normals vertex by vertex: ripples of 0.2-0.8 mm that kink reflection stripes. Taubin
# smoothing (lambda 0.5, mu -0.53) takes them out without shrinking the shell; the waist top, the seam and the hems
# stay put, centre columns stay on x = 0 and the legs off the midline.
pin = fixed | hemv
free = np.flatnonzero(~pin)
P = np.array([tuple(v) for v in verts])
for it in range(FAIR_ROUNDS):
    for f in (0.5, -0.53):
        avg = np.zeros_like(P)
        np.add.at(avg, E[:, 0], P[E[:, 1]])
        np.add.at(avg, E[:, 1], P[E[:, 0]])
        avg /= deg[:, None]
        P[free] += f * (avg[free] - P[free])
        P[xlock & ~pin, 0] = 0.0
        legside = (sidev != 0) & ~xlock & ~pin & is3d
        P[legside, 0] = np.where(sidev[legside] * P[legside, 0] < CENTRE_GAP, sidev[legside] * CENTRE_GAP,
                                 P[legside, 0])
    for i in free:
        p = Vector(P[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < target[i] - FAIR_TOL:
            P[i] = tuple(p + nrm * (target[i] - FAIR_TOL - dd))
    apply_floor(P, free, slack=FAIR_TOL)
if FAIR_ROUNDS:
    verts = [Vector(p) for p in P]
    print(f"OUT faired {FAIR_ROUNDS} rounds")


def under_shorts(p):
    """True if the body point lies between the waistband's top and the hems."""
    x, y, z = p
    a = pelvis_axis(1.10)
    d = Vector((x, y - a.y, 0.0)).normalized()
    if z > waist_z(x, d.y, y) - 3 * MM:
        return False
    side = 1 if x >= 0 else -1
    la = leg_axis(z, side)
    if z < hem_at(side, math.atan2(side * (x - la.x), -(y - la.y))) + 2 * MM:
        return False
    return True


# Body points showing between shorts vertices: push those faces out, testing each body point only against faces
# on its own side of the midline [Derethee].
covered = [p for p in BVN[(BVN[:, 2] > 0.90) & (BVN[:, 2] < 1.13) & (np.abs(BVN[:, 0]) < 0.24)] if under_shorts(p)]
face_side = [int(np.sign(round(sum(verts[i].x for i in f) / len(f), 4))) for f in shell]
poke_rounds = []
for _ in range(8):
    trees = {}
    for s in (1, -1):
        keep = [k for k, fs in enumerate(face_side) if fs != -s]
        trees[s] = (ml.tree_any(verts, [shell[k] for k in keep]), keep)
    shift = {}
    pokes = 0
    for p in covered:
        point = Vector(p)
        (tree, owner), keep = trees[1 if point.x >= 0 else -1]
        hit, normal, tri, dist = tree.find_nearest(point)
        if hit is None or dist > 0.03:
            continue
        out = (point - hit).dot(normal)
        if out > -0.0015:
            pokes += 1
            for vi in shell[keep[owner[tri]]]:
                shift[vi] = max(shift.get(vi, 0.0), out + 0.0025)
    poke_rounds.append(pokes)
    if not pokes:
        break
    for vi, amount in shift.items():
        if fixed[vi]:
            continue
        nrm = bvh.find_nearest(verts[vi])[1]
        if is3d[vi] or FAIR_ROUNDS:      # a faired vertex has left its ray
            verts[vi] = verts[vi] + nrm * amount
            continue
        RAD[vi] = min(RMAX[vi], RAD[vi] + radial_step(vi, amount, nrm))
        verts[vi] = Vector(AX[vi] + U[vi] * RAD[vi])

# Untangle faces folded over where the leg annulus bridges the cleft [Derethee].
fold_rounds = []
for _ in range(30):
    fn = [ml.newell(verts, f).normalized() for f in shell]
    vn = [Vector() for _ in verts]
    for f, n in zip(shell, fn):
        for i in f:
            vn[i] += n
    folded = [k for k, f in enumerate(shell) if fn[k].dot(sum((vn[i] for i in f), Vector()).normalized()) < 0.3]
    fold_rounds.append(len(folded))
    if not folded:
        break
    for i in {i for k in folded for i in shell[k]}:
        if fixed[i]:
            continue
        p = sum((verts[j] for j in nbrs[i]), Vector()) / len(nbrs[i])
        if sidev[i] and sidev[i] * p.x < CENTRE_GAP:
            p.x = sidev[i] * CENTRE_GAP
        verts[i] = p
assert not folded, f"{len(folded)} shell faces still folded after untangling"
nv_shell = len(verts)

# =============================================================================== turned edges
# Outward normals of the shorts' own surface: the turn-ins are offset along these, not the body's [Derethee].
vnorm = [Vector() for _ in verts]
for f in shell:
    fn = ml.newell(verts, f)
    for i in f:
        vnorm[i] += fn
vnorm = [n.normalized() for n in vnorm]


def walk(column, depth):
    """Point and interpolated surface normal at arc length `depth` along a polyline of vertex indices (clamped to
    half its length)."""
    pts = [verts[i] for i in column]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    depth = min(depth, 0.5 * total)
    for (a, b), (i, j) in zip(zip(pts, pts[1:]), zip(column, column[1:])):
        seg = (b - a).length
        if depth <= seg:
            t = depth / max(seg, 1e-12)
            return a.lerp(b, t), vnorm[i].lerp(vnorm[j], t).normalized()
        depth -= seg
    return pts[-1], vnorm[column[-1]]


def turn_rings(edge, columns, turn):
    """Rounded edge ring and an inner facing ring turn['depth'] back along each column, turn['thick'] inside."""
    rounding, inner = [], []
    for e, col in zip(edge, columns):
        p = verts[e]
        nrm = vnorm[e]
        along = (verts[col[1]] - p).normalized()
        q = p - nrm * (turn["thick"] / 2) - along * turn["round"]
        w, wn = walk(col, turn["depth"])
        w = w - wn * turn["thick"]
        if xlock[e]:
            q.x = w.x = 0.0
        rounding.append(add(q))
        inner.append(add(w))
    return rounding, inner


wr, wi = turn_rings([pelvis[0][c] for c in range(C2)], [[pelvis[r][c] for r in range(R)] for c in range(C2)], WAIST_TURN)
for c in range(C2):
    MIR[wr[c]], MIR[wi[c]] = wr[(C2 - c) % C2], wi[(C2 - c) % C2]
for c in range(NH):      # inner -> rounding -> row 0, the same winding as the tube below
    left.append((wi[c], wi[c + 1], wr[c + 1], wr[c]))
    left.append((wr[c], wr[c + 1], pelvis[0][c + 1], pelvis[0][c]))
    left_tags += [REGION["waist_facing"]] * 2
hem_rings = {}
for side, rows in legs.items():
    hem_rings[side] = turn_rings(rows[-1], [[rows[i][j] for i in range(LEG_ROWS, -1, -1)] for j in range(n_leg)], HEM_TURN)
for (rl, il), (rr, ir) in zip(zip(*hem_rings[1]), zip(*hem_rings[-1])):
    MIR[rl], MIR[rr], MIR[il], MIR[ir] = rr, rl, ir, il
hr, hi = hem_rings[1]
rows = legs[1]
for j in range(n_leg):   # the lip's quad starts at hr[j1] so it splits along the shell quad's diagonal [Derethee]
    j1 = (j + 1) % n_leg
    left.append((rows[-1][j], rows[-1][j1], hr[j1], hr[j]))
    left.append((hr[j1], hi[j1], hi[j], hr[j]))
    left_tags += [REGION["hem_lip"]] * 2

n_left = len(left)
shorts = ml.Part()
shorts.add(verts, left + mirrored(left), left_tags * 2)
assert ml.newell(verts, left[(len(WB_MM) + 3) * NH]).y > 0, "shorts winding is inverted"
used = sorted({i for f in shorts.faces for i in f})
assert len(used) == len(shorts.verts), f"{len(shorts.verts) - len(used)} loose vertices"


# =============================================================================== objects and checks
def check_mirror(part, n_left, name):
    """Each right face's normal is the left face's mirrored (to within the hems' own heights)."""
    bad = []
    for f in range(n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    where = [tuple(round(c, 3) for c in sum((part.verts[i] for i in part.faces[f]), Vector()) / len(part.faces[f]))
             for f in bad[:6]]
    assert not bad, f"{name}: {len(bad)} right faces don't mirror the left (faces {bad[:12]}, left centres {where})"


check_mirror(shorts, n_left, "cutoffs")
obj, tris = ml.make_object("HO_Cutoffs", shorts, "HO_Top", "HO_Top", tag_attr="HO_Region")
obj["mp_step"] = 1
meshes = {"HO_Cutoffs": ml.world_mesh(obj, triangles=True)}
own, _ = ml.crossings(meshes)
sV, sF = meshes["HO_Cutoffs"]
shell_offs = ml.skin_offsets([verts[i] for i in range(nv_shell)], bvh)
worst = int(np.argmin(shell_offs))


def cross_sites(Va, Fa):
    """Where triangles cross themselves, counted per 2 cm cell: {(x, y, z) cm: count}."""
    ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
    sets = ml.keyed(Va, Fa)
    hits = [p for p, q in ta.overlap(ta) if p < q and not (sets[p] & sets[q])]
    cells = {}
    for p in hits:
        c = sum((Va[i] for i in Fa[p]), Vector()) / 3
        key = tuple(int(round(x * 50)) * 2 for x in c)
        cells[key] = cells.get(key, 0) + 1
    return dict(sorted(cells.items(), key=lambda kv: -kv[1])[:8])


if own.get("HO_Cutoffs"):
    print("OUT self-crossing cells (cm):", cross_sites(sV, sF))

# Hem and waist where the plan names them (cm over the bare sole): outer, front, inner, back of each leg.
report = dict(tris=tris, verts=len(shorts.verts), self_crossings=own.get("HO_Cutoffs", 0))
for side, name in ((-1, "right"), (1, "left")):
    rows = legs[side]
    ph, zz = hem_table[side]
    keys = {}
    for label, deg_ in (("back", 0), ("outer", 90), ("front", 180), ("inner", 270)):
        keys[label] = round((hem_at(side, math.radians(deg_)) + H0) * 100, 1)
    keys["lowest"] = round((min(zz) + H0) * 100, 1)
    keys["highest"] = round((max(zz) + H0) * 100, 1)
    report[f"hem_{name}_cm"] = keys
    report[f"leg_drop_min_mm_{name}"] = round(leg_drop[side] / MM, 1)
    report[f"hem_lowered_under_seam_mm_{name}"] = round(hem_lowered[side] / MM, 1)
    # The hem's bend in side elevation (close-fitting.md §4): its slope angle against arc length round the leg,
    # turning per cm over 10 mm windows. A misread key shows as a spike.
    pts = [verts[v] for v in rows[-1]] + [verts[rows[-1][0]]]
    s = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    zs = np.array([p.z for p in pts])
    grid = np.arange(0.0, s[-1], 1 * MM)
    zg = np.interp(grid, s, zs)
    slope = np.degrees(np.arctan(np.gradient(zg, grid)))
    turn = np.abs(slope[10:] - slope[:-10])
    k = int(np.argmax(turn))
    pk = pts[int(np.searchsorted(s, grid[k + 5]) - 1)]
    report[f"hem_bend_{name}"] = dict(max_deg_per_cm=round(float(turn.max()), 1), p90=round(float(np.percentile(turn, 90)), 1),
                                      at=[round(c, 3) for c in pk])
report["waist_cm"] = dict(front=round((z_top[0] + H0) * 100, 1), back=round((z_top[NH] + H0) * 100, 1),
                          left_side=round((z_top[NH // 2] + H0) * 100, 1), right_side=round((z_top[C2 - NH // 2] + H0) * 100, 1))
report["crotch_low_cm"] = round((min(p.z for p in seam) + H0) * 100, 1)
report["skin_offset_mm"] = dict(min=round(float(shell_offs.min()), 2), p5=round(float(np.percentile(shell_offs, 5)), 1),
                                median=round(float(np.median(shell_offs)), 1),
                                p95=round(float(np.percentile(shell_offs, 95)), 1), max=round(float(shell_offs.max()), 1),
                                nearest_at=[round(c, 3) for c in verts[worst]])
report["fit"] = dict(name=FIT, offsets_mm=FITS[FIT], fall=FALL)
# The hem's stand-off off the skin round each leg (mm): where the fall holds it out.
for side, name in ((-1, "right"), (1, "left")):
    ph = hem_table[side][0]
    offs = ml.skin_offsets([verts[v] for v in legs[side][-1]], bvh)
    keys = {}
    for label, deg_ in (("back", 0), ("back_outer", 45), ("outer", 90), ("front", 180), ("inner", 270)):
        k = int(np.argmin(np.abs((ph - math.radians(deg_) + math.pi) % math.tau - math.pi)))
        keys[label] = round(float(offs[k]), 1)
    keys["max"] = round(float(offs.max()), 1)
    report[f"hem_off_skin_mm_{name}"] = keys


def zone_offsets(V, faces, tags, keep):
    """Offsets of face centres off the real skin (mm), per zone, with the share of the area past 6 and 10 mm."""
    out, area = {}, {}
    for f, t in zip(faces, tags):
        if t not in keep:
            continue
        c = sum((V[i] for i in f), Vector()) / len(f)
        q, n, _, _ = bvh.find_nearest(c)
        mm = (c - q).dot(n) / MM
        a = ml.newell(V, f).length / 2
        zone = "front" if c.y > 0.02 else ("back" if c.y < -0.02 else "side")
        for z in (zone, "all"):
            out.setdefault(z, []).append(mm)
            area.setdefault(z, []).append(a)
    res = {}
    for z, v in out.items():
        v, a = np.array(v), np.array(area[z])
        res[z] = dict(median=round(float(np.median(v)), 1), p95=round(float(np.percentile(v, 95)), 1),
                      max=round(float(v.max()), 1), over6_pct=round(100 * float(a[v > 6].sum() / a.sum()), 1),
                      over10_pct=round(100 * float(a[v > 10].sum() / a.sum()), 1))
    return res


report["offsets_by_zone_mm"] = zone_offsets(shorts.verts, shorts.faces, shorts.tags, {1, 2, 3})
left_min_x = min(verts[v].x for row in legs[1][1:] for v in row)
report["leg_gap_to_midline_mm"] = round(left_min_x / MM, 2)
report["poke_rounds"] = poke_rounds
report["fold_rounds"] = fold_rounds
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / f"stage3a-cutoffs-shell{'' if FIT == 'plan' else '-' + FIT}.json").write_text(json.dumps(report, indent=2))
for k, v in report.items():
    print(f"OUT {k}: {v}")
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
