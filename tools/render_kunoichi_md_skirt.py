"""Look at a Marvelous Designer drape of the Kunoichi skirt on the body, in clay, with the top, brief and leggings
(tools/kunoichi_md_skirt.py makes the drape). Never saves the workbench.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/render_kunoichi_md_skirt.py -- obj=<drape.obj> out=<folder> [res=900] [views=front,back]
  Without obj=, the workbench's own KN_Skirt and KN_Sash (after tools/import_kunoichi_md_skirt.py, in the same run:
  blender.cmd ... --python tools/import_kunoichi_md_skirt.py --python tools/render_kunoichi_md_skirt.py -- out=<folder>).

The channels are white, the panels red, as the design. Renders are flipped to the game's handedness, as the other
review renders.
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


def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


RED, WHITE = mat("MD_Red", (.62, .07, .08)), mat("MD_White", (.85, .85, .85))
shown = {body}
if "obj" not in opts:
    for n in ("KN_Skirt", "KN_Sash"):
        o = bpy.data.objects[n]
        o.data.materials.clear()
        o.data.materials.append(RED)
        o.data.materials.append(WHITE)
        tags = [0] * len(o.data.polygons)
        if "KN_Region" in o.data.attributes:
            o.data.attributes["KN_Region"].data.foreach_get("value", tags)
        for p, t in zip(o.data.polygons, tags):
            p.material_index = 0 if (n == "KN_Skirt" and t == 1) else 1
        shown.add(o)
V, pieces = mdlib.read_obj(opts["obj"]) if "obj" in opts else ([], [])
for name, faces in pieces:
    me = bpy.data.meshes.new(f"MD_{name}")
    used = sorted({i for f in faces for i in f})
    idx = {v: j for j, v in enumerate(used)}
    me.from_pydata([tuple(V[i]) for i in used], [], [[idx[i] for i in f] for f in faces])
    me.update()
    ob = bpy.data.objects.new(f"MD_{name}", me)
    scene.collection.objects.link(ob)
    me.materials.append(WHITE if "channel" in name.lower() or "casing" in name.lower() else RED)
    for p in me.polygons:
        p.use_smooth = True
    shown.add(ob)
for n in ("KN_Top", "KN_TopBands", "KN_TopCords", "KN_TopBow", "KN_Brief", "KN_Legging", "KN_LegPiping", "KN_Sandals", "KN_Fan", "KN_FanCord",
          "KN_FootSkin"):
    if n in bpy.data.objects:
        shown.add(bpy.data.objects[n])
skin = mat("MD_Skin", (.72, .58, .50))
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
T, S = (0, 0, 1.00), 0.80
VIEWS = {"front": (0, 1, 0.05), "q_left": (0.75, 1, 0.1), "side_left": (1, 0.05, 0.05), "back": (0, -1, 0.1),
         "q_right": (-0.75, 1, 0.1), "low": (0.0, 1, -0.6)}
CLOSE = {"hip_left": ((.13, .02, 1.02), .32), "hip_right": ((-.13, .02, 1.02), .32)}   # her hips, near: (target, scale)
VIEWS.update(hip_left=(1, .55, .05), hip_right=(-1, .55, .05))
if "views" in opts:
    VIEWS = {k: VIEWS[k] for k in opts["views"].split(",")}
for name, d in VIEWS.items():
    d = Vector(d).normalized()
    t_, s_ = CLOSE.get(name, (T, S))
    cam.location = Vector(t_) + d * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = s_
    cam.data.clip_start, cam.data.clip_end = 0.1, 10
    cam.scale = (-1, 1, 1)                                     # the game's handedness
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
print("OUT rendered", OUT, flush=True)
