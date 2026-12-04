"""Kunoichi stage 5: the checker on every laid-out piece, at rest (references/uv-layout.md, "Gate"). Never saves.

  blender.cmd --background reference/game/workbench/build-kunoichi-uv-preview.blend --python-exit-code 1
      --python tools/render_kunoichi_checker.py -- out=<folder> [cells=64]

Each item's pieces take one checker over their own atlas (uvlib.checker_material): 64 squares across a 4096 map are
64 px, about 15 mm on the main cloth. Even squares mean even density; squares that don't line up mark a UV seam.
KN_FootSkin keeps the body's UVs and is drawn as skin.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
OUT = Path(opts["out"])
OUT.mkdir(parents=True, exist_ok=True)
CELLS = int(opts.get("cells", 64))
SIZES = dict(KN_Clothes=4096, KN_Footwear=4096, KN_Accessories=2048)
scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
skin = bpy.data.materials.new("KN_CheckSkin")
skin.diffuse_color = (0.72, 0.55, 0.47, 1)
shown = {body}
for coll, size in SIZES.items():
    m = ul.checker_material(f"KN_Check_{coll}", CELLS * size // 4096 if size == 4096 else CELLS // 2)
    for o in bpy.data.collections[coll].objects:
        if o.type != "MESH":
            continue
        o.data.materials.clear()
        o.data.materials.append(skin if o.name == "KN_FootSkin" else m)
        shown.add(o)
body.data.materials.clear()
body.data.materials.append(skin)
for o in scene.objects:
    o.hide_render = o not in shown
    for md in o.modifiers:
        md.show_render = md.type == "ARMATURE"
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type = "STUDIO", "TEXTURE"
sh.show_cavity = False
scene.render.resolution_x = scene.render.resolution_y = 900
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("KN_CheckCam", bpy.data.cameras.new("KN_CheckCam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
VIEWS = {  # name: (target, direction, ortho scale)
    "front": ((0, 0, 1.0), (0.25, 1, 0.05), 1.3), "back": ((0, 0, 1.0), (-0.25, -1, 0.05), 1.3),
    "left": ((0, 0, 1.0), (1, 0.1, 0.05), 1.3), "right": ((0, 0, 1.0), (-1, 0.1, 0.05), 1.3),
    "top": ((0, 0.03, 1.40), (0.35, 1, 0.1), 0.5), "badge": ((-0.17, 0, 1.03), (-1, 0.15, 0.05), 0.35),
    "head-back": ((0, -0.1, 1.58), (-0.3, -1, 0.1), 0.45), "feet": ((0.09, 0.03, 0.1), (0.5, 1, 0.4), 0.45),
}
for name, (t, d, s) in VIEWS.items():
    d = Vector(d).normalized()
    cam.location = Vector(t) + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = s
    cam.data.clip_start, cam.data.clip_end = 0.1, 10
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
print("OUT rendered", OUT, flush=True)
