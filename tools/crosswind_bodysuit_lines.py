"""Lay the blind tailor's Crosswind bodysuit lines on the HUM_F figure (build sheet open point 1, approved 2026-12-17).

A maker puts a stretch piece on the figure; here each of the tailor's pieces (front, back: half frames, u across from
the fold, v up from the waist) is put on the figure's own flattened surface. The figure's left half is split along
the tailor's side seam (the armpit plumb line at 140.5, mid-depth at the waist and at 116) and its shoulder line,
each part taken off flat (patternlib.flatten, as a moulage), and the tailor's piece is mapped onto that flat by a
smooth warp (thin-plate spline) pinned only where the construction fixes a point: centre front and back at the waist
and the neck, the neck point, the shoulder point 4.45 along the shoulder seam, the dart's end on the armhole seam,
the side seam's top, waist and leg ends, the crotch seam. Between the pins every edge keeps the tailor's own curve.
The armhole's free edge is the armhole seam moved 2.5 across the flat into the opening (the bands are 2.5 wide
strips). Each point is lifted back onto the figure, 0.45 cm off the skin (the tailor's resting distance).

Blender only: tools\bin\blender.cmd --background reference\game\bodies\HUM_F\HUM_F_reference.blend
--python-exit-code 1 --python tools\crosswind_bodysuit_lines.py
Writes reference/game/workbench/build-crosswind/bodysuit-lines.json (metres: x left, y forward, z up) and prints the
lines' positions against where the tailor said they fall ("How it sits"). Attempt 2 (2026-12-17): a 3D warp straight
from the flat piece cut through the inside of the torso (tangled armholes, the back leg line down the side).
"""
import json, math, sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl

body = next(o for o in bpy.data.objects if o.type == "MESH" and "Body" in o.name)
me = body.data
V = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
TRIS = []
for p in me.polygons:
    vs = list(p.vertices)
    TRIS += [[vs[0], vs[i], vs[i + 1]] for i in range(1, len(vs) - 1)]
TRIS = np.array(TRIS)
FLOOR = V[:, 2].min()
ARMG = [g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger"))]
armw = np.array([sum(e.weight for e in v.groups if e.group in ARMG) for v in me.vertices])
BVH = BVHTree.FromPolygons([Vector(q) for q in V], TRIS.tolist(), all_triangles=True)
Z = lambda h: h / 100 + FLOOR
H = lambda p: (p[2] - FLOOR) * 100
STAND = 0.0045
ARM_MAX = 0.85                      # faces with an arm weight above this are arm, not torso [mine]
SMOOTH = 40                         # smoothing passes on the copy that is taken off flat [mine]


def ray(o, d):
    hit = BVH.ray_cast(Vector(o), Vector(d), 2.0)
    return np.array(hit[0]) if hit[0] is not None else None


def near(q):
    return np.array(BVH.find_nearest(Vector(q))[0])


def side_y(h):
    return float(np.interp(h, [116, 123, 140.5, 170], [2.75, 3.9, -4.4, -4.4]))


def split_y(h, x):
    """Front of the figure is y above this: the side seam, then the shoulder line; under 116 toward the crotch seam."""
    if h >= 140.5:
        return -4.0 + (h - 140.5) / 10 * 0.4 if h < 150.5 else -3.6
    if h >= 116:
        return side_y(h)
    return float(np.interp(x, [4, 9], [-3.8, 2.75]))


def walk(start, pts, length):
    pts = [np.array(start, float)] + [np.array(p, float) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        d = np.linalg.norm(b - a)
        if d >= length:
            return a + (b - a) * length / d
        length -= d
    return pts[-1]


SHOULDER = [(6, 156.9, -3.4), (7, 156.1, -3.4), (8, 155.5, -3.4), (9, 155.0, -3.5), (10, 154.5, -3.5),
            (11, 154.0, -3.6), (12, 153.7, -3.7), (13, 153.5, -3.9), (14, 153.3, -3.8), (15, 153.1, -3.6)]
NECK_PT = (5.6, 157.3, -3.7)
sh = walk(NECK_PT, SHOULDER, 4.45)
mid = V[(np.abs(V[:, 0]) < 0.006) & (V[:, 2] < Z(100))]
low = mid[np.argmin(mid[:, 2])]
FIG = {
    "cf_waist": ray((0, 0.4, Z(123)), (0, -1, 0)),
    "cf_neck": ray((0.003, 0.4, Z(152.8)), (0, -1, 0)),
    "cb_waist": ray((0, -0.4, Z(123)), (0, 1, 0)),
    "cb_neck": ray((0, -0.4, Z(157.6)), (0, 1, 0)),
    "neck_point": near((NECK_PT[0] / 100, NECK_PT[2] / 100, Z(NECK_PT[1] + 1.5))),
    "shoulder_point": near((sh[0] / 100, sh[2] / 100, Z(sh[1] + 1.5))),
    "dart_end": ray((0.128, 0.4, Z(142)), (0, -1, 0)),
    "side_top": ray((0, side_y(138) / 100, Z(138)), (1, 0, 0)),
    "side_waist": ray((0, side_y(123) / 100, Z(123)), (1, 0, 0)),
    "side_leg": ray((0, side_y(116) / 100, Z(116)), (1, 0, 0)),
    "crotch_c": ray((0, low[1], FLOOR + 0.5), (0, 0, 1)),
    "crotch_s": ray((0.0147, low[1], FLOOR + 0.5), (0, 0, 1)),
}
for k, v in FIG.items():
    assert v is not None, k

FRONT = {
    "neck": [(0, 30.70), (1.27, 30.79), (2.30, 31.07), (3.18, 31.60), (3.95, 32.40), (4.31, 32.95), (4.68, 33.51),
             (5.45, 34.97), (6.32, 36.81), (7.35, 39.09)],
    "arm_upper": [(11.40, 37.24), (11.01, 36.29), (11.17, 34.46), (11.83, 32.68), (12.56, 31.21), (12.76, 28.06),
                  (12.90, 24.85), (13.21, 22.62), (13.92, 19.36)],
    "arm_lower": [(15.09, 17.13), (18.70, 14.88), (21.00, 14.33), (23.85, 13.88), (25.45, 13.92)],
    "leg": [(17.58, -6.63), (14.32, -7.05), (11.84, -7.95), (9.86, -9.35), (8.16, -11.47), (6.77, -14.17),
            (5.48, -17.32), (4.40, -20.52), (3.32, -23.82), (2.54, -25.25), (2.05, -28.12), (1.56, -33.02), (1.47, -36.77)],
}
FRONT_PINS = [((0, 0), "cf_waist"), ((0, 30.70), "cf_neck"), ((7.35, 39.09), "neck_point"), ((11.40, 37.24), "shoulder_point"),
              ((13.92, 19.36), "dart_end"), ((15.09, 17.13), "dart_end"), ((25.45, 13.92), "side_top"),
              ((15.11, 0.53), "side_waist"), ((17.58, -6.63), "side_leg"), ((0, -36.77), "crotch_c"), ((1.47, -36.77), "crotch_s")]
BACK = {
    "neck": [(0, 36.40), (0.83, 36.50), (1.67, 36.78), (2.51, 37.21), (3.33, 37.77), (4.14, 38.42), (4.92, 39.14),
             (5.66, 39.90), (6.36, 40.66)],
    "arm": [(9.69, 37.73), (9.09, 37.05), (8.62, 35.32), (8.73, 33.31), (9.43, 31.26), (9.85, 29.12), (10.03, 25.00),
            (10.00, 22.80), (11.80, 19.36), (14.71, 17.02), (17.05, 16.78)],
    "leg": [(18.58, -6.98), (17.05, -7.42), (16.05, -8.18), (15.34, -9.85), (14.74, -12.83), (14.13, -16.35),
            (13.53, -19.64), (12.83, -22.72), (12.04, -24.72), (10.56, -26.72), (9.19, -28.31), (7.43, -29.27),
            (5.28, -29.90), (3.13, -30.82), (1.47, -34.57)],
}
BACK_PINS = [((0, 0), "cb_waist"), ((0, 36.40), "cb_neck"), ((6.36, 40.66), "neck_point"), ((9.69, 37.73), "shoulder_point"),
             ((17.05, 16.78), "side_top"), ((15.35, 0), "side_waist"), ((18.58, -6.98), "side_leg"),
             ((0, -34.57), "crotch_c"), ((1.47, -34.57), "crotch_s")]
BAND = 2.5


def smooth_curve(pts, step=0.25):
    p = np.asarray(pts, float); p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        m = max(2, int(np.ceil(np.linalg.norm(p2 - p1) / step)))
        for t in np.linspace(0, 1, m, endpoint=False):
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out + [p[-2]])


def tps(src, dst):
    src = np.asarray(src, float); dst = np.asarray(dst, float); n = len(src)
    U = lambda r: np.where(r > 0, r * r * np.log(r + 1e-12), 0.0)
    L = np.zeros((n + 3, n + 3)); L[:n, :n] = U(np.linalg.norm(src[:, None] - src[None], axis=2))
    Pm = np.c_[np.ones(n), src]; L[:n, n:] = Pm; L[n:, :n] = Pm.T
    W = np.linalg.solve(L, np.r_[dst, np.zeros((3, dst.shape[1]))])
    def f(pts):
        pts = np.atleast_2d(np.asarray(pts, float))
        return U(np.linalg.norm(pts[:, None] - src[None], axis=2)) @ W[:n] + np.c_[np.ones(len(pts)), pts] @ W[n:]
    return f


class Flat:
    """One region of the figure taken off flat."""
    def __init__(self, name, front):
        keep = []
        for t in TRIS:
            c = V[t].mean(0); h = H(c)
            if c[0] < 1e-5 or h < 86 or h > 158.6 or armw[t].max() > ARM_MAX:
                continue
            if (c[1] * 100 > split_y(h, c[0] * 100)) == front:
                keep.append(t)
        keep = np.array(keep)
        # weld the UV-seam duplicates, so the region is one surface
        key, inv = np.unique(np.round(V[keep.ravel()], 5), axis=0, return_inverse=True)
        Tw = inv.ravel().reshape(-1, 3)
        Tw = Tw[(Tw[:, 0] != Tw[:, 1]) & (Tw[:, 1] != Tw[:, 2]) & (Tw[:, 0] != Tw[:, 2])]
        real = key.copy()
        # take a smoothed copy off flat, as the cloth spans the hollows (the cleavage): the bust's own curvature
        # creased the flat (up to 27% stretch and fold-overs); the lines are lifted back onto the real surface
        nb = [set() for _ in range(len(key))]
        edges = {}
        for t in Tw:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                nb[a].add(b); nb[b].add(a); e = (min(a, b), max(a, b)); edges[e] = edges.get(e, 0) + 1
        border = {v for e, n in edges.items() if n == 1 for v in e}
        sm = key.copy()
        for _ in range(SMOOTH):
            new = sm.copy()
            for i, ns in enumerate(nb):
                if i not in border and ns:
                    new[i] = 0.5 * sm[i] + 0.5 * sm[list(ns)].mean(0)
            sm = new
        UV, P, F2, strain = pl.flatten(name, sm, Tw.tolist(), grain="z", iterations=400)
        assert len(P) == len(real), "flatten welded more points"
        self.UV, self.P = np.asarray(UV), real
        self.T = np.array([f for f in F2 if len(f) == 3])
        self.bvh = BVHTree.FromPolygons([Vector(q) for q in self.P], self.T.tolist(), all_triangles=True)
        a, b, c = self.P[self.T[:, 0]], self.P[self.T[:, 1]], self.P[self.T[:, 2]]
        n = np.cross(b - a, c - a); n /= np.linalg.norm(n, axis=1, keepdims=True)
        out = np.array([np.array(BVH.find_nearest(Vector(q))[1]) for q in (a + b + c) / 3])
        n[(n * out).sum(1) < 0] *= -1
        self.N = n
        self.prev = None
        print(f"OUT {name}: {len(self.T)} triangles, flat {100 * self.UV[:, 0].max():.1f} x {100 * self.UV[:, 1].max():.1f} cm, "
              f"strain p5 {100 * np.percentile(strain, 5):+.1f}% p95 {100 * np.percentile(strain, 95):+.1f}%")

    def to_flat(self, q):
        loc, nrm, i, d = self.bvh.find_nearest(Vector(q))
        t = self.T[i]; A = self.P[t]
        bc = np.linalg.lstsq(np.c_[A.T, np.ones(3)].T if False else np.vstack([A.T, np.ones(3)]), np.r_[np.array(loc), 1], rcond=None)[0]
        return bc @ self.UV[t]

    def lift(self, uv):
        A, B, C = self.UV[self.T[:, 0]], self.UV[self.T[:, 1]], self.UV[self.T[:, 2]]
        v0, v1, v2 = B - A, C - A, uv - A
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
        s = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
        t = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
        inside = (s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9)
        if inside.any():
            cand = np.flatnonzero(inside)
            if self.prev is not None and len(cand) > 1:
                cand = cand[np.argsort(np.linalg.norm(self.P[self.T[cand]].mean(1) - self.prev, axis=1))]
            i = int(cand[0]); outside = 0.0
        else:                                    # off the flat: the nearest triangle, clamped
            i = int(np.argmin(np.linalg.norm((A + B + C) / 3 - uv, axis=1)))
            s, t = np.clip(s, 0, 1), np.clip(t, 0, 1)
            tot = s[i] + t[i]
            if tot > 1:
                s[i], t[i] = s[i] / tot, t[i] / tot
            outside = 1.0
        bc = np.array([1 - s[i] - t[i], s[i], t[i]])
        self.prev = bc @ self.P[self.T[i]]
        return self.prev + self.N[i] * STAND, outside


def offset_out(curve_uv, centre):
    out = []
    for i, p in enumerate(curve_uv):
        t = curve_uv[min(i + 1, len(curve_uv) - 1)] - curve_uv[max(i - 1, 0)]; t = t / np.linalg.norm(t)
        n = np.array([-t[1], t[0]])
        if n @ (p - centre) < 0:
            n = -n
        out.append(p + n * BAND / 100)
    return np.array(out)


def put_on(flat, piece, pins):
    f = tps(np.array([p for p, _ in pins]) / 100, [flat.to_flat(FIG[n]) for _, n in pins])
    res, off = {}, 0
    centre = flat.UV.mean(0)
    for k, v in piece.items():
        uv = f(smooth_curve(v) / 100)
        res[k + "_uv"] = uv
        flat.prev = None
        lifted = [flat.lift(q) for q in uv]
        res[k] = np.array([p for p, _ in lifted]); off += sum(o for _, o in lifted)
        if k.startswith("arm"):
            flat.prev = None
            lifted = [flat.lift(q) for q in offset_out(uv, centre)]
            res[k + "_edge"] = np.array([p for p, _ in lifted]); off += sum(o for _, o in lifted)
    print(f"OUT points off the flat (clamped): {off:.0f}")
    return res


ff, fb = Flat("front", True), Flat("back", False)
front, back = put_on(ff, FRONT, FRONT_PINS), put_on(fb, BACK, BACK_PINS)
neck = np.r_[front["neck"], back["neck"][::-1]]
seam = np.r_[front["arm_upper"], front["arm_lower"], back["arm"][::-1]]
edge = np.r_[front["arm_upper_edge"], front["arm_lower_edge"], back["arm_edge"][::-1]]
leg = np.r_[front["leg"], back["leg"][::-1]]
out = ROOT / "reference/game/workbench/build-crosswind/bodysuit-lines.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"note": "left half, metres (x left, y forward, z up); neck CF->CB; armhole seam and free "
                                   "edge from the front shoulder point round the front, side and back; leg front side -> "
                                   "crotch -> back side", "neck": neck.tolist(), "arm_seam": seam.tolist(),
                           "arm_edge": edge.tolist(), "leg": leg.tolist(),
                           "figure_points": {k: v.tolist() for k, v in FIG.items()}}))

# --- checks against "How it sits" ------------------------------------------------------------------------------------
EDG = np.array([tuple(e.vertices) for e in me.edges])


def round_from(pt, front=True):
    h = H(pt); z = Z(h)
    a, b = V[EDG[:, 0]], V[EDG[:, 1]]
    m = (a[:, 2] - z) * (b[:, 2] - z) < 0
    t = (z - a[m, 2]) / (b[m, 2] - a[m, 2]); Q = (a[m] + (b[m] - a[m]) * t[:, None])[:, :2]
    Q = Q[(np.abs(Q[:, 0]) < 0.17) & (Q[:, 0] >= 0)]
    c = np.array([0.0, Q[:, 1].mean()])
    side = (Q[:, 1] > c[1]) if front else (Q[:, 1] <= c[1])
    Q = Q[side]
    ang = np.abs(np.arctan2(Q[:, 0], (Q[:, 1] - c[1]) if front else (c[1] - Q[:, 1])))
    ta = abs(math.atan2(pt[0], (pt[1] - c[1]) if front else (c[1] - pt[1])))
    o = np.argsort(ang); Q, ang = Q[o], ang[o]
    Q = Q[ang <= ta]
    if len(Q) == 0:
        return float("nan")
    pts = np.r_[[[0.0, Q[0, 1]]], Q, [pt[:2]]]
    return 100 * float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))


def show(name, curve, hs, front=True):
    row = []
    for h in hs:
        p = curve[np.argmin([abs(H(q) - h) for q in curve])]
        row.append(f"{h}: {round_from(p, front):.1f} (x {100 * p[0]:.1f}, h {H(p):.1f})")
    print(f"OUT {name}: " + "; ".join(row))


print("OUT neckline: CF %.1f, neck point %.1f, CB %.1f (tailor 153.0, 157.3, 158.0)" % (H(neck[0]), H(front["neck"][-1]), H(neck[-1])))
top = edge[np.argmax([H(p) for p in edge])]; bot = edge[np.argmin([H(p) for p in edge])]
print(f"OUT armhole free edge: top {H(top):.1f} at x {100 * top[0]:.1f} (tailor 154.0 at 11); bottom {H(bot):.1f} at y {100 * bot[1]:.1f} (tailor 140.5, y -4.4)")
show("armhole front edge, round from CF (tailor 13.2 / 14.6 / 17.0)", np.r_[front["arm_upper_edge"], front["arm_lower_edge"]], [152, 146, 142])
show("armhole back edge, round from CB (tailor 11.8 to 14.2)", back["arm_edge"], [152, 146, 142], front=False)
show("leg front, round from CF (tailor 12-14.5 at 115, 8.3, 5.6, 3.4, 2.1)", front["leg"], [115, 111.5, 106, 100, 97])
show("leg back, round from CB (tailor 15.6, 13.1, 12.3, 10.8, 5.4)", back["leg"], [113.5, 102, 100, 98, 96], front=False)
print(f"OUT wrote {out.relative_to(ROOT)}")
