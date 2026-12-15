"""Santa's Enchantress skirt: the white fur band round the hem and up both edges of the slit (SE_SkirtFur). Stage 3.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_skirt_fur.py -- [--save]

Route (pieces.json skirt_fur, the user's pick at intake): the Sock Hop collar fur (tools/create_sock_hop_top.py, the
collar: a plush roll of fur fabric with real thickness, 12 mm; tools/create_sock_hop_collar_fur.py, the fur cards on it,
passed in game). This script makes the roll; the cards follow it.

The object: a strip of fur fabric sewn onto the skirt's outer face, as a trim is. Its inner face lies IN mm off the
velvet (the skirt's outer face, SE_Skirt side 0), its outer face T over it; its top edge rounds down onto the velvet (a
quarter round of radius T across), its bottom edge rolls past the velvet's hem (meshlib.thick_sheet's lip, radius T/2),
so the fur covers the hem from outside and below.
- where: within W_HEM of the hem (70 mm [pack: skirt_fur]) or within W_SLIT of either slit edge (15 mm [pack]); a
  vertex's field f = min(height over the hem / W_HEM, distance to the slit's edge / W_SLIT), the band f <= 1, cut along
  the line f = 1 on the skirt's outer face (one subdivision first, every new point laid back on it)
- thickness: T_HEM on the hem, T_SLIT up the slit, blended at the corner (the slit's pom-pom sits there); within the V
  near its top, never over GAP_SHARE of the gap to the other edge, so the two edges' rolls never meet (the bow covers it)

Numbers [mine] unless marked: T_HEM 12 mm (the Sock Hop collar's), T_SLIT 7 mm, IN 0.4 mm.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME, SKIRT, COLL, MAT, ATTR = "SE_SkirtFur", "SE_Skirt", "SE_ClothesItem", "SE_Clothes", "SE_Region"
TAG_FUR = 86
W_HEM, W_SLIT = .070, .015
T_HEM, T_SLIT, IN = .012, .007, .0004
GAP_SHARE = .45
LIP = 6
SOLE, CY = -0.00676, -0.0199
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-skirt-fur.json"


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
sk = bpy.data.objects[SKIRT]
me = sk.data
side = [0] * len(me.polygons)
me.attributes["SE_Side"].data.foreach_get("value", side)
piece = [0] * len(me.polygons)
me.attributes["SE_Piece"].data.foreach_get("value", piece)
MW = sk.matrix_world
SV = [MW @ v.co for v in me.vertices]
ZMAX = SOLE + 1.04                                   # the patch: the outer face below 104 cm
ZEDGE = SOLE + 1.00                                  # its boundary below 100 cm is the hem and the slit (v2 read the patch's
#                                                      own top, at 100 cm when the patch stopped there, as hem)
outer_tris = []
tri_piece = []
for p in me.polygons:
    if side[p.index] != 0 or max(SV[i].z for i in p.vertices) > ZMAX:
        continue
    vs = list(p.vertices)
    for k in range(1, len(vs) - 1):
        outer_tris.append((vs[0], vs[k], vs[k + 1]))
        tri_piece.append(piece[p.index])
# the skirt's whole outer face, for laying points back on it
ALL_OUT = [tuple(p.vertices) for p in me.polygons if side[p.index] == 0]
OT = BVHTree.FromPolygons(SV, ALL_OUT)

# --- the boundary of the patch at the hem and the slit (the outer face's edge, where the skirt's lip starts) ----------
ecount = defaultdict(list)
for t, (a, b, c) in enumerate(outer_tris):
    for e in ((a, b), (b, c), (c, a)):
        ecount[(min(e), max(e))].append(t)
bnd = [(e, ts[0]) for e, ts in ecount.items() if len(ts) == 1 and max(SV[e[0]].z, SV[e[1]].z) < ZEDGE]
BV_ids = sorted({i for e, _ in bnd for i in e})
BP = np.array([tuple(SV[i]) for i in BV_ids])
bpiece = {}
for e, t in bnd:
    for i in e:
        bpiece.setdefault(i, tri_piece[t])
HEM_Z = float(np.median(BP[:, 2]))
BPC = np.array([bpiece[i] for i in BV_ids])
# the slit: boundary points of the two pieces that form it (centre front 1, side R 3: MD's order), on her right front,
# above the hem's own rise (v1 took any point 6 mm over the median for the slit: the hem at the seams, thinned there)
is_hem = ~(np.isin(BPC, [1, 3]) & (BP[:, 0] < 0) & (BP[:, 1] > CY) & (BP[:, 2] > HEM_Z + .010))
ang_b = np.arctan2(BP[:, 1] - CY, BP[:, 0])
HA, HZ = ang_b[is_hem], BP[is_hem, 2]
o = np.argsort(HA)
HA, HZ = HA[o], HZ[o]
HA_ext = np.r_[HA - 2 * np.pi, HA, HA + 2 * np.pi]
HZ_ext = np.r_[HZ, HZ, HZ]
SL = ~is_hem
SLP = BP[SL]
SL_piece = np.array([bpiece[BV_ids[k]] for k in np.where(SL)[0]])
out(f"patch {len(outer_tris)} triangles; boundary {len(BV_ids)} points, hem median {100 * (HEM_Z - SOLE):.1f} cm, "
    f"slit {int(SL.sum())} points up to {100 * (SLP[:, 2].max() - SOLE):.1f} cm, pieces {sorted(set(SL_piece.tolist()))}")
# the gap across the slit at each slit point: to the nearest slit point of the other piece
GAP = np.full(len(SLP), 1.0)
for k in range(len(SLP)):
    other = SL_piece != SL_piece[k]
    if other.any():
        GAP[k] = float(np.min(np.linalg.norm(SLP[other] - SLP[k], axis=1)))


def field(p):
    """(f, d_hem, d_slit, gap at the nearest slit point) for a point on the skirt's outer face."""
    a = math.atan2(p[1] - CY, p[0])
    hz = float(np.interp(a, HA_ext, HZ_ext))
    dh = max(0.0, p[2] - hz)
    if len(SLP):
        dd = np.linalg.norm(SLP - np.asarray(p), axis=1)
        k = int(np.argmin(dd))
        ds, gp = float(dd[k]), float(GAP[k])
    else:
        ds, gp = 1.0, 1.0
    return min(dh / W_HEM, ds / W_SLIT), dh, ds, gp


# --- subdivide once (midpoints laid back on the outer face), then cut along f = 1 -----------------------------------
verts = [Vector(SV[i]) for i in range(len(SV))]
mid = {}


def midpoint(a, b):
    k = (min(a, b), max(a, b))
    if k not in mid:
        q = (verts[a] + verts[b]) / 2
        loc = OT.find_nearest(q)[0]
        verts.append(loc if loc is not None else q)
        mid[k] = len(verts) - 1
    return mid[k]


tris = []
SUB = "sub=1" in ARGS                               # one subdivision: 42.6k triangles in v1; off by default [mine]
for a, b, c in outer_tris:
    if SUB:
        ab, bc, ca = midpoint(a, b), midpoint(b, c), midpoint(c, a)
        tris += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    else:
        tris.append((a, b, c))
used = sorted({i for t in tris for i in t})
F = {i: field(tuple(verts[i])) for i in used}
cut = {}


def cut_point(a, b):
    k = (min(a, b), max(a, b))
    if k not in cut:
        fa, fb = F[a][0], F[b][0]
        t = (1 - fa) / (fb - fa)
        q = verts[a].lerp(verts[b], t)
        loc = OT.find_nearest(q)[0]
        verts.append(loc if loc is not None else q)
        i = len(verts) - 1
        F[i] = field(tuple(verts[i]))
        F[i] = (1.0,) + F[i][1:]
        cut[k] = i
    return cut[k]


band = []
for t in tris:
    inside = [F[i][0] <= 1 for i in t]
    n_in = sum(inside)
    if n_in == 3:
        band.append(t)
    elif n_in == 0:
        continue
    else:
        poly = []
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]
            if inside[k]:
                poly.append(a)
            if inside[k] != inside[(k + 1) % 3]:
                poly.append(cut_point(a, b))
        for k in range(1, len(poly) - 1):
            band.append((poly[0], poly[k], poly[k + 1]))
keep = sorted({i for t in band for i in t})
re = {o_: n for n, o_ in enumerate(keep)}
sheet = ml.Part()
sheet.verts = [verts[i].copy() for i in keep]
sheet.faces = [tuple(re[i] for i in t) for t in band]
sheet.tags = [TAG_FUR] * len(sheet.faces)
FF = [F[i] for i in keep]
out(f"band: {len(sheet.faces)} triangles, {len(sheet.verts)} vertices")

# --- thickness: hem / slit blended, the top rounded onto the velvet, the V's top kept apart -------------------------
N = ml.sheet_normals(sheet.verts, sheet.faces)
TH = []
for (f, dh, ds, gp) in FF:
    b = float(np.clip((ds / W_SLIT - dh / W_HEM) * 4 + .5, 0, 1))       # 1: the hem's band, 0: the slit's
    T = T_SLIT + (T_HEM - T_SLIT) * b
    W = W_SLIT + (W_HEM - W_SLIT) * b
    if gp < 1.0 and b < 1:
        T = min(T, max(.0008, GAP_SHARE * gp) * (1 - b) + T * b)
    dist_top = max(0.0, (1 - f)) * W                                      # to the band's top line (m)
    r = min(T, W / 2)
    h = T * math.sqrt(max(0.0, 1 - (1 - min(dist_top, r) / r) ** 2)) if r > 0 else T
    TH.append(max(.0003, h))
inner = ml.Part()
inner.verts = [v + n * IN for v, n in zip(sheet.verts, N)]
inner.faces, inner.tags = sheet.faces, sheet.tags
n0 = len(inner.verts)
def build(TH):
    PART, SIDE = ml.thick_sheet(inner, TH, LIP, normals=N)
    # the top line closes flat onto the velvet: there the outer face comes down to the inner (the quarter round's foot), so
    # its lip (a 0.3 mm roll along a cut line) goes and each outer vertex there is its inner one. v1-v2: 14 crossings of
    # those tiny rolls at her left side seam, and half the band's triangles
    n0 = len(inner.verts)
    _oe = defaultdict(int)
    for f in inner.faces:
        for k in range(3):
            _oe[(min(f[k], f[(k + 1) % 3]), max(f[k], f[(k + 1) % 3]))] += 1
    _bv = {i for e, c in _oe.items() if c == 1 for i in e}
    top = {i for i, ff in enumerate(FF) if ff[0] > .98 and i in _bv}
    # each roll vertex belongs to the edge vertex it was made round (within its roll's radius: the nearest inner vertex);
    # v3 tested only a face's corners on the two faces, so a roll's middle faces stayed, hanging (7 crossings)
    from mathutils.kdtree import KDTree
    kd = KDTree(n0)
    for k_, v_ in enumerate(inner.verts):
        kd.insert(v_, k_)
    kd.balance()
    keepf, keept, keeps = [], [], []
    for f, t, sd in zip(PART.faces, PART.tags, SIDE):
        if sd == 2:
            base = {i % n0 if i < 2 * n0 else kd.find(PART.verts[i])[1] for i in f}
            if base and base <= top:
                continue
        keepf.append(tuple(i - n0 if (n0 <= i < 2 * n0 and (i - n0) in top) else i for i in f))
        keept.append(t)
        keeps.append(sd)
    usedv = sorted({i for f in keepf for i in f})
    rv = {o_: k for k, o_ in enumerate(usedv)}
    PART.verts = [PART.verts[i] for i in usedv]
    PART.faces = [tuple(rv[i] for i in f) for f in keepf]
    PART.tags, SIDE = keept, keeps

    return PART, SIDE, top


_nb = defaultdict(set)
for f in inner.faces:
    for k in range(3):
        _nb[f[k]].add(f[(k + 1) % 3])
        _nb[f[(k + 1) % 3]].add(f[k])
# where two rolled edges still meet (inside the V's top), the fur is thinner there: thinned to 60% a round round each
# crossing and built again, as the skirt's own thickness (tools/import_santa_enchantress_md_skirt.py) [mine]
for rnd in range(8):
    PART, SIDE, top = build(TH)
    tree = BVHTree.FromPolygons(PART.verts, PART.faces)
    hits = [(a, b) for a, b in tree.overlap(tree) if a < b and not set(PART.faces[a]) & set(PART.faces[b])]
    out(f"thickness round {rnd}: {len(hits)} crossing pairs; top line closed flat: {len(top)} vertices")
    if not hits:
        break
    grow = set()
    for a, b in hits:
        for i_ in PART.faces[a] + PART.faces[b]:
            q = PART.verts[i_]
            k_ = min(range(n0), key=lambda m: (inner.verts[m] - q).length)
            grow.add(k_)
    for _ in range(2):
        for i_ in list(grow):
            grow |= _nb[i_]
    for i_ in grow:
        TH[i_] = max(.0003, TH[i_] * .6)


if NAME in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects[NAME])
o_, tris_n = ml.make_object(NAME, PART, COLL, MAT, tag_attr=ATTR)
a_ = o_.data.attributes.get("SE_Side") or o_.data.attributes.new("SE_Side", "INT", "FACE")
a_.data.foreach_set("value", SIDE)
o_.parent = rig
o_.modifiers.new("Armature", "ARMATURE").object = rig
out(f"{NAME}: {tris_n} triangles")

# --- checks ------------------------------------------------------------------------------------------------------------
meshes = {NAME: ml.world_mesh(o_, True), SKIRT: ml.world_mesh(sk, True), "body": ml.world_mesh(body, True)}
own, pairs = ml.crossings(meshes)
out(f"crossings: self {own}; between {pairs}")
P = np.array([tuple(o_.matrix_world @ v.co) for v in o_.data.vertices])
zs = (P[:, 2] - SOLE) * 100
outer_h = [TH[i] for i in range(len(TH))]
out(f"height {zs.min():.1f}-{zs.max():.1f} cm; thickness mm p50 {1000 * np.median(outer_h):.1f} max {1000 * max(outer_h):.1f}; "
    f"below the hem {100 * (HEM_Z - P[:, 2].min()):.2f} cm")
REPORT.write_text(json.dumps(dict(triangles=tris_n, crossings_self=own, crossings={'+'.join(k): v for k, v in pairs.items()},
                                  height_cm=[round(float(zs.min()), 1), round(float(zs.max()), 1)]), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)

if "where=1" in ARGS:
    from collections import Counter
    Vt, Ft = PART.verts, PART.faces
    tree = BVHTree.FromPolygons(Vt, Ft)
    cnt = Counter()
    for a, b in tree.overlap(tree):
        if a < b and not set(Ft[a]) & set(Ft[b]):
            c = sum((Vector(Vt[i]) for i in Ft[a]), Vector()) / len(Ft[a])
            cnt[(round(math.degrees(math.atan2(c.y - CY, c.x)) / 10) * 10, round(100 * (c.z - SOLE)), SIDE[a], SIDE[b])] += 1
    out("crossings by (deg, z cm, side, side):", cnt.most_common(20))
if "where=2" in ARGS:
    tree = BVHTree.FromPolygons(PART.verts, PART.faces)
    for a, b in tree.overlap(tree):
        if a < b and not set(PART.faces[a]) & set(PART.faces[b]):
            for fi in (a, b):
                c = sum((Vector(PART.verts[i]) for i in PART.faces[fi]), Vector()) / len(PART.faces[fi])
                near = min(range(n0), key=lambda m: (inner.verts[m] - c).length)
                out(f"face {fi} side {SIDE[fi]} at x {1000 * c.x:.1f} y {1000 * (c.y - CY):.1f} z {100 * (c.z - SOLE):.2f}; "
                    f"nearest sheet vertex {near}: f {FF[near][0]:.2f} dh {1000 * FF[near][1]:.0f} ds {1000 * FF[near][2]:.1f} "
                    f"gap {1000 * FF[near][3]:.1f} T {1000 * TH[near]:.2f} top {near in top}")
