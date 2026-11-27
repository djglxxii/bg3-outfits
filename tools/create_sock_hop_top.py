"""Sock Hop Outfit: the dress's top and its fluffy collar, for HUM_F (camp body item, projects/sock-hop-dress). Stage 3a.

Reference: the turnaround sheet (front, side and back views, T-pose). Heights in the torso are read off it at 5.83 mm a
pixel, with the belt's middle (row 216.75) at HUM_F's narrowest waist (z 1.234) and the bust's apex (row 190) at hers
(z 1.390) [mine]; widths come from her own body, not from the sheet.

The top is a fitted knit with cap sleeves and an off-shoulder neckline, cut raglan: front, back and sleeve panels share
their vertices along the side seam and two raglan seams that run from the underarm up to the neckline. The neckline goes
round the chest, the upper arms and the back, taut: each of its points lies on the convex hull of her section at its height.
The collar, a plush roll as deep as the sheet's white band, sits on it and hides the edge. The hem is tucked under the belt.

As on the Y2K tee (tools/create_y2k_tee.py, whose fit body and membrane this copies): each panel starts as a Coons patch,
then the shell relaxes as a membrane over a smooth copy of the body (PN triangles, nipples taken out, the bust's corner
rounded), never nearer than OFF and bridging about BRIDGE before it sinks in. The left half is built and mirrored.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/create_sock_hop_top.py -- [--save] [--iters=700]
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-dress/review/stage3-top.json"))
ITERS = int(OPT.get("iters", 700))
MM = ml.MM
COLL, MAT, ATTR = "SH_DressItem", "SH_Dress", "SH_Region"
TAGS = dict(front=70, back=71, sleeve=72, sleeve_in=73, collar=74)
BODY = "HUM_F_NKD_Body_A_Mesh"
PX = 5.83e-3                 # sheet, torso: metres a pixel [mine, see above]


def sheet_z(row):
    return 1.234 + (216.75 - row) * PX


# ------------------------------------------------------------------------------------------------ design [source]
OFF = 4.0 * MM               # cloth off the skin (4-7 mm rule)
BRIDGE = 75 * MM             # bridging on the chest, back and sleeves: the tee's [mine]
BRIDGE_HANG = 90 * MM        # under the bust: the sheet's side view runs nearly straight from the apex to the belt
BRIDGE_FRONT = 200 * MM      # across the cleavage: the sheet's front is one smooth form [mine]
ROUND = float(OPT.get("round", 20)) * MM   # the bust's corner rounded (the tee: 12): the sheet's bust is round [mine]
FAIR = 20                    # smoothing passes on the fit body
# The collar's middle line (the top's edge lies under it) and half its depth, by degrees round her from the front. Read
# off the sheet's white band column by column (rows to heights as above; columns at 4.8 mm a pixel, her torso's width
# against the sheet's, turned into degrees on her neckline's hull): front 8 and 12 px out z 1.454-1.483 and 1.457-1.480,
# 20 px 1.469-1.504, 24 px 1.472-1.515 (31, 47 and 54 degrees); back middle 1.419-1.460, 6 px 1.419-1.463, 18 px
# 1.434-1.480, 24 px 1.445-1.495 (161, 135 and 127 degrees). The front middle is under the scarf: as 8 px out. The sheet
# is in a T-pose, so over the arm it doesn't apply: there the band ends about 15 mm short of the sleeve's hem [mine].
NECK_Z = ((0, 1.468), (31, 1.469), (47, 1.486), (54, 1.493), (90, 1.484), (115, 1.488), (127, 1.470), (135, 1.457),
          (161, 1.441), (180, 1.440))
NECK_W = ((0, 16), (31, 16), (47, 20), (54, 25), (90, 22), (115, 27), (127, 28), (135, 26), (161, 25), (180, 23))   # mm
RAG_X = 0.135                # the raglan seams meet the neckline where the arm meets the chest and back [mine]
UNDER = Vector((0.150, -0.028, 1.396))   # the tee's underarm point, 13 mm under her armpit
HEM_Z = 1.238                # tucked under the belt (z 1.204-1.265 at this scale) [mine]
HEM_OFF = 5.0 * MM           # off her waist's hull [mine]
HEM_SIDE_Y = 0.020           # where the side seam meets the hem: the tee's
S_TOP, S_BOT = 0.085, 0.078  # the sleeve's hem along the arm from Shoulder_L [mine: sheet, 7 px past the armpit]
SLEEVE_GAP = 7.0 * MM        # [mine]
SLEEVE_T, FACING = 1.1 * MM, 10 * MM
COLLAR_T = 12 * MM           # the collar roll's thickness [mine]
COLLAR_IN = 2.5 * MM         # its inner face off the skin, and 1.5 mm off the top where that is under it [mine]

NFN, NT, NBN = 26, 40, 26    # neckline segments: front, over the arm, back (about 6 mm each)
JU, JF, JB = 22, 14, 14      # rows: side seam, front raglan, back raglan
NS = 9                       # sleeve rows
NC, NX = 110, 24             # collar: segments along the half ring, points round its section
NF, NB = NFN, NBN
RF, RB = JU + JF, JU + JB


# ================================================================================================ the smooth fit body
def tri_list(F):
    return [t for f in F for t in ([tuple(f)] if len(f) == 3 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)])]


body = bpy.data.objects[BODY]
Vb, Fb = ml.world_mesh(body)
PB = np.array([v[:] for v in Vb])
TB = np.array(tri_list(Fb))
c = PB[TB].mean(1)
TB = TB[(c[:, 2] > 1.17) & (c[:, 2] < 1.615) & (np.abs(c[:, 0]) < 0.36)]
SKIN = BVHTree.FromPolygons([Vector(p) for p in PB], [tuple(t) for t in TB.tolist()], all_triangles=True)
# weld the body's region splits
idx = np.zeros(len(PB), int)
cells = {}
for i in np.unique(TB):
    q = tuple(np.round(PB[i] / 4e-4).astype(int))
    hit = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for k in cells.get((q[0] + dx, q[1] + dy, q[2] + dz), ()):
                    if np.linalg.norm(PB[k] - PB[i]) < 4e-4:
                        hit = k
    if hit is None:
        cells.setdefault(q, []).append(i)
        hit = i
    idx[i] = hit
TB = idx[TB]
TB = TB[(TB[:, 0] != TB[:, 1]) & (TB[:, 1] != TB[:, 2]) & (TB[:, 0] != TB[:, 2])]


def vnormals(P, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        a, b = P[T[:, (k + 1) % 3]] - P[T[:, k]], P[T[:, (k + 2) % 3]] - P[T[:, k]]
        ang = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12), -1, 1))
        np.add.at(N, T[:, k], fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12) * ang[:, None])
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def pn_subdivide(P, T, n):
    """Each triangle as a cubic PN patch, split n ways along each edge; vertices welded by their place."""
    N = vnormals(P, T)
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    na, nb, nc = N[T[:, 0]], N[T[:, 1]], N[T[:, 2]]

    def ed(p, q, m):
        return (2 * p + q - ((q - p) * m).sum(1, keepdims=True) * m) / 3
    b210, b120 = ed(A, B, na), ed(B, A, nb)
    b021, b012 = ed(B, C, nb), ed(C, B, nc)
    b102, b201 = ed(C, A, nc), ed(A, C, na)
    E = (b210 + b120 + b021 + b012 + b102 + b201) / 6
    b111 = E + (E - (A + B + C) / 3) / 2
    verts, seen = [], {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            u, v, w = i / n, j / n, k / n
            X = (A * u ** 3 + B * v ** 3 + C * w ** 3 + 3 * (b210 * u * u * v + b120 * u * v * v + b021 * v * v * w
                 + b012 * v * w * w + b102 * u * w * w + b201 * u * u * w) + 6 * b111 * u * v * w)
            seen[i, j] = len(seen)
            verts.append(X)
    m = len(verts)
    allv = np.stack(verts, 1).reshape(-1, 3)
    tris = []
    for i in range(n):
        for j in range(n - i):
            tris.append((seen[i, j], seen[i + 1, j], seen[i, j + 1]))
            if i + j < n - 1:
                tris.append((seen[i + 1, j], seen[i + 1, j + 1], seen[i, j + 1]))
    tris = np.array(tris)
    allf = (np.arange(len(T))[:, None, None] * m + tris[None]).reshape(-1, 3)
    fn = np.cross(allv[allf[:, 1]] - allv[allf[:, 0]], allv[allf[:, 2]] - allv[allf[:, 0]])
    ref = np.repeat(np.cross(B - A, C - A), len(tris), 0)
    flip = (fn * ref).sum(1) < 0
    allf[flip] = allf[flip][:, ::-1]
    r = np.round(allv / 2e-6).astype(np.int64)
    _, first, inv = np.unique(r, axis=0, return_index=True, return_inverse=True)
    return allv[first], inv.reshape(-1)[allf]


PF, TF = pn_subdivide(PB, TB, 4)
# nipples: found on the body, then replaced by the breast without them (a knit top over a bra shows none)
nip = []
N0 = vnormals(PB, TB)
for s in (1, -1):
    m = np.flatnonzero((PB[:, 0] * s > 0.04) & (PB[:, 0] * s < 0.14) & (PB[:, 2] > 1.34) & (PB[:, 2] < 1.43) & (PB[:, 1] > 0.10))
    best = (-1, None)
    for i in m:
        r = np.linalg.norm(PB[m] - PB[i], axis=1)
        ring = m[(r > 0.008) & (r < 0.014)]
        if len(ring) > 5:
            h = (PB[i] - PB[ring].mean(0)) @ N0[ring].mean(0)
            if h > best[0]:
                best = (h, i)
    nip.append(PB[best[1]].copy())
nb_e = np.unique(np.sort(np.concatenate([TF[:, [0, 1]], TF[:, [1, 2]], TF[:, [2, 0]]]), 1), axis=0)


def fair(P, e, passes, zone):
    """Taubin smoothing over the vertices where zone > 0 (volume kept): the body's facets fade, its forms stay."""
    deg_ = np.zeros(len(P))
    np.add.at(deg_, e[:, 0], 1)
    np.add.at(deg_, e[:, 1], 1)
    P = P.copy()
    for k in range(passes * 2):
        S = np.zeros_like(P)
        np.add.at(S, e[:, 0], P[e[:, 1]])
        np.add.at(S, e[:, 1], P[e[:, 0]])
        lap = S / np.maximum(deg_, 1)[:, None] - P
        P += (0.55 if k % 2 == 0 else -0.567) * lap * zone[:, None]
    return P


PF0 = PF.copy()
NF_ = vnormals(PF, TF)
for c0 in nip:
    r3 = np.linalg.norm(PF - c0, axis=1)
    ring = (r3 > 0.011) & (r3 < 0.024)
    nrm = NF_[ring].mean(0)
    nrm /= np.linalg.norm(nrm)
    ux = np.cross([0, 0, 1], nrm)
    ux /= np.linalg.norm(ux)
    uy = np.cross(nrm, ux)
    loc = (PF - c0) @ np.array([ux, uy, nrm]).T

    def basis(q):
        x, y = q[:, 0] / 0.02, q[:, 1] / 0.02
        return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3], 1)
    co, *_ = np.linalg.lstsq(basis(loc[ring]), loc[ring, 2], rcond=None)
    sel = np.flatnonzero(r3 < 0.03)
    r = np.hypot(loc[sel, 0], loc[sel, 1])
    cap = basis(loc[sel]) @ co
    t = np.clip((0.0125 - r) / 0.005, 0, 1)
    t = t * t * (3 - 2 * t)
    PF[sel] += nrm * ((loc[sel, 2] * (1 - t) + cap * t) - loc[sel, 2])[:, None]
border = np.zeros(len(PF), bool)
ec = np.sort(np.concatenate([TF[:, [0, 1]], TF[:, [1, 2]], TF[:, [2, 0]]]), 1)
u_, n_ = np.unique(ec, axis=0, return_counts=True)
border[u_[n_ == 1].ravel()] = True
PF = fair(PF, nb_e, FAIR, np.where(border, 0.0, 1.0))
NF_ = vnormals(PF, TF)
for c0 in nip:              # the bust's corner rounded; what the tip lost, less 0.8 mm, lifted back
    cb = c0 + np.array([-0.010 * np.sign(c0[0]), -0.015, -0.012])
    rb = np.linalg.norm(PF - cb, axis=1)
    z_ = np.exp(-(rb / 0.056) ** 4)
    z_[border] = 0
    act = rb < 0.10
    ea = nb_e[act[nb_e[:, 0]] & act[nb_e[:, 1]]]
    dg = np.zeros(len(PF))
    np.add.at(dg, ea[:, 0], 1)
    np.add.at(dg, ea[:, 1], 1)
    h_ = np.linalg.norm(PF[ea[:, 0]] - PF[ea[:, 1]], axis=1).mean()

    def blur(X, sigma, zone):
        X = X.copy()
        for _ in range(int(round((sigma / h_) ** 2 * 4))):
            S = np.zeros_like(X)
            np.add.at(S, ea[:, 0], X[ea[:, 1]])
            np.add.at(S, ea[:, 1], X[ea[:, 0]])
            X[act] += 0.5 * (S[act] / np.maximum(dg[act], 1)[:, None] - X[act]) * zone[act][:, None]
        return X
    before_ = PF.copy()
    Pb = blur(PF, ROUND, z_)
    PF = Pb + blur(before_ - Pb, 2 * ROUND, np.where(border, 0.0, 1.0))
    NF_ = vnormals(PF, TF)
    sunk = ((before_ - PF) * NF_).sum(1) * (rb < 0.07)
    PF += NF_ * (max(0.0, sunk.max() - 0.0008) * np.exp(-(rb / 0.062) ** 4))[:, None]
# the rounding fills the bust's corner from outside, but must never cut into her: pushed back out where it went inside
inside = 0
for i in range(len(PF)):
    q, n, _, _ = SKIN.find_nearest(Vector(PF[i]))
    d = (Vector(PF[i]) - q).dot(n)
    if d < 0:
        PF[i] -= np.array(n[:]) * d
        inside += 1
print("OUT fit body vertices pushed back out of the skin", inside)
NF_ = vnormals(PF, TF)
dd = ((PF - PF0) * NF_).sum(1) * 1000
print("OUT fit body moved mm p1 %.2f p99 %.2f; nipples at" % (np.percentile(dd, 1), np.percentile(dd, 99)), [x.round(4) for x in nip])
FIT = BVHTree.FromPolygons([Vector(p) for p in PF], [tuple(t) for t in TF.tolist()], all_triangles=True)


def near(p):
    q, n, _, _ = FIT.find_nearest(p)
    return q, n, (p - q).dot(n)


def onto(p, off=OFF):
    """p moved to `off` off the fit body, or left where it is if it is farther out."""
    q, n, d = near(Vector(p))
    return q + n * max(off, d)


def cast(a, d, maxd=0.5):
    q, n, _, _ = FIT.ray_cast(a, d.normalized(), maxd)
    return (q, n) if q is not None else (None, None)


def cum(R):
    return np.concatenate([[0], np.cumsum([(R[i + 1] - R[i]).length for i in range(len(R) - 1)])])


def at_s(R, S, s):
    k = float(np.interp(s, S, range(len(R))))
    i = min(int(k), len(R) - 2)
    return R[i].lerp(R[i + 1], k - i)


def smooth_ring(R, n):
    """Smooths a half ring from the front middle to the back middle (mirror conditions at both ends)."""
    R = np.array([p[:] for p in R])
    for _ in range(n):
        ext = np.vstack([R[1] * [-1, 1, 1], R, R[-2] * [-1, 1, 1]])
        R = (ext[:-2] + 2 * ext[1:-1] + ext[2:]) / 4
    R[0, 0] = R[-1, 0] = 0
    return [Vector(p) for p in R]


def smooth_open(R, n):
    R = np.array([p[:] for p in R])
    for _ in range(n):
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    return [Vector(p) for p in R]


# ================================================================================================ fixed curves
BS = ml.BodySections(body)
_hulls = {}


def hull_at(z):
    k = round(z / 2e-4)
    if k not in _hulls:
        _hulls[k] = BS.hull(k * 2e-4, 0.30)
    return _hulls[k]


def on_hull(deg, z, axy, extra=0.0):
    """Her section's hull at height z, along the ray from (0, axy) at deg from the front toward her left."""
    th = math.radians(deg)
    d = (math.sin(th), math.cos(th))
    t = ml.ray_poly((0.0, axy), d, hull_at(z)) + extra
    return Vector((d[0] * t, axy + d[1] * t, z))


# the neckline: the collar's middle line
def mirrored(ctrl):
    """Control points mirrored across the front and back middles, so the curve meets them level (no point there)."""
    ctrl = list(ctrl)
    return [(-a, v) for a, v in ctrl[:0:-1]] + ctrl + [(360 - a, v) for a, v in ctrl[-2::-1]]


zc = ml.pchip(mirrored(NECK_Z))
hw = ml.pchip(mirrored([(a, w * MM) for a, w in NECK_W]))
AXY = BS.axis(1.46, 0.13).y
degs = np.arange(0, 180.01, 0.5)
neck = [onto(on_hull(a, zc(a), AXY)) for a in degs]
neck = smooth_ring(neck, 20)
neck = smooth_ring([onto(p) for p in neck], 4)
neck[0].x = neck[-1].x = 0.0
SN = cum(neck)
xs = np.array([p.x for p in neck])
k1 = int(np.argmax(xs >= RAG_X))
k2 = len(xs) - 1 - int(np.argmax(xs[::-1] >= RAG_X))
s_rf = float(np.interp(RAG_X, [xs[k1 - 1], xs[k1]], [SN[k1 - 1], SN[k1]]))
s_rb = float(np.interp(RAG_X, [xs[k2 + 1], xs[k2]], [SN[k2 + 1], SN[k2]]))
neck_f = [at_s(neck, SN, s) for s in np.linspace(0, s_rf, NFN + 1)]
neck_a = [at_s(neck, SN, s) for s in np.linspace(s_rf, s_rb, NT + 1)]
neck_b = [at_s(neck, SN, s) for s in np.linspace(SN[-1], s_rb, NBN + 1)]
NRF, NRB = neck_f[-1], neck_b[-1]
for a in (0, 45, 58, 90, 115, 130, 180):
    p = neck[int(a * 2)]
    print("OUT neckline at %3d deg: x %.3f y %.3f z %.3f, collar depth mm %.0f" % (a, p.x, p.y, p.z, 2 * hw(a) * 1000))
print("OUT raglan at the neckline: front", NRF.to_tuple(3), "back", NRB.to_tuple(3), "| half neckline mm %.0f, over the arm %.0f" % (
    SN[-1] * 1000, (s_rb - s_rf) * 1000))

# the hem: her waist's hull at HEM_Z, HEM_OFF out
AXH = BS.axis(HEM_Z, 0.30).y
hem = smooth_ring([on_hull(a, HEM_Z, AXH, HEM_OFF) for a in degs], 30)
for p in hem:
    p.z = HEM_Z
Sh = cum(hem)
ys = np.array([p.y for p in hem])
k = int(np.argmax(ys < HEM_SIDE_Y))
s_side = float(np.interp(HEM_SIDE_Y, [ys[k], ys[k - 1]], [Sh[k], Sh[k - 1]]))
hem_f = [at_s(hem, Sh, s) for s in np.linspace(0, s_side, NF + 1)]
hem_b = [at_s(hem, Sh, s) for s in np.linspace(Sh[-1], s_side, NB + 1)]
HEMPT = hem_f[-1]
print("OUT hem: half round mm %.0f, front middle %s, side %s" % (Sh[-1] * 1000, hem[0].to_tuple(3), HEMPT.to_tuple(3)))
SIDE_Y = lambda z: UNDER.y + (UNDER.z - z) / (UNDER.z - HEM_Z) * (HEM_SIDE_Y - UNDER.y)   # noqa: E731


def raglan(top):
    """UNDER -> the neckline's raglan point, on the body at OFF, dense then even."""
    pts = [onto(UNDER.lerp(top, t)) for t in np.linspace(0, 1, 60)]
    pts[0], pts[-1] = UNDER.copy(), top.copy()
    pts = smooth_open(pts, 20)
    pts = [onto(p) for p in pts]
    pts[0], pts[-1] = UNDER.copy(), top.copy()
    mid = pts[len(pts) // 2]
    n = near(mid)[1]
    plane = (top - UNDER).cross(n).normalized()
    return pts, plane


rag_f, PL_F = raglan(NRF)
rag_b, PL_B = raglan(NRB)
rag_f = ml.resample(rag_f, JF)
rag_b = ml.resample(rag_b, JB)
print("OUT raglan seams mm front %.0f back %.0f" % (cum(rag_f)[-1] * 1000, cum(rag_b)[-1] * 1000))

# the sleeve's hem ring
SH, EL = Vector((0.152, -0.0326, 1.4763)), Vector((0.3783, -0.049, 1.325))
ARM = (EL - SH).normalized()
UP = (Vector((0, 0, 1)) - ARM * ARM.z).normalized()
FR = UP.cross(ARM)
if FR.y < 0:
    FR = -FR


def arm_angle(p):
    v = p - SH - ARM * (p - SH).dot(ARM)
    return math.degrees(math.atan2(v.dot(FR), v.dot(UP)))


def sleeve_raw(phi):
    """phi degrees from the top of the arm toward the front (negative: the back)."""
    s = S_BOT + (S_TOP - S_BOT) * (0.5 + 0.5 * math.cos(math.radians(phi)))
    cen = SH + ARM * s
    d = UP * math.cos(math.radians(phi)) + FR * math.sin(math.radians(phi))
    q, n = cast(cen, d, 0.2)
    return cen, d, (q - cen).length + SLEEVE_GAP


phis = np.arange(-180, 180, 3.0)
rad = np.array([sleeve_raw(p)[2] for p in phis])
ft = np.fft.rfft(rad)
ft[5:] = 0
rad_s = np.fft.irfft(ft, len(rad))
rad_s += max(0.0, (rad - SLEEVE_GAP + 4.5 * MM - rad_s).max())


def sleeve_pt(phi):
    cen, d, _ = sleeve_raw(phi)
    return cen + d * float(np.interp((phi + 180) % 360 - 180, np.append(phis, 180), np.append(rad_s, rad_s[0])))


phF, phB = arm_angle(NRF), arm_angle(NRB)
ring_fr = ml.resample([sleeve_pt(p) for p in np.linspace(180, phF, 91)], JF)
ring_tp = ml.resample([sleeve_pt(p) for p in np.linspace(phF, phB, 91)], NT)
ring_bk = ml.resample([sleeve_pt(p) for p in np.linspace(phB, -180, 91)], JB)
slv = ring_fr + ring_tp[1:] + ring_bk[1:]
print("OUT sleeve hem: round mm %.0f, raglan points at %.0f and %.0f degrees round the arm" % (cum(slv)[-1] * 1000, phF, phB))

# ================================================================================================ the half shell's vertices
V, FIXED, KIND = [], [], []      # KIND: 0 free, 1 x = 0, 2 front raglan plane, 5 back raglan plane, 3 side plane


def new(p, kind=0, fixed=False):
    p = Vector(p)
    if kind == 1:
        p.x = 0.0
    V.append(p)
    FIXED.append(fixed)
    KIND.append(kind)
    return len(V) - 1


def out_from(p):
    a = Vector((0.35 * p.x, -0.005, min(p.z, 1.43)))
    q, n = cast(a, p - a)
    return q + n * OFF if q is not None else p


hem_F = [new(p, 1 if i == 0 else 3 if i == NF else 0, True) for i, p in enumerate(hem_f)]
hem_B = [new(p, 1 if i == 0 else 0, True) if i < NB else hem_F[-1] for i, p in enumerate(hem_b)]
side = [hem_F[-1]] + [new(HEMPT.lerp(UNDER, j / JU), 3) for j in range(1, JU)] + [new(UNDER, 0, True)]
neck_F = [new(p, 1 if i == 0 else 0, True) for i, p in enumerate(neck_f)]
neck_B = [new(p, 1 if i == 0 else 0, True) for i, p in enumerate(neck_b)]
neck_A = [neck_F[-1]] + [new(p, 0, True) for p in neck_a[1:-1]] + [neck_B[-1]]
AF = [side[-1]] + [new(p, 2) for p in rag_f[1:-1]] + [neck_F[-1]]
AB = [side[-1]] + [new(p, 5) for p in rag_b[1:-1]] + [neck_B[-1]]


def panel(hemrow, right, neckrow, n_cols, n_rows, front):
    """Vertex grid [row][col] of a panel, its inside new."""
    z0, z1 = V[hemrow[0]], V[neckrow[0]]
    left = [hemrow[0]]
    for j in range(1, n_rows):
        p = z0.lerp(z1, j / n_rows)
        q, n = cast(Vector((0, -0.005, min(p.z, 1.43))), Vector((0, 1 if front else -1, max(0.0, p.z - 1.43) * 6)))
        left.append(new(Vector((0, q.y + n.y * OFF, p.z)) if q else p, 1))
    left.append(neckrow[0])
    G = ml.coons([V[i][:] for i in hemrow], [V[i][:] for i in neckrow], [V[i][:] for i in left], [V[i][:] for i in right])
    grid = [list(hemrow)]
    for j in range(1, n_rows):
        row = [left[j]]
        for i in range(1, n_cols):
            row.append(new(out_from(Vector(G[j, i]))))
        row.append(right[j])
        grid.append(row)
    grid.append(list(neckrow))
    return grid


GF = panel(hem_F, side + AF[1:], neck_F, NF, RF, True)
GB = panel(hem_B, side + AB[1:], neck_B, NB, RB, False)
arm_ring = AF + neck_A[1:] + AB[::-1][1:]          # UNDER -> front raglan -> over the arm -> back raglan -> UNDER
NA = len(arm_ring) - 1
assert NA == JF + NT + JB == len(slv) - 1
# each sleeve column runs straight down the arm: the hem's point at the same angle round the arm as the ring's point
# (with the hem sampled evenly, the columns slanted over the top of the arm and the first row folded onto the neckline)
ang = np.array([arm_angle(V[i]) for i in arm_ring])
ang[:JF + 1] = np.where(ang[:JF + 1] < 0, ang[:JF + 1] + 360, ang[:JF + 1])
ang[JF + NT:] = np.where(ang[JF + NT:] > 0, ang[JF + NT:] - 360, ang[JF + NT:])
ang[0], ang[-1] = 180.0, -180.0
ang = np.minimum.accumulate(ang)
slv = [sleeve_pt(a_) for a_ in ang]
GS = [arm_ring]
for r in range(1, NS + 1):
    t = r / NS
    row = [new(V[arm_ring[c_]].lerp(slv[c_], t), 0, r == NS) for c_ in range(NA)]
    GS.append(row + [row[0]])
print("OUT half shell vertices", len(V))

# ------------------------------------------------------------------------------------------------ faces (half)
P = np.array([v[:] for v in V])
quads, qtag = [], []


def grid_quads(G, tag, out):
    fs = [(G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]) for j in range(len(G) - 1) for i in range(len(G[0]) - 1)]
    s = 0.0
    for f in fs:
        a, b, c_, d = (P[k] for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ out((a + b + c_ + d) / 4))
    if s < 0:
        fs = [tuple(reversed(f)) for f in fs]
    quads.extend(fs)
    qtag.extend([tag] * len(fs))


def from_body(p):
    return np.array(near(Vector(p))[1][:])


def from_arm(p):
    v = Vector(p) - SH
    return np.array((v - ARM * v.dot(ARM))[:])


grid_quads(GF, TAGS["front"], from_body)
grid_quads(GB, TAGS["back"], from_body)
grid_quads(GS, TAGS["sleeve"], from_arm)

# ------------------------------------------------------------------------------------------------ relaxation
pairs = set()
for f in quads:
    for a, b in zip(f, f[1:] + f[:1]):
        pairs.add((min(a, b), max(a, b)))
E = np.array(sorted(pairs))
n_v = len(P)
KIND_ = np.array(KIND)
FIX = np.array(FIXED)
mid = KIND_ == 1
wa0 = np.ones(len(E))
wb0 = np.ones(len(E))
wa0[mid[E[:, 0]] & ~mid[E[:, 1]]] = 2      # a mid-line vertex sees its neighbour off the line twice (the mirrored one)
wb0[mid[E[:, 1]] & ~mid[E[:, 0]]] = 2


def cleavage(P):
    """1 in front between and round the breasts, 0 elsewhere."""
    return (np.clip((P[:, 1] - 0.04) / 0.04, 0, 1) * np.clip((0.11 - np.abs(P[:, 0])) / 0.05, 0, 1)
            * np.clip((P[:, 2] - 1.29) / 0.03, 0, 1) * np.clip((1.455 - P[:, 2]) / 0.03, 0, 1))


def weights(P):
    wa, wb = wa0, wb0
    deg = np.zeros(n_v)
    np.add.at(deg, E[:, 0], wa)
    np.add.at(deg, E[:, 1], wb)
    return wa, wb, deg


is_sleeve = np.zeros(n_v, bool)
is_sleeve[[i for r in GS[1:] for i in r]] = True


def local_h(P):
    el_ = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    h, c_ = np.zeros(n_v), np.zeros(n_v)
    for a in (0, 1):
        np.add.at(h, E[:, a], el_)
        np.add.at(c_, E[:, a], 1)
    return h / c_


# A fitted knit is stretched round the bust: each of its horizontal sections there lies on the convex hull of the body's
# section, so it spans the cleavage instead of following the sternum. The hulls of the fit body, as radii from a point
# in front of the middle, every 2 mm of height and every degree.
HZ = np.arange(1.27, 1.48, 0.002)
HC = 0.05
HA = np.radians(np.arange(-90, 90.5, 1.0))
e_ = nb_e
pa, pb = PF[e_[:, 0]], PF[e_[:, 1]]
RH = np.zeros((len(HZ), len(HA)))
for j, z in enumerate(HZ):
    m = (pa[:, 2] - z) * (pb[:, 2] - z) < 0
    t = (z - pa[m, 2]) / (pb[m, 2] - pa[m, 2])
    q = pa[m] + (pb[m] - pa[m]) * t[:, None]
    q = q[(np.abs(q[:, 0]) < 0.14) & (q[:, 1] > -0.05)]
    hull = ml.hull2d(q[:, :2])
    RH[j] = [ml.ray_poly((0.0, HC), (math.sin(a), math.cos(a)), hull) or 0.0 for a in HA]


def hull_push(P, w):
    """How far each point must move out, from (0, HC), to lie OFF outside the hull at its height (weighted by w)."""
    z = np.clip(P[:, 2], HZ[0], HZ[-1])
    a = np.arctan2(P[:, 0], P[:, 1] - HC)
    fz = (z - HZ[0]) / (HZ[1] - HZ[0])
    j0 = np.clip(np.floor(fz).astype(int), 0, len(HZ) - 2)
    tz = fz - j0
    fa = (np.clip(a, HA[0], HA[-1]) - HA[0]) / (HA[1] - HA[0])
    k0 = np.clip(np.floor(fa).astype(int), 0, len(HA) - 2)
    ta = fa - k0
    r = ((RH[j0, k0] * (1 - ta) + RH[j0, k0 + 1] * ta) * (1 - tz) + (RH[j0 + 1, k0] * (1 - ta) + RH[j0 + 1, k0 + 1] * ta) * tz)
    d = np.c_[P[:, 0], P[:, 1] - HC]
    rr = np.linalg.norm(d, axis=1)
    out = np.maximum(0.0, r + OFF - rr) * w
    return d / np.maximum(rr, 1e-9)[:, None] * out[:, None]


W_STEP = 0.8
move = ~FIX
for it in range(ITERS):
    if it % 25 == 0:
        wa, wb, deg = weights(P)
        hloc = local_h(P)
        under = np.clip((1.372 - P[:, 2]) / 0.045, 0, 1)
        L = BRIDGE + (BRIDGE_HANG - BRIDGE) * under * under * (3 - 2 * under)
        L = L + (BRIDGE_FRONT - L) * cleavage(P)
        L[is_sleeve] = 60 * MM
        kap = W_STEP / 4 * (hloc / L) ** 2
    S = np.zeros_like(P)
    np.add.at(S, E[:, 0], P[E[:, 1]] * wa[:, None])
    np.add.at(S, E[:, 1], P[E[:, 0]] * wb[:, None])
    avg = S / deg[:, None]
    avg[mid, 0] = 0
    Q = P.copy()
    Q[move] += W_STEP * (avg[move] - P[move])
    for i in np.flatnonzero(move):
        p = Vector(Q[i])
        q, n, _, _ = FIT.find_nearest(p)
        d = (p - q).dot(n)
        if d < OFF:
            Q[i] += np.array(n[:]) * (OFF - d)
        else:
            Q[i] += (np.array((q + n * OFF)[:]) - Q[i]) * kap[i]
    a = move & (cleavage(Q) > 0)
    Q[a, :2] += hull_push(Q[a], cleavage(Q[a]))
    Q[KIND_ == 1, 0] = 0
    for kind, pl in ((2, PL_F), (5, PL_B)):
        a = (KIND_ == kind) & move
        pn = np.array(pl[:])
        Q[a] -= ((Q[a] - np.array(UNDER[:])) @ pn)[:, None] * pn
    a = (KIND_ == 3) & move
    Q[a, 1] = SIDE_Y(Q[a, 2])
    step = np.linalg.norm(Q - P, axis=1).max()
    P = Q
    if it % 100 == 99 or it == ITERS - 1:
        print("OUT relax", it + 1, "largest step mm %.4f" % (step * 1000))

d_fit = np.array([near(Vector(p))[2] for p in P]) * 1000
for name, ids in (("front", [i for r in GF for i in r]), ("back", [i for r in GB for i in r]), ("sleeve", [i for r in GS[1:] for i in r])):
    d = d_fit[sorted(set(ids))]
    print("OUT off the fit body mm %-6s min %.2f median %.2f p90 %.2f max %.2f" % (name, d.min(), np.median(d), np.percentile(d, 90), d.max()))
VF = BVHTree.FromPolygons([Vector(p) for p in P], quads)
for z in (1.44, 1.42, 1.40, 1.38, 1.36, 1.34, 1.32, 1.30):
    row = [VF.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)), 0.5)[0] for x in np.arange(0.0005, 0.12, 0.004)]
    ys_ = [q.y * 1000 if q else -999 for q in row]
    print("OUT front at z %.2f: middle y %.1f, farthest %.1f at x %.0f mm, valley %.1f mm" % (z, ys_[0], max(ys_), np.argmax(ys_) * 4, max(ys_) - ys_[0]))

# ================================================================================================ the sleeve's turned hem
VN = np.zeros((len(P), 3))
for f in quads:
    a, b, c_, d = (P[k] for k in f)
    n = np.cross(c_ - a, d - b)
    for k in f:
        VN[k] += n
VN[np.abs(P[:, 0]) < 1e-9, 0] = 0
VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)
VL = [Vector(p) for p in P]


def add(p):
    VL.append(Vector(p))
    return len(VL) - 1


def strip(rows, tag, out):
    fs = [(rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]) for j in range(len(rows) - 1) for i in range(len(rows[0]) - 1)]
    s = 0.0
    for f in fs:
        a, b, c_, d = (np.array(VL[k][:]) for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ np.array(out((a + b + c_ + d) / 4)))
    if s < 0:
        fs = [tuple(reversed(f)) for f in fs]
    quads.extend(fs)
    qtag.extend([tag] * len(fs))


row_e = GS[-1]
al = [(Vector(P[GS[-1][c_]]) - Vector(P[GS[-2][c_]])).normalized() for c_ in range(NA)]
rows = [list(row_e)]
for d_al, d_n in ((0.40 * MM, -0.35 * MM), (0.40 * MM, -0.85 * MM), (0.0, -SLEEVE_T)):
    r_ = [add(Vector(P[row_e[c_]]) + al[c_] * d_al + Vector(VN[row_e[c_]]) * d_n) for c_ in range(NA)]
    rows.append(r_ + [r_[0]])


def sleeve_back(c_, dist):
    """The sleeve's surface dist above its edge along column c_."""
    left = dist
    for r in range(NS, 0, -1):
        a, b = Vector(P[GS[r][c_]]), Vector(P[GS[r - 1][c_]])
        L_ = (b - a).length
        if left <= L_:
            t = left / L_
            return a.lerp(b, t), Vector(VN[GS[r][c_]]).lerp(Vector(VN[GS[r - 1][c_]]), t).normalized()
        left -= L_
    return Vector(P[GS[0][c_]]), Vector(VN[GS[0][c_]])


for dist in (FACING * 0.33, FACING * 0.67, FACING):
    r_ = []
    for c_ in range(NA):
        p, n = sleeve_back(c_, dist)
        r_.append(add(p - n * SLEEVE_T))
    rows.append(r_ + [r_[0]])
strip(rows, TAGS["sleeve_in"], lambda p: -from_arm(p))

left = ml.Part()
left.add(VL, quads, qtag)
used = sorted({k for f in quads for k in f})
top_part, dropped = ml.pair_welded(left, [i for i, v in enumerate(VL) if abs(v.x) < 1e-9])
obj_top, tris_top = ml.make_object("SH_Top", top_part, COLL, MAT, tag_attr=ATTR)
print("OUT top: verts", len(top_part.verts), "tris", tris_top, "tidy", dropped)

# ================================================================================================ the collar
TV, TT = ml.world_mesh(obj_top, triangles=True)
TOPT = BVHTree.FromPolygons(TV, TT, all_triangles=True)
ring = [at_s(neck, SN, s) for s in np.linspace(0, SN[-1], NC + 1)]
ring_deg = np.interp(np.linspace(0, SN[-1], NC + 1), SN, degs)
ND = 17                                   # samples across the band
H = ND // 2
mids, edges = [], {1: [], -1: []}
for i, p0 in enumerate(ring):
    a_, b_ = ring[max(i - 1, 0)], ring[min(i + 1, NC)]
    tg = b_ - a_
    if i in (0, NC):
        tg = Vector((1 if i == 0 else -1, 0, 0))
    tg.normalize()
    q0, n0, _ = near(p0)
    w = hw(float(ring_deg[i]))
    mids.append(q0)
    for sgn in (1, -1):                   # walk on the body, square to the ring, half the band's depth
        q, dirv = q0.copy(), (tg.cross(n0) * sgn).normalized()
        for _ in range(4 * H):
            qq, nn, _, _ = FIT.find_nearest(q + dirv * (w / H / 4))
            dirv = (dirv - nn * dirv.dot(nn)).normalized()
            q = qq
        edges[sgn].append(q)
# where the ring bends, the edge on the inside of the bend would loop: each edge is smoothed along the ring and laid back on the body
for sgn in (1, -1):
    e = edges[sgn]
    for _ in range(6):
        e = [FIT.find_nearest(p)[0] for p in smooth_ring(e, 8)]
    e[0].x = e[-1].x = 0.0
    edges[sgn] = e
BASE = np.zeros((NC + 1, ND, 3))
NRM = np.zeros((NC + 1, ND, 3))
for i in range(NC + 1):
    for k in range(-H, H + 1):
        p = mids[i].lerp(edges[1 if k > 0 else -1][i], abs(k) / H)
        q, n, _, _ = FIT.find_nearest(p)
        BASE[i, k + H], NRM[i, k + H] = q[:], n[:]
# A plush roll bridges the spine's groove and the notch between the collar bones: along the ring, a point whose neighbours'
# middle lies outside it is lifted toward that middle, never in (a hull along each row).
for _ in range(80):
    ext = np.concatenate([BASE[1:2] * [-1, 1, 1], BASE, BASE[-2:-1] * [-1, 1, 1]])
    lift = (((ext[:-2] + ext[2:]) / 2 - BASE) * NRM).sum(2)
    BASE += NRM * np.maximum(lift, 0)[:, :, None] * 0.5
BASE[[0, -1], :, 0] = 0
# The roll stands on that bridged surface, so it is offset along that surface's own normals: the skin's, in the groove, point
# sideways and pushed the middle of the roll across the middle (a crossing with its mirror and a crease).
ext = np.concatenate([BASE[1:2] * [-1, 1, 1], BASE, BASE[-2:-1] * [-1, 1, 1]])
along = ext[2:] - ext[:-2]
across = np.gradient(BASE, axis=1)
nb = np.cross(across, along)
nb *= np.sign((nb * NRM).sum(2, keepdims=True))
nb /= np.linalg.norm(nb, axis=2, keepdims=True)
NRM = nb
NRM[[0, -1], :, 0] = 0
NRM /= np.linalg.norm(NRM, axis=2, keepdims=True)

sections = []
for i in range(NC + 1):
    base = {k: Vector(BASE[i, k + H]) for k in range(-H, H + 1)}
    nrm = {k: Vector(NRM[i, k + H]) for k in range(-H, H + 1)}
    ks = list(range(-(ND // 2), ND // 2 + 1))
    need = []
    for k in ks:
        hit = TOPT.ray_cast(base[k] - nrm[k] * 0.001, nrm[k], 0.03)[0]
        need.append(max(COLLAR_IN, ((hit - base[k]).dot(nrm[k]) + 1.5 * MM) if hit is not None else COLLAR_IN))
    need = np.array(need)
    o_in = np.maximum.reduce([np.roll(need, s) for s in (-2, -1, 0, 1, 2)])
    o_in[:2], o_in[-2:] = need[:2].max(), need[-2:].max()
    for _ in range(6):
        o_in = np.maximum(need, np.convolve(np.r_[o_in[0], o_in, o_in[-1]], [.25, .5, .25], "valid"))
    sec = []
    for j in range(NX):
        a = 2 * math.pi * j / NX
        cs, sn = math.cos(a), math.sin(a)
        dd = math.copysign(abs(cs) ** 0.75, cs) * (ND // 2)
        hh = (COLLAR_T / 2) * math.copysign(abs(sn) ** (0.75 if sn > 0 else 0.35), sn)
        kf = min(max(dd, -(ND // 2)), ND // 2)
        k0 = min(int(math.floor(kf)), ND // 2 - 1)
        t = kf - k0
        b = base[k0].lerp(base[k0 + 1], t)
        n = nrm[k0].lerp(nrm[k0 + 1], t).normalized()
        o = float(np.interp(kf, ks, o_in))
        q = b + n * (o + COLLAR_T / 2 + hh)
        if i in (0, NC):
            q.x = 0.0
        sec.append(q)
    sections.append(sec)
cv = [p for sec in sections for p in sec]
cf = [(i * NX + j, i * NX + (j + 1) % NX, (i + 1) * NX + (j + 1) % NX, (i + 1) * NX + j) for i in range(NC) for j in range(NX)]
cen = [sum(sec, Vector()) / NX for sec in sections]
s = sum(ml.newell(cv, f).dot(cv[f[0]] - cen[f[0] // NX]) for f in cf)
if s < 0:
    cf = [tuple(reversed(f)) for f in cf]
cl = ml.Part()
cl.add(cv, cf, [TAGS["collar"]] * len(cf))
collar_part, dropped = ml.pair_welded(cl, list(range(NX)) + list(range(NC * NX, (NC + 1) * NX)))
print("OUT collar tidy", dropped)
obj_col, tris_col = ml.make_object("SH_Collar", collar_part, COLL, MAT, tag_attr=ATTR)
print("OUT collar: verts", len(collar_part.verts), "tris", tris_col)

# ================================================================================================ gate
me = {"SH_Top": ml.world_mesh(obj_top, triangles=True), "SH_Collar": ml.world_mesh(obj_col, triangles=True)}
own, between = ml.crossings(me)
print("OUT self crossings", own, "between", {"%s/%s" % k: v for k, v in between.items()})
cross_body = {}
for n_, (V_, T_) in me.items():
    t_ = BVHTree.FromPolygons(V_, T_, all_triangles=True)
    cross_body[n_] = len(t_.overlap(SKIN))
print("OUT crossing the body", cross_body)
so = ml.skin_offsets(me["SH_Top"][0], SKIN)
tagv = np.zeros(len(top_part.verts), int)
for f, t in zip(top_part.faces, top_part.tags):
    for k in f:
        tagv[k] = t
for name in ("front", "back", "sleeve", "sleeve_in"):
    d = so[tagv == TAGS[name]]
    print("OUT top off the skin mm %-9s min %.2f p1 %.2f median %.2f p99 %.2f max %.2f" % (name, d.min(), np.percentile(d, 1), np.median(d), np.percentile(d, 99), d.max()))
d = ml.skin_offsets(me["SH_Collar"][0], SKIN)
print("OUT collar off the skin mm min %.2f median %.2f max %.2f" % (d.min(), np.median(d), d.max()))
dc = np.array([(v - TOPT.find_nearest(v)[0]).length for v in me["SH_Collar"][0]]) * 1000
print("OUT collar nearest the top mm min %.2f" % dc.min())
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(tris=dict(top=tris_top, collar=tris_col), crossings_self=own,
                                  crossings_between={"%s/%s" % k: v for k, v in between.items()}, crossings_body=cross_body,
                                  collar_to_top_mm=round(float(dc.min()), 2)), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
