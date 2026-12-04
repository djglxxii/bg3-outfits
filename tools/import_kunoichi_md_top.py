"""Bring a Marvelous Designer drape of the Kunoichi top (tools/kunoichi_md_top.py) into the workbench as KN_Top and
KN_TopBands, in place of the 1.0.0.1 shell and its bands (kept hidden as v1_KN_Top, v1_KN_TopBands in collection
v1_KN_Top). The cords and the nape bow (KN_TopCords, KN_TopBow) stay as built.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/import_kunoichi_md_top.py -- obj=reference/game/kunoichi/md-top/drape-h92-600.obj [--save]
      [--piece-only  (only tag KN_Top's faces with their MD panel, KN_Piece, keeping its weights)]

- KN_Top: the two panels, welded where MD sewed them (the strap's ends at the nape). Face tags (KN_Region): 1 the red
  satin, 7 the white collar facing, cut in one with each panel: the cloth within the collar band's width (22 mm on
  the chest, 14 at the nape: create_kunoichi_top.py COLLAR_W) of the panel's inner edge, measured in the pattern.
- KN_TopBands: the two hem bands from the drape and 1.0.0.1's back band (MD's import crumpled the back piece), tag 3.
- Both lifted to CLEAR off the body where MD left them nearer [mine: the 1.0.0.1 shell's back stood 2 mm off].
The user chose drape h92 (panels cut 8% shorter) on 2026-12-04: "Go ahead with 8%".
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
OBJ = Path(OPT.get("obj", "reference/game/kunoichi/md-top/drape-h92-600.obj"))
if not OBJ.is_absolute():
    OBJ = ROOT / OBJ
PREP = json.loads((OBJ.parent / "prep.json").read_text())
COLL, MAT = "KN_Clothes", "KN_Clothes"
BACK_END_Y = -.015                    # the back band's ends [create_kunoichi_top.py]
CLEAR = .0020


def W(z_cm):
    return z_cm / 100 - .0068


def collar_w(z):
    return float(np.interp(z, [W(150), W(157), W(158.5)], [.022, .016, .014]))


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])

V, pieces, VT = mdlib.read_obj(OBJ, uv=True)
# read_obj drops the texture indices: read them again, one per face corner
FT, cur = [], None
for line in open(OBJ, encoding="utf-8", errors="replace"):
    if line[:2] in ("o ", "g "):
        cur = []
        FT.append(cur)
    elif line.startswith("f "):
        cur.append([int(t.split("/")[1]) - 1 for t in line.split()[1:]][::-1])
FT = [f for f in FT if f]
assert len(pieces) == 5, [p[0] for p in pieces]
print(f"OUT drape {OBJ.name}: " + ", ".join(f"{n} {len(f)} faces" for n, f in pieces), flush=True)

# --- the facing: distance in the pattern from each panel's inner edge ------------------------------------------------
edge = np.array(PREP["facing_edge_left"])          # (u, v, z) in the left panel's pattern, metres
umax, vmax = PREP["panel_uv_max"]


def facing(k, faces, fts):
    """Per face: True within the collar band's width of the inner edge. MD's texture coordinates map onto the piece's
    own pattern by its bounding box (MD keeps the UVs' orientation); the right panel's pattern is the left's mirrored."""
    ids = sorted({i for f in fts for i in f})
    T = VT[ids]
    lo, hi = T.min(0), T.max(0)
    uv = {i: ((VT[i] - lo) / (hi - lo)) * np.array([umax, vmax]) for i in ids}
    E = edge[:, :2].copy()
    if k == 0:                                     # PanelR: u mirrored
        E[:, 0] = umax - E[:, 0]
    seg_a, seg_b = E[:-1], E[1:]
    width = np.array([collar_w(z) for z in edge[:-1, 2]])
    out = []
    for f in fts:
        c = np.mean([uv[i] for i in f], axis=0)
        ab = seg_b - seg_a
        t = np.clip(((c - seg_a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1)
        d = np.linalg.norm(seg_a + ab * t[:, None] - c, axis=1)
        j = int(np.argmin(d))
        out.append(d[j] < width[j])
    return out


def part_of(chunks, weld_digits=5):
    """One Part from (faces, tags) chunks over V, vertices welded by position (MD puts sewn vertices on their
    partners)."""
    part = ml.Part()
    key, remap = {}, {}
    for faces, tags in chunks:
        for f, t in zip(faces, tags):
            g = []
            for i in f:
                if i not in remap:
                    k = tuple(np.round(V[i], weld_digits))
                    if k not in key:
                        key[k] = len(part.verts)
                        part.verts.append(Vector(V[i]))
                    remap[i] = key[k]
                g.append(remap[i])
            if len(set(g)) == len(g):
                part.faces.append(tuple(g))
                part.tags.append(t)
    return part


# --- which MD panel each face of KN_Top came from (KN_Piece 0/1: PanelR, PanelL): the UV layout cuts between them --------
def tag_pieces(o):
    trees = [BVHTree.FromPolygons([Vector(v) for v in V], [tuple(f) for f in pieces[k][1]]) for k in (0, 1)]
    a = o.data.attributes.get("KN_Piece") or o.data.attributes.new("KN_Piece", "INT", "FACE")
    vals = []
    for pg in o.data.polygons:
        c = o.matrix_world @ pg.center
        vals.append(int(trees[1].find_nearest(c)[3] < trees[0].find_nearest(c)[3]))
    a.data.foreach_set("value", vals)
    print(f"OUT KN_Piece: {vals.count(0)} faces of PanelR, {vals.count(1)} of PanelL", flush=True)
    # each corner's place in its panel's flat pattern, metres (KN_MDUV, a 3D corner attribute so the exporter never
    # takes it for a UV map): the texture coordinates MD exported, by the piece's bounding box as facing() reads them.
    # tools/uv_kunoichi.py lays KN_Top out from these instead of unwrapping the drape (which folded: 145 cells).
    tris = []
    for k in (0, 1):
        ids = sorted({i for f in FT[k] for i in f})
        lo, hi = VT[ids].min(0), VT[ids].max(0)
        tl, tu = [], []
        for f, ft in zip(pieces[k][1], FT[k]):
            for j in range(1, len(f) - 1):
                tl.append((f[0], f[j], f[j + 1]))
                tu.append([((VT[ft[x]] - lo) / (hi - lo)) * np.array([umax, vmax]) for x in (0, j, j + 1)])
        tris.append((BVHTree.FromPolygons([Vector(v) for v in V], tl, all_triangles=True), tl, tu))
    from mathutils.geometry import barycentric_transform
    me = o.data
    uv = me.attributes.get("KN_MDUV") or me.attributes.new("KN_MDUV", "FLOAT_VECTOR", "CORNER")
    out = np.zeros((len(me.loops), 3))
    for pg in me.polygons:
        tree, tl, tu = tris[vals[pg.index]]
        for li in pg.loop_indices:
            q = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            c, _, t, _ = tree.find_nearest(q)
            a_, b_, c_ = (Vector(V[i]) for i in tl[t])
            w = barycentric_transform(c, a_, b_, c_, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
            out[li, :2] = w[0] * tu[t][0] + w[1] * tu[t][1] + w[2] * tu[t][2]
    uv.data.foreach_set("vector", out.ravel())
    print(f"OUT KN_MDUV: {len(me.loops)} corners from the flat patterns", flush=True)


if "--piece-only" in ARGS:                       # tag the workbench's KN_Top (weights kept) and stop
    objs = {"KN_Top": bpy.data.objects["KN_Top"]}
    tag_pieces(objs["KN_Top"])
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved")
    raise SystemExit(0)

panels = []
for k in (0, 1):
    fac = facing(k, pieces[k][1], FT[k])
    panels.append((pieces[k][1], [7 if x else 1 for x in fac]))
    print(f"OUT {pieces[k][0]}: {sum(fac)} of {len(fac)} faces in the white facing", flush=True)
bands = [(pieces[3][1], [3] * len(pieces[3][1])), (pieces[4][1], [3] * len(pieces[4][1]))]
TOP, BANDS = part_of(panels), part_of(bands)
# The back band is 1.0.0.1's (passed in game): MD's import crumpled the back piece's middle to 2-4 mm tall, and frozen it
# stayed so. Its hem band faces behind BACK_END_Y.
_v1 = bpy.data.objects.get("v1_KN_TopBands") or bpy.data.objects["KN_TopBands"]
_tags = [d.value for d in _v1.data.attributes["KN_Region"].data]
_vv = [_v1.matrix_world @ v.co for v in _v1.data.vertices]
_keep = [p_ for p_, t in zip(_v1.data.polygons, _tags) if t == 3 and sum((_vv[i] for i in p_.vertices), Vector()).y
         / len(p_.vertices) < BACK_END_Y]
_ids = sorted({i for p_ in _keep for i in p_.vertices})
_ix = {i: k for k, i in enumerate(_ids)}
BANDS.add([_vv[i] for i in _ids], [tuple(_ix[i] for i in p_.vertices) for p_ in _keep], [3] * len(_keep))
print(f"OUT back band: {len(_keep)} faces of 1.0.0.1's", flush=True)


def outward(part):
    """Faces turned away from the body (area-weighted majority) and every vertex at least CLEAR off it."""
    # per connected piece (the drape's bands and 1.0.0.1's back band are wound apart)
    parent = list(range(len(part.verts)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for f in part.faces:
        for i in f[1:]:
            parent[root(i)] = root(f[0])
    score = {}
    for f in part.faces:
        a, b, c = (part.verts[i] for i in f[:3])
        n = (b - a).cross(c - a)
        q = BT.find_nearest((a + b + c) / 3)[0]
        r = root(f[0])
        score[r] = score.get(r, 0.0) + n.dot((a + b + c) / 3 - q)
    part.faces = [tuple(reversed(f)) if score[root(f[0])] < 0 else f for f in part.faces]
    moved = deep = 0
    for i, v in enumerate(part.verts):
        q, n, _, _ = BT.find_nearest(v)
        d = (v - q).dot(n)
        if d < CLEAR:
            deep = min(deep, d)
            part.verts[i] = v + n * (CLEAR - d)
            moved += 1
    return moved, deep


def unfold(part, radius=.008, rounds=12):
    """Smooths the cloth round faces folded back over their neighbours (MD crumpled each panel's corner where the side
    edge meets the hem band's seam: 8 faces at x +-12, z 1.28-1.29): every vertex within `radius` of one moves to its
    neighbours' mean, an edge vertex to its two edge neighbours' mean, `rounds` times [mine]."""
    F = part.faces
    nb = [set() for _ in part.verts]
    edges = {}
    for f in F:
        for k in range(len(f)):
            a_, b_ = f[k], f[(k + 1) % len(f)]
            nb[a_].add(b_)
            nb[b_].add(a_)
            key = (min(a_, b_), max(a_, b_))
            edges[key] = edges.get(key, 0) + 1
    rim = [set() for _ in part.verts]
    for (a_, b_), c in edges.items():
        if c == 1:
            rim[a_].add(b_)
            rim[b_].add(a_)

    def folds():
        fn = [(part.verts[f[1]] - part.verts[f[0]]).cross(part.verts[f[2]] - part.verts[f[0]]).normalized() for f in F]
        by_edge = {}
        for i, f in enumerate(F):
            for k in range(len(f)):
                by_edge.setdefault((min(f[k], f[(k + 1) % len(f)]), max(f[k], f[(k + 1) % len(f)])), []).append(i)
        bad = []
        for i, f in enumerate(F):
            m_ = Vector()
            for k in range(len(f)):
                for j in by_edge[(min(f[k], f[(k + 1) % len(f)]), max(f[k], f[(k + 1) % len(f)]))]:
                    if j != i:
                        m_ += fn[j]
            if m_.length and fn[i].dot(m_.normalized()) < .3:
                bad.append(i)
        return bad
    bad = folds()
    if not bad:
        return 0, 0
    cs = [sum((part.verts[i] for i in F[j]), Vector()) / len(F[j]) for j in bad]
    sel = [i for i, v in enumerate(part.verts) if min((v - c).length for c in cs) < radius]
    for _ in range(rounds):
        new = {}
        for i in sel:
            ring = rim[i] if len(rim[i]) == 2 else nb[i]
            new[i] = sum((part.verts[j] for j in ring), Vector()) / len(ring)
        for i, v in new.items():
            part.verts[i] = v
    return len(bad), len(folds())


m, left = unfold(TOP)
print(f"OUT KN_Top: {m} folded faces smoothed round, {left} left", flush=True)

for name, part in (("KN_Top", TOP), ("KN_TopBands", BANDS)):
    m, d = outward(part)
    print(f"OUT {name}: {len(part.verts)} vertices, {len(part.faces)} faces; {m} lifted to {1000 * CLEAR:.1f} mm off "
          f"the body (deepest {1000 * d:.1f} mm)", flush=True)

# --- the hem bands lap over the panels' hems: MD sews them edge to edge and the two meet at a slant, crossing in ~20
# places along the seam (both 8-16 mm off the skin). The band's vertices near the top are lifted LAP outward, fading out
# by LAP_R [mine].
LAP, LAP_R = .0008, .006
_tt = BVHTree.FromPolygons(TOP.verts, TOP.faces)
lapped = 0
for i, v in enumerate(BANDS.verts):
    hit = _tt.find_nearest(v, LAP_R)
    if hit[0] is not None:
        q, n, _, _ = BT.find_nearest(v)
        BANDS.verts[i] = v + n * LAP * (1 - hit[3] / LAP_R)
        lapped += 1
print(f"OUT hem bands: {lapped} vertices lapped over the panels", flush=True)

# --- keep the 1.0.0.1 pieces, hidden ---------------------------------------------------------------------------------
old = bpy.data.collections.get("v1_KN_Top")
if old is None:
    old = bpy.data.collections.new("v1_KN_Top")
    bpy.context.scene.collection.children.link(old)
    for n in ("KN_Top", "KN_TopBands"):
        o = bpy.data.objects[n]
        for c in list(o.users_collection):
            c.objects.unlink(o)
        old.objects.link(o)
        o.name = "v1_" + n
        o.hide_render = o.hide_viewport = True
    old.hide_render = old.hide_viewport = True

objs = {}
for name, part in (("KN_Top", TOP), ("KN_TopBands", BANDS)):
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    o.parent = rig
    md = o.modifiers.new("Armature", "ARMATURE")
    md.object = rig
    objs[name] = o
    print(f"OUT {name}: {tris} triangles", flush=True)

tag_pieces(objs["KN_Top"])

# --- checks ----------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
for other in ("KN_TopCords", "KN_TopBow", "KN_Skirt", "KN_Belt"):
    meshes[other] = ml.world_mesh(bpy.data.objects[other], True)
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}", flush=True)
for n, o in objs.items():
    off = ml.skin_offsets([o.matrix_world @ v.co for v in o.data.vertices], BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")
# where the lacing meets the panels: each cord end's distance to the new top
cv = [bpy.data.objects["KN_TopCords"].matrix_world @ v.co for v in bpy.data.objects["KN_TopCords"].data.vertices]
tv = [objs["KN_Top"].matrix_world @ v.co for v in objs["KN_Top"].data.vertices]
tt = BVHTree.FromPolygons(tv, [tuple(p.vertices) for p in objs["KN_Top"].data.polygons])
ov = [bpy.data.objects["v1_KN_Top"].matrix_world @ v.co for v in bpy.data.objects["v1_KN_Top"].data.vertices]
ot = BVHTree.FromPolygons(ov, [tuple(p.vertices) for p in bpy.data.objects["v1_KN_Top"].data.polygons])
ends = [c for c in cv if (ot.find_nearest(c, .0045)[0] is not None)]
gap = [tt.find_nearest(c)[3] * 1000 for c in ends]
print(f"OUT lacing: {len(ends)} cord vertices were within 4.5 mm of the 1.0.0.1 panel; to the new one "
      f"min {min(gap):.1f} mm, median {np.median(gap):.1f}, max {max(gap):.1f}" if gap else "OUT lacing: no cord ends found")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
