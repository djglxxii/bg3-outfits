"""Item-alone reference renders for inventory icon art (release.md section 1): the camera, lights and material of the
Derethee and Aerobics references, plus posing, see-through parts and pieces arranged as a set (first used for the Y2K
outfit, 2026-11-24). Every tools/render_<outfit>_icon_refs.py uses it. Needs Blender. Never saves the workbench.

    import iconref as ir
    cam = ir.setup(size=1024, samples=128)
    objs = [ir.still(bpy.data.objects[n], rig=rig, pose=[...]) for n in names]     # or ir.still(o) at rest
    ir.paint(objs, ir.preview_material("jeans", folder))
    ir.render(objs, cam, (.55, 1, .18), out)                                       # writes out and its 64 px copy

The view is a gentle three-quarter one from slightly above and in front, a soft upper-left key light, a warm low fill
from the right and a faint cool rim from behind; the subject fills 92% of the square, on transparency. Give every item of
a set the same lights and nearly the same direction. flip=True mirrors the picture, for a mirror-handed workbench (a
badge's letters then read as in game); the light still comes from the upper left.
"""
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import skinlib as sl
import texlib as tl

FILL = 0.92


def setup(size=1024, samples=128, env=None, env_power=0.35):
    """Cycles on the graphics card, a transparent film, an orthographic camera. env: one of Blender's own world lights
    (studio.exr, interior.exr...), so that polished metal has something to reflect."""
    sc = bpy.context.scene
    try:
        sc.render.engine = "CYCLES"
    except TypeError as exc:
        raise RuntimeError(str(exc))
    tl.cycles_device(sc)
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("IconWorld")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.05, .05, .055, 1), 1.0
    if env:
        sky = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
        sky.image = bpy.data.images.load(str(next(Path(bpy.utils.resource_path("LOCAL")).rglob("world/" + env))))
        world.node_tree.links.new(sky.outputs["Color"], bg.inputs[0])
        bg.inputs[1].default_value = env_power
    sc.world = world
    cam = bpy.data.objects.new("IconCam", bpy.data.cameras.new("IconCam"))
    cam.data.type = "ORTHO"
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def preview_material(name, folder, albedo="preview_albedo.png", normal="preview_normal.png", pm="preview_pm.png", glass=False):
    """The stage-6 previews (dye-mixed albedo, OpenGL normal, PM's metal and roughness). A cut-out item's alpha is tested
    at 0.5 as the game does; glass=True blends it instead (albedo alpha = how solid), with no maps of its own."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(file, space):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(Path(folder) / file))
        node.image.colorspace_settings.name = space
        return node
    base = tex(albedo, "sRGB")
    base.image.alpha_mode = "CHANNEL_PACKED"
    nt.links.new(base.outputs["Color"], bsdf.inputs["Base Color"])
    if glass:
        nt.links.new(base.outputs["Alpha"], bsdf.inputs["Alpha"])
        bsdf.inputs["Roughness"].default_value = 0.12
        return mat
    cut = nt.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(base.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(pm, "Non-Color").outputs["Color"], split.inputs["Color"])
    nt.links.new(split.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(normal, "Non-Color").outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def still(src, rig=None, pose=None, keep=None):
    """A modifier-free copy of src in world space (UVs and corner normals kept). pose: a list of (bone, axis, degrees) for
    skinlib.bone_mats; the copy is deformed and its normals turned as the game does. keep: fn(world face centre) -> bool."""
    c = src.copy()
    c.data = src.data.copy()
    c.name = src.name + "_icon"
    c.parent = None
    c.modifiers.clear()
    me, R = c.data, src.matrix_world.copy()
    P = np.array([tuple(R @ v.co) for v in me.vertices])
    N = np.array([tuple((R.to_3x3() @ Vector(n.vector)).normalized()) for n in me.corner_normals])
    if pose:
        bones = [b.name for b in rig.data.bones]
        ix = {b: k for k, b in enumerate(bones)}
        names = {g.index: g.name for g in src.vertex_groups}
        W = np.zeros((len(P), len(bones)))
        for v in me.vertices:
            for g in v.groups:
                if names[g.group] in ix and g.weight > 0:
                    W[v.index, ix[names[g.group]]] = g.weight
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        X = sl.bone_mats(rig, pose, bones)
        LV = np.array([lp.vertex_index for lp in me.loops])
        N = sl.deform_normals(N, W[LV], X)
        P = sl.deform(P, W, X)
    me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    c.matrix_world.identity()
    me.normals_split_custom_set(np.asarray(N).tolist())
    if keep is not None:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context="FACES")
        bm.to_mesh(me)
        bm.free()
    bpy.context.scene.collection.objects.link(c)
    return c


def paint(objs, mat):
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))


def points(objs):
    out = []
    for o in objs:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world)
        out.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    return np.concatenate(out)


def move(objs, matrix):
    """Move and turn whole pieces together (never reshape them)."""
    for o in objs:
        n = np.array([tuple(q.vector) for q in o.data.corner_normals])
        o.data.transform(matrix)
        o.data.normals_split_custom_set((n @ np.array(matrix.to_3x3()).T).tolist())


def _light(name, loc, power, size, colour):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.size, data.color = power, size, colour
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render(objs, cam, direction, out, flip=True, fill=FILL, exposure=0.0, zrange=None):
    """Frame objs from direction (from the subject to the camera), light and render them to out (a PNG path), with a
    64 px copy beside it, and strip both PNGs' metadata. zrange: frame only what lies between these world heights (m);
    the rest of the subject runs out of the picture. Removes its lights; objs stay."""
    sc = bpy.context.scene
    for o in sc.objects:
        if o.type in ("MESH", "CURVE", "LIGHT"):
            o.hide_render = o not in objs
    sc.view_settings.exposure = exposure
    pts = points(objs)
    if zrange:
        pts = pts[(pts[:, 2] >= zrange[0]) & (pts[:, 2] <= zrange[1])]
    centre = (pts.min(axis=0) + pts.max(axis=0)) / 2
    d = Vector(direction).normalized()
    rot = (-d).to_track_quat("-Z", "Y")
    right, up = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
    rel = pts - centre
    u, v = rel @ np.array(right), rel @ np.array(up)
    span = max(u.max() - u.min(), v.max() - v.min()) / fill
    mid = Vector(centre) + right * float((u.max() + u.min()) / 2) + up * float((v.max() + v.min()) / 2)
    cam.data.ortho_scale = span
    cam.location = mid + d * 6
    cam.rotation_euler = rot.to_euler()
    cam.data.clip_start, cam.data.clip_end = 0.1, 20
    side, s, rigs = (-right if flip else right), span, []
    for name, offset, power, size, colour in (
            ("key", -side * 1.2 * s + up * 1.4 * s + d * 1.4 * s, 90.0 * s * s, 1.2 * s, (1.0, 0.97, 0.92)),
            ("fill", side * 1.6 * s + up * 0.2 * s + d * 1.0 * s, 24.0 * s * s, 1.6 * s, (1.0, 0.95, 0.9)),
            ("rim", side * 0.6 * s + up * 1.0 * s - d * 1.6 * s, 55.0 * s * s, 0.8 * s, (0.8, 0.88, 1.0))):
        lo = _light("Icon_" + name, mid + offset, power, size, colour)
        lo.rotation_euler = (mid - lo.location).to_track_quat("-Z", "Y").to_euler()
        rigs.append(lo)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(out))
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    arr = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(arr)
    arr = arr.reshape(h, w, 4)
    if flip:
        arr = arr[:, ::-1]
    tl.write_png(out, arr)
    k = w // 64                                             # 64 px: premultiplied box average
    pre = arr[:k * 64, :k * 64].copy()
    pre[..., :3] *= pre[..., 3:]
    small = pre.reshape(64, k, 64, k, 4).mean(axis=(1, 3))
    small[..., :3] = np.where(small[..., 3:] > 1e-4, small[..., :3] / np.maximum(small[..., 3:], 1e-4), 0)
    tl.write_png(out.with_name(out.stem + "-64.png"), small)
    for lo in rigs:
        bpy.data.objects.remove(lo)
    return dict(span_m=round(float(span), 3), share=round(float((arr[..., 3] > .06).mean()), 3))
