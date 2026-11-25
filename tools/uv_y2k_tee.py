"""Y2K, stage 5: UVs for the cropped tee's own texture set (plan §22).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/uv_y2k_tee.py
      -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>] [--margin=16] [--strips=0|1]
  python tools/uv_y2k_tee.py --draw <layout.json> <out.png>

The whole tee is laid out, left and right apart: the sheet's folds differ from side to side, and a white tee has little else
to see, so no half repeats the other and no mirror line runs down the chest.

Seams, where a tee is sewn: the side and shoulder seams, the armholes, the neckband's seam, each sleeve's underarm seam (a
column of the sleeve's grid, on through the turned hem's facing), the neckband's own join at the left shoulder, and the hem's
rolled edge, apart along the edge and cut at the side seams. No cut runs along a fold of cloth: the sleeve and its facing are
one island over the hem's fold, the neckband and its facing one over its top edge.

The front and back panels keep the garment's vertical up the map and the sleeves the arm's direction (the knit's wales;
uvlib.orient_islands, pinned in the pack). The neckband and the rolled edge are laid out as straight strips along their length and may turn.
Nothing else on the mesh changes: UV map, seam flags and the face attribute Y2K_UVGroup.
"""
import json
import math
import sys
from pathlib import Path

GROUPS = ["front", "back", "sleeve", "band", "bead"]
GROUP_COLOURS = {"front": (222, 96, 120), "back": (96, 140, 210), "sleeve": (110, 180, 130), "band": (235, 190, 80), "bead": (170, 120, 210)}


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
SIZE, MARGIN_PX = 4096, int(OPT.get("margin", 16))           # 16 at 4096 is 8 at 2048, the leotard's, should the map go down [mine]
DENSITY = dict(front=1.0, back=1.0, sleeve=1.0, band=1.0, bead=1.0)        # all of it shows [mine]
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review/stage5-tee-uv.json"))
NAME = "Y2K_Tee"
R = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, bead=66)         # create_y2k_tee.py
GROUP_OF = {60: "front", 61: "back", 62: "sleeve", 65: "sleeve", 63: "band", 64: "band", 66: "bead"}
STRIPS = OPT.get("strips", "1") == "1"

scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
o = bpy.data.objects[NAME]
assert {x.name for x in bpy.data.collections["Y2K_TeeItem"].objects} == {NAME}
assert o.matrix_world == o.matrix_world.Identity(4), "the script reads local coordinates as world"
for x in bpy.context.view_layer.objects:
    x.select_set(False)
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
me = o.data
bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
bm.verts.ensure_lookup_table()
bm.normal_update()
tag = bm.faces.layers.int["Y2K_Region"]
groups = {f.index: GROUP_OF[f[tag]] for f in bm.faces}
info = {}


def regions(e):
    return {f[tag] for f in e.link_faces}


def column(v, want):
    """The grid column starting at v whose edges lie inside the regions `want`: at each vertex the edge across."""
    start = [e for e in v.link_edges if len(e.link_faces) == 2 and regions(e) <= want]
    assert len(start) == 1, f"{len(start)} columns start at {tuple(round(c, 4) for c in v.co)}"
    e, path = start[0], []
    while True:
        path.append(e)
        v = e.other_vert(v)
        fe = set(e.link_faces)
        across = [x for x in v.link_edges if x is not e and len(x.link_faces) == 2 and regions(x) <= want and not (set(x.link_faces) & fe)]
        if not across:
            return path, v
        assert len(across) == 1 and len(path) < 400
        e = across[0]


seams = {e for e in bm.edges if len(e.link_faces) == 2 and groups[e.link_faces[0].index] != groups[e.link_faces[1].index]}
info["region_seam_edges"] = len(seams)


def joint(*want):
    """Vertices where these regions meet."""
    return [v for v in bm.verts if set(want) <= {f[tag] for f in v.link_faces}]


# each sleeve's underarm seam, from the armhole's lowest point to the facing's free edge
for v in joint(R["front"], R["back"], R["sleeve"]):
    if v.co.z < 1.45:
        path, end = column(v, {R["sleeve"], R["sleeve_in"]})
        assert end.is_boundary, "the underarm seam stops inside the sleeve"
        seams |= set(path)
        info.setdefault("underarm_seams", []).append([round(c, 3) for c in v.co] + [len(path)])
# the neckband's join at the left shoulder
for v in joint(R["front"], R["back"], R["band"]):
    if v.co.x > 0:
        path, end = column(v, {R["band"], R["band_in"]})
        assert end.is_boundary, "the neckband's join stops inside it"
        seams |= set(path)
        info["band_join"] = [round(c, 3) for c in v.co] + [len(path)]
# the rolled edge, at the side seams
for v in joint(R["front"], R["back"], R["bead"]):
    path, end = column(v, {R["bead"]})
    assert end.is_boundary, "the rolled edge's cut stops inside it"
    seams |= set(path)
    info.setdefault("bead_cuts", []).append([round(c, 3) for c in v.co] + [len(path)])
assert len(info["underarm_seams"]) == 2 and "band_join" in info and len(info["bead_cuts"]) == 2, info
faces = list(bm.faces)
for comp in ul.components(faces, seams):
    chi, loops = ul.cut_topology(comp, seams)
    assert chi == 1 and len(loops) == 1, f"a part of {len(comp)} faces ({groups[comp[0].index]}) is not a disc: {chi}, {len(loops)} edges"
for e in bm.edges:
    e.seam = e in seams
for f in bm.faces:
    f.select_set(True)
bmesh.update_edit_mesh(me)
bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=40, no_flip=True)

bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv.active


def straighten(isl):
    """A grid of quads (a strip with long rows) laid out as a rectangle: each column and each row gets its mean length."""
    fs = set(isl)
    idx = {isl[0]: (0, 0)}                       # face -> (row, column); corner order per face kept in `turn`
    turn = {isl[0]: 0}
    todo = [isl[0]]
    while todo:
        f = todo.pop()
        r, c = idx[f]
        ls = list(f.loops)
        for k in range(4):
            l = ls[(turn[f] + k) % 4]            # k 0: bottom, 1: right, 2: top, 3: left
            e = l.edge
            if e.seam:
                continue
            for g in e.link_faces:
                if g is f or g not in fs or g in idx:
                    continue
                d = [(-1, 0), (0, 1), (1, 0), (0, -1)][k]
                idx[g] = (r + d[0], c + d[1])
                gl = list(g.loops)
                j = next(i for i, x in enumerate(gl) if x.edge is e)
                turn[g] = (j - (k + 2)) % 4      # that edge is the neighbour's opposite side
                todo.append(g)
    assert len(idx) == len(fs) and len(set(idx.values())) == len(fs), "not a grid"
    rows = [r for r, _ in idx.values()]
    cols = [c for _, c in idx.values()]
    r0, c0 = min(rows), min(cols)
    nr, nc = max(rows) - r0 + 1, max(cols) - c0 + 1
    h = [[] for _ in range(nr)]
    w = [[] for _ in range(nc)]
    for f, (r, c) in idx.items():
        ls = list(f.loops)
        L = [ls[(turn[f] + k) % 4].edge.calc_length() for k in range(4)]
        w[c - c0] += [L[0], L[2]]
        h[r - r0] += [L[1], L[3]]
    H, W = [0.0], [0.0]
    for x in h:
        H.append(H[-1] + sum(x) / len(x))
    for x in w:
        W.append(W[-1] + sum(x) / len(x))
    for f, (r, c) in idx.items():
        r, c = r - r0, c - c0
        ls = list(f.loops)
        for k, (u, v) in enumerate(((W[c], H[r]), (W[c + 1], H[r]), (W[c + 1], H[r + 1]), (W[c], H[r + 1]))):
            ls[(turn[f] + k) % 4][uvl].uv = Vector((u, v))
    return dict(rows=nr, columns=nc, length_mm=round(W[-1] * 1000) if W[-1] > H[-1] else round(H[-1] * 1000),
                width_mm=round(min(W[-1], H[-1]) * 1000, 1))


isl = ul.islands(bm, list(bm.faces), uvl)
info["folded_after_unwrap"] = len(ul.folded_islands(isl, uvl))
if STRIPS:
    for i in isl:
        if groups[i[0].index] in ("band", "bead"):
            info.setdefault("strips", []).append(dict(group=groups[i[0].index], **straighten(i)))
    isl = ul.islands(bm, list(bm.faces), uvl)
info["oriented"] = ul.orient_islands([i for i in isl if groups[i[0].index] in ("front", "back")], uvl)
bones = bpy.data.objects["Armature"].data.bones
for side, sgn in (("L", 1), ("R", -1)):         # a sleeve's wales run down the arm
    up = (bones["Shoulder_" + side].head_local - bones["Elbow_" + side].head_local).normalized()
    i = [i for i in isl if groups[i[0].index] == "sleeve" and i[0].calc_center_median().x * sgn > 0]
    assert len(i) == 1
    info["oriented_" + side] = ul.orient_islands(i, uvl, up=up)
ul.scale_islands(isl, uvl, groups, DENSITY)
info["islands"] = len(isl)
bmesh.update_edit_mesh(me)
bpy.ops.object.mode_set(mode="OBJECT")
pk = ul.pack_outlines([o], {NAME: list(range(len(me.polygons)))}, lambda _, fs: groups[fs[0].index] in ("front", "back", "sleeve"),
                      MARGIN_PX / SIZE, rotate_method="AXIS_ALIGNED")
info["pack"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in pk.items()}
moved, left = ul.unflip(o, len(me.polygons))
info.update(unflip_moves=moved, flipped_after=left)
attr = me.attributes.get("Y2K_UVGroup") or me.attributes.new("Y2K_UVGroup", "INT", "FACE")
attr.data.foreach_set("value", [GROUPS.index(groups[i]) for i in range(len(me.polygons))])
if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report([o], {NAME: len(me.polygons)}, {NAME: groups}, SIZE, MARGIN_PX, DENSITY, {NAME: info}, label=lambda name: name[4:])
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
print("OUT info", json.dumps(info))
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
