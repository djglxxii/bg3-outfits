"""Tangerine Tide skirt, painted-wear guides (2026-12-14): the renders the image model paints over and the passes the
paintings are read back with (references/painted-textures.md sections 2 and 7). A fork of tools/render_hello_owlie_wear.py.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools\\render_tangerine_tide_wear.py -- --tex=reference/game/workbench/build-tangerine-tide-tex-clothes
      --out=<dir> [--views=skirt_front,skirt_back] [--passes=lit,flat,_mask,_pos]

--tex: where tools/texture_tangerine_tide_clothes.py --wear-prep wrote preview_normal.png, preview_flat.png and
preview_group.png. Per view: paint_<view>.png (lit: the skirt mid grey with its code-drawn relief, the rest plain grey, the
body tan, one soft light from the upper left), flat_<view>.png (emission only, the outfit's colours with every real feature
in its own flat tone, the background black), paint_<view>_mask.png (the skirt's leather red, the rings and tabs blue, the
rest black), paint_<view>_pos.exr, and cameras.json. Saves nothing in the .blend. Numbers [mine].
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
TEX = Path(OPT["tex"]).resolve()
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
ITEM = OPT.get("item", "skirt")      # skirt, tee (the clothes workbench) or boots (tangerine-tide-boots-hq.blend)
F, B, U_ = Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1))
L_, R_ = Vector((1, 0, 0)), Vector((-1, 0, 0))                     # +x her left
CLOTHES = ["TT_Tee", "TT_Skirt", "Study_Briefs", "TT_Rings", "TT_RingTabs"]
if ITEM == "boots":
    JACKET = ["TT_BootUpper"]
    OTHER = ["TT_BootSole", "TT_BootStrap", "TT_BootBuckle", "TT_BootZip", "TT_Leg_Skin"]
    OWN = set(OTHER) - {"TT_Leg_Skin"}            # read their colours from the atlas in the flat and mask passes
    # her LEFT boot only (+x): the right boot's faces clear, as tools/render_hello_owlie_wear_items.py; the right boot's
    # texels read these views mirrored
    VIEWS = {f"boot_{nm}": dict(toward=d, centre=Vector((0.10, 0.02, 0.17)), size=(1024, 1536), right=None, clip=clip,
                                hide_sleeves=False, pxmm=2.9)
             for nm, d, clip in (("front", F, None), ("back", B, None), ("outer", L_, 0.30), ("inner", R_, None))}
else:
    JACKET = ["TT_Skirt"] if ITEM == "skirt" else ["TT_Tee"]
    OTHER = [n_ for n_ in CLOTHES if n_ not in JACKET]
    OWN = set(OTHER)
    if ITEM == "skirt":
        VIEWS = {nm: dict(toward=d, centre=Vector((0, 0.0, 1.02)), size=(1536, 1024), right=None, clip=None, hide_sleeves=False, pxmm=2.4)
                 for nm, d in (("skirt_front", F), ("skirt_back", B))}
    else:
        VIEWS = {nm: dict(toward=d, centre=Vector((0, 0.01, 1.33)), size=(1536, 1024), right=None, clip=None, hide_sleeves=False, pxmm=2.4)
                 for nm, d in (("tee_front", F), ("tee_back", B))}
ALL = JACKET + OTHER
HALF = ITEM == "boots"

PXMM = 2.4
CAM_DIST = 3.0


def emit_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    return m


def lit_mat(name, rgb, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def image_node(nt, path, colour, closest=False):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path))
    node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    node.interpolation = "Closest" if closest else "Linear"
    return node


def transparent_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tr, out = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], out.inputs["Surface"])
    return m


# the jacket, lit: mid grey with the code-drawn relief
JL = lit_mat("wear_skirt_lit", (0.22, 0.22, 0.23), 0.55)
_n = image_node(JL.node_tree, TEX / "preview_normal.png", False)
_nm = JL.node_tree.nodes.new("ShaderNodeNormalMap")
# the stitching and seams a little stronger in this guide so the model sees them; the read-back is a ratio to it
_nm.inputs["Strength"].default_value = float(OPT.get("nstrength", 2.0))
JL.node_tree.links.new(_n.outputs["Color"], _nm.inputs["Color"])
JL.node_tree.links.new(_nm.outputs["Normal"], next(x for x in JL.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Normal"])
# the jacket, flat and mask: emission from the prepared atlases
JF, JM = emit_mat("wear_skirt_flat", (0, 0, 0)), emit_mat("wear_skirt_mask", (0, 0, 0))
for m_, f_, col, cl in ((JF, "preview_flat.png", True, False), (JM, "preview_group.png", False, True)):
    b_ = next(x for x in m_.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    im_ = image_node(m_.node_tree, TEX / f_, col, cl)
    m_.node_tree.links.new(im_.outputs["Color"], b_.inputs["Emission Color"])
# the pleats marked faintly in the flat render, by how far each surface turns from the camera: with no mark the model drew
# its own pleat lines where there are none (2026-12-14, the first flat paintings). The read-back is a ratio to this render.
_nt = JF.node_tree
_b = next(x for x in _nt.nodes if x.type == "BSDF_PRINCIPLED")
_im = next(x for x in _nt.nodes if x.type == "TEX_IMAGE")
_lw, _mul = _nt.nodes.new("ShaderNodeLayerWeight"), _nt.nodes.new("ShaderNodeMix")
_mul.data_type, _mul.blend_type = "RGBA", "MULTIPLY"
_mul.inputs["Factor"].default_value = 1.0
_ramp = _nt.nodes.new("ShaderNodeMapRange")
_ramp.inputs["To Min"].default_value, _ramp.inputs["To Max"].default_value = 1.0, float(OPT.get("pleat-mark", 0.55))
_nt.links.new(_lw.outputs["Facing"], _ramp.inputs["Value"])
_nt.links.new(_im.outputs["Color"], _mul.inputs["A"])
_nt.links.new(_ramp.outputs["Result"], _mul.inputs["B"])
_nt.links.new(_mul.outputs["Result"], _b.inputs["Emission Color"])
OTHER_LIT, BODY_LIT = lit_mat("wear_other_lit", (0.22, 0.22, 0.23), 0.55), lit_mat("wear_body_lit", (0.50, 0.34, 0.25), 0.7)
GREY_FLAT, BLACK = emit_mat("wear_grey_flat", (0.30, 0.30, 0.31)), emit_mat("wear_black", (0, 0, 0))
POS = bpy.data.materials.new("wear_pos")
POS.use_nodes = True
_nt = POS.node_tree
_nt.nodes.clear()
_geo, _em, _out = _nt.nodes.new("ShaderNodeNewGeometry"), _nt.nodes.new("ShaderNodeEmission"), _nt.nodes.new("ShaderNodeOutputMaterial")
_nt.links.new(_geo.outputs["Position"], _em.inputs["Color"])
_nt.links.new(_em.outputs[0], _out.inputs["Surface"])
CLEAR = transparent_mat("wear_clear")
PASS_MATS = dict(lit=(JL, OTHER_LIT, BODY_LIT), flat=(JF, GREY_FLAT, GREY_FLAT), _mask=(JM, BLACK, BLACK), _pos=(POS, POS, POS))


def dress(kind, hide_sleeves):
    jm, om, bm = PASS_MATS[kind]
    for nm in ALL:
        me = bpy.data.objects[nm].data
        me.materials.clear()
        # the rings and tabs read their own colours from the atlas in the flat and mask passes
        own = nm in JACKET or (kind in ("flat", "_mask") and nm in OWN)
        me.materials.append(jm if own else om)
        me.materials.append(CLEAR)
        hide = np.zeros(len(me.polygons), bool)
        if HALF:
            c = np.zeros(len(me.polygons) * 3)
            me.polygons.foreach_get("center", c)
            hide = c.reshape(-1, 3)[:, 0] < 0
        me.polygons.foreach_set("material_index", hide.astype(np.int32))
    body.data.materials.clear()
    body.data.materials.append(bm)
    if HALF:
        body.data.materials.append(CLEAR)
        c = np.zeros(len(body.data.polygons) * 3)
        body.data.polygons.foreach_get("center", c)
        c = c.reshape(-1, 3)
        body.data.polygons.foreach_set("material_index", ((c[:, 0] < 0) & (c[:, 2] < 0.62)).astype(np.int32))


scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
scene.cycles.transparent_max_bounces = 64      # the hidden right boot is many clear layers deep
scene.cycles.seed = 7
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
world = bpy.data.worlds.new("wear_world")
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
scene.world = world
sd = bpy.data.lights.new("wear_sun", "SUN")
sd.angle = math.radians(4)
sun = bpy.data.objects.new("wear_sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("wear_cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("wear_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
for o in scene.objects:
    o.hide_render = not (o.name in ALL or o is body)
camfile = OUT / "cameras.json"
cams = json.loads(camfile.read_text(encoding="utf-8"))["views"] if camfile.exists() else {}
for name in OPT.get("views", ",".join(VIEWS)).split(","):
    v = VIEWS[name]
    d, (w, h), clip = v["toward"], v["size"], v["clip"]
    if v["right"] is None:
        up = U_.copy()
        right = (-d).cross(up).normalized()
    else:
        right = v["right"].normalized()
        up = d.cross(right).normalized()
    centre = v["centre"]
    cam.location = centre + d * CAM_DIST
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    PXMM = v["pxmm"]
    cd.ortho_scale = max(w, h) / PXMM / 1000
    cd.clip_start, cd.clip_end = (CAM_DIST - clip if clip is not None else 0.1), 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    ld = (d + 0.55 * up - 0.45 * right).normalized()
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    for kind in OPT.get("passes", "lit,flat,_mask,_pos").split(","):
        dress(kind, v["hide_sleeves"])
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
        f = OUT / {"lit": f"paint_{name}.png", "flat": f"flat_{name}.png"}.get(kind, f"paint_{name}{kind}.{'exr' if exr else 'png'}")
        scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        if not exr:
            tl.strip_png_metadata(f)
    cams[name] = dict(centre=list(centre), right=list(map(float, right)), up=list(map(float, up)), toward=list(map(float, d)),
                      px_per_mm=PXMM, size=[w, h], clip=clip)
    print("OUT view", name, flush=True)
camfile.write_text(json.dumps(dict(views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(sorted(cams)), flush=True)
