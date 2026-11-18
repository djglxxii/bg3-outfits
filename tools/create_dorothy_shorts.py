"""Dorothy stage 3c: high-waisted denim shorts, lace leg frills and garter straps (original geometry).

Shorts. Topology: a pelvis tube from the waistband down to a hip ring above the crotch (z 1.00), and
per leg an annulus from [half the hip ring + the crotch seam] down to a tilted hem. The waistband
row is fitted to the waist (convex hull + 3.5 mm). The crotch seam follows the body's midline + 5 mm,
bridging the gluteal cleft across a narrow slab, and is pinned. Everything else starts loose and is
relaxed as a taut membrane (umbrella smoothing) with collision against the body at 5 mm, so the
denim bridges the small of the back, the navel and the cleft instead of sinking into them.
Heights come from HUM_F landmarks (natural waist 1.22-1.24, crotch ~0.95, gluteal fold ~0.925),
not from the turnaround's scale.

Lace frills: a ruffled band per leg, its top hidden inside the hem, hanging 2.8 cm below it.
Garter straps: one per leg at the front, from inside the shorts to a clip tab on the welt top.

Layers off the skin (mm): strap 1.5 < lace top 2.5 < hem turn-in ~3.5 < shorts 5.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_shorts.py -- [--save]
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

# --- shorts ---------------------------------------------------------------------------------------
Z_HIP = 1.000            # hip ring: the pelvis tube ends here, just above the crotch (~0.95)
NH = 28                  # columns on each half of the pelvis (front centre .. back centre)
WAIST_OFF = 3.5 * MM     # the waistband is snug
BAND_OFF = 4.0 * MM
OFF = 5.0 * MM
INIT_OFF = 15 * MM
SEAM_SPACING = 20 * MM
LEG_ROWS = 4
ROW_F = [0.0, 0.055, 0.14] + [float(f) for f in np.linspace(0.14, 1.0, 10)[1:]]  # waistband seam at row 2
ITERS = 300
LAM = 0.5
CENTRE_GAP = 1.5 * MM    # each leg's fabric stays this far off the midline
HEM_MAX = 9.0 * MM       # the hem hugs the thigh: under the buttock it would otherwise hang 2 cm off
# The hem stands a little further off than the rest (the row above it halfway). Its columns are 2 cm
# apart at the outer hip, where the flat faces between them sag 1.5 mm toward the thigh, and the
# turned edge, the lace's hidden top and the garter straps all have to fit under it there.
HEM_OFF = 6.5 * MM
SEAM_C = Vector((0.0, -0.02, Z_HIP))
TURN_THICK, TURN_DEPTH, TURN_ROUND = 1.5 * MM, 8 * MM, 0.6 * MM


def z_top(psi):
    """Waistband top at the natural waist: 1.215 at the front (psi=180), 1.235 at the back (psi=0)."""
    return 1.225 + 0.010 * math.cos(psi)


# Leg hem heights every 45 degrees from the back (0) through the outside (90), front (180) and inside
# (270): under the gluteal fold at the back, highest on the outside, and on the inside a 2 cm inseam
# below the crotch seam (z 0.940), as in the turnaround's front view. With the inner hem level with the
# seam the inner leg had no length and its turned edge folded across the gusset.
HEM_KEYS = (0.920, 0.940, 0.965, 0.955, 0.942, 0.932, 0.920, 0.918)


def z_hem(phi):
    u = (phi % math.tau) / (math.tau / 8)
    i, t = int(u) % 8, u - int(u)
    p0, p1, p2, p3 = (HEM_KEYS[(i + k) % 8] for k in (-1, 0, 1, 2))
    return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)


# --- lace frills ----------------------------------------------------------------------------------
LACE_COLS = 64
LACE_WAVES = 16
LACE = [(+6 * MM, 2.5 * MM, 0.0), (-4 * MM, 3.0 * MM, 0.4 * MM), (-28 * MM, 6.0 * MM, 2.0 * MM)]  # dz, n, ruffle

# --- garter straps --------------------------------------------------------------------------------
STRAP_PHI = math.radians(195)   # front, a little inside: clear of the bow loop that ends near 184 deg
STRAP_W, TAB_W, TAB_BOTTOM_W = 16 * MM, 22 * MM, 18 * MM
STRAP_N = 1.5 * MM
ON_STOCKING = 1.2 * MM
TAB_DOME = 0.8 * MM
Z_LIP = 0.7715                  # stocking top (rolled lip)
Z_LIFT = 0.800                  # the strap leaves the skin here to clear the lip
TAB_ROWS = (0.770, 0.762, 0.755)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
stock = bpy.data.objects["DOR_Stockings"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
mw = body.matrix_world
BV = [mw @ v.co for v in body.data.vertices]
body.data.calc_loop_triangles()
bvh = BVHTree.FromPolygons(BV, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
ED = np.array([e.vertices[:] for e in body.data.edges])
EA, EB = BVN[ED[:, 0]], BVN[ED[:, 1]]
sm = stock.matrix_world
s_tree = BVHTree.FromPolygons([sm @ v.co for v in stock.data.vertices],
                              [tuple(p.vertices) for p in stock.data.polygons], all_triangles=False)


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pdir(psi):
    """Around the pelvis: 0 back, 90 left (+x), 180 front, 270 right."""
    return Vector((math.sin(psi), -math.cos(psi), 0.0))


def ldir(phi, side):
    """Around a leg: 0 back, 90 outer, 180 front, 270 inner."""
    return Vector((side * math.sin(phi), -math.cos(phi), 0.0))


def leg_axis(z, side):
    sfx = "_L" if side > 0 else "_R"
    hip, knee = joint("Hip" + sfx), joint("Knee" + sfx)
    c = hip.lerp(knee, (hip.z - z) / (hip.z - knee.z))
    c.z = z
    return c


def skin(origin, d, maxd=0.4):
    hit = bvh.ray_cast(origin, d, maxd)
    if hit[0] is None:
        raise RuntimeError(f"no skin from {tuple(round(c, 3) for c in origin)} toward {tuple(round(c, 2) for c in d)}")
    return hit[0], hit[3]


def section(z, xlim=0.24):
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


_axes = {}


def pelvis_axis(z):
    key = round(z, 3)
    if key not in _axes:
        _axes[key] = centroid2d(hull2d(section(key)[:, :2]))[1]
    return Vector((0.0, _axes[key], z))


def seam_profile():
    """Crotch seam on the midline (x=0), front at the hip ring, under the crotch, back to the hip ring.
    Rays from SEAM_C; across the cleft at the back and the mons at the front, the farthest hit over a
    narrow slab of parallel rays bridges the hollow; under the crotch only the midline counts (the
    inner thighs are 1 cm to either side)."""
    thetas = np.linspace(0.0, math.pi, 181)
    radii = []
    for th in thetas:
        d = Vector((0.0, math.cos(th), -math.sin(th)))
        wf = 0.025 * max(0.0, 1 - th / math.radians(70))
        wb = 0.035 * min(1.0, max(0.0, (th - math.radians(110)) / math.radians(40)))
        w = max(wf, wb)
        offsets = [0.0] + [s * k for k in (0.006, 0.012, 0.018, 0.025, 0.035) if k <= w + 1e-9 for s in (1, -1)]
        best = 0.0
        for x in offsets:
            hit = bvh.ray_cast(SEAM_C + Vector((x, 0.0, 0.0)), d, 0.4)
            if hit[0] is not None:
                best = max(best, hit[3])
        radii.append(best)
    r = np.array(radii)
    k = 9
    smooth = np.convolve(np.pad(r, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
    r = np.maximum(r, smooth)
    pts = [SEAM_C + Vector((0.0, math.cos(th), -math.sin(th))) * (rr + OFF) for th, rr in zip(thetas, r)]
    seg = [0.0] + [(b - a).length for a, b in zip(pts, pts[1:])]
    cum = np.cumsum(seg)
    count = max(4, round(cum[-1] / SEAM_SPACING))
    out = []
    for s in np.linspace(0.0, cum[-1], count + 1):
        i = min(int(np.searchsorted(cum, s, side="right")) - 1, len(pts) - 2)
        f = (s - cum[i]) / max(1e-12, cum[i + 1] - cum[i])
        p = pts[i].lerp(pts[i + 1], f)
        p.x = 0.0
        out.append(p)
    return out


# =============================================================================== shorts topology
verts = []


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


C2 = 2 * NH
R = len(ROW_F)
psis = [math.pi - math.tau * c / C2 for c in range(C2)]   # c=0 front centre, NH back centre
pelvis = [[None] * C2 for _ in range(R)]

# Waistband top: convex hull of the waist (bridges the spine groove), + WAIST_OFF.
a0 = pelvis_axis(1.225)
hits = [skin(Vector((0.0, a0.y, z_top(p))), pdir(p))[0] for p in psis]
waist_hull = hull2d([(h.x, h.y) for h in hits])
for c, psi in enumerate(psis):
    d = pdir(psi)
    t = ray_poly((0.0, a0.y), (d.x, d.y), waist_hull) + WAIST_OFF
    pelvis[0][c] = add(Vector((d.x * t, a0.y + d.y * t, z_top(psi))))

seam = seam_profile()
S = [add(p) for p in seam]                                 # front .. back

for r in range(1, R):
    for c, psi in enumerate(psis):
        if r == R - 1 and c in (0, NH):
            pelvis[r][c] = S[0] if c == 0 else S[-1]
            continue
        zt = z_top(psi)
        z = zt + (Z_HIP - zt) * ROW_F[r]
        d = pdir(psi)
        pelvis[r][c] = add(skin(pelvis_axis(z), d)[0] + d * INIT_OFF)

legs = {}
for side in (1, -1):
    half = list(range(0, NH + 1)) if side > 0 else [0] + list(range(C2 - 1, NH - 1, -1))
    top = [pelvis[R - 1][c] for c in half] + S[-2:0:-1]   # front, around the outside, back, seam to front
    A = leg_axis(0.95, side)
    phis = np.unwrap([math.atan2(side * (verts[v].x - A.x), -(verts[v].y - A.y)) for v in top])
    hem = []
    for phi in phis:
        z = z_hem(phi)
        d = ldir(phi, side)
        hem.append(add(skin(leg_axis(z, side), d, 0.3)[0] + d * OFF))
    rows = [top]
    for i in range(1, LEG_ROWS):
        row = []
        for j in range(len(top)):
            p = verts[top[j]].lerp(verts[hem[j]], i / LEG_ROWS)
            a = leg_axis(p.z, side)
            d = p - a
            d.z = 0.0
            dist = d.length
            d.normalize()
            hit = bvh.ray_cast(a, d, 0.3)
            if hit[0] is not None and dist < hit[3] + OFF:
                p = hit[0] + d * OFF
            row.append(add(p))
        rows.append(row)
    rows.append(hem)
    legs[side] = rows

faces = []
for r in range(R - 1):
    for c in range(C2):
        c1 = (c + 1) % C2
        faces.append((pelvis[r][c], pelvis[r][c1], pelvis[r + 1][c1], pelvis[r + 1][c]))
for side, rows in legs.items():
    n = len(rows[0])
    for i in range(LEG_ROWS):
        for j in range(n):
            j1 = (j + 1) % n
            q = (rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j])
            faces.append(q if side > 0 else tuple(reversed(q)))

# =============================================================================== relaxation
# Each free vertex moves only along its own ray out from the pelvis axis (pelvis rows) or its leg's
# axis (leg rows), at a fixed height: the fit is a radial height field, so rows can't fold, slide past
# each other or bunch around a ring, and the radial part of the umbrella tension still bridges hollows.
nv = len(verts)
fixed = np.zeros(nv, bool)
xlock = np.zeros(nv, bool)
hemv = np.zeros(nv, bool)
sidev = np.zeros(nv, int)
target = np.full(nv, OFF)
AX = np.zeros((nv, 3))
fixed[[pelvis[0][c] for c in range(C2)]] = True
fixed[S] = True
xlock[S] = True
for r in range(R):
    for c in range(C2):
        v = pelvis[r][c]
        AX[v] = tuple(pelvis_axis(verts[v].z))
        if r in (1, 2):
            target[v] = BAND_OFF
        if c in (0, NH):
            xlock[v] = True
        else:
            sidev[v] = 1 if c < NH else -1
for side, rows in legs.items():
    hemv[rows[-1]] = True
    target[rows[-1]] = HEM_OFF
    target[rows[-2]] = (OFF + HEM_OFF) / 2
    for row in rows[1:]:
        for v in row:
            AX[v] = tuple(leg_axis(verts[v].z, side))
            sidev[v] = side
P = np.array([tuple(v) for v in verts])
H = P - AX
H[:, 2] = 0.0
H[xlock, 0] = 0.0
RAD = np.linalg.norm(H, axis=1)
U = H / np.maximum(RAD, 1e-9)[:, None]
RMAX = np.full(nv, np.inf)
for v in range(nv):     # rays heading for the midline stop CENTRE_GAP short of it
    if sidev[v] and sidev[v] * U[v, 0] < -1e-6:
        RMAX[v] = (sidev[v] * AX[v, 0] - CENTRE_GAP) / (-sidev[v] * U[v, 0])
RAD = np.minimum(RAD, RMAX)
movable = np.flatnonzero(~fixed)
P[movable] = AX[movable] + U[movable] * RAD[movable, None]

edges = set()
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)


def radial_step(i, amount, nrm):
    """Radius change that moves vertex i by `amount` along the skin normal (bounded per step)."""
    return min(0.02, amount / max(0.2, Vector(U[i]).dot(nrm)))


for it in range(ITERS):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    RAD[movable] += LAM * np.einsum("ij,ij->i", avg[movable] - P[movable], U[movable])
    for i in movable:
        RAD[i] = min(RAD[i], RMAX[i])
        p = Vector(AX[i] + U[i] * RAD[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < target[i]:
            RAD[i] = min(RMAX[i], RAD[i] + radial_step(i, target[i] - dd, nrm))
        elif hemv[i] and dd > HEM_MAX:
            RAD[i] -= radial_step(i, dd - HEM_MAX, nrm)
    P[movable] = AX[movable] + U[movable] * RAD[movable, None]
verts = [Vector(p) for p in P]
relax_offsets = np.array([(v - bvh.find_nearest(v)[0]).dot(bvh.find_nearest(v)[1]) for v in verts]) / MM
print(f"OUT after relaxation: skin offset mm min {relax_offsets.min():.2f} max {relax_offsets.max():.1f} "
      f"(at {tuple(round(c, 3) for c in verts[int(relax_offsets.argmax())])})")
poke_samples = []


# Body points showing between shorts vertices: push those faces out (as for the stockings). A body
# point is only tested against faces on its own side of the midline; between the thighs the nearest
# face is otherwise often the other leg's, which the point is correctly outside of.
def under_shorts(p):
    """True if the body point lies between the waistband edge and the hems (points beyond an open
    edge would otherwise read as poking through the edge's faces)."""
    x, y, z = p
    if z > z_top(math.atan2(x, -(y - pelvis_axis(1.225).y))) - 3 * MM:
        return False
    if z < Z_HIP:
        side = 1 if x >= 0 else -1
        a = leg_axis(z, side)
        if z < z_hem(math.atan2(side * (x - a.x), -(y - a.y))) + 2 * MM:
            return False
    return True


covered = [p for p in BVN[(BVN[:, 2] > 0.90) & (BVN[:, 2] < 1.24) & (np.abs(BVN[:, 0]) < 0.24)] if under_shorts(p)]
face_side = [int(np.sign(round(sum(verts[i].x for i in f) / len(f), 4))) for f in faces]
poke_rounds = []
for _ in range(8):
    trees = {}
    for s in (1, -1):
        keep = [k for k, fs in enumerate(face_side) if fs != -s]
        trees[s] = (BVHTree.FromPolygons(verts, [faces[k] for k in keep], all_triangles=False), keep)
    shift = {}
    pokes = 0
    for p in covered:
        point = Vector(p)
        tree, keep = trees[1 if point.x >= 0 else -1]
        hit, normal, face, dist = tree.find_nearest(point)
        if hit is None or dist > 0.03:
            continue
        out = (point - hit).dot(normal)
        if out > -0.0015:
            pokes += 1
            if len(poke_samples) < 12:
                poke_samples.append((len(poke_rounds), tuple(round(c, 3) for c in point), round(out / MM, 1)))
            for vi in faces[keep[face]]:
                shift[vi] = max(shift.get(vi, 0.0), out + 0.0025)
    poke_rounds.append(pokes)
    if not pokes:
        break
    for vi, amount in shift.items():
        if fixed[vi]:
            continue
        RAD[vi] = min(RMAX[vi], RAD[vi] + radial_step(vi, amount, bvh.find_nearest(verts[vi])[1]))
        verts[vi] = Vector(AX[vi] + U[vi] * RAD[vi])


# =============================================================================== turned edges
def newell(vs, face):
    n = Vector()
    pts = [vs[i] for i in face]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return n


# Outward normals of the shorts' own surface. The turn-ins are offset along these, not along the
# body's: at the inner hem the nearest skin is often the underside of the crotch, whose normal runs
# along the gusset and would push the turned edge into it.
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
    """Rounded edge ring and an inner facing ring TURN_DEPTH back along each column, TURN_THICK inside."""
    rounding, inner, normals = [], [], []
    for e, col in zip(edge, columns):
        p = verts[e]
        nrm = vnorm[e]
        along = (verts[col[1]] - p).normalized()
        q = p - nrm * (TURN_THICK / 2) - along * TURN_ROUND
        w, wn = walk(col, TURN_DEPTH)
        w = w - wn * TURN_THICK
        if xlock[e]:
            q.x = w.x = 0.0
        rounding.append(add(q))
        inner.append(add(w))
        normals.append(nrm)
    return rounding, inner, normals


wr, wi, _ = turn_rings([pelvis[0][c] for c in range(C2)], [[pelvis[r][c] for r in range(R)] for c in range(C2)])
for c in range(C2):     # inner -> rounding -> row 0, same winding as the tube below
    c1 = (c + 1) % C2
    faces.append((wi[c], wi[c1], wr[c1], wr[c]))
    faces.append((wr[c], wr[c1], pelvis[0][c1], pelvis[0][c]))
turn_inner = {}
for side, rows in legs.items():
    n = len(rows[0])
    hr, hi, hn = turn_rings(rows[-1], [[rows[i][j] for i in range(LEG_ROWS, -1, -1)] for j in range(n)])
    turn_inner[side] = (hi, hn)
    # The facing quad starts at hr[j1] so it splits along the same diagonal as the shell quad it lies
    # under (upper j to lower j1 on the left leg; the right leg reverses both). Where the hem's pull to
    # HEM_MAX twists those quads by 2 mm, opposite diagonals bulge into each other.
    for j in range(n):
        j1 = (j + 1) % n
        for q in ((rows[-1][j], rows[-1][j1], hr[j1], hr[j]), (hr[j1], hi[j1], hi[j], hr[j])):
            faces.append(q if side > 0 else tuple(reversed(q)))


# =============================================================================== lace frills
def farthest(tree, origin, d, maxd=0.3):
    best, o = None, origin
    for _ in range(6):
        hit = tree.ray_cast(o, d, maxd)
        if hit[0] is None:
            break
        best = (hit[0] - origin).length
        o = hit[0] + d * 1e-5
    return best


# Built from the shorts' own hem: two lace columns per hem column. The hidden top ring sits between
# the turned-in edge and the skin; below the hem the lace keeps 1 mm inside the turned edge's offset,
# then flares and ruffles, less on the inner thigh where the two legs' frills are a centimetre apart.
lverts, lfaces, lparts = [], [], []
for side in (1, -1):
    f0 = len(lfaces)
    hem = legs[side][-1]
    n = len(hem)

    def polar(p):
        """(angle, height, offset off the skin along the leg ray) of a point around this leg."""
        a = leg_axis(p.z, side)
        phi = math.atan2(side * (p.x - a.x), -(p.y - a.y))
        return phi, p.z, Vector((p.x - a.x, p.y - a.y, 0.0)).length - skin(a, ldir(phi, side), 0.3)[1]

    hem_pol = [polar(verts[v]) for v in hem]
    # The first two rings are placed off the shorts' own shell, not the skin, because at the back-inner
    # hem the shell comes in diagonally from under the buttock and lace hung straight down from there
    # cuts across the turned edge.
    #   top: hidden, LACE[0][0] up inside the hem, under the turned-in layer and over the skin
    #   edge: LACE[1][0] past the hem along the shell's own direction, 1 mm inside the turned edge
    tops, edges = [], []
    for j in range(n):
        col = [legs[side][i][j] for i in range(LEG_ROWS, -1, -1)]
        s, sn = walk(col, LACE[0][0])
        loc, nrm, _, _ = bvh.find_nearest(s)
        gap = (s - loc).dot(nrm) - TURN_THICK
        tops.append(s - sn * (TURN_THICK + max(0.5 * MM, min(1 * MM, gap / 2))))
        h = verts[col[0]]
        along = (verts[col[1]] - h).normalized()
        e = h + along * LACE[1][0] - vnorm[col[0]] * (TURN_THICK + 1 * MM)
        loc, nrm, _, _ = bvh.find_nearest(e)
        e += nrm * max(0.0, 1.5 * MM - (e - loc).dot(nrm))
        edges.append(e)
    cols = []
    for j in range(n):
        j1 = (j + 1) % n
        (pa, za, oa), (pb, zb, ob) = hem_pol[j], hem_pol[j1]
        cols.append((pa, za, tops[j], edges[j]))
        cols.append((pa + math.remainder(pb - pa, math.tau) / 2, (za + zb) / 2,
                     (tops[j] + tops[j1]) / 2, (edges[j] + edges[j1]) / 2))
    waves = round(len(cols) / 4.2)
    rings = [[], [], []]
    for k, (phi, z_h, top, edge) in enumerate(cols):
        d = ldir(phi, side)
        w = math.sin(math.tau * waves * k / len(cols))
        inner = max(0.0, -math.sin(phi)) ** 2
        # Then the flare, hanging from the edge ring's own offset off the thigh.
        n1 = max(LACE[0][1], polar(edge)[2])
        pts = [top.copy(), edge + d * (LACE[1][2] * w),
               skin(leg_axis(z_h + LACE[2][0], side), d, 0.3)[0]
               + d * (n1 + (3.5 * MM + LACE[2][2] * w) * (1 - 0.6 * inner))]
        for ring, pt in zip(rings, pts):
            pt.x = max(pt.x, 2.5 * MM) if side > 0 else min(pt.x, -2.5 * MM)
            ring.append(len(lverts))
            lverts.append(pt)
    m = len(cols)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(m):
            k1 = (k + 1) % m
            lfaces.append((r0[k], r0[k1], r1[k1], r1[k]))
    lparts.append((side, f0, len(lfaces)))

# =============================================================================== garter straps
gverts, gfaces, gparts = [], [], []
for side in (1, -1):
    f0 = len(gfaces)
    zh = z_hem(STRAP_PHI)
    zs = ([zh + 0.015, zh + 0.004, zh - 0.010] + [float(z) for z in np.linspace(zh - 0.026, 0.815, 7)]
          + [Z_LIFT, 0.790, 0.783, 0.778, 0.774] + list(TAB_ROWS))
    d0 = ldir(STRAP_PHI, side)
    lip = []
    for z in (0.760, 0.764, 0.767, 0.769, 0.771):
        a = leg_axis(z, side)
        far = farthest(s_tree, a, d0)
        if far is not None:
            lip.append(far - skin(a, d0, 0.3)[1])
    lip_n = max(lip) + ON_STOCKING
    rows = []
    for z in zs:
        on_stocking = z <= TAB_ROWS[0] + 1e-6
        width = (TAB_BOTTOM_W if z <= TAB_ROWS[-1] + 1e-6 else TAB_W) if on_stocking else STRAP_W
        a = leg_axis(z, side)
        radius = skin(a, d0, 0.3)[1]
        row = []
        for f in (-0.5, 0.0, 0.5):
            d = ldir(STRAP_PHI + f * width / radius, side)
            if on_stocking:
                dist = farthest(s_tree, a, d) + ON_STOCKING + (TAB_DOME if f == 0.0 else 0.0)
            else:
                s = smoothstep((Z_LIFT - z) / (Z_LIFT - Z_LIP))
                dist = skin(a, d, 0.3)[1] + STRAP_N * (1 - s) + lip_n * s
            row.append(len(gverts))
            gverts.append(a + d * dist)
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(2):
            gfaces.append((r0[k], r0[k + 1], r1[k + 1], r1[k]))
    gparts.append((side, f0, len(gfaces)))


# =============================================================================== objects
def orient_leg_parts(vs, fs, parts):
    for side, f0, f1 in parts:
        probe = fs[(f0 + f1) // 2]
        c = sum((vs[i] for i in probe), Vector()) / len(probe)
        radial = c - leg_axis(c.z, side)
        radial.z = 0.0
        if newell(vs, probe).dot(radial) < 0:
            for f in range(f0, f1):
                fs[f] = tuple(reversed(fs[f]))


orient_leg_parts(lverts, lfaces, lparts)
orient_leg_parts(gverts, gfaces, gparts)
front_face = faces[5 * C2]          # pelvis row 5, column 0: the front centre must face +y
assert newell(verts, front_face).y > 0, "shorts winding is inverted"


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


shorts_obj = make("DOR_Shorts", verts, faces)
lace_obj = make("DOR_ShortsLace", lverts, lfaces)
garter_obj = make("DOR_Garters", gverts, gfaces)
print(f"OUT seam points {len(S)} crotch low z {min(p.z for p in seam):.3f} front y {seam[0].y:+.3f} "
      f"back y {seam[-1].y:+.3f}; leg columns {len(legs[1][0])}; body pokes per round {poke_rounds}")
print("OUT poke samples (round, body point, mm out)", poke_samples)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
