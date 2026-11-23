"""Aerobics Instructor Outfit, stage 5: UVs for the footwear item's one 2048 texture set (plan §5.6, §12).

Both shoes and both warmers share the atlas (plan §5.6: "the two shoes sharing UVs", as vanilla HUM_F footwear and
Dorothy's boots do): each piece lays out its left half (faces 0..nl-1: the create scripts build left first and
meshlib.pair mirrors) and the right half copies those UVs face for face (uvlib.mirror_uvs). Bake detail from the
left side only.

Seams (plan §5.6, "seams at real seams"), cut as a high-top and a knit tube are made:
- upper: the collar (roll and lining, AER_Region 4) apart from the quarters and vamp (1), as a sneaker's padded
  collar is a piece of its own; a centre-back seam through the upper, the collar and the overlay panel (2: toe cap,
  mudguard and heel counter, one raised panel), each a ring until it is cut. The overlay is also cut on each side
  of the foot across its 13 mm mudguard band, where a high-top's toe overlay and heel counter meet: whole, it
  unrolled into a bow tie that left half the atlas empty (trial 1, 49% fill; 69% with the cuts). The cuts follow
  the upper's ring stations, which cross the foot at a slant: y 21 mm outside, 53 mm inside. The panel's step wall
  (3) is 141 loose quads (their own vertices give the step its hard edge, create_aerobics_sneakers.raise_panel):
  each is an island.
- sole: the cupsole (5 and its groove 6, one moulding) apart from the outsole (7), which is glued on; the outsole's
  4 mm side band apart from its tread at the bevel (density); the footbed (8) on its own. The sidewall and the side
  band are cut at the back of the heel and the tip of the toe, along one station column of the sweep (Dorothy's
  sole: two half rings pack better than one long ring).
- eyestays (9): their walls and tops are already apart (hard edges); laid out as they are.
- eyelets (11): each one island, unwrapped (smart projection gave 86 fragments and folded two faces over each
  other, trial 1).
- laces (12): each closed segment opened along its underside, toward the tongue, into one strip.
- padded tongue top (17): its front and back sheets apart at the rim, as a padded tongue is sewn; its tag (10) as
  it is.
- leg warmer (13-16): one grid column at the back of the leg (the plan's "warmers' back line"), the knit tube's
  seam: the column passing nearest the cuff's back centre; the turned-in linings at the top and bottom apart from
  the outside just inside each fold (faces turned toward the leg, grown from the open edges), so the visible fold
  stays whole. Outside patches the linings enclose join them.

Relative texel density per group [mine]: what shows 1.0 (leather upper, overlay, eyestays, padded top's front, tag,
cupsole and outsole sides, laces, the warmer's outside); the tread 0.5 (Dorothy's underside); the eyelets 0.6
(Dorothy's metal); hidden faces 0.3 (the collar under the warmer, the padded top's back against the warmer, the
warmer's linings; the leotard's facings); the footbed inside the shoe 0.1. The warmer's islands turn so the knit's
vertical runs up the map (uvlib.orient_islands) and keep that angle in the pack (pinned rotation); every other
island may rotate (leather and rubber have no grain: Dorothy's boots). 8 px margins at 2048 (the leotard's).

Quads are unflipped on both diagonals (uvlib.unflip both_diagonals): a mirrored twin may split on the other one.

The face attribute AER_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only the UV
map, seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/uv_aerobics_footwear.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
      [--laces=cut|smart]
  blender.cmd ... --python tools/uv_aerobics_footwear.py -- --check [--report=<json>]   (the gate on the saved UVs)
  python tools/uv_aerobics_footwear.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["leather", "sole", "tread", "footbed", "metal", "laces", "knit", "hidden"]
GROUP_COLOURS = {"leather": (225, 225, 215), "sole": (200, 170, 110), "tread": (140, 120, 90),
                 "footbed": (90, 70, 60), "metal": (120, 120, 140), "laces": (240, 210, 60),
                 "knit": (226, 72, 140), "hidden": (70, 110, 200)}


def draw(layout_path, out):
    """The atlas: each laid-out face filled with its group's colour, outlined darker."""
    from PIL import Image, ImageDraw
    layout = json.loads(Path(layout_path).read_text(encoding="utf-8"))
    n = 2048
    im = Image.new("RGB", (n, n), (24, 24, 26))
    d = ImageDraw.Draw(im)
    for f in layout:
        pts = [(u * n, (1 - v) * n) for u, v in f["uv"]]
        c = GROUP_COLOURS.get(f["group"], (200, 200, 200))
        d.polygon(pts, fill=c, outline=tuple(int(x * 0.7) for x in c))
    for k in range(1, 8):                          # eighths, to read sizes off
        d.line([(k * n / 8, 0), (k * n / 8, n)], fill=(60, 60, 64))
        d.line([(0, k * n / 8), (n, k * n / 8)], fill=(60, 60, 64))
    y = 8
    for g, c in GROUP_COLOURS.items():
        d.rectangle((8, y, 28, y + 14), fill=c)
        d.text((34, y + 1), g, fill=(235, 235, 235))
        y += 20
    im.save(out)
    print("OUT layout", out)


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
SIZE, MARGIN_PX = 2048, 8                      # plan §5.6 (one 2048 set); margin [mine, the leotard's]
DENSITY = dict(leather=1.0, sole=1.0, tread=0.5, footbed=0.1, metal=0.6, laces=1.0, knit=1.0, hidden=0.3)  # [mine]
SMART_ANGLE = math.radians(66)                 # closed parts disc_cuts cannot open, and laces=smart (Dorothy)
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
Z_BIN = 0.002
INWARD = -0.5                                  # a warmer lining face's normal . the outward radial below this
LACES = OPT.get("laces", "cut")
OVERLAY_Y = (-0.06, 0.08)                      # mid-foot, where the overlay's side cuts may go [mine]
ANGLE = set(filter(None, OPT.get("angle", "").split(",")))    # pieces unwrapped angle-based (trials)
REPORT = Path(OPT.get("report", ROOT / "projects/aerobics/review/stage5-footwear-uv.json"))
REGIONS = dict(upper=1, overlay=2, step=3, collar=4, cupsole=5, groove=6, outsole=7, footbed=8, eyestay=9, tag=10,
               eyelet=11, lace=12, rolls=13, cuff=14, top=15, bottom=16, tongue=17)   # the create scripts'
PROFILE_BANDS = ["cupsole"] * 5 + ["groove"] * 2 + ["cupsole"] + ["outsole"] * 4      # create_aerobics_sneakers.py
PIECES = ["AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings", "AER_SneakerEyelets", "AER_SneakerLaces",
          "AER_SneakerTongue", "AER_LegWarmer"]
KNIT = {"AER_LegWarmer"}                       # islands keep the knit's vertical up the map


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


def back_pen(co, faces):
    """Penalty for leaving the centre back: |x - x of the rearmost vertex at that height| over 5 mm."""
    bins = defaultdict(list)
    for f in faces:
        for v in f.verts:
            bins[int(math.floor(v.co.z / Z_BIN))].append(v.co)
    back_x = {k: min(ps, key=lambda p: p.y).x for k, ps in bins.items()}
    keys = sorted(back_x)

    def pen(p):
        k = int(math.floor(p.z / Z_BIN))
        x0 = back_x[k] if k in back_x else back_x[min(keys, key=lambda j: abs(j - k))]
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


# ----------------------------------------------------------------------------------- per piece
def overlay_cuts(laid, co, tag):
    """The overlay panel (toe cap, mudguard band, heel counter) cut where a high-top's toe overlay and heel counter
    meet: on each side of the foot where the band is lowest, between mid-foot y OVERLAY_Y; and at the centre back
    of the heel counter. Unrolled whole, the ring opened into a bow tie that left half the atlas empty (trial 1)."""
    ov = [f for f in laid if f[tag] == REGIONS["overlay"]]
    graph = ul.edge_graph(ov)
    loops = ul.cut_topology(ov, set())[1]
    assert len(loops) == 2, f"overlay: {len(loops)} edges, expected its top edge and the cupsole line"
    zm = [sum(co[i].z for i in lp) / len(lp) for lp in loops]
    bottom, top = (loops[0], loops[1]) if zm[0] < zm[1] else (loops[1], loops[0])
    xc = sum(co[i].x for i in bottom) / len(bottom)
    cuts, info = set(), {}
    for name, side in (("outer", 1), ("inner", -1)):
        lo, hi = {}, {}
        for lp, store, pick in ((top, hi, min), (bottom, lo, max)):
            for i in lp:
                p = co[i]
                if (p.x - xc) * side > 0 and OVERLAY_Y[0] <= p.y <= OVERLAY_Y[1]:
                    k = round(p.y / 0.005)
                    store[k] = pick(store.get(k, p.z), p.z)
        heights = {k: hi[k] - lo[k] for k in hi if k in lo}
        h0 = min(heights.values())                       # the band's height: its top edge over the cupsole line
        flat = sorted(k for k, h in heights.items() if h < h0 + 0.001)
        k0 = min(heights, key=lambda k: abs(k - (flat[0] + flat[-1]) / 2))   # the middle of the band's lowest run
        y0 = k0 * 0.005
        src = [i for i in top if (co[i].x - xc) * side > 0 and OVERLAY_Y[0] <= co[i].y <= OVERLAY_Y[1]]
        dst = [i for i in bottom if (co[i].x - xc) * side > 0]
        # the upper's ring stations are about 31 mm apart along the mid-foot: a soft pull to y0 takes the nearest
        # one on both sides (a 4 mm one capped out on both and each side took its shorter path, trial 2)
        path = ul.dijkstra(graph, src, dst, path_cost(co, lambda p, y0=y0: min(1.0, abs(p.y - y0) / 0.03)))
        cuts |= set(path)
        ys = [co[v.index].y for e in path for v in e.verts]
        info[f"side_cut_{name}"] = dict(edges=len(path), y_mm=[round(min(ys) * 1000, 1), round(max(ys) * 1000, 1)],
                                        band_mm=round(heights[k0] * 1000, 1),
                                        lowest_stretch_y_mm=[round(flat[0] * 5, 1), round(flat[-1] * 5, 1)])
    start = min(top, key=lambda i: co[i].y)
    back = ul.dijkstra(graph, [start], list(bottom), path_cost(co, back_pen(co, ov)))
    cuts |= set(back)
    info["back_cut"] = dict(edges=len(back), top=[round(c, 4) for c in co[start]])
    return cuts, info


def upper_layout(bm, laid, co, tag):
    groups = {f.index: "hidden" if f[tag] == REGIONS["collar"] else "leather" for f in laid}
    seams = group_seams(laid, groups, tag, joined=[(REGIONS["upper"], REGIONS["step"]),
                                                     (REGIONS["overlay"], REGIONS["step"])])
    n_group = len(seams)
    oc, info = overlay_cuts(laid, co, tag)
    seams |= oc
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, back_pen(co, laid)))
    seams |= cut
    back = [co[v.index] for e in cut for v in e.verts]
    info.update(group_seam_edges=n_group, back_cut_edges=len(cut), not_discs=len(odd),
                back_cut_x_mm=[round(min(p.x for p in back) * 1000, 1), round(max(p.x for p in back) * 1000, 1)]
                if back else None)
    return groups, seams, set(), info


def sole_layout(bm, laid, co, tag):
    """build_sole writes the swept side first, station by station (PROFILE_BANDS per station), then the footbed and
    the underside caps; the underside carries the outsole's tag too, so the order decides which is which."""
    spans = len(PROFILE_BANDS)
    ring = sum(1 for f in laid if f[tag] == REGIONS["groove"]) // PROFILE_BANDS.count("groove")
    for j in range(ring):
        for k in range(spans):
            assert laid[j * spans + k][tag] == REGIONS[PROFILE_BANDS[k]], "sole face order changed"
    side = ring * spans
    groups = {}
    for i, f in enumerate(laid):
        if i < side:
            groups[f.index] = "sole"
        else:
            groups[f.index] = "footbed" if f[tag] == REGIONS["footbed"] else "tread"
    seams = group_seams(laid, groups, tag, joined=[(REGIONS["cupsole"], REGIONS["groove"])])
    # the heel's back and the toe's tip: one station column across all spans, between station j-1 and j
    def column(j):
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
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, lambda p: 0.0))
    seams |= cut
    return groups, seams, set(), dict(ring_stations=ring, side_faces=side, heel_station=j_heel, toe_station=j_toe,
                                      heel_y_mm=round(mid_y[j_heel] * 1000, 1), toe_y_mm=round(mid_y[j_toe] * 1000, 1),
                                      extra_cuts=len(cut), not_discs=len(odd))


def plain_layout(group, smart=False):
    def layout(bm, laid, co, tag):
        groups = {f.index: group for f in laid}
        if smart:
            return groups, set(), set(laid), {}
        cut, odd = ul.disc_cuts(laid, set(), path_cost(co, lambda p: 0.0))
        return groups, cut, {f for comp in odd for f in comp}, dict(extra_cuts=len(cut), not_discs=len(odd))
    return layout


def laces_layout(bm, laid, co, tag):
    groups = {f.index: "laces" for f in laid}
    if LACES == "smart":
        return groups, set(), set(laid), dict(mode="smart")
    up = bpy.data.objects["AER_SneakerUpper"]
    tree = BVHTree.FromObject(up, bpy.context.evaluated_depsgraph_get(), deform=False)
    pen = lambda p: min(1.0, tree.find_nearest(p)[3] / 0.003)    # the side toward the tongue
    cut, odd = ul.disc_cuts(laid, set(), path_cost(co, pen))
    return groups, cut, {f for comp in odd for f in comp}, dict(mode="cut", cut_edges=len(cut), not_discs=len(odd))


def tongue_layout(bm, laid, co, tag):
    """The padded top was built as (front, back) face pairs per grid quad (create_aerobics_sneakers.build_flap):
    front sheet = even flap faces. Checked against the normals: front faces face away from the leg."""
    flap = [f for f in laid if f[tag] == REGIONS["tongue"]]
    assert flap == laid[:len(flap)] and len(flap) % 2 == 0, "padded top face order changed"
    front = {f.index for k, f in enumerate(flap) if k % 2 == 0}
    nf = sum((f.normal * f.calc_area() for f in flap if f.index in front), Vector())
    nb = sum((f.normal * f.calc_area() for f in flap if f.index not in front), Vector())
    assert nf.y > 0 > nb.y, f"front sheet not forward: {tuple(nf)} {tuple(nb)}"
    disagree = sum(1 for f in flap if abs(f.normal.y) > 0.5 and (f.normal.y > 0) != (f.index in front))
    groups = {f.index: ("hidden" if f[tag] == REGIONS["tongue"] and f.index not in front else "leather") for f in laid}
    seams = group_seams(laid, groups, tag)
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, lambda p: 0.0))
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(front_faces=len(front), back_faces=len(flap) - len(front),
                                                                 parity_normal_disagree=disagree, rim_edges=len(seams) - len(cut),
                                                                 extra_cuts=len(cut), not_discs=len(odd))


def warmer_layout(bm, laid, co, tag):
    laid_set = set(laid)
    bins = defaultdict(list)
    for f in laid:
        for v in f.verts:
            bins[int(math.floor(v.co.z / 0.005))].append(v.co)
    axis = {k: (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps)) for k, ps in bins.items()}

    def radial(p):
        ax, ay = axis[int(math.floor(p.z / 0.005))]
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
        info[f"lining_{name}"] = dict(faces=len(grown), z=[round(min(zs), 4), round(max(zs), 4)],
                                      area_cm2=round(sum(f.calc_area() for f in grown) * 1e4, 1))
        lining |= grown
    # pockets: outside faces the linings enclose (normals tilted just past INWARD) belong to the lining (trial 4:
    # 3 faces inside the bottom lining made a knit island of their own)
    outside = ul.components([f for f in laid if f not in lining], set())
    pockets = [c for c in outside if c is not max(outside, key=len)]
    lining |= {f for c in pockets for f in c}
    info["lining_pockets"] = [len(c) for c in pockets]
    groups = {f.index: "hidden" if f in lining else "knit" for f in laid}
    seams = group_seams(laid, groups, tag, joined=[(13, 14), (13, 15), (13, 16), (14, 15), (14, 16), (15, 16)])

    # the back column: a grid column from the bottom lining's open edge straight up the quad grid to the top one's,
    # the one passing nearest the back centre of the cuff (its middle row's x centre, behind the leg)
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

    cuff = [v.co for f in laid for v in f.verts if 0.355 < v.co.z < 0.375]   # the cuff's middle
    cx = (min(p.x for p in cuff) + max(p.x for p in cuff)) / 2

    def off_centre(path):
        mid = [co[x.index] for e in path for x in e.verts if 0.355 < co[x.index].z < 0.375]
        outer = [p for p in mid if p.y < -0.0]                    # the outside face of the cuff, behind the leg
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
    cut, odd = ul.disc_cuts(laid, seams, path_cost(co, lambda p: 0.0))
    seams |= cut
    info.update(extra_cuts=len(cut), not_discs=len(odd))
    return groups, seams, {f for comp in odd for f in comp}, info


LAYOUT = {"AER_SneakerUpper": upper_layout, "AER_SneakerSole": sole_layout,
          "AER_SneakerFacings": plain_layout("leather"), "AER_SneakerEyelets": plain_layout("metal"),
          "AER_SneakerLaces": laces_layout, "AER_SneakerTongue": tongue_layout, "AER_LegWarmer": warmer_layout}


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections["AER_Footwear"].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collection differ: {sorted(coll ^ set(PIECES))}"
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
        o.data.attributes["AER_UVGroup"].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in LAID[o.name]}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda n: n[4:])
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
    tag = bm.faces.layers.int.get("AER_Region")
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
        f.select_set(f in laid_set and f.index not in smart_idx)
    bmesh.update_edit_mesh(me)
    if len(smart_idx) < len(laid) and o.name in ANGLE:
        bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
    elif len(smart_idx) < len(laid):
        bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=20,
                          no_flip=True)
    if smart_idx:
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            f.select_set(f.index in smart_idx)
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.smart_project(angle_limit=SMART_ANGLE, margin_method="FRACTION", island_margin=0.0,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)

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
    if o.name in KNIT:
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
                           off_faces_centre_mm=[round(x) for x in c],
                           off_faces_z_mm=[round(min(f.calc_center_median().z for f in off) * 1000, 1),
                                           round(max(f.calc_center_median().z for f in off) * 1000, 1)] if off else None))
    if uneven:
        info["uneven_islands"] = uneven
    for f in laid:                              # pinned islands keep their angle in the pack
        for lp in f.loops:
            lp[uvl].pin_uv = o.name in KNIT
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    info["islands"] = len(isl)
    info["smart_faces"] = len(smart_idx)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: laid out {len(LAID[o.name])} faces, {len(isl)} islands", info)

# pack every laid-out island of the item into one square; the knit's islands may not rotate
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
    attr = me.attributes.get("AER_UVGroup") or me.attributes.new("AER_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name].get(i) or rg[i]) for i in range(len(me.polygons))])

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[4:])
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
