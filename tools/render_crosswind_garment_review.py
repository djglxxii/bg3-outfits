"""Crosswind garment review renders (docs/garment-review.md section 4), after
tools/render_santa_enchantress_garment_review.py: for one item, clay views on the body (front, back, both sides,
three-quarter), views with a colour per piece and per region (shell, binding band, rim, facing), close-ups of every
edge and opening, sections coloured by layer, and the item alone off the body. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/render_crosswind_garment_review.py -- item=suit-top out=<folder> [res=900] [only=<word>]

Then the labels (the system Python, with PIL):  python tools/render_crosswind_garment_review.py label <folder> <build>

Renders are flipped to the game's handedness: her left is on the picture's right in a front view. Workbench axes:
+x her left, +y front, z up, metres. Back faces are culled, as the game draws the cloth.
"""
import sys
from pathlib import Path

ITEMS = {"suit-top": ["CW_SuitTop", "CW_SuitCollar"], "suit-topm": ["CW_SuitTopM"],
         "jacket": ["CW_Jacket", "CW_JacketCollar", "CW_JacketCuffs", "CW_JacketHardware"]}
WITH = {"suit-top": [], "jacket": ["CW_SuitTop", "CW_SuitCollar"]}
TAG_ATTR = "CW_Region"
PALETTE = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.2, .75, .8), (.3, .75, .35), (.95, .5, .75),
           (.6, .45, .25), (.9, .9, .9), (.15, .4, .2), (.7, .2, .6), (.5, .7, .95), (.95, .55, .2)]
# close-ups: name, target (x, y, z), view direction (from the target toward the camera), width in metres
CLOSE = {
    "jacket": [
        ("collar-front", (0, .03, 1.55), (.2, 1, .2), .24),
        ("collar-back", (0, -.06, 1.56), (0, -1, .2), .24),
        ("collar-from-above", (0, -.01, 1.58), (0, .15, 1), .30),
        ("collar-end-left", (.05, .06, 1.53), (.6, .8, .2), .12),
        ("chest-tab-left", (.095, .13, 1.475), (.2, 1, .1), .10),
        ("chest-tab-right", (-.105, .13, 1.475), (-.2, 1, .1), .10),
        ("chest-tab-right-low", (-.065, .15, 1.44), (-.2, 1, .1), .10),
        ("front-edges", (0, .1, 1.40), (0, 1, 0), .40),
        ("zip-slider", (.083, .15, 1.225), (.3, 1, -.2), .09),
        ("hem-ring-left", (.135, .0, 1.225), (1, .15, 0), .10),
        ("hem-ring-right", (-.13, .0, 1.225), (-1, .15, 0), .10),
        ("hem-back", (0, -.08, 1.25), (0, -1, -.1), .40),
        ("cuff-left-outside", (.44, -.07, 1.32), (.7, -.2, .1), .14),
        ("cuff-left-front", (.42, .0, 1.32), (.2, 1, .1), .14),
        ("cuff-right-outside", (-.44, -.05, 1.33), (-.7, -.2, .1), .14),
        ("cuff-left-from-below", (.43, -.02, 1.30), (.3, .1, -1), .14, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("armpit-left", (.17, .0, 1.38), (.5, .3, -.8), .22),
        ("inside-from-below", (0, 0, 1.30), (0, .1, -1), .50, dict(hide=["HUM_F_NKD_Body_A_Mesh", "CW_SuitTop", "CW_SuitCollar"])),
        ("section-front", (.09, .1, 1.40), (1, 0, 0), .10, dict(cut=True, tags=True)),
        ("section-sleeve", (.30, 0, 1.40), (0, 1, 0), .14, dict(cut=True, tags=True)),
    ],
    "suit-top": [
        ("collar-front", (0, .02, 1.54), (0, 1, .15), .20),
        ("collar-back", (0, -.07, 1.56), (0, -1, .15), .20),
        ("collar-side-on", (.05, -.02, 1.55), (1, 0, .1), .20),
        ("collar-from-above", (0, -.02, 1.56), (0, .15, 1), .24),
        ("collar-inside-from-above", (0, -.02, 1.56), (0, .15, 1), .24, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("collar-foot-three-quarter", (.05, .02, 1.53), (.7, .7, .3), .18),
        ("section-collar-front", (0, .04, 1.54), (1, 0, 0), .08, dict(cut=True, tags=True)),
        ("section-collar-side", (.06, -.02, 1.56), (0, 1, 0), .08, dict(cut=True, tags=True)),
        ("armhole-side-on", (.12, -.005, 1.43), (1, 0, 0), .22),
        ("armhole-front", (.12, .03, 1.44), (.3, 1, .1), .20),
        ("armhole-back", (.12, -.06, 1.44), (.3, -1, .1), .20),
        ("armhole-from-below", (.12, -.005, 1.40), (.5, 0, -1), .20, dict(hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("section-armhole", (.13, 0, 1.39), (0, 1, 0), .05, dict(cut=True, tags=True)),
        ("hip-side-on", (.13, 0, 1.08), (1, 0, 0), .26),
        ("leg-front", (.06, .08, 1.03), (.3, 1, -.1), .20),
        ("crotch-from-below", (0, 0, .96), (0, .1, -1), .18),
        ("seat-back", (0, -.11, 1.03), (0, -1, -.05), .24),
        ("section-leg", (.137, 0, 1.145), (0, 1, 0), .05, dict(cut=True, tags=True)),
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
        d.text((8, 8), f"Crosswind {build} - {folder.name} - {p.stem}", fill=(255, 255, 255))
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
        # one colour per region tag (TAG_ATTR), so a section shows each layer of a piece apart
        at = o.data.attributes.get(TAG_ATTR)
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
        render(dict(a.split("=", 1) for a in args if "=" in a and not a.startswith("--")))
