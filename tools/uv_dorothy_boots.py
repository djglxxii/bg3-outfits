"""Dorothy boots, stage 5: UVs for one 4096 texture set (the user chose 4096 and smooth leather, 2026-11-18).

Both boots share the atlas. The left boot is unwrapped and packed, and the right boot gets the same UVs
mirrored, as vanilla HUM_F footwear Leather_C to _F, Camp Deva, Phantom of Ruins and Tifa's boots do
(checked 2026-11-18: 63-100% of mirrored vertices share UVs). Bake detail from the left boot only.

Seams follow the photo's real seams (art/source/reference/combat-boot-style.webp):
- upper: the back seam, the vamp seams from the throat (under the lace facings' tip) down to the welt
  on both sides, and the collar fold, which separates the turned-in lining
- sole: footbed | swept band (welt ledge, rope bead, stripe, outsole side) | underside, with the band cut
  at the back of the heel and the tip of the toe
- facings and straps: their sharp edges (tops, walls and undersides apart)
- eyelets, hooks, rivets and laces: smart projection; they are a few texels across

Relative texel density per group (my choice, not the user's): what shows up close gets 1.0, the
lining, tread and small parts less, the footbed and strap undersides (hidden) least. Islands are scaled
to their group's density, then all packed together (rotation allowed, 12 px margins at 4096).

The face attribute DOR_UVGroup records each face's group for the texture stage (GROUPS order).
Changes only the UV map, seams and that attribute; weights and geometry are untouched. Rerun after
create_dorothy_boots.py (and skin_dorothy_boots.py).

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/uv_dorothy_boots.py -- [--save] [--report=<json>] [--layout=<json>]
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (the garment-independent steps; references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = 4096, 12
PIECES = ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"]
GROUPS = ["upper", "lining", "band", "footbed", "underside", "facings", "facings_under", "metal", "laces"]
DENSITY = dict(upper=1.0, lining=0.5, band=1.0, footbed=0.2, underside=0.5, facings=1.0, facings_under=0.25,
               metal=0.6, laces=0.6)
VAMP_BACK = 0.015      # the vamp seams meet the welt this far behind the throat (the photo's slant)
Z_BIN = 0.002
REGIONS = dict(none=0, rope=1, stripe=2, outsole=3, welt=4)   # create_dorothy_boots.py
PROFILE_BANDS = ["none", "welt", "welt"] + ["rope"] * 7 + ["stripe"] + ["outsole"] * 4    # likewise
dijkstra, graph, uv_area = ul.dijkstra, ul.edge_graph, ul.uv_area


def zbin(z):
    return int(math.floor(z / Z_BIN))


# ----------------------------------------------------------------------------------- seams and groups
def upper_layout(bm, lf, facings_tip, facings_strips):
    """Groups (upper | lining) and seams for the left upper: collar fold, back seam, vamp seams, tongue."""
    co = {v.index: v.co.copy() for f in lf for v in f.verts}
    adj = graph(lf)
    edges = {e for f in lf for e in f.edges}
    bnd = [e for e in edges if sum(1 for f in e.link_faces if f in lf) == 1]
    bverts = {v.index for e in bnd for v in e.verts}
    collar = {i for i in bverts if co[i].z > 0.15}
    bottom = bverts - collar
    bins = defaultdict(list)
    for i, p in co.items():
        bins[zbin(p.z)].append(p)
    axis = {k: (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps)) for k, ps in bins.items()}
    back_x = {k: min(ps, key=lambda p: p.y).x for k, ps in bins.items()}

    def inward(f):
        c, n = f.calc_center_median(), f.normal
        ax, ay = axis[zbin(c.z)]
        return n.x * (c.x - ax) + n.y * (c.y - ay) < 0 and c.z > 0.12

    # the lining: inward faces grown from the collar's open edge, up to the fold
    seeds = [f for e in bnd if all(v.index in collar for v in e.verts) for f in e.link_faces if f in lf]
    lining, stack = set(), [f for f in seeds if inward(f)]
    while stack:
        f = stack.pop()
        if f in lining:
            continue
        lining.add(f)
        for e in f.edges:
            for g in e.link_faces:
                if g in lf and g not in lining and inward(g):
                    stack.append(g)
    seams = {e for e in edges if sum(1 for f in e.link_faces if f in lining) == 1
             and sum(1 for f in e.link_faces if f in lf) == 2}

    # back seam: from the lip's back point over the fold and down the back to the heel's bottom edge
    def back_cost(v, u):
        p = co[u]
        return (co[v] - p).length * (1 + 20 * abs(p.x - back_x[zbin(p.z)]) / 0.005)
    start = min(collar, key=lambda i: co[i].y)
    end = min(bottom, key=lambda i: co[i].y)
    seams |= set(dijkstra(adj, [start], [end], back_cost))

    # vamp seams: from the throat (nearest the lace facings' front tip) down each side to the welt
    throat = min(co, key=lambda i: (co[i] - facings_tip).length)
    y_t = co[throat].y - VAMP_BACK
    near = [i for i in bottom if abs(co[i].y - y_t) < 0.012]
    x_mid = sum(co[i].x for i in near) / len(near)
    ends = [min((i for i in bottom if (co[i].x - x_mid) * s > 0), key=lambda i: abs(co[i].y - y_t)) for s in (1, -1)]
    length = lambda v, u: (co[v] - co[u]).length
    vamp = [dijkstra(adj, [throat], [b], length) for b in ends]
    for path in vamp:
        seams |= set(path)

    # tongue seams: from the throat up under each lace facing to the collar fold (hidden by the facings).
    # This also parts the quarters at the back seam, as a real boot is cut.
    fold = {v.index for e in seams if sum(1 for f in e.link_faces if f in lining) == 1 for v in e.verts}
    tongue = []
    for strip in facings_strips:
        def tongue_cost(v, u, strip=strip):
            d = strip.find_nearest(co[u])[3]
            return (co[v] - co[u]).length * (1 + 30 * max(0.0, d - 0.004) / 0.005)
        path = dijkstra(adj, [throat], fold, tongue_cost)
        seams |= set(path)
        # how far each tongue seam edge's midpoint lies from the nearest facing or strap (hidden if small)
        gaps = sorted(all_facings.find_nearest((e.verts[0].co + e.verts[1].co) / 2)[3] * 1000 for e in path)
        tongue.append(dict(edges=len(path), facing_gap_mm_median=round(gaps[len(gaps) // 2], 1),
                           facing_gap_mm_max=round(gaps[-1], 1), over_6mm=sum(1 for g in gaps if g > 6)))
    groups = {f: "lining" if f in lining else "upper" for f in lf}
    lz = [f.calc_center_median().z for f in lining] or [0]
    info = dict(lining_faces=len(lining), lining_z=[round(min(lz), 4), round(max(lz), 4)], throat=[round(c, 4) for c in co[throat]],
                vamp_ends=[[round(c, 4) for c in co[b]] for b in ends], tongue_seam_edges=tongue,
                seam_edges=len(seams))
    return groups, seams, info


def sole_layout(bm, lf):
    """Groups (band | footbed | underside) and seams for the left sole; the band cut at heel and toe.
    build_sole writes the swept band first, station by station (PROFILE_BANDS per station), then the
    footbed and the underside; the underside's lug bars carry the outsole tag too, so order decides."""
    tag = bm.faces.layers.int.get("DOR_Region")
    spans = len(PROFILE_BANDS)
    stations = sum(1 for f in lf if f[tag] == REGIONS["stripe"])
    for j in range(stations):
        for k in range(spans):
            assert lf[j * spans + k][tag] == REGIONS[PROFILE_BANDS[k]], "sole face order changed"
    groups = {}
    for i, f in enumerate(lf):
        if i < stations * spans:
            groups[f] = "footbed" if PROFILE_BANDS[i % spans] == "none" else "band"
        else:
            groups[f] = "footbed" if f[tag] == REGIONS["none"] else "underside"
    edges = {e for f in lf for e in f.edges}
    seams = {e for e in edges if len({groups[f] for f in e.link_faces if f in lf}) > 1}
    # the photo's grey stripe and black outsole are separate parts: seam between them
    span = {f: i % spans for i, f in enumerate(lf[:stations * spans])}
    stripe, first_out = PROFILE_BANDS.index("stripe"), PROFILE_BANDS.index("outsole")
    seams |= {e for e in edges if {span.get(f) for f in e.link_faces if f in lf} == {stripe, first_out}}
    band = [f for f in lf if groups[f] == "band"]
    vb = {v.index for f in band for v in f.verts}
    top = {v.index for f in lf if groups[f] == "footbed" for v in f.verts} & vb
    low = {v.index for f in lf if groups[f] == "underside" for v in f.verts} & vb
    co = {v.index: v.co.copy() for f in lf for v in f.verts}
    adj = graph(band, vb)
    cuts = []
    for pick in (min, max):                       # the back of the heel, the tip of the toe
        s = pick(top, key=lambda i: co[i].y)
        x0 = co[s].x
        cost = lambda v, u, x0=x0: (co[v] - co[u]).length * (1 + 20 * abs(co[u].x - x0) / 0.005)
        path = dijkstra(adj, [s], low, cost)
        seams |= set(path)
        cuts.append(len(path))
    return groups, seams, dict(band_cut_edges=cuts)


def lace_facings(bm, lf):
    """The lace facings' frontmost point (the throat), a BVH of the facings on each side of the lacing
    (split at the throat's x), and one of all facings and straps. Straps are told apart by the pose
    scripts' labels."""
    def strap(p):
        x, y, z = abs(p.x), p.y, p.z
        return (z > 0.17 and y < -0.07) or (y < -0.06 and z < 0.125) or (0.135 < z < 0.175 and y < 0.0 and x > 0.11)
    keep = [f for f in lf if not strap(f.calc_center_median())]
    tip = max((v.co.copy() for f in keep for v in f.verts), key=lambda p: p.y)

    def bvh(faces):
        vs = sorted({v for f in faces for v in f.verts}, key=lambda v: v.index)
        idx = {v.index: k for k, v in enumerate(vs)}
        return BVHTree.FromPolygons([v.co.copy() for v in vs], [[idx[v.index] for v in f.verts] for f in faces])
    sides = [[f for f in keep if (f.calc_center_median().x - tip.x) * s > 0] for s in (1, -1)]
    return tip, [bvh(s) for s in sides], bvh(lf), [len(s) for s in sides]


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
objs = [bpy.data.objects[n] for n in PIECES]
for o in bpy.context.view_layer.objects:
    o.select_set(False)
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

LEFT = {}            # piece -> number of left faces (left faces come first: create_dorothy_boots.py)
FACE_GROUP = {}      # piece -> {face index: group}
INFO = {}
tip = None
for o in objs:
    n = len(o.data.polygons)
    nl = sum(1 for p in o.data.polygons if p.center.x > 0)
    assert all(p.center.x > 0 for p in o.data.polygons[:nl]) and nl * 2 == n, f"{o.name}: left faces not first"
    LEFT[o.name] = nl

# the facings' tip (for the throat) before anything is edited
fac = bpy.data.objects["DOR_BootFacings"]
bmf = bmesh.new()
bmf.from_mesh(fac.data)
bmf.faces.ensure_lookup_table()
tip, strips, all_facings, side_sizes = lace_facings(bmf, [bmf.faces[i] for i in range(LEFT[fac.name])])
bmf.free()
print("OUT lace facing faces per side:", side_sizes)

for o in objs:
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    me = o.data
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    nl = LEFT[o.name]
    lf = [bm.faces[i] for i in range(nl)]
    for e in bm.edges:
        e.seam = False
    if o.name == "DOR_BootUpper":
        groups, seams, INFO[o.name] = upper_layout(bm, set(lf), tip, strips)
    elif o.name == "DOR_BootSole":
        groups, seams, INFO[o.name] = sole_layout(bm, lf)
    elif o.name == "DOR_BootFacings":
        groups = {f: "facings" for f in lf}
        seams = {e for f in lf for e in f.edges if not e.smooth}
    else:
        groups = {f: "metal" if o.name == "DOR_BootEyelets" else "laces" for f in lf}
        seams = set()
    for e in seams:
        e.seam = True
    groups = {f.index: g for f, g in groups.items()}    # BMesh faces go stale across operators
    for f in bm.faces:
        f.select_set(f.index < nl)
    bmesh.update_edit_mesh(me)
    if o.name in ("DOR_BootEyelets", "DOR_BootLaces"):
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), margin_method="FRACTION", island_margin=0.0,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    else:
        bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=20,
                          no_flip=True)
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    lf = [bm.faces[i] for i in range(nl)]
    isl = ul.islands(bm, lf, uvl)
    # islands the minimum-stretch unwrap folded (the pull tab's loop): re-project them by angle
    folded = ul.stretch_outliers(isl, uvl)
    if folded:
        for f in bm.faces:
            f.select_set(f.index in set(folded))
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.smart_project(angle_limit=math.radians(50), margin_method="FRACTION", island_margin=0.0,
                                 area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        lf = [bm.faces[i] for i in range(nl)]
        isl = ul.islands(bm, lf, uvl)
        INFO.setdefault(o.name, {})["reprojected_faces"] = len(folded)
    if o.name == "DOR_BootFacings":                # strap undersides lie on the upper: hidden
        up = bpy.data.objects["DOR_BootUpper"].data
        utree = BVHTree.FromPolygons([v.co.copy() for v in up.vertices],
                                     [list(p.vertices) for p in up.polygons[:LEFT["DOR_BootUpper"]]])
        for faces in isl:
            area = sum(f.calc_area() for f in faces)
            nrm = sum((f.normal * f.calc_area() for f in faces), Vector()) / max(area, 1e-12)
            c = sum((f.calc_center_median() * f.calc_area() for f in faces), Vector()) / max(area, 1e-12)
            hit = utree.find_nearest(c, 0.004)
            if hit[0] is not None and nrm.dot(hit[1]) < -0.5:
                for f in faces:
                    groups[f.index] = "facings_under"
    ul.scale_islands(isl, uvl, groups, DENSITY)    # each island to its group's density
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    INFO.setdefault(o.name, {})["islands"] = len(isl)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: unwrapped {nl} left faces, {len(isl)} islands, seams {len(seams)}", INFO.get(o.name))

# pack every left island of all five pieces into one square
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
for o in objs:
    bm = bmesh.from_edit_mesh(o.data)
    for f in bm.faces:
        f.select_set(f.index < LEFT[o.name])
    bmesh.update_edit_mesh(o.data)
bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True,
                        merge_overlap=False, margin_method="FRACTION", margin=MARGIN_PX / SIZE,
                        shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
for o in objs:
    o.select_set(False)


# ----------------------------------------------------------------------------------- flipped triangles
for o in objs:
    moved, left = ul.unflip(o, LEFT[o.name])
    if moved or left:
        INFO[o.name]["unflip_moves"], INFO[o.name]["flipped_after"] = moved, left
        print(f"OUT {o.name}: moved {moved} UV corners to unflip export triangles; {left} still flipped")


# ----------------------------------------------------------------------------------- the right boot
# Right face nl + i was built as left face i mirrored with its vertex order reversed, by the same code
# from the other leg (create_dorothy_boots.py). The upper's clipping at the insole line makes one face
# differ in size, which ul.mirror_uvs fills from inside its UV island.
for o in objs:
    fb, rg = ul.mirror_uvs(o, LEFT[o.name], FACE_GROUP[o.name])
    me = o.data
    attr = me.attributes.get("DOR_UVGroup") or me.attributes.new("DOR_UVGroup", "INT", "FACE")
    vals = [GROUPS.index(FACE_GROUP[o.name][i]) if i < LEFT[o.name] else GROUPS.index(rg[i]) for i in range(len(me.polygons))]
    attr.data.foreach_set("value", vals)
    INFO[o.name]["right_interpolated_faces"] = fb
    print(f"OUT {o.name}: right boot copied, {fb} faces interpolated")


# ----------------------------------------------------------------------------------- report
report, layout = ul.uv_report(objs, LEFT, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[8:])
print("OUT report", json.dumps(report, indent=1))
if "report" in OPT:
    with open(OPT["report"], "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
if "layout" in OPT:
    with open(OPT["layout"], "w", encoding="utf-8") as fh:
        json.dump(layout, fh)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
