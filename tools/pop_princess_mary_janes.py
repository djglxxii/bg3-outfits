"""Pop Princess shoes item: the high-tops give way to the Sock Hop Mary Janes, under the leg warmers.

The user, 2026-12-03: "drop the sneaker type shoes and replace them with Mary Janes. Use the Sock Hop Mary Janes
combined with the leg warmers". Then: black patent (as Sock Hop), white socks without the ruffle, the warmers long over
the strap ("Cover it").

- Appends SH_ShoeUpper, SH_ShoeSole, SH_ShoeStrap, SH_ShoeBuckle, SH_Sock and SH_Leg_Skin from the Sock Hop workbench
  (reference/game/workbench/sock-hop.blend: weighted, UV'd and passed in game as Sock Hop's shoes) into PP_ShoesItem, on
  this workbench's armature (the same HUM_F rig and body);
- deletes the sock's lace ruffle (SH_Region 102, tools/create_sock_hop_shoes.py); its ribbed cuff stays, under the warmer;
- moves PP_ShoeUpper and PP_ShoeSole to the hidden collection v1_PP_ShoesHighTops, renamed v1_.
Back up the workbench first (reference/game/workbench/pop-princess-pre-maryjanes.blend). Idempotent.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1 \\
      --python tools\\pop_princess_mary_janes.py -- [--save]
"""
import sys
from pathlib import Path

import bmesh
import bpy

SAVE = "--save" in sys.argv
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reference/game/workbench/sock-hop.blend"
PIECES = ("SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock", "SH_Leg_Skin")
RUFFLE = 102
ITEM, OLD = "PP_ShoesItem", "v1_PP_ShoesHighTops"

item = bpy.data.collections[ITEM]
arm = bpy.data.objects["Armature"]
missing = [n for n in PIECES if n not in bpy.data.objects]
if missing:
    with bpy.data.libraries.load(str(SRC), link=False) as (fr, to):
        to.objects = [n for n in fr.objects if n in missing]
    for o in to.objects:
        item.objects.link(o)
        for m in o.modifiers:
            if m.type == "ARMATURE":
                m.object = arm
        if o.parent is not None:
            o.parent = arm
        print("OUT appended", o.name, len(o.data.vertices), "vertices, material", [m.name for m in o.data.materials])
else:
    print("OUT already appended")

sock = bpy.data.objects["SH_Sock"]
reg = sock.data.attributes.get("SH_Region")
n0 = len(sock.data.polygons)
bm = bmesh.new()
bm.from_mesh(sock.data)
layer = bm.faces.layers.int["SH_Region"]
kill = [f for f in bm.faces if f[layer] == RUFFLE]
if kill:
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(sock.data)
    sock.data.update()
bm.free()
print(f"OUT SH_Sock: {n0} faces, ruffle faces deleted {len(kill)}, {len(sock.data.polygons)} left")

old = bpy.data.collections.get(OLD)
if old is None:
    old = bpy.data.collections.new(OLD)
    bpy.context.scene.collection.children.link(old)
for name in ("PP_ShoeUpper", "PP_ShoeSole"):
    ob = bpy.data.objects.get(name)
    if ob is None:
        print("OUT already retired:", name)
        continue
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    old.objects.link(ob)
    ob.name = "v1_" + name
    ob.hide_render = True
    print("OUT retired", name, "->", ob.name)
old.hide_render = True
for vl in bpy.context.scene.view_layers:
    lc = vl.layer_collection.children.get(OLD)
    if lc:
        lc.exclude = True
print("OUT", ITEM, [o.name for o in item.objects])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
