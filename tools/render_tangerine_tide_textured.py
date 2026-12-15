"""Textured review renders of the Tangerine Tide camp clothes on HUM_F: the previews texture_tangerine_tide_clothes.py
writes (albedo as the game shows BM x dye, the OpenGL normal) and the PM's roughness and metal, under a soft key light.
Reads the workbench, never saves.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/render_tangerine_tide_textured.py -- out=<dir> [tex=<dir with preview_*.png>] [pm=<PM.png>]

Then: python outfit.py strip-metadata <out>.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
out = Path(args.get("out", "projects/tangerine-tide-clothes/review/tex1"))
out = out if out.is_absolute() else ROOT / out
out.mkdir(parents=True, exist_ok=True)
tex = Path(args.get("tex", str(ROOT / "reference/game/workbench/build-tangerine-tide-tex-clothes")))
pm_path = Path(args.get("pm", str(ROOT / "projects/tangerine-tide-clothes/art/textures/PM.png")))

scene = bpy.context.scene
DZ, SC = float(args.get("dz", 0.0)), float(args.get("sc", 1.0))   # Body Type 3: dz=0.07 sc=1.12
body = bpy.data.objects[args.get("body", "HUM_F") + "_NKD_Body_A_Mesh"]   # body=HUM_FS on the Body Type 3 workbench
BOOTS = args.get("item") == "boots"     # item=boots: the boots' maps (tex=.../build-tangerine-tide-tex-boots, pm=boots' PM)
pieces = [bpy.data.objects[n] for n in (("TT_BootUpper", "TT_BootSole", "TT_BootStrap", "TT_BootBuckle", "TT_BootZip") if BOOTS
                                       else ("TT_Tee", "TT_Skirt", "Study_Briefs", "TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops"))]
legskin = bpy.data.objects.get("TT_Leg_Skin") if BOOTS else None
shown = [body, *pieces] + ([legskin] if legskin else [])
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


def img(p, colour):
    im = bpy.data.images.load(str(p), check_existing=False)
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return im


alb, nrm, pm = img(tex / "preview_albedo.png", True), img(tex / "preview_normal.png", False), img(pm_path, False)
m = bpy.data.materials.new("tt_tex")
m.use_nodes = True
m.use_backface_culling = True       # as the game draws the one-sided skirt (the lining crosses it near the band)
nt = m.node_tree
bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
ta, tn, tp = (nt.nodes.new("ShaderNodeTexImage") for _ in range(3))
ta.image, tn.image, tp.image = alb, nrm, pm
nt.links.new(ta.outputs[0], bsdf.inputs["Base Color"])
sep = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(tp.outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tn.outputs[0], nm.inputs["Color"])
nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
for o in pieces:
    o.data.materials.clear()
    o.data.materials.append(m)
mb = bpy.data.materials.new("skin")
mb.use_nodes = True
next(x for x in mb.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.62, .42, .32, 1)
if BOOTS:      # the game masks her feet and shins under the boots (material.json mask_slots): leave them out here too
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (body.matrix_world @ v.co).z < 0.30], context="VERTS")
    bm.to_mesh(body.data)
    bm.free()
for o in [body] + ([legskin] if legskin else []):
    o.data.materials.clear()
    o.data.materials.append(mb)

cd = bpy.data.cameras.new("review")
cd.type = "ORTHO"
cam = bpy.data.objects.new("review", cd)
scene.collection.objects.link(cam)
scene.camera = cam


def shot(name, yaw, pitch=0.0, scale=0.85, at=Vector((0.0, 0.01, 1.22))):
    at, scale = at + Vector((0.0, 0.0, DZ)), scale * SC   # another body: dz= raises every target, sc= widens the frame
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch))))
    cam.location = at + d * 3.0
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = scale
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


if BOOTS:
    for n_, yaw in dict(front=0, three_quarter=40, left=90, back=180, inner=-60).items():
        shot(f"boots-{n_}", yaw, scale=0.55, at=Vector((0.0, 0.0, 0.20)))
    shot("close-boot-outer", 90, scale=0.28, at=Vector((0.1, 0.0, 0.17)))
    shot("close-boot-inner", -90, scale=0.28, at=Vector((0.1, 0.0, 0.17)))
    print("OUT rendered to", out)
    raise SystemExit
if args.get("only") == "badge":            # the maker's badge on the belt, her right back (2026-12-14)
    shot("close-badge", -139.6, scale=0.16, at=Vector((-0.10, -0.115, 1.14)))
    shot("badge-back-right", -150, scale=0.55, at=Vector((0.0, 0.0, 1.10)))
    print("OUT rendered to", out)
    raise SystemExit
if args.get("only") == "rings":            # the leather round the rings (the ring-hole fill, 2026-12-15)
    shot("close-rings", 70, scale=0.34, at=Vector((0.15, 0.05, 1.04)))
    shot("close-rings-low", 70, pitch=-25, scale=0.34, at=Vector((0.15, 0.05, 1.04)))
    shot("rings-side", 80, scale=0.60, at=Vector((0.0, 0.0, 1.02)))
    print("OUT rendered to", out)
    raise SystemExit
for n_, yaw in dict(front=0, three_quarter=40, left=90, back=180, right=270).items():
    shot(f"worn-{n_}", yaw)
shot("close-chest", 15, scale=0.36, at=Vector((0.0, 0.05, 1.36)))
shot("close-hip-left", 55, scale=0.30, at=Vector((0.08, 0.06, 1.02)))
shot("close-zip", -90, scale=0.26, at=Vector((-0.15, 0.0, 1.06)))
print("OUT rendered to", out)
