"""Tangerine Tide boots, clay pass renders (tools/create_tangerine_tide_boots.py builds them into
reference/game/workbench/tangerine-tide-boots.blend). Reads the workbench and saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots.blend --python-exit-code 1
      --python tools/render_tangerine_tide_boots_clay.py -- [res=900]
          projects/tangerine-tide-boots/review/boots-clay/*.png and manifest.json
  python tools/render_tangerine_tide_boots_clay.py sheet [title="..."]
          projects/tangerine-tide-boots/review/boots-clay-sheet.png (then strip metadata)

Matt clay in Workbench, one colour per piece, back faces culled except in the cuts; the body's feet region is hidden, as
the boots' mask hides it in game. Views are flipped to the game's handedness (her left on the right of a front view), as
the other review renders.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTD = ROOT / "projects/tangerine-tide-boots/review/boots-clay"
SHEET = ROOT / "projects/tangerine-tide-boots/review/boots-clay-sheet.png"
DATA = ROOT / "projects/tangerine-tide-boots/review/boots-clay.json"
SOURCE = ROOT / "projects/tangerine-tide/reference/source/outfit.png"
SOLE = -0.0068
PIECES = ["TT_BootFoot", "TT_BootShaft", "TT_BootSole", "TT_BootHeel", "TT_BootTopStrap", "TT_BootAnkleStrap",
          "TT_BootBuckles", "TT_BootRing", "TT_BootRingTab", "TT_BootZipStrip", "TT_BootStrapLoops"]
BUILD = "clay pass 3"
COLOURS = {"TT_BootFoot": (0.62, 0.42, 0.28), "TT_BootShaft": (0.80, 0.58, 0.38), "TT_BootSole": (0.16, 0.16, 0.17),
           "TT_BootHeel": (0.34, 0.34, 0.37), "TT_BootTopStrap": (0.42, 0.58, 0.82), "TT_BootAnkleStrap": (0.32, 0.68, 0.52),
           "TT_BootBuckles": (0.90, 0.75, 0.28), "TT_BootRing": (0.82, 0.38, 0.72), "TT_BootRingTab": (0.95, 0.50, 0.30),
           "TT_BootZipStrip": (0.58, 0.46, 0.88), "TT_BootStrapLoops": (0.86, 0.30, 0.30), "body": (0.62, 0.62, 0.62)}


def zw(cm):
    return SOLE + cm / 100


def blender_main(opts):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml
    res = int(opts.get("res", 900))
    OUTD.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA.read_text())
    manifest = {}
    scene = bpy.context.scene
    bpy.data.objects["Armature"].data.pose_position = "REST"
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    objs = {n: bpy.data.objects[n] for n in PIECES}

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.roughness = 1.0
        return m
    for n, o in objs.items():
        o.data.materials.clear()
        o.data.materials.append(mat("clay_" + n, COLOURS[n]))
    # the body: its feet region hidden (the boots' mask), its forearms cut away (the A-pose hands stand in the side views)
    code = ml.body_region_codes(body)
    G = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Elbow", "Wrist", "Finger"))}
    drop = [abs(code[v.index] - 150) <= 2 or sum(g.weight for g in v.groups if g.group in G) > 0.5 for v in body.data.vertices]
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(drop[v.index] for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()
    body.data.materials.clear()
    body.data.materials.append(mat("clay_body", COLOURS["body"]))
    # a copy of the body with its right leg cut away, for the inner-side views of her left boot
    half = body.copy()
    half.data = body.data.copy()
    scene.collection.objects.link(half)
    bm = bmesh.new()
    bm.from_mesh(half.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0.03 and f.calc_center_median().z < 0.75], context="FACES")
    bm.to_mesh(half.data)
    bm.free()
    # her left boot alone (x > 0) for the inner views: split each piece's copy
    lefts = set()
    for n, o in objs.items():
        c = o.copy()
        c.data = o.data.copy()
        c.name = n + "_L"
        scene.collection.objects.link(c)
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0], context="FACES")
        bm.to_mesh(c.data)
        bm.free()
        lefts.add(c)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, False, False
    sh.cavity_type = "BOTH"
    scene.display.render_aa = "8"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (0.95, 0.95, 0.95)
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("TT_ClayCam", bpy.data.cameras.new("TT_ClayCam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    from bpy_extras.object_utils import world_to_camera_view
    marks = {}

    def shoot(name, label, shown, target, d, scale, clip=None, cull=True, w=res, h=res, tags=()):
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        sh.show_backface_culling = cull
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = (clip if clip is not None else 0.05), 10
        cam.scale = (-1, 1, 1)
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.filepath = str(OUTD / f"{name}.png")
        bpy.context.view_layer.update()
        if tags:                                                    # labels: world points to pixels, drawn in by the sheet step
            marks[name] = []
            for text, wp in tags:
                v = world_to_camera_view(scene, cam, Vector(wp))
                marks[name].append((text, v.x, 1 - v.y))
        bpy.ops.render.render(write_still=True)
        manifest[name] = label
        print("OUT", name, flush=True)

    # the paint guides (the side panels' U seams, drawn in the texture later), shown as thin dark lines
    guides_all, guides_left = set(), set()
    for gi, g in enumerate(data.get("paint_guides", [])):
        for side in (1, -1):
            cu = bpy.data.curves.new(f"TT_PaintGuide{gi}{side}", "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0007, 2
            sp = cu.splines.new("POLY")
            pts = g["points_left_boot"]
            sp.points.add(len(pts) - 1)
            for k, (x, y, z) in enumerate(pts):
                sp.points[k].co = (x * side, y, z, 1)
            ob_ = bpy.data.objects.new(cu.name, cu)
            ob_.data.materials.append(mat("clay_guide", (0.22, 0.12, 0.06)))
            scene.collection.objects.link(ob_)
            ob_.select_set(False)
            bpy.context.view_layer.objects.active = ob_
            ob_.select_set(True)
            bpy.ops.object.convert(target="MESH")
            ob_.select_set(False)
            guides_all.add(ob_)
            if side == 1:
                guides_left.add(ob_)
    boots = set(objs.values()) | guides_all
    lefts = lefts | guides_left
    worn = boots | {body}
    left_worn = lefts | {half}
    LB = (0.100, -0.030)                                            # her left boot, roughly
    st = data["straps"]
    shoot("worn_front", "worn, front", worn, (0.0, -0.02, zw(17)), (0, 1, 0.12), 0.46)
    shoot("worn_back", "worn, back", worn, (0.0, -0.02, zw(17)), (0, -1, 0.12), 0.46)
    shoot("worn_outer", "worn, her left boot's outer side", worn, (LB[0], LB[1], zw(17)), (1, 0, 0.04), 0.40)
    shoot("worn_inner", "worn, her left boot's inner side (right leg and boot cut away)", left_worn, (LB[0], LB[1], zw(17)), (-1, 0, 0.04), 0.40)
    shoot("worn_34", "worn, three-quarter front (her left)", worn, (0.05, -0.01, zw(17)), (0.8, 1, 0.25), 0.46)
    shoot("alone_both", "both boots alone, front three-quarter", boots, (0.0, 0.0, zw(15)), (0.45, 1, 0.35), 0.44)
    shoot("above", "her left boot from above, into the shaft (the leg hidden)", lefts, (LB[0], -0.05, zw(20)), (0.0, 0.0001, 1), 0.20)
    shoot("below", "the soles from below", boots, (0.0, 0.01, zw(2)), (0.0, 0.0001, -1), 0.40)
    for key, lab in (("top", "the top strap's buckle, its folded start, tongue and keeper (her left, outer side)"),
                     ("ankle", "the ankle strap's buckle, its folded start, tongue and keeper (her left, outer side)")):
        bw, ow = Vector(st[key].get("frame_mid_world", st[key]["buckle_world"])), Vector(st[key]["out_world"])
        shoot(f"close_buckle_{key}", lab, worn, tuple(bw + Vector((0, -0.006, 0))), tuple(ow + Vector((0, 0, 0.15))), 0.085)
        shoot(f"close_buckle_{key}_side", lab.split(",")[0] + ", side-on along the strap (layers)", boots,
              tuple(bw), tuple(Vector((-ow.y, ow.x, 0.05))), 0.05)
    rc = Vector(data["straps"]["ring_centre_world"])
    out_r = Vector((rc.x - 0.0995, rc.y + 0.0525, 0)).normalized()
    shoot("close_ring", "the harness ring at her left inner ankle, its tab and the strap through it", left_worn, tuple(rc + Vector((0, 0, -0.008))),
          tuple(out_r + Vector((0, 0, 0.1))), 0.10)
    shoot("close_ring_edge", "the harness ring edge-on from the front: the strap under its front rim, over its back rim", lefts,
          tuple(rc), tuple(Vector((-out_r.y, out_r.x, 0)) * (1 if out_r.x < 0 else -1) + out_r * 0.25 + Vector((0, 0, 0.05))), 0.07)
    shoot("close_ring_below", "the ring's tab from below, folded round the lower rim", lefts, tuple(rc + Vector((0, 0, -0.015))),
          tuple(out_r + Vector((0, 0, -0.6))), 0.07)
    zc = Vector(data["straps"]["top"]["zip_world"])
    shoot("close_zip", "the zip strip on her left inner side, from the shaft's top to the ankle strap (the zip is painted later)",
          left_worn, (zc.x, zc.y, zw(23.0)), (-1, 0.15, 0.05), 0.17)
    shoot("close_zip_top", "the strip's top and the top strap crossing it", lefts, (zc.x, zc.y, zw(26.5)), (-1, 0.5, 0.35), 0.07)
    shoot("close_top_edge", "the shaft's top edge, turned in, and the calf in it", worn, (0.150, -0.045, zw(29.0)), (1, 0.5, 0.7), 0.09)
    shoot("close_toe", "the toe", boots, (0.105, 0.125, zw(4.5)), (0.4, 1, 0.35), 0.12)
    shoot("close_heel", "the heel block and its join to the sole (outer side)", boots, (0.10, -0.085, zw(3)), (1, -0.35, 0.05), 0.12)
    shoot("close_heel_back", "the heel from behind", boots, (0.10, -0.10, zw(4)), (0.15, -1, 0.15), 0.12)
    shoot("cut_top", "cut level at 28 cm: the two layers (shell and lining, 4 mm) and the calf inside", lefts | {half},
          (LB[0], -0.055, zw(28.0)), (0, 0.0001, 1), 0.16, clip=3.0, cull=False)
    shoot("cut_ankle", "cut level at 18 cm: the shaft's wall and the leg inside", lefts | {half},
          (LB[0], -0.05, zw(18.0)), (0, 0.0001, 1), 0.16, clip=3.0, cull=False)
    shoot("cut_side", "cut through her left boot's middle (x = 10 cm): the footbed, sole, heel; the hidden foot left out",
          lefts | {half}, (0.100, -0.0, zw(15)), (1, 0, 0), 0.40, clip=3.0, cull=False)
    up = Vector((0, 0, 1))
    for key in ("top", "ankle"):
        bw, ow = Vector(st[key]["buckle_world"]), Vector(st[key]["out_world"])
        ow = Vector((ow.x, ow.y, 0)).normalized()
        back = -up.cross(ow)                                        # along the strap, toward its tail (outer -> back)
        shoot(f"tail_{key}", f"the {key} strap's tail past its keeper, from the outer back", worn,
              tuple(bw + back * 0.035), tuple(ow + back * 0.9 + up * 0.25), 0.075)
        shoot(f"fold_{key}", f"section through the {key} buckle along the strap's middle, from above: the start folded round the "
              "hinge bar and sewn down, the tongue over it, the prong through the tongue to the roller, the keeper",
              boots, tuple(bw + back * 0.012), (0, 0.0001, 1), 0.06, clip=3.0, cull=False)
    shoot("cut_heel_seat", "section through the heel seat (x = 10 cm): the upper's edge on the welt, the slab, the heel block",
          lefts, (0.100, -0.080, zw(4.0)), (1, 0, 0), 0.09, clip=3.0, cull=False)
    # the shaft wall at the back below the fold: find the layers on a line through it, to label them
    o_ = Vector((0.100, -0.20, zw(27.0)))
    hits = []
    for ob_, labs in ((next(o for o in lefts if o.name == "TT_BootShaft_L"), ["outer shell", "lining (turned in)"]), (half, ["calf"])):
        mi = ob_.matrix_world.inverted()
        p_ = o_.copy()
        for lab_ in labs:
            ok, loc, nrm, idx = ob_.ray_cast(mi @ p_, (mi.to_3x3() @ Vector((0, 1, 0))).normalized(), distance=0.2)
            if not ok:
                break
            w_ = ob_.matrix_world @ loc
            hits.append((lab_, w_))
            p_ = w_ + Vector((0, 2e-4, 0))
    hits.sort(key=lambda h: h[1].y)
    tags = [(lab_, tuple(w_)) for lab_, w_ in hits]
    tags.append(("top edge, turned in", (0.100, hits[0][1].y + 0.002, zw(29.5)) if hits else (0.1, -0.12, zw(29.5))))
    print("LABELS", [(t_, [round(c, 4) for c in w_]) for t_, w_ in tags])
    shoot("cut_wall_back", "section of the shaft's back wall below the top (x = 10 cm): shell, lining turned in 40 mm, the calf "
          "(labelled)", lefts | {half}, (0.100, (hits[0][1].y + 0.01) if hits else -0.11, zw(27.5)), (1, 0, 0), 0.05, clip=3.0,
          cull=False, tags=tags)
    manifest["_build"] = BUILD
    manifest["_labels"] = marks
    (OUTD / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


ORDER = ["worn_front", "worn_back", "worn_outer", "SOURCE", "worn_inner", "worn_34", "SOURCE", "alone_both", "above", "below",
         "close_buckle_top", "close_buckle_top_side", "close_buckle_ankle", "close_buckle_ankle_side", "close_ring",
         "close_ring_edge", "close_ring_below", "close_zip", "close_zip_top", "close_top_edge", "close_toe", "close_heel",
         "close_heel_back", "cut_top", "cut_ankle", "cut_side", "cut_heel_seat", "cut_wall_back", "tail_top", "tail_ankle",
         "fold_top", "fold_ankle"]


def sheet(opts):
    from PIL import Image, ImageDraw, ImageFont
    man = json.loads((OUTD / "manifest.json").read_text())
    build = man.get("_build", BUILD)
    try:
        fl = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        fl = ImageFont.load_default()

    def stamp(path, labels=()):
        """The build's name in the corner of every render (and the section's labels), written into the file."""
        im = Image.open(path).convert("RGB")
        d0 = ImageDraw.Draw(im)
        for i_, (text, u, v) in enumerate(labels):                  # each label on its own line below, a leader to its point
            x0, y0 = u * im.width, v * im.height
            tx, ty = im.width * 0.55, im.height * 0.62 + 34 * i_
            d0.ellipse((x0 - 5, y0 - 5, x0 + 5, y0 + 5), fill=(200, 20, 20))
            d0.line((x0, y0, tx - 4, ty + 12), fill=(200, 20, 20), width=2)
            d0.text((tx, ty), text, fill=(200, 20, 20), font=fl)
        tw = d0.textlength(build, font=fl)
        d0.rectangle((im.width - tw - 16, im.height - 34, im.width, im.height), fill=(255, 255, 255))
        d0.text((im.width - tw - 8, im.height - 30), build, fill=(40, 40, 40), font=fl)
        im.save(path)
    if not man.get("_stamped") == build:
        for n_ in man:
            if not n_.startswith("_") and (OUTD / f"{n_}.png").exists():
                stamp(OUTD / f"{n_}.png", man.get("_labels", {}).get(n_, ()))
        for p_ in sorted((OUTD / "raking").glob("*.png")) if (OUTD / "raking").exists() else []:
            stamp(p_)
        man["_stamped"] = build
        (OUTD / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    tiles = []
    for n in ORDER:
        if n == "SOURCE":
            im = Image.open(SOURCE).convert("RGB").crop((310, 1430, 720, 1792))
            k = 560 / max(im.size)
            tiles.append((im.resize((int(im.width * k), int(im.height * k))), "the source's boots (the authority; the side panels' U seams are the paint guides drawn dark on the clay)"))
            continue
        p = OUTD / f"{n}.png"
        if p.exists():
            tiles.append((Image.open(p).convert("RGB"), man.get(n, n)))
    raking = sorted((OUTD / "raking").glob("*.png")) if (OUTD / "raking").exists() else []
    for p in raking:
        tiles.append((Image.open(p).convert("RGB"), "raking light: " + p.stem))
    T, cols, pad, lab = 560, 5, 12, 56
    rows = (len(tiles) + cols - 1) // cols
    W = cols * (T + pad) + pad
    H = 110 + rows * (T + lab + pad) + pad
    out = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(out)
    try:
        f1, f2 = ImageFont.truetype("arial.ttf", 44), ImageFont.truetype("arial.ttf", 19)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.text((pad, 28), opts.get("title", f"Tangerine Tide boots, 2026-12-12, {BUILD}"), fill=(20, 20, 20), font=f1)
    for i, (im, text) in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = pad + c * (T + pad), 110 + r * (T + lab + pad)
        k = T / max(im.size)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))
        out.paste(im, (x + (T - im.width) // 2, y + (T - im.height) // 2))
        words, line, ly = text.split(), "", y + T + 2
        for w_ in words:
            if d.textlength(line + " " + w_, font=f2) > T and line:
                d.text((x, ly), line, fill=(30, 30, 30), font=f2)
                ly += 22
                line = w_
            else:
                line = (line + " " + w_).strip()
        d.text((x, ly), line, fill=(30, 30, 30), font=f2)
    out.save(SHEET)
    print("sheet", SHEET, out.size)


if __name__ == "__main__":
    if "sheet" in sys.argv[1:2]:
        sheet(dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a))
    else:
        blender_main(dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if "=" in a))
