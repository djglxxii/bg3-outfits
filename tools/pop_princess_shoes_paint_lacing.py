"""Pop Princess high-tops: take the modelled lacing off the shoe, so tools/texture_pop_princess_shoes.py paints it.

The user, 2026-12-03, after 1.0.0.0 in game: the lacing should match the source more closely, "could this be a simple
painting texture? And can the shoes be of a canvas texture and not leather?" This keeps the stage-4 weights and the
stage-5 UVs of everything that stays:
- PP_ShoeEyelets and PP_ShoeLaces move to the hidden collection v1_PP_ShoesLacing, renamed v1_PP_ShoeEyelets and
  v1_PP_ShoeLaces (the texture script reads the old eyelets' centres for the lacing's centreline and stations);
- the eyestay straps (PP_Region 86, laid on the upper by create_pop_princess_hightops.build_lacing) are deleted from
  PP_ShoeUpper. Faces keep their order, so the upper's left half still comes first and its mirror after it.
Back up the workbench first (reference/game/workbench/pop-princess-pre-lacing.blend). Idempotent.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1 \\
      --python tools\\pop_princess_shoes_paint_lacing.py -- [--save]
"""
import sys

import bmesh
import bpy

SAVE = "--save" in sys.argv
EYESTAY = 86
OLD = "v1_PP_ShoesLacing"

coll = bpy.data.collections.get(OLD)
if coll is None:
    coll = bpy.data.collections.new(OLD)
    bpy.context.scene.collection.children.link(coll)
for name in ("PP_ShoeEyelets", "PP_ShoeLaces"):
    ob = bpy.data.objects.get(name)
    if ob is None:
        print("OUT already moved:", name)
        continue
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)
    ob.name = "v1_" + name
    ob.hide_render = True
    print("OUT moved", name, "->", ob.name)
coll.hide_render = True
for layer in bpy.context.scene.view_layers:
    lc = layer.layer_collection.children.get(OLD)
    if lc:
        lc.exclude = True

up = bpy.data.objects["PP_ShoeUpper"]
me = up.data
reg = me.attributes["PP_Region"]
vals = [d.value for d in reg.data]
n0 = len(me.polygons)
bm = bmesh.new()
bm.from_mesh(me)
layer = bm.faces.layers.int["PP_Region"]
kill = [f for f in bm.faces if f[layer] == EYESTAY]
bmesh.ops.delete(bm, geom=kill, context="FACES")
bm.to_mesh(me)
bm.free()
me.update()
print(f"OUT PP_ShoeUpper: {n0} faces, {sum(v == EYESTAY for v in vals)} eyestay faces deleted, {len(me.polygons)} left, "
      f"{len(me.vertices)} vertices")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
