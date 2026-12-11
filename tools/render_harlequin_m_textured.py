"""Harlequin Outfit, Body Type 2 (HUM_M), stage 6 look-dev: the painted suit and riding boots on the body, from the
previews tools/texture_harlequin_m_painted.py writes (BM as built: the builder hands the game BM.png's values as linear).
A fork of tools/render_harlequin_textured.py (Body Type 1).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_textured.py -- [--items=suit,boots,coat] [--shots=front,...] [--samples=96] [--out=<dir>]
      [--clay]  (the normal map alone on a grey semi-gloss: where the painted creases and lines sit)

Saves nothing in the .blend. One PNG a shot into projects/harlequin/review/bt2/tex-r1/ (or --out). The coat (items=coat, 2026-12-10, its plain first maps from tools/texture_harlequin_m_coat.py) is
drawn over the suit when both are listed, flipped left to right
to the game's handedness (his left on the picture's right in a front view), metadata stripped. Cycles, Standard view,
no denoiser. The light turns with the camera: a sun 30 degrees to one side and 35 up, an even grey sky. The body regions
the items hide in game are cut away. "game_*" shots: the game's pixel size (about 0.2 px a mm: he stands some 380 px
tall), 32 samples.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
ITEMS = OPT.get("items", "suit,boots").split(",")
COLLS = dict(suit=("HQM_Top", "HQM_Neck", "HQM_Suit"), boots=("HQM_Boots",), coat=("HQM_Coat",))
OUT = Path(OPT["out"]).resolve() if "out" in OPT else ROOT / "projects/harlequin/review/bt2/tex-r1"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
pieces = []


def image(nt, path, colour):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path))
    node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    node.image.alpha_mode = "CHANNEL_PACKED"
    return node


for item in ITEMS:
    d = Path(OPT.get("tex-" + item, ROOT / f"reference/game/workbench/build-harlequin-m-tex-{item}")).resolve()
    m = bpy.data.materials.new("tex_" + item)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    alb, nor, pm = image(nt, d / "preview_albedo.png", True), image(nt, d / "preview_normal.png", False), image(nt, d / "preview_pm.png", False)
    nt.links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
    if "clay" in OPT:                                            # the normal map alone: grey, semi-gloss, no metal
        nt.links.remove(bsdf.inputs["Base Color"].links[0])
        bsdf.inputs["Base Color"].default_value = (0.40, 0.40, 0.41, 1)
    cut = nt.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(alb.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    if "clay" in OPT:
        bsdf.inputs["Metallic"].default_value, bsdf.inputs["Roughness"].default_value = 0.0, 0.45
    else:
        nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
        nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    for c in COLLS[item]:
        for o in bpy.data.collections[c].objects:
            if o.type != "MESH" or o.name.endswith("_Proxy"):   # a cloth proxy (1.0.0.48's skirt cage) is never drawn
                continue
            o.data.materials.clear()
            o.data.materials.append(m)
            o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
            pieces.append(o)
# the body regions the suit and the boots hide in game (outfit-art-workflow.md, "Body hide regions")
HIDE = ([185, 15, 36, 50, 30, 65, 80, 110, 130] if "suit" in ITEMS else []) + ([150] if "boots" in ITEMS else [])
if HIDE:
    code = ml.body_region_codes(body, HIDE[0])
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in HIDE)}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()
mb = bpy.data.materials.new("tex_body")
mb.use_nodes = True
b = next(x for x in mb.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.45, 0.33, 0.26, 1)
b.inputs["Roughness"].default_value = 0.6
body.data.materials.clear()
body.data.materials.append(mb)
for o in scene.objects:
    o.hide_render = (o not in pieces and o is not body) or o.type == "LIGHT"
scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
world = bpy.data.worlds.new("tex_world")
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
bg.inputs[1].default_value = 0.55
scene.world = world
sd = bpy.data.lights.new("tex_sun", "SUN")
sd.energy, sd.angle = 3.2, math.radians(4)
sun = bpy.data.objects.new("tex_sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("tex_cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("tex_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
# name: view angle (degrees from the front toward his left, +x), centre (x, y, z m), width, height (m), px a mm,
# [elevation (degrees), camera distance (m)]
SHOTS = {
    "front": (0, (0, 0, 0.95), 1.60, 1.92, 0.8), "back": (180, (0, 0, 0.95), 1.60, 1.92, 0.8),
    "his_left": (90, (0, 0, 0.95), 0.80, 1.92, 0.8), "his_right": (270, (0, 0, 0.95), 0.80, 1.92, 0.8),
    "q_front": (45, (0, 0, 0.95), 1.30, 1.92, 0.8), "q_back": (225, (0, 0, 0.95), 1.30, 1.92, 0.8),
    "torso": (0, (0, 0, 1.38), 0.56, 0.60, 2.4), "torso_back": (180, (0, 0, 1.38), 0.56, 0.60, 2.4),
    "waistcoat_q": (35, (0, 0, 1.32), 0.48, 0.50, 2.6),
    # the maker's badge on the belt, his right, just behind the side loop (tools/uv_harlequin_m_badge.py)
    "badge": (-139, (-0.085, -0.097, 1.165), 0.16, 0.12, 8.0), "belt_back": (180, (0, 0, 1.17), 0.46, 0.30, 3.2),
    "right_hip": (-105, (0, 0, 1.20), 0.50, 0.50, 2.6),
    "buttonholes": (0, (0.0, 0, 1.30), 0.12, 0.26, 7.0), "pocket": (0, (0.096, 0, 1.235), 0.14, 0.07, 8.0),
    "jabot_stock": (0, (0, 0, 1.56), 0.26, 0.24, 5.0), "stock_back": (180, (0, 0, 1.68), 0.10, 0.07, 12.0, 10),
    "elbow": (0, (0.46, 0, 1.36), 0.50, 0.34, 2.6), "elbow_back": (180, (0.46, 0, 1.36), 0.50, 0.34, 2.6),
    "cuff": (0, (0.66, 0, 1.24), 0.16, 0.16, 6.0), "coat_cuff": (0, (0.62, 0, 1.28), 0.22, 0.22, 6.0),
    "knee": (20, (0.10, 0, 0.58), 0.30, 0.36, 3.0), "knees_back": (180, (0, 0, 0.58), 0.46, 0.36, 3.0),
    "outseam": (90, (0.10, 0, 0.70), 0.36, 0.80, 1.8), "inseam": (270, (0.10, 0, 0.66), 0.36, 0.60, 2.4, 0, 0.09),
    "crotch_front": (0, (0, 0, 0.95), 0.44, 0.36, 2.6), "seat": (180, (0, 0, 0.98), 0.44, 0.40, 2.6),
    "fly": (0, (0.01, 0, 1.06), 0.14, 0.20, 6.0),
    # 1.0.0.51: the trousers just above the boots, front and back
    "ankle": (20, (0.10, 0, 0.28), 0.30, 0.30, 3.0), "ankle_back": (200, (0.10, 0, 0.28), 0.30, 0.30, 3.0),
    # 1.0.0.52: the upper arm filling the frame (the user's moire report), about a texel a pixel
    "sleeve": (30, (0.37, 0, 1.43), 0.30, 0.30, 2.6), "sleeve_back": (200, (0.37, 0, 1.43), 0.30, 0.30, 2.6),
    "boots": (325, (0, 0, 0.13), 0.54, 0.30, 2.4), "boot_outer": (90, (0.10, 0, 0.12), 0.40, 0.26, 3.0),
    "boot_inner": (270, (0.10, 0, 0.12), 0.40, 0.26, 3.0, 0, 0.09), "boot_back": (180, (0, 0, 0.12), 0.40, 0.26, 3.0),
    "strap_buckle": (90, (0.16, -0.04, 0.155), 0.10, 0.07, 10.0),
    # 1.0.0.48, the Whitburn coat: lapels, cuffs, shoulder flaps, the side slits and the vent, the lining from below
    "wb_lapels": (0, (0, 0, 1.45), 0.44, 0.56, 3.0), "wb_cuff": (0, (0.64, 0, 1.27), 0.22, 0.20, 5.0),
    "wb_cuff_back": (180, (0.64, 0, 1.27), 0.22, 0.20, 5.0), "wb_cuff_end": (60, (0.62, 0, 1.27), 0.24, 0.22, 5.0, -10),
    "wb_flap": (0, (0.30, 0, 1.49), 0.36, 0.30, 4.0), "wb_flap_back": (180, (0.30, 0, 1.49), 0.36, 0.30, 4.0),
    "wb_flap_top": (60, (0.30, 0, 1.49), 0.36, 0.30, 4.0, 45),
    "wb_slit": (90, (0, 0.03, 0.82), 0.50, 0.46, 2.6), "wb_slit_q": (125, (0.20, 0, 0.80), 0.50, 0.50, 2.6, -15),
    "wb_vent": (180, (0, 0, 0.84), 0.44, 0.72, 2.2), "wb_vent_q": (205, (0, 0, 0.80), 0.50, 0.60, 2.2, -20),
    "wb_hem_low": (20, (0, 0, 0.80), 0.80, 0.70, 1.6, -35),
    # from inside the coat (the camera between the leg and the cloth): the lining and its facing at the slit and the vent
    "wb_inside_left": (270, (0.23, 0, 0.84), 0.50, 0.70, 2.0, 0, 0.02), "wb_inside_back": (0, (0, -0.17, 0.84), 0.50, 0.70, 2.0, 0, 0.03),
    "game_front": (0, (0, 0, 0.95), 1.60, 1.92, 0.2), "game_q": (35, (0, 0, 0.95), 1.30, 1.92, 0.2),
}
for name in OPT.get("shots", ",".join(SHOTS)).split(","):
    deg, c, w, h, pxmm, *el_ = SHOTS[name]
    r = math.radians(deg)
    e_ = math.radians(el_[0]) if el_ else 0.0
    d = Vector((math.sin(r) * math.cos(e_), math.cos(r) * math.cos(e_), math.sin(e_)))
    cam.location = Vector(c) + d * (el_[1] if len(el_) > 1 else 5)
    cd.clip_start = 0.001
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = max(w, h)
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = int(w * 1000 * pxmm), int(h * 1000 * pxmm), 100
    scene.cycles.samples = 32 if name.startswith("game_") else int(OPT.get("samples", 96))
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
