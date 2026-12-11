"""Harlequin Outfit, Body Type 2 (HUM_M), 1.0.0.49: renders of the Whitburn frock coat, the trousers and the riding boots
for the image model to paint over (references/painted-textures.md sections 2 and 6), with the cameras, a mask of which
paint group each pixel shows and a position pass, so tools/texture_harlequin_m_painted.py can read the paintings back.
A fork of tools/render_harlequin_m_paint.py (1.0.0.30's shirt, waistcoat and trousers), for the 1.0.0.48 pieces.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_wear.py -- [--views=coat_front,...] [--passes=lit,flat,_mask,_pos] [--samples=96]

Writes into projects/harlequin/reference/bt2/wear-1049/:
  paint_<view>.png        lit: every cloth mid grey (0.22), semi-gloss, on a tan mannequin, one sun from the picture's
                          upper left and a grey sky (section 6: the model paints folds that follow the drape)
  flat_<view>.png         flat: emission only, each garment its own plain colour (purple coat, gold waistcoat and
                          bindings, black shirt, jabot, belt and boots), the body grey, the background black (section 2:
                          the model paints wear)
  paint_<view>_mask.png   the paint group each pixel shows, as an RGB bit code (GROUPS below), everything else black
  paint_<view>_pos.exr    world position per pixel (32-bit), for the read-back's occlusion test
  cameras.json            centre, right, up, toward (m), px a mm, size
The pictures are as Blender renders them, not flipped (mirror-handed against the game): the read-back uses the same
frame. Body regions the suit and boots hide in game are cut away. Saves nothing in the .blend. Every number is [mine].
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
OUT = ROOT / "projects/harlequin/reference/bt2/wear-1049"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
COAT = ["HQM_WBCoat", "HQM_WBShell", "HQM_WBCollar", "HQM_WBJabot"]
LOW = ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]
BOOTS = ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"]
ALL = COAT + LOW + BOOTS
# the paint groups, each an RGB bit code in the mask (texture_harlequin_m_painted.py reads the same table)
GROUPS = {
    "coat": ((1, 0, 0), ("coat_shell", "sleeve", "back_yoke", "collar", "lapel", "shoulder_flap", "cuff", "coat_vent_underlap")),
    "vest": ((0, 1, 0), ("waistcoat",)),
    "shirt": ((0, 0, 1), ("shirt_front", "shirt_collar_band", "stand_collar")),
    "jabot": ((1, 1, 0), ("jabot",)),
    "belt": ((1, 0, 1), ("belt", "belt_loop")),
    "legs": ((0, 1, 1), ()),          # HQM_Trousers
    "boots": ((1, 1, 1), ()),         # HQM_BootShell
}
# the flat pass's colours (emission, linear) by part, roughly the built defaults, so the model sees each material
PURPLE, GOLD, BLACK, LEATHER = (0.13, 0.035, 0.34), (0.50, 0.32, 0.07), (0.022, 0.022, 0.025), (0.028, 0.026, 0.026)
PART_FLAT = dict(coat_shell=PURPLE, sleeve=PURPLE, back_yoke=PURPLE, collar=PURPLE, lapel=PURPLE, shoulder_flap=PURPLE,
                 cuff=PURPLE, coat_vent_underlap=PURPLE, coat_lining=BLACK, waistcoat=GOLD, shirt_front=BLACK,
                 shirt_collar_band=BLACK, stand_collar=BLACK, jabot=BLACK, belt=LEATHER, belt_loop=LEATHER)
OBJ_FLAT = dict(HQM_Trousers=PURPLE, HQM_Waistband=BLACK, HQM_Belt=LEATHER, HQM_BootShell=LEATHER, HQM_BootStrap=LEATHER,
                HQM_BootSole=(0.06, 0.03, 0.02))
F, B, L_, R_, U_, D_ = (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)   # toward the camera; +x his left
# name: toward, picture's up, centre (x, y, z m), size (px), px a mm, pieces shown, [cull: keep only x*sign > 0; no body]
VIEWS = {
    "coat_front": (F, U_, (0, 0, 1.15), (1024, 1536), 1.25, COAT + LOW + BOOTS),
    "coat_back": (B, U_, (0, 0, 1.15), (1024, 1536), 1.25, COAT + LOW + BOOTS),
    "coat_left": (L_, U_, (0, 0, 1.15), (1024, 1536), 1.25, COAT + LOW + BOOTS),
    "coat_right": (R_, U_, (0, 0, 1.15), (1024, 1536), 1.25, COAT + LOW + BOOTS),
    "arm_l_front": (F, U_, (0.46, 0, 1.38), (1536, 1024), 1.6, COAT + LOW),
    "arm_l_back": (B, U_, (0.46, 0, 1.38), (1536, 1024), 1.6, COAT + LOW),
    "arm_r_front": (F, U_, (-0.46, 0, 1.38), (1536, 1024), 1.6, COAT + LOW),
    "arm_r_back": (B, U_, (-0.46, 0, 1.38), (1536, 1024), 1.6, COAT + LOW),
    "arms_top": (U_, B, (0, 0, 1.40), (1536, 1024), 0.80, COAT + LOW),
    "arms_under": (D_, F, (0, 0, 1.40), (1536, 1024), 0.80, COAT + LOW),
    "legs_front": (F, U_, (0, 0, 0.66), (1024, 1536), 1.30, LOW + BOOTS),
    "legs_back": (B, U_, (0, 0, 0.66), (1024, 1536), 1.30, LOW + BOOTS),
    "legs_left": (L_, U_, (0, 0, 0.66), (1024, 1536), 1.30, LOW + BOOTS),
    "legs_right": (R_, U_, (0, 0, 0.66), (1024, 1536), 1.30, LOW + BOOTS),
    "boots_front": (F, U_, (0, 0, 0.15), (1536, 1024), 2.6, LOW + BOOTS),
    "boots_back": (B, U_, (0, 0, 0.15), (1536, 1024), 2.6, LOW + BOOTS),
    "boots_left": (L_, U_, (0, 0, 0.15), (1536, 1024), 2.6, LOW + BOOTS),
    "boots_right": (R_, U_, (0, 0, 0.15), (1536, 1024), 2.6, LOW + BOOTS),
    "boots_inner_l": (R_, U_, (0, 0, 0.15), (1536, 1024), 2.6, LOW + BOOTS, 1),
    "boots_inner_r": (L_, U_, (0, 0, 0.15), (1536, 1024), 2.6, LOW + BOOTS, -1),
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
LIT_DARK = mat("paint_other", (0.10, 0.10, 0.10), 0.5)          # bindings, buttons, buckle, soles: not painted
FLAT_BODY, FLAT_OTHER_GOLD = mat("flat_body", (0.20, 0.20, 0.20), 1, True), mat("flat_gold", (0.62, 0.42, 0.10), 1, True)
MASK = {g: mat("mask_" + g, c, 1, True) for g, (c, _) in GROUPS.items()}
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

part_of = {}                                                       # object: per-face part name (Whitburn pieces)
for nm in COAT:
    o = bpy.data.objects[nm]
    names_ = list(o["part_names"])
    reg = [0] * len(o.data.polygons)
    o.data.attributes["HQM_Region"].data.foreach_get("value", reg)
    part_of[nm] = [names_[r] for r in reg]
group_of_part = {p: g for g, (_, ps) in GROUPS.items() for p in ps}
group_of_obj = dict(HQM_Trousers="legs", HQM_BootShell="boots")
ORIG = {nm: bpy.data.objects[nm].data for nm in ALL}


def dress(kind):
    """kind: lit, flat or _mask: per face where the object holds several parts"""
    for nm in ALL:
        o = bpy.data.objects[nm]
        me = o.data
        me.materials.clear()
        if nm in part_of:
            slots = {}
            idx = []
            for p in part_of[nm]:
                if kind == "lit":
                    m_ = LIT_CLOTH if p in group_of_part else LIT_DARK
                elif kind == "flat":
                    m_ = flat(PART_FLAT[p]) if p in PART_FLAT else FLAT_OTHER_GOLD
                else:
                    m_ = MASK[group_of_part[p]] if p in group_of_part else MASK_BLACK
                if m_.name not in slots:
                    slots[m_.name] = len(slots)
                    me.materials.append(m_)
                idx.append(slots[m_.name])
            me.polygons.foreach_set("material_index", idx)
        else:
            if kind == "lit":
                m_ = LIT_CLOTH if nm in ("HQM_Trousers", "HQM_Waistband", "HQM_BootShell", "HQM_BootStrap") else LIT_DARK
            elif kind == "flat":
                m_ = flat(OBJ_FLAT[nm]) if nm in OBJ_FLAT else FLAT_OTHER_GOLD
            else:
                m_ = MASK[group_of_obj[nm]] if nm in group_of_obj else MASK_BLACK
            me.materials.append(m_)
            me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    body.data.materials.clear()
    body.data.materials.append(dict(lit=LIT_BODY, flat=FLAT_BODY).get(kind, MASK_BLACK))


def cull(sign):
    """Keep only the faces on one side (x * sign > 0) of every shown piece: a temporary copy of each mesh."""
    for nm in ALL:
        o = bpy.data.objects[nm]
        me = ORIG[nm].copy()
        b_ = bmesh.new()
        b_.from_mesh(me)
        bmesh.ops.delete(b_, geom=[f for f in b_.faces if f.calc_center_median()[0] * sign <= 0], context="FACES")
        b_.to_mesh(me)
        b_.free()
        o.data = me


def uncull():
    for nm in ALL:
        bpy.data.objects[nm].data = ORIG[nm]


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
    d_, up_, c_, (w, h), pxmm, shown, *cull_ = VIEWS[name]
    d, up = Vector(d_), Vector(up_)
    right = (-d).cross(up).normalized()                          # the camera looks along -d; right x up = toward the camera
    centre = Vector(c_)
    cam.location = centre + d * 3
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    cd.ortho_scale = max(w, h) / pxmm / 1000
    cd.clip_start, cd.clip_end = 0.1, 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    ld = (d + 0.55 * up - 0.45 * right).normalized()             # the sun from the picture's upper left
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    if cull_:
        cull(cull_[0])
    for o in scene.objects:
        o.hide_render = not (o.name in shown or (o is body and not cull_))
    for kind in OPT.get("passes", "lit,flat,_mask,_pos").split(","):
        if kind == "_pos":                                           # world position per pixel (EXR)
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
        scene.cycles.filter_width = 1.5 if kind in ("lit", "flat") else 0.01      # the mask's pixels one group each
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
    if cull_:
        uncull()
    cams[name] = dict(centre=list(c_), right=list(map(float, right)), up=list(map(float, up)), toward=list(map(float, d)),
                      px_per_mm=pxmm, size=[w, h])
    print("OUT view", name, flush=True)
camfile.write_text(json.dumps(dict(views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(sorted(cams)), flush=True)
