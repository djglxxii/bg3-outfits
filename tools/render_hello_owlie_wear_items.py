"""Hello Owlie shorts, crop top and boots, painted-wear trial (2026-12-11): the renders the image model paints over and
the passes the paintings are read back with (references/painted-textures.md sections 2 and 6; a fork of
tools/render_hello_owlie_wear.py, the jacket's, for the other two items).

  blender.cmd --background reference/game/workbench/hello-owlie-mdtest.blend --python-exit-code 1
      --python tools/render_hello_owlie_wear_items.py -- --tex-top=<dir> --tex-boots=<dir> --out=<dir>
      [--views=shorts_front,...] [--passes=lit,flat,_mask,_pos] [--samples=96] [--nstrength=3]

--tex-top / --tex-boots: the folders tools/texture_hello_owlie.py --item=top|boots --wear-prep --cache=<dir> wrote
(preview_normal.png, preview_flat.png, preview_group.png). Per view, as the jacket's: paint_<view>.png (lit: the items
mid grey 0.22 with their code-drawn relief, the body tan, one soft light from the upper left), flat_<view>.png
(emission: the items in the outfit's colours with every real feature in its own flat tone, the body grey, the
background black), paint_<view>_mask.png (the wear groups in flat colours, the rest black), paint_<view>_pos.exr (world
position, 32-bit) and cameras.json. The jacket is left out (hidden) so the shorts and the top are open.
Views: shorts_front/back/left/right (hip to hem, the garters' tops; side views clip 0.25 m beyond the mid-plane so the
hand is not in front of the hip), top_front/back, boot_front/back/outer/inner (her LEFT boot only: the right boot's faces
(centre x < 0) and the body's right shin are made transparent; the fringe's cards are left out everywhere; the boots are exact mirrors, so the read-back mirrors the right boot's texels onto
these views). Not flipped: read back in the camera's own frame. Saves nothing in the .blend. Numbers [mine].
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
TEXD = dict(top=Path(OPT["tex-top"]).resolve(), boots=Path(OPT["tex-boots"]).resolve())
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
ITEMS = dict(top=[o.name for o in bpy.data.collections["HO_Top"].objects if o.type == "MESH"],
             boots=[o.name for o in bpy.data.collections["HO_Boots"].objects if o.type == "MESH"])
ALL = ITEMS["top"] + ITEMS["boots"]
ITEM_OF = {nm: it for it, l_ in ITEMS.items() for nm in l_}

F, B, L_, R_, U_ = Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))   # toward the camera; +x her left
VIEWS = {}
for nm, d, clip in (("front", F, None), ("back", B, None), ("left", L_, 0.25), ("right", R_, 0.25)):
    VIEWS["shorts_" + nm] = dict(toward=d, centre=Vector((0, 0.0, 0.978)), size=(1536, 1024), pxmm=2.2, clip=clip, boot=False)
for nm, d in (("front", F), ("back", B)):
    VIEWS["top_" + nm] = dict(toward=d, centre=Vector((0, 0.03, 1.405)), size=(1024, 1024), pxmm=2.8, clip=None, boot=False)
# her left boot (+x): the ankle joint is at x 0.099
for nm, d, clip in (("front", F, None), ("back", B, None), ("outer", L_, 0.30), ("inner", R_, None)):
    VIEWS["boot_" + nm] = dict(toward=d, centre=Vector((0.10, 0.02, 0.205)), size=(1024, 1536), pxmm=2.9, clip=clip, boot=True)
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


ITEM_MATS = {}
for it, tex in TEXD.items():
    # lit: mid grey with the code-drawn relief, exaggerated (the jacket's lesson: at strength 1 the model does not see a
    # 0.2-0.3 mm stitch groove, and paints its own); only the guide render, the read-back is a ratio to it
    lm = lit_mat(f"wear_{it}_lit", (0.22, 0.22, 0.23), 0.55)
    n_ = image_node(lm.node_tree, tex / "preview_normal.png", False)
    nm_ = lm.node_tree.nodes.new("ShaderNodeNormalMap")
    nm_.inputs["Strength"].default_value = float(OPT.get("nstrength", 3.0))
    lm.node_tree.links.new(n_.outputs["Color"], nm_.inputs["Color"])
    lm.node_tree.links.new(nm_.outputs["Normal"], next(x for x in lm.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Normal"])
    fm, mm_ = emit_mat(f"wear_{it}_flat", (0, 0, 0)), emit_mat(f"wear_{it}_mask", (0, 0, 0))
    for m_, f_, col, cl in ((fm, "preview_flat.png", True, False), (mm_, "preview_group.png", False, True)):
        b_ = next(x for x in m_.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        im_ = image_node(m_.node_tree, tex / f_, col, cl)
        m_.node_tree.links.new(im_.outputs["Color"], b_.inputs["Emission Color"])
    ITEM_MATS[it] = dict(lit=lm, flat=fm, _mask=mm_)
BODY_LIT = lit_mat("wear_body_lit", (0.50, 0.34, 0.25), 0.7)
GREY_FLAT, BLACK = emit_mat("wear_grey_flat", (0.30, 0.30, 0.31)), emit_mat("wear_black", (0, 0, 0))
POS = bpy.data.materials.new("wear_pos")
POS.use_nodes = True
_nt = POS.node_tree
_nt.nodes.clear()
_geo, _em, _out = _nt.nodes.new("ShaderNodeNewGeometry"), _nt.nodes.new("ShaderNodeEmission"), _nt.nodes.new("ShaderNodeOutputMaterial")
_nt.links.new(_geo.outputs["Position"], _em.inputs["Color"])
_nt.links.new(_em.outputs[0], _out.inputs["Surface"])
CLEAR = transparent_mat("wear_clear")
BODY_MAT = dict(lit=BODY_LIT, flat=GREY_FLAT, _mask=BLACK, _pos=POS)


def centres(o):
    c = np.empty(len(o.data.polygons) * 3)
    o.data.polygons.foreach_get("center", c)
    c = c.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]
    return c


CENT = {nm: centres(bpy.data.objects[nm]) for nm in ALL + [body.name]}


# (the cuff's inside face, seen from the inner side, shows the fur shells' layered rims: that is the mesh, not this split)
# the fringe's and rip threads' cards are alpha-cut; solid here they read as a cuff below the hem, so they are left out
# of every pass (they take no wear)
HIDDEN = {"HO_Fringe", "HO_RipThreads"}


def dress(kind, boot):
    """boot: the right boot and the body's right shin and foot made transparent."""
    for nm in ALL + [body.name]:
        me = bpy.data.objects[nm].data
        me.materials.clear()
        me.materials.append(BODY_MAT[kind] if nm == body.name else (POS if kind == "_pos" else ITEM_MATS[ITEM_OF[nm]][kind]))
        me.materials.append(CLEAR)
        c = CENT[nm]
        hide = np.full(len(c), nm in HIDDEN)
        if boot:
            hide |= ((c[:, 0] < 0) & (c[:, 2] < 0.62)) if nm == body.name else (c[:, 0] < 0)
        me.polygons.foreach_set("material_index", hide.astype(np.int32))


scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = False
scene.cycles.seed = 7
scene.cycles.transparent_max_bounces = 128                       # the hidden right boot is many layers deep (fur shells)
scene.cycles.max_bounces = max(scene.cycles.max_bounces, 12)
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
    d, (w, h), clip, pxmm = v["toward"], v["size"], v["clip"], v["pxmm"]
    up = U_.copy()
    right = (-d).cross(up).normalized()
    centre = v["centre"]
    cam.location = centre + d * CAM_DIST
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    cd.ortho_scale = max(w, h) / pxmm / 1000
    cd.clip_start, cd.clip_end = (CAM_DIST - clip if clip is not None else 0.1), 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    ld = (d + 0.55 * up - 0.45 * right).normalized()
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    for kind in OPT.get("passes", "lit,flat,_mask,_pos").split(","):
        dress(kind, v["boot"])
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
                      px_per_mm=pxmm, size=[w, h], clip=clip)
    print("OUT view", name, flush=True)
camfile.write_text(json.dumps(dict(views=cams), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(sorted(cams)), flush=True)
