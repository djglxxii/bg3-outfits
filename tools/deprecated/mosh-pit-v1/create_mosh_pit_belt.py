"""Mosh Pit stage 3b: the belt over the cutoffs, its tail and its buckle (HUM_F, camp body item, projects/mosh-pit-top).

Runs tools/create_mosh_pit_cutoffs_details.py (which runs the shell) and adds, from the fit diagram
(reference/game/mosh-pit/01-body-fit-diagram.png, 1 px = 1 mm) and spec.md:
- the band: near-black leather 43 mm wide and 3.5 mm thick [spec], its edges along the diagram's red lines
  (belt_edges in the details script: 103.6-107.9 cm at the front centre, 106.3-110.6 at the back) and at least 1 mm
  under the shorts' top edge [mine; spec: "immediately below waistband lip"]. It lies BELT_GAP off the shorts [plan
  §5.2], measured along the shorts' normal (references/close-fitting.md §6), and is taut: each row round the waist
  follows the convex hull of the shorts at its height, and across its width it is straight, pushed out wherever the
  shorts bulge between its edges (Dorothy's belt). Its edges are rounded right round.
- the buckle at the centre front: a rounded rectangular frame 66 x 55 mm with a 4.5 mm rim [spec], 4 mm deep and
  corners 7 mm round [mine], centred on the belt (spec: 108.5 to 103.0 at the front centre). Its prong hinges on the
  bar at her right [diagram: the prong drawn from the left bar of the front view] and lies on the tail into the first
  hole.
- the tail: over the band from under the hinge bar, through the frame, past it to her left and through her left front
  loop [spec: "largely tucked through a front loop"; plan §4.2], ending 15 mm past that loop with corners 12 mm round
  [mine]. Five holes 3.7 mm across, 19 mm apart [spec], the second at x 42 [diagram: dots at 42, 62, 81]: the first
  takes the prong, the last is under the loop. They are pits 3 mm deep [mine]: the band under the tail shows no
  further through a real hole. The spec's keeper lies "mostly under the overlap" and the diagram shows none: left out.
The badge (plan §5.7) is burned into the band at the centre back at stage 6: nothing here.

The loops are rebuilt here over the belt (the details script's loop(), settled against the belt too), so the left
front loop takes the tail.

Objects in MP_Top, material MP_Top, face attribute MP_Region: MP_Belt (band 30, tail 31, hole walls 32) and MP_Buckle
(frame 33, prong 34). Every face is unique: the badge sits at the back, the buckle and tail at the front (plan §5.5).

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_belt.py -- [--save]
"""
import json
import math
import runpy
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
sys.argv = ["blender", "--"] + [a for a in ARGS if a != "--save"]
D = runpy.run_path(str(ROOT / "tools/create_mosh_pit_cutoffs_details.py"))
T0 = time.time()
G = D["G"]
MM, H0 = ml.MM, G["H0"]
SHELL = D["SHELL"]
REVIEW = ROOT / "projects/mosh-pit-top/review"
TAGS = dict(band=30, tail=31, hole=32, frame=33, prong=34)
report = {}

# ------------------------------------------------------------------------------------------------ design
BELT_GAP, BELT_T = D["BELT_GAP"], D["BELT_T"]         # shared with the loops
TAIL_GAP, TAIL_T = D["TAIL_GAP"], D["TAIL_T"]
TOP_DROP = 1.0 * MM         # the band's top stays this far under the shorts' top edge [mine]
NW = 6                      # rows across the band's face (6.6 mm apart)
EDGE_STEPS = 4              # the half-round edges
STEP = 5.0 * MM             # stations round the waist [mine]
INNER = (NW, NW // 2, 0)    # the rows the hidden inner face keeps
RING_SIG = 4.0              # degrees: the rows' smoothing round the waist (about 10 mm) [mine]
EDGE_SIG = 5.0              # degrees: the edges' smoothing [mine]
FRAME_HU, FRAME_HV = 33.0 * MM, 27.5 * MM       # half the frame's outer width and height [spec 6.6 x 5.5 cm]
BAR = 4.5 * MM              # the rim [spec ~0.45 cm]
FRAME_T = 4.0 * MM          # depth [mine]
FRAME_CH = 1.2 * MM         # the bars' rounded section corners [mine]
FRAME_RC = 7.0 * MM         # the frame's outer corners [mine; spec "softly rounded"]
OVER_GAP = 0.3 * MM         # metal over leather [Sock Hop's GAP]
PRONG_R = 1.2 * MM          # [mine]
HOLE_R = 1.85 * MM          # [spec 0.37 cm]
HOLE_PITCH = 19.0 * MM      # [spec ~1.9 cm]
HOLE_X2 = 42.0 * MM         # the second hole's x [diagram]
HOLE_DEPTH = 3.0 * MM       # [mine]
TIP_PAST_LOOP = 15.0 * MM   # [mine]
TIP_RC = 12.0 * MM          # [mine]
TAIL_COL = 3.3 * MM         # the tail's columns away from the holes

# ================================================================================================ the band's rows
A = G["pelvis_axis"](1.08)
AY = A.y
TREE = SHELL.tree
DEG = np.arange(-180.0, 180.0, 0.25)


def direction(deg):
    th = math.radians(deg)
    return Vector((math.sin(th), math.cos(th), 0.0))        # 0 the front centre, + toward her left (+x)


UNDER = list(D["TREES"])        # the shell and the details on it that the band passes over (fly, pocket edges, yoke...)


def hit(deg, z, trees=None):
    """The outermost surface under the band in this direction at height z, and its normal."""
    d = direction(deg)
    a = Vector((0.0, AY, z))
    best = (None, None, -1.0)
    for t in trees or UNDER:
        loc, nrm = ml.from_outside(t, a, d)
        if loc is not None and (loc - a).dot(d) > best[2]:
            best = (loc, nrm, (loc - a).dot(d))
    return best[0], best[1]


def top_z(deg):
    """The shorts' top edge in this direction (z), found by bisection: rays at 1.06 meet the shorts all round."""
    lo, hi = 1.06, 1.14
    for _ in range(24):
        m = (lo + hi) / 2
        if hit(deg, m, [TREE])[0] is None:
            hi = m
        else:
            lo = m
    return lo


def edges_at(deg):
    """The band's lower and upper edge (z) in this direction: the diagram's lines where the ray meets the shorts,
    the top at most TOP_DROP under the shorts' top edge."""
    cap = top_z(deg) - TOP_DROP
    out = []
    for which in (0, 1):
        z = 1.06
        for _ in range(12):
            p, _ = hit(deg, z, [TREE])
            z_new = min(D["zof"](D["belt_edges"](p)[which]), cap)
            if abs(z_new - z) < 1e-5:
                break
            z = z_new
        out.append(z)
    return out + [cap]


def gauss_ring(col, sig):
    k = int(3 * sig / 0.25)
    w = np.exp(-0.5 * (np.arange(-k, k + 1) * 0.25 / sig) ** 2)
    w /= w.sum()
    pad = np.concatenate([col[-k:], col, col[:k]])
    return np.convolve(pad, w, mode="valid")


EDGES = np.array([edges_at(float(a)) for a in DEG])
# The diagram's lines meet in a V at the centre front (their tables are keyed by |x|); a strap can't bend in its own
# plane, so both edges are smoothed round the waist [mine: 5 degrees, about 12 mm there], the top kept under its cap.
for j in (0, 1):
    EDGES[:, j] = gauss_ring(EDGES[:, j], EDGE_SIG)
EDGES[:, 1] = np.minimum(EDGES[:, 1], EDGES[:, 2])
EDGES = EDGES[:, :2]
INSET = BELT_T / 2                       # the half-round edges reach this far past the face's edge rows
ZK = np.stack([EDGES[:, 0] + INSET + (EDGES[:, 1] - EDGES[:, 0] - 2 * INSET) * k / NW for k in range(NW + 1)], axis=1)
REQ = np.zeros_like(ZK)
for k in range(NW + 1):
    hits = [hit(float(a), float(ZK[i, k])) for i, a in enumerate(DEG)]
    hull = ml.hull2d([(p.x, p.y) for p, _ in hits])
    for i, (a, (p, n)) in enumerate(zip(DEG, hits)):
        d = direction(float(a))
        r_hit = Vector((p.x, p.y - AY, 0.0)).length
        r_hull = ml.ray_poly((0.0, AY), (d.x, d.y), hull)
        cos_t = max(0.7, math.hypot(n.x, n.y))
        REQ[i, k] = max(r_hit, r_hull) + BELT_GAP / cos_t
# Straight across the width, pushed out where the shorts bulge between the edges.
LINE = np.stack([REQ[:, 0] + (REQ[:, NW] - REQ[:, 0]) * k / NW for k in range(NW + 1)], axis=1)
PUSH = np.maximum((REQ - LINE).max(axis=1), 0.0)
R0 = LINE + PUSH[:, None]


# Each row smoothed round the waist as points, not as a radius (a radius smoothed over angle swells where the waist
# curves most: 5 mm at the front in 12 passes), and never moved inward (Sock Hop's belt): only the hull's own kinks
# and the bumps of the details under it spread to their neighbours.
TH = np.radians(DEG)
R = R0.copy()
for k in range(NW + 1):
    S = R0[:, k].copy()
    for _ in range(12):
        S = np.maximum(np.hypot(gauss_ring(S * np.sin(TH), RING_SIG), gauss_ring(S * np.cos(TH), RING_SIG)), R0[:, k])
    R[:, k] = S
LIFT = (R - R0) / MM
i_l, k_l = np.unravel_index(int(np.argmax(LIFT)), LIFT.shape)
report["ring_lift_mm"] = dict(max=round(float(LIFT.max()), 2), p95=round(float(np.percentile(LIFT, 95)), 2),
                              at_deg=float(DEG[i_l]), row=int(k_l))
report["push_max_mm"] = round(float(PUSH.max()) / MM, 2)


def point(deg, k):
    a = (deg + 180.0) % 360.0 - 180.0
    r = float(np.interp(a, DEG, R[:, k], period=360.0))
    z = float(np.interp(a, DEG, ZK[:, k], period=360.0))
    d = direction(a)
    return Vector((d.x * r, AY + d.y * r, z))


# Stations at equal steps along the middle row, one at the front centre.
mid = [point(float(a), NW // 2) for a in DEG]
seg = [(mid[(i + 1) % len(mid)] - mid[i]).length for i in range(len(mid))]
i0 = int(np.argmin(np.abs(DEG)))
order = [(i0 + j) % len(DEG) for j in range(len(DEG))]
arc = np.concatenate([[0.0], np.cumsum([seg[i] for i in order])])
L = float(arc[-1])
NS = int(round(L / STEP))
deg_of = np.concatenate([[DEG[i] for i in order], [DEG[i0] + 360.0]])
deg_of = np.unwrap(np.radians(deg_of))
THETA = [math.degrees(float(np.interp(L * j / NS, arc, deg_of))) for j in range(NS)]
THETA = [(t + 180.0) % 360.0 - 180.0 for t in THETA]
THETA[0] = 0.0
PIN = [[point(t, k) for k in range(NW + 1)] for t in THETA]
report["band"] = dict(length_mm=round(L / MM, 1), stations=NS, station_mm=round(L / NS / MM, 2))

NN, UU = [], []
for s in range(NS):
    nrow, urow = [], []
    for k in range(NW + 1):
        dS = PIN[(s + 1) % NS][k] - PIN[s - 1][k]
        dK = PIN[s][min(k + 1, NW)] - PIN[s][max(k - 1, 0)]
        n = dS.cross(dK).normalized()
        p = PIN[s][k]
        if n.dot(Vector((p.x, p.y - AY, 0.0))) < 0:
            n = -n
        nrow.append(n)
        urow.append((dK - n * n.dot(dK)).normalized())
    NN.append(nrow)
    UU.append(urow)
POUT = [[PIN[s][k] + NN[s][k] * BELT_T for k in range(NW + 1)] for s in range(NS)]

# ================================================================================================ the band
band = ml.Part()
V = []
for s in range(NS):
    loop = [PIN[s][k] for k in INNER]                                  # inner face, top to bottom
    n0, u0 = NN[s][0], UU[s][0]
    cb = PIN[s][0] + n0 * (BELT_T / 2)
    loop += [cb + (-n0 * math.cos(f) - u0 * math.sin(f)) * (BELT_T / 2)
             for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]]
    loop += [POUT[s][k] for k in range(NW + 1)]                         # outer face, bottom to top
    n1, u1 = NN[s][NW], UU[s][NW]
    ct = PIN[s][NW] + n1 * (BELT_T / 2)
    loop += [ct + (n1 * math.cos(f) + u1 * math.sin(f)) * (BELT_T / 2)
             for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]]
    V += loop
m = len(V) // NS
# One winding for every quad, set by a quad on the outer face (references/modelling.md, "Profile sweeps").
k_out = len(INNER) + (EDGE_STEPS - 1) + NW // 2
q0 = [k_out, k_out + 1, m + k_out + 1, m + k_out]
flip = ml.newell(V, q0).dot(NN[0][NW // 2] + NN[1][NW // 2]) < 0
F = []
for s in range(NS):
    s1 = (s + 1) % NS
    for k in range(m):
        k1 = (k + 1) % m
        q = [s * m + k, s * m + k1, s1 * m + k1, s1 * m + k]
        F.append(tuple(reversed(q)) if flip else tuple(q))
band.add(V, F, [TAGS["band"]] * len(F))

# ================================================================================================ the band's outer face as a map
# (sigma along the band from the front centre, + toward her left; v up the face from its middle row; h out from the
# outer face) -> a point and normal. The tail, the buckle and the holes are laid out in it.
mid_out = [POUT[s][NW // 2] for s in range(NS)]
SIG = np.concatenate([[0.0], np.cumsum([(mid_out[(s + 1) % NS] - mid_out[s]).length for s in range(NS)])])
VK = []
for s in range(NS):
    c = np.concatenate([[0.0], np.cumsum([(POUT[s][k + 1] - POUT[s][k]).length for k in range(NW)])])
    VK.append(c - c[NW // 2])
V_HALF = min(min(-v[0], v[-1]) for v in VK)


def _at(s, v, h):
    s %= NS
    vk = VK[s]
    if v <= vk[0]:
        p, n, u = POUT[s][0], NN[s][0], UU[s][0]
        return p + u * (v - vk[0]) + n * h, n
    if v >= vk[-1]:
        p, n, u = POUT[s][NW], NN[s][NW], UU[s][NW]
        return p + u * (v - vk[-1]) + n * h, n
    k = int(np.searchsorted(vk, v) - 1)
    t = (v - vk[k]) / (vk[k + 1] - vk[k])
    n = NN[s][k].lerp(NN[s][k + 1], t).normalized()
    return POUT[s][k].lerp(POUT[s][k + 1], t) + n * h, n


def at(sig, v, h):
    """The point and normal at sigma along the band (m, + toward her left), v up its face, h out from its outer face."""
    a = sig % SIG[-1]
    s = min(int(np.searchsorted(SIG, a, side="right") - 1), NS - 1)
    t = (a - SIG[s]) / (SIG[s + 1] - SIG[s])
    p0, n0 = _at(s, v, h)
    p1, n1 = _at(s + 1, v, h)
    return p0.lerp(p1, t), n0.lerp(n1, t).normalized()


sig_probe = np.linspace(-0.2, 0.2, 801)
x_probe = np.array([at(float(sg), 0.0, 0.0)[0].x for sg in sig_probe])


def sig_at_x(x):
    return float(np.interp(x, x_probe, sig_probe))


# ================================================================================================ the tail
# Laid out flat in (sigma, v) mm: columns along the band, rows across it, a 2 x 2 block of cells round each hole
# replaced by a ring to the hole (8 cell points to 16 hole points, no T-junctions), the tip's corners cut by the
# outline's field. Top and bottom faces share the outline's points; a half-round edge joins them; each hole has a
# wall down HOLE_DEPTH and a floor.
loop_x = 95.5 * MM + D["LOOP_W"] / 2
SIG0 = -(FRAME_HU - BAR / 2) / MM                                   # under the hinge bar's middle
SIG_END = sig_at_x(loop_x + TIP_PAST_LOOP) / MM
HOLES = [sig_at_x(HOLE_X2) / MM + (i - 1) * HOLE_PITCH / MM for i in range(5)]
HW = V_HALF / MM                                                    # the tail's face is as wide as the band's
NV = 12
ROW = 2 * HW / NV
rows = [-HW + j * ROW for j in range(NV + 1)]
cols = []
a = SIG0
for c in HOLES:
    lo, hi = c - ROW, c + ROW
    n_gap = max(1, int(round((lo - a) / (TAIL_COL / MM))))
    cols += [a + (lo - a) * i / n_gap for i in range(n_gap)]
    cols += [lo, c]
    a = hi
n_gap = max(1, int(round((SIG_END - a) / (TAIL_COL / MM))))
cols += [a + (SIG_END - a) * i / n_gap for i in range(n_gap + 1)]
cols = sorted(set(round(c, 6) for c in cols))
outline = [(SIG0 - 1.0, -HW), (SIG_END - TIP_RC / MM, -HW)]
outline += [(SIG_END - TIP_RC / MM + TIP_RC / MM * math.cos(t), -HW + TIP_RC / MM + TIP_RC / MM * math.sin(t))
            for t in np.linspace(-math.pi / 2, 0, 7)[1:]]
outline += [(SIG_END - TIP_RC / MM + TIP_RC / MM * math.cos(t), HW - TIP_RC / MM + TIP_RC / MM * math.sin(t))
            for t in np.linspace(0, math.pi / 2, 7)[:-1]]
outline += [(SIG_END - TIP_RC / MM, HW), (SIG0 - 1.0, HW)]
gv = [Vector((c, r, 0.0)) for r in rows for c in cols]
nc = len(cols)
cell = {}
gf = []
for j in range(NV):
    for i in range(nc - 1):
        cell[i, j] = len(gf)
        gf.append((j * nc + i, j * nc + i + 1, (j + 1) * nc + i + 1, (j + 1) * nc + i))
jm = NV // 2
hole_cells, rings = set(), []
for c in HOLES:
    ic = cols.index(round(c, 6))
    hole_cells |= {(ic - 1, jm - 1), (ic, jm - 1), (ic - 1, jm), (ic, jm)}
    # the block's 8 boundary points, counter-clockwise from the right middle
    b = [jm * nc + ic + 1, (jm + 1) * nc + ic + 1, (jm + 1) * nc + ic, (jm + 1) * nc + ic - 1, jm * nc + ic - 1,
         (jm - 1) * nc + ic - 1, (jm - 1) * nc + ic, (jm - 1) * nc + ic + 1]
    rings.append((c, b))
top_f = [gf[k] for key, k in cell.items() if key not in hole_cells]
bot_f = list(gf)
hole_rings = []
for c, b in rings:
    h0 = len(gv)
    gv += [Vector((c + HOLE_R / MM * math.cos(math.tau * k / 16), HOLE_R / MM * math.sin(math.tau * k / 16), 0.0))
           for k in range(16)]
    hole_rings.append((c, list(range(h0, h0 + 16))))
    for i in range(8):
        top_f.append((b[i], h0 + 2 * i, h0 + 2 * i + 1))
        top_f.append((b[i], h0 + 2 * i + 1, h0 + (2 * i + 2) % 16, b[(i + 1) % 8]))


def tail_field(q):
    return sl.sd_polygon(q.x, q.y, outline)


nt = len(top_f)
# the tag tells the top's faces from the bottom's; the two share their cut points (split_field caches them per edge)
vs2, fs2, tg2, ins2 = sl.split_field(gv, top_f + bot_f, [0] * nt + [1] * len(bot_f), tail_field)
TOP = [tuple(f) for f, t, i in zip(fs2, tg2, ins2) if i and t == 0]
BOT = [tuple(f) for f, t, i in zip(fs2, tg2, ins2) if i and t == 1]
gv = vs2


def boundary_loop(faces, exclude):
    count = {}
    for f in faces:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            count[(a_, b_)] = count.get((a_, b_), 0) + 1
    nxt = {}
    for (a_, b_), cnt in count.items():
        if (b_, a_) not in count and a_ not in exclude:
            nxt[a_] = b_
    start = min(nxt, key=lambda i: (gv[i].x, gv[i].y))
    out, cur = [start], nxt[start]
    while cur != start:
        out.append(cur)
        cur = nxt[cur]
    return out


hole_pts = {i for _, r in hole_rings for i in r}
ring2d = boundary_loop(TOP, hole_pts)
# keep the loop counter-clockwise in (sigma, v)
area = sum(gv[ring2d[i]].x * gv[ring2d[(i + 1) % len(ring2d)]].y - gv[ring2d[(i + 1) % len(ring2d)]].x * gv[ring2d[i]].y
           for i in range(len(ring2d)))
if area < 0:
    ring2d.reverse()


def lift(i, h):
    q = gv[i]
    return at(q.x * MM, q.y * MM, h)[0]


tail = ml.Part()
H_BOT, H_TOP = TAIL_GAP, TAIL_GAP + TAIL_T
P = [lift(i, H_TOP) for i in range(len(gv))]
n_top = len(P)
P += [lift(i, H_BOT) for i in range(len(gv))]
faces, ftags = [], []


def put(f, out, tag):
    """The face wound so its normal points along out (away from the tail's solid)."""
    faces.append(ml.orient(P, f, out))
    ftags.append(TAGS[tag])


def mid(f):
    return sum((P[i] for i in f), Vector()) / len(f)


def band_n(i):
    q = gv[i]
    return at(q.x * MM, q.y * MM, 0.0)[1]


for f in TOP:
    put(f, band_n(f[0]), "tail")
for f in BOT:
    put(tuple(n_top + i for i in f), -band_n(f[0]), "tail")
# the half-round edge round the outline
nr = len(ring2d)
edge_rows = []
for k, i in enumerate(ring2d):
    a_, b_ = gv[ring2d[k - 1]], gv[ring2d[(k + 1) % nr]]
    t2 = (b_ - a_)
    out2 = Vector((t2.y, -t2.x, 0.0)).normalized()                # outward for a counter-clockwise loop
    row = [i]
    for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]:
        q = gv[i] + out2 * (TAIL_T / 2 / MM) * math.sin(f)
        P.append(at(q.x * MM, q.y * MM, H_BOT + TAIL_T / 2 + TAIL_T / 2 * math.cos(f))[0])
        row.append(len(P) - 1)
    row.append(n_top + i)
    edge_rows.append(row)
for k in range(nr):
    r0, r1 = edge_rows[k], edge_rows[(k + 1) % nr]
    axis = (P[r0[0]] + P[r0[-1]] + P[r1[0]] + P[r1[-1]]) / 4        # the round's centre line
    for j in range(len(r0) - 1):
        q = (r0[j], r0[j + 1], r1[j + 1], r1[j])
        put(q, mid(q) - axis, "tail")
# hole walls and floors: pits HOLE_DEPTH deep
for c, ring in hole_rings:
    base = len(P)
    P += [lift(i, H_TOP - HOLE_DEPTH) for i in ring]
    cen = len(P)
    P.append(at(c * MM, 0.0, H_TOP - HOLE_DEPTH)[0])
    n_c = at(c * MM, 0.0, 0.0)[1]
    for k in range(16):
        k1 = (k + 1) % 16
        q = (ring[k1], ring[k], base + k, base + k1)
        m_ = mid(q)
        put(q, P[cen] + n_c * n_c.dot(m_ - P[cen]) - m_, "hole")      # toward the hole's axis
        put((base + k1, base + k, cen), n_c, "hole")
tail.add(P, faces, ftags)
report["tail"] = dict(from_sigma_mm=round(SIG0, 1), to_sigma_mm=round(SIG_END, 1),
                      holes_x_mm=[round(at(c * MM, 0, 0)[0].x / MM, 1) for c in HOLES])

# ================================================================================================ the buckle
# Metal: rigid, so it doesn't follow the band's (sigma, v) map. Its own frame sits at the band's centre front: t0 along
# the band, n0 out of it, w0 up; it curves round an upright axis as the band does there (the circle through the band's
# outer face at sigma -40, 0 and +40 mm), flat up and down. Its back stands OVER_GAP off whatever is highest under its
# rim (tail, band, shorts).
belt_part = ml.Part()
belt_part.extend(band)
belt_part.extend(tail)
BELT_TREE0 = ml.tree_any(belt_part.verts, belt_part.faces)[0]
c0, n0 = at(0.0, 0.0, 0.0)
t0 = at(0.002, 0.0, 0.0)[0] - at(-0.002, 0.0, 0.0)[0]
t0 = (t0 - n0 * n0.dot(t0)).normalized()


def _flat(p):
    q = p - c0
    return q.dot(t0), q.dot(n0)


RC = ml.bend_radius([_flat(at(sg, 0.0, 0.0)[0]) for sg in (-0.04, 0.0, 0.04)])   # the centre lies inward, on -n0
AXIS = c0 - n0 * RC
# cyl(u, w, h): u along the band (m, + toward her left), w up, h out from the band's outer face at the centre front
cyl, rad, w0 = ml.bent_frame(c0, t0, n0, RC, up=Vector((0, 0, 1)))


UNDER_ALL = [BELT_TREE0] + UNDER


def height_under(u, w):
    """The highest surface under (u, w), as h."""
    o = cyl(u, w, 0.05)
    best = -1.0
    for t in UNDER_ALL:
        loc, _, _, _ = t.ray_cast(o, -rad(u), 0.08)
        if loc is not None:
            best = max(best, 0.05 - (loc - o).length)
    return best


buckle = ml.Part()
hx, hy = FRAME_HU - BAR / 2, FRAME_HV - BAR / 2
FOOT = [height_under(float(u), float(w)) for u in np.linspace(-FRAME_HU, FRAME_HU, 34)
        for w in np.linspace(-FRAME_HV, FRAME_HV, 29)
        if abs(u) >= hx - BAR / 2 - 0.5 * MM or abs(w) >= hy - BAR / 2 - 0.5 * MM]
HB = max(FOOT) + OVER_GAP                                              # the frame's back face


fv, ff = ml.buckle_frame(cyl, FRAME_HU, FRAME_HV, BAR, FRAME_T, FRAME_RC, FRAME_CH, HB)
buckle.add(fv, ff, [TAGS["frame"]] * len(ff))
# The prong: straight, from the hinge bar's inner face (her right; its pointed end 0.3 mm off it) down to rest on the
# tail at the first hole, its tip over the hole's centre; lifted wherever the tail under it stands higher.
hole_p = at(HOLES[0] * MM, 0.0, TAIL_GAP + TAIL_T)[0] - AXIS
w_h = hole_p.dot(w0)
u_h = RC * math.atan2(hole_p.dot(t0), hole_p.dot(n0))
u_a = -(hx - BAR / 2) + 0.3 * MM + PRONG_R * 0.5
u_b = u_h - PRONG_R * 0.5
h_a = HB + FRAME_T / 2
h_b = height_under(u_h - 2.5 * MM, w_h) + PRONG_R + 0.25 * MM      # on the tail just short of the hole
sts = []
for t in np.linspace(0, 1, 25):
    u = u_a + (u_b - u_a) * float(t)
    h = h_a + (h_b - h_a) * float(t)
    if u < u_h - HOLE_R:                                                   # over the hole, the pit doesn't count
        h = max(h, max(height_under(u + du, w_h + dw) for du in (-PRONG_R, 0.0, PRONG_R)
                       for dw in (-PRONG_R, 0.0, PRONG_R)) + PRONG_R + 0.25 * MM)
    sts.append((cyl(u, w_h, h), rad(u)))
st_out = []
for i, (c, n) in enumerate(sts):
    along = (sts[min(i + 1, len(sts) - 1)][0] - sts[max(i - 1, 0)][0]).normalized()
    out = (n - along * n.dot(along)).normalized()
    st_out.append(dict(c=c, out=out, side=along.cross(out).normalized(), along=along))
pv, pf = ml.tube(st_out, PRONG_R, 10, tip=0.5)
buckle.add(pv, pf, [TAGS["prong"]] * len(pf))
report["buckle_mm"] = dict(width=2 * FRAME_HU / MM, height=2 * FRAME_HV / MM, rim=BAR / MM, depth=FRAME_T / MM,
                           centre_h=round(D["hm"](c0), 1), curve_radius=round(RC / MM, 1),
                           back_over_band=round(HB / MM, 2), front_over_band=round((HB + FRAME_T) / MM, 2),
                           prong_drop=round((h_a - h_b) / MM, 2), prong_w=round(w_h / MM, 2))


# ================================================================================================ objects, loops over the belt
for name, part, sharp in (("MP_Belt", belt_part, None), ("MP_Buckle", buckle, 50)):
    dropped, flat = ml.tidy(part)
    if dropped or flat:
        report.setdefault("tidy", {})[name] = dict(vertices_dropped=dropped, flat_triangles=flat)
    obj, n = ml.make_object(name, part, "MP_Top", "MP_Top", tag_attr="MP_Region", sharp_angle=sharp)
    obj["mp_step"] = "3b"
    D["made"][name], D["tris"][name] = obj, n
# the loops, settled over the belt as well as the shorts and their details
D["TREES"].extend([ml.tree_any(*ml.world_mesh(D["made"][n]))[0] for n in ("MP_Belt", "MP_Buckle")])
BELT_TREE = ml.tree_any(*ml.world_mesh(D["made"]["MP_Belt"]))[0]


loops = ml.Part()
report["loops"] = []
for x_mm, view in ((-95.5, "front"), (95.5, "front"), (0.0, "back"), (-132.5, "back"), (132.5, "back")):
    part, info = D["loop"](x_mm, view, BELT_TREE)
    loops.extend(part)
    report["loops"].append(info)
D["make"]("MP_Loops", loops, sharp=40)

# ================================================================================================ the gate
made = D["made"]
meshes = {"MP_Cutoffs": ml.world_mesh(G["obj"], triangles=True)}
meshes.update({n: ml.world_mesh(o, triangles=True) for n, o in made.items()})
own, between = ml.crossings(meshes)
report["crossings_self"] = {k: v for k, v in own.items() if v}
report["crossings_between"] = {" x ".join(k): v for k, v in between.items()}
BV, BF = ml.world_mesh(bpy.data.objects["HUM_F_NKD_Body_A_Mesh"], triangles=True)
SKIN = BVHTree.FromPolygons(BV, BF, all_triangles=True)
report["crossing_the_body"] = {n: len(BVHTree.FromPolygons(*meshes[n], all_triangles=True).overlap(SKIN))
                               for n in ("MP_Belt", "MP_Buckle", "MP_Loops")}
# the band's inner face off the shorts, along the shorts' normal
inner = [PIN[s][k] for s in range(NS) for k in range(NW + 1)]
gaps = []
for p in inner:
    q, n, _, d = min((t.find_nearest(p) for t in UNDER), key=lambda r: r[3])
    gaps.append(d if n.dot(p - q) > 0 else -d)
gaps = np.array(gaps) / MM
report["band_off_shorts_mm"] = dict(min=round(float(gaps.min()), 2), p5=round(float(np.percentile(gaps, 5)), 2),
                                    median=round(float(np.median(gaps)), 2), max=round(float(gaps.max()), 2))
tops = []
for s, t in enumerate(THETA):
    p = PIN[s][NW] + UU[s][NW] * (BELT_T / 2)
    tops.append((top_z(t) - p.z) / MM)
report["band_top_under_shorts_top_mm"] = dict(min=round(min(tops), 2), max=round(max(tops), 2))
for label, deg in (("front", 0.0), ("her left side", 90.0), ("back", 180.0), ("her right side", -90.0)):
    lo, up = (float(np.interp(deg, DEG, EDGES[:, j], period=360.0)) for j in (0, 1))
    report.setdefault("edges_cm", {})[label] = [round((lo / MM + H0 / MM) / 10, 2), round((up / MM + H0 / MM) / 10, 2)]
report["tris"] = {n: D["tris"][n] for n in ("MP_Belt", "MP_Buckle", "MP_Loops")}
report["tris_item_total"] = sum(D["tris"].values()) + G["tris"]
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3b-belt.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
