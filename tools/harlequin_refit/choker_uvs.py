"""Gnome plan stage F (2026-12-17): the choker made again at her neck (tools/create_harlequin_choker.py --body=...) comes
with the create script's own UVs; the shipped choker samples the Motley atlas's UVs (tools/uv_harlequin.py), which
tools/split_harlequin_choker.py moves into the choker's own atlas. Both chokers are made by one script, face for face, so
her choker takes Body Type 1's UVs loop for loop (the script stops if the faces differ).

  blender.cmd --background reference/game/workbench/harlequin-gno.blend --python-exit-code 1
      --python tools/harlequin_refit/choker_uvs.py -- [--save]
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "reference/game/workbench/harlequin.blend"
ours = bpy.data.objects["HQ_Choker"].data
with bpy.data.libraries.load(str(SRC), link=False) as (src, dst):
    dst.objects = ["HQ_Choker"]
theirs = dst.objects[0].data
assert [tuple(p.vertices) for p in theirs.polygons] == [tuple(p.vertices) for p in ours.polygons], "the chokers' faces differ"
assert len(theirs.uv_layers) == 1 and len(ours.uv_layers) == 1
ours.uv_layers[0].data.foreach_set("uv", [c for d in theirs.uv_layers[0].data for c in d.uv])
ours.update()
print(f"OUT HQ_Choker: {len(ours.loops)} loops take Body Type 1's UVs")
bpy.data.objects.remove(dst.objects[0], do_unlink=True)
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
