"""Dragon Officer Outfit, stage 4: skin weights for the knee boots (HUM_F, projects/dragon-officer-boots).

Run after tools/create_dragon_officer_boots.py, which rebuilds the pieces and so drops their weights:

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/skin_dragon_officer_boots.py -- [--save] [--foot=0.0]

The boot, its sole and heel, cuff, eyelets and laces are one rigid thing on the shin (Knee_*), each side by the sign of
x: the weights of Queen's Garments' tall heeled boots, the user's examples. The heels that passed here (Sock Hop,
Harlequin) are on the shin 80% and the foot 20%, but they end at the ankle: on a shaft 37 cm tall, 20% of the ankle's
turn would move the rim 5 cm against the calf. --foot=<share> tries a share on Ankle_* all the same. The reshaped leg
(DO_Leg_Skin) is weighted by the create script: the boot's weights inside the boot, the body's own above z .48.
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
FOOT = float(OPT.get("foot", 0.0))
RIGID = ["DO_BootUpper", "DO_BootSole", "DO_BootCuff", "DO_BootEyelets", "DO_BootLaces"]
COLL, LEG = "DO_BootsItem", "DO_Leg_Skin"

rig = bpy.data.objects["Armature"]
listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert listed == set(RIGID) | {LEG}, f"{COLL} holds {sorted(listed)}"
for name in RIGID:
    o = bpy.data.objects[name]
    V = sl.world_verts(o)
    assert all(abs(p.x) > 0.02 for p in V), f"{name}: a vertex within 2 cm of the middle"
    w = []
    for p in V:
        s = "L" if p.x > 0 else "R"
        w.append({f"Knee_{s}": 1.0 - FOOT, f"Ankle_{s}": FOOT} if FOOT > 0 else {f"Knee_{s}": 1.0})
    sl.bind(o, rig, w)
    print(f"OUT {name}: {len(V)} vertices on Knee {1 - FOOT:.2f}" + (f" + Ankle {FOOT:.2f}" if FOOT else "") + ", by side")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
