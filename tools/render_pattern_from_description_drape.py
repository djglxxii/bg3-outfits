"""Render a draped garment OBJ on the fitting figure, four views in one sheet (Blender).
Usage: blender -b -P this.py -- <figure.obj> <garment.obj> <out.png> [centre_height_m] [view_height_m]"""
import sys, math, bpy
from mathutils import Vector
fig, gar, out = sys.argv[sys.argv.index("--") + 1:][:3]
rest = sys.argv[sys.argv.index("--") + 4:]; cz = float(rest[0]) if rest else 1.35; vh = float(rest[1]) if len(rest) > 1 else 0.75
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(path):
    before = set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=path, forward_axis="NEGATIVE_Z", up_axis="Y"); return list(set(bpy.data.objects) - before)
def mat(name, col, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; return m
skin, main, band = mat("skin", (0.55, 0.42, 0.36)), mat("main", (0.72, 0.72, 0.70)), mat("band", (0.05, 0.12, 0.45))
for o in imp(fig):
    o.data.materials.clear(); o.data.materials.append(skin); [setattr(p, "use_smooth", True) for p in o.data.polygons]
for o in imp(gar):
    for i, s in enumerate(o.material_slots): o.material_slots[i].material = band if "Contrast" in (s.material.name if s.material else "") else main
    if "band" in o.name.lower() or not any("Contrast" in (m.material.name if m.material else "") or "Main" in (m.material.name if m.material else "") for m in o.material_slots):
        o.data.materials.clear(); o.data.materials.append(band if "band" in o.name.lower() else main)
    [setattr(p, "use_smooth", True) for p in o.data.polygons]
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.0015; sol.offset = 1
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.9, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = vh
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 3.0
sc.render.resolution_x = 700; sc.render.resolution_y = 900; sc.render.film_transparent = False
paths = []
for i, deg in enumerate((0, 45, 90, 180)):
    a = math.radians(deg); d = Vector((math.sin(a), -math.cos(a), 0))
    cam.location = Vector((0, 0, cz)) + d * 3; cam.rotation_euler = (math.radians(90), 0, a)
    sun.rotation_euler = (math.radians(55), 0, a + math.radians(35))
    p = out.replace(".png", f"-{deg}.png"); sc.render.filepath = p; bpy.ops.render.render(write_still=True); paths.append(p)
print("RENDERED", paths)
