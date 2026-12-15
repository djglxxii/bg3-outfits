"""Santa's Enchantress skirt: the approved Marvelous Designer drape (tools/santa_enchantress_md_skirt.py, drape v3,
approved by the user 2026-12-14: "approved, bring it into Blender") brought into the workbench with real thickness.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/import_santa_enchantress_md_skirt.py -- [obj=reference/game/santa-enchantress/md/drape-v3-900.obj]
      [reduce=9000] [--save]

After tools/import_gladiatrix_md_mini.py (the nearest MD skirt brought in; Gladiatrix is not released, so its method,
not an approved recipe). SE_Skirt (collection SE_ClothesItem, material SE_Clothes), one welded sheet given thickness
(meshlib.thick_sheet: the drape is the inner face):
- the waistband (MD's one frozen piece, its two ends GAP apart at the centre back): its ends drawn to the centre back
  line and stitched by a strip of faces, so the band is closed cloth there; the zip is painted (stage 6).
- the five panels: T_PANEL; the band and every seam and open edge T_BAND.
- every open edge (the band's top, the hem, the slit's two edges) closed by thick_sheet's rounded lip: turned.
Face tags in SE_Region: panel 80, furzone 81 (within FUR of the hem or the slit's edges: under the fur band, stage 3's
next piece), lining 82 (the inner face), edge 83 (lips), waistband 84. SE_Piece: MD's piece order.

Axes: Blender metres, +x her left (mirror-handed workbench), +y front, z up. Angle `ang`: 0 her left, pi/2 the centre
front, pi her right, 3pi/2 the centre back. Numbers [mine] unless marked.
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
D = ROOT / "reference/game/santa-enchantress/md"
OBJ = Path(OPT.get("obj", str(D / "drape-v3-900.obj")))
OBJ = OBJ if OBJ.is_absolute() else ROOT / OBJ
NAME, COLL, MAT, ATTR = "SE_Skirt", "SE_ClothesItem", "SE_Clothes", "SE_Region"
TAGS = dict(panel=80, furzone=81, lining=82, edge=83, waistband=84)
BANDS = ["Waistband"]
PANELS = ["Centre front", "Side L", "Side R", "Back L", "Back R"]
T_PANEL, T_BAND, LIP = .002, .003, 4      # velvet with its facing [mine; Gladiatrix 1.5 / 3]
GAP = .008                                 # tools/santa_enchantress_md_skirt.py
FUR = .070                                 # the fur band's depth [pack: pieces.json skirt_fur 70 mm]
SOLE, CY = -0.00676, -0.0199               # the workbench sole; the hips' centre y (form-lines.json c0)
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-skirt-md.json"

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])


def out(*a):
    print("OUT", *a, flush=True)


V, pieces = mdlib.read_obj(OBJ)
assert {n for n, _ in pieces} == set(BANDS + PANELS), [n for n, _ in pieces]
SHEET, piece_ix, NAMES, flipped, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in piece_ix]
out(f"drape {OBJ.name}: {len(SHEET.verts)} welded vertices, {len(SHEET.faces)} faces; turned: {flipped}")

# --- reduce: the drape collapsed toward the game's budget, the seams and open edges held (Gladiatrix's method) ---------
REDUCE = int(OPT.get("reduce", 9000))
if len(SHEET.faces) > REDUCE * 1.2:
    vcount = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            vcount[i].add(n)
    held = {i for i, s in vcount.items() if len(s) > 1} | {i for e in mdlib.open_edges(SHEET.faces) for i in e}
    me_r = bpy.data.meshes.new("SE_reduce")
    me_r.from_pydata([tuple(q) for q in SHEET.verts], [], [tuple(f) for f in SHEET.faces])
    att = me_r.attributes.new("se_piece", "INT", "FACE")
    att.data.foreach_set("value", [NAMES.index(n) for n in PIECE])
    ob_r = bpy.data.objects.new("SE_reduce", me_r)
    bpy.context.scene.collection.objects.link(ob_r)
    vg = ob_r.vertex_groups.new(name="free")
    vg.add([i for i in range(len(SHEET.verts)) if i not in held], 1.0, "REPLACE")
    md_ = ob_r.modifiers.new("dec", "DECIMATE")
    md_.decimate_type = "COLLAPSE"
    md_.ratio = REDUCE / len(SHEET.faces)
    md_.vertex_group = "free"
    md_.vertex_group_factor = 1000.0
    md_.use_collapse_triangulate = True
    ev = ob_r.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mr = ev.to_mesh()
    pv = [0] * len(mr.polygons)
    mr.attributes["se_piece"].data.foreach_get("value", pv)
    n0 = len(SHEET.faces)
    SHEET.verts = [Vector(v.co) for v in mr.vertices]
    SHEET.faces = [tuple(pl.vertices) for pl in mr.polygons]
    PIECE = [NAMES[k] for k in pv]
    SHEET.tags = [0] * len(SHEET.faces)
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob_r)
    bpy.data.meshes.remove(me_r)
    out(f"reduced: {n0} faces to {len(SHEET.faces)} ({len(held)} seam and edge vertices held); pieces {dict(Counter(PIECE))}")


def ang(q):
    return math.atan2(q.y - CY, q.x) % (2 * math.pi)


def rad(q):
    return math.hypot(q.x, q.y - CY)


def along(i, s):
    q = SHEET.verts[i]
    a, r = ang(q) + s / max(rad(q), .05), rad(q)
    SHEET.verts[i] = Vector((r * math.cos(a), CY + r * math.sin(a), q.z))


VP = defaultdict(set)
for f, n in zip(SHEET.faces, PIECE):
    for i in f:
        VP[i].add(n)
CB = 1.5 * math.pi

# --- the waistband at the centre back: the concealed zip's two edges, butted ----------------------------------------
# MD placed the band's two ends GAP apart across the centre back line. Each end is drawn to PULL short of the line,
# fading over FADE, and left open: thick_sheet rolls each into a bound edge, and the two meet on the line as a closed
# zip's do; a bar tack at the band's foot is the zip's bottom stop. (Import v1-v2 stitched the ends by a strip of faces
# and filled the hole under it: a pit, then a crumple, in the back views.)
FADE = .030
PULL = T_BAND / 2 + .0001   # v3 had +0.5 mm: a 1 mm slot showed skin down the band (garment review 2026-12-14)
for i in range(len(SHEET.verts)):
    if not (VP[i] & set(BANDS)) or VP[i] & set(PANELS):
        continue
    q = SHEET.verts[i]
    d = (ang(q) - CB) * rad(q)
    if 1e-6 < abs(d) < FADE + GAP and q.y < CY:
        w = max(0.0, 1 - max(abs(d) - GAP / 2, 0) / FADE)
        along(i, -math.copysign(GAP / 2 - PULL, d) * w)
strip = []
out(f"waistband: ends drawn to {1000 * PULL:.1f} mm either side of the centre back, left open as the zip's edges")


def winding_ok(f):
    for g in SHEET.faces:
        if f[0] in g and f[1] in g:
            k = g.index(f[0])
            return g[(k + 1) % len(g)] != f[1]
    return True


# --- small holes and the slit's bar tack -------------------------------------------------------------------------------
# open-edge loops: the hem and slit (one loop), the band's top, and any small hole left where the band's stitched ends
# meet the back panels' tops (import v1: a triangle there, its rolled edges crossing the band's 15 times): filled. At
# the slit's top the two edges' rolled lips met at a point and crossed (5 pairs): a bar tack, as a sewn slit has, joins
# the two edges' first BAR_TACKS edges below the apex [mine]
def loops_of(F):
    oe = mdlib.open_edges(F)
    nxt = defaultdict(list)
    for e in oe:
        e = tuple(e)
        for k in range(len(e) - 1):
            nxt[e[k]].append(e[k + 1])
            nxt[e[k + 1]].append(e[k])
    seen, loops = set(), []
    for s0 in list(nxt):
        if s0 in seen:
            continue
        lp, prev, cur = [s0], None, s0
        seen.add(s0)
        while True:
            nn = [j for j in nxt[cur] if j != prev and j not in seen]
            if not nn:
                break
            prev, cur = cur, nn[0]
            lp.append(cur)
            seen.add(cur)
        loops.append(lp)
    return loops, nxt


holes = 0
for lp in loops_of(SHEET.faces)[0]:
    if 3 <= len(lp) <= 8 and not any(abs(ang(SHEET.verts[i]) - CB) * rad(SHEET.verts[i]) < .01 for i in lp):
        c = sum((SHEET.verts[i] for i in lp), Vector()) / len(lp)
        SHEET.verts.append(c)
        ci = len(SHEET.verts) - 1
        VP[ci] = set().union(*[VP[i] for i in lp])
        for k in range(len(lp)):
            f = (lp[k], lp[(k + 1) % len(lp)], ci)
            SHEET.faces.append(f if winding_ok(f) else (f[0], f[2], f[1]))
            PIECE.append("Waistband")
            SHEET.tags.append(0)
        holes += 1
BAR_TACKS = int(OPT.get("bartacks", 2))
_, nxt = loops_of(SHEET.faces)
slit_v = [i for i in nxt if not (VP[i] & set(BANDS)) and SHEET.verts[i].z > SOLE + .95 and math.pi / 2 < ang(SHEET.verts[i]) < math.pi]
apex = max(slit_v, key=lambda i: SHEET.verts[i].z) if slit_v else None
tacked = 0
for _ in range(BAR_TACKS if apex is not None else 0):
    nn = nxt[apex]
    if len(nn) != 2:
        break
    f = (nn[0], apex, nn[1])
    f = f if winding_ok(f) else (f[0], f[2], f[1])
    SHEET.faces.append(f)
    PIECE.append(next(iter(VP[apex] & set(PANELS)), "Centre front"))
    SHEET.tags.append(0)
    tacked += 1
    _, nxt = loops_of(SHEET.faces)
    cand = [j for j in nn if j in nxt]
    if not cand:
        break
    # the new apex: the higher of the two neighbours, now the corner of the open slit
    apex = max(cand, key=lambda i: SHEET.verts[i].z)
    # its partner closes the next tack: merge position halfway, so the V narrows smoothly to the tack
# the zip's bottom stop: the lowest open vertex on the centre back line, its two open neighbours joined, twice
_, nxt = loops_of(SHEET.faces)
zv = [i for i in nxt if SHEET.verts[i].y < CY and abs(ang(SHEET.verts[i]) - CB) * rad(SHEET.verts[i]) < .006
      and SHEET.verts[i].z > SOLE + 1.0]
zip_tack = 0
if zv:
    foot = min(zv, key=lambda i: SHEET.verts[i].z)
    for _ in range(2):
        nn = nxt[foot]
        if len(nn) != 2:
            break
        f = (nn[0], foot, nn[1])
        SHEET.faces.append(f if winding_ok(f) else (f[0], f[2], f[1]))
        PIECE.append("Waistband")
        SHEET.tags.append(0)
        zip_tack += 1
        _, nxt = loops_of(SHEET.faces)
        cand = [j for j in nn if j in nxt]
        if not cand:
            break
        foot = min(cand, key=lambda i: SHEET.verts[i].z)
out(f"zip bottom stop: {zip_tack} faces")
out(f"holes filled: {holes}; slit bar tack: {tacked} faces at {100 * (SHEET.verts[apex].z - SOLE):.1f} cm" if apex is not None else "no slit apex found")


def neighbours(F):
    nb = defaultdict(set)
    for f in F:
        for k in range(len(f)):
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    return nb


# --- the panels smoothed lightly (Taubin, no shrink): the seams held, the open edges along themselves [mine: 6 rounds] -
nb0 = neighbours(SHEET.faces)
open_e = mdlib.open_edges(SHEET.faces)
edge0 = {j for e in open_e for j in e}
nbe = defaultdict(set)
for e in open_e:
    e = tuple(e)
    for k in range(len(e) - 1):
        nbe[e[k]].add(e[k + 1])
        nbe[e[k + 1]].add(e[k])
seam_v = {i for i in range(len(SHEET.verts)) if len(VP[i]) > 1}
# the seams between two panels are smoothed with the panels (garment review 2026-12-14: held, they stayed as a crease
# that read as one panel lapped over the next); the seams to the waistband and the seams' ends on an open edge stay held
seam_soft = {i for i in seam_v if VP[i] <= set(PANELS) and i not in edge0}
free = [i for i in range(len(SHEET.verts)) if VP[i] & set(PANELS) and nb0.get(i) and (i not in seam_v or i in seam_soft)]
for _ in range(6):
    for lam in (.5, -.53):
        new_pos = {}
        for i in free:
            nn = nbe[i] if i in edge0 else nb0[i]
            if nn:
                new_pos[i] = SHEET.verts[i] + (sum((SHEET.verts[j] for j in nn), Vector()) / len(nn) - SHEET.verts[i]) * lam
        for i, q in new_pos.items():
            SHEET.verts[i] = q
ulog = mdlib.untangle(SHEET)
out(f"panels smoothed: {len(free)} vertices, Taubin 6 rounds; untangled: {ulog if not isinstance(ulog, tuple) else ulog[0][-3:]}")

# --- below the seat the cloth falls straight (garment review 2026-12-14: at the back of each hip it dipped into the
# hollow behind the hip bone above the hem). Per 2 degree bin over the back half, the radius below the seat's fullest
# point may not fall under the straight line from that point to the hem: pushed out to it, faded in over 10 mm ---
pv = [i for i in range(len(SHEET.verts)) if VP[i] & set(PANELS)]
bins = {}
for i in pv:
    q = SHEET.verts[i]
    if q.y < CY + .02:
        bins.setdefault(int(math.degrees(ang(q)) // 2), []).append(i)
pushed, worst = 0, 0.0
dmap = {}
for b, ids in bins.items():
    top = [i for i in ids if SOLE + .96 < SHEET.verts[i].z < SOLE + 1.03]
    if not top:
        continue
    s_i = max(top, key=lambda i: rad(SHEET.verts[i]))
    zs, rs = SHEET.verts[s_i].z, rad(SHEET.verts[s_i])
    low = [i for i in ids if SHEET.verts[i].z < zs]
    if not low:
        continue
    h_i = min(low, key=lambda i: SHEET.verts[i].z)
    zh, rh = SHEET.verts[h_i].z, rad(SHEET.verts[h_i])
    for i in low:
        q = SHEET.verts[i]
        if zs - zh < .01:
            continue
        r_line = rs + (rh - rs) * (zs - q.z) / (zs - zh)
        d = r_line - rad(q)
        if d > .0003:
            dmap[i] = d * min(1.0, (zs - q.z) / .010)
# the pushes smoothed over the cloth (bin by bin they left a lumpy patch above the fur band: stage 4 v4 clay)
pvs = set(pv)
for _ in range(12):
    dmap = {i: (dmap.get(i, 0.0) + sum(dmap.get(j, 0.0) for j in nb0.get(i, ()) if j in pvs))
            / (1 + sum(1 for j in nb0.get(i, ()) if j in pvs)) for i in set(dmap) | {j for i in dmap for j in nb0.get(i, ()) if j in pvs}}
for i, d in dmap.items():
    if d > .00005:
        q = SHEET.verts[i]
        k = (rad(q) + d) / rad(q)
        SHEET.verts[i] = Vector((q.x * k, CY + (q.y - CY) * k, q.z))
        pushed += 1
        worst = max(worst, d)
out(f"below the seat: {pushed} vertices pushed out to the straight fall, at most {worst * 1000:.1f} mm")

# --- thickness ---------------------------------------------------------------------------------------------------------
used = sorted({i for f in SHEET.faces for i in f})
open_v = {i for e in mdlib.open_edges(SHEET.faces) for i in e}
# a panel seam keeps the panels' thickness: at T_BAND it stood 1 mm proud as a ridge down each seam (review 2026-12-14)
THICK = np.array([T_BAND if (VP[i] & set(BANDS) or i in open_v or (i in seam_v and i not in seam_soft)) else T_PANEL
                  for i in range(len(SHEET.verts))])
N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
nb = neighbours(SHEET.faces)
for _ in range(4):
    N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() if nb[i] else N[i]
         for i in range(len(N))]
ZTOP = max(SHEET.verts[i].z for i in used)
EDGE_LOW = [i for i in open_v if not (VP[i] & set(BANDS)) and SHEET.verts[i].z < ZTOP - .05]   # the hem and the slit
fur_pts = np.array([tuple(SHEET.verts[i]) for i in EDGE_LOW])
HEM_Z = float(np.median([SHEET.verts[i].z for i in EDGE_LOW]))


def face_tag(f, n):
    if n in BANDS:
        return TAGS["waistband"]
    c = sum((SHEET.verts[i] for i in f), Vector()) / len(f)
    if c.z < HEM_Z + FUR:                                    # the hem's band
        return TAGS["furzone"]
    d = np.min(np.linalg.norm(fur_pts - np.array(tuple(c)), axis=1))
    return TAGS["furzone"] if d < .015 else TAGS["panel"]    # 15 mm up each slit edge [pack: slit_edge_mm]


SHEET.tags = [face_tag(f, n) for f, n in zip(SHEET.faces, PIECE)]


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
    if rnd >= 2:
        for _ in range(6):
            for i in grow:
                if nb[i] and i not in open_v:
                    SHEET.verts[i] = SHEET.verts[i].lerp(sum((SHEET.verts[j] for j in nb[i]), Vector()) / len(nb[i]), .5)
        N2 = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
        for i in grow:
            N[i] = N2[i]
PART.tags = [TAGS["edge"] if s == 2 else (TAGS["lining"] if s == 1 and t != TAGS["waistband"] else t)
             for t, s in zip(PART.tags, SIDE)]
PIECE_IX = [NAMES.index(PIECE[k]) for k in PART.src]
out(f"thick: {len(PART.verts)} vertices, {len(PART.faces)} faces; open edge vertices {len(open_v)}")

# --- the object --------------------------------------------------------------------------------------------------------
old = bpy.data.objects.get(NAME)
if old is not None:
    bpy.data.objects.remove(old)
if MAT not in bpy.data.materials:
    bpy.data.materials.new(MAT)
o, tris = ml.make_object(NAME, PART, COLL, MAT, tag_attr=ATTR)
for attr, vals in (("SE_Piece", PIECE_IX), ("SE_Side", SIDE)):
    a = o.data.attributes.get(attr) or o.data.attributes.new(attr, "INT", "FACE")
    a.data.foreach_set("value", vals)
# Two triangles at the centre back came in twice (the same three vertices: the glTF export called the mesh "not valid",
# 2026-12-15); the second of each pair goes
import bmesh  # noqa: E402
_bm = bmesh.new()
_bm.from_mesh(o.data)
_seen, _dup = set(), []
for _f in _bm.faces:
    _k = frozenset(v.index for v in _f.verts)
    (_dup.append(_f) if _k in _seen else _seen.add(_k))
bmesh.ops.delete(_bm, geom=_dup, context="FACES_ONLY")
_bm.to_mesh(o.data)
_bm.free()
print("OUT duplicate faces removed", len(_dup))
o.parent = rig
o.modifiers.new("Armature", "ARMATURE").object = rig
out(f"{NAME}: {tris} triangles")

# --- checks ------------------------------------------------------------------------------------------------------------
me = {NAME: ml.world_mesh(o, True), "body": ml.world_mesh(body, True)}
own, pairs = ml.crossings(me)
out(f"crossings: self {own}; with the body {pairs}")
P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
off = ml.skin_offsets([Vector(p) for p in P], BT)
out(f"off the skin mm: min {off.min():.1f}, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")
arm = np.array([any(g.group in {vg.index for vg in body.vertex_groups if any(s in vg.name for s in
               ("Shoulder", "Elbow", "Wrist", "Finger", "ArmRoll", "Hand"))} and g.weight > 0.5 for g in v.groups)
               for v in body.data.vertices])
Bp = np.array([tuple(v) for v in BV])[~arm] * 1000
outer = np.array(sorted({i for f, s in zip(PART.faces, SIDE) if s == 0 for i in f}))
hd = mdsew.hull_depth(P[outer] * 1000, Bp)
out(f"outer face inside the body's hull mm: max {hd.max():.1f}, points deeper than 5 mm: {int((hd > 5).sum())} of {len(outer)}")
zs = (P[:, 2] - SOLE) * 100
out(f"height {zs.min():.1f}-{zs.max():.1f} cm above the sole; hem median {100 * (HEM_Z - SOLE):.1f}")
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(drape=OBJ.name, triangles=tris, crossings_self=own,
                                  crossings_body={'+'.join(k): v for k, v in pairs.items()},
                                  skin_min_mm=round(float(off.min()), 2), hull_depth_max_mm=round(float(hd.max()), 1),
                                  height_cm=[round(float(zs.min()), 1), round(float(zs.max()), 1)],
                                  band_stitch_faces=len(strip)), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
if "where" in OPT:
    Vt, Ft = PART.verts, PART.faces
    tree = BVHTree.FromPolygons(Vt, Ft)
    cnt = Counter()
    for a, b in tree.overlap(tree):
        if a < b and not set(Ft[a]) & set(Ft[b]):
            c = sum((Vector(Vt[i]) for i in Ft[a]), Vector()) / len(Ft[a])
            cnt[(round(math.degrees(ang(c)) / 5) * 5, round(100 * (c.z - SOLE), 0), NAMES[PIECE_IX[a]], SIDE[a],
                 NAMES[PIECE_IX[b]], SIDE[b])] += 1
    out("crossings by (deg, z cm, piece, side, piece, side):", cnt.most_common(20))
