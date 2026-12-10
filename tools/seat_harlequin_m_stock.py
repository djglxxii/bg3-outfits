"""Harlequin Body Type 2 (HUM_M), build 1.0.0.30: the stock (HQM_Collar) seated on the shirt's neckline.

The user saw a light sliver in game (2026-12-10), in profile from his right in the elf idle, under the jabot's top
wing, between the stock and the waistcoat's neck edge. It is the neck, seen through a slot under the stock: the stock's
base stood 3.8-8.7 mm off the shirt on his right and 3.9-10.2 mm on his left at rest (nearest distance), and nothing
joined them. At rest nothing lies behind the slot in a side view. In the idles, walk, run and sprint the neck moves
behind it (tools/measure_harlequin_m_stock_seat.py). On his left an inner layer of Larian's shirt neckline rises to
70-73 mm off the neck's axis and closes the line of sight. On his right it stays at 82-85 mm, so the right shows more.

A stand collar is sewn to the neckline: its base is the seam. Each of the stock's 47 columns (16 points round its
rolled section) has its base brought onto the shirt's outside, DOWN mm [mine] past where a ray from the base, in the column's own
plane, first meets it, down the shirt's surface, CLEAR mm [mine] off it. The column moves by that amount at its base, fading to nothing at its top (by height along
the band), so the top line, the front weld and the jabot's seat on the top keep their place. The weights fade the same
way to the shirt's at the seat, so the seam moves with the shirt. Columns whose base is more than REACH mm [mine]
from the shirt are left as they are: those are the front columns over the shirt's open V, which the jabot covers. So are
columns already within 1.5 mm [mine]. Every face keeps its UVs; no face is added or removed.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/seat_harlequin_m_stock.py -- [down=2] [clear=1.0] [reach=12] [minaz=25] [maxaz=92] [sweepin=-1.5] [--save | copy=<blend>]
      [json=<file>]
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
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
SAVE = "--save" in ARGS
DOWN = float(OPT.get("down", 2.0)) / 1000
CLEAR = float(OPT.get("clear", 1.0)) / 1000
REACH = float(OPT.get("reach", 12.0)) / 1000
MIN_GAP = 1.5 / 1000
# how far toward the neck the sweep turns (-1.5: in and down; 0: straight down at most). Straight down at most was tried
# and gave larger drops (to 13 mm) and as many crossings with the shirt's top edge (28 pairs)
SWEEP_IN = float(OPT.get("sweepin", -1.5))
MIN_AZ = float(OPT.get("minaz", 25))
MAX_AZ = float(OPT.get("maxaz", 92))            # the front half [mine]: the back reads covered from every side view.
# 100 moved the +-97 columns too, and the human sprint pushed the waistcoat 3.1 mm into the stock there (1.0 before)
CY = -0.006
OUT = Path(OPT.get("json", ROOT / "reference/game/harlequin-bt2/fix-r2/seat.json"))

col, sh = bpy.data.objects["HQM_Collar"], bpy.data.objects["HQM_Shirt"]
for o in (col, sh):
    assert all(abs(o.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4)), o.name
C = np.array([tuple(v.co) for v in col.data.vertices])
A = np.degrees(np.arctan2(C[:, 0], C[:, 1] - CY))
order = np.argsort(A)
COLS = [np.sort(c) for c in np.split(order, np.where(np.diff(A[order]) > 0.4)[0] + 1)]
assert len(COLS) == 47 and all(len(c) == 16 for c in COLS)
SV, SF = ml.world_mesh(sh, True)
SV = np.asarray([tuple(v) for v in SV])
SF = np.asarray(SF)
tsh = BVHTree.FromPolygons([tuple(v) for v in SV], [tuple(int(i) for i in f) for f in SF], all_triangles=True)
# the seat is on the shirt's outside: only its faces turned away from the neck's axis (Larian's neckline has inner
# layers, and the nearest point otherwise jumps to them: a column at -58 degrees moved 6 mm sideways in a first try)
_ctr = SV[SF].mean(1)
_rad = _ctr - np.array([0, CY, 0])
_rad[:, 2] = 0
_rad /= np.maximum(np.linalg.norm(_rad, axis=1, keepdims=True), 1e-9)
_fn = np.cross(SV[SF[:, 1]] - SV[SF[:, 0]], SV[SF[:, 2]] - SV[SF[:, 0]])
_fn /= np.maximum(np.linalg.norm(_fn, axis=1, keepdims=True), 1e-12)
OUTER = np.where((np.abs((_fn * _rad).sum(1)) > 0.2) & ((_fn * _rad).sum(1) > 0) & (_ctr[:, 2] > 1.50))[0]
assert len(OUTER) > 100
touter = BVHTree.FromPolygons([tuple(v) for v in SV], [tuple(int(i) for i in SF[f]) for f in OUTER], all_triangles=True)
SW = sl.vertex_weights(sh)
CW = sl.vertex_weights(col)
UP = np.array([0, 0, 1.0])


def shirt_weights(p, fi):
    tri = SF[fi]
    a, b, c = (SV[i] for i in tri)
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    bary = np.clip([1 - v - w, v, w], 0, 1)
    bary /= bary.sum()
    out = {}
    for k, i in enumerate(tri):
        for g, x in SW[i].items():
            out[g] = out.get(g, 0) + bary[k] * x
    return out


rows, disp = [], {}
for c in COLS:
    P = C[c]
    a = float(A[c].mean())
    h = P @ UP
    base, top = P[np.argmin(h)], P[np.argmax(h)]
    u = (base - top) / np.linalg.norm(base - top)                     # down the band's slope
    q0, n0, f0, d0 = tsh.find_nearest(Vector(base))
    row = dict(az=round(a, 1), base_to_shirt_mm=round(d0 * 1000, 2))
    if abs(a) < MIN_AZ or abs(a) > MAX_AZ or d0 > REACH or d0 < MIN_GAP:
        row["moved"] = False
        rows.append(row)
        continue
    # in the column's own plane (radial and up), from the base: the shortest ray to the shirt, swept from out-and-down
    # to straight down (SWEEP_IN). A nearest-point search jumped sideways to Larian's inner neckline layers
    # (up to 22 mm off the column at his right shoulder in a second try).
    er = np.array([base[0], base[1] - CY, 0.0])
    er /= np.linalg.norm(er)
    best = None
    for k_ in np.linspace(1.5, SWEEP_IN, 31):
        dv = er * k_ - UP
        dv /= np.linalg.norm(dv)
        hit = tsh.ray_cast(Vector(base), Vector(dv), REACH + 0.004)
        if hit[0] is not None and (best is None or hit[3] < best[3]):
            best = hit
    if best is None:
        row["moved"] = False
        row["note"] = "no shirt in the column's plane within reach"
        rows.append(row)
        continue
    q, n = np.array(best[0]), np.array(best[1])
    if n @ (er + UP) < 0:                                              # the shirt's outside: up and away from the neck
        n = -n
    # then DOWN further down the shirt's surface, in the same plane, so the stock laps over the shirt's top edge
    t = -UP - n * (n @ -UP)
    t -= er * 0                                                        # (stays in the plane: n, UP and er are in it)
    t /= max(np.linalg.norm(t), 1e-9)
    q2, n2, fi, _ = tsh.find_nearest(Vector(q + t * DOWN))
    q2, n2 = np.array(q2), np.array(n2)
    if n2 @ (er + UP) < 0:
        n2 = -n2
    target = q2 + n2 * CLEAR
    if np.linalg.norm(target - base) > d0 + DOWN + 0.005:              # a jump to another layer [mine]: leave the column
        row["moved"] = False
        row["note"] = f"seat {np.linalg.norm(target - base) * 1000:.1f} mm away: not taken"
        rows.append(row)
        continue
    q = q2
    disp[len(rows)] = (c, base, top, target - base, q, fi)
    row.update(moved=True, move_mm=round(float(np.linalg.norm(target - base)) * 1000, 2),
               move_xyz_mm=[round(float(x) * 1000, 2) for x in target - base])
    rows.append(row)

# smooth the base's move round the neck (1-2-1 over moved neighbours), so the seam line has no kinks
keys = sorted(disp)
Dsm = {}
for k in keys:
    acc, wt = 2 * disp[k][3], 2.0
    for j in ((k - 1) % 47, (k + 1) % 47):
        if j in disp:
            acc, wt = acc + disp[j][3], wt + 1
    Dsm[k] = acc / wt
for k in keys:
    a_k = rows[k]["az"]
    if abs(a_k) > MAX_AZ - 8:                    # the outermost column each side takes half, so the seam fades out
        Dsm[k] = Dsm[k] * 0.5
for k in keys:
    c, base, top, _D, q, fi = disp[k]
    disp[k] = (c, base, top, Dsm[k], q, fi)
    rows[k]["move_smoothed_mm"] = [round(float(x) * 1000, 2) for x in Dsm[k]]

# each column is then seated only as far as it goes without crossing any other piece of the suit at rest: the shirt's
# own neckline edge rises inside the stock's band in places (Larian's, on his right at 42-61 and 74-112 degrees), and a
# full seat put 26 shirt x stock pairs there (the exporter's gate holds the Body mesh at 1283). A column in any new pair
# (or with a moved point nearer the shirt than GAP) is drawn back by BACK [mine] of its move, and the check runs again.
BACK = 0.85
# a column drawn back below this share of its seat is left as built [mine]: at -83.8 degrees 7% (0.3 mm) did nothing for
# the seam, but its blended weights made the stock touch the shirt (0.0 mm) in 39 posed frames, against 1 in 1.0.0.28
MIN_SHARE = 0.25
OTHERS = ["HQM_Shirt", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]
OT = {}
for n in OTHERS:
    V_, F_ = ml.world_mesh(bpy.data.objects[n], True)
    OT[n] = BVHTree.FromPolygons(V_, F_, all_triangles=True)
W_OF = {}
for k, (c, base, top, D, q, fi) in disp.items():
    H = np.linalg.norm(top - base)
    W_OF[k] = np.clip(1 - ((C[c] - base) @ ((top - base) / H)) / H, 0, 1)
scale = {k: 1.0 for k in disp}
col_of = np.zeros(len(C), int) - 1
for k, (c, *_r) in disp.items():
    col_of[c] = k


def place():
    P = C.copy()
    for k, (c, base, top, D, q, fi) in disp.items():
        P[c] = C[c] + np.outer(W_OF[k] * scale[k], D)
    for i, v in enumerate(col.data.vertices):
        v.co = Vector(P[i])
    col.data.update()
    return P


GAP = 0.5 / 1000          # and its moved points keep this far off the shirt [mine]: seated columns that only just cleared
                          # it at rest touched it (0.0 mm, 4 pairs) in 42 of 81 posed frames


def crossing_columns():
    V_, F_ = ml.world_mesh(col, True)
    tc = BVHTree.FromPolygons(V_, F_, all_triangles=True)
    hit, per = set(), {}
    for n, t in OT.items():
        pr = tc.overlap(t)
        per[n] = len(pr)
        for a_, _b in pr:
            for i in F_[a_]:
                if col_of[i] >= 0:
                    hit.add(int(col_of[i]))
    near = 0
    for k, (c, *_r) in disp.items():
        if scale[k] == 0:
            continue
        for i, w0 in zip(c, W_OF[k]):
            if w0 > 0 and OT["HQM_Shirt"].find_nearest(V_[i])[3] < GAP:
                hit.add(k)
                near += 1
                break
    per["columns_nearer_than_gap"] = near
    return hit, per


before_pairs = None
for it in range(40):
    place()
    hit, per = crossing_columns()
    if before_pairs is None:
        before_pairs = per
    if not hit:
        break
    for k in hit:
        scale[k] *= BACK
        if scale[k] < MIN_SHARE:
            scale[k] = 0.0
backoff = dict(iterations=it + 1, pairs_with_full_seat=before_pairs, pairs_after=per,
               scale={rows[k]["az"]: round(v, 3) for k, v in scale.items()})
print("OUT backoff", backoff)
for k in disp:
    rows[k]["seat_share"] = round(scale[k], 3)
    rows[k]["move_applied_mm"] = round(float(np.linalg.norm(disp[k][3]) * scale[k]) * 1000, 2)

groups = {g.name: g for g in col.vertex_groups}
moved_max = 0.0
for k, (c, base, top, D, q, fi) in disp.items():
    Ws = shirt_weights(q, fi)
    for g in Ws:
        if g not in groups:
            groups[g] = col.vertex_groups.new(name=g)
    for i, w0 in zip(c, W_OF[k]):
        w = float(w0) * scale[k]
        moved_max = max(moved_max, float(np.linalg.norm(disp[k][3] * w)))
        new = {g: (1 - w) * CW[i].get(g, 0) + w * Ws.get(g, 0) for g in set(CW[i]) | set(Ws)}
        tot = sum(new.values())
        for g, x in new.items():
            groups[g].add([int(i)], x / tot, "REPLACE")
col.data.update()

# the mirror check: each moved column against its mirror, after the move
C2 = np.array([tuple(v.co) for v in col.data.vertices])
mirror = []
for c in COLS:
    a = float(A[c].mean())
    if a >= 0:
        continue
    cm = min(COLS, key=lambda cc: abs(float(A[cc].mean()) + a))
    bl, br = C2[c][np.argmin(C2[c][:, 2])], C2[cm][np.argmin(C2[cm][:, 2])]
    mirror.append(dict(az=round(a, 1), base_right=[round(float(x), 4) for x in bl], base_left=[round(float(x), 4) for x in br],
                       mirror_diff_mm=round(float(np.linalg.norm(bl * [-1, 1, 1] - br)) * 1000, 2)))
cnt = {}
for p in col.data.polygons:
    for ek in p.edge_keys:
        cnt[ek] = cnt.get(ek, 0) + 1
rep = dict(backoff=backoff, down_mm=DOWN * 1000, clear_mm=CLEAR * 1000, reach_mm=REACH * 1000, min_az=MIN_AZ, columns=rows,
           moved_columns=len(disp), moved_max_mm=round(moved_max * 1000, 2), mirror=mirror,
           open_edges=sum(1 for v in cnt.values() if v == 1), vertices=len(col.data.vertices), faces=len(col.data.polygons))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
for r in rows:
    print("COL", r)
for m in mirror:
    print("MIRROR", m["az"], m["mirror_diff_mm"])
print("OUT moved", len(disp), "max", rep["moved_max_mm"], "open edges", rep["open_edges"])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
elif "copy" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
    print("COPY", OPT["copy"])
