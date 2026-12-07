"""The Hello Owlie MD test item's workbench (2026-12-07): a copy of hello-owlie.blend in which the Marvelous Designer jacket
(tools/create_hello_owlie_jacket_mdtest.py: collection HOM_Jacket) IS the jacket, so the outfit's own stages run on it
unchanged: tools/uv_hello_owlie.py --item=jacket, skin_hello_owlie.py --items=jacket, texture_hello_owlie.py --item=jacket
and export_hello_owlie.py --item jacket, each with HO_JACKET_PROJECT=hello-owlie-jacket-md so the maps, records and the
GLB go to the test item's project. The live jacket (HO_Jacket) is kept in the copy, hidden, as live_HO_*; the workbench
itself is not changed.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/make_hello_owlie_mdtest_workbench.py
"""
import json
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reference/game/workbench/hello-owlie-mdtest.blend"
assert "HOM_Jacket" in bpy.data.collections, "run tools/create_hello_owlie_jacket_mdtest.py -- --save first"

live = bpy.data.collections["HO_Jacket"]
keep = bpy.data.collections.new("live_HO_Jacket")
bpy.context.scene.collection.children.link(keep)
for o in list(live.objects):
    live.objects.unlink(o)
    keep.objects.link(o)
    o.name = "live_" + o.name
    if o.data is not None:
        o.data.name = "live_" + o.data.name
keep.hide_render = True
bpy.context.view_layer.layer_collection.children["live_HO_Jacket"].exclude = True

md = bpy.data.collections["HOM_Jacket"]
moved = []
for o in list(md.objects):
    md.objects.unlink(o)
    live.objects.link(o)
    o.name = "HO_" + o.name[len("HOM_"):]
    if o.data is not None:
        o.data.name = o.name
    moved.append(o.name)
bpy.data.collections.remove(md)
jk = bpy.data.objects["HO_Jacket"]
# texture_hello_owlie.py finds the MD jacket's hem band as the piece whose name starts "Band"
jk["md_pieces"] = json.dumps(["Band" if n == "Hem Band" else n for n in json.loads(jk["md_pieces"])])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
print("OUT workbench", OUT, "jacket objects", moved, "pieces", jk["md_pieces"])
