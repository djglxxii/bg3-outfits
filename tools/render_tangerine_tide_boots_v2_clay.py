"""Tangerine Tide boots v2, clay renders (tools/create_tangerine_tide_boots_v2.py builds them into
reference/game/workbench/tangerine-tide-boots-v2.blend). Reads the workbench and saves nothing. Derived from
tools/render_tangerine_tide_boots_clay.py (pass 3's, unchanged) for v2's pieces and views.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots-v2.blend --python-exit-code 1
      --python tools/render_tangerine_tide_boots_v2_clay.py -- [res=900]
          projects/tangerine-tide-boots/review/boots-v2-clay/*.png and manifest.json
  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots-v2.blend --python-exit-code 1
      --python tools/render_tangerine_tide_boots_raking.py -- objects=... out=projects/tangerine-tide-boots/review/boots-v2-clay/raking
  python tools/render_tangerine_tide_boots_v2_clay.py sheet
          projects/tangerine-tide-boots/review/boots-v2-clay-sheet.png: the worn views, the source's boots beside the outer and
          three-quarter views, our side and front outlines over the measured example's (lines only) with the differences in mm.
Every image is stamped with BUILD ("v2 clay 5"). Then: python outfit.py strip-metadata projects/tangerine-tide-boots.

Matt clay in Workbench, one colour per piece; the body's feet region hidden, as the boots' mask hides it in game. Views
are flipped to the game's handedness (her left on the right of a front view), as the other review renders.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "projects/tangerine-tide-boots/review"
OUTD = REVIEW / "boots-v2-clay"
SHEET = REVIEW / "boots-v2-clay-sheet.png"
DATA = REVIEW / "boots-v2-clay.json"
STUDY = REVIEW / "phan-study.json"
SOURCE = ROOT / "projects/tangerine-tide/reference/source/outfit.png"
SOLE = 0.0
PIECES = ["TT_BootUpper", "TT_BootLining", "TT_BootSole", "TT_BootHeel", "TT_BootTopStrap", "TT_BootAnkleStrap", "TT_BootKeepers",
          "TT_BootBuckles", "TT_BootProngs", "TT_BootRing", "TT_BootRingTab", "TT_BootStrapLoops"]
BUILD = "v2 clay 5"
COLOURS = {"TT_BootUpper": (0.74, 0.52, 0.34), "TT_BootSole": (0.16, 0.16, 0.17),
           "TT_BootHeel": (0.36, 0.30, 0.26), "TT_BootLining": (0.93, 0.86, 0.70),
           "TT_BootTopStrap": (0.42, 0.58, 0.82), "TT_BootAnkleStrap": (0.32, 0.68, 0.52), "TT_BootKeepers": (0.58, 0.46, 0.88),
           "TT_BootBuckles": (0.90, 0.75, 0.28), "TT_BootProngs": (0.98, 0.92, 0.55), "TT_BootRing": (0.82, 0.38, 0.72),
           "TT_BootRingTab": (0.95, 0.50, 0.30), "TT_BootStrapLoops": (0.86, 0.30, 0.30), "body": (0.62, 0.62, 0.62)}


def zw(cm):
    return SOLE + cm / 100


def blender_main(opts):
    import bmesh
    import bpy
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
    half = body.copy()
    half.data = body.data.copy()
    scene.collection.objects.link(half)
    bm = bmesh.new()
    bm.from_mesh(half.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0.03 and f.calc_center_median().z < 0.75], context="FACES")
    bm.to_mesh(half.data)
    bm.free()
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
    for o in [o for o in scene.objects if o.type == "MESH" and (o.name.startswith("BLK_") or o.name.startswith("TT_Skirt")
                                                               or (o.name.startswith("TT_") and o.users_collection
                                                                   and o.users_collection[0].name == "TT_ClothesItem"))]:
        o.hide_render = True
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

    only = set(filter(None, opts.get("only", "").split(",")))      # clay 4: render just these views (a check)

    def shoot(name, label, shown, target, d, scale, clip=None, cull=True, w=res, h=res, tags=(), rake=False, slab=None):
        if only and name not in only:
            return
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        sh.show_backface_culling = cull
        sh.show_specular_highlight = rake                           # raking: the studio light swung round to graze the surface
        sh.studiolight_rotate_z = 1.45 if rake else 0.0
        sh.show_shadows = rake
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start = clip if clip is not None else 0.05
        cam.data.clip_end = cam.data.clip_start + slab if slab else 10   # a slab: only what lies within `slab` m of the cut [clay 4]
        cam.scale = (-1, 1, 1)
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.filepath = str(OUTD / f"{name}.png")
        bpy.context.view_layer.update()
        if tags:
            marks[name] = []
            for text, wp in tags:
                v = world_to_camera_view(scene, cam, Vector(wp))
                marks[name].append((text, v.x, 1 - v.y))
        bpy.ops.render.render(write_still=True)
        manifest[name] = label
        print("OUT", name, flush=True)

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
    LB = (0.103, -0.025)
    st = data["straps"]
    shoot("worn_front", "worn, front", worn, (0.0, -0.01, zw(15)), (0, 1, 0.12), 0.40)
    shoot("worn_back", "worn, back", worn, (0.0, -0.01, zw(15)), (0, -1, 0.12), 0.40)
    shoot("worn_outer", "worn, her left boot's outer side (buckles)", worn, (LB[0], LB[1], zw(15)), (1, 0, 0.04), 0.34)
    shoot("worn_inner", "worn, her left boot's inner side (right leg and boot cut away; the zip a paint guide)", left_worn,
          (LB[0], LB[1], zw(15)), (-1, 0, 0.04), 0.34)
    shoot("worn_34", "worn, three-quarter front (her left)", worn, (0.05, 0.0, zw(15)), (0.8, 1, 0.25), 0.40)
    shoot("alone_both", "both boots alone, front three-quarter", boots, (0.0, 0.01, zw(14)), (0.45, 1, 0.35), 0.40)
    shoot("above", "her left boot from above, into the shaft (the leg hidden)", lefts, (LB[0], -0.04, zw(20)), (0.0, 0.0001, 1), 0.32)
    shoot("below", "the soles from below: lugs and channels", boots, (0.0, 0.015, zw(2)), (0.0, 0.0001, -1), 0.34)
    up = Vector((0, 0, 1))
    for key in ("top", "ankle"):
        bw, ow = Vector(st[key]["buckle_world"]), Vector(st[key]["out_world"])
        fm = Vector(st[key]["frame_mid_world"])
        oh = Vector((ow.x, ow.y, 0)).normalized()
        back = -up.cross(oh)                                        # along the strap, toward its tail (outer -> back)
        shoot(f"close_buckle_{key}", f"the {key} strap's roller buckle, chape, keeper and tail (her left, outer side)", worn,
              tuple(fm + back * 0.012), tuple(ow + Vector((0, 0, 0.12))), 0.085)
        shoot(f"close_buckle_{key}_behind", f"the {key} buckle from behind the fold: the chape round the hinge bar, the prong's eye in its slot",
              boots, tuple(bw), tuple(oh * 0.55 + back * 1.0 + up * 0.25), 0.05)
        shoot(f"close_buckle_{key}_side", f"the {key} buckle side-on along the strap (the layers)", boots, tuple(fm), tuple(Vector((-oh.y, oh.x, 0.05))), 0.05)
        kw = Vector(st[key]["keeper_world"])
        shoot(f"close_keeper_{key}", f"the {key} strap's keeper round the tail and the chape, and the tail's tip", worn,
              tuple(kw + back * 0.015), tuple(oh + back * 0.7 + up * 0.3), 0.07)
        shoot(f"fold_{key}", f"section through the {key} buckle along the strap's middle, from above: chape folded round the hinge bar "
              "with the keeper sewn in, the tail over it, the prong through the tail to the roller", boots,
              tuple(bw + back * 0.012), (0, 0.0001, 1), 0.06, clip=3.0, cull=False)
    rc = Vector(st["ring_centre_world"])
    ro = Vector(st["ring_out_world"])
    out_r = Vector((ro.x, ro.y, 0)).normalized()
    side_r = Vector((-out_r.y, out_r.x, 0))
    shoot("close_ring", "the round ring at her left front-inner ankle, flat on the boot: the ankle strap (one piece) under its rear "
          "rim, up through it and over its front rim; its tab below", left_worn, tuple(rc + Vector((0, 0, -0.008))), tuple(out_r + Vector((0, 0, 0.1))), 0.10)
    shoot("close_ring_edge", "the ring edge-on: tilted along the strap, rear rim on the strap, front rim on the boot under it", lefts,
          tuple(rc), tuple(side_r + out_r * 0.25 + Vector((0, 0, 0.05))), 0.07)
    shoot("close_ring_top", "the ring edge-on from above, along the boot: how far it stands off", lefts,
          tuple(rc), (out_r.x * 0.3, out_r.y * 0.3, 1.0), 0.06)
    shoot("close_ring_below", "the ring's tab from below, folded round the ring's lower side", lefts, tuple(rc + Vector((0, 0, -0.015))),
          tuple(out_r + Vector((0, 0, -0.6))), 0.07)
    shoot("close_front", "the closed front (no laces; the side panels' U seams painted), raking light", worn, (LB[0], 0.03, zw(12)),
          (0.05, 1, 0.3), 0.20, rake=True)
    shoot("close_front_34", "the closed front from three-quarter, raking light", worn, (LB[0], 0.02, zw(12)), (0.8, 1, 0.3), 0.22, rake=True)
    zc = Vector(st["top"]["zip_world"])
    shoot("cut_ring", "section along the ankle strap through the ring's middle: under the rear rim, up through, over the front rim",
          lefts, tuple(rc), (0.0, 0.0001, 1.0), 0.08, clip=3.0, cull=False)
    shoot("close_inner", "her left inner side: the zip as a paint guide line, the top strap's second loop", left_worn,
          (zc.x, zc.y, zw(17)), (-1, 0.15, 0.05), 0.24)
    shoot("close_top_edge", "the top edge, turned in and lined, and the calf in it", worn, (0.150, -0.03, zw(26.5)), (1, 0.5, 0.7), 0.10)
    shoot("close_toe", "the toe box and the welt", boots, (0.105, 0.12, zw(7)), (0.4, 1, 0.35), 0.13)
    shoot("close_sole_side", "the sole and block heel from the outer side: welt, lugs, arch gap", boots, (0.15, 0.015, zw(4)), (1, 0, 0.05), 0.31, w=res, h=res // 2)
    sh_ = {o for o in lefts if o.name.startswith(("TT_BootSole", "TT_BootHeel"))}
    shoot("sole_heel_side", "the sole and heel alone, her left, outer side", sh_, (0.103, 0.015, zw(3)), (1, 0, 0.0), 0.31, w=res, h=res // 2)
    shoot("sole_heel_below", "the sole and heel alone from below: the tread one plane, cleats, the heel's lifts", sh_,
          (0.103, 0.015, zw(1)), (0.0, 0.0001, -1), 0.31)
    shoot("above_into", "looking down into her left boot's shaft (the leg hidden): lining all the way down", lefts,
          (LB[0], -0.03, zw(27)), (0.0, -0.15, 1), 0.15)
    shoot("rake_vamp", "raking light down on the vamp and toe", lefts, (0.103, 0.07, zw(6)), (0.15, 0.35, 1), 0.17, rake=True)
    shoot("close_heel_back", "the heel from behind", boots, (0.10, -0.10, zw(5)), (0.15, -1, 0.15), 0.13)
    shoot("cut_front", "section at 12 cm (over the instep, where the laces were): one closed wall, the leg inside", lefts | {half},
          (LB[0], -0.01, zw(12.0)), (0, 0.0001, 1), 0.22, clip=3.0, cull=False)
    shoot("cut_side", "section through her left boot's middle (x = 10.3 cm): toe box, vamp, sole and heel, lining; the hidden foot left out",
          lefts | {half}, (0.103, 0.01, zw(13)), (1, 0, 0), 0.34, clip=3.0, cull=False)
    shoot("cut_top", "section at 25.5 cm: shell and lining (4 mm) and the calf inside", lefts | {half},
          (LB[0], -0.05, zw(25.5)), (0, 0.0001, 1), 0.16, clip=3.0, cull=False)
    lw = Vector(st["top"]["loops_world"][0])
    shoot("cut_strap_loop", "section through the top strap and its back loop (across the strap): the loop's feet on the shaft",
          lefts, tuple(lw), (1, 0, 0), 0.05, clip=3.0, cull=False)
    shoot("cut_strap_loop_end", "closer: the loop's upper end on the shaft (section)", lefts, tuple(Vector(lw) + Vector((0, 0, 0.019))),
          (1, 0, 0), 0.02, clip=3.0, cull=False)
    shoot("cut_strap_loop_slab", "the same section, only a 2 mm slab behind the cut (no shaft beyond it seen past the feet)", lefts,
          tuple(lw), (1, 0, 0), 0.05, clip=3.0, cull=False, slab=0.002)
    # clay 4 [coordinator: pictures for what could not be judged]
    shoot("heel_seat_down", "lit, straight down into her left boot's heel seat: the lining uncut", lefts, (LB[0], -0.055, zw(3)),
          (0.0, 0.0001, 1), 0.08, rake=True)
    shoot("heel_tread_rear", "the heel's tread from behind and below, straight on", sh_, (0.103, -0.06, 0.004), (0.0, -0.45, -1), 0.08)
    shoot("heel_rear", "the heel block straight from behind, low", sh_, (0.103, -0.07, 0.025), (0.0, -1, -0.05), 0.08)
    shoot("cut_heel_seat", "section through the heel seat (x = 10.3 cm), close: the lining's foot on the insole", lefts,
          (0.103, -0.075, zw(6.2)), (1, 0, 0), 0.04, clip=3.0, cull=False)
    for key in ("top", "ankle"):
        kw = Vector(st[key]["keeper_world"])
        ow = Vector(st[key]["out_world"])
        oh = Vector((ow.x, ow.y, 0)).normalized()
        back = -up.cross(oh)
        shoot(f"cut_keeper_{key}", f"section across the {key} strap through its keeper: keeper round chape, strap and tail", boots,
              tuple(kw), tuple(back), 0.03, clip=3.0, cull=False)
    for key in ("top", "ankle"):
        tw = Vector(st[key]["tail_tip_world"])
        shoot(f"tail_tip_{key}", f"the {key} strap's tail tip edge-on, from above", boots, tuple(tw), (0.0, 0.0001, 1), 0.04)
    shoot("close_loop_back", "the straps' loops at the back", worn, (0.10, -0.10, zw(19)), (0.2, -1, 0.1), 0.16)
    manifest["_build"] = BUILD
    manifest["_labels"] = marks
    (OUTD / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


ORDER = ["worn_front", "worn_back", "worn_outer", "SOURCE", "OVERLAY_SIDE", "worn_34", "SOURCE", "OVERLAY_FRONT", "worn_inner",
         "alone_both", "above", "above_into", "below", "close_sole_side", "sole_heel_side", "sole_heel_below", "close_toe",
         "close_heel_back", "close_front", "close_front_34", "rake_vamp",
         "cut_front", "cut_side", "close_buckle_top", "close_buckle_top_behind", "close_buckle_top_side", "close_keeper_top",
         "fold_top", "close_buckle_ankle", "close_buckle_ankle_behind", "close_buckle_ankle_side", "close_keeper_ankle",
         "fold_ankle", "tail_tip_top", "tail_tip_ankle", "close_ring", "close_ring_edge", "close_ring_top", "close_ring_below", "cut_ring",
         "close_inner", "close_loop_back", "cut_strap_loop", "cut_strap_loop_end", "cut_strap_loop_slab", "cut_keeper_top",
         "cut_keeper_ankle", "heel_seat_down", "heel_tread_rear", "heel_rear", "cut_heel_seat",
         "close_top_edge", "cut_top"]


def overlay(kind, T, font, small):
    """Our outline (blue) over the measured example's (orange), lines only, mm; the differences written beside."""
    from PIL import Image, ImageDraw
    ours = json.loads(DATA.read_text())
    ex = json.loads(STUDY.read_text())
    im = Image.new("RGB", (T, T), (255, 255, 255))
    d = ImageDraw.Draw(im)
    if kind == "side":
        key_h, key_l, lo, hi = "by_height_z_yback_yfront", "by_y_ztop_zbottom", -140.0, 170.0
        a_, b_ = ex["side_silhouette_mm"], ours["side_silhouette_mm"]
    else:
        key_h, key_l, lo, hi = "by_height_z_xin_xout", "by_x_ztop", 35.0, 170.0
        a_, b_ = ex["front_silhouette_mm"], ours["front_silhouette_mm"]
    k = (T - 60) / max(hi - lo, 285.0)
    ox, oy = 30 - lo * k + ((T - 60) - (hi - lo) * k) / 2, T - 40

    def P(u, z):
        return (ox + u * k * (-1 if kind == "front" else 1) + (0 if kind != "front" else (hi + lo) * k), oy - z * k)
    for sil, col in ((a_, (230, 120, 20)), (b_, (30, 90, 200))):
        rows = [r for r in sil[key_h] if r[0] >= 10.0]
        for ci in (1, 2):
            d.line([P(r[ci], r[0]) for r in rows], fill=col, width=2)
        top = [r for r in sil[key_l]]
        d.line([P(r[0], r[1]) for r in top], fill=col, width=2)
    d.line((10, oy, T - 10, oy), fill=(160, 160, 160), width=1)
    cmpk = "side_back_front_y_by_height_mm" if kind == "side" else "front_x_by_height_mm"
    cm = ours["comparison"][cmpk]
    ad = {r[0]: r for r in a_[key_h]}
    lines = [f"{kind} outline, mm: example orange, ours blue"]
    for z in (60, 100, 140, 180, 220, 260):
        r = next((r for r in b_[key_h] if abs(r[0] - z) < 1.1), None)
        e = ad.get(r[0]) if r else None
        if r and e:
            lines.append(f"z {z}: {'back' if kind == 'side' else 'inner'} {r[1] - e[1]:+.1f}, {'front' if kind == 'side' else 'outer'} {r[2] - e[2]:+.1f}")
    for kk, v in cm.items():
        lines.append(f"{kk}: mean {v['mean']:+.1f}, max |{v['max_abs']:.1f}|")
    for i, t in enumerate(lines):
        d.text((8, 6 + 18 * i), t, fill=(30, 30, 30), font=small)
    return im


def sheet(opts):
    from PIL import Image, ImageDraw, ImageFont
    man = json.loads((OUTD / "manifest.json").read_text())
    build = man.get("_build", BUILD)
    try:
        fl = ImageFont.truetype("arial.ttf", 22)
        fs = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        fl = fs = ImageFont.load_default()

    def stamp(path, labels=()):
        im = Image.open(path).convert("RGB")
        d0 = ImageDraw.Draw(im)
        for i_, (text, u, v) in enumerate(labels):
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
    T = 560
    tiles = []
    for n in ORDER:
        if n == "SOURCE":
            im = Image.open(SOURCE).convert("RGB").crop((310, 1430, 720, 1792))
            k = T / max(im.size)
            tiles.append((im.resize((int(im.width * k), int(im.height * k))), "the source's boots (a guide)"))
            continue
        if n.startswith("OVERLAY_"):
            kind = n.split("_")[1].lower()
            tiles.append((overlay(kind, T, fl, fs), f"{kind} outline of her left boot over the measured example's (the size and structure "
                                                    "the user asked for), differences in mm"))
            continue
        p = OUTD / f"{n}.png"
        if p.exists():
            tiles.append((Image.open(p).convert("RGB"), man.get(n, n)))
    raking = sorted((OUTD / "raking").glob("*.png")) if (OUTD / "raking").exists() else []
    for p in raking:
        tiles.append((Image.open(p).convert("RGB"), "raking light: " + p.stem))
    cols, pad, lab = 5, 12, 56
    rows = (len(tiles) + cols - 1) // cols
    W = cols * (T + pad) + pad
    H = 110 + rows * (T + lab + pad) + pad
    out = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(out)
    try:
        f1, f2 = ImageFont.truetype("arial.ttf", 44), ImageFont.truetype("arial.ttf", 19)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.text((pad, 28), opts.get("title", f"Tangerine Tide boots, 2026-12-12, {BUILD}: our own boot, the example's size; round ring, smooth toe and counter, shaft taken in"),
           fill=(20, 20, 20), font=f1)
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
    d.text((W - 260, 40), BUILD, fill=(40, 40, 40), font=f1)
    out.save(SHEET)
    print("sheet", SHEET, out.size)


if __name__ == "__main__":
    if "sheet" in sys.argv[1:2]:
        sheet(dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a))
    else:
        blender_main(dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if "=" in a))
