"""Harlequin Outfit, stage 3c: the Motley's gold straps and garter harness (HUM_F).

Run after create_harlequin_motley.py and create_harlequin_motley_details.py (it reads HQ_Motley, HQ_Band, HQ_Piping).

Every strap is made flat at its real size (mp_objlib.flat_strap) and then worn along a taut path:
- a path round the body is a plane section of the skin through three points, drawn taut (its convex hull), so the
  strap spans hollows (objects.md: straps are taut spans between their ends);
- a short path down the front is a straight line in the front view, taut over what stands proud of it.
Where a strap's end lies on the Motley it rides over the cloth and piping there (a ramp of RAMP), as a strap sewn on.

Pieces (collection HQ_Motley, material HQ_Motley, tags in HQ_Region):
- HQ_Straps (tag 10): two shoulder straps from the cups' tops over the shoulders, crossing between the shoulder
  blades to the back's opposite corners (the user's back A); two side straps across the side openings, no buckle
  (the user, 2026-12-01); per leg a front strap and a hip strap from the leg line to the garter ring, and a strap
  from the ring down to the clip.
- HQ_Hardware (tag 11): a rectangular ring at each cup top, a round ring on each thigh, a slider and a clip on each
  drop strap.
Sizes are read from the painted views at 1.3 px/mm [measured] or are mine where marked.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/create_harlequin_straps.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path as FsPath

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = FsPath(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001
T0 = time.time()
XLIM = 0.16

# --- sizes (mm) -------------------------------------------------------------------------------------
SHOULDER_W, SIDE_W, GARTER_W, STRAP_T = 8.0, 6.0, 8.0, 1.2      # [measured: 8-10, 6, 9-10 on the pack; thickness mine]
GAP = 1.2                                                       # off the taut skin [mine]
OVER = 1.0                                                      # off the cloth or piping a strap lies on [mine]
LAP = 6.0                                                       # a strap's end lies this far onto the cloth, over its edge and piping, as a strap sewn on (mm). Stopping 0.3 mm short of the edge
# instead (1.0.0.1) read in game as "disconnected, they don't actually connect to the leotard in spots" (the user, 2026-12-01) [mine]
JOIN_GAP, JOIN_FLARE, JOIN_LEN = 0.15, 0.35, 9.0                 # a strap grows out of the gold piping: its end is cut to the piping's outer wall (this far off it, mm),
# its top level with the piping's top, and it widens by JOIN_FLARE over its last JOIN_LEN mm. Lying on the cloth instead (LAP, 1.0.0.2) still read as
# "somewhat disconnected" when zoomed in; the user, 2026-12-01: "Rebuild them as continuations of the piping, without the extra clasps" [numbers mine]
RAMP = 0.45                                                     # a strap climbs onto the cloth at most 1 in 4 [mine]
RING_R, RING_WIRE = 11.0, 1.5                                   # the garter ring [measured: 26 across]
RING_AT = (0.104, float(dict(x[2:].split("=", 1) for x in ARGS if x.startswith("--") and "=" in x).get("ring-z", 0.945)))                                        # its centre, front view (x, z). The source's is at 1.033, in the front hip crease: rigid there it sank
# 17-20 mm into the body in sit and crouch; at 0.945 the walk and stride are clean and the sit 4 mm (the user, 2026-12-01:
# "adjust things to avoid things clipping into the body if possible")
RECT_W, RECT_H, RECT_BAR, RECT_T = 13.0, 9.0, 2.0, 1.6          # the cup's ring [mine; small in the source]
CLIP_Z = 0.847                                                  # the clip's lower end: 2 mm under the stocking band's top
SLIDER_Z = 0.895                                                # [measured: 93-94 cm]
TAG_STRAP, TAG_METAL = 10, 11

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
SECTIONS = ml.BodySections(body)


def torso_axis(z):
    return Vector((0.0, ml.poly_centroid(SECTIONS.hull(round(z, 3), XLIM))[1], z))


def tree_of(names):
    V, F = [], []
    for name in names:
        if name not in bpy.data.objects:                             # HQ_Band: painted since 1.0.0.5
            continue
        v, f = ml.world_mesh(bpy.data.objects[name], triangles=True)
        n0 = len(V)
        V += [tuple(p) for p in v]
        F += [tuple(i + n0 for i in t) for t in f]
    return BVHTree.FromPolygons(V, F, all_triangles=True)


CLOTH = tree_of(["HQ_Motley", "HQ_Band", "HQ_Piping"])
PIPE = tree_of(["HQ_Piping"])
motley = bpy.data.objects["HQ_Motley"]
me = motley.data
me.calc_loop_triangles()
_tag = me.attributes["HQ_Region"].data
SHELL = BVHTree.FromPolygons([motley.matrix_world @ v.co for v in me.vertices],
                             [tuple(t.vertices) for t in me.loop_triangles if _tag[t.polygon_index].value in (1, 2)],
                             all_triangles=True)


def shell_at(psi_deg, z, sgn):
    """The Motley's shell on the ray at psi (0 back, 90 side, 180 front) and height z, on side sgn."""
    d = ml.pdir(math.radians(psi_deg))
    loc = SHELL.ray_cast(torso_axis(z), d, 0.6)[0]
    assert loc is not None, f"no shell at psi {psi_deg}, z {z}"
    return Vector((sgn * loc.x, loc.y, loc.z))


def skin_at(psi_deg, z, sgn):
    loc = SKIN.ray_cast(torso_axis(z), ml.pdir(math.radians(psi_deg)), 0.6)[0]
    return Vector((sgn * loc.x, loc.y, loc.z))


def front(x, z, tree=SKIN):
    return tree.ray_cast(Vector((x, 0.6, z)), Vector((0, -1, 0)), 1.2)[0]


def back(x, z, tree=SKIN):
    return tree.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)), 1.2)[0]


def top_point(x):
    best = None
    for y in np.linspace(-0.12, 0.10, 111):
        loc = SKIN.ray_cast(Vector((x, float(y), 1.75)), Vector((0, 0, -1)), 0.5)[0]
        if loc is not None and loc.z < 1.62 and (best is None or loc.z > best.z):
            best = loc
    return best


# =============================================================================== paths
class Worn:
    """A taut path a flat strap is worn along: centres on the taut skin, the direction across the strap, the outward
    direction, and how far the strap is lifted at each station to ride over what lies on the skin there."""

    def __init__(self, cs, across, outs, width_mm, over):
        self.c, self.ac, self.out = cs, across, outs
        seg = [(b - a).length for a, b in zip(cs, cs[1:])]
        self.arc = np.concatenate([[0.0], np.cumsum(seg)])
        self.length = float(self.arc[-1])
        raw, cover, ctop = [], [], []
        ys = [width_mm / 2 * f for f in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        for c, ac, o in zip(cs, across, outs):
            h, cov, ct = GAP * MM, False, 0.0
            for y in ys:
                p = c + ac * (y * MM)
                t = ml.top_of([SKIN], p, o, above=0.03, below=0.012, default=None)
                if t is not None:
                    h = max(h, t + GAP * MM)                         # every point across clears the skin
                for tr in over:
                    t = ml.top_of([tr], p, o, above=0.03, below=0.004, default=None)
                    if t is not None:
                        h = max(h, t + OVER * MM)                    # and rides over the cloth and straps made before it
                t = ml.top_of([CLOTH], p, o, above=0.03, below=0.004, default=None)
                if t is not None:
                    cov, ct = True, max(ct, t)
            raw.append(h)
            cover.append(cov)
            ctop.append(ct)
        raw = np.array(raw)
        lift = raw.copy()
        for i in range(len(raw)):                                  # ramps: no steeper than RAMP either way
            lift = np.maximum(lift, raw[i] - RAMP * np.abs(self.arc - self.arc[i]))
        self.lift, self.raw, self.cover, self.ctop = lift, raw, cover, np.array(ctop)

    def free(self):
        a, b = self._free()
        return a + LAP * MM, b - LAP * MM

    def _free(self):
        """(x0, x1): the stretch between the cloth at the path's two ends. A strap is made over this stretch only, so
        its ends come out from under the cloth's edge instead of climbing onto it."""
        n = len(self.c)
        i0 = 0
        while i0 < n - 1 and self.cover[i0]:
            i0 += 1
        i1 = n - 1
        while i1 > i0 and self.cover[i1]:
            i1 -= 1
        return max(float(self.arc[i0]) - LAP * MM, 0.0), min(float(self.arc[i1]) + LAP * MM, self.length)

    def covered(self, x, y):
        """Is the piping under the strap's lane y at x? (The piping, not the cloth: the cloth's rim shows 1 mm outside the
        piping, and a strap that stopped at the rim was parted from the gold by a line of cloth.)"""
        c, ac, o, _ = self.at(x)
        return ml.top_of([PIPE], c + ac * y, o, above=0.03, below=0.006, default=None) is not None

    def join(self, end, width_mm):
        """Where the strap meets the cloth at an end (0 or 1): per lane across the strap, the place along the path where
        that lane reaches the cloth's edge (its piping's outer wall), and the lift that puts the strap's top level with
        the piping's top there."""
        f0, f1 = self._free()
        ys = np.linspace(-1.0, 1.0, 13) * (width_mm / 2 * (1 + JOIN_FLARE) + 0.5) * MM
        es, tops, hit = [], [], []
        for y in ys:
            x = (f0 + 0.02) if end == 0 else (f1 - 0.02)                 # start clear of the cloth
            x = min(max(x, 0.0), self.length)
            step = -0.0005 if end == 0 else 0.0005
            while 0.0 < x < self.length and not self.covered(x, y):
                x += step
            hit.append(0.0 < x < self.length)
            lo, hi = x - step, x                                         # lo clear, hi covered
            for _ in range(12):
                m = (lo + hi) / 2
                lo, hi = (lo, m) if self.covered(m, y) else (m, hi)
            es.append(lo - math.copysign(JOIN_GAP * MM, step))
            top = 0.0
            for d in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0):                     # the piping's top just inside its wall
                c, ac, o, _ = self.at(hi + math.copysign(d * MM, step))
                t = ml.top_of([PIPE], c + ac * y, o, above=0.03, below=0.006, default=None)
                top = max(top, t or 0.0)
            tops.append(top)
        es, hit = np.array(es), np.array(hit)
        assert hit[len(ys) // 2], "the strap's middle lane doesn't reach the piping"
        ok = np.flatnonzero(hit)
        es = np.array([es[ok[np.argmin(np.abs(ok - i))]] for i in range(len(ys))])   # a lane that misses the piping (past a corner) ends where its neighbour does
        mid = es[len(ys) // 2]
        es = np.maximum(es, mid - 0.006) if end == 0 else np.minimum(es, mid + 0.006)
        sg = 1.0 if end == 0 else -1.0                                  # where the piping bulges toward the strap (round a corner), the straight run between
        b = np.zeros(len(es))                                           # two lanes would graze it (0.1 mm at a cup's top): stand off by three times the bulge
        b[1:-1] = np.maximum(0.0, sg * (es[1:-1] - (es[:-2] + es[2:]) / 2))
        b = np.maximum(b, np.maximum(np.roll(b, 1), np.roll(b, -1)))
        es = es + sg * 3.0 * b
        dy = np.abs(ys[:, None] - ys[None, :]) * 1.3                    # nor steeper than 1.3 across the strap: round a corner of the edge (a cup's top, the
        # back's corner) a lane otherwise ran on down beside the corner and the strap's end crossed the piping there [mine]
        es = (es[None, :] - dy).max(axis=1) if end == 0 else (es[None, :] + dy).min(axis=1)                      # and no lane runs on more than 6 mm past the middle one [mine]
        return ys, es, float(np.median(np.array(tops)[hit])) - STRAP_T * MM

    def on_cloth(self, x):
        """The frame on top of the cloth at x (for hardware that sits on it)."""
        c, ac, o, _ = self.at(x)
        i = int(np.argmin(np.abs(self.arc - x)))
        return c + o * float(self.ctop[i]), ac, o.cross(ac).normalized(), o

    def at(self, x):
        x = min(max(x, 0.0), self.length - 1e-9)
        i = int(np.searchsorted(self.arc, x, side="right") - 1)
        i = min(i, len(self.c) - 2)
        f = (x - self.arc[i]) / (self.arc[i + 1] - self.arc[i])
        return (self.c[i].lerp(self.c[i + 1], f), self.ac[i].lerp(self.ac[i + 1], f).normalized(),
                self.out[i].lerp(self.out[i + 1], f).normalized(), float(self.lift[i] * (1 - f) + self.lift[i + 1] * f))

    def wear(self, q, x0=0.0, lift=0.0):
        c, ac, o, h = self.at(q.x + x0)
        return c + ac * q.y + o * (h + q.z + lift)

    def frame(self, x):
        c, ac, o, h = self.at(x)
        along = o.cross(ac).normalized()
        return c + o * h, ac, along, o


def plane_path(S, M, E, C, width_mm, over, n=260):
    """The skin's section by the plane through S, M and E, seen from C inside the body, from S through M to E,
    drawn taut."""
    N = (M - S).cross(E - S).normalized()
    C = C - N * (C - S).dot(N)
    e1 = (S - C).normalized()
    e2 = N.cross(e1)
    ang = lambda p: math.atan2((p - C).dot(e2), (p - C).dot(e1))
    aM, aE = ang(M), ang(E)
    if aM < 0:                                                     # go round the way that passes M
        e2, aM, aE = -e2, -aM, -aE
        N = -N
    if aE < aM:
        aE += math.tau
    pts = []
    for a in np.linspace(-0.03, aE + 0.03, n):
        d = e1 * math.cos(a) + e2 * math.sin(a)
        loc = SKIN.ray_cast(C, d, 0.6)[0]
        if loc is not None:
            r = (loc - C).length
            pts.append((r * math.cos(a), r * math.sin(a)))
    hull = ob.hull2d(pts + [(0.0, 0.0)])
    cs, outs = [], []
    for a in np.linspace(0.0, aE, n):
        r = ob.ray_hull(hull, a)
        cs.append(C + (e1 * math.cos(a) + e2 * math.sin(a)) * r)
    # The strap lies flat on the body: outward is the skin's own normal there (square to the path, averaged along it),
    # and across is square to both. With the plane's normal as "across" the strap stood on edge wherever the plane cut the
    # body at a slant: one edge dug in, the other needed 13-15 mm of lift, and its end stood out as a tab at the hip.
    raw_n = []
    for i in range(len(cs)):
        t = (cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]).normalized()
        ns = SKIN.find_nearest(cs[i])[1]
        if ns.dot(cs[i] - C) < 0:
            ns = -ns
        ns = ns - t * ns.dot(t)
        raw_n.append(ns.normalized() if ns.length > 1e-6 else t.cross(N).normalized())
    acr = []
    for i in range(len(cs)):
        t = (cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]).normalized()
        o = sum((raw_n[k] for k in range(max(i - 6, 0), min(i + 7, len(cs)))), Vector()).normalized()
        o = (o - t * o.dot(t)).normalized()
        a_ = t.cross(o).normalized()
        outs.append(o)
        acr.append(a_ if a_.dot(N) > 0 else -a_)
    return Worn(cs, acr, outs, width_mm, over)


def front_path(P0, P1, width_mm, over, n=120, cast=front):
    """A taut line from P0 to P1 as the front (or back) view sees it: straight in (x, z), lifted in y over the skin."""
    sgn = 1.0 if cast is front else -1.0
    xs, zs = np.linspace(P0.x, P1.x, n), np.linspace(P0.z, P1.z, n)
    L = math.hypot(P1.x - P0.x, P1.z - P0.z)
    t = np.linspace(0.0, L, n)
    ys = [sgn * cast(float(x), float(z)).y for x, z in zip(xs, zs)]
    hull = []
    for q in zip(t, ys):                                           # upper hull along the line
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (q[1] - hull[-2][1])
                                  - (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-2][0])) >= 0:
            hull.pop()
        hull.append(q)
    yh = np.interp(t, [h[0] for h in hull], [h[1] for h in hull])
    cs = [Vector((float(x), sgn * float(y), float(z))) for x, y, z in zip(xs, yh, zs)]
    line = Vector((P1.x - P0.x, 0.0, P1.z - P0.z)).normalized()
    across = Vector((0, sgn, 0)).cross(line).normalized()
    outs = []
    for i in range(n):
        tg = (cs[min(i + 1, n - 1)] - cs[max(i - 1, 0)]).normalized()
        o = across.cross(tg).normalized()
        outs.append(o if o.y * sgn > 0 else -o)
    return Worn(cs, [across] * n, outs, width_mm, over)


# =============================================================================== parts
def wire(curve, r, tag, sec=8):
    """A round wire of radius r swept round a closed curve of (a, b) mm points in the plane c = 0."""
    pts = np.array(curve, float)
    n = len(pts)
    tan = np.roll(pts, -1, 0) - np.roll(pts, 1, 0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    out = np.stack([tan[:, 1], -tan[:, 0]], 1)
    rings = [[Vector((pts[i, 0] + out[i, 0] * r * math.cos(math.tau * k / sec),
                      pts[i, 1] + out[i, 1] * r * math.cos(math.tau * k / sec),
                      r * math.sin(math.tau * k / sec))) * MM for k in range(sec)] for i in range(n)]
    part = ml.Part()
    for i in range(n):
        j = (i + 1) % n
        c = Vector((pts[i, 0], pts[i, 1], 0)) * MM
        for k in range(sec):
            m = (k + 1) % sec
            ob.quad(part, [rings[i][k], rings[j][k], rings[j][m], rings[i][m]], (rings[i][k] + rings[i][m]) / 2 - c, tag)
    return part


def placed(part, o, r, u, n):
    out = ml.Part()
    out.add([o + r * v.x + u * v.y + n * v.z for v in part.verts], part.faces, part.tags)
    return out


def strap_on(path, width, x0=None, x1=None, tip=0.0):
    """A flat strap worn along path. An end given (x0, x1: metres along the path) is cut square there; an end left None
    grows out of the cloth's piping (Worn.join). Returns the part and the (x0, x1) of its middle lane."""
    j0 = path.join(0, width) if x0 is None else None
    j1 = path.join(1, width) if x1 is None else None
    mid = lambda j: float(np.interp(0.0, j[0], j[1]))
    a0 = mid(j0) if j0 else x0
    a1 = mid(j1) if j1 else x1
    L = a1 - a0
    D = min(0.025, L / 3)
    flat = ob.flat_strap(L / MM, width, STRAP_T, TAG_STRAP, TAG_STRAP, tip_mm=tip, step_mm=3.0, rows=9, ease_mm=0.3)

    def wear(q):
        d0 = q.x if j0 else 1.0
        d1 = (L - q.x) if j1 else 1.0
        d = min(d0, d1)
        y = q.y * (1 + JOIN_FLARE * (1 - min(d / (JOIN_LEN * MM), 1.0)) ** 2)
        x = a0 + q.x
        if j0 and q.x < D:
            s_ = float(np.interp(y, j0[0], j0[1]))
            x = s_ + (q.x / D) * (a0 + D - s_)
        if j1 and q.x > L - D:
            t_ = float(np.interp(y, j1[0], j1[1]))
            x = t_ - ((L - q.x) / D) * (t_ - (a1 - D))
        c, ac, o, h = path.at(x)
        for j, dj in ((j0, d0), (j1, d1)):
            if j:
                h = max(h, j[2] - RAMP * 0.6 * dj)
        return c + ac * y + o * (h + q.z)
    return ob.worn(flat, wear), (a0, a1)


def settle(make, what, step=0.3, most=8.0):
    """make(lift_mm) -> Part. Lift it until it cuts nothing made so far (the cloth, the straps). Returns the part."""
    lift = 0.0
    while True:
        part = make(lift)
        tris = [t for f in part.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]
        tr = BVHTree.FromPolygons([tuple(v) for v in part.verts], tris, all_triangles=True)
        if lift >= most or not any(tr.overlap(o) for o in [CLOTH] + built):
            SETTLED[what] = round(lift, 1)
            return part
        lift += step


def clasp(path, x, width, what):
    """A flat rectangular ring over a strap at x. Only the cups have one [source]; a clasp at every join was modelled and
    dropped (the user, 2026-12-01: "without the extra clasps")."""
    c, ac, al, o = path.frame(x)
    metal.extend(settle(lambda L: placed(ob.flat_frame(width + 5.0, RECT_H, RECT_BAR, RECT_T, 0.0, TAG_METAL),
                                         c + o * ((STRAP_T + 0.3 + L) * MM), ac, al, o), what))


SETTLED = {}
straps, metal = ml.Part(), ml.Part()
report = {}
over = []                                                          # straps no longer lie on the cloth: they end at its piping
built = []                                                         # trees of straps already made, for later ones to ride over


def add_strap(part):
    straps.extend(part)
    tris = [t for f in part.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]
    built.append(BVHTree.FromPolygons([tuple(v) for v in part.verts], tris, all_triangles=True))


for sgn, side in ((1, "left"), (-1, "right")):
    # ---- the shoulder strap: cup top, over the shoulder, across the back to the opposite corner
    S = front(sgn * 0.098, 1.463, SHELL)
    M = top_point(sgn * 0.102)
    E = shell_at(53, 1.207, -sgn)
    path = plane_path(S, M, E, (S + E) / 2, SHOULDER_W, over + built)
    part, (e0, e1) = strap_on(path, SHOULDER_W)
    add_strap(part)
    # the cup's ring: a flat rectangular frame over the strap just above the cup's top [source]
    clasp(path, e0 + 9.0 * MM, SHOULDER_W, f"cup ring {side}")
    report[f"shoulder {side}"] = {"length_mm": round(path.length / MM), "lift_mm": [round(float(path.lift.min()) / MM, 2), round(float(path.lift.max()) / MM, 2)],
                                  "top_z": round(max(p.z for p in path.c), 4)}

    # ---- the side strap across the side opening
    S = shell_at(114, 1.292, sgn)
    M = skin_at(86, 1.252, sgn)
    E = shell_at(54, 1.203, sgn)
    path = plane_path(S, M, E, torso_axis(1.25), SIDE_W, over + built)
    add_strap(strap_on(path, SIDE_W)[0])
    report[f"side {side}"] = {"length_mm": round(path.length / MM), "lift_mm": [round(float(path.lift.min()) / MM, 2), round(float(path.lift.max()) / MM, 2)]}

    # ---- the garter: a ring on the front of the thigh, three straps from it
    rc_skin = front(sgn * RING_AT[0], RING_AT[1])
    start = RING_R + 0.3                                           # straps start this far from the ring's centre (mm)
    # front strap: up and in to the leg line
    P1 = Vector((sgn * 0.074, 0.0, 1.074))
    fp = front_path(Vector((rc_skin.x, 0, rc_skin.z)), P1, GARTER_W, over + built)
    add_strap(strap_on(fp, GARTER_W, x0=start * MM)[0])
    # hip strap: up and out round the hip to the back of the leg line
    # It meets the cloth at the hip band, just behind the side, crossing the leg line squarely. Ending at the back of the
    # leg line (the first build) it ran alongside that edge for 8 cm, half on the cloth, and stood up to 15 mm proud.
    Eb = shell_at(78, 1.152, sgn)
    Mh = skin_at(125, 1.04, sgn)
    hp = plane_path(rc_skin, Mh, Eb, Vector((sgn * 0.085, 0.0, 1.05)), GARTER_W, over + built)
    add_strap(strap_on(hp, GARTER_W, x0=start * MM)[0])
    # drop strap: straight down to the clip
    P2 = Vector((sgn * 0.101, 0.0, CLIP_Z))
    dp = front_path(Vector((rc_skin.x, 0, rc_skin.z)), P2, GARTER_W, over + built)
    add_strap(strap_on(dp, GARTER_W, x0=start * MM, x1=dp.length)[0])
    # the ring, lying over the three strap ends
    c, ac, al, o = dp.frame(0.0)
    up = -al if al.z < 0 else al
    ring_c = [(RING_R * math.cos(math.tau * k / 36), RING_R * math.sin(math.tau * k / 36)) for k in range(36)]
    rc = c + o * ((STRAP_T + 0.4 + RING_WIRE) * MM)
    metal.extend(settle(lambda L, rc=rc, o=o, up=up: placed(wire(ring_c, RING_WIRE, TAG_METAL), rc + o * (L * MM), o.cross(up).normalized(), up, o),
                        f"garter ring {side}"))
    # the slider and the clip on the drop strap
    xs_ = (rc_skin.z - SLIDER_Z) / max((rc_skin.z - P2.z), 1e-9) * dp.length
    c, ac, al, o = dp.frame(xs_)
    metal.extend(settle(lambda L, c=c, ac=ac, al=al, o=o: placed(ob.flat_frame(GARTER_W + 5.0, 7.0, 1.8, 1.4, 0.0, TAG_METAL),
                                                              c + o * ((STRAP_T + 0.3 + L) * MM), ac, al, o), f"slider {side}"))
    clip = ob.flat_strap(15.0, GARTER_W + 3.0, 2.2, TAG_METAL, TAG_METAL, tip_mm=6.0, step_mm=2.0, ease_mm=0.6)
    metal.extend(settle(lambda L, dp=dp: ob.worn(clip, lambda q: dp.wear(q, x0=dp.length - 15.2 * MM, lift=(STRAP_T + 0.25 + L) * MM)),
                        f"clip {side}"))
    report[f"garter {side}"] = {"ring": [round(v, 4) for v in rc], "front_mm": round(fp.length / MM), "hip_mm": round(hp.length / MM),
                                "drop_mm": round(dp.length / MM), "hip_lift_mm": [round(float(hp.lift.min()) / MM, 2), round(float(hp.lift.max()) / MM, 2)]}

ob.weld(straps)
ob.weld(metal)
s_obj, s_tris = ml.make_object("HQ_Straps", straps, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=50)
m_obj, m_tris = ml.make_object("HQ_Hardware", metal, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=50)

meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("HQ_Motley", "HQ_Band", "HQ_Piping", "HQ_Straps", "HQ_Hardware") if n in bpy.data.objects}
own, between = ml.crossings(meshes)
body_x = {n: len(BVHTree.FromPolygons(*meshes[n], all_triangles=True).overlap(SKIN)) for n in ("HQ_Straps", "HQ_Hardware")}
report["hardware_lifts_mm"] = SETTLED
report["triangles"] = {"straps": s_tris, "hardware": m_tris}
report["self_crossings"] = own
report["crossings_between"] = {f"{a}|{b}": n for (a, b), n in between.items()} if isinstance(between, dict) else between
report["crossings_with_body"] = str(body_x)
(ROOT / "projects/harlequin/review/stage3c-straps.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
for k, v in report.items():
    print("OUT", k, v)
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
