"""The Harlequin Body Type 2 (HUM_M) garment review's renders (docs/garment-review.md section 4): for one item, clay
views on the body (front, back, both sides, three-quarter), views with a colour per piece, close-ups of every overlap,
closure and strap end, and the garment alone off the body. Never saves the workbench. Adapted from
render_harlequin_garment_review.py (Body Type 1).

  tools\bin\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_review.py -- item=trousers|boots|top|cravat out=<folder> [res=900]
      [match=<close-up name part>] [cull=0|1]

Then the labels (the system Python, with PIL):  python tools/render_harlequin_m_review.py label <folder> <build>
A render beside a crop of the source picture:
  python tools/render_harlequin_m_review.py compare <folder> <source.png> <shot name> <left,top,right,bottom>

item=cravat (2026-12-09): eight angles round him, clay and coloured by part (band, jabot, each worn piece its own
colour), close-ups, cut-aways, views with the waistcoat hidden, the cravat alone; drawn two-sided as the game draws
the suit's CHAR_BASE_AlphaTest_2S (cull=1 to cull).

Renders are flipped to the game's handedness: his left is on the picture's right in a front view. Blender axes in the
workbench: +x his left, +y front, z up, metres.
"""
import math
import sys
from pathlib import Path

BODY = "HUM_M_NKD_Body_A_Mesh"
ITEMS = {
    "trousers": ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"],
    "boots": ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"],
    "top": ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"],
    # the cravat alone as the reviewed item (2026-12-09, cut from Larian's garments): coloured by its two parts, the
    # band (HQM_Region 40) and the jabot (41); the suit it is worn with in its own colours
    "cravat": ["HQM_Cravat"],
    # r2 (2026-12-09, the user: the collar is the band): the stock is the shirt's collar in the cravat's black satin,
    # coloured as the band was (red); the jabot white
    "stock": ["HQM_Collar", "HQM_Cravat"],
}
CRAVATS = ("cravat", "stock")
WITH = {"trousers": [], "boots": ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"],
        "top": ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"],
        "cravat": ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Trousers", "HQM_Waistband",
                   "HQM_Belt", "HQM_Buckle"],
        "stock": ["HQM_Shirt", "HQM_Waistcoat", "HQM_Buttons", "HQM_Trousers", "HQM_Waistband",
                  "HQM_Belt", "HQM_Buckle"]}
REGION_COLOURS = {40: (.85, .25, .2), 41: (.95, .95, .95)}     # cravat: band red, jabot white
WORN_COLOURS = {"HQM_Shirt": (.35, .3, .7), "HQM_Collar": (.2, .75, .8), "HQM_Waistcoat": (.95, .75, .15),
                "HQM_Buttons": (.6, .45, .25)}
PALETTE = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.2, .75, .8), (.3, .75, .35), (.95, .5, .75),
           (.6, .45, .25), (.9, .9, .9)]
# close-ups: name, target (x, y, z), view direction (from the target toward the camera), width in metres
CLOSE = {
    "trousers": [
        ("buckle-front", (0, .156, 1.127), (0, 1, .05), .10),
        ("buckle-side-on", (0, .156, 1.127), (1, .25, .05), .08),
        ("buckle-from-above", (0, .156, 1.127), (.1, .4, 1), .08),
        ("tip-keeper-first-loop-his-left", (.06, .14, 1.13), (.45, 1, .1), .14),
        ("first-loop-over-tip-from-above", (.083, .126, 1.13), (.5, .6, 1), .07),
        ("loop-hip-his-left", (.13, -.015, 1.150), (1, -.1, .05), .08),
        ("loop-hip-his-right", (-.13, -.015, 1.150), (-1, -.1, .05), .08),
        ("loop-back", (0, -.13, 1.169), (0, -1, .1), .08),
        ("loop-back-side-on", (0, -.13, 1.169), (1, -.3, .05), .08),
        ("waistband-top-edge-front-from-above", (0, .14, 1.146), (0, .3, 1), .16),
        ("waistband-top-edge-back-from-above", (0, -.12, 1.186), (0, -.3, 1), .16),
        ("waistband-lower-edge-side", (.15, .0, 1.115), (1, .1, -.3), .12),
        ("crotch-front", (0, .07, .88), (0, 1, -.2), .24),
        ("seat", (0, -.12, 1.00), (0, -1, .05), .34),
        ("knee-his-left", (.10, .03, .57), (.4, 1, 0), .24),
        ("ankle-hem-his-left", (.10, -.02, .10), (.5, 1, .2), .18),
    ],
    # his left boot (+x); its outer side faces +x
    "boots": [
        ("buckle-outer-side", (.16, -.04, .155), (1, 0, .05), .09),
        ("buckle-from-front", (.16, -.04, .155), (.6, 1, .1), .09),
        ("buckle-from-above", (.16, -.04, .155), (1, .1, .8), .08),
        ("tab-keeper-tip-from-behind", (.15, -.08, .155), (.6, -1, .1), .10),
        ("strap-front", (.10, .02, .155), (0, 1, .1), .14),
        ("strap-anchor-inner-side", (.045, -.02, .155), (-1, .3, .05), .10),
        ("top-edge-from-above", (.10, -.04, .22), (.2, .4, 1), .16),
        ("top-edge-front", (.10, .0, .22), (0, 1, .3), .14),
        ("heel-outer-side", (.11, -.10, .03), (1, -.2, .05), .14),
        ("heel-from-behind", (.11, -.12, .03), (.2, -1, .1), .14),
        ("toe-from-front", (.11, .17, .03), (.2, 1, .25), .14),
        ("sole-underside", (.11, .04, .0), (.2, .1, -1), .36),
        ("boot-alone-his-left-outer", (.11, .02, .11), (1, .05, .05), .36),
        # his left boot's inner side, his right boot cut away by the camera's near plane (r4 showed his right boot)
        ("boot-alone-his-left-inner", (.11, .02, .11), (-1, .05, .05), .36, 2.9),
    ],
    "top": [
        ("knot-front", (0, .09, 1.60), (0, 1, .1), .12),
        ("knot-from-his-left", (0, .09, 1.60), (1, .3, .1), .12),
        ("knot-from-above", (0, .09, 1.60), (.1, .5, 1), .12),
        ("band-and-collar-back", (0, -.06, 1.68), (0, -1, .2), .16),
        ("band-and-collar-his-left", (.07, .0, 1.66), (1, .1, .15), .14),
        ("band-and-collar-his-right", (-.07, .0, 1.66), (-1, .1, .15), .14),
        ("collar-front-ends-under-knot", (0, .085, 1.60), (0, 1, -.6), .10),
        ("tails-ends", (0, .11, 1.49), (0, 1, .05), .12),
        ("tails-overlap-from-below", (0, .10, 1.55), (.2, .6, -1), .10),
        ("waistcoat-v-and-buttons", (0, .13, 1.30), (0, 1, .05), .26),
        ("waistcoat-lap-from-his-right", (0, .13, 1.30), (-1, .6, .05), .20),
        ("waistcoat-hem-points-over-belt", (0, .14, 1.13), (0, 1, -.1), .24),
        ("waistcoat-armhole-his-left", (.17, .0, 1.40), (1, .2, .1), .22),
        ("waistcoat-shoulder-and-neck-his-left", (.10, -.01, 1.60), (.5, .3, 1), .20),
        ("waistcoat-armhole-his-right", (-.17, .0, 1.40), (-1, .2, .1), .22),
        ("waistcoat-shoulder-and-neck-his-right", (-.10, -.01, 1.60), (-.5, .3, 1), .20),
        ("waistcoat-back", (0, -.12, 1.30), (0, -1, .05), .40),
        ("cuff-his-left", (.55, .0, 1.12), (.3, 1, .1), .16),
    ],
    "cravat": [
        ("jabot-front", (0, .14, 1.52), (0, 1, .05), .22),
        ("jabot-his-left-45", (0, .14, 1.52), (.707, .707, .05), .22),
        ("jabot-his-right-45", (0, .14, 1.52), (-.707, .707, .05), .22),
        ("jabot-side-his-left", (0, .10, 1.52), (1, .05, .05), .26),
        ("jabot-side-his-right", (0, .10, 1.52), (-1, .05, .05), .26),
        ("jabot-from-below", (0, .14, 1.50), (0, .6, -1), .24),
        ("jabot-from-above", (0, .12, 1.56), (0, .5, 1), .22),
        ("jabot-top-over-band", (0, .09, 1.61), (0, 1, .4), .12),
        ("band-front-his-left", (.05, .06, 1.62), (.6, 1, .15), .14),
        ("band-front-his-right", (-.05, .06, 1.62), (-.6, 1, .15), .14),
        ("band-side-his-left", (.08, 0, 1.66), (1, .05, .1), .14),
        ("band-side-his-right", (-.08, 0, 1.66), (-1, .05, .1), .14),
        ("band-back", (0, -.07, 1.68), (0, -1, .15), .16),
        ("band-back-his-left-135", (.05, -.05, 1.68), (.707, -.707, .15), .16),
        ("band-back-his-right-225", (-.05, -.05, 1.68), (-.707, -.707, .15), .16),
        ("band-from-above", (0, 0, 1.68), (0, .15, 1), .22),
        ("under-waistcoat-his-left", (.04, .15, 1.48), (1, .6, .1), .12),
        ("under-waistcoat-his-right", (-.04, .15, 1.48), (-1, .6, .1), .12),
        ("under-waistcoat-lower-front", (0, .155, 1.44), (0, 1, 0), .10),
    ],
}


CLOSE["stock"] = [(n.replace("band", "stock"), *r) for n, *r in CLOSE["cravat"]]


# cut-aways: name, target, view direction, width, how far in front of the target the cut plane lies (m)
CUTS = {
    "trousers": [
        ("waist-centre-front-from-his-left", (0, .15, 1.13), (1, 0, 0), .09, 0.0),
        ("waist-side-his-left-from-front", (.15, .0, 1.15), (0, 1, 0), .09, 0.0),
        ("waist-centre-back-from-his-left", (0, -.12, 1.17), (1, 0, 0), .09, 0.0),
        ("hem-his-left-from-his-left", (.10, -.02, .14), (1, 0, 0), .12, 0.0),
    ],
    "boots": [
        ("shaft-his-left-from-his-left", (.099, -.04, .14), (1, 0, 0), .24, 0.0),
        ("shaft-his-left-from-front", (.099, -.04, .14), (0, 1, 0), .24, 0.0),
        ("foot-his-left-from-his-left", (.11, .03, .06), (1, 0, 0), .36, 0.0),
    ],
    "top": [
        ("neck-centre-from-his-left", (0, .0, 1.62), (1, 0, 0), .26, 0.0),
        ("neck-side-his-left-from-front", (.07, .0, 1.64), (0, 1, 0), .14, 0.0),
        ("waistcoat-front-from-his-left", (0, .12, 1.30), (1, 0, 0), .30, 0.0),
    ],
    "cravat": [
        ("centre-from-his-left", (0, .08, 1.55), (1, 0, 0), .26, 0.0),
        ("jabot-under-front-his-left-from-his-left", (.035, .12, 1.49), (1, 0, 0), .14, 0.0),
        ("jabot-under-front-his-right-from-his-right", (-.035, .12, 1.49), (-1, 0, 0), .14, 0.0),
        ("jabot-under-fronts-from-above", (0, .14, 1.47), (0, 0, 1), .14, 0.0),
        ("band-side-his-left-from-front", (.07, 0, 1.65), (0, 1, 0), .14, 0.0),
        ("band-back-from-his-left", (0, -.06, 1.68), (1, 0, 0), .14, 0.0),
        ("band-front-side-his-left-from-front", (.05, .05, 1.62), (0, 1, 0), .12, 0.0),
    ],
}
CUTS["stock"] = [(n.replace("band", "stock"), *r) for n, *r in CUTS["cravat"]]
# shots with some worn pieces hidden (name, target, direction, width, hidden pieces): what lies under them
HIDDEN = {
    "cravat": [
        ("no-waistcoat-front", (0, .14, 1.52), (0, 1, .05), .24, ["HQM_Waistcoat", "HQM_Buttons"]),
        ("no-waistcoat-his-left-45", (0, .14, 1.52), (.707, .707, .05), .24, ["HQM_Waistcoat", "HQM_Buttons"]),
        ("no-waistcoat-side-his-left", (0, .10, 1.52), (1, .05, .05), .26, ["HQM_Waistcoat", "HQM_Buttons"]),
    ],
}

HIDDEN["stock"] = HIDDEN["cravat"]


def label(folder, build):
    from PIL import Image, ImageDraw
    folder = Path(folder)
    shots = sorted(folder.glob("*.png"))
    for p in shots:
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0))
        d.text((8, 8), f"Harlequin BT2 {build} - {folder.name} - {p.stem}", fill=(255, 255, 255))
        im.save(p)
    print("labelled", len(shots))


def compare(folder, source, shot, box):
    """One render beside a crop of the source picture (box: left,top,right,bottom in the source's pixels), same
    height, written as compare-source-<shot>.png in the folder (the system Python, with PIL)."""
    from PIL import Image
    folder = Path(folder)
    src = Image.open(source).convert("RGB").crop(tuple(int(v) for v in box.split(",")))
    ren = Image.open(folder / f"{shot}.png").convert("RGB")
    src = src.resize((round(src.width * ren.height / src.height), ren.height), Image.LANCZOS)
    out = Image.new("RGB", (src.width + ren.width + 12, ren.height), (255, 255, 255))
    out.paste(src, (0, 0))
    out.paste(ren, (src.width + 12, 0))
    out.save(folder / f"compare-source-{shot}.png")
    print("wrote", folder / f"compare-source-{shot}.png")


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
    body = bpy.data.objects[BODY]
    pieces = [bpy.data.objects[n] for n in ITEMS[item]]
    worn = [bpy.data.objects[n] for n in WITH[item]]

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

    RCOLS = {k: mat(f"RV_R{k}", c) for k, c in REGION_COLOURS.items()}
    WCOLS = {n: mat(f"RV_W{n}", c) for n, c in WORN_COLOURS.items()}

    regions = {}                                 # read once, before any render (after one, the attribute reads empty)
    for o in pieces:
        attr = o.data.attributes.get("HQM_Region")
        regions[o.name] = [d.value for d in attr.data] if attr is not None else None

    def paint_regions(o):
        if item == "stock" and o.name == "HQM_Collar":       # the stock: one part
            paint(o, RCOLS[40])
            return
        o.data.materials.clear()
        keys = sorted(RCOLS)
        for k in keys:
            o.data.materials.append(RCOLS[k])
        vals = regions[o.name] or [keys[0]] * len(o.data.polygons)
        o.data.polygons.foreach_set("material_index", [keys.index(v) if v in keys else 0 for v in vals])
        o.data.update()

    def colours(piece_colours):
        for i, o in enumerate(pieces):
            if piece_colours and item in CRAVATS:
                paint_regions(o)
            else:
                paint(o, COLS[i % len(COLS)] if piece_colours else CLAY)
        for o in worn:
            paint(o, WCOLS[o.name] if piece_colours and item in CRAVATS and o.name in WCOLS else GREY)
        paint(body, SKIN)

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    # the game culls back faces on a one-sided shader: an open underside shows as a hole. The suit's shader is
    # CHAR_BASE_AlphaTest_2S (projects/harlequin-motley/art/material.json), drawn from both sides: cull=0 shows it so.
    cull = opts.get("cull", "0" if item in CRAVATS else "1") == "1"
    sh.show_backface_culling = cull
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

    def shoot(name, target, d, scale, shown, near=.1):
        for o in scene.objects:
            o.hide_render = o not in shown and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = near, 10
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # The body regions the item hides in game (outfit-art-workflow.md, "Body hide regions"): Thighs 185, knees 15,
    # shins 36, feet 150. mask=185,15,36 (the trousers); mask=none shows the whole body.
    MASKS = {"trousers": "185,15,36", "boots": "150,185,15,36", "top": "50,30,65,80,110,130",
             "cravat": "50,30,65,80,110,130", "stock": "50,30,65,80,110,130"}
    m_opt = opts.get("mask", MASKS.get(item, "none"))
    if m_opt != "none":
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import meshlib as ml_
        hide_codes = [int(c) for c in m_opt.split(",")]
        code = ml_.body_region_codes(body, hide_codes[0])
        hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in hide_codes)}
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
        bm.to_mesh(body.data)
        bm.free()
    on = set(pieces) | set(worn) | {body}
    side = (1, .05, .05)
    match = opts.get("match")
    if match:                                                    # only the close-ups whose names hold it, for a quick look
        for name, target, d, width, *near in CLOSE[item]:
            if match in name:
                colours(False)
                shoot(f"close-{name}", target, d, width, on, *near)
        print("RENDERED", out)
        return
    colours(False)
    if item in CRAVATS:                                          # eight angles round him, clay and coloured by part
        span = .42
        eight = [(f"{k:03d}-" + nm, (math.sin(math.radians(k)), math.cos(math.radians(k)), .12)) for k, nm in
                 ((0, "front"), (45, "front-his-left"), (90, "his-left"), (135, "back-his-left"), (180, "back"),
                  (225, "back-his-right"), (270, "his-right"), (315, "front-his-right"))]
        for name, d in eight:
            shoot("clay-" + name, centre, d, span, on)
        colours(True)
        for name, d in eight:
            shoot("pieces-" + name, centre, d, span, on)
        colours(False)
        for name, target, d, width, hide in HIDDEN.get(item, []):
            shoot(f"hidden-{name}", target, d, width, on - {bpy.data.objects[n] for n in hide})
    for name, d in (() if item in CRAVATS else (
                    ("clay-front", (0, 1, .05)), ("clay-back", (0, -1, .08)), ("clay-his-left", (1, .05, .05)),
                    ("clay-his-right", (-1, .05, .05)), ("clay-three-quarter", (.7, 1, .25)),
                    ("clay-three-quarter-back", (-.7, -1, .25)))):
        shoot(name, centre, d, span, on)
    alone = (("alone-front", (0, 1, .05)), ("alone-back", (0, -1, .08)), ("alone-side", side),
             ("alone-from-above", (.2, .5, 1)))
    if item in CRAVATS:
        alone += (("alone-front-his-left-45", (.707, .707, .1)), ("alone-from-below", (0, .5, -1)),
                  ("alone-side-his-right", (-1, .05, .05)))
    for name, d in alone:
        shoot(name, centre, d, span, set(pieces))
    if item in CRAVATS:
        colours(True)
        for name, d in alone:
            shoot(name + "-pieces", centre, d, span, set(pieces))
    colours(True)
    if item not in CRAVATS:
        shoot("pieces-front", centre, (.35, 1, .1), span, on)
        shoot("pieces-back", centre, (-.35, -1, .1), span, on)
        shoot("pieces-his-left", centre, (1, .05, .05), span, on)
        shoot("pieces-his-right", centre, (-1, .05, .05), span, on)
    for name, target, d, width, *near in CLOSE[item]:
        colours(False)
        shoot(f"close-{name}", target, d, width, on, *near)
        colours(True)
        shoot(f"close-{name}-pieces", target, d, width, on, *near)
    # cut-aways: the near clip set at a plane, culling off, one colour per piece, so the joins no outside view shows
    # (the trousers' top turned under the waistband, the belt over it, the hem's turned facing) can be read
    sh.show_backface_culling = False
    colours(True)
    for name, target, d, width, cut in CUTS.get(item, []):
        dd = Vector(d).normalized()
        for o in scene.objects:
            o.hide_render = o not in on and o is not cam
        cam.location = Vector(target) + dd * 3
        cam.rotation_euler = (-dd).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = width
        cam.data.clip_start, cam.data.clip_end = 3 - cut, 10
        cam.scale = (-1, 1, 1)
        scene.render.filepath = str(out / f"cut-{name}.png")
        bpy.ops.render.render(write_still=True)
    print("RENDERED", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "label":
        label(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 1 and sys.argv[1] == "compare":
        compare(*sys.argv[2:6])
    else:
        args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        render(dict(a.split("=", 1) for a in args))
