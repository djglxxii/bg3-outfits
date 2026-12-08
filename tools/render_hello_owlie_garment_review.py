"""The Hello Owlie garment review's renders (docs/garment-review.md §4), after the fact (2026-12-06): for one item,
clay views on the body (front, back, both sides, three-quarter), views with a colour per piece, close-ups of every
overlap, closure and strap end, and the garment alone off the body; each picture labelled with the build. Never saves
the workbench. After tools/render_harlequin_garment_review.py.

  tools\bin\blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/render_hello_owlie_garment_review.py -- item=top|jacket|boots out=<folder> [res=900] [with=0]

On another body's workbench (hello-owlie-m.blend, Body Type 2, 2026-12-07) the body is whichever *_NKD_Body_A_Mesh the
file holds; with=0 leaves out the pieces worn with the item (not yet fitted there). The top's and jacket's close-ups follow
the garment (each target's nearest item vertex on the source workbench, source=<blend>, read at its new place). The boots' close-ups are placed
through the boot refit's foot fit there (x' = 1.079 x - 0.012 y, y' = 0.071 x + 1.212 y + 0.014, its left foot).

Then the labels (the system Python, with PIL):  python tools/render_hello_owlie_garment_review.py label <folder> <build>

Renders are flipped to the game's handedness: her left is on the picture's right in a front view. Blender axes in the
workbench: +x her left, +y front, z up, metres.
"""
import sys
from pathlib import Path

TOP = ["HO_CropTop", "HO_Mascot", "HO_Cutoffs", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly", "HO_Yoke", "HO_BackPockets",
       "HO_Loops", "HO_PocketBags", "HO_Fringe", "HO_Belt", "HO_Buckle", "HO_Eyelets", "HO_Garters", "HO_GarterMetal",
       "HO_Hearts"]
ITEMS = {
    "top": TOP,
    "jacket": ["HO_Jacket", "HO_JacketMascot"],
    "jacketmd": ["HOM_Jacket", "HOM_JacketMascot"],      # the MD test item (tools/create_hello_owlie_jacket_mdtest.py)
    "boots": ["HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot", "HO_BootFur", "HO_PomPoms"],
}
WITH = {"top": ITEMS["boots"], "jacket": TOP + ITEMS["boots"], "jacketmd": TOP + ITEMS["boots"], "boots": TOP}
PALETTE = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.2, .75, .8), (.3, .75, .35), (.95, .5, .75),
           (.6, .45, .25), (.9, .9, .9), (.15, .4, .2), (.7, .2, .6), (.5, .7, .95), (.95, .55, .2)]
# close-ups: name, target (x, y, z), view direction (from the target toward the camera), width in metres
CLOSE = {
    "top": [
        ("croptop-neck-front", (0, .07, 1.46), (0, 1, .15), .30),
        ("croptop-cleavage-and-mascot", (0, .1, 1.38), (0, 1, 0), .20),
        ("croptop-mascot-side-on", (0, .1, 1.38), (1, .25, 0), .20),
        ("croptop-armhole-her-left", (.13, 0, 1.44), (1, .1, .1), .24),
        ("croptop-shoulder-from-above", (0, 0, 1.54), (0, .3, 1), .42),
        ("croptop-back", (0, -.08, 1.42), (0, -1, .1), .36),
        ("croptop-hem-front-from-below", (0, .08, 1.28), (0, .8, -.5), .34),
        ("croptop-hem-side-her-left", (.13, 0, 1.29), (1, .1, -.1), .24),
        ("belt-buckle-front", (0, .12, 1.13), (0, 1, .1), .22),
        ("belt-buckle-side-on", (0, .12, 1.13), (1, .3, .1), .22),
        ("belt-tail-and-loops-her-left", (.10, .09, 1.13), (.7, 1, .1), .22),
        ("belt-back", (0, -.09, 1.14), (0, -1, .1), .32),
        ("belt-from-above", (0, 0, 1.17), (0, .3, 1), .40),
        ("shorts-waist-from-above-front", (0, .08, 1.17), (0, .5, 1), .30),
        ("garter-hanger-her-left-front", (.09, .115, 1.05), (.1, 1, .05), .14),
        ("garter-hanger-her-left-side-on", (.09, .115, 1.05), (1, .1, .05), .14),
        ("garter-strap-mid-her-left-side-on", (.09, .095, .90), (1, .1, .05), .20),
        ("garter-oring-her-left-front", (.09, .085, .765), (.1, 1, .05), .14),
        ("garter-oring-her-left-side-on", (.09, .085, .765), (1, .1, .05), .14),
        ("garter-oring-her-left-from-above", (.09, .085, .765), (.3, .6, 1), .14),
        ("thigh-band-back-her-left", (.10, -.09, .77), (0, -1, .05), .16),
        ("thigh-band-from-below-her-left", (.10, 0, .75), (.2, .3, -1), .22),
        ("shorts-front-pockets-fly", (0, .11, 1.05), (0, 1, 0), .30),
        ("shorts-fly-close", (0, .118, 1.06), (.15, 1, .05), .12),
        ("shorts-fly-side-on", (0, .118, 1.06), (1, .35, .05), .12),
        # the strap's top behind the large heart: the hearts and the chain hidden (a 5th field: what to hide)
        ("garter-strap-top-hearts-hidden-front", (.09, .11, 1.03), (.1, 1, .05), .10, dict(hide=["HO_Hearts"])),
        ("garter-strap-top-hearts-hidden-side-on", (.09, .11, 1.03), (1, .1, .05), .10, dict(hide=["HO_Hearts"])),
        ("garter-tab-belt-hidden-side-on", (.09, .115, 1.08), (1, .1, .05), .08,
         dict(hide=["HO_Belt", "HO_Eyelets", "HO_Buckle"])),
        ("garter-tab-belt-hidden-front", (.09, .115, 1.08), (.1, 1, .05), .08, dict(hide=["HO_Belt", "HO_Eyelets", "HO_Buckle"])),
        # sections (the camera's near plane through the target), coloured by region in the -pieces twin
        ("section-waist-front-side-on", (0, .10, 1.13), (1, 0, 0), .10, dict(cut=True, tags=True)),
        ("section-fly-from-above", (0, .10, 1.05), (0, .05, 1), .14, dict(cut=True, tags=True)),
        ("section-leg-hem-her-left", (.10, 0, .93), (0, 1, 0), .18, dict(cut=True, tags=True)),
        ("section-thigh-band-her-left", (.10, 0, .775), (0, 1, 0), .16, dict(cut=True, tags=True)),
        ("section-croptop-side-her-left", (.10, 0, 1.40), (0, 1, 0), .34, dict(cut=True, tags=True)),
        ("garter-strap-top-from-behind-shorts-hidden", (.09, .10, 1.03), (.15, -1, .05), .10,
         dict(hide=["HUM_F_NKD_Body_A_Mesh", "HO_Cutoffs", "HO_PocketBags", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly",
                    "HO_Fringe", "HO_Yoke", "HO_BackPockets", "HO_Belt", "HO_Loops", "HO_Eyelets", "HO_Buckle"])),
        ("shorts-heart-cutout-her-left", (.142, .085, .968), (.3, 1, 0), .12),
        ("shorts-leg-hem-her-left", (.10, 0, .92), (1, .3, -.1), .26),
        ("shorts-leg-openings-from-below", (0, 0, .90), (0, .3, -1), .38),
        ("shorts-back-seat", (0, -.10, 1.0), (0, -1, 0), .36),
        ("shorts-crotch-from-below-front", (0, .02, .93), (0, .6, -1), .22),
    ],
    "jacket": [
        ("collar-front", (0, .08, 1.53), (0, 1, .2), .32),
        ("collar-her-left", (.08, 0, 1.55), (1, .3, .2), .30),
        ("collar-from-above", (0, 0, 1.60), (0, .3, 1), .42),
        ("collar-back", (0, -.08, 1.56), (0, -1, .2), .30),
        ("front-edge-her-left", (.06, .10, 1.36), (.3, 1, 0), .32),
        ("front-edge-her-left-side-on", (.06, .10, 1.36), (1, .2, 0), .32),
        ("hem-band-front", (0, .10, 1.20), (0, 1, -.2), .40),
        ("hem-from-below", (0, 0, 1.17), (0, .3, -1), .50),
        ("hem-back", (0, -.10, 1.20), (0, -1, -.1), .40),
        ("armpit-her-left-front", (.17, .02, 1.42), (.5, 1, -.3), .22),
        ("armpit-her-left-from-below", (.17, 0, 1.40), (.3, .3, -1), .22),
        ("shoulder-her-left", (.20, 0, 1.50), (.3, .3, 1), .30),
        ("cuff-her-left", (.50, 0, 1.23), (.4, 1, 0), .18),
        ("cuff-her-left-end-on", (.52, 0, 1.23), (1, 0, -.1), .16),
        ("back-mascot", (0, -.12, 1.35), (0, -1, 0), .36),
        ("back-mascot-side-on", (0, -.12, 1.35), (1, -.4, 0), .30),
        ("inside-front-her-left", (.06, .06, 1.38), (-.6, 1, .2), .32),
    ],
    "jacketmd": [
        ("collar-front", (0, .08, 1.55), (0, 1, .2), .32),
        ("collar-her-left", (.08, 0, 1.56), (1, .3, .2), .30),
        ("collar-from-above", (0, 0, 1.62), (0, .3, 1), .42),
        ("collar-back", (0, -.08, 1.57), (0, -1, .2), .30),
        ("collar-ends-and-zip-top", (0, .09, 1.52), (.2, 1, .3), .16),
        ("front-edge-her-left", (.06, .10, 1.36), (.3, 1, 0), .32),
        ("front-edge-her-left-side-on", (.06, .10, 1.36), (1, .2, 0), .32),
        ("hem-band-front", (0, .10, 1.20), (0, 1, -.2), .40),
        ("hem-band-end-her-left", (.06, .10, 1.20), (.4, 1, -.3), .14),
        ("hem-from-below", (0, 0, 1.17), (0, .3, -1), .50),
        ("hem-back", (0, -.10, 1.20), (0, -1, -.1), .40),
        ("armpit-her-left-front", (.17, .02, 1.42), (.5, 1, -.3), .22),
        ("armpit-her-left-from-below", (.17, 0, 1.40), (.3, .3, -1), .22),
        ("side-her-left-under-arm", (.16, -.02, 1.33), (1, -.3, 0), .26),
        ("shoulder-her-left", (.20, 0, 1.50), (.3, .3, 1), .30),
        ("cuff-her-left", (.57, 0, 1.21), (.4, 1, 0), .18),
        ("cuff-her-left-end-on", (.60, 0, 1.20), (1, 0, -.1), .16),
        ("cuff-her-right", (-.57, 0, 1.21), (-.4, 1, 0), .18),
        ("back-mascot", (0, -.12, 1.35), (0, -1, 0), .36),
        ("back-mascot-side-on", (0, -.12, 1.35), (1, -.4, 0), .30),
        ("back-upper-her-left", (.08, -.12, 1.45), (.2, -1, .1), .26),
        ("inside-front-her-left", (.06, .06, 1.38), (-.6, 1, .2), .32),
        ("section-front-edge-her-left", (.06, .08, 1.36), (0, 0, 1), .18, {"cut": True, "tags": True}),
        ("section-collar-her-left", (.05, 0, 1.56), (1, 0, 0), .20, {"cut": True, "tags": True}),
        ("section-hem-band-front", (.08, .08, 1.20), (1, 0, 0), .14, {"cut": True, "tags": True}),
    ],
    "boots": [
        ("fur-cuff-her-left", (.10, -.04, .36), (1, 0, .1), .30),
        ("fur-cuff-from-above", (.10, -.04, .40), (.3, .3, 1), .30),
        ("fur-cuff-front", (.10, .05, .36), (0, 1, .1), .30),
        ("cord-knot-her-left", (.172, -.025, .29), (1, 0, 0), .12),
        ("cord-knot-her-left-from-front", (.172, -.025, .29), (.4, 1, .1), .12),
        ("cord-under-cuff-back", (.10, -.10, .29), (0, -1, .1), .24),
        ("pom-poms-her-left", (.19, -.02, .21), (1, .2, 0), .14),
        ("pom-poms-from-behind", (.19, -.02, .21), (.3, -1, 0), .14),
        ("toe-mascot-front", (.10, .07, .15), (0, 1, .2), .16),
        ("toe-mascot-side-on", (.10, .07, .15), (1, .3, 0), .16),
        ("toe-front", (.10, .15, .05), (0, 1, .2), .26),
        ("sole-side-her-left", (.10, 0, .02), (1, 0, .05), .36),
        ("sole-from-below", (.10, 0, 0), (0, .3, -1), .36),
        ("heel-back", (.10, -.10, .10), (0, -1, .1), .30),
        ("inner-side-her-left", (.10, -.02, .18), (-1, .1, .05), .36),
        # cut-aways: the camera's near plane through the target, back faces drawn, to show how the cuff meets the shaft
        ("section-cuff-front-to-back", (.10, -.02, .36), (1, 0, 0), .20, dict(cut=True, tags=True, hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("section-cuff-side-to-side", (.10, -.02, .36), (0, 1, 0), .20, dict(cut=True, tags=True, hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("section-cuff-side-to-side-close", (.165, -.02, .345), (0, 1, 0), .07, dict(cut=True, tags=True, hide=["HUM_F_NKD_Body_A_Mesh"])),
        ("strip-under-patch-grazing", (.10, .06, .22), (.9, .35, -.1), .16),
        ("strip-top-under-cuff-grazing", (.10, .06, .30), (.9, .35, .05), .14),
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
        d.text((8, 8), f"Hello Owlie {build} - {folder.name} - {p.stem}", fill=(255, 255, 255))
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
        # one colour per region tag (HO_Region), so a section shows each layer of a piece apart
        at = o.data.attributes.get("HO_Region")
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
        at = o.data.attributes.get("HO_MDPiece")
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

    if True:                       # every item is worn with the boots, which mask the feet in game (material.json)
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import meshlib as ml_
        code = ml_.body_region_codes(body, 150)
        hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in (150,))}
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
        bm.to_mesh(body.data)
        bm.free()
    if item in ("jacket", "jacketmd"):            # the item masks upperarm and lowerarm in game: drop the arm inside each sleeve
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(.16 < abs(v.co.x) < .50 and v.co.z > 1.15 for v in f.verts)],
                         context="FACES")
        bm.to_mesh(body.data)
        bm.free()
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
    for name, target, d, width, *extra in CLOSE[item]:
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
