"""Hello Owlie jacket, painted-wear trial (2026-12-11): with-and-without renders. The same shots with two sets of
review previews (tools/texture_hello_owlie.py's preview_albedo/normal/pm.png), and raking-light glossy close-ups that
carry each set's normal map (rakelib's tiles use a texture-less override, so they cannot show a map change).

  blender.cmd --background <workbench.blend> --python-exit-code 1 --python tools/render_hello_owlie_wear_compare.py --
      --sets=current=<dir>,trial=<dir> --out=<dir> [--shots=front,back,side,arm] [--rake=sleeve,panel] [--samples=128]

Shots: the jacket and the body only (the top's previews are not current on every workbench), Cycles, Standard view,
no denoiser, a sun 30 degrees to one side and 35 up with an even grey sky (as tools/render_hello_owlie_textured.py),
flipped left to right as the workbench is mirror-handed. Raking tiles: 0.24 m square, glossy mid grey (roughness 0.3)
with the set's normal map and no colour, one sun 17 degrees off the surface plane from above (rakelib's numbers), a dim
world. Writes <out>/<set>_<shot>.png and <out>/<set>_rake_<tile>.png. Saves nothing in the .blend. Numbers [mine].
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
SETS = dict(s.split("=", 1) for s in OPT["sets"].split(","))
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
JACKET = [o for o in bpy.data.collections["HO_Jacket"].objects]
rig = bpy.data.objects["Armature"]
J = lambda b: Vector(rig.matrix_world @ rig.data.bones[b].head_local)     # noqa: E731
U_ = Vector((0, 0, 1))
sh, el, wr = J("Shoulder_L"), J("Elbow_L"), J("Wrist_L")
A = (wr - sh).normalized()
up0 = (U_ - A * U_.dot(A)).normalized()
F = Vector((0, 1, 0))
d_arm = (F - A * F.dot(A)).normalized()
d_arm = (math.cos(math.radians(35)) * d_arm + math.sin(math.radians(35)) * up0).normalized()
zc = 0.5 * (max((o.matrix_world @ Vector(c)).z for o in JACKET for c in o.bound_box) + min((o.matrix_world @ Vector(c)).z for o in JACKET for c in o.bound_box))
# name: toward the camera, centre, width, height (m), px a mm, camera right (None: level)
SHOTS = {"front": (F, Vector((0, 0, zc)), 0.74, 0.56, 2.0, None),
         "back": (Vector((0, -1, 0)), Vector((0, 0, zc)), 0.74, 0.56, 2.0, None),
         "side": (Vector((math.sin(math.radians(40)), math.cos(math.radians(40)), 0)), Vector((0.03, 0, zc)), 0.74, 0.56, 2.0, None),
         "arm": (d_arm, el + (sh - el) * 0.1, 0.40, 0.24, 3.2, -A),
         "elbow": (d_arm, el, 0.30, 0.20, 3.2, -A),
         # play distance: the whole figure about a third of the frame's height
         "far": (Vector((math.sin(math.radians(30)), math.cos(math.radians(30)), 0)), Vector((0, 0, 0.9)), 6.8, 5.1, 0.2176, None)}


def jacket_point(x, z, toward):
    """the jacket's outermost vertex (toward the camera) near world (x, z)"""
    best, bd = None, -1e9
    for o in JACKET:
        M = o.matrix_world
        for v in o.data.vertices:
            p = M @ v.co
            if abs(p.x - x) < 0.01 and abs(p.z - z) < 0.01 and p.dot(toward) > bd:
                best, bd = p, p.dot(toward)
    return best


# her other arm (the "_R" bones), for the mirror spot
sh_r, el_r, wr_r = J("Shoulder_R"), J("Elbow_R"), J("Wrist_R")
A_r = (wr_r - sh_r).normalized()
up_r = (U_ - A_r * U_.dot(A_r)).normalized()
d_arm_r = (F - A_r * F.dot(A_r)).normalized()
d_arm_r = (math.cos(math.radians(35)) * d_arm_r + math.sin(math.radians(35)) * up_r).normalized()
SHOTS["elbow_r"] = (d_arm_r, el_r, 0.30, 0.20, 3.2, A_r)
# the top of each shoulder beside the collar, from her side and above (the 1.0.0.33 speck, 2026-12-11)
SHOTS["neck_r"] = (Vector((-1, 0.1, 0.6)).normalized(), Vector((-0.09, 0.0, 1.45)), 0.16, 0.12, 8.0, None)
SHOTS["neck_l"] = (Vector((1, 0.1, 0.6)).normalized(), Vector((0.09, 0.0, 1.45)), 0.16, 0.12, 8.0, None)
RAKE = {"sleeve": (d_arm, el, -A), "sleeve_r": (d_arm_r, el_r, A_r), "panel": (F, None, None)}
CAMS = {}


def image(nt, path, colour):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path), check_existing=False)
    node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    node.image.alpha_mode = "CHANNEL_PACKED"
    return node


def textured(d):
    m = bpy.data.materials.new("cmp_tex")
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
    # one-sided, as the jacket's game shader: back faces transparent
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    keep = nt.nodes.new("ShaderNodeMath")
    keep.operation = "LESS_THAN"
    keep.inputs[1].default_value = 0.5
    nt.links.new(geo.outputs["Backfacing"], keep.inputs[0])
    nt.links.new(keep.outputs[0], bsdf.inputs["Alpha"])
    return m


def glossy(d):
    m = bpy.data.materials.new("cmp_rake")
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
    o.hide_render = not (o in JACKET or o is body)
scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.samples = int(OPT.get("samples", 128))
scene.cycles.use_denoising = False
scene.cycles.seed = 3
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


def frame(d, centre, w, h, pxmm, right):
    d = d.normalized()
    if right is None:
        right = (-d).cross(U_).normalized()
    right = right.normalized()
    up = d.cross(right).normalized()
    if up.z < 0:
        right, up = -right, -up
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


for set_name, folder in SETS.items():
    folder = Path(folder).resolve()
    if set_name == "clay":            # no maps at all: what the mesh alone shows (the 1.0.0.33 speck, 2026-12-11)
        mt = bpy.data.materials.new("cmp_clay")
        mt.use_nodes = True
        bsdf_ = next(nd for nd in mt.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
        bsdf_.inputs["Base Color"].default_value = (0.8, 0.55, 0.62, 1)
        bsdf_.inputs["Roughness"].default_value = 0.8
        mg = mt
    else:
        mt, mg = textured(folder), glossy(folder)
    for o in JACKET:
        o.data.materials.clear()
        o.data.materials.append(mt)
        o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))
    sd.energy = 3.2
    bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
    bg.inputs[1].default_value = 0.55
    for name in [s for s in OPT.get("shots", "front,back,side,arm").split(",") if s]:
        d, c, w, h, pxmm, rgt = SHOTS[name]
        right, up = frame(d, c, w, h, pxmm, rgt)
        ld = (d.normalized() * math.cos(math.radians(30)) + right * math.sin(math.radians(30)))
        ld = (ld * math.cos(math.radians(35)) + U_ * math.sin(math.radians(35))).normalized()
        sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
        shoot(OUT / f"{set_name}_{name}.png")
    for o in JACKET:
        o.data.materials.clear()
        o.data.materials.append(mg)
    body.hide_render = True
    sd.energy = 4.0
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 0.03
    for tile in [s for s in OPT.get("rake", "sleeve,panel").split(",") if s]:
        d, c, rgt = RAKE[tile]
        if c is None:
            c = jacket_point(0.105, zc - 0.03, d)
        right, up = frame(d, c, 0.24, 0.24, 1024 / 240, rgt)
        CAMS[f"rake_{tile}"] = dict(centre=list(c), right=list(right), up=list(up), toward=list(d.normalized()), size_m=0.24, px=1024,
                                    saved_flipped_left_right=True)
        ld = (math.sin(math.radians(17)) * d.normalized() + math.cos(math.radians(17)) * up).normalized()
        sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
        shoot(OUT / f"{set_name}_rake_{tile}.png")
    body.hide_render = False
(OUT / "cameras.json").write_text(json.dumps(dict(views=CAMS), indent=1), encoding="utf-8")
