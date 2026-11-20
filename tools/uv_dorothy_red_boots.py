"""Dorothy's Red Boots, stage 5: UVs for one 2048 texture set (the stage-1 plan, 2026-11-20: one 2048 set
[mine]; the lace-ups use 4096 because the user chose it for their detail, and this patent boot is plain).

Both boots share the atlas, as the lace-up boots and vanilla HUM_F footwear do (tools/uv_dorothy_boots.py):
the left boot is unwrapped and packed, the right gets the same UVs mirrored. Bake detail from the left boot.

Seams. The references show no seams on the shaft or vamp (patent pull-on boots), so the upper is cut only
where it must be:
- upper: the collar fold, which separates the turned-in lining (DOR_Region 6 from
  create_dorothy_red_boots.py), and a centre-back seam from the lining's edge over the roll and down the
  back to the insole, where a boot like this is stitched
- sole: between its colours and parts, so each is an island of its own: the black edge in front of the
  heel breast, the red edge behind it, the footbed and the underside
- heel block: the red cover, the black top-lift's sides and its tread, and the hidden top under the sole;
  the cover and the top-lift's sides are rings, cut at the centre back
Relative texel density per group (my choice, as the lace-ups'): what shows close up 1.0, the lining and
the tread less, the footbed and the hidden heel top least. Islands are scaled to their group's density,
then packed together (free rotation: patent leather has no grain; 6 px margins at 2048, the lace-ups' 12 at
4096).

The face attribute DOR_UVGroup records each face's group for the texture stage (GROUPS order). Changes only
the UV map, seams and that attribute. Rerun after create_dorothy_red_boots.py and skin_dorothy_red_boots.py.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/uv_dorothy_red_boots.py -- [--save | --save-as=<preview.blend>] [--report=<json>]
      [--layout=<json>]
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (the garment-independent steps; references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = 2048, 6
PIECES = ["DOR_RedBootUpper", "DOR_RedBootSole"]
GROUPS = ["upper", "lining", "edge", "edge_heel", "footbed", "underside", "heel", "toplift", "heel_top"]
DENSITY = dict(upper=1.0, lining=0.5, edge=1.0, edge_heel=1.0, footbed=0.2, underside=0.5, heel=1.0, toplift=0.6,
               heel_top=0.1)
REGIONS = dict(none=0, edge=1, under=2, footbed=3, heel=4, toplift=5, lining=6)   # create_dorothy_red_boots.py
SOLE_GROUP = {REGIONS["edge"]: "edge", REGIONS["heel"]: "edge_heel", REGIONS["footbed"]: "footbed",
              REGIONS["under"]: "underside"}
Z_BIN = 0.002


def back_line_cost(co, faces):
    """A seam cost that keeps a path on the centre back: length times a penalty for leaving the x of the
    rearmost vertex at that height."""
    bins = defaultdict(list)
    for f in faces:
        for v in f.verts:
            bins[int(math.floor(v.co.z / Z_BIN))].append(v.co)
    back_x = {k: min(ps, key=lambda p: p.y).x for k, ps in bins.items()}

    def cost(v, u):
        p = co[u]
        x0 = back_x.get(int(math.floor(p.z / Z_BIN)), p.x)
        return (co[v] - p).length * (1 + 20 * abs(p.x - x0) / 0.005)
    return cost


def upper_layout(bm, lf):
    tag = bm.faces.layers.int.get("DOR_Region")
    groups = {f: "lining" if f[tag] == REGIONS["lining"] else "upper" for f in lf}
    edges = {e for f in lf for e in f.edges}
    seams = {e for e in edges if len({groups[f] for f in e.link_faces if f in groups}) > 1}
    co = {v.index: v.co.copy() for f in lf for v in f.verts}
    bnd = [e for e in edges if sum(1 for f in e.link_faces if f in groups) == 1]
    bverts = {v.index for e in bnd for v in e.verts}
    top = {i for i in bverts if co[i].z > 0.2}           # the lining's open edge, inside the collar
    bottom = bverts - top                                # the insole line
    adj = ul.edge_graph(lf)
    cost = back_line_cost(co, lf)
    start = min(top, key=lambda i: co[i].y)
    end = min(bottom, key=lambda i: co[i].y)
    back = set(ul.dijkstra(adj, [start], [end], cost))
    seams |= back
    cut, odd = ul.disc_cuts(lf, seams, cost)
    seams |= cut
    info = dict(back_seam_edges=len(back), extra_cuts=len(cut), not_discs=len(odd),
                back_seam_top=[round(c, 4) for c in co[start]], back_seam_bottom=[round(c, 4) for c in co[end]])
    return groups, seams, info


def sole_layout(bm, lf):
    """The sole and the heel block are separate shells (create_dorothy_red_boots.py adds the heel to the sole
    part); the heel lies wholly behind the heel breast, the sole runs to the toe."""
    tag = bm.faces.layers.int.get("DOR_Region")
    parent = {f.index: f.index for f in lf}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    by_vert = defaultdict(list)
    for f in lf:
        for v in f.verts:
            by_vert[v.index].append(f.index)
    for fs in by_vert.values():
        for g in fs[1:]:
            parent[find(g)] = find(fs[0])
    shells = defaultdict(list)
    for f in lf:
        shells[find(f.index)].append(f)
    assert len(shells) == 2, f"sole: {len(shells)} shells, expected the sole and the heel"
    sole_f, heel_f = sorted(shells.values(), key=lambda fs: -max(f.calc_center_median().y for f in fs))
    groups = {f: SOLE_GROUP[f[tag]] for f in sole_f}
    for f in heel_f:
        if f[tag] == REGIONS["toplift"]:
            groups[f] = "toplift"
        elif len(f.verts) == 3 and f.normal.z > 0.9:
            groups[f] = "heel_top"
        else:
            groups[f] = "heel"
    edges = {e for f in lf for e in f.edges}
    seams = {e for e in edges if len({groups[f] for f in e.link_faces if f in groups}) > 1}
    # the top-lift's tread apart from its sides (a sharp corner): the faces facing down
    tread = {f for f in heel_f if groups[f] == "toplift" and f.normal.z < -0.9}
    seams |= {e for e in edges if sum(1 for f in e.link_faces if f in tread) == 1
              and sum(1 for f in e.link_faces if f in groups) == 2}
    co = {v.index: v.co.copy() for f in lf for v in f.verts}
    cut, odd = ul.disc_cuts(lf, seams, back_line_cost(co, heel_f))
    seams |= cut
    return groups, seams, dict(sole_faces=len(sole_f), heel_faces=len(heel_f), ring_cuts=len(cut), not_discs=len(odd))


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
objs = [bpy.data.objects[n] for n in PIECES]
for o in bpy.context.view_layer.objects:
    o.select_set(False)
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

LEFT, FACE_GROUP, INFO = {}, {}, {}
for o in objs:
    n = len(o.data.polygons)
    nl = sum(1 for p in o.data.polygons if p.center.x > 0)
    assert all(p.center.x > 0 for p in o.data.polygons[:nl]) and nl * 2 == n, f"{o.name}: left faces not first"
    LEFT[o.name] = nl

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
    layout = upper_layout if o.name == "DOR_RedBootUpper" else sole_layout
    groups, seams, INFO[o.name] = layout(bm, lf)
    for e in seams:
        e.seam = True
    groups = {f.index: g for f, g in groups.items()}    # BMesh faces go stale across operators
    for f in bm.faces:
        f.select_set(f.index < nl)
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=20,
                      no_flip=True)
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    lf = [bm.faces[i] for i in range(nl)]
    isl = ul.islands(bm, lf, uvl)
    folded = ul.folded_islands(isl, uvl)
    if folded:                                      # re-unwrap folded islands by angle
        for f in bm.faces:
            f.select_set(f.index in set(folded))
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=True, margin=0.0)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        lf = [bm.faces[i] for i in range(nl)]
        isl = ul.islands(bm, lf, uvl)
        INFO[o.name]["reunwrapped_faces"] = len(folded)
        INFO[o.name]["still_folded"] = len(ul.folded_islands(isl, uvl))
    ul.scale_islands(isl, uvl, groups, DENSITY)
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    INFO[o.name]["islands"] = len(isl)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: unwrapped {nl} left faces, {len(isl)} islands, seams {len(seams)}", INFO[o.name])

# pack every left island of both pieces into one square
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

for o in objs:
    moved, left = ul.unflip(o, LEFT[o.name])
    if moved or left:
        INFO[o.name]["unflip_moves"], INFO[o.name]["flipped_after"] = moved, left
        print(f"OUT {o.name}: moved {moved} UV corners to unflip export triangles; {left} still flipped")

# the right boot: right face nl + i was built as left face i mirrored, its vertex order reversed
for o in objs:
    fb, rg = ul.mirror_uvs(o, LEFT[o.name], FACE_GROUP[o.name])
    me = o.data
    attr = me.attributes.get("DOR_UVGroup") or me.attributes.new("DOR_UVGroup", "INT", "FACE")
    vals = [GROUPS.index(FACE_GROUP[o.name][i]) if i < LEFT[o.name] else GROUPS.index(rg[i])
            for i in range(len(me.polygons))]
    attr.data.foreach_set("value", vals)
    INFO[o.name]["right_interpolated_faces"] = fb
    print(f"OUT {o.name}: right boot copied, {fb} faces interpolated")

report, layout = ul.uv_report(objs, LEFT, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[4:])
print("OUT report", json.dumps(report, indent=1))
if "report" in OPT:
    Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if "save-as" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(OPT["save-as"]).resolve()), copy=True)
    print("OUT saved a copy", OPT["save-as"])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
