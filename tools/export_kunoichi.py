"""Kunoichi Outfit, stage 7: export each item as skinned GLBs (HUM_F). A fork of tools/export_harlequin.py, with the
cloth tails as tools/export_dorothy.py and the A/B test as tools/export_dragon_officer_swing.py exported theirs.

- The Top and Skirt (projects/kunoichi-clothes): Body (exportlib.build), then since 1.0.0.13 the skirt as cloth: Skirt
  (drawn, COLOR_0 red 0 or 1) and Skirt_Proxy (graded), with cloth.json (the area's wind) and the Sock Hop dress's arm
  and hand colliders. No distance versions (a cloth item).
- The Leggings and Sandals (projects/kunoichi-footwear): Body, and Skin (KN_FootSkin, the body's own feet and shins,
  lifted onto the sole: Larian geometry, so the GLB is git-ignored).
- The Fan and Headband: Body (fan, its cord, the headband and its knot) and Tails (KN_HeadbandTails), flagged Cloth,
  COLOR_0 red from KN_ClothFree (0 pinned at the knot, 1 free; tools/skin_kunoichi.py). Exported once and written to
  both test projects under their own module names: A (projects/kunoichi-accessories) with every collider in
  art/cloth_collider.json, B (projects/kunoichi-accessories-b) without the upper-back capsules (the user, 2026-12-04:
  "Go with A": both in one bag, judged by crouching into the sneak in game). Their maps, material.json and cloth.json
  are A's. Items with a cloth mesh get no distance versions (the builder refuses them).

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
UPPER_BACK = ("KN_UpperBack", "KN_UpperBack_L", "KN_UpperBack_R")    # test B goes without these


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
    P_ = ROOT / "projects/kunoichi-clothes"
    module = json.loads((P_ / "outfit.json").read_text(encoding="utf-8"))["module"]
    held = {o.name for o in bpy.data.collections["KN_Clothes"].objects if o.type == "MESH"}
    assert held == set(CLOTHES) | {"KN_Skirt"}, held
    main = bpy.context.window.scene
    rig = bpy.data.objects["Armature"]
    mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
    named = lambda s: f"{BODY}_ARM_{module}_{s}"        # noqa: E731
    body = xl.build(named("Body"), CLOTHES, mat, rig)
    bpy.context.window.scene = main
    skirt = xl.build(named("Skirt"), ["KN_Skirt"], mat, rig)
    bpy.context.window.scene = main
    free = cloth_paint(skirt, "KN_ClothFree")
    assert np.all((free == 0) | (free == 1)), "the drawn cloth's KN_ClothFree must be 0 or 1"
    proxy = xl.join([xl.prepare("KN_Skirt_Proxy", mat)], named("Skirt_Proxy"), rig)
    grade = cloth_paint(proxy, "KN_ClothFree")
    out(f"Skirt: {int(free.sum())} of {len(free)} vertices free; Skirt_Proxy: {len(grade)} particles, {int((grade >= 1).sum())} free, "
        f"{int(((grade > 0) & (grade < 1)).sum())} graded")
    built = [(body, False, False), (skirt, True, False), (proxy, True, True)]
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
    own, pairs = ml.crossings({o.name: ml.world_mesh(o, True) for o, _, _ in built[:2]})
    out("crossing triangle pairs at rest: own", own, "between", pairs)
    if {k: v for k, v in own.items() if v} != {named("Body"): JOINTS_BODY} or \
            {frozenset(k): v for k, v in pairs.items() if v} != {frozenset((named("Body"), named("Skirt"))): JOINTS_SKIRT}:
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
        fn = "export-check.json" if not cloth else ("export-check-proxy.json" if physics else "export-check-skirt.json")
        (P_ / "review" / fn).write_text(json.dumps(data, indent=2), encoding="utf-8")
        for c in data["checks"]:                     # counted above, exactly
            if c["status"] == "fail" and c["check"] == "no self-intersecting faces":
                c["status"], c["detail"] = "warn", c["detail"] + "; by design: the knots' and the bows' crossings, counted above"
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{o.name}: check_garment FAIL: {fails}")
    first = P_ / f"art/mesh/{BODY}.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(first), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="ACTIVE") == {"FINISHED"}
    blob = first.read_bytes()
    g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    for m in g["meshes"]:
        pr = m["primitives"][0]
        nv = g["accessors"][pr["attributes"]["POSITION"]]["count"]
        colour = "COLOR_0" in pr["attributes"]
        out(m["name"], nv, "vertices,", g["accessors"][pr["indices"]]["count"] // 3, "triangles, COLOR_0", colour)
        assert nv <= xl.LIMIT and colour == ("_Skirt" in m["name"]), m["name"]
    assert [m["name"].rsplit("_", 1)[-1] for m in g["meshes"]][-1] == "Proxy", "the proxy must be last"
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
    A, B = ROOT / "projects/kunoichi-accessories", ROOT / "projects/kunoichi-accessories-b"
    module = json.loads((A / "outfit.json").read_text(encoding="utf-8"))["module"]
    held = {o.name for o in bpy.data.collections["KN_Accessories"].objects if o.type == "MESH"}
    body_pieces = ["KN_Fan", "KN_FanCord", "KN_Headband"]
    assert held == set(body_pieces) | {"KN_HeadbandTails"}, held
    main = bpy.context.window.scene
    rig = bpy.data.objects["Armature"]
    mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
    named = lambda s: f"{BODY}_ARM_{module}_{s}"        # noqa: E731
    body = xl.build(named("Body"), body_pieces, mat, rig)
    bpy.context.window.scene = main
    src = bpy.data.objects["KN_HeadbandTails"]
    free = np.empty(len(src.data.vertices), np.float32)
    src.data.attributes["KN_ClothFree"].data.foreach_get("value", free)
    assert np.all((free == 0) | (free == 1)), "KN_ClothFree must be 0 or 1"
    tails = xl.join([xl.prepare("KN_HeadbandTails", mat)], named("Tails"), rig)
    me = tails.data
    corner = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", corner)
    cols = np.zeros((len(me.loops), 4), np.float32)
    cols[:, 0], cols[:, 3] = free[corner], 1.0
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
    out(f"Tails: {int(free.sum())} free, {int((free == 0).sum())} pinned vertices")
    built = [(body, False), (tails, True)]
    for order, (o, cloth) in enumerate(built, 1):
        lp = o.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order, lp.cloth = False, 0, 0.0, order, cloth
    # crossings at rest by design, as stage 4 counted them (stage4-poses.json "rest"): the headband's knot 32, the tails'
    # own knot 151, and the tails' pinned top inside the knot 263
    own, pairs = ml.crossings({o.name: ml.world_mesh(o, True) for o, _ in built})
    out("crossing triangle pairs at rest: own", own, "between", pairs)
    if own != {named("Body"): 32, named("Tails"): 151} or {frozenset(k): v for k, v in pairs.items()} != {frozenset((named("Body"), named("Tails"))): 263}:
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
    (A / "review").mkdir(exist_ok=True)
    for o, cloth in built:
        data = ns["check"](o.name, poses=False, cloth=cloth)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        (A / "review" / ("export-check-tails.json" if cloth else "export-check.json")).write_text(json.dumps(data, indent=2), encoding="utf-8")
        for c in data["checks"]:                     # counted above, exactly
            if c["status"] == "fail" and c["check"] == "no self-intersecting faces":
                c["status"], c["detail"] = "warn", c["detail"] + "; by design: the knot's crossings, counted above"
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{o.name}: check_garment FAIL: {fails}")
    first = A / f"art/mesh/{BODY}.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(first), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="ACTIVE") == {"FINISHED"}
    blob = first.read_bytes()
    size = int.from_bytes(blob[12:16], "little")
    g = json.loads(blob[20:20 + size])
    for m in g["meshes"]:
        p = m["primitives"][0]
        n = g["accessors"][p["attributes"]["POSITION"]]["count"]
        colour = "COLOR_0" in p["attributes"]
        out(m["name"], n, "vertices,", g["accessors"][p["indices"]]["count"] // 3, "triangles, COLOR_0", colour)
        assert n <= xl.LIMIT and colour == m["name"].endswith("_Tails"), m["name"]
    # test B: the same GLB under its own module's names (the JSON chunk rewritten, padded to four bytes), A's maps and
    # settings, and A's colliders without the upper back's
    mod_b = json.loads((B / "outfit.json").read_text(encoding="utf-8"))["module"]
    text = json.dumps(g, separators=(",", ":")).replace(module, mod_b).encode("utf-8")
    text += b" " * (-len(text) % 4)
    rest = blob[20 + size:]
    (B / "art/mesh").mkdir(parents=True, exist_ok=True)
    (B / f"art/mesh/{BODY}.glb").write_bytes(blob[:8] + (20 + len(text) + len(rest)).to_bytes(4, "little")
                                             + len(text).to_bytes(4, "little") + blob[16:20] + text + rest)
    (B / "art/textures").mkdir(parents=True, exist_ok=True)
    for f in ("BM.png", "NM.png", "PM.png", "MSK.png"):
        shutil.copy(A / "art/textures" / f, B / "art/textures" / f)
    for f in ("material.json", "cloth.json"):
        shutil.copy(A / "art" / f, B / "art" / f)
    col = json.loads((A / "art/cloth_collider.json").read_text(encoding="utf-8"))
    col["comment"] = "Test B: test A's colliders (projects/kunoichi-accessories) without the upper-back capsules. " + col["comment"]
    for b in col["bodies"].values():
        b["spheres"] = [s for s in b["spheres"] if s["name"] not in UPPER_BACK]
        for s in b["spheres"]:
            s["links"] = [k for k in s["links"] if k not in UPPER_BACK]
    (B / "art/cloth_collider.json").write_text(json.dumps(col, indent=2) + "\n", encoding="utf-8", newline="\n")
    out("exported", first, "and", B / f"art/mesh/{BODY}.glb", "B spheres", [s["name"] for s in col["bodies"]["HUM_F"]["spheres"]])
    bpy.context.window.scene = main
