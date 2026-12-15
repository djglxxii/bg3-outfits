"""Santa's Enchantress garment review renders (docs/garment-review.md section 4), after
tools/render_hello_owlie_garment_review.py: for one item, clay views on the body (front, back, both sides, three-quarter),
views with a colour per piece (the Marvelous Designer pattern pieces of the skirt), close-ups of every overlap, closure
and end, sections coloured by layer, and the item alone off the body. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/render_santa_enchantress_garment_review.py -- item=skirt out=<folder> [res=900] [only=<word>]

Then the labels (the system Python, with PIL):  python tools/render_santa_enchantress_garment_review.py label <folder> <build>

Renders are flipped to the game's handedness: her left is on the picture's right in a front view. No body region is
masked (the boots, which will mask the feet, are not built). Blender axes in the workbench: +x her left, +y front, z up,
metres. Back faces are culled, as the game draws the velvet; the fur's cards will be drawn two-sided in game.
"""
import sys
from pathlib import Path

SKIRT = ["SE_Skirt", "SE_SkirtFur", "SE_SkirtFurCards", "SE_SkirtPom", "SE_SkirtBow", "SE_SkirtBell", "SE_BeltLoops", "SE_Belt", "SE_Buckle", "SE_Briefs"]
BUSTIER = ["SE_Bustier", "SE_BustierFur", "SE_BustierFurCards", "SE_Frogs", "SE_BustierBows"]
BOOTS = ["SE_BootUpper", "SE_BootSole", "SE_BootStrap", "SE_BootBuckle", "SE_BootZip", "SE_Stocking", "SE_BootFur",
         "SE_BootFurCards", "SE_StockingBows", "SE_StockingBells"]
GLOVES = ["SE_Gloves"] + [n for n in ("SE_GloveFur", "SE_GloveFurCards") if n in __import__("bpy").data.objects]
ITEMS = {"skirt": SKIRT, "bustier": BUSTIER, "boots": BOOTS, "gloves": GLOVES, "choker": ["SE_Choker"],
         "gloves-choker": GLOVES + ["SE_Choker"]}
WITH = {"skirt": [], "bustier": SKIRT, "boots": [], "gloves": [], "choker": [], "gloves-choker": []}
PALETTE = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.2, .75, .8), (.3, .75, .35), (.95, .5, .75),
           (.6, .45, .25), (.9, .9, .9), (.15, .4, .2), (.7, .2, .6), (.5, .7, .95), (.95, .55, .2)]
# close-ups: name, target, view direction (from the target toward the camera), width in metres. A target is either
# (x, y, z) or ("on", piece, angle in degrees round the hips, height above the sole in m): the point where a ray from
# outside at that angle and height first meets that piece. Angles: 0 her left, 90 front, 180 her right, 270 back.
SLIT = 145.3
# boots: ("leg", piece, angle, height): as "on", but the ray comes from her left leg's axis at that height (0 her
# outer side, 90 front, 180 inner, 270 back)
CLOSE = {
    "choker": [
        ("front", (0, .035, 1.55), (0, 1, .1), .10),
        ("bell-side-on", (0, .04, 1.53), (1, 0, 0), .08),
        ("tab-and-rings", (0, .036, 1.553), (.3, 1, -.2), .03),
        ("tab-and-rings-side-on", (0, .036, 1.553), (1, 0, 0), .03),
        ("hook-back", (0, -.08, 1.57), (0, -1, .1), .06),
        ("from-above", (0, -.02, 1.60), (0, .1, 1), .16, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("section-front", (0, .033, 1.56), (1, 0, 0), .04, dict(cut=True, tags=True)),
    ],
    "gloves": [
        ("hand-back", (.60, .03, 1.12), (.3, .3, 1), .20),
        ("hand-palm", (.60, .03, 1.12), (-.3, -.1, -1), .20),
        ("fingers-side", (.62, .03, 1.10), (0, 1, 0), .16),
        ("elbow", (.378, -.049, 1.325), (0, -1, .2), .20),
        ("top-front", (.24, -.04, 1.41), (0, 1, .1), .20),
        ("top-under-arm", (.24, -.04, 1.38), (.2, .1, -1), .20),
        ("section-top", (.24, -.04, 1.41), (.82, 0, -.57), .16, dict(cut=True, tags=True)),
        ("section-forearm", (.47, -.02, 1.26), (.8, .1, -.55), .12, dict(cut=True, tags=True)),
        ("cuff-front", (.255, -.04, 1.40), (0, 1, .1), .16),
        ("cuff-back", (.255, -.04, 1.40), (0, -1, .1), .16),
        ("cuff-under-arm", (.255, -.04, 1.37), (-.3, 0, -1), .16),
        ("section-cuff", (.255, -.04, 1.40), (.82, 0, -.57), .14, dict(cut=True, tags=True)),
    ],
    "boots": [
        ("foot-side-on", ("leg", "SE_BootUpper", 0, .05), (1, 0, 0), .30),
        ("toe-front", ("leg", "SE_BootUpper", 90, .03), (.2, 1, .3), .14),
        ("heel-back", ("leg", "SE_BootSole", 270, .05), (.3, -1, .1), .16),
        ("sole-from-below", (.085, .03, -.05), (.1, .1, -1), .30, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("strap-and-buckle-outer", ("leg", "SE_BootStrap", 0, .389), (1, .1, 0), .12),
        ("strap-back", ("leg", "SE_BootStrap", 270, .389), (.2, -1, 0), .14),
        ("zip-inner", ("leg", "SE_BootZip", 180, .30), (-1, .1, 0), .20),
        ("cuff-front", ("leg", "SE_BootFur", 90, .465), (0, 1, .1), .18),
        ("cuff-back", ("leg", "SE_BootFur", 270, .465), (0, -1, .1), .18),
        ("cuff-from-above", ("leg", "SE_BootFur", 90, .50), (0, .4, 1), .18, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("band-bow-bell", ("leg", "SE_StockingBows", 50, .758), (.65, 1, 0), .14),
        ("band-bow-bell-side-on", ("leg", "SE_StockingBows", 50, .758), (1, -.6, 0), .14),
        ("bell-ring-close", ("leg", "SE_StockingBells", 50, .735), (.65, 1, .1), .06),
        ("band-back", ("leg", "SE_BootFur", 270, .758), (0, -1, 0), .18),
        ("section-cuff-rim", ("leg", "SE_BootFur", 90, .465), (1, 0, 0), .12, dict(cut=True, tags=True)),
        ("section-band", ("leg", "SE_BootFur", 90, .758), (1, 0, 0), .10, dict(cut=True, tags=True)),
        ("section-shaft-calf", ("leg", "SE_BootUpper", 90, .30), (0, 0, 1), .16, dict(cut=True, tags=True)),
    ],
    "bustier": [
        ("neckline-front", ("on", "SE_Bustier", 90, 1.40), (0, 1, .3), .30),
        ("neckline-side-under-arm", ("on", "SE_Bustier", 0, 1.36), (1, .1, .2), .20),
        ("frogs-front", ("on", "SE_Frogs", 90, 1.275), (0, 1, 0), .16),
        ("frog-side-on", ("on", "SE_Frogs", 90, 1.33), (1, .35, 0), .07),
        ("bow-her-left", ("on", "SE_BustierBows", 39, 1.19), (.6, 1, 0), .09),
        ("bow-her-left-side-on", ("on", "SE_BustierBows", 39, 1.19), (1, -.2, 0), .09),
        ("fur-centre-front-v", ("on", "SE_BustierFur", 90, 1.38), (0, 1, .3), .12),
        ("fur-ends-at-zip", ("on", "SE_BustierFur", 270, 1.38), (0, -1, .3), .10),
        ("fur-under-arm", ("on", "SE_BustierFur", 0, 1.39), (1, 0, .2), .12),
        ("hem-point", ("on", "SE_Bustier", 90, 1.17), (0, 1, -.3), .16),
        ("back", ("on", "SE_Bustier", 270, 1.28), (0, -1, 0), .30),
        ("section-front", ("on", "SE_Bustier", 90, 1.30), (1, 0, 0), .30, dict(cut=True, tags=True)),
        ("section-side", ("on", "SE_Bustier", 0, 1.30), (0, 1, 0), .30, dict(cut=True, tags=True)),
    ],
    "skirt": [
        ("slit-front", ("on", "SE_Skirt", SLIT, .93), (-.45, 1, .05), .24),
        ("slit-side-on", ("on", "SE_Skirt", SLIT, .93), (-1, .2, .05), .24),
        ("bow-and-bell-front", ("on", "SE_SkirtBow", SLIT, 1.025), (-.55, 1, .05), .14),
        ("bow-and-bell-side-on", ("on", "SE_SkirtBow", SLIT, 1.025), (-1, -.3, .05), .14),
        ("bow-from-above", ("on", "SE_SkirtBow", SLIT, 1.025), (-.4, .6, 1), .14),
        ("bell-ring-close", ("on", "SE_SkirtBell", SLIT, 1.005), (-.6, 1, .1), .06),
        ("bell-ring-side-on", ("on", "SE_SkirtBell", SLIT, 1.005), (-1, -.2, .1), .06),
        ("pom-pom-front", ("on", "SE_SkirtPom", SLIT, .845), (-.5, 1, 0), .10),
        ("pom-pom-side-on", ("on", "SE_SkirtPom", SLIT, .845), (-1, -.3, 0), .10),
        ("pom-pom-from-above", ("on", "SE_SkirtPom", SLIT, .845), (-.3, .4, 1), .10),
        ("hem-front", ("on", "SE_SkirtFur", 90, .885), (0, 1, 0), .40),
        ("hem-back", ("on", "SE_SkirtFur", 270, .885), (0, -1, 0), .40),
        ("hem-from-below", (0, -.02, .86), (0, .2, -1), .48),
        ("waistband-back-zip", ("on", "SE_Skirt", 270, 1.09), (0, -1, .1), .16),
        ("waistband-from-above", (0, -.02, 1.12), (0, .3, 1), .44, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("belt-loop-front-her-left", ("on", "SE_BeltLoops", 56.2, 1.07), (.6, 1, .05), .08),
        ("belt-loop-front-her-left-side-on", ("on", "SE_BeltLoops", 56.2, 1.07), (1, .1, .05), .08),
        ("belt-loop-side-her-left", ("on", "SE_BeltLoops", 0, 1.07), (1, .1, .05), .08),
        ("belt-loops-back", ("on", "SE_BeltLoops", 270, 1.07), (0, -1, .05), .16),
        ("buckle-front", ("on", "SE_Buckle", 90, 1.07), (0, 1, 0), .12),
        ("buckle-side-on", ("on", "SE_Buckle", 90, 1.07), (1, .25, 0), .10),
        ("belt-tongue-end", ("on", "SE_Belt", 45, 1.07), (.7, 1, 0), .10),
        ("section-buckle", ("on", "SE_Buckle", 90, 1.07), (1, 0, 0), .10, dict(cut=True, tags=True)),
        ("briefs-through-slit", ("on", "SE_Briefs", 140, .97), (-.6, 1, -.25), .16),
        ("briefs-from-below", (0, -.02, .90), (0, .05, -1), .30, dict(hide=["SE_Skirt", "SE_SkirtFur", "SE_SkirtFurCards"])),
        ("slit-apex-close", ("on", "SE_Skirt", SLIT, .99), (-.5, 1, -.2), .08, dict(hide=["SE_SkirtBow", "SE_SkirtBell"])),
        ("section-hem-her-left", ("on", "SE_SkirtFur", 0, .885), (0, 1, 0), .14, dict(cut=True, tags=True)),
        ("section-hem-back", ("on", "SE_SkirtFur", 270, .885), (1, 0, 0), .14, dict(cut=True, tags=True)),
        ("section-slit-edges", ("on", "SE_Skirt", SLIT, .92), (0, 0, 1), .12, dict(cut=True, tags=True)),
        ("section-waistband-back", ("on", "SE_Skirt", 270, 1.09), (1, 0, 0), .10, dict(cut=True, tags=True)),
        ("section-belt-loop-her-left", ("on", "SE_BeltLoops", 56.2, 1.07), (.83, -.56, 0), .08,
         dict(cut=True, tags=True)),
    ],
}


def label(folder, build):
    from PIL import Image, ImageDraw
    folder = Path(folder)
    shots = sorted(folder.glob("*.png"))
    for p in shots:
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0))
        d.text((8, 8), f"Santa's Enchantress {build} - {folder.name} - {p.stem}", fill=(255, 255, 255))
        im.save(p)
    print("labelled", len(shots))


def render(opts):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    item, out = opts["item"], Path(opts["out"])
    if not out.is_absolute():
        out = Path(__file__).resolve().parents[1] / out
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    body = next(o for o in bpy.data.objects if o.name.endswith("_NKD_Body_A_Mesh") and o.type == "MESH"
                and not o.name.startswith("live_"))
    if item == "boots":
        # the game hides the body inside the boot (the item's hide regions): a copy of the body cut 2 cm under the rim
        import bmesh as _bm
        cut = body.copy()
        cut.data = body.data.copy()
        for m_ in list(cut.modifiers):
            cut.modifiers.remove(m_)
        bpy.context.scene.collection.objects.link(cut)
        bm_ = _bm.new()
        bm_.from_mesh(cut.data)
        mw_ = body.matrix_world
        _bm.ops.delete(bm_, geom=[v for v in bm_.verts if (mw_ @ v.co).z < .462], context="VERTS")
        bm_.to_mesh(cut.data)
        bm_.free()
        body.hide_render = True
        body = cut
    pieces = [bpy.data.objects[n] for n in ITEMS[item]]
    worn = [bpy.data.objects[n] for n in WITH[item]] if opts.get("with", "1") != "0" else []
    other = not body.name.startswith("HUM_F_")

    # On another body, the top's and jacket's close-ups move with the garment: each target's nearest vertex of the item
    # on Body Type 1 (the source workbench, same topology), then that vertex's offset kept on its new place.
    src_pts = None
    carry_map = None
    if other and item == "jacket":
        # the jacket is draped again on the other body (stage D, 2026-12-08): new triangles, so no vertex pairs; each
        # target is carried by the body map instead (its closest body point carried, the offset turned)
        import sys as _sys
        _sys.path.insert(0, str(Path(__file__).resolve().parent))
        import refit_to_body as _rb
        _d = np.load(Path(__file__).resolve().parents[1] / opts.get("map", "reference/game/bodies/map_HUM_F_HUM_M.npz"))
        _s, _t = _rb.Surface(_rb.to_blender(_d["pos_a"]), _d["tris"]), _rb.Surface(_rb.to_blender(_d["pos_b"]), _d["tris"])
        carry_map = lambda p_: tuple(_rb.carry(np.array([p_]), _s, _t)[0][0])
    elif other and item != "boots":
        import numpy as _np
        src = Path(__file__).resolve().parents[1] / opts.get("source", "reference/game/workbench/hello-owlie-mdtest.blend")
        with bpy.data.libraries.load(str(src)) as (_a, _b):
            _b.objects = list(ITEMS[item])
        src_pts, new_pts = [], []
        for o in _b.objects:
            n_ = o.name.rsplit(".", 1)[0] if o.name not in ITEMS[item] else o.name
            src_pts.append(_np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]))
            new_pts.append(_np.array([tuple(bpy.data.objects[n_].matrix_world @ v.co) for v in bpy.data.objects[n_].data.vertices]))
            bpy.data.objects.remove(o)
        src_pts, new_pts = _np.concatenate(src_pts), _np.concatenate(new_pts)

    def placed(target):
        if target[0] == "leg":                 # her left leg: the ray from the leg's own axis at that height
            from mathutils.bvhtree import BVHTree
            import math as _m
            _, piece, ang, h = target
            o = bpy.data.objects[piece]
            me = o.data
            me.calc_loop_triangles()
            V = [o.matrix_world @ v.co for v in me.vertices]
            T = BVHTree.FromPolygons(V, [tuple(t.vertices) for t in me.loop_triangles], all_triangles=True)
            dvec = Vector((_m.cos(_m.radians(ang)), _m.sin(_m.radians(ang)), 0))
            z = h - 0.00676
            near = [v for v in V if v.x > 0 and abs(v.z - z) < .01] or [v for v in V if v.x > 0]
            c = Vector((sum(v.x for v in near) / len(near), sum(v.y for v in near) / len(near), z))
            hit = T.ray_cast(c + dvec * .25, -dvec, .25)[0]
            if hit is None:
                hit = T.find_nearest(c + dvec * .1)[0]
            return tuple(hit)
        if target[0] == "on":
            from mathutils.bvhtree import BVHTree
            import math as _m
            _, piece, ang, h = target
            o = bpy.data.objects[piece]
            me = o.data
            me.calc_loop_triangles()
            V = [o.matrix_world @ v.co for v in me.vertices]
            T = BVHTree.FromPolygons(V, [tuple(t.vertices) for t in me.loop_triangles], all_triangles=True)
            dvec = Vector((_m.cos(_m.radians(ang)), _m.sin(_m.radians(ang)), 0))
            c = Vector((0.0001, -0.0199, h - 0.00676))
            hit = T.ray_cast(c + dvec * .4, -dvec, .4)[0]
            if hit is None:
                hit = T.find_nearest(c + dvec * .2)[0]
            return tuple(hit)
        if carry_map is not None:
            return carry_map(target)
        if src_pts is not None:
            i = int(np.argmin(np.linalg.norm(src_pts - np.array(target), axis=1)))
            return tuple(new_pts[i] + (np.array(target) - src_pts[i]))
        if not (other and item == "boots"):
            return target
        x, y, z = target
        s = 1 if x >= 0 else -1
        return (s * (1.0791 * x * s - 0.0117 * y - 0.0023), 0.0707 * x * s + 1.2118 * y + 0.0144, z + 0.006)

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    CLAY, SKIN, GREY = mat("RV_Clay", (.82, .80, .76)), mat("RV_Skin", (.72, .58, .50)), mat("RV_Grey", (.45, .45, .47))
    COLS = [mat(f"RV_C{i}", c) for i, c in enumerate(PALETTE)]

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()

    TAGMATS = {}

    def paint_tags(o):
        # one colour per region tag (SE_Region), so a section shows each layer of a piece apart
        at = o.data.attributes.get("SE_Region")
        if at is None or at.domain != "FACE":
            return False
        vals = [0] * len(o.data.polygons)
        at.data.foreach_get("value", vals)
        tags = sorted(set(vals))
        o.data.materials.clear()
        for t in tags:
            if t not in TAGMATS:
                TAGMATS[t] = mat(f"RV_T{t}", PALETTE[(t * 7) % len(PALETTE)])
            o.data.materials.append(TAGMATS[t])
        o.data.polygons.foreach_set("material_index", [tags.index(v) for v in vals])
        o.data.update()
        return True

    def paint_md_pieces(o):
        # one colour per Marvelous Designer pattern piece (HO_MDPiece), for an MD garment's pieces views
        at = o.data.attributes.get("SE_Piece")
        if at is None or at.domain != "FACE":
            return False
        vals = [0] * len(o.data.polygons)
        at.data.foreach_get("value", vals)
        o.data.materials.clear()
        for k in range(max(vals) + 1):
            o.data.materials.append(COLS[k % len(COLS)])
        o.data.polygons.foreach_set("material_index", vals)
        o.data.update()
        return True

    def colours(piece_colours, by_tag=False):
        for i, o in enumerate(pieces):
            if piece_colours and by_tag and paint_tags(o):
                continue
            if piece_colours and not by_tag and paint_md_pieces(o):
                continue
            paint(o, COLS[i % len(COLS)] if piece_colours else CLAY)
        for o in worn:
            paint(o, GREY)
        paint(body, SKIN)

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    sh.show_backface_culling = True            # the game culls back faces: an open underside shows as a hole
    res = int(opts.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("RV_Cam", bpy.data.cameras.new("RV_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    def P(o):
        return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    allp = np.vstack([P(o) for o in pieces])
    lo, hi = allp.min(0), allp.max(0)
    centre = (lo + hi) / 2
    span = float(max(hi[2] - lo[2], hi[0] - lo[0]) * 1.15 + .05)

    def shoot(name, target, d, scale, shown, cut=False):
        for o in scene.objects:
            o.hide_render = o not in shown and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = (3.0 if cut else .1), 10
        sh.show_backface_culling = not cut         # a section shows the cut walls' insides
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    on = set(pieces) | set(worn) | {body}
    side = (1, .05, .05)
    colours(False)
    for name, d in (("clay-front", (0, 1, .05)), ("clay-back", (0, -1, .08)), ("clay-her-left", (1, .05, .05)),
                    ("clay-her-right", (-1, .05, .05)), ("clay-three-quarter", (.7, 1, .25)),
                    ("clay-three-quarter-back", (-.7, -1, .25))):
        shoot(name, centre, d, span, on)
    for name, d in (("alone-front", (0, 1, .05)), ("alone-back", (0, -1, .08)), ("alone-side", side),
                    ("alone-from-above", (.2, .5, 1))):
        shoot(name, centre, d, span, set(pieces))
    colours(True)
    shoot("pieces-front", centre, (.35, 1, .1), span, on)
    shoot("pieces-back", centre, (-.35, -1, .1), span, on)
    for name, target, d, width, *extra in CLOSE.get(item, []):
        if opts.get("only") and opts["only"] not in name:
            continue
        o_ = extra[0] if extra else {}
        shown = on - {body if n == "HUM_F_NKD_Body_A_Mesh" else bpy.data.objects[n] for n in o_.get("hide", ())}
        target = placed(target)
        colours(False)
        shoot(f"close-{name}", target, d, width, shown, o_.get("cut", False))
        colours(True, o_.get("tags", False))
        shoot(f"close-{name}-pieces", target, d, width, shown, o_.get("cut", False))
    print("RENDERED", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "label":
        label(sys.argv[2], sys.argv[3])
    else:
        args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        render(dict(a.split("=", 1) for a in args))
