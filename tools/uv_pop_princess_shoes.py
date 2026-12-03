"""Pop Princess Outfit, stage 5: UVs for the camp shoes item's one texture set (HUM_F, projects/pop-princess-shoes).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/uv_pop_princess_shoes.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
      [--size=2048] [--badge-scale=3.1]
  python tools/uv_pop_princess_shoes.py --draw <layout.json> <out.png>

Both feet share the atlas, as vanilla HUM_F footwear and the Aerobics, Sock Hop and Dorothy shoes do: each piece lays out
its left half (faces 0..nl-1: the create scripts build left first and meshlib.pair mirrors) and the right half copies
those UVs face for face (uvlib.mirror_uvs). 2048 [mine: the Aerobics shoes and warmers' size, 4,074 texels/m].

Seams, as a canvas high-top and a knit tube are made (references/uv-layout.md; tools/uv_sock_hop_shoes.py and
tools/uv_aerobics_footwear.py, both passed in game):
- upper: the canvas, the padded collar and the eyestays apart, as they are sewn; each cut at the centre back, where a
  high-top's quarters are sewn.
- sole: the whole swept wall (its inside face, the lip, the foxing and the outsole's edge: one moulding) apart from the
  tread and the insole; the side cut at the back of the heel and the tip of the toe along one station column of the
  sweep (two half rings, as every sole before).
- eyelets: each one island, unwrapped (metal).
- laces: each closed segment opened along its side toward the upper, into one strip (the Aerobics laces).
- warmer: the knit tube's seam down one grid column at the back of the leg; the turned-in linings at the top and the
  hem apart from the outside just inside each fold (faces turned toward the leg, grown from the open edges), so the
  rolled edge stays whole (the Aerobics warmers).

The maker's badge (the user: faint, on the side of the shoe; drawn at stage 6): a patch of the canvas on each shoe's
outer side, BADGE's window [mine: the middle of the canvas clear of the warmer, the laces and the foxing, measured
2026-12-02], scaled up --badge-scale times and moved apart before the pack. The right shoe's patch is its own unit (a
copy of the left's shape, placed by the pack), so a badge reads the right way round on both; the texture stage draws it
on one shoe or both. Recorded in the report ("badge").

Relative texel density per group [mine]: canvas, rubber, laces, the warmer's knit and its turned-in linings 1.0; the
tread 0.4 (the Sock Hop shoes'); the eyelets 0.6 (Dorothy's metal); the insole 0.1. The warmer's islands keep the knit's
vertical up the map.

Nothing but the insole is laid out as hidden. The Aerobics footwear put the canvas under its warmers and their linings
at 0.3; on this baggy warmer, measured 2026-12-02 with rays toward cameras level with the feet to 45 deg above, every
piece deformed by its weights in the game's walk, run, sprint, sneak and sneak-walk loops (feet and shins masked): the
canvas unseen at rest shows in the run and sprint (up to 100 of 181 cm2: the warmer follows the shin, the shoe the
foot), the cuff's inside shows from above at rest (123 of 127 cm2) and the hem's inside from level (31 of 89 cm2). The
insole showed nowhere; the sole wall's inside showed near its lip (27 cm2), so it went with the wall. Lifting those to
full density cost 15% of the texels per metre (3,015 to 2,563; the pack's fill fell from 70% to 57% as well).

The face attribute PP_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only the UV map,
seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["canvas", "rubber", "tread", "metal", "laces", "knit", "lining", "inner", "badge"]
GROUP_COLOURS = {"canvas": (230, 230, 220), "rubber": (120, 160, 200), "tread": (70, 100, 140), "metal": (220, 180, 80),
                 "laces": (240, 210, 60), "knit": (226, 72, 140), "lining": (150, 40, 100), "inner": (90, 70, 60),
                 "badge": (250, 120, 40)}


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
from mathutils.bvhtree import BVHTree  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE = int(OPT.get("size", 2048))
MARGIN_PX = 8 * SIZE // 2048                   # the Aerobics footwear's 8 px at 2048
BADGE_SCALE = float(OPT.get("badge-scale", 3.1))   # [mine: about 8 texels a mm on canvas near 2.6, the Sock Hop badge's 8]
DENSITY = dict(canvas=1.0, rubber=1.0, tread=0.4, metal=0.6, laces=1.0, knit=1.0, lining=1.0, inner=0.1,
               badge=BADGE_SCALE)              # [mine]
PACK_METHODS = ("ANY", "CARDINAL", "AXIS_ALIGNED")   # Blender's pack_islands rotate_method values tried
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
Z_BIN = 0.002
INWARD = -0.5                                  # a warmer lining face's normal . the outward radial below this (Aerobics)
CUFF_BAND = (0.44, 0.46)                       # the warmer's smooth top band, where its back centre is read [measured]
BADGE = dict(y=0.025, z=0.060, w=0.040, h=0.025)   # the window on the left shoe's outer side, m [mine, see above]
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage5-shoes-uv.json"))
REGIONS = dict(upper=80, collar=81, midsole=82, outsole=83, footbed=84, inside=85, eyestay=86, eyelet=87, lace=88,
               knit=89, lining=90)             # create_pop_princess_hightops.py, create_pop_princess_warmers.py
SOLE_BANDS = ["footbed"] + ["inside"] * 4 + ["midsole"] * 15 + ["outsole"] * 5   # create_pop_princess_hightops.BANDS
SOLE_REF_SPAN = 14                             # its build_sole ref_span: a span on the wall
UPPER, SOLE, EYELETS, LACES, WARMER = "PP_ShoeUpper", "PP_ShoeSole", "PP_ShoeEyelets", "PP_ShoeLaces", "PP_Warmer"
PIECES = [UPPER, SOLE, EYELETS, LACES, WARMER]
COLL = "PP_ShoesItem"
GRAIN = {WARMER}


def _tree(name):
    o = bpy.data.objects[name]
    return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])


# ----------------------------------------------------------------------------------- per piece
def upper_layout(bm, laid, co, tag):
    """The canvas, its padded collar and the eyestays, each its own island (sewn on as separate panels); each cut at the
    centre back. All of it at the canvas's density: see the module's note on why nothing here is 'hidden'."""
    assert all(f[tag] in (REGIONS["upper"], REGIONS["collar"], REGIONS["eyestay"]) for f in laid), "upper: a new region"
    groups = {f.index: "canvas" for f in laid}
    seams = ul.group_seams(laid, groups, tag)
    n_region = len(seams)
    cut, odd = ul.cut_each(laid, seams, co, weight=SEAM_PEN, z_bin=Z_BIN)
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(
        region_seam_edges=n_region, back_cut_edges=len(cut), back_cut_x_mm=ul.cut_x_mm(co, cut), not_discs=len(odd))


def sole_layout(bm, laid, co, tag):
    """build_sole writes the swept side first, station by station (SOLE_BANDS per station), then the footbed and the
    underside caps. uvlib.sole_ring_cuts counts stations by the first band's region, which the footbed cap also uses
    here; the midsole's 15 spans count them instead."""
    codes = [REGIONS[b] for b in SOLE_BANDS]
    spans = len(codes)
    ring = sum(1 for f in laid if f[tag] == REGIONS["midsole"]) // SOLE_BANDS.count("midsole")
    for j in range(ring):
        for k in range(spans):
            assert laid[j * spans + k][tag] == codes[k], "sole face order changed"
    side = ring * spans

    def column(j):
        out = []
        for k in range(spans):
            a, b = laid[((j - 1) % ring) * spans + k], laid[j * spans + k]
            shared = set(a.edges) & set(b.edges)
            assert len(shared) == 1, f"sole stations {j - 1}, {j} span {k}: {len(shared)} shared edges"
            out.append(shared.pop())
        return out
    mid_y = [sum((v.co for v in column(j)[SOLE_REF_SPAN].verts), Vector()).y / 2 for j in range(ring)]
    j_heel = min(range(ring), key=lambda j: mid_y[j])
    j_toe = max(range(ring), key=lambda j: mid_y[j])
    groups = {}
    for i, f in enumerate(laid):
        t = f[tag]
        if i < side:                             # the whole swept wall, inside face and lip too: one moulding
            groups[f.index] = "rubber"
        elif t == REGIONS["footbed"]:
            groups[f.index] = "inner"
        elif t == REGIONS["outsole"]:
            groups[f.index] = "tread"
        else:
            raise AssertionError(f"sole cap face {i}: region {t}")
    seams = ul.group_seams(laid, groups, tag, joined=[(REGIONS["midsole"], REGIONS["outsole"]),
                                                     (REGIONS["footbed"], REGIONS["inside"]),
                                                     (REGIONS["inside"], REGIONS["midsole"])])
    seams |= set(column(j_heel)) | set(column(j_toe))
    cut, odd = ul.cut_each(laid, seams, co, weight=SEAM_PEN, z_bin=Z_BIN)
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(
        ring_stations=ring, side_faces=side, heel_station=j_heel, toe_station=j_toe,
        heel_y_mm=round(mid_y[j_heel] * 1000, 1), toe_y_mm=round(mid_y[j_toe] * 1000, 1), extra_cuts=len(cut),
        not_discs=len(odd))


def eyelets_layout(bm, laid, co, tag):
    groups = {f.index: "metal" for f in laid}
    cut, odd = ul.disc_cuts(laid, set(), ul.seam_cost(co, lambda p: 0.0, SEAM_PEN))
    return groups, cut, {f for comp in odd for f in comp}, dict(extra_cuts=len(cut), not_discs=len(odd))


def laces_layout(bm, laid, co, tag):
    groups = {f.index: "laces" for f in laid}
    tree = _tree(UPPER)
    pen = lambda p: min(1.0, tree.find_nearest(p)[3] / 0.003)    # noqa: E731  the side toward the upper
    cut, odd = ul.disc_cuts(laid, set(), ul.seam_cost(co, pen, SEAM_PEN))
    return groups, cut, {f for comp in odd for f in comp}, dict(cut_edges=len(cut), not_discs=len(odd))


def warmer_layout(bm, laid, co, tag):
    """tools/uv_aerobics_footwear.warmer_layout, for this warmer's regions and its top band's height."""
    laid_set = set(laid)
    bins = defaultdict(list)
    for f in laid:
        for v in f.verts:
            bins[int(math.floor(v.co.z / 0.005))].append(v.co)
    axis = {k: (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps)) for k, ps in bins.items()}

    keys = sorted(axis)

    def radial(p):                               # a tall face's centre can fall in a bin with no vertex: the nearest
        k = int(math.floor(p.z / 0.005))
        ax, ay = axis[k] if k in axis else axis[min(keys, key=lambda j: abs(j - k))]
        return Vector((p.x - ax, p.y - ay, 0.0)).normalized()

    def inward(f):
        return f.normal.dot(radial(f.calc_center_median())) < INWARD

    bnd = [e for f in laid for e in f.edges if e.is_boundary]
    loops = ul.cut_topology(laid, set())[1]
    assert len(loops) == 2, f"warmer: {len(loops)} open edges, expected the two linings'"
    zmean = [sum(co[i].z for i in lp) / len(lp) for lp in loops]
    bottom, top = (loops[0], loops[1]) if zmean[0] < zmean[1] else (loops[1], loops[0])
    lining, info = set(), {}
    for name, lp in (("top", top), ("bottom", bottom)):
        seeds = [f for e in bnd if all(v.index in lp for v in e.verts) for f in e.link_faces if f in laid_set]
        grown, stack = set(), [f for f in seeds if inward(f)]
        while stack:
            f = stack.pop()
            if f in grown:
                continue
            grown.add(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in laid_set and g not in grown and inward(g):
                        stack.append(g)
        zs = [f.calc_center_median().z for f in grown]
        info[f"lining_{name}"] = dict(faces=len(grown), z=[round(min(zs), 4), round(max(zs), 4)] if zs else None,
                                      area_cm2=round(sum(f.calc_area() for f in grown) * 1e4, 1))
        lining |= grown
    outside = ul.components([f for f in laid if f not in lining], set())
    pockets = [c for c in outside if c is not max(outside, key=len)]
    lining |= {f for c in pockets for f in c}
    info["lining_pockets"] = [len(c) for c in pockets]
    info["lining_region_faces"] = sum(1 for f in laid if f[tag] == REGIONS["lining"])
    groups = {f.index: "lining" if f in lining else "knit" for f in laid}
    seams = ul.group_seams(laid, groups, tag, joined=[(REGIONS["knit"], REGIONS["lining"])])

    by_index = {v.index: v for f in laid for v in f.verts}

    def walk(i):
        v = by_index[i]
        first = [e for e in v.link_edges if not e.is_boundary and any(g in laid_set for g in e.link_faces)]
        assert len(first) == 1, f"warmer: an open edge vertex has {len(first)} inner edges"
        e, path = first[0], []
        while True:
            path.append(e)
            v = e.other_vert(v)
            if v.index in top:
                return path
            assert len(v.link_edges) == 4, f"warmer: valence {len(v.link_edges)} on a column"
            fe = set(e.link_faces)
            nxt = [x for x in v.link_edges if x is not e and not (set(x.link_faces) & fe)]
            assert len(nxt) == 1, "warmer: a column left the grid"
            e = nxt[0]
            assert len(path) < 2000

    cuff = [v.co for f in laid for v in f.verts if CUFF_BAND[0] < v.co.z < CUFF_BAND[1]]
    cx = (min(p.x for p in cuff) + max(p.x for p in cuff)) / 2
    cy = (min(p.y for p in cuff) + max(p.y for p in cuff)) / 2

    def off_centre(path):
        mid = [co[x.index] for e in path for x in e.verts if CUFF_BAND[0] < co[x.index].z < CUFF_BAND[1]]
        outer = [p for p in mid if p.y < cy]
        return min(abs(p.x - cx) for p in (outer or mid))
    y_min = min(co[i].y for i in bottom)
    cands = [i for i in bottom if co[i].y < y_min + 0.03]
    best = min(cands, key=lambda i: off_centre(walk(i)))
    path = walk(best)
    seams |= set(path)
    pts = [co[x.index] for e in path for x in e.verts]
    info["back_column"] = dict(edges=len(path), candidates=len(cands),
                               x_mm=[round(min(p.x for p in pts) * 1000, 1), round(max(p.x for p in pts) * 1000, 1)],
                               cuff_centre_x_mm=round(cx * 1000, 1), off_centre_at_cuff_mm=round(off_centre(path) * 1000, 1),
                               z=[round(min(p.z for p in pts), 4), round(max(p.z for p in pts), 4)])
    cut, odd = ul.disc_cuts(laid, seams, ul.seam_cost(co, lambda p: 0.0, SEAM_PEN))
    seams |= cut
    info.update(extra_cuts=len(cut), not_discs=len(odd))
    return groups, seams, {f for comp in odd for f in comp}, info


LAYOUT = {UPPER: upper_layout, SOLE: sole_layout, EYELETS: eyelets_layout, LACES: laces_layout, WARMER: warmer_layout}


def poly_uv_area(uv, p):
    li = list(p.loop_indices)
    return abs(sum(uv[a].uv.cross(uv[b].uv) for a, b in zip(li, li[1:] + li[:1]))) / 2


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collection differ: {sorted(coll ^ set(PIECES))}"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

SPEC = {o.name: ul.split_spec(o) for o in objs}
LAID = {o.name: list(range(SPEC[o.name])) for o in objs}
INFO = {o.name: {"split": SPEC[o.name]} for o in objs}
FACE_GROUP, INFO = ul.lay_out(objs, LAID, LAYOUT, "PP_Region", DENSITY, grain=GRAIN, info=INFO)

# ---- the badge patches: scaled up in place on the left shoe; the right twins copy them and pack as one unit
up = bpy.data.objects[UPPER]
me, nl = up.data, SPEC[UPPER]
uv = me.uv_layers.active.data
reg = me.attributes["PP_Region"].data
xs = [p.center.x for p in me.polygons[:nl]]
xc = (min(xs) + max(xs)) / 2
patch = [p.index for p in me.polygons[:nl]
         if reg[p.index].value == REGIONS["upper"] and FACE_GROUP[UPPER][p.index] == "canvas" and p.center.x > xc
         and p.normal.x > 0.5 and abs(p.center.y - BADGE["y"]) <= BADGE["w"] / 2 and abs(p.center.z - BADGE["z"]) <= BADGE["h"] / 2]
assert patch, "no canvas faces in the badge's window"
loops = [li for f in patch for li in me.polygons[f].loop_indices]
at = {}
for li in loops:
    at.setdefault(me.loops[li].vertex_index, uv[li].uv.copy())
assert all((uv[li].uv - at[me.loops[li].vertex_index]).length < 1e-6 for li in loops), "the patch isn't one piece of an island"
c = sum(at.values(), Vector((0.0, 0.0))) / len(at)
for li in loops:
    uv[li].uv = (uv[li].uv - c) * BADGE_SCALE + c
for f in patch:
    FACE_GROUP[UPPER][f] = "badge"
ul.mirror_uvs(up, nl, FACE_GROUP[UPPER])           # the right twins take the patch's shape (all of it is redone below)
right_patch = [nl + f for f in patch]
ys = [me.polygons[f].center.y for f in patch]
zs = [me.polygons[f].center.z for f in patch]

for o in objs:
    o.select_set(False)
def uv_state():
    out = {}
    for o in objs:
        a = [0.0] * (2 * len(o.data.loops))
        o.data.uv_layers.active.data.foreach_get("uv", a)
        out[o.name] = a
    return out


def set_uv_state(st):
    for o in objs:
        o.data.uv_layers.active.data.foreach_set("uv", st[o.name])


# Blender's pack of these outlines left an eighth of the map empty with free turns (fill 56%, 2026-12-02): try each way
# of turning the islands and keep the one that packs them largest (the knit keeps its angle in every one).
before, tried = uv_state(), {}
for method in PACK_METHODS:
    set_uv_state(before)
    pk = ul.pack_outlines(objs, LAID, lambda o, fs: o.name in GRAIN, MARGIN_PX / SIZE, rotate_method=method,
                          units=lambda o: [right_patch] if o.name == UPPER else [])
    tried[method] = (pk, uv_state())
    print("OUT pack", method, round(pk["scale"], 4))
best = max(tried, key=lambda m: tried[m][0]["scale"])
pk = tried[best][0]
set_uv_state(tried[best][1])
INFO["pack"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in pk.items()}
INFO["pack"].update(rotate_method=best, tried={m: round(t[0]["scale"], 4) for m, t in tried.items()})
for o in objs:                                   # lay_out pinned the knit for Blender's pack; this pack reads its callback
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uvl_ = bm.loops.layers.uv.active
    for f in bm.faces:
        for lp in f.loops:
            lp[uvl_].pin_uv = False
    bm.to_mesh(o.data)
    bm.free()
uv = me.uv_layers.active.data                    # to_mesh reallocated the loop data
keep ={li: uv[li].uv.copy() for f in right_patch for li in me.polygons[f].loop_indices}
ul.mirror_item(objs, SPEC, FACE_GROUP, GROUPS, "PP_UVGroup", INFO)
for li, w in keep.items():                       # the right shoe's own patch, as the pack placed it
    uv[li].uv = w

# the badge's own gate: both patches clear of every left face and of each other
tris, fids = [], {}
rp_set = set(right_patch)
for o in objs:
    o.data.calc_loop_triangles()
    d = o.data.uv_layers.active.data
    n_ = SPEC[o.name]
    for t in o.data.loop_triangles:
        if t.polygon_index < n_ or (o.name == UPPER and t.polygon_index in rp_set):
            fid = fids.setdefault((o.name, t.polygon_index), len(fids))
            tris.append((fid, tuple(tuple(d[k].uv) for k in t.loops)))
covered, over, pairs = ul.overlap_raster(tris, SIZE)
by_fid = {v: k for k, v in fids.items()}
pairs = {(by_fid[a], by_fid[b]) for a, b in pairs}
a3 = sum(me.polygons[f].area for f in patch)
auv = sum(poly_uv_area(uv, me.polygons[f]) for f in patch)
auv_r = sum(poly_uv_area(uv, me.polygons[f]) for f in right_patch)
canvas = [f for f in range(nl) if FACE_GROUP[UPPER].get(f) == "canvas"]
canvas_tpm = math.sqrt(sum(poly_uv_area(uv, me.polygons[f]) for f in canvas) / sum(me.polygons[f].area for f in canvas)) * SIZE
BADGE_INFO = dict(left_faces=patch, right_faces=right_patch, scale=BADGE_SCALE,
                  texels_per_mm=round(math.sqrt(auv / a3) * SIZE / 1000, 2),
                  right_texels_per_mm=round(math.sqrt(auv_r / a3) * SIZE / 1000, 2),
                  canvas_texels_per_mm=round(canvas_tpm / 1000, 2), area_mm2=round(a3 * 1e6),
                  y_mm=[round(min(ys) * 1000, 1), round(max(ys) * 1000, 1)], z_mm=[round(min(zs) * 1000, 1), round(max(zs) * 1000, 1)],
                  overlap_cells_with_both=over, window=BADGE)
print("OUT badge", json.dumps({k: v for k, v in BADGE_INFO.items() if not k.endswith("faces")}),
      "faces", len(patch))
assert over == 0, f"the badge patches overlap other islands: {over} cells, {sorted(pairs)[:5]}"

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[3:])
report["pack"], report["badge"], report["uv_hash"] = INFO["pack"], BADGE_INFO, ul.uv_hash(objs)
print("OUT report", json.dumps({k: v for k, v in report.items() if k not in ("pieces", "badge")}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, json.dumps(info)[:1500])
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if "layout" in OPT:
    rp = set(right_patch)
    for f in right_patch:                        # the right patch, drawn with the left faces
        p = me.polygons[f]
        layout.append(dict(piece=UPPER[3:], face=f, group="badge", uv=[list(uv[li].uv) for li in p.loop_indices]))
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
