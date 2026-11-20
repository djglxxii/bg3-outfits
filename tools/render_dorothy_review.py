"""Review sheet for Dorothy garment pieces in the workbench (Workbench engine, never saves).

Run after a generator in the same session, or on its own:
  blender.cmd --background <workbench> --python <generator> --python tools/render_dorothy_review.py -- \
      --out=<sheet.png> --pieces=DOR_Stockings[,DOR_Other] [--heat=DOR_Stockings] \
      [--tint=DOR_Other:0.3,0.55,0.85[;Piece:r,g,b]] [--panels=legs|bows|shorts|corset|vest|hardware|outfit|folds|ribbons|boots|denim|leather|redboots|redboots-detail]

--tint gives a piece its own flat review colour (pieces share DOR_Outfit until the textures exist).
--region-tint=Piece:1=r,g,b/2=r,g,b[;Piece2:...] colours a piece's faces by their DOR_Region tag.
--panels=bows adds a row of garter close-ups when DOR_GarterHardware is among the pieces.
--textured=<dir> renders the pieces in Cycles with lights and a preview material: preview_albedo.png (the
shader's dye mix of BM and MSK, sRGB, its alpha cut at 0.5 like the alpha-tested shader),
preview_normal.png (OpenGL tangent space) from <dir>, and the roughness and metalness from --pm=<PM.png>.
tools/texture_dorothy_{boots,outfit}.py write all three. --textured2=<dir> --pm2=<PM.png>
--pieces2=A,B puts a second item's set on more pieces; --panels=outfit frames the whole look.
--checker=<cells> reviews the UVs: every piece gets a checker of <cells> squares across the map, its
squares tinted by which eighth of the map they lie in, drawn in Workbench texture mode. Squares the
same size and shape everywhere mean even, unstretched density. Squares that don't line up across a line
mark a UV seam; the hue also changes at eighth-of-map boundaries inside an island, so hue alone doesn't.
Panels from one sheet row share a height; rows stack in the order their first panel is listed.
--panels=boots shows what the game draws with the boots on: the body's feet region is removed from a
review copy. The stockings are footless (2026-11-17) and shown whole. Panels named "bare ..." leave
the stockings out. --panels=leather and --panels=redboots (Dorothy's Red Boots) mask the feet the same way,
as does --panels=redboots-detail (the red boots' texture close-ups).
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

opts = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)
OUT = Path(opts["out"]).resolve()            # Blender reads relative render paths against the drive root
PIECES = opts["pieces"].split(",")
HEAT = opts.get("heat")
PANELS = opts.get("panels", "legs")

scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
pieces = [bpy.data.objects[n] for n in PIECES]


def masked_copy(src, keep):
    """A review-only copy of src without the faces the game hides (keep(polygon, world verts) is False)."""
    me = src.data.copy()
    me.name = f"{src.name}_Review"
    co = [src.matrix_world @ v.co for v in me.vertices]
    me.transform(src.matrix_world)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    drop = [f for f, p in zip(bm.faces, me.polygons) if not keep(p, co)]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    scene.collection.objects.link(o)
    return o


STOCKINGS = None
if PANELS in ("boots", "leather", "redboots", "redboots-detail"):
    attr = body.data.color_attributes[0]
    g = {}
    for loop in body.data.loops:                     # the vanilla feet code 150 reads back near 151
        g[loop.vertex_index] = attr.data[loop.index].color[1] * 255
    feet = {i for i, v in g.items() if abs(v - 150.5) < 2.5}
    body = masked_copy(body, lambda p, co: not all(i in feet for i in p.vertices))
    if "DOR_Stockings" in PIECES:
        STOCKINGS = pieces[PIECES.index("DOR_Stockings")]
for o in scene.objects:
    o.hide_render = o.type == "MESH" and o is not body and o not in pieces
try:
    scene.render.engine = "BLENDER_WORKBENCH"
except TypeError as exc:
    sys.exit(str(exc))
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
for slot in body.material_slots:
    if slot.material:
        slot.material.diffuse_color = SKIN

for spec in filter(None, opts.get("tint", "").split(";")):
    piece, rgb = spec.split(":")
    tint = bpy.data.materials.new(f"DOR_ReviewTint_{piece}")
    tint.diffuse_color = tuple(float(c) for c in rgb.split(",")) + (1.0,)
    obj = pieces[PIECES.index(piece)] if piece in PIECES else bpy.data.objects[piece]
    for slot in obj.material_slots:
        slot.material = tint

CHECKER = int(opts.get("checker", 0))
if CHECKER:
    n = 2048
    yy, xx = np.mgrid[0:n, 0:n]
    odd = ((xx * CHECKER // n + yy * CHECKER // n) % 2).astype(np.float32)
    h = ((xx * 8 // n) + (yy * 8 // n) * 3) % 8 / 8.0              # neighbouring eighths differ in hue
    rgb = np.stack([0.55 + 0.4 * np.cos(2 * np.pi * (h + k / 3)) for k in range(3)], axis=-1)
    rgba = np.concatenate([rgb * (0.45 + 0.55 * odd)[..., None], np.ones((n, n, 1))], axis=-1)
    img = bpy.data.images.new("DOR_ReviewChecker", n, n, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    checker = bpy.data.materials.new("DOR_ReviewChecker")
    checker.use_nodes = True
    node = checker.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    node.interpolation = "Closest"
    checker.node_tree.nodes.active = node
    for obj in pieces:
        for slot in obj.material_slots:
            slot.material = checker
    plain = bpy.data.materials.new("DOR_ReviewSkin")   # texture mode would draw the body's own images
    plain.diffuse_color = SKIN
    for slot in body.material_slots:
        slot.material = plain

TEXTURED = opts.get("textured")
# --textured2=<dir> --pm2=<PM.png> --pieces2=A,B: a second item's texture set on more pieces (the boots
# beside the clothes), so a sheet can show the whole look.
PIECES2 = [p for p in opts.get("pieces2", "").split(",") if p]
pieces2 = [bpy.data.objects[n] for n in PIECES2]
for o in pieces2:
    o.hide_render = False


def preview_material(name, folder, pm):
    """Cycles preview of a texture set: the dye-mixed albedo, OpenGL normal, PM's metal and roughness,
    and the BM's alpha cut at 0.5 as the alpha-tested shader does."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(path, colorspace):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path))
        node.image.colorspace_settings.name = colorspace
        return node
    albedo = tex(folder / "preview_albedo.png", "sRGB")
    albedo.image.alpha_mode = "CHANNEL_PACKED"          # colour under the holes stays as painted
    nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
    cut = nt.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(albedo.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(Path(pm), "Non-Color").outputs["Color"], split.inputs["Color"])
    nt.links.new(split.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(folder / "preview_normal.png", "Non-Color").outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


if TEXTURED:
    mat = preview_material("DOR_ReviewTextured", Path(TEXTURED), opts["pm"])
    for obj in pieces:
        for slot in obj.material_slots:
            slot.material = mat
    if pieces2:
        mat2 = preview_material("DOR_ReviewTextured2", Path(opts["textured2"]), opts["pm2"])
        for obj in pieces2:
            for slot in obj.material_slots:
                slot.material = mat2
    for name, rgb in (("skin", SKIN[:3]), ("stocking", (0.85, 0.85, 0.83))):
        m = bpy.data.materials.new("DOR_Review_" + name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = rgb + (1.0,)
        b.inputs["Roughness"].default_value = 0.6
        # the plain stocking stands in only when the stockings aren't one of the textured pieces
        targets = [body] if name == "skin" else [o for o in scene.objects if o.name == "DOR_Stockings"
                                                  and o not in pieces and o not in pieces2]
        for o in targets:
            for slot in o.material_slots:
                slot.material = m
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = int(opts.get("samples", 48))
    scene.cycles.use_denoising = True
    scene.world.color = (0.16, 0.16, 0.17)
    for name, loc, power in (("key", (0.9, 0.9, 1.2), 40.0), ("fill", (-1.0, 0.6, 0.5), 12.0),
                             ("rim", (0.2, -1.2, 0.8), 25.0)):
        light = bpy.data.lights.new("DOR_Review_" + name, "AREA")
        light.energy, light.size = power, 0.8
        lo = bpy.data.objects.new("DOR_Review_" + name, light)
        lo.location = loc
        lo.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)

# Faces tagged DOR_Region get a review colour per region. Boot pieces (DOR_Boot*) use the sole's bands
# (create_dorothy_boots.py REGIONS; region 0 and the welt 4 keep the piece's own material). Other pieces
# take --region-tint=Piece:k=r,g,b/k=r,g,b[;Piece2:...]; regions not listed keep the piece's material.
BOOT_REGION_COLOURS = {1: (0.09, 0.085, 0.08), 2: (0.30, 0.28, 0.25), 3: (0.045, 0.045, 0.045)}
REGION_TINTS = {}
for spec in filter(None, opts.get("region-tint", "").split(";")):
    piece, regions = spec.split(":", 1)
    REGION_TINTS[piece] = {int(k): tuple(float(c) for c in rgb.split(","))
                           for k, rgb in (r.split("=") for r in regions.split("/"))}
for obj in [] if CHECKER or TEXTURED else pieces:
    region = obj.data.attributes.get("DOR_Region")
    colours = REGION_TINTS.get(obj.name, BOOT_REGION_COLOURS if obj.name.startswith("DOR_Boot") else None)
    if region is None or colours is None or not obj.material_slots:
        continue
    base = len(obj.data.materials)
    for k, rgb in colours.items():
        m = bpy.data.materials.new(f"DOR_ReviewRegion_{obj.name}_{k}")
        m.diffuse_color = rgb + (1.0,)
        obj.data.materials.append(m)
    for poly, d in zip(obj.data.polygons, region.data):
        if d.value in colours:
            poly.material_index = base + list(colours).index(d.value)

# Heat map colours on the inspected piece: clearance from the skin, 2 mm red .. 8 mm blue.
if HEAT:
    heat = bpy.data.objects[HEAT]
    body.data.calc_loop_triangles()
    bv = [body.matrix_world @ v.co for v in body.data.vertices]
    bvh = BVHTree.FromPolygons(bv, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
    stops = [(0.0, (0.85, 0.05, 0.05)), (0.25, (0.95, 0.85, 0.1)), (0.5, (0.15, 0.8, 0.2)),
             (0.75, (0.1, 0.75, 0.85)), (1.0, (0.15, 0.25, 0.95))]
    cols = []
    for v in heat.data.vertices:
        co = heat.matrix_world @ v.co
        p, n, _, _ = bvh.find_nearest(co)
        t = min(1.0, max(0.0, ((co - p).dot(n) * 1000 - 2.0) / 6.0))
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                f = (t - t0) / (t1 - t0)
                cols.append(tuple(a + (b - a) * f for a, b in zip(c0, c1)) + (1.0,))
                break
    attr = heat.data.color_attributes.new("DOR_Heat", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.array(cols, np.float32).ravel())
    heat.data.color_attributes.active_color_name = attr.name
    grey = body.data.color_attributes.new("DOR_Grey", "FLOAT_COLOR", "POINT")
    grey.data.foreach_set("color", np.tile(np.array(SKIN, np.float32), len(body.data.vertices)))
    body.data.color_attributes.active_color_name = grey.name

cam_data = bpy.data.cameras.new("DOR_ReviewCam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("DOR_ReviewCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# name: (direction from target to camera, target, ortho scale, resolution, colour mode)
if PANELS == "legs":
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 0.48), 1.12, (440, 1000), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 0.48), 1.12, (440, 1000), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 0.48), 1.12, (440, 1000), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 0.48), 1.12, (440, 1000), "MATERIAL"),
        ("heat side", (1, 0, 0), (0, 0, 0.48), 1.12, (440, 1000), VERTEX),
        ("foot side", (1, 0, 0), (0.1, 0.02, 0.08), 0.32, (500, 500), "MATERIAL"),
        ("foot front", (0.45, 0.8, 0.45), (0.1, 0.03, 0.05), 0.32, (500, 500), "MATERIAL"),
        ("heel back", (0.35, -0.9, 0.25), (0.1, -0.06, 0.08), 0.32, (500, 500), "MATERIAL"),
        ("knee back", (0.25, -1, 0.05), (0.1, -0.03, 0.56), 0.36, (500, 500), "MATERIAL"),
        ("welt", (0.6, 0.8, 0.15), (0.1, 0.0, 0.74), 0.30, (500, 500), "MATERIAL"),
    ]
elif PANELS == "bows":
    # Find each bow as the ribbon standing more than 3.5 mm off the stocking (knot and loops).
    bows = bpy.data.objects["DOR_StockingBows"]
    stock = bpy.data.objects["DOR_Stockings"]
    sv = [stock.matrix_world @ v.co for v in stock.data.vertices]
    stree = BVHTree.FromPolygons(sv, [tuple(p.vertices) for p in stock.data.polygons], all_triangles=False)
    co = [bows.matrix_world @ v.co for v in bows.data.vertices]
    flat = Vector((1, 1, 0))
    spots = {}
    for side in (1, -1):
        raised = [c for c in co if c.x * side > 0 and (c - stree.find_nearest(c)[0]).length > 0.0035]
        ring = [c for c in sv if c.x * side > 0 and abs(c.z - 0.74) < 0.03]
        bow = sum(raised, Vector()) / len(raised)
        axis = sum(ring, Vector()) / len(ring)
        out = ((bow - axis) * flat).normalized()
        spots[side] = (bow, out)
    (pl, ol), (pr, orr) = spots[1], spots[-1]
    along = ol.cross(Vector((0, 0, 1)))       # tangent toward the leg's outer side, away from the other leg
    low = Vector((0, 0, -0.055))              # frame the knot, loops and tails together
    VIEWS = [
        ("thighs front", (0, 1, 0), (0, 0, 0.69), 0.46, (600, 600), "MATERIAL"),
        ("thighs three-quarter", (0.7, 0.7, 0.1), (0.03, 0, 0.69), 0.46, (600, 600), "MATERIAL"),
        ("left side", (1, 0, 0), (0.1, 0, 0.69), 0.46, (600, 600), "MATERIAL"),
        ("bow L", tuple(ol + Vector((0, 0, 0.15))), tuple(pl + low), 0.19, (450, 450), "MATERIAL"),
        ("bow L above", tuple(ol + Vector((0, 0, 1.2))), tuple(pl), 0.13, (450, 450), "MATERIAL"),
        ("bow L along band", tuple(along + ol * 0.25), tuple(pl + low), 0.19, (450, 450), "MATERIAL"),
        ("bow R", tuple(orr + Vector((0, 0, 0.15))), tuple(pr + low), 0.19, (450, 450), "MATERIAL"),
    ]
    garter = bpy.data.objects.get("DOR_GarterHardware")
    if garter is not None and garter.name in PIECES:
        # The left clip: the hardware's points on the body's left (+x) below the slider.
        clip = [garter.matrix_world @ v.co for v in garter.data.vertices]
        clip = [c for c in clip if c.x > 0 and c.z < 0.80]
        cl = sum(clip, Vector()) / len(clip)
        VIEWS += [
            ("garter L", (0.3, 1, 0.1), (cl.x, cl.y, 0.865), 0.22, (420, 420), "MATERIAL"),
            ("clip L", (0.35, 1, 0.3), tuple(cl), 0.06, (420, 420), "MATERIAL"),
            ("clip L side", (1, 0.3, 0.05), tuple(cl + Vector((0, 0, 0.004))), 0.06, (420, 420), "MATERIAL"),
        ]
elif PANELS == "shorts":
    # A seventh value cuts the scene with the camera's near clip at that distance from the target
    # (0 = a section through the target). Layer stacks read better from tools' section plots, though.
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 1.02), 0.56, (520, 560), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.02), 0.56, (520, 560), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 1.02), 0.56, (520, 560), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.02), 0.56, (520, 560), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.02), 0.56, (520, 560), "MATERIAL"),
        ("crotch from below", (0, 0.55, -0.83), (0, 0.0, 0.95), 0.26, (416, 416), "MATERIAL"),
        ("outer hem from below", (1, 0.3, -0.45), (0.15, 0.02, 0.95), 0.18, (416, 416), "MATERIAL"),
        ("inner hem from below", (-0.35, -0.45, -0.82), (0.05, -0.04, 0.925), 0.16, (416, 416), "MATERIAL"),
        ("garter tab", (0.35, 1, 0.15), (0.085, 0.08, 0.78), 0.14, (416, 416), "MATERIAL"),
        # v3 (2026-11-19): the fold relief at the front hip crease and under the seat.
        ("hip crease", (0.45, 1, 0.25), (0.07, 0.07, 1.0), 0.2, (416, 416), "MATERIAL"),
        ("under the seat", (0.45, -1, 0.1), (0.07, -0.08, 0.97), 0.2, (416, 416), "MATERIAL"),
    ]
elif PANELS == "corset":
    # The A-pose arm hangs beside the torso: the side views clip it away 0.16 m from the midline.
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 1.31), 0.34, (480, 520), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.31), 0.34, (480, 520), "MATERIAL", 0.16),
        ("back", (0, -1, 0), (0, 0, 1.31), 0.34, (480, 520), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.31), 0.34, (480, 520), "MATERIAL", 0.2),
        ("neckline from above", (0, 0.75, 0.66), (0, 0.06, 1.37), 0.26, (416, 416), "MATERIAL"),
        ("underbust from below", (0.25, 0.85, -0.47), (0, 0.06, 1.31), 0.28, (416, 416), "MATERIAL"),
        ("side lace", (0.85, 0.5, -0.15), (0.11, 0.04, 1.27), 0.16, (416, 416), "MATERIAL", 0.25),
        ("hem point", (0.3, 1, -0.25), (0, 0.12, 1.255), 0.14, (416, 416), "MATERIAL"),
        # v2 (2026-11-18): the gore and U seam cord, and the lace's front end at the panel hem.
        ("gore and cup seam", (0.25, 1, 0.1), (0.03, 0.11, 1.335), 0.13, (416, 416), "MATERIAL"),
        ("lace front end", (0.55, 1, -0.1), (0.08, 0.08, 1.265), 0.11, (416, 416), "MATERIAL"),
    ]
elif PANELS == "vest":
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 1.38), 0.42, (480, 540), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.38), 0.42, (480, 540), "MATERIAL", 0.17),
        ("back", (0, -1, 0), (0, 0, 1.38), 0.42, (480, 540), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.38), 0.42, (480, 540), "MATERIAL", 0.2),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.38), 0.42, (480, 540), "MATERIAL", 0.2),
        ("shoulder from above", (0.15, 0.05, 1), (0.08, -0.03, 1.52), 0.24, (416, 416), "MATERIAL"),
        ("bow front", (0.3, 1, 0.25), (0.1, -0.02, 1.53), 0.15, (416, 416), "MATERIAL"),
        ("bow back", (0.3, -1, 0.25), (0.1, -0.04, 1.53), 0.15, (416, 416), "MATERIAL"),
        ("armhole", (1, 0.15, 0.05), (0.12, 0.0, 1.40), 0.26, (416, 416), "MATERIAL", 0.05),
        ("hem and front edge", (0.35, 0.8, -0.5), (0.09, 0.05, 1.26), 0.2, (416, 416), "MATERIAL"),
        # v2 (2026-11-18): the shoulder bow's tails lie down the upper arm to about x 0.24, z 1.44.
        ("bow tails front", (0.25, 1, 0.15), (0.17, -0.03, 1.49), 0.2, (416, 416), "MATERIAL"),
        ("bow tails back", (0.25, -1, 0.15), (0.17, -0.04, 1.49), 0.2, (416, 416), "MATERIAL"),
    ]
elif PANELS == "vestopen":
    # Open fronts (2026-11-19): how far the vest's fronts stand off the corset below the bust, one row per sheet.
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 1.33), 0.36, (400, 460), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0.04, 1.33), 0.36, (400, 460), "MATERIAL", 0.17),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.33), 0.36, (400, 460), "MATERIAL", 0.2),
        ("from below", (0.35, 0.8, -0.5), (0.08, 0.06, 1.29), 0.26, (400, 460), "MATERIAL"),
        # unclipped, so --textured (Cycles, which drops near-clip sections) keeps an angled view
        ("front-left", (0.45, 0.9, 0.1), (0.03, 0.02, 1.33), 0.36, (400, 460), "MATERIAL"),
        ("left front edge", (0.6, 1, -0.1), (0.1, 0.1, 1.30), 0.2, (400, 460), "MATERIAL"),
    ]
elif PANELS == "denim":
    # Worn denim (2026-11-20): the shorts and vest at a distance, then the seams, hem and edges close up.
    # Unclipped, for --textured.
    VIEWS = [
        ("shorts front", (0, 1, 0), (0, 0, 1.02), 0.56, (440, 480), "MATERIAL"),
        ("shorts back", (0, -1, 0), (0, 0, 1.02), 0.56, (440, 480), "MATERIAL"),
        ("vest back", (0, -1, 0), (0, 0, 1.38), 0.42, (440, 480), "MATERIAL"),
        ("vest front-left", (0.45, 0.9, 0.1), (0.03, 0.02, 1.33), 0.36, (440, 480), "MATERIAL"),
        ("waistband and fly", (0.35, 1, 0.1), (0.02, 0.1, 1.10), 0.16, (440, 440), "MATERIAL"),
        ("hip crease", (0.45, 1, 0.25), (0.07, 0.07, 1.0), 0.2, (440, 440), "MATERIAL"),
        ("seat seam", (0.25, -1, 0.1), (0.03, -0.08, 1.02), 0.2, (440, 440), "MATERIAL"),
        ("hem", (0.8, 0.6, -0.12), (0.13, 0.02, 0.94), 0.14, (440, 440), "MATERIAL"),
        ("vest back band", (0.15, -1, 0.08), (0.03, -0.08, 1.30), 0.18, (440, 440), "MATERIAL"),
        ("vest front edge", (0.6, 1, -0.1), (0.1, 0.1, 1.30), 0.2, (440, 440), "MATERIAL"),
    ]
elif PANELS == "hardware":
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 1.27), 0.44, (480, 560), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.27), 0.44, (480, 560), "MATERIAL", 0.17),
        ("back", (0, -1, 0), (0, 0, 1.27), 0.44, (480, 560), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.27), 0.44, (480, 560), "MATERIAL", 0.2),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.27), 0.44, (480, 560), "MATERIAL", 0.2),
        # v2 (2026-11-18): buckle at the front centre z 1.215, loops at psi 0 and +-27 (back) and
        # +-130 (front, x +-0.081), belt tip ending at x -0.053 on the body's right.
        ("buckle", (0.3, 1, 0.2), (0, 0.13, 1.215), 0.08, (416, 416), "MATERIAL"),
        ("fly", (0.35, 1, 0.1), (0, 0.1, 1.11), 0.2, (416, 416), "MATERIAL"),
        ("belt tip", (-0.25, 1, 0.15), (-0.035, 0.125, 1.215), 0.1, (416, 416), "MATERIAL"),
        ("belt cut from above", (0.25, 0.35, 1), (0.07, 0.02, 1.21), 0.2, (416, 416), "MATERIAL", 0.03),
        ("loop back", (0.25, -1, 0.15), (0.046, -0.041, 1.22), 0.09, (416, 416), "MATERIAL"),
        ("loop front", (0.75, 0.65, 0.1), (0.081, 0.10, 1.215), 0.09, (416, 416), "MATERIAL"),
    ]
elif PANELS == "outfit":
    # Stage 6 (2026-11-18): the whole look, then close-ups of the detail the textures carry.
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("corset", (0.15, 1, 0.08), (0, 0.05, 1.32), 0.24, (480, 480), "MATERIAL"),
        ("embroidery", (0.2, 1, 0.12), (0.04, 0.11, 1.33), 0.11, (480, 480), "MATERIAL"),
        ("shorts front", (0.12, 1, 0.05), (0, 0.06, 1.10), 0.30, (480, 480), "MATERIAL"),
        ("frill", (0.8, 0.6, -0.12), (0.13, 0.02, 0.93), 0.13, (480, 480), "MATERIAL"),
        ("welt and bow", (0.55, 1, 0.05), (0.09, 0.03, 0.74), 0.15, (480, 480), "MATERIAL"),
        ("belt and buckle", (0.25, 1, 0.12), (0, 0.13, 1.20), 0.10, (480, 480), "MATERIAL"),
        ("vest back", (0.15, -1, 0.08), (0, -0.06, 1.36), 0.30, (480, 480), "MATERIAL"),
        ("shoulder bow", (0.45, 0.55, 0.7), (0.115, -0.035, 1.545), 0.13, (480, 480), "MATERIAL"),
    ]
elif PANELS == "folds":
    # v3 fold pass (2026-11-19): where the textures' fold creases are (texture_dorothy_outfit.py TEX_FOLDS).
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("hip crease", (0.45, 1, 0.25), (0.07, 0.07, 1.0), 0.2, (480, 480), "MATERIAL"),
        ("crotch", (0.0, 1, -0.15), (0.0, 0.08, 0.97), 0.16, (480, 480), "MATERIAL"),
        ("under the seat", (0.45, -1, 0.1), (0.07, -0.08, 0.97), 0.2, (480, 480), "MATERIAL"),
        ("waistband", (0.25, 1, 0.1), (0.04, 0.1, 1.17), 0.18, (480, 480), "MATERIAL"),
        ("back of the knee", (0.25, -1, 0.05), (0.1, -0.03, 0.56), 0.24, (480, 480), "MATERIAL"),
        ("front of the knee", (0.25, 1, 0.05), (0.1, 0.03, 0.52), 0.24, (480, 480), "MATERIAL"),
        ("vest armhole back", (0.55, -1, 0.1), (0.1, -0.06, 1.40), 0.22, (480, 480), "MATERIAL"),
        ("vest armhole front", (0.55, 1, 0.1), (0.1, 0.06, 1.40), 0.22, (480, 480), "MATERIAL"),
    ]
elif PANELS == "ribbons":
    # Ribbon revision (2026-11-19): the bows' tails hang free (create_dorothy_stocking_bows.py and
    # create_dorothy_vest.py HANG). Thigh bow knot at about (0.108, 0.042, 0.70), tails down to z 0.52;
    # shoulder bow at (0.115, -0.035, 1.545), tails ending near (0.25, 0.0, 1.454) and (0.24, -0.075, 1.462).
    VIEWS = [
        ("front", (0, 1, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 0.86), 1.84, (500, 1000), "MATERIAL"),
        ("thigh bow", (0.55, 1, 0.05), (0.10, 0.04, 0.635), 0.26, (480, 480), "MATERIAL"),
        ("thigh bow, outer side", (1, 0.1, 0.05), (0.11, 0.04, 0.635), 0.26, (480, 480), "MATERIAL"),
        ("thigh tail tips", (0.7, 0.8, -0.1), (0.13, 0.06, 0.55), 0.10, (480, 480), "MATERIAL"),
        ("shoulder bow, front", (0.3, 1, 0.25), (0.18, -0.03, 1.50), 0.17, (480, 480), "MATERIAL"),
        ("shoulder bow, back", (0.3, -1, 0.25), (0.18, -0.04, 1.50), 0.17, (480, 480), "MATERIAL"),
        ("shoulder tails, outer side", (1, 0.0, 0.1), (0.2, -0.035, 1.49), 0.18, (480, 480), "MATERIAL"),
        ("shoulder tail tips", (0.6, 0.6, 0.1), (0.245, -0.035, 1.458), 0.09, (480, 480), "MATERIAL"),
    ]
elif PANELS == "boots":
    VIEWS = [
        ("front", (0, 1, 0.08), (0, 0.02, 0.13), 0.42, (520, 400), "MATERIAL"),
        ("side", (1, 0, 0), (0.1, 0.025, 0.12), 0.38, (520, 400), "MATERIAL"),
        ("back", (0, -1, 0.08), (0, 0.0, 0.13), 0.42, (520, 400), "MATERIAL"),
        ("three-quarter", (0.75, 0.75, 0.25), (0.06, 0.03, 0.12), 0.42, (520, 400), "MATERIAL"),
        ("lacing", (0.2, 0.75, 0.7), (0.10, 0.02, 0.13), 0.14, (416, 416), "MATERIAL"),
        ("bow", (0.1, 1, 0.5), (0.098, 0.0, 0.18), 0.07, (416, 416), "MATERIAL"),
        ("toe", (0.4, 1, 0.35), (0.10, 0.12, 0.045), 0.11, (416, 416), "MATERIAL"),
        ("heel", (0.25, -1, 0.15), (0.10, -0.09, 0.07), 0.13, (416, 416), "MATERIAL"),
        ("pull tab", (0.6, -1, 0.35), (0.10, -0.10, 0.18), 0.07, (416, 416), "MATERIAL"),
        ("side strap", (1, -0.15, 0.1), (0.13, -0.03, 0.14), 0.10, (416, 416), "MATERIAL"),
        ("bare inner side", (-1, 0, 0), (0.10, 0.025, 0.12), 0.34, (560, 420), "MATERIAL"),
        ("section at the leg's centre", (1, 0, 0), (0.0975, 0.0, 0.10), 0.30, (560, 420), "MATERIAL", 0.0),
        ("sole from below", (0.25, 0.3, -1), (0.10, 0.02, 0.03), 0.34, (560, 420), "MATERIAL"),
        ("arch, inner side low", (-1, 0.15, -0.3), (0.10, -0.03, 0.03), 0.17, (416, 416), "MATERIAL"),
    ]
elif PANELS == "leather":
    # Boot and belt leather (2026-11-20): one row, so options stack into a comparison. The boots go in
    # --pieces/--textured, the clothes in --pieces2/--textured2.
    VIEWS = [
        ("waist to toe", (0.7, 0.7, 0.1), (0.02, 0.0, 0.64), 1.32, (300, 480), "MATERIAL"),
        ("boots three-quarter", (0.75, 0.75, 0.25), (0.06, 0.03, 0.12), 0.42, (560, 480), "MATERIAL"),
        ("vamp and lacing", (0.4, 1, 0.45), (0.10, 0.07, 0.07), 0.16, (480, 480), "MATERIAL"),
        ("belt and buckle", (0.25, 1, 0.12), (0, 0.13, 1.20), 0.10, (480, 480), "MATERIAL"),
    ]
elif PANELS == "redboots":
    # Dorothy's Red Boots (create_dorothy_red_boots.py): the collar at z 0.30, the boot from y -0.13 to 0.16.
    VIEWS = [
        ("front", (0, 1, 0.08), (0, 0.02, 0.165), 0.42, (440, 400), "MATERIAL"),
        ("outer side", (1, 0, 0), (0.1, 0.015, 0.16), 0.40, (440, 400), "MATERIAL"),
        ("back", (0, -1, 0.08), (0, -0.02, 0.165), 0.42, (440, 400), "MATERIAL"),
        ("three-quarter", (0.75, 0.75, 0.25), (0.06, 0.03, 0.16), 0.46, (440, 400), "MATERIAL"),
        ("with the outfit", (0.7, 0.7, 0.1), (0.02, 0.0, 0.64), 1.32, (240, 400), "MATERIAL"),
        ("bare inner side", (-1, 0, 0), (0.10, 0.015, 0.16), 0.40, (440, 399), "MATERIAL"),   # 399: a row of its own
        ("section at the leg's centre", (1, 0, 0), (0.0975, 0.015, 0.16), 0.40, (440, 399), "MATERIAL", 0.0),
        ("collar", (0.45, -0.7, 0.75), (0.10, -0.06, 0.29), 0.20, (360, 360), "MATERIAL"),
        ("toe", (0.4, 1, 0.35), (0.10, 0.12, 0.045), 0.12, (360, 360), "MATERIAL"),
        ("heel", (0.6, -1, 0.12), (0.10, -0.08, 0.05), 0.15, (360, 360), "MATERIAL"),
        ("sole from below", (0.25, 0.3, -1), (0.10, 0.02, 0.03), 0.36, (360, 360), "MATERIAL"),
    ]
elif PANELS == "redboots-detail":
    # Red boots texture close-ups (stage 6): the back seam runs at y -0.11 to -0.13, the collar fold at z 0.30,
    # the ball creases about the Toes head (y 0.065), the ankle ripples at z 0.12 to 0.16.
    VIEWS = [
        ("back seam", (0.35, -1, 0.1), (0.097, -0.117, 0.20), 0.10, (400, 400), "MATERIAL"),
        ("collar topstitch", (0.9, -0.35, 0.15), (0.11, -0.085, 0.285), 0.07, (400, 400), "MATERIAL"),
        ("lining", (0.15, -0.45, 1), (0.10, -0.06, 0.29), 0.17, (400, 400), "MATERIAL"),
        ("instep ripples", (0.55, 1, 0.45), (0.10, 0.02, 0.14), 0.12, (400, 400), "MATERIAL"),
        ("ball creases", (0.35, 0.8, 0.9), (0.10, 0.07, 0.07), 0.10, (400, 400), "MATERIAL"),
    ]
else:
    raise SystemExit(f"unknown panel set {PANELS}")
if TEXTURED:   # Cycles renders a near-clip section as the inside of a closed solid: black
    VIEWS = [v for v in VIEWS if len(v) < 7]


def render(view):
    name, direction, target, scale, (rx, ry), mode = view[:6]
    d = Vector(direction).normalized()
    scene.render.resolution_x, scene.render.resolution_y = rx, ry
    if STOCKINGS is not None:
        STOCKINGS.hide_render = name.startswith("bare")
    cam_data.ortho_scale = scale
    cam_data.clip_start = 4 - view[6] if len(view) > 6 else 0.1
    cam.location = Vector(target) + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if not TEXTURED:
        sh.color_type = "TEXTURE" if CHECKER and mode == "MATERIAL" else mode
    # named after the sheet: parallel runs into one folder overwrote each other's "front" panels (2026-11-18)
    path = OUT.parent / f"_panel_{OUT.stem}_{name.replace(' ', '_')}.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    arr = np.array(img.pixels[:], np.float32).reshape(ry, rx, 4)
    bpy.data.images.remove(img)
    path.unlink()
    return arr


heights = list(dict.fromkeys(v[4][1] for v in VIEWS))
gap = 8
bg = np.array((0.12, 0.12, 0.13, 1.0), np.float32)


def row(panels, height):
    parts = []
    for p in panels:
        parts += [p, np.tile(bg, (height, gap, 1))]
    return np.concatenate(parts[:-1], axis=1)


rows = [row([render(v) for v in VIEWS if v[4][1] == h], h) for h in heights]
width = max(r.shape[1] for r in rows)


def pad(a):
    return np.concatenate([a, np.tile(bg, (a.shape[0], width - a.shape[1], 1))], axis=1) if a.shape[1] < width else a


stack = []
for r in reversed(rows):                      # images are bottom-up
    stack += [pad(r), np.tile(bg, (gap, width, 1))]
sheet = np.concatenate(stack[:-1], axis=0)
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = str(OUT)
img.file_format = "PNG"
img.save()
print("OUT sheet", OUT, sheet.shape, "panels", [v[0] for v in VIEWS])
