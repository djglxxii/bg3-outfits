"""Fitted tops (stage 3): the smooth fit body a close top relaxes over, and the membrane it relaxes as. Blender only.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import toplib as tl

references/modelling.md, "A fitted top that bridges", has the method; close-fitting.md §2 has the bust. Moved here from
tools/create_y2k_tee.py (the approved tee), which tools/create_sock_hop_top.py had copied; both call this now and give
the same meshes as before (2026-11-28).

- `FitBody`: the body's torso (and optionally head B's neck) welded across its region splits, split into cubic PN patches,
  its facets faired away (Taubin), the nipples taken out (a cubic cap), each breast's corner rounded, optionally pushed
  back out of the real skin and given a faint nipple outline. `FIT` is a BVH over it; `SKIN` over the real skin.
- `relax`: the shell as a membrane. Each free vertex moves toward its neighbours' weighted mean, never nearer the fit body
  than its offset, and is pulled toward the offset by kappa = step / 4 x (edge / L)^2, where L is the length it
  bridges before it sinks in (30 mm follows the body, 75 spans a tee's cleavage, 90 hangs straight).
- Ring and grid helpers the tops share (`smooth_ring`, `cum`, `at_s`, `oriented`).
"""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import meshlib as ml

MM = ml.MM
HEAD_B = "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"


# ------------------------------------------------------------------------------------------------ meshes as arrays
def tri_list(F):
    return [t for f in F for t in ([tuple(f)] if len(f) == 3 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)])]


def grab_head(path):
    """Head B's mesh (no LODs) as world vertices and faces; everything the import brought in is removed again."""
    kinds = ("objects", "meshes", "armatures", "materials", "images", "actions", "collections")
    before = {c: set(getattr(bpy.data, c)) for c in kinds}
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before["objects"]]
    ob = next(o for o in new if o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
    V, F = ml.world_mesh(ob)
    for c in kinds:
        for x in [x for x in getattr(bpy.data, c) if x not in before[c]]:
            getattr(bpy.data, c).remove(x)
    return V, F


def weld(P, T, tol=4e-4):
    """T with vertices closer than tol merged (the body's region splits, the head's border); degenerate triangles dropped."""
    idx = np.zeros(len(P), int)
    cells = {}
    for i in np.unique(T):
        q = tuple(np.round(P[i] / tol).astype(int))
        hit = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for k in cells.get((q[0] + dx, q[1] + dy, q[2] + dz), ()):
                        if np.linalg.norm(P[k] - P[i]) < tol:
                            hit = k
        if hit is None:
            cells.setdefault(q, []).append(i)
            hit = i
        idx[i] = hit
    T = idx[T]
    return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]


def vnormals(P, T):
    """Angle-weighted vertex normals."""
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
    allv = np.stack(verts, 1).reshape(-1, 3)      # triangle t, slot s -> t * m + s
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


def edges_of(T):
    return np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)


def border_of(P, T):
    """True on vertices of edges with one triangle."""
    border = np.zeros(len(P), bool)
    ec = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u_, n_ = np.unique(ec, axis=0, return_counts=True)
    border[u_[n_ == 1].ravel()] = True
    return border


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


# ------------------------------------------------------------------------------------------------ the bust
def find_nipples(P, T):
    """HUM_F's nipples, left (+x) first: on each breast, the vertex standing farthest out of the ring 8-14 mm round it
    (close-fitting.md §2; the forward-most point isn't the nipple)."""
    nip = []
    N0 = vnormals(P, T)
    for s in (1, -1):
        m = np.flatnonzero((P[:, 0] * s > 0.04) & (P[:, 0] * s < 0.14) & (P[:, 2] > 1.34) & (P[:, 2] < 1.43) & (P[:, 1] > 0.10))
        best = (-1, None)
        for i in m:
            r = np.linalg.norm(P[m] - P[i], axis=1)
            ring = m[(r > 0.008) & (r < 0.014)]
            if len(ring) > 5:
                h = (P[i] - P[ring].mean(0)) @ N0[ring].mean(0)
                if h > best[0]:
                    best = (h, i)
        nip.append(P[best[1]].copy())
    return nip


def flatten_nipples(PF, TF, nip):
    """Replaces each nipple by a cubic cap fitted to the breast 11-24 mm round it (in place); returns how far each tip stood
    out of the cap (m)."""
    tips = []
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
        tips.append(-float(basis(np.zeros((1, 3))) @ co))
        PF[sel] += nrm * ((loc[sel, 2] * (1 - t) + cap * t) - loc[sel, 2])[:, None]
    return tips


def round_bust(PF, TF, e, nip, round_, border):
    """The breast's corner at the nipple rounded (close-fitting.md §2): each breast blurred by round_, what that took off
    added back blurred twice as wide, the bust lifted by what its tip still lost, less 0.8 mm. Returns PF and, per breast,
    (sank at most, stood out at most) in m."""
    out = []
    for c0 in nip:
        cb = c0 + np.array([-0.010 * np.sign(c0[0]), -0.015, -0.012])
        rb = np.linalg.norm(PF - cb, axis=1)
        z_ = np.exp(-(rb / 0.056) ** 4)
        z_[border] = 0
        act = rb < 0.10
        ea = e[act[e[:, 0]] & act[e[:, 1]]]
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
        Pb = blur(PF, round_, z_)
        PF = Pb + blur(before_ - Pb, 2 * round_, np.where(border, 0.0, 1.0))
        NF_ = vnormals(PF, TF)
        sunk = ((before_ - PF) * NF_).sum(1) * (rb < 0.07)
        PF += NF_ * (max(0.0, sunk.max() - 0.0008) * np.exp(-(rb / 0.062) ** 4))[:, None]
        out.append((float(sunk.max()), float(-sunk.min())))
    return PF, out


def push_out(PF, skin):
    """Vertices of the fit body inside the real skin moved back onto it (in place); returns how many."""
    inside = 0
    for i in range(len(PF)):
        q, n, _, _ = skin.find_nearest(Vector(PF[i]))
        d = (Vector(PF[i]) - q).dot(n)
        if d < 0:
            PF[i] -= np.array(n[:]) * d
            inside += 1
    return inside


def nipple_outline(PF, TF, nip, lift, lift_s, dome, s):
    """A faint outline on the rounded breast (close-fitting.md §2): a broad lift (lift, Gaussian lift_s) and a dome
    (dome, Gaussian s), within 35 mm of each nipple (in place)."""
    NF_ = vnormals(PF, TF)
    for c0 in nip:
        r3 = np.linalg.norm(PF - c0, axis=1)
        nrm = NF_[r3 < 0.012].mean(0)
        nrm /= np.linalg.norm(nrm)
        r = np.linalg.norm((PF - c0) - ((PF - c0) @ nrm)[:, None] * nrm, axis=1)
        PF += NF_ * ((lift * np.exp(-(r / lift_s) ** 2) + dome * np.exp(-(r / s) ** 2)) * (r3 < 0.035))[:, None]


class FitBody:
    """The smooth body a fitted top relaxes over.

    body: the body object; head: (V, F) from `grab_head` or None; z, xmax: the torso kept (triangle centres);
    round_: the bust's rounding (12 mm the tee, 20 the Sock Hop top); passes: Taubin passes; skin_push: move the fit
    body back out where the rounding cut into her; outline: (lift, lift_s, dome, s) or None.
    Attributes: PB, TB (the real skin, welded), SKIN, nip, PF, TF, E (edges), border, FIT, moved (mm along the normal,
    against the PN surface), tips (mm), rounded, pushed."""

    def __init__(self, body, head=None, z=(1.17, 1.615), xmax=0.36, round_=12 * MM, passes=20, skin_push=False,
                 outline=None):
        Vb, Fb = ml.world_mesh(body)
        if head is None:
            PB = np.array([v[:] for v in Vb])
            TB = np.array(tri_list(Fb))
        else:
            Vh, Fh = head
            PB = np.array([v[:] for v in Vb] + [v[:] for v in Vh])
            TB = np.array(tri_list(Fb) + [tuple(i + len(Vb) for i in f) for f in tri_list(Fh)])
        c = PB[TB].mean(1)
        TB = TB[(c[:, 2] > z[0]) & (c[:, 2] < z[1]) & (np.abs(c[:, 0]) < xmax)]
        self.SKIN = BVHTree.FromPolygons([Vector(p) for p in PB], [tuple(t) for t in TB.tolist()], all_triangles=True)
        TB = weld(PB, TB)
        self.PB, self.TB = PB, TB
        PF, TF = pn_subdivide(PB, TB, 4)
        self.nip = find_nipples(PB, TB)
        self.E = edges_of(TF)
        PF0 = PF.copy()
        self.tips = [t * 1000 for t in flatten_nipples(PF, TF, self.nip)]
        self.border = border_of(PF, TF)
        PF = fair(PF, self.E, passes, np.where(self.border, 0.0, 1.0))
        PF, self.rounded = round_bust(PF, TF, self.E, self.nip, round_, self.border)
        self.pushed = push_out(PF, self.SKIN) if skin_push else 0
        self.moved = ((PF - PF0) * vnormals(PF, TF)).sum(1) * 1000
        if outline is not None:
            nipple_outline(PF, TF, self.nip, *outline)
        self.PF, self.TF = PF, TF
        self.FIT = BVHTree.FromPolygons([Vector(p) for p in PF], [tuple(t) for t in TF.tolist()], all_triangles=True)

    def near(self, p):
        """Nearest point, its normal, and p's signed distance along it."""
        q, n, _, _ = self.FIT.find_nearest(p)
        return q, n, (p - q).dot(n)

    def onto(self, p, off):
        """p moved to `off` off the fit body, or left where it is if it is farther out."""
        q, n, d = self.near(Vector(p))
        return q + n * max(off, d)

    def cast(self, a, d, maxd=0.5):
        q, n, _, _ = self.FIT.ray_cast(a, d.normalized(), maxd)
        return (q, n) if q is not None else (None, None)


class FrontHulls:
    """Convex hulls of the fit body's horizontal sections in front (|x| < xmax, y > ymin), every dz from z0 to z1, as radii
    from (0, hc) every degree from -90 to 90. A stretched top spans the cleavage on them (modelling.md, "Spanning the
    cleavage"; moved from the Sock Hop top's hull_push, 2026-11-28)."""

    def __init__(self, PF, E, z0=1.27, z1=1.48, dz=0.002, hc=0.05, xmax=0.14, ymin=-0.05):
        self.HZ = np.arange(z0, z1, dz)
        self.HC = hc
        self.HA = np.radians(np.arange(-90, 90.5, 1.0))
        pa, pb = PF[E[:, 0]], PF[E[:, 1]]
        self.RH = np.zeros((len(self.HZ), len(self.HA)))
        for j, z in enumerate(self.HZ):
            m = (pa[:, 2] - z) * (pb[:, 2] - z) < 0
            t = (z - pa[m, 2]) / (pb[m, 2] - pa[m, 2])
            q = pa[m] + (pb[m] - pa[m]) * t[:, None]
            q = q[(np.abs(q[:, 0]) < xmax) & (q[:, 1] > ymin)]
            hull = ml.hull2d(q[:, :2])
            self.RH[j] = [ml.ray_poly((0.0, hc), (math.sin(a), math.cos(a)), hull) or 0.0 for a in self.HA]

    def push(self, P, w, off):
        """How far each point must move out, from (0, hc), to lie `off` outside the hull at its height (weighted by w);
        an (N, 2) array of xy moves."""
        HZ, HA, RH, HC = self.HZ, self.HA, self.RH, self.HC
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
        out = np.maximum(0.0, r + off - rr) * w
        return d / np.maximum(rr, 1e-9)[:, None] * out[:, None]


# ------------------------------------------------------------------------------------------------ the membrane
def local_h(P, E, n_v):
    """Each vertex's mean edge length."""
    el_ = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    h, c_ = np.zeros(n_v), np.zeros(n_v)
    for a in (0, 1):
        np.add.at(h, E[:, a], el_)
        np.add.at(c_, E[:, a], 1)
    return h / c_


def mid_weights(E, mid):
    """Edge weights both ways: a vertex on the mirror line sees its neighbour off the line twice (the mirrored one)."""
    wa = np.ones(len(E))
    wb = np.ones(len(E))
    wa[mid[E[:, 0]] & ~mid[E[:, 1]]] = 2      # weight of E1 in E0's mean
    wb[mid[E[:, 1]] & ~mid[E[:, 0]]] = 2
    return wa, wb


def kappa(hloc, L, step=0.8):
    """The pull toward the offset that lets a grid of quads bridge about L before it sinks in."""
    return step / 4 * (hloc / L) ** 2


def relax(P, E, move, mid, iters, fit, state, constrain, step=0.8, log=None):
    """The shell relaxed as a membrane over `fit` (a BVH). state(P, it) -> (wa, wb, deg, off, kap): edge weights both
    ways, their sums per vertex, the least offset and the pull per vertex (callers may refresh them only every so many
    passes); constrain(Q) keeps seams and the mirror line in place, in place. Vertices on `mid` keep x = 0. Returns P."""
    for it in range(iters):
        wa, wb, deg, off, kap = state(P, it)
        S = np.zeros_like(P)
        np.add.at(S, E[:, 0], P[E[:, 1]] * wa[:, None])
        np.add.at(S, E[:, 1], P[E[:, 0]] * wb[:, None])
        avg = S / deg[:, None]
        avg[mid, 0] = 0
        Q = P.copy()
        Q[move] += step * (avg[move] - P[move])
        for i in np.flatnonzero(move):
            p = Vector(Q[i])
            q, n, _, _ = fit.find_nearest(p)
            d = (p - q).dot(n)
            if d < off[i]:
                Q[i] += np.array(n[:]) * (off[i] - d)
            else:
                Q[i] += (np.array((q + n * off[i])[:]) - Q[i]) * kap[i]
        constrain(Q)
        largest = np.linalg.norm(Q - P, axis=1).max()
        P = Q
        if log and (it % 100 == 99 or it == iters - 1):
            log("OUT relax", it + 1, "largest step mm %.4f" % (largest * 1000))
    return P


# ------------------------------------------------------------------------------------------------ rings and grids
def smooth_ring(R, n):
    """Smooths a half ring from the front middle to the back middle (mirror conditions at both ends)."""
    R = np.array([p[:] for p in R])
    for _ in range(n):
        ext = np.vstack([R[1] * [-1, 1, 1], R, R[-2] * [-1, 1, 1]])
        R = (ext[:-2] + 2 * ext[1:-1] + ext[2:]) / 4
    R[0, 0] = R[-1, 0] = 0
    return [Vector(p) for p in R]


def smooth_open(R, n):
    """Smooths an open polyline, its ends held."""
    R = np.array([p[:] for p in R])
    for _ in range(n):
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    return [Vector(p) for p in R]


def cum(R):
    """Arc length at each point of a polyline of Vectors."""
    return np.concatenate([[0], np.cumsum([(R[i + 1] - R[i]).length for i in range(len(R) - 1)])])


def at_k(R, k):
    """The polyline at fractional index k."""
    i = min(int(k), len(R) - 2)
    return R[i].lerp(R[i + 1], k - i)


def at_s(R, S, s):
    """The polyline at arc length s (S = cum(R))."""
    return at_k(R, float(np.interp(s, S, range(len(R)))))


def grid_faces(G):
    """Quads of a vertex grid [row][col]."""
    return [(G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]) for j in range(len(G) - 1) for i in range(len(G[0]) - 1)]


def oriented(P, fs, out):
    """The quads fs wound so most face along out(centre) (P: an array of points)."""
    s = 0.0
    for f in fs:
        a, b, c_, d = (P[k] for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ out((a + b + c_ + d) / 4))
    return [tuple(reversed(f)) for f in fs] if s < 0 else fs


def quad_normals(P, quads, mid=True):
    """Vertex normals of a quad shell (Newell sums), x = 0 kept on the mirror line when mid."""
    N = np.zeros((len(P), 3))
    for f in quads:
        a, b, c_, d = (P[k] for k in f)
        n = np.cross(c_ - a, d - b)
        for k in f:
            N[k] += n
    if mid:
        N[np.abs(P[:, 0]) < 1e-9, 0] = 0
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


class Shell:
    """A quad shell as a surface to walk on: the nearest point and the normal interpolated from the vertex normals."""

    def __init__(self, P, quads, N=None):
        self.P = np.asarray(P, float)
        self.N = quad_normals(self.P, quads) if N is None else N
        self.T = np.array([t for f in quads for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])
        self.tree = BVHTree.FromPolygons([Vector(p) for p in self.P], [tuple(t) for t in self.T.tolist()], all_triangles=True)

    def at(self, p):
        """(point, unit normal) on the shell nearest p."""
        q, _, f, _ = self.tree.find_nearest(Vector(p))
        a, b, c = (self.P[k] for k in self.T[f])
        qq = np.array(q[:])
        v0, v1, v2 = b - a, c - a, qq - a
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        den = max(d00 * d11 - d01 * d01, 1e-30)
        w1 = (d11 * d20 - d01 * d21) / den
        w2 = (d00 * d21 - d01 * d20) / den
        n = self.N[self.T[f][0]] * (1 - w1 - w2) + self.N[self.T[f][1]] * w1 + self.N[self.T[f][2]] * w2
        return qq, n / np.linalg.norm(n)


def turned_edge(shell, quads, edge, depth, thick, cyclic=False, mid_ends=False, step=0.5 * MM,
                fractions=(0.33, 0.67, 1.0)):
    """The rows of a turned edge along a boundary polyline of a quad shell (close-fitting.md §5): a rim rolled over the cut,
    `thick` deep, and a facing `depth` in from the edge, walked on the shell square to the edge and `thick` under it.

    shell: a `Shell`; quads: its faces; edge: vertex indices along the boundary in order; cyclic: a closed ring;
    mid_ends: both ends lie on x = 0 (a half ring that the mirror closes), so their tangents run along x and their
    new points keep x = 0. Returns the new rows of points, outermost rim first, the deepest facing row last."""
    P, N = shell.P, shell.N
    on_edge = set(edge)
    nbr = {}
    for f in quads:
        for k, a in enumerate(f):
            for b in (f[k - 1], f[(k + 1) % len(f)]):
                nbr.setdefault(a, set()).add(b)
    n = len(edge)
    rows = [[None] * n for _ in range(3 + len(fractions))]
    for k, e in enumerate(edge):
        p = P[e]
        if cyclic:
            t = P[edge[(k + 1) % n]] - P[edge[k - 1]]
        elif mid_ends and k in (0, n - 1):
            q = P[edge[1 if k == 0 else n - 2]]
            t = (q - q * [-1, 1, 1]) * (1 if k == 0 else -1)
        else:
            t = P[edge[min(k + 1, n - 1)]] - P[edge[max(k - 1, 0)]]
        nn = N[e]
        d = np.cross(nn, t)
        d /= np.linalg.norm(d)
        inner = [b for b in nbr[e] if b not in on_edge]
        if inner and d @ (P[inner].mean(0) - p) < 0:
            d = -d
        # the rim: past the cut and round it, as the Y2K tee's sleeve hem (0.4 mm out, 0.32 and 0.77 of the thickness in)
        rows[0][k] = p - d * 0.36 * thick - nn * 0.32 * thick
        rows[1][k] = p - d * 0.36 * thick - nn * 0.77 * thick
        rows[2][k] = p - nn * thick
        # the facing: walk in along the shell
        q, dd, walked, j = p.copy(), d, 0.0, 0
        targets = [f * depth for f in fractions]
        while j < len(targets):
            nxt, nq = shell.at(q + dd * step)
            seg = np.linalg.norm(nxt - q)
            if seg < 1e-9:
                break
            if walked + seg >= targets[j]:
                tq = (targets[j] - walked) / seg
                pt = q + (nxt - q) * tq
                _, npt = shell.at(pt)
                rows[3 + j][k] = pt - npt * thick
                j += 1
                continue
            dd = (nxt - q) / seg
            walked += seg
            q = nxt
        for jj in range(j, len(targets)):
            rows[3 + jj][k] = q - shell.at(q)[1] * thick
        if mid_ends and k in (0, n - 1):
            for r in rows:
                r[k] = r[k] * [0, 1, 1]
    return rows


def strip_faces(quads, edge, rows_idx, cyclic=False):
    """Quads from a boundary `edge` (shell vertex indices) through the new rows (index lists), wound to continue the shell's
    own faces across the edge, so the turned edge and the shell make one consistently wound surface."""
    direction = {}
    for f in quads:
        for k in range(len(f)):
            direction[f[k], f[(k + 1) % len(f)]] = True
    chain = [list(edge)] + [list(r) for r in rows_idx]
    m = len(edge) if cyclic else len(edge) - 1
    a, b = edge[0], edge[1 % len(edge)]
    flip = (a, b) in direction           # the shell runs a -> b, so the strip must run b -> a along the edge
    fs = []
    for j in range(len(chain) - 1):
        for k in range(m):
            k1 = (k + 1) % len(edge)
            f = (chain[j][k], chain[j][k1], chain[j + 1][k1], chain[j + 1][k])
            fs.append(f if not flip else (chain[j][k1], chain[j][k], chain[j + 1][k], chain[j + 1][k1]))
    return fs
