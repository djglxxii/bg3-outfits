"""Harlequin Outfit, stage 4: skin weights for the heels and stockings (HUM_F, projects/harlequin-boots).

Run after tools/create_harlequin_boots.py, which rebuilds the pieces and so drops their weights:

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/skin_harlequin_boots.py -- [--save]

Method (references/footwear.md section 4 of the bg3-outfit-blender skill; tools/skin_sock_hop_shoes.py, passed in game): the
boot, its sole and heel, strap, buckle and zip are one rigid thing on the shin 80% (Knee_*) and the foot 20% (Ankle_*), each
side by the sign of x. The stocking follows the reshaped leg it lies on: the body's own weights, made the boot's below z .25
of the unshaped leg and blended back to the body's by .40 (meshlib.rigid_blend, as the Sock Hop leg piece), read at the
nearest place on the reshaped body (boots-form.npz, written by the create script). So inside the boot the stocking and the
boot move by one transform, and from the knee up the stocking moves as the skin under it.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
RIGID = ["HQ_BootUpper", "HQ_BootSole", "HQ_BootStrap", "HQ_BootBuckle", "HQ_BootZip"]
STOCKING, COLL, FORM_OBJ = "HQ_Stocking", "HQ_BootsItem", "HQ_Leg_Form"
SHIN, FOOT = 0.8, 0.2           # the Sock Hop heels', passed in game
Z0, Z1 = 0.25, 0.40             # rigid below Z0 of the unshaped leg, the body's own weights from Z1

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert listed == set(RIGID) | {STOCKING, FORM_OBJ, "HQ_Garter"}, f"{COLL} holds {sorted(listed)}"     # the garter: tools/skin_harlequin_motley.py

for name in RIGID:
    o = bpy.data.objects[name]
    V = sl.world_verts(o)
    assert all(abs(p.x) > 0.02 for p in V), f"{name}: a vertex within 2 cm of the middle"
    w = [{f"Knee_{'L' if p.x > 0 else 'R'}": SHIN, f"Ankle_{'L' if p.x > 0 else 'R'}": FOOT} for p in V]
    sl.bind(o, rig, w)
    print(f"OUT {name}: {len(V)} vertices on Knee {SHIN} + Ankle {FOOT}, by side")

# ---- the stocking on the reshaped leg
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
FP = np.load(ROOT / "reference/game/workbench/build-harlequin/boots-form.npz")["P"]
assert len(FP) == len(BV), "boots-form.npz is not this body's: rerun the create script"
CODE = ml.body_region_codes(body)
wb = []
for i, (p, w) in enumerate(zip(BV, BW)):
    t = float(ml.smoothstep_array(Z0, Z1, [p.z])[0])
    side = "L" if p.x > 0 else "R"
    out = {b: x * t for b, x in w.items()}
    out[f"Knee_{side}"] = out.get(f"Knee_{side}", 0.0) + SHIN * (1 - t)
    out[f"Ankle_{side}"] = out.get(f"Ankle_{side}", 0.0) + FOOT * (1 - t)
    wb.append(out)
FV = [Vector(p) for p in FP]
src = sl.SkinSource(body, lambda tri, c: all(abs(BV[i].x) > 0.004 and BV[i].z < 0.97 and abs(CODE[i] - 150) > 2 for i in tri.vertices),
                    wb, FV)
st = bpy.data.objects[STOCKING]
SV = sl.world_verts(st)
sw = [sl.finish(src.weights_at(p)) for p in SV]
wrong = sum(1 for p, w in zip(SV, sw) if any(b.endswith("_R" if p.x > 0 else "_L") for b in w))
assert wrong == 0, f"{wrong} stocking vertices took the other leg's weights"
sl.bind(st, rig, sw)
print("OUT", str(sl.summary(st, sw))[:300])

# ---- where the boot ends the stocking must still be on the boot's weights
top = max(p.z for n in RIGID for p in sl.world_verts(bpy.data.objects[n]))
worst = 0.0
for p, w in zip(SV, sw):
    if p.z < top + 0.004:
        side = "L" if p.x > 0 else "R"
        want = {f"Knee_{side}": SHIN, f"Ankle_{side}": FOOT}
        worst = max(worst, max(abs(w.get(k, 0.0) - want.get(k, 0.0)) for k in set(want) | set(w)))
print(f"OUT the boot's rim at z {top:.4f}; the stocking's largest difference from the boot's weights up to there {worst:.4f}")
assert worst < 0.02, "the stocking bends inside the boot"
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
