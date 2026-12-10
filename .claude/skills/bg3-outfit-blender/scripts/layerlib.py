"""One garment over another: measures and fits for layers that lie on each other (stages 3 and 4).

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import layerlib as ll

references/modelling.md, "One garment over another, inside one item", references/close-fitting.md §6 ("A collar,
stock or band at the neck") and references/trousers.md §4 have the method. Moved here on 2026-12-10 from the Harlequin
Body Type 2 scripts, which still call them (tools/create_harlequin_m_trousers.py, create_harlequin_m_cravat.py,
create_harlequin_m_coat.py, measure_harlequin_m_stock_seat.py, measure_harlequin_m_back_neck.py).

The first two groups are plain numpy and run in the system Python (tests/test_outfits.py). The rest need Blender's
mathutils, imported inside the functions that use it.

- A hanging column: `upper_envelope`, `envelope_at`, `column_envelopes`, `column_radius`. A slim leg that follows the
  knee's hollows becomes cloth stretched from the thigh to the hem: per angle round the limb's axis, the upper
  envelope of radius over height.
- A band placed by section: `cut_section`, `segment_distance`, `first_above`, `place_section`. Rays from an axis meet
  a collar's layers in an order that changes with height; the half-plane at each azimuth, cut through the layers,
  shows where a band's section has room.
- What comes through an outer layer: `posed_mesh`, `anchors`, `poke`, `summarize`. Every outer face between an
  under-layer vertex and its own skin, whichever way the face points.
- What shows between two pieces: `owned_tree`, `seen_strip`. Parallel rays from the viewer; per column the strip
  between the lower piece's top and the upper piece's base that is neither.
- A band's seat on the garment below: `BandFrame`, `band_slot`, `band_cover`. The distance from each column's base to
  the garment below, and whether skin seen past the band shows over its top (the neck) or under its base (the fault).
"""
import math

import numpy as np

MM = 0.001


# ------------------------------------------------------------------------------------------- a hanging column
def upper_envelope(zr):
    """Upper concave envelope of (z, r) points, sorted by z: the tape stretched down the limb's side."""
    H = []
    for q in sorted(zr):
        while len(H) >= 2 and (H[-1][0] - H[-2][0]) * (q[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (q[0] - H[-2][0]) >= 0:
            H.pop()
        H.append(q)
    return H


def envelope_at(H, z):
    """The envelope's radius at height z (held at its ends)."""
    if z <= H[0][0]:
        return H[0][1]
    for (z0, r0), (z1, r1) in zip(H, H[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-9)
    return H[-1][1]


def column_envelopes(polar, n=48, dz=0.01, top=None):
    """Per angle bin round a limb's axis, the upper envelope of radius over height.

    polar: (theta, r, z) per vertex, theta in -pi..pi about the limb's own axis. Each bin takes the vertices within one
    bin's width either side of its centre, the largest radius per `dz` of height, up to `top` (None: all). A bin with
    no vertices is None."""
    env = []
    for k in range(n):
        th = -math.pi + 2 * math.pi * (k + 0.5) / n
        best = {}
        for t_, r_, z_ in polar:
            dth = (t_ - th + math.pi) % (2 * math.pi) - math.pi
            if abs(dth) < 2 * math.pi / n and (top is None or z_ <= top):
                zb = round(z_ / dz)
                best[zb] = max(best.get(zb, 0.0), r_)
        env.append(upper_envelope([(zb * dz, r_) for zb, r_ in best.items()]) if best else None)
    return env


def column_radius(env, theta, z):
    """The column's radius at (theta, z), blended between the two nearest angle bins; None where a bin is empty."""
    n = len(env)
    x = (theta + math.pi) / (2 * math.pi) * n - 0.5
    k0 = int(math.floor(x)) % n
    k1, f = (k0 + 1) % n, x - math.floor(x)
    if env[k0] is None or env[k1] is None:
        return None
    return envelope_at(env[k0], z) * (1 - f) + envelope_at(env[k1], z) * f


# ------------------------------------------------------------------------------------ a band placed by section
def cut_section(tri_arz, labels, A, span=60.0):
    """Segments (k, 2, 2) of (r, z) and their labels where the half-plane at azimuth A (degrees) cuts the triangles.

    tri_arz: (n, 3, 3) per triangle corner (azimuth in degrees, radius, height) about the axis; labels: (n,) ints.
    Triangles reaching more than `span` degrees from A are left out (they wrap the far side)."""
    d = (tri_arz[:, :, 0] - A + 180.0) % 360.0 - 180.0
    segs, labs = [], []
    for i in np.nonzero((d.min(1) < 0) & (d.max(1) > 0) & (np.abs(d).max(1) < span))[0]:
        pts = []
        for e0, e1 in ((0, 1), (1, 2), (2, 0)):
            a0, a1 = d[i, e0], d[i, e1]
            if (a0 < 0) != (a1 < 0):
                f = a0 / (a0 - a1)
                p0, p1 = tri_arz[i, e0, 1:], tri_arz[i, e1, 1:]
                pts.append(p0 + (p1 - p0) * f)
        if len(pts) == 2:
            segs.append(pts)
            labs.append(labels[i])
    return np.array(segs).reshape(-1, 2, 2), np.array(labs, dtype=int)


def segment_distance(segs, P):
    """Distance from each point P (m, 2) to the nearest of the segments (k, 2, 2)."""
    out = np.full(len(P), 1.0)
    for c in range(0, len(segs), 64):
        A_, B_ = segs[c:c + 64, 0], segs[c:c + 64, 1]
        AB = B_ - A_
        L2 = np.maximum((AB ** 2).sum(1), 1e-12)
        AP = P[:, None, :] - A_[None]
        t = np.clip((AP * AB[None]).sum(2) / L2[None], 0, 1)
        q = A_[None] + t[..., None] * AB[None]
        out = np.minimum(out, np.sqrt(((P[:, None, :] - q) ** 2).sum(2)).min(1))
    return out


def first_above(segs, labs, GR, GZ):
    """Per cell of the (GR, GZ) grid, the label of the first segment straight above it (-1: nothing above)."""
    first = np.full((len(GR), len(GZ)), -1)
    best = np.full((len(GR), len(GZ)), 9.0)
    for (p0, p1), lab in zip(segs, labs):
        if abs(p1[0] - p0[0]) < 1e-9:
            continue
        lo, hi = sorted((p0[0], p1[0]))
        i0, i1 = np.searchsorted(GR, lo), np.searchsorted(GR, hi)
        for i in range(i0, i1):
            zs = p0[1] + (p1[1] - p0[1]) * (GR[i] - p0[0]) / (p1[0] - p0[0])
            m = (GZ < zs) & (zs < best[i])
            best[i, m] = zs
            first[i, m] = lab
    return first


def place_section(D, ok, GR, GZ, lengths, thick, gap, thetas, cost, step=None):
    """Where a band's section (a stadium `L` long and `thick` across) fits in one azimuth's (r, z) grid.

    D: distance from each cell to the nearest surface; ok: the cells the section's centre line may lie in. For each
    length in `lengths` (longest first), each tilt in `thetas` (radians, in the section's plane) and each cell, the
    section fits when 9 points along its core are all `thick / 2 + gap` clear and in `ok`. A length no more than
    `thick` is a round section with no tilt. cost(C) scores the candidates C (m, 3: r, z, theta); the lowest wins.
    Returns (r, z, theta, L), or None when no length fits."""
    step = float(GR[1] - GR[0]) if step is None else step
    need = thick / 2 + gap
    for L in lengths:
        core = max(L - thick, 0.0)
        cand = []
        for th in (thetas if core > 0 else thetas[-1:]):
            u = np.array([math.cos(th), math.sin(th)])
            src = (D >= need) & ok
            good = src.copy()
            for s in np.linspace(-core / 2, core / 2, 9) if core > 0 else ():
                di, dj = int(round(s * u[0] / step)), int(round(s * u[1] / step))
                sh = np.zeros_like(good)
                xs, xe = max(0, -di), min(len(GR), len(GR) - di)
                ys, ye = max(0, -dj), min(len(GZ), len(GZ) - dj)
                if xs >= xe or ys >= ye:
                    good[:] = False
                    break
                sh[xs:xe, ys:ye] = src[xs + di:xe + di, ys + dj:ye + dj]
                good &= sh
            ii, jj = np.nonzero(good)
            for i, j in zip(ii, jj):
                cand.append((GR[i], GZ[j], th))
        if cand:
            C = np.array(cand)
            k = int(np.argmin(cost(C)))
            return float(C[k, 0]), float(C[k, 1]), float(C[k, 2]), L
        if core == 0:
            break
    return None


# ------------------------------------------------------------------------- what comes through an outer layer
def cell(p, size=0.02):
    """A point rounded to a `size` grid, for reports."""
    return tuple(round(round(c / size) * size, 2) for c in p)


def posed_mesh(o, dg=None):
    """World vertices (Vectors) and loop triangles of an object: posed when dg (a depsgraph) is given, at rest
    otherwise."""
    from mathutils import Vector
    if dg is None:
        import meshlib as ml
        V, T = ml.world_mesh(o, True)
        return [Vector(v) for v in V], T
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def anchors(under_objs, body):
    """Per under-layer vertex at rest, its own skin: the nearest body triangle and the point on it. In a pose the
    vertex's outward direction is taken from that same skin, moved with the body, not from whatever skin is nearest
    then: with the arm against the side, the nearest skin to a waistcoat's side is the arm's, and the ray went into
    the arm through the coat's sleeve (a poke that was not there; HUM_M idle, 2026-12-10).
    Returns ({object name: [(triangle index, point) or None]}, the body's rest vertices)."""
    from mathutils.bvhtree import BVHTree
    bV, bT = posed_mesh(body)
    skin = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    out = {}
    for o in under_objs:
        rows = []
        for p in posed_mesh(o)[0]:
            q, _, k, _ = skin.find_nearest(p, 0.3)
            rows.append(None if q is None else (k, q))
        out[o.name] = rows
    return out, bV


def poke(outerV, outerT, bodyV, bodyT, under, clear=0.0, anchor=None, reach=45 * MM, near=1 * MM):
    """For each under-layer vertex beneath an outer garment: how far it is OUTSIDE the outer garment's inner face
    (m, > 0 comes through), and, with clear > 0, the needs: (point on the inner face, outward direction, how far the
    outer garment must move out so the vertex sits `clear` inside it, the vertex's place).

    The outward direction is the line from the nearest skin point to the vertex (the skin's normal within `near` of
    it); with `anchor` (from `anchors`), from the vertex's own skin at rest carried into the pose. A ray goes INWARD
    from the vertex: every outer face it meets before the skin (within `reach`) lies inside the vertex, whichever way
    the face points (a coat is double-walled on the body, single-walled in places), so the vertex is outside the
    innermost face by the distance to the last of them. If the skin comes first, the vertex is under the outer garment
    or not covered by it at all. A second ray goes outward to the first outer face, for the clearance. Let `reach`
    grow until the depths stop changing (30 mm capped the worst at 30; 45 and 60 read the same) [measured].
    under: {name: (V, T, places)}; returns {name: [(depth_m, vertex, place)]}, needs."""
    from mathutils import geometry
    from mathutils.bvhtree import BVHTree
    nc = len(outerT)
    tree = BVHTree.FromPolygons(list(outerV) + list(bodyV),
                                list(outerT) + [tuple(i + len(outerV) for i in t) for t in bodyT], all_triangles=True)
    skin = BVHTree.FromPolygons(bodyV, bodyT, all_triangles=True)
    outer = BVHTree.FromPolygons(outerV, outerT, all_triangles=True)
    out, needs = {}, []
    for name, (V, T, places) in under.items():
        res = []
        for i, p in enumerate(V):
            if outer.find_nearest(p, reach + 0.01)[0] is None:
                continue
            if anchor is not None:                            # its own skin, carried into the pose
                a = anchor[0][name][i]
                if a is None:
                    continue
                k, q0 = a
                t = bodyT[k]
                A = [anchor[1][j] for j in t]
                B = [bodyV[j] for j in t]
                q = geometry.barycentric_transform(q0, A[0], A[1], A[2], B[0], B[1], B[2])
                n = (B[1] - B[0]).cross(B[2] - B[0]).normalized()
                dist = (p - q).length
            else:
                q, n, _, dist = skin.find_nearest(p, 0.3)
                if q is None:
                    continue
            d = (p - q).normalized() if dist > near and (p - q).dot(n) > 0 else n
            o, travelled, depth = p.copy(), 0.0, None
            while travelled < reach:                          # inward, to the skin
                h = tree.ray_cast(o, -d, reach - travelled)
                if h[0] is None or h[2] >= nc:
                    break
                travelled += h[3]
                depth = travelled                             # an outer face between this vertex and the skin
                o = h[0] - d * 1e-5
            if depth is not None:
                res.append((depth, i, places[i]))
                if clear:
                    needs.append((p - d * depth, d, depth + clear, places[i]))
                continue
            if clear:                                        # under it: is it at least `clear` inside?
                h = outer.ray_cast(p + d * 1e-5, d, clear)
                if h[0] is not None:
                    needs.append((h[0], d, clear - h[3], places[i]))
        out[name] = res
    return out, needs


def summarize(res, V0=None):
    """{name: {vertices, max_mm, worst place, where, by place}} from `poke` results; V0: rest vertices per name."""
    s = {}
    for name, rows in res.items():
        if not rows:
            continue
        by = {}
        for dep, i, pl in rows:
            e = by.setdefault(pl, [0, 0.0])
            e[0] += 1
            e[1] = max(e[1], round(dep / MM, 1))
        w = max(rows)
        s[name] = dict(vertices=len(rows), max_mm=round(w[0] / MM, 1), worst=w[2],
                       worst_at=cell(V0[name][w[1]]) if V0 else None,
                       by_place=dict(sorted(by.items(), key=lambda e: -e[1][1])))
    return s


# ------------------------------------------------------------------------------ what shows between two pieces
def owned_tree(objs, dg, hidden=None):
    """One BVH over the posed meshes of `objs`, and each triangle's owner (object name).

    hidden: {object name: set of vertex indices}; a triangle whose corners are all hidden is left out (the body
    regions an item hides in game are not drawn, so they must not count as skin showing)."""
    from mathutils.bvhtree import BVHTree
    hidden = hidden or {}
    V, T, owner = [], [], []
    for o in objs:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        base = len(V)
        V += [o.matrix_world @ v.co for v in m.vertices]
        hid = hidden.get(o.name)
        for t in m.loop_triangles:
            if hid is not None and all(i in hid for i in t.vertices):
                continue
            T.append(tuple(base + i for i in t.vertices))
            owner.append(o.name)
        e.to_mesh_clear()
    return BVHTree.FromPolygons(V, T, all_triangles=True), owner


def seen_strip(tree, owner, origin, d, up, xs, vs, lower, upper, back=0.4):
    """How much of anything else shows between two pieces, seen along d.

    Parallel rays along `d` on a grid about `origin`: `xs` across (world x), `vs` along `up`, started `back` behind
    the grid. Each ray takes the first triangle's owner. In each column the strip is what lies between `lower`'s
    highest hit under `upper`'s lowest hit above it and that hit, and is neither piece. Returns the largest strip
    (mm, the spacing of `vs` times the count), where (x, mm), what shows there and how many columns show any."""
    from mathutils import Vector
    grid = float(vs[1] - vs[0])
    worst, cols = (0.0, None), 0
    for x in xs:
        col = []
        for v in vs:
            p = origin + Vector((x, 0, 0)) + up * v - d * back
            h = tree.ray_cast(p, d, 2 * back)
            col.append(owner[h[2]] if h[0] is not None else None)
        lo_hits = [k for k, c in enumerate(col) if c == lower]
        if not lo_hits:
            continue
        top = max(k for k in lo_hits if k < len(col) - 1)
        st = [k for k, c in enumerate(col) if c == upper and k > top]
        if not st:
            continue
        lo = min(st)                                         # the upper piece's lowest hit
        below = [k for k in lo_hits if k < lo]
        if not below:
            continue
        n = sum(1 for k in range(max(below) + 1, lo) if col[k] not in (lower, upper))
        if n > 0:
            cols += 1
            if n * grid > worst[0]:
                worst = (n * grid, round(float(x) * 1000, 1), [c for c in col[max(below) + 1:lo]][:3])
    return dict(largest_strip_mm=round(worst[0] * 1000, 1), at_x_mm=worst[1],
                shows=worst[2] if worst[1] is not None else None, columns_showing=cols)


# -------------------------------------------------------------------------- a band's seat on the garment below
class BandFrame:
    """A band round an axis (a collar, a stock, a cuff), read per column: its top and base heights along the axis and
    its outer radius, each as a line round the axis by azimuth.

    V: (n, 3) the band's vertices; cols: index arrays, one per column of the band; c0, up: a point on the axis and its
    direction (numpy, world, posed). Azimuths are about c0 in world x and y (degrees, 0 at +y)."""

    def __init__(self, V, cols, c0, up):
        self.c0, self.up = np.asarray(c0, float), np.asarray(up, float)
        ch = (V - self.c0) @ self.up
        crad = np.linalg.norm((V - self.c0) - np.outer(ch, self.up), axis=1)
        self.tops = np.array([ch[c].max() for c in cols])
        self.bases = np.array([ch[c].min() for c in cols])
        self.rads = np.array([crad[c].max() for c in cols])
        caz = np.degrees(np.arctan2(V[:, 0] - self.c0[0], V[:, 1] - self.c0[1]))
        az = np.array([float(np.median(caz[c])) for c in cols])
        self._o = np.argsort(az)
        self._ext = np.concatenate([az[self._o] - 360, az[self._o], az[self._o] + 360])

    def line(self, a, vals):
        """vals (one per column) at azimuth(s) a, interpolated round the axis."""
        return np.interp(a, self._ext, np.tile(np.asarray(vals)[self._o], 3))


def band_slot(P, up, under_tree, reach=0.04, start=0.0002):
    """One column of a band against the garment below it.

    P: (n, 3) the column's points; up: the axis direction (numpy). Returns (slot, near): slot is the distance in m
    from the column's base, down the band's own slope (top to base), to the garment below, or None when nothing is
    met within `reach` (an opening); near is the nearest distance from the base to the garment below."""
    from mathutils import Vector
    h = P @ np.asarray(up)
    base, top = P[np.argmin(h)], P[np.argmax(h)]
    u = Vector(base - top).normalized()
    hit = under_tree.ray_cast(Vector(base) + u * start, u, reach)
    slot = (hit[3] + start) if hit[0] is not None else None
    return slot, under_tree.find_nearest(Vector(base))[3]


def band_cover(pts, d, skin_tree, worn_tree, frame, steps=None, edge=0.001, out=0.0005):
    """Of the skin points `pts` (m, 3) seen from direction d (numpy, toward the viewer), what each shows as.

    A point whose ray to the viewer meets the skin again is not counted. One that meets a worn piece is covered.
    Otherwise the ray is followed to where it leaves the band's outer radius: above the band's top line it is the
    neck seen over a collar that stands off it (not a fault); under its base line it shows through the slot between
    the band and the garment below (the fault); between, it passes the band's edge. `edge` is the tolerance on both
    lines [mine]. Returns dict(covered, over_top, past_edge, slot=[points])."""
    from mathutils import Vector
    steps = np.arange(0, 0.15, 0.0005) if steps is None else steps
    n_cov = n_top = n_band = 0
    where = []
    for p in pts:
        o = Vector(p + d * 0.0003)
        if skin_tree.ray_cast(o, Vector(d), 1.0)[0] is not None:
            continue
        if worn_tree.ray_cast(o, Vector(d), 1.0)[0] is not None:
            n_cov += 1
            continue
        q = p + np.outer(steps, d) - frame.c0
        qh = q @ frame.up
        qr = np.linalg.norm(q - np.outer(qh, frame.up), axis=1)
        qa = np.degrees(np.arctan2(q[:, 0], q[:, 1]))
        k = np.where(qr > frame.line(qa, frame.rads) + out)[0]
        k = k[0] if len(k) else len(steps) - 1
        if qh[k] >= frame.line(qa[k], frame.tops) - edge:
            n_top += 1
        elif qh[k] <= frame.line(qa[k], frame.bases) + edge:
            where.append(p)
        else:
            n_band += 1
    return dict(covered=n_cov, over_top=n_top, past_edge=n_band, slot=where)
