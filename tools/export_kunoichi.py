"""Kunoichi Outfit, stage 7: export each item as skinned GLBs (HUM_F). A fork of tools/export_harlequin.py, with the
cloth tails as tools/export_dorothy.py and the A/B test as tools/export_dragon_officer_swing.py exported theirs.

- The Top and Skirt (projects/kunoichi-clothes): Body (exportlib.build), then since 1.0.0.13 the skirt as cloth: Skirt
  (drawn, COLOR_0 red 0 or 1) and Skirt_Proxy (graded), with cloth.json (the area's wind) and the Sock Hop dress's arm
  and hand colliders. No distance versions (a cloth item).
- The Leggings and Sandals (projects/kunoichi-footwear): Body, and Skin (KN_FootSkin, the body's own feet and shins,
  lifted onto the sole: Larian geometry, so the GLB is git-ignored).
- The fan joined the Top and Skirt on 2026-12-06 (the user: the fan is part of the costume, "call it Top, Skirt and
  Fan"): Fan (KN_Fan and KN_FanCord) on its own maps, the Fan and Headband's (layer_suffix "_Fan", Fan_BM...), and
  art/mesh/TIF_F.glb, the same item without the Fan, which tieflings draw: her tail would pass through the fan
  (bg3outfits.assets.meshes, skin twins).
- The Headband (was the Fan and Headband): Body (the headband and its knot) and Tails (KN_HeadbandTails), flagged Cloth,
  COLOR_0 red from KN_ClothFree (0 pinned at the knot, 1 free; tools/skin_kunoichi.py). Test items, in one bag:
  until 2026-12-06 one mesh with and without the upper-back colliders (both rested inside her back in game); in
  1.0.0.27 long tails against short, and the user picked the short ones; in 1.0.0.28 two pulls toward the skinned
  shape, and the user picked AnimDriveSpringForce 200 over 50 ("Let's go with the stiffer tails"). One item since
  1.0.0.29: projects/kunoichi-accessories, KN_HeadbandTails the short tails, cloth.json AnimDriveSpringForce 200. Items with a cloth mesh get no distance versions (the builder refuses them).

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1 --python tools/export_kunoichi.py
      -- [--item clothes|footwear|accessories]
"""
import json
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = "HUM_F"
MAT = "KN_Export"
CLOTHES = ["KN_Brief", "KN_Sash", "KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords"]
# The skirt since 1.0.0.13 (2026-12-05): its own cloth mesh, Skirt, flagged Cloth, COLOR_0 red from KN_ClothFree (0 the
# channels and the held tops, 1 free), moved by Skirt_Proxy (KN_Skirt_Proxy, its inner face; graded red; Cloth and
# ClothPhysics), last in the GLB (references/cloth.md §5). An item with a cloth mesh gets no distance versions: the
# Top and Skirt's lods.json went with it, and make_lods is not run on it.
CLOTH_PARAMS = {"AnimDriveSpringForce": 25, "StiffnessFrequency": 200, "Damping": [.02] * 3, "AtmosphericWindEnabled": True}
# [example: the Mulhorandi wrap's, a close skirt on a graded proxy with the area's wind, passed in game: "very slight
# and looks natural. definitely keep this"]
JOINTS_BODY, JOINTS_SKIRT = 5257, 108                   # 1.0.0.14: see the clothes' export below
FAN = ["KN_Fan", "KN_FanCord"]          # the Top, Skirt and Fan's second set (2026-12-06); kept in KN_Accessories to be painted
JOINTS_FAN, JOINTS_FAN_WITH = 2458, {"Body": 152}   # the fan's crossings at rest. Its own since the opened fan and the
# knotted hip cord (1.0.0.25, 2026-12-06): 2209 the fan's (the rivet through the stick stack, the inner sticks' tops
# inside the pleated leaf) and 249 the cord's (the ring's ends and the tails' tops inside the knot ball, the tails' tops
# inside their end knots), both as ml.crossings counted them on the workbench; none between the fan and its cord, none
# with the Skirt (1.0.0.24: none of its own). With the Body 152 (80 pairs on the workbench): its hip cord over the
# brief's hip string at her open hips (x +-0.15, z 1.10), two cords crossing, sunk 0.9 mm at most. In both items since
# 1.0.0.14, unseen while they were apart.


def second_bone(obj, rig, bone, weight):
    """A mesh on one bone loses its weights in Divine and stays at rest in game (skinning.md, "Rigid items"); the
    builder refuses it. Give the hidden vertex, the inner face's furthest back (between the band and the skull, under
    the hair), `weight` of `bone`: the smallest that survives the byte format with a step to spare, as the Aerobics
    headband and the Y2K lenses (tools/export_aerobics.py second_bone, which passed in game)."""
    from mathutils import Vector
    me = obj.data
    groups = {g.index: g.name for g in obj.vertex_groups}
    held = {groups[g.group] for v in me.vertices for g in v.groups if g.weight > 0}
    if len(held) != 1:
        raise RuntimeError(f"{obj.name}: expected one bone, found {sorted(held)}")
    first = held.pop()
    M = obj.matrix_world
    P = [M @ v.co for v in me.vertices]
    centre = sum(P, Vector()) / len(P)
    N = [(M.to_3x3() @ v.normal).normalized() for v in me.vertices]
    inner = [i for i in range(len(P)) if N[i].dot(P[i] - centre) < 0]
    low = min(inner, key=lambda i: P[i].y)
    g = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
    obj.vertex_groups[first].add([low], 1 - weight, "REPLACE")
    g.add([low], weight, "REPLACE")
    r = (P[low] - rig.matrix_world @ rig.data.bones[first].head_local).length
    out(f"{obj.name}: vertex {low} of {len(P)} at ({P[low].x:.4f}, {P[low].y:.4f}, {P[low].z:.4f}), inner face, "
        f"{first} {1 - weight:.4f} + {bone} {weight:.4f}; strays at most {weight * r * 1000 * 1.05:.2f} mm (60 deg turn)")


def half_png(src, dst):
    """`src` at half its size in `dst`: each pixel the mean of a 2x2 block, every channel raw (no colour transform),
    straight alpha. Blender's Python has no Pillow, so its own image I/O."""
    img = bpy.data.images.load(str(src), check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "STRAIGHT"
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(h // 2, 2, w // 2, 2, 4).mean(axis=(1, 3))
    out_ = bpy.data.images.new("half_" + Path(dst).stem, w // 2, h // 2, alpha=True, float_buffer=False)
    out_.colorspace_settings.name = "Non-Color"
    out_.alpha_mode = "STRAIGHT"
    out_.pixels.foreach_set(px.ravel())
    out_.filepath_raw, out_.file_format = str(dst), "PNG"
    out_.save()
    bpy.data.images.remove(out_)
    # Blender writes eXIf and oFFs chunks: drop them, as for every image in the repo (strip_png is stdlib only)
    sys.path.insert(0, str(ROOT))
    from bg3outfits.imagemeta import strip_png
    Path(dst).write_bytes(strip_png(Path(dst).read_bytes())[0])


def fan_material(mj):
    """The Top, Skirt and Fan's material settings with the fan's set: layer_suffix, and the fan wood's Leather_Primary,
    the Headband's (the clothes have no leather of their own). Shared with tools/texture_kunoichi.py."""
    acc = json.loads((ROOT / "projects/kunoichi-accessories/art/material.json").read_text(encoding="utf-8"))
    mj["layer_suffix"] = "_Fan"
    mj["colors"]["Leather_Primary"] = acc["colors"]["Leather_Primary"]
    return mj


def out(*a):
    print("OUT", *a, flush=True)


def cloth_paint(o, attr):
    me = o.data
    val = np.empty(len(me.vertices), np.float32)
    me.attributes[attr].data.foreach_get("value", val)
    corner = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", corner)
    cols = np.zeros((len(me.loops), 4), np.float32)
    cols[:, 0], cols[:, 3] = val[corner], 1.0
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
    return val


if ONLY in (None, "clothes"):
    # --clothes-project=<slug>: write the clothes to a test project under its own module name (an A/B of the skirt's
    # paint: run tools/skin_kunoichi.py --only=clothes --skirt-ease=... first in the same session, without --save)
    P_ = ROOT / "projects" / (ARGS[ARGS.index("--clothes-project") + 1] if "--clothes-project" in ARGS else "kunoichi-clothes")
    module = json.loads((P_ / "outfit.json").read_text(encoding="utf-8"))["module"]
    held = {o.name for o in bpy.data.collections["KN_Clothes"].objects if o.type == "MESH"}
    assert held == set(CLOTHES) | {"KN_Skirt"}, held
    main = bpy.context.window.scene
    rig = bpy.data.objects["Armature"]
    mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
    named = lambda s: f"{BODY}_ARM_{module}_{s}"        # noqa: E731
    body = xl.build(named("Body"), CLOTHES, mat, rig)
    bpy.context.window.scene = main
    fan = xl.build(named("Fan"), FAN, mat, rig)
    bpy.context.window.scene = main
    skirt = xl.build(named("Skirt"), ["KN_Skirt"], mat, rig)
    bpy.context.window.scene = main
    free = cloth_paint(skirt, "KN_ClothFree")
    assert np.all((free == 0) | (free == 1)), "the drawn cloth's KN_ClothFree must be 0 or 1"
    proxy = xl.join([xl.prepare("KN_Skirt_Proxy", mat)], named("Skirt_Proxy"), rig)
    grade = cloth_paint(proxy, "KN_ClothFree")
    out(f"Skirt: {int(free.sum())} of {len(free)} vertices free; Skirt_Proxy: {len(grade)} particles, {int((grade >= 1).sum())} free, "
        f"{int(((grade > 0) & (grade < 1)).sum())} graded")
    built = [(body, False, False), (fan, False, False), (skirt, True, False), (proxy, True, True)]
    for order, (o, cloth, physics) in enumerate(built, 1):
        lp = o.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order, lp.cloth = False, 0, 0.0, order, cloth
        lp.cloth_physics = physics
    # crossings at rest by design (the proxy is the skirt's inner face, so it is left out): Body's own as the pieces'
    # at rest, counted on the workbench 2026-12-05 (tools/import_kunoichi_md_skirt.py): side lacing and its bows 2825,
    # the sash's knot and bow 1272, nape bow 441, bands 49, brief 30, and where the top's pieces meet: top x cords 360,
    # top x bow 166, bands x bow 157, top x bands 84, bands x cords 44: 5428 summed, 5376 on the joined mesh (52 pairs
    # that touch along the top's seams are not counted once joined: 1.0.0.12 too, 5198 summed and 5146 joined);
    # Body x Skirt: the sash's ends into the channels' turned ends, 112. 1.0.0.14 (the back raised, re-drape g): the sash
    # 1271, the sash's knot on the brief's hip cord 4: 5431 summed, 5379 joined; Body x Skirt 102
    # 1.0.0.14 final (drape h: level hem, tighter channel top; the sash's open-hip spans and knot 2.5 mm out): the sash
    # 1154, none on the brief: 5310 summed, 5257 joined; Body x Skirt 108
    own, pairs = ml.crossings({o.name: ml.world_mesh(o, True) for o, _, _ in built[:3]})
    out("crossing triangle pairs at rest: own", own, "between", pairs)
    if {k: v for k, v in own.items() if v} != {named("Body"): JOINTS_BODY, **({named("Fan"): JOINTS_FAN} if JOINTS_FAN else {})} or \
            {frozenset(k): v for k, v in pairs.items() if v} != {frozenset((named("Body"), named("Skirt"))): JOINTS_SKIRT,
                                                                 **{frozenset((named("Fan"), named(k))): v for k, v in JOINTS_FAN_WITH.items()}}:
        raise RuntimeError("the clothes' crossings at rest differ from the workbench's count")
    ns = xl.checks()
    ex = bpy.data.scenes.new("Export_" + module)
    for o, _, _ in built:
        main.collection.objects.unlink(o)
        ex.collection.objects.link(o)
    ex.collection.objects.link(rig)
    bpy.context.window.scene = ex
    for o in ex.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    lp = ex.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
    (P_ / "review").mkdir(exist_ok=True)
    for o, cloth, physics in built:
        data = ns["check"](o.name, poses=False, cloth=cloth)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        fn = ("export-check-fan.json" if o is fan else "export-check.json") if not cloth else \
            ("export-check-proxy.json" if physics else "export-check-skirt.json")
        (P_ / "review" / fn).write_text(json.dumps(data, indent=2), encoding="utf-8")
        for c in data["checks"]:                     # counted above, exactly
            if c["status"] == "fail" and c["check"] == "no self-intersecting faces":
                c["status"], c["detail"] = "warn", c["detail"] + "; by design: the knots' and the bows' crossings, counted above"
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{o.name}: check_garment FAIL: {fails}")
    first = P_ / f"art/mesh/{BODY}.glb"
    for glb, with_fan in ((first, True), (P_ / "art/mesh/TIF_F.glb", False)):     # tieflings: the item without the fan
        fan.select_set(with_fan)
        assert bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", export_materials="NONE", use_selection=True,
                                         use_active_scene=True, export_tangents=True, export_animations=False,
                                         export_vertex_color="ACTIVE") == {"FINISHED"}
        blob = glb.read_bytes()
        g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
        for m in g["meshes"]:
            pr = m["primitives"][0]
            nv = g["accessors"][pr["attributes"]["POSITION"]]["count"]
            colour = "COLOR_0" in pr["attributes"]
            out(glb.name, m["name"], nv, "vertices,", g["accessors"][pr["indices"]]["count"] // 3, "triangles, COLOR_0", colour)
            assert nv <= xl.LIMIT and colour == ("_Skirt" in m["name"]), m["name"]
        names = [m["name"].rsplit("_", 1)[-1] for m in g["meshes"]]
        assert names[-1] == "Proxy" and ("Fan" in names) == with_fan, names
    # the fan's maps: the Headband's (the fan is painted on that atlas, tools/texture_kunoichi.py --item accessories), and
    # the material settings the second set needs (the texture script writes the same for the clothes)
    # at half size, 1024 (the user, 2026-12-06: "let's do the fan maps at 1024"): the Headband keeps its 2048 atlas
    for k in ("BM", "NM", "PM", "MSK"):
        half_png(ROOT / f"projects/kunoichi-accessories/art/textures/{k}.png", P_ / f"art/textures/Fan_{k}.png")
    mj = json.loads((P_ / "art/material.json").read_text(encoding="utf-8"))
    mj = fan_material(mj)
    (P_ / "art/material.json").write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")
    (P_ / "art/cloth.json").write_text(json.dumps({"comment": "The area's wind moves both panels (agreed 2026-12-05); "
                                                   "the Mulhorandi wrap's drive, which passed in game",
                                                   "meshes": {"Skirt": CLOTH_PARAMS}}, indent=2) + "\n", encoding="utf-8")
    col = json.loads((ROOT / "projects/sock-hop-dress/art/cloth_collider.json").read_text(encoding="utf-8"))
    col["comment"] = "The Sock Hop dress's fitted arms and hands, as the Mulhorandi skirt used"
    (P_ / "art/cloth_collider.json").write_text(json.dumps(col, indent=1) + "\n", encoding="utf-8")
    (P_ / "art/lods.json").unlink(missing_ok=True)
    out("exported", first)
    bpy.context.window.scene = main
    # History of the Body's crossing gate:
    # 1.0.0.10 (cord ends finished: laces through their eyelets, bows' loops and tails ending inside their knots,
    # threaded tassels, the hook's shank along the collar): 5017, +80, all accounted for per object on the workbench:
    # cords x top +164 (each lace through its eyelet hole), bow x top/bands +50 (the hook's shank on the collar),
    # cords +6, nape bow -136, cords x bands -4.
    # 1.0.0.11 (the wrap band's lapped end squared to the laced edge, the lowest right lace through it): 5008, -9; per
    # object on the workbench: cords x top -48 and cords x bands +44 (that lace's eyelet moved from the panel to the band),
    # top x bands -5 (the end no longer cuts into the hem band beneath), cords -5.
    # 1.0.0.12 (the side bow moved off her skin onto the lowest left eyelet, the lace's tie-off): 5146, +138, all in
    # the cords' own count: that lace ending inside the knot +81, the knot's loops and tails leaving it pressed together
    # (within 7.4 mm of its centre) +46, a loop grazing a lace +11; cords x top unchanged (360).
    # 1.0.0.9: crossing count includes the two lacing knots with their tucked ends, the clasp where it seats in
    # the collar, and the hem allowance behind the rolled overlap. See validation for the rendered and posed checks.
    # 1.0.0.8 (the lap laid on the hidden hem band, which is cut from under everything covering it): 4247; bands
    # 83 -> 23, top x bands 108 -> 96 on the workbench.
    # 1.0.0.7 (drape d: the band laps over the hem band, the piece beneath cut away; the nape bow's loops laid over the
    # strap with over_band): 4314. Per object on the workbench: nape bow 392 (3297 before), bands 83 (the laps' edges),
    # bow x top 102. 7310 in 1.0.0.6; 7358 until the back band went (2026-12-04, tools/kunoichi_drop_back_band.py): the cords crossed its lip 48 times
    # Made-to-measure top (2026-12-04, stage-4 "rest"): belt 1042, brief 30, side lacing and its bows 2846, nape bow 3326
    # (its loops pinch into the knot ball), bands 2 (inner hem corners), and where the pieces meet: top x bands 100 (their
    # faces touch along the seams), top x cords 232 and bands x cords 53 (the eyelets, the back bow's knot), top x nape
    # bow 98 and bands x nape bow 34 (the knot on the strap join, under the collar). 1.0.0.2: 3994.
if ONLY in (None, "footwear"):
    out(xl.export_item(ROOT / "projects/kunoichi-footwear", ("KN_Footwear",),
                       [("Body", ["KN_Legging", "KN_LegPiping", "KN_Sandals"]), ("Skin", ["KN_FootSkin"])], body=BODY, material=MAT,
                       joints=({"Body": 2578, "Skin": 6}, {("Body", "Skin"): 584})))
    # by design at rest, the rebuilt footwear (2026-12-05; 1.0.0.16: 1243). The export counts the joined, triangulated
    # mesh (2578); create_kunoichi_footwear.py's "where" counts on the workbench pieces, each pair once, say where they
    # are: the legging's stirrup and the thong, heel strap and toe post ends inside the sole 612 + 212, the thong's two
    # bands joined in the toe post's boss 706, the ankle strap's end coming up out of the strap into the buckle and
    # the buckle's bars pressing on it 393. Left, all hidden: the legging's inner face and rolled edge crossing
    # themselves 43 (inside the toe corners and behind the calf), the top band's inner leg 2. The skin piece's own 6
    # and the toes on the footbed 584 as before.
if ONLY in (None, "accessories"):
    # the Headband: the headband and its knot (Body) and the short tails (Tails, cloth)
    A = ROOT / "projects/kunoichi-accessories"
    held = {o.name for o in bpy.data.collections["KN_Accessories"].objects if o.type == "MESH"}
    body_pieces = ["KN_Headband"]                        # the fan went to the Top, Skirt and Fan (2026-12-06)
    assert held == set(body_pieces) | set(FAN) | {"KN_HeadbandTails"}, held
    main = bpy.context.window.scene
    rig = bpy.data.objects["Armature"]
    mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
    # crossings at rest by design, all inside the knot: since the tied knot (1.0.0.30) the band, the gathered core and
    # the slanted wrap 392 (the ball's 32 before), the tails' gathered tops 62 (151), and the tails' pinned tops in the knot
    # 266 (265)
    JOINTS_BODY_HB = 392
    JOINTS_TAILS = {"KN_HeadbandTails": (62, 266)}
    for P_, tails_src in ((A, "KN_HeadbandTails"),):
        module = json.loads((P_ / "outfit.json").read_text(encoding="utf-8"))["module"]
        named = lambda s, m=module: f"{BODY}_ARM_{m}_{s}"        # noqa: E731
        body = xl.build(named("Body"), body_pieces, mat, rig)
        bpy.context.window.scene = main
        second_bone(body, rig, "Neck_M", 2 / 255)     # the headband alone is all Head_M (the fan carried the other bones)
        src = bpy.data.objects[tails_src]
        free = np.empty(len(src.data.vertices), np.float32)
        src.data.attributes["KN_ClothFree"].data.foreach_get("value", free)
        assert np.all((free == 0) | (free == 1)), "KN_ClothFree must be 0 or 1"
        tails = xl.join([xl.prepare(tails_src, mat)], named("Tails"), rig)
        me = tails.data
        corner = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", corner)
        cols = np.zeros((len(me.loops), 4), np.float32)
        cols[:, 0], cols[:, 3] = free[corner], 1.0
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        ca.data.foreach_set("color", cols.ravel())
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
        out(f"{module} Tails ({tails_src}): {int(free.sum())} free, {int((free == 0).sum())} pinned vertices")
        built = [(body, False), (tails, True)]
        for order, (o, cloth) in enumerate(built, 1):
            lp = o.data.ls_properties
            lp.rigid, lp.lod, lp.lod_distance, lp.export_order, lp.cloth = False, 0, 0.0, order, cloth
        own, pairs = ml.crossings({o.name: ml.world_mesh(o, True) for o, _ in built})
        out("crossing triangle pairs at rest: own", own, "between", pairs)
        j_own, j_knot = JOINTS_TAILS[tails_src]
        if own != {named("Body"): JOINTS_BODY_HB, named("Tails"): j_own} or \
                {frozenset(k): v for k, v in pairs.items()} != {frozenset((named("Body"), named("Tails"))): j_knot}:
            raise RuntimeError("the accessories' crossings at rest differ from stage 4's")
        ns = xl.checks()
        ex = bpy.data.scenes.new("Export_" + module)
        for o, _ in built:
            main.collection.objects.unlink(o)
            ex.collection.objects.link(o)
        ex.collection.objects.link(rig)
        bpy.context.window.scene = ex
        for o in ex.objects:
            o.hide_set(False)
            o.select_set(True)
        bpy.context.view_layer.objects.active = body
        lp = ex.ls_properties
        lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
        (P_ / "review").mkdir(exist_ok=True)
        for o, cloth in built:
            data = ns["check"](o.name, poses=False, cloth=cloth)
            print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
            (P_ / "review" / ("export-check-tails.json" if cloth else "export-check.json")).write_text(json.dumps(data, indent=2), encoding="utf-8")
            for c in data["checks"]:                     # counted above, exactly
                if c["status"] == "fail" and c["check"] == "no self-intersecting faces":
                    c["status"], c["detail"] = "warn", c["detail"] + "; by design: the knot's crossings, counted above"
            fails = [c for c in data["checks"] if c["status"] == "fail"]
            if fails:
                raise RuntimeError(f"{o.name}: check_garment FAIL: {fails}")
        glb = P_ / f"art/mesh/{BODY}.glb"
        glb.parent.mkdir(parents=True, exist_ok=True)
        assert bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", export_materials="NONE", use_selection=True,
                                         use_active_scene=True, export_tangents=True, export_animations=False,
                                         export_vertex_color="ACTIVE") == {"FINISHED"}
        blob = glb.read_bytes()
        size = int.from_bytes(blob[12:16], "little")
        g = json.loads(blob[20:20 + size])
        for m in g["meshes"]:
            p = m["primitives"][0]
            n = g["accessors"][p["attributes"]["POSITION"]]["count"]
            colour = "COLOR_0" in p["attributes"]
            out(m["name"], n, "vertices,", g["accessors"][p["indices"]]["count"] // 3, "triangles, COLOR_0", colour)
            assert n <= xl.LIMIT and colour == m["name"].endswith("_Tails"), m["name"]
        out("exported", glb)
        bpy.context.window.scene = main
