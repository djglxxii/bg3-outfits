"""Kunoichi Outfit, stage 5: the texture layout of each item, one atlas an item, every piece cut where it would be sewn.

A fork of tools/uv_harlequin.py (references/uv-layout.md). Every face has its own texels: nothing is mirrored, so the
AO and the folds differ left to right and the maker's badge (the back of her right hip, under the belt) has a place of its own.
Seams, per piece:
- the skirt (since 2026-12-05) and the top: their Marvelous Designer pattern pieces as cut, each piece's outer and inner
  face apart (KN_Piece, KN_Side);
- then whatever is still not a disc is opened (ul.cut_each);
- the legging: a front and a back half a leg, the seams down the leg's sides (as the Harlequin stockings);
- piping, bands, cords, belt, bow, thong, tails: along their sharp edges, and across wherever they pass from one 18 cm
  cell to the next, so no strip sets the atlas's scale;
- small hard parts (the fan, the knots, the sole): sharp edges, then opened or smart-projected.
KN_FootSkin is the body's own faces on the skin material: it keeps the body's UVs and is not laid out.
Groups set how many texels a face gets against the main cloth [all mine]: main 1.0 (skirt, top, legging, headband,
tails), trim 0.8 (piping, bands, the skirt's channels, bows, cords, the sash, thong, the fan's cord), wood 0.8 (the fan), sole 0.6, inner
0.5 (the brief, under the skirt; the footbed, under the foot).

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/uv_kunoichi.py -- --item=clothes|footwear|accessories [--size=4096] [--save]
      [--preview  (save to build-kunoichi-uv-preview.blend; run the next item on that file)]
      [--badge  (after a full layout of the clothes: moves the skirt's faces under the badge to free room)]
  python tools/uv_kunoichi_draw.py [clothes footwear accessories]      (the atlas pictures, with the system Python)
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM = opt.get("item", "clothes")
# 4096 for the clothes and the footwear: at 2048 the thigh-high leggings (5,334 cm2) got 1,881 texels/m [measured]
SIZE = int(opt.get("size", dict(clothes=4096, footwear=4096, accessories=2048)[ITEM]))
SAVE = "--save" in ARGS
PREVIEW = ROOT / "reference/game/workbench/build-kunoichi-uv-preview.blend"   # --preview: save the laid-out scene here
MARGIN = 8
T0 = time.time()
COLL = dict(clothes="KN_Clothes", footwear="KN_Footwear", accessories="KN_Accessories")[ITEM]
objs = [o for o in bpy.data.collections[COLL].objects if o.type == "MESH" and o.name != "KN_FootSkin"]
DENSITY = dict(main=1.0, trim=0.8, wood=0.8, sole=0.6, inner=0.5, badge=1.9)
SHARP = math.radians(55.0)
CELL = 0.18                                                      # strips are cut across between cells this big [mine]
CORD_CELL = 0.04    # the side lacing's cords: each fold where a cord turns tightly (under the back knot, into an eyelet)
                    # stays in a short piece; at 18 cm, 6,205 of 8,544 faces were re-unwrapped into 744 islands [mine]
PIECE = {"KN_Skirt": "main", "KN_Top": "main", "KN_Legging": "main", "KN_Headband": "main", "KN_HeadbandTails": "main",
         "KN_Fan": "wood", "KN_Brief": "inner"}
TAGGED = {("KN_Brief", 6): "trim",                                # the brief's hip cords
          ("KN_Sandals", 3): "sole", ("KN_Sandals", 4): "inner"}  # the sole's rim, the footbed under the foot
STRIPS = {"KN_TopCords", "KN_Sash", "KN_FanCord", "KN_LegPiping", "KN_HeadbandTails",
          "KN_Headband", "KN_Brief", "KN_Sandals", "KN_TopBow"}


def group_of(name, t):
    return TAGGED.get((name, t), PIECE.get(name, "trim"))


def face_group_of(name, side, tag):
    """The drapes (the top, its bands, the skirt): each panel's inner face is seen only at its edges or as it swings:
    inner density; the bands' and the skirt's channels' (tag 2) faces are white trim; the panels' outer faces main."""
    if name == "KN_TopBands" or (name == "KN_Skirt" and tag == 2):
        return "trim"
    return "inner" if side == 1 else "main"


def sharp_seams(faces):
    fs = set(faces)
    out = set()
    for e in {e for f in faces for e in f.edges}:
        lf = [f for f in e.link_faces if f in fs]
        if len(lf) == 2 and lf[0].normal.angle(lf[1].normal, 0.0) > SHARP:
            out.add(e)
    return out


def between(faces, part):
    """Edges between faces whose `part` differs."""
    fs = set(faces)
    val = {f: part(f) for f in faces}
    return {e for f in faces for e in f.edges if len([g for g in e.link_faces if g in fs]) == 2
            and len({val[g] for g in e.link_faces if g in fs}) == 2}


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: group_of(name, t(f)) for f in faces}
        seams = between(faces, lambda f: groups[f.index])
        smart = []
        if name in ("KN_Top", "KN_TopBands", "KN_Skirt"):                 # the made-to-measure top: its pattern pieces, as cut
            # Each face knows its MD pattern piece (KN_Piece) and side (KN_Side: 0 outer, 1 inner, 2 the rounded edge,
            # tools/import_kunoichi_made_top.py). Cut between pieces and between sides: each piece's outer face and its
            # inner face are islands of their own, unwrapped from a drape that stretches the pattern less than 3%.
            # The inner faces of the panels get the inner density (seen only at the edges); the bands' inner faces are
            # the collar's inside, in view, so trim. The rounded edge stays on its piece's outer face, a fringe round
            # it: cut off into 6 cm cells it made 98 islands and took the atlas from 51% to 41% full.
            pc, sd = bm.faces.layers.int.get("KN_Piece"), bm.faces.layers.int.get("KN_Side")
            seams |= between(faces, lambda f: (f[pc], f[sd] == 1))
            for f in faces:
                groups[f.index] = face_group_of(name, f[sd], t(f))
            print(f"OUT {name}: pieces {sorted({f[pc] for f in faces})}, sides {sorted({f[sd] for f in faces})}", flush=True)
        elif name == "KN_Legging":                                # a front and a back half a leg, the seams down its sides
            # each leg's centre at each 1 cm of height: a fixed y (the Harlequin stockings' -0.040) ran across the
            # Achilles at a slant and folded there (18 cells at 2048) [mine]
            cs = [(f.calc_center_median(), f) for f in faces]
            cen = {}
            for c, f in cs:
                cen.setdefault((c.x > 0, int(c.z * 100)), []).append(c.y)
            cen = {k: (min(v) + max(v)) / 2 for k, v in cen.items()}

            sdl = bm.faces.layers.int.get("KN_Side")              # since 2026-12-05 two faces and a rolled edge: the inner
                                                                  # face its own islands at the inner density; the edge stays on the outer

            def half(f):
                c = f.calc_center_median()
                if sdl is not None and f[sdl] == 2:               # the rolled edge in 2 cm pieces of its own: laid along the
                    return ("roll", int(c.x // .02), int(c.y // .02), int(c.z // .02))   # face's outline it folded at
                return (c.x > 0, c.y > cen[(c.x > 0, int(c.z * 100))], sdl is not None and f[sdl] == 1)   # concave corners
            seams |= between(faces, half)
            if sdl is not None:
                for f in faces:
                    if f[sdl] == 1:
                        groups[f.index] = "inner"
        else:
            seams |= sharp_seams(faces)
            if name in STRIPS:
                step = CORD_CELL if name in ("KN_TopCords", "KN_Sash") else CELL   # the sash: one tail unwrapped to a point whole (600 faces, 2026-12-05)

                def cell(f):
                    c = f.calc_center_median()
                    return (int(c.z // step), int(c.x // step) if step < CELL else c.x > 0, c.y > -0.012)
                seams |= between(faces, cell)
        cuts, odd = ul.cut_each(faces, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
            c = sum((f.calc_center_median() for f in comp), Vector()) / len(comp)
            ids = ""
            if name in ("KN_Top", "KN_TopBands"):
                ids = f" pieces {sorted({f[pc] for f in comp})} sides {sorted({f[sd] for f in comp})}"
            print(f"OUT {name}: not a disc, smart-projected: {len(comp)} faces{ids} at x {100 * c.x:+.1f} y {100 * c.y:+.1f}"
                  f" z {100 * c.z:.1f} cm", flush=True)
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


def pack_all(objs, size, margin_px):
    """uvlib.pack_item with every UV selected as well as every face (tools/uv_harlequin.py: without it Blender 4.5 can
    leave each piece packed on its own)."""
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            f.select_set(True)
            for lp in f.loops:
                lp[uvl].select = True
                lp[uvl].select_edge = True
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True, merge_overlap=False,
                            margin_method="FRACTION", margin=margin_px / size, pin=True, pin_method="ROTATION",
                            shape_method="CONCAVE")
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].pin_uv = False
        bmesh.update_edit_mesh(o.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in objs:
        o.select_set(False)


def groups_now():
    face_group = {}
    for o in objs:
        t_ = o.data.attributes.get("KN_Region")
        face_group[o.name] = {i: group_of(o.name, t_.data[i].value if t_ else 0) for i in range(len(o.data.polygons))}
        sd = o.data.attributes.get("KN_Side") if o.name in ("KN_Top", "KN_TopBands", "KN_Skirt", "KN_Legging") else None
        if sd:                                                   # as layout_for: the panels' inner faces are inner
            for i in range(len(o.data.polygons)):
                face_group[o.name][i] = face_group_of(o.name, sd.data[i].value, t_.data[i].value if t_ else 0)
    return face_group


def gate_of(report):
    return {k: report.get(k) for k in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                       "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}


def save():
    if SAVE:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    elif "--preview" in ARGS:
        bpy.ops.wm.save_as_mainfile(filepath=str(PREVIEW))
        print("OUT saved", PREVIEW)


REPORT = ROOT / f"projects/kunoichi/review/stage5-uv-{ITEM}.json"
LAYOUT = ROOT / f"reference/game/workbench/build-kunoichi-uv-{ITEM}-layout.json"

# ------------------------------------------------------------------------------------------------ the maker's badge (--badge)
# The badge (shared/badge/README.md) goes on the back of her right hip, just under the belt, discreet, as on other
# outfits (the user, 2026-12-04: "put the makers badge discretely on the right hip like we've done for some others";
# Pop Princess: the back waistband, 45 mm right of centre). Here 67 mm right of the back centre (the fan hangs within
# +-30 mm), its top about 20 mm under the belt's lower cord (z 1088-1099 there) [measured 2026-12-04]. The workbench is
# mirror-handed: her right is -x. Its lettering needs about 8 texels a mm: --badge moves the skirt's faces under the
# label into free room, scaled and moved only (no turn), as tools/uv_harlequin.py --badge does. Every other UV stays
# (ul.uv_hash). 57 x 24 mm (the Harlequin badge's size), on faces turned to the back.
# The back panel's side seam runs up to the waist at x -98 (z 1076) to -107 (z 1053), so the patch moved 7 mm in and
# 8 mm down with a 3 mm margin; the fan's edge is 8.5 mm off. Since the skirt was redone (2026-12-05): on the back
# half-skirt, its top 8 mm under the channel's seam (z 1.065) [mine].
BADGE = dict(x=(-0.0955, -0.0385), z=(1.033, 1.057), margin=0.003, texels_per_mm=8.0)   # 8 a mm reads (uv-layout.md)

if "--badge" in ARGS:
    assert ITEM == "clothes"
    sk = bpy.data.objects["KN_Skirt"]
    me, uvs = sk.data, sk.data.uv_layers.active.data
    m_ = BADGE["margin"]
    faces = []
    for pl in me.polygons:
        c = sk.matrix_world @ pl.center
        if (BADGE["x"][0] - m_ < c.x < BADGE["x"][1] + m_ and BADGE["z"][0] - m_ < c.z < BADGE["z"][1] + m_
                and c.y < 0 and (sk.matrix_world.to_3x3() @ pl.normal).y < -0.5):
            faces.append(pl.index)
    assert faces, "no skirt faces under the badge"
    loops = [l for f in faces for l in me.polygons[f].loop_indices]
    at = {}
    for l in loops:
        at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
    assert all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "the patch isn't one piece of the panel's island"
    a3 = sum(me.polygons[f].area for f in faces)

    def uv_area(f):
        li = list(me.polygons[f].loop_indices)
        return abs(sum(uvs[a_].uv.cross(uvs[b_].uv) for a_, b_ in zip(li, li[1:] + li[:1]))) / 2
    own = math.sqrt(sum(uv_area(f) for f in faces) / a3) * SIZE / 1000
    assert own < 7, f"the patch is already at {own:.1f} texels a mm: moved before? Run a full layout first"
    k = BADGE["texels_per_mm"] / own
    lo = Vector([min(w[j] for w in at.values()) for j in (0, 1)])
    hi = Vector([max(w[j] for w in at.values()) for j in (0, 1)])
    c = (lo + hi) / 2
    size = (hi - lo) * k * SIZE
    before = ul.uv_hash(objs, {"KN_Skirt": faces})
    corner = ul.free_room(objs, size.x, size.y, SIZE, {("KN_Skirt", f) for f in faces})
    assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
    to = (Vector(corner) + size / 2) / SIZE
    for l in loops:
        uvs[l].uv = (uvs[l].uv - c) * k + to
    after = ul.uv_hash(objs, {"KN_Skirt": faces})
    moved = dict(piece="KN_Skirt", faces=faces, scale=round(k, 5), cloth_texels_per_mm=round(own, 3),
                 from_centre_px=[round(c.x * SIZE, 3), round(c.y * SIZE, 3)], to_centre_px=[round(to.x * SIZE, 3), round(to.y * SIZE, 3)],
                 size_px=[round(size.x, 1), round(size.y, 1)], x=list(BADGE["x"]), z=list(BADGE["z"]), rest_unchanged=before == after)
    print("OUT badge", json.dumps({k_: v for k_, v in moved.items() if k_ != "faces"}), len(faces), "faces")
    assert before == after, "a UV outside the patch changed"
    DENSITY["badge"] = round(BADGE["texels_per_mm"] / own, 3)
    face_group = groups_now()
    for f in faces:
        face_group["KN_Skirt"][f] = "badge"
    report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, {})
    old = json.loads(REPORT.read_text(encoding="utf-8"))
    report["pieces"], report["badge"] = old["pieces"], moved
    print("OUT badge gate", json.dumps(gate_of(report), default=str), json.dumps({g: v["texels_per_m"] for g, v in report["groups"].items()}))
    REPORT.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
    LAYOUT.write_text(json.dumps(layout, default=str), encoding="utf-8")
    save()
    sys.exit(0)

laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "KN_Region", DENSITY)
# (the 1.0.0.2 top was laid out from its drape's flat patterns, given={"KN_Top": "KN_MDUV"}; the made-to-measure top,
# thick, is cut by piece and side and unwrapped: its pattern coordinates would cover only the outer face)
for o in objs:      # small folds inside an island (the top by its neckline, the legging at the ankle's back): re-solve them
    if o.name in ("KN_Legging",):
        r = ul.unfold_islands(o, laid[o.name], rings=4, rounds=8)   # the hulled toe edge (1.0.0.17) folds more
        info[o.name]["unfold"] = {k: (v if not isinstance(v, (list, set)) else len(v)) for k, v in r.items()}
        print("OUT unfold", o.name, info[o.name]["unfold"], flush=True)
pack_all(objs, SIZE, MARGIN)
if ITEM == "clothes":
    # room for the badge's patch (593 x 337 px at 8 a mm): the packed atlas had none at 64% fill. Scaled toward the corner,
    # it leaves strips 10% of the map wide along the top and the right, for 10% less density everywhere [mine]
    ROOM = 0.90
    for o in objs:
        uv = o.data.uv_layers.active.data
        a = np.empty(len(uv) * 2)
        uv.foreach_get("uv", a)
        uv.foreach_set("uv", a * ROOM)
unflipped = {}
for o in objs:                                                   # a quad concave in UV exports a flipped triangle (uvlib.unflip)
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
split = {o.name: k for o in objs if (k := ul.split_concave(o))}
print("OUT concave quads split on their good diagonal", split)
if split:                                                        # the new faces need their groups for the report
    face_group.update({k: v for k, v in groups_now().items() if k in split})
detached = {o.name: d for o in objs if o.name in ("KN_TopCords", "KN_TopBow", "KN_Legging") and (d := ul.detach_folds(o))}   # the legging: its rolled edge at three corners of each toe cut (plain knit, 2026-12-05)
print("OUT folded faces given their own UVs (plain cord)", detached)
if detached and ITEM == "footwear":                              # a detached face shrinks where it was, on the neighbour it folded
    pack_all(objs, SIZE, MARGIN)                                 # over: packed again, each goes to free space (the legging's toe
                                                                 # corners, 1.0.0.17)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
LAYOUT.write_text(json.dumps(layout, default=str), encoding="utf-8")
print("OUT gate", json.dumps(gate_of(report), default=str))
print("OUT stretched_islands", json.dumps(report.get("stretched_islands"), default=str)[:600])
print("OUT groups", json.dumps(report.get("groups"), default=str)[:900])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str))
print(f"OUT done in {time.time() - T0:.0f} s")
save()
