"""Tangerine Tide Outfit, stage 4: skin weights for the boots (HUM_F, projects/tangerine-tide-boots).

Run after tools/create_tangerine_tide_boots.py, which rebuilds the pieces without weights (the leg skin piece, TT_Leg_Skin,
gets its weights there: rigid with the boot up to its rim, the body's own from 15 cm above it):

  blender.cmd --background reference/game/workbench/tangerine-tide-boots-hq.blend --python-exit-code 1
      --python tools/skin_tangerine_tide_boots.py -- [--save]

The Harlequin boots' method (tools/skin_harlequin_boots.py, passed in game; the Sock Hop heels' before it): the boot, its
sole and heel, strap, buckle and zip pull are one rigid thing on the shin 80% (Knee_*) and the foot 20% (Ankle_*), by side.
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

SAVE = "--save" in sys.argv
RIGID = ["TT_BootUpper", "TT_BootSole", "TT_BootStrap", "TT_BootBuckle", "TT_BootZip"]
SHIN, FOOT = 0.8, 0.2
rig = bpy.data.objects["Armature"]
for name in RIGID:
    o = bpy.data.objects[name]
    V = sl.world_verts(o)
    assert all(abs(p.x) > 0.02 for p in V), f"{name}: a vertex within 2 cm of the middle"
    sl.bind(o, rig, [{f"Knee_{'L' if p.x > 0 else 'R'}": SHIN, f"Ankle_{'L' if p.x > 0 else 'R'}": FOOT} for p in V])
    print(f"OUT {name}: {len(V)} vertices on Knee {SHIN} + Ankle {FOOT}, by side")
leg = bpy.data.objects["TT_Leg_Skin"]
assert any(m.type == "ARMATURE" for m in leg.modifiers) or leg.parent == rig, "TT_Leg_Skin has no armature"
print("OUT TT_Leg_Skin: weights from the create script,", len(leg.vertex_groups), "groups")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
