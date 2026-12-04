"""Pop Princess Peekaboo test (2026-12-03): the skirt with its hem tilted up toward the back, in clay beside the passed
level skirt. Builds each back height with tools/create_pop_princess_skirt.py --hem-back (as PP_SkirtHike<mm>, in
collection PP_SkirtHikeTest) and renders them at rest. Never saves.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/preview_pop_princess_skirt_hike.py -- [backs=0.96,0.975,0.99] [outdir=<dir>]

Views, Workbench clay (body skin, tee pink, briefs white, skirt violet), mirrored as the workbench is: straight behind
at hip height, her side, behind and above (a game camera's angle) and behind and a little below. Writes
<outdir>/<name>-<view>.png; compose the sheet outside (Blender's Python has no Pillow). Heights are the hem's at the
centre back; the front stays at the level skirt's 0.88.
"""
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
BACKS = [float(b) for b in opts.get("backs", "0.96,0.975,0.99").split(",")]
OUT = Path(opts.get("outdir", ROOT / "projects/pop-princess/review/skirt-hike"))
OUT.mkdir(parents=True, exist_ok=True)
argv = list(sys.argv)
names = ["PP_Skirt"]
for b in BACKS:
    name = f"PP_SkirtHike{round(b * 1000)}"
    sys.argv = ["blender", "--", f"--hem-back={b}", f"--name={name}", "--coll=PP_SkirtHikeTest",
                f"--report={OUT / (name + '.json')}"]
    runpy.run_path(str(ROOT / "tools/create_pop_princess_skirt.py"), run_name="__main__")
    names.append(name)
sys.argv = argv

sc = bpy.context.scene
COL = {"HUM_F_NKD_Body_A_Mesh": (0.72, 0.55, 0.47), "PP_Top": (0.80, 0.55, 0.68), "PP_Briefs": (0.92, 0.92, 0.92)}
for n in names:
    COL[n] = (0.40, 0.33, 0.55)
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "OBJECT", False, False
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x = sc.render.resolution_y = 600
for o in sc.objects:
    if o.type == "MESH" and o.name in COL:
        o.color = (*COL[o.name], 1.0)
cd = bpy.data.cameras.new("HikeCam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("HikeCam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
TARGET = Vector((0.0, -0.02, 0.98))
VIEWS = {"back": (Vector((0, -1, 0)), 0.42), "side": (Vector((1, 0, 0)), 0.42),
         "back_above": (Vector((0.45, -1, 0.75)), 0.50), "back_below": (Vector((0.3, -1, -0.30)), 0.42)}
for name in names:
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = not (o.name in ("HUM_F_NKD_Body_A_Mesh", "PP_Top", "PP_Briefs") or o.name == name)
    for view, (d, scale) in VIEWS.items():
        z = d.normalized()
        y = (Vector((0, 0, 1)) - z * z.z).normalized()
        x = y.cross(z)
        cam.matrix_world = Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1)))
        cam.location = TARGET + z * 3.0
        cd.ortho_scale, cd.clip_start, cd.clip_end = scale, 0.1, 6.0
        path = OUT / f"{name}-{view}.png"
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(path))
        import numpy as np
        w, h = im.size
        px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, ::-1]
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw, im.file_format = str(path), "PNG"
        im.save()
        bpy.data.images.remove(im)
        print("OUT render", path)
