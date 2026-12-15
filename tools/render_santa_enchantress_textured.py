"""Textured review renders of Santa's Enchantress on HUM_F: the previews tools/texture_santa_enchantress.py writes (albedo
as the game shows BM x dye, with the BM's alpha; the OpenGL normal) and the PM's roughness and metal, under a soft key
light. A fork of tools/render_tangerine_tide_textured.py. Reads the workbench, never saves.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/render_santa_enchantress_textured.py -- item=clothes|boots|gloves out=<dir> [all=1]
      all=1: every set's maps at once (each piece on its own set's), the whole costume
      alone=skirt: the skirt and what is on it off the body (no body, no bustier, no briefs): the garment by itself

Then: python outfit.py strip-metadata <out>.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
ITEM = args.get("item", "clothes")
SETS = {"clothes": ("santa-enchantress-clothes", "SE_ClothesItem"), "boots": ("santa-enchantress-boots", "SE_BootsItem"),
        "gloves": ("santa-enchantress-gloves", None)}
COLLS = {"clothes": ["SE_ClothesItem"], "boots": ["SE_BootsItem"], "gloves": ["SE_GlovesItem", "SE_ChokerItem"]}
ALL = args.get("all") == "1"
ALONE = args.get("alone")
ALONE_PIECES = {"skirt": ["SE_Skirt", "SE_SkirtFur", "SE_SkirtFurCards", "SE_SkirtPom", "SE_SkirtBow", "SE_SkirtBell",
                          "SE_BeltLoops", "SE_Belt", "SE_Buckle"]}
out = Path(args.get("out", f"projects/{SETS[ITEM][0]}/review/tex1"))
out = out if out.is_absolute() else ROOT / out
out.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]


def pieces_of(s):
    return [o for c in COLLS[s] for o in bpy.data.collections[c].objects if o.type == "MESH" and o.name != "SE_Leg_Form"]


def img(p, colour):
    im = bpy.data.images.load(str(p), check_existing=False)
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return im


def material_for(s):
    tex = ROOT / f"reference/game/workbench/build-santa-enchantress-tex-{s}"
    alb, nrm, pm = (img(tex / "preview_albedo.png", True), img(tex / "preview_normal.png", False),
                    img(ROOT / f"projects/{SETS[s][0]}/art/textures/PM.png", False))
    m = bpy.data.materials.new(f"se_tex_{s}")
    m.use_nodes = True
    m.use_backface_culling = s != "boots"
    try:
        m.surface_render_method = "DITHERED"
    except AttributeError:
        m.blend_method = "HASHED"
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    ta, tn, tp = (nt.nodes.new("ShaderNodeTexImage") for _ in range(3))
    ta.image, tn.image, tp.image = alb, nrm, pm
    nt.links.new(ta.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(ta.outputs[1], bsdf.inputs["Alpha"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tp.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    return m


sets = list(SETS) if ALL else [ITEM]
shown = [body]
for s in sets:
    m = material_for(s)
    for o in pieces_of(s):
        o.data.materials.clear()
        o.data.materials.append(m)
        shown.append(o)
if ALONE:
    shown = [o for o in shown if o.name in ALONE_PIECES[ALONE]]
for o in scene.objects:
    o.hide_render = o not in shown
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
scene.render.resolution_x, scene.render.resolution_y = 1000, 1300
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "PNG"
w = scene.world or bpy.data.worlds.new("W")
scene.world = w
w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs[0].default_value = (0.62, 0.60, 0.58, 1)
bg.inputs[1].default_value = 0.9
for n_, rot, e in (("key", (math.radians(50), 0, math.radians(30)), 3.2), ("fill", (math.radians(60), 0, math.radians(-140)), 1.2)):
    ld = bpy.data.lights.new(n_, "SUN")
    ld.energy = e
    ld.angle = math.radians(8)
    lo = bpy.data.objects.new(n_, ld)
    lo.rotation_euler = rot
    scene.collection.objects.link(lo)
mb = bpy.data.materials.new("skin")
mb.use_nodes = True
next(x for x in mb.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.62, .42, .32, 1)
if "boots" in sets:      # the game masks her feet and shins under the boots (material.json mask_slots)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (body.matrix_world @ v.co).z < 0.40], context="VERTS")
    bm.to_mesh(body.data)
    bm.free()
body.data.materials.clear()
body.data.materials.append(mb)

cd = bpy.data.cameras.new("review")
cd.type = "ORTHO"
cam = bpy.data.objects.new("review", cd)
scene.collection.objects.link(cam)
scene.camera = cam


def shot(name, yaw, pitch=0.0, scale=0.85, at=Vector((0.0, 0.01, 1.22))):
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch))))
    cam.location = at + d * 3.0
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = scale
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


if ALONE:
    for n_, yaw in dict(front=0, three_quarter=40, left=90, back_three_quarter=140, back=180, right=270).items():
        shot(f"{ALONE}-alone-{n_}", yaw, scale=0.62, at=Vector((0.0, -0.01, 0.99)))
    shot(f"{ALONE}-alone-back-above", 180, pitch=35, scale=0.62, at=Vector((0.0, -0.01, 0.99)))
    shot(f"{ALONE}-alone-top", 180, pitch=85, scale=0.62, at=Vector((0.0, -0.01, 0.99)))
elif ALL:
    for n_, yaw in dict(front=0, three_quarter=35, back=180).items():
        shot(f"all-{n_}", yaw, scale=1.85, at=Vector((0.0, 0.0, 0.86)))
elif ITEM == "boots":
    for n_, yaw in dict(front=0, three_quarter=40, left=90, back=180).items():
        shot(f"boots-{n_}", yaw, scale=0.95, at=Vector((0.0, 0.0, 0.42)))
    shot("close-cuff", 30, scale=0.30, at=Vector((0.09, 0.0, 0.47)))
    shot("close-band", 20, scale=0.25, at=Vector((0.09, 0.02, 0.74)))
    shot("close-foot", 90, scale=0.30, at=Vector((0.1, 0.0, 0.12)))
elif ITEM == "gloves":
    arm = bpy.data.objects["Armature"]
    J = lambda k: arm.matrix_world @ arm.data.bones[k].head_local      # noqa: E731
    for n_, yaw in dict(front=0, back=180).items():
        shot(f"gloves-{n_}", yaw, scale=1.7, at=Vector((0.0, 0.0, 1.25)))
    shot("gloves-left", 90, scale=0.9, at=(J("Elbow_L") + J("Wrist_L")) / 2)
    shot("close-hand", 0, scale=0.30, at=J("Wrist_L") + (J("Wrist_L") - J("Elbow_L")).normalized() * 0.07)
    shot("close-hand-palm", 180, scale=0.30, at=J("Wrist_L") + (J("Wrist_L") - J("Elbow_L")).normalized() * 0.07)
    shot("close-forearm", 0, scale=0.40, at=(J("Elbow_L") + J("Wrist_L")) / 2)
    shot("close-choker", 0, scale=0.16, at=Vector((0.0, 0.05, 1.55)))
else:
    for n_, yaw in dict(front=0, three_quarter=40, left=90, back=180, right=270).items():
        shot(f"worn-{n_}", yaw)
    shot("close-chest", 10, scale=0.34, at=Vector((0.0, 0.05, 1.30)))
    shot("close-back", 180, scale=0.34, at=Vector((0.0, -0.05, 1.28)))
    shot("close-slit", -60, scale=0.36, at=Vector((-0.10, 0.06, 0.98)))
    shot("close-buckle", 0, scale=0.22, at=Vector((0.0, 0.08, 1.07)))
print("OUT rendered to", out)
