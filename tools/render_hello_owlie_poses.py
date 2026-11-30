"""Hello Owlie stage 4: posed review shots of all three items, with the game's normals (scripts/poserender.py).

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/skin_hello_owlie.py --python tools/render_hello_owlie_poses.py -- --no-poses
  python -c "import sys; sys.path.insert(0, '.claude/skills/bg3-outfit-blender/scripts'); import poserender as pr;
             pr.compose('reference/game/workbench/build-hello-owlie-poses', 'projects/hello-owlie/review/stage4-poses.png', cols=5)"
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import poserender as pr  # noqa: E402
import skinlib as sl  # noqa: E402

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
WHITE, PINK, METAL, BROWN, HOT = (0.80, 0.79, 0.78), (0.80, 0.42, 0.55), (0.55, 0.55, 0.58), (0.40, 0.28, 0.20), (0.85, 0.30, 0.50)
COL = {}
for o in bpy.data.objects:
    if o.name.startswith("HO_") and o.type == "MESH":
        COL[o.name] = WHITE
for n in ("HO_Belt", "HO_Garters", "HO_CropTop", "HO_PocketBags", "HO_BootUpper", "HO_BootCord", "HO_PomPoms"):
    COL[n] = PINK
for n in ("HO_Buckle", "HO_Eyelets", "HO_GarterMetal", "HO_Zip"):
    COL[n] = METAL
for n in ("HO_Mascot", "HO_BootMascot", "HO_JacketMascot"):
    COL[n] = BROWN
COL["HO_Hearts"] = HOT
COL["HO_BootSole"] = (0.85, 0.72, 0.75)
S = pr.Shot
shots = {}
for pose in ("walk", "stride", "sit", "arms-raised", "arms-forward"):
    shots[f"{pose}-front"] = S(pose, "HO_Cutoffs", (0.0, 0.0, 0.95), (0.35, 1.0, 0.05), 1.9, 4.0, f"{pose}: front")
    shots[f"{pose}-back"] = S(pose, "HO_Cutoffs", (0.0, 0.0, 0.95), (-0.35, -1.0, 0.05), 1.9, 4.0, f"{pose}: back")
    shots[f"{pose}-garters"] = S(pose, "HO_Cutoffs", (0.0, 0.0, 0.92), (0.7, 1.0, 0.0), 0.70, 4.0, f"{pose}: garters")
    shots[f"{pose}-jacket"] = S(pose, "HO_Jacket", (0.0, 0.0, 1.40), (-0.6, 1.0, 0.0), 0.75, 4.0, f"{pose}: jacket")
    shots[f"{pose}-boots"] = S(pose, "HO_BootUpper", (0.0, 0.0, 0.24), (0.8, 1.0, 0.15), 0.75, 4.0, f"{pose}: boots")
out = ROOT / "reference/game/workbench/build-hello-owlie-poses"
pr.render(rig, body, COL, shots, sl.standard_poses(rig), out)
print("OUT poses", out, len(shots))
