"""Pop Princess Outfit, stage 5: UVs for the camp body item's one texture set (HUM_F, projects/pop-princess-clothes).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/uv_pop_princess_clothes.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
      [--size=4096] [--skirt-cuts=0,90,180,-90] [--tee=PP_TeeCovered]
  python tools/uv_pop_princess_clothes.py --draw <layout.json> <out.png>

The tee, the skirt and the briefs share one atlas (one item, one material); 4096 [mine: the Y2K tee alone took a 4096
laid out whole, and the skirt's pleats open to about three times its girth]. Every piece is laid out whole: the tee's
folds and the painted wrinkles round the arms differ left to right (uv-layout.md, "Lay out a plain, pale garment
whole"), the skirt and the briefs are not built as mirrored halves.

Seams, where the garments are sewn (references/uv-layout.md):
- the tee (PP_Top), as the Y2K tee (tools/uv_y2k_tee.py, passed in game): the side and shoulder seams, the armholes,
  each sleeve's underarm seam (a column of its grid, on through the sleeve's turned facing), the neckband's seam and
  its join at the left shoulder (on through its facing), the hem's facing apart along the hem and cut at the side
  seams. The sleeve and its facing are one island over the hem's fold, the neckband and its facing one over its edge.
- the skirt (PP_Skirt): the waistband apart from the pleats at its seam, cut at the centre back where a waistband
  closes, laid straight; the pleats and the lining inside them cut into panels down the inner fold of a pleat, where a
  pleated skirt hides its seams (--skirt-cuts: the angles round the skirt, 0 the front, 90 her left [mine: the centre
  front and back and the sides]); the hem's closing strip apart from both, cut at the same angles.
- the briefs (PP_Briefs, the elves' thong as create_pop_princess_briefs.py trims it): its own islands' seams (Larian's
  UVs), unwrapped again at this atlas's density.

Relative texel density per group [mine]: everything seen from outside 1.0 (the tee, the waistband, the pleats, the hem's
closing strip); the skirt's lining 0.5 (seen only from below or through a swinging pleat); the briefs 0.5 (under the
skirt). The tee's panels and the skirt's panels keep the garment's vertical up the map and the sleeves the arm's
direction (uvlib.orient_islands, pinned in the pack); strips may turn.

--tee=PP_TeeCovered (the covered tee's item, 2026-12-03: the same skirt and briefs with the Y2K tee): lays out only that
tee, with the crop tee's seams, groups and density, at the clothes atlas's texels per metre (its stage5-clothes-uv.json),
and packs it with copies of the skirt and briefs (PP_SkirtCovered, PP_BriefsCovered in PP_TeeCoveredItem: their islands
as the clothes layout left them) into the covered item's own atlas. The originals are untouched (checked by uv_hash).
Placing the tee round the clothes layout's skirt and briefs, unturned, overflowed the map by 12%, and the knit is drawn
along the UVs, so it cannot turn. Rerun after any change to the skirt or briefs. Report stage5-covered-tee-uv.json.

The face attribute PP_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only the UV map,
seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.
"""
import json
import math
import sys
from pathlib import Path

GROUPS = ["front", "back", "sleeve", "band", "hem", "waistband", "pleats", "lining", "skirt_edge", "briefs"]
GROUP_COLOURS = {"front": (222, 96, 120), "back": (96, 140, 210), "sleeve": (110, 180, 130), "band": (235, 190, 80),
                 "hem": (170, 120, 210), "waistband": (240, 150, 60), "pleats": (215, 215, 225), "lining": (130, 130, 150),
                 "skirt_edge": (90, 200, 200), "briefs": (200, 90, 200)}


def draw(layout_path, out):
    """The atlas: each laid-out face filled with its group's colour, outlined darker (scripts/uvdraw.py)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvdraw
    uvdraw.draw(layout_path, out, GROUP_COLOURS)


if "--draw" in sys.argv:
    i = sys.argv.index("--draw")
    draw(sys.argv[i + 1], sys.argv[i + 2])
    sys.exit(0)

import bmesh  # noqa: E402
import bpy  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE = int(OPT.get("size", 4096))
MARGIN_PX = 16 * SIZE // 4096                  # the Y2K tee's 16 at 4096
DENSITY = dict(front=1.0, back=1.0, sleeve=1.0, band=1.0, hem=1.0, waistband=1.0, pleats=1.0, lining=0.5,
               skirt_edge=1.0, briefs=0.5)    # [mine]
SKIRT_CUTS = [float(a) for a in OPT.get("skirt-cuts", "0,90,180,-90").split(",")]   # degrees, 0 the front, + her left
CLOTHES_REPORT = ROOT / "projects/pop-princess/review/stage5-clothes-uv.json"
TOP, SKIRT, BRIEFS = OPT.get("tee", "PP_Top"), "PP_Skirt", "PP_Briefs"
PLACE = TOP != "PP_Top"                        # a second tee placed beside the finished skirt and briefs
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review" /
                      ("stage5-covered-tee-uv.json" if PLACE else "stage5-clothes-uv.json")))
PIECES = [TOP, SKIRT, BRIEFS]
COLLS = {("PP_TeeCoveredItem" if PLACE else "PP_TopItem"): {TOP}, "PP_SkirtItem": {SKIRT}, "PP_BriefsItem": {BRIEFS}}
COPY = {SKIRT: "PP_SkirtCovered", BRIEFS: "PP_BriefsCovered"} if PLACE else {}
R = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, hem_in=66)          # create_pop_princess_top.py
TOP_GROUP = {60: "front", 61: "back", 62: "sleeve", 65: "sleeve", 63: "band", 64: "band", 66: "hem"}
SKIRT_GROUP = {70: "waistband", 71: "pleats", 72: "lining", 73: "skirt_edge"}                # create_pop_princess_skirt.py
STRIPS = {"band", "hem", "waistband"}          # laid straight (uvlib.straighten)
GRAIN = {"front", "back", "sleeve", "pleats", "lining"}   # islands that keep their angle in the pack
SEAM_PEN = 30
N_PLEATS = 32                                  # create_pop_princess_skirt.py


def angle_of(p):
    return math.degrees(math.atan2(p.x, p.y))


def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def region_seams(faces, group_of_face):
    out = set()
    for e in {e for f in faces for e in f.edges}:
        lf = e.link_faces
        if len(lf) == 2 and group_of_face[lf[0].index] != group_of_face[lf[1].index]:
            out.add(e)
    return out


def assert_discs(faces, seams, groups, label):
    for comp in ul.components(faces, seams):
        chi, loops = ul.cut_topology(comp, seams)
        assert chi == 1 and len(loops) == 1, \
            f"{label}: a part of {len(comp)} faces ({groups[comp[0].index]}) is not a disc: {chi}, {len(loops)} loops"


# ----------------------------------------------------------------------------------- the tee
def top_seams(bm, info):
    tag = bm.faces.layers.int["PP_Region"]
    groups = {f.index: TOP_GROUP[f[tag]] for f in bm.faces}
    seams = region_seams(bm.faces, groups)
    info["region_seam_edges"] = len(seams)

    def regions(e):
        return {f[tag] for f in e.link_faces}

    def column(v, want):
        return ul.grid_column(v, lambda e: regions(e) <= want)

    def joint(*want):
        return [v for v in bm.verts if set(want) <= {f[tag] for f in v.link_faces}]

    # each sleeve's underarm seam: from the armhole's lowest point to the facing's free edge
    for side in (1, -1):
        v = min((v for v in joint(R["front"], R["back"], R["sleeve"]) if v.co.x * side > 0), key=lambda v: v.co.z)
        path, end = column(v, {R["sleeve"], R["sleeve_in"]})
        assert end.is_boundary, "the underarm seam stops inside the sleeve"
        seams |= set(path)
        info.setdefault("underarm_seams", []).append([round(c, 3) for c in v.co] + [len(path)])
    # the neckband's join at the left shoulder
    js = [v for v in joint(R["front"], R["back"], R["band"]) if v.co.x > 0]
    v = min(js, key=lambda v: v.co.z)
    path, end = column(v, {R["band"], R["band_in"]})
    assert end.is_boundary, "the neckband's join stops inside it"
    seams |= set(path)
    info["band_join"] = [round(c, 3) for c in v.co] + [len(path), len(js)]
    # the hem's facing, at the side seams
    for v in joint(R["front"], R["back"], R["hem_in"]):
        path, end = column(v, {R["hem_in"]})
        assert end.is_boundary, "the hem facing's cut stops inside it"
        seams |= set(path)
        info.setdefault("hem_cuts", []).append([round(c, 3) for c in v.co] + [len(path)])
    assert len(info["hem_cuts"]) == 2, info["hem_cuts"]
    return groups, seams


# ----------------------------------------------------------------------------------- the skirt
def skirt_seams(bm, info):
    tag = bm.faces.layers.int["PP_Region"]
    groups = {f.index: SKIRT_GROUP[f[tag]] for f in bm.faces}
    seams = region_seams(bm.faces, groups)
    info["region_seam_edges"] = len(seams)
    co = {v.index: v.co.copy() for v in bm.verts}
    by_group = {g: [f for f in bm.faces if groups[f.index] == g] for g in set(groups.values())}
    # the pleats' inner folds: on the hem row, the columns nearest the skirt's axis
    pv = {v for f in by_group["pleats"] for v in f.verts}
    zmin = min(v.co.z for v in pv)
    hem = sorted((v for v in pv if v.co.z < zmin + 0.002), key=lambda v: angle_of(v.co))
    cx = sum(v.co.x for v in hem) / len(hem)
    cy = sum(v.co.y for v in hem) / len(hem)

    def rad(v):
        return math.hypot(v.co.x - cx, v.co.y - cy)
    half = 360.0 / N_PLEATS / 2                 # a pleat's inner fold: the hem's nearest point to the axis within it
    roots = [v for v in hem if all(rad(v) <= rad(u) for u in hem if ang_diff(angle_of(u.co), angle_of(v.co)) < half)]
    info["pleat_roots_at_hem"] = len(roots)
    info["root_radius_mm"] = [round(min(rad(v) for v in roots) * 1000, 1), round(max(rad(v) for v in roots) * 1000, 1)]
    info["hem_radius_mm"] = [round(min(rad(v) for v in hem) * 1000, 1), round(max(rad(v) for v in hem) * 1000, 1)]
    angles = []
    for a in SKIRT_CUTS:
        v = min(roots, key=lambda v: ang_diff(angle_of(v.co), a))
        angles.append(angle_of(v.co))
    info["cut_angles_deg"] = [round(a, 2) for a in angles]

    def pen_at(a0, width=0.002):
        return lambda p: min(1.0, math.radians(ang_diff(angle_of(p), a0)) * math.hypot(p.x - cx, p.y - cy) / width)

    for g in ("pleats", "lining", "skirt_edge"):     # the closing strip is two rings: at the hem and the waist's top
        for faces in ul.components(by_group[g], seams):
            chi, loops = ul.cut_topology(faces, seams)   # a tube: its lower and upper edge
            assert chi == 0 and len(loops) == 2, f"{g}: {chi}, {len(loops)} loops"
            lo, hi = sorted(loops, key=lambda lp: (sum(co[i].z for i in lp) / len(lp), -len(lp)))
            graph = ul.edge_graph(faces)
            for a0 in angles:
                src = min(lo, key=lambda i: ang_diff(angle_of(co[i]), a0))
                dst = [i for i in hi if ang_diff(angle_of(co[i]), a0) < 15]
                path = ul.dijkstra(graph, [src], dst, ul.seam_cost(co, pen_at(a0), SEAM_PEN))
                seams |= set(path)
                off = max(ang_diff(angle_of(co[v.index]), a0) for e in path for v in e.verts)
                info.setdefault(f"{g}_cuts", []).append(dict(faces=len(faces), angle=round(a0, 2), edges=len(path),
                                                             off_deg=round(off, 2)))
    # the waistband: one cut at its centre back
    cut, odd = ul.cut_each(by_group["waistband"], seams, co, weight=SEAM_PEN)
    seams |= cut
    info["waistband_cut"] = dict(edges=len(cut), x_mm=ul.cut_x_mm(co, cut), not_discs=len(odd))
    return groups, seams


# ----------------------------------------------------------------------------------- the briefs
def briefs_seams(bm, info):
    uvl = bm.loops.layers.uv.active
    groups = {f.index: "briefs" for f in bm.faces}
    seams = set()
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2:
            continue
        a, b = e.verts
        uv = []
        for f in lf:
            d = {lp.vert: tuple(round(c, 5) for c in lp[uvl].uv) for lp in f.loops}
            uv.append((d[a], d[b]))
        if uv[0] != uv[1]:
            seams.add(e)
    info["larian_seam_edges"] = len(seams)
    return groups, seams


LAYOUT = {TOP: top_seams, SKIRT: skirt_seams, BRIEFS: briefs_seams}

# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for c, names in COLLS.items():
    held = {o.name for o in bpy.data.collections[c].objects if o.type == "MESH"} - set(COPY.values())
    assert held == names, f"{c} holds {sorted(held)}"
if PLACE:                                        # the covered item's own skirt and briefs: copies, laid out as they are
    hash_orig = ul.uv_hash([bpy.data.objects[n] for n in COPY])
    for src, dst in COPY.items():
        old = bpy.data.objects.get(dst)
        if old is not None:
            me_old = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            bpy.data.meshes.remove(me_old)
        o = bpy.data.objects[src].copy()
        o.data = bpy.data.objects[src].data.copy()
        o.name = o.data.name = dst
        bpy.data.collections["PP_TeeCoveredItem"].objects.link(o)
    PIECES = [TOP] + list(COPY.values())
objs = [bpy.data.objects[n] for n in PIECES]
kept = objs[1:] if PLACE else []
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

FACE_GROUP, INFO = {}, {}
bones = bpy.data.objects["Armature"].data.bones
for o in [o for o in objs if o not in kept]:
    info = INFO.setdefault(o.name, {})
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    me = o.data
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    groups, seams = LAYOUT[o.name](bm, info)
    assert_discs(list(bm.faces), seams, groups, o.name)
    for e in bm.edges:
        e.seam = e in seams
    for f in bm.faces:
        f.select_set(True)
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=40,
                      no_flip=True)
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    isl = ul.islands(bm, list(bm.faces), uvl)
    folded = ul.folded_islands(isl, uvl)
    info["folded_after_unwrap"] = len(folded)
    if folded:                                   # re-unwrap them angle-based (lay_out's first remedy)
        fs = set(folded)
        for f in bm.faces:
            f.select_set(f.index in fs)
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        isl = ul.islands(bm, list(bm.faces), uvl)
        info["folded_after_angle_based"] = len(ul.folded_islands(isl, uvl))
    strips = []
    for i in isl:
        if groups[i[0].index] in STRIPS and len(i) >= 8 and all(len(f.verts) == 4 for f in i):
            try:
                strips.append(dict(group=groups[i[0].index], **ul.straighten(i, uvl, spread=True)))
            except AssertionError:
                strips.append(dict(group=groups[i[0].index], not_a_grid=len(i)))
    if strips:
        info["strips"] = strips
        isl = ul.islands(bm, list(bm.faces), uvl)
    info["oriented"] = ul.orient_islands([i for i in isl if groups[i[0].index] in ("front", "back", "pleats", "lining")],
                                         uvl)
    if o.name == TOP:
        for side, sgn in (("L", 1), ("R", -1)):          # a sleeve's wales run down the arm
            up = (bones["Shoulder_" + side].head_local - bones["Elbow_" + side].head_local).normalized()
            i = [i for i in isl if groups[i[0].index] == "sleeve" and i[0].calc_center_median().x * sgn > 0]
            assert len(i) == 1, f"{len(i)} sleeve islands on side {side}"
            info["oriented_" + side] = ul.orient_islands(i, uvl, up=up)
    ul.scale_islands(isl, uvl, groups, DENSITY)
    info["islands"] = len(isl)
    bmesh.update_edit_mesh(me)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    FACE_GROUP[o.name] = groups
    print(f"OUT {o.name}: {len(isl)} islands", json.dumps({k: v for k, v in info.items() if k != "oriented"})[:900])

if PLACE:
    for o in kept:                               # their groups as the clothes layout recorded them
        vals = [0] * len(o.data.polygons)
        o.data.attributes["PP_UVGroup"].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[g] for i, g in enumerate(vals)}
        INFO.setdefault(o.name, {})["kept"] = True
    tpm = json.loads(CLOTHES_REPORT.read_text(encoding="utf-8"))["groups"]["front"]["texels_per_m"]
    o = objs[0]
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    isl = ul.islands(bm, list(bm.faces), uvl)
    s = tpm / SIZE                                # scale_islands left 1 UV unit per metre at density 1
    for faces in isl:
        c = sum((l[uvl].uv for f in faces for l in f.loops), Vector((0, 0))) / sum(len(f.loops) for f in faces)
        for f in faces:
            for l in f.loops:
                l[uvl].uv = c + (l[uvl].uv - c) * s
    bm.to_mesh(me)
    bm.free()
    assert ul.uv_hash([bpy.data.objects[n] for n in COPY]) == hash_orig, "the clothes item's skirt or briefs changed"
LAID = {o.name: list(range(len(o.data.polygons))) for o in objs}
pk = ul.pack_outlines(objs, LAID, lambda o, fs: FACE_GROUP[o.name][fs[0].index] in GRAIN, MARGIN_PX / SIZE,
                      rotate_method="AXIS_ALIGNED")
INFO["pack"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in pk.items()}
for o in [o for o in objs if o not in kept]:
    me = o.data
    moved, left = ul.unflip(o, len(me.polygons))
    INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    attr = me.attributes.get("PP_UVGroup") or me.attributes.new("PP_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name][i]) for i in range(len(me.polygons))])
if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, {n: len(bpy.data.objects[n].data.polygons) for n in PIECES}, FACE_GROUP, SIZE,
                              MARGIN_PX, DENSITY, INFO, label=lambda name: name[3:])
report["pack"] = INFO["pack"]
report["uv_hash"] = ul.uv_hash(objs)
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, json.dumps(info)[:1500])
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
