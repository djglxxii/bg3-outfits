"""Posed clay renders of a Harlequin Body Type 2 item, for the poses its pose check flags. Never saves.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_poses.py -- item=trousers out=<folder> poses=sit,HUM_M:sprint-0.15,...

A pose is one of check_garment.py's synthetic poses (sit, crouch, kneel...) or <RIG>:<loop>-<time> from the game's loops
(anim_poses.OWN_LOOPS; RIG HUM_M or ELF_M). Each pose: front, three-quarter and side views of the hips, the item in clay
with one colour per piece, the body without the regions the item masks. Blender's normals on the posed faces (not the
game's), so faceting from the weights' slope shows here more than in game.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402

ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
ITEMS = {"trousers": ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"],
         "boots": ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle", "HQM_Trousers"],
         "top": ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]}
MASK = {"trousers": (185, 15, 36), "boots": (150, 185, 15, 36), "top": (50, 30, 65, 80, 110, 130)}
item = opts["item"]
out = Path(opts["out"])
out = out if out.is_absolute() else ROOT / out
out.mkdir(parents=True, exist_ok=True)
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
pieces = [bpy.data.objects[n] for n in ITEMS[item]]
code = ml.body_region_codes(body, MASK[item][0])
hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK[item])}
bm = bmesh.new()
bm.from_mesh(body.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
bm.to_mesh(body.data)
bm.free()

PAL = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.85, .85, .8)]


def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


for i, o in enumerate(pieces):
    o.data.materials.clear()
    o.data.materials.append(mat(f"RP_{i}", PAL[i % len(PAL)]))
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
body.data.materials.clear()
body.data.materials.append(mat("RP_Skin", (.72, .58, .50)))
body.data.polygons.foreach_set("material_index", [0] * len(body.data.polygons))
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling = "STUDIO", "MATERIAL", True, True
sc.render.resolution_x = sc.render.resolution_y = int(opts.get("res", 700))
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("RP_Cam", bpy.data.cameras.new("RP_Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
shown = set(pieces) | {body, cam}
for o in sc.objects:
    o.hide_render = o not in shown

POSES = dict(ns["_poses"](rig))
up, forward, lateral = ns["_axes"](rig)
POSES.update({"crouch": [("Hip_L", lateral, 75), ("Hip_R", lateral, 75), ("Knee_L", lateral, -110), ("Knee_R", lateral, -110)],
              "kneel": [("Hip_L", lateral, 95), ("Knee_L", lateral, -125), ("Hip_R", lateral, -10), ("Knee_R", lateral, -95)]})
LOOPS = {(r, t): p for _l, t, r, p in anim_poses.loop_files("HUM_M")}
skel = anim_poses.Skeleton("HUM_M")
rig.data.pose_position = "POSE"
for pose in opts["poses"].split(","):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector()
        pb.scale = Vector((1, 1, 1))
    if ":" in pose:
        r, rest = pose.split(":")
        tag, t = rest.rsplit("-", 1)
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim_poses.Animation(LOOPS[(r, tag)]), float(t)))
    else:
        for bone, axis, deg in POSES[pose]:
            ns["_rotate"](rig, bone, axis, deg)
    bpy.context.view_layer.update()
    at = opts.get("at", "Root_M")                       # at=Knee_L etc.: frame that bone instead of the hips
    target = rig.matrix_world @ rig.pose.bones[at].head + (Vector((0, 0.05, 0.02)) if at == "Root_M" else Vector())
    views = (("front", (0, 1, .1)), ("three-quarter", (.7, 1, .2)), ("side", (1, .05, .05)), ("above", (.2, .8, 1)))
    if not at.endswith("_M"):                          # a limb: back and outside views; a spine bone: as the hips
        views = (("back", (0, -1, .1)), ("side-out", (1 if at.endswith("_L") else -1, .05, .05)),
                 ("back-three-quarter", (.6 if at.endswith("_L") else -.6, -1, .2)))
    for view, d in views:
        d = Vector(d).normalized()
        cam.location = target + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = float(opts.get("scale", .55))
        cam.scale = (-1, 1, 1)
        sc.render.filepath = str(out / f"{pose.replace(':', '_')}{'' if at == 'Root_M' else '-' + at}-{view}.png")
        bpy.ops.render.render(write_still=True)
print("RENDERED", out)
