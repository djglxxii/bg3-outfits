"""Gladiatrix mini skirt for HUM_F (part of the camp clothes item, projects/gladiatrix-costume). Stage 3: the model.

Cut from our Pop Princess Modest skirt (tools/create_pop_princess_skirt.py; PP_SkirtCovered, passed in game): the same
close fit tables (pl.fit_tables: the drape on the skin, 1 cm of A-line flare at the hem), the same 3 mm thickness (a
smooth lining tube inside, top and hem closed), drawn one-sided. The user (2026-12-10): start from it "without the
pleats"; "go with your picks": its close fit, our hem, soft gathers in the mesh.

What differs from the Pop Princess skirt:
- no waistband of its own: the top is gathered into a seam hidden under the sash belt, at the belt's middle
  (projects/gladiatrix/reference/pack/edges.json: belt front V 106.5-110, sides 110-114, back 110.5-115.5 cm);
- no pleats: soft gathers, about 24 rounded folds round the skirt, each its own size, at uneven spacing, 4.5 mm deep under the belt fading to
  2 mm at the hem (pieces.json, mini_skirt.folds; the depths and count are [mine]);
- the hem: 92.5 cm above the sole at the sides and back, dipping to 88.5 at the centre front (edges.json; the front
  view's dip, kept by the user). The hem band (gold edge, blue band, gold trim, 22 mm) is painted at stage 6; its
  faces are tagged.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/create_gladiatrix_mini.py -- [--save]

Coordinates are Blender's (x her left, y front, z up, metres); heights in the pack are cm above the sole. Faces tagged in
GX_Region: gathers 80, hem band 81, lining 82, edges 83, waistband 84.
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
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import pop_princess_lib as pl  # noqa: E402
import meshlib as ml  # noqa: E402
import mdsew  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
NAME, COLL, MAT, ATTR = "GX_Mini", "GX_CostumeItem", "GX_Costume", "GX_Region"
TAGS = dict(gathers=80, hemband=81, lining=82, edge=83, waistband=84)
REPORT = ROOT / "projects/gladiatrix-costume/review/stage3-mini.json"

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)


def zw(cm):
    return SOLE + cm / 100


# --- the numbers -------------------------------------------------------------------------------------------------------
M = 8 * 24                           # columns round the skirt, 8 per fold [mine]
FLARE = 0.010                        # m at the hem over the drape: the Pop Princess skirt's [as built there]
THICK = 0.003                        # the lining this far inside the outside's valleys [as Pop Princess]
DZ = 0.010                           # row spacing [as Pop Princess]
N_FOLDS = 24                         # [mine]
DEPTH_TOP, DEPTH_HEM = 0.0045, 0.002  # the gathers' depth under the belt and at the hem [mine]
SEAM_EASE = 0.012                    # the gathers open from 2 mm at the seam to full depth over this [mine]
BAND = 0.022                         # the hem band's height (0.5 + 1.2 + 0.5 cm, edges.json) [measured]

angles = np.linspace(0, 2 * math.pi, M, endpoint=False) + math.pi / 2     # column 0 at the centre front
zs, T, info = pl.fit_tables(angles, flare=FLARE)
R = T["close"]


def fr(a):
    """1 at the centre front, 0 from the sides round the back."""
    return max(0.0, math.sin(a))


def back(a):
    return max(0.0, -math.sin(a))


# the top: the belt's middle (cm): front 108.25, sides 112, back 113
top = np.array([zw(112 - 3.75 * fr(a) ** 2 + 1.0 * back(a)) for a in angles])
# the hem: 92.5 at the sides and back, 88.5 at the centre front
hem = np.array([zw(92.5 - 4.0 * fr(a) ** 2) for a in angles])     # a shallow V across the front (90 at x 10 cm)

# uneven fold spacing: a phase that runs N_FOLDS times round, wobbled [mine]
phase = N_FOLDS * (angles - math.pi / 2) + 0.35 * np.sin(3 * angles + 0.7) + 0.25 * np.sin(7 * angles + 2.1)
fold = 0.5 + 0.5 * np.cos(phase)                                          # 0 in a valley, 1 on a crest: rounded
# each fold its own size, 0.55-1.0 of the depth, so they read as gathers, not ribbing [mine]
fold *= 0.88 + 0.12 * np.sin(5 * angles + 1.3)   # spread evenly round the waistband, as gathering is (review mini-v1)


def radius(z, k):
    return float(np.interp(z, zs[::-1], R[::-1, k]))


def depth(u, z, k):
    """Gather depth at fraction u down the gathered part (0 at the waistband seam, 1 at the hem): full fullness
    from the seam (gathering is fullest where it is sewn), opening from 1.5 mm over SEAM_EASE."""
    d = DEPTH_TOP + (DEPTH_HEM - DEPTH_TOP) * u
    return 0.0015 + (d - 0.0015) * float(pl.ss(seam[k], seam[k] - SEAM_EASE, z))


# the waistband (review mini-v1: no closure, lumpy rim): a smooth band WB deep under the belt, standing WB_OUT proud;
# the gathers are sewn into its lower seam. The placket: at her left side under the left hip plate (pieces.json:
# belt_hooks), the back half laps over the front for PLACKET down from the top, LAP proud, its edge at the side.
WB, WB_OUT = 0.025, 0.001            # [mine; Pop Princess's band was 31 mm]
PLACKET, LAP, LAP_W = 0.10, 0.0028, 0.025       # [mine; pieces.json: placket 10 cm]
seam = top - WB


def lap(z, k):
    a = (angles[k] + math.pi) % (2 * math.pi) - math.pi            # 0 at her left side, negative toward the back
    across = float(pl.ss(0.0, -0.01, a) * pl.ss(-LAP_W / 0.17 - 0.03, -LAP_W / 0.17, a))
    return LAP * across * float(pl.ss(top[k] - PLACKET, top[k] - PLACKET + 0.01, z))


def point(z, k, out):
    r = radius(z, k) + out
    a = angles[k]
    return (r * math.cos(a), pl.AXIS_Y + r * math.sin(a), z)


NB = 3                                                              # waistband rows: top, middle, seam
NG = int(round(float(np.mean(seam - hem)) / DZ))                    # gather rows below the seam
rows = NB + NG


def zrow(i, k):
    if i < NB:
        return top[k] - WB * i / (NB - 1)
    return seam[k] + (hem[k] - seam[k]) * (i - NB + 1) / NG


def out_at(i, k, z):
    if i < NB:
        return WB_OUT + lap(z, k)
    return depth((i - NB + 1) / NG, z, k) * fold[k] + lap(z, k)


V, F, tags = [], [], []
grid = []
for i in range(rows):
    grid.append([len(V) + k for k in range(M)])
    for k in range(M):
        z = zrow(i, k)
        V.append(point(z, k, out_at(i, k, z)))
N_OUT = len(V)
for i in range(rows - 1):
    for k in range(M):
        k2 = (k + 1) % M
        F.append((grid[i][k], grid[i][k2], grid[i + 1][k2], grid[i + 1][k]))
        zc = V[grid[i + 1][k]][2]
        tags.append(TAGS["waistband"] if i < NB - 1 else (TAGS["hemband"] if zc < hem[k] + BAND - 1e-4 else TAGS["gathers"]))
# keep the cloth at least MIN_OFF off the skin (stage 3: 4-7 mm off the body; the Pop Princess table sits 1.5-3 mm
# off over the hips): push each column out radially, the push smoothed round and down the skirt [mine]
MIN_OFF = 0.0055
_body_w = [body.matrix_world @ v.co for v in body.data.vertices]
_skin = BVHTree.FromPolygons(_body_w, [tuple(p.vertices) for p in body.data.polygons])
def fold_max(a, w=5):
    """The largest push across a fold's width (8 columns), so a fold moves out whole and keeps its depth: a push
    per column lifts the valleys more than the crests and irons the gathers flat (review mini-v2) [mine]."""
    return np.max([np.roll(a, s, 1) for s in range(-w, w + 1)], axis=0)


PUSH = np.zeros((rows, M))
for _round in range(4):                      # radial, not along the skin's normal: repeat until it holds
    off0 = ml.skin_offsets([Vector(v) for v in V[:N_OUT]], _skin).reshape(rows, M) / 1000
    push = fold_max(np.clip(MIN_OFF + 0.0003 - off0, 0, None) * 1.3)
    for _ in range(6):
        push = np.maximum(push, (np.roll(push, 1, 1) + 2 * push + np.roll(push, -1, 1)) / 4)
        push = np.maximum(push, np.vstack([push[:1], (push[:-2] + 2 * push[1:-1] + push[2:]) / 4, push[-1:]]))
    PUSH += push
    for i in range(rows):
        for k in range(M):
            x, y, z = V[grid[i][k]]
            d = np.array([x, y - pl.AXIS_Y]); d /= np.linalg.norm(d)
            V[grid[i][k]] = (x + d[0] * push[i, k], y + d[1] * push[i, k], z)
# the waistband and the gathers under it are pulled round the body: onto the tape-measure line (the hull), 1 mm
# outside it, so the small of the back is bridged (review mini-v2: 5.8 mm inside at x -40 y -87 z 1110) [mine]
_arm = np.array([any(g.group in {vg.index for vg in body.vertex_groups if any(s in vg.name for s in
                ("Shoulder", "Elbow", "Wrist", "Finger", "ArmRoll", "Hand"))} and g.weight > 0.5 for g in v.groups)
                for v in body.data.vertices])
_B = np.array([tuple(v) for v in _body_w])[~_arm] * 1000
for _round in range(3):
    for _dz in (10.0, 7.0):
        hd = mdsew.hull_depth(np.array(V[:N_OUT]) * 1000, _B, dz=_dz).reshape(rows, M)
        hp = fold_max(np.clip(hd + 1.0, 0, None) / 1000)
        for _ in range(4):
            hp = np.maximum(hp, (np.roll(hp, 1, 1) + 2 * hp + np.roll(hp, -1, 1)) / 4)
            hp = np.maximum(hp, np.vstack([hp[:1], (hp[:-2] + 2 * hp[1:-1] + hp[2:]) / 4, hp[-1:]]))
        PUSH += hp
        for i in range(rows):
            for k in range(M):
                x, y, z = V[grid[i][k]]
                d = np.array([x, y - pl.AXIS_Y]); d /= np.linalg.norm(d)
                V[grid[i][k]] = (x + d[0] * hp[i, k], y + d[1] * hp[i, k], z)
P = np.array(V)
q = P[list(F[0][:3])]
if np.cross(q[1] - q[0], q[2] - q[0]) @ np.r_[q[0][:2] - [0, pl.AXIS_Y], 0] < 0:
    F = [f[::-1] for f in F]

# the lining: a smooth tube THICK inside the valleys, its top and bottom rows tucked THICK in from the edges
lin = []
for i in range(rows):
    lin.append([len(V) + k for k in range(M)])
    for k in range(M):
        z = zrow(i, k)
        zl = z - THICK if i == 0 else (z + THICK if i == rows - 1 else z)
        V.append(point(zl, k, PUSH[i, k] - THICK)[:2] + (zl,))
P = np.array(V)
LF = []
for i in range(rows - 1):
    for k in range(M):
        k2 = (k + 1) % M
        LF.append((lin[i][k], lin[i][k2], lin[i + 1][k2], lin[i + 1][k]))
q = P[list(LF[0][:3])]
if np.cross(q[1] - q[0], q[2] - q[0]) @ np.r_[q[0][:2] - [0, pl.AXIS_Y], 0] > 0:
    LF = [f[::-1] for f in LF]
F += LF
tags += [TAGS["lining"]] * len(LF)


def add(f, up):
    pts = P[list(f)]
    nrm = np.cross(pts[2] - pts[0], pts[3] - pts[1])
    F.append(tuple(f) if (nrm[2] > 0) == up else tuple(f[::-1]))
    tags.append(TAGS["edge"])


for k in range(M):
    k2 = (k + 1) % M
    add((grid[0][k], grid[0][k2], lin[0][k2], lin[0][k]), True)             # the top, under the belt
    add((grid[-1][k], grid[-1][k2], lin[-1][k2], lin[-1][k]), False)        # the hem

part = ml.Part()
part.add([Vector(v) for v in V], F, tags)
obj, tris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
print(f"OUT mini: {len(V)} vertices ({N_OUT} outside), {len(F)} faces, {tris} triangles; {rows} rows x {M} columns; "
      f"top {(top.min() - SOLE) * 100:.1f}-{(top.max() - SOLE) * 100:.1f} cm, hem {(hem.min() - SOLE) * 100:.1f}-"
      f"{(hem.max() - SOLE) * 100:.1f} cm above the sole")

# --- checks --------------------------------------------------------------------------------------------------------------
me = {NAME: ml.world_mesh(obj, triangles=True)}
own, _ = ml.crossings(me, against=[NAME])
BVw = [body.matrix_world @ v.co for v in body.data.vertices]
SKIN = BVHTree.FromPolygons(BVw, [tuple(p.vertices) for p in body.data.polygons])
TS = BVHTree.FromPolygons(me[NAME][0], me[NAME][1], all_triangles=True)
tri_tag = []
for poly in obj.data.polygons:
    tri_tag += [int(obj.data.attributes[ATTR].data[poly.index].value)] * (len(poly.vertices) - 2)
by = {}
for a, _b in TS.overlap(SKIN):
    by[tri_tag[a]] = by.get(tri_tag[a], 0) + 1
names = {v: k for k, v in TAGS.items()}
print("OUT self crossings", own[NAME])
print("OUT crossing the body:", {names[k]: v for k, v in sorted(by.items())} or 0)
so = ml.skin_offsets([Vector(v) for v in P[:N_OUT]], SKIN)
zo = P[:N_OUT, 2]
rep = {}
for label, sel in (("above 1.00", zo >= 1.00), ("0.95-1.00", (zo < 1.00) & (zo >= 0.95)), ("below 0.95", zo < 0.95)):
    if not sel.any():
        continue
    d = so[sel]
    rep[label] = dict(min=round(float(d.min()), 2), median=round(float(np.median(d)), 2), max=round(float(d.max()), 2))
    print(f"OUT outside off the skin mm, {label:11s} min {d.min():5.2f} median {np.median(d):6.2f} max {d.max():6.2f}")
# the tape-measure line: hanging cloth on or outside the body's hull (garment review §2, at most 5 mm inside) [mine]
arm = np.array([any(g.group in {vg.index for vg in body.vertex_groups if any(s in vg.name for s in
               ("Shoulder", "Elbow", "Wrist", "Finger", "ArmRoll", "Hand"))} and g.weight > 0.5 for g in v.groups)
               for v in body.data.vertices])
B = np.array(BVw)[~arm] * 1000
hd = mdsew.hull_depth(P[:N_OUT] * 1000, B)
print(f"OUT inside the body's hull mm: max {hd.max():.1f}, points deeper than 5 mm: {int((hd > 5).sum())} of {N_OUT}")
lin_i = np.array([k for row in lin for k in row])
sl = ml.skin_offsets([Vector(v) for v in P[lin_i]], SKIN)
print(f"OUT lining off the skin mm: min {sl.min():.2f}, {int((sl < 0).sum())} of {len(sl)} points inside")
dd = [depth(u, seam[0] + (hem[0] - seam[0]) * u, 0) * 1000 for u in (0.0, 0.1, 0.5, 1.0)]
print(f"OUT push to {MIN_OFF * 1000:.1f} mm: max {PUSH.max() * 1000:.1f} mm, columns pushed {int((PUSH.max(0) > 1e-4).sum())} of {M}")
print("OUT gather depth mm at u 0, 0.1, 0.5, 1 (centre front column):", [round(x, 2) for x in dd])
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(tris=tris, vertices=len(V), crossings_self=own[NAME],
                                  crossings_body={names[k]: v for k, v in by.items()}, off_skin_mm=rep,
                                  hull_depth_max_mm=round(float(hd.max()), 1), hull_deeper_5mm=int((hd > 5).sum()),
                                  lining_inside=int((sl < 0).sum()),
                                  top_cm=[round(float((top.min() - SOLE) * 100), 2), round(float((top.max() - SOLE) * 100), 2)],
                                  hem_cm=[round(float((hem.min() - SOLE) * 100), 2), round(float((hem.max() - SOLE) * 100), 2)]),
                             indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
if "--where" in ARGS:
    Pl = P[lin_i][sl < 0]
    ang = (np.degrees(np.arctan2(Pl[:, 1] - pl.AXIS_Y, Pl[:, 0])) - 90) % 360
    zc = (Pl[:, 2] - SOLE) * 100
    tz = np.interp(ang, (np.degrees(angles - math.pi / 2) % 360), (top - SOLE) * 100)
    print("OUT lining inside: cm below the top", np.percentile(tz - zc, [0, 50, 90, 100]).round(1),
          "angles from the front (deg) histogram", np.histogram(ang, bins=12, range=(0, 360))[0])
if "--where-tris" in ARGS:
    Vt, Ft = me[NAME]
    cs = []
    for a, _b in TS.overlap(SKIN):
        c = np.mean([Vt[i] for i in Ft[a]], axis=0); cs.append(c)
    cs = np.array(cs)
    ang = (np.degrees(np.arctan2(cs[:, 1] - pl.AXIS_Y, cs[:, 0])) - 90) % 360
    print("OUT lining-skin touches: z cm", np.percentile((cs[:, 2] - SOLE) * 100, [0, 50, 100]).round(1), "angle deg", np.percentile(ang, [0, 50, 100]).round(0))
