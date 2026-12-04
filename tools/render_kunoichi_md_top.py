"""Look at a Marvelous Designer drape of the Kunoichi top on the body, in clay (tools/kunoichi_md_top.py makes it).
Never saves the workbench.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/render_kunoichi_md_top.py -- obj=<drape.obj> out=<folder> [old=1] [hide_md=1] [res=900]

Pieces are coloured: her left panel red, her right panel darker red (it lies under), the back piece and its lacing
stand-ins grey. Renders are flipped to the game's handedness, as the other review renders.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdlib  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
OUT = Path(opts["out"])
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
V, pieces = mdlib.read_obj(opts["obj"])
COL = [(0.55, 0.06, 0.07, 1), (0.80, 0.10, 0.10, 1), (0.6, 0.6, 0.62, 1)]    # MD order: PanelR, PanelL, Back
shown = {body}
for k, (name, faces) in enumerate(pieces):
    me = bpy.data.meshes.new(f"MD_{name}")
    used = sorted({i for f in faces for i in f})
    idx = {v: j for j, v in enumerate(used)}
    me.from_pydata([tuple(V[i]) for i in used], [], [[idx[i] for i in f] for f in faces])
    me.update()
    ob = bpy.data.objects.new(f"MD_{name}", me)
    scene.collection.objects.link(ob)
    m = bpy.data.materials.new(f"MD_{k}")
    m.diffuse_color = COL[min(k, 2)]
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    if opts.get("hide_md") != "1":
        shown.add(ob)
if opts.get("old") == "1":
    for n in ("KN_Top", "KN_TopBands"):
        shown.add(bpy.data.objects[n])
skin = bpy.data.materials.new("MD_Skin")
skin.diffuse_color = (0.72, 0.58, 0.50, 1)
body.data.materials.clear()
body.data.materials.append(skin)
for o in scene.objects:
    o.hide_render = o not in shown
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type = "STUDIO", "MATERIAL"
sh.show_cavity = True
sh.show_shadows = True
res = int(opts.get("res", 900))
scene.render.resolution_x = scene.render.resolution_y = res
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("MD_Cam", bpy.data.cameras.new("MD_Cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
VIEWS = {  # name: (target, direction, ortho scale); directions in workbench axes (her left +x)
    "front": ((0, 0, 1.43), (0, 1, 0.05), 0.42), "q_left": ((0, 0, 1.43), (0.75, 1, 0.1), 0.42),
    "q_right": ((0, 0, 1.43), (-0.75, 1, 0.1), 0.42), "side": ((0, 0, 1.43), (1, 0.05, 0.05), 0.42),
    "back": ((0, 0, 1.43), (0, -1, 0.1), 0.42), "neck": ((0, 0.0, 1.53), (0.5, 1, 0.45), 0.22),
}
for name, (t, d, s) in VIEWS.items():
    d = Vector(d).normalized()
    cam.location = Vector(t) + d * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = s
    cam.data.clip_start, cam.data.clip_end = 0.1, 10
    cam.scale = (-1, 1, 1)                                     # the game's handedness
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
print("OUT rendered", OUT, flush=True)
