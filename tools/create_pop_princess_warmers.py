"""Pop Princess leg warmers for HUM_F (camp shoes item, projects/pop-princess-shoes). Stage 3: the model.

The object (tools/pop_princess_warmer_tube.py): a straight chunky rib tube, smooth on the calf from 52 to 38 cm, its
extra length stacked below as four soft rolls between creases, falling over the shoe as a short bell to the hem (low
behind, over the laces in front); sizes read off the approved pack. One layer, turned inside at both edges as the Y2K
jeans' hem: a cuff CUFF deep at the top, a narrow turn at the hem [mine]. The rib is painted (stage 6). One-sided, as
the jeans.

Object PP_Warmer (collection PP_ShoesItem, material PP_Shoes, attribute PP_Region): knit 89, turned inside 90 [mine].

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_warmers.py -- [--save]
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import pop_princess_warmer_tube as wt  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage3-warmers.json"))
MM = ml.MM
COLL, MAT, ATTR, NAME = "PP_ShoesItem", "PP_Shoes", "PP_Region", "PP_Warmer"
REGIONS = dict(knit=89, inside=90)
T = float(OPT.get("thick", 5.0)) * MM          # the knit's thickness at the turned edges [mine: a chunky rib, 4-6 mm;
                                                # v1's 2.5 read as a sheet at the hem]
CUFF = 0.030                                    # the top's turned cuff, rest length [mine]
CLR = 2.0 * MM                                  # the knit's inner face off the shoe [Aerobics: at least 1.5 mm]
SLACK = (4.0 * MM, 20.0 * MM)                   # the hem's inner face off the shoe, in front and behind: it rests on the
                                                # laces and curls in to the shoe round the sides [mine; the painted
                                                # front view: about 2 cm off the shoe each side]
HEM_HARM = 6                                    # the hem's plan keeps this many harmonics round the leg [mine]

# ---- the shoe and the shin: push any point back off them (none should need it)
# --shoe=maryjane (the user, 2026-12-03: the Sock Hop Mary Janes in place of the high-tops; the warmers long over the
# strap): the colliders are the Mary Janes and their sock (tools/pop_princess_mary_janes.py), the skin is Sock Hop's
# reshaped lower leg (SH_Leg_Skin, the shoes mask shins and knees) with the body above it, and the leg table the tube
# is sized from (wt.LEG) is measured again on that leg by rays, as the bare leg's was. The design (folds, widths, hem
# heights) is unchanged.
SHOE_MODE = OPT.get("shoe", "maryjane")
SHOES = dict(hightop=("PP_ShoeUpper", "PP_ShoeSole", "PP_ShoeLaces", "PP_ShoeEyelets"),
             maryjane=("SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"))[SHOE_MODE]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
SHOE_V, SHOE_F = [], []
for n in SHOES:
    v, f = ml.world_mesh(bpy.data.objects[n], triangles=True)
    k = len(SHOE_V)
    SHOE_V += v
    SHOE_F += [tuple(i + k for i in q) for q in f if all(v[i].x > 0 for i in q)]
SHOE = BVHTree.FromPolygons(SHOE_V, SHOE_F, all_triangles=True)
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BT = ml.world_mesh(body, triangles=True)
if SHOE_MODE == "maryjane":
    LV, LT = ml.world_mesh(bpy.data.objects["SH_Leg_Skin"], triangles=True)
    top = max(v.z for v in LV) - 0.004                          # the body above the skin piece (the knee and thigh)
    SV = list(LV) + list(BV)
    ST = [t for t in LT if all(LV[i].x > 0 for i in t)] +          [tuple(i + len(LV) for i in t) for t in BT if all(BV[i].x > 0.02 and top < BV[i].z < 0.75 for i in t)]
    SKIN = BVHTree.FromPolygons(SV, ST, all_triangles=True)
    sock_v, sock_f = ml.world_mesh(bpy.data.objects["SH_Sock"], triangles=True)
    LEGRAY = BVHTree.FromPolygons(SV + sock_v, ST + [tuple(i + len(SV) for i in t) for t in sock_f
                                                     if all(sock_v[i].x > 0 for i in t)], all_triangles=True)
    rows = []
    for z, x0, x1, y0, y1 in wt.LEG:                            # four rays in from the old section's sides, at its centre
        c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, z))
        ext = []
        for d in (Vector((-1, 0, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 1, 0))):
            hit = LEGRAY.ray_cast(c + d * 0.15, -d, 0.15)[0]
            ext.append(None if hit is None else (hit.x if d.x else hit.y))
        rows.append([z] + [e if e is not None else o for e, o in zip(ext, (x0, x1, y0, y1))])
    old_leg = wt.LEG.copy()
    wt.LEG = np.array(rows)
    print("OUT leg table, bare -> heeled (z: dx0 dx1 dy0 dy1 mm):",
          [(round(float(a[0]), 2), *[round(float(b[k] - a[k]) * 1000) for k in range(1, 5)]) for a, b in zip(old_leg, wt.LEG)])
else:
    SKIN = BVHTree.FromPolygons(BV, [t for t in BT if all(BV[i].x > 0.02 and BV[i].z < 0.75 for i in t)], all_triangles=True)

# ---- the hem's plan: the measured ellipse, but never more than T + CLR + SLACK off the shoe (or the leg) under it,
#      seen from outside along each column, so in front it rests on the laces and round the sides it curls in to
#      the shoe; behind, the ellipse flares over the heel. Kept smooth. (v1 tucked it back into the collar under
#      the folds: a shelf; then hung it as a straight pipe beside the shoe.)
nc = wt.N_COLS
hem_r = np.zeros(nc)
for j in range(nc):
    th = 2 * np.pi * j / nc
    d = Vector((np.sin(th), np.cos(th), 0.0))
    c = Vector((*wt.HEM_C, wt.hem_height(th)))
    r = []
    for dz in np.arange(-0.004, 0.0141, 0.002):                 # the outermost surface from 4 mm under the hem to
        o = c + Vector((0, 0, dz))                              # 14 mm over it [Aerobics' shoe envelope]: the
        r += [(hit[0] - o).to_2d().length for hit in            # laces slope, so a ray at the hem's own height
              (tree.ray_cast(o + d * 0.25, -d, 0.25) for tree in (SHOE, SKIN)) if hit[0] is not None]
    re = float(np.hypot(*(wt.hem_ellipse(th) - np.array(wt.HEM_C))))
    slack = SLACK[0] + (SLACK[1] - SLACK[0]) * wt.back(th)
    hem_r[j] = min(re, max(r) + T + CLR + slack) if r else re
want_r = np.maximum.reduce([np.roll(hem_r, k) for k in (-1, 0, 1)])
for _ in range(8):                                              # smooth, never under what it must clear
    spec = np.fft.rfft(np.maximum(hem_r, want_r))
    spec[HEM_HARM + 1:] = 0
    hem_r = np.fft.irfft(spec, nc)
hem_r = np.maximum(hem_r, want_r - 1.0 * MM)
ths = 2 * np.pi * np.arange(nc) / nc
HEM = np.stack((wt.HEM_C[0] + hem_r * np.sin(ths), wt.HEM_C[1] + hem_r * np.cos(ths)), 1)
G, S2 = wt.grid(nc, HEM)
nr = G.shape[0]
print("OUT hem across/deep mm", round((HEM[:, 0].max() - HEM[:, 0].min()) * 1000), round((HEM[:, 1].max() - HEM[:, 1].min()) * 1000))
def push(G, log=None):
    """Each grid point moved off the shoe (T + CLR) and the skin (3 mm) along the nearest face's normal. With the Mary
    Janes the shoe is cleared radially instead, from the tube's axis at the point's height to the shoe's outermost
    surface along that line (a ray from outside): the nearest face's normal at the buckle's corners tented single
    points into V-shaped nicks [rendered 2026-12-03]."""
    out = G.copy()
    for i in range(nr):
        for j in range(nc):
            p = Vector(G[i, j])
            trees = ((SHOE, T + CLR), (SKIN, 3.0 * MM))
            if SHOE_MODE == "maryjane":
                cx, cy = wt.envelope(p.z)[:2]
                c = Vector((cx, cy, p.z))
                d = (p - c)
                d.z = 0
                if d.length > 1e-6:
                    d.normalize()
                    hit = SHOE.ray_cast(c + d * 0.25, -d, 0.25)[0]
                    if hit is not None:
                        need = (hit - c).to_2d().length + T + CLR
                        have = (p - c).to_2d().length
                        if have < need:
                            p = p + d * (need - have)
                            if log is not None:
                                log.append((i, j, round((need - have) / MM, 1)))
                trees = ((SKIN, 3.0 * MM),)
            for tree, want in trees:
                loc, nor, _, dist = tree.find_nearest(p)
                if loc is not None and dist < 0.03:
                    d = (p - loc).dot(nor)
                    if d < want:
                        p = p + nor * (want - d)
                        if log is not None:
                            log.append((i, j, round((want - d) / MM, 1)))
            out[i, j] = tuple(p)
    return out


PUSHED = []
G0 = G.copy()
G = push(G0, PUSHED)
pushed = len(PUSHED)
# A point pushed on its own off a strap's edge or the buckle left a dent or a spike in the knit (the Mary Janes,
# 2026-12-03, up to 9.8 mm at one point). Spread the push to its neighbours: blur the displacement a little round and
# down the grid, then push once more, so the pushed point keeps its clearance and the knit round it eases out with it.
# (Blurring with each point's own push kept as a floor, six times over, compounded to 27 mm and 12 self-crossings.)
if SHOE_MODE == "maryjane":
    D = G - G0
    for _k in range(int(OPT.get("blur", 6))):          # 6: no self-crossings (0: 2, 3: 0 but 17 mm pushes) [measured]
        Dp = np.pad(D, ((1, 1), (0, 0), (0, 0)), mode="edge")
        D = (2 * D + np.roll(D, 1, 1) + np.roll(D, -1, 1) + Dp[:-2] + Dp[2:]) / 6
    G = push(G0 + D)
print("OUT pushed max mm", round(float(np.linalg.norm(G - G0, axis=2).max() / MM), 1))


print('OUT pushed (row of %d, column, mm):' % nr, PUSHED)

# ---- the outer knit: quads facing out
def vid(i, j):
    return i * nc + (j % nc)


V = [Vector(p) for p in G.reshape(-1, 3)]
F = [(vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)) for i in range(nr - 1) for j in range(nc)]
probe = F[(nr // 3) * nc + 5]
cen = sum((V[k] for k in probe), Vector()) / 4
ax = Vector((*wt.leg_at(cen.z)[0:1], 0, 0))
x0, x1, y0, y1 = wt.leg_at(cen.z)
if ml.newell(V, list(probe)).dot(cen - Vector(((x0 + x1) / 2, (y0 + y1) / 2, cen.z))) < 0:
    F = [tuple(reversed(f)) for f in F]
tags = [REGIONS["knit"]] * len(F)
VN = [Vector() for _ in V]
for f in F:
    n_ = ml.newell(V, list(f))
    for k in f:
        VN[k] += n_
VN = [n_.normalized() for n_ in VN]


# ---- the turned edges (the jeans' hem): round over the edge, then up (or down) inside
def turn(edge_rows, depth_rows):
    """edge_rows: the outer rows from the edge inward. A rounded lip over the edge, then depth_rows rows T inside."""
    first = edge_rows[0]
    out_dir = [(V[vid(first, j)] - V[vid(edge_rows[1], j)]).normalized() for j in range(nc)]
    rows_ = [[vid(first, j) for j in range(nc)]]
    for off, dn, r in ((0.35, 0.28, 0), (0.75, 0.22, 0)) + tuple((1.0, 0.0, r) for r in range(depth_rows + 1)):
        row = []
        for j in range(nc):
            i = vid(edge_rows[r], j)
            row.append(len(V))
            V.append(V[i] - VN[i] * (T * off) + out_dir[j] * (T * dn))
        rows_.append(row)
    outer = next(f for f in F if vid(edge_rows[0], 0) in f and vid(edge_rows[0], 1) in f)
    flip = outer.index(vid(edge_rows[0], 1)) == (outer.index(vid(edge_rows[0], 0)) + 1) % len(outer)
    for a, b in zip(rows_, rows_[1:]):
        for j in range(nc):
            j1 = (j + 1) % nc
            q = (a[j], a[j1], b[j1], b[j])
            F.append(tuple(reversed(q)) if flip else q)
            tags.append(REGIONS["inside"])


n_cuff = int(np.searchsorted(S2, CUFF))
turn(list(range(0, n_cuff + 1)), n_cuff)
turn(list(range(nr - 1, nr - 4, -1)), 2)

part = ml.Part()
part.add(V, F, tags)
print("OUT tidy", ml.tidy(part))
obj, tris = ml.make_object(NAME, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=None)

# ---- checks
me = {NAME: ml.world_mesh(obj, triangles=True)}
for n in SHOES:
    me[n] = ml.world_mesh(bpy.data.objects[n], triangles=True)
own, pairs = ml.crossings(me, against=[NAME])
WV = [v for v in me[NAME][0] if v.x > 0]
so = ml.skin_offsets([v for v in WV if v.z > 0.364], SKIN)          # the knee region is drawn: the warmer stays off it
inside_shoe = 0
for v in WV:
    loc, nor, _, dist = SHOE.find_nearest(v)
    if loc is not None and dist < 0.02 and (v - loc).dot(nor) < 0:
        inside_shoe += 1
P = np.array([tuple(v) for v in WV])
across, deep = {}, {}
for z in sorted(set(wt.PAINTED_ACROSS) | set(wt.PAINTED_DEEP)):
    band = P[np.abs(P[:, 2] - z) < 0.006]
    if len(band):
        across[z] = (round((band[:, 0].max() - band[:, 0].min()) * 1000), wt.PAINTED_ACROSS.get(z))
        deep[z] = (round((band[:, 1].max() - band[:, 1].min()) * 1000), wt.PAINTED_DEEP.get(z))
print(f"OUT {NAME}: {len(V)} vertices a leg, {tris} triangles both; pushed back off the colliders {pushed}; "
      f"crossings self {own[NAME]}, with the shoe {dict((f'{a} x {b}', v) for (a, b), v in pairs.items())}; "
      f"inside the shoe {inside_shoe}; off the knee's skin (z > 0.364) mm min {so.min():.1f} median {np.median(so):.1f}; "
      f"z {P[:, 2].min():.3f}..{P[:, 2].max():.3f}")
print("OUT across (front view) built / painted mm:", across)
print("OUT deep (side view) built / painted mm:", deep)
REPORT.write_text(json.dumps(dict(tris=tris, crossings_self=own[NAME], crossings_shoe={f"{a} x {b}": v for (a, b), v in pairs.items()},
                                  inside_shoe=inside_shoe, knee_offset_mm=[round(float(so.min()), 2), round(float(np.median(so)), 2)],
                                  across_mm={str(k): v for k, v in across.items()}, deep_mm={str(k): v for k, v in deep.items()}), indent=1) + "\n",
                  encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
