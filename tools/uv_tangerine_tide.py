"""Tangerine Tide Outfit, stage 5: the texture layouts, one 4096 atlas an item, each piece cut where it is sewn.

A fork of tools/uv_harlequin.py (the Harlequin Outfit's released boots, passed in game), with the pieces renamed:
- --item=boots: the boots item (TT_BootsItem, tools/create_tangerine_tide_boots.py); the leg skin piece keeps the
  body's own UVs (skin_suffix), so it is left out, as Harlequin's leg form was.
- --item=clothes: the camp clothes for the in-game test item (tools/export_tangerine_tide_test.py): the untucked tee
  (TT_Tee), the 16-pleat skirt (TT_Skirt), the study's briefs and pouch. The skirt is cut as the Pop Princess skirt
  (tools/uv_pop_princess_clothes.py, passed in game): its pleats and lining into four panels at the inner folds, the
  waistband at the centre back. The tee along its region lines (front, back, sleeves), every tube opened where it is
  hidden (cut_each), its inside layer and turned lips at low density. The briefs keep Larian's own seams.
Groups set how many texels a face gets against the cloth [all mine]: main 1.0, trim 0.8, metal 0.6, inner 0.4.

  blender.cmd --background reference/game/workbench/tangerine-tide-boots-hq.blend --python-exit-code 1
      --python tools/uv_tangerine_tide.py -- --item=boots [--size=4096] [--save]
  blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/uv_tangerine_tide.py -- --item=clothes [--size=4096] [--save]
  python tools/uv_harlequin_draw.py-style drawing: --draw <layout.json> <out.png> with the system Python
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM, SIZE, SAVE = opt.get("item", "motley"), int(opt.get("size", "4096")), "--save" in ARGS
MARGIN = 8
T0 = time.time()
H0 = 0.0068
CLOTHES = ["TT_Tee", "TT_Skirt", "Study_Briefs", "TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops"]   # the pouch dropped 2026-12-14
if ITEM == "boots":
    objs = [o for o in bpy.data.collections["TT_BootsItem"].objects if o.name != "TT_Leg_Skin"]   # the leg keeps the body's UVs
else:
    objs = [bpy.data.objects[n] for n in CLOTHES]
if "Study_Flap" in bpy.data.objects and ITEM == "clothes":       # the study flap's 24 zero-area faces (0.0 mm2) go
    import bmesh
    me_ = bpy.data.objects["Study_Flap"].data
    bm_ = bmesh.new()
    bm_.from_mesh(me_)
    n0 = len(bm_.faces)
    bmesh.ops.dissolve_degenerate(bm_, dist=1e-6, edges=bm_.edges[:])
    bm_.to_mesh(me_)
    print("OUT Study_Flap degenerate faces dissolved:", n0 - len(bm_.faces))
    bm_.free()
for o in objs:                                                   # one region attribute on every piece (lay_out reads one)
    me = o.data
    if "TT_Region" not in me.attributes:
        a_ = me.attributes.new("TT_Region", "INT", "FACE")
        if "PP_Region" in me.attributes:
            v_ = [0] * len(me.polygons)
            me.attributes["PP_Region"].data.foreach_get("value", v_)
            a_.data.foreach_set("value", v_)
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
rig = bpy.data.objects["Armature"]
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
DENSITY = dict(main=1.0, trim=0.8, metal=0.6, inner=0.4, badge=1.9)
SHARP = math.radians(55.0)
CELL = 0.18                                                      # strips are cut across between cells this big [mine]
PIECE = {"TT_BootUpper": "main", "TT_BootStrap": "main", "TT_BootSole": "metal", "TT_BootBuckle": "metal",
         "TT_BootZip": "main", "Study_Briefs": "inner", "TT_Rings": "metal", "TT_RingTabs": "main",
         "TT_Belt": "main", "TT_Buckle": "metal", "TT_BeltLoops": "main"}   # the belt, 2026-12-14
# the tee's inside layer and turned lips, the skirt's lining (TT_Region codes from the create scripts)
INNER = {("TT_Tee", 70), ("TT_Tee", 71), ("TT_Skirt", 72)}
TEE_PANEL = {60: "front", 61: "back", 62: "sleeve"}


def group_of(name, t):
    if (name, t) in INNER:
        return "inner"
    return PIECE.get(name, "main")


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


N_PLEATS = 16                                                    # tools/create_tangerine_tide_skirt.py
SKIRT_CUTS = (0.0, 90.0, 180.0, -90.0)                           # degrees round the skirt, 0 the front, + her left


def angle_of(p):
    return math.degrees(math.atan2(p.x, p.y))


def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def skirt_seams(faces, co, t):
    """The Pop Princess skirt's cuts (tools/uv_pop_princess_clothes.py, skirt_seams): the pleats, lining and closing strip
    opened at four inner folds of a pleat, the waistband at its centre back."""
    seams = between(faces, t)
    by = {}
    for f in faces:
        by.setdefault(t(f), []).append(f)
    pv = {v for f in by[71] for v in f.verts}
    zmin = min(v.co.z for v in pv)
    hem = sorted((v for v in pv if v.co.z < zmin + 0.002), key=lambda v: angle_of(v.co))
    cx = sum(v.co.x for v in hem) / len(hem)
    cy = sum(v.co.y for v in hem) / len(hem)
    rad = lambda v: math.hypot(v.co.x - cx, v.co.y - cy)       # noqa: E731
    half = 360.0 / N_PLEATS / 2
    roots = [v for v in hem if all(rad(v) <= rad(u) for u in hem if ang_diff(angle_of(u.co), angle_of(v.co)) < half)]
    angles = [angle_of(min(roots, key=lambda v: ang_diff(angle_of(v.co), a)).co) for a in SKIRT_CUTS]

    def pen_at(a0, width=0.002):
        return lambda p: min(1.0, math.radians(ang_diff(angle_of(p), a0)) * math.hypot(p.x - cx, p.y - cy) / width)
    for g in (71, 72, 73):
        for comp in ul.components(by[g], seams):
            chi, loops = ul.cut_topology(comp, seams)
            assert chi == 0 and len(loops) == 2, f"skirt region {g}: {chi}, {len(loops)} loops"
            lo, hi = sorted(loops, key=lambda lp: (sum(co[i].z for i in lp) / len(lp), -len(lp)))
            graph = ul.edge_graph(comp)
            for a0 in angles:
                src = min(lo, key=lambda i: ang_diff(angle_of(co[i]), a0))
                dst = [i for i in hi if ang_diff(angle_of(co[i]), a0) < 15]
                seams |= set(ul.dijkstra(graph, [src], dst, ul.seam_cost(co, pen_at(a0), 30)))
    cut, _ = ul.cut_each(by[70], seams, co, weight=30)
    return seams | cut


def larian_seams(bm, faces):
    """Edges where Larian's own UVs part (the briefs keep their islands, unwrapped again at this atlas's density)."""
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


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: group_of(name, t(f)) for f in faces}
        seams = between(faces, lambda f: groups[f.index])
        smart = []
        if name == "TT_BootUpper":                              # an inner and an outer half a boot, the rim's facing apart
            def half(f):
                c = f.calc_center_median()
                return (c.x > 0, abs(c.x) > 0.0951, t(f) == 91 and f.normal.z < -0.5)
            seams |= between(faces, half)
        elif name == "TT_Tee":                                   # front, back, sleeves; the inside apart from the outside
            seams |= between(faces, lambda f: TEE_PANEL.get(t(f), t(f)))
            seams |= between(faces, lambda f: (f.calc_center_median().x > 0) if t(f) in (62, 70, 71) else 0)
        elif name == "TT_Skirt":
            seams |= skirt_seams(faces, co, t)
        elif name == "Study_Briefs":                              # Larian's own seams, and front from back at the sides
            seams |= larian_seams(bm, faces) | sharp_seams(faces)
            seams |= between(faces, lambda f: f.calc_center_median().y > 0.015)
        elif name in ("TT_Rings", "TT_RingTabs", "TT_Buckle", "TT_BeltLoops"):                  # each ring and each tab its own piece, cut by its sharp edges
            seams |= sharp_seams(faces)
        elif name in ("Study_Mount", "Study_Keeper0", "Study_Keeper1", "Study_Bag", "Study_Flap"):   # rounded blocks: a side a face
            seams |= sharp_seams(faces)
            seams |= between(faces, lambda f: max(range(3), key=lambda j: abs(f.normal[j])) * 2 + (f.normal[max(range(3), key=lambda j: abs(f.normal[j]))] > 0))
        else:
            seams |= sharp_seams(faces)
        rest = [f for f in faces if f not in set(smart)]
        cuts, odd = ul.cut_each(rest, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "TT_Region", DENSITY)
def pack_all(objs, size, margin_px):
    """uvlib.pack_item with every UV selected as well as every face. Without the UV selection Blender 4.5 left each
    piece packed on its own in this scene (79,805 overlapping cells, fill 23%)."""
    import bmesh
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


room = None
pack_all(objs + ([room] if room else []), SIZE, MARGIN)
unflipped = {}
for o in objs:                                                   # a quad or a clipped cell that is concave in UV exports a
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)     # flipped triangle: move its reflex corner (uvlib.unflip)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)   # (0, 0): every face unique
out = ROOT / ("projects/tangerine-tide-boots/review" if ITEM == "boots" else "projects/tangerine-tide-clothes/review")
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-tangerine-tide-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
gate = {k: report.get(k) for k in ("left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left",
                                   "flipped_right", "loops_outside_0_1")}
print("OUT gate", json.dumps(gate, default=str))
print("OUT stretched_islands", json.dumps(report.get("stretched_islands"), default=str)[:600])
print("OUT groups", json.dumps(report.get("groups"), default=str)[:900])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str))
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
