"""Renders and the comparison sheet for the Hello Owlie boots' fur paint trial (2026-12-11, textures only; the mesh is
the one shipped). Never saves a .blend. Light and cameras after tools/render_hello_owlie_boot_fur.py (pass 2: a bright
neutral sky lights the scene, the camera sees grey; sun from the upper front-left).

  tools/bin/blender.cmd --background reference/game/workbench/hello-owlie-mdtest.blend --python tools/render_hello_owlie_fur_paint.py -- state=current|trial [tiles=a,b] [samples=64]
  python tools/render_hello_owlie_fur_paint.py compose

state=current reads projects/hello-owlie-boots/art/textures and art/material.json; state=trial reads
reference/game/hello-owlie/fur-paint-trial/maps (BM, NM, PM, MSK and material.json written by
tools/texture_hello_owlie.py --item=boots --fur-swatch=... --fur-fibres=...). The albedo is BM (taken as linear, as the
game does) x the dye sum the MSK gives with that state's dye defaults (unlisted parameters 0.5 grey); alpha is cut hard
(0.5 unless a tile says otherwise: the game's cut-off is unmeasured). The see-through shells (regions 93-96) are split
into their own object that casts sun shadows but does not occlude the sky or bounce light (a rasteriser's light; Cycles'
path-traced occlusion inside a pile reads grey, handbook 2026-12-11).
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "reference/game/hello-owlie/fur-paint-trial"
TILES = TRIAL / "tiles-render"
REVIEW = ROOT / "projects/hello-owlie-boots/review/fur-paint-trial"
ART = ROOT / "projects/hello-owlie-boots/art"
SOURCE = ROOT / "projects/hello-owlie/reference/source/outfit.jpg"
PHOTO = ROOT / "reference/game/hello-owlie/fur-trial/user-fur-reference.png"
BOOT_OBJS = ("HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot", "HO_BootFur", "HO_PomPoms")
SHELL_TAGS = (93, 94, 95, 96)
CUFF = (0.105, -0.043, 0.352)
POMS = (0.186, -0.025, 0.216)
DYE = (0.045, 0.06, 0.16)              # a dark navy dye (linear), on Cloth_Tertiary

# name: (az, el, frame m, resolution, centre, options)
TILE_SPECS = {
    "front": (0, 6, 0.5, 900, CUFF, {}),
    "side": (90, 6, 0.5, 900, CUFF, {}),
    "tq": (35, 12, 0.5, 900, CUFF, {}),
    "tq_cut03": (35, 12, 0.5, 900, CUFF, {"cut": 0.3}),
    "tq_cut07": (35, 12, 0.5, 900, CUFF, {"cut": 0.7}),
    "mouth": (20, 68, 0.36, 900, (0.097, -0.043, 0.36), {}),
    "pom": (95, 4, 0.17, 800, POMS, {}),
    "play": (30, 15, 3.0, 1920, (0.0, -0.03, 0.30), {"both": True}),
    "dye_tq": (35, 12, 0.5, 900, CUFF, {"dye": DYE}),
    "mask_front": (0, 6, 0.5, 900, CUFF, {"mode": "mask"}),
    "mask_tq": (35, 12, 0.5, 900, CUFF, {"mode": "mask"}),
}
DEFAULT_TILES = ("front", "side", "tq", "mouth", "pom", "play", "dye_tq", "mask_front", "mask_tq")


def blender_main():
    import bpy
    import bmesh
    import numpy as np
    from mathutils import Vector
    args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
    state = args.get("state", "trial")
    want = args["tiles"].split(",") if "tiles" in args else list(DEFAULT_TILES)
    maps = ART / "textures" if state == "current" else TRIAL / args.get("maps", "maps")      # maps=<folder in the trial>
    mjson = ART / "material.json" if state == "current" else maps / "material.json"
    colours = json.loads(mjson.read_text(encoding="utf-8"))["colors"]
    TILES.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import texlib as tl
    sc = bpy.context.scene
    keep = set(BOOT_OBJS) | {"HUM_F_NKD_Body_A_Mesh", "Armature"}
    for o in list(bpy.data.objects):
        if o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects:
        o.hide_render = o.type != "MESH"
        o.hide_set(False)

    # the shells into their own objects (copies; nothing is saved)
    def tags(me):
        a = me.attributes.get("HO_Region")
        return [d.value for d in a.data] if a else [0] * len(me.polygons)

    def split(o):
        me_s = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me_s)
        tg = tags(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if tg[f.index] not in SHELL_TAGS], context="FACES")
        bm.to_mesh(me_s)
        bm.free()
        me_c = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me_c)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if tg[f.index] in SHELL_TAGS], context="FACES")
        bm.to_mesh(me_c)
        bm.free()
        o.data = me_c
        s = bpy.data.objects.new(o.name + "_Shells", me_s)
        s.matrix_world = o.matrix_world
        sc.collection.objects.link(s)
        if o.parent:
            s.parent = o.parent
            s.matrix_world = o.matrix_world
        for m_ in o.modifiers:
            if m_.type == "ARMATURE":
                mm = s.modifiers.new("Armature", "ARMATURE")
                mm.object = m_.object
        for g in o.vertex_groups:
            s.vertex_groups.new(name=g.name)
        s.visible_diffuse = False
        s.visible_glossy = False
        s.visible_shadow = not args.get("noshadow")             # diagnostic: what the shells' sun shadows add
        return s
    objs = list(BOOT_OBJS)
    for n_ in ("HO_BootFur", "HO_PomPoms"):
        objs.append(split(bpy.data.objects[n_]).name)

    def img(path, cs="Non-Color"):
        im = bpy.data.images.load(str(path), check_existing=True)
        im.colorspace_settings.name = cs
        return im
    bm_i, nm_i, pm_i = img(maps / "BM.png"), img(maps / "NM.png"), img(maps / "PM.png")

    def dye_sum(cols, tag):
        out = TRIAL / f"dyesum_{state}_{tag}.png"
        if not out.exists():
            msk = bpy.data.images.load(str(maps / "MSK.png"), check_existing=False)
            msk.colorspace_settings.name = "Non-Color"
            W, H = msk.size
            px = np.empty(W * H * 4, np.float32)
            msk.pixels.foreach_get(px)
            px = px.reshape(-1, 4)[:, :3]
            q = np.round(px * 255).astype(np.int32)
            key = q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2]
            uk, inv = np.unique(key, return_inverse=True)
            c3 = np.stack([uk // 65536, (uk // 256) % 256, uk % 256], 1) / 255.0
            refs = np.array(list(tl.CONES.values()), np.float32)
            vals = np.array([cols.get(k, [0.5, 0.5, 0.5]) for k in tl.CONES], np.float32)
            wts = np.clip(1 - 4 * np.linalg.norm(c3[:, None, :] - refs[None], axis=2) / math.sqrt(3), 0, None)
            res = np.ones((W * H, 4), np.float32)
            res[:, :3] = (wts @ vals)[inv]
            im = bpy.data.images.new("dyesum_" + tag, W, H, alpha=True)
            im.pixels.foreach_set(res.ravel())
            im.filepath_raw = str(out)
            im.file_format = "PNG"
            im.save()
        return img(out)
    dyes = {"plain": dye_sum(colours, "plain")}

    def nodes(mat):
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bs.outputs[0], out.inputs[0])
        return nt, bs, out

    def tex(nt, image):
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMap"
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image
        nt.links.new(uvn.outputs[0], t.inputs[0])
        return t

    def mat_boot(name, cut, dsum):
        m = bpy.data.materials.new(name)
        nt, bs, _ = nodes(m)
        t = tex(nt, bm_i)
        d = tex(nt, dsum)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        nt.links.new(t.outputs[0], mx.inputs[6])
        nt.links.new(d.outputs[0], mx.inputs[7])
        nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        g.inputs[1].default_value = cut
        nt.links.new(t.outputs[1], g.inputs[0])
        nt.links.new(g.outputs[0], bs.inputs["Alpha"])
        r = tex(nt, pm_i)
        sp = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(r.outputs[0], sp.inputs[0])
        nt.links.new(sp.outputs[1], bs.inputs["Roughness"])
        n_ = tex(nt, nm_i)                                   # bg3-ag: x in A, y = 1 - 2 G (DirectX), z in B
        sn = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(n_.outputs[0], sn.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(sn.outputs[1], inv.inputs[1])
        cn = nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(n_.outputs[1], cn.inputs[0])
        nt.links.new(inv.outputs[0], cn.inputs[1])
        nt.links.new(sn.outputs[2], cn.inputs[2])
        nn = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(cn.outputs[0], nn.inputs[1])
        nt.links.new(nn.outputs[0], bs.inputs["Normal"])
        return m

    def mat_flat(name, col, rough=0.6, emit=False):
        m = bpy.data.materials.new(name)
        nt, bs, out = nodes(m)
        if emit:
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs[0].default_value = (*col, 1)
            nt.links.new(em.outputs[0], out.inputs[0])
            return m
        bs.inputs["Base Color"].default_value = (*col, 1)
        bs.inputs["Roughness"].default_value = rough
        return m
    skin = mat_flat("skin", (0.80, 0.58, 0.47), 0.5)
    black = mat_flat("black", (0, 0, 0), emit=True)

    def mask_mat(name, col, cut):
        """emission col where the BM's alpha passes the cut, transparent elsewhere"""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = (*col, 1)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        t = tex(nt, bm_i)
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        g.inputs[1].default_value = cut
        nt.links.new(t.outputs[1], g.inputs[0])
        nt.links.new(g.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        return m

    def assign(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()

    def set_mode(mode, cut, dye):
        body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
        if mode == "mask":
            # the cuff's roll and shells white, all else black: which pixels are the cuff's face
            assign(body, black)
            fur_m = mask_mat("mask_fur", (1, 1, 1), cut)
            other = mask_mat("mask_other", (0, 0, 0), cut)
            for n_ in objs:
                o = bpy.data.objects[n_]
                assign(o, fur_m if n_ in ("HO_BootFur", "HO_BootFur_Shells") else other)
            return
        assign(body, skin)
        if dye is not None:
            key = "dye"
            if key not in dyes:
                dyes[key] = dye_sum(dict(colours, Cloth_Tertiary=list(dye)), "dye")
            d = dyes[key]
        else:
            d = dyes["plain"]
        m = mat_boot(f"boot_{cut}_{dye is not None}", cut, d)
        for n_ in objs:
            assign(bpy.data.objects[n_], m)

    # the left boot alone for the close views (copies)
    solo_data = {}
    for n_ in objs + ["HUM_F_NKD_Body_A_Mesh"]:
        o = bpy.data.objects[n_]
        full = o.data
        half = full.copy()
        bmx = bmesh.new()
        bmx.from_mesh(half)
        M = o.matrix_world
        bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if (M @ f.calc_center_median()).x < 0.0], context="FACES")
        bmx.to_mesh(half)
        bmx.free()
        solo_data[n_] = (full, half)

    def solo(on):
        for n_, (full, half) in solo_data.items():
            bpy.data.objects[n_].data = half if on else full

    sc.render.engine = "CYCLES"
    try:
        tl.cycles_device(sc)
    except Exception as e:                                   # noqa: BLE001
        print("OUT cycles device: CPU", e)
    sc.cycles.samples = int(args.get("samples", 64))
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 64
    sc.cycles.max_bounces = 8
    sc.view_settings.view_transform = "Standard"
    # pass 2's light clips a white ball (its lit side reads 1.0 and so does the fur): exposure down so white has room
    sc.view_settings.exposure = float(args.get("exposure", -1.0))
    sc.render.film_transparent = False
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    wn = w.node_tree
    seen = wn.nodes["Background"]
    seen.inputs[0].default_value = (0.55, 0.58, 0.62, 1)
    seen.inputs[1].default_value = 0.8
    lit = wn.nodes.new("ShaderNodeBackground")
    lit.inputs[0].default_value = (0.92, 0.92, 0.92, 1)
    lit.inputs[1].default_value = 1.0
    lp = wn.nodes.new("ShaderNodeLightPath")
    mix = wn.nodes.new("ShaderNodeMixShader")
    wn.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    wn.links.new(lit.outputs[0], mix.inputs[1])
    wn.links.new(seen.outputs[0], mix.inputs[2])
    wn.links.new(mix.outputs[0], wn.nodes["World Output"].inputs[0])
    sc.world = w
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 2.5
    so = bpy.data.objects.new("sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    ca = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", ca)
    sc.collection.objects.link(co)
    sc.camera = co
    D = 4.0

    def aim(az, el, frame, centre):
        ca.lens = 36 * D / frame
        ca.sensor_width = 36
        ca.clip_start = 0.5
        a, e = math.radians(az), math.radians(el)
        c = Vector(centre)
        co.location = c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D
        co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()

    for name in want:
        if name == "whiteball":
            # a white matte ball (albedo 1, roughness 1) where the cuff is, everything else hidden: what white reads as
            for o in bpy.data.objects:
                if o.type == "MESH":
                    o.hide_render = True
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=CUFF, segments=64, ring_count=32)
            ball = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            ball.data.materials.append(mat_flat("white", (1, 1, 1), 1.0))
            for az_, tag_ in ((0, "front"), (35, "tq")):
                aim(az_, 6 if az_ == 0 else 12, 0.5, CUFF)
                sc.render.resolution_x = sc.render.resolution_y = 900
                sc.render.filepath = str(TILES / f"whiteball_{tag_}.png")
                bpy.ops.render.render(write_still=True)
            continue
        az, el, frame, res, centre, opt = TILE_SPECS[name]
        solo(not opt.get("both"))
        mode = opt.get("mode", "tex")
        set_mode(mode, opt.get("cut", 0.5), opt.get("dye"))
        aim(az, el, frame, centre)
        sc.render.resolution_x = sc.render.resolution_y = res
        sc.render.film_transparent = mode == "mask"
        if mode == "mask":
            sc.cycles.samples, sc.cycles.use_denoising = 1, False
            sc.cycles.filter_width = 0.01
            sc.render.filepath = str(TILES / f"{name}.png")
            if state != "current":                               # the mask is of the mesh's shape at the state's cut
                sc.render.filepath = str(TILES / f"{name}_{state}.png")
        else:
            sc.cycles.samples, sc.cycles.use_denoising = int(args.get("samples", 64)), True
            sc.cycles.filter_width = 1.5
            sc.render.filepath = str(TILES / f"{args.get('prefix', '')}{state}_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("OUT tile", sc.render.filepath, flush=True)


# ======================================================================================================================
# compose (plain Python)
# ======================================================================================================================
def lum_of(path):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
    # the render is sRGB-coded (Standard view): back to linear for a reflectance-like ratio
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def numbers():
    """Mean rendered luminance of the cuff's face (the mask's pixels, eroded 6 px, in the middle 60% of its height so the
    rims are out) for each state, against the white matte ball's lit face in the same view (the ball's pixels whose
    luminance is in its top half), and the source cuff's median against its own whites."""
    import numpy as np
    from PIL import Image, ImageFilter
    out = {}
    for view in ("front", "tq"):
        ball = lum_of(TILES / f"whiteball_{view}.png")
        bg = np.median(ball[:40, :40])
        bmask = np.abs(ball - bg) > 0.02
        ball_ref = float(np.percentile(ball[bmask], 90))
        row = dict(white_ball_p90=round(ball_ref, 3))
        for state in ("current", "trialb", "trialc", "triald"):
            mpath = TILES / (f"mask_{view}.png" if state == "current" else f"mask_{view}_{state}.png")
            if not mpath.exists():
                continue
            rgba = Image.open(mpath).convert("RGBA")
            m0 = Image.fromarray(((np.asarray(rgba)[..., 3] > 127) & (np.asarray(rgba.convert("L")) > 127)).astype(np.uint8) * 255)
            m = np.asarray(m0.filter(ImageFilter.MinFilter(13))) > 127
            ys = np.nonzero(m.any(1))[0]
            y0, y1 = ys.min(), ys.max()
            band = np.zeros_like(m)
            band[int(y0 + 0.2 * (y1 - y0)): int(y0 + 0.8 * (y1 - y0))] = True
            m &= band
            L = lum_of(TILES / f"{state}_{view}.png")
            v = L[m]
            # speckle apart from the cuff's broad shading: each pixel over its 15 px (8 mm) surroundings
            sys.path.insert(0, str(ROOT / "tools"))
            from hello_owlie_fur_paint import box
            hp = (L / np.maximum(box(L[..., None].astype(np.float32), 7)[..., 0], 1e-4))[m]
            row[state] = dict(pixels=int(m.sum()), mean=round(float(v.mean()), 3), p5_p50_p95=[round(float(x), 3) for x in np.percentile(v, (5, 50, 95))],
                              mean_over_ball=round(float(v.mean()) / ball_ref, 3), p5_over_ball=round(float(np.percentile(v, 5)) / ball_ref, 3),
                              fine_contrast_8mm=round(float(np.std(np.log(np.maximum(hp, 1e-3)))), 3),
                              dark_speck_share=round(float((hp < 0.85).mean()), 3))
        out[view] = row
    # the source picture's cuffs (the right-hand boot's cuff face), median over its own p99 white
    src = lum_of(SOURCE)
    face = src[1395:1470, 560:700]
    sys.path.insert(0, str(ROOT / "tools"))
    from hello_owlie_fur_paint import box
    # the source is about 0.95 px a mm at the cuff (cuff ~190 mm across ~180 px): 8 px is about the renders' 8 mm
    hp_s = (src / np.maximum(box(src[..., None].astype(np.float32), 4)[..., 0], 1e-4))[1395:1470, 560:700]
    out["source_cuff"] = dict(box_xyxy=[560, 1395, 700, 1470], median=round(float(np.median(face)), 3),
                              dark_speck_share=round(float((hp_s < 0.85).mean()), 3),
                              fine_contrast_8mm=round(float(np.std(np.log(np.maximum(hp_s, 1e-3)))), 3),
                              p99_image=round(float(np.percentile(src, 99.5)), 3),
                              median_over_image_white=round(float(np.median(face) / np.percentile(src, 99.5)), 3),
                              p5_over_median=round(float(np.percentile(face, 5) / np.median(face)), 3))
    return out


def compose():
    from PIL import Image, ImageDraw, ImageFont
    REVIEW.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
        small = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        font = small = ImageFont.load_default()
    T = 520

    def tile(path, crop=None):
        im = Image.open(path).convert("RGB")
        if crop:
            im = im.crop(crop)
        w, h = im.size
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
        return im.resize((T, T), Image.LANCZOS)
    sq = lambda im: im.convert("RGB").resize((T, T), Image.LANCZOS)
    t = lambda n: TILES / f"{n}.png"
    src = Image.open(SOURCE)
    src_cuff = sq(src.crop((540, 1360, 760, 1580)))
    src_both = sq(src.crop((260, 1300, 780, 1780)))
    src_pom = sq(src.crop((610, 1470, 790, 1650)))
    photo = sq(Image.open(PHOTO).crop((590, 60, 843, 313)))
    play_crop = (640, 640, 1280, 1280)
    nums = numbers()
    (REVIEW / "numbers-render.json").write_text(json.dumps(nums, indent=1) + "\n", encoding="utf-8")
    fr = nums["front"]
    C = (175, 175, 725, 725)          # the close tiles: the 0.5 m frame's middle, round the cuff
    rows = [
        [("current maps: front (0.5 m frame, cuff crop)", tile(t("current_front"), C)), ("trial (C): front", tile(t("trialc_front"), C)),
         ("source: a cuff", src_cuff), ("the user's photo: the fur's character", photo)],
        [("current: outer side", tile(t("current_side"), C)), ("trial (C): outer side", tile(t("trialc_side"), C)),
         ("trial D (outer shell clear): outer side", tile(t("triald_side"), C)), None],
        [("current: three-quarter", tile(t("current_tq"), C)), ("trial (C): three-quarter", tile(t("trialc_tq"), C)),
         ("white matte ball, same light", tile(t("whiteball_tq"), C)), None],
        [("current: down into the mouth", tile(t("current_mouth"))), ("trial (C): down into the mouth", tile(t("trialc_mouth"))), None, None],
        [("current: pom-poms (0.17 m)", tile(t("current_pom"))), ("trial (C): pom-poms", tile(t("trialc_pom"))),
         ("source: pom-poms (pink there; white by choice)", src_pom), ("trial D: pom-poms", tile(t("triald_pom")))],
        [("current: play distance (3 m frame, 1 m crop)", tile(t("current_play"), play_crop)),
         ("trial (C): play distance", tile(t("trialc_play"), play_crop)), ("source: both boots", src_both),
         ("trial D: play distance", tile(t("triald_play"), play_crop))],
        [("current: dark navy dye", tile(t("current_dye_tq"), C)), ("trial (C): dark navy dye", tile(t("trialc_dye_tq"), C)), None, None],
        [("trial (C): alpha cut 0.3", tile(t("trialc_tq_cut03"), C)), ("trial (C): alpha cut 0.5", tile(t("trialc_tq"), C)),
         ("trial (C): alpha cut 0.7", tile(t("trialc_tq_cut07"), C)), None],
        [("trial B: inner shell 84% solid", tile(t("trialb_tq"), C)), ("trial D: outer shell clear", tile(t("triald_tq"), C)),
         ("diagnostic: C, shells cast no sun shadow", tile(t("noshadow_trialc_tq"), C)),
         ("diagnostic: current, shells cast no sun shadow", tile(t("noshadow_current_tq"), C))],
    ]
    cols = 4
    W, H = cols * T + (cols + 1) * 8, len(rows) * (T + 34) + 60 + 78
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((10, 10), "Hello Owlie boots, fur paint trial (Body Type 1, textures only, shipped mesh): current | trial C | source | photo or variant",
           fill=(0, 0, 0), font=font)
    y = 50
    for r in rows:
        for i, cell in enumerate(r):
            if cell is None:
                continue
            label, pic = cell
            x = 8 + i * (T + 8)
            d.text((x, y), label, fill=(0, 0, 0), font=small)
            im.paste(pic, (x, y + 26))
        y += T + 34
    note = (f"Cycles, same light for all (bright neutral sky, sun upper front-left, exposure -1; shells don't occlude sky light), alpha cut 0.5 unless marked; "
            f"the game's cut-off is unmeasured. Cuff face, front, mean over a white ball (linear): current {fr['current']['mean_over_ball']}, "
            f"C {fr['trialc']['mean_over_ball']}, D {fr['triald']['mean_over_ball']}; pixels 15% under their 8 mm surroundings: current {fr['current']['dark_speck_share']}, "
            f"C {fr['trialc']['dark_speck_share']}, D {fr['triald']['dark_speck_share']}.")
    cut_ = note.index("Cuff face")
    d.text((10, H - 74), note[:cut_], fill=(60, 60, 60), font=small)
    d.text((10, H - 50), note[cut_:], fill=(60, 60, 60), font=small)
    d.text((10, H - 26), "Not seen in game. Source crops: projects/hello-owlie/reference/source/outfit.jpg; photo crop: the user's fur reference.",
           fill=(60, 60, 60), font=small)
    im.save(REVIEW / "compare.png")
    print("OUT sheet", REVIEW / "compare.png")
    print(json.dumps(nums, indent=1))


if __name__ == "__main__":
    if "bpy" in sys.modules:
        blender_main()
    elif len(sys.argv) > 1 and sys.argv[1] == "compose":
        compose()
