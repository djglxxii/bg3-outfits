"""Dragon Officer stage 6: the textured items on the body, from the previews tools/texture_dragon_officer.py writes.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/render_dragon_officer_textured.py -- [--items=tunic,boots] [--shots=front,back,...] [--samples=96]
      [--tex-<item>=<dir with preview_albedo/normal/pm.png>] [--out=<dir>] [--flat]

Saves nothing in the .blend. One PNG a shot into reference/game/workbench/build-dragon-officer-tex-review/ (or --out), each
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
ITEMS = OPT.get("items", "tunic,boots").split(",")
COLL = dict(tunic="DO_Tunic", boots="DO_BootsItem")
OUT = Path(OPT["out"]).resolve() if "out" in OPT else ROOT / "reference/game/workbench/build-dragon-officer-tex-review"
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
    d = Path(OPT.get("tex-" + item, ROOT / f"reference/game/workbench/build-dragon-officer-tex-{item}")).resolve()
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
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    if "flat" not in OPT:
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    for o in [o for o in bpy.data.collections[COLL[item]].objects if o.type == "MESH" and o.name not in ("DO_Leg_Skin", "DO_Thigh_Skin")]:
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
for o in scene.objects:
    o.hide_render = (o not in pieces and o is not body) or o.type == "LIGHT"
if "no-body" not in OPT:                   # as in game: the boots hide the body's feet, shins and knees and
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))   # draw the reshaped leg in their place
    import meshlib as ml
    code = ml.body_region_codes(body)
    me0 = body.data
    me0.calc_loop_triangles()
    co = [tuple(body.matrix_world @ v.co) for v in me0.vertices]
    hid = ((150, 36, 15) if "boots" in ITEMS else ()) + ((185,) if "tunic" in ITEMS else ())
    keep = [tuple(t_.vertices) for t_ in me0.loop_triangles if all(min((abs(code[i] - c) for c in hid), default=99) > 2 for i in t_.vertices)]
    mm_ = bpy.data.meshes.new("tex_body_masked")
    mm_.from_pydata(co, [], keep)
    for p_ in mm_.polygons:
        p_.use_smooth = True
    mm_.materials.append(mb)
    masked = bpy.data.objects.new("tex_body_masked", mm_)
    scene.collection.objects.link(masked)
    body.hide_render = True
    for nm_, it_ in (("DO_Leg_Skin", "boots"), ("DO_Thigh_Skin", "tunic")):
        leg = bpy.data.objects.get(nm_)
        if leg is not None and it_ in ITEMS:
            leg.data.materials.clear()
            leg.data.materials.append(mb)
            leg.hide_render = False
            pieces.append(leg)
if "no-body" in OPT:                                         # the boots alone: the game hides the leg they cover
    body.hide_render = True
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
         "arm_a": (0, (0.50, 0, 1.19), 0.62, 0.50, 2.4), "arm_b": (0, (-0.50, 0, 1.19), 0.62, 0.50, 2.4),
         "thighs": (0, (0, 0, 0.74), 0.60, 0.46, 2.6),
         "badge": (180, (0, 0, 1.198), 0.16, 0.09, 8.0),     # the maker's badge on the belt's back, at its middle
         # the views the painted detail is made on and read back from (tools/texture_dragon_officer.py, PAINT_SETS)
         "collar": (0, (0, 0, 1.50), 0.36, 0.24, 4.0), "hem": (0, (0, 0, 0.90), 0.52, 0.26, 3.4), "hem_back": (180, (0, 0, 0.92), 0.52, 0.22, 3.4),
         "cuffs": (0, (0, 0, 0.40), 0.40, 0.16, 4.0), "toes": (20, (0, 0, 0.06), 0.42, 0.18, 4.0), "boots_back": (180, (0, 0, 0.24), 0.44, 0.50, 2.4),
         "side_l": (90, (0, 0, 1.18), 0.56, 0.92, 2.2), "side_r": (270, (0, 0, 1.18), 0.56, 0.92, 2.2), "shoulder": (60, (0.12, 0, 1.44), 0.36, 0.30, 4.0),
         "slits": (0, (0, 0, 0.97), 0.36, 0.24, 4.0), "upper_back": (180, (0, 0, 1.46), 0.50, 0.26, 3.6), "toes_top": (0, (0, 0, 0.05), 0.40, 0.14, 4.4),
         "vials": (0, (0, 0, 1.10), 0.40, 0.26, 5.0), "vial_l": (55, (0.06, 0, 1.085), 0.20, 0.17, 8.0),   # the hip strap's rings, keepers and vials
         "collar_r": (325, (-0.02, 0, 1.485), 0.20, 0.14, 8.0), "collar_l": (35, (0.02, 0, 1.485), 0.20, 0.14, 8.0),
         "paint_tunic_front": (0, (0, 0, 1.21), 0.60, 0.88, 2.4), "paint_tunic_back": (180, (0, 0, 1.21), 0.60, 0.88, 2.4),
         "paint_boots_front": (0, (0, 0, 0.24), 0.44, 0.50, 2.4), "paint_boots_left": (90, (0, 0, 0.24), 0.44, 0.50, 2.4),
         "paint_boots_back": (180, (0, 0, 0.24), 0.44, 0.50, 2.4), "paint_boots_right": (270, (0, 0, 0.24), 0.44, 0.50, 2.4),
         # the views a wear painting is made on and read back from (tools/texture_dragon_officer.py, WEAR_VIEWS)
         "wear_front": (0, (0, 0, 0.99), 0.64, 0.48, 2.4), "wear_back": (180, (0, 0, 0.99), 0.64, 0.48, 2.4),
         "wear_top_front": (0, (0, 0, 1.37), 0.64, 0.48, 2.4), "wear_top_back": (180, (0, 0, 1.37), 0.64, 0.48, 2.4),
         "wear_boots_front": (0, (0, 0, 0.24), 0.64, 0.48, 2.4), "wear_boots_left": (90, (0, 0, 0.24), 0.64, 0.48, 2.4),
         "wear_boots_back": (180, (0, 0, 0.24), 0.64, 0.48, 2.4), "wear_boots_right": (270, (0, 0, 0.24), 0.64, 0.48, 2.4)}
for name in OPT.get("shots", ",".join(SHOTS)).split(","):
    deg, c, w, h, pxmm = SHOTS[name]
    r = math.radians(deg)
    d = Vector((math.sin(r), math.cos(r), 0))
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
