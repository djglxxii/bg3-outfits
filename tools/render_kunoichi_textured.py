"""Kunoichi stage 6 (a fork of tools/render_harlequin_textured.py): the textured items on the body, from the previews tools/texture_kunoichi.py writes.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/render_harlequin_textured.py -- [--items=clothes,footwear,accessories] [--shots=front,back,...] [--samples=96]
      [--tex-<item>=<dir with preview_albedo/normal/pm.png>] [--out=<dir>] [--flat]
      [--one-sided=jacket,...]  (back faces of those items transparent, as a one-sided game shader culls them)

Saves nothing in the .blend. One PNG a shot into reference/game/workbench/build-kunoichi-tex-review/ (or --out), each
flipped left to right, as the workbench is mirror-handed. Cycles, Standard view transform, no denoiser (it smooths fine
weave away: references/texturing.md, section 4). The light turns with the camera: a sun 30 degrees to one side and 35 up,
and an even grey sky.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
ITEMS = OPT.get("items", "clothes,footwear,accessories").split(",")
COLL = dict(clothes="KN_Clothes", footwear="KN_Footwear", accessories="KN_Accessories")
OUT = Path(OPT["out"]).resolve() if "out" in OPT else ROOT / "reference/game/workbench/build-kunoichi-tex-review"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
sole = min((body.matrix_world @ v.co).z for v in body.data.vertices)
pieces = []


def image(nt, path, colour):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path))
    node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    node.image.alpha_mode = "CHANNEL_PACKED"
    return node


for item in ITEMS:
    d = Path(OPT.get("tex-" + item, ROOT / f"reference/game/workbench/build-kunoichi-tex-{item}")).resolve()
    m = bpy.data.materials.new("tex_" + item)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    alb, nor, pm = image(nt, d / "preview_albedo.png", True), image(nt, d / "preview_normal.png", False), image(nt, d / "preview_pm.png", False)
    nt.links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
    if "flat" in OPT:                                            # the colours alone, no light: the base a wear painting starts from
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
        nt.links.remove(bsdf.inputs["Base Color"].links[0])
        nt.links.new(alb.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    cut = nt.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(alb.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    if item in OPT.get("one-sided", "").split(","):
        # a one-sided game shader culls back faces; Cycles draws both, so a lining laid flat on the cloth (wound the other
        # way) would show through. Back faces go transparent here as they do in game.
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        keep = nt.nodes.new("ShaderNodeMath")
        keep.operation = "LESS_THAN"
        keep.inputs[1].default_value = 0.5
        nt.links.new(geo.outputs["Backfacing"], keep.inputs[0])
        both = nt.nodes.new("ShaderNodeMath")
        both.operation = "MULTIPLY"
        nt.links.new(cut.outputs[0], both.inputs[0])
        nt.links.new(keep.outputs[0], both.inputs[1])
        nt.links.new(both.outputs[0], bsdf.inputs["Alpha"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    if "flat" not in OPT:
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    for o in bpy.data.collections[COLL[item]].objects:
        if o.type != "MESH" or o.name == "KN_FootSkin":         # the skin piece keeps the body's look
            continue
        o.data.materials.clear()
        o.data.materials.append(m)
        o.hide_viewport = False
        pieces.append(o)
mb = bpy.data.materials.new("tex_body")
mb.use_nodes = True
b = next(x for x in mb.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.42, 0.42, 0.43, 1)
if "flat" in OPT:
    b.inputs["Emission Color"].default_value = (0.42, 0.42, 0.43, 1)
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
b.inputs["Roughness"].default_value = 0.7
body.data.materials.clear()
body.data.materials.append(mb)
skin_piece = bpy.data.objects.get("KN_FootSkin")
if skin_piece is not None and "footwear" in ITEMS:
    skin_piece.data.materials.clear()
    skin_piece.data.materials.append(mb)
    pieces.append(skin_piece)
for o in scene.objects:
    o.hide_render = (o not in pieces and o is not body) or o.type == "LIGHT"
scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.samples = int(OPT.get("samples", 96))
scene.cycles.use_denoising = False
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
world = bpy.data.worlds.new("tex_world")
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
bg.inputs[1].default_value = 0.55 if "flat" not in OPT else 0.0
scene.world = world
sd = bpy.data.lights.new("tex_sun", "SUN")
sd.energy, sd.angle = (3.2 if "flat" not in OPT else 0.0), math.radians(4)
sun = bpy.data.objects.new("tex_sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("tex_cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("tex_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
# name: view angle (degrees from the front, toward the workbench +X), centre (x, y, height above the floor), width, height (m), px a mm
SHOTS = {"front": (0, (0, 0, 0.93), 1.0, 1.84, 1.0), "back": (180, (0, 0, 0.93), 1.0, 1.84, 1.0),
         "q_front": (35, (0, 0, 0.93), 1.0, 1.84, 1.0), "q_back": (145, (0, 0, 0.93), 1.0, 1.84, 1.0),
         "torso": (0, (0, 0, 1.22), 0.60, 0.70, 2.2), "torso_back": (180, (0, 0, 1.22), 0.60, 0.70, 2.2),
         "side": (270, (0, 0, 1.15), 0.60, 0.90, 2.0),
         "badge": (180, (-0.067, 0, 1.057), 0.12, 0.07, 9.0), "hip_back": (180, (-0.03, 0, 1.0), 0.40, 0.34, 3.0),
         "eyelets": (65, (0.12, 0.05, 1.325), 0.14, 0.14, 8.0),
         "head_back": (180, (0, 0, 1.55), 0.40, 0.44, 3.0),
         "fan_back": (180, (0, 0, 1.11), 0.14, 0.30, 6.0), "fan_side": (90, (0, -0.1, 1.11), 0.14, 0.30, 6.0),
         "feet": (325, (0, 0, 0.18), 0.50, 0.40, 2.6), "legs": (0, (0, 0, 0.50), 0.50, 1.0, 1.6),
         # the leggings' creases (texture_kunoichi.py CREASES, 2026-12-06): behind the knees, beside them, the ankles
         "legs_back": (180, (0, 0, 0.50), 0.50, 1.0, 1.6),
         "knee_back": (180, (0, 0, 0.56), 0.34, 0.26, 4.0), "knee_side": (250, (0.1, 0, 0.56), 0.22, 0.26, 4.0),
         "ankle_front": (20, (0, 0, 0.11), 0.34, 0.20, 4.0), "ankle_side": (290, (0.1, 0, 0.11), 0.26, 0.20, 4.0),
         # the top, lit, for the image model to paint its satin's wrinkles over (references/painted-textures.md): 1024 px
         # square at the paint-over scale, 2.4 px a mm
         "paint_top_front": (0, (0, 0, 1.44), 0.4267, 0.4267, 2.4),
         "paint_top_90": (90, (0, 0, 1.44), 0.4267, 0.4267, 2.4), "paint_top_270": (270, (0, 0, 1.44), 0.4267, 0.4267, 2.4),
         "top_q": (35, (0, 0, 1.42), 0.46, 0.46, 2.2), "top_side": (300, (0, 0, 1.42), 0.46, 0.46, 2.2)}
for name in OPT.get("shots", ",".join(SHOTS)).split(","):
    deg, c, w, h, pxmm, *el_ = SHOTS[name]
    r = math.radians(deg)
    e_ = math.radians(el_[0]) if el_ else 0.0                   # a sixth value: the camera's elevation (degrees, negative from below)
    d = Vector((math.sin(r) * math.cos(e_), math.cos(r) * math.cos(e_), math.sin(e_)))
    cam.location = Vector((c[0], c[1], sole + c[2])) + d * 5
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = max(w, h)
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = int(w * 1000 * pxmm), int(h * 1000 * pxmm), 100
    rs, up = r + math.radians(30), math.radians(35)
    ld = Vector((math.sin(rs) * math.cos(up), math.cos(rs) * math.cos(up), math.sin(up)))
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    f = OUT / f"{name}.png"
    scene.render.filepath = str(f)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(f))
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(img.size[1], img.size[0], 4)[:, ::-1]
    img.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    img.save()
    bpy.data.images.remove(img)
    tl.strip_png_metadata(f)
    print("OUT shot", f, flush=True)
