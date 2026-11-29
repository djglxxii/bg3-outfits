"""Bare-body views for the reference-pack workflow (docs/reference-pack-workflow.md, step 2).

Renders the workbench's body alone, rest pose, orthographic, one view per image, at a known scale, so a
picture painted over it can be registered back to the body pixel for pixel. Nothing is saved.
The workbench is mirror-handed, so each render is flipped left to right before it is written: the
picture's left is the viewer's left of a character facing the camera (her right arm on the picture's left).

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/refpack_body_views.py -- --out=reference/game/mosh-pit/refpack/body
      --size=1024x1536 --pxmm=0.68 [--views=front,left,back,right] [--mid=91.65]

Writes <out>-<view>-<W>x<H>.png and prints OUT lines with the scale: px = cx + x_mm*pxmm,
py = H/2 - (z_mm - mid_mm)*pxmm.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
opts = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)
W, H = (int(v) for v in opts.get("size", "1024x1536").split("x"))
PXMM = float(opts.get("pxmm", "0.68"))
MID = float(opts.get("mid", "91.65")) / 100.0          # metres above the sole at the picture's centre row
VIEWS = opts.get("views", "front,left,back,right").split(",")
OUT = (ROOT / opts["out"]).resolve()
OUT.parent.mkdir(parents=True, exist_ok=True)
FLIP = opts.get("flip", "1") == "1"

scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
for o in scene.objects:
    o.hide_render = o is not body
zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]
print(f"OUT body {body.name} z {min(zs)*100:.1f}..{max(zs)*100:.1f} cm")
sole = min(zs)

mat = bpy.data.materials.new("refpack_clay")
mat.diffuse_color = (0.62, 0.62, 0.62, 1.0)
body.data.materials.clear()
body.data.materials.append(mat)

scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "MATERIAL"
sh.show_shadows = False
sh.show_cavity = True
sh.show_object_outline = False
scene.display.render_aa = "16"
scene.render.film_transparent = False
world = scene.world or bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = False
world.color = (1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

cam_data = bpy.data.cameras.new("refpack_cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = max(W, H) / PXMM / 1000.0
cam = bpy.data.objects.new("refpack_cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
DIRS = {"front": Vector((0, 1, 0)), "back": Vector((0, -1, 0)),   # the workbench body faces +Y
        "left": Vector((1, 0, 0)), "right": Vector((-1, 0, 0))}
target = Vector((0, 0, sole + MID))
for view in VIEWS:
    d = DIRS[view]
    cam.location = target + d * 5.0
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    path = Path(f"{OUT}-{view}-{W}x{H}.png")
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    if FLIP:
        img = bpy.data.images.load(str(path))
        n = W * H * 4
        px = [0.0] * n
        img.pixels.foreach_get(px)
        import numpy as np
        a = np.array(px, dtype=np.float32).reshape(H, W, 4)[:, ::-1, :]
        img.pixels.foreach_set(a.ravel())
        img.filepath_raw = str(path)
        img.file_format = "PNG"
        img.save()
    print(f"OUT {view} {path} pxmm {PXMM} mid_cm {MID*100:.2f} cx {W/2}")
