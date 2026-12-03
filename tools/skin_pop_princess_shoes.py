"""Pop Princess Outfit, stage 4: skin weights for the camp shoes item's five pieces (HUM_F).

Run after create_pop_princess_hightops.py and create_pop_princess_warmers.py, which rebuild their pieces and so drop
the weights:

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/skin_pop_princess_shoes.py -- [--save] [--report=<json>]

Then tools/check_aerobics_footwear_poses.py pieces=PP_ShoeUpper,PP_ShoeSole,PP_ShoeEyelets,PP_ShoeLaces,PP_Warmer
attr=PP_Region (the pose gate).

Method: the Aerobics footwear's, which passed in game on its first build (tools/skin_aerobics_footwear.py;
references/skinning.md, "Closed footwear"), with skinlib.FootwearWeights' defaults (the Aerobics numbers):
- One function of position weights the upper, the sole and the warmer (skinning.md: give one weight function to parts
  that meet): the knee's share by the angle round the ankle joint in the side view, the rest the foot's. The warmer's
  front hem rests on the laces and its back falls over the heel counter, so each part of it moves with what it lies on:
  the hem on the foot, the folds over the shin with the leg.
- The leg's part is Knee 1.0, as the skin under the warmer is [measured 2026-12-02 on the workbench body: Knee_L 1.00
  front and back from z 0.36 to 0.52; Hip_L comes in from 0.54]. So the warmer's top (z 0.52) is rigid with the
  calf under it, as the Aerobics cuff was.
- The eyelets and the laces lie on the upper (its eyestays are part of it here): they start from its weights at the
  nearest point and are fitted to the bound upper over Dorothy's eight ankle and toe bends (skinlib.fit_to_surface);
  the laces are then averaged over 6 mm, so the strands at each X move as one.
The item masks feet (150) and shins (36): the skin under the shoe and the warmer's lower part is not drawn; the calf
above z 0.37 is, under the warmer. At most four influences a vertex, weights under 0.01 dropped, normalized.
"""
import json
import math
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage4-shoes-skin.json"))
RIG, BODY, COLL = "Armature", "HUM_F_NKD_Body_A_Mesh", "PP_ShoesItem"
UPPER, SOLE, EYELETS, LACES, WARMER = "PP_ShoeUpper", "PP_ShoeSole", "PP_ShoeEyelets", "PP_ShoeLaces", "PP_Warmer"
BY_FUNCTION = (UPPER, SOLE, WARMER)
LACE_SMOOTH = float(OPT.get("lace-smooth", 0.006))   # [Aerobics]

rig = bpy.data.objects[RIG]
coll = sorted(o.name for o in bpy.data.collections[COLL].objects)
if coll != sorted(BY_FUNCTION + (EYELETS, LACES)):
    raise SystemExit(f"{COLL} holds {coll}, not this script's pieces")
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

FW = sl.FootwearWeights(rig)                         # the Aerobics defaults
body = bpy.data.objects[BODY]
_bw = sl.vertex_weights(body)
_calf = [w.get("Knee_L", 0.0) for p, w in zip(sl.world_verts(body), _bw) if p.x > 0.03 and 0.36 <= p.z <= 0.52]
print(f"OUT the body's left calf z 0.36-0.52: {len(_calf)} vertices, Knee_L share min {min(_calf):.3f}")

results = {n: [FW(p) for p in sl.world_verts(bpy.data.objects[n])] for n in BY_FUNCTION}

_up, _forward, _lateral = sl.check_garment()["_axes"](rig)
FIT_POSES = list(sl.foot_poses(rig).values())        # Dorothy's eight ankle and toe bends, as the Aerobics fit
FIT_MU = 0.0003 ** 2
upper = bpy.data.objects[UPPER]
sl.bind(upper, rig, results[UPPER])
samples = sl.posed_samples(rig, upper, FIT_POSES)
uv = sl.world_verts(upper)
upper.data.calc_loop_triangles()
ut = [tuple(t.vertices) for t in upper.data.loop_triangles]
fit = {}
for name in (EYELETS, LACES):
    results[name], before, after = sl.fit_to_surface(sl.world_verts(bpy.data.objects[name]), uv, ut, results[UPPER],
                                                     samples, FIT_MU)
    fit[name] = {"copied_mm": before, "fitted_mm": after}
    print(f"OUT {name}: largest misfit to the bent upper over {len(FIT_POSES)} poses, copied {before} mm, fitted {after} mm")
if LACE_SMOOTH > 0:
    results[LACES] = sl.spatial_smooth(sl.world_verts(bpy.data.objects[LACES]), results[LACES], LACE_SMOOTH)

summaries = {}
for name, weights in results.items():
    obj = bpy.data.objects[name]
    sl.bind(obj, rig, weights)
    summaries[name] = sl.summary(obj, weights)
    print("OUT " + summaries[name])

# where the leg's share falls on the warmer (left side), by height, front and back
wv = sl.world_verts(bpy.data.objects[WARMER])
rows = {}
for z in (0.05, 0.08, 0.11, 0.14, 0.18, 0.24, 0.30, 0.36, 0.44, 0.52):
    ring = [(p, w) for p, w in zip(wv, results[WARMER]) if p.x > 0 and abs(p.z - z) < 0.006]
    if ring:
        f = max(ring, key=lambda e: e[0].y)
        b = min(ring, key=lambda e: e[0].y)
        rows[f"{z:.2f}"] = dict(front=round(f[1].get("Knee_L", 0.0), 3), back=round(b[1].get("Knee_L", 0.0), 3),
                                front_deg=round(FW.from_shin(f[0]), 1), back_deg=round(FW.from_shin(b[0]), 1))
        print(f"OUT warmer z {z:.2f}: Knee_L front {rows[f'{z:.2f}']['front']:.3f} ({rows[f'{z:.2f}']['front_deg']:+.0f} deg), "
              f"back {rows[f'{z:.2f}']['back']:.3f} ({rows[f'{z:.2f}']['back_deg']:+.0f} deg)")
cuff = [w.get("Knee_L", 0.0) for p, w in zip(wv, results[WARMER]) if p.x > 0 and p.z > 0.37]
print(f"OUT the warmer over the visible calf (z > 0.37): Knee_L min {min(cuff):.4f}")
REPORT.write_text(json.dumps(dict(method="FootwearWeights defaults (Aerobics)", fit=fit, warmer_knee_left=rows,
                                  warmer_visible_calf_knee_min=round(min(cuff), 4), lace_smooth=LACE_SMOOTH,
                                  shin_axis_deg=round(math.degrees(FW.shin["L"]), 2), summaries=summaries), indent=1)
                  + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
