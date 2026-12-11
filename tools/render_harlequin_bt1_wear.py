"""Harlequin Outfit, Body Type 1 (HUM_F), 1.0.0.52 test items: lit renders of the bodysuit, the stockings and the gold
heels for the image model to paint natural creases over (references/painted-textures.md section 6), with each view's
camera, a mask of which paint group each pixel shows and a position pass, so tools/texture_harlequin.py and
tools/texture_harlequin_boots.py (--wear=<dir>, tools/harlequin_bt1_wear.py) can read the paintings back as relief.
A fork of tools/render_harlequin_m_suit_wear.py (Body Type 2, 1.0.0.51) for the Body Type 1 workbench.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_bt1_wear.py -- [--views=torso_front,...] [--passes=lit,_mask,_pos] [--samples=96]

Writes into projects/harlequin/reference/bt1-wear/ (paint_<view>.png lit, paint_<view>_mask.png, paint_<view>_pos.exr,
cameras.json). Mask codes: the bodysuit's shell (HQ_Motley regions 1 and 2) red, the stockings' knit (HQ_Stocking region
106) green, the heels' patent (HQ_BootUpper, HQ_BootSole but its rubber regions 95 and 97) blue; the rest black.
Side views clip at the body's mid-plane (clip_start) where a nearer part would hide the one wanted: the arms in the
torso's side views, the near boot in a boot's inner view. Saves nothing in the .blend. Every number is [mine].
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
OUT = ROOT / "projects/harlequin/reference/bt1-wear"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
SUIT = [o.name for o in bpy.data.collections["HQ_Motley"].objects]
BOOTS = [o.name for o in bpy.data.collections["HQ_BootsItem"].objects if o.name != "HQ_Leg_Form"]
GLOVE = [o.name for o in bpy.data.collections["HQ_GloveItem"].objects]
ALL = SUIT + BOOTS + GLOVE
CODE = dict(suit=(1, 0, 0), knit=(0, 1, 0), patent=(0, 0, 1))
# per object: which faces (by HQ_Region) take which mask code; anything else black
GROUP_FACES = {"HQ_Motley": ("suit", lambda r: np.isin(r, (1, 2))),
               "HQ_Stocking": ("knit", lambda r: r == 106),
               "HQ_BootUpper": ("patent", lambda r: np.ones(len(r), bool)),
               "HQ_BootSole": ("patent", lambda r: ~np.isin(r, (95, 97)))}
F, B, L_, R_, U_ = (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1)     # toward the camera; +x her left
# name: toward, centre (x, y, z m), size (px), px a mm, clip (m from the mid-plane toward the camera kept; None = all)
VIEWS = {
    "torso_front": (F, (0, 0, 1.21), (1024, 1536), 2.6, None),
    "torso_back": (B, (0, 0, 1.21), (1024, 1536), 2.6, None),
    "torso_left": (L_, (0, 0.015, 1.21), (1024, 1536), 2.6, 0.20),
    "torso_right": (R_, (0, 0.015, 1.21), (1024, 1536), 2.6, 0.20),
    "legs_front": (F, (0, 0, 0.52), (1024, 1536), 2.0, None),
    "legs_back": (B, (0, 0, 0.52), (1024, 1536), 2.0, None),
    "legs_left": (L_, (0, 0, 0.52), (1024, 1536), 2.0, None),
    "legs_right": (R_, (0, 0, 0.52), (1024, 1536), 2.0, None),
    "boots_front": (F, (0, 0.006, 0.14), (1024, 1024), 3.2, None),
    "boots_back": (B, (0, 0.006, 0.14), (1024, 1024), 3.2, None),
    "boot_l_outer": (L_, (0, 0.006, 0.14), (1024, 1024), 3.2, None),
    "boot_r_outer": (R_, (0, 0.006, 0.14), (1024, 1024), 3.2, None),
    "boot_l_inner": (R_, (0, 0.006, 0.14), (1024, 1024), 3.2, 0.0),      # from her right, only x > 0 kept: her left boot's inner side
    "boot_r_inner": (L_, (0, 0.006, 0.14), (1024, 1024), 3.2, 0.0),
}
CAM_DIST = 3.0

# the body regions the boots and stockings hide in game (feet, shins, knees), as tools/render_harlequin_textured.py
# does: shown, the skin pokes through the stocking and the boot's shaft
import bmesh  # noqa: E402
import meshlib as ml  # noqa: E402
_code = ml.body_region_codes(body, 150)
_hid = {i for i, c in enumerate(_code) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
_bm = bmesh.new()
_bm.from_mesh(body.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if all(v.index in _hid for v in f.verts)], context="FACES")
_bm.to_mesh(body.data)
_bm.free()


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
MASK = {g: mat("mask_" + g, c, 1, True) for g, c in CODE.items()}
MASK_BLACK = mat("mask_black", (0, 0, 0), 1, True)
POS = bpy.data.materials.new("pos")
POS.use_nodes = True
_nt = POS.node_tree
_nt.nodes.clear()
_geo, _em, _out = _nt.nodes.new("ShaderNodeNewGeometry"), _nt.nodes.new("ShaderNodeEmission"), _nt.nodes.new("ShaderNodeOutputMaterial")
_nt.links.new(_geo.outputs["Position"], _em.inputs["Color"])
_nt.links.new(_em.outputs[0], _out.inputs["Surface"])


def region(me):
    a = me.attributes["HQ_Region"]
    assert a.domain == "FACE", (me.name, a.domain)
    r = np.zeros(len(me.polygons), np.int64)
    a.data.foreach_get("value", r)
    return r


REG = {nm: region(bpy.data.objects[nm].data) for nm in GROUP_FACES}


def dress(kind):
    for nm in ALL:
        me = bpy.data.objects[nm].data
        me.materials.clear()
        idx = np.zeros(len(me.polygons), np.int32)
        if kind == "lit":
            me.materials.append(LIT_CLOTH)
        elif kind == "_pos":
            me.materials.append(POS)
        else:
            me.materials.append(MASK_BLACK)
            if nm in GROUP_FACES:
                g, pick = GROUP_FACES[nm]
                me.materials.append(MASK[g])
                idx = pick(REG[nm]).astype(np.int32)
        me.polygons.foreach_set("material_index", idx)
    body.data.materials.clear()
    body.data.materials.append(dict(lit=LIT_BODY, _pos=POS).get(kind, MASK_BLACK))


scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
scene.cycles.seed = 7
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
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
for o in scene.objects:
    o.hide_render = not (o.name in ALL or o is body)
camfile = OUT / "cameras.json"
cams = json.loads(camfile.read_text(encoding="utf-8"))["views"] if camfile.exists() else {}
for name in OPT.get("views", ",".join(VIEWS)).split(","):
    d_, c_, (w, h), pxmm, clip = VIEWS[name]
    d, up = Vector(d_), Vector(U_)
    right = (-d).cross(up).normalized()
    centre = Vector(c_)
    cam.location = centre + d * CAM_DIST
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    cd.ortho_scale = max(w, h) / pxmm / 1000
    # clip: keep only what lies beyond `clip` m on the camera's side of the mid-plane through the centre
    cd.clip_start, cd.clip_end = (CAM_DIST - clip if clip is not None else 0.1), 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    ld = (d + 0.55 * up - 0.45 * right).normalized()
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    for kind in OPT.get("passes", "lit,_mask,_pos").split(","):
        dress(kind)
        lit = kind == "lit"
        sd.energy = 3.2 if lit else 0.0
        bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1) if lit else (0, 0, 0, 1)
        bg.inputs[1].default_value = 0.55 if lit else 0.0
        scene.cycles.samples = int(OPT.get("samples", 96)) if lit else 4
        scene.cycles.filter_width = 1.5 if lit else 0.01
        exr = kind == "_pos"
        scene.render.image_settings.file_format = "OPEN_EXR" if exr else "PNG"
        scene.render.image_settings.color_mode = "RGB"
        if exr:
            scene.render.image_settings.color_depth = "32"
        f = OUT / (f"paint_{name}.png" if lit else f"paint_{name}{kind}.{'exr' if exr else 'png'}")
        scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        if not exr:
            tl.strip_png_metadata(f)
    cams[name] = dict(centre=list(c_), right=list(map(float, right)), up=list(map(float, up)), toward=list(map(float, d)),
                      px_per_mm=pxmm, size=[w, h], clip=clip)
    print("OUT view", name, flush=True)
camfile.write_text(json.dumps(dict(views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(sorted(cams)), flush=True)
