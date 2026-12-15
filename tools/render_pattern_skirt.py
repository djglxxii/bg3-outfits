"""Review renders of Pattern Test Skirt (tools/pouch_skirt_item.py), a copy of tools/render_pouch_skirt_test.py.

  tools\\bin\\blender.cmd --background reference/game/workbench/pattern-skirt.blend --python tools/render_pattern_skirt.py -- <tag>

One colour per part (leather, band, pocket face, rings). Never saves.

Off the body: front, back, both sides, three-quarter, above, below. On the body: front, back, both sides,
three-quarter. Close-up of the pocket. Written to projects/pattern-skirt/review/<tag>_<view>.png.
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "projects/pattern-skirt/review"; REV.mkdir(exist_ok=True)
tag = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "v1"
sc = bpy.context.scene
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 900, 900
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.52, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
body = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("HUM_F")]
gar = [o for o in sc.objects if o.type == "MESH" and o.name == "PS_Skirt"]
for o in sc.objects:
    if o.type == "MESH" and o not in body and o not in gar: o.hide_render = True
g = gar[0]; g.data.materials.clear()
for nm, col, met, rough in (("leather", (0.80, 0.30, 0.05), 0, 0.55), ("band", (0.70, 0.24, 0.04), 0, 0.55),
                            ("pocket", (0.30, 0.15, 0.07), 0, 0.6), ("ring", (0.8, 0.8, 0.82), 1, 0.3)):
    m = bpy.data.materials.new(nm); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = col + (1,); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
    g.data.materials.append(m)
reg = [d.value for d in g.data.attributes["PS_Region"].data]   # read first: writing material_index adds an attribute
for p in g.data.polygons: p.material_index = reg[p.index] - 1
mb = bpy.data.materials.new("bodyclay"); mb.use_nodes = True
next(n for n in mb.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.55, 0.5, 0.47, 1)
for o in body: o.data.materials.clear(); o.data.materials.append(mb)
for o in sc.objects:
    if o.type == "ARMATURE": o.hide_render = True

def lights(az):
    for L in [l for l in bpy.data.objects if l.type == "LIGHT"]: bpy.data.objects.remove(L)
    for e, a, el in ((3.0, az + 35, 45), (1.0, az - 120, 20), (0.8, az + 180, 60)):
        s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(s)
        s.data.energy = e; s.rotation_euler = (math.radians(90 - el), 0, math.radians(a))

def shot(name, centre, scale, az, el=0.0):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = scale
    a, e = math.radians(az), math.radians(el); d = 5
    # az 0 = from the front (+y), 90 = from the wearer's left (+x)
    dirv = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centre + dirv * d
    cam.rotation_euler = (-dirv).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam; lights(180 + az if False else az + 180)
    sc.render.filepath = str(REV / f"{tag}_{name}.png")
    bpy.ops.render.render(write_still=True); bpy.data.objects.remove(cam)

def lights_for(az):
    pass

z = lambda h: (h - 0.68) / 100
C = Vector((0, 0.01, z(103)))
views = [("front", 0, 0), ("back", 180, 0), ("left", 90, 0), ("right", -90, 0), ("threequarter", 35, 10)]
for o in body: o.hide_render = True
for n, az, el in views: shot("off_" + n, C, 0.5, az, el)
shot("off_above", Vector((0, 0.01, z(103))), 0.55, 0, 89.0)
shot("off_below", Vector((0, 0.01, z(103))), 0.55, 0, -89.0)
for o in body: o.hide_render = False
for n, az, el in views: shot("on_" + n, C, 0.6, az, el)
shot("pocket_closeup", Vector((0.10, 0.08, z(104))), 0.25, 30, 5)
shot("pocket_side", Vector((0.12, 0.06, z(104))), 0.22, 100, 0)
shot("pocket_above", Vector((0.11, 0.08, z(112))), 0.22, 30, 60)
shot("band_seam_side", Vector((0.17, 0.0, z(113))), 0.14, 90, 0)
shot("hem_back_low", Vector((0.0, -0.05, z(92))), 0.3, 180, -25)
print("RENDERED", tag)
