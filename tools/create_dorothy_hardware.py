"""Dorothy stage 3f: belt, belt loops, buckle, fly buttons and vest studs (original geometry).

From the photo and the turnaround:
- a thin brown belt (14 mm) on the top of the shorts' waistband, held by seven denim loops
- a small rounded-rectangle buckle at the centre front with its prong; the belt's tip comes round
  from the wearer's left, passes through the buckle and lies over the buckle end toward the right
- five domed shank buttons (15 mm) down the centre front of the shorts, 33 mm apart. The placket
  edge beside them is a stitched line, left to the normal map.
- silver studs down each vest front panel, rows alternating a pair and a single

The belt is taut: each edge ring is the convex hull of the shorts at that height, and its width is a
straight line, pushed out wherever the shorts bulge between the edges. Rigid parts (buckle, prong,
buttons, studs) stand LIFT off the cloth on a base ring that follows it, and the loops' ends stop
LOOP_LIFT short of the shorts: nothing sinks into another piece, so the joined export mesh has no
self-intersections. Straps (belt, tip, loops, prong) have hard edges: each face has its own
vertices, so the normals split at the corners.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_hardware.py -- [--save]
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001

# --- belt -----------------------------------------------------------------------------------------
BELT_DROP = 4.5 * MM     # belt top below the waistband top: room for the loops to fold over it
BELT_W, BELT_T, BELT_GAP = 14 * MM, 2.4 * MM, 0.7 * MM
N_BELT = 48              # columns around the waist
NS = 360                 # dense samples on each half ring
# The tip, from where it rises off the belt under the buckle's far bar to its point (x along the
# front, mm): (x, gap over the belt, thickness, width).
TIP = ((+20, 0.15, 0.5, 13.6), (+16, 0.25, 1.5, 13.6), (+12, 0.4, 2.4, 13.6), (+6, 0.4, 2.4, 13.6),
       (0, 0.4, 2.4, 13.6), (-6, 0.4, 2.4, 13.6), (-12.5, 0.4, 2.4, 13.6), (-22, 0.4, 2.4, 13.6),
       (-32, 0.4, 2.4, 13.6), (-42, 0.4, 2.4, 13.6), (-49, 0.4, 2.4, 13.6), (-54, 0.4, 2.4, 8.0),
       (-57, 0.4, 2.4, 2.5))
TIP_FULL = 0.4 * MM + 2.4 * MM
# Buckle frame: a rounded rectangle of wire round the belt's front centre, over the tip.
BUCKLE = dict(hx=10.4 * MM, hy=8.9 * MM, rc=3.0 * MM, a=1.6 * MM, b=1.1 * MM, sides=6, gap=0.5 * MM)
PRONG = dict(u0=-8.5 * MM, u1=8.5 * MM, w0=1.6 * MM, w1=1.0 * MM, t=1.4 * MM, gap=0.25 * MM)
# Around the waist: 0 back, 90 left, 180 front. The front pair sits over the hips, clear of the tip.
LOOP_PSI = (0, 42, -42, 95, -95, 132, -132)
LOOP_W, LOOP_T, LOOP_GAP, LOOP_LIFT = 9 * MM, 1.5 * MM, 0.5 * MM, 0.35 * MM
OVER = BELT_GAP / MM + BELT_T / MM + LOOP_GAP / MM + LOOP_T / MM / 2     # mm off the shorts over the belt
# Loop centre line (mm): r off the shorts, v from the belt's centre line. It leaves the waistband
# 3 mm above the belt, folds over the belt's top edge, runs down its face and tucks flat under it.
LOOP_PATH = ((0.0, 9.5), (2.8, 9.2), (4.0, 8.3), (OVER, 7.0), (OVER, -7.0), (3.6, -9.4), (2.0, -11.0),
             (0.0, -14.0))

# --- buttons and studs ----------------------------------------------------------------------------
LIFT = 0.25 * MM
BUTTON = dict(r=7.5 * MM, sides=12, profile=((1.0, 0.9), (0.82, 2.7), (0.45, 3.7), (0.0, 4.0)))
BUTTON_DROP = (30, 63, 96, 129, 162)              # mm below the belt's centre at the front
STUD = dict(r=4.0 * MM, sides=8, profile=((0.9, 1.1), (0.55, 2.3), (0.0, 2.8)))
STUD_ROWS = (1.430, 1.402, 1.374, 1.346, 1.318, 1.290, 1.262)
STUD_IN, STUD_OUT = 14 * MM, 29 * MM              # inset from the vest's front edge, along the surface
XLIM = 0.16

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
mw = body.matrix_world
BV = [mw @ v.co for v in body.data.vertices]
body.data.calc_loop_triangles()
bvh = BVHTree.FromPolygons(BV, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
ED = np.array([e.vertices[:] for e in body.data.edges])
EA, EB = BVN[ED[:, 0]], BVN[ED[:, 1]]


def world_mesh(name):
    obj = bpy.data.objects[name]
    m = obj.matrix_world
    return [m @ v.co for v in obj.data.vertices], [tuple(p.vertices) for p in obj.data.polygons]


def tree_of(name):
    return BVHTree.FromPolygons(*world_mesh(name), all_triangles=False)


def any_tris(F):
    """Every fan of every face: both diagonals of a quad. The exporter splits a quad along one of
    them, and a mirrored quad along the other, so a part placed or checked against one split can
    still cross the other. The right-hand studs crossed the vest this way (stage 4 pose tests)."""
    out, owner = [], []
    for fi, f in enumerate(F):
        n = len(f)
        for s in range(n if n > 3 else 1):
            for k in range(1, n - 1):
                out.append((f[s], f[(s + k) % n], f[(s + k + 1) % n]))
                owner.append(fi)
    return out, owner


def tree_any_of(name):
    V, F = world_mesh(name)
    return BVHTree.FromPolygons(V, any_tris(F)[0], all_triangles=True)


s_tree = tree_of("DOR_Shorts")
v_tree = tree_of("DOR_Vest")
s_any, v_any = tree_any_of("DOR_Shorts"), tree_any_of("DOR_Vest")   # domes stand above every split


def pdir(psi):
    """Around the torso: 0 back, 90 left (+x), 180 front, 270 right."""
    return Vector((math.sin(psi), -math.cos(psi), 0.0))


def from_outside(tree, a, d, maxd=0.45):
    """First surface met coming in from outside along d toward a; its normal faces out."""
    loc, nrm, _, _ = tree.ray_cast(a + d * maxd, -d, maxd)
    if loc is None:
        return None, None
    return loc, (nrm if nrm.dot(d) > 0 else -nrm)


def section(z, xlim=XLIM):
    m = (EA[:, 2] - z) * (EB[:, 2] - z) < 0
    a, b = EA[m], EB[m]
    t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
    p = a + (b - a) * t[:, None]
    return p[np.abs(p[:, 0]) < xlim]


def hull2d(pts):
    pts = sorted(set(map(tuple, pts)))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def centroid_y(poly):
    a = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        c = x0 * y1 - x1 * y0
        a += c
        cy += (y0 + y1) * c
    return cy / (3 * a)


def torso_axis(z):
    return Vector((0.0, centroid_y(hull2d(section(round(z, 3))[:, :2])), z))


def ray_poly(o, d, poly):
    """Distance along the 2D ray o + t d to the polygon's far side."""
    best = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = ((x0 - o[0]) * ey - (y0 - o[1]) * ex) / den
        u = ((x0 - o[0]) * d[1] - (y0 - o[1]) * d[0]) / den
        if t > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = max(best, t)
    return best


def newell(vs, face):
    n = Vector()
    pts = [vs[i] for i in face]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return n


def mirror(v):
    return Vector((-v.x, v.y, v.z))


# =============================================================================== belt ring
def z_top(psi):
    """The shorts' waistband top (create_dorothy_shorts.py): 1.215 at the front, 1.235 at the back."""
    return 1.225 + 0.010 * math.cos(psi)


_axis = {}


def waist_axis(z):
    """Halfway between the shorts' front and back on the midline. The waistband slopes up to the back
    (front top 1.215), so above 1.21 this keeps the axis found at 1.21."""
    key = round(min(z, 1.21), 4)
    if key not in _axis:
        f, _ = from_outside(s_tree, Vector((0, 0, key)), Vector((0, 1, 0)))
        b, _ = from_outside(s_tree, Vector((0, 0, key)), Vector((0, -1, 0)))
        _axis[key] = 0.5 * (f.y + b.y)
    return Vector((0.0, _axis[key], z))


def shorts_r(psi, z):
    """Horizontal distance from the waist axis to the shorts' outer surface."""
    a, d = waist_axis(z), pdir(psi)
    loc, _ = from_outside(s_tree, a, d)
    return (loc - a).dot(d)


def z_belt_top(psi):
    return z_top(psi) - BELT_DROP


def z_belt_bottom(psi):
    return z_top(psi) - BELT_DROP - BELT_W


PS = np.linspace(0.0, math.pi, NS + 1)          # left half: back (0) .. front (pi)


def edge_ring(zfun):
    """Each edge of the belt follows the convex hull of the shorts at its height, BELT_GAP outside."""
    pts = []
    for psi in PS:
        a, d = waist_axis(zfun(psi)), pdir(psi)
        loc, _ = from_outside(s_tree, a, d)
        pts += [(loc.x, loc.y), (-loc.x, loc.y)]
    hull = hull2d(pts)
    out = []
    for psi in PS:
        z = zfun(psi)
        a, d = waist_axis(z), pdir(psi)
        out.append(ray_poly((a.x, a.y), (d.x, d.y), hull) + BELT_GAP)
    return np.array(out)


RT, RB = edge_ring(z_belt_top), edge_ring(z_belt_bottom)
pushes = []
for k, psi in enumerate(PS):
    d = pdir(psi)
    T3 = waist_axis(z_belt_top(psi)) + d * RT[k]
    B3 = waist_axis(z_belt_bottom(psi)) + d * RB[k]
    need = 0.0
    for f in (0.2, 0.4, 0.6, 0.8):         # the width is straight: clear the shorts between the edges
        L = T3 + (B3 - T3) * f
        need = max(need, shorts_r(psi, L.z) + BELT_GAP - (L - waist_axis(L.z)).dot(d))
    RT[k] += need
    RB[k] += need
    pushes.append(need)

T_L = [waist_axis(z_belt_top(p)) + pdir(p) * r for p, r in zip(PS, RT)]
B_L = [waist_axis(z_belt_bottom(p)) + pdir(p) * r for p, r in zip(PS, RB)]
# Signed arc length sigma along the belt from the front centre: + toward the wearer's left (+x).
order = list(range(NS, -1, -1))                  # front .. back
TA = np.array([tuple(T_L[k]) for k in order])
BA = np.array([tuple(B_L[k]) for k in order])
SIG = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff((TA + BA) / 2, axis=0), axis=1))])
L_HALF = float(SIG[-1])


def lerp3(arr, s):
    return Vector([float(np.interp(s, SIG, arr[:, c])) for c in range(3)])


def frame(sig):
    """Belt at sigma: inner top and bottom corners, outward face normal n, width direction w (up),
    and t, the direction of increasing sigma."""
    s = min(abs(sig), L_HALF)
    T, B = lerp3(TA, s), lerp3(BA, s)
    e = 0.5 * MM
    s0, s1 = max(s - e, 0.0), min(s + e, L_HALF)
    t = ((lerp3(TA, s1) + lerp3(BA, s1)) - (lerp3(TA, s0) + lerp3(BA, s0))).normalized()
    w = (T - B).normalized()
    n = t.cross(w).normalized()
    a = waist_axis(T.z)
    if n.dot(Vector((T.x, T.y - a.y, 0.0))) < 0:
        n = -n
    if sig < 0:
        return mirror(T), mirror(B), mirror(n), mirror(w), -mirror(t)
    return T, B, n, w, t


def strip(stations, closed=False, caps=False):
    """A strap with a rectangular section and hard edges. Each station holds the corners iP, iM
    (inner face, +side and -side), oP, oM (outer face), and the directions out, side and along."""
    faces = (("oP", "oM", "out", 1), ("iM", "iP", "out", -1), ("iP", "oP", "side", 1), ("oM", "iM", "side", -1))
    V, F, idx = [], [], {}
    for s, st in enumerate(stations):
        for f, (c0, c1, _, _) in enumerate(faces):
            for c in (c0, c1):
                idx[s, f, c] = len(V)
                V.append(st[c])
    n = len(stations)
    for s in range(n if closed else n - 1):
        s1 = (s + 1) % n
        for f, (c0, c1, key, sign) in enumerate(faces):
            q = [idx[s, f, c0], idx[s, f, c1], idx[s1, f, c1], idx[s1, f, c0]]
            if newell(V, q).dot((stations[s][key] + stations[s1][key]) * sign) < 0:
                q.reverse()
            F.append(tuple(q))
    if caps and not closed:
        for s, sign in ((0, -1), (n - 1, 1)):
            st = stations[s]
            q = [len(V) + i for i in range(4)]
            V += [st["iP"], st["oP"], st["oM"], st["iM"]]
            if newell(V, q).dot(st["along"] * sign) < 0:
                q.reverse()
            F.append(tuple(q))
    return V, F


def station(mid_in, n, side, along, thick, width):
    """Corners of a strap section whose inner face is centred on mid_in."""
    h = side * (width / 2)
    return dict(iP=mid_in + h, iM=mid_in - h, oP=mid_in + n * thick + h, oM=mid_in + n * thick - h,
                out=n, side=side, along=along)


class Part:
    def __init__(self):
        self.verts, self.faces = [], []

    def add(self, vs, fs):
        base = len(self.verts)
        self.verts += vs
        self.faces += [tuple(i + base for i in f) for f in fs]


# Belt: a closed strap round the waist.
belt = Part()
DS = 2 * L_HALF / N_BELT
cols = []
for k in range(N_BELT):
    sig = k * DS if k <= N_BELT // 2 else k * DS - 2 * L_HALF
    T, B, n, w, t = frame(sig)
    cols.append(station((T + B) / 2, n, w, t, BELT_T, (T - B).length))
belt.add(*strip(cols, closed=True))

# The tip, rising off the belt under the buckle's far bar and lying over it to its point.
sig_probe = np.linspace(-0.12, 0.12, 961)
x_probe = np.array([((frame(s)[0] + frame(s)[1]) / 2).x for s in sig_probe])


def sig_at_x(x):
    return float(np.interp(x, x_probe, sig_probe))


tip_st = []
for x, gap, thick, width in TIP:
    T, B, n, w, t = frame(sig_at_x(x * MM))
    tip_st.append(station((T + B) / 2 + n * (BELT_T + gap * MM), n, w, -t, thick * MM, width * MM))
belt.add(*strip(tip_st, caps=True))

# =============================================================================== buckle
buckle = Part()
T0, B0, n0, w0, t0 = frame(0.0)
C0 = (T0 + B0) / 2 + n0 * (BELT_T + TIP_FULL + BUCKLE["gap"] + BUCKLE["b"])
path = []
hx, hy, rc = BUCKLE["hx"], BUCKLE["hy"], BUCKLE["rc"]
for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
    for step in range(3):
        a = math.radians(a0 + 45 * step)
        m = t0 * math.cos(a) + w0 * math.sin(a)
        path.append((C0 + t0 * (cx * (hx - rc)) + w0 * (cy * (hy - rc)) + m * rc, m))
ring_v, ring_f = [], []
S = BUCKLE["sides"]
for p, m in path:
    for i in range(S):
        th = math.tau * i / S
        ring_v.append(p + m * (BUCKLE["a"] * math.cos(th)) + n0 * (BUCKLE["b"] * math.sin(th)))
for j in range(len(path)):
    j1 = (j + 1) % len(path)
    for i in range(S):
        i1 = (i + 1) % S
        q = [j * S + i, j * S + i1, j1 * S + i1, j1 * S + i]
        mid = (path[j][0] + path[j1][0]) / 2
        if newell(ring_v, q).dot(sum((ring_v[v] for v in q), Vector()) / 4 - mid) < 0:
            q.reverse()
        ring_f.append(tuple(q))
buckle.add(ring_v, ring_f)
# Prong: pivots on the buckle-end bar (-x) and lies on the tip toward the far bar.
prong_st = []
for u in (PRONG["u0"], 0.0, PRONG["u1"]):
    T, B, n, w, t = frame(u)
    f = (u - PRONG["u0"]) / (PRONG["u1"] - PRONG["u0"])
    width = PRONG["w0"] + (PRONG["w1"] - PRONG["w0"]) * f
    prong_st.append(station((T + B) / 2 + n * (BELT_T + TIP_FULL + PRONG["gap"]), n, w, t, PRONG["t"], width))
buckle.add(*strip(prong_st, caps=True))

# =============================================================================== belt loops
loops = Part()
loop_x = {}
for deg in LOOP_PSI:
    psi = math.radians(deg)
    side_sign = 1 if deg >= 0 else -1
    # sigma of the column whose azimuth is |psi| on the left half, mirrored for the right
    k = int(round(abs(deg) / 180 * NS))
    sig = side_sign * float(SIG[NS - k])
    T, B, n, w, t = frame(sig)
    ref = (T + B) / 2 - n * BELT_GAP
    pts = [ref + n * (r * MM) + w * (v * MM) for r, v in LOOP_PATH]
    # The ends sit on the shorts themselves, which need not follow the belt's straight line.
    ends = {}
    for e in (0, len(pts) - 1):
        loc, nrm = from_outside(s_tree, pts[e] - n * 0.01, n, 0.03)
        ends[e] = (loc, nrm)
        pts[e] = loc + nrm * (LOOP_LIFT + LOOP_T / 2)
    # The strap's outer face turns with the path: up where it leaves the waistband, out over the belt.
    mid_tau = (pts[4] - pts[3]).normalized()
    flip = -1.0 if t.cross(mid_tau).dot(n) < 0 else 1.0
    loop_st = []
    for i, p in enumerate(pts):
        tau = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        m = t.cross(tau).normalized() * flip
        loop_st.append(station(p - m * (LOOP_T / 2), m, t, tau, LOOP_T, LOOP_W))
    for e, st in ((0, loop_st[0]), (len(pts) - 1, loop_st[-1])):
        loc, nrm = ends[e]
        low = min((st[c] - loc).dot(nrm) for c in ("iP", "iM", "oP", "oM"))
        for c in ("iP", "iM", "oP", "oM"):
            st[c] = st[c] + nrm * (LOOP_LIFT - low)
    loops.add(*strip(loop_st, caps=True))
    loop_x[deg] = (pts[3] + pts[4]).x / 2

# =============================================================================== domes
def dome(part, tree, c, n0, r, sides, profile):
    """A rigid dome on the surface at c (outward normal n0): its axis is the surface's mean normal under
    it, its base ring follows the surface LIFT above it, and profile gives (radius fraction, height mm
    above the base)."""
    axis = n0
    for _ in range(2):
        e1 = (Vector((0, 0, 1)) - axis * axis.z).normalized()
        e2 = axis.cross(e1)
        ring = []
        for k in range(8):
            a = math.tau * k / 8
            p = c + (e1 * math.cos(a) + e2 * math.sin(a)) * r
            loc, _, _, _ = tree.ray_cast(p + axis * 0.01, -axis, 0.03)
            ring.append(loc)
        nrm = sum(((ring[k + 4] - ring[k]).cross(ring[(k + 6) % 8] - ring[k + 2]) for k in range(4)), Vector())
        axis = nrm.normalized() if nrm.dot(n0) > 0 else -nrm.normalized()
    e1 = (Vector((0, 0, 1)) - axis * axis.z).normalized()
    e2 = axis.cross(e1)
    vs, base_h = [], []
    for k in range(sides):
        a = math.tau * k / sides
        d = e1 * math.cos(a) + e2 * math.sin(a)
        loc, _, _, _ = tree.ray_cast(c + d * r + axis * 0.01, -axis, 0.03)
        assert loc is not None, f"dome at {tuple(round(x, 3) for x in c)} overhangs its surface"
        h = (loc - c).dot(axis) + LIFT
        base_h.append(h)
        vs.append(c + d * r + axis * h)
    hb = max(base_h)
    for frac, hmm in profile[:-1]:
        for k in range(sides):
            a = math.tau * k / sides
            vs.append(c + (e1 * math.cos(a) + e2 * math.sin(a)) * (r * frac) + axis * (hb + hmm * MM))
    vs.append(c + axis * (hb + profile[-1][1] * MM))
    rings = len(profile)
    fs = []
    for i in range(rings - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k1, (i + 1) * sides + k1, (i + 1) * sides + k))
    apex = len(vs) - 1
    top = (rings - 1) * sides
    for k in range(sides):
        fs.append((top + k, top + (k + 1) % sides, apex))
    assert newell(vs, fs[-1]).dot(axis) > 0, "dome winding is inverted"
    part.add(vs, fs)
    return c, axis


buttons = Part()
front_belt_mid = ((T0 + B0) / 2).z
button_at = []
for drop in BUTTON_DROP:
    z = front_belt_mid - drop * MM
    loc, nrm = from_outside(s_tree, Vector((0, 0, z)), Vector((0, 1, 0)))
    button_at.append(dome(buttons, s_any, loc, nrm, BUTTON["r"], BUTTON["sides"], BUTTON["profile"]))


def vest_insets(z, insets):
    """Points on the left vest front panel at height z, at the given distances (along the surface,
    horizontally) in from its front edge."""
    a = torso_axis(z)
    prev, dist, found = None, 0.0, {}
    psi = math.radians(179.5)
    while psi > math.radians(90) and len(found) < len(insets):
        loc, nrm = from_outside(v_tree, a, pdir(psi))
        if loc is not None:
            if prev is not None:
                dist += (loc - prev).length
            prev = loc
            for key, inset in insets.items():
                if key not in found and dist >= inset:
                    found[key] = (loc, nrm)
        elif prev is not None:
            break
        psi -= math.radians(0.2)
    return found


studs = Part()
stud_at = []
for row, z in enumerate(STUD_ROWS):
    want = {"inner": STUD_IN} if row % 2 else {"inner": STUD_IN, "outer": STUD_OUT}
    spots = vest_insets(z, want)
    assert len(spots) == len(want), f"stud row {z}: found {list(spots)}"
    for key, (loc, nrm) in spots.items():
        for p, q in ((loc, nrm), (mirror(loc), mirror(nrm))):
            stud_at.append(dome(studs, v_any, p, q, STUD["r"], STUD["sides"], STUD["profile"]))


# =============================================================================== objects
def make(name, part):
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in part.verts], [], part.faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.data.collections["DOR_Garment"].objects.link(obj)
    mesh.materials.append(bpy.data.materials["DOR_Outfit"])
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.view_layer.objects:
        o.select_set(o is obj)
    mesh.uv_layers.new(name="UVMap")             # provisional; stage 5 lays out the atlas
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.calc_loop_triangles()
    offs = np.array([(v.co - bvh.find_nearest(v.co)[0]).dot(bvh.find_nearest(v.co)[1]) / MM for v in mesh.vertices])
    print(f"OUT {name} verts {len(mesh.vertices)} tris {len(mesh.loop_triangles)} skin offset mm "
          f"min {offs.min():.2f} median {np.median(offs):.1f} max {offs.max():.1f}")
    return obj, len(mesh.loop_triangles)


NEW = {"DOR_Belt": belt, "DOR_BeltLoops": loops, "DOR_Buckle": buckle, "DOR_Buttons": buttons, "DOR_Studs": studs}
tris = {name: make(name, part)[1] for name, part in NEW.items()}
print(f"OUT hardware tris {sum(tris.values())}: " + ", ".join(f"{k} {v}" for k, v in tris.items()))
print(f"OUT belt: half length {L_HALF * 1000:.0f} mm, column spacing {DS * 1000:.1f} mm, pushed off a bulge at "
      f"{sum(p > 0 for p in pushes)} of {len(pushes)} samples (max {max(pushes) / MM:.2f} mm); front centre z "
      f"top {T0.z:.4f} bottom {B0.z:.4f}")
print("OUT loop centre x:", {k: round(v, 3) for k, v in loop_x.items()}, f"tip point x {TIP[-1][0] / 1000:+.3f}")
print("OUT buttons z:", [round(c.z, 4) for c, _ in button_at])
print("OUT studs (left):", [(round(c.x, 3), round(c.y, 3), round(c.z, 3)) for c, _ in stud_at if c.x > 0])


# =============================================================================== checks
def keyed(V, F):
    key = [(round(v.x, 6), round(v.y, 6), round(v.z, 6)) for v in V]
    return [{key[i] for i in f} for f in F]


MESHES = {n: world_mesh(n) for n in list(NEW) + ["DOR_Shorts", "DOR_ShortsLace", "DOR_Garters", "DOR_Corset",
                                                  "DOR_CorsetLace", "DOR_Vest", "DOR_VestBows"]}
ANY = {n: any_tris(F) for n, (V, F) in MESHES.items()}          # every split, as the domes are placed
TREES = {n: BVHTree.FromPolygons(MESHES[n][0], ANY[n][0], all_triangles=True) for n in MESHES}
report = []
for a in NEW:
    V, F = MESHES[a]
    sets = keyed(V, ANY[a][0])
    selfx = sum(1 for i, j in TREES[a].overlap(TREES[a]) if i < j and not (sets[i] & sets[j]))
    report.append(f"{a} self {selfx}")
    for b in MESHES:
        if b == a or (b in NEW and list(NEW).index(b) < list(NEW).index(a)):
            continue
        hits = len(TREES[a].overlap(TREES[b]))
        if hits:
            report.append(f"{a} x {b} {hits}")
print("OUT crossings:", "; ".join(report))


def clearance(name, onto):
    """Smallest distance from a piece's vertices to another piece's surface (mm)."""
    return min((v - TREES[onto].find_nearest(v)[0]).length for v in MESHES[name][0]) / MM


print(f"OUT clearance mm: belt-shorts {clearance('DOR_Belt', 'DOR_Shorts'):.2f}, "
      f"loops-shorts {clearance('DOR_BeltLoops', 'DOR_Shorts'):.2f}, loops-belt {clearance('DOR_BeltLoops', 'DOR_Belt'):.2f}, "
      f"buckle-belt {clearance('DOR_Buckle', 'DOR_Belt'):.2f}, buttons-shorts {clearance('DOR_Buttons', 'DOR_Shorts'):.2f}, "
      f"studs-vest {clearance('DOR_Studs', 'DOR_Vest'):.2f}, belt-vest {clearance('DOR_Belt', 'DOR_Vest'):.1f}, "
      f"loops-corsetlace {clearance('DOR_BeltLoops', 'DOR_CorsetLace'):.1f}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
