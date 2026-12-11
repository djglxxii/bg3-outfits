"""Hello Owlie shorts, crop top and boots, painted-wear trial (2026-12-11): with-and-without renders (a fork of
tools/render_hello_owlie_wear_compare.py, the jacket's, for the other two items and either body).

  blender.cmd --background <workbench.blend> --python-exit-code 1 --python tools/render_hello_owlie_wear_items_compare.py --
      --sets=current=<top dir>+<boots dir>,trial=<top dir>+<boots dir> --out=<dir> [--shots=shorts_front,...] [--rake=...]
      [--samples=128] [--prefix=]

Each set folder holds tools/texture_hello_owlie.py's review previews (preview_albedo/normal/pm.png); the albedo's alpha
cuts the fringe's and the fur shells' cards. The jacket is hidden. Shots are placed from the workbench's own bounding
boxes (the shorts, the top, her left boot), so the same shots work on Body Type 1 and 2. Lit as the jacket's: Cycles,
Standard view, no denoiser, a sun 30 degrees to one side and 35 up, an even grey sky; flipped left to right (the workbench
is mirror-handed). Raking tiles: glossy mid grey (roughness 0.3) with the set's normal map and no colour, one sun 17
degrees off the surface from above, a dim world. Writes <out>/<prefix><set>_<shot>.png and <prefix><set>_rake_<tile>.png.
Saves nothing in the .blend. Numbers [mine].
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
SETS = {k: v.split("+") for k, v in (s.split("=", 1) for s in OPT["sets"].split(","))}   # "+": cmd /c reads "|" as a pipe
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
PREFIX = OPT.get("prefix", "")
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
TOP = [o for o in bpy.data.collections["HO_Top"].objects if o.type == "MESH"]
BOOTS = [o for o in bpy.data.collections["HO_Boots"].objects if o.type == "MESH"]
U_ = Vector((0, 0, 1))


def bbox(objs, side=None):
    co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in objs])
    if side is not None:
        co = co[np.sign(co[:, 0]) == side]
    return co.min(0), co.max(0)


slo, shi = bbox([bpy.data.objects["HO_Cutoffs"]])
tlo, thi = bbox([bpy.data.objects["HO_CropTop"]])
blo, bhi = bbox([bpy.data.objects["HO_BootUpper"]], 1)
zs, zt = 0.5 * (slo[2] + shi[2]), 0.5 * (tlo[2] + thi[2])
bx, by = 0.5 * (blo[0] + bhi[0]), 0.5 * (blo[1] + bhi[1])
F, Bk = Vector((0, 1, 0)), Vector((0, -1, 0))
q40 = Vector((math.sin(math.radians(40)), math.cos(math.radians(40)), 0))
q50 = Vector((math.sin(math.radians(50)), math.cos(math.radians(50)), 0))
# name: toward the camera, centre, width, height (m), px a mm
SHOTS = {
    "shorts_front": (F, Vector((0, 0, zs - 0.02)), 0.52, 0.36, 2.4),
    "shorts_back": (Bk, Vector((0, 0, zs - 0.02)), 0.52, 0.36, 2.4),
    "shorts_q": (q40, Vector((0.03, 0, zs - 0.02)), 0.52, 0.36, 2.4),
    "top_front": (F, Vector((0, 0.03, zt)), 0.40, 0.34, 2.4),
    "top_back": (Bk, Vector((0, 0.03, zt)), 0.40, 0.34, 2.4),
    "boot_q": (q50, Vector((bx, by, 0.21)), 0.36, 0.48, 2.4),
    "boot_side": (Vector((1, 0, 0)), Vector((bx, by, 0.21)), 0.40, 0.48, 2.4),
    # close-ups at 6 px a mm
    "hip": (F, Vector((0.055, 0, slo[2] + 0.05)), 0.16, 0.12, 6.0),          # whiskers at her left hip crease, the crotch
    "crotch": (F, Vector((0.0, 0, slo[2] + 0.06)), 0.16, 0.12, 6.0),
    "seat": (Bk, Vector((0.06, 0, slo[2] + 0.06)), 0.18, 0.12, 6.0),
    "underbust": (F, Vector((0.06, 0, tlo[2] + 0.07)), 0.18, 0.12, 6.0),
    "buckle": (F, Vector((0.0, 0, shi[2] - 0.045)), 0.18, 0.10, 6.0),
    "boot_ankle": (q50, Vector((bx, by, 0.27)), 0.16, 0.14, 6.0),
    "boot_toe": (Vector((math.sin(math.radians(25)), math.cos(math.radians(25)), 0.35)).normalized(), Vector((bx, bhi[1] - 0.06, 0.08)), 0.16, 0.12, 6.0),
    # play distance: the whole figure about a third of the frame's height
    "far": (Vector((math.sin(math.radians(30)), math.cos(math.radians(30)), 0)), Vector((0, 0, 0.9)), 6.8, 5.1, 0.2176),
}
RAKE = {"shorts_front": (F, (0.07, zs + 0.01)), "shorts_seat": (Bk, (0.07, slo[2] + 0.05)), "boot_ankle": (q50, None)}


def outer_point(objs, x, z, toward, y=None):
    best, bd = None, -1e9
    for o in objs:
        M = o.matrix_world
        for v in o.data.vertices:
            p = M @ v.co
            if abs(p.x - x) < 0.012 and abs(p.z - z) < 0.012 and p.dot(toward) > bd:
                best, bd = p, p.dot(toward)
    return best


def image(nt, path, colour):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path), check_existing=False)
    node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    node.image.alpha_mode = "CHANNEL_PACKED"
    return node


def textured(d, name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    alb, nor, pm = image(nt, d / "preview_albedo.png", True), image(nt, d / "preview_normal.png", False), image(nt, d / "preview_pm.png", False)
    nt.links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    cut = nt.nodes.new("ShaderNodeMath")                           # the cards' alpha test at 0.5, as the game's AlphaTest
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(alb.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    return m


def glossy(d, name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.22, 0.22, 0.23, 1)
    bsdf.inputs["Roughness"].default_value = 0.3
    nor = image(nt, d / "preview_normal.png", False)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


mb = bpy.data.materials.new("cmp_body")
mb.use_nodes = True
b_ = next(x for x in mb.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
b_.inputs["Base Color"].default_value = (0.42, 0.42, 0.43, 1)
b_.inputs["Roughness"].default_value = 0.7
body.data.materials.clear()
body.data.materials.append(mb)
for o in scene.objects:
    o.hide_render = not (o in TOP or o in BOOTS or o is body)
scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.samples = int(OPT.get("samples", 128))
scene.cycles.use_denoising = False
scene.cycles.seed = 3
scene.cycles.transparent_max_bounces = 64
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
world = bpy.data.worlds.new("cmp_world")
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
scene.world = world
sd = bpy.data.lights.new("cmp_sun", "SUN")
sd.angle = math.radians(4)
sun = bpy.data.objects.new("cmp_sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("cmp_cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("cmp_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
CAMS = {}


def frame(d, centre, w, h, pxmm):
    d = d.normalized()
    right = (-d).cross(U_).normalized()
    up = d.cross(right).normalized()
    cam.location = centre + d * 3.0
    cam.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    cd.ortho_scale = max(w, h)
    cd.clip_start, cd.clip_end = 0.1, 10
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = int(w * 1000 * pxmm), int(h * 1000 * pxmm), 100
    return right, up


def shoot(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(img.size[1], img.size[0], 4)[:, ::-1]
    img.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    img.save()
    bpy.data.images.remove(img)
    tl.strip_png_metadata(path)
    print("OUT", path, flush=True)


def assign(objs, m):
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))


for set_name, (dtop, dboots) in SETS.items():
    dtop, dboots = Path(dtop).resolve(), Path(dboots).resolve()
    assign(TOP, textured(dtop, "cmp_top"))
    assign(BOOTS, textured(dboots, "cmp_boots"))
    sd.energy = 3.2
    bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
    bg.inputs[1].default_value = 0.55
    for name in [s for s in OPT.get("shots", ",".join(SHOTS)).split(",") if s]:
        d, c, w, h, pxmm = SHOTS[name]
        right, up = frame(d, c, w, h, pxmm)
        ld = (d.normalized() * math.cos(math.radians(30)) + right * math.sin(math.radians(30)))
        ld = (ld * math.cos(math.radians(35)) + U_ * math.sin(math.radians(35))).normalized()
        sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
        shoot(OUT / f"{PREFIX}{set_name}_{name}.png")
    assign(TOP, glossy(dtop, "cmp_top_rake"))
    assign(BOOTS, glossy(dboots, "cmp_boots_rake"))
    body.hide_render = True
    sd.energy = 4.0
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 0.03
    for tile in [s for s in OPT.get("rake", ",".join(RAKE)).split(",") if s]:
        d, xz = RAKE[tile]
        if xz is None:
            c = outer_point([bpy.data.objects["HO_BootUpper"]], bx + 0.03, 0.27, d)
        else:
            c = outer_point([bpy.data.objects["HO_Cutoffs"]], xz[0], xz[1], d)
        right, up = frame(d, c, 0.16, 0.16, 1024 / 160)
        CAMS[f"rake_{tile}"] = dict(centre=list(c), right=list(right), up=list(up), toward=list(d.normalized()), size_m=0.16, px=1024,
                                    saved_flipped_left_right=True)
        ld = (math.sin(math.radians(17)) * d.normalized() + math.cos(math.radians(17)) * up).normalized()
        sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
        shoot(OUT / f"{PREFIX}{set_name}_rake_{tile}.png")
    body.hide_render = False
(OUT / f"{PREFIX}cameras.json").write_text(json.dumps(dict(views=CAMS), indent=1), encoding="utf-8")
