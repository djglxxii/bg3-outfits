"""Hello Owlie jacket, painted-wear trial (2026-12-11): the renders the image model paints over, and the passes the
paintings are read back with (references/painted-textures.md sections 2 and 6; a fork of
tools/render_harlequin_bt1_wear.py for the Hello Owlie workbench).

  blender.cmd --background reference/game/workbench/hello-owlie-mdtest.blend --python-exit-code 1
      --python tools/render_hello_owlie_wear.py -- --tex=<dir> --out=<dir> [--views=torso_front,...]
      [--passes=lit,flat,_mask,_pos] [--samples=96]

--tex: the folder tools/texture_hello_owlie.py --item=jacket --wear-prep --cache=<dir> wrote (preview_normal.png,
preview_flat.png, preview_group.png). Per view: paint_<view>.png (lit: the jacket mid grey 0.22 with its code-drawn
relief from preview_normal, the other clothes plain grey, the body tan, one soft light from the upper left),
flat_<view>.png (emission only: the jacket in the outfit's colours with every real feature in its own flat tone, the
rest grey, the background black), paint_<view>_mask.png (the groups: fleece red, white panels green, rib blue, the rest
black) and paint_<view>_pos.exr (world position, 32-bit), and cameras.json. Torso views look along the axes; the arm
views look across each arm (its shoulder-to-wrist line left to right), from the front and from the back. The torso's
side views leave out the sleeves (made transparent) and clip at 0.20 m beyond the body's mid-plane, so the arm does not
hide the jacket's side. Not flipped: read back in the camera's own frame. Saves nothing in the .blend. Numbers [mine].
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
JACKET = [o.name for o in bpy.data.collections["HO_Jacket"].objects]
OTHER = [o.name for o in bpy.data.collections["HO_Top"].objects] + [o.name for o in bpy.data.collections["HO_Boots"].objects]
ALL = JACKET + OTHER
rig = bpy.data.objects["Armature"]
J = lambda b: Vector(rig.matrix_world @ rig.data.bones[b].head_local)     # noqa: E731
jk = bpy.data.objects["HO_Jacket"]
md_names = json.loads(jk["md_pieces"])
SLEEVE_PIECES = [i for i, nm in enumerate(md_names) if nm.startswith(("Sleeve", "Cuff"))]
mdp = np.zeros(len(jk.data.polygons), np.int64)
jk.data.attributes["HO_MDPiece"].data.foreach_get("value", mdp)
is_sleeve_face = np.isin(mdp, SLEEVE_PIECES)

F, B, L_, R_, U_ = Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))   # toward the camera; +x her left
VIEWS = {}
for nm, d in (("torso_front", F), ("torso_back", B)):
    VIEWS[nm] = dict(toward=d, centre=Vector((0, 0.02, 1.39)), size=(1024, 1536), right=None, clip=None, hide_sleeves=False)
for nm, d in (("torso_left", L_), ("torso_right", R_)):
    VIEWS[nm] = dict(toward=d, centre=Vector((0, 0.03, 1.39)), size=(1024, 1536), right=None, clip=0.20, hide_sleeves=True)
for s, side in (("l", "_L"), ("r", "_R")):
    sh, wr = J("Shoulder" + side), J("Wrist" + side)
    A = (wr - sh).normalized()
    mid = sh + (wr - sh) * 0.55
    up0 = (U_ - A * U_.dot(A)).normalized()                       # the arm's top side, square to it
    for face, base in (("front", F), ("back", B)):
        # tilted 35 degrees up toward the arm's top: the sleeve's white panel runs along the top of the arm and is
        # edge-on in a level view (first renders, 2026-12-11)
        d = (base - A * base.dot(A)).normalized()
        d = (math.cos(math.radians(35)) * d + math.sin(math.radians(35)) * up0).normalized()
        right = -A
        if d.cross(right).z < 0:                                   # keep the picture's up roughly up
            right = A
        VIEWS[f"arm_{s}_{face}"] = dict(toward=d, centre=mid, size=(1536, 1024), right=right, clip=None, hide_sleeves=False)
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
JL = lit_mat("wear_jacket_lit", (0.22, 0.22, 0.23), 0.55)
_n = image_node(JL.node_tree, TEX / "preview_normal.png", False)
_nm = JL.node_tree.nodes.new("ShaderNodeNormalMap")
# the quilting is 0.9 mm deep over 48 mm: at strength 1 it barely shows to the eye, and the model must see it to make its
# puckers follow it. Only this guide render is exaggerated; the read-back is a ratio to it.
_nm.inputs["Strength"].default_value = float(OPT.get("nstrength", 4.0))
JL.node_tree.links.new(_n.outputs["Color"], _nm.inputs["Color"])
JL.node_tree.links.new(_nm.outputs["Normal"], next(x for x in JL.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Normal"])
# the jacket, flat and mask: emission from the prepared atlases
JF, JM = emit_mat("wear_jacket_flat", (0, 0, 0)), emit_mat("wear_jacket_mask", (0, 0, 0))
for m_, f_, col, cl in ((JF, "preview_flat.png", True, False), (JM, "preview_group.png", False, True)):
    b_ = next(x for x in m_.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    im_ = image_node(m_.node_tree, TEX / f_, col, cl)
    m_.node_tree.links.new(im_.outputs["Color"], b_.inputs["Emission Color"])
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
        me.materials.append(jm if nm in JACKET else om)
        idx = np.zeros(len(me.polygons), np.int32)
        if nm == "HO_Jacket":
            me.materials.append(CLEAR)
            if hide_sleeves:
                idx = is_sleeve_face.astype(np.int32)
        me.polygons.foreach_set("material_index", idx)
    body.data.materials.clear()
    body.data.materials.append(bm)


scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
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
