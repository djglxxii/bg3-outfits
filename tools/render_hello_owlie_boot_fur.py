"""Renders for the Hello Owlie boots' fur trial (stage 1, Body Type 1): tiles in Blender, then sheets composed in plain
Python. Never saves a .blend. The new fur is on reference/game/workbench/hello-owlie-fur.blend
(tools/create_hello_owlie_boot_fur.py); the current cuff is read from hello-owlie-mdtest.blend.

Alpha is tested as the game does (a hard cut, at 0.5 unless a tile says otherwise: the game's cut-off is unmeasured).
Materials: the boots' BM (the trial copy with the under-fur for the new state), their NM (bg3-ag) and PM roughness; the
cards' trial atlas (BM alpha, OpenGL tangent normal map, roughness 0.95). The cards and the under-fur take the colour
their region has in the BM; `tint` multiplies the fur (roll, pom-pom cores, cards) by a dye colour.

  tools/bin/blender.cmd --background reference/game/workbench/hello-owlie-fur.blend --python tools/render_hello_owlie_boot_fur.py -- state=new [tiles=a,b] [poses=1]
  tools/bin/blender.cmd --background reference/game/workbench/hello-owlie-mdtest.blend --python tools/render_hello_owlie_boot_fur.py -- state=old
  python tools/render_hello_owlie_boot_fur.py compose
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "reference/game/hello-owlie/fur-trial"
TILES = TRIAL / "tiles"
REVIEW = ROOT / "projects/hello-owlie-boots/review/fur-trial"
ART = ROOT / "projects/hello-owlie-boots/art/textures"
SOURCE = ROOT / "projects/hello-owlie/reference/source/outfit.jpg"
PHOTO = TRIAL / "user-fur-reference.png"
BOOT_OBJS = ("HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot", "HO_BootFur", "HO_PomPoms", "HO_BootFurCards")
CUFF = (0.105, -0.043, 0.352)          # the left boot's cuff, m
POMS = (0.186, -0.025, 0.216)
DYE = (0.045, 0.06, 0.16)              # a dark navy dye, for the roots-and-gaps view

# name: (az, el, frame m, resolution, centre, options)
TILE_SPECS = {
    "front": (0, 6, 0.5, 900, CUFF, {}),
    "side": (90, 6, 0.5, 900, CUFF, {}),
    "tq": (35, 12, 0.5, 900, CUFF, {}),
    "tq_cut03": (35, 12, 0.5, 900, CUFF, {"cut": 0.3}),
    "tq_cut07": (35, 12, 0.5, 900, CUFF, {"cut": 0.7}),
    "play": (30, 15, 3.0, 1920, (0.0, -0.03, 0.30), {"both": True}),
    "pom": (95, 4, 0.17, 800, POMS, {}),
    "mouth": (20, 68, 0.36, 900, (0.097, -0.043, 0.36), {}),
    "below": (25, -32, 0.5, 900, (0.105, -0.043, 0.33), {}),
    "dye_front": (0, 6, 0.5, 900, CUFF, {"tint": DYE}),
    "dye_tq": (35, 12, 0.5, 900, CUFF, {"tint": DYE}),
    "clay_front": (0, 6, 0.55, 900, CUFF, {"mode": "clay"}),
    "clay_back": (180, 6, 0.55, 900, CUFF, {"mode": "clay"}),
    "clay_outer": (90, 6, 0.55, 900, CUFF, {"mode": "clay"}),
    "clay_inner": (-90, 6, 0.55, 900, CUFF, {"mode": "clay"}),
    "pieces_tq": (35, 12, 0.55, 900, CUFF, {"mode": "pieces"}),
    "pieces_inner": (-90, 6, 0.55, 900, CUFF, {"mode": "pieces"}),
}
OLD_TILES = ("front", "side", "tq", "play", "pom", "below")


def blender_main():
    import bpy
    import numpy as np
    from mathutils import Vector
    args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
    state = args.get("state", "new")
    want = args["tiles"].split(",") if "tiles" in args else (list(TILE_SPECS) if state == "new" else list(OLD_TILES))
    TILES.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    keep = set(BOOT_OBJS) | {"HUM_F_NKD_Body_A_Mesh", "Armature"}
    for o in list(bpy.data.objects):
        if o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects:
        o.hide_render = o.type != "MESH"
        o.hide_set(False)

    def img(path, cs):
        im = bpy.data.images.load(str(path), check_existing=True)
        im.colorspace_settings.name = cs
        return im
    bm_old = img(ART / "BM.png", "Non-Color")             # the game takes BM.png's values as linear (as built)
    bm = img(TRIAL / "boots_BM_trial.png", "Non-Color") if state == "new" else bm_old
    dyes = dye_sum(bpy, np)
    nm = img(ART / "NM.png", "Non-Color")
    pm = img(ART / "PM.png", "Non-Color")
    hgt = img(TRIAL / "boots_furheight_trial.png", "Non-Color") if state == "new" else None
    atl = img(TRIAL / "fur_cards_BM.png", "Non-Color") if state == "new" else None
    atl_n = img(TRIAL / "fur_cards_NM.png", "Non-Color") if state == "new" else None

    # the colour the BM gives each fur region (the cards take it)
    def region_colour(obj_name, tag):
        o = bpy.data.objects[obj_name]
        me = o.data
        uvl = me.uv_layers["UVMap"].data
        tg = me.attributes["HO_Region"].data
        W, H = dyes.size
        px = np.empty(W * H * 4, np.float32)
        dyes.pixels.foreach_get(px)
        px = px.reshape(H, W, 4)
        cols = []
        for p in me.polygons:
            if tg[p.index].value == tag:
                u, v = uvl[p.loop_start].uv
                cols.append(px[min(H - 1, int(v * H)), min(W - 1, int(u * W)), :3])
        return tuple(float(x) for x in np.mean(cols, 0))
    roll_col = region_colour("HO_BootFur", 90)
    pom_col = region_colour("HO_PomPoms", 92)
    print("OUT dye sums (linear): roll", [round(x, 3) for x in roll_col], "pom-pom", [round(x, 3) for x in pom_col])

    def nodes(mat):
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bs.outputs[0], out.inputs[0])
        return nt, bs

    def tex(nt, image, uv="UVMap"):
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = uv
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image
        nt.links.new(uvn.outputs[0], t.inputs[0])
        return t

    def cut_node(nt, alpha_socket, cut):
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        g.inputs[1].default_value = cut
        nt.links.new(alpha_socket, g.inputs[0])
        return g.outputs[0]

    def tint_node(nt, col_socket, tint):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        nt.links.new(col_socket, mx.inputs[6])
        mx.inputs[7].default_value = (*tint, 1)
        return mx.outputs[2]

    def bg3_normal(nt, image):
        t = tex(nt, image)
        sn = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs[0], sn.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(sn.outputs[1], inv.inputs[1])
        cn = nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(t.outputs[1], cn.inputs[0])
        nt.links.new(inv.outputs[0], cn.inputs[1])
        nt.links.new(sn.outputs[2], cn.inputs[2])
        nn = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(cn.outputs[0], nn.inputs[1])
        return nn.outputs[0]

    def mat_boot(name, image, cut, normal=True, bump=None, tint=None):
        """BM (linear) x the dye sum the MSK gives (x a dye colour instead, where tint is given: the fur)."""
        m = bpy.data.materials.new(name)
        nt, bs = nodes(m)
        t = tex(nt, image)
        if tint is None:
            dsum = tex(nt, dyes)
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1.0
            nt.links.new(t.outputs[0], mx.inputs[6])
            nt.links.new(dsum.outputs[0], mx.inputs[7])
            col = mx.outputs[2]
        else:
            col = tint_node(nt, t.outputs[0], tint)
        nt.links.new(col, bs.inputs["Base Color"])
        nt.links.new(cut_node(nt, t.outputs[1], cut), bs.inputs["Alpha"])
        r = tex(nt, pm)
        sp = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(r.outputs[0], sp.inputs[0])
        nt.links.new(sp.outputs[1], bs.inputs["Roughness"])
        if bump is not None:
            h = tex(nt, bump)
            b = nt.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = 0.9
            b.inputs["Distance"].default_value = 0.0015
            nt.links.new(h.outputs[0], b.inputs["Height"])
            nt.links.new(b.outputs[0], bs.inputs["Normal"])
        elif normal:
            nt.links.new(bg3_normal(nt, nm), bs.inputs["Normal"])
        return m

    def mat_cards(name, colour, cut, tint=None):
        m = bpy.data.materials.new(name)
        nt, bs = nodes(m)
        t = tex(nt, atl)
        c = tint_node(nt, t.outputs[0], colour if tint is None else tint)
        nt.links.new(c, bs.inputs["Base Color"])
        nt.links.new(cut_node(nt, t.outputs[1], cut), bs.inputs["Alpha"])
        bs.inputs["Roughness"].default_value = 0.95
        n = tex(nt, atl_n)
        nn = nt.nodes.new("ShaderNodeNormalMap")
        nn.uv_map = "UVMap"
        nt.links.new(n.outputs[0], nn.inputs[1])
        nt.links.new(nn.outputs[0], bs.inputs["Normal"])
        return m

    def mat_flat(name, col, rough=0.6):
        m = bpy.data.materials.new(name)
        nt, bs = nodes(m)
        bs.inputs["Base Color"].default_value = (*col, 1)
        bs.inputs["Roughness"].default_value = rough
        return m
    skin = mat_flat("skin", (0.80, 0.58, 0.47), 0.5)
    clay = mat_flat("clay", (0.62, 0.62, 0.62), 0.7)
    PIECE_COL = {"HO_BootUpper": (0.85, 0.45, 0.6), "HO_BootSole": (0.75, 0.62, 0.42), "HO_BootCord": (0.2, 0.35, 0.9),
                 "HO_BootMascot": (0.45, 0.28, 0.12), 90: (0.92, 0.92, 0.88), 97: (0.95, 0.5, 0.1), 92: (0.85, 0.2, 0.75),
                 93: (0.6, 0.6, 0.9), 94: (0.4, 0.4, 0.8), 95: (0.6, 0.9, 0.6), 96: (0.4, 0.8, 0.4),
                 98: (0.15, 0.7, 0.3), 99: (0.1, 0.75, 0.8)}
    piece_mats = {k: mat_flat(f"piece_{k}", v) for k, v in PIECE_COL.items()}

    def tags(o):
        a = o.data.attributes.get("HO_Region")
        return [d.value for d in a.data] if a else [0] * len(o.data.polygons)

    def assign(o, by_tag):
        """by_tag: {tag or None: material}; None is the default."""
        me = o.data
        me.materials.clear()
        order = []
        for t in tags(o):
            m = by_tag.get(t, by_tag[None])
            if m not in order:
                order.append(m)
        for m in order:
            me.materials.append(m)
        idx = [order.index(by_tag.get(t, by_tag[None])) for t in tags(o)]
        me.polygons.foreach_set("material_index", idx)
        me.update()

    def set_mode(mode, cut=0.5, tint=None):
        body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
        body.data.materials.clear()
        body.data.materials.append(skin if mode == "tex" else clay)
        if mode == "tex":
            boot = mat_boot("boot", bm, cut)
            fur_tint = tint
            if state == "new":
                roll = mat_boot("roll", bm, cut, bump=hgt, tint=fur_tint)
                cuff_c = mat_cards("cards_cuff", roll_col, cut, fur_tint)
                pom_c = mat_cards("cards_pom", pom_col, cut, fur_tint)
            else:
                roll = mat_boot("roll", bm, cut, tint=fur_tint)
            for n in BOOT_OBJS:
                o = bpy.data.objects.get(n)
                if o is None:
                    continue
                if n == "HO_BootFur":
                    assign(o, {None: roll, 97: boot})
                elif n == "HO_PomPoms":
                    assign(o, {None: roll})
                elif n == "HO_BootFurCards":
                    assign(o, {None: cuff_c, 99: pom_c})
                else:
                    assign(o, {None: boot})
        elif mode == "clay":
            for n in BOOT_OBJS:
                if bpy.data.objects.get(n):
                    assign(bpy.data.objects[n], {None: clay})
        else:
            for n in BOOT_OBJS:
                o = bpy.data.objects.get(n)
                if o is not None:
                    assign(o, {None: piece_mats.get(n, clay), **{k: v for k, v in piece_mats.items() if isinstance(k, int)}})

    # left boot only for the close views: the right boot and leg out of the way (a copy, not saved)
    import bmesh
    solo_data = {}

    def make_solo():
        for n in list(BOOT_OBJS) + ["HUM_F_NKD_Body_A_Mesh"]:
            o = bpy.data.objects.get(n)
            if o is None:
                continue
            full = o.data
            half = full.copy()
            bmx = bmesh.new()
            bmx.from_mesh(half)
            M = o.matrix_world
            gone = [f for f in bmx.faces if (M @ f.calc_center_median()).x < -0.01]
            bmesh.ops.delete(bmx, geom=gone, context="FACES")
            bmx.to_mesh(half)
            bmx.free()
            solo_data[n] = (full, half)

    def solo(on):
        for n, (full, half) in solo_data.items():
            bpy.data.objects[n].data = half if on else full
    make_solo()

    sc.render.engine = "CYCLES"
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    try:
        import texlib as tl
        tl.cycles_device(sc)
    except Exception as e:                                   # noqa: BLE001
        print("OUT cycles device: CPU", e)
    sc.cycles.samples = int(args.get("samples", 64))
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 64
    sc.cycles.max_bounces = 8
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sc.world = w
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    ca = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", ca)
    sc.collection.objects.link(co)
    sc.camera = co
    D = 4.0

    def shoot(name, az, el, frame, res, centre, opt, prefix):
        solo(not opt.get("both"))                            # first: the materials go on the mesh in use
        set_mode(opt.get("mode", "tex"), opt.get("cut", 0.5), opt.get("tint"))
        ca.lens = 36 * D / frame
        ca.sensor_width = 36
        ca.clip_start = 0.5
        a, e = math.radians(az), math.radians(el)
        c = Vector(centre)
        co.location = c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D
        co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x = sc.render.resolution_y = res
        sc.render.filepath = str(TILES / f"{prefix}{name}.png")
        bpy.ops.render.render(write_still=True)
        print("OUT tile", sc.render.filepath, flush=True)

    if args.get("poses"):
        return poses(bpy, np, shoot, args)
    for name in want:
        az, el, frame, res, centre, opt = TILE_SPECS[name]
        shoot(name, az, el, frame, res, centre, opt, f"{state}_")


def dye_sum(bpy, np):
    """The MSK decode's dye sum per texel (linear), with the item's colours (art/material.json; unlisted parameters 0.5
    grey): texlib.CONES, max(0, 1 - 4|msk - ref| / sqrt 3). Cached in the trial folder."""
    out = TRIAL / "boots_dyesum.png"
    if not out.exists():
        sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
        import texlib as tl
        colours = json.loads((ART.parent / "material.json").read_text())["colors"]
        msk = bpy.data.images.load(str(ART / "MSK.png"), check_existing=False)
        msk.colorspace_settings.name = "Non-Color"
        W, H = msk.size
        px = np.empty(W * H * 4, np.float32)
        msk.pixels.foreach_get(px)
        px = px.reshape(-1, 4)[:, :3]
        q = np.round(px * 255).astype(np.int32)
        key = q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2]
        uk, inv = np.unique(key, return_inverse=True)
        cols = np.stack([uk // 65536, (uk // 256) % 256, uk % 256], 1) / 255.0
        refs = np.array(list(tl.CONES.values()), np.float32)
        vals = np.array([colours.get(k, [0.5, 0.5, 0.5]) for k in tl.CONES], np.float32)
        wts = np.clip(1 - 4 * np.linalg.norm(cols[:, None, :] - refs[None], axis=2) / math.sqrt(3), 0, None)
        res = np.ones((W * H, 4), np.float32)
        res[:, :3] = (wts @ vals)[inv]
        im = bpy.data.images.new("dyesum", W, H, alpha=True)
        im.pixels.foreach_set(res.ravel())
        im.filepath_raw = str(out)
        im.file_format = "PNG"
        im.save()
    im = bpy.data.images.load(str(out), check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    return im


def poses(bpy, np, shoot, args):
    """The HUM_F and ELF_F sprint frames with the left knee bent furthest (picked by create_hello_owlie_boot_fur.py
    poses, tiles/pose_frames.json): side and back views of the left cuff. The rig is not saved."""
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "POSE"
    skel = anim_poses.Skeleton("HUM_F")
    picked = json.loads((TILES / "pose_frames.json").read_text())
    for rname, (t, knee) in picked.items():
        path = next(f[3] for f in anim_poses.loop_files("HUM_F", tags=["sprint"]) if f[2] == rname)
        anim = anim_poses.Animation(path)
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim, t))
        bpy.context.view_layer.update()
        for view, az, el in (("side", 90, 4), ("back", 180, 10), ("clay", 90, 4)):
            # the knee folds the leg back over the cuff: frame on the left ankle
            ank = rig.matrix_world @ rig.pose.bones["Ankle_L"].head
            opt = {"both": True} if view != "clay" else {"both": True, "mode": "clay"}
            shoot(f"{rname}_sprint_{view}", az, el, 0.8, 900, (ank.x + 0.02, ank.y, ank.z + 0.2), opt, "pose_")


# ======================================================================================================================
# compose (plain Python)
# ======================================================================================================================
def compose():
    from PIL import Image, ImageDraw, ImageFont
    REVIEW.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
        small = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        font = small = ImageFont.load_default()
    T = 560

    def tile(path, crop=None, size=T):
        im = Image.open(path).convert("RGB")
        if crop:
            im = im.crop(crop)
        w, h = im.size
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
        return im.resize((size, size), Image.LANCZOS)

    def sheet(rows, title, out, note=""):
        cols = max(len(r) for r in rows)
        W, H = cols * T + (cols + 1) * 8, len(rows) * (T + 34) + 60 + (24 if note else 0)
        im = Image.new("RGB", (W, H), (255, 255, 255))
        d = ImageDraw.Draw(im)
        d.text((10, 10), title, fill=(0, 0, 0), font=font)
        if note:
            d.text((10, H - 30), note, fill=(60, 60, 60), font=small)
        y = 50
        for r in rows:
            for i, cell in enumerate(r):
                if cell is None:
                    continue
                label, picture = cell
                x = 8 + i * (T + 8)
                d.text((x, y), label, fill=(0, 0, 0), font=small)
                im.paste(picture, (x, y + 26))
            y += T + 34
        im.save(out)
        print("OUT sheet", out)

    t = lambda n: TILES / f"{n}.png"
    play_crop = (640, 640, 1280, 1280)
    src = Image.open(SOURCE)
    src_cuff = src.crop((540, 1360, 760, 1580))          # the right-hand boot's cuff (her left), close
    src_both = src.crop((260, 1300, 780, 1780))           # both boots, near play-distance scale
    photo = Image.open(PHOTO)
    ph_crop = photo.crop((590, 60, 843, 313))             # the photo's cuff fur only
    sq = lambda im: im.convert("RGB").resize((T, T), Image.LANCZOS)
    rows = [
        [("current cuff, front, 0.5 m frame", tile(t("old_front"))), ("new cuff, front, 0.5 m frame", tile(t("new_front"))),
         ("TARGET: source picture, a cuff", sq(src_cuff)), ("the user's photo: the fur's character", sq(ph_crop))],
        [("current, outer side, 0.5 m", tile(t("old_side"))), ("new, outer side, 0.5 m", tile(t("new_side"))),
         ("new, three-quarter, cut 0.3", tile(t("new_tq_cut03"))), ("new, three-quarter, cut 0.7", tile(t("new_tq_cut07")))],
        [("current, play distance (3 m frame, 1 m crop)", tile(t("old_play"), play_crop)),
         ("new, play distance (3 m frame, 1 m crop)", tile(t("new_play"), play_crop)),
         ("source picture, both boots", sq(src_both)), ("new, three-quarter, cut 0.5", tile(t("new_tq")))],
    ]
    sheet(rows, "Hello Owlie boots, fur trial stage 1 (Body Type 1): current cuff | new cards | source | user's photo",
          REVIEW / "compare.png", "Cycles, alpha cut at 0.5 unless marked; neutral sun from the upper front-left; the game's fur cut-off is unmeasured.")
    sheet([[("current pom-poms", tile(t("old_pom"))), ("new pom-poms", tile(t("new_pom"))),
            ("source picture: pom-poms", sq(src.crop((790, 1640, 980, 1830)) if src.size[1] >= 1830 else src.crop((770, 1600, 970, 1792))))]],
          "Pom-poms, close (0.17 m frame), from the boot's outer side", REVIEW / "pompom.png")
    sheet([[("down into the mouth (new)", tile(t("new_mouth"))), ("from below the cuff (new)", tile(t("new_below"))),
            ("from below the cuff (current)", tile(t("old_below")))]],
          "Into the mouth and from a low camera", REVIEW / "mouth-below.png")
    sheet([[("dark dye, front (new)", tile(t("new_dye_front"))), ("dark dye, three-quarter (new)", tile(t("new_dye_tq")))]],
          "The fur dyed dark navy: roots and gaps show", REVIEW / "dye.png")
    sheet([[("clay, front", tile(t("new_clay_front"))), ("clay, back", tile(t("new_clay_back"))),
            ("clay, outer side", tile(t("new_clay_outer"))), ("clay, inner side", tile(t("new_clay_inner")))],
           [("one colour a piece, three-quarter", tile(t("new_pieces_tq"))), ("one colour a piece, inner side", tile(t("new_pieces_inner"))),
            None, None]],
          "Clay: the cards as solid quads (left boot alone; the right boot and leg cut away)", REVIEW / "clay.png",
          "Colours: roll (tag 90) off-white, backing (97) orange, cuff cards (98) green, pom-pom cards (99) teal, pom-pom cores (92) magenta, "
          "upper pink, sole tan, cord blue, patch brown.")
    pf = json.loads((TILES / "pose_frames.json").read_text()) if (TILES / "pose_frames.json").exists() else {}
    if pf:
        sheet([[(f"{r} sprint t={pf[r][0]:.2f} s, knee {pf[r][1]} deg, {v}", tile(t(f"pose_{r}_sprint_{v}"))) for v in ("side", "back", "clay")]
               for r in sorted(pf)], "The cuff in the sprint frame with the left knee bent furthest", REVIEW / "poses.png")
    atlas = Image.open(TRIAL / "fur_cards_preview.png").convert("RGB").resize((T, T), Image.LANCZOS)
    sheet([[("trial card atlas (16 tufts), on grey", atlas)]], "Card atlas, drawn by code", REVIEW / "atlas.png")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        blender_main()
    elif len(sys.argv) > 1 and sys.argv[1] == "compose":
        compose()
