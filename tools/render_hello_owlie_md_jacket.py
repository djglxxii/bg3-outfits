"""Look at a Marvelous Designer drape of the Hello Owlie jacket (tools/hello_owlie_md_jacket.py) on the body, in clay.
Never saves the workbench.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/render_hello_owlie_md_jacket.py -- obj=<drape.obj> out=<folder> [under=1] [body=0] [res=900]

One colour per piece. under=1 shows the crop top, yoke and belt under it; body=0 hides the body (the jacket alone).
Renders are flipped to the game's handedness, as the other review renders.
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
for o in scene.objects:
    if o.type == "ARMATURE":
        o.data.pose_position = "REST"
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh") and not o.name.startswith(("BT1", "live", "v1", "md_")))
V, pieces = mdlib.read_obj(opts["obj"])
COL = {"Back": (0.30, 0.42, 0.62, 1), "Front": (0.62, 0.30, 0.30, 1), "Sleeve": (0.35, 0.58, 0.35, 1),
       "Collar": (0.85, 0.75, 0.30, 1), "Hem": (0.80, 0.55, 0.20, 1), "Cuff": (0.55, 0.35, 0.65, 1)}
shown = {body} if opts.get("body", "1") == "1" else set()
for k, (name, faces) in enumerate(pieces):
    me = bpy.data.meshes.new(f"MD_{name}")
    used = sorted({i for f in faces for i in f})
    idx = {v: j for j, v in enumerate(used)}
    me.from_pydata([tuple(V[i]) for i in used], [], [[idx[i] for i in f] for f in faces])
    me.update()
    ob = bpy.data.objects.new(f"MD_{name}", me)
    scene.collection.objects.link(ob)
    m = bpy.data.materials.new(f"MD_{k}")
    c = next((v for key, v in COL.items() if name.startswith(key)), (0.6, 0.6, 0.6, 1))
    if name.endswith(" R"):
        c = tuple(x * 0.8 for x in c[:3]) + (1,)
    m.diffuse_color = c
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    shown.add(ob)
if opts.get("under") == "1":
    for n in ("HO_CropTop", "HO_Yoke", "HO_Belt"):
        if n in bpy.data.objects:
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
sh.show_backface_culling = False
res = int(opts.get("res", 900))
scene.render.resolution_x = scene.render.resolution_y = res
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("MD_Cam", bpy.data.cameras.new("MD_Cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
C = (0, 0, 1.38)
VIEWS = {  # name: (target, direction, ortho scale); directions in workbench axes (her left +x, front +y)
    "front": (C, (0, 1, 0.05), 0.75), "back": (C, (0, -1, 0.1), 0.75),
    "left": (C, (1, 0.05, 0.05), 0.75), "right": (C, (-1, 0.05, 0.05), 0.75),
    "q_left": (C, (0.75, 1, 0.1), 0.75), "q_right": (C, (-0.75, 1, 0.1), 0.75),
    "q_back_left": (C, (0.75, -1, 0.1), 0.75), "q_back_right": (C, (-0.75, -1, 0.1), 0.75),
    "top": ((0, 0, 1.45), (0.05, 0.4, 1), 0.6), "under": ((0, 0, 1.3), (0.05, 0.3, -1), 0.7),
    "neck": ((0, 0.0, 1.55), (0.3, 1, 0.45), 0.3), "neck_back": ((0, 0.0, 1.55), (0.3, -1, 0.45), 0.3),
    "cuff_l": ((0.40, 0.02, 1.21), (0.6, 0.8, -0.2), 0.22), "cuff_r": ((-0.40, 0.02, 1.21), (-0.6, 0.8, -0.2), 0.22),
    "armpit_l": ((0.17, 0.0, 1.38), (0.5, 0.3, -0.8), 0.3), "armpit_r": ((-0.17, 0.0, 1.38), (-0.5, 0.3, -0.8), 0.3),
    "hem": ((0, 0.05, 1.19), (0.2, 1, -0.3), 0.5),
}
for nm, (name, faces) in [(n, pc) for pc in pieces for n in [pc[0]]]:
    if nm.startswith("Cuff"):                    # the cuffs' close-ups aim at the cuffs themselves
        c = V[sorted({i for f in faces for i in f})].mean(0)
        key = "cuff_l" if nm.endswith("L") else "cuff_r"
        t, d, s_ = VIEWS[key]
        VIEWS[key] = (tuple(c), (0.35 * (1 if key == "cuff_l" else -1), 1, -0.25), s_)
# Body Type 2 (2026-12-08): dz=<m> raises every view, sc=<k> widens the frames and spreads the side targets
DZ, SC = float(opts.get("dz", 0)), float(opts.get("sc", 1))
VIEWS = {k: ((t[0] * (SC if not k.startswith("cuff") else 1), t[1], t[2] + (DZ if not k.startswith("cuff") else 0)), d, s_ * SC)
         for k, (t, d, s_) in VIEWS.items()}
only = set(opts["views"].split(",")) if "views" in opts else None
for name, (t, d, s) in VIEWS.items():
    if only and name not in only:
        continue
    d = Vector(d).normalized()
    cam.location = Vector(t) + d * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = s
    cam.data.clip_start, cam.data.clip_end = 0.1, 10
    cam.scale = (-1, 1, 1)                                     # the game's handedness
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
print("OUT rendered", OUT, flush=True)
