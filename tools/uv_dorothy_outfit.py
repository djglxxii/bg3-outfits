"""Dorothy clothes v2, stage 5: UVs for one 4096 texture set (review/stage1-redo-plan.md §4.6, approved
2026-11-18).

All fifteen pieces share the atlas. A mirrored piece lays out its left half (faces 0..nl-1: the create
scripts build left first) and its right half copies those UVs face for face (uvlib.mirror_uvs). Parts with no
twin are laid out on their own (uvlib.split_faces "tail"): the shorts' placket, the belt tip, the centre-back
belt loop, the vest's back tab, the corset's cup cords, the buckle and the buttons. The corset, vest and shorts
are welded at the centre, so their halves meet in UV there as a mirror seam.

Seams (plan §4.6, "seams at real seams"):
- between region tags: panel seams, the waistband, hem folds and facings, bindings, piping, the busk, the
  stocking's welt and cuff, the ribbons' bands, knots, loops and tails
- the shorts' side seams, along the widest line of the hip and leg
- tubes opened where they hide (uvlib.disc_cuts): the stockings at the back, the shorts' legs, hem facings and
  frill at the inseam, the vest's armhole binding and facing at the underarm, ribbon bands under their knot,
  cords and straps along the side facing what they lie on
- straps and the belt at their sharp edges, so that top, walls and underside part
- the corset where the vest covers it: that part is hidden
- metal (studs, buttons, buckle, garter hardware), and any part left closed: smart projection

Relative texel density per group (plan §4.6; my numbers, in the plan the user approved): the corset front
1.25; visible denim, lace, ribbons and straps 1.0; stockings 0.7; metal 0.6; facings, insides, undersides and
the corset under the vest 0.3. Islands are scaled to their group's density, then packed together (free
rotation, 12 px margins at 4096, as the boots).

The face attribute DOR_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only
the UV map, seams and that attribute; weights and geometry are untouched. Rerun after the create and skin
scripts.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/uv_dorothy_outfit.py -- [--save] [--report=<json>] [--layout=<json>]
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = 4096, 12                      # plan §4.6 (one 4096 set); margin as the boots [mine]
GROUPS = ["cloth", "corset_front", "stocking", "metal", "hidden"]
DENSITY = dict(cloth=1.0, corset_front=1.25, stocking=0.7, metal=0.6, hidden=0.3)     # plan §4.6 [mine]
SHARP = math.radians(50)       # straps: edges folding more than this are seams (top, walls, underside) [mine]
COVER = 0.030                  # corset faces with the vest within 30 mm outward lie under it [mine]
COVER_MARGIN = 1               # rings of covered faces along the vest's edge kept visible (about 1 cm) [mine]
METAL_ANGLE = math.radians(45)  # smart projection of studs, buttons and buckle (66 overlapped a stud) [mine]
# islands keep orient_islands' upright grain; AXIS_ALIGNED filled 55-61 % of the map, ANY 51 % [measured]
PACK_ROTATE = OPT.get("rotate", "NONE")
SUPPORT_GAP = 0.004            # an island within 4 mm of what it lies on, facing it, is an underside (boots)
Z_BIN = 0.005
BODY = "HUM_F_NKD_Body_A_Mesh"

# groups: one group, or {region tag: group}. cut: where uvlib.disc_cuts opens tubes ("back", "inseam",
# "knot", "under", "low"). sharp: seams at sharp edges. smart: smart-project the whole piece. support:
# objects whose surface marks an island lying on it as hidden. Region tags: the create scripts' docstrings.
PIECES = {
    "DOR_Stockings": dict(groups={1: "stocking", 2: "cloth", 3: "hidden"}, cut="back"),   # knit, lace welt, cuff
    "DOR_StockingBows": dict(groups="cloth", cut="knot", support=["DOR_Stockings"]),
    "DOR_Garters": dict(groups="cloth", cut="under", sharp=True, support=[BODY, "DOR_Stockings"]),
    "DOR_GarterHardware": dict(groups="metal", smart=True),
    # waistband 1, seat and front 2, legs 3, waist facing 4, hem facings 5, placket 6
    # 2|3 is where the pelvis tube meets the leg annulus, a construction line and no seam on the real shorts:
    # joined, then cut at the side seam and the inseam, each half is a front and a back panel, as in denim.
    "DOR_Shorts": dict(groups={1: "cloth", 2: "cloth", 3: "cloth", 4: "hidden", 5: "hidden", 6: "cloth"},
                       cut="inseam", side_seam=True, inseam=True, joined=[(2, 3)]),
    "DOR_ShortsLace": dict(groups={1: "hidden", 2: "cloth"}, cut="inseam"),             # hidden top, lace
    "DOR_Belt": dict(groups="cloth", cut="under", sharp=True, support=["DOR_Shorts"]),
    "DOR_BeltLoops": dict(groups="cloth", cut="under", sharp=True, support=["DOR_Shorts", "DOR_Belt"]),
    "DOR_Buckle": dict(groups="metal", smart=True),
    "DOR_Buttons": dict(groups="metal", smart=True),
    # cups 1, centre panel 2, side front 3, side and back 4, busk 5, piping 6, facings 7, cup cords 8
    "DOR_Corset": dict(groups={1: "corset_front", 2: "corset_front", 3: "corset_front", 4: "cloth",
                               5: "corset_front", 6: "corset_front", 7: "hidden", 8: "corset_front"},
                       cut="under", covered_by="DOR_Vest"),
    "DOR_CorsetLace": dict(groups={1: "hidden", 2: "cloth"}, cut="low"),                # hidden top, lace
    # back 1, front 2, back hem band 3, binding 4, facings 5, tab 6
    "DOR_Vest": dict(groups={1: "cloth", 2: "cloth", 3: "cloth", 4: "cloth", 5: "hidden", 6: "cloth"}, cut="low"),
    "DOR_VestBows": dict(groups="cloth", cut="knot", support=["DOR_Vest"]),
    "DOR_Studs": dict(groups="metal", smart=True),
}


def tree_of(names):
    vs, fs = [], []
    for n in names:
        o = bpy.data.objects[n]
        base = len(vs)
        vs += [o.matrix_world @ v.co for v in o.data.vertices]
        fs += [[base + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


def split_spec(o):
    """split_faces spec from the face order: left faces first, then their mirrors (centres within 3 mm),
    then a unique tail; a piece that isn't built that way is all unique."""
    P = o.data.polygons
    nl = 0
    while nl < len(P) and P[nl].center.x > 0:
        nl += 1
    k = 0
    while (k < nl and nl + k < len(P) and len(P[k].vertices) == len(P[nl + k].vertices)
           and (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length < 0.003):
        k += 1
    if nl == 0 or k < nl:
        return (0, 0)
    return nl if 2 * nl == len(P) else (nl, 2 * nl)


def axis_bins(points):
    """Centre (x, y) of the points per Z_BIN, filled from the nearest bin."""
    acc = defaultdict(list)
    for p in points:
        acc[int(math.floor(p.z / Z_BIN))].append(p)
    cen = {k: (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps)) for k, ps in acc.items()}
    keys = sorted(cen)

    def at(z):
        k = int(math.floor(z / Z_BIN))
        if k in cen:
            return cen[k]
        return cen[min(keys, key=lambda j: abs(j - k))]
    return at


def penalty(kind, piece, co, laid_faces, tag):
    """0 where a cut hides, up to 1 where it shows, for uvlib.disc_cuts' cost."""
    pts = [co[v.index] for f in laid_faces for v in f.verts]
    if kind in ("back", "inseam"):
        d = Vector((0, -1, 0)) if kind == "back" else Vector((-1, 0, 0))   # the left side's inner side is -x
        at = axis_bins(pts)

        def pen(p):
            cx, cy = at(p.z)
            r = Vector((p.x - cx, p.y - cy, 0))
            return 0.5 * (1 - r.normalized().dot(d)) if r.length > 1e-6 else 0.5
        return pen
    if kind == "knot":
        knot = [co[v.index] for f in laid_faces if f[tag] == 2 for v in f.verts]
        c = sum(knot, Vector()) / len(knot)
        return lambda p: min(1.0, (p - c).length / 0.03)
    if kind == "under":
        if piece == "DOR_Corset":            # the cords' underside: nearest the corset's own shell
            shell = [f for f in laid_faces if f[tag] in (1, 2, 3, 4, 5)]
            vs = sorted({v for f in shell for v in f.verts}, key=lambda v: v.index)
            idx = {v.index: i for i, v in enumerate(vs)}
            tree = BVHTree.FromPolygons([co[v.index] for v in vs], [[idx[v.index] for v in f.verts] for f in shell])
        else:
            tree = tree_of(PIECES[piece]["support"])
        return lambda p: min(1.0, tree.find_nearest(p)[3] / 0.004)
    if kind == "low":
        z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
        return lambda p: (p.z - z0) / max(1e-6, z1 - z0)
    return lambda p: 0.0


def side_seam(bm, shell, co):
    """The shorts' side seam: one column of the shell's grid through the hip's widest point, walked up to the
    waistband's top fold and down to the hem fold. A shortest path along the widest line (run d) crossed
    columns in steps near the hem, and a stepped seam shows as a jagged break in the twill."""
    tag = bm.faces.layers.int.get("DOR_Region")
    vs = {v.index for f in shell for v in f.verts}
    adj = ul.edge_graph(shell)

    def on(a, b):
        return {v.index for f in bm.faces if f[tag] == a for v in f.verts} & {v.index for f in bm.faces if f[tag] == b
                                                                                for v in f.verts}
    stops = {+1: on(1, 4) & vs, -1: on(3, 5) & vs}
    hip = max((i for i in vs if any(f[tag] == 2 for f in bm.verts[i].link_faces)), key=lambda i: co[i].x)
    path, ends = set(), {}
    for sgn in (+1, -1):
        v, seen = hip, {hip}
        while v not in stops[sgn]:
            steps = [(u, e) for u, e in adj[v] if u not in seen]
            u, e = max(steps, key=lambda s: sgn * (co[s[0]] - co[v]).normalized().z)
            path.add(e)
            seen.add(u)
            v = u
        ends[sgn] = v
    return path, [round(c, 4) for c in co[ends[+1]]], [round(c, 4) for c in co[ends[-1]]]


def inseam(bm, laid, co):
    """The shorts' inseam: from the crotch seam (the leg's midline vertex nearest the hem's innermost point) down
    to that point on the hem fold, along the leg's innermost line (the y of the vertex nearest the midline at
    each height). The shorts have a short inseam, so this is a few edges."""
    tag = bm.faces.layers.int.get("DOR_Region")
    leg = [f for f in laid if f[tag] == 3]
    vs = {v.index for f in leg for v in f.verts}
    inner = {}
    for i in vs:
        k = int(math.floor(co[i].z / 0.002))
        if k not in inner or co[i].x < co[inner[k]].x:
            inner[k] = i
    keys = sorted(inner)

    def y_in(z):
        k = int(math.floor(z / 0.002))
        return co[inner[min(keys, key=lambda j: abs(j - k))]].y
    hem_v = {v.index for f in laid if f[tag] == 5 for v in f.verts} & vs
    hem = min(hem_v, key=lambda i: co[i].x)
    # the crotch seam's lowest point is at the back of the seat (y -89 mm): start beside the hem instead
    crotch = min((i for i in vs if abs(co[i].x) < 1e-5), key=lambda i: (co[i] - co[hem]).length)
    adj = ul.edge_graph(leg)
    cost = lambda v, u: (co[v] - co[u]).length * (1 + 20 * abs(co[u].y - y_in(co[u].z)) / 0.005)
    return (set(ul.dijkstra(adj, [crotch], [hem], cost)), [round(c, 4) for c in co[crotch]],
            [round(c, 4) for c in co[hem]])


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs + [bpy.data.objects[BODY]]:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"
    if o is not bpy.data.objects[BODY]:
        assert o.get("dor_v2"), f"{o.name} is not the v2 piece"

SPEC = {o.name: split_spec(o) for o in objs}
LAID = {o.name: ul.split_faces(len(o.data.polygons), SPEC[o.name])[0] for o in objs}
FACE_GROUP, INFO = {}, {}
body_tree = tree_of([BODY])

for o in objs:
    cfg = PIECES[o.name]
    info = INFO.setdefault(o.name, {})
    info["split"] = SPEC[o.name]
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    me = o.data
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    tag = bm.faces.layers.int.get("DOR_Region")
    laid = [bm.faces[i] for i in LAID[o.name]]
    laid_set = set(laid)
    co = {v.index: v.co.copy() for v in bm.verts}
    for e in bm.edges:
        e.seam = False

    # groups by region, and the corset's part under the vest
    g = cfg["groups"]
    groups = {f.index: (g if isinstance(g, str) else g[f[tag]]) for f in laid}
    if cfg.get("covered_by"):
        vest = tree_of([cfg["covered_by"]])
        covered = 0
        for f in laid:
            if f[tag] in (1, 2, 3, 4, 5, 6):
                c = f.calc_center_median()
                q = body_tree.find_nearest(c)[0]
                out = (c - q).normalized()
                if vest.ray_cast(c + out * 0.0005, out, COVER)[0] is not None:
                    groups[f.index] = "hidden"
                    covered += 1
        for _ in range(COVER_MARGIN):       # the corset shows a little way under the vest's edge
            edge = [f for f in laid if groups[f.index] == "hidden" and f[tag] != 7 and any(
                groups[h.index] != "hidden" and h[tag] != 7 for e in f.edges for h in e.link_faces if h in laid_set)]
            for f in edge:
                groups[f.index] = g[f[tag]]
            covered -= len(edge)
        info["under_vest_faces"] = covered

    edges = {e for f in laid for e in f.edges}
    seams = set()
    joined = {frozenset(p) for p in cfg.get("joined", [])}
    for e in edges:
        lf = [f for f in e.link_faces if f in laid_set]
        if len(lf) == 2 and (groups[lf[0].index] != groups[lf[1].index]
                             or (lf[0][tag] != lf[1][tag] and frozenset((lf[0][tag], lf[1][tag])) not in joined)):
            seams.add(e)
    info["region_seams"] = len(seams)
    if cfg.get("sharp"):
        sharp = {e for e in edges if len([f for f in e.link_faces if f in laid_set]) == 2
                 and e.calc_face_angle(0.0) > SHARP}
        seams |= sharp
        info["sharp_seams"] = len(sharp)
    if cfg.get("side_seam"):
        shell = [f for f in laid if f[tag] in (1, 2, 3)]
        path, top, hem = side_seam(bm, shell, co)
        seams |= path
        jogs = sum(1 for e in path if abs((co[e.verts[0].index] - co[e.verts[1].index]).normalized().z) < 0.5)
        info["side_seam"] = dict(edges=len(path), jogs=jogs, top=top, hem=hem)
    if cfg.get("inseam"):
        path, top, hem = inseam(bm, laid, co)
        seams |= path
        info["inseam"] = dict(edges=len(path), crotch=top, hem=hem)

    smart = set(laid) if cfg.get("smart") else set()
    if not smart:
        pen = penalty(cfg.get("cut"), o.name, co, laid, tag)
        cost = lambda v, u, pen=pen: (co[v] - co[u]).length * (1 + 30 * pen(co[u]))
        cut, odd = ul.disc_cuts(laid, seams, cost)
        seams |= cut
        smart = {f for comp in odd for f in comp}
        info.update(cut_edges=len(cut), closed_parts_smart=len(odd))
    for e in seams:
        e.seam = True
    smart_idx = {f.index for f in smart}
    for f in bm.faces:
        f.select_set(f in laid_set and f.index not in smart_idx)
    bmesh.update_edit_mesh(me)
    if len(smart_idx) < len(laid):
        bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=20,
                          no_flip=True)
    if smart_idx:
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            f.select_set(f.index in smart_idx)
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.smart_project(angle_limit=METAL_ANGLE, margin_method="FRACTION", island_margin=0.0,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)

    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    laid = [bm.faces[i] for i in LAID[o.name]]
    isl = ul.islands(bm, laid, uvl)
    # islands the minimum-stretch unwrap folded over themselves: angle-based, then by angle
    for method in ("ANGLE_BASED", "SMART"):
        folded = [i for i in ul.folded_islands(isl, uvl) if i not in smart_idx]
        if not folded:
            break
        fs = set(folded)
        for f in bm.faces:
            f.select_set(f.index in fs)
        bmesh.update_edit_mesh(me)
        if method == "SMART":
            bpy.ops.uv.smart_project(angle_limit=math.radians(50), margin_method="FRACTION", island_margin=0.0,
                                     area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        else:
            bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        laid = [bm.faces[i] for i in LAID[o.name]]
        isl = ul.islands(bm, laid, uvl)
        info[f"reunwrapped_{method.lower()}"] = len(folded)

    if cfg.get("support"):                       # undersides lying on what they sit on: hidden
        tree = tree_of(cfg["support"])
        under = 0
        for faces in isl:
            area = sum(f.calc_area() for f in faces)
            nrm = sum((f.normal * f.calc_area() for f in faces), Vector()) / max(area, 1e-12)
            c = sum((f.calc_center_median() * f.calc_area() for f in faces), Vector()) / max(area, 1e-12)
            hit = tree.find_nearest(c, SUPPORT_GAP)
            if hit[0] is not None and nrm.normalized().dot(hit[1]) < -0.5:
                for f in faces:
                    groups[f.index] = "hidden"
                under += 1
        info["underside_islands"] = under
    # denim twill, knit and lace keep their grain: the garment's vertical up the map (metal has none)
    info["oriented"] = ul.orient_islands([i for i in isl if not any(f.index in smart_idx for f in i)], uvl)
    ul.scale_islands(isl, uvl, groups, DENSITY)
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    info["islands"] = len(isl)
    info["smart_faces"] = len(smart_idx)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: laid out {len(LAID[o.name])} faces, {len(isl)} islands", info)

# pack every laid-out island of all fifteen pieces into one square
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
for o in objs:
    bm = bmesh.from_edit_mesh(o.data)
    bm.faces.ensure_lookup_table()
    keep = set(LAID[o.name])
    for f in bm.faces:
        f.select_set(f.index in keep)
    bmesh.update_edit_mesh(o.data)
bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=PACK_ROTATE != "NONE",
                        rotate_method=PACK_ROTATE if PACK_ROTATE != "NONE" else "ANY", scale=True,
                        merge_overlap=False, margin_method="FRACTION", margin=MARGIN_PX / SIZE,
                        shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
for o in objs:
    o.select_set(False)

# flipped export triangles, then the mirrored halves and the group attribute
for o in objs:
    moved, left = ul.unflip(o, SPEC[o.name])
    if moved or left:
        INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    spec = SPEC[o.name]
    nl = spec if isinstance(spec, int) else spec[0]
    rg = {}
    if nl:
        fb, rg = ul.mirror_uvs(o, spec, FACE_GROUP[o.name])
        INFO[o.name]["right_interpolated_faces"] = fb
    me = o.data
    attr = me.attributes.get("DOR_UVGroup") or me.attributes.new("DOR_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name].get(i) or rg[i]) for i in range(len(me.polygons))])

report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[4:])
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, info)
if "report" in OPT:
    Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
