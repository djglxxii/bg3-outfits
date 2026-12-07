"""Harlequin glove: lit renders for the image model to paint satin wrinkles over (references/painted-textures.md §6),
and the camera of each, so tools/texture_harlequin_glove.py --paint can read the painting back onto the glove.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_glove_paint.py -- [--samples=96]

The glove runs down and out from the upper arm to the hand, so a view round the vertical axis (the Kunoichi top's) sees
it slanted. Here every camera looks across the arm: its axis (the glove's longest direction) runs left to right in
the picture, at 2.4 px a mm, 1536 x 1024 px (640 x 427 mm). Four views: the arm's front and back, its upper and lower
side (those two without the body, whose legs and torso fill the picture behind the arm). For each view: paint_glove_<view>.png (lit: mid grey satin on a tan mannequin, one sun from the upper left of
the picture and a grey sky), paint_glove_<view>_mask.png (the glove white, the rest black) and cameras.json (centre,
right, up in metres, px a mm, size). The pictures are as Blender renders them, not flipped: the read-back uses the same
frame. Saves nothing in the .blend. Every number is [mine].
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OUT = ROOT / "reference/game/harlequin/refpack/paint"
OUT.mkdir(parents=True, exist_ok=True)
PXMM, W_PX, H_PX = 2.4, 1536, 1024
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
glove = [o for o in bpy.data.collections["HQ_GloveItem"].objects if o.type == "MESH"]

# the arm's axis: the glove's longest direction (principal axis of its vertices), pointing toward the hand
V = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in glove])
c0 = V.mean(0)
_, _, vt = np.linalg.svd(V - c0, full_matrices=False)
axis = vt[0] / np.linalg.norm(vt[0])
if axis[2] > 0:                                                  # toward the hand: downward
    axis = -axis
t = (V - c0) @ axis
centre = c0 + axis * (t.min() + t.max()) / 2
A = Vector(axis)
front = Vector((0, 1, 0))                                        # the workbench's front is +y
front = (front - A * front.dot(A)).normalized()
upper = A.cross(front).normalized()
if upper.z < 0:
    upper = -upper
VIEWS = {"front": front, "back": -front, "upper": upper, "lower": -upper}


def mat(name, rgb, rough, emit=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    if emit:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = 1.0
        b.inputs["Specular IOR Level"].default_value = 0.0
    else:
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = rough
    return m


LIT = dict(glove=mat("paint_glove", (0.22, 0.22, 0.23), 0.40), body=mat("paint_body", (0.50, 0.34, 0.25), 0.7))
MASK = dict(glove=mat("mask_glove", (1, 1, 1), 1, True), body=mat("mask_body", (0, 0, 0), 1, True))


def dress(mats):
    for o in glove:
        o.data.materials.clear()
        o.data.materials.append(mats["glove"])
    body.data.materials.clear()
    body.data.materials.append(mats["body"])


for o in scene.objects:
    o.hide_render = (o not in glove and o is not body) or o.type == "LIGHT"
scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W_PX, H_PX, 100
world = bpy.data.worlds.new("paint_world")
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
scene.world = world
sd = bpy.data.lights.new("paint_sun", "SUN")
sd.angle = math.radians(4)
sun = bpy.data.objects.new("paint_sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("paint_cam")
cd.type = "ORTHO"
cd.ortho_scale = W_PX / PXMM / 1000
cam = bpy.data.objects.new("paint_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
cams = {}
for name, d in VIEWS.items():
    f = -d                                                       # the camera looks along f
    up = d.cross(A).normalized()                                 # across the arm in the picture
    if (name in ("front", "back") and up.z < 0) or (name in ("upper", "lower") and up.y < 0):
        up = -up
    right = f.cross(up).normalized()
    cam.location = Vector(centre) + d * 3
    cam.rotation_euler = right.to_track_quat("X", "Z").to_euler() if False else \
        __import__("mathutils").Matrix((right, up, d)).transposed().to_euler()
    ld = (d + 0.55 * up - 0.45 * right).normalized()            # the sun from the picture's upper left
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    body.hide_render = name in ("upper", "lower")               # the legs and torso behind the arm would crowd the picture
    for kind, mats in (("", LIT), ("_mask", MASK)):
        dress(mats)
        lit = kind == ""
        sd.energy = 3.2 if lit else 0.0
        bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1) if lit else (0, 0, 0, 1)
        bg.inputs[1].default_value = 0.55 if lit else 0.0
        scene.cycles.samples = int(OPT.get("samples", 96)) if lit else 4
        scene.render.filepath = str(OUT / f"paint_glove_{name}{kind}.png")
        bpy.ops.render.render(write_still=True)
    cams[name] = dict(centre=[float(x) for x in centre], right=list(map(float, right)), up=list(map(float, up)),
                      toward=list(map(float, d)), px_per_mm=PXMM, size=[W_PX, H_PX])
(OUT / "cameras.json").write_text(json.dumps(dict(axis=list(map(float, axis)), length_mm=round(float(t.max() - t.min()) * 1000),
                                                  views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(dict(axis=[round(float(x), 3) for x in axis], length_mm=round(float(t.max() - t.min()) * 1000),
                             centre=[round(float(x), 3) for x in centre])), flush=True)
