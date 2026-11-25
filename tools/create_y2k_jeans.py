"""Y2K baggy cargo jeans for HUM_F (camp shoes item, projects/y2k-jeans). Stage 3b: the shell; 3c: its front pocket
mouths and turned hems. tools/create_y2k_trims.py runs this and adds the pieces on top (waistband, pockets, hardware).

Reference: projects/y2k-jeans/art/source/reference/y2k-turnaround.png, 0/90/180/270 degree views at 4.59 mm/px, z 0 at
the floor. Plan: projects/y2k/review/stage1-plan.md sections 4.2, 5.1 and 12.

How the sheet's outline becomes HUM_F's (plan section 12) [measured]:
- The sheet's waistband is 344 mm wide and 243 mm deep at z 1.09, HUM_F is 306 and 203 there, so the sheet's hips are
  1.13-1.19 times hers. Divided by that, its jeans stand 2-10 mm off the hip's sides and about 10 mm off the seat: the
  hip and seat are close, the bagginess is below them. So XS, YF and YB below are her body plus those gaps at the hip,
  and the sheet's outlines (x 0.884) from the thigh down.
- From the side the sheet's back line turns in by 8 mm under the seat, then runs out to the knee; the front line is
  nearly plumb from the belly.
- Its legs stand wider apart than HUM_F's (feet's centres 129 mm from the middle after scaling, hers 100), so each leg
  keeps its width and moves in. Under the knee it is 15 mm wider and 12 mm deeper than x 0.884 [mine]: HUM_F's legs are
  longer for her width, and the plain scaling looked slim beside the sheet.
- The crotch (the top of the gap between the legs) is at z 0.827 on the sheet. HUM_F's own crotch is at 0.953. It is set
  to CROTCH_Z [mine], 3 cm higher than the sheet's, so the seat doesn't hang; the user asked for a close seat and crotch.

One half (x > 0), mirrored. Rows from the waist down, columns round:
- hip rows (N_OUT quads): from the centre front (x = 0) round the side to the centre back (x = 0), down to the fork.
- the fork: the crotch seam, a U on x = 0 from the centre front under the body to the centre back (CROTCH), N_IN quads.
- leg rows (N_OUT + N_IN quads): the first is the fork row, blending over FORK_ROWS to level rings at LEG_Z.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/create_y2k_jeans.py -- [--save] [--no-drop]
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
import shoelib as sl  # noqa: E402  (split_field)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review/stage3b-jeans.json"))
MM = ml.MM
COLL, MAT, ATTR = "Y2K_JeansItem", "Y2K_Jeans", "Y2K_Region"
REGIONS = dict(none=0, denim=10, pocket_bag=11, step=12, hem_inside=13)

# --------------------------------------------------------------------------------------- outline keys (metres)
# z: half width, front y, back y of the whole outline (both legs). Hip: her body + 6-10 mm (body in the comment);
# thigh down: the sheet's outline.
OUTLINE = (
    (1.165, 0.128, 0.122, -0.061), (1.14, 0.139, 0.122, -0.075), (1.12, 0.146, 0.121, -0.084),   # side .131 .137
    (1.10, 0.152, 0.119, -0.097), (1.08, 0.158, 0.1155, -0.110), (1.06, 0.164, 0.112, -0.1205),  # .143 .149 .155
    (1.04, 0.1705, 0.109, -0.1285), (1.02, 0.1785, 0.1065, -0.1340), (1.00, 0.1845, 0.1045, -0.1365),  # .162 .170 .176
    (0.98, 0.1890, 0.1030, -0.1365), (0.96, 0.1925, 0.1020, -0.1350), (0.94, 0.1945, 0.1015, -0.1325),  # .180 .184 .185
    (0.92, 0.1960, 0.1010, -0.1305), (0.90, 0.1975, 0.1010, -0.1295), (0.87, 0.1995, 0.1018, -0.1293),
    (0.84, 0.2020, 0.1035, -0.1302), (0.80, 0.2060, 0.1060, -0.1335), (0.75, 0.2125, 0.1095, -0.1390),
    (0.70, 0.2200, 0.1125, -0.1445), (0.60, 0.2330, 0.1160, -0.1530), (0.50, 0.2415, 0.1165, -0.1605),
    (0.40, 0.2450, 0.1130, -0.1670), (0.32, 0.2460, 0.1060, -0.1695), (0.20, 0.2460, 0.1020, -0.1695),
    (0.03, 0.2430, 0.1020, -0.1680))
INNER = ((0.88, 0.0), (0.84, 0.0035), (0.80, 0.0075), (0.75, 0.0115), (0.70, 0.0135), (0.60, 0.0146), (0.50, 0.0150), (0.03, 0.0150))
POWER = ((0.95, 2.00), (0.85, 2.05), (0.75, 2.15), (0.60, 2.30), (0.50, 2.35), (0.30, 2.30), (0.03, 2.25))
XS, YF, YB = (ml.pchip(sorted((k[0], k[i]) for k in OUTLINE)) for i in (1, 2, 3))
XI, PW = (ml.pchip(sorted(t)) for t in (INNER, POWER))
YC = -0.010
# the waistband's top edge by angle (0 the side, +90 front, -90 back): front 1.104, side 1.151, back 1.158, so it covers
# the Thighs region's top (1.089, 1.135, 1.129 [measured]); the sheet's is 1.089, 1.139, 1.157


def top_z(a):
    s = math.sin(a)
    return 1.151 - 0.047 * max(s, 0.0) ** 1.6 + 0.007 * max(-s, 0.0) ** 1.6


# the crotch seam on x = 0, (y, z), from the centre front to the centre back
CROTCH_Z = float(OPT.get("crotch", 0.858))
FORK_Z = 0.935
CROTCH = ((0.0, None, FORK_Z), (0.13, 0.0875, 0.905), (0.28, 0.0600, 0.8785), (0.42, 0.0250, 0.8635),
          (0.52, -0.0050, CROTCH_Z), (0.63, -0.0380, 0.8620), (0.76, -0.0700, 0.8800), (0.88, -0.0920, 0.9050),
          (1.0, None, FORK_Z))
# valleys on the outline's centre lines: the cleft of the seat, and the front between the thighs (depth by z)
V_BACK = ml.pchip(sorted(((1.16, 0.0), (1.12, 0.002), (1.08, 0.006), (1.04, 0.010), (1.00, 0.014), (0.96, 0.021),
                          (0.935, 0.028), (0.90, 0.034))))
V_FRONT = ml.pchip(sorted(((1.16, 0.0), (1.03, 0.0), (0.98, 0.002), (0.935, 0.006), (0.90, 0.010))))
W_BACK, W_FRONT = 0.034, 0.030

N_OUT, N_IN, HIP_ROWS, FORK_ROWS = 48, 28, 18, 14
LEG_Z = 0.770
# the leg below LEG_Z, by rest length s along it (m): LEN long, longer than the way down to the hem. It is dropped onto
# the sneaker by tools/drop_y2k_jeans.py, whose result (DROP) replaces the rows. Without it (--no-drop) they are straight.
LEN = float(OPT.get("len", 0.830))
S_ROWS = [0.0]
while S_ROWS[-1] < LEN - 1e-6:
    S_ROWS.append(S_ROWS[-1] + 0.015 - 0.006 * float(np.clip((S_ROWS[-1] - 0.22) / 0.16, 0, 1)))
S_ROWS = np.array(S_ROWS) * LEN / S_ROWS[-1]
S_TAPER = 0.46                                                   # below this the leg is cut narrower, to the hem
HEM_X, HEM_Y, HEM_P = (0.028, 0.181), (-0.131, 0.082), 2.15      # the hem outline: 17-20 mm off the upper, 9 mm behind the heel [mine]
# the stack (drop rows below FINE, z 0.26) is drawn at twice the drop's resolution both ways: the drop's 9 mm cells left
# 1 mm corners on the rolls and saw-teeth on the creases. Settling it again as cloth at that resolution crumples it.
FINE, WALL = int(OPT.get("fine", 44)), 0.010
DROP = Path(OPT.get("drop", ROOT / "projects/y2k-jeans/art/source/leg-drop.npz"))

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_F = ml.world_mesh(body)
# the trunk and legs only: the faces under z 1.28 joined to the thighs (the hands hang beside the hips)
_low = [f for f in BODY_F if all(BODY_V[i].z < 1.28 for i in f)]
_at = {}
for k, f in enumerate(_low):
    for i in f:
        _at.setdefault((round(BODY_V[i].x, 5), round(BODY_V[i].y, 5), round(BODY_V[i].z, 5)), []).append(k)
_start = min(range(len(_low)), key=lambda k: sum((BODY_V[i] - Vector((0.10, 0.08, 0.85))).length for i in _low[k]))
_seen, _stack = {_start}, [_start]
while _stack:
    for i in _low[_stack.pop()]:
        for q in _at[(round(BODY_V[i].x, 5), round(BODY_V[i].y, 5), round(BODY_V[i].z, 5))]:
            if q not in _seen:
                _seen.add(q)
                _stack.append(q)
TRUNK_F = [_low[k] for k in sorted(_seen)]
print("OUT trunk faces", len(TRUNK_F), "of", len(_low), "widest x", round(max(BODY_V[i].x for f in TRUNK_F for i in f), 3))
BT = BVHTree.FromPolygons(BODY_V, TRUNK_F)


# --------------------------------------------------------------------------------------- the outlines
_hulls = {}


def body_hull(z):
    """Convex hull of the body's section at z (both legs), as a support function by angle (both sides averaged)."""
    key = round(z, 4)
    if key not in _hulls:
        pts = []
        for k in range(180):
            a = math.tau * k / 180
            d = Vector((math.cos(a), math.sin(a), 0))
            hit = BT.ray_cast(Vector((0, YC, z)) + d * 0.26, -d, 0.26)[0]
            if hit is not None and abs(hit.x) < 0.22:
                pts += [(hit.x, hit.y), (-hit.x, hit.y)]
        _hulls[key] = np.array(pts)
    return _hulls[key]


TH = np.linspace(math.pi / 2, -math.pi / 2, 181)                    # pi/2 the centre front, 0 the side, -pi/2 the back
ZG = np.arange(1.180, 0.7549, -0.005)
EASE_F, EASE_S, EASE_B = 7.0 * MM, 7.0 * MM, 9.0 * MM               # off her hull: front, sides, seat [mine]
FALL_F, FALL_S, FALL_B = 0.10, 0.0, 0.075                            # how fast the cloth may draw in below a bulge (m/m)


def hip_grid():
    """Radius by (z, angle) about (0, YC): the body's hull plus the ease, and below a bulge the cloth falls nearly plumb
    (the sheet's side views: 8 mm in under the seat, plumb from the belly), never closer than the hull."""
    s, c = np.sin(TH), np.cos(TH)
    wf, wb = np.maximum(s, 0) ** 2, np.maximum(-s, 0) ** 2
    ws = 1 - wf - wb
    ease = EASE_F * wf + EASE_S * ws + EASE_B * wb
    fall = FALL_F * wf + FALL_S * ws + FALL_B * wb
    phis = np.linspace(0, math.tau, 180, endpoint=False)
    U = np.stack([np.cos(phis), np.sin(phis)], 1)
    D = np.stack([c, s], 1)
    C = U @ D.T
    R = np.zeros((len(ZG), len(TH)))
    for i, z in enumerate(ZG):
        sup = ((body_hull(z) - np.array([0, YC])) @ U.T).max(0)
        for k in range(len(TH)):
            ok = C[:, k] > 0.05
            R[i, k] = (sup[ok] / C[ok, k]).min()
        R[i] += ease
    for i in range(1, len(ZG)):
        R[i] = np.maximum(R[i], R[i - 1] - fall * (ZG[i - 1] - ZG[i]))
    # smooth round (mirrored at the centre lines) and up and down, keeping at least the unsmoothed hull's ease - 2 mm
    k = np.exp(-0.5 * (np.arange(-14, 15) / 5.0) ** 2)
    k /= k.sum()
    M = np.concatenate([R[:, 14:0:-1], R, R[:, -2:-16:-1]], 1)
    S = np.stack([np.convolve(m, k, "valid") for m in M])
    kz = np.exp(-0.5 * (np.arange(-5, 6) / 2.2) ** 2)
    kz /= kz.sum()
    S = np.stack([np.convolve(np.pad(S[:, j], 5, "edge"), kz, "valid") for j in range(S.shape[1])], 1)
    return np.maximum(S, R - 2 * MM)


_grid = None


def hip_outline(z, n=240):
    """Half outline from the centre front to the centre back at z: (n + 1, 2) points at equal arc length."""
    global _grid
    if _grid is None:
        _grid = hip_grid()
    f = min(max((ZG[0] - z) / 0.005, 0.0), len(ZG) - 1.001)
    i = int(f)
    R = _grid[i] * (1 - (f - i)) + _grid[i + 1] * (f - i)
    Q = np.stack([np.cos(TH) * R, np.sin(TH) * R + YC], 1)
    Q[:, 1] += np.where(Q[:, 1] < YC, V_BACK(z) * np.exp(-(Q[:, 0] / W_BACK) ** 2), 0)
    Q[:, 1] -= np.where(Q[:, 1] > YC, V_FRONT(z) * np.exp(-(Q[:, 0] / W_FRONT) ** 2), 0)
    return resample(Q, n)


def resample(Q, n):
    seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(t, s, Q[:, i]) for i in range(Q.shape[1])], 1)


def leg_outline(z, n=720):
    """The closed leg section at z, starting at the innermost point, running front first (then outer, then back)."""
    xi, xo, yf, yb, p = XI(z), XS(z), YF(z), YB(z), PW(z)
    cx, rx, cy, ry = (xi + xo) / 2, (xo - xi) / 2, (yf + yb) / 2, (yf - yb) / 2
    a = math.pi - np.linspace(0, math.tau, n + 1)
    c, s = np.cos(a), np.sin(a)
    e = 2 / p
    Q = np.stack([cx + rx * np.sign(c) * np.abs(c) ** e, cy + ry * np.sign(s) * np.abs(s) ** e], 1)
    return resample(Q, n)


N_RING = N_OUT + N_IN
_mid = N_IN // 2


def leg_ring(z):
    """N_RING points: columns 0..N_OUT from the front of the inner leg round the outside to the back of the inner leg,
    then the inner leg's N_IN - 1 columns back to front."""
    Q = leg_outline(z)
    n = len(Q) - 1
    frac = (np.arange(N_RING) + N_IN / 2) / N_RING
    idx = (frac % 1.0) * n
    i0 = np.floor(idx).astype(int)
    w = idx - i0
    return Q[i0 % n] * (1 - w)[:, None] + Q[(i0 + 1) % n] * w[:, None]


def section(xi, xo, yb, yf, p, n=720):
    cx, rx, cy, ry = (xi + xo) / 2, (xo - xi) / 2, (yf + yb) / 2, (yf - yb) / 2
    a = math.pi - np.linspace(0, math.tau, n + 1)
    c, s = np.cos(a), np.sin(a)
    Q = np.stack([cx + rx * np.sign(c) * np.abs(c) ** (2 / p), cy + ry * np.sign(s) * np.abs(s) ** (2 / p)], 1)
    return resample(Q, n)


def ring_of(Q):
    n = len(Q) - 1
    idx = (((np.arange(N_RING) + N_IN / 2) / N_RING) % 1.0) * n
    i0 = np.floor(idx).astype(int)
    w = (idx - i0)[:, None]
    return Q[i0 % n] * (1 - w) + Q[(i0 + 1) % n] * w


def rest_ring(s):
    """The leg's section (N_RING, 2) at rest length s below LEG_Z, before the drop."""
    z = LEG_Z - s
    b = float(np.clip((s - S_TAPER) / (LEN - S_TAPER), 0, 1)) ** 1.6
    if b <= 0:
        return leg_ring(z)
    top = [f(LEG_Z - S_TAPER) for f in (XI, XS, YB, YF, PW)]
    hem = [HEM_X[0], HEM_X[1], HEM_Y[0], HEM_Y[1], HEM_P]
    return ring_of(section(*(u * (1 - b) + v * b for u, v in zip(top, hem))))


def ss(e0, e1, x):
    return ml.smoothstep(e0, e1, x)


def outer_point(z, j):
    """Column j (0..N_OUT) of the outer part at z: the hip's outline near the fork, the leg's section lower down."""
    w = ss(FORK_Z, LEG_Z + 0.010, z) if z < FORK_Z else 0.0
    key = (round(z, 4))
    if key not in _cache:
        _cache[key] = (hip_outline(z, N_OUT) if w < 1 else None, leg_ring(z)[:N_OUT + 1] if w > 0 else None)
    h, l = _cache[key]
    if w <= 0:
        return h[j]
    if w >= 1:
        return l[j]
    return h[j] * (1 - w) + l[j] * w


_cache = {}
# --------------------------------------------------------------------------------------- the crotch seam
hf, hb = hip_outline(FORK_Z, N_OUT)[0], hip_outline(FORK_Z, N_OUT)[-1]
cr = [(t, (hf[1] if t == 0 else hb[1]) if y is None else y, z) for t, y, z in CROTCH]
cy_, cz_ = ml.pchip([(t, y) for t, y, _ in cr]), ml.pchip([(t, z) for t, _, z in cr])
U = np.array([(0.0, cy_(t), cz_(t)) for t in np.linspace(0, 1, 400)])
U = resample(U, N_IN)                                            # N_IN + 1 points, front to back
print("OUT crotch seam", round(float(np.linalg.norm(np.diff(U, axis=0), axis=1).sum()), 4), "m; fork y front %.3f back %.3f" % (hf[1], hb[1]))

rows = []                                                        # hip rows: arrays (N_OUT + 1, 3)
for r in range(HIP_ROWS + 1):
    t = r / HIP_ROWS
    pts = np.zeros((N_OUT + 1, 3))
    for j in range(N_OUT + 1):
        u = j / N_OUT
        # the column's angle for its own top height: by its place on the mid-height outline
        base = hip_outline_mid[j] if "hip_outline_mid" in globals() else None
        if base is None:
            hip_outline_mid = hip_outline(1.08, N_OUT)
            base = hip_outline_mid[j]
        a = math.atan2(base[1] - YC, base[0])
        zt = top_z(a)
        z = zt + (FORK_Z - zt) * t
        o = outer_point(round(z, 3), j)
        pts[j] = (o[0], o[1], z)
    pts[0, 0] = pts[-1, 0] = 0.0
    rows.append(pts)

legs = []                                                        # leg rows: arrays (N_RING, 3)
ring0 = np.vstack([rows[-1], U[::-1][1:-1]])                      # outer CF..CB, then the seam back to front
assert len(ring0) == N_RING, (len(ring0), N_RING)
end = np.column_stack([leg_ring(LEG_Z), np.full(N_RING, LEG_Z)])
legs.append(ring0)
for k in range(1, FORK_ROWS + 1):
    t = k / FORK_ROWS
    ring = np.zeros((N_RING, 3))
    for j in range(N_RING):
        if j <= N_OUT:
            z = FORK_Z + (LEG_Z - FORK_Z) * t
            o = outer_point(round(z, 3), j)
            p = np.array([o[0], o[1], z])
            # the two centre columns leave x = 0 with the seam's neighbours
            ring[j] = p
        else:
            a, b = ring0[j], end[j]
            ring[j] = a + (b - a) * t
            ring[j, 0] = a[0] + (b[0] - a[0]) * (1 - (1 - t) ** 1.5)
    # blend the outer columns next to the seam onto the inner ones' paths
    for j in range(0, 9):
        w = 1 - ss(0, 9, j)
        for q, src in ((j, j), (N_OUT - j, N_OUT - j)):
            lin = ring0[src] + (end[src] - ring0[src]) * t
            lin[0] = ring0[src][0] + (end[src][0] - ring0[src][0]) * (1 - (1 - t) ** 1.5)
            ring[q] = ring[q] * (1 - w) + lin * w
    legs.append(ring)


def finer(R):
    """The dropped rows at twice the resolution: 4-point subdivision round the ring and down the rows (it passes through
    the drop's points), then Taubin smoothing at the new resolution, fading in below the knee."""
    m = (9 * (R + np.roll(R, -1, 1)) - (np.roll(R, 1, 1) + np.roll(R, -2, 1))) / 16
    A = np.empty((R.shape[0], 2 * R.shape[1], 3))
    A[:, 0::2], A[:, 1::2] = R, m
    out = [A[0]]
    for i in range(len(A) - 1):
        a, b = A[i], A[i + 1]
        p = A[i - 1] if i > 0 else 2 * a - b
        q = A[i + 2] if i + 2 < len(A) else 2 * b - a
        out += [(9 * (a + b) - (p + q)) / 16, b]
    A = np.array(out)
    s2 = np.empty(len(A))
    s2[0::2], s2[1::2] = S_ROWS, (S_ROWS[1:] + S_ROWS[:-1]) / 2
    w = np.array([ml.smoothstep(0.24, 0.36, s) for s in s2])
    w[-1] = 0.0
    for it in range(6):
        for lam in (0.5, -0.53):
            m = (np.concatenate([A[:1], A[:-1]]) + np.concatenate([A[1:], A[-1:]]) + np.roll(A, 1, 1) + np.roll(A, -1, 1)) / 4
            A = A + w[:, None, None] * lam * (m - A)
        A[..., 0] = np.where(w[:, None] > 0, np.maximum(A[..., 0], WALL), A[..., 0])
    return A


if DROP.exists() and "--no-drop" not in ARGS:
    data = np.load(DROP)
    assert data["rows"].shape == (len(S_ROWS), N_RING, 3), "the drop is from other rows: rerun tools/drop_y2k_jeans.py"
    fine = finer(data["rows"].astype(float))
    legs += [fine[2 * r, ::2] for r in range(1, FINE + 1)] + [fine[k] for k in range(2 * FINE + 1, len(fine))]
else:
    k_ = (LEG_Z - 0.070) / LEN
    legs += [np.column_stack([rest_ring(s), np.full(N_RING, LEG_Z - s * k_)]) for s in S_ROWS[1:]]

# --------------------------------------------------------------------------------------- mesh of the half
V, F, index = [], [], {}


def vid(kind, r, j):
    key = (kind, r, j)
    if key not in index:
        index[key] = len(V)
        V.append(Vector(rows[r][j]) if kind == "hip" else Vector(legs[r][j]))
    return index[key]


for j in range(N_OUT + 1):                                        # the fork row is shared
    index[("leg", 0, j)] = vid("hip", HIP_ROWS, j)
for r in range(HIP_ROWS):
    for j in range(N_OUT):
        F.append((vid("hip", r, j), vid("hip", r + 1, j), vid("hip", r + 1, j + 1), vid("hip", r, j + 1)))
for r in range(len(legs) - 1):
    na, nb_ = len(legs[r]), len(legs[r + 1])
    for j in range(na):
        j1 = (j + 1) % na
        if na == nb_:
            F.append((vid("leg", r, j), vid("leg", r + 1, j), vid("leg", r + 1, j1), vid("leg", r, j1)))
        else:                                                     # into the finer rows: one cell over two
            c0, c1 = vid("leg", r, j), vid("leg", r, j1)
            f0, f1, f2 = vid("leg", r + 1, 2 * j), vid("leg", r + 1, 2 * j + 1), vid("leg", r + 1, (2 * j + 2) % nb_)
            F += [(c0, f0, f1), (c0, f1, c1), (c1, f1, f2)]
mid = F[(HIP_ROWS // 2) * N_OUT + N_OUT // 2]
cen = sum((V[i] for i in mid), Vector()) / 4
if ml.newell(V, list(mid)).dot(Vector((cen.x, cen.y, 0))) < 0:
    F = [tuple(reversed(f)) for f in F]

# --------------------------------------------------------------------------------------- relax the fork area
nb = [set() for _ in V]
for f in F:
    for a, b in zip(f, f[1:] + f[:1]):
        nb[a].add(b)
        nb[b].add(a)
keep = {index[("hip", 0, j)] for j in range(N_OUT + 1)} | {index[("leg", len(legs) - 1, j)] for j in range(len(legs[-1]))}
weight = {}
for i, v in enumerate(V):
    w = ss(0.97, 0.92, v.z) * ss(0.74, 0.79, v.z) * ss(0.085, 0.030, v.x)     # beside the crotch seam only
    if w > 0 and i not in keep:
        weight[i] = w
rows_x0 = {i: 0.0 for i, v in enumerate(V) if abs(v.x) < 1e-6}      # vertices on the centre plane stay on it
for it in range(30):
    new = {}
    for i, w in weight.items():
        m = sum((V[k] for k in nb[i]), Vector()) / len(nb[i])
        q = V[i].lerp(m, 0.35 * w)
        if V[i].x < 1e-6:
            q.x = 0.0
        new[i] = q
    for i, q in new.items():
        V[i] = q

# the hip's least distance from the skin: MIN_TOP at the waistband, MIN_HIP lower (the keys give 6 mm by extents, less
# where the body bulges between them); the pushes are smoothed over the neighbours
MIN_TOP, MIN_HIP = 5.5 * MM, 5.0 * MM
for it in range(24):
    push = {}
    for i, v in enumerate(V):
        if v.z < 0.965:
            continue
        loc, nor, _, dist = BT.find_nearest(v)
        d = (v - loc).dot(nor)
        want = MIN_HIP + (MIN_TOP - MIN_HIP) * ss(1.06, 1.10, v.z)
        if d < want:
            push[i] = Vector((nor.x, nor.y, 0)) * (want - d)
    for f in F:                                                    # and between the vertices, at the faces' middles
        c = sum((V[i] for i in f), Vector()) / len(f)
        if c.z > 0.965:
            loc, nor, _, dist = BT.find_nearest(c)
            d = (c - loc).dot(nor)
            if d < MIN_HIP - 0.8 * MM:
                for i in f:
                    e = Vector((nor.x, nor.y, 0)) * (MIN_HIP - 0.8 * MM - d)
                    if i not in push or push[i].length < e.length:
                        push[i] = e
    if not push:
        break
    for i, d in push.items():
        V[i] = V[i] + d
        for k in nb[i]:
            if k not in push and V[k].z > 0.95:
                V[k] = V[k] + d * 0.25
    for i in rows_x0:
        V[i].x = 0.0


def vertex_normals(V, F):
    n = [Vector() for _ in V]
    for f in F:
        m = ml.newell(V, list(f))
        for i in f:
            n[i] += m
    for i, v in enumerate(V):
        if v.x < 1e-6:
            n[i].x = 0.0
    return [m.normalized() for m in n]


# --------------------------------------------------------------------------------------- the hip as a chart (s, z)
_charts = {}


def chart_s(p):
    """Arc length (m) from the centre front round the hip's outline at p's height, and the outline's full length."""
    z = round(p.z * 500) / 500
    if z not in _charts:
        Q = hip_outline(z)
        _charts[z] = (Q, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]))
    Q, S = _charts[z]
    A, d = Q[:-1], np.diff(Q, axis=0)
    u = np.clip(((np.array([p.x, p.y]) - A) * d).sum(1) / (d * d).sum(1), 0, 1)
    k = int(np.argmin(((A + d * u[:, None] - np.array([p.x, p.y])) ** 2).sum(1)))
    return float(S[k] + u[k] * (S[k + 1] - S[k])), float(S[-1])


def s_of_y(z, y):
    """The arc length where the outline's outer side crosses y."""
    Q, S = hip_outline(z), None
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    k = next(i for i in range(len(Q) - 1) if Q[i, 1] >= y > Q[i + 1, 1] and Q[i, 0] > 0.1)
    return float(S[k] + (Q[k, 1] - y) / (Q[k, 1] - Q[k + 1, 1]) * (S[k + 1] - S[k]))


def polyline_dist(q, P):
    A, d = P[:-1], np.diff(P, axis=0)
    u = np.clip(((q - A) * d).sum(1) / (d * d).sum(1), 0, 1)
    e = A + d * u[:, None] - q
    return float(np.sqrt((e * e).sum(1).min()))


def polygon_sd(q, P):
    """Signed distance of q to the closed polygon P (negative inside)."""
    C = np.vstack([P, P[:1]])
    inside = False
    for a, b in zip(C[:-1], C[1:]):
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]:
            inside = not inside
    return polyline_dist(q, C) * (-1 if inside else 1)


# front pockets: the mouth's curve (s, z), from under the waistband (34 mm deep) near the front loop down and out to the
# side seam [sheet, x 0.884 round, heights as drawn]. The bag inside it stays, and the jeans' front stands MOUTH_H higher
# along the curve, fading over MOUTH_W, as a turned, doubled edge does.
SEAM_Y = 0.012                                                    # the outseam, a little in front of the middle [sheet]
MOUTH_H, MOUTH_W = 2.0 * MM, 18 * MM
S_SEAM = s_of_y(1.015, SEAM_Y)
MOUTH = [np.array(q) for q in (
    (0.0900, 1.120), (0.0925, 1.085), (0.0955, 1.065), (0.1020, 1.046), (0.1130, 1.030), (0.1280, 1.0195),
    (0.1460, 1.0145), (0.1650, 1.0125), (S_SEAM, 1.0115), (S_SEAM + 0.014, 1.0112))]
for _ in range(4):                                                # corners rounded off (Chaikin)
    MOUTH = [MOUTH[0]] + [q for a, b in zip(MOUTH[:-1], MOUTH[1:]) for q in (a * 0.75 + b * 0.25, a * 0.25 + b * 0.75)] + [MOUTH[-1]]
MOUTH = np.array(MOUTH)
BAG = np.vstack([MOUTH, [(S_SEAM + 0.014, 1.20), (0.0900, 1.20)]])   # past the seam, where the edge has faded out


def bag_g(p):
    if p.z < 0.97:
        return 0.05
    s, _ = chart_s(p)
    return polygon_sd(np.array([s, p.z]), BAG)


def mouth_h(p):
    if p.z < 0.97:
        return 0.0
    s, _ = chart_s(p)
    d = polyline_dist(np.array([s, p.z]), MOUTH)
    return MOUTH_H * (1 - ss(0.0, MOUTH_W, d)) * ss(S_SEAM - 0.001, S_SEAM - 0.016, s) * (1 - ss(1.066, 1.073, p.z))


V0, F0 = [v.copy() for v in V], list(F)                           # the plain half, for the trims' own charts
VN0 = vertex_normals(V0, F0)
V, F, _, bag = sl.split_field(V, F, [0] * len(F), bag_g)
Fb, Fo = [f for f, b in zip(F, bag) if b], [f for f, b in zip(F, bag) if not b]
for d_ in (3.5, 8.0, 13.0, 18.5):                                 # rows along the mouth's outer side, for the raised edge
    V, Fo, _, _ = sl.split_field(V, Fo, [0] * len(Fo), lambda p: max(
        polyline_dist(np.array([chart_s(p)[0], p.z]), MOUTH) - d_ * MM, chart_s(p)[0] - S_SEAM) if p.z > 0.97 else 0.05)
F, bag = Fo + Fb, [False] * len(Fo) + [True] * len(Fb)
VN = vertex_normals(V, F)
in_v = {i for f, b in zip(F, bag) if b for i in f}
out_v = {i for f, b in zip(F, bag) if not b for i in f}
up = {}
for i in in_v & out_v:                                            # split_field's snapped cuts, put back on the curve
    for _ in range(3):
        p, n = V[i], VN[i]
        a = n.orthogonal().normalized()
        b = n.cross(a)
        e = 0.5 * MM
        gr = a * ((bag_g(p + a * e) - bag_g(p - a * e)) / (2 * e)) + b * ((bag_g(p + b * e) - bag_g(p - b * e)) / (2 * e))
        if gr.length < 0.3 or abs(bag_g(p)) > 2 * MM or chart_s(p)[0] > S_SEAM + 2 * MM:
            break
        V[i] = p - gr * (bag_g(p) / gr.length_squared)
P0 = [v.copy() for v in V]
for i in out_v:
    h = mouth_h(P0[i])
    if h < 0.03 * MM:
        up[i] = i
    elif i in in_v:
        up[i] = len(V)
        V.append(P0[i] + VN[i] * h)
    else:
        V[i] = P0[i] + VN[i] * h
        up[i] = i
tags, newF, edges = [], [], {}
for fi, (f, b) in enumerate(zip(F, bag)):
    newF.append(tuple(f) if b else tuple(up[i] for i in f))
    cen = sum((P0[i] for i in f), Vector()) / len(f)
    tags.append(REGIONS["pocket_bag" if b and chart_s(cen)[0] < S_SEAM else "denim"])
    for a, c in zip(f, f[1:] + f[:1]):
        edges.setdefault((min(a, c), max(a, c)), []).append(fi)
walls = 0
for (a, c), fl in edges.items():
    if len(fl) == 2 and bag[fl[0]] != bag[fl[1]] and (up[a] != a or up[c] != c):
        fo = fl[0] if not bag[fl[0]] else fl[1]
        cen = sum((P0[i] for i in F[fo]), Vector()) / len(F[fo])
        base = len(V)
        q = [P0[a].copy(), P0[c].copy(), V[up[c]].copy(), V[up[a]].copy()]
        if up[a] == a:
            q = q[:3]
        elif up[c] == c:
            q = [q[0], q[1], q[3]]
        V += q
        newF.append(ml.orient(V, tuple(range(base, base + len(q))), cen * -1 + (P0[a] + P0[c]) / 2))
        tags.append(REGIONS["step"])
        walls += 1
F = newF
print("OUT front pocket: seam at s %.3f, bag faces %d, wall faces %d" % (S_SEAM, sum(bag), walls))

# --------------------------------------------------------------------------------------- the turned hem: round, then up inside
N_HEM = len(legs[-1])
HEM_T, HEM_IN = 2.0 * MM, 5 if N_HEM > N_RING else 2              # doubled denim's thickness; rows of the inside
ringi = [[index[("leg", len(legs) - 1 - r, j)] for j in range(N_HEM)] for r in range(HEM_IN + 1)]
down = [(V[ringi[0][j]] - V[ringi[1][j]]).normalized() for j in range(N_HEM)]
hem_rows = [ringi[0]]
for off, dn, r in ((0.35, 0.28, 0), (0.75, 0.22, 0)) + tuple((1.0, 0.0, r) for r in range(HEM_IN + 1)):
    row = []
    for j in range(N_HEM):
        i = ringi[r][j]
        row.append(len(V))
        V.append(V[i] - VN[i] * (HEM_T * off) + down[j] * (HEM_T * dn))
    hem_rows.append(row)
outer = next(f for f in F if ringi[0][0] in f and ringi[0][1] in f and ringi[1][0] in f)
flip = outer.index(ringi[0][1]) == (outer.index(ringi[0][0]) + 1) % len(outer)
for a, b in zip(hem_rows, hem_rows[1:]):
    for j in range(N_HEM):
        j1 = (j + 1) % N_HEM
        q = (a[j], a[j1], b[j1], b[j])
        F.append(tuple(reversed(q)) if flip else q)
        tags.append(REGIONS["hem_inside"])

part = ml.Part()
part.add(V, F, tags)
obj, tris = ml.make_object("Y2K_Jeans", ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=None)
# weld the two halves on x = 0
import bmesh  # noqa: E402
bm = bmesh.new()
bm.from_mesh(obj.data)
seam = [v for v in bm.verts if abs(v.co.x) < 1e-5]
bmesh.ops.remove_doubles(bm, verts=seam, dist=1e-4)
bm.to_mesh(obj.data)
bm.free()
for p in obj.data.polygons:
    p.use_smooth = True
own, _ = ml.crossings({"Y2K_Jeans": ml.world_mesh(obj, triangles=True)})
JV, JF = ml.world_mesh(obj)
off = ml.skin_offsets([v for v in JV if v.z > 0.96], BT)
print("OUT jeans verts", len(JV), "tris", tris, "crossings", own)
print("OUT skin offsets above z 0.96 (mm): min %.1f median %.1f max %.1f" % (min(off), float(np.median(off)), max(off)))
report = dict(tris=tris, crossings_self=own, crotch_z=CROTCH_Z, fork_z=FORK_Z)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
