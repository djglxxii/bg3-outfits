"""Mosh Pit: shelve the first build's pieces in the workbench (the user, 2026-11-29: "the entire outfit I want us to
start over from scratch using our new methodology. you can shelve all prior work on this outfit").

Moves every piece of MP_Top (but the rebuilt MP_Cutoffs), MP_Wraps and MP_Boots into hidden collections v1_MP_Top,
v1_MP_Wraps and v1_MP_Boots under v1_ names, with their weights, UVs and materials as they were. The first shorts
are already in v1_MP_Cutoffs. Saves nothing itself; run it before a create script that saves. Running it twice
moves nothing the second time. The whole first build is also in mosh-pit-pre-cutoffs-redo.blend.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/stash_mosh_pit_v1.py --python tools/create_mosh_pit_cutoffs.py -- --save
"""
import bpy

KEEP = {"MP_Cutoffs"}
moved = []
for name in ("MP_Top", "MP_Wraps", "MP_Boots"):
    src = bpy.data.collections.get(name)
    if src is None:
        continue
    dst = bpy.data.collections.get("v1_" + name)
    if dst is None:
        dst = bpy.data.collections.new("v1_" + name)
        bpy.context.scene.collection.children.link(dst)
    for ob in list(src.objects):
        if ob.name in KEEP:
            continue
        src.objects.unlink(ob)
        dst.objects.link(ob)
        ob.name = "v1_" + ob.name
        if ob.data is not None:
            ob.data.name = ob.name
        ob.hide_viewport = ob.hide_render = True
        moved.append(ob.name)
    dst.hide_viewport = dst.hide_render = True
print("OUT stash moved", moved)
