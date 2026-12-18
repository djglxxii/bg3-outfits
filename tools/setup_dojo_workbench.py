"""Dojo Outfit: stage 2, the workbench (reference/game/workbench/dojo.blend, git-ignored: it holds the vanilla body).

Starts from reference/game/bodies/HUM_F/HUM_F_reference.blend (its own Armature, the vanilla export order), adds the
item collections and the pulled reference parts:
- DJ_Donor: Larian's Bard Shoes (HUM_F_CLT_Bard_Footwear_A#01), the boots' donor: may be cut from.
- DJ_Study: Skirbie's Crimson Monarch panels (#23 front, #24 back): STUDY ONLY, never exported or shipped.
- DJ_Dress, DJ_Boots, DJ_Bracers: one piece list per item (pipeline-scripts.md).

  tools/bin/blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/setup_dojo_workbench.py -- [--save]
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reference/game/workbench/dojo.blend"
PULLS = [("DJ_Donor", ROOT / "reference/game/catalog/_pulled/vanilla/HUM_F_CLT_Bard_Footwear_A-01-shoe.blend"),
         ("DJ_Study", ROOT / "reference/game/catalog/_pulled/eqlngerie-1207/modokawa_panels.blend")]
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.data.pose_position == "POSE", "the reference armature must be in Pose Position"
scene = bpy.context.scene


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    return c


for name in ("DJ_Dress", "DJ_Boots", "DJ_Bracers"):
    collection(name)

for coll_name, path in PULLS:
    assert path.exists(), f"pull it first: {path}"
    coll = collection(coll_name)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("PULL_")]
    for ob in dst.objects:
        coll.objects.link(ob)
        ob.parent = rig
        for m in ob.modifiers:
            if m.type == "ARMATURE":
                m.object = rig
        if coll_name == "DJ_Study":
            ob.name = "STUDY_" + ob.name
            ob.hide_render = True
        print(coll_name, ob.name, len(ob.data.polygons), "faces")

print("rig", rig.name, "bones", len(rig.data.bones), "pose", rig.data.pose_position)
print("collections", [c.name for c in scene.collection.children])
if "--save" in args:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=False)
    print("saved", OUT)
