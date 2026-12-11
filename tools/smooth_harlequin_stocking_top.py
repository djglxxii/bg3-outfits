"""Harlequin Heels and Stockings 1.0.0.56: smooth the stockings' offset under the gold top band.

The user, in game on a drow at the character sheet (1.0.0.55): "odd lumps at the upper leg", a raised ring just under the
gold band, "like there is a band underneath the stocking". Measured on the workbench stocking (= the built GR2): over the
front half of the thigh (az 0-150 round her left leg, 90 the front) the stocking's offset off the thigh, along the
leg's horizontal rays, climbs from about 3.0 mm at z 0.70 to 4.5-5.6 mm at z 0.768-0.807, the band's foot; the back
stays 2.4-3.1. The stocking's radius bends out (second difference +0.1..+0.28 mm a row, z 0.72-0.745) and back in
(-0.17..-0.37, z 0.76-0.776): a soft roll 5-8 cm tall over the front. Its origin is tools/create_harlequin_boots.py's
ring rules round the thigh (rows from n_band0 - 6 up: no point under its neighbours less 0.3 mm, then the max-smoothing
that spreads each raised point down the leg), there since the welt rework of 2026-12-06 (1.0.0.16-1.0.0.19).

The fix moves only the stocking's thigh rows inward, along each ring's own rays, never outward:
- each column's reference offset is its mean over z 0.690-0.713 (below the roll);
- above it the offset may exceed that reference by ALLOW at most, full from z 0.737, eased in from 0.705;
- the inward moves are smoothed along the leg and round it, and clamped so the stocking stays CLEAR off the drawn
  thigh (nearest distance), the stocking's own least clearance below;
- the band's rows (z 0.8085-0.841) take the foot row's move times (1 - f), f the band's own ease toward the welt
  (smoothstep 0.8085 -> Z_ROLL 0.8481, as the creator eases them), so the band keeps its 0.8 mm lip over the stocking
  and its top, the welt and the fold, do not move.
Her right stocking is her left mirrored (ml.pair), so the left leg's moves are mirrored onto it. UVs, weights,
triangles and every other piece are untouched. Numbers [mine].

  blender.exe --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/smooth_harlequin_stocking_top.py -- [--save]
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MM = 0.001
Z_REF, Z_EASE, Z_FOOT, Z_ROLL, Z_BAND_TOP = (0.690, 0.713), (0.705, 0.737), 0.8071, 0.8481, 0.8412
ALLOW, CLEAR = 0.3 * MM, 1.3 * MM
COLS = 48


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
body.data.calc_loop_triangles()
side = {s: BVHTree.FromPolygons([tuple(p) for p in BV],
                                [tuple(t.vertices) for t in body.data.loop_triangles if all(s * BV[i][0] > 0.004 for i in t.vertices)],
                                all_triangles=True) for s in (1, -1)}
st = bpy.data.objects["HQ_Stocking"]
assert st.matrix_world.is_identity if hasattr(st.matrix_world, "is_identity") else True
me = st.data
P = np.array([v.co[:] for v in me.vertices])


def rows_of(s):
    out = {}
    L = s * P[:, 0] > 0
    for z in np.unique(np.round(P[L, 2], 5)):
        if Z_REF[0] - 0.02 <= z <= Z_BAND_TOP:
            idx = np.where(L & (np.abs(P[:, 2] - z) < 1e-5))[0]
            assert len(idx) == COLS, (s, z, len(idx))
            c = P[idx, :2].mean(0)
            a = np.arctan2(P[idx, 1] - c[1], s * (P[idx, 0] - c[0])) % math.tau     # mirrored angle: the same column on both legs
            idx = idx[np.argsort(a)]
            out[float(z)] = (idx, c)
    return out


def offsets(rows, s):
    zs = sorted(rows)
    D, U = np.zeros((len(zs), COLS)), np.zeros((len(zs), COLS, 2))
    for r, z in enumerate(zs):
        idx, c = rows[z]
        for j, i in enumerate(idx):
            u = Vector((P[i, 0] - c[0], P[i, 1] - c[1], 0)).normalized()
            hit = side[s].ray_cast(Vector((c[0], c[1], z)), u, 0.3)
            D[r, j] = math.hypot(P[i, 0] - c[0], P[i, 1] - c[1]) - hit[3]
            U[r, j] = (u.x, u.y)
    return zs, D, U


rows_l = rows_of(1)
zs, D, U = offsets(rows_l, 1)
zs = np.array(zs)
tube = zs <= Z_FOOT
ref = D[(zs >= Z_REF[0]) & (zs <= Z_REF[1])].mean(0)
w = ss(*Z_EASE, zs)[:, None]
# the stocking's radius (from each ring's centre), its offset capped, then the radius itself smoothed along the leg and
# round it (not the offset, which carries the thigh's facets): inward only, and never under the thigh + CLEAR on the ray
RAD = np.zeros_like(D)
for r, z in enumerate(zs):
    idx, c = rows_l[float(z)]
    RAD[r] = np.hypot(P[idx, 0] - c[0], P[idx, 1] - c[1])
BODY = RAD - D
Rn = RAD - np.where(tube[:, None], w * np.maximum(0.0, D - (ref + ALLOW)), 0.0)
free = tube & (zs > Z_EASE[0])                                          # rows that may move; the rows under them hold still
for _ in range(int(OPT_PASSES) if (OPT_PASSES := next((a.split("=")[1] for a in ARGS if a.startswith("--passes=")), "6")) else 6):
    m = Rn.copy()
    k = int(np.where(tube)[0].max())                                    # the tube rows only: the band's lip is not pulled in
    m[1:k] = (Rn[:k - 1] + 2 * Rn[1:k] + Rn[2:k + 1]) / 4
    m[k] = Rn[k]                                                        # the foot row holds its capped radius (the thigh widens upward)
    Rn = np.where(free[:, None], np.clip(m, BODY + CLEAR, RAD), RAD)
    Rn[tube & ~free] = RAD[tube & ~free]
foot = int(np.where(tube)[0].max())
move = np.where(tube[:, None], RAD - Rn, 0.0)
for _ in range(2):                                                      # round the ring: the move, not the radius (which would flatten the ring)
    move = np.where(tube[:, None], np.maximum(0.0, (np.roll(move, 1, 1) + 2 * move + np.roll(move, -1, 1)) / 4), 0.0)
f = ss(Z_FOOT + 0.0014, Z_ROLL, zs)
for r in np.where(~tube)[0]:
    move[r] = move[foot] * (1 - f[r])


def apply(move):
    Q = P.copy()
    for s in (1, -1):
        rows = rows_of(s) if s == -1 else rows_l
        for r, z in enumerate(zs):
            idx, c = rows[float(z)]
            for j, i in enumerate(idx):
                u = Vector((P[i, 0] - c[0], P[i, 1] - c[1])).normalized()
                Q[i, 0] -= u.x * move[r, j]
                Q[i, 1] -= u.y * move[r, j]
    return Q


# clamp: never closer than CLEAR to the thigh (nearest distance), on either leg
for _it in range(20):
    Q = apply(move)
    bad = 0
    for s in (1, -1):
        rows = rows_of(s) if s == -1 else rows_l
        for r, z in enumerate(zs):
            idx, _ = rows[float(z)]
            for j, i in enumerate(idx):
                d = (Vector(Q[i]) - side[s].find_nearest(Vector(Q[i]))[0]).length
                if move[r, j] > 0 and d < CLEAR:
                    move[r, j] = max(0.0, move[r, j] - (CLEAR - d) - 0.05 * MM)
                    bad += 1
    if not bad:
        break
print(f"OUT clamp passes {_it}, vertices still under {CLEAR / MM} mm: {bad}")
Q = apply(move)
print(f"OUT moved {int((move > 1e-6).sum())} of {move.size} left-leg ring points (x2 legs); move mm p50 "
      f"{np.median(move[move > 1e-6]) / MM:.2f} max {move.max() / MM:.2f}")
P_new = Q
P_save = P.copy()
P = P_new
_, D2, _ = offsets(rows_l, 1)
P = P_save
for az in (0, 30, 60, 90, 120, 150, 180, 270):
    j = int(round(az / 360 * COLS)) % COLS
    print(f"OUT az {az:3d} off before " + " ".join(f"{x / MM:4.2f}" for x in D[:, j]) + "\n           after  "
          + " ".join(f"{x / MM:4.2f}" for x in D2[:, j]))
print("OUT z rows", " ".join(f"{z:.3f}" for z in zs))
# D is in metres: print in mm
print("OUT max |second difference| of the stocking offset along the leg, tube rows z >= 0.70, mm: before "
      f"{np.abs(np.diff(D[(zs >= 0.70) & tube], 2, axis=0)).max() / MM:.3f} after {np.abs(np.diff(D2[(zs >= 0.70) & tube], 2, axis=0)).max() / MM:.3f}")
if "--save" in ARGS:
    me.vertices.foreach_set("co", P_new.ravel())
    me.update()
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
