"""Mosh Pit Crop Top and Cutoffs, stage 5: UVs for the item's one 4096 texture set (HUM_F, camp, projects/mosh-pit-top).

Plan 5.5 (2026-11-27): one 4096 set; the fronts unique (each leg has its own rips, the coin pocket and the fly, the top
its front line), the belt's front and the badge too; "mirrored: the backs" [mine], to reach about 4,000 texels/m on the
plan's estimate of 0.7 m2. Measured, the item has 0.58 m2 (tools: the survey of 2026-11-28), so here everything is laid
out whole and still gets about that density: no mirror line down either back, each side its own wear, and no piece needs
a twin (the cutoffs' halves differ at the hems, and the details are cut from each side's own faces).

Seams, where the garment is sewn (references/uv-layout.md):
- crop top: the side and shoulder seams (front against back); the rims with their facings apart from the panels, each rim
  and facing one island over its fold (no cut along a fold), the neckline's cut at the left shoulder seam, each armhole's
  at the underarm, the hem's at both side seams; the rims laid straight. As the Y2K tee (tools/uv_y2k_tee.py).
- cutoffs: the waistband with its facing apart at the waist seam and cut at the centre back, laid straight; below it four
  panels: the front and back rise at x = 0, and each leg's outseam and inseam along the outermost and innermost line at
  each height. The hem's lip stays on its panel over the fold.
- details: each raised panel (pocket edges, coin pocket, fly, yoke, back pockets) on its own; their walls (one quad per
  outline edge, each with its own vertices) laid as strips along the outline (uvlib.wall_strips) and packed as rigid
  units. Belt loops: closed shells, slit along the side facing the shorts. Pocket bags: two sheets. Fringe: each leg's
  ring cut down its innermost column and laid straight.
- belt: the band, a closed ring, cut across under the buckle (centre front) and at both ends of the badge (57 mm and
  4 mm each side for its stitch row: shared/badge/README.md), and lengthwise along the row nearest the shorts
  (uvlib.ring_cut): two straight strips and the badge's piece. The badge's piece is cut again along the two rows that
  bound its outer face, so only the face it is burned into takes the badge's density. Plan 5.7 puts the badge at the
  centre back, but the centre-back loop covers x -5.5 to 5.5 mm there; the next loops start at +-127 mm. So it sits
  centred in that gap on her right, x -66 mm (--badge-x, in mm) [mine]. The tail, a closed shell with five pits, cut
  between its ends along the side facing the band.
- buckle: smart projection (metal). Pins: each face (the art) apart from its rim and wall, upright; rims and walls smart.

Relative density [mine]: what shows at 1.0; the fringe 1.25 (threads drawn in alpha); the bags 0.8 (mostly under the
shorts); metal 0.8; the pins' walls 0.5; the badge's face and the pins' art 2.7, for 10 texels per mm (the badge
README; plan 5.5 for the pins) at the 3,700 texels/m the rest gets (2.5 gave 9.3, run of 2026-11-28). Margin 16 px at
4096 (the tee's). Cloth keeps its vertical up the map (orient_islands, pinned in the pack), and so do the pins' faces,
so their art stands upright; the straight bands (rims, waistband, fringe) may turn, as the tee's.

The face attribute MP_UVGroup records each face's group (GROUPS order) for stage 6. Only the UV map, the seams and that
attribute change. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/uv_mosh_pit_top.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>] [--margin=16]
  blender.cmd ... --python tools/uv_mosh_pit_top.py -- --check [--report=<json>]   (the gate on the saved UVs)
  python tools/uv_mosh_pit_top.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import math
import sys
from pathlib import Path

GROUPS = ["top", "top_edge", "denim", "wall", "bag", "fringe", "belt", "badge", "metal", "pin_art", "pin_wall"]
GROUP_COLOURS = {"top": (60, 60, 110), "top_edge": (110, 110, 170), "denim": (90, 120, 165), "wall": (220, 80, 80),
                 "bag": (225, 215, 190), "fringe": (240, 200, 120), "belt": (70, 60, 60), "badge": (205, 120, 50),
                 "metal": (160, 160, 175), "pin_art": (230, 190, 60), "pin_wall": (120, 100, 140)}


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
import meshlib as ml  # noqa: E402
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = 4096, int(OPT.get("margin", 16))
DENSITY = dict(top=1.0, top_edge=1.0, denim=1.0, wall=1.0, bag=0.8, fringe=1.25, belt=1.0, badge=2.7, metal=0.8,
               pin_art=2.7, pin_wall=0.5)
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
WALL_SEG = 0.12                                # m of wall strip per packed unit [mine]
BADGE_HALF = (57.0 / 2 + 4.0) * ml.MM          # shared/badge/README.md: 57 mm, 3.5-4 mm round it
BAND_T = 3.5 * ml.MM                           # the band's thickness (create_mosh_pit_belt.py, spec)
BADGE_X = float(OPT.get("badge-x", -66.0)) * ml.MM   # the badge's centre: between the centre-back loop and her right one
LINE_W = 0.010                                 # a seam line's penalty reaches 1 this far off it [mine]
REPORT = Path(OPT.get("report", ROOT / "projects/mosh-pit-top/review/stage5-uv.json"))
PIECES = ["MP_CropTop", "MP_Cutoffs", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_Yoke", "MP_BackPockets",
          "MP_Loops", "MP_PocketBags", "MP_Fringe", "MP_Belt", "MP_Buckle", "MP_Pins"]
COLL, TAG, ATTR = "MP_Top", "MP_Region", "MP_UVGroup"
R = dict(band=1, body=2, leg=3, waist_facing=4, hem_lip=5,                      # create_mosh_pit_cutoffs.py
         edge=10, edge_wall=11, coin=12, coin_wall=13, fly=14, fly_wall=15, yoke=16, yoke_wall=17, pocket=18,
         pocket_wall=19, loop=20, bag=21, fringe=22,                            # create_mosh_pit_cutoffs_details.py
         belt=30, tail=31, hole=32, frame=33, prong=34,                         # create_mosh_pit_belt.py
         front=40, back=41, neck_rim=42, neck_facing=43, arm_rim=44, arm_facing=45, hem_rim=46, hem_facing=47,
         pin_badge=48, pin_upper=49, pin_small=50, pin_lower=51, pin_colour=52, pin_rim=53, pin_wall=54)
GROUP_OF = {1: "denim", 2: "denim", 3: "denim", 4: "denim", 5: "denim", 10: "denim", 12: "denim", 14: "denim",
            16: "denim", 18: "denim", 11: "wall", 13: "wall", 15: "wall", 17: "wall", 19: "wall", 20: "denim",
            21: "bag", 22: "fringe", 30: "belt", 31: "belt", 32: "belt", 33: "metal", 34: "metal", 40: "top",
            41: "top", 42: "top_edge", 43: "top_edge", 44: "top_edge", 45: "top_edge", 46: "top_edge", 47: "top_edge",
            48: "pin_art", 49: "pin_art", 50: "pin_art", 51: "pin_art", 52: "pin_art", 53: "metal", 54: "pin_wall"}
WALLS = {11, 13, 15, 17, 19}
STRAIGHT = {1, 4, 22, 42, 43, 44, 45, 46, 47}    # laid straight: may turn in the pack
GRAIN = {"MP_CropTop", "MP_Cutoffs", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_Yoke", "MP_BackPockets",
         "MP_Loops", "MP_PocketBags", "MP_Fringe", "MP_Pins"}


def all_groups(bm, tag):
    return {f.index: GROUP_OF[f[tag]] for f in bm.faces}


def not_discs(faces, seams):
    out = []
    for comp in ul.components(faces, seams):
        chi, loops = ul.cut_topology(comp, seams)
        if not (chi == 1 and len(loops) == 1):
            out.append(comp)
    return out


def regions(e, tag):
    return {f[tag] for f in e.link_faces}


def tree_of(name):
    V, T = ml.world_mesh(bpy.data.objects[name], True)
    return BVHTree.FromPolygons(V, T, all_triangles=True)


# ----------------------------------------------------------------------------------- per piece
def top_layout(bm, laid, co, tag):
    """The Y2K tee's seams on the crop top (toplib builds both)."""
    groups = all_groups(bm, tag)
    seams = ul.group_seams(laid, groups, tag, joined=[(R["neck_rim"], R["neck_facing"]), (R["arm_rim"], R["arm_facing"]),
                                                      (R["hem_rim"], R["hem_facing"])])
    info = dict(region_seam_edges=len(seams))

    def joint(*want):
        return [v for v in bm.verts if set(want) <= {f[tag] for f in v.link_faces}]

    def cut(v, want, name):
        path, end = ul.grid_column(v, lambda e: regions(e, tag) <= want)
        assert end.is_boundary, f"the {name} cut stops inside it"
        seams.update(path)
        info.setdefault(name, []).append([round(c * 1000) for c in v.co] + [len(path)])
    neck = [v for v in joint(R["front"], R["back"], R["neck_rim"]) if v.co.x > 0]
    assert len(neck) == 1, f"{len(neck)} left neckline corners"
    cut(neck[0], {R["neck_rim"], R["neck_facing"]}, "neck_cut")
    for sgn in (1, -1):
        arm = [v for v in joint(R["front"], R["back"], R["arm_rim"]) if v.co.x * sgn > 0]
        cut(min(arm, key=lambda v: v.co.z), {R["arm_rim"], R["arm_facing"]}, "arm_cuts")
    hem = joint(R["front"], R["back"], R["hem_rim"])
    assert len(hem) == 2, f"{len(hem)} hem side corners"
    for v in hem:
        cut(v, {R["hem_rim"], R["hem_facing"]}, "hem_cuts")
    odd = not_discs(laid, seams)
    info.update(not_discs=len(odd), straight=[R[k] for k in ("neck_rim", "neck_facing", "arm_rim", "arm_facing",
                                                              "hem_rim", "hem_facing")])
    return groups, seams, {f for c in odd for f in c}, info


def cutoffs_layout(bm, laid, co, tag):
    groups = all_groups(bm, tag)
    seams = ul.group_seams(laid, groups, tag, joined=[(R["band"], R["waist_facing"]), (R["body"], R["leg"]),
                                                      (R["leg"], R["hem_lip"]), (R["body"], R["hem_lip"])])
    waist = {v.index for e in seams for v in e.verts}
    info = dict(waist_seam_edges=len(seams))
    back = [v for v in bm.verts if v.index in waist and abs(v.co.x) < 1e-4 and v.co.y < 0]
    assert len(back) == 1, f"{len(back)} centre-back waist-seam vertices"
    path, end = ul.grid_column(back[0], lambda e: regions(e, tag) <= {R["band"], R["waist_facing"]})
    assert end.is_boundary, "the waistband's cut stops inside it"
    seams |= set(path)
    info["band_cut_edges"] = len(path)

    panel = [f for f in laid if f[tag] in (R["body"], R["leg"], R["hem_lip"])]
    pset = set(panel)
    adj = ul.edge_graph(panel)
    pverts = {v for f in panel for v in f.verts}
    rim = {v.index for f in panel for e in f.edges if sum(1 for g in e.link_faces if g in pset) == 1
           for v in e.verts} - waist
    crotch = min((v for v in pverts if abs(v.co.x) < 1e-4), key=lambda v: v.co.z)
    info["crotch_mm"] = [round(c * 1000) for c in crotch.co]

    def binned(pick, sgn, below=None):
        """y at each 2 mm of height of the outermost (pick=max) or innermost (min) vertex on one side."""
        out = {}
        for v in pverts:
            if v.co.x * sgn <= 0 or (below is not None and v.co.z > below):
                continue
            k = int(math.floor(v.co.z / 0.002))
            if k not in out or (v.co.x * sgn > out[k][0]) == (pick is max):
                out[k] = (v.co.x * sgn, v.co.y)
        keys = sorted(out)
        return lambda z: out[min(keys, key=lambda j: abs(j - int(math.floor(z / 0.002))))][1]

    def run(name, sources, targets, pen):
        p = ul.dijkstra(adj, sources, targets, ul.seam_cost(co, pen, SEAM_PEN))
        seams.update(p)
        info[name] = dict(edges=len(p), x_mm=ul.cut_x_mm(co, p))
    centre = lambda p: min(1.0, abs(p.x) / (LINE_W / 2))          # noqa: E731
    for name, front in (("front_rise", True), ("back_rise", False)):
        run(name, {i for i in waist if abs(co[i].x) < 1e-4 and (co[i].y > 0) == front}, {crotch.index}, centre)
    for sgn, side in ((1, "left"), (-1, "right")):
        out_y, in_y = binned(max, sgn), binned(min, sgn, below=crotch.co.z)
        ends = {i for i in rim if co[i].x * sgn > 0}
        run(f"{side}_outseam", {i for i in waist if co[i].x * sgn > 0}, ends,
            lambda p, f=out_y, s=sgn: 1.0 if p.x * s <= 0 else min(1.0, abs(p.y - f(p.z)) / LINE_W))
        run(f"{side}_inseam", {crotch.index}, ends,
            lambda p, f=in_y, s=sgn, zc=crotch.co.z: 1.0 if p.x * s <= 0 or p.z > zc + 1e-4
            else min(1.0, abs(p.y - f(p.z)) / LINE_W))
    odd = not_discs(laid, seams)
    info.update(parts=len(ul.components(laid, seams)), not_discs=len(odd), straight=[R["band"], R["waist_facing"]])
    return groups, seams, {f for c in odd for f in c}, info


def panels_layout(bm, laid, co, tag):
    """Raised panels (the walls are laid apart afterwards), bags: discs as they come; anything else opened the shortest
    way."""
    groups = all_groups(bm, tag)
    cuts, odd = set(), []
    for comp in ul.components(laid, set()):
        c, o = ul.disc_cuts(comp, cuts, lambda v, u: (co[v] - co[u]).length)
        cuts |= c
        odd += o
    return groups, cuts, {f for c in odd for f in c}, dict(parts=len(ul.components(laid, cuts)), cut_edges=len(cuts),
                                                         not_discs=len(odd))


def loops_layout(bm, laid, co, tag):
    """Closed shells, slit between their ends along the side facing the shorts."""
    groups = all_groups(bm, tag)
    shorts = tree_of("MP_Cutoffs")
    cost = ul.seam_cost(co, lambda p: min(1.0, shorts.find_nearest(p)[3] / 0.004), SEAM_PEN)
    cuts, odd = set(), []
    for comp in ul.components(laid, set()):
        c, o = ul.disc_cuts(comp, cuts, cost)
        cuts |= c
        odd += o
    return groups, cuts, {f for c in odd for f in c}, dict(loops=len(ul.components(laid, set())), cut_edges=len(cuts),
                                                         not_discs=len(odd))


def fringe_layout(bm, laid, co, tag):
    """Each leg's ring of cards, cut down the grid column at its innermost point of the top edge, laid straight."""
    groups = all_groups(bm, tag)
    cuts, info = set(), {}
    for comp in ul.components(laid, set()):
        cs = set(comp)
        bverts = {v for f in comp for e in f.edges if sum(1 for g in e.link_faces if g in cs) == 1 for v in e.verts}
        zmid = sorted(v.co.z for v in bverts)[len(bverts) // 2]
        top = [v for v in bverts if v.co.z > zmid]
        v = min(top, key=lambda v: abs(v.co.x))
        path, end = ul.grid_column(v, lambda e: all(f in cs for f in e.link_faces) and len(e.link_faces) == 2)
        assert end.is_boundary, "the fringe's cut stops inside it"
        cuts |= set(path)
        info.setdefault("cuts", []).append([round(c * 1000) for c in v.co] + [len(path)])
    odd = not_discs(laid, cuts)
    info.update(not_discs=len(odd), straight=[R["fringe"]])
    return groups, cuts, {f for c in odd for f in c}, info


def belt_layout(bm, laid, co, tag):
    groups = all_groups(bm, tag)
    band = [f for f in laid if f[tag] == R["belt"]]
    bverts = sorted({v for f in band for v in f.verts}, key=lambda v: v.index)
    info = {}

    def section(x, front, record=True):
        """The band's cross-section loop nearest x on the front (or back): the shortest closed grid loop there."""
        v = min((v for v in bverts if (v.co.y > 0) == front), key=lambda v: abs(v.co.x - x))
        best = None
        for e in sorted(v.link_edges, key=ul.edge_key):
            path = ul.grid_loop(v, e)
            if len(path) > 2 and v in path[-1].verts:
                length = sum(x.calc_length() for x in path)
                if best is None or length < best[0]:
                    best = (length, path)
        assert best and best[0] < 0.2, f"no cross-section loop at x {x * 1000:.0f} mm"
        if record:
            info.setdefault("sections", []).append(dict(x_mm=round(v.co.x * 1000, 1), edges=len(best[1]),
                                                        perimeter_mm=round(best[0] * 1000, 1)))
        return set(best[1])
    front = section(0.0, True)
    seams = front | section(BADGE_X - BADGE_HALF, False) | section(BADGE_X + BADGE_HALF, False)
    parts = ul.components(band, seams)
    assert len(parts) == 3, f"the band cut into {len(parts)} parts"
    mid = section(BADGE_X, False, record=False)
    badge = next(c for c in parts if any(v in {u for e in mid for u in e.verts} for f in c for v in f.verts))
    shorts = tree_of("MP_Cutoffs")
    off = lambda p: shorts.find_nearest(p)[3]       # noqa: E731
    length, li = ul.ring_cut(front, off)
    seams |= set(length)
    info["lengthwise"] = li
    # the badge's face: on the outer half of the middle section (farther from the shorts than the band's mid-thickness),
    # the nearest rows outside the badge's height and its stitch margin, centred on the band (or its outermost rows)
    ring = sorted({v for e in mid for v in e.verts}, key=lambda v: v.co.z)
    far = max(off(v.co) for v in ring)
    face = [v for v in ring if off(v.co) > far - BAND_T / 2]
    zc, half = (face[0].co.z + face[-1].co.z) / 2, (23.5 / 2 + 4.0) * ml.MM
    lo = max((v for v in face if v.co.z <= zc - half), key=lambda v: v.co.z, default=face[0])
    hi = min((v for v in face if v.co.z >= zc + half), key=lambda v: v.co.z, default=face[-1])
    bset = set(badge)
    for v in (lo, hi):
        e = next(x for x in v.link_edges if x not in mid)
        seams |= {x for x in ul.grid_loop(v, e) if all(f in bset for f in x.link_faces)}
    pieces = ul.components(badge, seams)
    assert len(pieces) == 3, f"the badge's piece cut into {len(pieces)} parts"
    outer = max(pieces, key=lambda c: sum(off(f.calc_center_median()) for f in c) / len(c))
    for f in outer:
        groups[f.index] = "badge"
    zs = [v.co.z for f in outer for v in f.verts]
    info["badge"] = dict(x_mm=round(BADGE_X * 1000, 1), faces=len(outer), rows_on_face=len(face),
                         outer_half_mm=round((face[-1].co.z - face[0].co.z) * 1000, 1),
                         face_height_mm=round((max(zs) - min(zs)) * 1000, 1),
                         piece_faces=len(badge))
    tail = [f for f in laid if f[tag] in (R["tail"], R["hole"])]
    band_tree = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in band])
    c, odd = ul.disc_cuts(tail, seams, ul.seam_cost(co, lambda p: min(1.0, band_tree.find_nearest(p)[3] / 0.003), SEAM_PEN))
    seams |= c
    info["tail_cut_edges"] = len(c)
    odd += not_discs(band, seams)
    info.update(not_discs=len(odd), straight=[R["belt"]])
    return groups, seams, {f for comp in odd for f in comp}, info


def buckle_layout(bm, laid, co, tag):
    return all_groups(bm, tag), set(), set(laid), dict(parts=len(ul.components(laid, set())))


def pins_layout(bm, laid, co, tag):
    groups = all_groups(bm, tag)
    seams = ul.group_seams(laid, groups, tag)
    smart = {f for f in laid if groups[f.index] in ("metal", "pin_wall")}
    odd = not_discs([f for f in laid if f not in smart], seams)
    return groups, seams, smart | {f for c in odd for f in c}, dict(faces_of_art=sum(1 for f in laid if f not in smart),
                                                                   not_discs=len(odd))


LAYOUT = {"MP_CropTop": top_layout, "MP_Cutoffs": cutoffs_layout, "MP_PocketEdges": panels_layout,
          "MP_CoinPocket": panels_layout, "MP_Fly": panels_layout, "MP_Yoke": panels_layout,
          "MP_BackPockets": panels_layout, "MP_Loops": loops_layout, "MP_PocketBags": panels_layout,
          "MP_Fringe": fringe_layout, "MP_Belt": belt_layout, "MP_Buckle": buckle_layout, "MP_Pins": pins_layout}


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


def region_of(o):
    vals = [0] * len(o.data.polygons)
    o.data.attributes[TAG].data.foreach_get("value", vals)
    return vals


SPEC = {o.name: len(o.data.polygons) for o in objs}            # every face laid out: nothing mirrored
LAID = {o.name: [i for i, r in enumerate(region_of(o)) if r not in WALLS] for o in objs}
FACE_GROUP, INFO = {}, {}
label = lambda name: name[len("MP_"):]          # noqa: E731

if "--check" in ARGS:                            # the gate on the saved UVs, nothing laid out (uv-layout.md: re-gate)
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes[ATTR].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in range(len(vals))}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=label)
    print("OUT check", json.dumps({k: v for k, v in report.items() if k != "pieces"}))
    if "report" in OPT:
        Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    sys.exit(0)

FACE_GROUP, INFO = ul.lay_out(objs, LAID, LAYOUT, TAG, DENSITY, grain=GRAIN, info=INFO)

UNITS = {}                                       # the raised panels' walls, as strips along their outlines
for o in objs:
    if len(LAID[o.name]) == len(o.data.polygons):
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    tl_ = bm.faces.layers.int[TAG]
    walls = [f for f in bm.faces if f[tl_] in WALLS]
    tops = [f for f in bm.faces if f[tl_] not in WALLS]
    UNITS[o.name], INFO[o.name]["walls"] = ul.wall_strips(walls, tops, uvl, DENSITY["wall"], WALL_SEG)
    bm.to_mesh(o.data)
    bm.free()
    print(f"OUT {o.name}: walls", INFO[o.name]["walls"])

REG = {o.name: region_of(o) for o in objs}
pk = ul.pack_outlines(objs, LAID, lambda o, fs: (o.name in GRAIN and FACE_GROUP[o.name][fs[0].index] != "wall"
                                                 and REG[o.name][fs[0].index] not in STRAIGHT),
                      MARGIN_PX / SIZE, rotate_method="AXIS_ALIGNED", units=lambda o: UNITS.get(o.name, []))
INFO["pack"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in pk.items()}
print("OUT pack", INFO["pack"])
for o in objs:
    moved, left = ul.unflip(o, SPEC[o.name])
    if moved or left:
        INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    me = o.data
    attr = me.attributes.get(ATTR) or me.attributes.new(ATTR, "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name][i]) for i in range(len(me.polygons))])

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=label)
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, json.dumps(info)[:600])
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(report, info=INFO), indent=1, default=str), encoding="utf-8")
print("OUT report written", REPORT)
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
