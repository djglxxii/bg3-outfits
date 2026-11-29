"""Mosh Pit: put the first cutoffs, their details and the belt aside before the shorts are rebuilt (2026-11-29).

Moves each piece from MP_Top into a hidden collection v1_MP_Cutoffs under a v1_ name, with its weights, UVs and
materials as they were, so the rebuilt pieces can be compared against them (the skill's "Redoing an item").
The crop top and the pins stay in MP_Top. Run before tools/create_mosh_pit_cutoffs.py in the same session; it
saves nothing itself, and running it twice does nothing the second time.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/stash_mosh_pit_cutoffs_v1.py --python tools/create_mosh_pit_cutoffs.py -- --save
"""
import bpy

PIECES = ("MP_Cutoffs", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_Yoke", "MP_BackPockets", "MP_PocketBags",
          "MP_Fringe", "MP_Belt", "MP_Buckle", "MP_Loops")
if "v1_MP_Cutoffs" in bpy.data.collections:
    print("OUT stash: v1_MP_Cutoffs exists already, nothing moved")
else:
    col = bpy.data.collections.new("v1_MP_Cutoffs")
    bpy.context.scene.collection.children.link(col)
    moved = []
    for name in PIECES:
        ob = bpy.data.objects.get(name)
        if ob is None:
            continue
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)
        ob.name = "v1_" + name
        ob.data.name = "v1_" + name
        ob.hide_viewport = ob.hide_render = True
        moved.append(ob.name)
    col.hide_viewport = col.hide_render = True
    print("OUT stash moved", moved)
