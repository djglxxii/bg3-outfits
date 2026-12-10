"""Harlequin Outfit, Body Type 2 (HUM_M): lit renders for the image model to paint folds and wrinkles over
(references/painted-textures.md section 6), the cameras they were taken with, and a mask of which piece each pixel shows,
so tools/texture_harlequin_m_painted.py can read the paintings back onto the suit's texels.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_paint.py -- [--views=suit_front,...] [--samples=96]

Writes into projects/harlequin/reference/bt2/wrinkles/: paint_<view>.png (the suit mid grey 0.22, satin-like, on a tan
mannequin, one sun from the picture's upper left and a grey sky), paint_<view>_mask.png (shirt red, waistcoat green,
trousers blue, everything else black, as seen: what is in front hides what is behind) and cameras.json (centre, right,
up, toward in metres, px a mm, size). The pictures are as Blender renders them, not flipped (mirror-handed against the
game): the read-back uses the same frame. Body regions the suit hides in game are cut away (as render_harlequin_m_review.py).
Saves nothing in the .blend. Every number is [mine].

Views: suit_front/suit_back (the whole top with the sleeves, 1.02 px a mm), vest_front/vest_back (the waistcoat close,
2.0 px a mm, for its crinkle), legs_front/legs_back/legs_left/legs_right (the trousers, 1.30 px a mm; the top half is
hidden in the side views, where the near arm would stand in front of the hip).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OUT = ROOT / "projects/harlequin/reference/bt2/wrinkles"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
TOP = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]
LOW = ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]
BOOTS = ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"]
MASK_RGB = {"HQM_Shirt": (1, 0, 0), "HQM_Waistcoat": (0, 1, 0), "HQM_Trousers": (0, 0, 1)}
F, B, L_, R_ = (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)       # toward the camera; +x is his left
# name: toward, centre (x, y, z m), size (px), px a mm, pieces shown
VIEWS = {
    "suit_front": (F, (0, 0, 1.36), (1536, 1024), 1.02, TOP + LOW),
    "suit_back": (B, (0, 0, 1.36), (1536, 1024), 1.02, TOP + LOW),
    "vest_front": (F, (0, 0, 1.40), (1024, 1536), 2.0, TOP + LOW),
    "vest_back": (B, (0, 0, 1.40), (1024, 1536), 2.0, TOP + LOW),
    "legs_front": (F, (0, 0, 0.66), (1024, 1536), 1.30, TOP + LOW + BOOTS),
    "legs_back": (B, (0, 0, 0.66), (1024, 1536), 1.30, TOP + LOW + BOOTS),
    "legs_left": (L_, (0, 0, 0.66), (1024, 1536), 1.30, LOW + BOOTS),
    "legs_right": (R_, (0, 0, 0.66), (1024, 1536), 1.30, LOW + BOOTS),
}

# the body regions the suit and boots hide in game (outfit-art-workflow.md, "Body hide regions")
HIDE = [185, 15, 36, 50, 30, 65, 80, 110, 130, 150]
code = ml.body_region_codes(body, HIDE[0])
hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in HIDE)}
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
bm.to_mesh(body.data)
bm.free()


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


LIT_CLOTH, LIT_BODY = mat("paint_cloth", (0.22, 0.22, 0.23), 0.40), mat("paint_body", (0.50, 0.34, 0.25), 0.7)
LIT_DARK = mat("paint_other", (0.10, 0.10, 0.10), 0.5)          # boots, belt, buttons: not painted, darker so they read apart
MASK = {k: mat("mask_" + k, v, 1, True) for k, v in MASK_RGB.items()}
MASK_BLACK = mat("mask_black", (0, 0, 0), 1, True)
POS = bpy.data.materials.new("pos")
POS.use_nodes = True
_nt = POS.node_tree
_nt.nodes.clear()
_geo, _em, _out = _nt.nodes.new("ShaderNodeNewGeometry"), _nt.nodes.new("ShaderNodeEmission"), _nt.nodes.new("ShaderNodeOutputMaterial")
_nt.links.new(_geo.outputs["Position"], _em.inputs["Color"])
_nt.links.new(_em.outputs[0], _out.inputs["Surface"])
ALL = TOP + LOW + BOOTS


def dress(lit):
    for n in ALL:
        o = bpy.data.objects[n]
        o.data.materials.clear()
        if lit:
            o.data.materials.append(LIT_CLOTH if n in ("HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Trousers",
                                                       "HQM_Waistband", "HQM_Cravat") else LIT_DARK)
        else:
            o.data.materials.append(MASK.get(n, MASK_BLACK))
    body.data.materials.clear()
    body.data.materials.append(LIT_BODY if lit else MASK_BLACK)


scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
scene.cycles.seed = 7
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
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
cam = bpy.data.objects.new("paint_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
camfile = OUT / "cameras.json"
cams = json.loads(camfile.read_text(encoding="utf-8"))["views"] if camfile.exists() else {}
for name in OPT.get("views", ",".join(VIEWS)).split(","):
    d_, c_, (w, h), pxmm, shown = VIEWS[name]
    d = Vector(d_)
    up = Vector((0, 0, 1))
    right = (-d).cross(up).normalized()                          # the camera looks along -d; right x up = toward the camera
    centre = Vector(c_)
    cam.location = centre + d * 3
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    cd.ortho_scale = max(w, h) / pxmm / 1000
    cd.clip_start, cd.clip_end = 0.1, 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    ld = (d + 0.55 * up - 0.45 * right).normalized()             # the sun from the picture's upper left
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    for o in scene.objects:
        o.hide_render = not (o.name in shown or o is body)
    for kind in OPT.get("passes", "lit,_mask,_pos").split(","):
        lit = kind == "lit"
        kind = "" if lit else kind
        if kind == "_pos":                                           # world position per pixel (EXR), for the read-back's
            for o in scene.objects:                                 # occlusion test: a texel counts only where it is the
                if o.type == "MESH":                                # surface the pixel shows
                    o.data.materials.clear()
                    o.data.materials.append(POS)
        else:
            dress(lit)
        sd.energy = 3.2 if lit else 0.0
        bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1) if lit else (0, 0, 0, 1)
        bg.inputs[1].default_value = 0.55 if lit else 0.0
        scene.cycles.samples = int(OPT.get("samples", 96)) if lit else 4
        scene.cycles.filter_width = 1.5 if lit else 0.01            # the mask's pixels one piece each
        exr = kind == "_pos"
        scene.render.image_settings.file_format = "OPEN_EXR" if exr else "PNG"
        scene.render.image_settings.color_mode = "RGB"
        if exr:
            scene.render.image_settings.color_depth = "32"
        f = OUT / f"paint_{name}{kind}.{'exr' if exr else 'png'}"
        scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        if not exr:
            tl.strip_png_metadata(f)
    cams[name] = dict(centre=list(c_), right=list(map(float, right)), up=list(map(float, up)), toward=list(map(float, d)),
                      px_per_mm=pxmm, size=[w, h])
    print("OUT view", name, flush=True)
camfile.write_text(json.dumps(dict(views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(sorted(cams)), flush=True)
