"""Posed preview of a Marvelous Designer drape (2026-11-30, Hello Owlie jacket): does what the drape shows in the
rest pose (raised A-pose arms) survive the game's standing idle, with the arms down?

The drape and its lining copy (tools/import_md_drape.py) get preview weights the way tools/skin_hello_owlie.py
weights the jacket: the body's weights at the nearest skin, no head or neck bones, evened over 15 mm. The rig is
posed in the first frame of HUM_F's IDLE_Still_Peace_01 (tools/anim_poses.py). Clay renders, backface culled so the
lining shows pink where the cloth turns out; each row is one pose, the columns back, three-quarter back, side,
front. Saves nothing to the .blend. These weights are for the preview only, not for export.

  blender.cmd --background reference/game/workbench/hello-owlie-md.blend --python tools/preview_md_drape_idle.py --
      --pv-out=<sheet.png> [--pv-pieces=HO_JacketDrape,HO_JacketPink] [--pv-time=0.0] [--pv-z=1.36] [--pv-scale=0.95]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import skinlib as sl  # noqa: E402

o = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--pv-") and "=" in a)
OUT = ROOT / o["pv-out"]
NAMES = o.get("pv-pieces", "HO_JacketDrape,HO_JacketPink").split(",")
ZC, SCALE, T = float(o.get("pv-z", "1.36")), float(o.get("pv-scale", "0.95")), float(o.get("pv-time", "0.0"))
RES = 900

scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = next(ob for ob in scene.objects if ob.type == "MESH" and ob.name.endswith("_NKD_Body_A_Mesh"))
pieces = [bpy.data.objects[n] for n in NAMES]

# preview weights, from the drape (the lining copy has the same vertices)
src = sl.SkinSource(body, None, sl.vertex_weights(body), sl.world_verts(body))
no_head = lambda w: {k: v for k, v in w.items() if not any(h in k for h in ("Head", "Neck", "Jaw", "Eye"))} or w
pts = sl.world_verts(pieces[0])
W = [sl.finish(no_head(src.weights_at(p))) for p in pts]
W = [sl.finish(w) for w in sl.spatial_smooth(pts, W, 0.015)]
for ob in pieces:
    assert len(ob.data.vertices) == len(W), ob.name
    sl.bind(ob, rig, W)
if not any(m.type == "ARMATURE" for m in body.modifiers):
    m = body.modifiers.new("Armature", "ARMATURE")
    m.object = rig

for ob in scene.objects:
    ob.hide_render = ob not in pieces and ob is not body
mb = bpy.data.materials.new("pv_body")
mb.diffuse_color = (0.66, 0.66, 0.66, 1)
body.data.materials.clear()
body.data.materials.append(mb)
for ob, col in zip(pieces, ((0.90, 0.88, 0.88, 1), (0.86, 0.50, 0.62, 1))):
    m = bpy.data.materials.new("pv_" + ob.name)
    m.diffuse_color = col
    ob.data.materials.clear()
    ob.data.materials.append(m)
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type, sh.show_shadows = "STUDIO", "MATERIAL", True, "BOTH", False
sh.show_backface_culling = True
scene.world = scene.world or bpy.data.worlds.new("w")
scene.world.use_nodes = False
scene.world.color = (1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = RES
scene.render.image_settings.file_format = "PNG"
cd = bpy.data.cameras.new("pv")
cd.type = "ORTHO"
cd.ortho_scale = SCALE
cam = bpy.data.objects.new("pv", cd)
scene.collection.objects.link(cam)
scene.camera = cam
tmp = Path(bpy.app.tempdir) / "pv.png"
sole = min((body.matrix_world @ v.co).z for v in body.data.vertices)


def shot(d):
    cam.location = Vector((0, 0, ZC)) + d * 5
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(tmp))
    a = np.empty(RES * RES * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(RES, RES, 4)[::-1, ::-1]     # flipped left to right: the workbench is mirror-handed


VIEWS = [Vector((0, -1, 0)), Vector((math.sin(math.radians(145)), math.cos(math.radians(145)), 0)), Vector((1, 0, 0)), Vector((0, 1, 0))]
skel = anim_poses.Skeleton("HUM_F")
anim = anim_poses.Animation(ROOT / "reference/game/anims/HUM_F_Rig_DFLT_IDLE_Still_Peace_01.dae")
rig.data.pose_position = "POSE"
rows = []
for pose in ("rest", "idle"):
    if pose == "rest":
        for pb in rig.pose.bones:
            pb.matrix_basis.identity()
    else:
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim, T))
    bpy.context.view_layer.update()
    rows.append(np.concatenate([shot(d) for d in VIEWS], 1))
sheet = np.concatenate(rows, 0)
sheet[..., 3] = 1
res = bpy.data.images.new("pv_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
res.pixels.foreach_set(sheet[::-1].ravel())
res.filepath_raw = str(OUT)
res.file_format = "PNG"
res.save()
print("OUT preview", OUT)
