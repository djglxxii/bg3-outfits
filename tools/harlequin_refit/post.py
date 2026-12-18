"""After the refit, on harlequin-gno.blend: the stocking back into HQ_BootsItem, as on Body Type 1. Saves."""
import bpy
c = bpy.data.collections.get("HQ_StockingItem")
if c:
    o = bpy.data.objects["HQ_Stocking"]
    bpy.data.collections["HQ_BootsItem"].objects.link(o)
    c.objects.unlink(o)
    bpy.data.collections.remove(c)
    bpy.ops.wm.save_mainfile()
print("OUT post: stocking in HQ_BootsItem;", sorted(o.name for o in bpy.data.collections["HQ_BootsItem"].objects))
