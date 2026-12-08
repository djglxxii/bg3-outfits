"""Hello Owlie: the shorts' crotch, on either body (fault 6 of the top's garment review; the user, 2026-12-07: "Yes fix the
crotch for both. The male genitalia should be evident in such tight shorts").

1. Bridge (every body). Denim pulled round the body runs on the tape-measure line: straight across the front between
   the thighs and across the back between the buttocks, not into the dip at the centre. Before this, the front of the
   shorts dipped in a V at the centre from 10 to 40 mm above the crotch's lowest point, on both bodies (horizontal
   sections, 2026-12-07). The front and back panels are read as height fields, y = f(x, z) on a GRID: in each row (a
   height) f is replaced by its convex hull across the centre line (the tape line: the upper hull at the front, the
   lower at the back), within XC of it. The rise is smoothed over the grid (SMOOTH) and fades in and out with height
   (BAND, above the crotch's lowest centre point) and with |x|; every vertex of the shorts that faces front or back
   (|n_y| > FACING) takes it, but never past the span itself, both layers alike. The cloth inside the legs faces sideways and stays on the thighs. Rows through the fork between the
   thighs, where the body on the centre line lies more than FORK behind the span, are left as they are: the front turns into the gap
   there, a real crease; spanning it pulled the gap's walls forward into a cupped dimple (dead end, 2026-12-07). Where the spanned rows
   meet the fork, the pulled walls crumple; RELAX_ITER rounds of umbrella smoothing over the moved cloth (and
   RELAX_RING rings round it) lay them flat.
2. Pouch (Body Type 2, HUM_M). The base body has no genitals (BG3 ships them as a separate mesh, hidden under clothes);
   its front at the crotch is flat. In tight shorts they show (the user, 2026-12-07), so the shorts carry the shape.
   Larian's own Body Type 2 underwear (HUM_M_CLT_Humans_Underwear_A, reference/game/vanilla/underwear/) stands only
   5-10 mm proud of where the shorts lie [measured, rays along y, 2026-12-07]; laid under the denim it read as a broad
   swelling of the lower belly, not a pouch (dead end, 2026-12-07). So the pouch is a mound of its own: centred,
   POUCH_W either side, from POUCH_TOP above the crotch's lowest centre point down to POUCH_BOT, fullest at
   POUCH_PEAK and POUCH_A proud of the shorts there, d = A (1 - r^2)^2 (zero slope at its edge). It moves the front
   forward and, below its fullest line, down as well (POUCH_UNDER of d), so its lower half rounds under like a
   real one. It fades in with y from the gusset (POUCH_Y) and is smoothed over the piece (SMOOTH). It takes the weights of the nearest
   skin like the rest of the shorts. In the sprint the lifted thigh rises into its lower side (elf 18.5 mm deep);
   blending it to the pelvis's weights on the centre line made that worse (human 13.4, elf 19.4: dead end, 2026-12-07).
Every other piece of the top item near the crotch (fly, fringe, pocket bags...) moves with the panel under it (its
move smoothed over SMOOTH). The hems hold still (HOLD_RINGS), and so does the gusset's floor under the pouch, so the
fringe sewn along them stays where it is. The garter pieces are left alone.

  blender.cmd --background reference/game/workbench/<hello-owlie-mdtest|hello-owlie-m>.blend --python-exit-code 1
      --python tools/fit_hello_owlie_crotch.py -- [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
BAND = (0.015, 0.030, 0.070, 0.100)   # [mine] above the crotch's lowest centre point: fades in, full, fades out
GRID = 0.002                 # the height field's cells
XC_FADE, XC = 0.045, 0.065   # [mine] full within 45 mm of the centre line, nothing past 65
FACING = 0.3
RELAX_ITER, RELAX_RING = 8, 2   # [mine]
HOLD_RINGS = (2, 6)          # [mine] within 2 mesh rings of a hem or raw edge nothing moves; full by 6
FORK = (0.080, 0.100)        # [mine] a row where a ray along the centre line misses the body (it passes between the
                             # thighs), or meets it more than this behind the span, is the fork between the thighs, not a
                             # dip: the body's own notch at the front of the crotch lies 35-75 mm behind the span on Body
                             # Type 1 [measured 2026-12-07] and the cloth must span it
CORE = 0.015                 # [mine] within this of the centre line the dip's walls move too, whichever way they face
PASSES = 6
SMOOTH = 0.008               # [mine] each move smoothed over the piece (Gaussian sigma)
POUCH_W = 0.042              # [mine] half its width
POUCH_TOP, POUCH_PEAK, POUCH_BOT = 0.085, 0.038, 0.018   # [mine] above the crotch's lowest centre point
POUCH_A = 0.016              # [mine] how far it stands proud of the shorts at its fullest
POUCH_UNDER = 0.3            # [mine]
POUCH_FLOOR = (0.010, 0.022)  # [mine] above the crotch's lowest centre point: nothing moves below the first, full by the second
POUCH_Y = (-0.005, 0.025)    # [mine] it fades in from the gusset to the front (y)
FOLLOW = ("HO_Fly", "HO_PocketBags", "HO_PocketEdges", "HO_CoinPocket", "HO_Yoke", "HO_BackPockets",
          "HO_Loops", "HO_Belt", "HO_Eyelets", "HO_Buckle")


def world(o):
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    m = np.array(o.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def set_world(o, co):
    m = np.linalg.inv(np.array(o.matrix_world))
    o.data.vertices.foreach_set("co", (co @ m[:3, :3].T + m[:3, 3]).ravel())
    o.data.update()


def kdtree(pts):
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    return kd


def smooth_field(pts, vec, where, sigma=SMOOTH, kd=None):
    """Each vertex in `where` takes the Gaussian mean of vec over its neighbours (all vertices)."""
    kd = kd or kdtree(pts)
    out = np.zeros_like(vec)
    for i in np.flatnonzero(where):
        near = kd.find_range(pts[i], 3 * sigma)
        idx = np.array([n[1] for n in near])
        w = np.exp(-0.5 * (np.array([n[2] for n in near]) / sigma) ** 2)
        out[i] = (vec[idx] * w[:, None]).sum(0) / w.sum()
    return out


body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
BV = world(body)
shorts = bpy.data.objects["HO_Cutoffs"]
P0 = world(shorts)
P = P0.copy()
kd0 = kdtree(P0)
centre = np.abs(P0[:, 0]) < 0.01
z0 = P0[centre, 2].min()                            # the crotch's lowest point on the centre line

# ---- 1. bridge ------------------------------------------------------------------------------------------------------
BODY = BVHTree.FromPolygons([tuple(v) for v in BV], [p.vertices[:] for p in body.data.polygons])
VN = np.empty(len(P) * 3)
shorts.data.vertices.foreach_get("normal", VN)
VN = VN.reshape(-1, 3) @ np.array(shorts.matrix_world)[:3, :3].T
VN /= np.maximum(np.linalg.norm(VN, axis=1), 1e-12)[:, None]


nbr = [[] for _ in range(len(P))]
for e in shorts.data.edges:
    i, j = e.vertices
    nbr[i].append(j)
    nbr[j].append(i)
ecount = {}
for f_ in shorts.data.polygons:
    for k_ in f_.edge_keys:
        ecount[k_] = ecount.get(k_, 0) + 1
ring = np.full(len(P), 99)                          # mesh rings from the nearest raw edge or hem
ring[[v for k_, c_ in ecount.items() if c_ == 1 for v in k_]] = 0
for r_ in range(1, HOLD_RINGS[1] + 1):
    nxt = np.array([ring[i] > r_ and any(ring[j] == r_ - 1 for j in nbr[i]) for i in range(len(P))])
    ring[nxt] = r_
HOLD = np.clip((ring - HOLD_RINGS[0]) / (HOLD_RINGS[1] - HOLD_RINGS[0]), 0, 1)   # the hems hold still (the fringe is sewn on)


def ramp(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hull_1d(x, f, upper):
    """The upper (or lower) convex hull of the points (x, f), evaluated at x."""
    o = np.argsort(x)
    xs, fs = x[o], f[o] if upper else -f[o]
    h = []
    for q in zip(xs, fs):
        while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) >= 0:
            h.pop()
        h.append(q)
    h = np.array(h)
    out = np.interp(x, h[:, 0], h[:, 1])
    return out if upper else -out


h = P0[:, 2] - z0
zw = ramp(h, BAND[0], BAND[1]) * (1 - ramp(h, BAND[2], BAND[3]))
xw = 1 - ramp(np.abs(P0[:, 0]), XC_FADE, XC)
xs_ = np.arange(-XC, XC + 1e-9, GRID)
zs_ = np.arange(z0, z0 + BAND[3] + 1e-9, GRID)
report, last = {}, {}
for it in range(PASSES):
    rise = np.zeros(len(P))
    for side in (1, -1):
        on = ((np.abs(VN[:, 1]) > FACING) | (np.abs(P0[:, 0]) < CORE)) & (np.sign(P0[:, 1]) == side) & (np.abs(P[:, 0]) < XC) & (P[:, 2] > z0) & (P[:, 2] < z0 + BAND[3])
        G = np.full((len(zs_), len(xs_)), np.nan)
        ix = np.round((P[on, 0] + XC) / GRID).astype(int)
        iz = np.round((P[on, 2] - z0) / GRID).astype(int)
        fy = P[on, 1] * side
        for a_, b_, f_ in zip(iz, ix, fy):                     # the outermost cloth in each cell
            if np.isnan(G[a_, b_]) or f_ > G[a_, b_]:
                G[a_, b_] = f_
        D = np.zeros_like(G)
        for r in range(len(zs_)):
            ok = ~np.isnan(G[r])
            if ok.sum() < 3:
                continue
            D[r, ok] = hull_1d(xs_[ok], G[r, ok], True) - G[r, ok]
            # a row through the fork between the thighs: on the centre line the body lies far behind the span (the ray
            # passes between the thighs); leave it be
            span_c = np.interp(0.0, xs_[ok], G[r, ok] + D[r, ok])
            hb = BODY.ray_cast(Vector((0.0, side * 0.3, zs_[r])), Vector((0.0, -side, 0.0)), 0.6)[0]
            gap_c = span_c - side * hb.y if hb is not None else 1.0
            D[r] *= 1 - ramp(gap_c, FORK[0], FORK[1])
            if "--debug" in ARGS and r % 5 == 0 and it == 0:
                print(f"OUT row side {side:+d} z {zs_[r]:.3f}: span {span_c * 1000:.0f}, body {(side * hb.y * 1000) if hb else -1:.0f}, dip {D[r].max() * 1000:.1f}")
        # smooth the rise over the grid (Gaussian, SMOOTH), counting only the cells with cloth
        k = int(3 * SMOOTH / GRID)
        g = np.exp(-0.5 * (np.arange(-k, k + 1) * GRID / SMOOTH) ** 2)
        M = (~np.isnan(G)).astype(float)
        conv = lambda A: np.apply_along_axis(lambda v: np.convolve(v, g, "same"), 0, np.apply_along_axis(lambda v: np.convolve(v, g, "same"), 1, A))
        Ds = conv(D * M) / np.maximum(conv(M), 1e-9)
        report.setdefault(side, np.nanmax(D) * 1000)
        last[side] = np.nanmax(D) * 1000
        sel = ((np.abs(VN[:, 1]) > FACING) | (np.abs(P0[:, 0]) < CORE)) & (np.sign(P0[:, 1]) == side) & (zw * xw > 0)
        jx = np.clip(np.round((P[sel, 0] + XC) / GRID).astype(int), 0, len(xs_) - 1)
        jz = np.clip(np.round((P[sel, 2] - z0) / GRID).astype(int), 0, len(zs_) - 1)
        need = (np.nan_to_num(G, nan=-1.0) + D)[jz, jx] - P[sel, 1] * side   # to the span itself, never past it
        rise[sel] = np.clip(np.minimum(Ds[jz, jx], need), 0, None) * side
    fill = np.zeros_like(P)
    fill[:, 1] = rise * zw * xw
    near = np.zeros(len(P), bool)
    for i in np.flatnonzero(np.abs(fill[:, 1]) > 1e-6):
        for _, j, _ in kd0.find_range(P0[i], 3 * SMOOTH):
            near[j] = True
    P = P + smooth_field(P0, fill, near, kd=kd0) * HOLD[:, None]
# relax: where the spanned rows meet the fork the pulled walls crumple; a few rounds of umbrella smoothing over the
# moved cloth and a ring round it (mesh neighbours, each layer on its own) lay them flat
moved = np.linalg.norm(P - P0, axis=1) > 0.0005
for _ in range(RELAX_RING):
    moved = moved | np.array([any(moved[j] for j in n) for n in nbr])
idx = np.flatnonzero(moved & (HOLD == 1))
for _ in range(RELAX_ITER):
    P[idx] += 0.5 * (np.array([P[nbr[i]].mean(0) for i in idx]) - P[idx])
print(f"OUT bridge: crotch's lowest centre point {z0:.3f} m; deepest dip inside the tape line (forks left out): front {report[1]:.1f} -> "
      f"{last[1]:.1f} mm, back {report[-1]:.1f} -> {last[-1]:.1f} mm (before the last pass); shorts moved up to {np.linalg.norm(P - P0, axis=1).max() * 1000:.1f} mm "
      f"({int((np.linalg.norm(P - P0, axis=1) > 1e-4).sum())} vertices)")

# ---- 2. pouch (Body Type 2) --------------------------------------------------------------------------------------
if body.name.startswith("HUM_M_") and "--no-pouch" not in ARGS:
    h = P0[:, 2] - z0
    v = np.where(h >= POUCH_PEAK, (h - POUCH_PEAK) / (POUCH_TOP - POUCH_PEAK), (h - POUCH_PEAK) / (POUCH_PEAK - POUCH_BOT))
    r2 = (P0[:, 0] / POUCH_W) ** 2 + v ** 2
    d = POUCH_A * np.clip(1 - r2, 0, 1) ** 2 * ramp(P0[:, 1], POUCH_Y[0], POUCH_Y[1])
    mv = np.zeros_like(P)
    mv[:, 1] = d
    mv[:, 2] = -d * POUCH_UNDER * np.clip(-v, 0, 1)
    near = np.zeros(len(P), bool)
    for i in np.flatnonzero(d > 0):
        for _, j, _ in kd0.find_range(P0[i], 3 * SMOOTH):
            near[j] = True
    step = smooth_field(P0, mv, near, kd=kd0) * (HOLD * ramp(h, POUCH_FLOOR[0], POUCH_FLOOR[1]))[:, None]   # the gusset's floor holds still
    P += step
    print(f"OUT pouch: {int((d > 0).sum())} vertices of the shorts; {POUCH_W * 2000:.0f} mm wide, "
          f"{(POUCH_TOP - POUCH_BOT) * 1000:.0f} mm tall, {POUCH_A * 1000:.0f} mm proud at its fullest")

# ---- the pieces sewn on follow ---------------------------------------------------------------------------------------
D = P - P0
set_world(shorts, P)
moved_any = np.linalg.norm(D, axis=1) > 1e-5
for n in FOLLOW:
    o = bpy.data.objects.get(n)
    if o is None:
        continue
    Q = world(o)
    out = np.zeros_like(Q)
    for i, q in enumerate(Q):
        near = kd0.find_range(q, 3 * SMOOTH)
        if not near:
            continue
        w = np.exp(-0.5 * (np.array([m[2] for m in near]) / SMOOTH) ** 2)
        idx = np.array([m[1] for m in near])
        if not moved_any[idx].any():
            continue
        out[i] = (D[idx] * w[:, None]).sum(0) / w.sum()
    if np.abs(out).max() > 0:
        set_world(o, Q + out)
        print(f"OUT {n}: follows, up to {np.linalg.norm(out, axis=1).max() * 1000:.1f} mm")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
