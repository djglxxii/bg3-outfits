"""Y2K, stage 5: UVs for the jeans-and-sneakers item's one 4096 texture set (plan §5.5, §16).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/uv_y2k_jeans.py
      -- [--save] [--check] [--badge] [--preview=<blend>] [--report=<json>] [--layout=<json>] [--margin=12] [--density=<group>:<d>,...]
  python tools/uv_y2k_jeans.py --draw <layout.json> <out.png>

Both legs and both shoes share the atlas: each piece lays out its left half (faces 0..nl-1: the create scripts build left
first and meshlib.pair mirrors) and the right half copies those UVs face for face (uvlib.mirror_uvs). The pieces with no
twin (fly, waistband tab, back loop, patch, button) are laid out whole. Bake detail from the left side only.

Seams, where the garment is sewn:
- jeans: the rise is the mirror edge at x = 0; the outseam runs down the grid column at the front pocket's end, through
  the hole under the cargo pocket, to the hem; the inseam down the inner leg's column from the crotch to the hem. The
  pocket bag is apart along the pocket's mouth and its side seam, the hem's turned-in inside along the rim.
- cargo pocket: panel and gusset apart, as cut. Flap: face, edges and underside apart already.
- waistband: outside, rim and lining apart. Belt loops: closed shells, slit on the side facing the shell.
- sneaker upper: tongue, collar and mesh apart (mesh cut at the centre back); the suede panel, one ring round the foot,
  cut on both sides where its toe piece meets the eyestay, and at the throat if still a ring; straps' undersides apart.
- sole: midsole, outsole, footbed and the hidden inside of its wall apart; the midsole's ring cut at heel and toe.
- laces: slit on the side facing the tongue.
Denim islands keep the garment's vertical up the map (orient_islands; only scaled and moved in the pack). The sneakers'
islands may turn. Nothing else on the mesh changes: UV map, seam flags and the face attribute Y2K_UVGroup.

--badge lays nothing out again: it moves one island, the rear badge's face, upright into BADGE_BOX at the badge's own density,
for the lettering (plan §19.2). Every other UV stays as it was packed. A full layout packs the badge at that density with the rest.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["denim", "bag", "hem_inside", "band_inside", "flap_inside", "patch", "metal", "suede", "white", "mesh", "tongue",
          "collar", "step", "under", "covered", "midsole", "outsole_side", "outsole", "footbed", "inside", "laces", "badge"]
GROUP_COLOURS = {"denim": (86, 116, 160), "bag": (50, 80, 130), "hem_inside": (40, 60, 90), "band_inside": (70, 70, 110),
                 "flap_inside": (60, 90, 110), "patch": (170, 110, 60), "metal": (120, 120, 140), "suede": (160, 130, 110),
                 "white": (235, 232, 225), "mesh": (200, 195, 180), "tongue": (185, 165, 150), "collar": (215, 190, 170),
                 "step": (220, 80, 80), "under": (120, 90, 80), "covered": (45, 45, 70), "midsole": (240, 225, 190), "outsole_side": (225, 190, 120), "outsole": (190, 170, 120),
                 "footbed": (90, 70, 60), "inside": (70, 60, 60), "laces": (240, 210, 60),
                 "badge": (205, 120, 50)}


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
SIZE, MARGIN_PX = 4096, int(OPT.get("margin", 12))           # plan §5.5; the margin is Dorothy's at 4096
# relative texel density: what the camera sees close at 1, hidden and turned-away faces lower [mine]
DENSITY = dict(denim=1.0, bag=1.0, hem_inside=0.6, band_inside=0.5, flap_inside=0.4, patch=1.2, metal=1.0, suede=1.2, white=1.2,
               mesh=0.85, tongue=0.85, collar=0.75, step=0.8, under=0.3, covered=0.25, midsole=1.0, outsole_side=0.9, outsole=0.45,
               footbed=0.15, inside=0.15, laces=1.0, badge=3.36)
DENSITY.update({k: float(v) for k, v in (p.split(":") for p in filter(None, OPT.get("density", "").split(",")))})
SMART_ANGLE = math.radians(66)
BADGE_FACES = 21                                             # Y2K_Patch's first faces, a 4 x 8 grid of vertices: its face; then its walls
BADGE_BOX = (1188, 3680, 728, 320)                           # px, from the bottom left: free room in the stage-5 pack, 24 px clear of its islands
THIN = 0.008                                                 # m: cloth strips narrower than this may turn in the pack [mine]
SEAM_PEN = 30                                                # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
TREAD_NZ = -0.6                                              # outsole faces pointing further down than this are tread [mine]
BEVEL_NZ = -0.97                                             # and one more ring of the bevel: a notch overhangs the tread there by 1 texel
SEAM_Y = 0.012                                               # the outseam's y at the front pocket's end (create_y2k_jeans.py)
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review/stage5-uv.json"))
ITEM, SHOES = "Y2K_JeansItem", "Y2K_Sneakers"
UNIQUE = {"Y2K_WaistTab", "Y2K_Fly", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button"}
R = dict(denim=10, bag=11, step=12, hem_inside=13, band=20, rim=21, band_inside=22, fly=23, tab=24, pocket=25, pocket_wall=26,
         cargo=27, cargo_wall=28, flap=29, flap_edge=30, flap_inside=31, loop=32, patch=33, rivet=34, button=35,
         toe=40, suede=41, sstep=42, stub=43, strap=44, under=45, tongue=46, mesh=47, lace=49, collar=2, midsole=3, outsole=4,
         footbed=5, inside=6)                                # the create scripts' region numbers
GROUP_OF = {R["denim"]: "denim", R["bag"]: "bag", R["step"]: "denim", R["hem_inside"]: "hem_inside", R["band"]: "denim", R["rim"]: "denim",
            R["band_inside"]: "band_inside", R["fly"]: "denim", R["tab"]: "denim", R["pocket"]: "denim", R["pocket_wall"]: "denim",
            R["cargo"]: "denim", R["cargo_wall"]: "denim", R["flap"]: "denim", R["flap_edge"]: "denim", R["flap_inside"]: "flap_inside",
            R["loop"]: "denim", R["patch"]: "patch", R["rivet"]: "metal", R["button"]: "metal", R["toe"]: "white", R["suede"]: "suede",
            R["sstep"]: "step", R["stub"]: "white", R["strap"]: "white", R["under"]: "under", R["tongue"]: "tongue", R["mesh"]: "mesh",
            R["lace"]: "laces", R["collar"]: "collar", R["midsole"]: "midsole", R["outsole"]: "outsole", R["footbed"]: "footbed",
            R["inside"]: "inside"}


def split_spec(o):
    """nl from the face order (left faces first, then their mirrors), or (0, 0) for a piece with no twin."""
    if o.name in UNIQUE:
        return (0, 0)
    P = o.data.polygons
    nl = len(P) // 2
    assert 2 * nl == len(P), f"{o.name}: odd face count"
    worst = 0.0
    for k in range(nl):
        assert len(P[k].vertices) == len(P[nl + k].vertices), f"{o.name}: faces {k} and {nl + k} differ"
        worst = max(worst, (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length)
    assert worst < 0.003, f"{o.name}: mirrored centres up to {worst * 1000:.1f} mm apart"
    return nl


def path_cost(co, pen):
    return lambda v, u: (co[v] - co[u]).length * (1 + SEAM_PEN * pen(co[u]))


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


def span(ps, k):
    return [round(min(p[k] for p in ps) * 1000, 1), round(max(p[k] for p in ps) * 1000, 1)]


# ----------------------------------------------------------------------------------- jeans
def walk_down(v, e, stop, faces):
    """Follow a grid column: at a four-way vertex the edge across, elsewhere the one most in line. Stops on a vertex in
    `stop` or when no face is left on the way."""
    path = [e]
    v = e.other_vert(v)
    while v not in stop:
        d = (v.co - e.other_vert(v).co).normalized()
        fe = set(e.link_faces)
        cand = [x for x in v.link_edges if x is not e and sum(1 for f in x.link_faces if f in faces) == 2]
        if len(v.link_edges) == 4:
            across = [x for x in cand if not (set(x.link_faces) & fe)]
            cand = across or cand
        assert cand, f"column ends at {tuple(round(c, 4) for c in v.co)}"
        n = max(cand, key=lambda x: (x.other_vert(v).co - v.co).normalized().dot(d))
        path.append(n)
        v, e = n.other_vert(v), n
        assert len(path) < 3000
    return path


def under_band(laid, tag):
    """The shell's faces under the waistband and its tab: covered outside (a ray along the normal meets one within 12 mm)
    with every neighbour covered too, so the cut stays under the band's edge. Returns (faces, distance from the cut to the
    nearest uncovered face's middle, [least, most] mm)."""
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(bpy.data.objects[n], dg, deform=False) for n in ("Y2K_Waistband", "Y2K_WaistTab")]
    hit, laid_set = set(), set(laid)
    for f in laid:
        c = f.calc_center_median()
        if f[tag] in (R["denim"], R["bag"]) and c.z > 1.05:
            if any(t.ray_cast(c + f.normal * 0.0002, f.normal, 0.012)[0] is not None for t in trees):
                hit.add(f)
    inside = {f for f in hit if all(g in hit or g not in laid_set for v in f.verts for g in v.link_faces)}
    edge = [v.co for f in inside for e in f.edges for g in e.link_faces if g in laid_set and g not in inside for v in e.verts]
    out = [f.calc_center_median() for f in laid if f not in hit and f.calc_center_median().z > 1.03]
    gaps = [min((p - q).length for q in out) * 1000 for p in edge]
    return inside, [round(min(gaps), 1), round(max(gaps), 1)] if gaps else None


def shell_layout(bm, laid, co, tag):
    groups = {f.index: GROUP_OF[f[tag]] for f in laid}
    under, gap = under_band(laid, tag)
    shell = set(laid_big(laid))
    main = [f for f in laid if f[tag] in (R["denim"], R["bag"]) and f in shell]
    fs = set(main)
    info = {}
    bag = {v for f in laid if f[tag] == R["bag"] for v in f.verts}
    info["under_band_faces"], info["under_band_cm2"] = len(under), round(sum(f.calc_area() for f in under) * 1e4, 1)
    info["seam_to_uncovered_mm"] = gap
    rim = {v for f in laid if f[tag] == R["hem_inside"] for v in f.verts if any(g in fs for g in v.link_faces)}
    loops = [[bm.verts[i] for i in lp] for lp in ul.cut_topology(laid_big(laid), set())[1]]
    hole = set(min((lp for lp in loops if all(0.5 < v.co.z < 0.8 for v in lp)), key=len))

    def down_edges(v):
        return [x for x in v.link_edges if x.other_vert(v).co.z < v.co.z and sum(1 for f in x.link_faces if f in fs) == 2]

    # the outseam: from the pocket mouth's end down its column to the hole under the cargo pocket, and up it to the waist.
    # create_y2k_jeans.py tagged the bag's faces up to a line of its own chart, which crosses the columns in 13 mm steps;
    # the bag's faces behind the column go to the back panel instead.
    low = [v for v in bag if down_edges(v)]
    start = min(low, key=lambda v: (abs(v.co.y - SEAM_Y) > 0.02, v.co.z))
    e = max(down_edges(start), key=lambda x: (start.co - x.other_vert(start).co).normalized().z)
    upper = walk_down(start, e, hole | rim, fs)
    up_e = max((x for x in start.link_edges if sum(1 for f in x.link_faces if f in fs) == 2),
               key=lambda x: (x.other_vert(start).co - start.co).normalized().z)
    waist = {v for f in main for v in f.verts if any(len(x.link_faces) == 1 for x in v.link_edges) and v.co.z > 1.09}
    above = walk_down(start, up_e, waist, fs)
    wall = set(above)
    mouth_open = {x for f in main for x in f.edges if len(x.link_faces) == 1 and 1.005 < x.verts[0].co.z < 1.085}
    front = []
    for comp in ul.components([f for f in main if f[tag] == R["bag"]], wall):
        if any(x in mouth_open for f in comp for x in f.edges):
            front += comp
    back = [f for f in main if f[tag] == R["bag"] and f not in set(front)]
    for f in back:
        groups[f.index] = "denim"
    for f in under:
        groups[f.index] = "covered"
    seams = group_seams(laid, groups, tag, joined=[(R["denim"], R["bag"])])
    for x in above:                                          # the column goes on under the band, dividing the strip there too
        if groups[x.link_faces[0].index] != "covered" or groups[x.link_faces[1].index] != "covered":
            seams.add(x)
    info["bag"] = dict(faces=len(front), to_back_panel=len(back), column_y=span([v.co for x in above for v in x.verts], 1))
    seams |= set(upper)
    pts = [v.co for x in upper for v in x.verts]
    info["outseam_upper"] = dict(edges=len(upper), start=[round(c, 4) for c in start.co], x=span(pts, 0), y=span(pts, 1), z=span(pts, 2))
    top_hit = min((v for x in upper for v in x.verts), key=lambda v: v.co.z)
    # and on from the hole's lower edge, at the same place round the leg
    floor_ = [v for v in hole if down_edges(v) and v.co.z < 0.62]
    s2 = min(floor_, key=lambda v: abs(v.co.y - top_hit.co.y))
    e = max(down_edges(s2), key=lambda x: (s2.co - x.other_vert(s2).co).normalized().z)
    lower = walk_down(s2, e, rim, fs)
    seams |= set(lower)
    pts = [v.co for x in lower for v in x.verts]
    info["outseam_lower"] = dict(edges=len(lower), start=[round(c, 4) for c in s2.co], x=span(pts, 0), y=span(pts, 1), z=span(pts, 2))
    # the inseam: from the crotch point (the rise's lowest vertex) down the inner column
    rise = [v for f in main for v in f.verts if abs(v.co.x) < 1e-5]
    crotch = min(rise, key=lambda v: v.co.z)
    e = max((x for x in crotch.link_edges if sum(1 for f in x.link_faces if f in fs) == 2),
            key=lambda x: (crotch.co - x.other_vert(crotch).co).normalized().z)
    inner = walk_down(crotch, e, rim, fs)
    seams |= set(inner)
    pts = [v.co for x in inner for v in x.verts]
    info["inseam"] = dict(edges=len(inner), start=[round(c, 4) for c in crotch.co], x=span(pts, 0), y=span(pts, 1), z=span(pts, 2))
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, lambda p: min(1.0, abs(p.y) / 0.05)))
    seams |= cut
    info.update(extra_cuts=len(cut), not_discs=len(odd), panels=sorted((len(c) for c in ul.components(laid, seams)), reverse=True)[:6])
    return groups, seams, {f for comp in odd for f in comp}, info


def laid_big(laid):
    return max(ul.components(laid, set()), key=len)


def by_region(joined=(), pen=None, cut_info=True):
    """Group and cut by region; open what still isn't a disc along pen's cheapest path."""
    def layout(bm, laid, co, tag):
        groups = {f.index: GROUP_OF[f[tag]] for f in laid}
        seams = group_seams(laid, groups, tag, joined)
        cost = path_cost(co, pen(laid, co) if pen else (lambda p: 0.0))
        cut, odd = ul.disc_cuts(laid, seams, cost)
        seams |= cut
        return groups, seams, {f for comp in odd for f in comp}, dict(extra_cuts=len(cut), not_discs=len(odd))
    return layout


def badge_layout(bm, laid, co, tag):
    """The rear badge: its face apart from its walls, at its own density (lettering)."""
    groups, seams, odd, info = by_region()(bm, laid, co, tag)
    groups = {i: "badge" if i < BADGE_FACES else g for i, g in groups.items()}
    return groups, seams | group_seams(laid, groups, tag), odd, info


def move_badge(o):
    """The badge's face upright (its middle row level, its top up) and centred in BADGE_BOX, at DENSITY's density. Only turned,
    scaled and moved: its shape in the map stays the unwrap's."""
    me, uvs = o.data, o.data.uv_layers.active.data
    loops = [l for f in range(BADGE_FACES) for l in me.polygons[f].loop_indices]
    at = {}
    for l in loops:
        at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
    assert sorted(at) == list(range(32)) and all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "not one island"
    inner, outer = (sum((at[r * 8 + c] for r in (1, 2)), Vector((0, 0))) / 2 for c in (0, 7))          # read from the inner end outwards
    turn = math.atan2(inner.y - outer.y, inner.x - outer.x)                          # the mirror-handed workbench: read towards -u
    a3 = sum(me.polygons[f].area for f in range(BADGE_FACES))
    auv = sum(abs(ul_area([uvs[l].uv for l in me.polygons[f].loop_indices])) for f in range(BADGE_FACES))
    k = DENSITY["badge"] * DENIM_PX_PER_M / SIZE / math.sqrt(auv / a3)
    cs, sn = math.cos(-turn) * k, math.sin(-turn) * k
    new = {v: Vector((cs * w.x - sn * w.y, sn * w.x + cs * w.y)) for v, w in at.items()}
    lo = Vector([min(w[j] for w in new.values()) for j in (0, 1)])
    hi = Vector([max(w[j] for w in new.values()) for j in (0, 1)])
    x, y, w_, h_ = (b / SIZE for b in BADGE_BOX)
    size = (hi - lo) * SIZE
    assert size.x <= BADGE_BOX[2] - 24 and size.y <= BADGE_BOX[3] - 24, f"badge {size} px doesn't fit {BADGE_BOX}"
    move = Vector((x + w_ / 2, y + h_ / 2)) - (lo + hi) / 2
    for l in loops:
        uvs[l].uv = new[me.loops[l].vertex_index] + move
    up = sum((new[24 + c] - new[c] for c in range(8)), Vector((0, 0))) / 8
    assert up.y > 0 and abs(up.x) < 0.2 * up.y, f"badge not upright: {up}"
    attr = me.attributes["Y2K_UVGroup"]
    vals = [0] * len(me.polygons)
    attr.data.foreach_get("value", vals)
    attr.data.foreach_set("value", [GROUPS.index("badge") if i < BADGE_FACES else v for i, v in enumerate(vals)])
    return dict(px=[round(q, 1) for q in size], turned_deg=round(math.degrees(-turn), 2), scaled=round(k, 3),
                px_per_mm=round(DENSITY["badge"] * DENIM_PX_PER_M / 1000, 2))


def ul_area(ps):
    return 0.5 * sum(a.x * b.y - b.x * a.y for a, b in zip(ps, ps[1:] + ps[:1]))


def near(name, scale=0.003):
    """A path's penalty: how far it is from another piece (the side that faces it)."""
    def pen(laid, co):
        tree = BVHTree.FromObject(bpy.data.objects[name], bpy.context.evaluated_depsgraph_get(), deform=False)
        return lambda p: min(1.0, tree.find_nearest(p)[3] / scale)
    return pen


# ----------------------------------------------------------------------------------- sneakers
def back_pen(co, faces, z_bin=0.002):
    """Penalty for leaving the centre back: |x - x of the rearmost vertex at that height| over 5 mm."""
    bins = defaultdict(list)
    for f in faces:
        for v in f.verts:
            bins[int(math.floor(v.co.z / z_bin))].append(v.co)
    back_x = {k: min(ps, key=lambda p: p.y).x for k, ps in bins.items()}
    keys = sorted(back_x)

    def pen(p):
        k = int(math.floor(p.z / z_bin))
        x0 = back_x[k] if k in back_x else back_x[min(keys, key=lambda j: abs(j - k))]
        return min(1.0, abs(p.x - x0) / 0.005)
    return pen


def upper_layout(bm, laid, co, tag):
    groups = {f.index: GROUP_OF[f[tag]] for f in laid}
    seams = group_seams(laid, groups, tag, joined=[(R["suede"], R["sstep"])])
    info = dict(group_seam_edges=len(seams))
    for e in list(seams):                                    # the suede's 0.9 mm edge walls stay on the suede
        if {f[tag] for f in e.link_faces} == {R["suede"], R["sstep"]}:
            seams.discard(e)
    for f in laid:
        if f[tag] == R["sstep"]:
            groups[f.index] = "suede"
    mesh = [f for f in laid if f[tag] in (R["mesh"], R["collar"])]
    ring = [f for f in laid if f[tag] in (R["suede"], R["sstep"])]
    # the suede ring: cut on both sides, where the band behind the white toe panel is narrowest
    loops = ul.cut_topology(ring, set())[1]
    assert len(loops) == 2, f"suede: {len(loops)} edges"
    inner_, outer_ = sorted(loops, key=len)                  # round the white toe panel; round the whole piece
    graph = ul.edge_graph(ring)
    xc = sum(co[i].x for i in inner_) / len(inner_)
    cuts = set()
    for name, side in (("outer", 1), ("inner", -1)):
        src = [i for i in inner_ if (co[i].x - xc) * side > 0.02]
        dst = [i for i in outer_ if (co[i].x - xc) * side > 0.02]
        p = ul.dijkstra(graph, src, dst, path_cost(co, lambda p: 0.0))
        cuts |= set(p)
        ps = [v.co for e in p for v in e.verts]
        info[f"suede_cut_{name}"] = dict(edges=len(p), x=span(ps, 0), y=span(ps, 1), z=span(ps, 2))
    seams |= cuts
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, back_pen(co, mesh)))
    seams |= cut
    back = [v.co for e in cut for v in e.verts]
    info.update(extra_cuts=len(cut), extra_cut_x=span(back, 0) if back else None, extra_cut_y=span(back, 1) if back else None, not_discs=len(odd))
    return groups, seams, {f for comp in odd for f in comp}, info


def sole_layout(bm, laid, co, tag):
    groups = {f.index: GROUP_OF[f[tag]] for f in laid}
    mid = [f for f in laid if f[tag] == R["midsole"]]
    out_ = {f for f in laid if f[tag] == R["outsole"]}
    stack = [f for f in out_ if any(g[tag] == R["midsole"] for e in f.edges for g in e.link_faces)]
    side = set()
    while stack:                                             # down from the midsole's edge to where the sole turns under
        f = stack.pop()
        if f in side or f.normal.z < TREAD_NZ:
            continue
        side.add(f)
        stack += [g for e in f.edges for g in e.link_faces if g in out_]
    side |= {g for f in side for e in f.edges for g in e.link_faces if g in out_ and g.normal.z > BEVEL_NZ}
    rest = ul.components(sorted(out_ - side, key=lambda f: f.index), set())
    tread = max(rest, key=len)
    for comp in rest:
        if comp is not tread:
            side |= set(comp)
    for f in side:
        groups[f.index] = "outsole_side"
    seams = group_seams(laid, groups, tag)
    graph = ul.edge_graph(mid)
    loops = [lp for lp in ul.cut_topology(mid, set())[1] if len(lp) > 10]
    info = dict(midsole_edges=[len(lp) for lp in loops])
    z = [sum(co[i].z for i in lp) / len(lp) for lp in loops]
    bottom, top = loops[z.index(min(z))], loops[z.index(max(z))]
    for name, pick in (("heel", min), ("toe", max)):
        tip = pick((co[i] for i in top), key=lambda p: p.y)
        src = [i for i in top if abs(co[i].y - tip.y) < 0.02]
        dst = [i for i in bottom if abs(co[i].y - tip.y) < 0.04]
        p = ul.dijkstra(graph, src, dst, path_cost(co, lambda q, x0=tip.x: min(1.0, abs(q.x - x0) / 0.006)))
        seams |= set(p)
        ps = [v.co for e in p for v in e.verts]
        info[f"midsole_cut_{name}"] = dict(edges=len(p), x=span(ps, 0), y=span(ps, 1), z=span(ps, 2))
    info["outsole_side"] = dict(faces=len(side), cm2=round(sum(f.calc_area() for f in side) * 1e4, 1), loose_parts=len(rest) - 1)
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, lambda p: 0.0))
    seams |= cut
    info.update(extra_cuts=len(cut), not_discs=len(odd))
    return groups, seams, {f for comp in odd for f in comp}, info


LAYOUT = {"Y2K_Jeans": shell_layout, "Y2K_Waistband": by_region(joined=[(R["band"], R["rim"])]), "Y2K_CargoPockets": by_region(),
          "Y2K_FrontLoops": by_region(pen=near("Y2K_Jeans")), "Y2K_SideLoops": by_region(pen=near("Y2K_Jeans")), "Y2K_BackLoop": by_region(pen=near("Y2K_Jeans")),
          "Y2K_SneakerUpper": upper_layout, "Y2K_SneakerSole": sole_layout, "Y2K_SneakerLaces": by_region(pen=near("Y2K_SneakerUpper"))}
for n in ("Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets", "Y2K_CargoFlaps", "Y2K_Button", "Y2K_Rivets"):
    LAYOUT[n] = by_region()
LAYOUT["Y2K_Patch"] = badge_layout


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
PIECES = sorted(LAYOUT)
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for c in (ITEM, SHOES) for o in bpy.data.collections[c].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collections differ: {sorted(coll ^ set(PIECES))}"
ORIENT = {o.name for o in bpy.data.collections[ITEM].objects} - {"Y2K_Button", "Y2K_Rivets", "Y2K_Patch"}
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"
    o.hide_set(False)
    o.hide_viewport = False
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")

SPEC = {o.name: split_spec(o) for o in objs}
LAID = {o.name: ul.split_faces(len(o.data.polygons), SPEC[o.name])[0] for o in objs}
FACE_GROUP, INFO = {}, {}

if "--badge" in ARGS:                            # one island moved, the rest as packed
    DENIM_PX_PER_M = json.loads(REPORT.read_text(encoding="utf-8"))["groups"]["denim"]["texels_per_m"]
    print("OUT badge", move_badge(bpy.data.objects["Y2K_Patch"]))

if "--check" in ARGS or "--badge" in ARGS:       # the gate on the saved UVs, nothing laid out (uv-layout.md: re-gate)
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes["Y2K_UVGroup"].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in LAID[o.name]}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda n: n[4:])
    print("OUT check", json.dumps({k: v for k, v in report.items() if k != "pieces"}))
    if "report" in OPT or ("--badge" in ARGS and SAVE):
        if "--badge" in ARGS:                    # what the layout said of each piece stays
            report["pieces"] = json.loads((ROOT / "projects/y2k/review/stage5-uv.json").read_text(encoding="utf-8"))["pieces"]
        REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    if "layout" in OPT:
        Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
    if "--badge" in ARGS and SAVE:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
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
    tag = bm.faces.layers.int.get("Y2K_Region")
    laid = [bm.faces[i] for i in LAID[o.name]]
    laid_set = set(laid)
    co = {v.index: v.co.copy() for v in bm.verts}
    for e in bm.edges:
        e.seam = False
    groups, seams, smart, li = LAYOUT[o.name](bm, laid, co, tag)
    info.update(li)
    for e in seams:
        e.seam = True
    info["seam_edges"] = len(seams)
    smart_idx = {f.index for f in smart}
    for f in bm.faces:
        f.hide_set(False)
    for f in bm.faces:
        f.select_set(f in laid_set and f.index not in smart_idx)
    bmesh.update_edit_mesh(me)
    if len(smart_idx) < len(laid):
        bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=20, no_flip=True)
    if smart_idx:
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            f.select_set(f.index in smart_idx)
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.smart_project(angle_limit=SMART_ANGLE, margin_method="FRACTION", island_margin=0.0, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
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
            bpy.ops.uv.smart_project(angle_limit=math.radians(50), margin_method="FRACTION", island_margin=0.0, area_weight=0.0,
                                     correct_aspect=True, scale_to_bounds=False)
        else:
            bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        laid = [bm.faces[i] for i in LAID[o.name]]
        isl = ul.islands(bm, laid, uvl)
        info[f"reunwrapped_{method.lower()}"] = len(folded)
    if o.name in ORIENT:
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
                           max=round(max(r for r, _ in rs), 2), area_share_off_0_8_to_1_25=round(sum(f.calc_area() for f in off) / a3, 3),
                           off_faces_centre_mm=[round(x) for x in c],
                           off_faces_z_mm=span([f.calc_center_median() for f in off], 2) if off else None))
    if uneven:
        info["uneven_islands"] = uneven
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    info["islands"] = len(isl)
    info["smart_faces"] = len(smart_idx)
    big = sorted(isl, key=lambda fs: -sum(f.calc_area() for f in fs))[:4]
    info["largest_islands_mm"] = []
    for fs in big:
        pu = [lp[uvl].uv for f in fs for lp in f.loops]
        k = DENSITY[groups[fs[0].index]]
        info["largest_islands_mm"].append([len(fs)] + [round((max(p[j] for p in pu) - min(p[j] for p in pu)) / k * 1000) for j in (0, 1)])
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: laid out {len(LAID[o.name])} faces, {len(isl)} islands", info, flush=True)

# pack every laid-out island of the item into one square; denim islands keep their angle, but for strips under THIN wide
def keep_angle(o, faces):
    if o.name not in ORIENT:
        return False
    P = [v.co for f in faces for v in f.verts]
    ext = max(max(p[k] for p in P) - min(p[k] for p in P) for k in range(3))
    return sum(f.calc_area() for f in faces) / max(ext, 1e-6) > THIN


packs, best = [], None
start = {o.name: [tuple(d.uv) for d in o.data.uv_layers.active.data] for o in objs}
for method in OPT.get("rotate", "ANY").split(","):
    for o in objs:
        for d, w in zip(o.data.uv_layers.active.data, start[o.name]):
            d.uv = w
    res = ul.pack_outlines(objs, LAID, keep_angle, MARGIN_PX / SIZE, method)
    packs.append(dict(method=method, **res))
    print("OUT pack", packs[-1], flush=True)
    if best is None or res["scale"] > best[0]:
        best = (res["scale"], {o.name: [tuple(d.uv) for d in o.data.uv_layers.active.data] for o in objs})
for o in objs:
    for d, w in zip(o.data.uv_layers.active.data, best[1][o.name]):
        d.uv = w

# flipped export triangles, then the mirrored halves and the group attribute
for o in objs:
    me = o.data
    if isinstance(SPEC[o.name], int):
        moved, left = ul.unflip(o, SPEC[o.name], both_diagonals=True)
        if moved or left:
            INFO[o.name].update(unflip_moves=moved, flipped_after=left)
        fb, rg = ul.mirror_uvs(o, SPEC[o.name], FACE_GROUP[o.name])
        INFO[o.name]["right_interpolated_faces"] = fb
    else:
        moved, left = ul.unflip(o, SPEC[o.name])
        if moved or left:
            INFO[o.name].update(unflip_moves=moved, flipped_after=left)
        rg = {}
    attr = me.attributes.get("Y2K_UVGroup") or me.attributes.new("Y2K_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name].get(i) or rg[i]) for i in range(len(me.polygons))])

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[4:])
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1).replace("\n", "\nOUT "))
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT report written", REPORT)
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
