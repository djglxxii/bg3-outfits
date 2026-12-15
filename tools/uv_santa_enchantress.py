"""Santa's Enchantress Outfit, stage 5: the texture layouts, one 4096 atlas a texture set, each piece cut where it is sewn.

A fork of tools/uv_tangerine_tide.py (itself after tools/uv_harlequin.py, the Harlequin Outfit's, passed in game), with
the Sock Hop collar's fur sprites (tools/create_sock_hop_collar_fur.py, passed in game). Three texture sets:
- --item=clothes: SE_ClothesItem, shared by the Clothes, the Bustier and the Skirt items (as Tangerine Tide's Tee and
  Skirt share the clothes' textures);
- --item=boots: SE_BootsItem (the leg form is a form only and is not exported);
- --item=gloves: SE_GlovesItem and SE_ChokerItem, shared by the Gloves, the Choker and the Gloves and Choker items.
Every face is laid out on its own (nothing mirrored). Seams, per piece:
- the skirt keeps its Marvelous Designer pattern pieces' islands, the briefs Larian's (where the UVs part), both
  also cut between region tags;
- the gloves: a front and a back half an arm, the hand apart past the wrist (Harlequin's glove); the stockings a front
  and a back half a leg; the boot uppers an inner and an outer half a boot, the rim's facing apart (Harlequin's boots);
- everything else along region tags and sharp edges, then whatever is still not a disc opened (uvlib.cut_each).
The fur cards are not laid out: every tuft maps one of the FUR_VARIANTS cells of one sprite block of its atlas (the
fur_sprite attribute (once the FurSprite UV layer) holds each vertex's place in its cell, the face attribute fur_cell its variant). A placeholder island
packed with the rest keeps the block's room [its area mine: SPRITE_SHARE of the islands'].
Groups set how many texels a face gets against the cloth [all mine]: main 1.0, trim 0.8, metal 0.6.

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/uv_santa_enchantress.py -- --item=clothes|boots|gloves [--size=4096] [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM, SIZE, SAVE = opt.get("item", "clothes"), int(opt.get("size", "4096")), "--save" in ARGS
MARGIN = 8
T0 = time.time()
COLLS = dict(clothes=("SE_ClothesItem",), boots=("SE_BootsItem",), gloves=("SE_GlovesItem", "SE_ChokerItem"))[ITEM]
PROJECT = dict(clothes="santa-enchantress-clothes", boots="santa-enchantress-boots", gloves="santa-enchantress-gloves")[ITEM]
every = [o for c in COLLS for o in bpy.data.collections[c].objects if o.type == "MESH" and o.name != "SE_Leg_Form"]
cards = [o for o in every if o.name.endswith("FurCards")]
objs = [o for o in every if o not in cards]
for o in objs:                                                   # one region attribute on every piece (lay_out reads one)
    if "SE_Region" not in o.data.attributes:
        o.data.attributes.new("SE_Region", "INT", "FACE")
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
rig = bpy.data.objects["Armature"]
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local    # noqa: E731
DENSITY = dict(main=1.0, trim=0.8, metal=0.6)
if ITEM == "boots":     # the soles and the stockings are large: at 0.6 and 0.8 they fell under the floor (1,943 and 2,591
    DENSITY = dict(main=1.0, trim=1.0, metal=1.0)   # texels a metre at 4096, the floor 2,600); all alike gives 2,900
SHARP = math.radians(55.0)
PIECE = {"SE_SkirtBow": "trim", "SE_BustierBows": "trim", "SE_StockingBows": "trim", "SE_BeltLoops": "trim",
         "SE_Stocking": "trim", "SE_Frogs": "metal", "SE_Buckle": "metal", "SE_SkirtBell": "metal",
         "SE_StockingBells": "metal", "SE_BootBuckle": "metal", "SE_BootZip": "metal", "SE_BootSole": "metal",
         "SE_SkirtPom": "main", "SE_Briefs": "trim"}
TAG_GROUP = {("SE_Choker", 132): "metal", ("SE_Choker", 133): "metal", ("SE_Choker", 134): "metal",
             ("SE_Choker", 135): "metal"}
FUR_VARIANTS, CELL_MARGIN, SPRITE_SHARE = 4, 2, 0.012


def group_of(name, t):
    return TAG_GROUP.get((name, t), PIECE.get(name, "main"))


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


def own_seams(bm, faces):
    """Edges where the piece's own UVs part (MD's pattern pieces, Larian's islands)."""
    uvl = bm.loops.layers.uv.active
    fs = set(faces)
    out = set()
    for e in {e for f in faces for e in f.edges}:
        lf = [f for f in e.link_faces if f in fs]
        if len(lf) != 2:
            continue
        a, b = e.verts
        uv = []
        for f in lf:
            d = {lp.vert: tuple(round(c, 5) for c in lp[uvl].uv) for lp in f.loops}
            uv.append((d[a], d[b]))
        if uv[0] != uv[1]:
            out.add(e)
    return out


def centre_x(faces, side):
    """The mean x of a piece's faces on one side (her left: side True), so a half split follows that leg or arm."""
    xs = [f.calc_center_median() for f in faces if (f.calc_center_median().x > 0) == side]
    return sum(c.x for c in xs) / max(len(xs), 1), sum(c.y for c in xs) / max(len(xs), 1)


def comp_half(faces):
    """A part function: each connected piece split in two across its own middle (x, or y where it is thin in x)."""
    val = {}
    for k, comp in enumerate(ul.components(faces, set())):
        cs = [f.calc_center_median() for f in comp]
        lo = [min(c[j] for c in cs) for j in range(3)]
        hi = [max(c[j] for c in cs) for j in range(3)]
        j = 0 if hi[0] - lo[0] >= hi[1] - lo[1] else 1
        mid = (lo[j] + hi[j]) / 2
        for f, c in zip(comp, cs):
            val[f] = (k, c[j] > mid)
    return lambda f: val[f]


# Faces where the surface folds on itself (the pack's overlap report, 2026-12-15, after re-solving with darts): a patch
# within FOLD_R of each is cut out as an island of its own, so the fold lies in a small island [radius mine]
FOLDS = {"SE_Skirt": [(0.126, -0.096, 1.055), (0.157, 0.067, 1.036)], "SE_Bustier": [(0.0, 0.132, 1.380)]}
FOLD_R = 0.012


def in_fold(name):
    pts = [Vector(p) for p in FOLDS.get(name, ())]
    return lambda f: any((f.calc_center_median() - p).length < FOLD_R for p in pts)


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: group_of(name, t(f)) for f in faces}
        seams = between(faces, lambda f: groups[f.index]) | between(faces, t) | between(faces, in_fold(name))
        smart = []
        if name in ("SE_Skirt", "SE_Briefs"):
            seams |= own_seams(bm, faces)
            if name == "SE_Briefs":
                seams |= sharp_seams(faces) | between(faces, lambda f: f.calc_center_median().y > 0.015)
        elif name == "SE_Gloves":                                # front and back halves along the arm, the hand apart
            pts = {s: [J(f"{b}_{s}") for b in ("Shoulder", "Elbow", "Wrist", "MiddleFinger1")] for s in "LR"}
            dl = bm.verts.layers.deform.active
            thumbs = {g.index for g in bpy.data.objects[name].vertex_groups if g.name.startswith("ThumbFinger")}

            def thumb_w(f):
                return sum(sum(w for gi, w in v[dl].items() if gi in thumbs) for v in f.verts) / len(f.verts)
            fgroups = {g.index: g.name.split("Finger")[0] for g in bpy.data.objects[name].vertex_groups
                       if "Finger" in g.name and not g.name.startswith("Thumb")}

            def finger_w(f):
                acc = {}
                for v in f.verts:
                    for gi, w in v[dl].items():
                        if gi in fgroups:
                            acc[fgroups[gi]] = acc.get(fgroups[gi], 0.0) + w / len(f.verts)
                return max(acc.items(), key=lambda kv: kv[1]) if acc else ("", 0.0)
            palm = {s: (J(f"MiddleFinger1_{s}") - J(f"Wrist_{s}")).cross(J(f"IndexFinger1_{s}") - J(f"PinkyFinger1_{s}")).normalized()
                    for s in "LR"}

            def half(f):
                c = f.calc_center_median()
                s = "L" if c.x > 0 else "R"
                p = pts[s]
                ax = abs(c.x)
                k = max(i for i in range(len(p) - 1) if i == 0 or ax >= abs(p[i].x))
                a, b = p[k], p[k + 1]
                w = (ax - abs(a.x)) / (abs(b.x) - abs(a.x)) if abs(abs(b.x) - abs(a.x)) > 1e-9 else 0.0
                fw = finger_w(f)
                if fw[1] > 0.5:                                 # each finger its own piece, palm side and back
                    return (s, fw[0], f.normal.dot(palm[s]) > 0)
                if thumb_w(f) > 0.35:                            # the thumb its own piece, opened along its sides
                    return (s, "thumb", f.normal.dot(palm[s].cross(J(f"ThumbFinger3_{s}") - J(f"ThumbFinger1_{s}")).normalized()) > 0)
                if ax > abs(p[2].x) + 0.012:                    # the hand: palm and back, its fingers opened along their sides
                    return (s, f.normal.dot(palm[s]) > 0, True)
                return (s, c.y > a.y + (b.y - a.y) * w, False)       # front and back, as Harlequin's glove
            seams |= between(faces, half)
        elif name == "SE_Stocking":                              # front and back halves a leg
            ctr = {s: centre_x(faces, s) for s in (True, False)}
            seams |= between(faces, lambda f: (f.calc_center_median().x > 0,
                                               f.calc_center_median().y > ctr[f.calc_center_median().x > 0][1]))
        elif name == "SE_BootUpper":                             # inner and outer halves a boot, the rim's facing apart
            ctr = {s: centre_x(faces, s) for s in (True, False)}

            def half(f):
                c = f.calc_center_median()
                return (c.x > 0, abs(c.x) > abs(ctr[c.x > 0][0]), t(f) == 91 and f.normal.z < -0.5)
            seams |= between(faces, half)
        elif name in ("SE_Belt", "SE_Buckle"):                    # the belt a ring: its left and right halves
            seams |= sharp_seams(faces) | between(faces, lambda f: f.calc_center_median().x > 0)
        elif name == "SE_Bustier":                                # closed at the centre front by the frogs: its halves
            seams |= sharp_seams(faces) | between(faces, lambda f: f.calc_center_median().x > 0)
        elif name in ("SE_SkirtBell", "SE_StockingBells", "SE_Choker"):   # each bell, ring and ball in halves across
            seams |= sharp_seams(faces) | between(faces, comp_half(faces))
        elif name in ("SE_SkirtFur", "SE_BustierFur", "SE_BootFur", "SE_GloveFur"):
            seams |= sharp_seams(faces) | between(faces, lambda f: f.calc_center_median().x > 0)
        else:
            seams |= sharp_seams(faces)
        cuts, odd = ul.cut_each([f for f in faces if f not in set(smart)], seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "SE_Region", DENSITY)
for o in objs:                  # small folds inside an island, re-solved (tools/uv_kunoichi.py); on the gloves' hands it
    if o.name in ("SE_BootSole",):  # made 26 overlapping cells 500, so the fingers are cut apart instead
        r = ul.unfold_islands(o, laid[o.name], rings=3, rounds=8)
        info[o.name]["unfold"] = {k: (v if not isinstance(v, (list, set)) else len(v)) for k, v in r.items()}
        print("OUT unfold", o.name, info[o.name]["unfold"], flush=True)


def pack_all(objs, size, margin_px):
    """uvlib.pack_item with every UV selected as well as every face (tools/uv_harlequin.py, pack_all)."""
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


def uv_area_of(o):
    uv = o.data.uv_layers.active.data
    tot = 0.0
    for pl in o.data.polygons:
        li = list(pl.loop_indices)
        tot += abs(sum(uv[a].uv.cross(uv[b].uv) for a, b in zip(li, li[1:] + li[:1]))) / 2
    return tot


room = None
if cards:                                                        # the sprite block's room: a square island packed with the rest
    side = math.sqrt(SPRITE_SHARE * sum(uv_area_of(o) for o in objs))
    me_ = bpy.data.meshes.new("SE_SpriteRoom")
    me_.from_pydata([(0, 0, 0), (0.1, 0, 0), (0.1, 0, 0.1), (0, 0, 0.1)], [], [(0, 1, 2, 3)])
    me_.uv_layers.new()
    for l_, (u_, v_) in zip(me_.loops, [(0, 0), (side, 0), (side, side), (0, side)]):
        me_.uv_layers.active.data[l_.index].uv = (u_ + 2.0, v_)
    room = bpy.data.objects.new("SE_SpriteRoom", me_)
    bpy.context.scene.collection.objects.link(room)
pack_all(objs + ([room] if room else []), SIZE, MARGIN)
block = None
if room:
    ruv = [tuple(d.uv) for d in room.data.uv_layers.active.data]
    lo = [min(c[j] for c in ruv) for j in (0, 1)]
    hi = [max(c[j] for c in ruv) for j in (0, 1)]
    bs = min(hi[0] - lo[0], hi[1] - lo[1])
    block = (lo[0], lo[1], bs)
    print("OUT sprite block at", [round(x * SIZE) for x in lo], "side", round(bs * SIZE), "px")
    bpy.data.objects.remove(room, do_unlink=True)
    bpy.data.meshes.remove(me_)
unflipped = {}
for o in objs:                                                   # a concave quad in UV exports a flipped triangle (uvlib.unflip)
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)
# the fur cards: each tuft in its variant's cell of the block, CELL_MARGIN texels clear of the cell's edge
sprite = {}
for o in cards:
    me = o.data
    if "fur_sprite" not in me.attributes:     # the sprite places move to a corner attribute, so UVMap is the only UV layer
        sp = me.attributes.new("fur_sprite", "FLOAT_VECTOR", "CORNER")   # (the export reads the first layer; a FLOAT2
        for i, d in enumerate(me.uv_layers["FurSprite"].data):           # corner attribute is a UV layer to Blender)
            sp.data[i].vector = (d.uv.x, d.uv.y, 0.0)
    src = [tuple(d.vector)[:2] for d in me.attributes["fur_sprite"].data]
    if "FurSprite" in me.uv_layers:
        me.uv_layers.remove(me.uv_layers["FurSprite"])
    if "UVMap" not in me.uv_layers:
        me.uv_layers.new(name="UVMap")
    dst = me.uv_layers["UVMap"].data
    me.uv_layers.active = me.uv_layers["UVMap"]
    cell = me.attributes["fur_cell"].data
    bx, by, bs = block
    cw = bs / FUR_VARIANTS
    m = CELL_MARGIN / SIZE
    mirrored = 0
    for pl in me.polygons:
        k = cell[pl.index].value % FUR_VARIANTS
        li = list(pl.loop_indices)
        uvs = [src[i] for i in li]
        area = sum(uvs[j][0] * uvs[(j + 1) % len(uvs)][1] - uvs[(j + 1) % len(uvs)][0] * uvs[j][1] for j in range(len(uvs)))
        if area < 0:                    # a face the sprite would sample mirrored: the tuft drawn the other way round
            uvs = [(1.0 - u, v) for u, v in uvs]
            mirrored += 1
        for i, (u, v) in zip(li, uvs):
            dst[i].uv = (bx + k * cw + m + u * (cw - 2 * m), by + m + v * (bs - 2 * m))
    sprite[o.name] = dict(faces=len(me.polygons), drawn_mirrored=mirrored)
    print('OUT', o.name, 'faces mirrored in their cell', mirrored)
report["sprite_block"] = dict(px=[round(block[0] * SIZE), round(block[1] * SIZE)], side_px=round(block[2] * SIZE),
                              variants=FUR_VARIANTS, cards=sprite) if block else None
out = ROOT / f"projects/{PROJECT}/review"
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-santa-enchantress-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
gate = {k: report.get(k) for k in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                   "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}
print("OUT gate", json.dumps(gate, default=str))
print("OUT stretched_islands", json.dumps(report.get("stretched_islands"), default=str)[:400])
print("OUT groups", json.dumps(report.get("groups"), default=str)[:700])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str)[:1500])
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
