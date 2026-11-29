"""Review sheet for Mosh Pit pieces in the workbench (Workbench engine, never saves).

Two steps. In Blender, after a generator in the same session or on the saved workbench, it renders the panels
into <dir>; then the system Python composes the labelled sheet from them:
  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      [--python tools/create_mosh_pit_cutoffs.py] --python tools/render_mosh_pit_review.py
      -- --dir=<panel dir> --pieces=MP_Cutoffs[,...] [--panels=cutoffs] [--heat=MP_Cutoffs]
  python tools/render_mosh_pit_review.py --compose --dir=<panel dir> --out=<sheet.png>

Every panel is flipped left to right, so it reads as a photo would: the workbench is mirror-handed (+x is the
wearer's left), and a Blender front view puts her right hand on the picture's right. In the front views her
right leg is on the picture's left.

Overlay panels lay the fit diagram's line art (reference/game/mosh-pit/01-body-fit-diagram.png, ignored by Git) over
the render at the diagram's scale: cutoffs lines yellow, belt lines magenta. The diagram is 1 px = 1 mm with
heights over the bare sole (H0 under z 0); its views' origins were matched to the body's silhouette within 1-2 px:
FRONT px = 980.0 + x_mm, BACK px = 3047.8 - x_mm, LEFT px = 2028.8 - y_mm, RIGHT px = 4066.5 + y_mm, py = 1924 - h_mm.

--heat colours a piece by its offset from the skin: 2 mm red, 3.5 yellow, 5 green, 6.5 cyan, 8 blue, 14 and more
magenta (cloth bridging a hollow).

--panels=details renders the cutoffs' details: whole views, close-ups and the front and back over the diagram.
--panels=belt renders the belt (stage 3b): whole views, the buckle from three sides, the tail through its loop, the
back loops and the band's top, and the front and back over the diagram.

--panels=top renders the crop top (stage 3c): whole views, the V and cleavage, the strap, the underarm, the hem from
below, and the front, back and her left side over the diagram (its crop-top lines yellow, the pins' circles cyan; the
diagram draws the pins in ochre (149, 97, 0) at the spec's sizes and centres).

--panels=pins renders the pins on the top (stage 3c, step 2): the chest from three sides, the badge's edges where the
cloth curves away under it, the right-hand pins, the chest from below, and the front over the diagram. Pieces with a
region colour table (MP_Pins) are coloured by their MP_Region faces.

--panels=boots renders the buckle boots (stage 3 for projects/mosh-pit-boots): both boots from four sides and a
three-quarter view, the opening, the sole from below, the toe and the heel block, then their lines over the body fit
diagram 01 (front, her left side, back) and the detail fit diagram 02 (reference/game/mosh-pit/02-detail-fit-diagram.png,
3 px = 1 mm: the left boot's outer side, front and plan from above). Both diagrams draw the boots in (41, 37, 68),
drawn here yellow. Overlay views name a (diagram, view) pair; each pixel's point on the plane through the target maps
to the diagram by DMAP. 02's views were placed on the bare foot: outer px = 100 + 3 (146 - y_mm), front px = 1941.5 +
3 (x_mm - 104.9), top px = 2702.5 - 3 (x_mm - 105), py = 1158 + 3 (146 - y_mm); side and front py = 1902 - 3 h_mm.

--panels=straps renders the boots with their straps and buckles (stage 3, step 2): whole views and the left boot's inner
side, the buckle row, one buckle, the lowest strap over the instep and its tail over the welt, the top strap from above,
and the same 01 and 02 overlays.

--panels=thick renders the boots' straps and buckles close, for comparing looks: the buckle row, one buckle face on
and edge on from the front, the top strap's edge from above, and a three-quarter view. Compose several renders as
labelled rows with --compose --dirs=<dir>,<dir> --labels=A,B [--notes=...] --out=<sheet.png>.

--panels=thighs renders the thigh tapes and the crossed wrap (stage 3 for projects/mosh-pit-wraps): both thighs from
four sides, the right thigh from three-quarter views and the inner front, the crossing close, and the front, back and
both sides over the diagram (its wrap lines (170, 40, 11) magenta, its tape lines (88, 105, 37) yellow).

--panels=arm renders the right forearm strap (wraps stage 3, step 2): the right arm, elbow to fingertips, from the
front (0.5 mm a pixel, for the turnaround comparison), the back and the outer side; the buckle face on and in profile, the keeper and tail, and
the strap from below. --t=<mm> is the strap's centre below the elbow joint, which the close views aim at.

--panels=wrap renders the left striped wrap (wraps stage 3, step 3): the left arm, shoulder to fingertips, from the front
(0.5 mm a pixel, for compare_mosh_pit_arm.py --side=left) and the back; from above its outer side, from below, the inner
side with the body hidden; the top turn, the elbow's crook and back, and the lower end close.

--panels=bracer renders the left bracer (wraps stage 3, step 4): the forearm from the front, back, outer and inner
sides; close, the ring and staple from the outer side and in profile from the front, the arcs' ends, the top over the
wrap's end from the front-outer side and the back, the hand end from the front, back and inner side. For the turnaround
comparison, render --panels=wrap with the bracer's pieces added.

--panels=glove renders the right glove (wraps stage 3, step 5): the right arm from the front and back, the back of the
hand and the palm square to it (the palm with the body hidden: the thigh is in the way); close, the knuckles and the webs between the fingers from the back and the palm side,
the thumb's web from the front, the heel of the palm, the cuff from the front and back, and into the cuff with the body hidden.

--hide=feet[,shins] drops the body's faces in those regions, as an item that masks them hides them in game.

--panels=zebra renders reflection stripes (Blender's reflection_check matcaps) on the pieces and the skin: stripes
kink or pinch over a lump or dent. --body=<name> picks another workbench's body (default HUM_F_NKD_Body_A_Mesh), so
the same views can show a piece from another outfit, e.g. DOR_Shorts in dorothy.blend.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIAGRAM = ROOT / "reference/game/mosh-pit/01-body-fit-diagram.png"
DIAGRAM2 = ROOT / "reference/game/mosh-pit/02-detail-fit-diagram.png"
H0 = 0.0068
K = 2                                     # overlay panels: 2 px per mm
ORIGINS = dict(front=(980.0, "x", 1), back=(3047.8, "x", -1), left=(2028.8, "y", -1), right=(4066.5, "y", 1))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
opts = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
DIR = Path(opts.get("dir", ".")).resolve()

if "--compose" in args:
    # ------------------------------------------------------------------ the system Python: compose the sheet
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    if "dirs" in opts:
        # several renders as rows, each panel labelled with its row's name (a look or variant comparison)
        dirs = [Path(d).resolve() for d in opts["dirs"].split(",")]
        names = opts.get("labels", ",".join(d.name for d in dirs)).split(",")
        manifest = dict(panels=[], notes=[n for n in opts.get("notes", "").split("|") if n])
        for r, (d_, nm) in enumerate(zip(dirs, names)):
            for p in json.loads((d_ / "manifest.json").read_text())["panels"]:
                manifest["panels"].append(dict(file=str(d_ / p["file"]), label=f"{nm}: {p['label']}", row=r))
    else:
        manifest = json.loads((DIR / "manifest.json").read_text())
    try:
        font = ImageFont.truetype("arial.ttf", 18)
        small = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        font = small = ImageFont.load_default()
    rows = {}
    for p in manifest["panels"]:
        rows.setdefault(p["row"], []).append(p)
    bg, gap, label_h = (30, 30, 33), 10, 28
    built = []
    for r in sorted(rows):
        ims = [Image.open(DIR / p["file"]).convert("RGB") for p in rows[r]]
        h = max(i.height for i in ims) + label_h
        w = sum(i.width for i in ims) + gap * (len(ims) - 1)
        row = Image.new("RGB", (w, h), bg)
        d = ImageDraw.Draw(row)
        x = 0
        for im, p in zip(ims, rows[r]):
            row.paste(im, (x, label_h))
            d.text((x + 4, 5), p["label"], fill=(230, 230, 230), font=font)
            x += im.width + gap
        built.append(row)
    notes = manifest.get("notes", [])
    W = max(r.width for r in built)
    H = sum(r.height for r in built) + gap * (len(built) - 1) + (22 * len(notes) + 12 if notes else 0)
    sheet = Image.new("RGB", (W, H), bg)
    y = 0
    for r in built:
        sheet.paste(r, (0, y))
        y += r.height + gap
    d = ImageDraw.Draw(sheet)
    for n in notes:
        d.text((6, y), n, fill=(200, 200, 200), font=small)
        y += 22
    out = Path(opts["out"]).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("OUT sheet", out, sheet.size)
    sys.exit(0)

# ---------------------------------------------------------------------- Blender: render the panels
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

PIECES = opts["pieces"].split(",")
PANELS = opts.get("panels", "cutoffs")
HEAT = opts.get("heat")
DIR.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects[opts.get("body", "HUM_F_NKD_Body_A_Mesh")]
pieces = [bpy.data.objects[n] for n in PIECES]
for o in scene.objects:
    o.hide_render = o.type == "MESH" and o is not body and o not in pieces
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"
sh.show_cavity = True
sh.cavity_type = "BOTH"
sh.show_shadows = False
types = [i.identifier for i in sh.bl_rna.properties["color_type"].enum_items]
VERTEX = "ATTRIBUTE" if "ATTRIBUTE" in types else "VERTEX"
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
scene.world.color = (0.045, 0.045, 0.05)
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass
SKIN = (0.72, 0.55, 0.47, 1.0)
DENIM = (0.30, 0.42, 0.62, 1.0)
for slot in body.material_slots:
    if slot.material:
        slot.material.diffuse_color = SKIN
# The details in lighter or darker denim, so each reads against the shell; the pocket bags in their ivory drill and
# the fringe in pale frayed threads [review colours only, mine].
colours = {"MP_Cutoffs": DENIM, "MP_PocketEdges": (0.38, 0.52, 0.74, 1.0), "MP_CoinPocket": (0.42, 0.56, 0.78, 1.0),
           "MP_Fly": (0.38, 0.52, 0.74, 1.0), "MP_Yoke": (0.38, 0.52, 0.74, 1.0),
           "MP_BackPockets": (0.42, 0.56, 0.78, 1.0), "MP_Loops": (0.22, 0.31, 0.50, 1.0),
           "MP_PocketBags": (0.86, 0.82, 0.72, 1.0), "MP_Fringe": (0.74, 0.80, 0.90, 1.0),
           "MP_Belt": (0.15, 0.13, 0.12, 1.0), "MP_Buckle": (0.74, 0.74, 0.77, 1.0),
           "MP_CropTop": (0.27, 0.27, 0.38, 1.0)}     # the top's indigo-black #202033, lightened so its form reads
# Pieces coloured by region (MP_Region): the pins' faces as art 22 draws them (the badge's yellow, the dark enamel,
# the colour pin's olive, its median), their rims pewter and their walls a darker metal [review colours only, mine].
region_colours = {"MP_Pins": {48: (0.85, 0.73, 0.31, 1.0), 49: (0.11, 0.10, 0.10, 1.0), 50: (0.45, 0.44, 0.42, 1.0),
                              51: (0.11, 0.10, 0.10, 1.0), 52: (0.52, 0.52, 0.30, 1.0), 53: (0.62, 0.59, 0.53, 1.0),
                              54: (0.42, 0.40, 0.37, 1.0)},
                  # the boots' black leather and charcoal rubber, lightened so their form reads; the collar roll and
                  # welt lighter, the footbed pale, the buckles pewter
                  "MP_BootUpper": {60: (0.33, 0.31, 0.30, 1.0), 61: (0.48, 0.45, 0.42, 1.0)},
                  "MP_BootSole": {62: (0.52, 0.49, 0.45, 1.0), 63: (0.30, 0.29, 0.28, 1.0), 64: (0.19, 0.19, 0.20, 1.0),
                                  65: (0.60, 0.58, 0.55, 1.0)},
                  "MP_BootStraps": {66: (0.15, 0.14, 0.14, 1.0), 67: (0.15, 0.14, 0.14, 1.0)},
                  "MP_BootBuckles": {68: (0.66, 0.63, 0.57, 1.0), 69: (0.58, 0.55, 0.50, 1.0)},
                  # the wraps' ecru tapes; the crossed wrap's first pass a little darker than the pass over it, so the
                  # crossing reads
                  "MP_ThighTapes": {80: (0.80, 0.76, 0.66, 1.0), 81: (0.80, 0.76, 0.66, 1.0)},
                  "MP_CrossWrap": {82: (0.74, 0.69, 0.58, 1.0), 83: (0.90, 0.86, 0.76, 1.0)},
                  # the forearm strap's black leather lightened, its tail and keeper a step lighter each so they read;
                  # the buckle pewter
                  "MP_ArmStrap": {84: (0.20, 0.19, 0.18, 1.0), 85: (0.27, 0.25, 0.24, 1.0), 86: (0.36, 0.33, 0.31, 1.0)},
                  "MP_ArmBuckle": {87: (0.66, 0.63, 0.57, 1.0), 88: (0.58, 0.55, 0.50, 1.0)},
                  # the striped wrap's near-black and dirty ivory, the dark lightened so its form reads; the top turn a
                  # step lighter than the dark strip so it reads apart
                  "MP_ArmWrap": {89: (0.20, 0.20, 0.26, 1.0), 90: (0.85, 0.81, 0.74, 1.0), 91: (0.28, 0.28, 0.34, 1.0)},
                  # the bracer's soot black leather lightened, its rims a step lighter; the oxidized brass #9A835D
                  "MP_Bracer": {92: (0.19, 0.18, 0.18, 1.0), 93: (0.27, 0.25, 0.24, 1.0), 94: (0.27, 0.25, 0.24, 1.0),
                                95: (0.60, 0.51, 0.36, 1.0)},
                  "MP_BracerRing": {96: (0.52, 0.44, 0.31, 1.0), 97: (0.60, 0.51, 0.36, 1.0)},
                  # the glove's soot black leather lightened, its rolled lip a step lighter
                  "MP_Glove": {98: (0.22, 0.21, 0.21, 1.0), 99: (0.31, 0.29, 0.28, 1.0)}}
for obj in pieces:
    regions = region_colours.get(obj.name)
    attr = obj.data.attributes.get("MP_Region") if regions else None
    if attr is None:
        m = bpy.data.materials.new(f"MP_Review_{obj.name}")
        m.diffuse_color = colours.get(obj.name, (0.5, 0.5, 0.55, 1.0))
        for slot in obj.material_slots:
            slot.material = m
        continue
    obj.data.materials.clear()
    slot_of = {}
    for tag, col in regions.items():
        m = bpy.data.materials.new(f"MP_Review_{obj.name}_{tag}")
        m.diffuse_color = col
        slot_of[tag] = len(obj.data.materials)
        obj.data.materials.append(m)
    tags = [0] * len(obj.data.polygons)
    attr.data.foreach_get("value", tags)
    obj.data.polygons.foreach_set("material_index", [slot_of.get(t, 0) for t in tags])

body.data.calc_loop_triangles()
bv = [body.matrix_world @ v.co for v in body.data.vertices]
bvh = BVHTree.FromPolygons(bv, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
if HEAT:
    heat = bpy.data.objects[HEAT]
    stops = [(2.0, (0.85, 0.05, 0.05)), (3.5, (0.95, 0.85, 0.1)), (5.0, (0.15, 0.8, 0.2)),
             (6.5, (0.1, 0.75, 0.85)), (8.0, (0.15, 0.25, 0.95)), (14.0, (0.85, 0.2, 0.85))]
    cols = []
    for v in heat.data.vertices:
        co = heat.matrix_world @ v.co
        p, n, _, _ = bvh.find_nearest(co)
        mm = (co - p).dot(n) * 1000
        mm = min(stops[-1][0], max(stops[0][0], mm))
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if mm <= t1:
                f = (mm - t0) / (t1 - t0)
                cols.append(tuple(a + (b - a) * f for a, b in zip(c0, c1)) + (1.0,))
                break
    attr = heat.data.color_attributes.new("MP_Heat", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.array(cols, np.float32).ravel())
    heat.data.color_attributes.active_color_name = attr.name
    grey = body.data.color_attributes.new("MP_Grey", "FLOAT_COLOR", "POINT")
    grey.data.foreach_set("color", np.tile(np.array(SKIN, np.float32), len(body.data.vertices)))
    body.data.color_attributes.active_color_name = grey.name

HIDE = {"feet": 150.5, "shins": 36.0}           # the body's region codes (first colour attribute, green x 255)
if opts.get("hide"):
    # Drop the body's faces in the regions the item masks, as the game hides them (the bare foot reaches 6.8 mm under
    # the floor and would show through a sole's grooves).
    import bmesh
    me = body.data
    col = me.color_attributes[0]
    rgba = np.zeros(len(col.data) * 4, np.float32)
    col.data.foreach_get("color", rgba)
    vcode = np.zeros(len(me.vertices), np.float32)
    if col.domain == "CORNER":
        vi = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", vi)
        vcode[vi] = rgba[1::4] * 255
    else:
        vcode[:] = rgba[1::4] * 255
    hidden = np.zeros(len(me.vertices), bool)
    for name in opts["hide"].split(","):
        hidden |= np.abs(vcode - HIDE[name]) < 2.5
    bm = bmesh.new()
    bm.from_mesh(me)
    gone = [f for f in bm.faces if all(hidden[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(me)
    bm.free()
    print("OUT hid", len(gone), "body faces:", opts["hide"])

cam_data = bpy.data.cameras.new("MP_ReviewCam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("MP_ReviewCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# (label, row, direction from target to camera, target, ortho scale, (w, h), colour mode, overlay view or None)
Z_C = 1.015
OV_W, OV_H = 520, 330                      # mm framed in an overlay panel
if PANELS == "cutoffs":
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, Z_C), 0.56, (480, 520), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, Z_C), 0.56, (480, 520), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0, 0, Z_C), 0.56, (480, 520), "MATERIAL", None),
        ("her right side", 0, (-1, 0, 0), (0, 0, Z_C), 0.56, (480, 520), "MATERIAL", None),
        ("front three-quarter (her left)", 1, (0.7, 0.7, 0.12), (0, 0, Z_C), 0.56, (480, 520), "MATERIAL", None),
        ("back three-quarter (her right)", 1, (-0.7, -0.7, 0.12), (0, 0, Z_C), 0.56, (480, 520), "MATERIAL", None),
        ("crotch from below, front", 1, (0, 0.55, -0.83), (0, 0.0, 0.95), 0.26, (400, 400), "MATERIAL", None),
        ("inner back from below", 1, (0, -0.6, -0.8), (0, -0.03, 0.95), 0.26, (400, 400), "MATERIAL", None),
        ("over the diagram: front", 2, (0, 1, 0), None, None, None, "MATERIAL", "front"),
        ("over the diagram: back", 2, (0, -1, 0), None, None, None, "MATERIAL", "back"),
        ("over the diagram: her left side", 3, (1, 0, 0), None, None, None, "MATERIAL", "left"),
        ("over the diagram: her right side", 3, (-1, 0, 0), None, None, None, "MATERIAL", "right"),
    ]
    if HEAT:
        VIEWS += [
            ("offset heat: front", 4, (0, 1, 0), (0, 0, Z_C), 0.56, (480, 520), VERTEX, None),
            ("offset heat: back", 4, (0, -1, 0), (0, 0, Z_C), 0.56, (480, 520), VERTEX, None),
            ("offset heat: her left side", 4, (1, 0, 0), (0, 0, Z_C), 0.56, (480, 520), VERTEX, None),
            ("offset heat: from below", 4, (0, -0.1, -1), (0, 0.0, 0.95), 0.36, (480, 520), VERTEX, None),
        ]
elif PANELS == "zebra":
    # Reflection stripes: a smooth surface bends them smoothly; a lump or dent kinks or pinches them. The skin
    # takes the same stripes, so its own lumps are the baseline.
    VIEWS = [
        ("front, level stripes", 0, (0, 1, 0), (0, 0, Z_C), 0.48, (440, 480), "ZEBRA_H", None),
        ("back, level stripes", 0, (0, -1, 0), (0, 0, Z_C), 0.48, (440, 480), "ZEBRA_H", None),
        ("her left side, level stripes", 0, (1, 0, 0), (0, 0, Z_C), 0.48, (440, 480), "ZEBRA_H", None),
        ("front three-quarter, level stripes", 0, (0.7, 0.7, 0.12), (0, 0, Z_C), 0.48, (440, 480), "ZEBRA_H", None),
        ("front, upright stripes", 0, (0, 1, 0), (0, 0, Z_C), 0.48, (440, 480), "ZEBRA_V", None),
        ("back, upright stripes", 0, (0, -1, 0), (0, 0, Z_C), 0.48, (440, 480), "ZEBRA_V", None),
    ]
elif PANELS == "details":
    # The cutoffs' details: whole views, close-ups of each detail, and the front and back over the diagram.
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, Z_C), 0.46, (440, 480), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, Z_C), 0.46, (440, 480), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0, 0, Z_C), 0.46, (440, 480), "MATERIAL", None),
        ("her right side", 0, (-1, 0, 0), (0, 0, Z_C), 0.46, (440, 480), "MATERIAL", None),
        ("scoop and coin pocket (her right)", 1, (-0.45, 0.89, 0.05), (-0.12, 0.06, 1.02), 0.15, (400, 400), "MATERIAL", None),
        ("fly and front loops", 1, (0.15, 0.98, 0.12), (0.0, 0.07, 1.025), 0.15, (400, 400), "MATERIAL", None),
        ("back pockets and yoke", 1, (0, -1, 0.05), (0, -0.06, 1.01), 0.30, (400, 400), "MATERIAL", None),
        ("back loops (her right)", 1, (-0.55, -0.82, 0.18), (-0.08, -0.05, 1.075), 0.15, (400, 400), "MATERIAL", None),
        ("hem, bag and fringe (her right)", 2, (-0.6, 0.78, -0.15), (-0.15, 0.03, 0.995), 0.15, (400, 400), "MATERIAL", None),
        ("hem, bag and fringe (her left)", 2, (0.6, 0.78, -0.15), (0.15, 0.03, 0.995), 0.15, (400, 400), "MATERIAL", None),
        ("bags from below", 2, (0, 0.25, -0.97), (0, 0.02, 0.98), 0.40, (400, 400), "MATERIAL", None),
        ("side hem (her left)", 2, (1, 0.1, -0.05), (0.15, 0.0, 1.0), 0.15, (400, 400), "MATERIAL", None),
        ("over the diagram: front", 3, (0, 1, 0), None, None, None, "MATERIAL", "front"),
        ("over the diagram: back", 3, (0, -1, 0), None, None, None, "MATERIAL", "back"),
    ]
elif PANELS == "belt":
    # The belt over the cutoffs (stage 3b): whole views, the buckle from three sides (the stack of band, tail, frame
    # and prong), the tail through her left front loop, the back loops, the band's top against the shorts' top, and
    # the front and back over the diagram.
    Z_B = 1.06
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, Z_B), 0.44, (440, 400), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, Z_B), 0.44, (440, 400), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0, 0, Z_B), 0.44, (440, 400), "MATERIAL", None),
        ("her right side", 0, (-1, 0, 0), (0, 0, Z_B), 0.44, (440, 400), "MATERIAL", None),
        ("buckle", 1, (0, 1, 0.03), (0, 0.1, 1.052), 0.12, (400, 400), "MATERIAL", None),
        ("buckle from her right, low", 1, (-0.55, 0.8, -0.2), (-0.005, 0.1, 1.052), 0.12, (400, 400), "MATERIAL", None),
        ("buckle from above", 1, (0.1, 0.45, 0.89), (0, 0.1, 1.055), 0.12, (400, 400), "MATERIAL", None),
        ("tail through her left front loop", 1, (0.5, 0.86, 0.08), (0.07, 0.08, 1.063), 0.13, (400, 400), "MATERIAL",
         None),
        ("centre back loop", 2, (0, -1, 0.05), (0, -0.1, 1.085), 0.12, (400, 400), "MATERIAL", None),
        ("rear loop (her right)", 2, (-0.55, -0.82, 0.12), (-0.11, -0.08, 1.09), 0.12, (400, 400), "MATERIAL", None),
        ("her left side: band and the shorts' top", 2, (1, 0.05, 0.1), (0.16, 0, 1.095), 0.12, (400, 400), "MATERIAL",
         None),
        ("her right hip from the front", 2, (-0.7, 0.7, 0.05), (-0.13, 0.05, 1.075), 0.13, (400, 400), "MATERIAL",
         None),
        ("over the diagram: front", 3, (0, 1, 0), None, None, None, "MATERIAL", "front"),
        ("over the diagram: back", 3, (0, -1, 0), None, None, None, "MATERIAL", "back"),
    ]
elif PANELS == "top":
    # The crop top (stage 3c): whole views, the V and the cleavage it spans, the strap over her shoulder, the underarm,
    # the hem from below, the turned V from above, the outlines over the diagram, and the offset heat.
    Z_T = 1.40
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, Z_T), 0.42, (440, 480), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, Z_T), 0.42, (440, 480), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0, 0, Z_T), 0.42, (440, 480), "MATERIAL", None),
        ("her right side", 0, (-1, 0, 0), (0, 0, Z_T), 0.42, (440, 480), "MATERIAL", None),
        ("front three-quarter (her left)", 1, (0.7, 0.7, 0.12), (0, 0, Z_T), 0.42, (440, 480), "MATERIAL", None),
        ("back three-quarter (her right)", 1, (-0.7, -0.7, 0.12), (0, 0, Z_T), 0.42, (440, 480), "MATERIAL", None),
        ("V and cleavage", 1, (0, 1, 0.08), (0, 0.15, 1.40), 0.15, (400, 400), "MATERIAL", None),
        ("V from her left, low", 1, (0.55, 0.8, -0.25), (0.02, 0.14, 1.40), 0.15, (400, 400), "MATERIAL", None),
        ("from above", 2, (0, 0.25, 0.97), (0, 0.02, 1.45), 0.36, (440, 440), "MATERIAL", None),
        ("strap and neck (her left)", 2, (0.55, 0.55, 0.63), (0.085, -0.02, 1.55), 0.14, (400, 400), "MATERIAL", None),
        ("underarm (her left)", 2, (1, 0.05, -0.15), (0.14, -0.01, 1.41), 0.14, (400, 400), "MATERIAL", None),
        ("hem from below", 2, (0, 0.55, -0.83), (0, 0.06, 1.25), 0.34, (440, 400), "MATERIAL", None),
        ("over the diagram: front", 3, (0, 1, 0), None, None, None, "MATERIAL", "front"),
        ("over the diagram: back", 3, (0, -1, 0), None, None, None, "MATERIAL", "back"),
        ("over the diagram: her left side", 3, (1, 0, 0), None, None, None, "MATERIAL", "left"),
    ]
    if HEAT:
        VIEWS += [
            ("offset heat: front", 4, (0, 1, 0), (0, 0, Z_T), 0.42, (440, 480), VERTEX, None),
            ("offset heat: back", 4, (0, -1, 0), (0, 0, Z_T), 0.42, (440, 480), VERTEX, None),
            ("offset heat: her left side", 4, (1, 0, 0), (0, 0, Z_T), 0.42, (440, 480), VERTEX, None),
            ("offset heat: from above", 4, (0, 0.25, 0.97), (0, 0.02, 1.45), 0.36, (440, 440), VERTEX, None),
        ]
elif PANELS == "pins":
    # The pins on the crop top (stage 3c, step 2): the chest from the front and both three-quarters, the badge's edge
    # where the cloth curves away under it (from her left side and from above), the right-hand pins from her right,
    # the chest from below, and the front over the diagram.
    Z_P = 1.42
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, 1.40), 0.42, (440, 480), "MATERIAL", None),
        ("chest", 0, (0, 1, 0), (0, 0.12, Z_P), 0.24, (480, 440), "MATERIAL", None),
        ("chest from her left", 0, (0.7, 0.7, 0.1), (0.04, 0.12, Z_P), 0.24, (480, 440), "MATERIAL", None),
        ("chest from her right", 0, (-0.7, 0.7, 0.1), (-0.04, 0.12, Z_P), 0.24, (480, 440), "MATERIAL", None),
        ("badge's outer edge, from her left side", 1, (1, 0.1, 0), (0.1, 0.12, 1.424), 0.11, (400, 400), "MATERIAL",
         None),
        ("badge from above", 1, (0.25, 0.35, 0.9), (0.096, 0.125, 1.426), 0.11, (400, 400), "MATERIAL", None),
        ("badge's inner edge, from her right", 1, (-0.6, 0.8, 0.0), (0.075, 0.135, 1.424), 0.11, (400, 400),
         "MATERIAL", None),
        ("right pins from her right side", 2, (-1, 0.25, 0.05), (-0.085, 0.12, 1.42), 0.11, (400, 400), "MATERIAL",
         None),
        ("right pins close", 2, (-0.35, 0.94, 0.05), (-0.08, 0.13, 1.42), 0.11, (400, 400), "MATERIAL", None),
        ("chest from below", 2, (0, 0.6, -0.8), (0, 0.12, 1.41), 0.24, (480, 440), "MATERIAL", None),
        ("over the diagram: front", 3, (0, 1, 0), None, None, None, "MATERIAL", "front"),
    ]
elif PANELS == "boots":
    # The buckle boots: whole views, close-ups, then the lines of 01 (lower legs) and 02 (the left boot) over them.
    ZB = 0.19
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0.1, 0.02, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("her right side", 0, (-1, 0, 0), (-0.1, 0.02, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("front three-quarter (her left)", 0, (0.7, 0.7, 0.25), (0.05, 0.02, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("opening from above", 1, (0.25, 0.55, 0.8), (0.1, -0.06, 0.34), 0.22, (400, 400), "MATERIAL", None),
        ("sole from below", 1, (0.15, 0.05, -1), (0.1, 0.025, 0.02), 0.34, (400, 400), "MATERIAL", None),
        ("toe and welt (her left)", 1, (0.6, 0.8, 0.15), (0.11, 0.12, 0.04), 0.15, (400, 400), "MATERIAL", None),
        ("heel block (her left, behind)", 1, (0.8, -0.6, 0.1), (0.1, -0.07, 0.06), 0.17, (400, 400), "MATERIAL", None),
        ("over 01: front", 2, (0, 1, 0), (0, 0, 0.19), 0.42, (840, 880), "MATERIAL", ("01", "front")),
        ("over 01: her left side", 2, (1, 0, 0), (0.1, -0.04, 0.19), 0.42, (840, 880), "MATERIAL", ("01", "left")),
        ("over 01: back", 2, (0, -1, 0), (0, 0, 0.19), 0.42, (840, 880), "MATERIAL", ("01", "back")),
        ("over 02: outer side of the left boot", 3, (1, 0, 0), (0.1, 0.025, 0.085), 0.32, (960, 720), "MATERIAL",
         ("02", "outer")),
        ("over 02: front of the left boot", 3, (0, 1, 0), (0.105, 0, 0.085), 0.16, (480, 720), "MATERIAL",
         ("02", "front")),
        ("over 02: the left boot from above, cut at h 150", 3, (0, -0.02, 1), (0.105, 0.025, 0.0), 0.32, (480, 960),
         "MATERIAL", ("02", "top"), dict(cut_z=0.143, body=False)),
    ]
elif PANELS == "straps":
    # The boots with their straps and buckles (stage 3, step 2): whole views, the buckle row, one buckle, the lowest
    # strap over the instep, the straps' inner ends (the left boot's inner side, past the right boot's toe), then the
    # diagrams' lines over them.
    ZB = 0.19
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0.1, 0.02, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("front three-quarter (her left)", 0, (0.7, 0.7, 0.25), (0.05, 0.02, ZB), 0.46, (420, 500), "MATERIAL", None),
        ("left boot's inner side", 0, (-0.45, 0.9, 0.05), (0.08, -0.02, ZB), 0.40, (420, 500), "MATERIAL", None),
        ("buckle row (her left)", 1, (1, -0.15, 0.05), (0.13, -0.045, 0.215), 0.30, (360, 420), "MATERIAL", None),
        ("one buckle (S2)", 1, (0.85, -0.45, 0.15), (0.15, -0.045, 0.256), 0.085, (400, 400), "MATERIAL", None),
        ("lowest strap over the instep", 1, (0.45, 0.85, 0.3), (0.11, 0.0, 0.10), 0.17, (400, 400), "MATERIAL", None),
        ("lowest buckle and tail over the welt", 1, (1, -0.1, 0.0), (0.13, -0.05, 0.085), 0.12, (400, 400), "MATERIAL",
         None),
        ("top strap from above", 1, (0.35, 0.1, 0.93), (0.1, -0.05, 0.33), 0.22, (400, 400), "MATERIAL", None),
        ("over 01: front", 2, (0, 1, 0), (0, 0, 0.19), 0.42, (840, 880), "MATERIAL", ("01", "front")),
        ("over 01: her left side", 2, (1, 0, 0), (0.1, -0.04, 0.19), 0.42, (840, 880), "MATERIAL", ("01", "left")),
        ("over 01: back", 2, (0, -1, 0), (0, 0, 0.19), 0.42, (840, 880), "MATERIAL", ("01", "back")),
        ("over 02: outer side of the left boot", 3, (1, 0, 0), (0.1, 0.025, 0.085), 0.32, (960, 720), "MATERIAL",
         ("02", "outer")),
        ("over 02: front of the left boot", 3, (0, 1, 0), (0.105, 0, 0.085), 0.16, (480, 720), "MATERIAL",
         ("02", "front")),
    ]
elif PANELS == "thick":
    # Comparing strap and buckle looks: the same close views for each build.
    VIEWS = [
        ("buckle row (her left)", 0, (1, -0.15, 0.05), (0.13, -0.045, 0.215), 0.30, (330, 400), "MATERIAL", None),
        ("one buckle (S2)", 0, (0.85, -0.45, 0.15), (0.15, -0.045, 0.256), 0.085, (360, 360), "MATERIAL", None),
        ("S2 edge on, from the front", 0, (0.0, 1.0, 0.08), (0.15, -0.04, 0.256), 0.085, (360, 360), "MATERIAL", None),
        ("top strap from above", 0, (0.35, 0.1, 0.93), (0.1, -0.05, 0.33), 0.20, (360, 360), "MATERIAL", None),
        ("front three-quarter (her left)", 0, (0.7, 0.7, 0.25), (0.08, 0.0, 0.2), 0.34, (330, 400), "MATERIAL", None),
    ]
elif PANELS == "badge":
    # One row comparing ways of laying the big badge: level from the front (as the reference draws it), from the
    # front 30 degrees above (the game camera's usual height [mine]), from her left, and its outer edge.
    VIEWS = [
        ("front, level", 0, (0, 1, 0), (0.05, 0.12, 1.42), 0.2, (400, 400), "MATERIAL", None),
        ("front, 30 degrees above", 0, (0, 0.87, 0.5), (0.05, 0.12, 1.42), 0.2, (400, 400), "MATERIAL", None),
        ("from her left", 0, (0.7, 0.7, 0.1), (0.05, 0.12, 1.42), 0.2, (400, 400), "MATERIAL", None),
        ("outer edge, from her left side", 0, (1, 0.1, 0), (0.1, 0.12, 1.424), 0.11, (400, 400), "MATERIAL", None),
    ]
elif PANELS == "thighs":
    # The thigh tapes and the crossed wrap (wraps stage 3): both thighs whole, the right thigh round its crossing, and
    # the four overlays at thigh height.
    ZT = 0.78
    VIEWS = [
        ("front", 0, (0, 1, 0), (0, 0, ZT), 0.44, (440, 420), "MATERIAL", None),
        ("back", 0, (0, -1, 0), (0, 0, ZT), 0.44, (440, 420), "MATERIAL", None),
        ("her right side", 0, (-1, 0, 0), (-0.09, 0, ZT), 0.44, (440, 420), "MATERIAL", None),
        ("her left side", 0, (1, 0, 0), (0.09, 0, ZT), 0.44, (440, 420), "MATERIAL", None),
        ("right thigh, front three-quarter (outer)", 1, (-0.7, 0.7, 0.1), (-0.09, 0, 0.75), 0.28, (380, 400), "MATERIAL", None),
        ("right thigh, back three-quarter (outer)", 1, (-0.7, -0.7, 0.1), (-0.09, 0, 0.75), 0.28, (380, 400), "MATERIAL", None),
        ("right thigh from the inner front", 1, (0.6, 0.8, 0.05), (-0.09, 0, 0.75), 0.28, (380, 400), "MATERIAL", None),
        ("the crossing, close", 1, (0, 1, 0), (-0.09, 0.0, 0.72), 0.16, (380, 400), "MATERIAL", None),
        ("over the diagram: front", 2, (0, 1, 0), None, None, None, "MATERIAL", "front"),
        ("over the diagram: back", 2, (0, -1, 0), None, None, None, "MATERIAL", "back"),
        ("over the diagram: her right side", 3, (-1, 0, 0), None, None, None, "MATERIAL", "right"),
        ("over the diagram: her left side", 3, (1, 0, 0), None, None, None, "MATERIAL", "left"),
        # each thigh alone, the shorts' hem to above the knee
        ("right thigh, front", 4, (0, 1, 0), (-0.095, 0, 0.80), 0.25, (400, 520), "MATERIAL", None),
        ("left thigh, front", 4, (0, 1, 0), (0.095, 0, 0.80), 0.25, (400, 520), "MATERIAL", None),
        ("right thigh, back", 4, (0, -1, 0), (-0.095, 0, 0.80), 0.25, (400, 520), "MATERIAL", None),
    ]
elif PANELS == "arm":
    # The right forearm strap (wraps stage 3, step 2), from the bones: the arm whole, then the strap close round it.
    rig = bpy.data.objects["Armature"]
    SIDE_ = opts.get("side", "R")               # --side=L: her left arm (the striped wrap and bracer)
    ARM_ = "right" if SIDE_ == "R" else "left"
    E_ = rig.matrix_world @ rig.data.bones[f"Elbow_{SIDE_}"].head_local
    W_ = rig.matrix_world @ rig.data.bones[f"Wrist_{SIDE_}"].head_local
    A_ = (W_ - E_).normalized()
    e0_ = (Vector((0, 0, 1)) - A_ * A_.z).normalized()
    e1_ = A_.cross(e0_)
    sc_ = tuple(E_ + A_ * float(opts.get("t", 27)) / 1000)
    mid_ = tuple(E_ + A_ * 0.20)                 # elbow to fingertips in the whole views

    def round_(deg, lift=0.0):
        a = math.radians(deg)
        return tuple((e0_ * math.cos(a) + e1_ * math.sin(a) - A_ * lift).normalized())
    VIEWS = [
        (f"{ARM_} arm, front", 0, (0, 1, 0), mid_, 0.56, (1120, 720), "MATERIAL", None),
        (f"{ARM_} arm, back", 0, (0, -1, 0), mid_, 0.56, (1120, 720), "MATERIAL", None),
        (f"{ARM_} arm, outer side", 0, (-1 if SIDE_ == "R" else 1, 0, 0.2), sc_, 0.36, (560, 720), "MATERIAL", None),
        ("buckle face on", 1, round_(-17), sc_, 0.11, (420, 420), "MATERIAL", None),
        ("buckle in profile, from the front", 1, round_(73), sc_, 0.11, (420, 420), "MATERIAL", None),
        ("keeper and tail, from the back", 1, round_(-75, 0.3), sc_, 0.11, (420, 420), "MATERIAL", None),
        ("from below", 1, (0.0, 0.3, -1.0), sc_, 0.11, (420, 420), "MATERIAL", None),
    ]
elif PANELS == "wrap":
    # The left striped wrap (wraps stage 3, step 3), from the bones: the arm from the shoulder to the fingertips, from the
    # front (0.5 mm a pixel, its left edge clear of the torso, for the turnaround comparison) and the back; its outer
    # side from above, from below, and the inner side where each turn rises, with the body hidden (the torso is in the
    # way); then close: the top turn, the elbow's crook and its back, the lower end.
    rig = bpy.data.objects["Armature"]
    S_, E_, W_ = (rig.matrix_world @ rig.data.bones[b].head_local for b in ("Shoulder_L", "Elbow_L", "Wrist_L"))
    U_, A_ = (S_ - E_).normalized(), (W_ - E_).normalized()
    up_ = lambda mm: tuple(E_ + U_ * mm / 1000)          # noqa: E731  mm above the elbow joint, on the bone
    dn_ = lambda mm: tuple(E_ + A_ * mm / 1000)          # noqa: E731  mm below it
    whole = (0.55, 0.0, 1.29)
    out_ = Vector((-U_.z, 0, U_.x)).normalized()        # square to the upper arm, in the arm's plane: its outer side
    out_ = tuple(out_ if out_.z > 0 else -out_)
    in_ = tuple(-Vector(out_) + Vector((0, 0.15, 0)))   # its inner side, toward the body, a little from the front
    VIEWS = [
        ("left arm, front", 0, (0, 1, 0), whole, 0.72, (1440, 960), "MATERIAL", None),
        ("left arm, back", 1, (0, -1, 0), whole, 0.72, (1440, 960), "MATERIAL", None),
        ("outer side, from above", 2, out_, tuple(E_), 0.42, (560, 560), "MATERIAL", None),
        ("from below", 2, (0, 0.15, -1), tuple(E_), 0.42, (560, 560), "MATERIAL", None),
        ("inner side, body hidden", 2, in_, tuple(E_), 0.42, (560, 560), "MATERIAL", None,
         dict(body=False)),
        ("top turn, front", 3, (0, 1, 0), up_(119), 0.12, (420, 420), "MATERIAL", None),
        ("elbow crook, front", 3, (0, 1, 0), tuple(E_), 0.12, (420, 420), "MATERIAL", None),
        ("elbow, back", 3, (0, -1, 0.15), tuple(E_), 0.12, (420, 420), "MATERIAL", None),
        ("lower end, front", 3, (0, 1, 0), dn_(140), 0.12, (420, 420), "MATERIAL", None),
    ]
elif PANELS == "bracer":
    # The left bracer (wraps stage 3, step 4), from the bones: the forearm whole from four sides, then close round the
    # ring (aimed at its own centre), the arcs' ends, the top over the wrap's end and the hand end.
    rig = bpy.data.objects["Armature"]
    E_, W_ = (rig.matrix_world @ rig.data.bones[b].head_local for b in ("Elbow_L", "Wrist_L"))
    A_ = (W_ - E_).normalized()
    dn_ = lambda mm: tuple(E_ + A_ * mm / 1000)          # noqa: E731  mm below the elbow joint, on the bone
    so_ = A_.cross(Vector((0, 1, 0))).normalized()      # the arm's edge in the front view, her outer side (+x)
    so_ = so_ if so_.x > 0 else -so_
    ring_ = bpy.data.objects["MP_BracerRing"]
    rc_ = tuple(sum((ring_.matrix_world @ v.co for v in ring_.data.vertices), Vector()) / len(ring_.data.vertices))
    fo_ = tuple((so_ + Vector((0, 1, 0))).normalized())
    si_ = tuple(-so_ + Vector((0, 0.2, 0)))
    VIEWS = [
        ("left forearm, front", 0, (0, 1, 0), dn_(195), 0.30, (640, 640), "MATERIAL", None),
        ("left forearm, back", 0, (0, -1, 0), dn_(195), 0.30, (640, 640), "MATERIAL", None),
        ("outer side", 0, tuple(so_), dn_(195), 0.30, (640, 640), "MATERIAL", None),
        ("inner side", 0, si_, dn_(195), 0.30, (640, 640), "MATERIAL", None),
        ("ring and staple, outer side", 1, tuple(so_), rc_, 0.07, (420, 420), "MATERIAL", None),
        ("ring in profile, front", 1, (0, 1, 0), rc_, 0.07, (420, 420), "MATERIAL", None),
        ("arc ends, outer side", 1, fo_, dn_(171), 0.10, (420, 420), "MATERIAL", None),
        ("top over the wrap, front-outer", 1, fo_, dn_(140), 0.10, (420, 420), "MATERIAL", None),
        ("top over the wrap, back", 2, (0, -1, 0), dn_(140), 0.10, (420, 420), "MATERIAL", None),
        ("hand end, front", 2, (0, 1, 0), dn_(245), 0.10, (420, 420), "MATERIAL", None),
        ("hand end, back", 2, (0, -1, 0), dn_(245), 0.10, (420, 420), "MATERIAL", None),
        ("hand end, inner side", 2, si_, dn_(245), 0.10, (420, 420), "MATERIAL", None),
    ]
elif PANELS == "glove":
    # The right glove (wraps stage 3, step 5), from the bones: the hand's frame from the wrist to the middle knuckle and
    # across the knuckles (its palm faces down and in, toward the thigh).
    rig = bpy.data.objects["Armature"]
    E_, W_, M1_, I1_, P1_, T1_ = (rig.matrix_world @ rig.data.bones[b].head_local for b in (
        "Elbow_R", "Wrist_R", "MiddleFinger1_R", "IndexFinger1_R", "PinkyFinger1_R", "ThumbFinger2_R"))
    al_ = (M1_ - W_).normalized()
    pa_ = al_.cross((I1_ - P1_).normalized()).normalized()     # out of the palm
    pa_ = pa_ if pa_.z < 0 else -pa_
    hand_ = tuple(W_ + al_ * 0.055)
    kn_ = tuple(M1_ + al_ * 0.012)
    cuff_ = tuple(E_ + (W_ - E_).normalized() * 0.085)
    mid_ = tuple(E_ + (W_ - E_).normalized() * 0.20)
    VIEWS = [
        ("right arm, front", 0, (0, 1, 0), mid_, 0.56, (1120, 720), "MATERIAL", None),
        ("right arm, back", 0, (0, -1, 0), mid_, 0.56, (1120, 720), "MATERIAL", None),
        ("back of the hand", 1, tuple(-pa_), hand_, 0.24, (560, 560), "MATERIAL", None),
        ("palm, body hidden (the thigh is in the way)", 1, tuple(pa_), hand_, 0.24, (560, 560), "MATERIAL", None,
         dict(body=False)),
        ("thumb's web, front", 1, (0, 1, 0.2), tuple(T1_), 0.10, (560, 560), "MATERIAL", None),
        ("heel of the palm, body hidden", 1, tuple(pa_), tuple(W_ + al_ * 0.012), 0.09, (560, 560), "MATERIAL", None,
         dict(body=False)),
        ("knuckles and webs, back", 2, tuple(-pa_ - al_ * 0.4), kn_, 0.09, (420, 420), "MATERIAL", None),
        ("webs, palm side, body hidden", 2, tuple(pa_ - al_ * 0.4), kn_, 0.09, (420, 420), "MATERIAL", None,
         dict(body=False)),
        ("cuff, front", 2, (0, 1, 0), cuff_, 0.10, (420, 420), "MATERIAL", None),
        ("cuff, back", 2, (0, -1, 0), cuff_, 0.10, (420, 420), "MATERIAL", None),
        ("into the cuff, body hidden", 2, tuple((E_ - W_).normalized() + Vector((0, 0.3, 0))), cuff_, 0.12,
         (420, 420), "MATERIAL", None, dict(body=False)),
    ]
else:
    raise SystemExit(f"unknown panel set {PANELS}")
# the overlays' frame and the diagram's line colours drawn on them: the cutoffs' blue lines yellow and the belt's red
# ones magenta; for the top, its plum lines yellow and the pins' ochre circles cyan
Z_OV = 1.40 if PANELS in ("top", "pins") else 0.78 if PANELS == "thighs" else Z_C
LINES = ([((184, 32, 119), (1.0, 0.92, 0.1)), ((149, 97, 0), (0.1, 0.95, 0.95))] if PANELS in ("top", "pins")
         else [((170, 40, 11), (0.95, 0.2, 0.85)), ((88, 105, 37), (1.0, 0.92, 0.1))] if PANELS == "thighs"
         else [((21, 74, 210), (1.0, 0.92, 0.1)), ((168, 27, 39), (0.95, 0.2, 0.85))])

def load_diagram(path):
    if not path.exists():
        raise SystemExit(f"no fit diagram at {path}")
    img = bpy.data.images.load(str(path))
    w, h = img.size
    arr = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3] * 255   # top row first
    bpy.data.images.remove(img)
    return arr


diagram = load_diagram(DIAGRAM) if any(isinstance(v[7], str) for v in VIEWS) else None
DIAGRAMS = {}
for v in VIEWS:
    if isinstance(v[7], tuple) and v[7][0] not in DIAGRAMS:
        DIAGRAMS[v[7][0]] = load_diagram(DIAGRAM if v[7][0] == "01" else DIAGRAM2)
# (diagram, view) -> from world mm (x, y, h over the bare sole) to the diagram's (px, py)
DMAP = {("01", "front"): lambda x, y, h: (980.0 + x, 1924 - h),
        ("01", "back"): lambda x, y, h: (3047.8 - x, 1924 - h),
        ("01", "left"): lambda x, y, h: (2028.8 - y, 1924 - h),
        ("01", "right"): lambda x, y, h: (4066.5 + y, 1924 - h),
        ("02", "outer"): lambda x, y, h: (100 + 3 * (146 - y), 1902 - 3 * h),
        ("02", "front"): lambda x, y, h: (1941.5 + 3 * (x - 104.9), 1902 - 3 * h),
        ("02", "top"): lambda x, y, h: (2702.5 - 3 * (x - 105), 1158 + 3 * (146 - y))}
BOOT_LINE = (41, 37, 68)


def line_mask(rgb, tol=60, arr=None):
    arr = diagram if arr is None else arr
    return np.abs(arr - np.array(rgb, np.float32)).sum(axis=2) < tol


def render(view):
    label, row, direction, target, scale, res, mode, ov, *extra = view
    extra = extra[0] if extra else {}
    d = Vector(direction).normalized()
    if isinstance(ov, str):
        target = (0.0, 0.0, Z_OV)
        scale = OV_W / 1000
        res = (OV_W * K, OV_H * K)
    rx, ry = res
    scene.render.resolution_x, scene.render.resolution_y = rx, ry
    cam_data.ortho_scale = scale
    # extra: cut_z clips everything above that height (a camera looking down), body=False leaves the skin out
    cam_data.clip_start = 4 - (extra["cut_z"] - target[2]) / d.z if "cut_z" in extra else 0.1
    body.hide_render = not extra.get("body", True)
    cam.location = Vector(target) + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if mode.startswith("ZEBRA"):
        sh.light = "MATCAP"
        sh.studio_light = "reflection_check_horizontal.exr" if mode == "ZEBRA_H" else "reflection_check_vertical.exr"
        sh.show_cavity = False
        sh.color_type = "SINGLE"
        sh.single_color = (1.0, 1.0, 1.0)
    else:
        sh.light = "STUDIO"
        sh.show_cavity = True
        sh.color_type = mode
    path = DIR / f"_tmp_{row}_{label.replace(' ', '_').replace(':', '')}.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(path))
    arr = np.array(im.pixels[:], np.float32).reshape(ry, rx, 4)[::-1, :, :3]     # top row first
    bpy.data.images.remove(im)
    path.unlink()
    arr = arr[:, ::-1]                                                                 # as a photo reads
    if isinstance(ov, tuple):
        # Each pixel's point on the plane through the target, in world mm, into the diagram's view (any direction).
        q = (-d).to_track_quat("-Z", "Y")
        R, U = -(q @ Vector((1, 0, 0))), q @ Vector((0, 1, 0))     # the picture's right (after the flip) and up
        W = scale if rx >= ry else scale * rx / ry
        Hh = W * ry / rx
        UU, VV = np.meshgrid(((np.arange(rx) + 0.5) / rx - 0.5) * W, (0.5 - (np.arange(ry) + 0.5) / ry) * Hh)
        world = [target[c] + R[c] * UU + U[c] * VV for c in range(3)]
        PX, PY = DMAP[ov](world[0] * 1000, world[1] * 1000, (world[2] + H0) * 1000)
        PX, PY = np.round(PX).astype(int), np.round(PY).astype(int)
        dg = DIAGRAMS[ov[0]]
        ok = (PX >= 0) & (PX < dg.shape[1]) & (PY >= 0) & (PY < dg.shape[0])
        arr = arr.copy()
        hit = np.zeros(PX.shape, bool)
        hit[ok] = line_mask(BOOT_LINE, arr=dg)[PY[ok], PX[ok]]
        arr[hit] = (1.0, 0.92, 0.1)
    elif ov:
        # Picture column c (flipped) and row r, at K px per mm round the target, map to the diagram's px, py.
        px0, axis, sign = ORIGINS[ov]
        cols = (np.arange(rx) + 0.5) / K - OV_W / 2            # mm from the centre, picture's right +
        rows_ = (np.arange(ry) + 0.5) / K - OV_H / 2           # mm down from the centre
        px = np.round(px0 + cols).astype(int)
        py = np.round(1924 - ((Z_OV + H0) * 1000 - rows_)).astype(int)
        PX, PY = np.meshgrid(px, py)
        ok = (PX >= 0) & (PX < diagram.shape[1]) & (PY >= 0) & (PY < diagram.shape[0])
        arr = arr.copy()
        for rgb, draw in LINES:
            hit = np.zeros(PX.shape, bool)
            hit[ok] = line_mask(rgb)[PY[ok], PX[ok]]
            arr[hit] = draw
    return arr


manifest = dict(panels=[], notes=[])
for k, v in enumerate(VIEWS):
    arr = render(v)
    name = f"panel_{k:02d}.png"
    im = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=True)
    rgba = np.concatenate([np.clip(arr, 0, 1), np.ones(arr.shape[:2] + (1,), np.float32)], axis=2)[::-1]
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = str(DIR / name)
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)
    manifest["panels"].append(dict(file=name, label=v[0], row=v[1]))
manifest["notes"] = [n for n in opts.get("notes", "").split("|") if n]
(DIR / "manifest.json").write_text(json.dumps(manifest, indent=1))
print("OUT panels", len(VIEWS), "in", DIR)
