"""Render chosen meshes from a camera solved from a reference photo (photo_match.py solve), with flat
photo-like colours on a transparent background, for overlaying on the photo. Read-only: never saves.

tools\\bin\\blender.cmd --background <file.blend> --python-exit-code 1 --python render_from_camera.py --
    --cam=<camera.json> --out=<png> --pieces=ObjA,ObjB [--half=neg|pos] [--colours="ObjA:r,g,b;ObjB:r,g,b"]
    [--region-attr=<INT face attribute> --region-colours="1:r,g,b;2:r,g,b"]

--half keeps only faces whose centre has world x < 0 (neg) or > 0 (pos): one of a pair, as in the photo.
--region-attr colours tagged faces of any piece that carries the attribute (e.g. sole bands); untagged
faces and values with no colour keep the piece's colour. Colours are linear 0-1; the default is 0.04.
"""
import json
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

opts = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)


def colours(s):
    out = {}
    for item in filter(None, (s or "").split(";")):
        k, v = item.split(":")
        out[k.strip()] = tuple(float(c) for c in v.split(",")) + (1.0,)
    return out


cam_j = json.load(open(opts["cam"], encoding="utf-8"))
pieces = opts["pieces"].split(",")
piece_col = colours(opts.get("colours"))
region_attr = opts.get("region-attr")
region_col = {int(k): v for k, v in colours(opts.get("region-colours")).items()}
half = opts.get("half")
scene = bpy.context.scene


def material(name, rgba):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m


copies = []
for name in pieces:
    src = bpy.data.objects[name]
    me = src.data.copy()
    me.transform(src.matrix_world)
    me.materials.clear()
    me.materials.append(material(f"RFC_{name}", piece_col.get(name, (0.04, 0.04, 0.04, 1.0))))
    attr = me.attributes.get(region_attr) if region_attr else None
    if attr is not None and attr.domain == "FACE":
        slot = {}
        for v, rgba in sorted(region_col.items()):
            slot[v] = len(me.materials)
            me.materials.append(material(f"RFC_{name}_{v}", rgba))
        for p, d in zip(me.polygons, attr.data):
            p.material_index = slot.get(d.value, 0)
    if half in ("neg", "pos"):
        bm = bmesh.new()
        bm.from_mesh(me)
        drop = [f for f in bm.faces if (f.calc_center_median().x > 0) == (half == "neg")]
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        bm.to_mesh(me)
        bm.free()
    o = bpy.data.objects.new(f"RFC_{name}", me)
    scene.collection.objects.link(o)
    copies.append(o)
for o in scene.objects:
    o.hide_render = o.type == "MESH" and o not in copies

try:
    scene.render.engine = "BLENDER_WORKBENCH"
except TypeError:
    pass
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "MATERIAL"
sh.show_cavity = True
sh.cavity_type = "BOTH"
sh.show_specular_highlight = True
sh.show_shadows = False
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass
cd = bpy.data.cameras.new("RFC_Cam")
cd.sensor_fit = "HORIZONTAL"
cd.sensor_width = cam_j.get("sensor", 36.0)
cd.lens = cam_j["lens"]
cam = bpy.data.objects.new("RFC_Cam", cd)
scene.collection.objects.link(cam)
cam.matrix_world = Matrix.Translation(Vector(cam_j["location"])) @ Matrix(cam_j["matrix"]).to_4x4()
scene.camera = cam
res = cam_j["res"] if isinstance(cam_j["res"], list) else [cam_j["res"]] * 2
scene.render.resolution_x, scene.render.resolution_y = res
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = str(bpy.path.abspath(opts["out"]))
bpy.ops.render.render(write_still=True)
if cam_j.get("flip_image"):
    # A camera from `photo_match.py solve --mirror-x`: it sees the mirror-handed workbench model as the
    # photo's mirror image, so flip the picture left to right.
    import numpy as np
    img = bpy.data.images.load(scene.render.filepath)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    img.pixels.foreach_set(px.reshape(h, w, 4)[:, ::-1].ravel())
    img.filepath_raw = scene.render.filepath
    img.file_format = "PNG"
    img.save()
    print("OUT flipped left to right (mirror-x camera)")
print("OUT render", scene.render.filepath)
