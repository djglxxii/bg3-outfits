"""Y2K cropped lettuce-hem tee for HUM_F (camp body item, projects/y2k-tee). Stage 3e: the model.

Reference: projects/y2k-jeans/art/source/reference/y2k-turnaround.png (four views at 4.59 mm/px, z 0 at the floor) and its
front detail tile. Plan: projects/y2k/review/stage1-plan.md sections 4.1 and 20.

One connected shell cut like the garment: front, back and sleeve panels share their vertices along the shoulder, side and
armhole seams (the UV cuts go there), with a neckband on the neckline. The left half (x > 0) is built and mirrored; only the
hem's waves differ from side to side.

How the cloth gets its shape: every panel starts as a Coons patch on the body, then the whole shell is relaxed as a membrane
under tension over a smooth copy of the body (PN triangles, nipples replaced by a low dome, head B's neck joined on). It
can't come nearer than its offset, and a weak pull toward the body sets how far it bridges: BRIDGE is the length it spans
before it starts to sink in. Neckline, hem, sleeve hems and the underarm point are fixed; seam vertices keep to their planes.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/create_y2k_tee.py -- [--save] [--iters=700] [--coarse]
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
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review/stage3e-tee.json"))
ITERS = int(OPT.get("iters", 700))
MM = ml.MM
COLL, MAT, ATTR = "Y2K_TeeItem", "Y2K_Tee", "Y2K_Region"
TAGS = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, bead=66)
BODY = "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"

# ------------------------------------------------------------------------------------------------ design [source]
OFF = 4.0 * MM               # cloth off the skin (4-7 mm rule)
OFF_BAND = 3.2 * MM          # neckband off the neck [mine]
BRIDGE = float(OPT.get("bridge", 75)) * MM      # bridging length on the chest, back and sleeves [mine]
BRIDGE_HANG = 90 * MM        # from under the bust to the hem: nearly straight, as on the sheet [mine]
# Sheet: the opening is 142 mm wide, 24 mm deep at the front and 12 mm at the back, each an ellipse's lower half. HUM_F's
# throat starts at z 1.53 (the notch's dip is z 1.50-1.515), so her front edge is 14 mm lower than the sheet's [mine].
NECK_X, NECK_ZS, NECK_ZF, NECK_ZB = 0.0705, 1.5575, 1.5195, 1.5440
BAND_W = 16.0 * MM           # sheet's tile: 50 px at 0.328 mm
SHOULDER_Y = -0.034          # the shoulder seam's plane: HUM_F's highest line
TIP_X, TIP_Z = 0.142, 1.5255   # sheet: armhole seam 140 mm from the middle at the top, 149 at the underarm
UNDER = Vector((0.150, -0.028, 1.396))  # 13 mm under HUM_F's armpit (1.409) [mine]
HEM_F, HEM_S, HEM_B = 1.273, 1.246, 1.234  # sheet 1.294/1.265/1.253, moved down by the bust apex's difference (1.390 - 1.369)
HEM_SIDE_Y = 0.020           # where the side seam meets the hem: 36% of the depth (sheet 47%, its underarm 40%, hers 21%)
HEM_GAP = ((0, 14.0), (50, 12.0), (90, 9.0), (140, 9.0), (180, 9.0))  # degrees from the front: mm off her waist's hull
# sleeve hem, along the arm's axis from Shoulder_L: the tile's top length is 107 mm over the deltoid, the sheet's underside 50
S_TOP, S_BOT = 0.064, 0.080
SLEEVE_GAP = 6.0 * MM        # sheet's T-pose: 6-9 mm
BEAD = 2.8 * MM              # the overlocked edge's height: the tile's bright rim is 2.5-3 mm
WAVES = 20                   # the tile: 30-41 mm from wave to wave at the front, 5-8 mm from notch to lobe, the cloth above smooth
WAVE_OUT, WAVE_UP, E_OUT, E_UP = 2.6 * MM, 3.0 * MM, 12 * MM, 15 * MM   # half amplitudes, and how far above the edge they fade [mine]
# The user asked for a very, very slight outline of the nipples (2026-11-24): on the breast without them, a broad 1.0 mm lift
# and a 1.6 mm rise about 8 mm across. The real tips stand 4.8 mm out of it [measured], the cloth 7-8 mm.
NIP_LIFT, NIP_LIFT_S, NIP_DOME, NIP_S = 1.0 * MM, 12 * MM, float(OPT.get("nip", 1.6)) * MM, 4.6 * MM
ROUND = float(OPT.get("round", 12)) * MM
FAIR = int(OPT.get("fair", 20))   # smoothing passes on the fit body, whose edges are about 3 mm
FACING = 11 * MM

K = 0.6 if "--coarse" in ARGS else 1.0
NFN, NFS, NBN = round(30 * K), round(24 * K), round(26 * K)      # neckline front, shoulder, neckline back (columns)
JU, JF, JB = round(32 * K), round(34 * K), round(32 * K)         # side seam, front armhole, back armhole (rows)
NS, NR = round(16 * K), 6                                         # sleeve rows, neckband rows
NF, NB = NFN + NFS, NBN + NFS
RF, RB = JU + JF, JU + JB


def lerp(a, b, t):
    return a + (b - a) * t


# ================================================================================================ the smooth fit body
def grab_head():
    """Head B's neck (z < 1.63) as arrays; everything imported is removed again."""
    before = {c: set(getattr(bpy.data, c)) for c in ("objects", "meshes", "armatures", "materials", "images", "actions", "collections")}
    bpy.ops.import_scene.gltf(filepath=str(HEAD))
    new = [o for o in bpy.data.objects if o not in before["objects"]]
    ob = next(o for o in new if o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
    V, F = ml.world_mesh(ob)
    for c in ("objects", "meshes", "armatures", "materials", "images", "actions", "collections"):
        for x in [x for x in getattr(bpy.data, c) if x not in before[c]]:
            getattr(bpy.data, c).remove(x)
    return V, F


def tri_list(F):
    return [t for f in F for t in ([tuple(f)] if len(f) == 3 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)])]


body = bpy.data.objects[BODY]
Vb, Fb = ml.world_mesh(body)
Vh, Fh = grab_head()
print("OUT body", len(Vb), "head", len(Vh))
PB = np.array([v[:] for v in Vb] + [v[:] for v in Vh])
TB = np.array(tri_list(Fb) + [tuple(i + len(Vb) for i in f) for f in tri_list(Fh)])
c = PB[TB].mean(1)
keep = (c[:, 2] > 1.17) & (c[:, 2] < 1.615) & (np.abs(c[:, 0]) < 0.36)
TB = TB[keep]
# the real skin, for the checks (body and neck, as drawn)
SKIN = BVHTree.FromPolygons([Vector(p) for p in PB], [tuple(t) for t in TB.tolist()], all_triangles=True)
# weld the body's region splits and the head's border
key = {}
idx = np.zeros(len(PB), int)
cells = {}
order = []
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
    """Each triangle as a cubic PN patch, split n ways along each edge; vertices welded by their parametric place."""
    N = vnormals(P, T)
    verts, faces, seen = [], [], {}
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    na, nb, nc = N[T[:, 0]], N[T[:, 1]], N[T[:, 2]]

    def ed(p, q, m):
        return (2 * p + q - ((q - p) * m).sum(1, keepdims=True) * m) / 3
    b210, b120 = ed(A, B, na), ed(B, A, nb)
    b021, b012 = ed(B, C, nb), ed(C, B, nc)
    b102, b201 = ed(C, A, nc), ed(A, C, na)
    E = (b210 + b120 + b021 + b012 + b102 + b201) / 6
    b111 = E + (E - (A + B + C) / 3) / 2
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            u, v, w = i / n, j / n, k / n
            X = (A * u ** 3 + B * v ** 3 + C * w ** 3 + 3 * (b210 * u * u * v + b120 * u * v * v + b021 * v * v * w
                 + b012 * v * w * w + b102 * u * w * w + b201 * u * u * w) + 6 * b111 * u * v * w)
            seen[i, j] = len(verts) * 0 + len(seen)
            verts.append(X)
    m = len(verts)
    allv = np.stack(verts, 1).reshape(-1, 3)      # triangle t, slot s -> t * m + s
    tris = []
    for i in range(n):
        for j in range(n - i):
            tris.append((seen[i, j], seen[i + 1, j], seen[i, j + 1]))
            if i + j < n - 1:
                tris.append((seen[i + 1, j], seen[i + 1, j + 1], seen[i, j + 1]))
    tris = np.array(tris)
    allf = (np.arange(len(T))[:, None, None] * m + tris[None]).reshape(-1, 3)
    # (i,j) barycentrics weight A, B, C: check orientation against the source triangle
    fn = np.cross(allv[allf[:, 1]] - allv[allf[:, 0]], allv[allf[:, 2]] - allv[allf[:, 0]])
    ref = np.repeat(np.cross(B - A, C - A), len(tris), 0)
    flip = (fn * ref).sum(1) < 0
    allf[flip] = allf[flip][:, ::-1]
    r = np.round(allv / 2e-6).astype(np.int64)
    _, first, inv = np.unique(r, axis=0, return_index=True, return_inverse=True)
    return allv[first], inv.reshape(-1)[allf]


PF, TF = pn_subdivide(PB, TB, 4)
# nipples: the breast without them, plus a low dome (the cloth stays 1 mm clear of the real tip)
nip = []
N0 = vnormals(PB, TB)
e0 = np.unique(np.sort(np.concatenate([TB[:, [0, 1]], TB[:, [1, 2]], TB[:, [2, 0]]]), 1), axis=0)
for s in (1, -1):
    m = np.flatnonzero((PB[:, 0] * s > 0.04) & (PB[:, 0] * s < 0.14) & (PB[:, 2] > 1.34) & (PB[:, 2] < 1.43) & (PB[:, 1] > 0.10))
    best = (-1, None)
    for i in m:                                       # the vertex standing farthest out from the ring 8-14 mm round it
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
tip0 = []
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
    h = loc[sel, 2] * (1 - t) + cap * t
    tip0.append(-float(basis(np.zeros((1, 3))) @ co))
    PF[sel] += nrm * (h - loc[sel, 2])[:, None]
deg_b = np.zeros(len(PF))
border = np.zeros(len(PF), bool)
ec = np.sort(np.concatenate([TF[:, [0, 1]], TF[:, [1, 2]], TF[:, [2, 0]]]), 1)
u_, n_ = np.unique(ec, axis=0, return_counts=True)
border[u_[n_ == 1].ravel()] = True
zone = np.where(border, 0.0, 1.0)
PF = fair(PF, nb_e, FAIR, zone)
NF_ = vnormals(PF, TF)
# a tee rounds the bust: HUM_F's breast comes to a corner at the nipple (a straight slope above, a round below), the sheet's
# cloth doesn't. Each breast is blurred by ROUND, what that took off is added back blurred twice as wide (so it keeps its
# size and only the corner goes), and the bust is lifted by what its tip still lost, less 0.8 mm of the cloth's 4.
for c0 in nip:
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
    D = before_ - Pb
    PF = Pb + blur(D, 2 * ROUND, np.where(border, 0.0, 1.0))
    NF_ = vnormals(PF, TF)
    sunk = ((before_ - PF) * NF_).sum(1) * (rb < 0.07)
    PF += NF_ * (max(0.0, sunk.max() - 0.0008) * np.exp(-(rb / 0.062) ** 4))[:, None]
    print("OUT breast rounded: sank at most mm %.2f, stood out %.2f; lifted by the first less 0.8" % (sunk.max() * 1000, -sunk.min() * 1000))
NF_ = vnormals(PF, TF)
dd = ((PF - PF0) * NF_).sum(1) * 1000
print("OUT fairing moved the fit body mm p1 %.2f p99 %.2f (nipples apart)" % (np.percentile(dd, 1), np.percentile(dd, 99)))
for c0 in nip:
    r3 = np.linalg.norm(PF - c0, axis=1)
    k0 = int(np.argmin(r3))
    nrm = NF_[r3 < 0.012].mean(0)
    nrm /= np.linalg.norm(nrm)
    r = np.linalg.norm((PF - c0) - ((PF - c0) @ nrm)[:, None] * nrm, axis=1)
    lift = (NIP_LIFT * np.exp(-(r / NIP_LIFT_S) ** 2) + NIP_DOME * np.exp(-(r / NIP_S) ** 2)) * (r3 < 0.035)
    PF += NF_ * lift[:, None]
print("OUT nipples", [x.round(4) for x in nip], "tip above the smoothed breast mm", np.round(np.array(tip0) * 1000, 2))
FIT = BVHTree.FromPolygons([Vector(p) for p in PF], [tuple(t) for t in TF.tolist()], all_triangles=True)
print("OUT fit body", len(PF), "verts", len(TF), "tris")


def near(p):
    q, n, _, d = FIT.find_nearest(p)
    return q, n, (p - q).dot(n)


def cast(a, d, maxd=0.5):
    q, n, _, _ = FIT.ray_cast(a, d.normalized(), maxd)
    return (q, n) if q is not None else (None, None)


# ================================================================================================ fixed curves
def neck_ring():
    """Dense neckline from the centre front (0) round the left to the centre back (180): the band's top edge. Front and
    back are half ellipses in x and z; y is where the point is OFF_BAND off the skin, coming from the front or the back
    (the nearest point of the shoulder's ridge, where it never comes that near)."""
    out = []
    for k in range(181):
        front = k <= 90
        psi = math.radians(k if front else 180 - k)
        x, z = NECK_X * math.sin(psi), NECK_ZS - (NECK_ZS - (NECK_ZF if front else NECK_ZB)) * math.cos(psi)
        ys = np.arange(0.10, -0.034, -0.0005) if front else np.arange(-0.15, -0.030, 0.0005)
        best = (1e9, None)
        for y in ys:
            d = near(Vector((x, y, z)))[2]
            if d < best[0]:
                best = (d, y)
            if d < OFF_BAND:
                break
        out.append(Vector((x, best[1], z)))
    return out


def smooth_ring(R, n):
    """Smooths a half ring (mirror conditions at both ends)."""
    R = np.array([p[:] for p in R])
    for _ in range(n):
        ext = np.vstack([R[1] * [-1, 1, 1], R, R[-2] * [-1, 1, 1]])
        R = (ext[:-2] + 2 * ext[1:-1] + ext[2:]) / 4
    R[0, 0] = R[-1, 0] = 0
    return [Vector(p) for p in R]


def bridge_ring(R, n, zone):
    """The ring's front drawn taut over the notch between the collar bones: only its y moves, so the neckline keeps its
    curve from the front, and never nearer the skin."""
    R = [p.copy() for p in R]
    Y0 = [p.y for p in R]
    for _ in range(n):
        ext = [R[1].y] + [p.y for p in R]
        for k in range(zone):
            R[k].y = max(Y0[k], (ext[k] + ext[k + 2]) / 2 * 0.6 + R[k].y * 0.4)
    return R


ring_top = bridge_ring(smooth_ring(neck_ring(), 25), 250, 46)
ring_top = [near(p)[0] + near(p)[1] * max(OFF_BAND, near(p)[2]) for p in ring_top]
ring_top = smooth_ring(ring_top, 6)
ring_seam = []
for k, p in enumerate(ring_top):
    a_, b_ = ring_top[max(k - 1, 0)], ring_top[min(k + 1, 180)]
    tg = (b_ - a_).normalized()
    q = p.copy()
    for _ in range(32):
        c0, n, _ = near(q)
        s = tg.cross(n)
        s = (s if s.z < 0 else -s).normalized()       # square to the neckline, down the slope
        q = q + s * (BAND_W / 32)
        c0, n, dd = near(q)
        q = c0 + n * max(OFF, dd)
    ring_seam.append(q)
ring_seam = bridge_ring(smooth_ring(ring_seam, 40), 250, 40)


def cum(R):
    return np.concatenate([[0], np.cumsum([(R[i + 1] - R[i]).length for i in range(len(R) - 1)])])


def at_k(R, k):
    i = min(int(k), len(R) - 2)
    return R[i].lerp(R[i + 1], k - i)


S_ = cum(ring_seam)
ks = next(k for k in range(1, 181) if ring_seam[k].y < SHOULDER_Y)
ks = ks - 1 + (ring_seam[ks - 1].y - SHOULDER_Y) / (ring_seam[ks - 1].y - ring_seam[ks].y)
s_sh = float(np.interp(ks, range(181), S_))
kf = [float(np.interp(s, S_, range(181))) for s in np.linspace(0, s_sh, NFN + 1)]
kb = [float(np.interp(s, S_, range(181))) for s in np.linspace(S_[-1], s_sh, NBN + 1)]
NECKPT = at_k(ring_seam, ks)
print("OUT neck: front edge", ring_top[0].to_tuple(4), "seam", ring_seam[0].to_tuple(4), "| side", at_k(ring_top, ks).to_tuple(4), NECKPT.to_tuple(4),
      "| back", ring_top[-1].to_tuple(4), ring_seam[-1].to_tuple(4), "| half length mm", round(cum(ring_top)[-1] * 1000), round(S_[-1] * 1000))

q, n = cast(Vector((TIP_X, SHOULDER_Y, 1.47)), Vector((0, 0, 1)))
TIP = q + n * OFF
TIP = Vector((TIP_X, SHOULDER_Y, TIP.z))
PLANE = lambda z: TIP_X + (TIP.z - z) / (TIP.z - UNDER.z) * (UNDER.x - TIP_X)   # noqa: E731
SIDE_Y = lambda z: UNDER.y + (UNDER.z - z) / (UNDER.z - HEM_S) * (HEM_SIDE_Y - UNDER.y)   # noqa: E731
print("OUT shoulder tip", TIP.to_tuple(4))
shoulder = []
for t in np.linspace(0, 1, 60):
    p = NECKPT.lerp(TIP, t)
    q, n = cast(Vector((p.x, p.y, 1.45)), Vector((0, 0, 1)))
    shoulder.append(Vector((p.x, p.y, max(q.z + OFF, p.z - 0.001))))
shoulder[0], shoulder[-1] = NECKPT, TIP
shoulder = ml.resample(shoulder, NFS)


def armhole(front):
    """TIP -> UNDER on the armhole's plane, dense."""
    C = Vector((PLANE(1.465), -0.030, 1.465))
    out = [TIP.copy()]
    for a in np.linspace(8, 150, 72):
        r = math.radians(a)
        d = Vector((0, (1 if front else -1) * math.sin(r), math.cos(r)))
        d.x = -d.z * (UNDER.x - TIP_X) / (TIP.z - UNDER.z)
        q, n = cast(C, d)
        p = q + d.normalized() * OFF * 1.1
        w = ml.smoothstep(105, 150, a)
        line = C + d * ((UNDER.z - C.z) / d.z) if d.z < -0.2 else p
        if line.z < p.z - 1e-4 and w > 0:
            p = p.lerp(Vector((line.x, np.clip(p.y, -0.085, 0.03), UNDER.z + 0.006)), w * 0.5)
        out.append(Vector((PLANE(p.z), p.y, p.z)))
    out.append(UNDER.copy())
    return out


def smooth_open(R, n):
    R = np.array([p[:] for p in R])
    for _ in range(n):
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    return [Vector(p) for p in R]


ah_f = ml.resample(smooth_open(armhole(True), 40), JF)[::-1]    # UNDER -> TIP
ah_b = ml.resample(smooth_open(armhole(False), 40), JB)[::-1]
print("OUT armhole lengths mm front %.0f back %.0f" % (cum(ah_f)[-1] * 1000, cum(ah_b)[-1] * 1000))

# hem: her waist's hull at each height, plus the gap
BS = ml.BodySections(body)
hem_gap = ml.pchip(HEM_GAP)
hem_z = ml.pchip(((0, HEM_F), (25, HEM_F - 0.004), (90, HEM_S), (150, HEM_B + 0.001), (180, HEM_B)))
AX = Vector((0, 0.042, 0))


def hem_at(deg):
    z = hem_z(deg)
    r = 0.0
    th = math.radians(deg)
    d = Vector((math.sin(th), math.cos(th)))
    hull = HULLS[min(HULLS, key=lambda k: abs(k - z))]
    h = ml.ray_poly(Vector((0, AX.y)), d, hull)
    if not isinstance(h, (int, float)):
        h = (Vector(h[:2]) - Vector((0, AX.y))).length
    r = h + hem_gap(deg) * MM
    return Vector((d.x * r, AX.y + d.y * r, z))


HULLS = {z: BS.hull(z, 0.15) for z in np.arange(1.228, 1.280, 0.001)}
hem = smooth_ring([hem_at(k) for k in range(181)], 60)
Sh = cum(hem)
k_side = next(k for k in range(1, 181) if hem[k].y < HEM_SIDE_Y)
k_side = k_side - 1 + (hem[k_side - 1].y - HEM_SIDE_Y) / (hem[k_side - 1].y - hem[k_side].y)
s_side = float(np.interp(k_side, range(181), Sh))
hem_f = [at_k(hem, float(np.interp(s, Sh, range(181)))) for s in np.linspace(0, s_side, NF + 1)]
hem_b = [at_k(hem, float(np.interp(s, Sh, range(181)))) for s in np.linspace(Sh[-1], s_side, NB + 1)]
HEMPT = hem_f[-1]
HEM_HALF = Sh[-1]
print("OUT hem half length mm %.0f, front %.0f; front %s side %s back %s" % (HEM_HALF * 1000, s_side * 1000, hem[0].to_tuple(4), HEMPT.to_tuple(4), hem[-1].to_tuple(4)))

# sleeve hem ring, from the underarm round the front to the top and back
SH, EL = Vector((0.152, -0.0326, 1.4763)), Vector((0.3783, -0.049, 1.325))
ARM = (EL - SH).normalized()
UP = (Vector((0, 0, 1)) - ARM * ARM.z).normalized()
FR = UP.cross(ARM)
if FR.y < 0:
    FR = -FR


def sleeve_raw(phi):
    """phi degrees from the top of the arm toward the front (negative: the back)."""
    s = lerp(S_BOT, S_TOP, 0.5 + 0.5 * math.cos(math.radians(phi)))
    cen = SH + ARM * s
    d = UP * math.cos(math.radians(phi)) + FR * math.sin(math.radians(phi))
    q, n = cast(cen, d, 0.2)
    return cen, d, (q - cen).length + SLEEVE_GAP


phis = np.arange(0, 360, 3.0)
rad = np.array([sleeve_raw(p)[2] for p in phis])
ft = np.fft.rfft(rad)
ft[5:] = 0
rad_s = np.fft.irfft(ft, len(rad))
rad_s += max(0.0, (rad - SLEEVE_GAP + 4.5 * MM - rad_s).max())


def sleeve_pt(phi):
    cen, d, _ = sleeve_raw(phi)
    return cen + d * float(np.interp(phi % 360, np.append(phis, 360), np.append(rad_s, rad_s[0])))


ring_fr = ml.resample([sleeve_pt(p) for p in np.linspace(180, 0, 91)], JF)    # bottom -> front -> top
ring_bk = ml.resample([sleeve_pt(p) for p in np.linspace(-180, 0, 91)], JB)   # bottom -> back -> top
slv = ring_fr + ring_bk[::-1][1:]                                             # ... -> bottom again
print("OUT sleeve hem round mm %.0f, arm gap %.1f..%.1f" % (sum((slv[i + 1] - slv[i]).length for i in range(len(slv) - 1)) * 1000,
                                                            (rad_s - rad + SLEEVE_GAP).min() * 1000, (rad_s - rad + SLEEVE_GAP).max() * 1000))

# ================================================================================================ the half shell's vertices
V, FIXED, KIND = [], [], []      # KIND: 0 free, 1 x = 0, 2 armhole plane, 3 side plane, 4 shoulder plane


def new(p, kind=0, fixed=False):
    V.append(Vector(p))
    FIXED.append(fixed)
    KIND.append(kind)
    return len(V) - 1


def inner(x, z):
    return Vector((0.35 * x, -0.005, min(z, 1.43)))


def out_from(p):
    a = inner(p.x, p.z)
    q, n = cast(a, p - a)
    return q + n * OFF if q is not None else p


hem_F = [new(p, 1 if i == 0 else 3 if i == NF else 0, True) for i, p in enumerate(hem_f)]
hem_B = [new(p, 1 if i == 0 else 3 if i == NB else 0, True) if i < NB else hem_F[-1] for i, p in enumerate(hem_b)]
side = [hem_F[-1]] + [new(HEMPT.lerp(UNDER, j / JU), 3) for j in range(1, JU)] + [new(UNDER, 2, True)]
AF = [side[-1]] + [new(p, 2) for p in ah_f[1:-1]] + [new(TIP, 4, True)]
AB = [side[-1]] + [new(p, 2) for p in ah_b[1:-1]] + [AF[-1]]
neck_F = [new(at_k(ring_seam, k), 1 if i == 0 else 4 if i == NFN else 0, True) for i, k in enumerate(kf)]
neck_B = [new(at_k(ring_seam, k), 1 if i == 0 else 0, True) if i < NBN else neck_F[-1] for i, k in enumerate(kb)]
sh = [neck_F[-1]] + [new(p, 4) for p in shoulder[1:-1]] + [AF[-1]]


def panel(hemrow, right, neckrow, n_cols, n_rows, front):
    """Vertex grid [row][col] of a panel, its inside new."""
    top = neckrow + sh[1:]
    z0, z1 = V[hemrow[0]], V[neckrow[0]]
    left = [hemrow[0]]
    for j in range(1, n_rows):
        p = z0.lerp(z1, j / n_rows)
        a = Vector((0, -0.005, min(p.z, 1.43)))
        d = Vector((0, 1 if front else -1, max(0.0, p.z - 1.43) * 6))
        q, n = cast(a, d)
        left.append(new(Vector((0, q.y + n.y * OFF, p.z)) if q else p, 1))
    left.append(neckrow[0])
    G = ml.coons([V[i][:] for i in hemrow], [V[i][:] for i in top], [V[i][:] for i in left], [V[i][:] for i in right])
    grid = [list(hemrow)]
    for j in range(1, n_rows):
        row = [left[j]]
        for i in range(1, n_cols):
            row.append(new(out_from(Vector(G[j, i]))))
        row.append(right[j])
        grid.append(row)
    grid.append(list(top))
    return grid


GF = panel(hem_F, side + AF[1:], neck_F, NF, RF, True)
GB = panel(hem_B, side + AB[1:], neck_B, NB, RB, False)
arm_ring = AF + AB[::-1][1:]                                    # UNDER -> front -> TIP -> back -> UNDER
NA = len(arm_ring) - 1
assert NA == JF + JB == len(slv) - 1
GS = [arm_ring]
for r in range(1, NS + 1):
    t = r / NS
    row = []
    for c_ in range(NA):
        a, b = V[arm_ring[c_]], slv[c_]
        row.append(new(a.lerp(b, t), 0, r == NS))
    GS.append(row + [row[0]])
# neckband: columns centre front -> neck point -> centre back
bc = neck_F + neck_B[::-1][1:]
kk = kf + kb[::-1][1:]
GN = [bc]
for r in range(1, NR + 1):
    t = r / NR
    GN.append([new(V[bc[i]].lerp(at_k(ring_top, kk[i]), t), 1 if i in (0, len(bc) - 1) else 0, r == NR) for i in range(len(bc))])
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
    q, n, _ = near(Vector(p))
    return np.array(n[:])


grid_quads(GF, TAGS["front"], from_body)
grid_quads(GB, TAGS["back"], from_body)
grid_quads(GS, TAGS["sleeve"], lambda p: np.array((Vector(p) - SH - ARM * (Vector(p) - SH).dot(ARM))[:]))
grid_quads(GN, TAGS["band"], from_body)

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
# a mid-line vertex sees its neighbour off the line twice (the mirrored one), its line neighbours once
w_ab = np.ones(len(E))
w_ba = np.ones(len(E))
w_ab[mid[E[:, 0]] & ~mid[E[:, 1]]] = 2      # weight of E1 in E0's mean
w_ba[mid[E[:, 1]] & ~mid[E[:, 0]]] = 2
NIPV = np.array([nip[0]])


def weights(P):
    """Edge weights: 1, up to DENSE near the nipple, which draws the grid's lines together there."""
    m_ = (P[E[:, 0]] + P[E[:, 1]]) / 2
    r = np.linalg.norm(m_ - NIPV[0], axis=1)
    g = 1 + (DENSE - 1) * np.exp(-(r / 0.026) ** 2)
    return w_ab * g, w_ba * g


def local_h(P):
    el_ = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    h, c_ = np.zeros(n_v), np.zeros(n_v)
    for a in (0, 1):
        np.add.at(h, E[:, a], el_)
        np.add.at(c_, E[:, a], 1)
    return h / c_


DENSE = float(OPT.get("dense", 2.6))
W_STEP = 0.8
hloc = local_h(P)
is_band = np.zeros(n_v, bool)
is_band[[i for r in GN[1:] for i in r]] = True
is_sleeve = np.zeros(n_v, bool)
is_sleeve[[i for r in GS[1:] for i in r]] = True


def fields(P):
    off = np.full(n_v, OFF)
    off[is_band] = OFF_BAND + 0.4 * MM
    L = np.full(n_v, BRIDGE)
    under = ml.smoothstep(1.375, 1.335, P[:, 2]) if False else np.clip((1.372 - P[:, 2]) / 0.045, 0, 1)
    under = under * under * (3 - 2 * under)
    L[~is_sleeve] = (BRIDGE + (BRIDGE_HANG - BRIDGE) * under)[~is_sleeve]
    L[is_sleeve] = 60 * MM
    L[is_band] = 25 * MM
    kap = W_STEP / 4 * (hloc / L) ** 2
    return off, kap


move = ~FIX
for it in range(ITERS):
    if it % 25 == 0:
        wa, wb = weights(P)
        deg = np.zeros(n_v)
        np.add.at(deg, E[:, 0], wa)
        np.add.at(deg, E[:, 1], wb)
        hloc = local_h(P)
    S = np.zeros_like(P)
    np.add.at(S, E[:, 0], P[E[:, 1]] * wa[:, None])
    np.add.at(S, E[:, 1], P[E[:, 0]] * wb[:, None])
    avg = S / deg[:, None]
    avg[mid, 0] = 0
    off, kap = fields(P)
    Q = P.copy()
    Q[move] += W_STEP * (avg[move] - P[move])
    for i in np.flatnonzero(move):
        p = Vector(Q[i])
        q, n, _, _ = FIT.find_nearest(p)
        d = (p - q).dot(n)
        if d < off[i]:
            Q[i] += np.array(n[:]) * (off[i] - d)
        else:
            Q[i] += (np.array((q + n * off[i])[:]) - Q[i]) * kap[i]
    k = KIND_
    Q[k == 1, 0] = 0
    a = (k == 2) & move
    Q[a, 0] = PLANE(Q[a, 2])
    a = (k == 3) & move
    Q[a, 1] = SIDE_Y(Q[a, 2])
    a = (k == 4) & move
    Q[a, 1] = SHOULDER_Y
    step = np.linalg.norm(Q - P, axis=1).max()
    P = Q
    if it % 100 == 99 or it == ITERS - 1:
        print("OUT relax", it + 1, "largest step mm %.4f" % (step * 1000))

# ================================================================================================ checks of the bare shell
d_fit = np.array([near(Vector(p))[2] for p in P]) * 1000
for name, ids in (("front", [i for r in GF for i in r]), ("back", [i for r in GB for i in r]), ("sleeve", [i for r in GS[1:] for i in r]),
                  ("band", [i for r in GN[1:] for i in r])):
    d = d_fit[sorted(set(ids))]
    print("OUT off the fit body mm %-6s min %.2f median %.2f p90 %.2f max %.2f" % (name, d.min(), np.median(d), np.percentile(d, 90), d.max()))
VF = BVHTree.FromPolygons([Vector(p) for p in P], quads)
for z in (1.42, 1.40, 1.38, 1.36, 1.34, 1.32, 1.30):
    row = [VF.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)), 0.5)[0] for x in np.arange(0.0005, 0.12, 0.004)]
    ys = [q.y * 1000 if q else -999 for q in row]
    print("OUT cloth at z %.2f: middle y %.1f, farthest %.1f at x %.0f, valley %.1f mm" % (z, ys[0], max(ys), np.argmax(ys) * 4, max(ys) - ys[0]))
np.savez(ROOT / "temp/y2k/tee_half.npz", P=P, quads=np.array(quads), tags=np.array(qtag))

# ================================================================================================ edges and thickness (half)
VN = np.zeros_like(P)


def normals_of(P, quads, mirror_mid=True):
    N = np.zeros((len(P), 3))
    for f in quads:
        a, b, c_, d = (P[k] for k in f)
        n = np.cross(c_ - a, d - b)
        for k in f:
            N[k] += n
    if mirror_mid:
        N[np.abs(P[:, 0]) < 1e-9, 0] = 0
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


VN = normals_of(P, quads)
VL = [Vector(p) for p in P]
BAND_STEP, BAND_T, SLEEVE_T = 0.9 * MM, 1.5 * MM, 1.1 * MM


def add(p):
    VL.append(Vector(p))
    return len(VL) - 1


def replace_quads(tag):
    """Drops the grid's quads of a tag so a rebuilt version can be added."""
    keep_ = [i for i, t in enumerate(qtag) if t != tag]
    quads[:] = [quads[i] for i in keep_]
    qtag[:] = [qtag[i] for i in keep_]


def strip(rows, tag, out_sign_ref):
    """Quads between rows of vertex indices, oriented like out_sign_ref (a function of the face centre)."""
    fs = [(rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]) for j in range(len(rows) - 1) for i in range(len(rows[0]) - 1)]
    s = 0.0
    for f in fs:
        a, b, c_, d = (np.array(VL[k][:]) for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ np.array(out_sign_ref((a + b + c_ + d) / 4)))
    if s < 0:
        fs = [tuple(reversed(f)) for f in fs]
    quads.extend(fs)
    qtag.extend([tag] * len(fs))


# the neckband: a step up at its seam, a turned top, a facing inside
replace_quads(TAGS["band"])
cols = len(bc)
prof = ((0.045, 0.55), (0.10, 0.95), (0.28, 1.0), (0.46, 1.0), (0.64, 1.0), (0.82, 1.0), (0.93, 0.95), (0.985, 0.72))
bands = [list(bc)]
raw = [[Vector(P[GN[r][i]]) for r in range(NR + 1)] for i in range(cols)]
rawn = [[Vector(VN[GN[r][i]]) for r in range(NR + 1)] for i in range(cols)]


def col_at_t(i, t):
    x = t * NR
    r = min(int(x), NR - 1)
    return raw[i][r].lerp(raw[i][r + 1], x - r), rawn[i][r].lerp(rawn[i][r + 1], x - r).normalized()


for t, o in prof:
    row = []
    for i in range(cols):
        p, n = col_at_t(i, t)
        q = p + n * BAND_STEP * o
        if i in (0, cols - 1):
            q.x = 0
        row.append(add(q))
    bands.append(row)
inner_rows = []
for t, o in ((1.0, 0.15), (0.985, -0.35), (0.90, -0.62), (0.70, -0.66), (0.45, -0.66)):
    row = []
    for i in range(cols):
        p, n = col_at_t(i, t)
        q = p + n * BAND_STEP * o
        if i in (0, cols - 1):
            q.x = 0
        row.append(add(q))
    inner_rows.append(row)
strip(bands + inner_rows[:1], TAGS["band"], from_body)
k_in = len(quads)
strip([inner_rows[0]] + inner_rows[1:], TAGS["band_in"], lambda p: -from_body(p))

# the sleeve's hem: turned, with a facing 11 mm deep
n_s = VN
row_e = GS[-1]
al = [(Vector(P[GS[-1][c_]]) - Vector(P[GS[-2][c_]])).normalized() for c_ in range(NA)]
rows = [list(row_e)]
for d_al, d_n in ((0.40 * MM, -0.35 * MM), (0.40 * MM, -0.85 * MM), (0.0, -SLEEVE_T)):
    r_ = [add(Vector(P[row_e[c_]]) + al[c_] * d_al + Vector(n_s[row_e[c_]]) * d_n) for c_ in range(NA)]
    rows.append(r_ + [r_[0]])


def sleeve_back(c_, dist):
    """The sleeve's surface dist above its edge along column c_."""
    left = dist
    for r in range(NS, 0, -1):
        a, b = Vector(P[GS[r][c_]]), Vector(P[GS[r - 1][c_]])
        L = (b - a).length
        if left <= L:
            t = left / L
            return a.lerp(b, t), Vector(VN[GS[r][c_]]).lerp(Vector(VN[GS[r - 1][c_]]), t).normalized()
        left -= L
    return Vector(P[GS[0][c_]]), Vector(VN[GS[0][c_]])


for dist in (FACING * 0.33, FACING * 0.67, FACING):
    r_ = []
    for c_ in range(NA):
        p, n = sleeve_back(c_, dist)
        r_.append(add(p - n * SLEEVE_T))
    rows.append(r_ + [r_[0]])
sl_axis = lambda p: -np.array((Vector(p) - SH - ARM * (Vector(p) - SH).dot(ARM))[:])   # noqa: E731
strip(rows, TAGS["sleeve_in"], sl_axis)

# ================================================================================================ whole shell, hem waves, bead
half_n = len(VL)
X = np.array([v[:] for v in VL])
onmid = np.abs(X[:, 0]) < 1e-9
mirror = np.arange(half_n)
extra = np.flatnonzero(~onmid)
mirror[extra] = half_n + np.arange(len(extra))
XX = np.vstack([X, X[extra] * [-1, 1, 1]])
left_faces, left_tags = list(quads), list(qtag)

# hem loop: centre front -> left side -> centre back -> right side (M columns)
loop_cols = [(GF, i) for i in range(NF + 1)] + [(GB, i) for i in range(NB - 1, -1, -1)]
M2 = NF + NB
M = 2 * M2


def loop_row(j):
    h = [g[j][i] for g, i in loop_cols]
    return h + [int(mirror[h[M2 - k]]) for k in range(1, M2)]


hem_idx = loop_row(0)
H = XX[hem_idx]
t_arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([H, H[:1]]), axis=0), axis=1))])
LT = t_arc[-1]
t_arc = t_arc[:-1]
x_ = 2 * np.pi * t_arc / LT
phase = WAVES * x_ + 1.05 * np.sin(2 * x_ + 0.8) + 0.75 * np.sin(5 * x_ + 2.1) + 0.55 * np.sin(7 * x_ + 4.0) + 0.4 * np.sin(11 * x_ + 0.3)
amp = np.clip(0.82 + 0.16 * np.sin(3 * x_ + 0.7) + 0.22 * np.sin(8 * x_ + 2.0) + 0.16 * np.sin(13 * x_ + 5.1), 0.4, 1.3)
O = WAVE_OUT * amp * np.sin(phase)
U = WAVE_UP * amp * (np.cos(phase - 0.6) + 0.10 * np.cos(2 * phase + 1.2))
gaps = np.diff(np.flatnonzero((np.sin(phase[:-1]) < 0) & (np.sin(phase[1:]) >= 0)))
print("OUT hem round mm %.0f, waves %d, pitch mm min %.0f median %.0f max %.0f" % (
    LT * 1000, len(gaps) + 1, *(np.percentile(gaps, q) * LT / M * 1000 for q in (0, 50, 100))))
# the outward normal and the way down at each hem column, from the unwaved shell
full_faces = left_faces + [tuple(reversed([int(mirror[k]) for k in f])) for f in left_faces]
NV = np.zeros_like(XX)
for f in full_faces:
    a, b, c_, d = (XX[k] for k in f)
    n = np.cross(c_ - a, d - b)
    for k in f:
        NV[k] += n
NV /= np.maximum(np.linalg.norm(NV, axis=1, keepdims=True), 1e-12)
rows_up = [loop_row(j) for j in range(0, 14)]
up1 = XX[rows_up[1]] - XX[rows_up[0]]
up1 /= np.linalg.norm(up1, axis=1, keepdims=True)
nout = NV[rows_up[1]]
nout = nout - (nout * up1).sum(1, keepdims=True) * up1
nout /= np.linalg.norm(nout, axis=1, keepdims=True)
base = XX.copy()
dist = np.zeros(M)
for j, row in enumerate(rows_up):
    if j:
        dist = dist + np.linalg.norm(base[row] - base[rows_up[j - 1]], axis=1)
    f = np.clip(1 - dist / E_OUT, 0, 1) ** 1.7
    f2 = np.clip(1 - dist / E_UP, 0, 1) ** 1.7
    XX[row] = base[row] + nout * (O * f)[:, None] + up1 * (U * f2)[:, None]
# the bead: a closed roll on the edge
e = XX[hem_idx]
tang = np.roll(e, -1, 0) - np.roll(e, 1, 0)
tang /= np.linalg.norm(tang, axis=1, keepdims=True)
down = e - XX[rows_up[1]]
down -= (down * tang).sum(1, keepdims=True) * tang
down /= np.linalg.norm(down, axis=1, keepdims=True)
bn = np.cross(tang, down)
if (bn * nout).sum() < 0:
    bn = -bn
BEAD_P = ((0.25, 0.50), (0.85, 0.95), (1.55, 1.00), (2.15, 0.62), (2.4, 0.0), (2.15, -0.62), (1.55, -0.95), (0.85, -0.90), (0.25, -0.55))
B0 = len(XX)
bead = [hem_idx]
pts = [XX]
for r, (dn, o) in enumerate(BEAD_P):
    pts.append(e + down * dn * MM * BEAD / (2.4 * MM) + bn * o * 1.15 * MM)
    bead.append([B0 + r * M + c_ for c_ in range(M)])
XX = np.vstack(pts)
bl, bt = [], []
for r in range(len(bead) - 1):
    for c_ in range(M2):
        bl.append((bead[r][c_], bead[r][(c_ + 1) % M], bead[r + 1][(c_ + 1) % M], bead[r + 1][c_]))
        bt.append(TAGS["bead"])
s = 0.0
for f in bl[:M2]:
    a, b, c_, d = (XX[k] for k in f)
    s += np.cross(c_ - a, d - b) @ nout[bead[1].index(f[2]) if f[2] in bead[1] else 0]
if s < 0:
    bl = [tuple(reversed(f)) for f in bl]
col_of = {}
for r in range(len(bead)):
    for c_, i in enumerate(bead[r]):
        col_of[i] = (r, c_)


def mir(i):
    if i in col_of and i >= B0:
        r, c_ = col_of[i]
        return bead[r][(M - c_) % M]
    return int(mirror[i]) if i < half_n else None


lf = left_faces + bl
lt = left_tags + bt
rf = [tuple(reversed([mir(k) for k in f])) for f in lf]
allf = lf + rf
used = np.unique(np.array(allf))                # the first neckband's grid was replaced: its vertices have no faces
to = np.full(len(XX), -1)
to[used] = np.arange(len(used))
XX_all, XX = XX, XX[used]
allf = [tuple(int(to[k]) for k in f) for f in allf]
part = ml.Part()
part.add([Vector(p) for p in XX], allf, lt + lt)
obj, tris = ml.make_object("Y2K_Tee", part, COLL, MAT, tag_attr=ATTR)
print("OUT tee: verts", len(part.verts), "tris", tris, {k: sum(1 for t in part.tags if t == v) for k, v in TAGS.items()})

# ================================================================================================ gate
me = {"Y2K_Tee": ml.world_mesh(obj, triangles=True)}
others = {o.name: ml.world_mesh(o, triangles=True) for c_ in ("Y2K_JeansItem", "Y2K_Sneakers") for o in bpy.data.collections[c_].objects}
own, between = ml.crossings(dict(me, **others), against=["Y2K_Tee"])
print("OUT self crossings", own["Y2K_Tee"], "with the jeans item", {k: v for k, v in between.items()})
t_tee = BVHTree.FromPolygons(me["Y2K_Tee"][0], me["Y2K_Tee"][1], all_triangles=True)
print("OUT crossing the body", len(t_tee.overlap(SKIN)))
if own["Y2K_Tee"]:
    TV, TT = me["Y2K_Tee"]
    sets = ml.keyed(TV, TT)
    shown = 0
    for a, b in t_tee.overlap(t_tee):
        if a < b and not (sets[a] & sets[b]):
            print("OUT   at", [round(x, 4) for x in sum((TV[k] for k in TT[a]), Vector()) / 3])
            shown += 1
            if shown > 12:
                break
so = ml.skin_offsets(me["Y2K_Tee"][0], SKIN)
tagv = np.zeros(len(part.verts), int)
for f, t in zip(part.faces, part.tags):
    for k in f:
        tagv[k] = t
for name, t in TAGS.items():
    d = so[tagv == t]
    print("OUT off the skin mm %-9s min %.2f p1 %.2f median %.2f p99 %.2f max %.2f" % (name, d.min(), np.percentile(d, 1), np.median(d), np.percentile(d, 99), d.max()))
# the skin's nearest approach: over the triangles, not only the vertices
cent = []
for f in me["Y2K_Tee"][1]:
    a, b, c_ = (me["Y2K_Tee"][0][k] for k in f)
    cent += [(a + b + c_) / 3, (a + b) / 2, (b + c_) / 2, (c_ + a) / 2]
d = ml.skin_offsets(cent, SKIN)
i = int(np.argmin(d))
print("OUT least clearance over faces mm %.2f at" % d[i], [round(x, 4) for x in cent[i]])
# quad shape
Pn = XX_all
el = np.array([np.linalg.norm(Pn[a] - Pn[b]) for a, b in E]) * 1000
k_ = int(np.argmax(el))
print("OUT longest edge at", Pn[E[k_, 0]].round(4), Pn[E[k_, 1]].round(4))
print("OUT edge mm p1 %.2f median %.2f p99 %.2f max %.2f" % (np.percentile(el, 1), np.median(el), np.percentile(el, 99), el.max()))
REPORT.write_text(json.dumps(dict(tris=tris, crossings_self=own["Y2K_Tee"], crossings_body=len(t_tee.overlap(SKIN)),
                                  least_clearance_mm=round(float(d[i]), 2)), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
