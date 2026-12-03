"""Pop Princess Mary Janes item (projects/pop-princess-maryjanes): Sock Hop's Mary Janes on their own, with the ruffled sock.

The user, 2026-12-03: "I want to [add] in a copy of the Sock Hop's Mary Janes. So this outfit will have 4 items now: two
tee styles with skirt and the leg warmers + pumps and Mary Janes."

- Makes the collection PP_MaryJanesItem and links into it the shoes item's own pieces (SH_ShoeUpper, SH_ShoeSole,
  SH_ShoeStrap, SH_ShoeBuckle: appended unchanged from the Sock Hop workbench by tools/pop_princess_mary_janes.py),
  Sock Hop's leg piece SH_Leg_Skin and the tiefling knee lip PP_KneeLip (tools/pop_princess_knee_lip.py). The objects are
  shared with PP_ShoesItem, not copied, so a fix to one reaches both items.
- Appends Sock Hop's SH_Sock again as PP_MJ_Sock with its lace ruffle (the warmers item's SH_Sock had the ruffle deleted:
  "white socks without the ruffle", under the warmers), on this workbench's armature.
Back up the workbench first (reference/game/workbench/pop-princess-pre-maryjanes-item.blend). Idempotent.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1
      --python tools\\pop_princess_maryjanes_item.py -- [--save]
Then tools/export_pop_princess.py -- --item maryjanes and tools/make_lods.py -- project=pop-princess-maryjanes write=1.
"""
import sys
from pathlib import Path

import bpy

SAVE = "--save" in sys.argv
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reference/game/workbench/sock-hop.blend"
SHARED = ("SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Leg_Skin", "PP_KneeLip")
ITEM, SOCK = "PP_MaryJanesItem", "PP_MJ_Sock"

arm = bpy.data.objects["Armature"]
item = bpy.data.collections.get(ITEM)
if item is None:
    item = bpy.data.collections.new(ITEM)
    bpy.context.scene.collection.children.link(item)
for n in SHARED:
    o = bpy.data.objects[n]
    if o.name not in item.objects:
        item.objects.link(o)
if SOCK not in bpy.data.objects:
    with bpy.data.libraries.load(str(SRC), link=False) as (fr, to):
        to.objects = ["SH_Sock"]
    o = to.objects[0]
    o.name, o.data.name = SOCK, SOCK
    item.objects.link(o)
    for m in o.modifiers:
        if m.type == "ARMATURE":
            m.object = arm
    if o.parent is not None:
        o.parent = arm
    print("OUT appended Sock Hop's SH_Sock as", o.name, len(o.data.polygons), "faces")
sock, old = bpy.data.objects[SOCK], bpy.data.objects["SH_Sock"]
reg = sock.data.attributes.get("SH_Region")
ruffle = sum(1 for v in reg.data if v.value == 102) if reg else None
print(f"OUT {SOCK}: {len(sock.data.polygons)} faces ({ruffle} ruffle), the warmers item's SH_Sock {len(old.data.polygons)}; "
      f"same weights groups {sorted(g.name for g in sock.vertex_groups) == sorted(g.name for g in old.vertex_groups)}")
print("OUT", ITEM, sorted(o.name for o in item.objects))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
