"""Mosh Pit stage 4: posed review shots of all three items, with the game's normals (scripts/poserender.py).

Run after tools/skin_mosh_pit.py in the same Blender session (or on a workbench saved with its weights).

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/skin_mosh_pit.py --python tools/render_mosh_pit_poses.py -- --no-poses
  python -c "import sys; sys.path.insert(0, '.claude/skills/bg3-outfit-blender/scripts'); import poserender as pr;
             pr.compose('reference/game/workbench/build-mosh-pit-poses', 'projects/mosh-pit/review/stage4-poses.png', cols=5)"
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import poserender as pr  # noqa: E402
import skinlib as sl  # noqa: E402

rig = bpy.data.objects["Armature"]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BODY = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--body=")), "HUM_F")   # --body=HUM_FS on mosh-pit-fs.blend
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
K = 1.0 if BODY == "HUM_F" else max((body.matrix_world @ v.co).z for v in body.data.vertices) / 1.573   # heights and frame
DENIM, LEATHER, TAPE, BRASS, TOP = (0.20, 0.30, 0.48), (0.07, 0.07, 0.08), (0.80, 0.77, 0.70), (0.60, 0.52, 0.30), (0.17, 0.15, 0.27)
COL = {"MP_Cutoffs": DENIM, "MP_Yoke": DENIM, "MP_BackPockets": DENIM, "MP_PocketEdges": DENIM, "MP_CoinPocket": DENIM, "MP_Fly": DENIM,
       "MP_Loops": DENIM, "MP_Fringe": (0.55, 0.62, 0.72), "MP_RipThreads": (0.75, 0.78, 0.82), "MP_PocketBags": TAPE, "MP_Belt": LEATHER,
       "MP_Buckle": BRASS, "MP_CropTop": TOP, "MP_TopThreads": (0.30, 0.28, 0.42), "MP_Emblems": (0.75, 0.66, 0.30),
       "MP_ThighTapes": TAPE, "MP_CrossWrap": TAPE, "MP_ArmStrap": LEATHER, "MP_ArmBuckle": BRASS, "MP_ArmWrapDark": LEATHER,
       "MP_ArmWrapLight": TAPE, "MP_Bracelets": LEATHER, "MP_Bangles": BRASS, "MP_Glove": LEATHER,
       "MP_BootUpper": (0.10, 0.10, 0.11), "MP_BootSole": (0.05, 0.05, 0.05), "MP_BootStraps": (0.16, 0.15, 0.15), "MP_BootBuckles": BRASS}
S = lambda pose, piece, at, view, size, *rest: pr.Shot(pose, piece, tuple(c * K for c in at), view, size * K, *rest)
shots = {}
for pose in ("walk", "stride", "sit", "arms-raised", "arms-forward"):
    shots[f"{pose}-front"] = S(pose, "MP_Cutoffs", (0.0, 0.0, 0.95), (0.35, 1.0, 0.05), 1.9, 4.0, f"{pose}: front")
    shots[f"{pose}-back"] = S(pose, "MP_Cutoffs", (0.0, 0.0, 0.95), (-0.35, -1.0, 0.05), 1.9, 4.0, f"{pose}: back")
    shots[f"{pose}-hips"] = S(pose, "MP_Cutoffs", (0.0, 0.0, 1.00), (0.6, 1.0, 0.0), 0.62, 4.0, f"{pose}: hips")
    shots[f"{pose}-top"] = S(pose, "MP_CropTop", (0.0, 0.0, 1.42), (-0.6, 1.0, 0.0), 0.62, 4.0, f"{pose}: top")
    shots[f"{pose}-boots"] = S(pose, "MP_BootUpper", (0.0, 0.0, 0.24), (0.8, 1.0, 0.15), 0.70, 4.0, f"{pose}: boots")
out = ROOT / ("reference/game/workbench/build-mosh-pit-poses" + ("" if BODY == "HUM_F" else "-" + BODY.lower()))
pr.render(rig, body, COL, shots, sl.standard_poses(rig), out)
print("OUT poses", out, len(shots))
