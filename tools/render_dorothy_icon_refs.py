"""Derethee (the Dorothy workshop): item-alone reference renders for inventory icon art. Never saves.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/render_dorothy_icon_refs.py -- [--item outfit|boots|redboots] [--size 1024] [--samples 96]

Each item is rendered on its own (no body), textured with its stage-6 preview maps, on a transparent
background, in the view the icon brief asks for (projects/dorothy/icon-brief.md): a gentle
three-quarter view from slightly above and in front, a soft upper-left key light and a faint cool rim
light, the subject filling about 92% of the square. The renders go to projects/<slug>/review/
icon-reference.png, with a 64 px copy beside it (icon-reference-64.png) to judge readability at
inventory size. They are references for an image model, not the icons.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
SIZE = int(OPTS.get("size", 1024))
SAMPLES = int(OPTS.get("samples", 96))
FILL = 0.92

OUTFIT = ["DOR_Stockings", "DOR_StockingBows", "DOR_Garters", "DOR_GarterHardware", "DOR_Shorts", "DOR_ShortsLace",
          "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle", "DOR_Buttons", "DOR_Corset", "DOR_CorsetLace", "DOR_Vest",
          "DOR_VestBows", "DOR_Studs"]
# item: (project slug, texture preview folder, pieces, view direction from the subject, z range kept in frame)
ITEMS = {
    "outfit": ("dorothy-outfit", "build-dorothy-outfit-tex", OUTFIT, (0.55, 1.0, 0.18), (0.56, 1.50)),
    "boots": ("dorothy-boots", "build-dorothy-tex",
              ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"],
              (0.75, 1.0, 0.45), None),
    "redboots": ("dorothy-red-boots", "build-dorothy-redboots-tex", ["DOR_RedBootUpper", "DOR_RedBootSole"],
                 (0.75, 1.0, 0.45), None),
}

scene = bpy.context.scene


def preview_material(name, folder, pm):
    """The dye-mixed preview albedo, the OpenGL preview normal and PM's metal and roughness (as the
    review renders), with the alpha-tested cut at 0.5."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(path, colorspace):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path))
        node.image.colorspace_settings.name = colorspace
        return node
    albedo = tex(folder / "preview_albedo.png", "sRGB")
    albedo.image.alpha_mode = "CHANNEL_PACKED"
    nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
    cut = nt.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(albedo.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(pm, "Non-Color").outputs["Color"], split.inputs["Color"])
    nt.links.new(split.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(folder / "preview_normal.png", "Non-Color").outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def world_points(objs):
    deps = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world)
        pts.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        ev.to_mesh_clear()
    return np.concatenate(pts)


def setup():
    try:
        scene.render.engine = "CYCLES"
    except TypeError as exc:
        sys.exit(str(exc))
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.05, 0.05, 0.055)
    cam_data = bpy.data.cameras.new("DOR_IconCam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("DOR_IconCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def light(name, loc, power, size, colour):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.size, data.color = power, size, colour
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    scene.collection.objects.link(obj)
    return obj


def render(key, cam):
    slug, cache, names, direction, zrange = ITEMS[key]
    objs = [bpy.data.objects[n] for n in names]
    for o in scene.objects:
        if o.type in ("MESH", "CURVE", "LIGHT"):
            o.hide_render = o not in objs
    mat = preview_material(f"DOR_IconRef_{key}", ROOT / "reference/game/workbench" / cache,
                           ROOT / "projects" / slug / "art/textures/PM.png")
    for o in objs:
        for slot in o.material_slots:
            slot.material = mat
    pts = world_points(objs)
    if zrange:
        pts = pts[(pts[:, 2] >= zrange[0]) & (pts[:, 2] <= zrange[1])]
    centre = (pts.min(axis=0) + pts.max(axis=0)) / 2
    d = Vector(direction).normalized()
    rot = (-d).to_track_quat("-Z", "Y")
    right, up = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
    rel = pts - np.array(centre)
    u, v = rel @ np.array(right), rel @ np.array(up)
    span = max(u.max() - u.min(), v.max() - v.min()) / FILL
    mid = Vector(centre) + right * float((u.max() + u.min()) / 2) + up * float((v.max() + v.min()) / 2)
    cam.data.ortho_scale = span
    cam.location = mid + d * 6
    cam.rotation_euler = rot.to_euler()
    cam.data.clip_start, cam.data.clip_end = 0.1, 20
    rigs = []
    s = span
    # soft upper-left key, a warm low fill from the right, a faint cool rim from behind and above
    for name, offset, power, size, colour in (
            ("key", -right * 1.2 * s + up * 1.4 * s + d * 1.4 * s, 90.0 * s * s, 1.2 * s, (1.0, 0.97, 0.92)),
            ("fill", right * 1.6 * s + up * 0.2 * s + d * 1.0 * s, 24.0 * s * s, 1.6 * s, (1.0, 0.95, 0.9)),
            ("rim", right * 0.6 * s + up * 1.0 * s - d * 1.6 * s, 55.0 * s * s, 0.8 * s, (0.8, 0.88, 1.0))):
        lo = light("DOR_Icon_" + name, mid + offset, power, size, colour)
        lo.rotation_euler = (mid - lo.location).to_track_quat("-Z", "Y").to_euler()
        rigs.append(lo)
    out = ROOT / "projects" / slug / "review/icon-reference.png"
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(out))
    small = img.copy()
    small.scale(64, 64)
    small.filepath_raw = str(out.with_name("icon-reference-64.png"))
    small.file_format = "PNG"
    small.save()
    for lo in rigs:
        bpy.data.objects.remove(lo)
    print("OUT", key, out, f"span {span:.3f} m, centre {[round(c, 3) for c in mid]}")


cam = setup()
for key in ITEMS:
    if OPTS.get("item") in (None, key):
        render(key, cam)
