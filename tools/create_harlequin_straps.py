"""Harlequin Outfit, stage 3c: the Motley's gold straps and garter harness (HUM_F).

Run after create_harlequin_motley.py and create_harlequin_motley_details.py (it reads HQ_Motley, HQ_Band, HQ_Piping).

Every strap is made flat at its real size (mp_objlib.flat_strap) and then worn along a taut path:
- a path round the body is a plane section of the skin through three points, drawn taut (its convex hull), so the
  strap spans hollows (objects.md: straps are taut spans between their ends);
- a short path down the front is a straight line in the front view, taut over what stands proud of it.
Where a strap's end lies on the Motley it rides over the cloth and piping there (a ramp of RAMP), as a strap sewn on.

Pieces (collection HQ_Motley, material HQ_Motley, tags in HQ_Region):
- HQ_Straps (tag 10): two shoulder straps from the cups' tops over the shoulders, crossing between the shoulder
  blades to the back's opposite corners (the user's back A), each through a connector ring over its cup (a short tab
  from the cup's piping looped round its lower bar, the strap round its upper bar); two side straps across the side
  openings, no buckle (the user, 2026-12-01); per leg a front strap and a hip strap from the leg line, looped round the
  garter ring, and a drop strap from the ring through a connector ring to the clip, looped at each. Every strap has
  an underside; every loop wraps its bar and is stitched back on itself (since 2026-12-06, the garment review).
- HQ_Hardware (tag 11): wire loops: a connector ring at each cup and a round ring on each thigh.
- HQ_Garter (collection HQ_Motley, material HQ_Motley): per leg the drop strap from the thigh ring (its loop round
  the ring) through a connector ring to the clip on the stocking's welt, the connector ring, the clip and the clip's
  button under the stocking (tags 10, 11, 14 as above). A separate object only so that skin_harlequin_motley.py can
  weight the clips to the welt; exported with the Motley. In the shoes item 1.0.0.20-1.0.0.22 (with a thigh band
  1.0.0.21-22 to hold the harness without the stockings); back in the Motley from 1.0.0.23, the user, 2026-12-07: "we'll
  accept that these items go together and aren't meant to split apart". --thigh-band=1 builds the band again.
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
RING_R, RING_WIRE = 11.0, 1.0                                   # the garter ring [measured: 26 across; a 2 mm wire, mine (1.5 through 1.0.0.15)]
RING_AT = (0.104, float(dict(x[2:].split("=", 1) for x in ARGS if x.startswith("--") and "=" in x).get("ring-z", 0.945)))                                        # its centre, front view (x, z). The source's is at 1.033, in the front hip crease: rigid there it sank
# 17-20 mm into the body in sit and crouch; at 0.945 the walk and stride are clean and the sit 4 mm (the user, 2026-12-01:
# "adjust things to avoid things clipping into the body if possible")
# Every strap end is looped round a bar and stitched back on itself (garment review, 2026-12-06: through 1.0.0.15 the
# garter straps butted the ring's rim or stopped short of it, the sliders and the cup's ring were frames laid on the
# straps, and the clip stopped at the stocking's edge). Each piece of hardware is a wire loop: the garter ring, a
# connector ring at each cup and on each drop strap (where the slider was), and the clip, a wire loop over the stocking's
# welt with the stocking pushed over its button [sizes mine]
CLR, END_LEN, LEAD = 0.15, 5.0, 4.0                             # a strap off the bar it wraps; its end stitched back this far; the stretch before a bar built with the loop (mm)
ROWS, EASE = 5, 0.3                                             # lanes across a strap, its long edges rounded (9 through 1.0.0.15; with an underside 5 do: the inner lanes are flat)
CONN_W, CONN_H, CONN_CORNER, CONN_WIRE = 14.0, 7.0, 2.5, 0.9     # a connector ring: across, along (bar to bar), corner, wire (mm): its bars straight past the strap's edges
CLIP_W, CLIP_H, CLIP_CORNER, CLIP_WIRE = 14.0, 13.0, 2.5, 0.8    # the clip's loop
CLIP_TOP_Z = 0.852                                              # the clip's top bar: 3 mm over the welt's crown (0.849); its loop runs 13 mm down the welt
BUTTON_R, BUTTON_H = 2.0, 1.1                                   # the clip's button, in the loop's window
CUP_RING_AT = 14.0                                              # the cup's connector ring, along the shoulder strap from the piping (mm)
SLIDER_Z = 0.895                                                # the drop strap's connector [measured: 93-94 cm]
_OPT = dict(x[2:].split("=", 1) for x in ARGS if x.startswith("--") and "=" in x)
# The hip strap's middle point round the hip. At psi 125, z 1.04 (through 1.0.0.15) it left the ring 31 degrees from the
# front strap, and their loops overlapped on the ring; two 8 mm straps looped round an 11 mm ring need about 55. At 112,
# 1.06 it leaves at 49 degrees, 55 from the front strap, and bends round the hip at most 14 degrees per 8 stations seen
# from the front, against 23 through 1.0.0.15 (a sweep of ten, 2026-12-06) [mine]
HIP_PSI, HIP_Z = float(_OPT.get("hip-psi", 112)), float(_OPT.get("hip-z", 1.06))
# The thigh band (since 1.0.0.21; the user, 2026-12-07, of the harness worn without the stockings: "this bothers me. I
# think we need to add a thigh band"): with the drop strap gone to the stockings item, nothing held the ring down. A
# strap GARTER_W wide round the thigh, both ends looped round the ring, in the plane through the ring and a point under
# the seat (BAND_BACK_Z, below the buttock's fold) [mine]; the thighs are 20-26 mm apart at the ring's height.
THIGH_BAND = _OPT.get("thigh-band", "0") == "1"                 # off from 1.0.0.23 (the garter is back in the Motley)
BAND_BACK_Z = float(_OPT.get("band-back-z", 0.905))
BAND_DROP = float(_OPT.get("band-drop", 1.5))   # the band's centre line under the ring's centre (mm): its ends meet the ring at about -6 and -170 degrees, clear of the hip strap's loop at 49 (at 0 their loops crossed; at 6 the band ran over the drop strap; 1.5 is the least with neither) [mine]
TAG_STRAP, TAG_METAL = 10, 11
TAG_DOME = 14                                                   # the stocking pushed over a clip's button: painted as the stocking, not as metal

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
THIGH = {s_: BVHTree.FromPolygons([tuple(v) for v in BV], [f for f in BF if all(BV[i][0] * s_ > 0.003 and 0.80 < BV[i][2] < 1.0 for i in f)],
                                  all_triangles=True) for s_ in (1, -1)}      # each thigh alone, for the thigh band's path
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

    def __init__(self, cs, across, outs, width_mm, over, skin=None):
        skin = skin or SKIN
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
                t = ml.top_of([skin], p, o, above=0.03, below=0.012, default=None)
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


def plane_path(S, M, E, C, width_mm, over, n=260, tree=None):
    """The skin's section by the plane through S, M and E, seen from C inside the body, from S through M to E,
    drawn taut. tree: the skin to section (default all of it; one thigh for the thigh band, which otherwise took in the
    other leg and the seat)."""
    tree = tree or SKIN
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
        loc = tree.ray_cast(C, d, 0.6)[0]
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
        ns = tree.find_nearest(cs[i])[1]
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
    return Worn(cs, acr, outs, width_mm, over, skin=tree)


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


def flat_closed(length_mm, width_mm, walls, step_mm=3.0):
    """mp_objlib.flat_strap with its underside (garment review, 2026-12-06: through 1.0.0.15 the straps had none, and it
    showed where they stand off the skin), and only the end walls asked for: an end that runs on into a loop has none."""
    xs = np.linspace(0.0, length_mm, max(2, int(round(length_mm / step_mm)) + 1))
    ys = [(2 * k / (ROWS - 1) - 1) * width_mm / 2 for k in range(ROWS)]
    top = [[Vector((x, y, STRAP_T - (EASE if k in (0, ROWS - 1) else 0.0))) * MM for k, y in enumerate(ys)] for x in xs]
    bot = [[Vector((x, y, 0.0)) * MM for y in ys] for x in xs]
    part = ob.slab(top, bot, TAG_STRAP, TAG_STRAP, walls=walls)
    part.extend(ob.slab(bot, top, TAG_STRAP, TAG_STRAP, walls=""))
    return part


def strap_on(path, width, x0=None, x1=None, open0=False, open1=False):
    """A flat strap worn along path. An end given (x0, x1: metres along the path) is cut square there (open: no end wall,
    a loop runs on from it); an end left None grows out of the cloth's piping (Worn.join). Returns the part, the (x0, x1)
    of its middle lane, and its wear (flat point -> worn point, also past its ends)."""
    j0 = path.join(0, width) if x0 is None else None
    j1 = path.join(1, width) if x1 is None else None
    mid = lambda j: float(np.interp(0.0, j[0], j[1]))
    a0 = mid(j0) if j0 else x0
    a1 = mid(j1) if j1 else x1
    L = a1 - a0
    D = min(0.025, L / 3)
    flat = flat_closed(L / MM, width, "01" + ("" if open0 else "2") + ("" if open1 else "3"))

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
    return ob.worn(flat, wear), (a0, a1), wear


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


class Hoop:
    """A wire loop: its middle line a closed curve of (a, b) points (mm) in its plane (origin O, axes ea, eb, normal n),
    its wire of radius rb (mm)."""

    def __init__(self, curve, O, ea, eb, n, rb):
        self.curve, self.O, self.ea, self.eb, self.n, self.rb = curve, O, ea, eb, n, rb

    def local(self, P):
        d = P - self.O
        return d.dot(self.ea) / MM, d.dot(self.eb) / MM

    def point(self, a, b):
        return self.O + self.ea * (a * MM) + self.eb * (b * MM)

    def part(self):
        return placed(wire(self.curve, self.rb, TAG_METAL, sec=6), self.O, self.ea, self.eb, self.n)   # 6 sides for a 1.6-2 mm wire


def circle(r, n=32):
    return [(r * math.cos(math.tau * k / n), r * math.sin(math.tau * k / n)) for k in range(n)]


def rounded_rect(w, h, rc, n=4):
    """A rectangle's middle line, w across (a) and h along (b), corners of radius rc, its straight runs in steps."""
    pts = []
    corners = ((w / 2 - rc, h / 2 - rc, 0.0), (-w / 2 + rc, h / 2 - rc, 90.0), (-w / 2 + rc, -h / 2 + rc, 180.0),
               (w / 2 - rc, -h / 2 + rc, 270.0))
    for i, (cx, cy, a0) in enumerate(corners):
        arc = [(cx + rc * math.cos(math.radians(a0 + 90.0 * k / n)), cy + rc * math.sin(math.radians(a0 + 90.0 * k / n)))
               for k in range(n + 1)]
        pts += arc
        nx_, ny_, na = corners[(i + 1) % 4]
        nxt = (nx_ + rc * math.cos(math.radians(na)), ny_ + rc * math.sin(math.radians(na)))
        last = arc[-1]
        pts += [(last[0] + (nxt[0] - last[0]) * k / 2, last[1] + (nxt[1] - last[1]) * k / 2) for k in range(1, 2)]
    return pts


def lanes(width):
    return [(2 * k / (ROWS - 1) - 1) * width / 2 * MM for k in range(ROWS)]


def path_dir(path, x):
    """The path's direction (unit, toward larger x) at x."""
    d = path.at(min(x + 0.5 * MM, path.length))[0] - path.at(max(x - 0.5 * MM, 0.0))[0]
    return d.normalized()


def path_hy(path, P, x):
    """P's height over the path and its place across it, at x."""
    c, ac, o, _ = path.at(x)
    return (P - c).dot(o), (P - c).dot(ac)


def round_bar(radius):
    f = lambda a_, b_: math.hypot(a_, b_) - radius            # noqa: E731
    f.radius, f.b0 = radius, None
    return f


def straight_bar(b0):
    f = lambda a_, b_: b_ - b0                                  # noqa: E731
    f.radius, f.b0 = None, b0
    return f


def snap(f, a_, b_):
    """The nearest point of the bar's middle line to (a, b)."""
    if f.radius:
        r = math.hypot(a_, b_)
        return a_ * f.radius / r, b_ * f.radius / r
    return a_, f.b0


def bar_on(path, hoop, f, y, x_lo, x_hi):
    """Where the lane y (metres across the path) passes the hoop's bar (the zero of f(a, b)) between x_lo and x_hi: the
    place along the path, and the wire's middle there as a height over the path."""
    def g(x):
        c, ac, o, _ = path.at(x)
        P = c + ac * y
        if getattr(path, "lifted_bars", False):                     # up the path's normal to the hoop's plane, not straight onto it: where
            P = P + o * ((hoop.O - P).dot(hoop.n) / o.dot(hoop.n))  # the hoop tilts from the skin (the thigh band's inner end) the two differ by mm
        a_, b_ = hoop.local(P)
        return f(a_, b_), a_, b_
    lo, hi = x_lo, x_hi
    glo = g(lo)[0]
    assert glo * g(hi)[0] < 0, "the lane doesn't cross the bar"
    for _ in range(40):
        m = (lo + hi) / 2
        if (g(m)[0] < 0) == (glo < 0):
            lo = m
        else:
            hi = m
    x = (lo + hi) / 2
    _, a_, b_ = g(x)
    return x, path_hy(path, hoop.point(*snap(f, a_, b_)), x)[0]


def bottom_of(path, a0, wear):
    """The strap's underside as worn: (x, flat lane) -> (height over the path, place across it)."""
    return lambda x, yf: path_hy(path, wear(Vector((x - a0, yf, 0.0))), x)      # noqa: E731


def bar_need(path, hoop, f, width, x_nom, bottom):
    """How much further the hoop must rise (m) for its bar to clear the strap passing under it, on every lane."""
    need = -1.0
    rr = (hoop.rb + CLR + getattr(path, "extra_clr", 0.0) + STRAP_T / 2) * MM
    for yf in lanes(width):
        xb, hb = bar_on(path, hoop, f, bottom(x_nom, yf)[1], x_nom - 6 * MM, x_nom + 6 * MM)
        lift = max(bottom(xb + d * MM, yf)[0] for d in (-1.5, -0.75, 0.0, 0.75, 1.5))
        need = max(need, lift + STRAP_T * MM / 2 + rr - hb)
    return need


def lead_for(path, hoop, f, width, x_nom, sgn, bottom):
    """How long a lead the loop needs before its bar (m): from the cut, every lane ramps (RAMP) up to pass under the bar."""
    rr = (hoop.rb + CLR + getattr(path, "extra_clr", 0.0) + STRAP_T / 2) * MM
    bars = []
    for yf in lanes(width):
        xb, hb = bar_on(path, hoop, f, bottom(x_nom, yf)[1], x_nom - 6 * MM, x_nom + 6 * MM)
        bars.append((yf, xb, hb))
    L = LEAD * MM
    while L < 40 * MM:
        xc = x_nom + sgn * L
        if all(hb - rr - RAMP * abs(xc - xb) <= bottom(xc, yf)[0] + STRAP_T * MM / 2 - 0.02 * MM for yf, xb, hb in bars):
            return L + (2 * MM if L > LEAD * MM else 0.0)           # a lead that had to grow, 2 mm more: the climb starts inside the loop, not at the cut
        L += 0.5 * MM
    raise AssertionError("no lead reaches the bar")


def prov(path, width, **kw):
    """A strap's underside, from a first cut of it (its wear runs on past its ends)."""
    _, (a0, _), wear = strap_on(path, width, **kw)
    return bottom_of(path, a0, wear)


def loop_end(path, hoop, f, width, wear, a0, xc, x_nom, sgn, what):
    """The strap's end looped round the hoop's bar: from the cut at xc (where the main strap ends, open) under the bar,
    round it and back over itself for END_LEN, its end stitched there. sgn: +1 when the strap's body runs on past the
    bar to larger x, -1 when it lies before it."""
    rr = (hoop.rb + CLR + getattr(path, "extra_clr", 0.0) + STRAP_T / 2) * MM
    T = STRAP_T * MM
    outer, inner = [], []
    for k, yf in enumerate(lanes(width)):
        def main(x, yf=yf):
            return path_hy(path, wear(Vector((x - a0, yf, 0.0))), x)              # (bottom height, across)
        xb, hb = bar_on(path, hoop, f, main(xc)[1], x_nom - 6 * MM, x_nom + 6 * MM)

        def hA(x, main=main, xb=xb, hb=hb):
            return max(main(x)[0] + T / 2, hb - rr - RAMP * abs(x - xb))
        assert abs(hA(xc) - (main(xc)[0] + T / 2)) < 1e-6, f"{what}: the lead is too short to reach the bar"
        assert main(xb)[0] + T / 2 <= hb - rr + 1e-6, f"{what}: the bar sits on the strap"
        pts = [(x, hA(x), main(x)[1]) for x in np.linspace(xc, xb, 7)]
        pts += [(xb - sgn * rr * math.cos(ph), hb + rr * math.sin(ph), main(xb)[1])
                for ph in np.linspace(-math.pi / 2, math.pi / 2, 13)[1:]]
        for x in np.linspace(xb, xb + sgn * END_LEN * MM, 9)[1:]:
            pts.append((x, max(hA(x) + T + 0.3 * MM, hb + rr - 0.55 * max(0.0, abs(x - xb) - hoop.rb * MM)), main(x)[1]))
        o_row, i_row = [], []
        n_pts = len(pts)
        for i, (x, h, y) in enumerate(pts):
            if i < 7:                                               # the lead, as the main strap: its thickness along the path's normal
                nx, nh = 0.0, -1.0
            elif i >= n_pts - 8:                                    # the stitched end, likewise
                nx, nh = 0.0, 1.0
            else:
                x0_, h0_ = pts[i - 1][:2]
                x1_, h1_ = pts[min(i + 1, n_pts - 1)][:2]
                tx, th = x1_ - x0_, h1_ - h0_
                ln = math.hypot(tx, th)
                nx, nh = -th / ln * sgn, tx / ln * sgn              # the side away from the bar
            edge = k in (0, ROWS - 1)
            e_out = e_in = 0.0
            if i < 7 and edge:
                e_in = EASE * MM * (1 - i / 6)                      # before the bar, its top (the side toward the bar) keeps the strap's rounded edge
            elif i >= n_pts - 8 and edge:
                e_out = EASE * MM * (i - (n_pts - 9)) / 8
            c, ac, o, _ = path.at(x)
            t3 = path_dir(path, x)
            base = c + ac * y + o * h
            o_row.append(base + (o * nh + t3 * nx) * (T / 2 - e_out))
            i_row.append(base - (o * nh + t3 * nx) * (T / 2 - e_in))
        outer.append(o_row)
        inner.append(i_row)
    og = [[outer[k][i] for k in range(ROWS)] for i in range(len(outer[0]))]
    ig = [[inner[k][i] for k in range(ROWS)] for i in range(len(inner[0]))]
    part = ob.slab(og, ig, TAG_STRAP, TAG_STRAP, walls="013")
    part.extend(ob.slab(ig, og, TAG_STRAP, TAG_STRAP, walls=""))
    return part


def strap_hoop_frame(path, x):
    c, ac, o, h = path.at(x)
    al = path_dir(path, x)
    al = (al - o * al.dot(o)).normalized()
    ea = (ac - o * ac.dot(o) - al * ac.dot(al)).normalized()
    return c + o * h, ea, al, o


def place_hoop(make, ends, most=12 * MM):
    """make(lift) -> Hoop. Lift it along its normal until each strap end's bar clears that strap (bar_need <= 0)."""
    lift = 0.0
    while lift < most:
        hp = make(lift)
        need = max(bar_need(p, hp, f, w, x, bt) for p, f, w, x, bt in ends)
        if need <= 0.0:
            return hp, lift
        lift += max(0.02 * MM, need)
    raise AssertionError("the hoop never clears its straps")


def dome(C, n, r, h, seg=16, rings=4, tag=TAG_METAL):
    """A button: a low spherical cap of base radius r and height h on C, facing n, its base closed."""
    u = n.orthogonal().normalized()
    v = n.cross(u)
    R_ = (r * r + h * h) / (2 * h)
    part = ml.Part()
    rows = []
    for i in range(rings + 1):
        rr_ = r * (1 - i / rings)
        z = math.sqrt(max(R_ * R_ - rr_ * rr_, 0.0)) - (R_ - h)
        rows.append([C + (u * math.cos(math.tau * k / seg) + v * math.sin(math.tau * k / seg)) * rr_ + n * z for k in range(seg)])
    for i in range(rings):
        for k in range(seg):
            k1 = (k + 1) % seg
            if i == rings - 1:
                ob.quad(part, [rows[i][k], rows[i][k1], rows[i + 1][0]], n, tag)
            else:
                ob.quad(part, [rows[i][k], rows[i][k1], rows[i + 1][k1], rows[i + 1][k]], n, tag)
    for k in range(1, seg - 1):
        ob.quad(part, [rows[0][0], rows[0][k], rows[0][k + 1]], -n, tag)
    return part


SETTLED = {}
straps, metal = ml.Part(), ml.Part()
garter = ml.Part()                                                 # the drop straps and their hardware (HQ_Garter, in the Motley)
report = {}
over = []                                                          # straps no longer lie on the cloth: they end at its piping
built = []                                                         # trees of straps already made, for later ones to ride over
band_trees = set()                                                 # the thigh bands' own: the other thigh's band is no strap to ride over (it lifted the right band 30 mm)
STOCK = tree_of(["HQ_Stocking"]) if "HQ_Stocking" in bpy.data.objects else None


def add_strap(part, to=None, band=False):
    (straps if to is None else to).extend(part)
    tris = [t for f in part.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]
    built.append(BVHTree.FromPolygons([tuple(v) for v in part.verts], tris, all_triangles=True))
    if band:
        band_trees.add(id(built[-1]))
    return built[-1]


def connector(path, x_mid, width, bars, flip=False):
    """A connector ring across the strap at x_mid: two straight bars CONN_H apart joined by round corners. bars: (f, x,
    sgn, bottom) for each strap end looped round it."""
    def make(lift):
        P, ea, al, o = strap_hoop_frame(path, x_mid)
        return Hoop(rounded_rect(CONN_W, CONN_H, CONN_CORNER), P + o * lift, ea, -al if flip else al, o, CONN_WIRE)
    return place_hoop(make, [(path, f, width, x, bt) for f, x, _, bt in bars])


for sgn, side in ((1, "left"), (-1, "right")):
    # ---- the shoulder strap: cup top, over the shoulder, across the back to the opposite corner, through a connector ring
    # over the cup: a short tab from the cup's piping looped round its lower bar, the strap looped round its upper bar
    S = front(sgn * 0.098, 1.463, SHELL)
    M = top_point(sgn * 0.102)
    E = shell_at(53, 1.207, -sgn)
    path = plane_path(S, M, E, (S + E) / 2, SHOULDER_W, over + built)
    j0 = path.join(0, SHOULDER_W)
    e0 = float(np.interp(0.0, j0[0], j0[1]))
    xr = e0 + CUP_RING_AT * MM
    xb1, xb2 = xr - CONN_H / 2 * MM, xr + CONN_H / 2 * MM
    bt1 = prov(path, SHOULDER_W, x1=xb1 - LEAD * MM, open1=True)
    bt2 = prov(path, SHOULDER_W, x0=xb2 + LEAD * MM, open0=True)
    bars = [(straight_bar(-CONN_H / 2), xb1, -1, bt1), (straight_bar(CONN_H / 2), xb2, 1, bt2)]
    hp, lift = connector(path, xr, SHOULDER_W, bars)
    SETTLED[f"cup ring {side}"] = round(lift / MM, 2)
    lead1 = lead_for(path, hp, bars[0][0], SHOULDER_W, xb1, -1, bt1)
    lead2 = lead_for(path, hp, bars[1][0], SHOULDER_W, xb2, 1, bt2)
    tab, (t0, t1), tw = strap_on(path, SHOULDER_W, x1=xb1 - lead1, open1=True)
    add_strap(tab)
    add_strap(loop_end(path, hp, bars[0][0], SHOULDER_W, tw, t0, xb1 - lead1, xb1, -1, f"cup tab {side}"))
    up_, (u0, u1), uw = strap_on(path, SHOULDER_W, x0=xb2 + lead2, open0=True)
    add_strap(up_)
    add_strap(loop_end(path, hp, bars[1][0], SHOULDER_W, uw, u0, xb2 + lead2, xb2, 1, f"shoulder {side}"))
    metal.extend(hp.part())
    report[f"shoulder {side}"] = {"length_mm": round(path.length / MM), "lift_mm": [round(float(path.lift.min()) / MM, 2), round(float(path.lift.max()) / MM, 2)],
                                  "top_z": round(max(p.z for p in path.c), 4), "cup_ring_from_piping_mm": CUP_RING_AT,
                                  "leads_mm": [round(lead1 / MM, 1), round(lead2 / MM, 1)]}

    # ---- the side strap across the side opening
    S = shell_at(114, 1.292, sgn)
    M = skin_at(86, 1.252, sgn)
    E = shell_at(54, 1.203, sgn)
    path = plane_path(S, M, E, torso_axis(1.25), SIDE_W, over + built)
    add_strap(strap_on(path, SIDE_W)[0])
    report[f"side {side}"] = {"length_mm": round(path.length / MM), "lift_mm": [round(float(path.lift.min()) / MM, 2), round(float(path.lift.max()) / MM, 2)]}

    # ---- the garter: a ring on the front of the thigh at the straps' own height, three straps looped round it
    over_g = over + list(built)                                     # the garter straps don't ride over each other: they meet only at the ring
    rc_skin = front(sgn * RING_AT[0], RING_AT[1])
    P1 = Vector((sgn * 0.074, 0.0, 1.074))
    fp = front_path(Vector((rc_skin.x, 0, rc_skin.z)), P1, GARTER_W, over_g)
    Eb = shell_at(78, 1.152, sgn)
    Mh = skin_at(HIP_PSI, HIP_Z, sgn)
    hpth = plane_path(rc_skin, Mh, Eb, Vector((sgn * 0.085, 0.0, 1.05)), GARTER_W, over_g)
    P2 = Vector((sgn * 0.101, 0.0, CLIP_TOP_Z - 0.025))
    dp = front_path(Vector((rc_skin.x, 0, rc_skin.z)), P2, GARTER_W, over_g + ([STOCK] if STOCK else []))   # riding over the welt to the clip
    # the thigh band: from the ring's centre round the thigh (by the back of it) to 2 mm inside the centre
    Sb = front(sgn * RING_AT[0], RING_AT[1] - BAND_DROP * MM)
    _eo = float(_OPT.get("band-end-off", -1.0)) * MM
    Eb_ = front(sgn * (RING_AT[0] + _eo), RING_AT[1] - BAND_DROP * MM)
    Mb = back(sgn * 0.090, BAND_BACK_Z)
    bp = plane_path(Sb, Mb, Eb_, Vector((sgn * 0.090, 0.008, (RING_AT[1] + BAND_BACK_Z) / 2)), GARTER_W,
                    [t_ for t_ in over_g if id(t_) not in band_trees], tree=THIGH[sgn])
    bp.lifted_bars = True
    bp.extra_clr = float(_OPT.get("band-clr", 0.4))                # the ring crosses the band's edge lanes at up to 30 deg, so its wire is wider along them [mine]
    _half = math.sqrt(max(RING_R ** 2 - BAND_DROP ** 2, 1.0)) * MM        # from under the ring's centre to its rim along the band
    xs_nom, xe_nom = _half, bp.length - (_half + _eo)
    if "debug-band" in _OPT:
        _k = int(np.argmax(bp.lift))
        print("OUT band path", side, "x", round(min(q.x for q in bp.c), 3), round(max(q.x for q in bp.c), 3), "y", round(min(q.y for q in bp.c), 3),
              round(max(q.y for q in bp.c), 3), "max lift at", [round(v, 3) for v in bp.c[_k]], "every 20:", [[round(v, 3) for v in q] for q in bp.c[::20]])
    btb = prov(bp, GARTER_W, x0=xs_nom + LEAD * MM, x1=xe_nom - LEAD * MM, open0=True, open1=True)
    c0, ac0, al0, o0 = dp.frame(0.0)
    up = -al0 if al0.z < 0 else al0
    ring_bar = round_bar(RING_R)

    def make_ring(lift, c0=c0, o0=o0, up=up):
        return Hoop(circle(RING_R), c0 + o0 * lift, o0.cross(up).normalized(), up, o0, RING_WIRE)
    btf = prov(fp, GARTER_W, x0=(RING_R + LEAD) * MM, open0=True)
    bth = prov(hpth, GARTER_W, x0=(RING_R + LEAD) * MM, open0=True)
    x_at_z = lambda z, dp=dp: float(np.interp(-z, [-p.z for p in dp.c], dp.arc))     # noqa: E731
    xs_mid, xcb = x_at_z(SLIDER_Z), x_at_z(CLIP_TOP_Z)
    sb1, sb2 = xs_mid - CONN_H / 2 * MM, xs_mid + CONN_H / 2 * MM     # the connector's upper and lower bars (x grows downward)
    btd1 = prov(dp, GARTER_W, x0=(RING_R + LEAD) * MM, x1=sb1 - LEAD * MM, open0=True, open1=True)
    btd2 = prov(dp, GARTER_W, x0=sb2 + LEAD * MM, x1=xcb - LEAD * MM, open0=True, open1=True)
    ring, rlift = place_hoop(make_ring, [(fp, ring_bar, GARTER_W, RING_R * MM, btf), (hpth, ring_bar, GARTER_W, RING_R * MM, bth),
                                         (dp, ring_bar, GARTER_W, RING_R * MM, btd1)]
                             + ([(bp, ring_bar, GARTER_W, xs_nom, btb), (bp, ring_bar, GARTER_W, xe_nom, btb)] if THIGH_BAND else []))
    SETTLED[f"garter ring {side}"] = round(rlift / MM, 2)
    ang = {}
    for nm, pth in (("front", fp), ("hip", hpth), ("drop", dp)):
        xb, _ = bar_on(pth, ring, ring_bar, 0.0, 5 * MM, 17 * MM)
        a_, b_ = ring.local(pth.at(xb)[0])
        ang[nm] = round(math.degrees(math.atan2(b_, a_ * sgn)), 1)
    _fv = [(q.x * sgn, q.z) for q in hpth.c]
    _dirs = [math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(_fv[::8], _fv[8::8])]
    _turn = max(abs(b - a) for a, b in zip(_dirs, _dirs[1:]))
    print("OUT garter strap angles round the ring", side, ang, "hip strap's sharpest turn seen from the front (deg per 8 stations)", round(_turn, 1))
    for nm, pth, bt in (("front", fp, btf), ("hip", hpth, bth)):
        ld = lead_for(pth, ring, ring_bar, GARTER_W, RING_R * MM, 1, bt)
        part, (g0, g1), gw = strap_on(pth, GARTER_W, x0=RING_R * MM + ld, open0=True)
        add_strap(part)
        add_strap(loop_end(pth, ring, ring_bar, GARTER_W, gw, g0, RING_R * MM + ld, RING_R * MM, 1, f"garter {nm} {side}"))
    metal.extend(ring.part())
    if THIGH_BAND:
        l0 = lead_for(bp, ring, ring_bar, GARTER_W, xs_nom, 1, btb)
        l1 = lead_for(bp, ring, ring_bar, GARTER_W, xe_nom, -1, btb)
        part, (g0, g1), gw = strap_on(bp, GARTER_W, x0=xs_nom + l0, x1=xe_nom - l1, open0=True, open1=True)
        _bt = [add_strap(part, band=True),
               add_strap(loop_end(bp, ring, ring_bar, GARTER_W, gw, g0, xs_nom + l0, xs_nom, 1, f"thigh band {side} start"), band=True),
               add_strap(loop_end(bp, ring, ring_bar, GARTER_W, gw, g0, xe_nom - l1, xe_nom, -1, f"thigh band {side} end"), band=True)]
        if "debug-band" in _OPT:
            _rp = ring.part()
            _rt = BVHTree.FromPolygons([tuple(v) for v in _rp.verts], [t for f in _rp.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])], all_triangles=True)
            _el = _bt[1]
            _ep = loop_end(bp, ring, ring_bar, GARTER_W, gw, g0, xs_nom + l0, xs_nom, 1, "dbg")
            _loc = {}
            _tris = [t for f in _ep.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]
            for i_, j_ in _el.overlap(_rt):
                _c = sum((Vector(_ep.verts[k]) for k in _tris[i_]), Vector()) / 3
                a_, b_ = ring.local(_c)
                k_ = (round(a_ * sgn), round(b_), round((_c - ring.O).dot(ring.n) / MM, 1))
                _loc[k_] = _loc.get(k_, 0) + 1
            print("OUT start loop x ring (a lateral+, b, height over ring plane mm)", side, sorted(_loc.items(), key=lambda kv: -kv[1])[:14], "xe", round(xe_nom / MM, 1), "l1", round(l1 / MM, 1))
            print("OUT band x ring", side, {nm: len(tr.overlap(_rt)) for nm, tr in zip(("main", "start loop", "end loop"), _bt)},
                  "x each other", len(_bt[0].overlap(_bt[1])), len(_bt[0].overlap(_bt[2])), "x earlier straps", [len(_bt[k].overlap(b_)) for k in range(3) for b_ in built[:-3][-8:]])
        xb0, _ = bar_on(bp, ring, ring_bar, 0.0, xs_nom - 6 * MM, xs_nom + 6 * MM)
        xb1, _ = bar_on(bp, ring, ring_bar, 0.0, xe_nom - 6 * MM, xe_nom + 6 * MM)
        ang["band"] = [round(math.degrees(math.atan2(*(lambda ab: (ab[1], ab[0] * sgn))(ring.local(bp.at(x_)[0])))), 1) for x_ in (xb0, xb1)]
        report[f"thigh band {side}"] = {"length_mm": round(bp.length / MM), "lift_mm": [round(float(bp.lift.min()) / MM, 2), round(float(bp.lift.max()) / MM, 2)],
                                        "z_range": [round(min(q.z for q in bp.c), 3), round(max(q.z for q in bp.c), 3)], "leads_mm": [round(l0 / MM, 1), round(l1 / MM, 1)],
                                        "ring_angles_deg": ang["band"]}

    # the drop strap: ring -> connector ring (where the slider was) -> clip
    s_bars = [(straight_bar(CONN_H / 2), sb1, -1, btd1), (straight_bar(-CONN_H / 2), sb2, 1, btd2)]
    slider, slift = connector(dp, xs_mid, GARTER_W, s_bars, flip=True)
    SETTLED[f"slider {side}"] = round(slift / MM, 2)
    # the clip: its top bar at CLIP_TOP_Z, its loop down over the welt, tilted out about the top bar to clear it
    cl_bar = straight_bar(CLIP_H / 2)

    def make_clip(lift, tilt=0.0, dp=dp, xcb=xcb):
        P, ea, al, o = strap_hoop_frame(dp, xcb)
        eb = -al                                                    # up the strap, toward the ring
        eb2 = (eb * math.cos(tilt) - o * math.sin(tilt)).normalized()
        n2 = ea.cross(eb2).normalized()
        n2 = n2 if n2.dot(o) > 0 else -n2
        top = P + o * lift
        return Hoop(rounded_rect(CLIP_W, CLIP_H, CLIP_CORNER), top - eb2 * (CLIP_H / 2 * MM), ea, eb2, n2, CLIP_WIRE)
    clip, clift = place_hoop(make_clip, [(dp, cl_bar, GARTER_W, xcb, btd2)])
    tilt = 0.0
    if STOCK:
        def welt_gap(hp):
            worst = 1.0
            for a_, b_ in hp.curve:
                if b_ > CLIP_H / 2 - 0.5:
                    continue
                t = ml.top_of([STOCK], hp.point(a_, b_), hp.n, above=0.02, below=0.02, default=None)
                if t is not None:
                    worst = min(worst, -t - CLIP_WIRE * MM)
            return worst
        while welt_gap(clip) < 0.15 * MM and tilt < math.radians(40):
            tilt += math.radians(1.0)
            clip = make_clip(clift, tilt)
        SETTLED[f"clip {side}"] = {"lift_mm": round(clift / MM, 2), "tilt_deg": round(math.degrees(tilt)),
                                   "off_welt_mm": round(welt_gap(clip) / MM, 2)}
    # the drop strap's two pieces, cut where their loops begin
    ld_r = lead_for(dp, ring, ring_bar, GARTER_W, RING_R * MM, 1, btd1)
    ld_s1 = lead_for(dp, slider, s_bars[0][0], GARTER_W, sb1, -1, btd1)
    ld_s2 = lead_for(dp, slider, s_bars[1][0], GARTER_W, sb2, 1, btd2)
    ld_c = lead_for(dp, clip, cl_bar, GARTER_W, xcb, -1, btd2)
    part, (g0, g1), gw = strap_on(dp, GARTER_W, x0=RING_R * MM + ld_r, x1=sb1 - ld_s1, open0=True, open1=True)
    add_strap(part, garter)
    add_strap(loop_end(dp, ring, ring_bar, GARTER_W, gw, g0, RING_R * MM + ld_r, RING_R * MM, 1, f"drop {side} at the ring"), garter)
    add_strap(loop_end(dp, slider, s_bars[0][0], GARTER_W, gw, g0, sb1 - ld_s1, sb1, -1, f"drop {side} at the connector"), garter)
    part, (g0, g1), gw = strap_on(dp, GARTER_W, x0=sb2 + ld_s2, x1=xcb - ld_c, open0=True, open1=True)
    add_strap(part, garter)
    add_strap(loop_end(dp, slider, s_bars[1][0], GARTER_W, gw, g0, sb2 + ld_s2, sb2, 1, f"drop {side} under the connector"), garter)
    add_strap(loop_end(dp, clip, cl_bar, GARTER_W, gw, g0, xcb - ld_c, xcb, -1, f"drop {side} at the clip"), garter)
    garter.extend(slider.part())
    garter.extend(clip.part())
    if STOCK:                                                       # the stocking pushed over the clip's button, in the loop's window
        Pw = clip.point(0.0, -1.0)
        hit = STOCK.ray_cast(Pw + clip.n * 0.02, -clip.n, 0.04)[0]
        if hit is not None:
            # lifted until it clears the welt: in one mesh with the stocking since 1.0.0.20, the export counts what crosses
            # it (45 pairs at 0.15 mm, where the band's own curve rose into the rim)
            for _bl in np.arange(0.15, 2.01, 0.05):
                bt_ = dome(hit + clip.n * (_bl * MM), clip.n, BUTTON_R * MM, BUTTON_H * MM, tag=TAG_DOME)
                _tr = [t for f in bt_.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]
                if not BVHTree.FromPolygons([tuple(v) for v in bt_.verts], _tr, all_triangles=True).overlap(STOCK):
                    break
            SETTLED[f"button {side}"] = round(float(_bl), 2)
            garter.extend(bt_)
    report[f"garter {side}"] = {"ring": [round(v, 4) for v in ring.O], "angles_deg": ang, "front_mm": round(fp.length / MM),
                                "hip_mm": round(hpth.length / MM), "drop_mm": round(dp.length / MM),
                                "leads_mm": [round(v / MM, 1) for v in (ld_r, ld_s1, ld_s2, ld_c)],
                                "hip_lift_mm": [round(float(hpth.lift.min()) / MM, 2), round(float(hpth.lift.max()) / MM, 2)]}

ob.weld(straps)
ob.weld(metal)
ob.weld(garter)
s_obj, s_tris = ml.make_object("HQ_Straps", straps, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=50)
m_obj, m_tris = ml.make_object("HQ_Hardware", metal, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=50)
g_obj, g_tris = ml.make_object("HQ_Garter", garter, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=50)

meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("HQ_Motley", "HQ_Band", "HQ_Piping", "HQ_Straps", "HQ_Hardware", "HQ_Garter", "HQ_Stocking") if n in bpy.data.objects}
own, between = ml.crossings(meshes)
body_x = {n: len(BVHTree.FromPolygons(*meshes[n], all_triangles=True).overlap(SKIN)) for n in ("HQ_Straps", "HQ_Hardware", "HQ_Garter")}
def _where(a, b):
    ta = BVHTree.FromPolygons(*meshes[a], all_triangles=True)
    tb = ta if a == b else BVHTree.FromPolygons(*meshes[b], all_triangles=True)
    Va, Fa = meshes[a]
    cen = {}
    for i, j in ta.overlap(tb):
        if a == b and (i >= j or set(Fa[i]) & set(Fa[j])):
            continue
        key = tuple(round(v, 2) for v in sum((Va[k] for k in Fa[i]), Vector()) / 3)
        cen[key] = cen.get(key, 0) + 1
    return dict(sorted(cen.items(), key=lambda kv: -kv[1])[:12])


for a, b in (("HQ_Straps", "HQ_Straps"), ("HQ_Straps", "HQ_Hardware"), ("HQ_Hardware", "HQ_Hardware"), ("HQ_Straps", "HQ_Motley"), ("HQ_Garter", "HQ_Garter"), ("HQ_Garter", "HQ_Hardware"),
             ("HQ_Garter", "HQ_Straps"), ("HQ_Garter", "HQ_Stocking")):
    print("OUT crossings", a, "x", b, "at", _where(a, b))
report["hardware_lifts_mm"] = SETTLED
report["triangles"] = {"straps": s_tris, "hardware": m_tris, "garter": g_tris}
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
