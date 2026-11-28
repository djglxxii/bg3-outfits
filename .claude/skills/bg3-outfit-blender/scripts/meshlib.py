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


def pdir(psi):
    """Horizontal direction round a vertical axis: psi 0 back (-y), 90 degrees left (+x), 180 front (+y)."""
    return Vector((math.sin(psi), -math.cos(psi), 0.0))


# ------------------------------------------------------------------------------------- rigid parts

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


def dome(trees, c, n0, r, sides, profile, lift=LIFT, settle_axis=True, above=0.02, below=0.02, handed=1):
    """A rigid domed piece (button, stud, eyelet, rivet) on the surfaces under c.

    The base ring follows the highest surface under each of its points, `lift` above it, so the piece
    neither sinks into the cloth nor floats; the profile rings (radius fraction, height in mm above the
    base's highest point) and an apex sit on top. With settle_axis the axis is the mean normal of the
    surface under an 8-point ring (twice), not one face's normal, so a dome on a curved panel stands
    upright. Pass handed=-1 for the mirrored (right) copy of a left piece fitted to its own surface: its
    ring runs the mirror way, so its face k mirrors the left's face k with reversed winding, as
    uvlib.mirror_uvs expects. Returns (verts, faces, base height above c, axis)."""
    axis = n0.normalized()
    if settle_axis:
        for _ in range(2):
            axis, e1, e2 = _frame(axis)
            ring = []
            for k in range(8):
                a = math.tau * k / 8
                p = c + (e1 * math.cos(a) + e2 * math.sin(a)) * r
                h = top_of(trees, p, axis, above, below, default=None)
                assert h is not None, f"dome at {tuple(round(x, 3) for x in c)} overhangs its surface"
                ring.append(p + axis * h)
            nrm = sum(((ring[k + 4] - ring[k]).cross(ring[(k + 6) % 8] - ring[k + 2]) for k in range(4)), Vector())
            axis = nrm.normalized() if nrm.dot(n0) > 0 else -nrm.normalized()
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

def strap_n(sections, thick):
    """A strap lying on a surface. Each section lists (bottom point, normal) from its inner edge to its
    outer edge (3 points across keep a chord over a curved surface from dipping into it). The top shares
    vertices; side walls and end caps have their own, so the edges render hard and a thin strap reads
    flat. No underside: it lies on the surface. Each end cap is a row of quads, one per gap across: a
    single n-gon cap triangulates into zero-area slivers along its straight edges (check_garment FAIL,
    Dorothy garters 2026-11-18). Returns (verts, faces)."""
    n, m = len(sections), len(sections[0])
    bot = [[p for p, _ in sec] for sec in sections]
    top = [[p + nrm * thick for p, nrm in sec] for sec in sections]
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
    tops = [[(p + nrm * thick, nrm) for p, nrm in sec] for sec in lifted]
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


def tube(sts, r, sides, tip=0.6):
    """A round cord (lace, drawstring, piping) along stations {c, out, side, along}, with pointed end caps
    `tip` x r long. Faces: (len - 1) * sides, then 2 * sides caps. Returns (verts, faces)."""
    V, F = [], []
    n = len(sts)
    for st in sts:
        V += [st["c"] + (st["out"] * math.cos(math.tau * k / sides) + st["side"] * math.sin(math.tau * k / sides)) * r
              for k in range(sides)]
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
        V.append(sts[s]["c"] + sts[s]["along"] * (sign * r * tip))
        for k in range(sides):
            tri = [s * sides + k, s * sides + (k + 1) % sides, apex]
            if newell(V, tri).dot(sts[s]["along"] * sign) < 0:
                tri.reverse()
            F.append(tuple(tri))
    return V, F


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
