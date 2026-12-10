"""Modelling helpers for generated BG3 garments (stage 3). Blender only.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml

references/modelling.md has the method. The worked examples are tools/create_dorothy_boots.py (an SDF
solid sampled in rings, a swept sole, straps, hardware and laces settled on it) and the
create_dorothy_* clothes generators (rings off body sections, Coons patches on a skin chart, turned
edges, belts and domes on cloth).

- Units are metres; MM = 0.001. Body axes (HUM_F, workbench): +x the body's left, +y the front (the
  toes point to +y), +z up.
- Build meshes as `Part`s (vertices, faces and an INT tag per face, e.g. a band or region the UV and
  texture stages need), then `make_object`.
- Every placement test and every check uses `tree_any`: a BVH over every fan triangulation of each face.
  The exporter splits a non-planar quad along one diagonal and a mirrored quad along the other, so a
  part placed against one split can still cross the other (Dorothy's right-hand studs did).
- Rigid hardware (`dome`, `lathe`, `slab`) stands LIFT off the highest surface under it; straps and
  laces settle: any station whose faces still cut something is lifted a little and the strap rebuilt.
- Skin pieces (`skin_piece`, `rigid_blend`): bare body an item draws in place of a masked region, cut from the
  body's own triangles by hide code and reshaped (references/modelling.md, "Skin pieces").
"""
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MM = 0.001
LIFT = 0.25 * MM


# ------------------------------------------------------------------------------------- curves and outlines

def smoothstep(e0, e1, x):
    """0 below e0, 1 above e1, smooth between."""
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def pchip(ctrl):
    """A monotone cubic through (x, y) control points: no overshoot between them, so a profile keyed from
    photo measurements doesn't bulge past its keys. Returns f(x), constant outside the keys."""
    xs = np.array([c[0] for c in ctrl], float)
    ys = np.array([c[1] for c in ctrl], float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    xs_l, ys_l, h_l, m_l = xs.tolist(), ys.tolist(), h.tolist(), m.tolist()

    def f(x):
        if x <= xs_l[0]:
            return ys_l[0]
        if x >= xs_l[-1]:
            return ys_l[-1]
        i = int(np.searchsorted(xs, x)) - 1
        t = (x - xs_l[i]) / h_l[i]
        t2, t3 = t * t, t * t * t
        return ((2 * t3 - 3 * t2 + 1) * ys_l[i] + (t3 - 2 * t2 + t) * h_l[i] * m_l[i]
                + (-2 * t3 + 3 * t2) * ys_l[i + 1] + (t3 - t2) * h_l[i] * m_l[i + 1])
    return f


def hull2d(pts):
    """Convex hull of 2D points, counter-clockwise. Taut garments (a belt, a corset's busk line, a boot
    shaft) follow the hull of the body's section, so they bridge grooves instead of sinking in."""
    pts = sorted(set(map(tuple, pts)))
    if len(pts) < 3:
        return pts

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


def hull_radii(r, ang):
    """Radii, at the angles `ang` round the z axis, of the convex hull of a section given as radii at those angles
    (x = r cos a, y = r sin a; r <= 0.01 m is a miss and left out). Cloth is taut across the section's hollows, and a
    section through both thighs is bridged between them. Moved here from tools/mulhorandi_lib.py (Kunoichi, 2026-12-03)."""
    r, ang = np.asarray(r, float), np.asarray(ang, float)
    pts = np.c_[r * np.cos(ang), r * np.sin(ang)][r > .01]
    H = np.array(hull2d(pts))
    a, b = H, np.roll(H, -1, 0)
    e = b - a
    out = np.zeros(len(ang))
    for i, t in enumerate(ang):
        d = np.array([math.cos(t), math.sin(t)])
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / den
            u = (a[:, 0] * d[1] - a[:, 1] * d[0]) / den
        ok = (np.abs(den) > 1e-12) & (s > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
        out[i] = s[ok].max() if ok.any() else 0
    return out


def poly_centroid(poly):
    """Area centroid (x, y) of a simple 2D polygon."""
    area = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        c = x0 * y1 - x1 * y0
        area += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    area *= 0.5
    return (cx / (6 * area), cy / (6 * area))


def ray_poly(o, d, poly, far=True):
    """Distance along the 2D ray o + t d (t > 0) to the polygon's edges: the farthest crossing (from inside
    a convex section, its far side) or, with far=False, the nearest. None when the ray misses."""
    best = None
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = ((x0 - o[0]) * ey - (y0 - o[1]) * ex) / den
        s = ((x0 - o[0]) * d[1] - (y0 - o[1]) * d[0]) / den
        if t > 0 and -1e-9 <= s <= 1 + 1e-9:
            best = t if best is None else (max(best, t) if far else min(best, t))
    return best


def polyline(pts):
    """Arc-length access to a 3D polyline: returns (at, length), at(s) -> (point, unit tangent)."""
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + (b - a).length)

    def at(s):
        s = min(max(s, 0.0), cum[-1])
        k = max(0, min(len(pts) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
        w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
        return pts[k].lerp(pts[k + 1], w), (pts[k + 1] - pts[k]).normalized()
    return at, cum[-1]


def resample(pts, count):
    """count + 1 points at equal arc length along a 3D polyline, ends kept."""
    at, length = polyline(pts)
    return [at(length * i / count)[0] for i in range(count + 1)]


def _slerp(a, b, t):
    om = math.acos(max(-1.0, min(1.0, a.dot(b))))
    if om < 1e-6:
        return a.lerp(b, t).normalized()
    return ((a * math.sin((1 - t) * om) + b * math.sin(t * om)) / math.sin(om)).normalized()


def stadium(width, thick, rows, arc=4):
    """A stadium cross-section for a flat band (a headband, a folded scarf): (d off the inner surface, h across the band)
    pairs round it, starting at the middle of the inner face (a seam against the skin), down it, round the bottom, up the
    outer face and over the top; closed (the first point follows the last). From create_aerobics_sweatbands.py `profile`,
    used again by create_sock_hop_scarf.py."""
    half, rr = width / 2 - thick / 2, thick / 2
    pts = [(0.0, h) for h in np.linspace(0, -half, rows // 2 + 1)]
    pts += [(rr - rr * math.cos(a), -half - rr * math.sin(a)) for a in np.linspace(0, math.pi, arc + 2)[1:-1]]
    pts += [(thick, h) for h in np.linspace(-half, half, rows + 1)]
    pts += [(rr + rr * math.cos(a), half + rr * math.sin(a)) for a in np.linspace(0, math.pi, arc + 2)[1:-1]]
    pts += [(0.0, h) for h in np.linspace(half, 0, rows // 2 + 1)[:-1]]
    return pts


# ------------------------------------------------------------------------------------- bands round a limb
# A band round a limb or a head is a radius field r(phi, t): phi round an axis, t along it. The skin's radius is
# ray cast from the axis, lifted by the gap, smoothed without ever dropping below that floor (`fit_above`), and a
# stadium cross-section is swept round it. From create_aerobics_sweatbands.py (headband, wristbands); used again
# by create_mosh_pit_wraps.py (thigh tapes, a crossed wrap of two passes, the forearm strap).

def fill_periodic(field):
    """Fill NaNs along axis 0 (round the band) by periodic interpolation, column by column."""
    n = field.shape[0]
    for j in range(field.shape[1]):
        col = field[:, j]
        good = ~np.isnan(col)
        field[:, j] = np.interp(np.arange(n), np.flatnonzero(good), col[good], period=n)
    return field


def smooth2d(f, k_round=2, k_across=1):
    """Box smoothing, periodic round the band (axis 0), clamped across it (axis 1)."""
    g = f.copy()
    for _ in range(k_round):
        g = (np.roll(g, 1, 0) + g + np.roll(g, -1, 0)) / 3
    for _ in range(k_across):
        h = g.copy()
        h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
        g = h
    return g


def fit_above(floor, passes=12):
    """A smooth field that stays on or above `floor`: smooth, lift back to the floor, repeat; end on the floor.
    A plain smoothed field undershoots bulges (the Aerobics test headband came within 0.08 mm of a head)."""
    f = floor.copy()
    for _ in range(passes):
        f = np.maximum(smooth2d(f), floor)
    return f


def loop_lengths(pts):
    """Cumulative arc length round a closed polyline, the closing segment included (len(pts) + 1 values)."""
    P = np.array([tuple(p) for p in pts], float)
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    return np.r_[0, np.cumsum(seg)]


def ring_part(grid, tag=0):
    """A closed torus-like Part from grid[i][j] (i round the band, j round the cross-section), faces i-major:
    face i * nj + j has corners (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)."""
    ni, nj = len(grid), len(grid[0])
    part = Part()
    verts = [Vector(p) for row in grid for p in row]
    faces = [(i * nj + j, ((i + 1) % ni) * nj + j, ((i + 1) % ni) * nj + (j + 1) % nj, i * nj + (j + 1) % nj)
             for i in range(ni) for j in range(nj)]
    part.add(verts, faces, [tag] * len(faces))
    return part


def strip_part(grid, tag=0, caps=True):
    """An open strip from grid[i][j]: i along it (not closed), j round its cross-section (closed, as `stadium`'s), faces
    i-major as `ring_part`'s; each end closed by a fan to its section's centre when `caps` (a strap's tail, a strip's
    tucked end). Run `outward` on the result."""
    ni, nj = len(grid), len(grid[0])
    part = Part()
    verts = [Vector(p) for row in grid for p in row]
    faces = [(i * nj + j, (i + 1) * nj + j, (i + 1) * nj + (j + 1) % nj, i * nj + (j + 1) % nj)
             for i in range(ni - 1) for j in range(nj)]
    if caps:
        for i, flip in ((0, False), (ni - 1, True)):
            verts.append(sum(verts[i * nj:(i + 1) * nj], Vector()) / nj)
            c = len(verts) - 1
            for j in range(nj):
                f = (i * nj + j, i * nj + (j + 1) % nj, c)
                faces.append(tuple(reversed(f)) if flip else f)
    part.add(verts, faces, [tag] * len(faces))
    return part


def loose_parts(me):
    """Per vertex, the index of the loose part (connected by edges) it belongs to; and the number of parts."""
    nbr = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        nbr[a].append(b)
        nbr[b].append(a)
    comp, n = [-1] * len(me.vertices), 0
    for s in range(len(comp)):
        if comp[s] >= 0:
            continue
        comp[s], stack = n, [s]
        while stack:
            v = stack.pop()
            for o in nbr[v]:
                if comp[o] < 0:
                    comp[o] = n
                    stack.append(o)
        n += 1
    return comp, n


def order_layers(me, clear=0.0004, rounds=12, reach=0.01):
    """([crossing pairs between loose parts per round], cleared). A Larian garment is often several loose parts laid
    through each other: a placket strip, a cuff's two layers, a collar's stand and fall, sunk into the panel under
    them along their edges (Shirt_B: 229 crossing pairs at rest, 173 of them its two placket strips through the
    front). Each crossing pair of parts is an overlay (the smaller) on a base; the overlay lies on the side of the
    base that most of its nearby corners are already on, and every corner of it within `reach` of the base that is
    not at least `clear` on that side goes there, along the base's nearest face's normal. Rounds until none cross.
    Crossings within one part are left alone (they need another fix)."""
    comp, n = loose_parts(me)
    size = [0] * n
    for c in comp:
        size[c] += 1
    log, sides, best = [], {}, None
    for r in range(rounds + 1):
        me.calc_loop_triangles()
        V = [v.co.copy() for v in me.vertices]
        T = [tuple(t.vertices) for t in me.loop_triangles]
        tree = BVHTree.FromPolygons(V, T, all_triangles=True)
        pairs, hit = {}, set()
        for i, j in tree.overlap(tree):
            a, b = comp[T[i][0]], comp[T[j][0]]
            if a != b:
                key = (a, b) if (size[a], a) < (size[b], b) else (b, a)     # (overlay, base)
                pairs[key] = pairs.get(key, 0) + 1
                hit.update(T[i] if a == key[0] else T[j])
        log.append(sum(pairs.values()) // 2)
        if not pairs:
            return log, True
        if best is None or log[-1] < best[0]:
            best = (log[-1], V)
        if r == rounds:
            break
        c_r = clear * (1.0 + 0.5 * r)       # a corner pulled back by another pair is pushed a little further each round
        moves = {}
        for (ov, base) in pairs:
            bt = BVHTree.FromPolygons(V, [t for t in T if comp[t[0]] == base], all_triangles=True)
            near = []
            for k, c in enumerate(comp):
                if c != ov:
                    continue
                q, nrm, _f, d = bt.find_nearest(V[k], reach)
                if q is not None:
                    near.append((k, q, nrm, (V[k] - q).dot(nrm)))
            if not near:
                continue
            if (ov, base) not in sides:      # decided once, on the first round it crosses
                sides[(ov, base)] = 1.0 if sum(1 for *_x, h in near if h > 0) >= len(near) / 2 else -1.0
            side = sides[(ov, base)]
            for k, q, nrm, h in near:
                need = c_r if k in hit else clear
                if h * side < need:
                    moves.setdefault(k, Vector())
                    moves[k] += nrm * side * (need - h * side)
        for k, d in moves.items():
            me.vertices[k].co = V[k] + d
        me.update()
    for k, v in enumerate(best[1]):           # the round with the fewest crossings
        me.vertices[k].co = v
    me.update()
    log.append(best[0])
    return log, False


def untangle_parts(me, step=0.0002, rounds=20):
    """([crossing pairs within one loose part per round], cleared). The corners of each crossing pair of triangles of
    the same part (a tight fold through itself: an armpit's) step apart, each along its own triangle's normal away from
    the other's centre, `step` a round; the round with the fewest is kept. Pairs between parts: `order_layers`."""
    comp, _n = loose_parts(me)
    log, best = [], None
    for r in range(rounds + 1):
        me.calc_loop_triangles()
        V = [v.co.copy() for v in me.vertices]
        T = [tuple(t.vertices) for t in me.loop_triangles]
        tree = BVHTree.FromPolygons(V, T, all_triangles=True)
        pairs = [(i, j) for i, j in tree.overlap(tree)
                 if i < j and comp[T[i][0]] == comp[T[j][0]] and not set(T[i]) & set(T[j])]
        log.append(len(pairs))
        if best is None or len(pairs) < best[0]:
            best = (len(pairs), V)
        if not pairs or r == rounds:
            break
        move = {}
        for i, j in pairs:
            for a, b in ((i, j), (j, i)):
                A = [V[k] for k in T[a]]
                n = (A[1] - A[0]).cross(A[2] - A[0]).normalized()
                cb = sum((V[k] for k in T[b]), Vector()) / 3
                sgn = 1.0 if (sum(A, Vector()) / 3 - cb).dot(n) >= 0 else -1.0
                for k in T[a]:
                    move.setdefault(k, Vector())
                    move[k] += n * sgn
        for k, d in move.items():
            me.vertices[k].co = V[k] + d.normalized() * step
        me.update()
    for k, v in enumerate(best[1]):
        me.vertices[k].co = v
    me.update()
    return log, best[0] == 0


def smooth_crossings(me, rounds=10, ring=2, factor=0.5):
    """([own crossing pairs per round], cleared). What `order_layers` and `untangle_parts` leave (a fold too tight to
    step apart: an armpit's) is relaxed: the corners of the crossing triangles and `ring` rings of their part round them
    move `factor` of the way to their neighbours' mean, a round at a time; the round with the fewest is kept."""
    nbr = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        nbr[a].append(b)
        nbr[b].append(a)
    log, best = [], None
    for r in range(rounds + 1):
        me.calc_loop_triangles()
        V = [v.co.copy() for v in me.vertices]
        T = [tuple(t.vertices) for t in me.loop_triangles]
        tree = BVHTree.FromPolygons(V, T, all_triangles=True)
        pairs = [(i, j) for i, j in tree.overlap(tree) if i < j and not set(T[i]) & set(T[j])]
        log.append(len(pairs))
        if best is None or len(pairs) < best[0]:
            best = (len(pairs), V)
        if not pairs or r == rounds:
            break
        sel = {k for i, j in pairs for k in T[i] + T[j]}
        for _ in range(ring):
            sel |= {o for k in sel for o in nbr[k]}
        for k in sel:
            if nbr[k]:
                m = sum((V[o] for o in nbr[k]), Vector()) / len(nbr[k])
                me.vertices[k].co = V[k] + (m - V[k]) * factor
        me.update()
    for k, v in enumerate(best[1]):
        me.vertices[k].co = v
    me.update()
    return log, best[0] == 0


# A game mesh read through glTF is split at every UV seam: the vertices along it are duplicated at exactly one place,
# so one surface comes in as several loose parts (Larian's Shirt_B: a sleeve, a cuff's outer and inner faces, a ring
# inside its top, as separate parts). `order_layers`, `untangle_parts` and `smooth_crossings` treat loose parts as
# layers and can move them apart, which opens the seam into a slit (the Harlequin Body Type 2 shirt's cuffs, 2026-12-09:
# up to 8.8 mm on the left wrist, seen in game). `split_seams` finds the seams again from the untouched source mesh,
# however far the parts have moved; `sew_seams` closes them.

def _boundary_chains(me):
    """Chains of boundary edges (an edge with one face), each a list of vertex indices in order."""
    cnt = {}
    for f in me.polygons:
        for ek in f.edge_keys:
            cnt[ek] = cnt.get(ek, 0) + 1
    adj = {}
    for (a, b), k in cnt.items():
        if k == 1:
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
    seen, chains = set(), []
    for s in adj:
        if s in seen:
            continue
        chain, prev, cur = [s], None, s
        seen.add(s)
        while True:
            nxt = [o for o in adj[cur] if o != prev and o not in seen]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            chain.append(cur)
            seen.add(cur)
        chains.append(chain)
    return chains


def _align_in_order(Bp, Wp):
    """Monotonic alignment of the m points Bp into the n >= m points Wp, Bp[0] -> Wp[0] (extra Wp points are skipped:
    midpoints a subdivision put on the boundary). Returns (summed distance, index into Wp for each Bp)."""
    m, n = len(Bp), len(Wp)
    D = np.linalg.norm(Bp[:, None, :] - Wp[None, :, :], axis=2)
    cost = np.full((m, n), 1e9)
    arg = np.zeros((m, n), int)
    cost[0, 0] = D[0, 0]
    for i in range(1, m):
        best, bk = 1e9, -1
        for j in range(i, n - (m - 1 - i)):
            if cost[i - 1, j - 1] < best:
                best, bk = cost[i - 1, j - 1], j - 1
            cost[i, j] = D[i, j] + best
            arg[i, j] = bk
    j = int(np.argmin(cost[m - 1]))
    total, path = cost[m - 1, j], [j]
    for i in range(m - 1, 0, -1):
        j = arg[i, j]
        path.append(j)
    return total, path[::-1]


def split_seams(obj, source, keep=None, fit=0.003, inserted=None):
    """(groups, report): groups of `obj`'s vertex indices that were at one place in `source` (the game mesh `obj` was
    cut from, as imported) and now belong to the seam's two (or more) sides. Each boundary chain of `source` is matched
    to `obj`'s by shape (chamfer distance), then aligned vertex by vertex in order (`obj` may have more: midpoints a
    subdivision inserted pair up across the seam too), so it does not matter how far a part has moved. Chains whose
    mean fit is worse than `fit` (m) are left out and listed: the parts there were rebuilt, not moved. keep(co) -> bool
    limits the groups by place (world). Positions are world positions; both objects' frames are taken into account.
    inserted(p0, p1) -> the number of vertices a later subdivision put on the source edge p0-p1 (world positions), when
    it is known: the alignment is then exact. Without it the alignment is searched (in place, then through a fitted
    affine map), which can slide a part moved several mm one vertex along (the Harlequin shirt's left cuff ring)."""
    W = [np.array(obj.matrix_world @ v.co) for v in obj.data.vertices]
    me = source.data
    Bm = source.matrix_world
    B = [np.array(Bm @ v.co) for v in me.vertices]
    key = {}
    for i, p in enumerate(B):
        key.setdefault(tuple(np.round(p, 6)), []).append(i)
    gid = {}
    for g_i, g in enumerate(g for g in key.values() if len(g) > 1):
        for k in g:
            gid[k] = g_i
    b_chains = [c for c in _boundary_chains(me) if any(k in gid for k in c)]
    w_chains = _boundary_chains(obj.data)
    w_pts = [np.array([W[k] for k in c]) for c in w_chains]
    maps, skips, used = {}, [], set()
    report = {"source_chains": len(b_chains), "chains": len(w_chains), "fit_mm": [], "left_out": []}
    for bc in b_chains:
        Bp = np.array([B[k] for k in bc])
        cands = sorted((float(np.linalg.norm(Bp[:, None, :] - wp[None, :, :], axis=2).min(1).mean()), wi)
                       for wi, wp in enumerate(w_pts)
                       if wi not in used and len(bc) <= len(wp) <= 2 * len(bc) + 4)
        best = None
        ins = None if inserted is None else [int(inserted(Bp[i], Bp[(i + 1) % len(bc)])) for i in range(len(bc))]
        for _c, wi in cands[:3]:
            wc, Wp = w_chains[wi], w_pts[wi]
            n = len(wc)
            if ins is not None and len(bc) + sum(ins) == n:
                # the subdivision is known: the source vertex i sits at its own place in the chain, every shift tried
                at = np.cumsum([0] + [1 + s for s in ins[:-1]])
                for j0 in range(n):
                    for rev in (False, True):
                        order = [(j0 + (-k if rev else k)) % n for k in range(n)]
                        js = [order[a] for a in at]
                        total = float(np.linalg.norm(Bp - Wp[js], axis=1).sum())
                        if best is None or total < best[0]:
                            best = (total, wi, js, order)
                continue
            # matched in place first, then again through the affine map that best carries the matched source points
            # onto these: a part pushed in or out as a whole (a ring shrunk 7 mm inside a cuff) keeps its shape, and a
            # match in place alone can slide its vertices one step along, onto the midpoints a subdivision inserted
            Bt, cbest = Bp, None
            for _it in range(3):
                for j0 in np.argsort(np.linalg.norm(Wp - Bt[0], axis=1))[:4]:
                    for rev in (False, True):
                        order = [(int(j0) + (-k if rev else k)) % n for k in range(n)]
                        total, path = _align_in_order(Bt, Wp[order])
                        if cbest is None or total < cbest[0] or _it and (cbest[4] != _it):
                            cbest = (total, wi, [order[p] for p in path], order, _it)
                if len(bc) < 8:
                    break
                X = np.hstack([Bp, np.ones((len(Bp), 1))])
                A, *_r = np.linalg.lstsq(X, Wp[cbest[2]], rcond=None)
                Bt = X @ A
            cand = (float(np.linalg.norm(Bp - Wp[cbest[2]], axis=1).sum()),) + cbest[1:4]
            if best is None or cand[0] < best[0]:
                best = cand
        if best is None or best[0] / len(bc) > fit:
            report["left_out"].append(dict(vertices=len(bc), fit_mm=None if best is None else
                                           round(best[0] / len(bc) / MM, 1)))
            continue
        total, wi, js, order = best
        used.add(wi)
        wc = w_chains[wi]
        report["fit_mm"].append(round(total / len(bc) / MM, 2))
        for i, j in enumerate(js):
            maps[bc[i]] = wc[j]
        pos = {j: i for i, j in enumerate(order)}
        mapped = sorted((pos[j], i) for i, j in enumerate(js))
        n = len(wc)
        for a in range(len(mapped)):
            p0, i0 = mapped[a]
            p1, i1 = mapped[(a + 1) % len(mapped)]
            gap = (p1 - p0) % n
            for g in range(1, gap):
                skips.append((wc[order[(p0 + g) % n]], bc[i0], bc[i1], g, gap))
    groups = {}
    for b, w in maps.items():
        if b in gid:
            groups.setdefault(("v", gid[b]), []).append(w)
    for w, b0, b1, g, gap in skips:
        if b0 in gid and b1 in gid:
            groups.setdefault(("e", frozenset((gid[b0], gid[b1])), g if gid[b0] < gid[b1] else gap - g, gap),
                              []).append(w)
    out = [sorted(set(g)) for g in groups.values() if len(set(g)) > 1]
    out = [g for g in out if keep is None or keep(W[g[0]])]
    report["groups"] = len(out)
    return out, report


def sew_seams(obj, groups, reach=20 * MM, max_bones=4):
    """Close split seams (`split_seams`): each group's vertices go to their mean place and are welded into one, so the
    surface is continuous there, as a sewn seam is. The rest of each loose part follows its seam's move, fading out over
    `reach` (inverse-distance mean of its seam vertices' moves, times 1 - smoothstep(0, reach, distance)), so no step is
    left beside the seam. The welded vertex takes the mean of the group's weights (at most `max_bones`, summing to 1),
    so the seam cannot open in motion; its corners take the mean of the group's corner normals (custom normals kept
    everywhere else). UVs are per corner and do not change. obj's frame must be the world's. Returns a report."""
    me = obj.data
    assert obj.matrix_world == obj.matrix_world.Identity(4), "sew_seams needs the object's frame to be the world's"
    comp, _n = loose_parts(me)
    V = np.array([v.co for v in me.vertices])
    old_normals = [tuple(n.vector) for n in me.corner_normals] if me.has_custom_normals else None
    old_faces = [(p.loop_start, p.loop_total) for p in me.polygons]
    face_verts = [tuple(p.vertices) for p in me.polygons]
    moves = {}
    spread = []
    for g in groups:
        c = V[g].mean(0)
        spread.append(float(np.max(np.linalg.norm(V[g][:, None, :] - V[g][None, :, :], axis=2))))
        for k in g:
            moves[k] = c - V[k]
    # each loose part follows its seam vertices' moves
    by_part = {}
    for k, d in moves.items():
        by_part.setdefault(comp[k], []).append(k)
    newV = V.copy()
    for part, seam in by_part.items():
        S = V[seam]
        Dm = np.array([moves[k] for k in seam])
        idx = np.array([k for k in range(len(V)) if comp[k] == part and k not in moves])
        if len(idx):
            P = V[idx]
            d = np.linalg.norm(P[:, None, :] - S[None, :, :], axis=2)
            w = 1.0 / (d ** 2 + (1 * MM) ** 2)
            w[d > reach] = 0.0
            ws = w.sum(1)
            ok = ws > 0
            avg = np.zeros_like(P)
            avg[ok] = (w[ok] @ Dm) / ws[ok, None]
            fall = 1.0 - smoothstep_array(0.0, reach, d.min(1))
            newV[idx] = P + avg * fall[:, None]
        for k in seam:
            newV[k] = V[k] + moves[k]
    # weights: the mean of each group's
    vgn = {g.index: g.name for g in obj.vertex_groups}
    wts = [{vgn[e.group]: e.weight for e in v.groups if e.weight > 0} for v in me.vertices]
    target_w = {}
    for g in groups:
        acc = {}
        for k in g:
            for b, w in wts[k].items():
                acc[b] = acc.get(b, 0.0) + w / len(g)
        top = sorted(acc.items(), key=lambda e: -e[1])[:max_bones]
        tot = sum(w for _b, w in top) or 1.0
        target_w[g[0]] = {b: w / tot for b, w in top}
    w_step = max((max(abs(wts[a].get(b, 0) - wts[g[0]].get(b, 0)) for a in g for b in set(wts[a]) | set(wts[g[0]]))
                  for g in groups), default=0.0)
    for k in range(len(V)):
        me.vertices[k].co = Vector(newV[k])
    # corner normals: the group's mean at its welded vertex, unchanged elsewhere
    gmap = {k: g[0] for g in groups for k in g}
    if old_normals is not None:
        acc = {}
        for (ls, lt), fv in zip(old_faces, face_verts):
            for j in range(lt):
                k = fv[j]
                if k in gmap:
                    acc[gmap[k]] = acc.get(gmap[k], Vector()) + Vector(old_normals[ls + j])
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    deform = bm.verts.layers.deform.active
    name_idx = {g.name: g.index for g in obj.vertex_groups}
    for t, wd in target_w.items():
        dv = bm.verts[t][deform]
        dv.clear()
        for b, w in wd.items():
            dv[name_idx[b]] = w
    fid = bm.faces.layers.int.new("_sew_fid")
    for f in bm.faces:
        f[fid] = f.index
    targetmap = {bm.verts[k]: bm.verts[g[0]] for g in groups for k in g[1:]}
    bmesh.ops.weld_verts(bm, targetmap=targetmap)
    bm.to_mesh(me)
    bm.free()
    me.update()
    assert len(me.polygons) == len(old_faces), "a weld removed faces: a group held two corners of one face"
    if old_normals is not None:
        # faces may be reordered and vertex indices shift: find each corner by its face and its vertex's place
        fids = [a.value for a in me.attributes["_sew_fid"].data]
        new_normals = []
        for p in me.polygons:
            ls, lt = old_faces[fids[p.index]]
            fv = face_verts[fids[p.index]]
            assert p.loop_total == lt
            for v in p.vertices:
                co = me.vertices[v].co
                j = min(range(lt), key=lambda q: (Vector(newV[fv[q]]) - co).length)
                k = fv[j]
                new_normals.append(tuple(acc[gmap[k]].normalized()) if k in gmap else old_normals[ls + j])
        me.normals_split_custom_set(new_normals)
    me.attributes.remove(me.attributes["_sew_fid"])
    cnt = {}
    for p in me.polygons:
        for ek in p.edge_keys:
            cnt[ek] = cnt.get(ek, 0) + 1
    return dict(groups=len(groups), welded_away=sum(len(g) - 1 for g in groups),
                opened_before_mm=round(max(spread, default=0.0) / MM, 2),
                opened_over_0_1mm=sum(s > 0.1 * MM for s in spread),
                weight_step_before=round(w_step, 3),
                moved_mm=round(float(np.max(np.linalg.norm(newV - V, axis=1))) / MM, 2),
                parts_moved=len(by_part), edges_over_two_faces=sum(1 for k in cnt.values() if k > 2))


def make_room(me, others, movable, step=0.0004, rounds=40, spread=0.5, cap=None):
    """([crossing pairs per round], cleared). Where `me` (a mesh, its own frame the world's) crosses `others` (a BVH of
    a piece laid in or under it: a cravat's band under a shirt collar's fall), the corners of `me`'s crossing triangles
    step away from the other piece, `step` a round: out along the other's nearest face's normal for a corner outside it
    (the fall over the band), in for one inside it (the stand under it); their neighbours go `spread` as far. Only the
    vertices in `movable` (a set of indices) move, each at most `cap` from where it started (None: no limit; uncapped,
    the Harlequin shirt's collar crumpled 24 mm round a cravat). The other piece stays where it is."""
    nbr = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        nbr[a].append(b)
        nbr[b].append(a)
    log = []
    start = {k: me.vertices[k].co.copy() for k in movable}
    for _ in range(rounds):
        me.calc_loop_triangles()
        V = [v.co.copy() for v in me.vertices]
        T = [tuple(t.vertices) for t in me.loop_triangles]
        tree = BVHTree.FromPolygons(V, T, all_triangles=True)
        hit = {k for i, _j in tree.overlap(others) for k in T[i] if k in movable}
        log.append(len(tree.overlap(others)))
        if not log[-1]:
            return log, True
        move = {}
        for k in hit:
            q, n, _f, _d = others.find_nearest(V[k])
            if q is None:
                continue
            d = n * (step if (V[k] - q).dot(n) >= 0 else -step)
            move[k] = move.get(k, Vector()) + d
            for o in nbr[k]:
                if o in movable and o not in hit:
                    move[o] = move.get(o, Vector()) + d * spread
        for k, d in move.items():
            p = V[k] + d
            if cap is not None and (p - start[k]).length > cap:
                p = start[k] + (p - start[k]).normalized() * cap
            me.vertices[k].co = p
        me.update()
    return log, False


def cut_by_field(part, f):
    """Keep the part where f(point) <= 0, cutting each triangle along the zero line (marching triangles): a curved cut
    edge (an armhole's oval, a scooped neckline) that follows the curve between grid lines instead of a face-by-face
    staircase, and needs no plane. The part is triangulated; new vertices on a cut edge are shared by both triangles of
    that edge, so the result is one sheet. Tags carry over. Returns the new Part. Made for the Harlequin Body Type 2
    waistcoat's armholes and back neck (2026-12-08), where flat planes could not scoop."""
    V = [Vector(v) for v in part.verts]
    fv = [float(f(v)) for v in V]
    # a cut that passes within `snap` of an edge's end moves that vertex onto the line (f = 0, kept): without it the cut
    # leaves slivers, and the thick sheet's lip on them reads as a ragged edge
    snap = 0.2
    for face in part.faces:
        for a_, b_ in zip(face, face[1:] + face[:1]):
            fa, fb = fv[a_], fv[b_]
            if fa == 0 or fb == 0 or (fa > 0) == (fb > 0):
                continue
            t = fa / (fa - fb)
            if t < snap:
                V[a_] = V[a_].lerp(V[b_], t)
                fv[a_] = 0.0
            elif t > 1 - snap:
                V[b_] = V[a_].lerp(V[b_], t)
                fv[b_] = 0.0
    out = Part()
    out.verts = [Vector(v) for v in V]
    cache = {}

    def mid(a, b):
        fa, fb = fv[a], fv[b]
        if fa == 0:
            return a
        if fb == 0:
            return b
        key = (min(a, b), max(a, b))
        if key not in cache:
            t = fa / (fa - fb)
            out.verts.append(V[a].lerp(V[b], t))
            cache[key] = len(out.verts) - 1
        return cache[key]
    for face, tag in zip(part.faces, part.tags):
        for k in range(1, len(face) - 1):
            tri = (face[0], face[k], face[k + 1])
            ins = [fv[i] <= 0 for i in tri]
            n_in = sum(ins)
            if n_in == 0:
                continue
            if n_in == 3:
                out.faces.append(tri)
                out.tags.append(tag)
                continue
            # rotate so the odd one out is first
            for r in range(3):
                t3 = tri[r:] + tri[:r]
                i3 = ins[r:] + ins[:r]
                if (n_in == 1 and i3[0]) or (n_in == 2 and not i3[0]):
                    break
            a, b, c = t3
            if n_in == 1:                                   # a inside: one triangle
                new = [(a, mid(a, b), mid(a, c))]
            else:                                           # a outside: a quad as two triangles
                ab, ac = mid(a, b), mid(a, c)
                new = [(ab, b, c), (ab, c, ac)]
            for t_ in new:
                if len(set(t_)) == 3:
                    out.faces.append(t_)
                    out.tags.append(tag)
    tidy(out)
    return out


def outward(part):
    """Flip the part's faces if its closed surface faces in (signed volume)."""
    mid = sum(part.verts, Vector()) / len(part.verts)
    vol = sum((part.verts[f[0]] - mid).dot((part.verts[f[k]] - mid).cross(part.verts[f[k + 1]] - mid))
              for f in part.faces for k in range(1, len(f) - 1))
    if vol < 0:
        part.faces = [tuple(reversed(f)) for f in part.faces]
    return part


def straight_frame(origin, axis, e0, e1):
    """A limb frame along a straight axis: t -> (the axis point t metres along `axis` from `origin`, e0, e1). e0 and e1
    are square to the axis and to each other."""
    origin, axis, e0, e1 = (Vector(v) for v in (origin, axis, e0, e1))
    return lambda t: (origin + axis * float(t), e0, e1)


def limb_axis(tree, joints, t_lo, t_hi, zero=1, step=4 * MM, rays=48, reach=0.15, blend=40 * MM, smooth=8):
    """A limb frame along a bent limb (an arm through its elbow): the centre curve of the skin's sections, with e0 and
    e1 carried along it without twisting (for limb_skin, limb_band and limb_wrap's `frame`).

    joints: bone heads in order, e.g. (wrist, elbow, shoulder). t is arc length along the centre curve, 0 level with
    joints[zero] and growing toward the last joint, over [t_lo, t_hi]. Sections are ray cast square to the bones (their
    directions blended over `blend` either side of a joint) and their centroids smoothed `smooth` times; then cast again
    square to that curve and smoothed once more. A bone off the limb's middle (HUM_F's upper arm bone runs 19 mm inside
    its inner skin and 54 mm inside its outer, 12 cm above the elbow) would put the rays at a slant; the centroids don't.
    At t 0, e0 is 'up' square to the curve. Returns (frame(t) -> (point, e0, e1), info: t, centres, tangents)."""
    J = [Vector(j) for j in joints]
    seg = [(J[k + 1] - J[k]) for k in range(len(J) - 1)]
    sk = np.r_[0, np.cumsum([v.length for v in seg])]
    sk = sk - sk[zero]
    dirs = [v.normalized() for v in seg]
    margin = 3 * step * smooth ** 0.5 + 10 * MM
    # always through joints[zero]: t is measured from there (a range that stopped short of it once set every t of the
    # Mosh Pit bracer 55 mm off, np.interp clamping at the range's end)
    S = np.arange(min(t_lo - margin, -step), max(t_hi + margin, step) + step, step)

    def bone(s_):
        k = int(np.clip(np.searchsorted(sk, s_) - 1, 0, len(seg) - 1))
        p = J[k] + dirs[k] * float(s_ - sk[k])
        d = dirs[k]
        for q in range(1, len(J) - 1):
            if abs(s_ - sk[q]) < blend:
                f = smoothstep(-blend, blend, s_ - sk[q])
                d = (dirs[q - 1] * (1 - f) + dirs[q] * f).normalized()
        return p, d

    def centre(p, d):
        e0 = Vector((0, 0, 1)) - d * d.z
        e0 = (e0 if e0.length > 1e-6 else Vector((1, 0, 0)) - d * d.x).normalized()
        e1 = d.cross(e0)
        pts = []
        for a in np.arange(rays) * 2 * math.pi / rays:
            hit = tree.ray_cast(p, e0 * math.cos(a) + e1 * math.sin(a), reach)
            if hit[0] is not None:
                q = hit[0] - p
                pts.append((q.dot(e0), q.dot(e1)))
        cx, cy = poly_centroid(pts)
        return p + e0 * cx + e1 * cy

    def smoothed(C, times):
        C = np.array(C, float)
        for _ in range(times):
            C[1:-1] = (C[:-2] + C[1:-1] + C[2:]) / 3
        return C

    def tangents(C):
        Tg = np.gradient(C, axis=0)
        return Tg / np.linalg.norm(Tg, axis=1)[:, None]
    C = smoothed([tuple(centre(*bone(s_))) for s_ in S], smooth)
    Tg = tangents(C)
    C = smoothed([tuple(centre(Vector(c), Vector(t))) for c, t in zip(C, Tg)], max(1, smooth // 2))
    Tg = tangents(C)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    L = L - float(np.interp(0.0, S, L))
    i0 = int(np.argmin(np.abs(L)))
    E0 = np.zeros_like(C)
    t0 = Vector(Tg[i0])
    E0[i0] = tuple((Vector((0, 0, 1)) - t0 * t0.z).normalized())
    for order in (range(i0, len(C) - 1), range(i0, 0, -1)):
        for i in order:
            j = i + 1 if order.step == 1 else i - 1
            e = Vector(Tg[i]).rotation_difference(Vector(Tg[j])) @ Vector(E0[i])
            E0[j] = tuple((e - Vector(Tg[j]) * e.dot(Vector(Tg[j]))).normalized())

    def frame(t):
        k = int(np.clip(np.searchsorted(L, t) - 1, 0, len(L) - 2))
        f = (t - L[k]) / (L[k + 1] - L[k])
        o = Vector(C[k] * (1 - f) + C[k + 1] * f)
        tg = Vector(Tg[k] * (1 - f) + Tg[k + 1] * f).normalized()
        e0 = Vector(E0[k] * (1 - f) + E0[k + 1] * f)
        e0 = (e0 - tg * e0.dot(tg)).normalized()
        return o, e0, tg.cross(e0)
    return frame, dict(t=L, centres=C, tangents=Tg)


def limb_skin(tree, origin, axis, e0, e1, phis, T, reach=0.15, frame=None):
    """The skin's radius round an axis: the distance from the axis point at t to the first surface in `tree` along
    cos(phi) e0 + sin(phi) e1, for every phi in phis and t in T; misses filled round the band. The axis is straight
    (origin + axis * t, e0 and e1 square to it) or, given `frame` (straight_frame, limb_axis), whatever that says. It must
    stay inside the limb over T."""
    F = frame or straight_frame(origin, axis, e0, e1)
    f = np.full((len(phis), len(T)), np.nan)
    for j, t in enumerate(T):
        o, a0, a1 = F(t)
        for i, p in enumerate(phis):
            hit = tree.ray_cast(o, a0 * math.cos(p) + a1 * math.sin(p), reach)
            if hit[0] is not None:
                f[i, j] = hit[3]
    return fill_periodic(f)


def limb_outer(tree, frame, phis, T, reach=0.15):
    """The outer radius of what `tree` holds round a limb (a piece already built, its BVH alone): rays from `reach` out
    back toward the axis at every phi and t, to the first surface they meet; -inf where they meet none. For
    limb_band's and limb_wrap's `under` when what lies beneath is a mesh, not a field (the Mosh Pit bracer over the
    saved striped wrap)."""
    U = np.full((len(phis), len(T)), -np.inf)
    for j, t in enumerate(T):
        o, a0, a1 = frame(float(t))
        for i, p in enumerate(phis):
            d = a0 * math.cos(p) + a1 * math.sin(p)
            hit = tree.ray_cast(o + d * reach, -d, reach)
            if hit[0] is not None:
                U[i, j] = reach - hit[3]
    return U


def ramp_under(U, T, slope):
    """An `under` field (limb_outer, a wrap's `outer`) as a stiff layer lies over it: each angle's profile raised to its
    cone hull, no rise steeper than `slope` per unit of t. A leather cuff over a wrap's end bridges the step with a
    ramp: followed as a step (6 mm over 1 cm on the Mosh Pit bracer), two lapped layers of it crossed where the mesh's
    rows cut the curve's corners."""
    T = np.asarray(T, float)
    out = np.array(U, float)
    for i in range(out.shape[0]):
        ok = np.isfinite(out[i])
        if ok.any():
            cone = out[i, ok][None, :] - slope * np.abs(T[:, None] - T[ok][None, :])
            out[i] = np.maximum(out[i], cone.max(axis=1))
    return out


def column_pairs(columns):
    """(below, above) vertex index pairs for fall_floor: each vertex with every vertex above it in its column. columns:
    vertex lists, top first; a vertex may sit in several (a leg column continues a pelvis column)."""
    pairs = set()
    for col in columns:
        col = list(col)
        for k in range(1, len(col)):
            pairs.update((col[k], u) for u in col[:k] if u != col[k])
    pairs = np.array(sorted(pairs), dtype=np.int64).reshape(-1, 2)
    return pairs[:, 0], pairs[:, 1]


def tilted_hem(y, front_z, back_z):
    """Each column's hem height on one flat cut tilted about x: front_z where the level hem lies furthest forward (the
    largest y), back_z where it lies furthest back, the sides between by their y. y: (m,) each column's y on the level
    hem. A hem that rises toward the back is this plane, not heights read off a view and wrapped round the body
    (references/modelling.md, "A new hem on a garment that passed"; the Pop Princess Peekaboo skirt, 0.88 to 0.96)."""
    y = np.asarray(y, float)
    return front_z + (back_z - front_z) * (y.max() - y) / (y.max() - y.min())


def stretch_to_hem(z, fixed_z, level_hem, hem):
    """A row's height when its column's hem moves from level_hem to hem: rows at or above fixed_z (a waistband's seam)
    stay, the rows below are stretched evenly so level_hem lands on hem. The row count, faces and UVs of the garment
    that passed carry over loop for loop, and its maps with them; the paint squeezes where the rows do."""
    if z >= fixed_z:
        return z
    return float(fixed_z - (fixed_z - z) * (fixed_z - hem) / (fixed_z - level_hem))


def fall_floor(P, AX, U, pairs, fall, min_drop=1 * MM):
    """The least radius along each vertex's horizontal ray (AX + U r) at which cloth hanging from the vertices above it
    in its column draws in no faster than `fall` (m in per m down): stiff cloth falls nearly plumb below a bulge and
    bridges the hollow under it, where a membrane held off the skin follows the skin in. On the Mosh Pit cutoffs the
    membrane cupped the seat and stopped under it (the user: "too high up and tight around the buttocks ... jeans aren't
    that type of material"); the Y2K jeans' hull-and-fall outline (tools/create_y2k_jeans.py) is the same rule on a grid.
    P, AX: (n, 3); U: (n, 3) horizontal unit rays; pairs: column_pairs(); fall: (n,) rates, large where nothing should
    bind (an inner thigh). Pairs closer than min_drop in height don't count. Returns (n,) radii, -inf where unbound."""
    P, AX, U = (np.asarray(a, float) for a in (P, AX, U))
    v, u = pairs
    dz = P[u, 2] - P[v, 2]
    ok = dz > min_drop
    v, u, dz = v[ok], u[ok], dz[ok]
    reach = np.einsum("ij,ij->i", (P[u] - AX[v])[:, :2], U[v, :2]) - np.asarray(fall, float)[v] * dz
    floor = np.full(len(P), -np.inf)
    np.maximum.at(floor, v, reach)
    return floor


def crease_line(bvh, xs, z_lo, z_hi, facing=-1, step=1 * MM, smooth=5):
    """The crease under a bulge, per column: for each x, level rays from the bulge's side (facing -1: from behind,
    toward +y) give the profile e(z), how far out the first hit lies; the crease is its concave corner, the largest
    second difference of the smoothed profile between z_lo and z_hi. Under the buttocks this is the gluteal fold, which
    the user wanted the cutoffs' back hem to follow ("look at the model of the naked butt. the lower jeans need to
    follow that structure", 2026-11-28); on HUM_F it runs 94.9 cm beside the cleft, 93.2-93.5 under the middle of each
    cheek, and fades into the thigh past |x| 110 mm. Returns (z, strength) arrays: strength is d2e/dz2 (1/m), under ~100
    where the bulge doesn't overhang and the corner is soft; z is nan where rays miss (a gap between the thighs)."""
    zs = np.arange(z_lo - 5 * step, z_hi + 5 * step, step)
    out_z, out_s = [], []
    for x in xs:
        e = []
        for z in zs:
            hit = bvh.ray_cast(Vector((x, facing * 0.5, z)), Vector((0.0, -facing, 0.0)), 1.0)[0]
            e.append(facing * hit.y if hit is not None else np.nan)
        e = np.array(e)
        if np.isnan(e).sum() > len(e) // 10:
            out_z.append(np.nan)
            out_s.append(0.0)
            continue
        e = np.where(np.isnan(e), np.nanmin(e), e)
        es = np.convolve(np.pad(e, smooth // 2, mode="edge"), np.ones(smooth) / smooth, mode="valid")
        d2 = np.gradient(np.gradient(es, zs), zs)
        m = np.flatnonzero((zs >= z_lo) & (zs <= z_hi))
        i = m[np.argmax(d2[m])]
        out_z.append(float(zs[i]))
        out_s.append(float(d2[i]))
    return np.array(out_z), np.array(out_s)


def _gap(gap, T):
    """A gap off the skin per t: a number, or gap(T) -> one per t (graded along the limb)."""
    T = np.asarray(T, float)
    return np.asarray(gap(T), float) * np.ones(len(T)) if callable(gap) else np.full(len(T), float(gap))


def _dilate_under(U, k):
    """An `under` field at both neighbouring angles and k samples either way along t: a face between two samples
    spans both, and a sloping edge moves from one angle to the next."""
    U = np.maximum.reduce([np.roll(U, 1, 0), U, np.roll(U, -1, 0)])
    Ud = U.copy()
    for q in range(1, k + 1):
        Ud[:, q:] = np.maximum(Ud[:, q:], U[:, :-q])
        Ud[:, :-q] = np.maximum(Ud[:, :-q], U[:, q:])
    return Ud


def limb_band(tree, origin, axis, e0, e1, centre, width, thick, gap, n=96, rows=8, arc=2, t_step=1.5 * MM,
              reach=0.15, over=None, over_gap=0.3 * MM, passes=12, tag=0, phi0=0.0, frame=None, under=None):
    """A closed band round a limb, its inner face `gap` off the skin, smoothed with `fit_above`.

    centre(phi) -> t: where the band's centre line crosses the ray at phi (radians; direction cos(phi) e0 +
    sin(phi) e1), in metres along `axis` from `origin`. A tilted ring is c + a cos(phi) + b sin(phi). The band
    keeps its true width square to its centre line: where the line climbs, its span along the axis grows by
    sqrt(1 + slope^2). Where it crosses `over` (an earlier band's result, same frame and n), its inner face lies
    `over_gap` off that band's outer face: a strip wound over another. The two bands' quads shear opposite ways
    where they cross, and their triangles' diagonals part by up to 0.15 mm: 0.1 mm left 20 crossings on the Mosh Pit
    wrap, 0.3 mm none. The grid starts at phi0: put it where the
    band's u seam won't show (a tape's hidden overlap). `frame` (straight_frame, limb_axis) replaces origin, axis, e0
    and e1, for a limb that bends. `under(phis, T)` gives the outer radius of whatever the band lies over (-inf where
    nothing), e.g. limb_wrap's `outer` or limb_outer: the band lies over_gap over it, widened as for `over`. `gap` is
    a number or gap(T) -> one per t (graded along the limb).

    Returns a dict: part, grid, prof (the stadium), phis, T, skin and R (the skin's and the inner face's radius
    fields), c and stretch (per phi), width, thick, min_gap_mm (the inner face's smallest gap to the skin) and frame
    (t -> point, e0, e1), which band_at reads."""
    F = frame or straight_frame(origin, axis, e0, e1)
    phis = phi0 + np.arange(n) * 2 * math.pi / n
    c = np.array([centre(p) for p in phis])
    pad = width + 6 * MM
    T = np.arange(c.min() - pad, c.max() + pad + t_step, t_step)
    skin = limb_skin(tree, None, None, None, None, phis, T, reach, frame=F)
    r_c = np.array([np.interp(c[i], T, skin[i]) for i in range(n)])
    dc = (np.roll(c, -1) - np.roll(c, 1)) / (2 * (2 * math.pi / n))            # dt/dphi, round the band
    stretch = np.sqrt(1 + (dc / (r_c + _gap(gap, c))) ** 2)
    floor = skin + _gap(gap, T)[None, :]
    if over is not None:
        assert np.allclose(over["phis"], phis), "lay a band over another with the same n and phi0"
        # The lower band's span, widened by one of this band's rows: a face across the step onto its edge would
        # otherwise cut the edge's corner (131 crossings on the Mosh Pit wrap, rows 5 mm apart).
        half = over["width"] / 2 * over["stretch"]
        margin = 0.5 * MM + (width - thick) / rows * float(stretch.max())
        lo, hi = over["c"] - half - margin, over["c"] + half + margin
        for i in range(n):
            # here and at both neighbours: a face between two angles spans both, and a sloping edge moves a few mm
            # from one angle to the next (248 crossings on the Mosh Pit wrap without this)
            k = [(i - 1) % n, i, (i + 1) % n]
            on = (T >= lo[k].min()) & (T <= hi[k].max())
            top = np.interp(T[on], over["T"], over["R"][i]) + over["thick"] + over_gap
            floor[i, on] = np.maximum(floor[i, on], top)
    if under is not None:
        k = int(math.ceil((0.5 * MM + (width - thick) / rows * float(stretch.max())) / t_step))   # a row either way
        floor = np.maximum(floor, _dilate_under(np.asarray(under(phis, T), float), k) + over_gap)
    R = fit_above(floor, passes)
    prof = stadium(width, thick, rows, arc)
    grid = []
    for i, p in enumerate(phis):
        row = []
        for d, h in prof:
            t = c[i] + h * stretch[i]
            r = float(np.interp(t, T, R[i])) + d
            o, a0, a1 = F(t)
            row.append(tuple(o + (a0 * math.cos(p) + a1 * math.sin(p)) * r))
        grid.append(row)
    part = outward(ring_part(grid, tag))
    return dict(part=part, grid=grid, prof=prof, phis=phis, T=T, skin=skin, R=R, c=c, stretch=stretch,
                width=width, thick=thick, min_gap_mm=float((R - skin).min() / MM), frame=F)


def band_at(b, phi, h, d):
    """A point in a band's own frame (a limb_band result): at angle phi (radians, any value), h across the band from
    its centre line (the stadium's h, stretched where the line climbs) and d out from its inner face along the ray
    (0 the inner face, b["thick"] the outer). At the band's own angles and its section's (d, h) it returns the band's
    vertices exactly; between angles it interpolates the fields, so a point there lies on the arc, a hair outside the
    band's flat faces. For pieces laid on a band: a tail strip, a keeper round it, rivets (create_mosh_pit_forearm_strap.py)."""
    n = len(b["phis"])
    x = ((phi - b["phis"][0]) % (2 * math.pi)) / (2 * math.pi / n)
    i0 = int(math.floor(x)) % n
    i1, f = (i0 + 1) % n, x - math.floor(x)
    t = (b["c"][i0] + h * b["stretch"][i0]) * (1 - f) + (b["c"][i1] + h * b["stretch"][i1]) * f
    r = float(np.interp(t, b["T"], b["R"][i0])) * (1 - f) + float(np.interp(t, b["T"], b["R"][i1])) * f + d
    o, e0, e1 = b["frame"](t)
    return o + (e0 * math.cos(phi) + e1 * math.sin(phi)) * r


def limb_wrap(tree, frame, t_lo, t_hi, strips, pitch, gap, anchor, rise_at=0.0, kappa=2.0, n=64, rows=8, arc=2,
              t_step=1.5 * MM, reach=0.15, over_gap=0.3 * MM, ramp=5 * MM, min_width=3 * MM, min_lap=2 * MM, passes=12,
              phi0=0.0, under=None):
    """Strips wound round a limb together as interleaved helices, each crossing lapping over the one below it (an arm
    wrap, a bandage), cut level at t_lo and t_hi along `frame` (limb_axis or straight_frame; t grows 'up' the wrap).

    strips: [dict(width, thick, tag)]. Strip k runs k * pitch / len(strips) above strip 0; each turn rises `pitch`. The
    rise gathers where phi is `rise_at` (weight exp(kappa cos(phi - rise_at)); kappa 0 is an even helix), so the
    crossings lie nearly square to the limb elsewhere, as a hand-wound wrap's do. anchor = (phi, t, k): strip k's centre
    line passes t at angle phi (sets the phase). Each crossing's lower edge lies over_gap over the crossing under it and
    ramps down to the base (skin + gap, smoothed with fit_above) over `ramp`; its upper edge lies under the next.
    Widths are true widths on the surface, square to the centre line, so they hold where the limb tapers or bends round a
    joint (in t a bend's inner side would narrow them by a third at the elbow). Where the surface runs longer than the
    centre line (a bend's outer side) the same true width would no longer reach the crossing above it: each crossing
    keeps at least min_lap of t under the next, widening there (HUM_F's elbow back at 19 degrees: 24 mm to about 25.6).
    Each strip is one open strip_part,
    starting and ending as slivers where it crosses t_lo and t_hi (min_width): cover its ends (a level turn, a cuff).

    `gap` is a number or gap(T) -> one per t; `under(phis, T)` (limb_outer, another wrap's `outer`) is what the strips
    lie over_gap over, as for limb_band.

    Returns a dict: parts [Part per strip], phis, T, base, outer(phis, T) -> the wrap's outer radius there (-inf where
    none; limb_band's `under`), and per strip its samples (phi, c, true width, lift) for reports."""
    m = len(strips)
    phis = phi0 + np.arange(n) * 2 * math.pi / n
    wmax = max(st["width"] for st in strips)
    pad = wmax + 6 * MM
    T = np.arange(t_lo - pad, t_hi + pad + t_step, t_step)
    skin = limb_skin(tree, None, None, None, None, phis, T, reach, frame=frame)
    floor = skin + _gap(gap, T)[None, :]
    if under is not None:
        tmin = min(st["thick"] for st in strips)
        k = int(math.ceil((0.5 * MM + 1.5 * (wmax - tmin) / rows) / t_step))
        floor = np.maximum(floor, _dilate_under(np.asarray(under(phis, T), float), k) + over_gap)
    base = fit_above(floor, passes)
    fr = [frame(float(t)) for t in T]
    O = np.array([tuple(f[0]) for f in fr])
    A0 = np.array([tuple(f[1]) for f in fr])
    A1 = np.array([tuple(f[2]) for f in fr])
    cs_, sn_ = np.cos(phis)[:, None, None], np.sin(phis)[:, None, None]
    P = O[None] + (A0[None] * cs_ + A1[None] * sn_) * base[:, :, None]
    gt = np.linalg.norm(np.gradient(P, T, axis=1), axis=2)          # |dP/dt| on the base surface
    w = np.exp(kappa * np.cos(phis - rise_at))
    G = np.r_[0, np.cumsum((w + np.roll(w, -1)) / 2)]
    G = G / G[-1]
    slope = pitch * w * n / (w.sum() * 2 * math.pi)                 # dc/dphi at each angle
    spacing = pitch / m
    phi_a, t_a, k_a = anchor
    i_a = int(round(((phi_a - phi0) % (2 * math.pi)) / (2 * math.pi / n))) % n
    c_start = t_a - k_a * spacing - pitch * G[i_a]

    def c0(j):
        return c_start + pitch * (j // n + G[j % n])
    j_lo = int(math.floor((t_lo - 2 * wmax - pitch - c_start) / pitch)) * n
    j_hi = int(math.ceil((t_hi + 2 * wmax - c_start) / pitch)) * n + n
    R_at = lambda i, t: float(np.interp(t, T, base[i]))          # noqa: E731
    g_at = lambda i, t: float(np.interp(t, T, gt[i]))            # noqa: E731
    S = {}                                                        # (k, j) -> sample

    def lift(smp, h):
        if smp["L"] <= 0:
            return 0.0
        if h <= smp["h0"]:
            return smp["L"]
        return smp["L"] * (1 - smoothstep(0.0, smp["rl"], h - smp["h0"]))

    def lift_rows(smp, h):
        """The lift as the mesh has it: straight between the section's rows."""
        return float(np.interp(h, smp["hs"], [lift(smp, x) for x in smp["hs"]]))
    for j in range(j_lo, j_hi):
        i = j % n
        for k, st in enumerate(strips):
            c = c0(j) + k * spacing
            g_phi, g_t = R_at(i, c), g_at(i, c)
            stretch = math.sqrt(g_phi ** 2 + (g_t * slope[i]) ** 2) / (g_phi * g_t)       # t per unit of true width
            half = max(st["width"] / 2 * stretch, (spacing + min_lap) / 2)               # in t; keeps the lap
            lo, hi = max(c - half, t_lo), min(c + half, t_hi)
            smp = dict(i=i, c=c, st=stretch, free_lo=c - half, lo=lo, hi=hi, wid=(hi - lo) / stretch,
                       hc=((lo + hi) / 2 - c) / stretch, thick=st["thick"], L=0.0, h0=0.0, rl=ramp)
            smp["on"] = smp["wid"] >= min_width
            smp["hs"] = smp["hc"] + np.linspace(-1, 1, rows + 1) * (smp["wid"] - st["thick"]) / 2     # stadium's rows
            S[k, j] = smp
    # The lifts, from the bottom up: each crossing over the one below it from its lower edge to a row past that one's
    # upper edge, then down to the base before the crossing above it starts to lie on it. Where the strips slant the
    # crossings bunch and overlap more (at 42 degrees 24 mm strips at a 20 mm spacing overlap 9 mm square to them, not 4):
    # a full-length ramp there would carry each lift into the next lap and stack them turn on turn.
    for j in range(j_lo, j_hi):
        for k, st in enumerate(strips):
            smp = S[k, j]
            below = S.get((k - 1, j)) if k > 0 else S.get((m - 1, j - n))
            above = S.get((k + 1, j)) if k < m - 1 else S.get((0, j + n))
            if not (smp["on"] and below is not None and below["on"] and below["hi"] > smp["lo"]):
                continue
            c, stretch = smp["c"], smp["st"]
            h0 = (below["hi"] - c) / stretch + 0.5 * MM + (st["width"] - st["thick"]) / rows
            if above is not None:
                h_top = (above["free_lo"] - c) / stretch - 0.5 * MM
                h0 = min(h0, h_top - 1 * MM)
                smp["rl"] = max(1 * MM, min(ramp, h_top - h0))
            smp["h0"] = h0
            ts = np.linspace(smp["lo"], below["hi"], 12)
            smp["L"] = below["thick"] + over_gap + max(lift_rows(below, (t - below["c"]) / below["st"]) for t in ts)
    parts, info = [], []
    for k, st in enumerate(strips):
        js = [j for j in range(j_lo, j_hi) if S[k, j]["on"]]
        assert js and js[-1] - js[0] + 1 == len(js), "limb_wrap: a strip leaves the cut and comes back"
        grid = []
        for j in js:
            smp = S[k, j]
            ph = phis[smp["i"]]
            row = []
            for d, h in stadium(smp["wid"], st["thick"], rows, arc):
                hh = smp["hc"] + h
                t = smp["c"] + hh * smp["st"]
                r = R_at(smp["i"], t) + lift(smp, hh) + d
                o, a0, a1 = frame(t)
                row.append(tuple(o + (a0 * math.cos(ph) + a1 * math.sin(ph)) * r))
            grid.append(row)
        parts.append(outward(strip_part(grid, st["tag"])))
        info.append([(float(phis[S[k, j]["i"]]), S[k, j]["c"], S[k, j]["wid"], S[k, j]["L"]) for j in js])

    def outer(phis_q, T_q):
        assert len(phis_q) == n and np.allclose(phis_q, phis), "outer: use the wrap's own angles"
        T_q = np.asarray(T_q, float)
        U = np.full((n, len(T_q)), -np.inf)
        for (k, j), smp in S.items():
            if not smp["on"]:
                continue
            on = (T_q >= smp["lo"]) & (T_q <= smp["hi"])
            for q in np.flatnonzero(on):
                t = T_q[q]
                v = R_at(smp["i"], t) + lift_rows(smp, (t - smp["c"]) / smp["st"]) + smp["thick"]
                U[smp["i"], q] = max(U[smp["i"], q], v)
        return U
    return dict(parts=parts, phis=phis, T=T, base=base, skin=skin, outer=outer, samples=info,
                min_gap_mm=float((base - skin).min() / MM))


def hang_ribbon(p0, d0, w0, out, hang, length, kick, bend, lean=0.0, twist=0.0, sway=(0.0, 0.1),
                step=0.25 * MM):
    """A ribbon tail that leaves a knot and hangs free of the body, as a centreline with a width direction.

    Returns at(s) -> (point, width direction), with s >= 0 the arc length from p0 along the centreline.
    - p0, d0, w0: where the ribbon leaves the knot, its direction there and its width direction, taken from
      the part still inside the knot, so the two join without a kink.
    - out: away from the body at p0. The ribbon leaves at `kick` (radians) from d0 toward out, then bends
      over `bend` metres to `hang`, leaned `lean` toward out: gravity for a tail on a leg, along the limb for
      one on the arm. A tail drawn on the surface reads as painted on (Dorothy 1.0.0.7, the user: "plastered
      to the legs and arms"); one hung like this stands clear, as the cloth tails of the Deathstalker do.
    - twist: radians the ribbon turns about its length by `length`, ramped in smoothly.
    - sway = (amplitude, wavelength): a gentle wave across the width once the ribbon has left the knot.
    The width direction is carried along by parallel transport, so the ribbon doesn't spin on its own.
    """
    d0, w0, out, hang = (Vector(v).normalized() for v in (d0, w0, out, hang))
    k0 = (d0 * math.cos(kick) + out * math.sin(kick)).normalized()
    o_perp = out - hang * out.dot(hang)
    g = (hang + o_perp.normalized() * math.tan(lean)).normalized() if o_perp.length > 1e-9 else hang
    n = int(math.ceil(length / step)) + 1
    pts, wid, sides = [Vector(p0)], [], []
    w = (w0 - k0 * w0.dot(k0)).normalized()
    tan = k0
    for i in range(n):
        s = i * step
        tan_new = _slerp(k0, g, smoothstep(0.0, bend, s))
        w = (w - tan_new * w.dot(tan_new)).normalized()       # parallel transport across the turn
        tan = tan_new
        th = twist * smoothstep(0.0, length, s)
        wid.append((w * math.cos(th) + tan.cross(w) * math.sin(th)).normalized())
        sides.append(w.copy())
        if i < n - 1:
            pts.append(pts[-1] + tan * step)
    amp, lam = sway
    if amp:
        for i in range(n):
            s = i * step
            pts[i] = pts[i] + sides[i] * (amp * math.sin(math.tau * s / lam) * smoothstep(0.0, bend, s))

    def at(s):
        x = min(max(s / step, 0.0), n - 1.0)
        i = min(int(x), n - 2)
        f = x - i
        return pts[i].lerp(pts[i + 1], f), wid[i].lerp(wid[i + 1], f).normalized()
    return at


def coons(bottom, top, left, right):
    """A bilinearly blended Coons patch: a (rows, cols, dim) grid filling four boundary curves given as
    arrays of points (bottom/top: cols points, left/right: rows points; corners shared). Lay a panel's
    outline on a 2D chart of the body (angle, height), fill it with this, then cast each grid point onto
    the skin and offset it (create_dorothy_vest.py)."""
    bottom, top, left, right = (np.asarray(c, float) for c in (bottom, top, left, right))
    nu, nv = len(bottom) - 1, len(left) - 1
    assert len(top) == nu + 1 and len(right) == nv + 1
    for a, b in ((bottom[0], left[0]), (bottom[-1], right[0]), (top[0], left[-1]), (top[-1], right[-1])):
        assert np.allclose(a, b, atol=1e-6), (a, b)
    G = np.zeros((nv + 1, nu + 1, bottom.shape[1]))
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            G[j, i] = ((1 - v) * bottom[i] + v * top[i] + (1 - u) * left[j] + u * right[j]
                       - (1 - u) * (1 - v) * bottom[0] - u * (1 - v) * bottom[-1]
                       - (1 - u) * v * top[0] - u * v * top[-1])
    return G


def newell(vs, face):
    """Area-weighted normal of a polygon (any vertex count, not necessarily planar)."""
    n = Vector()
    for a, b in zip(face, list(face[1:]) + [face[0]]):
        p, q = vs[a], vs[b]
        n += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    return n


def orient(vs, face, out):
    """The face, reversed if its normal points against `out`."""
    face = list(face)
    return tuple(reversed(face)) if newell(vs, face).dot(out) < 0 else tuple(face)


# ------------------------------------------------------------------------------------- parts

class Part:
    """A mesh under construction: world-space vertices, faces, and an INT tag per face (0 = none) that
    `make_object` writes to a face attribute, so the UV and texture stages can find bands and regions."""

    def __init__(self):
        self.verts, self.faces, self.tags = [], [], []

    def add(self, vs, fs, tags=None):
        base = len(self.verts)
        self.verts += [Vector(v) for v in vs]
        self.faces += [tuple(i + base for i in f) for f in fs]
        self.tags += list(tags) if tags is not None else [0] * len(fs)
        return base

    def extend(self, other):
        return self.add(other.verts, other.faces, other.tags)

    def mirrored(self):
        """The part mirrored across x = 0, faces reversed so they still face out."""
        out = Part()
        out.add([Vector((-v.x, v.y, v.z)) for v in self.verts], [tuple(reversed(f)) for f in self.faces], self.tags)
        return out


def sheet_normals(verts, faces):
    """Area-weighted unit vertex normals of a sheet (faces wound so their normals face out)."""
    N = [Vector((0.0, 0.0, 0.0)) for _ in verts]
    for f in faces:
        n = newell(verts, f)
        for i in f:
            N[i] += n
    return [n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)) for n in N]


def thick_sheet(part, thick, lip=4, normals=None):
    """A cloth sheet given real thickness: the sheet is the inner face, a copy `thick` out along its vertex normals the
    outer face, and every open edge closed by a rounded lip (a half round of radius thick / 2, `lip` steps), the way a
    turned or bound edge reads. The user, 2026-12-04: "a common problem with your work is that you don't give things
    thickness. they are almost always paper-thin"; the Kunoichi 1.0.0.2 top, a single sheet, read in game as "thin
    plastic". Well-made dresses measured 1-4 mm between their two layers and about 1 mm round a turned edge (Queen's
    Garments, docs/developer-handbook.md, 2026-12-04). The part's faces must face out (away from the body).
    `thick` may be one number or one per vertex: a garment welded at its seams with a band thicker than its panels
    (a binding is cloth folded on itself) gets a lip only on its true open edges, none along the seams (two pieces
    each with its own lip there cross along the whole seam: 1,738 crossings on the Kunoichi made top).
    Returns (part, side): side per face, 0 outer, 1 inner, 2 lip; tags carry over (a lip takes its edge's face's tag).
    part.src holds each face's sheet face (a lip: its edge's face), so attributes of the sheet's faces carry over."""
    V, F, T = part.verts, part.faces, part.tags
    N = normals or sheet_normals(V, F)
    n = len(V)
    tk = [float(thick)] * n if np.ndim(thick) == 0 else [float(t) for t in thick]
    out = Part()
    out.verts = [Vector(v) for v in V] + [V[i] + N[i] * tk[i] for i in range(n)]
    side, src = [], list(range(len(F))) * 2
    for f, t in zip(F, T):                                       # outer, then inner (wound the other way)
        out.faces.append(tuple(i + n for i in f))
        out.tags.append(t)
        side.append(0)
    for f, t in zip(F, T):
        out.faces.append(tuple(reversed(f)))
        out.tags.append(t)
        side.append(1)
    count, owner = {}, {}
    for fi, f in enumerate(F):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            key = (min(a, b), max(a, b))
            count[key] = count.get(key, 0) + 1
            owner[key] = (a, b, fi)
    edges = [owner[k] for k, c in count.items() if c == 1]
    E = {}                                                       # each edge vertex's way out of the sheet, in its plane
    for a, b, fi in edges:
        t = V[b] - V[a]
        for i in (a, b):
            E[i] = E.get(i, Vector()) + t.cross(N[i])
    ring = {}
    for i, e in E.items():
        e = (e - N[i] * e.dot(N[i])).normalized()
        r = tk[i] / 2
        ids = [i + n]
        for k in range(1, lip):
            th = math.pi * k / lip
            out.verts.append(V[i] + N[i] * (r + r * math.cos(th)) + e * (r * math.sin(th)))
            ids.append(len(out.verts) - 1)
        ids.append(i)
        ring[i] = ids
    for a, b, fi in edges:
        ra, rb = ring[a], ring[b]
        for k in range(lip):
            out.faces.append((rb[k], ra[k], ra[k + 1], rb[k + 1]))
            out.tags.append(T[fi])
            side.append(2)
            src.append(fi)
    out.src = src
    return out, side


def pair(left):
    """Left-first convention for symmetric garments: the left part's faces, then the same faces mirrored.
    Face i of the right half is face i of the left, so stage 5 can copy UVs face by face (uvlib.mirror_uvs)
    and the texture bake can work on the left half alone. Build each side in its own side-local frame when
    the body is not symmetric (the boots do: x mirrored for the right leg) and mirror the result back."""
    both = Part()
    both.extend(left)
    both.extend(left.mirrored())
    return both


def pair_welded(left, middle=None):
    """pair() with the halves joined along the middle: the mirror's copies of the left's `middle` vertices (default: those on
    x = 0) are the left's own. Without it each half keeps its own vertices and normals there, and a line shows down the
    middle (Sock Hop top and collar, 2026-11-25); `tidy` welds only along an edge. Returns (part, tidy's counts)."""
    both = pair(left)
    n = len(left.verts)
    if middle is None:
        middle = [i for i, v in enumerate(left.verts) if abs(v.x) < 1e-9]
    same = {n + i: i for i in middle}
    both.faces = [tuple(same.get(i, i) for i in f) for f in both.faces]
    return both, tidy(both)


def tidy(part, area=2e-10, weld=1e-6):
    """Weld vertices at one place (within `weld` of each other along an edge), drop vertices no face uses, and take out
    zero-area triangles: three points in a line, where a vertex lies on a neighbour's edge. The exporter refuses them.
    The neighbour takes the vertex into its edge instead, so nothing opens. Run it on a finished part before
    make_object. Returns (vertices dropped, flat triangles taken out)."""
    V = part.verts
    root = list(range(len(V)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for f in part.faces:
        for a, b in zip(f, f[1:] + f[:1]):
            if (V[a] - V[b]).length < weld:
                root[find(a)] = find(b)
    merged = []
    for f, tag in zip(part.faces, part.tags):
        g = [find(i) for i in f]
        g = tuple(v for k, v in enumerate(g) if v != g[k - 1])
        if len(set(g)) >= 3:
            merged.append((g, tag))
    part.faces, part.tags = [f for f, _ in merged], [x for _, x in merged]
    size = lambda f: (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]]).length / 2
    faces, tags = [], []
    flat = 0
    for f, tag in zip(part.faces, part.tags):           # a quad with a straight corner: split it from that corner
        n = len(f)
        k = next((k for k in range(n) if n == 4 and size((f[k - 1], f[k], f[(k + 1) % n])) < area), None)
        if k is None:
            faces.append(f)
            tags.append(tag)
        else:
            f = f[k:] + f[:k]
            faces += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
            tags += [tag, tag]
            flat += 1
    for _ in range(8):
        edge = {}
        for i, f in enumerate(faces):
            for a, b in zip(f, f[1:] + f[:1]):
                edge[a, b] = i
        done, gone, new = set(), set(), []
        for i, f in enumerate(faces):
            if len(f) != 3 or i in done or size(f) >= area:
                continue
            k = max(range(3), key=lambda k: (V[f[(k + 1) % 3]] - V[f[k]]).length)
            a, c, b = f[k], f[(k + 1) % 3], f[(k + 2) % 3]      # the long edge a-c, and b on it
            j = edge.get((c, a))
            if j is None:                                       # an open edge: the triangle just goes
                gone.add(i)
                done.add(i)
                flat += 1
                continue
            if j in done:
                continue
            g = faces[j]
            m = g.index(c)
            g = g[m:] + g[:m]                                   # c, a, rest...
            rest = g[2:]
            ring = [a] + list(rest) + [c]                       # fan from b
            new += [((b, u, v), tags[j]) for u, v in zip(ring, ring[1:])]
            gone |= {i, j}
            done |= {i, j}
            flat += 1
        if not gone:
            break
        faces, tags = ([x for i, x in enumerate(y) if i not in gone] for y in (faces, tags))
        faces, tags = faces + [f for f, _ in new], tags + [x for _, x in new]
    used = sorted({v for f in faces for v in f})
    ix = {v: k for k, v in enumerate(used)}
    dropped = len(V) - len(used)
    part.verts = [V[v] for v in used]
    part.faces = [tuple(ix[v] for v in f) for f in faces]
    part.tags = tags
    return dropped, flat


# ------------------------------------------------------------------------------------- offset shells

def distance_grid(tree, lo, hi, h, reach, coarse=4 * MM):
    """Unsigned distance to `tree`'s surface at the nodes of a grid from `lo` to `hi` (step `h`). Exact only where it is
    under `reach`: a coarse pass finds those nodes (a node's distance differs from its coarse neighbour's by at most the
    coarse cell's half diagonal), and the rest get 1 m. Returns (D, axes), D[i, j, k] at (axes[0][i], axes[1][j],
    axes[2][k])."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)

    def dist(P):
        out = np.empty(len(P))
        for i, p in enumerate(P):
            out[i] = tree.find_nearest(Vector(p))[3]
        return out
    nc = np.ceil((hi - lo) / coarse).astype(int) + 1
    ac = [lo[a] + np.arange(nc[a]) * coarse for a in range(3)]
    dc = dist(np.stack(np.meshgrid(*ac, indexing="ij"), -1).reshape(-1, 3)).reshape(nc)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    axes = [lo[a] + np.arange(n[a]) * h for a in range(3)]
    near = [np.clip(np.round((axes[a] - lo[a]) / coarse).astype(int), 0, nc[a] - 1) for a in range(3)]
    need = dc[np.ix_(*near)] < reach + 0.5 * math.sqrt(3) * coarse + h
    D = np.full(tuple(n), 1.0, np.float32)
    idx = np.argwhere(need)
    D[need] = dist(lo + idx * h)
    return D, axes



def smooth_loop(Q, harmonics):
    """A closed loop of points low-passed: each coordinate fitted by a Fourier series of `harmonics` in the loop's arc
    length and read back at each point's own. A planar loop stays in its plane. For an edge laid on an offset of a
    faceted body, whose flats show as a polygon however fine the edge's steps."""
    Q = np.asarray(Q, float)
    closed = np.vstack([Q, Q[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))]
    u = 2 * math.pi * s[:-1] / s[-1]
    B = np.stack([np.ones_like(u)] + [f(k * u) for k in range(1, harmonics + 1) for f in (np.cos, np.sin)], 1)
    return B @ np.linalg.lstsq(B, Q, rcond=None)[0]

def _sheet_table():
    """For each of a cell's 256 inside/outside corner patterns, the sheet each of its 12 edges belongs to (-1: not
    crossed). Crossings on a cube face pair up round the face's inside corners, so a face with two diagonal inside
    corners keeps them apart; both cells that share the face pair them alike, and every sheet closes on its own.
    Corner (dx, dy, dz) is bit dx + 2 dy + 4 dz; edge ax*4 + b1 + 2 b2 runs along axis ax at bits (b1, b2) of the
    other two axes, in order."""
    def corner(ax, b1, b2, v):
        c = [0, 0, 0]
        o1, o2 = [a for a in range(3) if a != ax]
        c[ax], c[o1], c[o2] = v, b1, b2
        return c[0] + 2 * c[1] + 4 * c[2]
    edges = [(corner(ax, b1, b2, 0), corner(ax, b1, b2, 1)) for ax in range(3) for b1, b2 in
             ((0, 0), (1, 0), (0, 1), (1, 1))]
    faces = []
    for a in range(3):
        for v in (0, 1):
            on = [k for k, (c0, c1) in enumerate(edges) if (c0 >> a) & 1 == v and (c1 >> a) & 1 == v]
            faces.append(on)
    table = np.full((256, 12), -1, np.int8)
    for cfg in range(256):
        ins = [(cfg >> c) & 1 for c in range(8)]
        crossed = [ins[c0] != ins[c1] for c0, c1 in edges]
        root = list(range(12))

        def find(i):
            while root[i] != i:
                i = root[i]
            return i
        for on in faces:
            x = [k for k in on if crossed[k]]
            if len(x) == 2:
                root[find(x[0])] = find(x[1])
            elif len(x) == 4:
                for c in {c for k in on for c in edges[k]}:
                    if ins[c]:
                        mine = [k for k in on if c in edges[k]]
                        root[find(mine[0])] = find(mine[1])
        ids = {}
        for k in range(12):
            if crossed[k]:
                table[cfg, k] = ids.setdefault(find(k), len(ids))
    return table


SHEETS = _sheet_table()


def surface_nets(F, lo, h):
    """Quads on the zero set of a field sampled at grid nodes (F < 0 inside), facing out: in each cell the surface
    crosses, one vertex per sheet through it (at the mean of that sheet's edge crossings), and one quad round each
    crossed grid edge. The mesh is closed, manifold and never crosses itself, wherever the field's shapes meet (a
    glove's fingers joining at their webs, where one vertex per cell pinched two sheets together). Returns (verts as an
    (n, 3) array, quads as an (m, 4) array)."""
    F = np.asarray(F, np.float32)
    lo = np.asarray(lo, float)
    nx, ny, nz = F.shape
    inside = F < 0
    cy, cz = ny - 1, nz - 1
    cfg = np.zeros((nx - 1, cy, cz), np.int32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                cfg |= inside[dx:nx - 1 + dx, dy:ny - 1 + dy, dz:nz - 1 + dz].astype(np.int32) << (dx + 2 * dy + 4 * dz)
    cfg = cfg.ravel()
    acc = np.zeros((len(cfg) * 4, 3))
    cnt = np.zeros(len(cfg) * 4, np.int32)
    quads = []
    for ax in range(3):
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[ax], sl1[ax] = slice(0, -1), slice(1, None)
        cross = inside[tuple(sl0)] != inside[tuple(sl1)]
        e = np.argwhere(cross)
        f0, f1 = F[tuple(sl0)][cross], F[tuple(sl1)][cross]
        p = lo + e * h
        p[:, ax] += f0 / (f0 - f1) * h
        o1, o2 = [a for a in range(3) if a != ax]
        # the four cells round the edge, in the order whose normal is +ax
        ring = [(-1, -1), (0, -1), (0, 0), (-1, 0)] if (o1, o2) != (0, 2) else [(-1, -1), (-1, 0), (0, 0), (0, -1)]
        keys = []
        ok = np.ones(len(e), bool)
        for d1, d2 in ring:
            c = e.copy()
            c[:, o1] += d1
            c[:, o2] += d2
            good = (c[:, o1] >= 0) & (c[:, o1] < F.shape[o1] - 1) & (c[:, o2] >= 0) & (c[:, o2] < F.shape[o2] - 1)
            ci = (np.clip(c[:, 0], 0, nx - 2) * cy + np.clip(c[:, 1], 0, cy - 1)) * cz + np.clip(c[:, 2], 0, cz - 1)
            local = ax * 4 + (-d1) + 2 * (-d2)
            key = ci * 4 + np.maximum(SHEETS[cfg[ci], local], 0)
            np.add.at(acc, key[good], p[good])
            np.add.at(cnt, key[good], 1)
            ok &= good
            keys.append(key)
        q = np.stack(keys, 1)[ok]
        out = inside[tuple(sl0)][cross][ok]              # inside below the edge: the outside is toward +ax
        q[~out] = q[~out][:, ::-1]
        quads.append(q)
    used = np.flatnonzero(cnt)
    vid = np.full(len(cnt), -1, np.int64)
    vid[used] = np.arange(len(used))
    verts = acc[used] / cnt[used, None]
    return verts, vid[np.concatenate(quads)]


def mesh_components(faces, n_verts):
    """Component id per face (faces sharing a vertex are joined)."""
    root = np.arange(n_verts)

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for f in faces:
        r0 = find(f[0])
        for v in f[1:]:
            r = find(v)
            if r != r0:
                root[r] = r0
    return np.array([find(f[0]) for f in faces])


# ------------------------------------------------------------------------------------- surfaces

def world_mesh(obj, triangles=False):
    """World vertices and faces of a mesh object: polygons, or the exporter's loop triangles."""
    m = obj.matrix_world
    me = obj.data
    if triangles:
        me.calc_loop_triangles()
        return [m @ v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles]
    return [m @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]


def any_tris(faces):
    """Every fan of every face (both diagonals of a quad), and the face each comes from."""
    out, owner = [], []
    for fi, f in enumerate(faces):
        n = len(f)
        fan = [tuple(f)] if n == 3 else [(f[s], f[(s + k) % n], f[(s + k + 1) % n])
                                         for s in range(n) for k in range(1, n - 1)]
        out += fan
        owner += [fi] * len(fan)
    return out, owner


def tree(verts, faces):
    """A plain BVH over the faces (Blender's own split of quads)."""
    return BVHTree.FromPolygons(verts, faces, all_triangles=False)


def tree_any(verts, faces):
    """(BVH over every fan triangulation, owner face per BVH triangle). Place and check against this."""
    tris, owner = any_tris(faces)
    return BVHTree.FromPolygons(verts, tris, all_triangles=True), owner


def top_of(trees, p, n, above=0.02, below=0.02, default=0.0):
    """Height along n of the highest surface under p, relative to p: a ray from `above` over p down to
    `below` under it, against each tree. `default` when nothing is hit."""
    best = None
    for t in trees:
        hit, _, _, dist = t.ray_cast(p + n * above, -n, above + below)
        if hit is not None:
            h = above - dist
            best = h if best is None else max(best, h)
    return best if best is not None else default


def from_outside(t, a, d, maxd=0.45):
    """First surface met coming in from outside along d toward a, and its normal turned to face out."""
    loc, nrm, _, _ = t.ray_cast(a + d * maxd, -d, maxd)
    if loc is None:
        return None, None
    return loc, (nrm if nrm.dot(d) > 0 else -nrm)


def body_region_codes(obj, code=185):
    """Per vertex, the body's region code: the green of its colour attribute 0 as 0-255 (the `Thighs` region is 185). Read both
    as stored and as sRGB-encoded, whichever finds more vertices within 2 of `code` (Sock Hop, 2026-11-25)."""
    col = obj.data.color_attributes[0]
    g = np.zeros(len(obj.data.vertices))
    if col.domain == "POINT":
        for i, d in enumerate(col.data):
            g[i] = d.color[1]
    else:
        for li, lo in enumerate(obj.data.loops):
            g[lo.vertex_index] = col.data[li].color[1]
    reads = [np.round(g * 255), np.round(np.where(g <= .0031308, 12.92 * g, 1.055 * np.maximum(g, 1e-9) ** (1 / 2.4) - .055) * 255)]
    return max(reads, key=lambda c: (np.abs(c - code) <= 2).sum())


# ------------------------------------------------------------------------------------- skin pieces

def smoothstep_array(e0, e1, x):
    """smoothstep on arrays (`smoothstep` takes scalars); e0 > e1 runs it downhill."""
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def rigid_blend(P0, W, left, right, z0, z1):
    """Weights for a skin piece inside a rigid item: `left` where x > 0 and `right` elsewhere (rows over the body's vertex
    groups) up to z0, blending smoothly into W, the body's own, by z1, so the piece's top edge moves as the body beside it.
    P0: the piece's places before any reshaping (n, 3); W (n, groups). The Sock Hop leg piece, inside a heel weighted as
    the shoe is: knee 80% and ankle 20% to z 0.25, the body's own by 0.40 (the user on 1.0.0.1: "Lower leg looks great")."""
    L = (P0[:, 0] > 0)[:, None]
    rigid = L * left + (1 - L) * right
    t = smoothstep_array(z0, z1, P0[:, 2])[:, None]
    return (1 - t) * rigid + t * W


def skin_piece(body, name, regions, bind, reshape=None, weights=None, collection=None, codes=None, tol=2, alpha=0.75):
    """A skin piece: bare body an item draws in place of a masked region (the lower leg above a heel, a thigh under a
    skirt), from the body's own triangles, so it keeps the body's UVs per corner and is drawn on its material.

    - body: the body object (HUM_F_NKD_Body_A_Mesh); `name` replaces any object of that name, linked to the scene's
      collection or to `collection` (made and linked when missing).
    - regions: the hide codes whose triangles it takes (`body_region_codes`, or pass them as `codes`), each within `tol`:
      feet 150, shins 36, knees 15, thighs 185 on HUM_F. A face with any corner outside them is left out.
    - It is Phong-tessellated once on the body's stored normals (each inner edge halved, the midpoint moved `alpha` of
      the way to the average of its ends' tangent planes), so the reshaped curve stays round. The outer edges stay
      whole: a midpoint on an edge the neighbouring region doesn't have opens a gap once the joint bends, since its
      skinned place isn't the middle of its ends' when their weights differ.
    - reshape(P) -> P', world places (n, 3) in and out, or None to keep them; the normals are the body's stored ones
      turned as the reshaping turned the surface, so they are unchanged where it moved nothing.
    - weights(P0, W) -> the weights (n, groups) over the body's vertex groups, from the places before reshaping and the
      body's own normalised weights W (default: W; `rigid_blend` is the heel's). bind(obj, weights) writes them, parents
      the piece to the rig and adds its Armature modifier (the script's own, as for its garments).
    - COLOR_0 black: no region code, so no mask slot hides it.

    Returns (object, P0, P1, info): the places before and after reshaping, and info with the counts (vertices,
    triangles, `rounded` midpoints) and the join: `join` per loop of the outer edge (its places, z range, how far the
    reshaping moved it in mm, how far its weights are from the body's own and its normals from the body's stored ones,
    in degrees), `join_verts` the piece's vertices on it. Where the join moved 0 with the body's weights and normals,
    it meets the body's next region in every pose. Proven on the Sock Hop leg piece (shins and knees under the heels,
    1.0.0.1-1.0.0.36): its join stayed within 0.002 mm of the thighs over the run, sprint and idle, measured on the
    built GR2."""
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    codes = body_region_codes(body) if codes is None else codes
    scene = bpy.context.scene
    o = body.copy()
    o.data = body.data.copy()
    o.name = o.data.name = name
    o.modifiers.clear()
    if collection is None:
        scene.collection.objects.link(o)
    else:
        coll = bpy.data.collections.get(collection) or bpy.data.collections.new(collection)
        if coll.name not in scene.collection.children:
            scene.collection.children.link(coll)
        coll.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    keep = {i for i in range(len(body.data.vertices)) if any(abs(codes[i] - c) <= tol for c in regions)}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.color_attributes.remove(o.data.color_attributes[0])
    # Phong-tessellate once with the body's stored normals; the outer edges are not split, so that the next region's
    # edge and this one still meet when the joint bends
    me = o.data
    key = {}
    for p in body.data.polygons:
        for li in p.loop_indices:
            vi = body.data.loops[li].vertex_index
            key.setdefault(tuple(np.round(tuple(body.data.vertices[vi].co), 5)), []).append(np.array(body.data.corner_normals[li].vector))
    N = {k: sum(v) / np.linalg.norm(sum(v)) for k, v in key.items()}
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.verts.layers.float_vector.new("stored")
    for v in bm.verts:
        v[lay] = Vector(N[tuple(np.round(tuple(v.co), 5))])
    pos_border = {}
    for e in bm.edges:
        ek = frozenset(tuple(np.round(tuple(v.co), 5)) for v in e.verts)
        pos_border[ek] = pos_border.get(ek, 0) + len(e.link_faces)
    before = len(bm.verts)
    old_co = {v.index: tuple(v.co) for v in bm.verts}
    inner = [e for e in bm.edges if pos_border[frozenset(tuple(np.round(tuple(v.co), 5)) for v in e.verts)] > 1]
    bmesh.ops.subdivide_edges(bm, edges=inner, cuts=1, use_grid_fill=True)
    bm.verts.ensure_lookup_table()
    moved = 0
    for v in bm.verts:
        if v.index < before and v.index in old_co and tuple(v.co) == old_co[v.index]:
            continue
        # a new midpoint: its two original ends are the collinear neighbours it halves
        p = np.array(v.co)
        best = None
        for e in v.link_edges:
            q = np.array(e.other_vert(v).co)
            m = 2 * p - q
            for f in v.link_edges:
                w = np.array(f.other_vert(v).co)
                if np.linalg.norm(w - m) < 1e-7:
                    best = (q, w)
        if best is None:
            continue
        ka, kb = (tuple(np.round(x, 5)) for x in best)
        if pos_border.get(frozenset((ka, kb)), 2) < 2 or ka not in N or kb not in N:
            continue                                             # an outer edge, or not an original edge
        pa = p - np.dot(p - best[0], N[ka]) * N[ka]
        pb_ = p - np.dot(p - best[1], N[kb]) * N[kb]
        v.co = Vector(p + alpha * ((pa + pb_) / 2 - p))
        moved += 1
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    MW = np.array(body.matrix_world)
    P0 = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
    P1 = P0.copy() if reshape is None else reshape(P0)
    me.vertices.foreach_set("co", P1.astype(np.float32).ravel())
    o.matrix_world.identity()
    W = np.zeros((len(P0), len(body.vertex_groups)))             # the groups came with the copy
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    o.vertex_groups.clear()
    Wp = W if weights is None else weights(P0, W)
    bind(o, Wp)
    # normals: the body's stored ones, turned as the reshaping turned the surface; unchanged where it moved nothing
    me.calc_loop_triangles()
    T_ = np.array([t_.vertices[:] for t_ in me.loop_triangles])
    ids = {}
    weld = np.array([ids.setdefault(tuple(np.round(p, 5)), len(ids)) for p in P0])

    def surface(P):
        n = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]])
        acc = np.zeros((len(ids), 3))
        for j in range(3):
            np.add.at(acc, weld[T_[:, j]], n)
        return (acc / np.linalg.norm(acc, axis=1, keepdims=True))[weld]
    stored = np.array([tuple(d.vector) for d in me.attributes["stored"].data]) @ MW[:3, :3].T
    stored /= np.linalg.norm(stored, axis=1, keepdims=True)
    nor = stored + surface(P1) - surface(P0)
    nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    me.attributes.remove(me.attributes["stored"])
    me.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in nor])
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")   # black: no region code, so no mask slot hides it
    ca.data.foreach_set("color", np.tile((0, 0, 0, 1), len(me.loops)).astype(np.float32))
    me.color_attributes.active_color = ca
    # the join: edges with one triangle by place (a UV seam's two copies count together), in loops
    count = {}
    for t_ in T_:
        for a, b in ((t_[0], t_[1]), (t_[1], t_[2]), (t_[2], t_[0])):
            k = (min(weld[a], weld[b]), max(weld[a], weld[b]))
            count[k] = count.get(k, 0) + 1
    root = list(range(len(ids)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    edge_ids = set()
    for (a, b), c in count.items():
        if c == 1:
            root[find(a)] = find(b)
            edge_ids |= {a, b}
    loops = {}
    for i in edge_ids:
        loops.setdefault(find(i), set()).add(i)
    join, join_verts = [], []
    turned = np.degrees(np.arccos(np.clip((nor * stored).sum(1), -1, 1)))
    for ring in sorted(loops.values(), key=lambda r: -float(np.mean([P0[weld == i][0, 2] for i in r]))):
        vi = np.flatnonzero(np.isin(weld, list(ring)))
        join_verts += vi.tolist()
        join.append(dict(places=len(ring), z=(round(float(P0[vi, 2].min()), 4), round(float(P0[vi, 2].max()), 4)),
                         moved_mm=round(float(np.linalg.norm(P1[vi] - P0[vi], axis=1).max()) / MM, 4),
                         weights_off=round(float(np.abs(Wp[vi] - W[vi]).max()), 6),
                         normals_deg=round(float(turned[vi].max()), 4)))
    info = dict(vertices=len(me.vertices), triangles=len(me.loop_triangles), rounded=moved, join=join,
                join_verts=sorted(join_verts))
    return o, P0, P1, info


def skin_lip(piece, body, hidden, bind, name, inset=1.5 * MM, collection=None, tol=2.5, on=0.05 * MM):
    """A lip folded under the body's next region from a skin piece's open edge, so that a body drawn on the same piece
    whose edge sits a little off (a skin twin: Tiefling Female's knee edge is 0.2-1.3 mm off Body Type 1's, Pop Princess
    2026-12-03) shows skin through the gap instead of a hairline. On the body it was cut from, the lip lies under that
    region and never shows.

    - piece: the skin piece (`skin_piece`); its open edges that lie on the visible body (within `on`) get the lip.
    - hidden: the hide codes the item masks (feet 150.5, shins 36, knees 15, thighs 185); the visible body is the rest.
    - The lip is the visible body's own first ring of triangles along that edge: its vertices on the edge stay, the
      others move `inset` in along the body's stored normal. Every vertex keeps its body vertex's weights, UVs (per
      corner) and normal, so it deforms as that vertex does and stays under the ring in every pose. Points placed between
      the body's vertices don't: linear blend skinning moves them off the triangle above them, and a first lip built so
      surfaced through the thigh in the walk (2026-12-03).
    - bind(obj, W) writes the weights (n, len(body.vertex_groups)) as for skin_piece. COLOR_0 black, as the piece's.

    Returns (object, info): info has the edge places, vertices and triangles, the ring's height (mm), and `inner`, the
    lip's vertex indices that were moved in, with `under`, their body vertex indices."""
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    bw = body.matrix_world
    bme = body.data
    bme.calc_loop_triangles()
    BV = np.array([tuple(bw @ v.co) for v in bme.vertices])
    codes = body_region_codes(body)
    groups = [g.name for g in body.vertex_groups]
    BW = np.zeros((len(BV), len(groups)))
    for v in bme.vertices:
        for g in v.groups:
            BW[v.index, g.group] = g.weight
    BW /= np.maximum(BW.sum(1, keepdims=True), 1e-9)
    rot = np.array(bw.to_3x3())
    bids = {}
    bweld = np.array([bids.setdefault(tuple(np.round(p, 5)), len(bids)) for p in BV])
    stored = np.zeros((len(bids), 3))
    for li, lo in enumerate(bme.loops):
        stored[bweld[lo.vertex_index]] += rot @ np.array(bme.corner_normals[li].vector)
    stored /= np.linalg.norm(stored, axis=1, keepdims=True)
    vis = [t for t in bme.loop_triangles if not any(all(abs(codes[i] - c) <= tol for i in t.vertices) for c in hidden)]
    # the piece's open edge on the visible body, as welded places
    pme = piece.data
    pme.calc_loop_triangles()
    P = np.array([tuple(piece.matrix_world @ v.co) for v in pme.vertices])
    pids = {}
    pweld = np.array([pids.setdefault(tuple(np.round(p, 5)), len(pids)) for p in P])
    count = {}
    for t in pme.loop_triangles:
        a, b, c = (int(pweld[i]) for i in t.vertices)
        for e in ((a, b), (b, c), (c, a)):
            k = (min(e), max(e))
            count[k] = count.get(k, 0) + 1
    open_places = {k for e, c in count.items() if c == 1 for k in e}
    place_of = {w: tuple(np.round(P[i], 5)) for i, w in enumerate(pweld)}
    edge = {place_of[w] for w in open_places} & set(bids)          # on a body vertex: the edge the piece shares
    ring = [t for t in vis if any(tuple(np.round(BV[i], 5)) in edge for i in t.vertices)]
    if not ring:
        raise RuntimeError(f"{piece.name}: no open edge of it lies on the visible body")
    uv = bme.uv_layers.active.data
    verts, W, N, under, inner, faces, uvs, key = [], [], [], [], [], [], [], {}
    for t in ring:
        f = []
        for i, li in zip(t.vertices, t.loops):
            k = (int(bweld[i]), tuple(np.round(uv[li].uv, 5)))
            if k not in key:
                on_edge = tuple(np.round(BV[i], 5)) in edge
                key[k] = len(verts)
                verts.append(BV[i] if on_edge else BV[i] - stored[bweld[i]] * inset)
                W.append(BW[i]), N.append(stored[bweld[i]]), under.append(i)
                if not on_edge:
                    inner.append(len(verts) - 1)
            f.append(key[k])
            uvs.append(tuple(uv[li].uv))
        faces.append(tuple(f))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    if collection is None:
        bpy.context.scene.collection.objects.link(o)
    else:
        bpy.data.collections[collection].objects.link(o)
    layer = me.uv_layers.new(name="UVMap")
    for poly, corners in zip(me.polygons, [uvs[3 * j:3 * j + 3] for j in range(len(faces))]):
        for li, c in zip(poly.loop_indices, corners):
            layer.data[li].uv = c
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.tile((0, 0, 0, 1), len(me.loops)).astype(np.float32))
    me.color_attributes.active_color = ca
    me.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in N])
    bind(o, np.array(W))
    height = [float(np.max([abs(BV[i] - BV[j]) @ np.array([0, 0, 1]) for i in t.vertices for j in t.vertices])) for t in ring]
    info = dict(edge_places=len(edge), vertices=len(verts), triangles=len(faces),
                ring_height_mm=[round(min(height) / MM, 1), round(max(height) / MM, 1)], inner=inner,
                under=[under[i] for i in inner])
    return o, info


def conv_sep(a, k0, k1):
    """Separable convolution: kernel k0 along axis 0, k1 along axis 1 (odd lengths, zero padding)."""
    p0, p1 = len(k0) // 2, len(k1) // 2
    ap = np.pad(a, ((p0, p0), (0, 0)))
    b = sum(k0[i] * ap[i:i + a.shape[0]] for i in range(len(k0)))
    bp = np.pad(b, ((0, 0), (p1, p1)))
    return sum(k1[j] * bp[:, j:j + a.shape[1]] for j in range(len(k1)))


def blur_masked(vals, mask, sig):
    """Gaussian blur (sig cells) of the masked cells only, normalised by the mask's own blur; 0 off the mask."""
    r = int(3 * sig) + 1
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
    m = np.asarray(mask, float)
    return np.where(m > 0, conv_sep(vals * m, g, g) / np.maximum(conv_sep(m, g, g), 1e-9), 0.0)


def local_quadratic(vals, mask, sig):
    """Value at each cell of a quadratic fitted by weighted least squares to the masked cells round it (Gaussian
    weights, sig cells): a smoother that keeps slopes and curvature, also at the mask's edge (Savitzky-Golay in 2D).
    A blur rides over a curve and up a slope at the region's edge (close-fitting.md section 1). From the Aerobics
    leotard's belly fit; the Sock Hop bloomers' front uses it on a grid of rays (2026-11-25)."""
    mask = np.asarray(mask, float)
    r = int(3 * sig) + 1
    d = np.arange(-r, r + 1) / sig
    g = np.exp(-0.5 * d * d)
    pw = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2)]          # du^p dv^q, u along axis 0
    mom = {}
    for p_ in range(5):
        for q_ in range(5 - p_):
            mom[(p_, q_)] = conv_sep(mask, g * (-d) ** p_, g * (-d) ** q_)
    rhs = np.stack([conv_sep(vals * mask, g * (-d) ** p_, g * (-d) ** q_) for p_, q_ in pw], -1)
    A = np.stack([np.stack([mom[(p_ + s_, q_ + t_)] for s_, t_ in pw], -1) for p_, q_ in pw], -2)
    A = A + np.eye(6) * 1e-9
    ok = mask > 0
    out = np.zeros(vals.shape)
    out[ok] = np.linalg.solve(A[ok], rhs[ok][..., None])[..., 0, 0]
    return out


class BodySections:
    """Horizontal sections of a body (or garment) mesh, from its edges crossing z. Use them for rings
    round the torso or a leg: a ring point is a ray from the section's axis, out to the section's hull
    (taut cloth) or to the section itself (fitted cloth), then offset."""

    def __init__(self, obj):
        V = np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
        E = np.array([e.vertices[:] for e in obj.data.edges])
        self.a, self.b = V[E[:, 0]], V[E[:, 1]]

    def section(self, z, xlim=None):
        """Points where edges cross height z (N x 3), optionally only |x| < xlim (the torso without arms)."""
        m = (self.a[:, 2] - z) * (self.b[:, 2] - z) < 0
        a, b = self.a[m], self.b[m]
        t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
        p = a + (b - a) * t[:, None]
        return p if xlim is None else p[np.abs(p[:, 0]) < xlim]

    def hull(self, z, xlim=None):
        return hull2d(self.section(z, xlim)[:, :2])

    def axis(self, z, xlim=None, midline=True):
        """Centroid of the convex section at z; on the midline (x = 0) unless midline=False."""
        cx, cy = poly_centroid(self.hull(z, xlim))
        return Vector((0.0 if midline else cx, cy, z))


class NeckField:
    """The largest of the heads' necks, for a choker or collar fitted where the body mesh has stopped (its front ends at
    the neck's base, z 1.518 on HUM_F). Reads a field written by tools/measure_sock_hop_neck.py
    (reference/game/workbench/build-sock-hop-scarf/neck.npz: radius per head, azimuth and height, about each height's
    centre `cy`). Moved here from tools/create_harlequin_choker.py (passed in game) for the Pop Princess choker.

    Azimuth `a` in degrees: 0 the front (+y), 90 the body's left (+x). `rad_at` is the largest neck's radius along its
    convex hull, smoothed and never inside the hull; `band_lines` gives a band's inner face as straight lines leaning
    with the neck (an upright band of one radius stood 12 mm off a smaller throat)."""

    def __init__(self, path, percentile=100.0):
        """percentile < 100 fits a neck smaller than the largest at each azimuth and height: larger necks then come
        through a band laid on it (measure how far, on every head, before choosing one)."""
        nk = np.load(path)
        self.Z, self.AZ, self.CY = nk["Z"], nk["AZ"].astype(float), nk["cy"]
        self.r = nk["r"]
        self.step = float(self.AZ[1] - self.AZ[0])
        env = (np.nanmax(nk["r"], axis=0) if percentile >= 100 else np.nanpercentile(nk["r"], percentile, axis=0)).T.copy()
        for j in range(env.shape[1]):
            col = env[:, j]
            good = ~np.isnan(col)
            env[:, j] = np.interp(np.arange(len(col)), np.flatnonzero(good), col[good], period=len(col))
        rad = np.radians(self.AZ)
        hull = np.zeros_like(env)
        for j in range(env.shape[1]):
            poly = hull2d([(r * math.sin(a), r * math.cos(a)) for r, a in zip(env[:, j], rad)])
            hull[:, j] = [ray_poly((0.0, 0.0), (math.sin(a), math.cos(a)), poly) for a in rad]
        f = hull.copy()
        for _ in range(16):
            g = f.copy()
            for _ in range(2):
                g = (np.roll(g, 1, 0) + g + np.roll(g, -1, 0)) / 3
            h = g.copy()
            h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
            f = np.maximum(h, hull)
        self.RF = f

    def covers(self, z0, z1):
        return self.Z[0] <= z0 and self.Z[-1] >= z1

    def rad_at(self, z, a_deg):
        Z, RF = self.Z, self.RF
        fa = (a_deg % 360.0) / self.step
        ia = int(math.floor(fa))
        ta = fa - ia
        fz = min(max((z - Z[0]) / (Z[1] - Z[0]), 0.0), len(Z) - 1.001)
        iz = int(math.floor(fz))
        tz = fz - iz
        a0, a1 = ia % len(self.AZ), (ia + 1) % len(self.AZ)
        return float((RF[a0, iz] * (1 - ta) + RF[a1, iz] * ta) * (1 - tz)
                     + (RF[a0, iz + 1] * (1 - ta) + RF[a1, iz + 1] * ta) * tz)

    def cy_at(self, z):
        return float(np.interp(z, self.Z, self.CY))

    def band_lines(self, z_mid, height, gap, n, rounds=3):
        """A band's inner face at n azimuths: (radius at the lower edge, at the upper edge), each a straight line from
        edge to edge that is `gap` off the largest neck at every height between; rounded a little round the band, never
        inside the neck. Radii are about the neck's own centre at each height (cy_at)."""
        z0, z1 = z_mid - height / 2, z_mid + height / 2
        out = []
        for i in range(n):
            a = 360.0 * i / n
            r0, r1 = self.rad_at(z0, a) + gap, self.rad_at(z1, a) + gap
            short = max(self.rad_at(z, a) + gap - (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) for z in np.linspace(z0, z1, 9))
            out.append((r0 + max(short, 0.0), r1 + max(short, 0.0)))
        lines = np.array(out)
        for _ in range(rounds):
            lines = np.maximum(lines, (np.roll(lines, 1, 0) + lines + np.roll(lines, -1, 0)) / 3)
        return lines

    def point(self, z, a_deg, rho):
        a = math.radians(a_deg)
        return Vector((rho * math.sin(a), self.cy_at(z) + rho * math.cos(a), z))

    def clearance(self, p):
        """How far a point stands outside the largest neck (negative: inside), at its own height and azimuth."""
        cy = self.cy_at(p.z)
        a = math.degrees(math.atan2(p.x, p.y - cy))
        return math.hypot(p.x, p.y - cy) - self.rad_at(p.z, a)


def pdir(psi):
    """Horizontal direction round a vertical axis: psi 0 back (-y), 90 degrees left (+x), 180 front (+y)."""
    return Vector((math.sin(psi), -math.cos(psi), 0.0))


# ------------------------------------------------------------------------------------- rigid parts

def bent_frame(c0, t0, n0, rc, up=None):
    """A rigid piece's own frame, bent round an axis as the strap under it curves (a buckle on a belt or a boot shaft):
    u is arc length along t0, w runs along n0 x t0 (turned toward `up` when given), h is the height out from the surface
    at c0. t0 and n0 are unit and square to each other. rc is the bend's radius, its centre inward on -n0 (bend_radius:
    the circle through the strap's face at three points). Returns (place(u, w, h) -> point, out(u) -> outward direction
    at u, w0). Moved from tools/create_mosh_pit_belt.py (2026-11-28) for the Mosh Pit boot buckles."""
    w0 = n0.cross(t0).normalized()
    if up is not None and w0.dot(up) < 0:
        w0 = -w0
    axis = c0 - n0 * rc

    def out(u):
        f = u / rc
        return t0 * math.sin(f) + n0 * math.cos(f)

    def place(u, w, h):
        return axis + w0 * w + out(u) * (rc + h)
    return place, out, w0


def bend_radius(flat_pts):
    """The radius of the circle through three points given as (along, out) in a plane (the strap's face at -s, 0, +s),
    its centre inward: clamped to 0.08-1.0 m (flatter reads as flat)."""
    (x1, y1), (x2, y2), (x3, y3) = flat_pts
    den = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(den) < 1e-12:
        return 1.0
    uy = ((x1 * x1 + y1 * y1) * (x3 - x2) + (x2 * x2 + y2 * y2) * (x1 - x3) + (x3 * x3 + y3 * y3) * (x2 - x1)) / den
    return min(max(-uy, 0.08), 1.0)


def buckle_frame(place, hu, hv, bar, depth, corner, chamfer, back, step=3 * MM, corner_steps=5):
    """A rounded-rectangle buckle frame of bars, in a rigid frame from bent_frame: outer half sizes hu (along u) and hv
    (along w), bars `bar` wide and `depth` deep with `chamfer` on their section's corners, the outer corners `corner`
    round, its back face at height `back`. Sections every `step` along the straight runs and `corner_steps` round each
    corner (end sections included). Returns (verts, faces), the faces oriented outward. Moved from
    tools/create_mosh_pit_belt.py (2026-11-28); a prong is the caller's (it rests on whatever the strap does there)."""
    hx, hy = hu - bar / 2, hv - bar / 2
    rcc = corner - bar / 2
    # The bars' inner edges run round each corner at rcc - bar / 2: at or under zero they fold into themselves (corners 4 mm
    # round on 4.5 mm rims made 108 crossings on the Mosh Pit forearm buckle).
    assert corner > bar, f"buckle_frame: the corners ({corner / MM:.1f} mm) must be rounder than the rims are wide ({bar / MM:.1f})"

    def section(u, w, mu, mw):
        w2, ch = bar / 2, chamfer
        pts = ((-w2 + ch, 0.0), (w2 - ch, 0.0), (w2, ch), (w2, depth - ch), (w2 - ch, depth), (-w2 + ch, depth),
               (-w2, depth - ch), (-w2, ch))
        return [place(u + mu * a_, w + mw * a_, back + b_) for a_, b_ in pts], place(u, w, back + depth / 2)
    path = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(corner_steps):
            ang = math.radians(a0 + 90 * k / (corner_steps - 1))
            path.append((cx * (hx - rcc) + rcc * math.cos(ang), cy * (hy - rcc) + rcc * math.sin(ang), math.cos(ang),
                         math.sin(ang)))
        p0 = (cx * (hx - rcc) + rcc * math.cos(ang), cy * (hy - rcc) + rcc * math.sin(ang))
        p1 = (-p0[0], p0[1]) if a0 in (0, 180) else (p0[0], -p0[1])
        nstep = max(1, int(round(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / step)))
        for j in range(1, nstep):
            t = j / nstep
            path.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, math.cos(ang), math.sin(ang)))
    secs = [section(*p) for p in path]
    V, F = [], []
    m = len(secs[0][0])
    for pts, _ in secs:
        V += pts
    for s in range(len(secs)):
        s1 = (s + 1) % len(secs)
        cen = (secs[s][1] + secs[s1][1]) / 2
        for k in range(m):
            k1 = (k + 1) % m
            q = [s * m + k, s * m + k1, s1 * m + k1, s1 * m + k]
            F.append(orient(V, q, sum((V[i] for i in q), Vector()) / 4 - cen))
    return V, F


def _frame(axis):
    axis = axis.normalized()
    e1 = Vector((0, 0, 1)) - axis * axis.z
    e1 = (e1 if e1.length > 1e-6 else Vector((1, 0, 0)) - axis * axis.x).normalized()
    return axis, e1, axis.cross(e1)


def lathe(c, axis, rings, sides):
    """A solid of revolution: rings (radius, height along axis) around c, closed by an apex when the last
    radius is 0. Posts, rivet heads, hooks. Returns (verts, faces)."""
    axis, e1, e2 = _frame(axis)
    vs, fs = [], []
    for r, h in rings[:-1]:
        for k in range(sides):
            a = math.tau * k / sides
            vs.append(c + (e1 * math.cos(a) + e2 * math.sin(a)) * r + axis * h)
    vs.append(c + axis * rings[-1][1])
    nr = len(rings) - 1
    for i in range(nr - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k1, (i + 1) * sides + k1, (i + 1) * sides + k))
    apex, top = len(vs) - 1, (nr - 1) * sides
    for k in range(sides):
        fs.append((top + k, top + (k + 1) % sides, apex))
    if newell(vs, list(fs[-1])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    return vs, fs


def _settled_axis(trees, c, n0, r, above, below, what="dome"):
    """The mean normal of the surface under an 8-point ring of radius r round c (twice), not one face's normal."""
    axis = n0.normalized()
    for _ in range(2):
        axis, e1, e2 = _frame(axis)
        ring = []
        for k in range(8):
            a = math.tau * k / 8
            p = c + (e1 * math.cos(a) + e2 * math.sin(a)) * r
            h = top_of(trees, p, axis, above, below, default=None)
            assert h is not None, f"{what} at {tuple(round(x, 3) for x in c)} overhangs its surface"
            ring.append(p + axis * h)
        nrm = sum(((ring[k + 4] - ring[k]).cross(ring[(k + 6) % 8] - ring[k + 2]) for k in range(4)), Vector())
        axis = nrm.normalized() if nrm.dot(n0) > 0 else -nrm.normalized()
    return axis


def badge(trees, c, n0, r, profile, dome_mm=0.0, face_rings=4, sides=48, bend=1.0, lift=LIFT,
          above=0.04, below=0.04, grid=(12, 48), axis=None):
    """A rigid round piece wider than the surface is flat (a badge, a pin, a medallion) on the surfaces under c.

    `dome` stands its rings on a plane over the highest point of its rim, which is right for a button: on a
    7.1 cm badge over a breast the cloth falls 12 mm away under the rim's sides, and the plane through the
    rim lay under the middle (Mosh Pit pins, 2026-11-28). Here the piece's back is a smooth surface fitted to
    the cloth under the whole disc: a quadratic in the disc's plane, its curvature scaled by `bend` (1 follows
    the cloth, 0 is flat), raised until the cloth clears it everywhere by `lift`. A wall rises from the cloth
    (lift over it) at the rim to the first profile ring, so the edge never floats.

    profile: rings (inset mm from the rim, height mm over the back), outside in, the first at inset 0. The face
    inside the last ring domes by `dome_mm` at the centre over `face_rings` rings. Returns (verts, faces, band
    per face: 0 the wall, k the band between profile rings k-1 and k, len(profile) and up the face) plus
    (axis, info): the back's fit and how far the wall rises. `axis` overrides the settled one (the mean normal under
    the rim): with bend 1 and the view direction as axis, the piece's outline seen from there is a true circle."""
    axis = _settled_axis(trees, c, n0, r, above, below, "badge") if axis is None else Vector(axis).normalized()
    axis, e1, e2 = _frame(axis)
    nr, na = grid
    U, W, H = [], [], []
    for i in range(nr + 1):
        rho = r * i / nr
        for k in range(na if i else 1):
            a = math.tau * k / na
            u, w = rho * math.cos(a), rho * math.sin(a)
            h = top_of(trees, c + e1 * u + e2 * w, axis, above, below, default=None)
            assert h is not None, f"badge at {tuple(round(x, 3) for x in c)} overhangs its surface"
            U.append(u), W.append(w), H.append(h)
    U, W, H = np.array(U), np.array(W), np.array(H)

    def basis(u, w):
        return np.stack([np.ones_like(u), u, w, u * u, u * w, w * w], -1)

    coef = np.linalg.lstsq(basis(U, W), H, rcond=None)[0]
    rms = float(np.sqrt(np.mean((basis(U, W) @ coef - H) ** 2)))
    coef[3:] *= bend
    raise_ = float(np.max(H - basis(U, W) @ coef))
    coef[0] += raise_ + lift

    def back(u, w):
        return float(basis(np.array(u), np.array(w)) @ coef)

    vs, walls = [], []
    for k in range(sides):                                   # the wall's foot, on the cloth
        a = math.tau * k / sides
        d = e1 * math.cos(a) + e2 * math.sin(a)
        h = top_of(trees, c + d * r, axis, above, below) + lift
        vs.append(c + d * r + axis * h)
        walls.append(back(r * math.cos(a), r * math.sin(a)) + profile[0][1] * MM - h)
    rings = [(r - ins * MM, hmm * MM) for ins, hmm in profile]
    rho_f, h_f = rings[-1]
    rings += [(rho_f * (1 - j / (face_rings + 1)), h_f + dome_mm * MM * (1 - (1 - j / (face_rings + 1)) ** 2))
              for j in range(1, face_rings + 1)]
    for rho, hh in rings:
        for k in range(sides):
            a = math.tau * k / sides
            u, w = rho * math.cos(a), rho * math.sin(a)
            vs.append(c + e1 * u + e2 * w + axis * (back(u, w) + hh))
    vs.append(c + axis * (back(0.0, 0.0) + h_f + dome_mm * MM))
    fs, band = [], []
    for i in range(len(rings)):
        for k in range(sides):
            k1 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k1, (i + 1) * sides + k1, (i + 1) * sides + k))
            band.append(i)
    apex, top = len(vs) - 1, len(rings) * sides
    for k in range(sides):
        fs.append((top + k, top + (k + 1) % sides, apex))
        band.append(len(rings))
    if newell(vs, list(fs[-1])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    info = dict(back_fit_rms_mm=round(rms * 1000, 2), back_raised_mm=round(raise_ * 1000, 2),
                wall_mm=(round(min(walls) * 1000, 2), round(max(walls) * 1000, 2)),
                cloth_under_rim_mm=(round(float(H[-na:].min()) * 1000, 2), round(float(H[-na:].max()) * 1000, 2)))
    return vs, fs, band, axis, info


def dome(trees, c, n0, r, sides, profile, lift=LIFT, settle_axis=True, above=0.02, below=0.02, handed=1):
    """A rigid domed piece (button, stud, eyelet, rivet) on the surfaces under c.

    The base ring follows the highest surface under each of its points, `lift` above it, so the piece
    neither sinks into the cloth nor floats; the profile rings (radius fraction, height in mm above the
    base's highest point) and an apex sit on top. With settle_axis the axis is the mean normal of the
    surface under an 8-point ring (twice), not one face's normal, so a dome on a curved panel stands
    upright. Pass handed=-1 for the mirrored (right) copy of a left piece fitted to its own surface: its
    ring runs the mirror way, so its face k mirrors the left's face k with reversed winding, as
    uvlib.mirror_uvs expects. Returns (verts, faces, base height above c, axis)."""
    axis = _settled_axis(trees, c, n0, r, above, below) if settle_axis else n0.normalized()
    axis, e1, e2 = _frame(axis)
    e2 = e2 * handed
    vs, hs = [], []
    for k in range(sides):
        a = math.tau * k / sides
        d = e1 * math.cos(a) + e2 * math.sin(a)
        h = top_of(trees, c + d * r, axis, above, below) + lift
        hs.append(h)
        vs.append(c + d * r + axis * h)
    hb = max(hs)
    for frac, hmm in profile[:-1]:
        for k in range(sides):
            a = math.tau * k / sides
            vs.append(c + (e1 * math.cos(a) + e2 * math.sin(a)) * (r * frac) + axis * (hb + hmm * MM))
    vs.append(c + axis * (hb + profile[-1][1] * MM))
    fs = []
    for i in range(len(profile) - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k1, (i + 1) * sides + k1, (i + 1) * sides + k))
    apex, top = len(vs) - 1, (len(profile) - 1) * sides
    for k in range(sides):
        fs.append((top + k, top + (k + 1) % sides, apex))
    if newell(vs, list(fs[-1])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    return vs, fs, hb, axis


def slab(outline, axis, thick, inset=0.3 * MM):
    """A closed flat plate: underside on a convex outline, top `thick` above along axis, top edge bevelled
    by `inset`. Buckle plates, hook plates, tags. Returns (verts, faces)."""
    cen = sum(outline, Vector()) / len(outline)
    n = len(outline)
    vs = (list(outline) + [p + (cen - p).normalized() * inset + axis * thick for p in outline]
          + [cen + axis * thick, cen])
    fs = ([(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
          + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
          + [((k + 1) % n, k, 2 * n + 1) for k in range(n)])
    if newell(vs, list(fs[n])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    return vs, fs


# ------------------------------------------------------------------------------------- straps and cords

def _thick_rows(thick, m):
    """One thickness per point across a strap's section: a number for all, or a sequence of m."""
    if isinstance(thick, (int, float)):
        return [thick] * m
    assert len(thick) == m, f"{len(thick)} thicknesses for {m} points across"
    return list(thick)


def strap_n(sections, thick):
    """A strap lying on a surface. Each section lists (bottom point, normal) from its inner edge to its
    outer edge (3 points across keep a chord over a curved surface from dipping into it). The top shares
    vertices; side walls and end caps have their own, so the edges render hard and a thin strap reads
    flat. No underside: it lies on the surface. Each end cap is a row of quads, one per gap across: a
    single n-gon cap triangulates into zero-area slivers along its straight edges (check_garment FAIL,
    Dorothy garters 2026-11-18). `thick` is one number, or one per point across: thinner at the edge
    rows bevels the strap's edges, so it reads as leather rather than tape (Mosh Pit boot straps,
    2026-11-28). Returns (verts, faces)."""
    n, m = len(sections), len(sections[0])
    th = _thick_rows(thick, m)
    bot = [[p for p, _ in sec] for sec in sections]
    top = [[p + nrm * th[k] for k, (p, nrm) in enumerate(sec)] for sec in sections]
    V, F = [], []

    def face(q, out):
        if newell(V, q).dot(out) < 0:
            q.reverse()
        F.append(tuple(q))
    for s in range(n):
        V += top[s]
    for s in range(n - 1):
        for k in range(m - 1):
            out = sections[s][k][1] + sections[s + 1][k + 1][1]
            face([s * m + k, s * m + k + 1, (s + 1) * m + k + 1, (s + 1) * m + k], out)
    for k, k_in in ((0, 1), (m - 1, m - 2)):
        base = len(V)
        for s in range(n):
            V += [bot[s][k], top[s][k]]
        for s in range(n - 1):
            out = (bot[s][k] - bot[s][k_in]) + (bot[s + 1][k] - bot[s + 1][k_in])
            face([base + 2 * s, base + 2 * s + 1, base + 2 * s + 3, base + 2 * s + 2], out)
    for s, s_in in ((0, 1), (n - 1, n - 2)):
        base = len(V)
        V += bot[s] + top[s]
        out = sum(bot[s], Vector()) - sum(bot[s_in], Vector())
        for k in range(m - 1):
            face([base + k, base + k + 1, base + m + k + 1, base + m + k], out)
    return V, F


def lay_strap(secs, trees, thick, lift=LIFT, step=0.15 * MM, rounds=12):
    """strap_n over surface sections, settled: each station whose faces still cut anything in `trees` is
    lifted by `step` and the strap rebuilt. Returns (verts, faces, largest lift in mm, top sections). A
    large lift means the surface under the strap is rougher than the strap can follow: fix the path."""
    ns, m = len(secs), len(secs[0])
    lifts = [lift] * ns
    n_top, n_wall = (ns - 1) * (m - 1), ns - 1
    for _ in range(rounds):
        lifted = [[(p + nrm * lifts[s], nrm) for p, nrm in sec] for s, sec in enumerate(secs)]
        V, F = strap_n(lifted, thick)
        t, owner = tree_any(V, F)
        bad = {owner[i] for tr in trees for i, _ in t.overlap(tr)}
        if not bad:
            break
        for fi in bad:
            if fi < n_top:
                s = fi // (m - 1)
            elif fi < n_top + 2 * n_wall:
                s = (fi - n_top) % n_wall
            else:
                s = 0 if fi < n_top + 2 * n_wall + (m - 1) else ns - 2
            lifts[s] += step
            lifts[s + 1] += step
    th = _thick_rows(thick, m)
    tops = [[(p + nrm * th[k], nrm) for k, (p, nrm) in enumerate(sec)] for sec in lifted]
    return V, F, round(max(lifts) / MM, 2), tops


def box_strap(path, side, w, t):
    """A free strap with a rectangular section along path [(centre, out normal)], `side` across it.
    Returns (verts, faces), ends capped."""
    V, F = [], []
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for c, nrm in path:
        V += [c + side * (sw * w / 2) + nrm * (sn * t / 2) for sw, sn in corners]
    m = len(path)
    for s in range(m - 1):
        mid = (path[s][0] + path[s + 1][0]) / 2
        for k in range(4):
            q = [4 * s + k, 4 * s + (k + 1) % 4, 4 * (s + 1) + (k + 1) % 4, 4 * (s + 1) + k]
            cen = sum((V[i] for i in q), Vector()) / 4
            if newell(V, q).dot(cen - mid) < 0:
                q.reverse()
            F.append(tuple(q))
    for s, o in ((0, 1), (m - 1, m - 2)):
        q = [4 * s + k for k in range(4)]
        if newell(V, q).dot(path[s][0] - path[o][0]) < 0:
            q.reverse()
        F.append(tuple(q))
    return V, F


def settle_box_strap(base, side, w, t, trees, room=(0.6 * MM, 0.5 * MM), step=0.15 * MM, rounds=40):
    """Lift a free strap (a belt loop) off what it must clear. base: [(point, out normal, offset)], the strap's centre
    at point + normal * offset. Each round builds a box_strap `room` wider and thicker than the strap and lifts by
    `step` both stations of every face that still cuts something in `trees` (an end cap lifts its end's two stations).
    Returns (path [(centre, normal)], lifts done, faces still cutting). Moved from tools/create_y2k_trims.py
    (2026-11-27); build the strap itself (round_strap) on the returned path."""
    offs = [o for _, _, o in base]
    m = len(base)
    for r in range(rounds + 1):
        path = [(p + n * o, n) for (p, n, _), o in zip(base, offs)]
        V, F = box_strap(path, side, w + room[0], t + room[1])
        tr, owner = tree_any(V, F)
        bad = {owner[i] for x in trees for i, _ in tr.overlap(x)}
        if not bad or r == rounds:
            break
        st = set()
        for fi in bad:
            if fi < 4 * (m - 1):
                st |= {fi // 4, fi // 4 + 1}
            else:
                st |= {0, 1} if fi == 4 * (m - 1) else {m - 1, m - 2}
        for k in st:
            offs[k] += step
    return path, r, len(bad)


def round_strap(path, side, w, t):
    """A folded strip (a belt loop) with rounded edges along path [(centre, out normal)], `side` across it: (verts,
    faces), ends capped. Moved from tools/create_y2k_trims.py (2026-11-27). Settle it with box_strap (the same path,
    w and t a little larger) and build this on the settled path."""
    half, th, sec = w / 2, t / 2, []
    for cx, cy, a0 in ((half - th * 0.8, 1, 90), (half - th * 0.8, -1, 0), (-half + th * 0.8, -1, -90), (-half + th * 0.8, 1, -180)):
        for k in range(4):
            a = math.radians(a0 - 30 * k)
            sec.append((cx + math.cos(a) * th * 0.8, cy * th * 0.2 + math.sin(a) * th * 0.8))
    m, V, F = len(sec), [], []
    for c, nrm in path:
        V += [c + side * x + nrm * y for x, y in sec]
    for s in range(len(path) - 1):
        for k in range(m):
            F.append((s * m + k, s * m + (k + 1) % m, (s + 1) * m + (k + 1) % m, (s + 1) * m + k))
    if newell(V, list(F[m // 8])).dot(sum((V[i] for i in F[m // 8]), Vector()) / 4 - (path[0][0] + path[1][0]) / 2) < 0:
        F = [tuple(reversed(f)) for f in F]
    for s, o in ((0, 1), (len(path) - 1, len(path) - 2)):
        q = [s * m + k for k in range(m)]
        if newell(V, q).dot(path[s][0] - path[o][0]) < 0:
            q.reverse()
        F += [tuple(q[a] for a in (0, b, b + 1)) for b in range(1, m - 1)]
    return V, F


def tube(sts, r, sides, tip=0.6):
    """A round cord (lace, drawstring, piping) along stations {c, out, side, along}, with pointed end caps
    `tip` x r long. A station's own "r" overrides r there: a wire's ball ends, a bead (ball_end gives the stations).
    Faces: (len - 1) * sides, then 2 * sides caps. Returns (verts, faces)."""
    V, F = [], []
    n = len(sts)
    for st in sts:
        V += [st["c"] + (st["out"] * math.cos(math.tau * k / sides) + st["side"] * math.sin(math.tau * k / sides))
              * st.get("r", r) for k in range(sides)]
    for s in range(n - 1):
        mid = (sts[s]["c"] + sts[s + 1]["c"]) / 2
        for k in range(sides):
            k1 = (k + 1) % sides
            q = [s * sides + k, s * sides + k1, (s + 1) * sides + k1, (s + 1) * sides + k]
            cen = sum((V[i] for i in q), Vector()) / 4
            if newell(V, q).dot(cen - mid) < 0:
                q.reverse()
            F.append(tuple(q))
    for s, sign in ((0, -1), (n - 1, 1)):
        apex = len(V)
        V.append(sts[s]["c"] + sts[s]["along"] * (sign * sts[s].get("r", r) * tip))
        for k in range(sides):
            tri = [s * sides + k, s * sides + (k + 1) % sides, apex]
            if newell(V, tri).dot(sts[s]["along"] * sign) < 0:
                tri.reverse()
            F.append(tuple(tri))
    return V, F


def ball_end(st, r_ball, r_wire, steps=5, lift=0.0):
    """Stations that end a tube in a ball of radius r_ball: from the wire's last station `st` ({c, out, side, along},
    along pointing out of the wire) on along its direction, the ball's centre `lift` out from the wire's, the radius
    following the sphere from r_wire up and round. Append them to the wire's stations and close with tube(tip=0.35)."""
    s0 = -math.sqrt(max(r_ball ** 2 - r_wire ** 2, 0.0))
    c = st["c"] + st["along"] * -s0 + st["out"] * lift
    out = []
    for k in range(1, steps + 1):
        s = s0 + (0.92 * r_ball - s0) * k / steps
        out.append(dict(c=c + st["along"] * s, out=st["out"], side=st["side"], along=st["along"],
                        r=math.sqrt(max(r_ball ** 2 - s ** 2, (0.2 * r_ball) ** 2))))
    return out


def torus(c, axis, u, R, r, n=32, m=8, tag=0):
    """A ring of wire: centre c, its plane square to `axis`, u a direction in that plane (where the grid starts), major
    radius R, wire radius r; n round the ring, m round the wire. Returns a Part."""
    axis = Vector(axis).normalized()
    u = (Vector(u) - axis * Vector(u).dot(axis)).normalized()
    v = axis.cross(u)
    grid = []
    for i in range(n):
        a = math.tau * i / n
        d = u * math.cos(a) + v * math.sin(a)
        grid.append([tuple(c + d * (R + r * math.cos(math.tau * j / m)) + axis * (r * math.sin(math.tau * j / m)))
                     for j in range(m)])
    return outward(ring_part(grid, tag))


def sphere(c, r, n=16, m=10, tag=0, axis=(0, 0, 1)):
    """A ball: centre c, radius r, n round its axis and m rings pole to pole (beads, a barbell's balls). Returns a Part."""
    ax, e1, e2 = _frame(Vector(axis))
    vs = [c - ax * r]
    for j in range(1, m):
        t = math.pi * j / m
        for k in range(n):
            a = math.tau * k / n
            vs.append(c - ax * (r * math.cos(t)) + (e1 * math.cos(a) + e2 * math.sin(a)) * (r * math.sin(t)))
    vs.append(c + ax * r)
    fs = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
    for j in range(m - 2):
        b0, b1 = 1 + j * n, 1 + (j + 1) * n
        fs += [(b0 + k, b0 + (k + 1) % n, b1 + (k + 1) % n, b1 + k) for k in range(n)]
    top, last = len(vs) - 1, 1 + (m - 2) * n
    fs += [(last + k, last + (k + 1) % n, top) for k in range(n)]
    p = Part()
    p.add(vs, fs, [tag] * len(fs))
    return outward(p)


def tube_grid(ls, lt, lv, nv, nc, nx):
    """Read back a closed roll built as nc rows of nx quads round, its left half then pair()'s mirror (faces in rows: face
    i * nx + j joins section i to i + 1 and point j to j + 1; Sock Hop's collar). ls, lt, lv: the mesh's polygon loop
    starts, totals and loop vertices (texlib.mesh_arrays' arrays), nv its vertex count. Returns vid (2, nc + 1, nx), the
    vertex at each section and point on each half (the welded middle sections are shared), and corner (2, 4, 2): each
    half's (section, point) step at a face's four corners, as pair() winds the mirror the other way. Raises when the
    faces don't follow such a grid (a rebuilt or tidied piece)."""
    nf = len(ls)
    if nf != 2 * nc * nx or not (np.asarray(lt) == 4).all():
        raise RuntimeError(f"{nf} faces, not a {nc} x {nx} grid of quads twice")
    f = np.arange(nf)
    half, g = f // (nc * nx), f % (nc * nx)
    fi, fj = g // nx, g % nx
    verts = np.asarray(lv)[np.asarray(ls)[:, None] + np.arange(4)]
    vid = np.full((2, nc + 1, nx), -1)
    corner = []
    for h in (0, 1):
        s = half == h
        for order in ([(1, 0), (1, 1), (0, 1), (0, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)]):
            grid = np.full((nc + 1, nx), -1)
            ok = True
            for c, (di, dj) in enumerate(order):
                ii, jj = fi[s] + di, (fj[s] + dj) % nx
                have = grid[ii, jj]
                ok &= bool(((have < 0) | (have == verts[s, c])).all())
                grid[ii, jj] = verts[s, c]
            if ok and (grid >= 0).all() and len(np.unique(grid)) == grid.size:
                vid[h], _ = grid, corner.append(order)
                break
        else:
            raise RuntimeError(f"half {h}: its faces don't follow a {nc} x {nx} grid")
    if nv != len(np.unique(vid)):
        raise RuntimeError(f"{nv} vertices, the grid uses {len(np.unique(vid))}")
    return vid, np.array(corner)


def roll_frame(grid, under):
    """Coordinates on a roll (tube_grid's left half, positions grid (nc + 1, nx, 3) in m), for a pile or anything that
    runs round it: flow (+1 or -1), the way point numbers run from the edge nearer the roll's middle (a collar's neck
    edge) over the top to the other edge; A (nc + 1, nx + 2), mm round each section from point `under` (the middle of
    the side that lies on the body) in that direction, at steps F = -1 .. nx (point (under + flow * F) % nx); X (nc + 1,
    nx), mm along the ring at each point, each row of points spread over the centre line's length; and that length (mm).
    A pattern in (X, A) has its seam under the roll; X repeats every 2 x the length round a ring and its mirror."""
    nc1, nx = grid.shape[:2]
    centre = grid.reshape(-1, 3).mean(0)
    edge = [float(np.linalg.norm(grid[:, j] - centre, axis=1).mean()) for j in (0, nx // 2)]
    flow = -1 if edge[0] > edge[1] else 1
    ring = grid[:, (under + flow * np.arange(-1, nx + 1)) % nx]
    arc = np.concatenate([np.zeros((nc1, 1)), np.cumsum(np.linalg.norm(np.diff(ring, axis=1), axis=2), 1)], 1) * 1000
    along = np.concatenate([np.zeros((1, nx)), np.cumsum(np.linalg.norm(np.diff(grid, axis=0), axis=2), 0)], 0)
    length = float(np.linalg.norm(np.diff(grid.mean(1), axis=0), axis=1).sum()) * 1000
    return flow, arc - arc[:, 1:2], along / along[-1] * length, length


# ------------------------------------------------------------------------------------- checks

def keyed(V, F):
    """Per face, the set of its vertices' rounded positions: faces that share a position are neighbours
    (also across split normals), so they are not counted as crossing."""
    key = [(round(v.x, 6), round(v.y, 6), round(v.z, 6)) for v in V]
    return [{key[i] for i in f} for f in F]


def crossings(meshes, against=None):
    """Triangle crossings on the exporter's triangles. meshes: {name: (V, F)} (world_mesh(obj, True)).
    Returns {name: self crossings} and {(a, b): crossing pairs} for each pair of meshes (or each mesh
    against the names in `against`). Gate for stage 3: all zero, apart from documented contact."""
    trees = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in meshes.items()}
    own, pairs = {}, {}
    names = list(meshes)
    for i, a in enumerate(names):
        V, F = meshes[a]
        sets = keyed(V, F)
        own[a] = sum(1 for p, q in trees[a].overlap(trees[a]) if p < q and not (sets[p] & sets[q]))
        for b in (against if against is not None else names[i + 1:]):
            if b != a:
                hits = len(trees[a].overlap(trees[b]))
                if hits:
                    pairs[a, b] = hits
    return own, pairs


def clearance(V, t):
    """Smallest distance (mm) from the vertices V to the surface in BVH t, and the vertex where it is."""
    d, p = min(((v - t.find_nearest(v)[0]).length, v) for v in V)
    return d / MM, p


def skin_offsets(V, body_tree):
    """Signed offset (mm) of each vertex from the body along the nearest face's normal: the 4-7 mm
    target, and negative where a vertex is inside."""
    out = []
    for v in V:
        q, n, _, _ = body_tree.find_nearest(v)
        out.append((v - q).dot(n) / MM)
    return np.array(out)


# ------------------------------------------------------------------------------------- objects

def make_object(name, part, collection, material, tag_attr=None, sharp_angle=None, provisional_uv=True, sharp_tags=()):
    """Replace object `name` with the part: smooth shading, the face tags in INT face attribute `tag_attr`
    (when any is non-zero), sharp edges above `sharp_angle` degrees (hard trims and soles; leave curved
    cloth smooth), sharp edges between faces whose tags make one of the pairs in `sharp_tags`, one material,
    and a provisional smart-projected UV map (stage 5 lays out the real one). Returns (object, exported
    triangle count).

    `sharp_tags` splits the normals where a surface meets a trim folded over its cut edge: smooth across it,
    the trim's normals bled into the row of faces under the cut, and a cut sloping across the rings showed
    that row as a light sawtooth band (Sock Hop shoes' bound edge, 2026-11-26)."""
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in part.verts], [], part.faces)
    mesh.update()
    if tag_attr and any(part.tags):                 # from_pydata keeps face order
        attr = mesh.attributes.new(tag_attr, "INT", "FACE")
        attr.data.foreach_set("value", part.tags)
    for poly in mesh.polygons:
        poly.use_smooth = True
    if sharp_angle is not None:
        mesh.set_sharp_from_angle(angle=math.radians(sharp_angle))
    if sharp_tags:
        pairs = {tuple(sorted(pq)) for pq in sharp_tags}
        faces_of = {}
        for poly in mesh.polygons:
            for k in poly.edge_keys:
                faces_of.setdefault(k, []).append(poly.index)
        sharp = mesh.attributes.get("sharp_edge") or mesh.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
        flags = [False] * len(mesh.edges)
        sharp.data.foreach_get("value", flags)
        for e in mesh.edges:
            fs = faces_of.get(e.key, ())
            if len(fs) == 2 and tuple(sorted((part.tags[fs[0]], part.tags[fs[1]]))) in pairs:
                flags[e.index] = True
        sharp.data.foreach_set("value", flags)
    obj = bpy.data.objects.new(name, mesh)
    coll = bpy.data.collections.get(collection)
    if coll is None:
        coll = bpy.data.collections.new(collection)
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(obj)
    mat = bpy.data.materials.get(material) or bpy.data.materials.new(material)
    mesh.materials.append(mat)
    if provisional_uv:
        bpy.context.view_layer.objects.active = obj
        for o in bpy.context.view_layer.objects:
            o.select_set(o is obj)
        mesh.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
        bpy.ops.object.mode_set(mode="OBJECT")
    mesh.calc_loop_triangles()
    return obj, len(mesh.loop_triangles)


# ------------------------------------------------------------------------------------- game meshes from glTF

def gltf_mesh(path, suffixes):
    """Bind-pose vertices (N x 3) and triangles (M x 3) of the named meshes (path.stem + suffix) in a glTF exported
    from a game GR2, in the workbench's frame (x, -z, y). Heads: suffixes ("_Mesh", "_Scalp_Mesh"). Moved here from
    tools/create_aerobics_sweatbands.py (headband, passed in game) for the Kunoichi headband, 2026-12-03."""
    import json
    path = Path(path)
    g = json.loads(path.read_text(encoding="utf-8"))
    blobs = {}

    def read(index, width):
        a = g["accessors"][index]
        bv = g["bufferViews"][a["bufferView"]]
        uri = g["buffers"][bv["buffer"]]["uri"]
        blob = blobs.setdefault(uri, (path.parent / uri).read_bytes())
        dtype = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
        item = np.dtype(dtype).itemsize * width
        stride = bv.get("byteStride") or item
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = np.frombuffer(blob, np.uint8, count=stride * (a["count"] - 1) + item, offset=off)
        rows = np.lib.stride_tricks.as_strided(raw, shape=(a["count"], item), strides=(stride, 1))
        return rows.copy().view(dtype).reshape(a["count"], width)

    verts, tris = [], []
    for m in g["meshes"]:
        if not any(m["name"] == path.stem + s for s in suffixes):
            continue
        for prim in m["primitives"]:
            P = read(prim["attributes"]["POSITION"], 3).astype(float)
            base = sum(len(v) for v in verts)
            verts.append(np.c_[P[:, 0], -P[:, 2], P[:, 1]])
            tris.append(read(prim["indices"], 1).reshape(-1, 3).astype(int) + base)
    return np.vstack(verts), np.vstack(tris)


def dents(obj, world=True, **rule):
    """Local dents and bumps on dense, smooth cloth: `dentlib.object_dents` (the rule, its numbers and where they come
    from are in dentlib's docstring). Returns {"judged", "dense", "p50_mm", "p99_mm", "clusters": [...]}."""
    import dentlib
    return dentlib.object_dents(obj, world, **rule)
