"""Quick clay views of HQ pieces on the body: front, back, left, 3/4 front, 3/4 back. -- --out=<png> [--z=0.95,1.55]"""

import bpy, sys, math

from mathutils import Vector

o = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)

out = o["view-out"]; z0, z1 = (float(v) for v in o.get("view-z", "0.93,1.55").split(","))

sc = bpy.context.scene

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]

for ob in sc.objects:

    ob.hide_render = not (ob is body or ob.name.startswith("HQ_"))

head_objs = []

if o.get("view-head"):

    before = set(bpy.data.objects)

    bpy.ops.import_scene.gltf(filepath="C:/src/Outfits/reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf")
    head_objs = [ob for ob in bpy.data.objects if ob not in before]

    for ob in head_objs:

        ob.hide_render = ob.type != "MESH" or "LOD" in ob.name

def mat(name, col, rough=0.55):

    m = bpy.data.materials.new(name); m.use_nodes = True

    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough

    return m

bm_ = mat("clay_body", (0.55, 0.50, 0.47, 1))

body.data.materials.clear(); body.data.materials.append(bm_)

for ob in head_objs:

    if ob.type == "MESH":

        ob.data.materials.clear(); ob.data.materials.append(bm_)

cols = {"HQ_Glove": (0.08, 0.08, 0.10, 1), "HQ_Motley": (0.25, 0.22, 0.45, 1), "HQ_Band": (0.10, 0.10, 0.12, 1), "HQ_Piping": (0.80, 0.62, 0.18, 1), "HQ_Straps": (0.85, 0.66, 0.20, 1), "HQ_Hardware": (0.95, 0.80, 0.35, 1), "HQ_Choker": (0.90, 0.72, 0.25, 1)}

for ob in sc.objects:

    if ob.name.startswith("HQ_") and ob.type == "MESH":

        ob.data.materials.clear(); ob.data.materials.append(mat("clay_" + ob.name, cols.get(ob.name, (0.75, 0.6, 0.2, 1)), 0.45))

        for p in ob.data.polygons: p.use_smooth = True

sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [i.identifier for i in sc.render.bl_rna.properties["engine"].enum_items] else sc.render.engine

try: sc.render.engine = "BLENDER_EEVEE_NEXT"

except TypeError: pass

sc.view_settings.view_transform = "Standard"

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True

w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.35

cam = bpy.data.objects.new("vc", bpy.data.cameras.new("vc")); sc.collection.objects.link(cam); sc.camera = cam

cam.data.type = "ORTHO"; cam.data.ortho_scale = (z1 - z0) * 1.02

sun = bpy.data.objects.new("vs", bpy.data.lights.new("vs", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 3.0; sun.data.angle = 0.3

H = 1100; Wd = int(H * float(o.get("view-aspect", 0.62)))

sc.render.resolution_x, sc.render.resolution_y = Wd, H

cam.data.ortho_scale = (z1 - z0) * 1.02

tgt = Vector((float(o.get("view-x", 0)), float(o.get("view-y", 0)), (z0 + z1) / 2))

views = [float(v) for v in o.get("view-az", "0,45,90,135,180").split(",")]

paths = []

import os

for az in views:

    a = math.radians(az)

    d = Vector((math.sin(a), math.cos(a), 0.0))        # az 0 = from the front (+y)

    cam.location = tgt + d * 3; cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()

    ld = (d + Vector((math.sin(a + 0.7), math.cos(a + 0.7), 0)) * 0.6 + Vector((0, 0, 0.7))).normalized()

    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()

    f = out + f".{int(az)}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); paths.append(f)

import numpy as np

imgs = []

for f in paths:

    im = bpy.data.images.load(f); a = np.array(im.pixels[:]).reshape(H, Wd, 4)[:, ::-1]   # flipped: mirror-handed workbench

    imgs.append(a); os.remove(f)

sheet = np.concatenate(imgs, axis=1)

res = bpy.data.images.new("sheet", sheet.shape[1], H, alpha=True); res.pixels = sheet.ravel().tolist()

res.filepath_raw = out; res.file_format = "PNG"; res.save()

print("OUT view", out)

