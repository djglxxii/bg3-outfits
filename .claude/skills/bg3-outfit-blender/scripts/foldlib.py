"""Fold (crease) helpers for BG3 garments: where cloth bunches as the body moves, fold curves that follow it,
and the relief those curves give a mesh (stage 3) or a normal map (stage 6).

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import foldlib as fl

references/folds.md has the method and the Dorothy numbers. In short:

- `body_field(body, rig)` (Blender only): per body triangle, the compression averaged over a weighted pose set
  (both sides) and the direction fold ridges run in (the largest stretch). The skinned body's field stands in
  for the garment's: on the Dorothy shorts, stockings and vest the two agree (correlation 0.95, 0.97, 0.90;
  ridge direction |cos| median 0.98, 0.97, 0.90), and the body's doesn't depend on the garment's weights, so
  a create script can use it before the garment is skinned.
- `Field.sample(p, n)`: compression and ridge direction at a garment point, from the body triangles under it
  (Gaussian over SIGMA, facing the point, on its side of the midline), in the point's tangent plane.
- `trace(...)`: evenly spaced streamlines of the ridge direction on a surface (Jobard and Lefer 1997),
  seeded where compression is high, `spacing` apart. Trace one half of a mirrored garment and mirror them.
- `relief(...)`: a height per point from the curves: soft ridges on the curves and sharp valleys midway
  between them (each cell a parabola), scaled by compression and tapered toward curve ends.
- `fold_profile(sN, bias, soft)`: the same cell for a normal map, numpy, with a soft (raised-cosine) valley.
  From the nearest curve alone it steps where curves crowd; use `fold_heights`.
- `fold_heights(dA, dB, aA, abar, spacing, bias, soft)`: fold heights for a normal map from the two nearest
  curves, soft or creased, with no steps.
- `piece_curves`, `texel_folds` (with `curve_samples`, `pair_fields`): the steps between them for a texture
  script: curves on a mirrored piece, then per texel the two nearest curves' distances, compression and taper.

Only `body_field` needs bpy; the rest is numpy and mathutils.
"""
import math
from collections import defaultdict

import numpy as np
from mathutils import Quaternion, Vector
from mathutils.kdtree import KDTree

MM = 0.001

# How much a pose's folds show at rest: everyday motion high, extremes low [mine, 2026-11-19]. Names from
# skinlib.standard_poses and skinlib.body_poses; each pose also runs mirrored (left and right bones swapped).
POSE_WEIGHTS = {"walk": 3.0, "stride": 1.5, "sit": 2.0, "crouch": 0.7, "kneel": 0.5, "leg-back-20": 1.0,
                "leg-side-30": 0.7, "arms-forward-75": 1.0, "arms-up-100": 0.6, "arms-down-20": 1.0,
                "spine-forward-25": 1.2, "spine-twist-20": 0.6, "spine-side-15": 0.6, "pelvis-tilt": 0.5}
COMP_CAP = 0.6       # compression per pose is 1 - smallest stretch, capped here
SIGMA = 8 * MM       # Gaussian over body triangles when sampling [mine]


def _mirror_moves(moves):
    swap = lambda b: b[:-2] + ("_R" if b.endswith("_L") else "_L") if b[-2:] in ("_L", "_R") else b
    return [(swap(b), a, d) for b, a, d in moves]


def strain(R, Q, T):
    """Per triangle T of rest positions R posed to Q: smallest and largest principal stretch, the largest
    stretch's direction (rest frame, 3D unit) and the rest area."""
    r0 = R[T[:, 0]]
    a, b = R[T[:, 1]] - r0, R[T[:, 2]] - r0
    n = np.cross(a, b)
    area = np.linalg.norm(n, axis=1)
    e1 = a / np.linalg.norm(a, axis=1)[:, None]
    e2 = np.cross(n / np.maximum(area, 1e-12)[:, None], e1)
    Dm = np.stack([np.stack([(a * e1).sum(1), (b * e1).sum(1)], 1), np.stack([(a * e2).sum(1), (b * e2).sum(1)], 1)], 1)
    q0 = Q[T[:, 0]]
    Ds = np.stack([Q[T[:, 1]] - q0, Q[T[:, 2]] - q0], 2)
    F = Ds @ np.linalg.inv(Dm)
    w, v = np.linalg.eigh(np.transpose(F, (0, 2, 1)) @ F)
    lam = np.sqrt(np.maximum(w, 0))
    ridge = e1 * v[:, 0, 1][:, None] + e2 * v[:, 1, 1][:, None]
    return lam[:, 0], lam[:, 1], ridge, area / 2


def body_field(body, rig, weights=None):
    """The compression field of a skinned body mesh (Blender). Restores the rig's pose. weights (default
    POSE_WEIGHTS) may also name skinlib.foot_poses' ankle and toe bends, for creases at the ankle."""
    import bpy
    import skinlib as sl
    ns = sl.check_garment()
    poses = {**sl.standard_poses(rig), **sl.body_poses(rig), **sl.foot_poses(rig)}
    weights = weights or POSE_WEIGHTS
    plist = []
    for name, w in weights.items():
        plist.append((w, poses[name]))
        m = _mirror_moves(poses[name])
        if m != poses[name]:
            plist.append((w, m))
    me = body.data
    me.calc_loop_triangles()
    T = np.array([t.vertices[:] for t in me.loop_triangles])

    def posed(moves):
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        for bone, axis, deg in moves:
            ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        e = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = e.to_mesh()
        co = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", co)
        e.to_mesh_clear()
        co = co.reshape(-1, 3)
        M = np.array(body.matrix_world)
        return co @ M[:3, :3].T + M[:3, 3]

    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy()) for pb in rig.pose.bones}
    pp = rig.data.pose_position
    try:
        rig.data.pose_position = "POSE"
        R = posed([])
        comp = np.zeros(len(T))
        tens = np.zeros((len(T), 3, 3))
        for w, moves in plist:
            lmin, _, ridge, _ = strain(R, posed(moves), T)
            c = np.clip(1 - lmin, 0, COMP_CAP)
            comp += w * c
            tens += (w * c)[:, None, None] * ridge[:, :, None] * ridge[:, None, :]
        comp /= sum(w for w, _ in plist)
    finally:
        for pb in rig.pose.bones:
            pb.rotation_mode, pb.rotation_quaternion = saved[pb.name]
        rig.data.pose_position = pp
        bpy.context.view_layer.update()
    d = np.linalg.eigh(tens)[1][:, :, 2]
    n = np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    return Field(R[T].mean(1), n, comp, d)


class Field:
    """A compression field on body triangles: centres C, normals N, compression comp, ridge directions D."""

    def __init__(self, C, N, comp, D, min_aniso=0.3):
        self.C, self.N, self.comp, self.D = C, N, comp, D
        self.min_aniso = min_aniso
        self.kd = KDTree(len(C))
        for i, c in enumerate(C):
            self.kd.insert(c, i)
        self.kd.balance()

    def sample(self, p, n=None, side=0, radius=3 * SIGMA):
        """(compression, unit ridge direction in the tangent plane of n or None) at point p. side=+1/-1 uses only
        body triangles with x on that side (2 mm grace), so a leg doesn't read the other thigh. The direction is
        None where the triangles around disagree on it: (largest - second eigenvalue) / largest of their
        compression-weighted orientation tensor under min_aniso (folds there have no one way to run)."""
        p = Vector(p)
        acc_w = acc_c = 0.0
        tens = np.zeros((3, 3))
        for c, i, dist in self.kd.find_range(p, radius):
            if side and side * self.C[i, 0] < -0.002:
                continue
            if Vector(self.N[i]).dot(p - c) <= 0:
                continue
            w = math.exp(-0.5 * (dist / SIGMA) ** 2)
            acc_w += w
            acc_c += w * self.comp[i]
            d = self.D[i]
            tens += (w * self.comp[i]) * np.outer(d, d)
        if acc_w < 1e-9:
            return 0.0, None
        ev, evec = np.linalg.eigh(tens)
        if ev[2] <= 0 or (ev[2] - ev[1]) / ev[2] < self.min_aniso:
            return acc_c / acc_w, None
        d = Vector(evec[:, 2])
        if n is not None:
            n = Vector(n)
            d = d - n * d.dot(n)
            if d.length < 1e-6:
                return acc_c / acc_w, None
        return acc_c / acc_w, d.normalized()


class _Grid:
    """Points of finished curves in a hash grid, for 'is anything within r' tests."""

    def __init__(self, cell):
        self.cell = cell
        self.g = defaultdict(list)

    def key(self, p):
        return tuple(int(math.floor(c / self.cell)) for c in p)

    def add(self, p):
        self.g[self.key(p)].append(Vector(p))

    def near(self, p, r):
        k = self.key(p)
        r2 = r * r
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in self.g.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if (q - p).length_squared < r2:
                            return True
        return False


def trace(surface, sample, seeds, spacing, seed_min, stop_min, allowed=lambda p: True, step=None, test=0.5,
          max_turn=math.radians(20), min_len=None, max_len=0.5):
    """Evenly spaced fold curves on a surface (Jobard and Lefer 1997).

    surface: a BVHTree (projection and normals; the normals must face out). sample(p, n) -> (compression,
    unit tangent direction or None). seeds: candidate starting points, tried highest compression first, after
    the seeds the curves themselves spawn (`spacing` to either side). A curve starts only where compression
    >= seed_min, `spacing` from every other curve, and stops where compression < stop_min, outside
    `allowed`, nearer than test * spacing to another curve, on a turn sharper than max_turn per step, or at
    max_len. Curves shorter than min_len (default 1.5 spacing) are dropped.
    Returns a list of curves, each a list of (point Vector, compression)."""
    step = step or spacing / 8
    min_len = min_len if min_len is not None else 1.5 * spacing
    grid = _Grid(spacing)
    curves = []

    def project(p):
        loc, nrm, _, _ = surface.find_nearest(p)
        return loc, nrm

    def direction(p, n, ref):
        c, d = sample(p, n)
        if d is None:
            return c, None
        if ref is not None and d.dot(ref) < 0:
            d = -d
        return c, d

    def run(p0, d0, sign):
        pts = []
        p, n = project(p0)
        d = d0 * sign
        while len(pts) * step < max_len:
            c, dm = direction(p + d * (step / 2), n, d)          # midpoint (RK2)
            if dm is None:
                break
            q, n = project(p + dm * step)
            c, dq = direction(q, n, dm)
            if dq is None or c < stop_min or not allowed(q) or grid.near(q, test * spacing):
                break
            if dq.angle(d) > max_turn:
                break
            pts.append((q, c))
            p, d = q, dq
        return pts

    seeds = sorted(((sample(*project(Vector(s)))[0], Vector(s)) for s in seeds), key=lambda t: -t[0])
    queue = [s for _, s in seeds]
    while queue:
        s = queue.pop(0)
        p, n = project(s)
        c, d = sample(p, n)
        if d is None or c < seed_min or not allowed(p) or grid.near(p, 0.95 * spacing):
            continue
        back = run(p, d, -1)
        fwd = run(p, d, 1)
        curve = back[::-1] + [(p, c)] + fwd
        length = sum((b[0] - a[0]).length for a, b in zip(curve, curve[1:]))
        if length < min_len:
            continue
        for q, _ in curve:
            grid.add(q)
        curves.append(curve)
        born = []
        for k in range(0, len(curve), 4):
            q = curve[k][0]
            qn = project(q)[1]
            a = curve[min(k + 1, len(curve) - 1)][0] - curve[max(k - 1, 0)][0]
            if a.length < 1e-9:
                continue
            side = qn.cross(a).normalized()
            born += [q + side * spacing, q - side * spacing]
        queue = born + queue
    return curves


def mirror_curves(curves):
    return [[(Vector((-p.x, p.y, p.z)), c) for p, c in curve] for curve in curves]


def relief(points, curves, spacing, depth, env, taper=0.3, bias=0.4, cell=(0.5, 0.75), outer=(1.5, 2.5)):
    """Fold height per point (outward positive) from the fold curves.

    Each curve is a ridge; the valley between two curves is midway, where the parabolas from either side meet
    in a sharp crease: height = A * ((1 - s^2) - bias), s = distance to the nearest curve over the half-gap to
    the next curve (clamped to `cell` x spacing). bias keeps the cloth's mean in place: valleys sink bias*A,
    ridges rise (1-bias)*A. Where the gap to the next curve is wider than outer[0] spacings (the edge of the
    fold zone), the profile turns into a smooth fall to zero over 0.75 spacing, fully past outer[1].
    A = depth * env(compression at the nearest curve point) * the curves' end tapers (each curve fades over
    `taper` of its length at both ends), blended toward the next curve's toward the valley so the crease
    meets without a step. Returns (heights, s, nearest-curve index) as numpy arrays."""
    pts, owner, amp = [], [], []
    for ci, curve in enumerate(curves):
        P = [q for q, _ in curve]
        cum = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(P, P[1:])])])
        total = max(cum[-1], 1e-9)
        for (q, c), t in zip(curve, cum / total):
            edge = min(t, 1 - t) / taper if taper > 0 else 1.0
            fade = min(1.0, edge)
            fade = fade * fade * (3 - 2 * fade)
            pts.append(q)
            owner.append(ci)
            amp.append(depth * env(c) * fade)
    if not pts:
        z = np.zeros(len(points))
        return z, np.ones(len(points)), np.full(len(points), -1)
    kd = KDTree(len(pts))
    for i, q in enumerate(pts):
        kd.insert(q, i)
    kd.balance()
    H, S, O = np.zeros(len(points)), np.ones(len(points)), np.full(len(points), -1)
    lo, hi = cell[0] * spacing, cell[1] * spacing
    for k, p in enumerate(points):
        p = Vector(p)
        near = kd.find_n(p, 48)
        _, i1, d1 = near[0]
        a1 = amp[i1]
        d2, a2 = math.inf, a1
        for _, i, d in near[1:]:
            if owner[i] != owner[i1]:
                d2, a2 = d, amp[i]
                break
        half = min(hi, max(lo, (d1 + d2) / 2)) if d2 < math.inf else hi
        s = min(1.0, d1 / half)
        a = a1 + (a2 - a1) * 0.5 * s
        wi = 1 - smoothstep(outer[0], outer[1], (d1 + d2) / spacing) if d2 < math.inf else 0.0
        inner = (1 - s * s) - bias
        fall = (1 - bias) * (1 - s * s * (3 - 2 * s))
        H[k] = a * (wi * inner + (1 - wi) * fall)
        S[k], O[k] = s, owner[i1]
    return H, S, O


def fold_profile(sN, bias=0.4, soft=True):
    """Fold height per unit amplitude from sN = distance to the nearest fold curve / half the spacing (numpy).

    soft (the default since 2026-11-19): a raised cosine, (1 + cos(pi sN)) / 2 - bias, round on the ridge and in
    the valley, like draped cloth (Skirbie's Dolphin Shorts, docs/third-party-mod-study.md "Soft cloth folds").
    soft=False: relief()'s parabola, (1 - sN^2) - bias, whose valleys meet in a sharp crease; on Dorothy's shorts
    at 12 mm spacing that read as contour lines in game. Past sN 1 (no curve on the other side) the valley fades
    to nothing by sN 2. Ridges rise (1 - bias), valleys sink bias."""
    import numpy as np
    sN = np.asarray(sN, dtype=np.float64)
    inner = 0.5 * (1 + np.cos(np.pi * np.clip(sN, 0, 1))) - bias if soft else (1 - sN * sN) - bias
    t = np.clip(sN - 1.0, 0, 1)
    return np.where(sN <= 1, inner, -bias * (1 - t * t * (3 - 2 * t)))


def fold_heights(dA, dB, aA, abar, spacing, bias=0.45, soft=True):
    """Fold height (mm) from the two nearest fold curves (numpy), with no steps anywhere.

    dA: distance (mm) to the nearest curve; dB: to the nearest point of any other curve (inf where none within
    2 spacings; never the curve's own mirror where that continues it across the centre seam). aA: the nearest
    curve's depth (mm, ridge to valley), averaged along it so it doesn't jump on the inside of a bend. abar: a
    smooth depth field for the valleys (texlib.smooth3d of the per-point depths), the same whichever curve is
    nearest. The ridge stands on the nearest curve, (1 - bias) aA high. The valley sits midway between the two
    curves, or half a spacing out when the other is further, sinks bias abar, and fades out by 1.5 spacings
    where no curve follows. Both sides of a valley meet there at the same height.
    soft: a raised cosine, round on the ridge and in the valley, which also meet at the same slope (Dorothy's v4
    shorts). soft=False: relief()'s parabola, whose valleys meet in a sharp crease (Dorothy's stockings and
    vest, fine knit and close creases).
    fold_profile() from the nearest curve alone steps wherever two curves are closer than a spacing or
    neighbouring folds' depths differ. On Dorothy's v4 shorts those steps drew thin Y-shaped lines across the
    cloth; the v3 stockings and vest had 148 and 788 stepped texels (2026-11-19)."""
    import numpy as np

    def ss(e0, e1, x):
        t = np.clip((x - e0) / (e1 - e0), 0, 1)
        return t * t * (3 - 2 * t)
    S = float(spacing)
    dB = np.minimum(dB, 1e6)
    half = np.minimum(0.5 * (dA + dB), S / 2)
    sN = np.clip(dA / np.maximum(half, 1e-6), 0, 1)
    prof = 0.5 * (1 + np.cos(np.pi * sN)) if soft else 1 - sN * sN
    m = 0.5 * (dA + np.minimum(dB, dA + S))                          # the same on both sides of a valley
    abar = abar * (1 - ss(S, 1.5 * S, m))
    return (1 - bias) * aA * prof - bias * abar * (1 - prof)


def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------ folds in a normal map
# The steps between trace() and fold_heights() for a texture script, from tools/texture_dorothy_outfit.py (2026-11-19,
# which keeps its own copy): trace on one half of a mirrored piece, sample the curves densely, and give each texel near
# them its distances to the two nearest curves, the nearest curve's compression and end taper. First used from here on
# the Kunoichi leggings' knee and ankle creases (tools/texture_kunoichi.py, 2026-12-06).

def piece_curves(obj, field, spacing, seed_min, stop_min, faces=None, allowed=None):
    """Fold curves on a mirrored piece (Blender object, world space): traced on its x >= 0 half over the faces
    where `faces` (bool per polygon, default all) holds, reading the body field on that side, and mirrored.
    allowed(p) further limits where a curve may run (world point; default: x >= 0). spacing in metres."""
    from mathutils.bvhtree import BVHTree
    me = obj.data
    W = obj.matrix_world
    V = [W @ v.co for v in me.vertices]
    keep = [f for f in me.polygons if (faces is None or faces[f.index]) and (W @ f.center).x > 0]
    bvh = BVHTree.FromPolygons(V, [tuple(f.vertices) for f in keep], all_triangles=False)
    ok = (lambda q: q.x >= 0 and allowed(q)) if allowed else (lambda q: q.x >= 0)
    seeds = [V[i] for i in sorted({i for f in keep for i in f.vertices})]
    curves = trace(bvh, lambda q, n: field.sample(q, n, side=1), seeds, spacing, seed_min, stop_min, allowed=ok)
    return curves + mirror_curves(curves)


def curve_samples(curves, step=0.00025, taper=0.3):
    """Dense samples along fold curves: position, arc length (m), tangent, compression, end taper, curve."""
    P, S, T, Cm, Tp, K = [], [], [], [], [], []
    for k, curve in enumerate(curves):
        pts = np.array([tuple(q) for q, _ in curve], np.float64)
        cs = np.array([c for _, c in curve], np.float64)
        seg = np.diff(pts, axis=0)
        ln = np.linalg.norm(seg, axis=1)
        cum = np.concatenate([[0], np.cumsum(ln)])
        n = max(2, int(cum[-1] / step) + 1)
        s = np.linspace(0, cum[-1], n)
        i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(seg) - 1)
        t = (s - cum[i]) / np.maximum(ln[i], 1e-12)
        P.append(pts[i] + seg[i] * t[:, None])
        S.append(s)
        T.append(seg[i] / np.maximum(ln[i], 1e-12)[:, None])
        Cm.append(cs[i] + (cs[i + 1] - cs[i]) * t)
        e = np.clip(np.minimum(s, cum[-1] - s) / (taper * max(cum[-1], 1e-9)), 0, 1)
        Tp.append(e * e * (3 - 2 * e))
        K.append(np.full(n, k))
    return [np.concatenate(x) for x in (P, S, T, Cm, Tp, K)]


def pair_fields(SP, SK, SC, ST, Q, kA, reach, twin, sigma=0.010, step=8, chunk=40000):
    """Per point Q (m) with nearest curve kA: that curve's compression and end taper averaged along it (Gaussian,
    sigma m, round the nearest point), and the distance (m) to the nearest other curve (not kA, nor its mirror
    twin[kA], which continues the same fold across the centre seam); inf where none lies within `reach` m. Taken
    at the nearest point alone, compression and taper jump where that point jumps along a bent curve (its inside),
    and the fold's depth steps there."""
    n = len(Q)
    cA, tA = np.zeros(n, np.float32), np.zeros(n, np.float32)
    d2 = np.full(n, np.inf)
    Q = Q.astype(np.float32)
    for kc in np.unique(SK):
        m = np.flatnonzero(SK == kc)
        m = np.concatenate([m[::step], m[-1:]])
        cp = SP[m].astype(np.float32)
        cv, tv = SC[m].astype(np.float32), ST[m].astype(np.float32)
        lo, hi = cp.min(0) - reach, cp.max(0) + reach
        ii = np.flatnonzero(np.all((Q >= lo) & (Q <= hi), axis=1) & ((kA == kc) | (twin[kA] != kc)))
        for a in range(0, len(ii), chunk):
            b = ii[a:a + chunk]
            dd = ((Q[b, None, :] - cp[None]) ** 2).sum(2)
            dmin = dd.min(1)
            own = kA[b] == kc
            if own.any():
                w = np.exp(-(dd[own] - dmin[own, None]) / (2 * sigma * sigma))
                ws = w.sum(1)
                cA[b[own]], tA[b[own]] = (w * cv).sum(1) / ws, (w * tv).sum(1) / ws
            d2[b[~own]] = np.minimum(d2[b[~own]], np.sqrt(dmin[~own]))
    return cA, tA, d2


def texel_folds(P, sel, curves, spacing, taper=0.3):
    """For the points P[sel] (m) within two spacings (m) of a curve: their indices, the distance (mm) to the nearest
    curve and to the nearest other one (d2, 1e6 where none), the nearest curve's compression and end taper (averaged
    along it), and its index. The curves are piece_curves()'s (a half and its mirror, in that order). Feed d, d2 and
    a depth made from c and t to fold_heights()."""
    import texlib as tl
    sel = np.asarray(sel, np.int64)
    empty = dict(i=sel[:0], d=np.zeros(0, np.float32), d2=np.zeros(0, np.float32), c=np.zeros(0, np.float32),
                 t=np.zeros(0, np.float32), k=np.zeros(0, np.int64))
    if not curves or not len(sel):
        return empty
    SP, SS, ST, SC, STp, SK = curve_samples(curves, taper=taper)
    cell = 2 * spacing
    near = set()
    for key in map(tuple, np.unique(np.floor(SP / cell).astype(np.int64), axis=0).tolist()):
        near.update((key[0] + a, key[1] + b, key[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1))
    tk = np.floor(P[sel] / cell).astype(np.int64)
    sel = sel[np.array([tuple(q) in near for q in tk.tolist()], bool)]
    if not len(sel):
        return empty
    dist, _, j = tl.kd_query((SP, SS, ST, np.arange(len(SP)), SK), P[sel].astype(np.float64))
    j = j.astype(np.int64)
    n_c = len(curves)
    twin = np.array([(c_ + n_c // 2) % n_c for c_ in range(n_c)], np.int64)
    cA, tA, d2 = pair_fields(SP, SK, SC, STp, P[sel], SK[j], 2 * spacing, twin)
    return dict(i=sel, d=(dist * 1000).astype(np.float32), d2=np.minimum(d2 * 1000, 1e6).astype(np.float32),
                c=cA, t=tA, k=SK[j].astype(np.int64))
