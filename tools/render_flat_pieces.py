"""Render pieces as made, before they are worn: a plan view from above (reference-pack workflow, rule 1).

  blender.cmd --background <workbench.blend> --python tools/create_<x>.py --python tools/render_flat_pieces.py --
      --flat-pieces=MP_BeltFlat,MP_BuckleFlat --flat-out=<sheet.png> [--flat-pxmm=2.0]

Looks straight down on the named objects (collection MP_Flat: pieces laid on the floor), at a fixed scale, with a
10 cm ruler drawn under them. Saves nothing in the scene.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
o = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--flat-") and "=" in a)
names, out, pxmm = o["flat-pieces"].split(","), ROOT / o["flat-out"], float(o.get("flat-pxmm", "2.0"))
scene = bpy.context.scene
obs = [bpy.data.objects[n] for n in names]
pts = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), 0))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), 0))
c = (lo + hi) / 2
W = int(((hi.x - lo.x) * 1000 + 40) * pxmm)
H = int(((hi.y - lo.y) * 1000 + 70) * pxmm)
for ob in scene.objects:
    ob.hide_render = ob not in obs
for col in bpy.data.collections:
    if any(ob.name in col.objects for ob in obs):
        col.hide_render = False
COL = {"MP_BeltFlat": (0.13, 0.13, 0.14, 1), "MP_BuckleFlat": (0.62, 0.60, 0.52, 1), "MP_EmblemsFlat": (0.72, 0.70, 0.66, 1), "MP_WrapsFlat": (0.70, 0.68, 0.64, 1), "MP_BootsFlat": (0.45, 0.44, 0.42, 1)}
for ob in obs:
    m = bpy.data.materials.new("flat_" + ob.name)
    m.diffuse_color = COL.get(ob.name, (0.5, 0.5, 0.5, 1))
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.hide_viewport = False
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "MATERIAL", True, False
scene.render.film_transparent = False
world = scene.world or bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = False
world.color = (1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
scene.render.image_settings.file_format = "PNG"
cd = bpy.data.cameras.new("flat")
cd.type = "ORTHO"
cd.ortho_scale = max(W, H) / pxmm / 1000
cam = bpy.data.objects.new("flat", cd)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = Vector((c.x, c.y - 0.012, 3.0))
cam.rotation_euler = (0, 0, 0)
scene.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
img = bpy.data.images.load(str(out))
a = np.empty(W * H * 4, dtype=np.float32)
img.pixels.foreach_get(a)
a = a.reshape(H, W, 4)
y0, x0 = 12, int(20 * pxmm)                                    # a 10 cm ruler, ticks every centimetre (rows count from the bottom)
a[y0:y0 + 3, x0:x0 + int(100 * pxmm)] = (0, 0, 0, 1)
for k in range(11):
    x = x0 + int(k * 10 * pxmm)
    a[y0:y0 + (14 if k % 5 == 0 else 8), x:x + 2] = (0, 0, 0, 1)
img.pixels.foreach_set(a.ravel())
img.filepath_raw = str(out)
img.file_format = "PNG"
img.save()
print("OUT flat", out, f"{W}x{H} at {pxmm} px/mm; ruler 10 cm")
