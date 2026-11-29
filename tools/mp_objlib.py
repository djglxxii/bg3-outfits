"""Objects made on their own, then worn (docs/reference-pack-workflow.md, rule "Make a separate thing separately").

Small helpers the Mosh Pit scripts share: faces turned the right way, raised slabs, a flat strap, a flat frame, and
the two things a limb piece needs: a `Limb` (a tube of skin round an axis, read taut) and a `Path` round it that a
flat strap is worn along. Blender only. Lengths in metres unless a name says mm.

    sys.path.insert(0, str(ROOT / "tools")); import mp_objlib as ob
"""
import math

import numpy as np
from mathutils import Vector

import meshlib as ml

MM = 0.001


def quad(part, pts, want, tag):
    """A face through pts (3 or 4 points) turned to face along `want`."""
    a, b, c = pts[0], pts[1], pts[2]
    if (b - a).cross(c - a).dot(want) < 0:
        pts = pts[::-1]
    part.add(pts, [tuple(range(len(pts)))], [tag])


def slab(top, bot, tag, wall_tag, closed=False, walls="0123"):
    """A raised piece from two grids [i][k] of points: its outer face and where its sides end. A wall along each open
    edge named in `walls` (0: k = 0, 1: k = last, 2: i = 0, 3: i = last). closed: the piece runs right round."""
    part = ml.Part()
    ni, nk = len(top), len(top[0])
    for i in range(ni if closed else ni - 1):
        j = (i + 1) % ni
        for k in range(nk - 1):
            quad(part, [top[i][k], top[j][k], top[j][k + 1], top[i][k + 1]],
                 (top[i][k] - bot[i][k]) + (top[j][k + 1] - bot[j][k + 1]), tag)
        if "0" in walls:
            quad(part, [top[i][0], top[j][0], bot[j][0], bot[i][0]], top[i][0] - top[i][1], wall_tag)
        if "1" in walls:
            quad(part, [top[i][-1], top[j][-1], bot[j][-1], bot[i][-1]], top[i][-1] - top[i][-2], wall_tag)
    if not closed:
        for k in range(nk - 1):
            if "2" in walls:
                quad(part, [top[0][k], top[0][k + 1], bot[0][k + 1], bot[0][k]], top[0][k] - top[1][k], wall_tag)
            if "3" in walls:
                quad(part, [top[-1][k], top[-1][k + 1], bot[-1][k + 1], bot[-1][k]], top[-1][k] - top[-2][k], wall_tag)
    return part


def flat_strap(length_mm, width_mm, thick_mm, tag, wall_tag, tip_mm=0.0, step_mm=4.0, rows=5, ease_mm=0.0):
    """A strap in its own flat space: x along it from 0, y across it, z its thickness (its back at z 0). tip_mm rounds
    its far end over that length; ease_mm rounds its long edges."""
    hw = lambda x: (width_mm / 2) * (1.0 if x < length_mm - tip_mm or tip_mm <= 0 else
                                     math.sqrt(max(0.0, 1 - ((x - (length_mm - tip_mm)) / tip_mm) ** 2)))
    body_end = length_mm - tip_mm
    xs = list(np.linspace(0.0, body_end, max(2, int(round(body_end / step_mm)) + 1)))
    if tip_mm > 0:
        xs += list(np.linspace(body_end, length_mm - 0.3, 8))[1:]
    kk = range(rows)
    top = [[Vector((x, (2 * k / (rows - 1) - 1) * hw(x), thick_mm - (ease_mm if k in (0, rows - 1) else 0.0))) * MM for k in kk] for x in xs]
    bot = [[Vector((x, (2 * k / (rows - 1) - 1) * hw(x), 0.0)) * MM for k in kk] for x in xs]
    return slab(top, bot, tag, wall_tag)


def flat_frame(w_mm, h_mm, bar_mm, thick_mm, z0_mm, tag, n=5):
    """A flat rectangular buckle frame centred on the origin of its own space, standing from z0 to z0 + thick."""
    def loop(hw, hh):
        pts = []
        for (x0, y0), (x1, y1) in (((-hw, -hh), (hw, -hh)), ((hw, -hh), (hw, hh)), ((hw, hh), (-hw, hh)), ((-hw, hh), (-hw, -hh))):
            pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        return pts
    o, i_ = loop(w_mm / 2, h_mm / 2), loop(w_mm / 2 - bar_mm, h_mm / 2 - bar_mm)
    part = ml.Part()
    v3 = lambda q, z: Vector((q[0], q[1], z)) * MM
    z1 = z0_mm + thick_mm
    for k in range(len(o)):
        j = (k + 1) % len(o)
        quad(part, [v3(o[k], z1), v3(o[j], z1), v3(i_[j], z1), v3(i_[k], z1)], Vector((0, 0, 1)), tag)
        quad(part, [v3(o[k], z1), v3(o[j], z1), v3(o[j], z0_mm), v3(o[k], z0_mm)], Vector((o[k][0], o[k][1], 0)), tag)
        quad(part, [v3(i_[k], z1), v3(i_[j], z1), v3(i_[j], z0_mm), v3(i_[k], z0_mm)], -Vector((i_[k][0], i_[k][1], 0)), tag)
    return part


def cast_buckle(w_mm, h_mm, bar_mm, thick_mm, z0_mm, tag, prong_tag=None, corner_mm=None, dent_mm=0.4, seed=1,
                sides=10, stations=64):
    """A cast metal buckle in its own flat space, centred on the origin, x along the strap, standing from z0: one bar of
    oval section (bar_mm across, thick_mm high) swept round a rectangle with round corners, dented a little all over
    and not quite flat, and (prong_tag) a round prong from over the near bar to rest on the far one, thinner to its
    tip. The user, 2026-11-29, of a frame of flat sharp-edged bars (flat_frame): "it looks too perfect"; of this one
    on the belt: "looks better. and all metal buckles probably need the same treatment". Numbers without a source
    are [mine]. The belt's own copy is in tools/create_mosh_pit_shorts_details.py (built first; left as approved)."""
    hw, hh, a, b = w_mm / 2 - bar_mm / 2, h_mm / 2 - bar_mm / 2, bar_mm / 2, thick_mm / 2
    cr = min(corner_mm if corner_mm is not None else 0.3 * min(hw, hh) + 2.0, hw - 0.5, hh - 0.5)
    line = []
    for cx, cy, a0 in ((hw - cr, hh - cr, 0.0), (-hw + cr, hh - cr, 90.0), (-hw + cr, -hh + cr, 180.0), (hw - cr, -hh + cr, 270.0)):
        for k in range(13):
            t = math.radians(a0 + 90.0 * k / 12)
            line.append((cx + cr * math.cos(t), cy + cr * math.sin(t)))
    pts = np.array(line + [line[0]])
    d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    t = np.linspace(0, d[-1], stations, endpoint=False)
    xy = np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1)
    tan = np.roll(xy, -1, 0) - np.roll(xy, 1, 0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    out = np.stack([tan[:, 1], -tan[:, 0]], 1)
    rng = np.random.default_rng(seed)

    def noise(n, m, passes):
        q = rng.standard_normal((n, m))
        for _ in range(passes):
            q = (q + np.roll(q, 1, 0) + np.roll(q, -1, 0) + np.roll(q, 1, 1) + np.roll(q, -1, 1)) / 5
        return q / max(float(np.abs(q).max()), 1e-9)
    dent, wob = noise(stations, sides, 3) * dent_mm, noise(stations, 1, 6)[:, 0] * dent_mm
    zc = z0_mm + b
    part = ml.Part()
    rings = []
    for i in range(stations):
        ring = []
        for k in range(sides):
            ang = math.tau * k / sides
            ra, rb = a * math.cos(ang), b * math.sin(ang)
            g = 1 + dent[i, k] / max(math.hypot(ra, rb), 1e-6)
            ring.append(Vector((xy[i, 0] + out[i, 0] * ra * g, xy[i, 1] + out[i, 1] * ra * g, zc + wob[i] + rb * g)) * MM)
        rings.append(ring)
    for i in range(stations):
        j = (i + 1) % stations
        c = Vector((xy[i, 0], xy[i, 1], zc)) * MM
        for k in range(sides):
            m = (k + 1) % sides
            quad(part, [rings[i][k], rings[j][k], rings[j][m], rings[i][m]], (rings[i][k] + rings[j][m]) / 2 - c, tag)
    if prong_tag is not None:
        n, ps = 12, 8
        r0, r1 = min(0.36 * bar_mm, 2.5), max(0.18 * bar_mm, 0.8)
        dip = min(2.6, 0.5 * thick_mm)
        pr = []
        for i in range(n + 1):
            f = i / n
            rad = r0 + (r1 - r0) * f
            x = -hw - 0.15 * bar_mm + (2 * hw + 0.45 * bar_mm) * f
            z = z0_mm + 2 * b + 2 * dent_mm + rad + 0.5 - dip * math.sin(math.pi * min(1.0, f / 0.85)) ** 2 * (1 - f)
            pr.append([Vector((x, 0.1 * bar_mm * math.sin(3.0 * f) + rad * math.cos(math.tau * k / ps), z + rad * math.sin(math.tau * k / ps))) * MM
                       for k in range(ps)])
        for i in range(n):
            c = sum(pr[i], Vector()) / ps
            for k in range(ps):
                m = (k + 1) % ps
                quad(part, [pr[i][k], pr[i + 1][k], pr[i + 1][m], pr[i][m]], (pr[i][k] + pr[i][m]) / 2 - c, prong_tag)
        for ring, want in ((pr[0], Vector((-1, 0, 0))), (pr[-1], Vector((1, 0, 0)))):
            c = sum(ring, Vector()) / ps
            for k in range(ps):
                quad(part, [c, ring[k], ring[(k + 1) % ps]], want, prong_tag)
    return part


def hull2d(pts):
    """Convex hull of 2D points, counter-clockwise."""
    pts = sorted(set((round(x, 7), round(y, 7)) for x, y in pts))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def ray_hull(hull, phi):
    """Distance from the origin to the hull along direction phi."""
    dx, dy = math.cos(phi), math.sin(phi)
    best = None
    for (x0, y0), (x1, y1) in zip(hull, hull[1:] + hull[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (x0 * ey - y0 * ex) / den
        u = (x0 * dy - y0 * dx) / den
        if t > 0 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best):
            best = t
    return best


class Limb:
    """A limb as a tube of skin round an axis. axis: points down the limb's middle (a polyline; it is smoothed). The
    skin's distance from the axis is read on rays in the plane square to the axis and then drawn TAUT round the limb
    (its convex hull): a band or a wrap under tension spans a hollow, it does not follow it in."""

    def __init__(self, bvh, axis, front=Vector((0, 1, 0)), rays=96):
        self.bvh, self.rays = bvh, rays
        pts = [Vector(p) for p in axis]
        fine = []
        for i in range(len(pts) - 1):
            fine += [pts[i].lerp(pts[i + 1], t) for t in np.linspace(0, 1, 12, endpoint=False)]
        fine.append(pts[-1])
        for _ in range(30 if len(pts) > 2 else 0):                # round the corner at a joint
            fine = [fine[0]] + [(fine[i - 1] + fine[i] * 2 + fine[i + 1]) / 4 for i in range(1, len(fine) - 1)] + [fine[-1]]
        self.pts = fine
        self.cum = np.concatenate([[0.0], np.cumsum([(a - b).length for a, b in zip(fine[1:], fine[:-1])])])
        self.length = float(self.cum[-1])
        self.front = front
        self._ring = {}

    def frame(self, s):
        s = min(max(s, 0.0), self.length - 1e-6)
        i = int(np.searchsorted(self.cum, s, side="right") - 1)
        f = (s - self.cum[i]) / (self.cum[i + 1] - self.cum[i])
        o = self.pts[i].lerp(self.pts[i + 1], f)
        a = (self.pts[min(i + 2, len(self.pts) - 1)] - self.pts[max(i - 1, 0)]).normalized()
        e1 = (self.front - a * self.front.dot(a)).normalized()
        return o, a, e1, a.cross(e1)

    def s_at_z(self, z):
        zs = np.array([p.z for p in self.pts])
        return float(np.interp(-z, -zs, self.cum))                 # the axis runs downward

    def ring(self, s):
        """The taut ring at s: (origin, axis, e1, e2, hull in the ring's own 2D)."""
        key = round(s, 4)
        if key not in self._ring:
            o, a, e1, e2 = self.frame(s)
            pts = []
            for k in range(self.rays):
                ph = math.tau * k / self.rays
                d = e1 * math.cos(ph) + e2 * math.sin(ph)
                hit = self.bvh.ray_cast(o, d, 0.3)
                if hit[0] is not None:
                    pts.append((hit[3] * math.cos(ph), hit[3] * math.sin(ph)))
            hull = hull2d(pts)
            # A band under tension is a smooth oval, not the many-sided outline of the body's facets (the user,
            # 2026-11-29: "they are not circular but are polygonal"). The taut outline is read at 180 angles, kept to
            # its 8 lowest harmonics (an oval with a little shape), and then moved out by the most that the many-sided
            # outline stands proud of it, so it is smooth and still clears the skin everywhere.
            ang = np.linspace(0, math.tau, self.SMOOTH_N, endpoint=False)
            r = np.array([ray_hull(hull, float(t)) for t in ang])
            spec = np.fft.rfft(r)
            spec[self.HARMONICS + 1:] = 0
            low = np.fft.irfft(spec, n=self.SMOOTH_N)
            self.proud = max(getattr(self, "proud", 0.0), float(np.max(r - low)))   # the most any ring was moved out
            low = low + float(np.max(r - low))
            self._ring[key] = (o, a, e1, e2, hull, low)
        return self._ring[key]

    SMOOTH_N, HARMONICS = 180, 8

    def radius(self, s, phi):
        low = self.ring(s)[5]
        x = (phi % math.tau) / math.tau * self.SMOOTH_N
        i = int(x) % self.SMOOTH_N
        f = x - int(x)
        return float(low[i] * (1 - f) + low[(i + 1) % self.SMOOTH_N] * f)

    def point(self, s, phi, off=0.0):
        """The taut skin at s along the axis and angle phi round it, off metres outside; and the outward direction."""
        o, a, e1, e2 = self.ring(s)[:4]
        d = e1 * math.cos(phi) + e2 * math.sin(phi)
        return o + d * (self.radius(s, phi) + off), d


class Path:
    """A path round a limb that a flat strap is worn along. s_of(phi): where along the limb the strap's middle is at
    angle phi (a flat ring: constant; a leaning ring: one sine; a wound strip: rising with phi). turns: how far round."""

    def __init__(self, limb, s_of, turns=1.0, phi0=0.0, per_turn=120, direction=1):
        n = int(round(per_turn * turns))
        self.limb, self.closed = limb, abs(turns - round(turns)) < 1e-9 and turns == 1.0
        phis = [phi0 + direction * math.tau * turns * i / n for i in range(n + (0 if self.closed else 1))]
        self.c, self.out = [], []
        for ph in phis:
            p, d = limb.point(s_of(ph), ph)
            self.c.append(p)
            self.out.append(d)
        m = len(self.c)
        self.acr = []
        for i in range(m):
            t = (self.c[(i + 1) % m if self.closed else min(i + 1, m - 1)] - self.c[(i - 1) % m if self.closed else max(i - 1, 0)]).normalized()
            s_i = s_of(phis[i])
            a = limb.point(s_i + 0.006, phis[i])[0] - limb.point(max(s_i - 0.006, 0.0), phis[i])[0]   # down the limb ALONG ITS
            ac = (a - t * a.dot(t)).normalized()                  # SKIN, so a strap lies on a tapering limb as on a cone;
            self.acr.append(ac)                                   # along the axis instead, its edges dug in by 3 mm
            o = t.cross(ac)
            self.out[i] = o if o.dot(self.out[i]) > 0 else -o     # square to the strap's face
        seg = [(self.c[(i + 1) % m] - self.c[i]).length for i in range(m if self.closed else m - 1)]
        self.arc = np.concatenate([[0.0], np.cumsum(seg)])
        self.length = float(self.arc[-1])

    def at(self, x):
        """(centre, across, outward) at x metres along the path; a closed path wraps."""
        m = len(self.c)
        if self.closed:
            x = x % self.length
        x = min(max(x, 0.0), self.length - 1e-9)
        i = int(np.searchsorted(self.arc, x, side="right") - 1)
        f = (x - self.arc[i]) / (self.arc[i + 1] - self.arc[i])
        j = (i + 1) % m
        return self.c[i].lerp(self.c[j], f), self.acr[i].lerp(self.acr[j], f).normalized(), self.out[i].lerp(self.out[j], f).normalized()

    def wear(self, q, gap=0.0005, x0=0.0, lift=0.0):
        """Where a point of a flat strap (x along, y across, z thick) is when worn along this path."""
        c, ac, o = self.at(q.x + x0)
        return c + ac * q.y + o * (gap + q.z + lift)


def weld(part, digits=6):
    """Join the part's vertices that lie at one place (within a micrometre), in place. `quad` and `slab` give every
    face its own corners; unjoined, a piece shades face by face and unwraps as one island per face (found at the UV
    stage, 2026-11-29: the belt came out as 1,130 islands, and the straps and boots had looked faceted in clay). Faces
    that collapse are dropped. Mark the edges that should stay hard with make_object's sharp_angle. Returns the
    number of vertices before and after."""
    index, verts, remap = {}, [], []
    for v in part.verts:
        k = (round(v.x, digits), round(v.y, digits), round(v.z, digits))
        if k not in index:
            index[k] = len(verts)
            verts.append(v)
        remap.append(index[k])
    faces, tags = [], []
    for f, t in zip(part.faces, part.tags):
        g = [remap[i] for i in f]
        g = [v for n, v in enumerate(g) if v != g[n - 1]]
        if len(set(g)) >= 3:
            faces.append(tuple(g))
            tags.append(t)
    before = len(part.verts)
    part.verts, part.faces, part.tags = verts, faces, tags
    return before, len(verts)


def worn(part, fn):
    out = ml.Part()
    out.add([fn(v) for v in part.verts], part.faces, part.tags)
    return out


def moved(part, dx, dy, dz=0.0):
    out = ml.Part()
    out.add([Vector((v.x + dx, v.y + dy, v.z + dz)) for v in part.verts], part.faces, part.tags)
    return out
