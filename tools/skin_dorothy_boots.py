"""Dorothy boots: skin weights for the five DOR_Footwear pieces (stage 4), ankle-articulated like
vanilla boots.

Run after tools/create_dorothy_boots.py, which rebuilds the pieces and so drops their weights:

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/skin_dorothy_boots.py -- [--save] [--copy-only] [--body=HUM_FS|GNO_F|HFL_F|DWR_F]

(--body=HUM_FS weights the boots refitted to Body Type 2, reference/game/workbench/dorothy-fs.blend, from
that body, --body=GNO_F those refitted to the gnome female, dorothy-gno.blend, and --body=HFL_F those refitted to the
halfling female, dorothy-hfl.blend, and --body=DWR_F those refitted to the dwarf female, dorothy-dwr.blend; see
BODY_TYPE below.)

(--copy-only skips the lacing fit below and copies the upper's weights, for comparison.)

Each boot is weighted to its own leg's bones (x > 0 is the left leg). The weights come from the HUM_F
reference (body and HUM_F_ARM_Footwear_Leather_A, measured 2026-11-15):
- The body's own skin, below the knee, is Knee_* only from its 0.13 m ring up. Its seam ring at
  0.096-0.099 m, where the feet hide region ends, is Knee 0.5-0.8 / Ankle. On the foot it is Ankle,
  with Toes across the ball: Toes share 0.13 at y 0.04-0.06, 0.46 at 0.06-0.08 and 0.90 at 0.08-0.10,
  around the Toes_* head at y 0.065.
- Leather_A has the same layout: Knee above about 0.12 m, a Knee/Ankle blend at 0.08-0.12 m, Ankle on
  the heel and rear foot, Toes 1.0 on the front 9 cm and about half-half at the ball, mostly one or two
  influences per vertex.

So:
- Where bare leg (from the body's 0.096 ring) or stocking shows inside the shaft, the upper takes the
  body's weights at the nearest visible skin point, so leg, stocking and boot move together. The
  stockings (footless since 2026-11-17, ending at 0.087 inside the shaft) get the same body weights
  when the clothes are skinned.
- Below that the upper and sole take Ankle, with Toes across the ball: a smoothstep 3.5 cm either side
  of a centre 5 mm ahead of the Toes head (the body's own blend is +-3 cm). The heel block and rear
  sole are therefore Ankle only: rigid, as recipes §2a asks. Sole and upper share this function, so the
  welt seam moves as one. Pose tests: centred on the Toes head, +-2 cm, a 30-degree toe bend pushed the
  vamp 1.5 mm through the facings' bottom tips; shifted 5 mm forward, +-2 cm, the vamp folded onto
  itself at 35 degrees; +-3 cm was clean to 40 degrees on the first boot, but the photo-matched boot's
  taller toe box (2026-11-17) folded at 40 degrees until +-3.5 cm.
- The two blend in height. At the front: 0.075 to 0.097 (the body's seam ring). At the heel: from
  0.072, 6 mm above the 6.6 cm platform's seam (which must stay Ankle-only like the sole), up to 0.13.
  Starting at 0.075 all round, pointing the foot 30 degrees folded the back of the shaft into a ledge
  over the heel counter; the longer ramp at the back makes it a soft crease. With the platform, a ramp
  ending at 0.097 creased under the heel strap. A heel counter rigid up past the strap (Ankle to 0.095
  or more) let the leg through the shaft's back when the foot pointed down. The heel strap still
  crumpled into the upper until create_dorothy_boots.py set the ankle arc's rings about 8 mm apart at
  the back (RING_STEP_ARC_OUT): fitted per vertex, a strap over one 16 mm face cannot follow its crease.
  Giving the strap and the upper under it one weight set per station along the strap made it worse.
- Facings, eyelets and laces start from the upper's weights at the nearest upper point, so they bend
  with the vamp, then are fitted (fit_to_upper): per vertex, the weights over the same bones that best
  keep it at its place on the bent upper in eight ankle and toe bends. Copied weights alone left the
  upper 1.8 mm through the facings at a 25-degree ankle bend and the eyelets 0.2 mm into the facings
  in toe bends (2026-11-17). Weights cannot follow the upper's surface where it bulges between its
  vertices, though: the upper's foot ring at the lacing's lower end (create_dorothy_boots.py,
  LACE_RING_AHEAD) is what keeps the vamp out of the facings' tip in toe bends. Eyelets bound rigidly
  (one weight set per eyelet) cut into the bending facings at a 20-30 degree ankle bend; an eyelet is
  5 mm across, so following the facing barely changes its shape.
- The laces' fitted weights are then averaged over 6 mm (LACE_SMOOTH): at each X of the criss-cross
  two strands, fitted apart, slid through each other where the instep creases (up to 290 crossing
  pairs at a 25-degree ankle bend; none with the average). The same average on the facings and straps
  made them cross the upper more: they must hug it.
BALL_*, BLEND*, Y_* and LACE_SMOOTH are this script's choices, made to match the body and Leather_A as
above and tuned by the pose tests (no crossing with the visible leg or stocking in 17 poses; see
docs/outfit-art-workflow.md, skinning closed boots).

The garment-independent steps (copying from a skinned surface, binding, the fit to a bent surface,
spatial smoothing) are in the skill's skinlib (.claude/skills/bg3-outfit-blender/scripts/skinlib.py,
method in references/skinning.md).
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
COPY_ONLY = "--copy-only" in ARGS

BODY, RIG = "HUM_F_NKD_Body_A_Mesh", "Armature"
UPPER, SOLE, FACINGS, EYELETS, LACES = ("DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings",
                                        "DOR_BootEyelets", "DOR_BootLaces")
FEET_CODE = 150.5                # body COLOR_0 green of the feet hide region (docs/outfit-art-workflow.md)
BALL_HALF = 0.035                # Toes blend: centre +- this (the body's own span is +-0.030; the photo-matched
                                 # boot's tall toe box folded onto itself at a 40-degree toe bend with it)
BALL_SHIFT = 0.005               # blend centre this far ahead of the Toes head (the body's own centre is ~0.07)
BLEND = (0.075, 0.097)           # foot weights below, body weights above (the body's seam ring is at 0.096)
BLEND_BACK = 0.072               # ...but at the heel the blend starts here, 6 mm above the heel seam: the
                                 # photo-matched boot's platform puts the insole at 0.066 there (0.045 before
                                 # 2026-11-17), and the seam must stay Ankle-only like the rigid sole
BLEND_TOP_BACK = 0.130           # ...and ends here at the heel: the platform squeezed the ramp to 2.5 cm,
                                 # and the back creased sharply under the heel strap when the foot pointed down
Y_BACK, Y_FRONT = -0.040, 0.000  # the blend's start and end move from the heel's to BLEND between these
LACE_SMOOTH = 0.006              # lace weights averaged over 6 mm (Gaussian sigma): strands that cross move as one
LEG_TOP = 0.30                   # visible-leg triangles below this are the upper's skin sources
LEG_SCALE = (1.0, 0.0, 0.0)      # (k, z0, z1): the leg weights' share of the blend times k below z0, rising
                                 # to x1 at z1 (1.0: as copied)
EYELET_SMOOTH = 0.0              # eyelet weights averaged over this (Gaussian sigma; 0: none)
PAIR_SMOOTH = 0.0                # eyelet parts closer than refit_to_body.RIGID_GROUP (a hook and its washer)
                                 # average their weights over this, within their group only (0: none)
UPPER_SMOOTH = (0.0, 0.0, 0.0)   # (sigma, z0, z1): the upper's weights averaged over sigma between z0 and z1,
                                 # faded over 10 mm outside (0: as copied)
BODY_TYPE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--body=")), "HUM_F")
if BODY_TYPE == "HUM_FS":
    # Body Type 2 (2026-11-20): the boots were refitted by tools/refit_to_body.py, which keeps the sole and
    # grows lengths x1.161 and heights over the sole's rim x1.174, the shaft following the leg. The height
    # and length blends below are the values above read off the refitted upper at the same vertices, so
    # they sit at the same places on the boot [derived]. The ball blend is centred on Body Type 2's own
    # Toes head (y 0.108, 14 mm ahead of where the foot fit puts Body Type 1's), with its widths scaled by
    # the foot's length ratio [mine]. The front blend's top, 0.104, is again the body's seam ring (Body
    # Type 2's visible leg starts at 0.105) [measured].
    BALL_HALF, BALL_SHIFT = 0.041, 0.006
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.078, 0.104), 0.073, 0.142
    Y_BACK, Y_FRONT = -0.028, 0.018
    LACE_SMOOTH = 0.007          # x1.161 with the lacing: at 6 mm one X slid through itself at a 25-degree
                                 # ankle bend (24 pairs) [mine]
elif BODY_TYPE == "GNO_F":
    # Gnome female (2026-11-21): refitted with Larian's x0.6 heights, sole included, and pushed off her
    # leg and stocking (tools/refit_to_body.py --foot-height=0.6 --foot-clear; gnome plan §9). The height and
    # length blends are the values above read off the refitted upper at the same vertices [derived]. Her
    # foot is as tall as Body Type 1's, so the front blend's top, 0.061, sits below her seam ring (0.089):
    # between them the upper takes the nearest visible skin's weights, as the stocking inside it does (it
    # ends at 0.073). The ball blend is centred on her own Toes head, its widths x0.851 with the foot's
    # length [mine]; the leg's skin sources stop at 0.18, Body Type 1's 0.30 at the same share of her shin
    # [derived].
    BALL_HALF, BALL_SHIFT = 0.030, 0.004
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.045, 0.061), 0.043, 0.078
    Y_BACK, Y_FRONT = -0.002, 0.034
    LACE_SMOOTH = 0.006          # Body Type 1's 6 mm. At 5 mm (her lacing is x0.6 as tall) the laces crossed
                                 # themselves at the X's in her run's 33-45 degree ankle flex (297 pairs; 236 at
                                 # 6 mm, with upper x laces 70; 8 mm sank them into the upper, 145) [mine]
    PAIR_SMOOTH = 0.006          # the top hooks and their washers sit 0.4 mm apart and crossed each other in
                                 # every ankle bend (up to 211 pairs in her sprint; 18 with this) [mine]
    LEG_TOP = 0.18
elif BODY_TYPE == "HFL_F":
    # Halfling female (2026-11-22): the gnome's skeleton, refitted with the gnome's options (halfling plan §10).
    # The blends are again Body Type 1's values read off the refitted upper at the same vertices [derived]; they
    # land within 3 mm of the gnome's. The front blend's top, 0.059, sits below her seam ring (0.085). The ball
    # blend's widths x0.889, her foot fit's length [mine]; LEG_TOP, LACE_SMOOTH and PAIR_SMOOTH as the gnome's
    # (the same shin, the same x0.6 lacing).
    BALL_HALF, BALL_SHIFT = 0.031, 0.004
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.045, 0.059), 0.043, 0.078
    Y_BACK, Y_FRONT = -0.002, 0.035
    LACE_SMOOTH = 0.006
    PAIR_SMOOTH = 0.006
    LEG_TOP = 0.18
    # Above the front blend the upper copies the nearest visible skin, which at the front is her seam ring: Knee
    # 0.70-0.73 there against the gnome's 0.52-0.58 (her own instep and forefoot, hidden, are Ankle: Knee <= 0.13).
    # As copied, her toe box took 0.65-0.73 leg weight (gnome 0.50-0.53) and rode down into the sole in her
    # sprint's 35-degree ankle flex (upper x sole 132 pairs, 2.9 mm; the gnome's boot in the same frame: none).
    # x0.73 = the gnome's 0.53 over her 0.73, tested in game on the gnome [derived]; it fades out between her seam
    # ring (0.085) and 0.110, where her front skin is all Knee (0.99) [measured]. Copying the hidden foot's skin
    # instead crumpled the laces in that flex (self 822 pairs; smoothed over 8-14 mm, 784-1096) (plan �10).
    LEG_SCALE = (0.73, 0.085, 0.110)
elif BODY_TYPE == "DWR_F":
    # Dwarf female (2026-11-23): refitted with Larian's sole x0.72, the upper brought down with it, and the shaft on
    # her own leg heights smoothed over 50 mm (refit_to_body.py --foot-height=0.72:sole --shaft-heights=leg:0.05;
    # dwarf plan section 12). The blends are again Body Type 1's values read off the refitted upper at the same
    # vertices [derived]; the back ones sit lower with her 48 mm platform. The front blend's top, 0.093, sits below
    # her seam ring (0.108). The ball blend's widths x1.09, her foot fit's length [mine]. LEG_TOP is Body Type 1's
    # 0.30 at the same share of her shin [derived]. PAIR_SMOOTH as the gnome's, for her hooks x0.95 [mine].
    BALL_HALF, BALL_SHIFT = 0.038, 0.005
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.068, 0.093), 0.055, 0.113
    Y_BACK, Y_FRONT = -0.040, 0.002
    PAIR_SMOOTH = 0.006
    LEG_TOP = 0.21
    # Above the front blend the upper copies her leg, whose Knee share climbs from 0.48 at her seam ring (0.108) to
    # 0.96 by 0.125. With her lacing squeezed into that band (x0.59), the bend folded the lacing on itself in every
    # ankle flex of 25 degrees or more: 1,748 crossing pairs at ankle-up-25, 1,995 in her sprint at 0.2 s, 10,902 over
    # the 54 poses, all at rest heights 104-126 mm [measured]. Averaged over 10 mm there, and the laces over 8 mm:
    # 163 and 185, 3,961 over the poses, 1,819 of them in her sprint's first frame, whose 49-degree flex pushes
    # Larian's own dwarf boots 13-30 mm into her leg (dwarf plan section 12) [measured]. 8 mm on the upper alone
    # left 1,006 at 0.5 s; 12-16 mm added crossings in every other frame [measured].
    UPPER_SMOOTH = (0.010, 0.095, 0.140)
    LACE_SMOOTH = 0.008
elif BODY_TYPE != "HUM_F":
    raise SystemExit(f"no blend values for body {BODY_TYPE}")
BODY = f"{BODY_TYPE}_NKD_Body_A_Mesh"
for _a in ARGS:                  # tuning overrides for pose tests: --ball-half=, --blend-top-back=, --blend-front=, --lace-smooth=, --leg-scale=k,z0,z1,
                                 # --upper-smooth=sigma,z0,z1
    if _a.startswith("--lace-smooth="):
        LACE_SMOOTH = float(_a.split("=", 1)[1])
    elif _a.startswith("--ball-half="):
        BALL_HALF = float(_a.split("=", 1)[1])
    elif _a.startswith("--blend-top-back="):
        BLEND_TOP_BACK = float(_a.split("=", 1)[1])
    elif _a.startswith("--pair-smooth="):
        PAIR_SMOOTH = float(_a.split("=", 1)[1])
    elif _a.startswith("--eyelet-smooth="):
        EYELET_SMOOTH = float(_a.split("=", 1)[1])
    elif _a.startswith("--blend-front="):
        BLEND = tuple(float(v) for v in _a.split("=", 1)[1].split(","))
    elif _a.startswith("--leg-scale="):
        LEG_SCALE = tuple(float(v) for v in _a.split("=", 1)[1].split(","))
    elif _a.startswith("--upper-smooth="):
        UPPER_SMOOTH = tuple(float(v) for v in _a.split("=", 1)[1].split(","))

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
smooth, add, finish = sl.smooth, sl.add, sl.finish


def side_of(p):
    return "L" if p.x >= 0 else "R"


toes_y = {s: (rig.matrix_world @ rig.data.bones[f"Toes_{s}"].head_local).y for s in "LR"}


def foot_weights(p):
    s = side_of(p)
    t = smooth((p.y - (toes_y[s] + BALL_SHIFT - BALL_HALF)) / (2 * BALL_HALF))
    return {f"Ankle_{s}": 1.0 - t, f"Toes_{s}": t}


# ------------------------------------------------------------------ the body's visible lower legs
hidden = sl.hidden_by_code(body.data, [FEET_CODE])        # hidden by the boots' `feet` mask
_bverts, _bweights = sl.world_verts(body), sl.vertex_weights(body)
legs = {s: sl.SkinSource(body, lambda tri, c, s=s: not hidden(tri) and c.z < LEG_TOP and abs(c.x) > 0.03
                         and side_of(c) == s, weights=_bweights, verts=_bverts) for s in "LR"}


def body_weights(p):
    return legs[side_of(p)].weights_at(p)


def boot_weights(p):
    k = smooth((p.y - Y_BACK) / (Y_FRONT - Y_BACK))
    z0 = BLEND_BACK + (BLEND[0] - BLEND_BACK) * k
    z1 = BLEND_TOP_BACK + (BLEND[1] - BLEND_TOP_BACK) * k
    t = smooth((p.z - z0) / (z1 - z0))
    if LEG_SCALE[0] != 1.0:
        t *= LEG_SCALE[0] + (1.0 - LEG_SCALE[0]) * smooth((p.z - LEG_SCALE[1]) / (LEG_SCALE[2] - LEG_SCALE[1]))
    w = add({}, foot_weights(p), 1.0 - t)
    if t > 0:
        add(w, body_weights(p), t)
    return finish(w)


# ------------------------------------------------------------------ apply
upper = bpy.data.objects[UPPER]
uv = sl.world_verts(upper)
uw = [boot_weights(p) for p in uv]
if UPPER_SMOOTH[0] > 0:          # the upper's weights averaged over sigma between z0 and z1, faded over 10 mm outside
    _sm = sl.spatial_smooth(uv, uw, UPPER_SMOOTH[0])
    _n = 0
    for _i, _p in enumerate(uv):
        _f = smooth((_p.z - UPPER_SMOOTH[1] + 0.01) / 0.01) * (1.0 - smooth((_p.z - UPPER_SMOOTH[2]) / 0.01))
        if _f > 0:
            uw[_i] = finish(add(add({}, uw[_i], 1.0 - _f), _sm[_i], _f))
            _n += 1
    print(f"OUT {UPPER}: {_n} vertices take weights averaged over {UPPER_SMOOTH[0] * 1000:.0f} mm "
          f"between {UPPER_SMOOTH[1]:.3f} and {UPPER_SMOOTH[2]:.3f} m")
upper.data.calc_loop_triangles()
utris = [tuple(t.vertices) for t in upper.data.loop_triangles]

# ------------------------------------------------------------------ pieces lying on the upper
_up, _forward, _lateral = sl.check_garment()["_axes"](rig)
FIT_POSES = [                                    # the ankle and toe bends of the boots' pose check
    [("Ankle_L", _lateral, 20), ("Ankle_R", _lateral, 20)],
    [("Ankle_L", _lateral, 25), ("Ankle_R", _lateral, 25)],
    [("Ankle_L", _lateral, -30), ("Ankle_R", _lateral, -30)],
    [("Ankle_L", _forward, 15), ("Ankle_R", _forward, -15)],
    [("Ankle_L", _forward, -12), ("Ankle_R", _forward, 12)],
    [("Toes_L", _lateral, 35), ("Toes_R", _lateral, 35)],
    [("Toes_L", _lateral, 40), ("Toes_R", _lateral, 40)],
    [("Ankle_L", _lateral, -15), ("Toes_L", _lateral, 30), ("Ankle_R", _lateral, -15), ("Toes_R", _lateral, 30)],
]
FIT_MU = 0.0003 ** 2     # pull toward the copied weights: a whole weight costs as much as a 0.3 mm misfit

results = {UPPER: uw}
sole = bpy.data.objects[SOLE]
results[SOLE] = [finish(foot_weights(p)) for p in sl.world_verts(sole)]

if any(o.mode != "OBJECT" for o in [bpy.context.object] if o):
    bpy.ops.object.mode_set(mode="OBJECT")
sl.bind(upper, rig, uw)                          # the fit poses the bound upper
samples = sl.posed_samples(rig, upper, FIT_POSES)
for name in (FACINGS, EYELETS, LACES):
    results[name], before, after = sl.fit_to_surface(sl.world_verts(bpy.data.objects[name]), uv, utris, uw, samples,
                                                     FIT_MU, COPY_ONLY)
    print(f"OUT {name}: largest misfit to the bent upper over {len(FIT_POSES)} poses, copied weights {before} mm,"
          f" fitted {after} mm")

if LACE_SMOOTH > 0:
    results[LACES] = sl.spatial_smooth(sl.world_verts(bpy.data.objects[LACES]), results[LACES], LACE_SMOOTH)
if EYELET_SMOOTH > 0:
    results[EYELETS] = sl.spatial_smooth(sl.world_verts(bpy.data.objects[EYELETS]), results[EYELETS], EYELET_SMOOTH)
if PAIR_SMOOTH > 0:
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import refit_to_body as rb  # noqa: E402
    _eo = bpy.data.objects[EYELETS]
    _ev = sl.world_verts(_eo)
    _groups, _ = rb.rigid_groups(np.array([tuple(v) for v in _ev]), np.array([tuple(e.vertices) for e in _eo.data.edges]))
    _paired = 0
    for _g in _groups:
        if len(_g) > 1:
            _idx = np.concatenate(_g)
            for _i, _w in zip(_idx, sl.spatial_smooth([_ev[i] for i in _idx], [results[EYELETS][i] for i in _idx],
                                                      PAIR_SMOOTH)):
                results[EYELETS][_i] = _w
            _paired += 1
    print(f"OUT {EYELETS}: {_paired} groups of touching parts average their weights over {PAIR_SMOOTH * 1000:.1f} mm")
for name, weights in results.items():
    obj = bpy.data.objects[name]
    sl.bind(obj, rig, weights)
    print("OUT " + sl.summary(obj, weights))
print("OUT Toes heads y:", {s: round(y, 4) for s, y in toes_y.items()}, "ball blend half-width", BALL_HALF,
      "height blend", BLEND, "at the heel", (BLEND_BACK, BLEND_TOP_BACK))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
