"""Dorothy stage 3d: strapless satin corset with a sweetheart neckline and lace at the sides (original geometry).

Topology: a tube around the torso from the neckline (row 0) down to a pointed hem (last row), with
columns at equal (front-weighted) arc length around the bust. Rows follow three contours: the
sweetheart neckline, an underbust seam and the hem. Every vertex keeps its height and angle about
the torso axis and moves only along its horizontal ray, so the fit is a radial height field that
cannot fold. It starts on the convex hull of each cross-section and is relaxed as a taut membrane
(umbrella smoothing) with collision against the body.

Two tacks give the cups their shape. The centre-front column is a straight busk held 4 mm off the
body, deepening to 1 cm at the neckline's dip. The underbust seam row follows the fold under each
breast, measured per column on the body, and is held within 5 mm of it. Without them the satin
bridges from the bust apex straight down to the ribs.

Heights come from HUM_F landmarks: bust apex z 1.37 (x 0.065, y 0.159), underbust fold z 1.32 under
the apex, armpit 1.405, natural waist 1.22-1.24. The hem point sits 2.5 cm above the shorts.

Lace: a ruffle under the hem on each side, from the front panel to just past the side seam, where
the photo shows it. The vest covers the rest.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- [--save]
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

NH = 28                  # columns on each half (front centre .. back centre)
FRONT_WEIGHT = 0.4       # columns are 1.4x as dense at the front as on average, 0.6x at the back
Z_REF = 1.37             # columns are spaced along the bust's cross-section
XLIM = 0.16              # torso sections stop short of the arms (inner arm x >= 0.174 below z 1.40)
ROWS_UPPER = 8           # neckline .. underbust seam (inclusive)
ROWS_LOWER = 7           # underbust seam .. hem (inclusive)
OFF = 4.0 * MM
TOP_OFF, TOP_MAX = 5.0 * MM, 6.5 * MM     # the neckline edge sits on the breast, not gaping
HEM_OFF, HEM_MAX = 5.0 * MM, 6.5 * MM     # the boned hem hugs the waist, with room for the lace under it
UB_OFF = 5.0 * MM        # the underbust seam, held into the fold
UB_DROP = 6.0 * MM       # ... just under it, on the ribs: at the fold itself the overhanging breast's
                         # 4 mm clearance pushes the seam back out 5-10 mm
ITERS = 300
LAM = 0.5
TURN_THICK, TURN_DEPTH, TURN_ROUND = 1.5 * MM, 8 * MM, 0.6 * MM

# Lace ruffle under the hem: per side from the front panel to just past the side seam.
LACE_S0, LACE_PAST_SIDE = 0.052, 0.05  # arc length from the front centre (m): from the V panel's corner
LACE_TAPER = 0.012
LACE_DEPTH, LACE_MIN = 24 * MM, 12 * MM
LACE_TOP_UP, LACE_EDGE_DOWN = 6 * MM, 4 * MM
LACE_FLARE, LACE_RUFFLE = 2.5 * MM, 1.5 * MM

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


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def cosine(a, b, t):
    return a + (b - a) * (1 - math.cos(math.pi * min(1.0, max(0.0, t)))) / 2


def pdir(psi):
    """Around the torso: 0 back, 90 left (+x), 180 front, 270 right."""
    return Vector((math.sin(psi), -math.cos(psi), 0.0))


def skin(origin, d, maxd=0.4):
    hit = bvh.ray_cast(origin, d, maxd)
    if hit[0] is None:
        raise RuntimeError(f"no skin from {tuple(round(c, 3) for c in origin)} toward {tuple(round(c, 2) for c in d)}")
    return hit[0], hit[3]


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


def centroid2d(poly):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    return cx / (3 * a), cy / (3 * a)


def ray_poly(o, d, poly):
    """Farthest crossing of the 2D ray o + t d with the polygon's edges."""
    best = None
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        wx, wy = x0 - o[0], y0 - o[1]
        t = (wx * ey - wy * ex) / den
        s = (wx * d[1] - wy * d[0]) / den
        if t > 0 and -1e-9 <= s <= 1 + 1e-9:
            best = t if best is None else max(best, t)
    return best


_hulls = {}


def hull_at(z):
    key = round(z, 3)
    if key not in _hulls:
        hull = hull2d(section(key)[:, :2])
        _hulls[key] = (hull, centroid2d(hull)[1])
    return _hulls[key]


def torso_axis(z):
    return Vector((0.0, hull_at(z)[1], z))


def newell(vs, face):
    n = Vector()
    pts = [vs[i] for i in face]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return n


# =============================================================================== columns
# Trace the bust's hull from the front centre around the left side to the back centre, then place
# NH+1 columns at equal weighted arc length (denser over the cups, sparser under the vest at the back).
ref_hull, ref_y = hull_at(Z_REF)
trace_psi = np.linspace(math.pi, 0.0, 721)
trace = [Vector((0.0, ref_y, 0.0)) + pdir(p) * ray_poly((0.0, ref_y), tuple(pdir(p))[:2], ref_hull)
         for p in trace_psi]
arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(trace, trace[1:])])])
S_BACK = arc[-1]
weighted = np.concatenate([[0.0], np.cumsum([
    (arc[i + 1] - arc[i]) * (1 + FRONT_WEIGHT * math.cos(math.pi * (arc[i] + arc[i + 1]) / 2 / S_BACK))
    for i in range(len(arc) - 1)])])
targets = np.linspace(0.0, weighted[-1], NH + 1)
half_psi = np.interp(targets, weighted, trace_psi)
half_s = np.interp(targets, weighted, arc)
S_SIDE = float(np.interp(math.pi / 2, trace_psi[::-1], arc[::-1]))   # the side seam, straight out from the axis
C2 = 2 * NH
col_psi = [float(p) for p in half_psi] + [-float(half_psi[C2 - c]) for c in range(NH + 1, C2)]
col_s = [float(s) for s in half_s] + [float(half_s[C2 - c]) for c in range(NH + 1, C2)]


def s_of_psi(psi):
    """Arc length from the front centre for an angle about the torso axis (either side)."""
    a = abs(math.remainder(psi, math.tau))
    return float(np.interp(a, half_psi[::-1], half_s[::-1]))


def z_top(s):
    """Sweetheart neckline: a V dip between the cups (1.370), peaks over the bust apex (1.400),
    down to 1.355 under the arm and 1.335 across the back (under the vest)."""
    if s <= 0.07:
        return 1.370 + 0.030 * (1 - (1 - s / 0.07) ** 2)
    if s <= S_SIDE:
        return cosine(1.400, 1.355, (s - 0.07) / (S_SIDE - 0.07))
    return cosine(1.355, 1.335, (s - S_SIDE) / (S_BACK - S_SIDE))


def z_bot(s):
    """Hem: a point at the centre front (1.240), straight V edges up to the panel's corners (1.266),
    then nearly level around the sides (1.272) and back (1.270)."""
    if s <= 0.05:
        return 1.240 + 0.026 * s / 0.05
    if s <= S_SIDE:
        return cosine(1.266, 1.272, (s - 0.05) / (S_SIDE - 0.05))
    return cosine(1.272, 1.270, (s - S_SIDE) / (S_BACK - S_SIDE))


# =============================================================================== underbust seam
def radial(psi, z):
    a = torso_axis(z)
    return skin(a, pdir(psi))[1]


def crease(psi):
    """(fold height, weight) under the breast along this column: the first height where the skin
    leaves the ribcage's slope by 2 mm. Weight 0 where there is no breast (side, cleavage, back)."""
    r27, r29 = radial(psi, 1.27), radial(psi, 1.29)
    slope = (r29 - r27) / 0.02
    bulge = max(radial(psi, z) for z in np.arange(1.33, 1.401, 0.005)) - r29
    w = min(1.0, max(0.0, (bulge - 0.012) / 0.012))
    if w == 0.0:
        return None, 0.0
    for z in np.arange(1.29, 1.36, 0.0025):
        if radial(psi, z) - (r29 + slope * (z - 1.29)) > 0.002:
            return z - 0.00125 - UB_DROP, w
    return None, 0.0


def seam_default(s):
    f = cosine(0.30, 0.50, s / 0.10)
    return z_top(s) + f * (z_bot(s) - z_top(s))


seam_z, seam_w = [], []
for c in range(C2):
    s = col_s[c]
    zc, w = crease(col_psi[c]) if 0.0 < s < S_SIDE else (None, 0.0)
    seam_w.append(w)
    seam_z.append(seam_default(s) if zc is None else w * zc + (1 - w) * seam_default(s))
seam_z = [seam_z[0]] + [(seam_z[c - 1] + 2 * seam_z[c] + seam_z[(c + 1) % C2]) / 4 for c in range(1, C2)]
print("OUT underbust seam (s mm: z, weight)", " ".join(
    f"{col_s[c] * 1000:.0f}:{seam_z[c]:.3f},{seam_w[c]:.1f}" for c in range(0, NH + 1, 2)))

# =============================================================================== topology
verts = []


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


R = ROWS_UPPER + ROWS_LOWER - 1
K = ROWS_UPPER - 1               # the seam row
row_z = [[0.0] * C2 for _ in range(R)]
for c in range(C2):
    s = col_s[c]
    for r in range(R):
        if r <= K:
            row_z[r][c] = z_top(s) + (seam_z[c] - z_top(s)) * r / K
        else:
            row_z[r][c] = seam_z[c] + (z_bot(s) - seam_z[c]) * (r - K) / (R - 1 - K)


def busk_off(z):
    return 4 * MM + 6 * MM * smoothstep((z - 1.325) / (1.370 - 1.325))


grid = [[None] * C2 for _ in range(R)]
for r in range(R):
    for c in range(C2):
        z = row_z[r][c]
        a = torso_axis(z)
        d = pdir(col_psi[c])
        if c == 0:
            hit, dist = skin(a, d)
            p = hit + d * busk_off(z)
        else:
            p = a + d * (ray_poly((0.0, a.y), (d.x, d.y), hull_at(z)[0]) + OFF)
        if c in (0, NH):
            p.x = 0.0
        grid[r][c] = add(p)

faces = []
for r in range(R - 1):
    for c in range(C2):
        c1 = (c + 1) % C2
        faces.append((grid[r][c], grid[r][c1], grid[r + 1][c1], grid[r + 1][c]))

# =============================================================================== relaxation
# Radial height field as for the shorts: each free vertex moves along its own horizontal ray from the
# torso axis. Per vertex a band [tmin, tmax] of skin clearance; the busk column is fixed.
nv = len(verts)
fixed = np.zeros(nv, bool)
tmin = np.full(nv, OFF)
tmax = np.full(nv, np.inf)
for r in range(R):
    fixed[grid[r][0]] = True
for c in range(C2):
    tmin[grid[0][c]], tmax[grid[0][c]] = TOP_OFF, TOP_MAX
    tmin[grid[1][c]] = TOP_OFF           # room for the neckline facing over the breast's curve
    tmin[grid[R - 1][c]], tmax[grid[R - 1][c]] = HEM_OFF, HEM_MAX
P = np.array([tuple(v) for v in verts])
AX = np.array([tuple(torso_axis(v.z)) for v in verts])
H = P - AX
H[:, 2] = 0.0
RAD = np.linalg.norm(H, axis=1)
U = H / np.maximum(RAD, 1e-9)[:, None]
# The underbust seam is held into the fold along its own ray: measured to the nearest skin it would
# count the breast's underside just above and hang 2 cm in front of the fold.
RADMAX = np.full(nv, np.inf)
for c in range(C2):
    if seam_w[c] > 0:
        i = grid[K][c]
        RADMAX[i] = skin(Vector(AX[i]), Vector(U[i]))[1] + UB_OFF + (1 - seam_w[c]) * 30 * MM
for r in range(R):                       # the back centre stays on the midline
    U[grid[r][NH], 0] = 0.0
    U[grid[r][NH]] /= np.linalg.norm(U[grid[r][NH]])
movable = np.flatnonzero(~fixed)
edges = set()
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)


def radial_step(i, amount, nrm):
    """Radius change that moves vertex i by `amount` along the skin normal (bounded per step)."""
    return max(-0.02, min(0.02, amount / max(0.2, Vector(U[i]).dot(nrm))))


for it in range(ITERS):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    RAD[movable] += LAM * np.einsum("ij,ij->i", avg[movable] - P[movable], U[movable])
    RAD = np.minimum(RAD, RADMAX)
    for i in movable:
        p = Vector(AX[i] + U[i] * RAD[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd > tmax[i]:
            RAD[i] -= radial_step(i, dd - tmax[i], nrm)
        elif dd < tmin[i]:
            RAD[i] += radial_step(i, tmin[i] - dd, nrm)
    P[movable] = AX[movable] + U[movable] * RAD[movable, None]
verts = [Vector(p) for p in P]


# Body points showing between corset vertices: push the faces around them out.
def under_corset(p):
    x, y, z = p
    s = s_of_psi(math.atan2(x, -(y - torso_axis(z).y)))
    return z_bot(s) + 2 * MM < z < z_top(s) - 2 * MM


covered = [p for p in BVN[(BVN[:, 2] > 1.23) & (BVN[:, 2] < 1.41) & (np.abs(BVN[:, 0]) < XLIM)] if under_corset(p)]
poke_rounds = []
for _ in range(8):
    tree = BVHTree.FromPolygons(verts, faces, all_triangles=False)
    shift = {}
    pokes = 0
    for p in covered:
        point = Vector(p)
        hit, normal, face, dist = tree.find_nearest(point)
        if hit is None or dist > 0.03:
            continue
        out = (point - hit).dot(normal)
        if out > -0.0015:
            pokes += 1
            for vi in faces[face]:
                shift[vi] = max(shift.get(vi, 0.0), out + 0.0025)
    poke_rounds.append(pokes)
    if not pokes:
        break
    for vi, amount in shift.items():
        if fixed[vi]:
            continue
        RAD[vi] += radial_step(vi, amount, bvh.find_nearest(verts[vi])[1])
        verts[vi] = Vector(AX[vi] + U[vi] * RAD[vi])

# =============================================================================== turned edges
vnorm = [Vector() for _ in verts]
for f in faces:
    fn = newell(verts, f)
    for i in f:
        vnorm[i] += fn
vnorm = [n.normalized() for n in vnorm]


def walk(column, depth):
    """Point and interpolated surface normal at arc length `depth` along a polyline of vertex indices
    (clamped to half its length)."""
    pts = [verts[i] for i in column]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    depth = min(depth, 0.5 * total)
    for (a, b), (i, j) in zip(zip(pts, pts[1:]), zip(column, column[1:])):
        seg = (b - a).length
        if depth <= seg:
            t = depth / max(seg, 1e-12)
            return a.lerp(b, t), vnorm[i].lerp(vnorm[j], t).normalized()
        depth -= seg
    return pts[-1], vnorm[column[-1]]


def turn_rings(edge, columns):
    """Rounded edge ring and an inner facing ring TURN_DEPTH back along each column, TURN_THICK inside,
    both offset along the corset's own normals."""
    rounding, inner = [], []
    for e, col in zip(edge, columns):
        p = verts[e]
        along = (verts[col[1]] - p).normalized()
        q = p - vnorm[e] * (TURN_THICK / 2) - along * TURN_ROUND
        w, wn = walk(col, TURN_DEPTH)
        w = w - wn * TURN_THICK
        if abs(verts[e].x) < 1e-9:
            q.x = w.x = 0.0
        rounding.append(add(q))
        inner.append(add(w))
    return rounding, inner


def facing(shell_quad, m):
    """The facing quad under a shell quad: mapped vertices, reversed winding, same split diagonal."""
    a, b, c, d = shell_quad
    return (m[a], m[d], m[c], m[b])


top_r, top_i = turn_rings([grid[0][c] for c in range(C2)], [[grid[r][c] for r in range(R)] for c in range(C2)])
hem_r, hem_i = turn_rings([grid[R - 1][c] for c in range(C2)],
                          [[grid[r][c] for r in range(R - 1, -1, -1)] for c in range(C2)])
for c in range(C2):
    c1 = (c + 1) % C2
    faces.append((top_r[c], top_r[c1], grid[0][c1], grid[0][c]))
    faces.append(facing((grid[0][c], grid[0][c1], grid[1][c1], grid[1][c]),
                        {grid[0][c]: top_r[c], grid[0][c1]: top_r[c1], grid[1][c]: top_i[c], grid[1][c1]: top_i[c1]}))
    faces.append((grid[R - 1][c], grid[R - 1][c1], hem_r[c1], hem_r[c]))
    faces.append(facing((grid[R - 2][c], grid[R - 2][c1], grid[R - 1][c1], grid[R - 1][c]),
                        {grid[R - 2][c]: hem_i[c], grid[R - 2][c1]: hem_i[c1],
                         grid[R - 1][c]: hem_r[c], grid[R - 1][c1]: hem_r[c1]}))

# =============================================================================== lace
# Like the shorts' leg frills: a hidden top under the hem facing, an edge ring just past the hem along
# the corset's own direction, then the ruffle hanging LACE_DEPTH below the hem, flaring slightly.
lverts, lfaces, lparts = [], [], []
for side in (1, -1):
    f0 = len(lfaces)
    span = [c for c in range(C2) if LACE_S0 <= col_s[c] <= S_SIDE + LACE_PAST_SIDE and (c <= NH) == (side > 0)]
    span.sort(key=lambda c: col_s[c])
    hem_cols = []
    for c in span:
        col = [grid[r][c] for r in range(R - 1, -1, -1)]
        s_pt, sn = walk(col, LACE_TOP_UP)
        loc, nrm, _, _ = bvh.find_nearest(s_pt)
        gap = (s_pt - loc).dot(nrm) - TURN_THICK
        top = s_pt - sn * (TURN_THICK + max(0.5 * MM, min(1 * MM, gap / 2)))
        h = verts[col[0]]
        along = (verts[col[1]] - h).normalized()
        e = h - along * LACE_EDGE_DOWN - vnorm[col[0]] * (TURN_THICK + 1 * MM)
        loc, nrm, _, _ = bvh.find_nearest(e)
        e += nrm * max(0.0, 1.5 * MM - (e - loc).dot(nrm))
        hem_cols.append((col_psi[c], col_s[c], h.z, top, e))
    cols = []
    for (pa, sa, za, ta, ea), (pb, sb, zb, tb, eb) in zip(hem_cols, hem_cols[1:]):
        cols.append((pa, sa, za, ta, ea))
        cols.append((pa + math.remainder(pb - pa, math.tau) / 2, (sa + sb) / 2, (za + zb) / 2,
                     (ta + tb) / 2, (ea + eb) / 2))
    cols.append(hem_cols[-1])
    rings = [[], [], []]
    for k, (psi, s, z_h, top, edge) in enumerate(cols):
        d = pdir(psi)
        w = math.sin(math.pi * k / 2.1)
        taper = smoothstep((s - LACE_S0) / LACE_TAPER) * smoothstep((S_SIDE + LACE_PAST_SIDE - s) / LACE_TAPER)
        depth = LACE_MIN + (LACE_DEPTH - LACE_MIN) * taper
        a_e = torso_axis(edge.z)
        n1 = Vector((edge.x - a_e.x, edge.y - a_e.y, 0.0)).length - skin(a_e, d)[1]
        low = skin(torso_axis(z_h - depth), d)[0] + d * (n1 + (LACE_FLARE + LACE_RUFFLE * w) * taper)
        for ring, pt in zip(rings, (top.copy(), edge + d * (0.3 * MM * w), low)):
            ring.append(len(lverts))
            lverts.append(pt)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(len(cols) - 1):
            lfaces.append((r0[k], r0[k + 1], r1[k + 1], r1[k]))
    lparts.append((side, f0, len(lfaces)))


def orient_parts(vs, fs, parts):
    for side, f0, f1 in parts:
        probe = fs[(f0 + f1) // 2]
        c = sum((vs[i] for i in probe), Vector()) / len(probe)
        radial_dir = c - torso_axis(c.z)
        radial_dir.z = 0.0
        if newell(vs, probe).dot(radial_dir) < 0:
            for f in range(f0, f1):
                fs[f] = tuple(reversed(fs[f]))


orient_parts(lverts, lfaces, lparts)
assert newell(verts, faces[(R // 2) * C2]).y > 0, "corset winding is inverted"


# =============================================================================== objects
def make(name, vs, fs):
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in vs], [], fs)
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
          f"min {offs.min():.2f} p5 {np.percentile(offs, 5):.1f} median {np.median(offs):.1f} "
          f"p95 {np.percentile(offs, 95):.1f} max {offs.max():.1f}")
    return obj


corset_obj = make("DOR_Corset", verts, faces)
lace_obj = make("DOR_CorsetLace", lverts, lfaces)
print(f"OUT columns {C2} (front spacing {(col_s[1] - col_s[0]) * 1000:.1f} mm, back "
      f"{(col_s[NH] - col_s[NH - 1]) * 1000:.1f} mm), rows {R}, side seam s {S_SIDE:.3f}, back s {S_BACK:.3f}; "
      f"body pokes per round {poke_rounds}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
