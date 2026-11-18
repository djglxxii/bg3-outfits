"""Dorothy stage 3e: open cropped denim vest with satin shoulder bows (original geometry).

Outline, from the turnaround and the photo: narrow front panels hanging over the outer bust, leaving
the corset and its lace showing between them; straps about 4.5 cm wide over the shoulders; deep
armholes down to the underbust; a high round back neckline at the base of the neck; a cropped hem
just above the belt that covers the ends of the corset's lace.

Topology: on each side a back patch (centre back to the side seam and back armhole, up to the back
neckline and shoulder seam) and a front patch (side seam and front armhole to the front edge, up to
the shoulder seam). They share the side and shoulder seams, and the two backs share the centre-back
column. Each patch is a Coons patch in a chart (psi, h) around the torso, evened out by Laplacian
smoothing on the body. Chart rays: below Z_SPH horizontal from the torso axis at height h, as for
the corset; above it from the axis point at Z_SPH, tilted up by (h - Z_SPH) / R_C, so they fan over
the shoulders. Every vertex moves only along its ray, relaxed as a taut membrane with clearance from
the skin and, measured along the ray, from the corset, its lace and the shorts. All edges are turned.

Bows: on each strap a knot, two standing loops (toward the neck and the arm) and two short tails
lying on the strap, one down the front and one down the back, clear of the arm.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_vest.py -- [--save]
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

Z_SPH, R_C = 1.40, 0.12  # chart: horizontal rays below Z_SPH, a fan from the axis above it
XLIM = 0.16              # torso sections stop short of the arms (inner arm x >= 0.174 below z 1.40)
NB_U, NF_U = 13, 6       # columns: back patch (centre back .. side), front patch (side .. front edge)
NV, K_AB = 18, 5         # rows from the hem to the top; the side seam is rows 0..K_AB
OFF = 5.0 * MM           # off the skin
EDGE_OFF = 6.0 * MM      # at the edges, room for the facings
UNDER_GAP = 4.0 * MM     # along the ray, outside the corset, its lace and the shorts
POKE_BODY, POKE_UNDER = 3.0 * MM, 3.0 * MM
ITERS, LAM = 300, 0.5
TURN_THICK, TURN_ROUND = 1.5 * MM, 0.6 * MM
UNDER = ("DOR_Corset", "DOR_CorsetLace", "DOR_Shorts")

BOW_F = 0.55             # bow centre on the shoulder seam: 0 at the neck point, 1 at the shoulder point
# The bow faces forward: its loops stand in the shoulder's frontal plane with their two ribbon layers
# one in front of the other, so the front and back views show the ribbon's broad face. The knot wraps
# the loops' pinched ends (a_b deep along the strap, a_n tall) and is slit at its lower front and
# lower back corners, where the tails leave along the strap.
KNOT = dict(half_t=7 * MM, a_b=4.5 * MM, a_n=6.5 * MM, n=8.2 * MM, power=4, sides=16, swell=1.08)
LOOP = dict(t_in=5 * MM, depth=7 * MM, pinch=0.22, bulge=1.0 * MM, w_in=10 * MM, w_out=22 * MM,
            round_end=0.3, segments=24, flat=2 * MM, ramp=8 * MM)
LOOPS = (dict(sigma=1, length=36 * MM, rise=math.radians(38)),     # toward the arm
         dict(sigma=-1, length=32 * MM, rise=math.radians(52)))    # toward the neck, steeper
TAIL = dict(b0=1 * MM, n_in=2.8 * MM, w0=4 * MM, w1=14 * MM, flare=28 * MM, notch=10 * MM,
            settle=(3 * MM, 16 * MM), n_rest=1.5 * MM, ripple=0.4 * MM,
            rows=(0, 1.5, 3, 5, 7, 10, 14, 19, 25, 32, 40, 49, 58, 68, 78, 88))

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


def pdir(psi):
    """Around the torso: 0 back, 90 left (+x), 180 front, 270 right."""
    return Vector((math.sin(psi), -math.cos(psi), 0.0))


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


_axis = {}


def torso_axis(z):
    """Centroid of the torso's convex cross-section at z (on the midline)."""
    key = round(z, 3)
    if key not in _axis:
        _axis[key] = centroid_y(hull2d(section(key)[:, :2]))
    return Vector((0.0, _axis[key], z))


def newell(vs, face):
    n = Vector()
    pts = [vs[i] for i in face]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return n


# =============================================================================== chart
A_SPH = torso_axis(Z_SPH)


def chart_ray(psi, h):
    if h <= Z_SPH:
        return torso_axis(h), pdir(psi)
    b = (h - Z_SPH) / R_C
    return A_SPH.copy(), Vector((math.sin(psi) * math.cos(b), -math.cos(psi) * math.cos(b), math.sin(b)))


def chart_of(p):
    """Chart coordinates of the ray through p."""
    if p.z <= Z_SPH:
        return math.atan2(p.x, -(p.y - torso_axis(p.z).y)), p.z
    v = p - A_SPH
    return math.atan2(v.x, -v.y), Z_SPH + R_C * math.atan2(v.z, math.hypot(v.x, v.y))


def skin_hit(psi, h):
    o, d = chart_ray(psi, h)
    hit = bvh.ray_cast(o, d, 0.5)
    if hit[0] is None:
        raise RuntimeError(f"no skin at psi {math.degrees(psi):.1f} h {h:.3f}")
    return hit[0], hit[3], o, d


def K(psi_deg, h):
    return math.radians(psi_deg), h


def P(x, y, z):
    return chart_of(Vector((x, y, z)))


# =============================================================================== outline (left side)
# Landmarks: shoulder top z 1.548 at the neck point (x 0.072), 1.530 at x 0.12; back of the neck
# y -0.084 at z 1.52; the arm leaves the torso at psi ~95 (front) and ~55 (back) above z 1.41.
NP = P(0.072, -0.035, 1.548)        # neck point: inner end of the shoulder seam
SP = P(0.120, -0.035, 1.530)        # shoulder point: outer end, top of the armhole
CBN = P(0.0, -0.084, 1.515)         # centre-back neck
CBH, SH, FH = K(0, 1.245), K(88, 1.245), K(128, 1.241)   # hem at the centre back, side seam, front edge
AB = K(87, 1.325)                   # armhole bottom, on the side seam
OUTLINE = dict(
    hem_b=[CBH, SH],
    hem_f=[SH, K(108, 1.2435), FH],
    cb=[CBH, CBN],
    side=[SH, AB],
    arm_b=[AB, K(74, 1.337), K(62, 1.358), K(54, 1.388), P(0.135, -0.095, 1.43), P(0.135, -0.093, 1.47),
           P(0.13, -0.075, 1.505), SP],
    arm_f=[AB, K(94, 1.343), K(100, 1.368), K(103, 1.40), P(0.125, 0.05, 1.44), P(0.122, 0.035, 1.48),
           P(0.12, 0.0, 1.515), SP],
    front=[FH, K(130, 1.29), K(136, 1.33), P(0.093, 0.15, 1.365), P(0.092, 0.125, 1.40), P(0.088, 0.085, 1.45),
           P(0.08, 0.045, 1.50), P(0.076, 0.005, 1.535), NP],
    neck_b=[CBN, P(0.03, -0.082, 1.519), P(0.055, -0.069, 1.533), P(0.067, -0.05, 1.544), NP],
    seam=[NP, SP],
)
# Lead-in points that set a curve's start tangent: the back neckline leaves the centre back level (it
# meets its mirror image without a point), and both armhole halves leave the armhole bottom level, so
# it is a U, not a V.
GHOSTS = dict(
    neck_b=(-OUTLINE["neck_b"][1][0], OUTLINE["neck_b"][1][1]),
    arm_b=(2 * AB[0] - OUTLINE["arm_b"][1][0], OUTLINE["arm_b"][1][1]),
    arm_f=(2 * AB[0] - OUTLINE["arm_f"][1][0], OUTLINE["arm_f"][1][1]),
)


def spline(keys, per_seg=60, ghost=None):
    """Centripetal Catmull-Rom through chart points (psi scaled to metres at r 0.13); `ghost` is an
    optional lead-in point before the first key."""
    pts = [np.array((k[0] * 0.13, k[1])) for k in keys]
    if len(pts) == 2:
        out = [pts[0] + (pts[1] - pts[0]) * t for t in np.linspace(0.0, 1.0, per_seg + 1)]
    else:
        lead = np.array((ghost[0] * 0.13, ghost[1])) if ghost else 2 * pts[0] - pts[1]
        ext = [lead] + pts + [2 * pts[-1] - pts[-2]]
        out = []
        for k in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[k - 1:k + 3]
            t1 = np.linalg.norm(p1 - p0) ** 0.5
            t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5
            t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5
            ts = np.linspace(t1, t2, per_seg + 1)
            for t in ts if k == len(ext) - 3 else ts[:-1]:
                a1 = (t1 - t) / t1 * p0 + t / t1 * p1
                a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
                a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
                b1 = (t2 - t) / t2 * a1 + t / t2 * a2
                b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
                out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return [(c[0] / 0.13, c[1]) for c in out]


def resample(keys, count, ghost=None):
    """count + 1 chart points at equal arc length on the skin along the curve through the keys."""
    dense = spline(keys, ghost=ghost)
    pts = [skin_hit(*c)[0] for c in dense]
    arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    targets = np.linspace(0.0, arc[-1], count + 1)
    out = np.stack([np.interp(targets, arc, [c[0] for c in dense]), np.interp(targets, arc, [c[1] for c in dense])], 1)
    out[0], out[-1] = dense[0], dense[-1]
    return out, arc[-1]


counts = dict(hem_b=NB_U, hem_f=NF_U, cb=NV, side=K_AB, arm_b=NV - K_AB, arm_f=NV - K_AB, front=NV,
              neck_b=NB_U - NF_U, seam=NF_U)
B = {}
lengths = {}
for name, keys in OUTLINE.items():
    B[name], lengths[name] = resample(keys, counts[name], GHOSTS.get(name))
print("OUT outline lengths cm", " ".join(f"{k} {v * 100:.1f}" for k, v in lengths.items()))


def coons(bottom, top, left, right):
    nu, nv = len(bottom) - 1, len(left) - 1
    assert len(top) == nu + 1 and len(right) == nv + 1
    for a, b in ((bottom[0], left[0]), (bottom[-1], right[0]), (top[0], left[-1]), (top[-1], right[-1])):
        assert np.allclose(a, b, atol=1e-6), (a, b)
    G = np.zeros((nv + 1, nu + 1, 2))
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            G[j, i] = ((1 - v) * bottom[i] + v * top[i] + (1 - u) * left[j] + u * right[j]
                       - (1 - u) * (1 - v) * bottom[0] - u * (1 - v) * bottom[-1]
                       - (1 - u) * v * top[0] - u * v * top[-1])
    return G


def skin_grid(G):
    return [[skin_hit(*G[j, i])[0] for i in range(G.shape[1])] for j in range(G.shape[0])]


def folded(G, S, j, i):
    """Whether quad (j, i) faces into the body (by its corners' skin points)."""
    if not (0 <= j < G.shape[0] - 1 and 0 <= i < G.shape[1] - 1):
        return False
    n = newell([S[j][i], S[j][i + 1], S[j + 1][i + 1], S[j + 1][i]], [0, 1, 2, 3])
    return n.dot(chart_ray(*((G[j, i] + G[j + 1, i + 1]) / 2))[1]) <= 0


def folds(G):
    S = skin_grid(G)
    return [(j, i) for j in range(G.shape[0] - 1) for i in range(G.shape[1] - 1) if folded(G, S, j, i)]


def equalize(G, rows):
    """Respace the interior points of every interior row (or column) at equal arc length on the skin,
    sliding them along the line's own path. Coons bunches the columns against the concave back armhole;
    this spreads them without moving any line across another."""
    G = G.copy()
    nj, ni = G.shape[:2]
    for line in range(1, (nj if rows else ni) - 1):
        idx = [(line, i) for i in range(ni)] if rows else [(j, line) for j in range(nj)]
        chart = [G[a] for a in idx]
        dense = [a + (b - a) * t for a, b in zip(chart, chart[1:]) for t in np.linspace(0.0, 1.0, 8, endpoint=False)]
        dense.append(chart[-1])
        pts = [skin_hit(*c)[0] for c in dense]
        arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
        targets = np.linspace(0.0, arc[-1], len(idx))
        for k in range(1, len(idx) - 1):
            G[idx[k]] = (np.interp(targets[k], arc, [c[0] for c in dense]), np.interp(targets[k], arc, [c[1] for c in dense]))
    return G


def even_out(G):
    """Rows, then columns, then rows again; a pass that would fold the grid is skipped."""
    for rows in (True, False, True):
        new = equalize(G, rows)
        if not folds(new):
            G = new
    return G


GB0 = coons(B["hem_b"], np.concatenate([B["neck_b"], B["seam"][1:]]), B["cb"],
            np.concatenate([B["side"], B["arm_b"][1:]]))
GF0 = coons(B["hem_f"], B["seam"][::-1], np.concatenate([B["side"], B["arm_f"][1:]]), B["front"])
GB, GF = even_out(GB0), even_out(GF0)


def spacing(G):
    S = skin_grid(G)
    across = [(S[j][i + 1] - S[j][i]).length for j in range(G.shape[0]) for i in range(G.shape[1] - 1)]
    return f"{min(across) * 1000:.1f}..{max(across) * 1000:.1f} mm"


print(f"OUT chart grids: back {GB.shape[1] - 1}x{GB.shape[0] - 1}, front {GF.shape[1] - 1}x{GF.shape[0] - 1}; "
      f"folded quads (row, col) Coons back {folds(GB0)} front {folds(GF0)}, evened back {folds(GB)} "
      f"front {folds(GF)}; column spacing back {spacing(GB0)} -> {spacing(GB)}, front {spacing(GF0)} -> {spacing(GF)}")

# =============================================================================== topology
chart_pts = []
index = {}


def vid(side, patch, j, i):
    """Vertex of a patch grid; the seams and the centre-back column are shared."""
    if patch == "F" and i == 0 and j <= K_AB:
        patch, i = "B", NB_U
    elif patch == "F" and j == NV:
        patch, i = "B", NB_U - i
    if patch == "B" and i == 0:
        side = 1
    key = (side, patch, j, i)
    if key not in index:
        psi, h = (GB if patch == "B" else GF)[j, i]
        index[key] = len(chart_pts)
        chart_pts.append((side * psi, h))
    return index[key]


faces = []
for side in (1, -1):
    for patch, nu in (("B", NB_U), ("F", NF_U)):
        for j in range(NV):
            for i in range(nu):
                q = (vid(side, patch, j, i), vid(side, patch, j, i + 1),
                     vid(side, patch, j + 1, i + 1), vid(side, patch, j + 1, i))
                faces.append(q if side > 0 else q[::-1])
nv = len(chart_pts)


def V(side, patch, j, i):
    return vid(side, patch, j, i)


# Edge chains with the polyline each edge vertex is turned along (into the garment).
def corner_col(side):
    return [V(side, "F", k, NF_U - k) for k in range(4)]


def chains(side):
    hem, front, arm = [], [], []
    hem.append((V(side, "F", 0, NF_U), corner_col(side)))
    for i in range(NF_U - 1, -1, -1):
        hem.append((V(side, "F", 0, i), [V(side, "F", j, i) for j in range(4)]))
    for i in range(NB_U - 1, -1, -1):
        hem.append((V(side, "B", 0, i), [V(side, "B", j, i) for j in range(4)]))
    front.append((V(side, "F", 0, NF_U), corner_col(side)))
    for j in range(1, NV):
        front.append((V(side, "F", j, NF_U), [V(side, "F", j, NF_U - k) for k in range(4)]))
    front.append((V(side, "F", NV, NF_U), [V(side, "B", NV, NB_U - NF_U + k) for k in range(4)]))
    for i in range(NB_U - NF_U - 1, -1, -1):
        front.append((V(side, "B", NV, i), [V(side, "B", NV - k, i) for k in range(4)]))
    arm.append((V(side, "B", K_AB, NB_U), [V(side, "B", K_AB - k, NB_U) for k in range(4)]))
    for j in range(K_AB + 1, NV):
        arm.append((V(side, "B", j, NB_U), [V(side, "B", j, NB_U - k) for k in range(4)]))
    arm.append((V(side, "B", NV, NB_U), [V(side, "B", NV, NB_U - k) for k in range(4)]))
    for j in range(NV - 1, K_AB, -1):
        arm.append((V(side, "F", j, 0), [V(side, "F", j, k) for k in range(4)]))
    return hem, front, arm


hl, fl, al = chains(1)
hr, fr, ar = chains(-1)
CHAINS = [(hl + hr[::-1][1:], False), (fl + fr[::-1][1:], False), (al, True), (ar, True)]
edge_verts = {v for chain, _ in CHAINS for v, _ in chain}
edge_verts |= {col[1] for chain, _ in CHAINS for _, col in chain}   # no crease where the facing ends

# =============================================================================== relaxation
O = np.zeros((nv, 3))
U = np.zeros((nv, 3))
RAD = np.zeros(nv)
for k, (psi, h) in enumerate(chart_pts):
    hit, dist, o, d = skin_hit(psi, h)
    O[k], U[k], RAD[k] = o, d, dist + OFF
tmin = np.array([EDGE_OFF if k in edge_verts else OFF for k in range(nv)])

under_objs = [bpy.data.objects[n] for n in UNDER]
UV, UF = [], []
for ob in under_objs:
    base = len(UV)
    UV += [ob.matrix_world @ v.co for v in ob.data.vertices]
    UF += [tuple(base + i for i in p.vertices) for p in ob.data.polygons]
utree = BVHTree.FromPolygons(UV, UF, all_triangles=False)


def outer_hit(o, d, maxd=0.45):
    """Distance along the ray to its last crossing of an under-layer garment."""
    last, start, went = None, Vector(o), 0.0
    for _ in range(16):
        hit = utree.ray_cast(start, d, maxd - went)
        if hit[0] is None:
            break
        went += hit[3]
        last = went
        start = hit[0] + d * 1e-5
        went += 1e-5
    return last


RADMIN = np.zeros(nv)
for k in range(nv):
    t = outer_hit(Vector(O[k]), Vector(U[k]))
    if t is not None:
        RADMIN[k] = t + UNDER_GAP
print(f"OUT vertices {nv}, over an under-layer {int((RADMIN > 0).sum())}")

edges = set()
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)


def radial_step(k, amount, nrm):
    return max(-0.02, min(0.02, amount / max(0.2, Vector(U[k]).dot(nrm))))


RAD = np.maximum(RAD, RADMIN)
Pp = O + U * RAD[:, None]
for it in range(ITERS):
    avg = np.zeros_like(Pp)
    np.add.at(avg, E[:, 0], Pp[E[:, 1]])
    np.add.at(avg, E[:, 1], Pp[E[:, 0]])
    avg /= deg[:, None]
    RAD += LAM * np.einsum("ij,ij->i", avg - Pp, U)
    RAD = np.maximum(RAD, RADMIN)
    for k in range(nv):
        p = Vector(O[k] + U[k] * RAD[k])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < tmin[k]:
            RAD[k] += radial_step(k, tmin[k] - dd, nrm)
    Pp = O + U * RAD[:, None]
verts = [Vector(p) for p in Pp]
shell_n = len(faces)

# Body and under-layer points still too close under the vest: push the faces over them out.
probes = [(Vector(p), POKE_BODY) for p in BVN[(BVN[:, 2] > 1.23) & (BVN[:, 2] < 1.60) & (np.abs(BVN[:, 0]) < 0.2)]]
probes += [(p, POKE_UNDER) for p in UV if 1.22 < p.z < 1.42]
probe_rays = []
for p, need in probes:
    o, d = chart_ray(*chart_of(p))
    probe_rays.append((o, d, (p - o).length, need))
poke_rounds = []
for _ in range(8):
    tree = BVHTree.FromPolygons(verts, faces, all_triangles=False)
    shift = {}
    for o, d, r_p, need in probe_rays:
        hit = tree.ray_cast(o, d, 0.6)
        if hit[0] is None or hit[3] < r_p - 0.015:
            continue
        if hit[3] < r_p + need:
            for k in faces[hit[2]]:
                shift[k] = max(shift.get(k, 0.0), r_p + need - hit[3] + 0.5 * MM)
    poke_rounds.append(len(shift))
    if not shift:
        break
    for k, amount in shift.items():
        RAD[k] += amount / max(0.2, float(np.dot(U[k], U[k])))
        verts[k] = Vector(O[k] + U[k] * RAD[k])

# =============================================================================== turned edges
vnorm = [Vector() for _ in verts]
for f in faces:
    fn = newell(verts, f)
    for k in f:
        vnorm[k] += fn
vnorm = [n.normalized() for n in vnorm]


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


# The rounded edge: each edge vertex gets a ring vertex half the thickness under it, drawn in a little
# perpendicular to the edge. The facing is an inset copy of the shell faces along the edge (their inner
# vertices TURN_THICK under the shell, the edge vertices replaced by the ring), so it follows the
# shell's own creases and triangulation; the grid meets the armhole bottom and the neck point at a
# slant, and facings laid out on their own cut through the shell there. A corner face becomes one
# facing face.
RING, COPY = {}, {}
for chain, closed in CHAINS:
    for k, (e, col) in enumerate(chain):
        if e in RING:
            continue
        p, n = verts[e], vnorm[e]
        into = verts[col[1]] - p
        if not closed and k in (0, len(chain) - 1):
            inward = (into - n * into.dot(n)).normalized()
        else:
            inward = n.cross(verts[chain[(k + 1) % len(chain)][0]] - verts[chain[k - 1][0]]).normalized()
            if inward.dot(into) < 0:
                inward = -inward
        q = p - n * (TURN_THICK / 2) - inward * TURN_ROUND
        if abs(p.x) < 1e-9:
            q.x = 0.0
        RING[e] = add(q)


def inset(v):
    if v not in COPY:
        w = verts[v] - vnorm[v] * TURN_THICK
        if abs(verts[v].x) < 1e-9:
            w.x = 0.0
        COPY[v] = add(w)
    return COPY[v]

directed = {}
for fi, f in enumerate(faces):
    for k in range(4):
        directed[(f[k], f[(k + 1) % 4])] = (fi, k)
faced = []
for chain, closed in CHAINS:
    vs = [e for e, _ in chain]
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else [])
    for a, b in pairs:
        fi, k = directed.get((a, b)) or directed[(b, a)]
        fa, fb = faces[fi][k], faces[fi][(k + 1) % 4]
        faces.append((RING[fa], RING[fb], fb, fa))
        if fi not in faced:
            faced.append(fi)
for fi in faced:
    f = faces[fi]
    m = {v: RING[v] if v in RING else inset(v) for v in f}
    faces.append((m[f[0]], m[f[3]], m[f[2]], m[f[1]]))     # reversed winding, same split diagonal
assert newell(verts, faces[NV // 2 * NB_U + NB_U // 2]).y < 0, "vest winding is inverted"

# =============================================================================== bows
bverts, bfaces, bparts = [], [], []


def badd(p):
    bverts.append(Vector(p))
    return len(bverts) - 1


def grid_pos(side, patch, i_f, j_f):
    nu = NB_U if patch == "B" else NF_U
    i_f, j_f = min(max(i_f, 0.0), nu), min(max(j_f, 0.0), NV)
    i0, j0 = min(int(i_f), nu - 1), min(int(j_f), NV - 1)
    fi, fj = i_f - i0, j_f - j0
    ids = (V(side, patch, j0, i0), V(side, patch, j0, i0 + 1), V(side, patch, j0 + 1, i0 + 1), V(side, patch, j0 + 1, i0))
    ws = ((1 - fi) * (1 - fj), fi * (1 - fj), fi * fj, (1 - fi) * fj)
    p = sum((verts[k] * w for k, w in zip(ids, ws)), Vector())
    n = sum((vnorm[k] * w for k, w in zip(ids, ws)), Vector()).normalized()
    return p, n


_columns = {}


def column_j(side, patch, i_f, dist):
    """Row coordinate at arc length `dist` down a (fractional) grid column from the shoulder seam."""
    key = (side, patch, round(i_f, 4))
    if key not in _columns:
        js = np.linspace(NV, 0, NV * 20 + 1)
        pts = [grid_pos(side, patch, i_f, j)[0] for j in js]
        _columns[key] = (js, np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])]))
    js, arc = _columns[key]
    return float(np.interp(dist, arc, js))


seam_len = {s: sum((verts[V(s, "B", NV, NB_U - NF_U + k + 1)] - verts[V(s, "B", NV, NB_U - NF_U + k)]).length
                   for k in range(NF_U)) for s in (1, -1)}


def strap(side, t, b):
    """Point and normal on the strap: t metres along the shoulder seam from the bow centre (+ toward the
    shoulder point), b metres along the strap (+ down the front, - down the back)."""
    k = (BOW_F + t / seam_len[side]) * NF_U
    patch, i_f = ("F", NF_U - k) if b >= 0 else ("B", NB_U - NF_U + k)
    return grid_pos(side, patch, i_f, column_j(side, patch, i_f, abs(b)))


class Part:
    def __init__(self, name, side, centre=None):
        self.name, self.side, self.centre, self.f0 = name, side, centre, len(bfaces)


def build_bow(side):
    kn = KNOT
    c0, n0 = strap(side, 0.0, 0.0)
    t_dir = strap(side, 1 * MM, 0.0)[0] - strap(side, -1 * MM, 0.0)[0]
    t_dir = (t_dir - n0 * t_dir.dot(n0)).normalized()
    b_dir = strap(side, 0.0, 1 * MM)[0] - strap(side, 0.0, -1 * MM)[0]
    b_dir = (b_dir - n0 * b_dir.dot(n0) - t_dir * b_dir.dot(t_dir)).normalized()
    k0 = c0 + n0 * kn["n"]

    def on_strap(t, b, n):
        p, nrm = strap(side, t, b)
        return p + nrm * n

    # Knot: a boxy tube across the strap, open at both ends (loops), slit at its lower corners (tails).
    part = Part("knot", side, k0)
    slits = (kn["sides"] * 5 // 8, kn["sides"] * 7 // 8)
    rings = []
    for t, swell in ((-kn["half_t"], 1.0), (0.0, kn["swell"]), (kn["half_t"], 1.0)):
        ring = []
        for i in range(kn["sides"]):
            if i in slits:
                ring.append(None)
                continue
            a = math.tau * i / kn["sides"]
            c, s = math.cos(a), math.sin(a)
            sb = math.copysign(abs(c) ** (2 / kn["power"]), c) * kn["a_b"] * swell
            sn = math.copysign(abs(s) ** (2 / kn["power"]), s) * kn["a_n"]
            ring.append(badd(on_strap(t, sb, kn["n"] + sn)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(kn["sides"]):
            j = (i + 1) % kn["sides"]
            if i in slits or j in slits:
                continue
            bfaces.append((a[i], a[j], b[j], b[i]))
    part.f1 = len(bfaces)
    bparts.append(part)

    # Loops: flattened ribbon tubes leaving the knot's open ends level, then standing up at `rise`;
    # the ribbon's width lies in the bow's plane and its two layers are stacked along the strap.
    lp = LOOP
    for spec in LOOPS:
        sigma, length, rise = spec["sigma"], spec["length"], spec["rise"]
        steps = 200
        ls = np.linspace(0.0, length, steps + 1)
        ang = [rise * smoothstep((l - lp["flat"]) / lp["ramp"]) for l in ls]
        xs, ys = [0.0], [0.0]
        for (l0, a0), (l1, a1) in zip(zip(ls, ang), zip(ls[1:], ang[1:])):
            am = (a0 + a1) / 2
            xs.append(xs[-1] + (l1 - l0) * math.cos(am))
            ys.append(ys[-1] + (l1 - l0) * math.sin(am))
        part = Part(f"loop{sigma:+d}", side, None)
        cols = []
        for i in range(lp["segments"]):
            s = math.tau * i / lp["segments"]
            e = (1 + math.cos(s)) / 2
            x, y, a = (float(np.interp(length * e, ls, arr)) for arr in (xs, ys, ang))
            axis = k0 + t_dir * (sigma * (lp["t_in"] + x)) + n0 * y
            perp = -t_dir * (sigma * math.sin(a)) + n0 * math.cos(a)
            pinch = lp["pinch"] + (1 - lp["pinch"]) * e
            off = lp["depth"] * pinch * math.sin(s)
            w = lp["w_in"] + (lp["w_out"] - lp["w_in"]) * e ** 0.6 * (1 - lp["round_end"] * e ** 8)
            sgn = 1 if math.sin(s) >= 0 else -1
            cols.append([badd(axis + b_dir * (off + bulge * sgn) + perp * u)
                         for u, bulge in ((-w / 2, 0.0), (0.0, lp["bulge"]), (w / 2, 0.0))])
        part.centre = k0 + t_dir * (sigma * (lp["t_in"] + xs[-1] / 2)) + n0 * (ys[-1] / 2)
        for i in range(lp["segments"]):
            a, b = cols[i], cols[(i + 1) % lp["segments"]]
            for r in range(2):
                bfaces.append((a[r], b[r], b[r + 1], a[r + 1]))
        part.f1 = len(bfaces)
        bparts.append(part)

    # Tails: gathered low inside the knot, out through its corner slits, settling onto the strap, V-cut.
    tl = TAIL
    s0, s1 = tl["settle"]
    for sigma in (1, -1):
        part = Part(f"tail{sigma:+d}", side)
        rows = []
        for idx, s_mm in enumerate(tl["rows"]):
            s = s_mm * MM
            w = tl["w0"] + (tl["w1"] - tl["w0"]) * smoothstep(s / tl["flare"])
            if s <= s0:
                n = tl["n_in"]
            elif s < s1:
                n = tl["n_rest"] + (tl["n_in"] - tl["n_rest"]) * (1 - smoothstep((s - s0) / (s1 - s0)))
            else:
                n = tl["n_rest"] + tl["ripple"] * math.sin(math.pi * (s - s1) / (40 * MM)) ** 2
            last = idx == len(tl["rows"]) - 1
            row = []
            for f in (-0.5, 0.0, 0.5):
                along = s - (tl["notch"] * (1 - 2 * abs(f)) if last else 0.0)
                row.append(badd(on_strap(f * w, sigma * (tl["b0"] + along), n)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for r in range(2):
                bfaces.append((a[r], a[r + 1], b[r + 1], b[r]))
        part.f1 = len(bfaces)
        bparts.append(part)


for side in (1, -1):
    build_bow(side)

shell_tree = BVHTree.FromPolygons(verts, faces[:shell_n], all_triangles=False)
for part in bparts:
    pf = range(part.f0, part.f1)

    def centroid(f):
        return sum((bverts[k] for k in bfaces[f]), Vector()) / len(bfaces[f])
    if part.name.startswith("tail"):
        probe = pf[len(pf) // 2]
        out = shell_tree.find_nearest(centroid(probe))[1]
    else:
        probe = max(pf, key=lambda f: (centroid(f) - part.centre).length)
        out = centroid(probe) - part.centre
    if newell(bverts, bfaces[probe]).dot(out) < 0:
        for f in pf:
            bfaces[f] = tuple(reversed(bfaces[f]))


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


make("DOR_Vest", verts, faces)
make("DOR_VestBows", bverts, bfaces)
gap = RAD - (RADMIN - UNDER_GAP)
over = RADMIN > 0
print(f"OUT shell along-ray clearance over the under-layers mm: min {gap[over].min() / MM:.1f} "
      f"median {np.median(gap[over]) / MM:.1f}; body pokes per round {poke_rounds}")
vest_tree = BVHTree.FromPolygons(verts, faces, all_triangles=False)
for ob in under_objs:
    ov = [ob.matrix_world @ v.co for v in ob.data.vertices]
    t = BVHTree.FromPolygons(ov, [tuple(p.vertices) for p in ob.data.polygons], all_triangles=False)
    print(f"OUT crossings vest x {ob.name}: {len(vest_tree.overlap(t))}")
bow_tree = BVHTree.FromPolygons(bverts, bfaces, all_triangles=False)
bgaps = [(p - shell_tree.find_nearest(p)[0]).dot(shell_tree.find_nearest(p)[1]) / MM for p in bverts]
print(f"OUT crossings bows x vest: {len(bow_tree.overlap(vest_tree))}; bow gap to the vest shell mm "
      f"min {min(bgaps):.2f}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
