"""Body Type 3 carry, last step: copy the Body Type 1 workbench's UVs and TT_Region tags onto the pieces the chain rebuilt
(the skirt, graded by tools/create_tangerine_tide_skirt.py --body=; the rings, tabs, belt, buckle and loops: tools/create_tangerine_tide_rings.py and _belt.py make their own UVs, or none),
loop by loop. They have Body Type 1's topology exactly (checked here: the loops' vertex indices must match), so the one
texture set, painted wear and badge included, serves both bodies.

  blender.cmd --background reference/game/workbench/tangerine-tide-fs.blend --python-exit-code 1
      --python tools/copy_tangerine_tide_uvs.py -- [--source=reference/game/workbench/tangerine-tide-copper-study.blend] [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SRC = ROOT / OPT.get("source", "reference/game/workbench/tangerine-tide-copper-study.blend")
PIECES = ["TT_Skirt", "TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops"]   # the skirt graded by its recipe (2026-12-15)

with bpy.data.libraries.load(str(SRC), link=False) as (src, dst):
    dst.meshes = [bpy.data.objects[n].data.name for n in []] or []
    dst.objects = [n for n in src.objects if n in PIECES]
by_name = {}
for o in dst.objects:
    by_name[o.name.split(".")[0]] = o
for n in PIECES:
    o, s = bpy.data.objects[n], by_name[n]
    me, sm = o.data, s.data
    a = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", a)
    b = np.zeros(len(sm.loops), int); sm.loops.foreach_get("vertex_index", b)
    assert len(a) == len(b) and (a == b).all(), n + ": topology differs from Body Type 1"
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    for su in sm.uv_layers:
        uv = np.zeros(len(sm.loops) * 2); su.data.foreach_get("uv", uv)
        me.uv_layers.new(name=su.name).data.foreach_set("uv", uv)
    for at in sm.attributes:
        if not at.name.startswith(("TT_", "PP_")):
            continue
        vals = np.zeros(len(at.data), int if at.data_type == "INT" else float); at.data.foreach_get("value", vals)
        if at.name in me.attributes:
            me.attributes.remove(me.attributes[at.name])
        me.attributes.new(at.name, at.data_type, at.domain).data.foreach_set("value", vals)
    for i, slot in enumerate(s.material_slots):
        if i < len(o.material_slots):
            o.material_slots[i].material = slot.material
        else:
            me.materials.append(slot.material)
    me.update()
    print("OUT %-13s UVs %s and %s copied from Body Type 1" % (n, [u.name for u in me.uv_layers], [x.name for x in me.attributes if x.name.startswith(("TT_", "PP_"))]))
    bpy.data.objects.remove(s)
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
