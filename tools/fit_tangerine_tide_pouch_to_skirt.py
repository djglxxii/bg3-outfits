"""Tangerine Tide: move the pouch study pieces (Study_Mount, Bag, Flap, Keeper0/1, Ring0/1) down with the skirt's band.

The pouch hangs from the waistband. The pouch test fitted it to the study skirt (band top z 1.173); the skirt is now the
Pop Princess recipe at its own heights (band top z 1.155, tools/create_tangerine_tide_skirt.py), so the pouch moves down
by the difference, weights unchanged (the user, 2026-12-14, the pouch accepted where it hangs on the band).

  blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/fit_tangerine_tide_pouch_to_skirt.py -- [--save]
"""
import sys

import bpy
from mathutils import Vector

SAVE = "--save" in sys.argv
OLD_TOP = max((bpy.data.objects["Study_Skirt"].matrix_world @ v.co).z for v in bpy.data.objects["Study_Skirt"].data.vertices)
NEW_TOP = max((bpy.data.objects["TT_Skirt"].matrix_world @ v.co).z for v in bpy.data.objects["TT_Skirt"].data.vertices)
dz = NEW_TOP - OLD_TOP
for k in ("Mount", "Bag", "Flap", "Keeper0", "Keeper1", "Ring0", "Ring1"):
    o = bpy.data.objects["Study_" + k]
    if o.get("tt_dz") is not None:
        print("OUT", o.name, "already moved", o["tt_dz"])
        continue
    mw, inv = o.matrix_world.copy(), o.matrix_world.inverted()
    for v in o.data.vertices:
        v.co = inv @ (mw @ v.co + Vector((0, 0, dz)))
    o["tt_dz"] = dz
    print(f"OUT {o.name} moved {dz * 1000:.1f} mm")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
