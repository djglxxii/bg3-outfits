"""Kunoichi Outfit, stage 7: export each item as skinned GLBs (HUM_F). A fork of tools/export_harlequin.py, with the
cloth tails as tools/export_dorothy.py and the A/B test as tools/export_dragon_officer_swing.py exported theirs.

- The Top and Skirt (projects/kunoichi-clothes): one mesh, Body (exportlib).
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
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=kunoichi-clothes write=1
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
CLOTHES = ["KN_Belt", "KN_Brief", "KN_Skirt", "KN_SkirtPiping", "KN_SkirtTassels", "KN_Top", "KN_TopBands", "KN_TopBow",
           "KN_TopCords"]
UPPER_BACK = ("KN_UpperBack", "KN_UpperBack_L", "KN_UpperBack_R")    # test B goes without these


def out(*a):
    print("OUT", *a, flush=True)


if ONLY in (None, "clothes"):
    # crossings at rest by design: the knots and tied cords, as stage 4 counted them at rest (projects/kunoichi/review/
    # stage4-poses.json "rest"): belt 1042, side lacing 2296, nape bow 364, brief 30, each within its own piece.
    # Since the Marvelous Designer top (2026-12-04, tools/create_kunoichi_top.py --cords-only): lacing 2586, bow 337.
    out(xl.export_item(ROOT / "projects/kunoichi-clothes", ("KN_Clothes",), [("Body", CLOTHES)], body=BODY, material=MAT,
                       joints=({"Body": 4314}, {})))   # measured on the joined mesh, the bows open inside their knots (kunoichi_lib.inside_dropped);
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
                       joints=({"Body": 1243, "Skin": 6}, {("Body", "Skin"): 584})))
    # by design at rest (stage4-poses.json): the sandal's thong and strap knots 703, the thong and strap over the
    # stirrup legging 540, the skin piece's own 6, and the toes on the footbed 584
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
