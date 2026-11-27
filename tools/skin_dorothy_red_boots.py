"""Dorothy's Red Boots: skin weights for DOR_RedBootUpper and DOR_RedBootSole (stage 4), ankle-articulated
like vanilla boots and the lace-up boots (tools/skin_dorothy_boots.py, whose docstring has the HUM_F
measurements and the pose tests behind each choice).

Run after tools/create_dorothy_red_boots.py, which rebuilds the pieces and so drops their weights:

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/skin_dorothy_red_boots.py -- [--save] [--ball-half=] [--blend-top-back=] [--body=HUM_FS|GNO_F|HFL_F|DWR_F]

The same weighting as the lace-ups, which has no facings, laces or straps here to fit:
- The shaft takes the body's weights at the nearest visible skin point (the body's lower leg is Knee_*
  only from its 0.13 m ring up, so above that the tube rides the shin as one piece), and the stocking
  inside it (footless, ending at 0.087) carries the same body weights, so leg, stocking and boot move
  together.
- Below, the upper and the sole take Ankle, with Toes across the ball: a smoothstep BALL_HALF either side
  of a centre BALL_SHIFT ahead of the Toes head. The block heel and the rear sole are Ankle only, rigid as
  recipes §2a asks; sole and upper share the function, so their seam moves as one.
- The two blend in height: at the heel from 0.072 (6 mm over the insole at the heel seat, 0.066, which
  must stay rigid with the heel) up to 0.130, as the lace-ups (their insole at the heel is also 0.066).
  At the front from 0.075 up to 0.200, where the lace-ups stop at 0.097 (the body's seam ring): this
  boot's vamp meets the shaft front in a concave corner at about z 0.135, and with the lace-ups' 0.097
  the corner sat ~90% on the shin while the vamp just below it was on the foot, so the corner folded
  onto itself when the foot flexed up (1 crossing pair at 20 degrees, 8 at 25, 11 at 30). Spread over the
  corner, the instep bends instead (2026-11-20, pose check, 0.075 to): 0.12 folded at 20 and 25 degrees;
  0.14 at 20 and 25 (11 and 56 pairs); 0.16 at 25 (13); 0.18 clean to 25, 9 pairs at 30; 0.20 clean to 30
  and in every pose of the check, with no point of the leg or stocking inside the boot.
The pose check is tools/check_dorothy_boot_poses.py pieces=DOR_RedBootUpper,DOR_RedBootSole; posed renders
are tools/render_dorothy_poses.py shots=redboot-....
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS

BODY, RIG = "HUM_F_NKD_Body_A_Mesh", "Armature"
UPPER, SOLE = "DOR_RedBootUpper", "DOR_RedBootSole"
FEET_CODE = 150.5                # body COLOR_0 green of the feet hide region (docs/outfit-art-workflow.md)
BALL_HALF = 0.035                # the lace-up's values (skin_dorothy_boots.py), apart from BLEND's top
BALL_SHIFT = 0.005
BLEND = (0.075, 0.200)           # foot weights below, body weights above, at the front [mine; see above]
BLEND_BACK = 0.072
BLEND_TOP_BACK = 0.130
Y_BACK, Y_FRONT = -0.040, 0.000
SKIN_TOP = 0.40                  # body triangles up to here are skin sources (the collar is at 0.30)
UPPER_SMOOTH = (0.0, 0.0, 0.0)   # (sigma, z0, z1): the upper's weights averaged over sigma between z0 and z1,
                                 # faded over 10 mm outside (0: as copied)
BODY_TYPE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--body=")), "HUM_F")
if BODY_TYPE == "HUM_FS":
    # Body Type 3 (2026-11-20): as skin_dorothy_boots.py, the values above read off the refitted upper at the
    # same vertices [derived]; the ball blend centred on Body Type 3's own Toes head, widths x1.161 [mine].
    BALL_HALF, BALL_SHIFT = 0.041, 0.006
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.080, 0.220), 0.073, 0.142
    Y_BACK, Y_FRONT = -0.028, 0.018
elif BODY_TYPE == "GNO_F":
    # Gnome female (2026-11-21): as skin_dorothy_boots.py, the values above read off the refitted upper at the
    # same vertices [derived]; the ball blend centred on her own Toes head, widths x0.851 [mine]; the skin
    # sources stop at 0.228, Body Type 1's 0.40 at the same share of her shin [derived].
    BALL_HALF, BALL_SHIFT = 0.030, 0.004
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.046, 0.122), 0.043, 0.078
    Y_BACK, Y_FRONT = 0.000, 0.035
    SKIN_TOP = 0.228
elif BODY_TYPE == "HFL_F":
    # Halfling female (2026-11-22): as skin_dorothy_boots.py, the values above read off the refitted upper at the
    # same vertices [derived]; the ball blend's widths x0.889 [mine]; SKIN_TOP as the gnome's (the same shin).
    BALL_HALF, BALL_SHIFT = 0.031, 0.004
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.045, 0.120), 0.043, 0.078
    Y_BACK, Y_FRONT = -0.005, 0.033
    SKIN_TOP = 0.228
elif BODY_TYPE == "DWR_F":
    # Dwarf female (2026-11-23): as skin_dorothy_boots.py, the values above read off the refitted upper at the same
    # vertices [derived]; the ball blend's widths x1.09 [mine]; the skin sources stop at 0.272, Body Type 1's 0.40
    # at the same share of her shin [derived].
    BALL_HALF, BALL_SHIFT = 0.038, 0.005
    BLEND, BLEND_BACK, BLEND_TOP_BACK = (0.079, 0.154), 0.055, 0.113
    Y_BACK, Y_FRONT = -0.043, 0.001
    SKIN_TOP = 0.272
    # As copied, the upper folded on itself at the instep in her ankle flexes (913 crossing pairs over the 54 poses,
    # at rest heights 85-174 mm). Averaged over 14 mm there: 265, all in her sprint at 0.0 s (Larian's dwarf boots
    # sink 13-30 mm into her leg in that frame) and 0.5 s; 10 mm left 307 [measured] (dwarf plan section 12).
    UPPER_SMOOTH = (0.014, 0.085, 0.160)
elif BODY_TYPE != "HUM_F":
    raise SystemExit(f"no blend values for body {BODY_TYPE}")
BODY = f"{BODY_TYPE}_NKD_Body_A_Mesh"
for _a in ARGS:                  # tuning overrides for pose tests (--upper-smooth=sigma,z0,z1)
    if _a.startswith("--ball-half="):
        BALL_HALF = float(_a.split("=", 1)[1])
    elif _a.startswith("--blend-top-back="):
        BLEND_TOP_BACK = float(_a.split("=", 1)[1])
    elif _a.startswith("--blend-front="):
        BLEND = tuple(float(v) for v in _a.split("=", 1)[1].split(","))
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


hidden = sl.hidden_by_code(body.data, [FEET_CODE])        # hidden by the boots' `feet` mask
_bverts, _bweights = sl.world_verts(body), sl.vertex_weights(body)
legs = {s: sl.SkinSource(body, lambda tri, c, s=s: not hidden(tri) and c.z < SKIN_TOP and abs(c.x) > 0.03
                         and side_of(c) == s, weights=_bweights, verts=_bverts) for s in "LR"}


def boot_weights(p):
    k = smooth((p.y - Y_BACK) / (Y_FRONT - Y_BACK))
    z0 = BLEND_BACK + (BLEND[0] - BLEND_BACK) * k
    z1 = BLEND_TOP_BACK + (BLEND[1] - BLEND_TOP_BACK) * k
    t = smooth((p.z - z0) / (z1 - z0))
    w = add({}, foot_weights(p), 1.0 - t)
    if t > 0:
        add(w, legs[side_of(p)].weights_at(p), t)
    return finish(w)


if any(o.mode != "OBJECT" for o in [bpy.context.object] if o):
    bpy.ops.object.mode_set(mode="OBJECT")
uv = sl.world_verts(bpy.data.objects[UPPER])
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
results = {UPPER: uw, SOLE: [finish(foot_weights(p)) for p in sl.world_verts(bpy.data.objects[SOLE])]}
for name, weights in results.items():
    obj = bpy.data.objects[name]
    sl.bind(obj, rig, weights)
    print("OUT " + sl.summary(obj, weights))
print("OUT Toes heads y:", {s: round(y, 4) for s, y in toes_y.items()}, "ball blend half-width", BALL_HALF,
      "height blend", BLEND, "at the heel", (BLEND_BACK, BLEND_TOP_BACK))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
