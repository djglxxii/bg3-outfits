"""Gladiatrix drapes: the Marvelous Designer drape (tools/gladiatrix_md_drapes.py) brought into the workbench with real
thickness.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/import_gladiatrix_md_drapes.py -- [obj=reference/game/gladiatrix/md-drapes/drape-c-600.obj]
      [reduce=9000] [--save]

GX_Drapes (collection GX_CostumeItem, material GX_Costume): two welded sheets (her left and right drape, each its casing
sewn to the cascade) given thickness (meshlib.thick_sheet, the drape the inner face):
- the casing (MD's frozen strip, under the belt): T_CASE, the cascade's top folded over and stitched.
- the cascade: T_DRAPE, two layers (the face and its gold-bordered reverse, shown where the front edge turns out).
- every open edge closed by thick_sheet's rounded lip: bound with the gold border.
Face tags in GX_Region: drape 86, casing 87, lining 82 (the inner face), edge 83 (lips).

Numbers [mine]: T_DRAPE 1.5 mm and T_CASE 3 mm (the mini's panel and band).
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import mdsew  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
D = ROOT / "reference/game/gladiatrix/md-drapes"
OBJ = Path(OPT.get("obj", str(D / "drape-h-600.obj")))
OBJ = OBJ if OBJ.is_absolute() else ROOT / OBJ
NAME, COLL, MAT, ATTR = "GX_Drapes", "GX_CostumeItem", "GX_Costume", "GX_Region"
TAGS = dict(drape=86, casing=87, lining=82, edge=83, facing=88)   # facing: the painted turn-back
CASES = ["Casing left", "Casing right"]
T_DRAPE, LIP = .0015, 4
T_CASE = float(OPT.get("t_case", .003))
REPORT = ROOT / "projects/gladiatrix-costume/review/stage3-drapes-md.json"

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
DRAFT = json.loads((D / "draft.json").read_text())
CY, SOLE = DRAFT["CY"], DRAFT["SOLE"]


def out(*a):
    print("OUT", *a, flush=True)


V, pieces = mdlib.read_obj(OBJ)
SHEET, piece_ix, NAMES, flipped, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in piece_ix]
out(f"drape {OBJ.name}: {len(SHEET.verts)} welded vertices, {len(SHEET.faces)} faces; pieces {sorted(set(NAMES))}; turned: {flipped}")
# the facing kept its own sheet: welded to the drape along the fold, one of the two always faced the wrong way and its
# thickness went into the other (drape g: 2,591 crossings). Its fold-edge vertices are copied, and moved 2.5 mm out from
# the drape there, so its bound edge lies beside the drape's [mine]
fac_f = [k for k, n in enumerate(PIECE) if n.startswith("Facing")]
oth_v = {i for k, n in enumerate(PIECE) if not n.startswith("Facing") for i in SHEET.faces[k]}
copy = {}
for k in fac_f:
    f = SHEET.faces[k]
    for i in f:
        if i in oth_v and i not in copy:
            q = SHEET.verts[i]
            copy[i] = len(SHEET.verts)
            SHEET.verts.append(q + Vector((q.x, q.y - CY, 0)).normalized() * .0025)
    SHEET.faces[k] = tuple(copy.get(i, i) for i in f)
out(f"facing unwelded: {len(copy)} fold vertices copied")
# each piece faces out (judged on its top 10 cm, where it hangs on the hips): drape c's right cascade came wound against
# its casing, so the thickness went in on one side of the seam and out on the other (183 crossings along it)
ZTOP = max(q.z for q in SHEET.verts)
for n in set(PIECE):
    s = 0.0
    for f, pn in zip(SHEET.faces, PIECE):
        if pn != n:
            continue
        p = [SHEET.verts[i] for i in f]
        c = sum(p, Vector()) / len(p)
        if c.z < ZTOP - .10:
            continue
        s += (p[1] - p[0]).cross(p[2] - p[0]).normalized().dot(Vector((c.x, c.y - CY, 0)).normalized())
    if s < 0:
        SHEET.faces = [tuple(reversed(f)) if pn == n else f for f, pn in zip(SHEET.faces, PIECE)]
        out(f"{n}: wound inward, turned")

# her right drape is her left one mirrored: MD's right cascade folded back on itself along a quarter of its top (drape c:
# 24% of its top faces turned in, the left none, 183 crossings at the seam); the source's drapes are a mirror pair
LEFT = {"Casing left", "Drape left", "Facing left"}
keep = [k for k, n in enumerate(PIECE) if n in LEFT]
used = sorted({i for k in keep for i in SHEET.faces[k]})
re_ = {o: n for n, o in enumerate(used)}
SHEET.verts = [SHEET.verts[i] for i in used]
SHEET.faces = [tuple(re_[i] for i in SHEET.faces[k]) for k in keep]
PIECE = [PIECE[k] for k in keep]; SHEET.tags = [0] * len(SHEET.faces)

# --- reduce to the budget, seams and open edges held (as the mini) --------------------------------------------------------
REDUCE = int(OPT.get("reduce", 16000)) // 2
if len(SHEET.faces) > REDUCE * 1.2:
    vcount = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            vcount[i].add(n)
    held = {i for i, s in vcount.items() if len(s) > 1} | {i for e in mdlib.open_edges(SHEET.faces) for i in e}
    me_r = bpy.data.meshes.new("GX_reduce")
    me_r.from_pydata([tuple(q) for q in SHEET.verts], [], [tuple(f) for f in SHEET.faces])
    att = me_r.attributes.new("gx_piece", "INT", "FACE")
    att.data.foreach_set("value", [NAMES.index(n) for n in PIECE])
    ob_r = bpy.data.objects.new("GX_reduce", me_r); bpy.context.scene.collection.objects.link(ob_r)
    vg = ob_r.vertex_groups.new(name="free")
    vg.add([i for i in range(len(SHEET.verts)) if i not in held], 1.0, "REPLACE")
    md_ = ob_r.modifiers.new("dec", "DECIMATE"); md_.decimate_type = "COLLAPSE"
    md_.ratio = REDUCE / len(SHEET.faces); md_.vertex_group = "free"; md_.vertex_group_factor = 1000.0
    md_.use_collapse_triangulate = True
    ev = ob_r.evaluated_get(bpy.context.evaluated_depsgraph_get()); mr = ev.to_mesh()
    pv = [0] * len(mr.polygons); mr.attributes["gx_piece"].data.foreach_get("value", pv)
    n0 = len(SHEET.faces)
    SHEET.verts = [Vector(v.co) for v in mr.vertices]
    SHEET.faces = [tuple(pl.vertices) for pl in mr.polygons]
    PIECE = [NAMES[k] for k in pv]; SHEET.tags = [0] * len(SHEET.faces)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob_r); bpy.data.meshes.remove(me_r)
    out(f"reduced: {n0} faces to {len(SHEET.faces)} ({len(held)} seam and edge vertices held); pieces {dict(Counter(PIECE))}")

# the turn-back (painted, user 2026-12-10): the front edge found by walking the drape's open edge down from the casing's
# front end for the cut front edge's length (draft lengths_mm[0]); faces within TURN of it are tagged and painted as
# the reverse turned out, with its gold border [mine: 60 mm, the facing's width]
TURN = .060
oe_l = mdlib.open_edges([f for f, n in zip(SHEET.faces, PIECE) if n.startswith("Drape")])
bnb = defaultdict(set)
for a_, b_ in oe_l:
    bnb[a_].add(b_); bnb[b_].add(a_)
seam_l = {i for f, n in zip(SHEET.faces, PIECE) if n in CASES for i in f} & set(bnb)
start = max(seam_l, key=lambda i: SHEET.verts[i].y)
L_front = DRAFT["sides"]["l"]["lengths_mm"][0] / 1000
chain, prev, cur, run = [start], None, start, 0.0
while run < L_front:
    nxt = [j for j in bnb[cur] if j != prev and j not in seam_l]
    if not nxt:
        break
    j = min(nxt, key=lambda j: SHEET.verts[j].z)
    run += (SHEET.verts[j] - SHEET.verts[cur]).length
    chain.append(j); prev, cur = cur, j
FRONT_L = set(chain)
out(f"front edge: {len(chain)} vertices, {100 * run:.0f} cm, from z {100 * (SHEET.verts[start].z - SOLE):.0f} to {100 * (SHEET.verts[cur].z - SOLE):.0f} cm")
nL = len(SHEET.verts)
SHEET.verts = SHEET.verts + [Vector((-q.x, q.y, q.z)) for q in SHEET.verts]
SHEET.faces = SHEET.faces + [tuple(i + nL for i in reversed(f)) for f in SHEET.faces]
PIECE = PIECE + [n.replace("left", "right") for n in PIECE]; SHEET.tags = [0] * len(SHEET.faces)
NAMES = sorted(set(PIECE))
out(f"mirrored: {len(SHEET.faces)} faces, {dict(Counter(PIECE))}")


def neighbours(part):
    nb = defaultdict(set)
    for f in part.faces:
        for a, b in zip(f, f[1:] + f[:1]):
            nb[a].add(b); nb[b].add(a)
    return nb


VP = defaultdict(set)
for f, n in zip(SHEET.faces, PIECE):
    for i in f:
        VP[i].add(n)
nbr = neighbours(SHEET)
# Taubin smoothing (0.5 / -0.53, 12 rounds) of the drape and facing: drape c's close-ups showed small spikes and
# pinched fold ends; open edges smoothed along themselves, the casing and its seam held [the mini's method]
oe = mdlib.open_edges(SHEET.faces)
enb = defaultdict(set)
for a_, b_ in oe:
    enb[a_].add(b_); enb[b_].add(a_)
held_s = {i for i in range(len(SHEET.verts)) if VP[i] & set(CASES)}
for rnd in range(int(OPT.get("taubin", 24))):
    lam = .5 if rnd % 2 == 0 else -.53
    new = list(SHEET.verts)
    for i, q in enumerate(SHEET.verts):
        if i in held_s:
            continue
        ns = enb[i] if i in enb else nbr[i]
        if len(ns) < 2:
            continue
        c = sum((SHEET.verts[j] for j in ns), Vector()) / len(ns)
        new[i] = q + (c - q) * lam
    SHEET.verts = new
# over the mini skirt: the mirror of her left drape meets the mini's right side, whose gathers stand further out than
# its left (placket) side (519 crossings, z 90-103). Each drape vertex is eased out to CLEAR off the mini's outer face,
# measured along its own radius, the push spread over its neighbours so it bulges, not dents [mine: 4 mm]
CLEAR = .004
mini_o = bpy.data.objects["GX_Mini"]
_mv, _mf = ml.world_mesh(mini_o, True)
MT = BVHTree.FromPolygons([Vector(q) for q in _mv], _mf)
push = np.zeros(len(SHEET.verts))
for i, q in enumerate(SHEET.verts):
    if not (.80 < q.z < 1.06) or VP[i] & set(CASES):     # clear of the casing seam: pushing there kinked it (108 crossings)
        continue
    d = Vector((q.x, q.y - CY, 0))
    R = d.length; d.normalize()
    for dz in (-.015, -.01, -.005, 0, .005, .01, .015):         # a face spans the mini's hem lip: look just above and below
        o_ = Vector((0, CY, q.z + dz))
        h = MT.ray_cast(o_ + d * .6, -d, .6)
        if h[0] is not None:
            push[i] = max(push[i], (h[0] - o_).length + CLEAR - R)
for _ in range(25):
    push = np.maximum(push, np.array([.85 * max((push[j] for j in nbr[i]), default=0) for i in range(len(push))]))
push_raw = push.copy()
casev = {i for i in range(len(SHEET.verts)) if VP[i] & set(CASES)}
for _ in range(10):
    push = np.array([push[i] if i in casev else .5 * push[i] + .5 * np.mean([push[j] for j in nbr[i]]) if nbr[i] else push[i]
                     for i in range(len(push))])
push = np.maximum(push, push_raw)                    # the averaging lowered the peaks: 17 crossings stayed at the hem lip
for i, w in enumerate(push):
    if w > 1e-5 and i not in casev:
        q = SHEET.verts[i]; d = Vector((q.x, q.y - CY, 0)).normalized()
        SHEET.verts[i] = q + d * w
out(f"eased over the mini: {int((push > .0005).sum())} vertices, up to {1000 * push.max():.1f} mm")
# the facing lies on the drape's outer face: MD leaves them closer than the drape's thickness, so each facing vertex
# is set FACE_GAP off the drape's outer face (its thickness + 0.8 mm), along the drape's normal there [mine]
dr_f = [f for f, n in zip(SHEET.faces, PIECE) if n.startswith("Drape")]
DTREE = BVHTree.FromPolygons(SHEET.verts, dr_f)
fac_v = {i for f, n in zip(SHEET.faces, PIECE) if n.startswith("Facing") for i in f}
moved_f = 0
for _ in range(3):
    for i in fac_v:
        q = SHEET.verts[i]
        loc, nrm, _, dist = DTREE.find_nearest(q)
        if loc is None or dist > .03:
            continue
        h = (q - loc).dot(nrm)
        if h < T_DRAPE + .0008:
            SHEET.verts[i] = q + nrm * (T_DRAPE + .0008 - h); moved_f += 1
out(f"facing set off the drape: {moved_f} moves")
ulog = mdlib.untangle(SHEET)
out(f"sheet untangled: {ulog if not isinstance(ulog, tuple) else ulog[0][-3:]}")
open_v = {i for e in mdlib.open_edges(SHEET.faces) for i in e}
THICK = np.array([T_CASE if (VP[i] & set(CASES)) else .001 if any(n.startswith("Facing") for n in VP[i]) else T_DRAPE
                  for i in range(len(SHEET.verts))])
N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
nb = neighbours(SHEET)
for _ in range(4):
    N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() if nb[i] else N[i]
         for i in range(len(N))]
# distance along the cloth (Dijkstra over the sheet's edges), so the flutes next to the edge aren't caught
import heapq
gd = {i: 0.0 for i in FRONT_L} | {i + nL: 0.0 for i in FRONT_L}
hq = [(0.0, i) for i in gd]
nbg = neighbours(SHEET)
while hq:
    d0, i = heapq.heappop(hq)
    if d0 > gd.get(i, 1e9) or d0 > TURN:
        continue
    for j in nbg[i]:
        dj = d0 + (SHEET.verts[j] - SHEET.verts[i]).length
        if dj < gd.get(j, 1e9):
            gd[j] = dj; heapq.heappush(hq, (dj, j))


def drape_tag(f, n):
    if n in CASES:
        return TAGS["casing"]
    return TAGS["facing"] if max(gd.get(i, 1e9) for i in f) < TURN else TAGS["drape"]


SHEET.tags = [drape_tag(f, n) for f, n in zip(SHEET.faces, PIECE)]
out(f"turn-back faces: {sum(1 for x in SHEET.tags if x == TAGS['facing'])}")


def crossing_sheet_verts(part):
    tree = BVHTree.FromPolygons(part.verts, part.faces)
    n0, hit = len(SHEET.verts), set()
    pairs = [(a, b) for a, b in tree.overlap(tree) if a < b and not set(part.faces[a]) & set(part.faces[b])]
    for a, b in pairs:
        for f in (part.faces[a], part.faces[b]):
            for i in f:
                hit.add(i % n0 if i < 2 * n0 else -1)
    hit.discard(-1)
    return pairs, hit


for rnd in range(8):
    PART, SIDE = ml.thick_sheet(SHEET, THICK, LIP, normals=N)
    pairs, hit = crossing_sheet_verts(PART)
    out(f"thickness round {rnd}: {len(pairs)} crossing pairs")
    if not pairs:
        break
    grow = set(hit)
    for _ in range(2):
        for i in list(grow):
            grow |= nb[i]
    for i in grow:
        THICK[i] = max(.0005, THICK[i] * .6)
    if rnd >= 2 and OPT.get("smooth_thin") == "1":   # off: on drape h it made the crossings at the casing's ends (32 -> 72)
        for _ in range(6):
            for i in grow:
                if nb[i] and i not in open_v and i not in casev and push[i] < 1e-5:   # the casing seam and the
                    # cloth eased over the mini stay put: smoothing them back put 72 crossings at the seam, 8 into the mini
                    SHEET.verts[i] = SHEET.verts[i].lerp(sum((SHEET.verts[j] for j in nb[i]), Vector()) / len(nb[i]), .5)
        N2 = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
        for i in grow:
            N[i] = N2[i]
PART.tags = [TAGS["edge"] if s == 2 else (TAGS["lining"] if s == 1 and t not in (TAGS["casing"], TAGS["facing"]) else t)
             for t, s in zip(PART.tags, SIDE)]
PIECE_IX = [NAMES.index(PIECE[k]) for k in PART.src]

old = bpy.data.objects.get(NAME)
if old is not None:
    bpy.data.objects.remove(old)
for blk in [o for o in bpy.data.objects if o.name.startswith("GX_Drape") and o.name != NAME]:
    blk.hide_render = blk.hide_viewport = True             # the block-out's drapes
o, tris = ml.make_object(NAME, PART, COLL, MAT, tag_attr=ATTR)
for attr, vals in (("GX_Piece", PIECE_IX), ("GX_Side", SIDE)):
    a = o.data.attributes.get(attr) or o.data.attributes.new(attr, "INT", "FACE")
    a.data.foreach_set("value", vals)
o.parent = rig
o.modifiers.new("Armature", "ARMATURE").object = rig
out(f"{NAME}: {tris} triangles")

mini = bpy.data.objects["GX_Mini"]
me = {NAME: ml.world_mesh(o, True), "body": ml.world_mesh(body, True), "GX_Mini": ml.world_mesh(mini, True)}
own, pairs = ml.crossings(me)
out(f"crossings: self {own}; with the others {pairs}")
P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
off = ml.skin_offsets([Vector(p) for p in P], BT)
out(f"off the skin mm: min {off.min():.1f}, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")
zs = (P[:, 2] - SOLE) * 100
for side, m in (("her left", P[:, 0] > 0), ("her right", P[:, 0] < 0)):
    Q = P[m]
    out(f"{side}: lowest {100 * (Q[:, 2].min() - SOLE):.1f} cm; outer x at z 100/80/60/50 cm: " + ", ".join(
        f"{100 * np.abs(Q[np.abs(Q[:, 2] - SOLE - z / 100) < .01][:, 0]).max():.1f}" if (np.abs(Q[:, 2] - SOLE - z / 100) < .01).any() else "-"
        for z in (100, 80, 60, 50)))
REPORT.write_text(json.dumps(dict(drape=OBJ.name, triangles=tris, crossings_self=own,
                                  crossings_other={'+'.join(k): v for k, v in pairs.items()},
                                  skin_min_mm=round(float(off.min()), 2)), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
if "where" in OPT:
    _V, _F = me[NAME]
    _t = BVHTree.FromPolygons(_V, _F, all_triangles=True); _s = ml.keyed(_V, _F)
    MV, MF = me["GX_Mini"]; _m = BVHTree.FromPolygons(MV, MF, all_triangles=True)
    for lab, pr in (("self", [(p, q) for p, q in _t.overlap(_t) if p < q and not (_s[p] & _s[q])]), ("mini", _t.overlap(_m))):
        Z = [(sum((Vector(_V[i]) for i in _F[p]), Vector()) / 3) for p, _ in pr]
        if Z:
            zz = np.array([100 * (c.z - SOLE) for c in Z]); r = np.array([100 * math.hypot(c.x, c.y - CY) for c in Z])
            out(f"{lab}: {len(Z)} at z p5/50/95 {np.percentile(zz, [5, 50, 95]).round(1)} cm, radius {np.percentile(r, [5, 50, 95]).round(1)} cm, "
                f"left {sum(c.x > 0 for c in Z)}")
