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

Flat colours, for a brief's colour names (release.md, "Colours in a brief"). Add --flat after any outfit script's `--`
(or pass flat=True): every preview_material is then the albedo alone through an emission shader, and every render has no
lights and exposure 0, so each pixel is the maps' colour at the default dye in the icon's own view. The picture goes
beside out as <stem>-flat.png (and -flat-64.png), so a reference is never overwritten; send it to the scratchpad with
the script's --out. --flat-parts=SH_Region (a face attribute, or "material" for the material slots) also prints each
part's median colour over its light pixels, the bake's AO being in the albedo (medians(); --flat-light= moves the
cut). --flat-key=preview_design.png (an image beside each albedo, or a path such as the item's MSK.png) splits each part
by that image's colours, for a print or an appliqué on one part:

    blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
        --python tools/render_sock_hop_icon_refs.py -- --item=dress --out=<dir> --flat --flat-parts=SH_Region
        --flat-key=preview_design.png
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import skinlib as sl
import texlib as tl

FILL = 0.92
_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in _ARGS if a.startswith("--"))
FLAT = "flat" in OPTS                        # --flat: the default for flat= in preview_material and render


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


def preview_material(name, folder, albedo="preview_albedo.png", normal="preview_normal.png", pm="preview_pm.png", glass=False,
                     flat=None):
    """The stage-6 previews (dye-mixed albedo, OpenGL normal, PM's metal and roughness). A cut-out item's alpha is tested
    at 0.5 as the game does; glass=True blends it instead (albedo alpha = how solid), with no maps of its own.
    flat=True (default: --flat): the albedo alone through an emission shader, with the same alpha (flat_material)."""
    if FLAT if flat is None else flat:
        return flat_material(name, Path(folder) / albedo, glass)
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


def flat_material(name, albedo, glass=False):
    """An albedo PNG through an emission shader, unlit: rendered with render(flat=True) each pixel is the map's colour.
    Its alpha cuts at 0.5 as the game does, or blends (glass=True), and lets what lies behind show through."""
    mat = bpy.data.materials.new(name + "_flat")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(albedo))
    tex.image.colorspace_settings.name = "sRGB"
    tex.image.alpha_mode = "CHANNEL_PACKED"
    glow = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tex.outputs["Color"], glow.inputs["Color"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    if glass:
        nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    else:
        cut = nt.nodes.new("ShaderNodeMath")
        cut.operation = "GREATER_THAN"
        cut.inputs[1].default_value = 0.5
        nt.links.new(tex.outputs["Alpha"], cut.inputs[0])
        nt.links.new(cut.outputs[0], mix.inputs[0])
    nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nt.links.new(glow.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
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


def render(objs, cam, direction, out, flip=True, fill=FILL, exposure=0.0, zrange=None, flat=None, parts=None, key=None):
    """Frame objs from direction (from the subject to the camera), light and render them to out (a PNG path), with a
    64 px copy beside it, and strip both PNGs' metadata. zrange: frame only what lies between these world heights (m);
    the rest of the subject runs out of the picture. Removes its lights; objs stay.
    flat=True (default: --flat): no lights, exposure 0 and a neutral view, for objs painted with flat materials; the
    picture is <stem>-flat.png. parts and key (defaults: --flat-parts=, --flat-key=) then print medians()."""
    sc = bpy.context.scene
    flat = FLAT if flat is None else flat
    if flat:
        out, exposure = Path(out).with_name(Path(out).stem + "-flat.png"), 0.0
        parts, key = parts or OPTS.get("flat-parts"), key or OPTS.get("flat-key")
        sc.view_settings.look, sc.view_settings.gamma, sc.view_settings.use_curve_mapping = "None", 1.0, False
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
    for name, offset, power, size, colour in () if flat else (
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
    if flat and parts:
        medians(objs, arr, out, parts, key, flip=flip)
    return dict(span_m=round(float(span), 3), share=round(float((arr[..., 3] > .06).mean()), 3))


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _flat_nodes(mat):
    nodes = mat.node_tree.nodes if mat and mat.node_tree else ()
    tex = next((n for n in nodes if n.type == "TEX_IMAGE"), None)
    glow = next((n for n in nodes if n.type == "EMISSION"), None)
    if tex is None or glow is None:
        raise ValueError(f"{mat.name if mat else None} is not a flat material: paint with preview_material(flat=True)")
    return tex, glow


def _pass(path, flip):
    """Render the scene as set to path, and return its pixels as render() reads them; removes the file."""
    sc = bpy.context.scene
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    arr = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    Path(path).unlink()
    arr = arr.reshape(h, w, 4)
    return arr[:, ::-1] if flip else arr


def _steady(code, valid, edge):
    """The valid pixels whose code every neighbour within edge px shares: off the anti-aliased borders."""
    keep = valid.copy()
    for _ in range(edge):
        nxt = keep.copy()
        for axis in (0, 1):
            for step in (1, -1):
                nxt &= (np.roll(code, step, axis) == code) & np.roll(keep, step, axis)
        keep = nxt
    return keep


def medians(objs, pixels, out, attr="SH_Region", key=None, flip=True, light=None, edge=1, min_px=100):
    """Print the median colour of each part of a flat picture (pixels: render()'s, of objs painted flat, camera in
    place), over the part's light pixels only, since the bake's AO darkens the albedo in folds and hollows: luminance at
    or above the part's own `light` quantile (default --flat-light=, else 0.25: the darkest quarter left out [mine]; on
    the Sock Hop dress it came within 3 levels of every colour in its brief, 0.5 within 6, 0 within 4, 2026-11-27).
    Parts are the values of a face attribute (attr), or the material slots (attr="material"); a mesh without the
    attribute is one part. key: an image file beside each albedo (preview_design.png), or a path (the item's MSK.png),
    whose colours split each part further, such as dots or an appliqué on a skirt. It must have the albedo's layout: a
    stale design preview splits the wrong pixels. A material without it is not split. The parts and the key are
    rendered once each in the same view, one sample a pixel and no filter; pixels within edge px of another part, key
    colour or the background are left out, and so are groups under min_px pixels. Returns the rows as dicts."""
    sc = bpy.context.scene
    light = float(OPTS.get("flat-light", 0.25)) if light is None else light
    saved = (sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling, sc.cycles.filter_width,
             sc.cycles.pixel_filter_type, sc.render.dither_intensity, sc.render.filepath)
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling = 1, False, False
    sc.cycles.filter_width, sc.cycles.pixel_filter_type, sc.render.dither_intensity = 0.01, "BOX", 0.0
    kept = []
    for o in objs:
        slot = np.zeros(len(o.data.polygons), np.int32)
        o.data.polygons.foreach_get("material_index", slot)
        kept.append((o, list(o.data.materials), slot))
    names, made = {}, []
    out = Path(out)
    try:
        for o, mats, slot in kept:                              # the parts: one emission colour each, same alpha cut
            for m in mats:
                _flat_nodes(m)
            a = o.data.attributes.get(attr)
            if attr == "material":
                label = [mats[i].name for i in slot]
            elif a is not None and a.domain == "FACE":
                v = np.zeros(len(slot), np.int32)
                a.data.foreach_get("value", v)
                label = [f"{attr} {x}" for x in v]
            else:
                label = [o.name.removesuffix("_icon")] * len(slot)
            pairs = sorted(set(zip(slot.tolist(), label)))
            o.data.materials.clear()
            for i, lab in pairs:
                k = names.setdefault(lab, len(names) + 1)
                m = mats[i].copy()
                made.append(m)
                glow = _flat_nodes(m)[1]
                for link in list(glow.inputs["Color"].links):
                    m.node_tree.links.remove(link)
                glow.inputs["Color"].default_value = (_lin((k % 16 * 16 + 8) / 255), _lin((k // 16 * 16 + 8) / 255), 0, 1)
                o.data.materials.append(m)
            where = {p: n for n, p in enumerate(pairs)}
            o.data.polygons.foreach_set("material_index", [where[p] for p in zip(slot.tolist(), label)])
        shot = _pass(out.with_name(out.stem + "-parts.png"), flip)
        code = np.rint(shot[..., :3] * 255).astype(np.int32)
        part = np.where(shot[..., 3] > .99, code[..., 0] // 16 + 16 * (code[..., 1] // 16), 0)
        ok = _steady(part, (part > 0) & (pixels[..., 3] > .996), edge)
        tint = np.zeros(part.shape, np.int64)
        if key:                                                 # the key image's colours, texel for texel
            for o, mats, slot in kept:
                o.data.materials.clear()
                for m in mats:
                    c = m.copy()
                    made.append(c)
                    tex, glow = _flat_nodes(c)
                    file = Path(bpy.path.abspath(tex.image.filepath)).parent / key
                    for link in list(glow.inputs["Color"].links):
                        c.node_tree.links.remove(link)
                    glow.inputs["Color"].default_value = (0, 0, 0, 1)
                    if file.is_file():
                        look = c.node_tree.nodes.new("ShaderNodeTexImage")
                        look.image = bpy.data.images.load(str(file))
                        look.image.colorspace_settings.name = "sRGB"
                        look.interpolation = "Closest"
                        c.node_tree.links.new(look.outputs["Color"], glow.inputs["Color"])
                    else:
                        print(f"FLAT no key {file}: {m.name}'s parts are not split")
                    o.data.materials.append(c)
                o.data.polygons.foreach_set("material_index", slot)
            shot = _pass(out.with_name(out.stem + "-key.png"), flip)
            code = np.rint(shot[..., :3] * 255).astype(np.int64)
            tint = code[..., 0] << 16 | code[..., 1] << 8 | code[..., 2]
            ok &= _steady(tint, shot[..., 3] > .99, edge)
    finally:
        for o, mats, slot in kept:
            o.data.materials.clear()
            for m in mats:
                o.data.materials.append(m)
            o.data.polygons.foreach_set("material_index", slot)
        for m in made:
            bpy.data.materials.remove(m)
        (sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling, sc.cycles.filter_width,
         sc.cycles.pixel_filter_type, sc.render.dither_intensity, sc.render.filepath) = saved
    rgb = np.rint(pixels[..., :3] * 255)
    rows = []
    for lab, k in names.items():
        sel = ok & (part == k)
        for t in np.unique(tint[sel]):
            px = rgb[sel & (tint == t)]
            if len(px) < min_px:
                continue
            lum = px @ np.array([0.2126, 0.7152, 0.0722])
            med = np.median(px[lum >= np.quantile(lum, light)], axis=0)
            rows.append(dict(part=lab, key="#%06X" % t if key else "", colour="#%02X%02X%02X" % tuple(np.rint(med).astype(int)),
                             px=int(len(px))))
    for r in sorted(rows, key=lambda r: (names[r["part"]], -r["px"])):
        print(f"FLAT {r['part']:24s} {('key ' + r['key']) if key else '':12s} {r['colour']}  {r['px']:7d} px")
    return rows
