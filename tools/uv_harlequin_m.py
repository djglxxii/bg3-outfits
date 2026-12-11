"""Harlequin Outfit, Body Type 2 (HUM_M), stage 5: the texture layout of the Harlequin Suit and the Harlequin Riding
Boots, one atlas an item, each piece cut where it is sewn. A fork of tools/uv_harlequin.py (references/uv-layout.md).

Every face is laid out on its own: nothing is mirrored (the motley trousers differ left and right, and Larian's shirt
UVs, mirrored, are replaced). Seams, per piece:
- shirt: his left and right halves, front from back (the side seams), each sleeve from the body at the armhole;
- waistcoat: each front from the back at the side seams; welts and buttons on their own;
- trousers: each leg's front from its back (the side seams, the inseam), the facing apart;
- the belt, waistband, collar and cravat: along their sharp edges, cut further wherever they are not a flat disc;
- boots: each boot's shell in an inner and an outer half, the turned top's facing apart; sole, strap, buckle along
  sharp edges.
After the layout, faces that overlap inside their island are cut loose with their ring of neighbours and re-unwrapped (fix_island_overlaps; found from the UVs, never by face number) [2026-12-09].
Groups set how many texels a face gets against the cloth [all mine]: main 1.0, trim 0.8, metal 0.6, inner 0.4.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/uv_harlequin_m.py -- --item=suit|boots [--size=4096] [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM, SAVE = opt.get("item", "suit"), "--save" in ARGS
SIZE = int(opt.get("size", "4096" if ITEM == "suit" else "2048"))
MARGIN = 8
T0 = time.time()
COLLS = dict(suit=("HQM_Top", "HQM_Neck", "HQM_Suit"), boots=("HQM_Boots",))[ITEM]
objs = [o for c in COLLS for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.name.endswith("_Proxy")]
# 1.0.0.48, the Whitburn coat: its pieces carry the point attribute HQM_Part (create_harlequin_m_whitburn.py); each face
# takes its first vertex's part as its region, so every part is its own island and finds its group by name below.
# The cloth proxy is never drawn and takes no layout.
for o in objs:
    if "HQM_Part" in o.data.attributes:
        pa = [0] * len(o.data.vertices)
        o.data.attributes["HQM_Part"].data.foreach_get("value", pa)
        reg = o.data.attributes.get("HQM_Region") or o.data.attributes.new("HQM_Region", "INT", "FACE")
        reg.data.foreach_set("value", [pa[p.vertices[0]] for p in o.data.polygons])
WB_GROUP = {"cuff_button": "metal", "waistcoat_button": "metal", "buckle": "metal",
            "coat_lining": "inner", "coat_vent_underlap": "inner"}
WB_TRIM = ("binding", "_trim", "belt", "belt_loop", "collar", "shirt_collar_band")
DENSITY = dict(main=1.0, trim=0.8, metal=0.6, inner=0.4)
SHARP = math.radians(55.0)
PIECE = {"HQM_Buttons": "metal", "HQM_Buckle": "metal", "HQM_BootBuckle": "metal", "HQM_Belt": "trim",
         "HQM_Waistband": "trim", "HQM_Collar": "trim", "HQM_BootStrap": "trim", "HQM_BootSole": "trim"}
INNER = {("HQM_Trousers", 11), ("HQM_BootShell", 21)}            # the trousers' facing, the boot's turned top


def group_of(name, t):
    if (name, t) in INNER:
        return "inner"
    o = bpy.data.objects[name]
    if "part_names" in o:                              # a Whitburn coat piece: by its part
        part = o["part_names"][t]
        return WB_GROUP.get(part) or ("trim" if part.endswith(WB_TRIM) else "main")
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
    fs = set(faces)
    val = {f: part(f) for f in faces}
    return {e for f in faces for e in f.edges if len([g for g in e.link_faces if g in fs]) == 2
            and len({val[g] for g in e.link_faces if g in fs}) == 2}


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: group_of(name, t(f)) for f in faces}
        seams = between(faces, lambda f: (groups[f.index], t(f)))
        smart = []
        if name == "HQM_Shirt":                       # halves, front from back, sleeves from the body
            def panel(f):
                c = f.calc_center_median()
                return (c.x > 0, c.y > -0.01, abs(c.x) > 0.20)
            seams |= between(faces, panel)
        elif name == "HQM_Waistcoat":                 # fronts from the back at the side seams
            def panel(f):
                c = f.calc_center_median()
                return (c.x > 0, c.y > -0.02)
            seams |= between(faces, panel) | sharp_seams(faces)
        elif name == "HQM_Trousers":                  # each leg, front from back
            def panel(f):
                c = f.calc_center_median()
                return (c.x > 0, c.y > 0.0)
            seams |= between(faces, panel)
        elif name == "HQM_BootShell":                 # each boot: inner and outer halves
            def panel(f):
                c = f.calc_center_median()
                return (c.x > 0, abs(c.x) > 0.105)
            seams |= between(faces, panel)
        else:
            seams |= sharp_seams(faces)
        cuts, odd = ul.cut_each(faces, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "HQM_Region", DENSITY)


CELLS_PER_UV_UNIT = 1760         # twice the gate's 2048 grid on the 4096 atlas (~880 cells per UV unit), so slivers the gate's sampling would catch by chance are found: ~1,765 texels/m at density 1.0 [measured on the 2026-12-09 suit run]


def island_overlaps(bm, isl, uvl):
    """Faces whose UVs overlap another face's within the same island (the gate's raster test, run per island on the
    island on the gate's cell size, CELLS_PER_UV_UNIT); returns the set of face indices in any overlapping pair."""
    tri_face = {}
    for loops in bm.calc_loop_triangles():
        tri_face.setdefault(loops[0].face.index, []).append(loops)
    bad = set()
    for faces in isl:
        if len(faces) < 2:
            continue
        pts = [l[uvl].uv for f in faces for l in f.loops]
        lo_u, hi_u = min(p.x for p in pts), max(p.x for p in pts)
        lo_v, hi_v = min(p.y for p in pts), max(p.y for p in pts)
        span = max(hi_u - lo_u, hi_v - lo_v, 1e-9) * 1.001
        tris = [(f.index, tuple(((l[uvl].uv.x - lo_u) / span, (l[uvl].uv.y - lo_v) / span) for l in tri))
                for f in faces for tri in tri_face.get(f.index, [])]
        n = max(8, math.ceil(span * CELLS_PER_UV_UNIT))
        _, over, pairs = ul.overlap_raster(tris, n)
        for a, b in pairs:
            bad.add(a)
            bad.add(b)
    return bad


def fix_island_overlaps(objs, laid, groups_of, density, max_rounds=5):
    """Faces that overlap inside their island, with their ring of neighbours in that island, are cut loose (a seam round
    them) and unwrapped again as islands of their own, smart-projected (the method for the odd components), at their
    group's density. Generic: found from the UVs, never by face number. Everything else is left as it is.
    Returns {object: [(round, faces re-unwrapped, islands made)]}."""
    out = {}
    for o in objs:
        for rnd in range(max_rounds):
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.mode_set(mode="EDIT")
            me = o.data
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            uvl = bm.loops.layers.uv.active
            faces_laid = [bm.faces[i] for i in laid[o.name]]
            isl = ul.islands(bm, faces_laid, uvl)
            bad = island_overlaps(bm, isl, uvl)
            if not bad:
                bpy.ops.object.mode_set(mode="OBJECT")
                o.select_set(False)
                break
            where = {f.index: k for k, faces in enumerate(isl) for f in faces}
            loose = set(bad)
            for i in bad:                                             # the ring: faces sharing a vertex, same island
                for v in bm.faces[i].verts:
                    for g in v.link_faces:
                        if g.index in where and where[g.index] == where[i]:
                            loose.add(g.index)
            for e in bm.edges:                                        # a seam round the loose set (inside its island)
                lf = [f for f in e.link_faces if f.index in where]
                if len(lf) == 2 and (lf[0].index in loose) != (lf[1].index in loose)                         and where[lf[0].index] == where[lf[1].index]:
                    e.seam = True
            for f in bm.faces:
                f.select_set(f.index in loose)
            bmesh.update_edit_mesh(me)
            angle = 66.0 - 12.0 * rnd                                 # a lower limit each round: more, simpler islands
            if rnd == max_rounds - 1:                                 # last: nearly a face an island (the Whitburn
                angle = 1.0                                           # stand collar and belt kept folding, 1.0.0.48)
            bpy.ops.uv.smart_project(angle_limit=math.radians(angle), margin_method="FRACTION", island_margin=0.0,
                                     area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            uvl = bm.loops.layers.uv.active
            made = ul.islands(bm, [bm.faces[i] for i in loose], uvl)
            ul.scale_islands(made, uvl, groups_of[o.name], density)
            bmesh.update_edit_mesh(me)
            out.setdefault(o.name, []).append((rnd, len(loose), len(made)))
            bpy.ops.object.mode_set(mode="OBJECT")
            o.select_set(False)
    return out


def pack_all(objs, size, margin_px):
    """uvlib.pack_item with every UV selected as well as every face (tools/uv_harlequin.py: without the UV selection
    Blender 4.5 packed each piece on its own)."""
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


overlap_fix = fix_island_overlaps(objs, laid, face_group, DENSITY)
print("OUT overlap fix (round, faces, islands)", overlap_fix)
pack_all(objs, SIZE, MARGIN)
# room for the maker's badge (tools/uv_harlequin_m_badge.py needs a free 292 x 600 px patch): with the Whitburn coat
# the packer fills the square and leaves none (1.0.0.48), so the whole layout shrinks toward the origin, freeing a band
# along the top and the right [0.92 mine: a 328 px band]
RESERVE = float(opt.get("reserve", "0.92" if ITEM == "suit" else "1"))
if RESERVE < 1:
    for o in objs:
        uv = o.data.uv_layers.active.data
        co = [0.0] * (2 * len(uv))
        uv.foreach_get("uv", co)
        uv.foreach_set("uv", [c * RESERVE for c in co])
unflipped = {}
for o in objs:
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
detached = {}
for o in objs:                                                   # faces still folded: their own small polygon
    n = ul.detach_folds(o)
    if n:
        detached[o.name] = len(n)
print("OUT detached folds", detached)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)
out = ROOT / "projects/harlequin/review/bt2"
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
# the face groups, for the texture script
for o in objs:
    me = o.data
    attr = me.attributes.get("HQM_UVGroup") or me.attributes.new("HQM_UVGroup", "INT", "FACE")
    names = list(DENSITY)
    attr.data.foreach_set("value", [names.index(face_group[o.name].get(i, "main")) for i in range(len(me.polygons))])
gate = {k: report.get(k) for k in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                   "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}
print("OUT gate", json.dumps(gate, default=str))
print("OUT groups", json.dumps(report.get("groups"), default=str)[:900])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str))
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
