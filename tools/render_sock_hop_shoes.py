"""Sock Hop shoes: review renders of the left foot in the current Blender session (imported by tools/create_sock_hop_shoes.py
with --render=<folder>; never saves).

Orthographic Workbench renders, object colours: the outer side (from +x, toe to the right) at 0.2146 mm a pixel, the scale of
temp/poodle/shoe8.png (mirror it to compare: the drawing shows a right shoe's outer side), the front, the back, the top and a
three-quarter view from the front and outside.
"""
from pathlib import Path

import bpy
from mathutils import Vector

MM_PX = 0.2146e-3
CENTRE = Vector((0.100, -0.018, 0.120))
VIEWS = {  # name: direction to the camera, (width, height) in px; the side at shoe8's scale. The side, top and
    # three-quarter views hold the longest --toe variant tried (+35 mm, 2026-11-27)
    "side": ((1, 0, 0), (1600, 1260)),
    "front": ((0, 1, 0), (900, 1260)),
    "back": ((0, -1, 0), (900, 1260)),
    "top": ((0, 0, 1), (900, 1600)),
    "threeq": ((0.80, 0.50, 0.33), (1700, 1500)),
}


def review(folder, objs, colours, centre=CENTRE):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_specular_highlight = True
    sc.render.film_transparent = True
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in objs
    for n, c in colours.items():
        if n in bpy.data.objects:
            bpy.data.objects[n].color = (*c, 1)
    cam_d = bpy.data.cameras.get("SH_ReviewCam") or bpy.data.cameras.new("SH_ReviewCam")
    cam_d.type = "ORTHO"
    cam = bpy.data.objects.get("SH_ReviewCam") or bpy.data.objects.new("SH_ReviewCam", cam_d)
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    for name, (d, (w, h)) in VIEWS.items():
        d = Vector(d).normalized()
        cam.location = centre + d * 1.0
        cam.rotation_euler = (0.0, 0.0, 0.0) if name == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
        cam_d.ortho_scale = max(w, h) * MM_PX
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = 100
        sc.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    print(f"OUT review renders in {folder}")
