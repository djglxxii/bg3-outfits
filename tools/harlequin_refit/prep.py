"""Before tools/refit_to_body.py on harlequin.blend (never saved), gnome plan stages B-C: the stocking into its own
collection, carried first so the boot's --foot-clear push can read it; the leg form (not exported) and the choker (made
again at her neck, stage D) into a collection that is dropped."""
import bpy
boots = bpy.data.collections["HQ_BootsItem"]
drop = bpy.data.collections.new("HQ_FormDrop"); bpy.context.scene.collection.children.link(drop)
st = bpy.data.collections.new("HQ_StockingItem"); bpy.context.scene.collection.children.link(st)
for name, to in (("HQ_Stocking", st), ("HQ_Leg_Form", drop), ("HQ_Choker", drop)):
    o = bpy.data.objects[name]
    for c in list(o.users_collection):
        c.objects.unlink(o)
    to.objects.link(o)
print("OUT prep: HQ_Stocking -> HQ_StockingItem; HQ_Leg_Form, HQ_Choker -> HQ_FormDrop")
