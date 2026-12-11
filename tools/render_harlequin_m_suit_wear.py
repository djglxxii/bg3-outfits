"""Harlequin Outfit, Body Type 2 (HUM_M), 1.0.0.51 test: renders of 1.0.0.47's suit (shirt, stock, jabot, gold
waistcoat, belt) for the image model to paint over (references/painted-textures.md sections 2 and 6), with the
cameras, a mask of which paint group each pixel shows and a position pass, so tools/texture_harlequin_m_painted.py
(--set=suit1051) can read the paintings back. A fork of tools/render_harlequin_m_wear.py (1.0.0.49, the Whitburn coat).
The trousers' views are not here: the trousers are the same mesh in both workbenches (vertex for vertex), so their
renders are 1.0.0.49's (wear-1049 paint_legs_*), painted again lit for relief.

  blender.cmd --background reference/game/workbench/harlequin-m-suit-test.blend --python-exit-code 1
      --python tools/render_harlequin_m_suit_wear.py -- [--views=torso_front,...] [--passes=lit,flat,_mask,_pos] [--samples=96]

Writes into projects/harlequin/reference/bt2/wear-1051/ (paint_<view>.png lit, flat_<view>.png flat, paint_<view>_mask.png,
paint_<view>_pos.exr, cameras.json), as render_harlequin_m_wear.py does. Mask codes (GROUPS below): stock (1,0,0),
waistcoat (0,1,0), shirt (0,0,1), jabot (1,1,0), belt (1,0,1), trousers (0,1,1), boots (1,1,1); the waistcoat's lining
black. Flat colours: the waistcoat's fronts gold, its back panels (MD pieces behind the body's mid-plane) black, as built.
Saves nothing in the .blend. Every number is [mine].
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OUT = ROOT / "projects/harlequin/reference/bt2/wear-1051"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
TOP = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]
LOW = ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]
BOOTS = ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"]
ALL = TOP + LOW + BOOTS
GROUPS = dict(stock=(1, 0, 0), vest=(0, 1, 0), shirt=(0, 0, 1), jabot=(1, 1, 0), belt=(1, 0, 1), legs=(0, 1, 1), boots=(1, 1, 1))
OBJ_GROUP = dict(HQM_Shirt="shirt", HQM_Collar="stock", HQM_Cravat="jabot", HQM_Belt="belt", HQM_Trousers="legs",
                 HQM_BootShell="boots")
PURPLE, GOLD, BLACK, LEATHER = (0.13, 0.035, 0.34), (0.50, 0.32, 0.07), (0.022, 0.022, 0.025), (0.028, 0.026, 0.026)
# r2 of the flat front: the jabot a dark grey and the pocket welts a darker gold, so the model sees them (on one
# black and one gold it drew a jabot of its own over the shirt and pocket slits 15 mm above the welts)
JABOT, WELT = (0.065, 0.065, 0.07), (0.40, 0.25, 0.055)
OBJ_FLAT = dict(HQM_Shirt=BLACK, HQM_Collar=BLACK, HQM_Cravat=JABOT, HQM_Trousers=PURPLE, HQM_Waistband=BLACK,
                HQM_Belt=LEATHER, HQM_BootShell=LEATHER, HQM_BootStrap=LEATHER, HQM_BootSole=(0.06, 0.03, 0.02))
LIT_OBJS = ("HQM_Shirt", "HQM_Collar", "HQM_Cravat", "HQM_Waistcoat", "HQM_Trousers", "HQM_Waistband", "HQM_Belt",
            "HQM_BootShell", "HQM_BootStrap")
F, B, L_, R_, U_ = (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1)     # toward the camera; +x his left
# name: toward, picture's up, centre (x, y, z m), size (px), px a mm, pieces shown
VIEWS = {
    "torso_front": (F, U_, (0, 0, 1.365), (1024, 1536), 2.0, TOP + LOW),
    "torso_back": (B, U_, (0, 0, 1.365), (1024, 1536), 2.0, TOP + LOW),
    "arm_l_front": (F, U_, (0.46, 0, 1.38), (1536, 1024), 1.6, TOP + LOW),
    "arm_l_back": (B, U_, (0.46, 0, 1.38), (1536, 1024), 1.6, TOP + LOW),
    "arm_r_front": (F, U_, (-0.46, 0, 1.38), (1536, 1024), 1.6, TOP + LOW),
    "arm_r_back": (B, U_, (-0.46, 0, 1.38), (1536, 1024), 1.6, TOP + LOW),
}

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
LIT_DARK = mat("paint_other", (0.10, 0.10, 0.10), 0.5)
FLAT_BODY, FLAT_GOLDM = mat("flat_body", (0.20, 0.20, 0.20), 1, True), mat("flat_gold", (0.62, 0.42, 0.10), 1, True)
MASK = {g: mat("mask_" + g, c, 1, True) for g, c in GROUPS.items()}
MASK_BLACK = mat("mask_black", (0, 0, 0), 1, True)
FLAT = {}


def flat(rgb):
    if rgb not in FLAT:
        FLAT[rgb] = mat("flat_%d" % len(FLAT), rgb, 1, True)
    return FLAT[rgb]


POS = bpy.data.materials.new("pos")
POS.use_nodes = True
_nt = POS.node_tree
_nt.nodes.clear()
_geo, _em, _out = _nt.nodes.new("ShaderNodeNewGeometry"), _nt.nodes.new("ShaderNodeEmission"), _nt.nodes.new("ShaderNodeOutputMaterial")
_nt.links.new(_geo.outputs["Position"], _em.inputs["Color"])
_nt.links.new(_em.outputs[0], _out.inputs["Surface"])

# the waistcoat per face: its lining (MD layer 1), and its back panels (the MD pieces whose outer faces lie behind y = 0)
wco = bpy.data.objects["HQM_Waistcoat"].data
nf = len(wco.polygons)
w_piece, w_layer = np.zeros(nf, np.int32), np.zeros(nf, np.int32)
wco.attributes["HQM_MDPiece"].data.foreach_get("value", w_piece)
wco.attributes["HQM_MDLayer"].data.foreach_get("value", w_layer)
w_cy = np.array([p.center[1] for p in wco.polygons])
w_back = [int(p) for p in np.unique(w_piece) if w_cy[(w_piece == p) & (w_layer == 0)].mean() < 0]
assert len(w_back) in (1, 2), w_back
print("OUT waistcoat back pieces", w_back, flush=True)
ORIG = {nm: bpy.data.objects[nm].data for nm in ALL}


def dress(kind):
    for nm in ALL:
        me = bpy.data.objects[nm].data
        me.materials.clear()
        if nm == "HQM_Waistcoat":
            if kind == "lit":
                ms = [LIT_CLOTH, LIT_CLOTH]
            elif kind == "flat":
                ms = [flat(GOLD), flat(BLACK), flat(WELT)]
            else:
                ms = [MASK["vest"], MASK_BLACK]
            for m_ in ms:
                me.materials.append(m_)
            if kind == "flat":
                idx = np.where(np.isin(w_piece, w_back) | (w_layer == 1), 1, np.where(w_layer == 3, 2, 0))
            elif kind == "_mask":
                idx = np.where(w_layer == 1, 1, 0)
            else:
                idx = np.zeros(nf, np.int32)
            me.polygons.foreach_set("material_index", idx.astype(np.int32))
            continue
        if kind == "lit":
            m_ = LIT_CLOTH if nm in LIT_OBJS else LIT_DARK
        elif kind == "flat":
            m_ = flat(OBJ_FLAT[nm]) if nm in OBJ_FLAT else FLAT_GOLDM
        else:
            m_ = MASK[OBJ_GROUP[nm]] if nm in OBJ_GROUP else MASK_BLACK
        me.materials.append(m_)
        me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    body.data.materials.clear()
    body.data.materials.append(dict(lit=LIT_BODY, flat=FLAT_BODY).get(kind, MASK_BLACK))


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
camfile = OUT / "cameras.json"
cams = json.loads(camfile.read_text(encoding="utf-8"))["views"] if camfile.exists() else {}
for name in OPT.get("views", ",".join(VIEWS)).split(","):
    d_, up_, c_, (w, h), pxmm, shown = VIEWS[name]
    d, up = Vector(d_), Vector(up_)
    right = (-d).cross(up).normalized()
    centre = Vector(c_)
    cam.location = centre + d * 3
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    cd.ortho_scale = max(w, h) / pxmm / 1000
    cd.clip_start, cd.clip_end = 0.1, 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    ld = (d + 0.55 * up - 0.45 * right).normalized()
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    for o in scene.objects:
        o.hide_render = not (o.name in shown or o is body)
    for kind in OPT.get("passes", "lit,flat,_mask,_pos").split(","):
        if kind == "_pos":
            for o in scene.objects:
                if o.type == "MESH":
                    o.data.materials.clear()
                    o.data.materials.append(POS)
                    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        else:
            dress(kind)
        lit = kind == "lit"
        sd.energy = 3.2 if lit else 0.0
        bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1) if lit else (0, 0, 0, 1)
        bg.inputs[1].default_value = 0.55 if lit else 0.0
        scene.cycles.samples = int(OPT.get("samples", 96)) if lit else (16 if kind == "flat" else 4)
        scene.cycles.filter_width = 1.5 if kind in ("lit", "flat") else 0.01
        exr = kind == "_pos"
        scene.render.image_settings.file_format = "OPEN_EXR" if exr else "PNG"
        scene.render.image_settings.color_mode = "RGB"
        if exr:
            scene.render.image_settings.color_depth = "32"
        f = OUT / (f"paint_{name}.png" if lit else f"flat_{name}.png" if kind == "flat" else f"paint_{name}{kind}.{'exr' if exr else 'png'}")
        scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        if not exr:
            tl.strip_png_metadata(f)
    cams[name] = dict(centre=list(c_), right=list(map(float, right)), up=list(map(float, up)), toward=list(map(float, d)),
                      px_per_mm=pxmm, size=[w, h])
    print("OUT view", name, flush=True)
camfile.write_text(json.dumps(dict(views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(sorted(cams)), flush=True)
