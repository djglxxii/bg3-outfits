"""Aerobics Instructor Outfit, stage 5: UVs for the leotard item's one 2048 texture set (plan §5.6).

The leotard and the belt lay out their left halves (faces 0..nl-1: the create scripts build left first) and
their right halves copy those UVs face for face (uvlib.mirror_uvs). The buckle and the back slider are laid out
whole, on their own texels (plan §5.6: "Unique UVs only on the buckle and back slider").

Seams (plan §5.6, "seams at real seams"), cut as a leotard is sewn: a front and a back panel per side.
- the side seam, from the underarm to the top of the leg opening, along the body's side (the azimuth round the
  torso axis interpolated between the two ends). The belt covers it at the waist;
- the shoulder seam across the strap, where the shoulder is highest;
- the gusset seam across the crotch at its narrowest, under the body;
- a waist seam round the shell at the belt's mid-height, hidden under the belt (12.5 mm from either edge of the
  band). It is not on the real garment; it splits each strap-to-crotch panel, which packed into 22% of the map
  (2,588 texels/m) on its own [measured, first run];
- the centre front and back are the mirror line: the halves meet there with mirrored UVs;
- the turned edges: the shell, the binding band and the rim are one surface (no seam at the band's stitch line or
  the fold); the facing, out of sight inside the edge, is cut off along the rim and laid out at low density.
  The side, shoulder and gusset seams go on through the rim and the facing, so the facings are strips;
- the belt: its outside and walls are one strip, its inside (against the leotard) another;
- the buckle and slider: smart projection.

Relative texel density per group [mine]: the leotard's outside, rim, the belt's outside and walls, buckle and
slider 1.0; facings and the belt's inside 0.3 (Dorothy's facings and undersides). Islands keep the knit's
grain upright (uvlib.orient_islands) and pack without rotation, 8 px apart at 2048 [mine; Dorothy 12 at 4096].

The face attribute AER_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only the
UV map, seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/uv_aerobics_leotard.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
  python tools/uv_aerobics_leotard.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["cloth", "vinyl", "hidden"]
GROUP_COLOURS = {"cloth": (226, 72, 140), "vinyl": (130, 80, 220), "hidden": (70, 110, 200)}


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
SIZE, MARGIN_PX = 2048, 8                      # plan §5.6 (one 2048 set); margin [mine]
DENSITY = dict(cloth=1.0, vinyl=1.0, hidden=0.3)     # [mine]
SMART_ANGLE = math.radians(45)                  # buckle and slider (Dorothy's metal)
SEAM_PEN = 30                                   # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
Z_BIN = 0.005
BELT_INSIDE = -0.5                              # belt faces whose normal points this far toward the waist axis

# groups: one group, {region tag: group} or "belt" (by facing). joined: region pairs that are one surface.
PIECES = {
    # shell 1, binding band 2, rim 3, facing 4 (create_aerobics_leotard.py)
    "AER_Leotard": dict(groups={1: "cloth", 2: "cloth", 3: "cloth", 4: "hidden"}, joined=[(1, 2), (2, 3), (1, 3)],
                        seams="leotard"),
    "AER_Belt": dict(groups="belt"),
    "AER_Buckle": dict(groups="vinyl", smart=True),      # frame 1, panel 2
    "AER_Slider": dict(groups="vinyl", smart=True),
}
UNIQUE = {"AER_Buckle", "AER_Slider"}


def split_spec(o):
    """split_faces spec from the face order: left faces first, then their mirrors (centres within 3 mm)."""
    if o.name in UNIQUE:
        return (0, 0)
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


def leotard_seams(bm, laid, co, tag, nl):
    """The side, shoulder and gusset seams of the left half, each from free edge to free edge (or the
    midline) through rims and facings. Returns (edges, info)."""
    laid_set = set(laid)
    # the facings' free edges: the mesh's only boundary; one loop per edge chain on the left
    adj = defaultdict(set)
    for e in bm.edges:
        if e.is_boundary and e.link_faces[0] in laid_set:
            a, b = (v.index for v in e.verts)
            adj[a].add(b)
            adj[b].add(a)
    seen, loops = set(), {}
    for s in adj:
        if s in seen:
            continue
        comp, stack = [], [s]
        seen.add(s)
        while stack:
            v = stack.pop()
            comp.append(v)
            for u in adj[v] - seen:
                seen.add(u)
                stack.append(u)
        kind = ("leg" if max(co[i].z for i in comp) < 1.25 else
                "neck" if any(abs(co[i].x) < 1e-6 for i in comp) else "arm")
        assert kind not in loops, f"two {kind} loops"
        loops[kind] = comp
    assert set(loops) == {"leg", "neck", "arm"}, sorted(loops)
    shell_v = {v.index for f in bm.faces if f[tag] in (1, 2) for v in f.verts}
    rim_v = {v.index for f in bm.faces if f[tag] == 3 for v in f.verts}
    edge_v = shell_v & rim_v                     # the shell's edges, where the rims start

    ys = defaultdict(list)
    for i in shell_v:
        ys[int(math.floor(co[i].z / Z_BIN))].append(co[i].y)
    yc_bin = {k: 0.5 * (max(v) + min(v)) for k, v in ys.items()}
    keys = sorted(yc_bin)

    def yc(z):
        k = int(math.floor(z / Z_BIN))
        return yc_bin[k] if k in yc_bin else yc_bin[min(keys, key=lambda j: abs(j - k))]

    def az(p):
        return math.atan2(p.x, p.y - yc(p.z))

    graph = ul.edge_graph(laid)
    info, seams = {}, set()

    # side seam: underarm to the top of the leg opening
    ua = min(loops["arm"], key=lambda i: co[i].z)
    hip = max(loops["leg"], key=lambda i: co[i].z)
    a0, a1, z0, z1 = az(co[ua]), az(co[hip]), co[ua].z, co[hip].z

    def side_pen(p):
        t = min(1.0, max(0.0, (p.z - z0) / (z1 - z0)))
        return min(1.0, abs(az(p) - (a0 + (a1 - a0) * t)) / 0.25)
    side = ul.dijkstra(graph, [ua], [hip], path_cost(co, side_pen))
    seams |= set(side)
    info["side_seam"] = dict(edges=len(side), underarm=[round(c, 4) for c in co[ua]], hip=[round(c, 4) for c in co[hip]],
                             azimuth_deg=[round(math.degrees(a0), 1), round(math.degrees(a1), 1)])

    # shoulder seam: across the strap at the shoulder's highest point
    strap = [i for i in edge_v if co[i].z > 1.40 and co[i].x > 0.05]
    top = max(strap, key=lambda i: co[i].z)
    y0 = co[top].y

    def near_plane(loop):
        return min((i for i in loop if co[i].z > 1.40), key=lambda i: abs(co[i].y - y0))
    n0, n1 = near_plane(loops["neck"]), near_plane(loops["arm"])
    shoulder = ul.dijkstra(graph, [n0], [n1], path_cost(co, lambda p: min(1.0, abs(p.y - y0) / 0.004)))
    seams |= set(shoulder)
    info["shoulder_seam"] = dict(edges=len(shoulder), at_y=round(y0, 4), top=[round(c, 4) for c in co[top]])

    # gusset seam: across the crotch where it is narrowest, from the leg's facing edge to the midline
    leg_edge = [i for i in edge_v if co[i].z < 1.0 and co[i].x > 1e-6]
    narrow = min(leg_edge, key=lambda i: co[i].x)
    yg = co[narrow].y
    src = min((i for i in loops["leg"] if co[i].z < 1.0), key=lambda i: abs(co[i].y - yg))
    mid = [i for i in shell_v if abs(co[i].x) < 1e-6 and co[i].z < 1.0]
    gusset = ul.dijkstra(graph, [src], mid, path_cost(co, lambda p: min(1.0, abs(p.y - yg) / 0.004)))
    seams |= set(gusset)
    info["gusset_seam"] = dict(edges=len(gusset), at_y=round(yg, 4), half_width_mm=round(co[narrow].x * 1000, 1))

    # waist seam: round the shell at the belt's mid-height, centre front to centre back, under the belt
    belt = bpy.data.objects["AER_Belt"].data.vertices
    zb = 0.5 * (min(v.co.z for v in belt) + max(v.co.z for v in belt))
    shell_graph = ul.edge_graph([f for f in laid if f[tag] in (1, 2)])
    mids = [i for i in shell_v if abs(co[i].x) < 1e-6 and abs(co[i].z - zb) < 0.02]
    front = min((i for i in mids if co[i].y > 0), key=lambda i: abs(co[i].z - zb))
    back = min((i for i in mids if co[i].y < 0), key=lambda i: abs(co[i].z - zb))
    waist = ul.dijkstra(shell_graph, [front], [back], path_cost(co, lambda p: min(1.0, abs(p.z - zb) / 0.003)))
    seams |= set(waist)
    wz = [co[v.index].z for e in waist for v in e.verts]
    info["waist_seam"] = dict(edges=len(waist), belt_mid_z=round(zb, 4),
                              z_range_mm=[round((min(wz) - zb) * 1000, 1), round((max(wz) - zb) * 1000, 1)])
    return seams, info


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections["AER_Leotard"].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collection differ: {sorted(coll ^ set(PIECES))}"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

SPEC = {o.name: split_spec(o) for o in objs}
LAID = {o.name: ul.split_faces(len(o.data.polygons), SPEC[o.name])[0] for o in objs}
FACE_GROUP, INFO = {}, {}
leo_tree = BVHTree.FromObject(bpy.data.objects["AER_Leotard"], bpy.context.evaluated_depsgraph_get(),
                              deform=False)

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
    tag = bm.faces.layers.int.get("AER_Region")
    laid = [bm.faces[i] for i in LAID[o.name]]
    laid_set = set(laid)
    co = {v.index: v.co.copy() for v in bm.verts}
    for e in bm.edges:
        e.seam = False

    g = cfg["groups"]
    if g == "belt":                             # the inside faces the waist axis
        yb = 0.5 * (max(v.co.y for v in bm.verts) + min(v.co.y for v in bm.verts))
        groups = {}
        for f in laid:
            c = f.calc_center_median()
            out = Vector((c.x, c.y - yb, 0)).normalized()
            groups[f.index] = "hidden" if f.normal.dot(out) < BELT_INSIDE else "vinyl"
    else:
        groups = {f.index: (g if isinstance(g, str) else g[f[tag]]) for f in laid}

    edges = {e for f in laid for e in f.edges}
    seams = set()
    joined = {frozenset(p) for p in cfg.get("joined", [])}
    for e in edges:
        lf = [f for f in e.link_faces if f in laid_set]
        if len(lf) == 2 and (groups[lf[0].index] != groups[lf[1].index]
                             or (lf[0][tag] != lf[1][tag] and frozenset((lf[0][tag], lf[1][tag])) not in joined)):
            seams.add(e)
    info["region_seams"] = len(seams)
    if cfg.get("seams") == "leotard":
        s, si = leotard_seams(bm, laid, co, tag, SPEC[o.name])
        seams |= s
        info.update(si)

    smart = set(laid) if cfg.get("smart") else set()
    if not smart:
        # anything still not a disc opens along the side nearest the leotard (belt) or the shortest path
        pen = (lambda p: min(1.0, leo_tree.find_nearest(p)[3] / 0.004)) if o.name == "AER_Belt" else (lambda p: 0.0)
        cut, odd = ul.disc_cuts(laid, seams, path_cost(co, pen))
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
    # the knit's grain and the belt's length keep the garment's vertical up the map (hardware has none)
    info["oriented"] = ul.orient_islands([i for i in isl if not any(f.index in smart_idx for f in i)], uvl)
    ul.scale_islands(isl, uvl, groups, DENSITY)
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    info["islands"] = len(isl)
    info["smart_faces"] = len(smart_idx)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: laid out {len(LAID[o.name])} faces, {len(isl)} islands", info)

# pack every laid-out island of the item into one square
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
bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=False, scale=True, merge_overlap=False,
                        margin_method="FRACTION", margin=MARGIN_PX / SIZE, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
for o in objs:
    o.select_set(False)

# flipped export triangles, then the mirrored halves and the group attribute
for o in objs:
    moved, left = ul.unflip(o, SPEC[o.name])
    if moved or left:
        INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    spec = SPEC[o.name]
    rg = {}
    if isinstance(spec, int):
        fb, rg = ul.mirror_uvs(o, spec, FACE_GROUP[o.name])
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
if "report" in OPT:
    Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
