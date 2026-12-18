"""Y2K sunglasses on a body's heads: clay renders of the pair on chosen heads, front and side (2026-12-15).

  tools\\bin\\blender.cmd --background reference/game/workbench/y2k-fs.blend --python-exit-code 1
      --python tools/render_y2k_glasses_heads.py -- heads=TIF_FS_NKD_Head_Karlach,HUM_FS_NKD_Head_B_Remap
      dir=reference/game/workbench/build-y2k-accessories/heads-fs out=projects/y2k/review/body-type-3/glasses

Workbench clay, the frame dark grey, the lenses blue (two-sided off: the frame's shader is one-sided), the head grey.
Front and both sides, orthographic, mirror-handed (the wearer's right on the right of a front view). Saves nothing.
"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
opt = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
out = ROOT / opt["out"]
out.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light, sh.color_type, sh.show_backface_culling = "STUDIO", "OBJECT", True
if sc.world is None:
    sc.world = bpy.data.worlds.new("Review")
sc.world.color = (0.12, 0.12, 0.13)
sc.render.resolution_x = sc.render.resolution_y = 700
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in ("Y2K_GlassesFrame", "Y2K_GlassesLenses")
bpy.data.objects["Y2K_GlassesFrame"].color = (0.25, 0.25, 0.28, 1)
bpy.data.objects["Y2K_GlassesLenses"].color = (0.35, 0.55, 0.85, 1)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type, cam.data.ortho_scale = "ORTHO", 0.24
fr = bpy.data.objects["Y2K_GlassesFrame"]
c = sum((fr.matrix_world @ v.co for v in fr.data.vertices), Vector()) / len(fr.data.vertices)
for head in opt["heads"].split(","):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / opt["dir"] / f"{head}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH":
            o.color = (0.62, 0.62, 0.62, 1)
            o.hide_render = "_LOD" in o.name or any(k in o.name for k in ("Tearline", "Eyeshadow", "Mouth"))
    for view, d in (("front", (0, 1, 0)), ("side", (1, 0, 0)), ("three-quarter", (0.7, 0.7, 0.1))):
        d = Vector(d).normalized()
        cam.location = c + d * 2
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(out / f"{head}-{view}.png")
        bpy.ops.render.render(write_still=True)
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
print("OUT", out)
