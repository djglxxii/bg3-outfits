"""Sock Hop Outfit, stage 5: UVs for the shoes and socks item's one texture set (HUM_F, projects/sock-hop-shoes).

Both feet share the atlas, as vanilla HUM_F footwear and the Dorothy and Aerobics shoes do: each piece lays out its left half
(faces 0..nl-1: tools/create_sock_hop_shoes.py builds left first and meshlib.pair mirrors) and the right half copies those UVs
face for face (uvlib.mirror_uvs). The buckle is on the outer side of both feet, so nothing is one-sided. The reshaped leg
(SH_Leg_Skin) keeps the body's UVs: it reads the body's maps (material.json skin_suffix).

Seams, as the shoe and sock are made (references/uv-layout.md):
- upper: one patent shell from the sole line to the bound edge, the edge's bead with it (one surface, as a bound edge is
  turned over the cut); the facing turned in under it (lining) apart along the rim; both cut at the centre back, where a
  Mary Jane's quarters are sewn. The facing is a two-row grid: laid straight.
- sole: the platform's welt and sidewall (one moulding) apart from the footbed and the outsole; the side cut at the back of
  the heel seat and the tip of the toe along one station column of the sweep (two half rings, as the Aerobics and Dorothy
  soles). The block heel's sides apart from its top (pressed under the sole: hidden) and its top-lift (side band and
  tread), the sides cut down the middle of the breast, which faces the arch's shadow.
- strap: its top, side walls and end caps are already apart (hard edges); the top and walls laid straight.
- buckle: smart projection (a frame with two openings; metal).
- sock: the foot, the folded cuff and the lace ruffle, each a knitted or lace tube, cut at the centre back; the cuff and the
  ruffle are grids, laid straight, so ribs and scallops run square. The ruffle is lace gathered at its top: laid at its hem's
  length (uvlib.straighten fit="longest"), so the scallops along the hem stay round and the top edge takes the gathering. Their islands turn so the vertical runs up the map
  (uvlib.orient_islands) and keep that angle in the pack.

Relative texel density per group [mine]: patent upper and strap, sole and heel sides, the sock's knit 1.0; the lace 1.5 (its
holes and scallops are alpha cut-outs, which need sharp edges); the facing 0.5 (inside the bound edge); the outsole and the
heel's tread 0.4 (Dorothy's underside 0.5); the buckle 0.6 (Dorothy's metal); the footbed and the heel's top 0.1 (never seen).
The map size and margin are set by --size (2048 default, 8 px; 4096 takes 16 px).

The face attribute SH_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only the UV map,
seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/uv_sock_hop_shoes.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>] [--size=2048]
  blender.cmd ... --python tools/uv_sock_hop_shoes.py -- --check [--report=<json>]   (the gate on the saved UVs)
  python tools/uv_sock_hop_shoes.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["patent", "lining", "sole", "tread", "metal", "knit", "lace", "hidden"]
GROUP_COLOURS = {"patent": (60, 60, 70), "lining": (150, 120, 90), "sole": (120, 160, 200), "tread": (70, 100, 140),
                 "metal": (220, 180, 80), "knit": (235, 235, 240), "lace": (240, 120, 170), "hidden": (90, 200, 120)}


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
from mathutils import Vector  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE = int(OPT.get("size", 2048))
MARGIN_PX = 8 * SIZE // 2048                   # the Aerobics footwear's 8 px at 2048 [mine]
DENSITY = dict(patent=1.0, lining=0.5, sole=1.0, tread=0.4, metal=0.6, knit=1.0, lace=1.5, hidden=0.1)   # [mine]
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
Z_BIN = 0.002
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-shoes/review/stage5-uv.json"))
REGIONS = dict(upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98, buckle=99,
               sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105)   # create_sock_hop_shoes.py's
SOLE_BANDS = ["welt"] * 3 + ["sidewall"] * 6   # create_sock_hop_shoes.py: the sole's profile spans
PIECES = ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]
COLL, SKIN = "SH_ShoesItem", "SH_Leg_Skin"
GRAIN = {"SH_Sock"}                            # islands keep the knit's and the lace's vertical up the map


def split_spec(o):
    """nl from the face order: left faces first, then their mirrors (centres within 3 mm)."""
    P = o.data.polygons
    nl = 0
    while nl < len(P) and P[nl].center.x > 0:
        nl += 1
    k = 0
    while (k < nl and nl + k < len(P) and len(P[k].vertices) == len(P[nl + k].vertices)
           and (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length < 0.003):
        k += 1
    assert nl and k == nl and 2 * nl == len(P), f"{o.name}: not built left first and mirrored ({nl}, {k})"
    return nl


def path_cost(co, pen):
    return lambda v, u: (co[v] - co[u]).length * (1 + SEAM_PEN * pen(co[u]))


def line_pen(faces, front=False):
    """Penalty for leaving the centre back (or with front=True the middle of the front): |x - x of the rearmost (frontmost)
    vertex at that height| over 5 mm, the heights binned by Z_BIN."""
    bins = defaultdict(list)
    for f in faces:
        for v in f.verts:
            bins[int(math.floor(v.co.z / Z_BIN))].append(v.co)
    pick = max if front else min
    edge_x = {k: pick(ps, key=lambda p: p.y).x for k, ps in bins.items()}
    keys = sorted(edge_x)

    def pen(p):
        k = int(math.floor(p.z / Z_BIN))
        x0 = edge_x[k] if k in edge_x else edge_x[min(keys, key=lambda j: abs(j - k))]
        return min(1.0, abs(p.x - x0) / 0.005)
    return pen


def group_seams(laid, groups, tag, joined=()):
    """Edges between faces of different groups, or of different regions not listed as one surface."""
    laid_set = set(laid)
    joined = {frozenset(p) for p in joined}
    out = set()
    for e in {e for f in laid for e in f.edges}:
        lf = [f for f in e.link_faces if f in laid_set]
        if len(lf) == 2 and (groups[lf[0].index] != groups[lf[1].index]
                             or (lf[0][tag] != lf[1][tag] and frozenset((lf[0][tag], lf[1][tag])) not in joined)):
            out.add(e)
    return out


def point_pen(faces, front=False):
    """Penalty for leaving the rearmost (frontmost) point of the whole component: its distance over 10 mm. For a strip
    that climbs as it goes round (the facing, which follows the top line from the counter down to the throat): at each
    height its own side is the rearmost, so line_pen would let a short cut fall anywhere (trial 1: the inner side)."""
    pick = max if front else min
    p0 = pick((v.co for f in faces for v in f.verts), key=lambda p: p.y).copy()
    return lambda p: min(1.0, (p - p0).length / 0.010)


def cut_each(laid, seams, co, front=False, by_point=()):
    """Every component that is still not a disc, opened along its own centre back (or front): disc_cuts per component, so
    each follows its own line (the ruffle stands 15 mm off the sock it hangs over). Components whose first face's region
    is in by_point take point_pen."""
    cuts, odd = set(), []
    for comp in ul.components(laid, seams):
        pen = point_pen(comp, front) if by_point and comp[0][by_point[0]] in by_point[1] else line_pen(comp, front)
        c, o = ul.disc_cuts(comp, seams | cuts, path_cost(co, pen))
        cuts |= c
        odd += o
    return cuts, odd


def cut_x_mm(co, edges):
    pts = [co[v.index] for e in edges for v in e.verts]
    return [round(min(p.x for p in pts) * 1000, 1), round(max(p.x for p in pts) * 1000, 1)] if pts else None


# ----------------------------------------------------------------------------------- per piece
def upper_layout(bm, laid, co, tag):
    groups = {f.index: "lining" if f[tag] == REGIONS["facing"] else "patent" for f in laid}
    seams = group_seams(laid, groups, tag, joined=[(REGIONS["upper"], REGIONS["collar"])])
    n_rim = len(seams)
    cut, odd = cut_each(laid, seams, co, by_point=(tag, {REGIONS["facing"]}))
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(rim_edges=n_rim, back_cut_edges=len(cut),
                                                                  back_cut_x_mm=cut_x_mm(co, cut), not_discs=len(odd),
                                                                  straight=[REGIONS["facing"]])


def sole_layout(bm, laid, co, tag):
    """The sweep's side first, station by station (SOLE_BANDS per station), then the footbed and the underside caps, then
    the block heel (shoelib.build_heel, as create_sock_hop_shoes.py calls it: its side rings, its top cap, the top-lift's fan)."""
    spans = len(SOLE_BANDS)
    ring = sum(1 for f in laid if f[tag] == REGIONS["welt"]) // SOLE_BANDS.count("welt")
    for j in range(ring):
        for k in range(spans):
            assert laid[j * spans + k][tag] == REGIONS[SOLE_BANDS[k]], "sole face order changed"
    side = ring * spans
    groups = {}
    heel_faces = []
    for i, f in enumerate(laid):
        t = f[tag]
        if i < side:
            groups[f.index] = "sole"
        elif t == REGIONS["footbed"]:
            groups[f.index] = "hidden"
        elif t == REGIONS["outsole"]:
            groups[f.index] = "tread"
        elif t == REGIONS["heel"]:
            heel_faces.append(f)
            groups[f.index] = "hidden" if f.normal.z > 0.5 else "sole"         # its top cap, pressed under the sole
        elif t == REGIONS["toplift"]:
            heel_faces.append(f)
            groups[f.index] = "sole" if abs(f.normal.z) < 0.5 else "tread"    # the top-lift's side band, its tread
        else:
            raise AssertionError(f"sole face {i}: region {t}")
    seams = group_seams(laid, groups, tag, joined=[(REGIONS["welt"], REGIONS["sidewall"])])

    def column(j):                               # one station column across all spans, between stations j-1 and j
        out = []
        for k in range(spans):
            a, b = laid[((j - 1) % ring) * spans + k], laid[j * spans + k]
            shared = set(a.edges) & set(b.edges)
            assert len(shared) == 1, f"sole stations {j - 1}, {j} span {k}: {len(shared)} shared edges"
            out.append(shared.pop())
        return out
    mid_y = [sum((v.co for v in column(j)[4].verts), Vector()).y / 2 for j in range(ring)]
    j_heel = min(range(ring), key=lambda j: mid_y[j])
    j_toe = max(range(ring), key=lambda j: mid_y[j])
    for j in (j_heel, j_toe):
        seams |= set(column(j))
    sole_faces = [f for f in laid if f not in set(heel_faces)]
    cut_s, odd_s = cut_each(sole_faces, seams, co)
    seams |= cut_s
    cut_h, odd_h = cut_each(heel_faces, seams, co, front=True)
    seams |= cut_h
    odd = odd_s + odd_h
    return groups, seams, {f for comp in odd for f in comp}, dict(
        ring_stations=ring, side_faces=side, heel_station=j_heel, toe_station=j_toe, heel_y_mm=round(mid_y[j_heel] * 1000, 1),
        toe_y_mm=round(mid_y[j_toe] * 1000, 1), sole_extra_cuts=len(cut_s), heel_breast_cut_edges=len(cut_h),
        heel_breast_cut_x_mm=cut_x_mm(co, cut_h), not_discs=len(odd))


def strap_layout(bm, laid, co, tag):
    groups = {f.index: "patent" for f in laid}
    return groups, set(), set(), dict(components=len(ul.components(laid, set())), straight=[REGIONS["strap"]])


def buckle_layout(bm, laid, co, tag):
    return {f.index: "metal" for f in laid}, set(), set(laid), {}


def sock_layout(bm, laid, co, tag):
    groups = {f.index: "lace" if f[tag] == REGIONS["lace"] else "knit" for f in laid}
    seams = group_seams(laid, groups, tag)
    cut, odd = cut_each(laid, seams, co)
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(back_cut_edges=len(cut), back_cut_x_mm=cut_x_mm(co, cut),
                                                                  not_discs=len(odd),
                                                                  straight=[REGIONS["cuff"], REGIONS["lace"]])


LAYOUT = {"SH_ShoeUpper": upper_layout, "SH_ShoeSole": sole_layout, "SH_ShoeStrap": strap_layout,
          "SH_ShoeBuckle": buckle_layout, "SH_Sock": sock_layout}


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert coll == set(PIECES) | {SKIN}, f"piece list and collection differ: {sorted(coll ^ (set(PIECES) | {SKIN}))}"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

SPEC = {o.name: split_spec(o) for o in objs}
LAID = {o.name: list(range(SPEC[o.name])) for o in objs}
FACE_GROUP, INFO = {}, {}

if "--check" in ARGS:                            # the gate on the saved UVs, nothing laid out (uv-layout.md: re-gate)
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes["SH_UVGroup"].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in LAID[o.name]}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda n: n[3:])
    print("OUT check", json.dumps({k: v for k, v in report.items() if k != "pieces"}))
    if "report" in OPT:
        Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    sys.exit(0)

for o in objs:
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
    tag = bm.faces.layers.int.get("SH_Region")
    laid = [bm.faces[i] for i in LAID[o.name]]
    laid_set = set(laid)
    co = {v.index: v.co.copy() for v in bm.verts}
    for e in bm.edges:
        e.seam = False
    groups, seams, smart, li = LAYOUT[o.name](bm, laid, co, tag)
    straight_tags = set(li.pop("straight", ()))
    info.update(li)
    for e in seams:
        e.seam = True
    info["seam_edges"] = len(seams)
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
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), margin_method="FRACTION", island_margin=0.0,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)

    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    tag = bm.faces.layers.int.get("SH_Region")
    laid = [bm.faces[i] for i in LAID[o.name]]
    isl = ul.islands(bm, laid, uvl)
    for method in ("ANGLE_BASED", "SMART"):     # islands the unwrap folded over themselves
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
        tag = bm.faces.layers.int.get("SH_Region")
        laid = [bm.faces[i] for i in LAID[o.name]]
        isl = ul.islands(bm, laid, uvl)
        info[f"reunwrapped_{method.lower()}"] = len(folded)
    straightened = []                            # grids laid as rectangles: the facing, the strap, the cuff, the ruffle
    for faces in isl:
        if faces[0][tag] in straight_tags and len(faces) >= 8 and all(len(f.verts) == 4 for f in faces):
            try:
                fit = "longest" if faces[0][tag] == REGIONS["lace"] else "mean"     # the ruffle: lace gathered at its top
                straightened.append(dict(region=faces[0][tag], **ul.straighten(faces, uvl, spread=True, fit=fit)))
            except AssertionError:
                straightened.append(dict(not_a_grid=len(faces), region=faces[0][tag]))
    if straightened:
        info["straightened"] = straightened
    if o.name in GRAIN:
        info["oriented"] = ul.orient_islands(isl, uvl)
    ul.scale_islands(isl, uvl, groups, DENSITY)
    uneven = []                                 # islands with faces off 0.6-1.6 of their own density: how much, where
    for faces in isl:
        a3, auv = sum(f.calc_area() for f in faces), sum(ul.uv_area(f, uvl) for f in faces)
        if a3 <= 0 or auv <= 0:
            continue
        d = math.sqrt(auv / a3)
        rs = [(math.sqrt(ul.uv_area(f, uvl) / f.calc_area()) / d, f) for f in faces if f.calc_area() > 1e-12]
        if not any(r > 1.6 or r < 0.6 for r, _ in rs):
            continue
        off = [f for r, f in rs if r > 1.25 or r < 0.8]
        c = sum((f.calc_center_median() for f in off), Vector()) / max(1, len(off)) * 1000
        uneven.append(dict(faces=len(faces), group=groups[faces[0].index], min=round(min(r for r, _ in rs), 2),
                           max=round(max(r for r, _ in rs), 2),
                           area_share_off_0_8_to_1_25=round(sum(f.calc_area() for f in off) / a3, 3),
                           off_faces_centre_mm=[round(x) for x in c]))
    if uneven:
        info["uneven_islands"] = uneven
    for f in laid:                              # pinned islands keep their angle in the pack
        for lp in f.loops:
            lp[uvl].pin_uv = o.name in GRAIN
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    info["islands"] = len(isl)
    info["smart_faces"] = len(smart_idx)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: laid out {len(LAID[o.name])} faces, {len(isl)} islands", info)

# pack every laid-out island of the item into one square; the sock's islands may not rotate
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
bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True, merge_overlap=False,
                        margin_method="FRACTION", margin=MARGIN_PX / SIZE, pin=True, pin_method="ROTATION",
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

# flipped export triangles, then the mirrored halves and the group attribute
for o in objs:
    moved, left = ul.unflip(o, SPEC[o.name], both_diagonals=True)
    if moved or left:
        INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    fb, rg = ul.mirror_uvs(o, SPEC[o.name], FACE_GROUP[o.name])
    INFO[o.name]["right_interpolated_faces"] = fb
    me = o.data
    attr = me.attributes.get("SH_UVGroup") or me.attributes.new("SH_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name].get(i) or rg[i]) for i in range(len(me.polygons))])

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[3:])
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, info)
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT report written", REPORT)
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
