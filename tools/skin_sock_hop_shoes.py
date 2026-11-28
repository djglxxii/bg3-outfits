"""Sock Hop Outfit, stage 4: skin weights for the shoes and socks (HUM_F, projects/sock-hop-shoes).

Run after tools/create_sock_hop_shoes.py, which rebuilds the pieces and so drops their weights:

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/skin_sock_hop_shoes.py -- [--save]

Method: everything follows what it sits on (references/skinning.md of the bg3-outfit-blender skill). The shoe, its strap and
buckle and the sock sit on the reshaped lower leg (SH_Leg_Skin, built by the create script), which below z .25 is bound 80% to
the shin (Knee_*) and 20% to the foot (Ankle_*), blending to the body's own weights by z .40. The sock's top is at z .2235, so
every piece takes exactly the leg's weights there: one blend of two bones for the whole foot, so in any pose the pieces and the
leg under them move by the same transform and cannot cross one another. The rough test shipped the same weights on its shoe and
sock (tools/create_sock_hop_test.py `footwear`, 1.0.0.1-1.0.0.19; the skill's references/footwear.md §1 and §4): the shoe
follows the shin, tilted 3 degrees toe-up, and the vanilla foot is masked. Each side by the sign of x.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS

PIECES = ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]
COLL = "SH_ShoesItem"
LEG = "SH_Leg_Skin"
SHIN, FOOT = 0.8, 0.2           # the rough test's, passed in game
RIGID_BELOW = 0.25              # the leg piece is rigid below this height (create_sock_hop_shoes.py: `ml.skin_piece` with `ml.rigid_blend`)

rig = bpy.data.objects["Armature"]
coll = bpy.data.collections[COLL]
listed = {o.name for o in coll.objects if o.type == "MESH"}
if listed != set(PIECES) | {LEG}:
    raise RuntimeError(f"{COLL} holds {sorted(listed)}, the script's list is {sorted(PIECES + [LEG])}")


def side_weights(o):
    """{group: [(vertex, weight)]}: each vertex on its side's shin and foot."""
    xs = np.array([(o.matrix_world @ v.co).x for v in o.data.vertices])
    if np.any(np.abs(xs) < 0.02):
        raise RuntimeError(f"{o.name}: a vertex within 2 cm of the middle, x {xs[np.argmin(np.abs(xs))]:.4f}")
    out = {}
    for s, side in ((xs > 0, "L"), (xs < 0, "R")):
        ids = np.flatnonzero(s).tolist()
        out[f"Knee_{side}"] = [(i, SHIN) for i in ids]
        out[f"Ankle_{side}"] = [(i, FOOT) for i in ids]
    return out


for name in PIECES:
    o = bpy.data.objects[name]
    o.vertex_groups.clear()
    for g, pairs in side_weights(o).items():
        vg = o.vertex_groups.new(name=g)
        for i, w in pairs:
            vg.add([i], w, "REPLACE")
    if o.parent != rig:
        mw = o.matrix_world.copy()
        o.parent = rig
        o.matrix_parent_inverse = rig.matrix_world.inverted()
        o.matrix_world = mw
    if not any(m.type == "ARMATURE" for m in o.modifiers):
        o.modifiers.new("Armature", "ARMATURE").object = rig
    print(f"OUT {name}: {len(o.data.vertices)} vertices on Knee {SHIN} + Ankle {FOOT}, by side")

# The leg under them: below RIGID_BELOW it must hold the same weights, or the sock and the leg would part in a pose.
leg = bpy.data.objects[LEG]
names = {g.index: g.name for g in leg.vertex_groups}
worst, n_low = 0.0, 0
for v in leg.data.vertices:
    p = leg.matrix_world @ v.co
    if p.z >= RIGID_BELOW:
        continue
    n_low += 1
    side = "L" if p.x > 0 else "R"
    want = {f"Knee_{side}": SHIN, f"Ankle_{side}": FOOT}
    have = {names[g.group]: g.weight for g in v.groups if g.weight > 0}
    worst = max(worst, max(abs(have.get(k, 0.0) - want.get(k, 0.0)) for k in set(want) | set(have)))
print(f"OUT {LEG}: {n_low} vertices below z {RIGID_BELOW}; largest difference from the shoe's weights {worst:.4f}")
if worst > 1e-3:
    raise RuntimeError(f"{LEG} is not on the shoe's weights below z {RIGID_BELOW}")
top = max((o.matrix_world @ v.co).z for n in PIECES for o in [bpy.data.objects[n]] for v in o.data.vertices)
print(f"OUT highest point of the pieces z {top:.4f} (the leg is rigid below {RIGID_BELOW})")
if top >= RIGID_BELOW:
    raise RuntimeError("a piece reaches where the leg starts to bend")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
