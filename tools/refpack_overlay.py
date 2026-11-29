"""Render the scene's garment pieces in the reference pack's views and lay their outline over the painted views
(reference-pack workflow, steps 6 and 8). Run after a create script in the same Blender session; saves nothing.

  blender.cmd --background <workbench.blend> --python tools/create_<x>.py --python tools/refpack_overlay.py --
      [the create script's options] --overlay-pack=projects/<slug>/reference/pack --overlay-out=<sheet.png>
      --overlay-pieces=MP_Cutoffs[,..] [--overlay-size=2048x2560 --overlay-pxmm=1.3 --overlay-mid=91.65]

Each view: the painted picture, with the pieces' silhouette edge drawn in red (the body is not rendered and faces turned
away are culled, so the edge is the outline of the half that faces the camera). The workbench is mirror-handed: renders are flipped as in refpack_body_views.py.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
o = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--overlay-") and "=" in a)
W, H = (int(v) for v in o.get("overlay-size", "2048x2560").split("x"))
PXMM, MID = float(o.get("overlay-pxmm", "1.3")), float(o.get("overlay-mid", "91.65")) / 100
pack, out = ROOT / o["overlay-pack"], ROOT / o["overlay-out"]
names = o["overlay-pieces"].split(",")
scene = bpy.context.scene
pieces = [ob for ob in scene.objects if ob.type == "MESH" and any(ob.name == n or ob.name.startswith(n + ".") for n in names)]
print("OUT overlay pieces", [p.name for p in pieces])
body = next(ob for ob in scene.objects if ob.type == "MESH" and ob.name.endswith("_NKD_Body_A_Mesh"))
sole = min((body.matrix_world @ v.co).z for v in body.data.vertices)
for ob in scene.objects:
    ob.hide_render = ob not in pieces
for p in pieces:
    p.hide_viewport = False
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "SINGLE"
scene.display.shading.single_color = (0, 0, 0)
scene.display.shading.show_backface_culling = True    # only the faces turned to the camera: the far side's hem
scene.display.render_aa = "8"                           # would otherwise show under the near one as the outline
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
cd = bpy.data.cameras.new("ov")
cd.type = "ORTHO"
cd.ortho_scale = max(W, H) / PXMM / 1000
cam = bpy.data.objects.new("ov", cd)
scene.collection.objects.link(cam)
scene.camera = cam
DIRS = {"front": Vector((0, 1, 0)), "left": Vector((1, 0, 0)), "back": Vector((0, -1, 0)), "right": Vector((-1, 0, 0))}
CROP = {"front": (560, 1050, 1490, 1750), "back": (560, 1050, 1490, 1750), "left": (680, 1050, 1370, 1750), "right": (680, 1050, 1370, 1750)}
tiles = []
tmp = Path(bpy.app.tempdir) / "refpack_ov.png"
for view, d in DIRS.items():
    cam.location = Vector((0, 0, sole + MID)) + d * 5
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(tmp))
    a = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    m = a.reshape(H, W, 4)[::-1, ::-1, 3] > 0.5                  # top row first, flipped left to right
    edge = np.zeros_like(m)
    for dy, dx in ((0, 1), (1, 0)):
        df = m != np.roll(m, 1, axis=0 if dy else 1)
        edge |= df
    for _ in range(2):                                           # thicken to about 4 px
        edge = edge | np.roll(edge, 1, 0) | np.roll(edge, 1, 1) | np.roll(edge, -1, 0) | np.roll(edge, -1, 1)
    pic = bpy.data.images.load(str(pack / f"{view}.png"))
    b = np.empty(W * H * 4, dtype=np.float32)
    pic.pixels.foreach_get(b)
    bpy.data.images.remove(pic)
    b = b.reshape(H, W, 4)[::-1].copy()
    b[edge] = (1, 0, 0, 1)
    x0, y0, x1, y1 = CROP[view]
    tiles.append(b[y0:y1, x0:x1])
gap = np.ones((tiles[0].shape[0], 16, 4), dtype=np.float32)
sheet = np.concatenate([t for tile in tiles for t in (tile, gap)][:-1], axis=1)
res = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
res.pixels.foreach_set(sheet[::-1].ravel())
res.filepath_raw = str(out)
res.file_format = "PNG"
res.save()
print("OUT overlay", out)

# --overlay-line=<attr>:<a>:<b>: also write the edges between faces tagged a and b (e.g. a leg and its hem lip) as
# picture points per view, the near side only (the edge's normal turned to the camera), for refpack_hemline.py.
if "overlay-line" in o:
    import json
    attr, ta, tb = o["overlay-line"].split(":")
    lines = {v: [] for v in DIRS}
    for p in pieces:
        me = p.data
        tags = [d.value for d in me.attributes[attr].data]
        owner = {}
        for poly in me.polygons:
            for k in poly.edge_keys:
                owner.setdefault(k, []).append(poly.index)
        for (i, j), fs in owner.items():
            if len(fs) == 2 and {tags[fs[0]], tags[fs[1]]} == {int(ta), int(tb)}:
                leg_face = me.polygons[fs[0] if tags[fs[0]] == int(ta) else fs[1]]
                nrm = (p.matrix_world.to_3x3() @ leg_face.normal).normalized()
                a, b = p.matrix_world @ me.vertices[i].co, p.matrix_world @ me.vertices[j].co
                for view, d in DIRS.items():
                    if nrm.dot(d) > 0.15 and (abs(d.x) < 0.5 or (a.x + b.x) * d.x > 0):   # a side view: the near leg only
                        right = Vector((0, 0, 1)).cross(d)             # picture x before the flip
                        pt = lambda q: [round(W / 2 - right.dot(q) * 1000 * PXMM, 1), round(H / 2 - (q.z - sole - MID) * 1000 * PXMM, 1)]
                        lines[view].append([pt(a), pt(b)])
    json.dump(lines, open(str(out).replace(".png", "-line.json"), "w"))
    print("OUT overlay line", {k: len(v) for k, v in lines.items()})
