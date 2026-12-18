"""Harlequin Outfit, stage 4: skin weights for the glove (HUM_F, projects/harlequin-glove).

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/skin_harlequin_glove.py -- [--save]

The glove is the arm's own shape a cloth's thickness out, so it moves as the skin under it: each vertex takes the body's
weights at the nearest place on her right arm's skin, the arm's own bones only (as the Mosh Pit glove, which passed in
game: tools/skin_mosh_pit.py).
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

SAVE = "--save" in sys.argv
ARM = ("Shoulder", "Elbow", "Wrist", "Finger")
rig = bpy.data.objects["Armature"]
BODY = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--body=")), "HUM_F")   # GNO_F: gnome plan stage E
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
arm_bone = lambda b: (b.endswith("_R") or "_R_" in b) and any(k in b for k in ARM)      # noqa: E731
share = lambda i: sum(x for b, x in BW[i].items() if arm_bone(b))                      # noqa: E731
src = sl.SkinSource(body, lambda t, c: min(share(i) for i in t.vertices) > 0.5, BW, BV)
glove = bpy.data.objects["HQ_Glove"]
V = sl.world_verts(glove)
w = [sl.finish({k: v for k, v in src.weights_at(p).items() if arm_bone(k)}) for p in V]
sl.bind(glove, rig, w)
print("OUT", str(sl.summary(glove, w))[:400])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
