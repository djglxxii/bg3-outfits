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
global_prefix = [""]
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
    kind = args.get("atlas", "pile")                     # pass 2: pile strips; pass 1: "cards"
    atl = img(TRIAL / f"fur_{kind}_BM.png", "Non-Color") if state == "new" else None
    atl_n = img(TRIAL / f"fur_{kind}_NM.png", "Non-Color") if state == "new" else None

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
        if not args.get("nonormal"):
            n = tex(nt, atl_n)
            nn = nt.nodes.new("ShaderNodeNormalMap")
            nn.uv_map = "UVMap"
            nt.links.new(n.outputs[0], nn.inputs[1])
            nt.links.new(nn.outputs[0], bs.inputs["Normal"])
        if args.get("flatwhite"):
            bs.inputs["Base Color"].default_value = (1, 1, 1, 1)
            for l_ in list(nt.links):
                if l_.to_socket == bs.inputs["Base Color"]:
                    nt.links.remove(l_)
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
            gone = [f for f in bmx.faces if (M @ f.calc_center_median()).x < 0.0]   # the cuffs come within ~1 cm of the mid line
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
    wn = w.node_tree
    seen = wn.nodes["Background"]                          # what the camera sees behind: the pass 1 grey
    seen.inputs[0].default_value = (0.55, 0.58, 0.62, 1)
    seen.inputs[1].default_value = 0.8
    if args.get("light", "bright") == "bright":
        # pass 2: a brighter neutral sky lights the scene (the camera still sees the same grey), as a studio's soft
        # fill does; pass 1's light made a white matte ball read 0.6-0.8 and the source photo's white cuff reads 0.94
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
    sun.energy = 3.5 if args.get("light", "bright") != "bright" else 2.5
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

    if args.get("noshadow") and bpy.data.objects.get("HO_BootFurCards"):
        bpy.data.objects["HO_BootFurCards"].visible_shadow = False
    if args.get("noao") and bpy.data.objects.get("HO_BootFurCards"):
        # a rasteriser's light, as the game draws it: the cards cast sun shadows but don't occlude the sky light or each
        # other's bounce light (no path-traced ambient occlusion inside the pile)
        o_ = bpy.data.objects["HO_BootFurCards"]
        o_.visible_diffuse = False
        o_.visible_glossy = False
    if args.get("facenormals") and bpy.data.objects.get("HO_BootFurCards"):
        me_ = bpy.data.objects["HO_BootFurCards"].data
        with bpy.context.temp_override(object=bpy.data.objects["HO_BootFurCards"], active_object=bpy.data.objects["HO_BootFurCards"]):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if args.get("prefix"):
        global_prefix[0] = args["prefix"]
    if args.get("poses"):
        return poses(bpy, np, shoot, args)
    if args.get("outline"):
        # alpha silhouettes of the left cuff alone (roll + backing, and its cuff fins at a 0.5 cut), orthographic, from 8
        # azimuths plus above and below: one render with the fins (roll red, fins green), one without
        solo(True)
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = o.name not in ("HO_BootFur", "HO_BootFurCards")
        def emis(name, col, cut_alpha=False):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs[0].default_value = (*col, 1)
            if not cut_alpha:
                nt.links.new(em.outputs[0], out.inputs[0])
                return m
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            t = tex(nt, atl)
            nt.links.new(cut_node(nt, t.outputs[1], 0.5), mx.inputs[0])
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(em.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs[0])
            return m
        red, green, none_ = emis("o_roll", (1, 0, 0)), emis("o_fin", (0, 1, 0), True), bpy.data.materials.new("o_none")
        none_.use_nodes = True
        none_.node_tree.nodes.clear()
        o_none = none_.node_tree.nodes.new("ShaderNodeOutputMaterial")
        none_.node_tree.links.new(none_.node_tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], o_none.inputs[0])
        assign(bpy.data.objects["HO_BootFur"], {None: red})
        assign(bpy.data.objects["HO_BootFurCards"], {None: green, 99: none_})
        sc.render.film_transparent = True
        sc.cycles.samples = 1
        sc.cycles.use_denoising = False
        sc.cycles.filter_width = 0.01
        sc.cycles.max_bounces = 0
        sc.cycles.transparent_max_bounces = 128
        ca.type = "ORTHO"
        ca.ortho_scale = 0.30
        sc.render.resolution_x = sc.render.resolution_y = 1000
        centre = Vector((0.0972, -0.0432, 0.352))
        views = [(f"az{a}", a, 0) for a in range(0, 360, 45)] + [("above", 0, 89.9), ("below", 0, -89.9)]
        cards_obj = bpy.data.objects["HO_BootFurCards"]
        for name, az, el in views:
            a_, e_ = math.radians(az), math.radians(el)
            co.location = centre + Vector((math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_))) * D
            co.rotation_euler = (centre - co.location).to_track_quat("-Z", "Y").to_euler()
            for with_fins in (True, False):
                cards_obj.hide_render = not with_fins
                sc.render.filepath = str(TILES / f"outline_{name}_{'all' if with_fins else 'roll'}.png")
                bpy.ops.render.render(write_still=True)
        (TILES / "outline_views.json").write_text(json.dumps(dict(views=views, mm_per_px=0.30, px=1000)) + "\n")
        print("OUT outline renders done")
        return
    if args.get("whiteball"):
        # a white matte ball (albedo 1, roughness 1) where the cuff is, everything else hidden: what white reads as here
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = True
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=CUFF, segments=64, ring_count=32)
        ball = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        ball.data.materials.append(mat_flat("white", (1, 1, 1), 1.0))
        ball.hide_render = False
        orig = set_mode
        globals_ = {"done": False}
        az, el, frame, res, centre, opt = TILE_SPECS["tq"]
        ca.lens = 36 * D / frame
        a_, e_ = math.radians(az), math.radians(el)
        c_ = Vector(centre)
        co.location = c_ + Vector((math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_))) * D
        co.rotation_euler = (c_ - co.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x = sc.render.resolution_y = 600
        sc.render.filepath = str(TILES / f"whiteball_{args.get('light', 'bright')}.png")
        bpy.ops.render.render(write_still=True)
        return
    for name in want:
        az, el, frame, res, centre, opt = TILE_SPECS[name]
        shoot(name, az, el, frame, res, centre, opt, f"{global_prefix[0]}{state}_")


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


def outline_measure():
    """From the outline_* renders: per view, the roll's silhouette (no fins) and the cuff's (fins at a 0.5 cut). Fringe
    depth at each point of the roll's outline: from it outward along the outline's normal, how far the fins' coverage
    (blurred 1 mm) stays above 0.35. Uncovered roll: roll pixels still seen with the fins on / all roll pixels."""
    import numpy as np
    from PIL import Image, ImageFilter
    meta = json.loads((TILES / "outline_views.json").read_text())
    mm = meta["mm_per_px"]
    res, sheets = {}, []
    for name, az, el in meta["views"]:
        allp = np.asarray(Image.open(TILES / f"outline_{name}_all.png").convert("RGBA")).astype(np.float32) / 255
        rollp = np.asarray(Image.open(TILES / f"outline_{name}_roll.png").convert("RGBA")).astype(np.float32) / 255
        R = rollp[..., 3] > 0.5
        F = allp[..., 3] > 0.5
        seen_roll = R & (allp[..., 0] > 0.5) & (allp[..., 1] < 0.5)
        blur = lambda m, s: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(np.float32) / 255
        Rb = blur(R.astype(np.float32), 3)
        C = blur(F.astype(np.float32), 1.0 / mm)
        gy, gx = np.gradient(Rb)
        inner = np.zeros_like(R)
        inner[1:-1, 1:-1] = R[1:-1, 1:-1] & ~(R[:-2, 1:-1] & R[2:, 1:-1] & R[1:-1, :-2] & R[1:-1, 2:])
        ys, xs = np.nonzero(inner)
        nx, ny = -gx[ys, xs], -gy[ys, xs]
        nl = np.hypot(nx, ny) + 1e-9
        nx, ny = nx / nl, ny / nl
        depth = np.zeros(len(ys))
        alive = np.ones(len(ys), bool)
        H, W = R.shape
        for step in range(1, int(50 / mm)):
            px_ = np.clip(np.round(xs + nx * step).astype(int), 0, W - 1)
            py_ = np.clip(np.round(ys + ny * step).astype(int), 0, H - 1)
            ok = alive & (C[py_, px_] > 0.35)
            depth[ok] = step * mm
            alive &= ok
            if not alive.any():
                break
        cy_, cx_ = np.nonzero(R)
        ctr = np.array([cx_.mean(), cy_.mean()])
        if name in ("above", "below"):
            outward = ((xs - ctr[0]) * nx + (ys - ctr[1]) * ny) > 0
            groups = {"outer ring": outward, "mouth ring": ~outward}
        else:
            under = ny > 0.6
            groups = {"outside and top": ~under, "underside": under}
        r_ = dict(uncovered_roll_share=round(float(seen_roll.sum() / max(R.sum(), 1)), 3))
        for g, sel in groups.items():
            d = depth[sel]
            if len(d):
                r_[g] = dict(points=int(len(d)), fringed_8mm_share=round(float((d >= 8).mean()), 3),
                             median_mm=round(float(np.median(d)), 1), p10_mm=round(float(np.percentile(d, 10)), 1))
        res[name] = r_
        # a picture: fins grey, roll red outline, outline points coloured by depth (red < 8 mm, yellow 8-15, green > 15)
        img = np.full((H, W, 3), 255, np.uint8)
        img[F] = (170, 170, 170)
        img[seen_roll] = (240, 170, 170)
        col = np.where(depth[:, None] < 8, [220, 30, 30], np.where(depth[:, None] < 15, [230, 180, 0], [20, 160, 60]))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                img[np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, W - 1)] = col
        sheets.append((name, Image.fromarray(img)))
    allv = [v for k, v in res.items()]
    side = [v["outside and top"] for k, v in res.items() if "outside and top" in v]
    res["summary"] = dict(
        side_views_outside_and_top_fringed_8mm_share=round(float(np.mean([v["fringed_8mm_share"] for v in side])), 3),
        side_views_outside_and_top_median_mm=round(float(np.median([v["median_mm"] for v in side])), 1),
        side_views_outside_and_top_p10_mm=round(float(np.median([v["p10_mm"] for v in side])), 1),
        uncovered_roll_share_mean_10_views=round(float(np.mean([v["uncovered_roll_share"] for v in allv])), 3))
    return res, sheets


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
    sheet(rows, "Hello Owlie boots, fur trial pass 2 (Body Type 1): current cuff | new fins | source | user's photo",
          REVIEW / "compare.png", "Cycles, alpha cut at 0.5 unless marked; sun from the upper front-left with a bright neutral sky (pass 2); fins don't "
          "occlude sky or bounce light (as a rasteriser); the game's fur cut-off is unmeasured.")
    sheet([[("current pom-poms", tile(t("old_pom"))), ("new pom-poms", tile(t("new_pom"))),
            ("source picture: pom-poms", sq(src.crop((610, 1470, 790, 1650))))]],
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
    atlas = Image.open(TRIAL / "fur_pile_preview.png").convert("RGB").resize((T, T), Image.LANCZOS)
    sheet([[("pile-strip atlas (8 strips, root at the bottom), on grey", atlas)]], "Fin atlas, drawn by code", REVIEW / "atlas.png")
    if (TILES / "outline_views.json").exists():
        res, pics = outline_measure()
        (REVIEW / "fur-outline.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
        rows, row = [], []
        for name, im in pics:
            r_ = res[name]
            g = next(k for k in r_ if k != "uncovered_roll_share")
            label = f"{name}: {g} {r_[g]['fringed_8mm_share']:.0%} >= 8 mm, median {r_[g]['median_mm']} mm; roll bare {r_['uncovered_roll_share']:.0%}"
            row.append((label, im.resize((T, T), Image.LANCZOS)))
            if len(row) == 5:
                rows.append(row)
                row = []
        if row:
            rows.append(row)
        sm = res["summary"]
        sheet(rows, "Outline: the left cuff's alpha silhouette (0.5 cut) from 8 sides, above and below (orthographic, 0.3 m)",
              REVIEW / "outline.png",
              f"Fins grey, roll seen between them pink; outline points: red < 8 mm of fringe, amber 8-15, green > 15. Side views, "
              f"outside and top: {sm['side_views_outside_and_top_fringed_8mm_share']:.0%} fringed >= 8 mm, median "
              f"{sm['side_views_outside_and_top_median_mm']} mm, p10 {sm['side_views_outside_and_top_p10_mm']} mm; roll bare at a 0.5 cut, "
              f"mean of 10 views {sm['uncovered_roll_share_mean_10_views']:.0%}.")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        blender_main()
    elif len(sys.argv) > 1 and sys.argv[1] == "compose":
        compose()
