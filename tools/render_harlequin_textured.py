"""Harlequin stage 6 (a fork of tools/render_hello_owlie_textured.py): the textured items on the body, from the previews tools/texture_harlequin.py writes.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_textured.py -- [--items=top,jacket,boots] [--shots=front,back,...] [--samples=96]
      [--tex-<item>=<dir with preview_albedo/normal/pm.png>] [--out=<dir>] [--flat]
      [--one-sided=jacket,...]  (back faces of those items transparent, as a one-sided game shader culls them)

Saves nothing in the .blend. One PNG a shot into reference/game/workbench/build-harlequin-tex-review/ (or --out), each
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
ITEMS = OPT.get("items", "motley").split(",")
COLL = dict(motley="HQ_Motley", boots="HQ_BootsItem", glove="HQ_GloveItem")
OUT = Path(OPT["out"]).resolve() if "out" in OPT else ROOT / "reference/game/workbench/build-harlequin-tex-review"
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
    d = Path(OPT.get("tex-" + item, ROOT / f"reference/game/workbench/build-harlequin-tex-{item}")).resolve()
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
        if o.name == "HQ_Leg_Form":                              # the boots' fitting form, not a piece
            continue
        o.data.materials.clear()
        o.data.materials.append(m)
        o.hide_viewport = False
        pieces.append(o)
if "boots" in ITEMS:                                             # the boots hide the feet, shins and knees in game
    import bmesh
    import meshlib as ml_
    code_ = ml_.body_region_codes(body, 150)
    hid_ = {i for i, c in enumerate(code_) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
    bm_ = bmesh.new()
    bm_.from_mesh(body.data)
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if all(v.index in hid_ for v in f.verts)], context="FACES")
    bm_.to_mesh(body.data)
    bm_.free()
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
SHOTS = {"front": (0, (0, 0, 0.93), 1.56, 1.84, 1.0), "back": (180, (0, 0, 0.93), 1.56, 1.84, 1.0),
         "q_front": (35, (0, 0, 0.93), 1.20, 1.84, 1.0), "q_back": (145, (0, 0, 0.93), 1.20, 1.84, 1.0),
         "torso": (0, (0, 0, 1.19), 0.60, 0.84, 2.2), "torso_back": (180, (0, 0, 1.19), 0.60, 0.84, 2.2),
         "hips_q": (325, (0, 0, 0.99), 0.60, 0.46, 2.6), "seat": (180, (0, 0, 0.99), 0.60, 0.46, 2.6),
         "boots": (325, (0, 0, 0.24), 0.62, 0.54, 2.4), "boots_side": (90, (0, 0, 0.24), 0.62, 0.54, 2.4),
         "zip": (270, (0.085, 0, 0.17), 0.14, 0.20, 6.0, 0, 0.07),     # from between the legs (7th: camera distance, m)
         "boot_backs": (180, (0, 0, 0.16), 0.36, 0.28, 3.0),
         "clasp": (180, (0, 0, 1.574), 0.06, 0.04, 20.0),
         "arm_a": (0, (0.38, 0, 1.33), 0.62, 0.50, 2.4), "arm_b": (180, (0.38, 0, 1.33), 0.62, 0.50, 2.4), "arm_top": (20, (0.38, 0, 1.33), 0.62, 0.50, 2.4),
         "thighs": (0, (0, 0, 0.74), 0.60, 0.46, 2.6),
         "knees_back": (180, (0, 0, 0.56), 0.50, 0.30, 3.0), "knees_q": (145, (0, 0, 0.56), 0.50, 0.30, 3.0),     # the stockings' knee creases
         "glove_a": (0, (-0.45, 0, 1.27), 0.56, 0.36, 3.0), "glove_b": (180, (-0.45, 0, 1.27), 0.56, 0.36, 3.0),
         "glove_up": (0, (-0.45, 0, 1.27), 0.56, 0.36, 3.0, 50), "glove_down": (0, (-0.45, 0, 1.27), 0.56, 0.36, 3.0, -50),
         "badge": (180, (-0.045, 0, 1.19), 0.16, 0.09, 8.0), "neck": (20, (0, 0, 1.50), 0.36, 0.30, 4.0), "pendant": (0, (0, 0, 1.5316), 0.07, 0.07, 14.0, 20), "torso_q": (325, (0, 0, 1.19), 0.60, 0.84, 2.2), "garter": (20, (0.10, 0, 0.95), 0.30, 0.40, 4.0),     # the maker's badge on the belt's back, beside the centre loop
         # the views a wear painting is made on and read back from (tools/texture_harlequin.py, WEAR_VIEWS)
         "wear_front": (0, (0, 0, 0.99), 0.64, 0.48, 2.4), "wear_back": (180, (0, 0, 0.99), 0.64, 0.48, 2.4),
         "lapels_under": (0, (0, 0.10, 1.445), 0.30, 0.16, 6.0, -35), "lapels": (0, (0, 0.10, 1.445), 0.30, 0.16, 6.0),
         "wear_top_front": (0, (0, 0, 1.37), 0.64, 0.48, 2.4), "wear_top_back": (180, (0, 0, 1.37), 0.64, 0.48, 2.4),
         "wear_boots_front": (0, (0, 0, 0.24), 0.64, 0.48, 2.4), "wear_boots_left": (90, (0, 0, 0.24), 0.64, 0.48, 2.4),
         "wear_boots_back": (180, (0, 0, 0.24), 0.64, 0.48, 2.4), "wear_boots_right": (270, (0, 0, 0.24), 0.64, 0.48, 2.4)}
for name in OPT.get("shots", ",".join(SHOTS)).split(","):
    deg, c, w, h, pxmm, *el_ = SHOTS[name]
    r = math.radians(deg)
    e_ = math.radians(el_[0]) if el_ else 0.0                   # a sixth value: the camera's elevation (degrees, negative from below)
    d = Vector((math.sin(r) * math.cos(e_), math.cos(r) * math.cos(e_), math.sin(e_)))
    cam.location = Vector((c[0], c[1], sole + c[2])) + d * (el_[1] if len(el_) > 1 else 5)
    cd.clip_start = 0.001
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
