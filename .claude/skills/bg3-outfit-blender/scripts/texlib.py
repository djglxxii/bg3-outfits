"""Texture baking and composing for BG3 garments (stage 6). Import it from a per-outfit texture script
that runs in the portable Blender (numpy and mathutils come with it):

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import texlib as tl

Method (references/texturing.md has the full walk-through; tools/texture_dorothy_boots.py is the
worked example):
1. Bake once and cache: every texel of the UV square gets the rest position, corner normal, piece and
   face of the triangle it lies on (`mesh_arrays`, `bake_texels`), plus Cycles AO (`bake_ao`). Lines
   that carry construction (seams, edges, outlines) become per-texel distance and arc length in 3D
   (`chains`, `sample_chains`, `kd_query`), so stitch rows run across UV islands.
2. Compose per texel in numpy: height (mm), greyscale tone (sRGB), roughness, metalness and a dye
   region name. Detail is driven by 3D position or real-world mm along the UVs (`bilinear` over a CC0
   map at its physical tile size, `fbm`, `stitch`), never by UV pixels alone.
3. Encode: `height_to_normal` (tangent space from 3D distances between neighbouring texels),
   `solve_dye_colours` (the default dye so that tone x dye matches a target colour), `encode_maps`
   (BM, NM in bg3-ag, PM, MSK, with gutters filled from the nearest island texel and, for
   alpha-tested shaders, one fully clear block), `preview_maps` (the shader's dye mix and an OpenGL
   normal for review renders), `write_png`.

Every function that needs Blender says so; the rest is plain numpy.
"""
import math
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np

# ------------------------------------------------------------------------------------- colour

def lin(c):
    """sRGB to linear."""
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    """Linear to sRGB, clipped to 0..1."""
    c = np.clip(np.asarray(c, np.float64), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


# ------------------------------------------------------------------------------------- dye masks
# The twelve reference colours of CHAR_BASE's MSK decode, read from the compiled pixel shader
# (docs/outfit-art-workflow.md, "Dye masks"). Each texel's base colour is multiplied by the sum of the
# dye parameters weighted max(0, 1 - 4|msk - ref| / sqrt 3). The weights are not normalised: a mask
# texel far from every reference (black) renders black.
CONES = {"Cloth_Primary": (1, .5, 0), "Cloth_Secondary": (1, 0, 0), "Cloth_Tertiary": (1, .5, .5),
         "Accent_Color": (1, 0, .5), "Leather_Primary": (.5, 0, 1), "Leather_Secondary": (0, 0, 1),
         "Leather_Tertiary": (.5, .5, 1), "Custom_1": (0, .5, 1), "Metal_Primary": (0, 1, .5),
         "Metal_Secondary": (0, 1, 0), "Metal_Tertiary": (.5, 1, .5), "Custom_2": (.5, 1, 0)}


def q565(c):
    """A colour as BC1 stores it (5:6:5 bits): 0.5 becomes 16/31 in red and blue."""
    return np.round(np.asarray(c) * np.array([31, 63, 31])) / np.array([31, 63, 31])


def cone_weight(ref):
    """The weight a texel painted exactly `ref` gets after BC1 rounding (0.96 for a 0.5 component)."""
    return max(0.0, 1 - 4 * float(np.linalg.norm(q565(ref) - np.array(ref))) / math.sqrt(3))


def solve_dye_colours(tone, dye, seen, targets):
    """Default dye colours (linear) so that base colour x dye matches each target on average.
    tone: per-texel BM value (sRGB, greyscale); dye: per-texel parameter name; seen: texels that show
    (leave out hidden faces such as insoles and undersides); targets: {parameter: sRGB colour}.
    Returns (colours, stats). Colours clip at 1: if a target needs more, raise that region's tone."""
    colours, stats = {}, {}
    for name, target in targets.items():
        sel = (dye == name) & seen
        weight = cone_weight(CONES[name])
        mean_bm = float(lin(tone[sel]).mean())
        colours[name] = [round(float(c), 4) for c in np.clip(lin(target) / (mean_bm * weight), 0, 1)]
        stats[name] = dict(texels=int((dye == name).sum()), bm_mean_srgb=round(float(tone[sel].mean()), 3),
                           cone_weight_bc1=round(weight, 3))
    return colours, stats


# ------------------------------------------------------------------------------------- bake (Blender)

def mesh_arrays(obj, face_attrs=None, mirrored=False, split=None):
    """One mesh as numpy arrays, in world space: co, lv (loop vertex), le (loop edge), uv, cn (corner
    normals), tl (loop triangles: loops), tp (loop triangle: polygon), ls/lt (polygon loop start and
    total), ev (edge vertices), nl, laid, and one array per INT face attribute in face_attrs ({key: name}).
    laid is the faces to bake (their UVs are laid out; the mirrored ones share them). By default all
    faces; with mirrored=True the first half, after checking that the mesh holds the left side (x > 0)
    first and the right side after it, as mirrored garments sharing one UV layout do
    (references/uv-layout.md). split takes a uvlib.split_faces spec instead: nl (the same as mirrored),
    (nl, tail) for the left half, its mirror, then unique faces from `tail` on, or (0, 0) for a piece that
    is all unique. nl is the left half's face count (all faces when nothing is mirrored)."""
    me = obj.data
    M = np.array(obj.matrix_world, np.float64)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    n_loops = len(me.loops)
    lv = np.empty(n_loops, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    le = np.empty(n_loops, np.int32)
    me.loops.foreach_get("edge_index", le)
    uv = np.empty(n_loops * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    cn = np.empty(n_loops * 3, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(-1, 3) @ M[:3, :3].T.astype(np.float32)
    me.calc_loop_triangles()
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tp = np.empty(len(me.loop_triangles), np.int32)
    me.loop_triangles.foreach_get("polygon_index", tp)
    n_poly = len(me.polygons)
    ls = np.empty(n_poly, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(n_poly, np.int32)
    me.polygons.foreach_get("loop_total", lt)
    ctr = np.empty(n_poly * 3)
    me.polygons.foreach_get("center", ctr)
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)

    def face_int(name):
        a = me.attributes.get(name)
        out = np.zeros(n_poly, np.int32)
        if a is not None:
            a.data.foreach_get("value", out)
        return out
    nl, laid = n_poly, np.arange(n_poly)
    if mirrored and split is None:
        split = n_poly // 2
    if split is not None:
        nl, tail = (split, 2 * split) if isinstance(split, int) else split
        if isinstance(split, int) and 2 * nl != n_poly:
            raise RuntimeError(f"{obj.name}: {n_poly} faces is not two halves of {nl}")
        ctr = ctr.reshape(-1, 3)
        if nl and (not (ctr[:nl, 0] > 0).all() or not (ctr[nl:2 * nl, 0] < 0).all()):
            raise RuntimeError(f"{obj.name}: faces are not left side then right side")
        laid = np.concatenate([np.arange(nl), np.arange(tail, n_poly)]) if nl else np.arange(n_poly)
        nl = nl or n_poly
    out = dict(co=co, lv=lv, le=le, uv=uv.reshape(-1, 2), cn=cn, tl=tl.reshape(-1, 3), tp=tp, ls=ls, lt=lt,
               ev=ev.reshape(-1, 2), nl=nl, laid=laid)
    for key, name in (face_attrs or {}).items():
        out[key] = face_int(name)
    return out


def face_islands(m, faces):
    """UV islands of the given faces: union-find over edges whose two faces share both end UVs.
    Returns ({face: island}, {edge: [faces]})."""
    parent = {f: f for f in faces}

    def find(f):
        while parent[f] != f:
            parent[f] = parent[parent[f]]
            f = parent[f]
        return f
    by_edge = {}
    for f in faces:
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            by_edge.setdefault(int(m["le"][L]), []).append(f)
    corner = {}
    for f in faces:
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            corner[(f, int(m["lv"][L]))] = m["uv"][L]
    for e, fs in by_edge.items():
        if len(fs) != 2:
            continue
        a, b = m["ev"][e]
        f1, f2 = fs
        if (np.abs(corner[(f1, a)] - corner[(f2, a)]).max() < 1e-6
                and np.abs(corner[(f1, b)] - corner[(f2, b)]).max() < 1e-6):
            parent[find(f1)] = find(f2)
    roots = {}
    isl = {f: roots.setdefault(find(f), len(roots)) for f in faces}
    return isl, by_edge


def _chains_split(adj):
    """chains() that stops at every vertex whose degree isn't 2."""
    used, out = set(), []

    def walk(s, first, stop_at_junction):
        path, prev, cur = [s, first], s, first
        used.add(frozenset((s, first)))
        while len(adj[cur]) == 2 or not stop_at_junction:
            if len(adj[cur]) != 2:
                break
            nxt = adj[cur][0] if adj[cur][1] == prev else adj[cur][1]
            e = frozenset((cur, nxt))
            if e in used:
                break
            used.add(e)
            path.append(nxt)
            prev, cur = cur, nxt
        return path

    for s in [v for v in adj if len(adj[v]) != 2] + list(adj):
        for first in adj[s]:
            if frozenset((s, first)) not in used:
                out.append(walk(s, first, True))
    return out


def chains(edges, split_junctions=False):
    """Vertex pairs linked into polylines (open or closed): lists of vertex indices. A closed one
    repeats its first vertex at the end. By default a walk runs on through a vertex where three or more
    edges meet; split_junctions=True ends every polyline there instead, so lines that only cross (a side
    seam and a waist cut) come out as separate pieces (Aerobics 2026-11-22: the waist cut was chained onto
    the side seam and drawn as a seam)."""
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    if split_junctions:
        return _chains_split(adj)
    seen, out = set(), []
    starts = [v for v in adj if len(adj[v]) != 2] + list(adj)
    for s in starts:
        if s in seen:
            continue
        path, prev, cur = [s], None, s
        seen.add(s)
        while True:
            nxt = [v for v in adj[cur] if v != prev and v not in seen]
            if not nxt:
                if len(path) > 2 and s in adj[cur] and prev is not None:
                    path.append(s)            # closed
                break
            prev, cur = cur, nxt[0]
            seen.add(cur)
            path.append(cur)
        out.append(path)
    return out


def sample_chains(polys, co, label, step=0.00025):
    """Dense samples along polylines: positions, arc length (m), unit tangents, label, chain id."""
    P, S, T, C = [], [], [], []
    for cid, path in enumerate(polys):
        pts = co[path]
        seg = np.diff(pts, axis=0)
        ln = np.linalg.norm(seg, axis=1)
        cum = np.concatenate([[0], np.cumsum(ln)])
        n = max(2, int(cum[-1] / step) + 1)
        s = np.linspace(0, cum[-1], n)
        i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(seg) - 1)
        t = ((s - cum[i]) / np.maximum(ln[i], 1e-12))[:, None]
        P.append(pts[i] + seg[i] * t)
        S.append(s)
        T.append(seg[i] / np.maximum(ln[i], 1e-12)[:, None])
        C.append(np.full(n, cid))
    return (np.concatenate(P), np.concatenate(S), np.concatenate(T),
            np.full(sum(len(s) for s in S), label), np.concatenate(C))


def merge_samples(*samples):
    """Several sample_chains results as one (for one distance field over several labelled lines)."""
    return tuple(np.concatenate(x) for x in zip(*samples))


def kd_index(samples, pts):
    """Nearest sample per point: its index into the samples and the distance (m). Needs Blender (mathutils.kdtree)."""
    from mathutils.kdtree import KDTree
    P = samples[0]
    kd = KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    idx = np.empty(len(pts), np.int64)
    dist = np.empty(len(pts))
    find = kd.find
    for a in range(0, len(pts), 200000):          # lists of coordinates in chunks: a full .tolist() is GBs
        js, ds = [], []
        for p in pts[a:a + 200000].tolist():
            _, j, d = find(p)
            js.append(j)
            ds.append(d)
        idx[a:a + len(js)], dist[a:a + len(ds)] = js, ds
    return idx, dist


def kd_query(samples, pts):
    """Nearest sample per point: distance (m), arc length refined along the tangent (m), label.
    Needs Blender (mathutils.kdtree)."""
    P, S, T, L, _ = samples
    idx, dist = kd_index(samples, pts)
    s = S[idx] + np.einsum("ij,ij->i", pts - P[idx], T[idx])
    return dist, s, L[idx]


def kd_sided(samples, pts, nrm):
    """kd_query with a signed distance: positive on the line's left, looking along it with the surface normal `nrm`
    (n, 3) toward the viewer, so one side of a seam can carry what the other doesn't (a felled seam's rows, a
    pocket's inside). Returns distance (m, signed), arc length (m), label."""
    P, S, T, L, _ = samples
    idx, dist = kd_index(samples, pts)
    v = pts - P[idx]
    s = S[idx] + np.einsum("ij,ij->i", v, T[idx])
    side = np.einsum("ij,ij->i", np.cross(T[idx], v), nrm)
    return np.where(side >= 0, dist, -dist), s, L[idx]


def kd_near(samples, pts, radius):
    """kd_query for the points within `radius` (m) of a sample only: distance (m; inf beyond), arc length (m; 0
    beyond), label (0 beyond). A voxel test picks the points first, so a short line over a large piece costs only
    the texels near it (kd_index walks its points in Python, a few seconds a million). Needs Blender."""
    n = len(pts)
    dist, s, lab = np.full(n, np.inf), np.zeros(n), np.zeros(n, np.int64)
    q = _near_points(samples[0], pts, radius)
    if len(q):
        d, s_, l_ = kd_query(samples, pts[q])
        ok = d <= radius
        dist[q[ok]], s[q[ok]], lab[q[ok]] = d[ok], s_[ok], l_[ok]
    return dist, s, lab


def _near_points(P, pts, radius):
    """Indices of the points that may lie within radius of a sample at P: those in a voxel next to one holding a sample."""
    if not len(P):
        return np.zeros(0, np.int64)

    def key(c):
        return (c[:, 0] * 2000003 + c[:, 1]) * 2000003 + c[:, 2]
    lo = np.floor(P.min(0) / radius).astype(np.int64) - 2
    cells = np.unique(np.floor(P / radius).astype(np.int64) - lo, axis=0)
    near = np.unique(np.concatenate([key(cells + np.array(o)) for o in np.ndindex(3, 3, 3)]))
    c = np.floor(pts / radius).astype(np.int64) - lo + 1      # + 1: the offsets above run 0..2, centred on 1
    return np.flatnonzero((c >= 0).all(1) & np.isin(key(c), near))


def kd_sided_near(samples, pts, nrm, radius):
    """kd_sided for the points within `radius` (m) of a sample only (kd_near's voxel test first): (indices of those
    points, signed distance (m), arc length (m), label)."""
    q = _near_points(samples[0], pts, radius)
    if not len(q):
        return q, np.zeros(0), np.zeros(0), np.zeros(0, np.int64)
    d, s, lab = kd_sided(samples, pts[q], nrm[q])
    ok = np.abs(d) <= radius
    return q[ok], d[ok], s[ok], lab[ok]


# ------------------------------------------------------------------------------------- lines from mesh edges

def edge_seams(obj):
    """A bool per mesh edge: marked as a UV seam."""
    s = np.zeros(len(obj.data.edges), bool)
    obj.data.edges.foreach_get("use_seam", s)
    return s


def edge_kinds(m, faces=None, seams=None):
    """The edges of some of a mesh's faces (default its laid faces) by kind, to draw construction lines from:
    (a, b, kind, r1, r2) with kind "seam" (a marked UV seam between two of the faces; `seams` from edge_seams), "border"
    (two of the faces in different regions, r1 < r2) or "free" (one of the faces only: an outline, a fold, a cut). m needs
    a "region" face attribute (mesh_arrays face_attrs). Pass a panel's own faces to get its outline without its walls.
    The Y2K jeans' edge_table (tools/texture_y2k_jeans.py) was the first copy."""
    faces = m["laid"] if faces is None else faces
    ef = {}
    for f in faces:
        for i in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            ef.setdefault(int(m["le"][i]), []).append(int(f))
    out = []
    for e, fs in ef.items():
        a, b = int(m["ev"][e, 0]), int(m["ev"][e, 1])
        r = sorted(int(m["region"][f]) for f in fs)
        if len(fs) == 2:
            if seams is not None and seams[e]:
                out.append((a, b, "seam", r[0], r[1]))
            elif r[0] != r[1]:
                out.append((a, b, "border", r[0], r[1]))
        elif len(fs) == 1:
            out.append((a, b, "free", r[0], r[0]))
    return out


def lines_of(m, edges, pick):
    """Polylines ((k, 3) arrays, m) through the edges of an edge_kinds table that pass pick(kind, r1, r2, midpoint, unit
    direction); they end where three or more edges meet, so crossing lines stay apart."""
    co = m["co"]
    es = []
    for a, b, kind, r1, r2 in edges:
        d = co[b] - co[a]
        if pick(kind, r1, r2, (co[a] + co[b]) / 2, d / max(np.linalg.norm(d), 1e-12)):
            es.append((a, b))
    return [co[p] for p in chains(es, split_junctions=True) if len(p) >= 2]


def smooth_line(P, sigma, step=0.001):
    """A polyline (m) evenly resampled every `step` and Gaussian-smoothed along its length (sigma m); its ends stay.
    A line traced from mesh edges zigzags with the triangles: smooth it over the zigzag's period (references/
    texturing.md §1), then put it back on the surface (a BVH's find_nearest) where it cuts inside a curve."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(8, int(s[-1] / step))
    t = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)
    r = int(3 * sigma / (s[-1] / (n - 1)))
    if r < 1:
        return Q
    r = min(r, n - 2)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / (r / 3)) ** 2)
    k /= k.sum()
    pad = np.concatenate([2 * Q[0] - Q[r:0:-1], Q, 2 * Q[-1] - Q[-2:-r - 2:-1]])
    return np.stack([np.convolve(pad[:, a], k, mode="valid") for a in range(3)], 1)


def line_samples(polys, step=0.0005):
    """sample_chains over polylines given as point arrays (lines_of, smooth_line): the label is each line's index."""
    return merge_samples(*[sample_chains([np.arange(len(P))], P, i, step) for i, P in enumerate(polys)])


def level_chains(m, value, faces=None):
    """Where a per-vertex field crosses zero on a mesh: polylines over the given faces (default its laid faces), as
    (points (n, 3) in m, [index lists into points]), ready for sample_chains(polys, points, label). One point per
    edge the field changes sign along, linear between its ends; faces with two such edges give a segment. Use it for
    construction lines that follow no mesh edge: a toe cap's seam as a plane through the toe box, a heel counter's as
    a circle in side view (tools/texture_mosh_pit_boots.py)."""
    faces = m.get("laid", np.arange(m["nl"])) if faces is None else faces
    co, lv, ls, lt, le = m["co"], m["lv"], m["ls"], m["lt"], m["le"]
    point, pairs = {}, []
    for f in faces:
        hits = []
        for L in range(ls[f], ls[f] + lt[f]):
            a, b = int(lv[L]), int(lv[ls[f] + (L - ls[f] + 1) % lt[f]])
            va, vb = value[a], value[b]
            if (va < 0) == (vb < 0):
                continue
            e = int(le[L])
            if e not in point:
                t = va / (va - vb)
                point[e] = co[a] + (co[b] - co[a]) * t
            hits.append(e)
        if len(hits) == 2:
            pairs.append(tuple(hits))
    keys = sorted(point)
    where = {e: i for i, e in enumerate(keys)}
    pts = np.array([point[e] for e in keys]).reshape(-1, 3)
    return pts, [[where[e] for e in path] for path in chains(pairs)]


def sole_grid(m, tris, K, stations, ref_k=2):
    """A swept sole (shoelib.build_sole: station x profile vertices j*K + k, side faces j*(K-1) + k first) per
    triangle corner of `tris`: arc length round the ring of profile point ref_k (mm), the profile index k (0..K-1),
    the profile's arc length from point 0 at the corner's station (mm), and the station j. NaN (j -1) off the side
    faces. Returns (s, k, prof, j, cum, length): cum (stations, K) is each station's profile arc length, so a
    feature at a profile position (the middle of a span) can be placed per station. Spot-checks the face order."""
    R = stations
    n_side = R * (K - 1)
    for f in (0, (R - 1) * (K - 1) + K // 3):
        j, k = divmod(f, K - 1)
        want = {j * K + k, j * K + k + 1, ((j + 1) % R) * K + k + 1, ((j + 1) % R) * K + k}
        got = set(m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]].tolist())
        if got != want:
            raise RuntimeError(f"sole face {f}: vertices {got}, expected the station x profile grid {want}")
    grid = m["co"][:R * K].reshape(R, K, 3)
    ring = grid[:, ref_k]
    step = np.linalg.norm(np.roll(ring, -1, axis=0) - ring, axis=1)
    s_station = np.concatenate([[0], np.cumsum(step)[:-1]]) * 1000
    length = float(step.sum() * 1000)
    cum = np.concatenate([np.zeros((R, 1)), np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2), axis=1)], 1) * 1000
    side = m["tp"][tris] < n_side
    v = m["lv"][m["tl"][tris]]
    on = side[:, None] & (v < R * K)
    j, k = np.where(on, v // K, -1), np.where(on, v % K, 0)
    s = np.where(on, s_station[np.clip(j, 0, R - 1)], np.nan)
    hi = np.nanmax(np.where(on, s, -np.inf), axis=1, keepdims=True)
    s = np.where(on & (hi - s > length / 2), s + length, s)            # the station loop closes at j = 0
    prof = np.where(on, cum[np.clip(j, 0, R - 1), k], np.nan)
    kf = np.where(on, k.astype(np.float32), np.nan)
    return s.astype(np.float32), kf, prof.astype(np.float32), j, cum.astype(np.float32), length


def raster(tri_uv, size):
    """Texel -> (triangle, barycentrics) for texel centres inside a triangle; -1 where none. Rows run
    along +V (row 0 is V = 0, the bottom of the image as Blender stores pixels)."""
    tri = np.full(size * size, -1, np.int32)
    bary = np.zeros((size * size, 3), np.float32)
    for t, (a, b, c) in enumerate(tri_uv * size):
        x0, x1 = int(max(0, math.floor(min(a[0], b[0], c[0]) - 0.5))), int(min(size - 1, math.ceil(max(a[0], b[0], c[0]))))
        y0, y1 = int(max(0, math.floor(min(a[1], b[1], c[1]) - 0.5))), int(min(size - 1, math.ceil(max(a[1], b[1], c[1]))))
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-12:
            continue
        ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        px, py = xs + 0.5, ys + 0.5
        l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / det
        l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / det
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-7) & (l2 >= -1e-7) & (l3 >= -1e-7)
        if not inside.any():
            continue
        flat = (ys * size + xs)[inside]
        tri[flat] = t
        bary[flat] = np.stack([l1[inside], l2[inside], l3[inside]], axis=1)
    return tri, bary


def bake_texels(meshes, size):
    """Rasterise the baked faces (m["laid"]) of all meshes into one size x size atlas.
    Returns dict: idx (covered texel indices, row-major from V = 0), piece (mesh index), tri (that mesh's
    loop-triangle index), bary (barycentrics), face (polygon index), P (world position, m, float64),
    N (unit corner-normal interpolation, float32). Per-corner attributes of your own interpolate the
    same way: np.einsum("nk,nk->n", bary[sel], values[m["tl"][tri[sel]]])."""
    rows = []
    for p, m in enumerate(meshes):
        keep = np.zeros(len(m["ls"]), bool)
        keep[m.get("laid", np.arange(m["nl"]))] = True
        rows.append((p, np.flatnonzero(keep[m["tp"]])))
    tri_uv = np.concatenate([meshes[p]["uv"][meshes[p]["tl"][k]] for p, k in rows])
    tri_piece = np.concatenate([np.full(len(k), p, np.int8) for p, k in rows])
    tri_local = np.concatenate([k for _, k in rows])
    tri, bary = raster(tri_uv, size)
    idx = np.flatnonzero(tri >= 0)
    t, b = tri[idx], bary[idx]
    piece = tri_piece[t]
    n = len(idx)
    P = np.zeros((n, 3), np.float64)
    N = np.zeros((n, 3), np.float32)
    face = np.zeros(n, np.int32)
    local = tri_local[t]
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        lt = local[sel]
        loops = m["tl"][lt]
        w = b[sel]
        P[sel] = np.einsum("nk,nkj->nj", w, m["co"][m["lv"][loops]])
        N[sel] = np.einsum("nk,nkj->nj", w, m["cn"][loops])
        face[sel] = m["tp"][lt]
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
    return dict(idx=idx, piece=piece, tri=local, bary=b, face=face, P=P, N=N)


def cycles_device(scene):
    """Put Cycles on the graphics card when Blender can drive it (HIP, OptiX, CUDA or oneAPI), for this run only: the
    preferences aren't saved. Needs Blender. An RX 9070 XT (HIP) bakes a 2048 AO map of the Y2K item in 4 s, the CPU in 26 s,
    with the same values (mean difference 0.0000, largest 0.013; 2026-11-24)."""
    import bpy
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "HIP", "CUDA", "ONEAPI"):
        try:
            found = [d for d in prefs.get_devices_for_type(kind) if d.type == kind]
        except (TypeError, ValueError):
            continue
        if found:
            prefs.compute_device_type = kind
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return found[0].name
    scene.cycles.device = "CPU"
    return "CPU"


def bake_ao(meshes, size, distance, samples, name="TexBake", occlude_mirrored=False):
    """Cycles ambient occlusion of the baked faces of all meshes together, at size x size. Needs
    Blender. Builds a temporary joined mesh, hides everything else from render, restores it afterwards.
    Returns a float32 (size, size) array, rows from V = 0. distance is the AO ray length in metres:
    a few cm for footwear, more for loose clothes. occlude_mirrored=True adds the faces that aren't baked
    (the mirrored halves) as a second object that only occludes, so the halves shadow each other where
    they meet (a crotch, a busk, a belt across the centre). Don't bake those faces into their shared UVs
    instead: a part on one side only (a belt tip over the right half) would print its shadow on the left."""
    import bpy

    def joined(mname, pick):
        verts, faces, uvs, off = [], [], [], 0
        for m in meshes:
            verts.append(m["co"])
            for f in pick(m):
                L = range(m["ls"][f], m["ls"][f] + m["lt"][f])
                faces.append([int(m["lv"][i]) + off for i in L])
                uvs.extend(m["uv"][i] for i in L)
            off += len(m["co"])
        me = bpy.data.meshes.new(mname)
        me.from_pydata(np.concatenate(verts).tolist(), [], faces)
        layer = me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
        o = bpy.data.objects.new(mname, me)
        bpy.context.scene.collection.objects.link(o)
        return o

    def laid(m):
        return m.get("laid", range(m["nl"]))
    obj = joined(name, laid)
    extra = []
    if occlude_mirrored:
        extra.append(joined(name + "_Occluder", lambda m: np.setdiff1d(np.arange(len(m["ls"])), laid(m))))
    scene = bpy.context.scene
    hidden = {o.name: o.hide_render for o in scene.objects}
    for o in scene.objects:
        o.hide_render = o is not obj and o not in extra
    image = bpy.data.images.new(name + "_AO", size, size, alpha=False, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    mat.node_tree.nodes.active = node
    obj.data.materials.append(mat)
    scene.render.engine = "CYCLES"
    cycles_device(scene)
    scene.cycles.samples = samples
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.light_settings.distance = distance
    bake = scene.render.bake
    bake.margin, bake.margin_type, bake.target = 16, "EXTEND", "IMAGE_TEXTURES"
    for o in bpy.context.view_layer.objects:
        o.select_set(o is obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type="AO", use_clear=True)
    ao = np.empty(size * size * 4, np.float32)
    image.pixels.foreach_get(ao)
    for o in scene.objects:
        o.hide_render = hidden.get(o.name, o.hide_render)
    for o in [obj] + extra:
        bpy.data.objects.remove(o, do_unlink=True)
    return ao.reshape(size, size, 4)[..., 0]


def sample_ao(ao_img, idx, size):
    """The AO bake (any resolution) at the covered texels of a size x size atlas."""
    ao_size = ao_img.shape[0]
    row, col = idx // size, idx % size
    return np.clip(bilinear(ao_img, (col + 0.5) / size * ao_size - 0.5, (row + 0.5) / size * ao_size - 0.5,
                            wrap=False), 0, 1)


# ------------------------------------------------------------------------------------- sources and noise

def load_png(path):
    """An image as float32 (h, w, 4), linear values as stored (Non-Color), rows from the bottom.
    Needs Blender."""
    import bpy
    img = bpy.data.images.load(str(path), check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)


def box_blur(img, r):
    out = img
    for axis in (0, 1):
        acc = np.zeros_like(out)
        for k in range(-r, r + 1):
            acc += np.roll(out, k, axis=axis)
        out = acc / (2 * r + 1)
    return out


def bilinear(img, x, y, wrap=True):
    """Sample img at pixel coordinates (x, y), wrapping (tiling sources) or clamped."""
    h, w = img.shape[:2]
    x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = (x - x0).astype(np.float32), (y - y0).astype(np.float32)
    if wrap:
        x0, y0 = x0 % w, y0 % h
        x1, y1 = (x0 + 1) % w, (y0 + 1) % h
    else:
        x0, y0 = np.clip(x0, 0, w - 1), np.clip(y0, 0, h - 1)
        x1, y1 = np.clip(x0 + 1, 0, w - 1), np.clip(y0 + 1, 0, h - 1)
    if img.ndim == 3:
        fx, fy = fx[:, None], fy[:, None]
    return (img[y0, x0] * (1 - fx) + img[y0, x1] * fx) * (1 - fy) + (img[y1, x0] * (1 - fx) + img[y1, x1] * fx) * fy


def arc_frame(u, v, mid, read, up):
    """Coordinates for lettering on a part that may lie turned, bowed or mirrored in the map: X along its middle line from the line's
    middle, in the reading direction, and Y off it, upwards. u, v: each texel's place in the map, mm; mid: which texels lie on the
    middle line; read, up: any numbers that grow along the reading direction and upwards (a grid's column and row). A line bowed
    by less than 0.02 mm counts as straight. Returns (X, Y, info)."""
    u, v, read, up = (np.asarray(q, np.float64) for q in (u, v, read, up))
    c = np.array([u[mid].mean(), v[mid].mean()])
    D = np.column_stack([u[mid], v[mid]]) - c
    ax = np.linalg.svd(D, full_matrices=False)[2][0]
    a, b = (u - c[0]) * ax[0] + (v - c[1]) * ax[1], (v - c[1]) * ax[0] - (u - c[0]) * ax[1]
    c2, c1, c0 = np.polyfit(a[mid], b[mid], 2)
    a0 = 0.5 * (a[mid].min() + a[mid].max())
    k = 2 * c2
    if abs(k) * np.ptp(a[mid]) ** 2 / 8 < 0.02:
        X, Y, radius = a - a0, b - (c0 + c1 * a), None
    else:
        R = 1 / k                                                     # the arc's lowest point and its centre
        am, bm = -c1 / (2 * c2), c0 - c1 * c1 / (4 * c2)
        s = np.sign(R)
        ang = np.arctan2(a - am, s * (R + bm - b))
        ang -= 0.5 * (ang[mid].min() + ang[mid].max())
        X, Y, radius = abs(R) * ang, s * (abs(R) - np.hypot(a - am, b - bm - R)), round(abs(R), 1)
    sx, sy = np.corrcoef(X, read)[0, 1], np.corrcoef(Y, up)[0, 1]
    if min(abs(sx), abs(sy)) < 0.9:
        raise ValueError(f"lettering frame: X follows the reading direction by {sx:.2f}, Y the upward one by {sy:.2f}")
    X, Y = X * np.sign(sx), Y * np.sign(sy)
    return X, Y, dict(arc_radius_mm=radius, length_mm=round(float(np.ptp(X[mid])), 1), y_mm=[round(float(Y.min()), 1), round(float(Y.max()), 1)])


def decal(path, px_per_mm, X, Y, softness=(0.04, 0.13, 0.45), scale=1.0):
    """A drawn mask (one channel, as it is read) at coordinates X, Y in mm from its middle: one 0..1 layer per softness (mm), e.g. crisp
    letters for the tone, soft-edged ones for a pressed relief and a wide one for the scorch round them. scale: drawn larger."""
    art = load_png(path)[..., 0]
    h, w = art.shape
    pad = int(max(softness) * px_per_mm / scale * 2) + 4
    art = np.pad(art, pad)
    out = []
    for mm in softness:
        r = max(1, round(mm * px_per_mm / scale))
        img = box_blur(box_blur(art, r), r)
        out.append(np.clip(bilinear(img, X / scale * px_per_mm + w / 2 + pad - 0.5, Y / scale * px_per_mm + h / 2 + pad - 0.5, wrap=False), 0, 1))
    return out


def tile_slope_amplitude(src, tile_mm, tilt_deg):
    """Scale for a normalised height source (unit standard deviation, one tile = tile_mm) so that its
    mean surface slope is tilt_deg. Measure a real material's tilt first; leather_red_03 is 2.1 deg."""
    px_mm = tile_mm / src.shape[1]
    gy, gx = np.gradient(src)
    return math.tan(math.radians(tilt_deg)) / float(np.hypot(gx, gy).mean() / px_mm)


def _vnoise(p, seed):
    i = np.floor(p).astype(np.int64)
    f = (p - i).astype(np.float32)
    u = f * f * (3 - 2 * f)

    def h(dx, dy, dz):
        x = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791) ^ (seed * 2654435761)
        x = (x ^ (x >> 13)) * 1274126177
        x = x ^ (x >> 16)
        return (x & 0xFFFF).astype(np.float32) / 32767.5 - 1
    out = 0
    for dx in (0, 1):
        wx = u[:, 0] if dx else 1 - u[:, 0]
        for dy in (0, 1):
            wy = u[:, 1] if dy else 1 - u[:, 1]
            for dz in (0, 1):
                wz = u[:, 2] if dz else 1 - u[:, 2]
                out = out + wx * wy * wz * h(dx, dy, dz)
    return out


def _fbm(p, scale, octaves, seed):
    total, amp, norm = 0, 1.0, 0.0
    for o in range(octaves):
        total = total + amp * _vnoise(p / scale * (2 ** o), seed + o)
        norm += amp
        amp *= 0.5
    return total / norm


NOISE_CHUNK = 1 << 17                                                # points a thread takes at a time: small enough for its cache


def by_chunks(f, p):
    """f over the rows of p, in chunks on all cores (numpy frees the interpreter lock inside its loops). f must
    work point by point; the result is the same as f(p)."""
    if len(p) <= 2 * NOISE_CHUNK:
        return f(p)
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        return np.concatenate(list(pool.map(lambda a: f(p[a:a + NOISE_CHUNK]), range(0, len(p), NOISE_CHUNK))))


def vnoise(p, seed=0):
    """Smooth value noise in [-1, 1] at points p (n, 3), one lattice cell per unit."""
    return by_chunks(lambda q: _vnoise(q, seed), p)


def fbm(p, scale, octaves=3, seed=0):
    """Fractal value noise at 3D points p (use mm), features about `scale` across."""
    return by_chunks(lambda q: _fbm(q, scale, octaves, seed), p)


def _jitter(i, seed):
    out = []
    for c in range(3):
        x = (i[:, 0] * 73856093) ^ (i[:, 1] * 19349663) ^ (i[:, 2] * 83492791) ^ ((seed * 3 + c) * 2654435761)
        x = (x ^ (x >> 13)) * 1274126177
        x = x ^ (x >> 16)
        out.append((x & 0xFFFF).astype(np.float32) / 65536.0)
    return np.stack(out, 1)


def _cell_edges(q, seed):
    """Distance (cell units) from points q (n, 3; cell units) to the nearest wall of a Voronoi tiling with one random
    point per unit cell: the nearest point first, then the nearest bisecting plane to any other of the 27."""
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    rel, best, r1 = [], np.full(len(q), np.inf, np.float32), np.zeros((len(q), 3), np.float32)
    for o in np.ndindex(3, 3, 3):
        o = np.array(o) - 1
        r = o + _jitter(i + o, seed) - f
        d = (r * r).sum(1)
        near = d < best
        best, r1 = np.where(near, d, best), np.where(near[:, None], r, r1)
        rel.append((r, d))
    edge = np.full(len(q), np.inf, np.float32)
    for r, d in rel:
        span = np.sqrt(((r - r1) ** 2).sum(1))
        e = (d - best) / (2 * np.maximum(span, 1e-6))
        edge = np.where(span > 1e-6, np.minimum(edge, e), edge)
    return edge


def crackle(p, cell, seed=0, warp=((0.22, 1.0), (0.025, 0.12))):
    """Distance (mm) from 3D points p (mm) to the nearest crack of a network of cells about `cell` mm across: the walls
    of a Voronoi tiling cut by the surface, so the cracks close into polygons as a dried finish's do. warp bends the
    walls: (amplitude, feature size), both in cells, of value noise added to the position; the first sways each wall,
    the second gives it a crack's small kinks. Turn the distance into a line of your width (exp(-(d / half)^2)) and
    break it with noise where the network shouldn't close. Mosh Pit boots: 24 mm cells and 9 mm in the worn places
    (texture_mosh_pit_boots.py)."""
    def one(x):
        q = x / cell
        for a, size in warp:
            q = q + a * np.stack([_fbm(x, size * cell, 2, seed * 7 + 11 * c + int(size * 100)) for c in range(3)], 1)
        return _cell_edges(q, seed) * cell
    return by_chunks(one, np.asarray(p, np.float32))


def leather_wear(p, zone, cell, seed=0, crack_seed=1, fine_cell=7.0, half=0.30, fine_half=0.20,
                 weights=(1.0, 0.75, 1.0), fleck=(0.6, 0.42, 0.75), scuff_amp=0.8, fine_zone=(0.5, 0.5),
                 main_zone=None):
    """Black leather whose finish has worn through: (crack, scuff), each 0..1, at 3D points p (mm). zone (0..1) is how
    much each point rubs (a toe, an edge, a bend). Three marks, as the Mosh Pit boots carry them (texture_mosh_pit_boots.py,
    images 12-14 of that outfit):
    - cracks: a network of cells about `cell` mm across (crackle), broken where noise says and uneven in strength, and
      a finer one of `fine_cell` mm, stronger where zone is (fine_zone: its share at zone 0 and the rest at zone 1);
      main_zone (lo, hi) keeps the main network to where zone passes lo;
    - flecks: fine pale specks in the grain everywhere (fleck: amplitude and the noise's smoothstep), more where it rubs;
    - scuffs: the finish rubbed off in mottled patches, never a solid pale area (scuff_amp x zone).
    crack is the largest of the main network, the fine one and the flecks, each times its `weights` entry. Seeds: the
    noise uses seed + 21..34, the networks crack_seed and crack_seed + 1. Boots: cell 20, defaults; the top's belt
    (12 mm cells only where it bends): weights (0.7, 0.45, 0.7), fleck (0.5, 0.45, 0.78), scuff 0.7, fine_zone (0.3,
    0.7), main_zone (0.45, 0.85). Carve crack into the height a little (0.04 mm) and give both the pale wear channel."""
    p = np.asarray(p, np.float32)
    blot = smoothstep(0.0, 0.5, fbm(p, 3.5, 3, seed + 31) + 0.5 * fbm(p, 12.0, 2, seed + 32) + 0.6 * (zone - 0.5))
    scuff = scuff_amp * zone * blot * (0.6 + 0.4 * smoothstep(-0.3, 0.3, fbm(p, 1.2, 2, seed + 33)))
    fl = fleck[0] * smoothstep(fleck[1], fleck[2], fbm(p, 1.0, 2, seed + 34)) * (0.35 + 0.65 * zone)
    dm = crackle(p, cell, seed=crack_seed)
    strength = 0.6 + 0.4 * smoothstep(-0.3, 0.4, fbm(p, 15.0, 2, seed + 23))
    if main_zone is not None:
        strength = strength * smoothstep(main_zone[0], main_zone[1], zone)
    main = np.exp(-(dm / half) ** 2) * smoothstep(-0.35, 0.1, fbm(p, 30.0, 2, seed + 21)) * strength
    df = crackle(p, fine_cell, seed=crack_seed + 1)
    fine = (np.exp(-(df / fine_half) ** 2) * smoothstep(-0.1, 0.35, fbm(p, 18.0, 2, seed + 22))
            * (fine_zone[0] + fine_zone[1] * zone)).astype(np.float32)
    crack = np.clip(np.maximum.reduce([weights[0] * main, weights[1] * fine, weights[2] * fl]), 0, 1)
    return crack, scuff


def aged_metal(p, ao, tone, rough, seed=0):
    """Aged silver or brass hardware at 3D points p (mm) with baked ambient occlusion ao: grime in the recesses and in
    patches, small pits. Returns (tone, height mm, metalness, roughness, grime). The Mosh Pit boots' buckles
    (texture_mosh_pit_boots.py; their tone 0.85, roughness 0.30); noise seeds seed .. seed + 3."""
    p = np.asarray(p, np.float32)
    grime = np.clip(0.75 * (1 - ao) + 0.35 * smoothstep(0.1, 0.7, fbm(p, 2.5, 3, seed + 1)), 0, 1)
    pits = smoothstep(0.45, 0.7, fbm(p, 0.35, 2, seed + 2))
    t = tone * (1 + 0.04 * fbm(p, 1.5, 2, seed)) * (1 - 0.65 * grime) * (1 - 0.35 * pits)
    H = 0.006 * fbm(p, 0.6, 2, seed + 3) - 0.03 * pits
    return t, H, 1.0 - 0.6 * grime, rough + 0.35 * grime + 0.2 * pits, grime


def mirror_safe(p, band=12.0):
    """Points (mm, x across the mirror line) for a height pattern on halves that share UVs: x becomes |x|, eased
    to zero slope over `band` mm from x = 0 (x^2 / 2band inside, |x| - band/2 beyond). The mirrored half reuses
    the left half's texels, so a height field with any slope across x = 0 meets its own mirror image there in a
    V-shaped crease, which the game draws as a line down the centre. Feed every pattern computed from 3D
    position (wrinkles, fans, gathers) these points instead. Aerobics 1.0.0.2: the crotch fan's abs(x) and the
    wrinkles left 3-9 deg creases on the mirror line, seen in game as a line down the seat (handbook 2026-11-22)."""
    p = np.array(p, np.float32, copy=True)
    a = np.abs(p[:, 0])
    p[:, 0] = np.where(a < band, a * a / (2 * band), a - band / 2)
    return p


def closing_dots(px, edge_a, edge_b, tpm, spacing, diameter, apex=None, soft=0.6, symmetry=90.0):
    """Polka dots that close round a flared piece cut at one seam (a circle skirt, a flared sleeve, a cone hat), whole and in
    step across the seam. Laid flat, such a piece is a slice of a ring, and one straight lattice meets itself across the seam
    turned by the slice's angle: unless that is a multiple of the lattice's own symmetry (90 degrees for a square one), the dots
    there come out cut or doubled (Sock Hop's 166-degree skirt, handbook 2026-11-25). So the lattice is laid in bent
    coordinates: round the apex the angle is stretched by one constant factor until the slice is a multiple of `symmetry`, and
    the two edges, each measured at every radius, become the slice's two straight sides. A square lattice turned 45 degrees
    to the slice's middle line, with a point at the apex, then maps onto itself by the turn that carries one edge onto the
    other. Each dot is drawn round on the map from its centre taken back through the bend, so only the spacing round the
    piece changes, by the factor (8 % on Sock Hop), and the mean spacing stays `spacing`.
    px (n, 2): map positions (px). edge_a, edge_b (m, 2): the seam's matched points, the same places on the cloth seen from
    each edge (px), from waist to hem. tpm: texels a mm. spacing, diameter: mm. apex: the slice's centre (px), by default the
    centre of the turn that best carries edge a onto edge b. (Where the edges' best lines cross is no good: they meet at about
    17 degrees, so their few-mm bows put that point 32 px off the pattern's mirror line, and the edges' radii 26 mm apart.)
    Returns the dots' coverage (n,) and info."""
    ea, eb = np.asarray(edge_a, np.float64), np.asarray(edge_b, np.float64)
    if apex is None:                                            # the best turn's centre (Kabsch in 2D, a proper turn)
        ca, cb = ea.mean(0), eb.mean(0)
        u_, _, vt = np.linalg.svd((ea - ca).T @ (eb - cb))
        rot = vt.T @ np.diag([1.0, np.sign(np.linalg.det(vt.T @ u_.T))]) @ u_.T
        apex = np.linalg.solve(np.eye(2) - rot, cb - rot @ ca)
    apex = np.asarray(apex, np.float64)
    ma, mb = ea.mean(0) - apex, eb.mean(0) - apex
    mid = math.atan2(*(ma / np.linalg.norm(ma) + mb / np.linalg.norm(mb))[::-1])     # the slice's middle direction

    def polar(p):
        q = (np.asarray(p, np.float64) - apex) / tpm
        th = np.arctan2(q[:, 1], q[:, 0]) - mid
        return np.hypot(q[:, 0], q[:, 1]), (th + np.pi) % (2 * np.pi) - np.pi
    ra, ta = polar(ea)
    rb, tb = polar(eb)
    if ta.mean() > tb.mean():                                   # a on the negative side
        ra, ta, rb, tb = rb, tb, ra, ta
    rm = (ra + rb) / 2
    o = np.argsort(rm)
    rm, ta, tb, dr = rm[o], ta[o], tb[o], (rb - ra)[o]

    def A(r):
        return np.interp(r, rm, ta)

    def S(r):
        return np.interp(r, rm, tb - ta)

    def D(r):
        return np.interp(r, rm, dr)
    span = float((tb - ta).mean())
    alpha = math.radians(symmetry) * max(1, round(math.degrees(span) / symmetry))
    k = span / alpha                                            # map arc per bent arc, round the piece
    a = spacing / math.sqrt((k * k + 1) / 2)                    # the lattice's step in bent mm: the mean spacing on the cloth is `spacing`

    r, th = polar(px)
    s = (th - A(r)) / S(r)                                      # 0 on edge a, 1 on edge b
    rho = r - (s - 0.5) * D(r)                                  # the two edges' radii, which differ by the mirror fit's error, made one
    phi = alpha * (s - 0.5)
    q0, q1 = rho * np.cos(phi), rho * np.sin(phi)               # bent coordinates: q0 out along the middle line, q1 round
    u, v = (q0 + q1) / (a * math.sqrt(2)), (q0 - q1) / (a * math.sqrt(2))
    best = np.full(len(r), np.inf)
    x, y = r * np.cos(th), r * np.sin(th)
    for du in (0, 1):
        for dv in (0, 1):
            uc, vc = np.floor(u) + du, np.floor(v) + dv
            c0, c1 = a * (uc + vc) / math.sqrt(2), a * (uc - vc) / math.sqrt(2)
            pc, fc = np.hypot(c0, c1), np.arctan2(c1, c0)
            sc = fc / alpha + 0.5
            rc = pc.copy()
            for _ in range(3):
                rc = pc + (sc - 0.5) * D(rc)
            tc = A(rc) + sc * S(rc)
            best = np.minimum(best, np.hypot(x - rc * np.cos(tc), y - rc * np.sin(tc)))
    cover = np.clip((diameter / 2 - best) / soft + 0.5, 0, 1)
    info = dict(apex_px=[round(float(c), 1) for c in apex], slice_deg=round(math.degrees(span), 2), bent_to_deg=round(math.degrees(alpha), 1),
                stretch_round_percent=round(100 * (1 / k - 1), 2), step_mm=round(a, 2), pairs=len(ea),
                edge_radius_mismatch_mm=round(float(np.abs(dr).max()), 2),
                edge_angle_deg=[round(float(np.degrees(ta.min())), 2), round(float(np.degrees(tb.max())), 2)])
    return cover.astype(np.float32), info


def drape_wrinkles(p, amp, along=90.0, across=28.0, warp=30.0, warp_scale=150.0, seed=0, axis=None):
    """Faint, long wrinkles over a whole garment: height (mm) at 3D points p (mm), so they run on across UV
    seams and islands. Value-noise fbm stretched `along` mm round the body (x and y) and `across` mm up it (z),
    then bent by a low-frequency warp of `warp` mm over `warp_scale` mm, so they wander into diagonals instead of
    running in rings. Scaled so that 95 % of |height| is under `amp`. Woven and knit cloth that only has folds
    where the body bends looks pressed; Skirbie's Dolphin Shorts carry wrinkles like these over every panel
    (back +-0.7 mm, waistband +-0.9 mm; docs/third-party-mod-study.md "Soft cloth folds").
    axis: the "up" direction instead of z, one unit vector (3,) or one per point (n, 3) that turns smoothly (a limb's
    axis bending through the elbow), for rings round a limb: a cuff's or a wrap's folds (Mosh Pit wraps)."""
    p = np.asarray(p, np.float32)
    w = np.stack([fbm(p, warp_scale, 2, seed + 1), fbm(p, warp_scale, 2, seed + 2),
                  fbm(p, warp_scale, 2, seed + 3)], 1) * warp
    if axis is None:
        q = (p + w) / np.array([along, along, across], np.float32)
    else:
        A = np.broadcast_to(np.asarray(axis, np.float32), p.shape)
        v = p + w
        vA = np.einsum("ij,ij->i", v, A)[:, None]
        q = ((v - vA * A) / along + vA * A / across).astype(np.float32)
    h = fbm(q, 1.0, 3, seed)
    return h / max(float(np.percentile(np.abs(h), 95)), 1e-6) * amp


def fan_folds(p, anchor, axis, depth, spacing=48.0, r0=100.0, bend=0.3, length=120.0, start=(40.0, 80.0),
              warp=8.0, seed=0):
    """Soft drag folds fanning out from an anchor where the cloth is pulled (a crotch, a clip, an armpit, a
    knot): height (mm) at 3D points p (mm). In the plane across `axis`, r is the distance from the anchor and
    theta the angle round it from the first in-plane axis (axis x z, or x when the axis is near z). Ridges
    follow constant u = theta * r0 * (r / r0) ** bend: `spacing` mm apart at r0. With bend 0 they run straight
    out from the anchor and fan apart; toward bend 1 they keep their spacing and curve toward theta 0 as they
    go (from a crotch: up, then out toward the hip). Each ridge is a cosine, `depth` mm from ridge to valley. It fades in and out along its length (noise
    over `length` mm, so neighbours end at different places) and fades in over `start` mm from the anchor, so
    nothing pinches there. `warp` mm of low-frequency noise keeps neighbours from running parallel.
    Skirbie's Dolphin Shorts' front carries folds like these, 48 mm apart and -2.4..+2.1 mm high
    (docs/third-party-mod-study.md "Soft cloth folds")."""
    p = np.asarray(p, np.float32)
    ax = np.asarray(axis, np.float32)
    ax = ax / np.linalg.norm(ax)
    e1 = np.cross(ax, [0.0, 0.0, 1.0] if abs(ax[2]) < 0.9 else [1.0, 0.0, 0.0]).astype(np.float32)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    v = p - np.asarray(anchor, np.float32)
    x, y = v @ e1, v @ e2
    r = np.hypot(x, y)
    u = np.arctan2(y, x) * r0 * (np.maximum(r, 1.0) / r0) ** bend + warp * fbm(p, 60.0, 2, seed + 1)
    ridge = np.cos(2 * np.pi * u / spacing)
    q = np.stack([u / spacing, r / length, np.zeros_like(r)], 1).astype(np.float32)
    env = smoothstep(-0.15, 0.45, fbm(q, 1.0, 2, seed))
    return (0.5 * depth * ridge * env * smoothstep(start[0], start[1], r)).astype(np.float32)


def smooth3d(p, v, cell=6.0, sigma=12.0):
    """A smooth version of per-point values v at 3D points p (mm): splatted on a voxel grid of `cell` mm,
    Gaussian-blurred (sigma mm, normalised by the splatted weight) and read back trilinearly. It never looks at
    the UV layout, so it runs on across UV seams and islands. Use it for anything that must not step where a
    per-point lookup changes its source, such as a fold's valley depth between folds of different depths."""
    p = np.asarray(p, np.float64)
    v = np.asarray(v, np.float64)
    r = int(np.ceil(3 * sigma / cell))
    lo = p.min(0) - (r + 1) * cell
    g = (p - lo) / cell
    i0 = np.floor(g).astype(np.int64)
    f = g - i0
    shape = tuple(int(s) for s in i0.max(0) + r + 3)
    corners = []
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * \
                    (f[:, 2] if dz else 1 - f[:, 2])
                flat = np.ravel_multi_index((i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz), shape)
                corners.append((flat, w))
    n = int(np.prod(shape))
    S = sum(np.bincount(fl_, w_ * v, n) for fl_, w_ in corners).reshape(shape)
    W = sum(np.bincount(fl_, w_, n) for fl_, w_ in corners).reshape(shape)
    x = np.arange(-r, r + 1) * cell
    k = np.exp(-x * x / (2 * sigma * sigma))
    k /= k.sum()
    for ax in range(3):
        S = np.apply_along_axis(np.convolve, ax, S, k, mode="same")
        W = np.apply_along_axis(np.convolve, ax, W, k, mode="same")
    F = (S / np.maximum(W, 1e-12)).ravel()
    return sum(w_ * F[fl_] for fl_, w_ in corners).astype(np.float32)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def stitch(d, s, offset, pitch, width, duty=0.62, hole_r=0.28):
    """A running stitch row at `offset` mm from a line (d: distance to it, s: arc length along it, mm):
    thread (0..1) and needle holes (0..1). Pitch 3-4 mm and width 0.5-0.75 mm read as leatherwork at
    4096 on boots."""
    d = np.where(np.isfinite(d), d, 1e3)
    a = (d - offset) / (width / 2)
    ph = np.mod(s / pitch, 1.0)
    dash = np.clip(np.sin(np.pi * np.clip(ph / duty, 0, 1)), 0, 1) ** 0.35   # sin(pi) can round below 0
    thread = np.sqrt(np.clip(1 - a * a, 0, 1)) * dash
    along = (ph - (1 + duty) / 2) * pitch
    hole = np.exp(-(along ** 2 + (d - offset) ** 2) / hole_r ** 2)
    return thread.astype(np.float32), hole.astype(np.float32)


# ------------------------------------------------------------------------------------- knits

def v_stitches(w, r, wmm, rmm, plump=None):
    """Stocking-stitch knit at wale coordinate w and row coordinate r (in stitches): the yarn's height 0..1. Each
    stitch is two legs leaning into a V; legs of the rows above and below overlap it. Each leg's profile is
    (1 - q)^2 over its ellipse (q the squared elliptical radius): it eases out at the rim, where a round sqrt dome
    rises vertically and drew 196 height steps (the Aerobics leg warmers, 2026-11-23). plump(wale, row) scales each
    leg by its own stitch's yarn thickness: scaling by the texel's cell stepped where a neighbouring row's leg
    reaches in."""
    fw = (w - np.floor(w) - 0.5) * wmm
    best = np.zeros(len(w), np.float32)
    la = 0.62 * math.hypot(0.40 * wmm, 1.2 * rmm)
    lc = 0.21 * wmm
    for dr in (-1.0, 0.0, 1.0):
        y = (r - np.floor(r) - 0.5 + dr) * rmm
        gain = 1.0 if plump is None else plump(np.floor(w), np.floor(r) - dr)
        for side in (-1.0, 1.0):
            ax = np.array([side * 0.40 * wmm, 1.2 * rmm])
            ax /= np.linalg.norm(ax)
            dx, dy = fw - side * 0.24 * wmm, y
            along = dx * ax[0] + dy * ax[1]
            across = -dx * ax[1] + dy * ax[0]
            best = np.maximum(best, gain * np.clip(1 - (along / la) ** 2 - (across / lc) ** 2, 0, 1) ** 2)
    return best


def plain_weave(a, b, pitch, share=0.72, lift=0.35, sub=0.25):
    """A plain (tabby) weave drawn at points (a, b), mm on the cloth, warp along a and weft along b, `pitch` mm between
    threads both ways: (height 0..1, gap 0..1). Each thread is a dome `share` of the pitch wide that rises over the
    threads it crosses and dips under the next (lift: its height where it passes under, as a share of 1); gap is 1
    between the threads, where an open weave shows the layer under it. Each value is the mean of four points `sub`
    of a pitch apart, so a pitch of four texels doesn't alias (draw it no finer than that). Real gauze and bandage
    cotton have threads about 0.5-1 mm apart; the Mosh Pit wrap's strips draw them 1.41 mm apart, four texels at
    2,834 texels/m."""
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    h = np.zeros(len(a))
    g = np.zeros(len(a))
    for da, db in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        x = a / pitch + 0.5 * sub * da
        y = b / pitch + 0.5 * sub * db
        i, j = np.floor(x), np.floor(y)
        fx, fy = x - i - 0.5, y - j - 0.5
        warp_ = np.clip(1 - (fy / (0.5 * share)) ** 2, 0, 1)            # across warp thread j (at b = (j + 0.5) pitch)
        weft_ = np.clip(1 - (fx / (0.5 * share)) ** 2, 0, 1)            # across weft thread i
        over_w = 0.5 + 0.5 * np.cos(np.pi * (x - 0.5) + np.pi * j)      # warp j over weft i where i + j is even
        over_f = 0.5 - 0.5 * np.cos(np.pi * (y - 0.5) + np.pi * i)
        h += np.maximum(np.sqrt(warp_) * (lift + (1 - lift) * over_w), np.sqrt(weft_) * (lift + (1 - lift) * over_f))
        g += (1 - smoothstep(0.0, 0.35, warp_)) * (1 - smoothstep(0.0, 0.35, weft_))
    return (h / 4).astype(np.float32), (g / 4).astype(np.float32)


def herringbone(a, b, pitch, column, sub=0.25):
    """A herringbone twill drawn at points (a, b), mm on a tape, a along it: diagonal ribs `pitch` mm apart (measured
    along a), turning back every `column` mm across the tape, so the ribs meet in V's along lines that run down the tape
    (as herringbone twill tape is woven). Height 0..1, the mean of four points `sub` of a pitch apart."""
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    h = np.zeros(len(a))
    for da, db in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        x = a + 0.5 * sub * pitch * da
        y = b + 0.5 * sub * pitch * db
        m = column - np.abs(np.mod(y, 2 * column) - column)            # mirrored every column: the ribs turn back
        h += 0.5 + 0.5 * np.cos(2 * np.pi * (x + m) / pitch)
    return (h / 4).astype(np.float32)


def purl_bumps(w, r, wmm, rmm):
    """Reverse stocking stitch: rounded bumps across each wale, half a row apart."""
    fw = (w - np.floor(w) - 0.5) * wmm
    best = np.zeros(len(w), np.float32)
    for dr in (-0.5, 0.5):
        y = (r - np.floor(r) - 0.5 + dr) * rmm
        best = np.maximum(best, np.clip(1 - (fw / (0.48 * wmm)) ** 2 - (y / (0.32 * rmm)) ** 2, 0, 1) ** 2)
    return best


def rib_knit(w, r, wmm, rmm, rib_share, seed=403):
    """A 1x1 rib at wale coordinate w and row coordinate r (in stitches; wales wmm apart, rows rmm): knit wales
    (V stitches, w near an odd half) stand, purl wales (bumps) sink by 2 x rib_share. The yarn's thickness varies
    stitch to stitch (seed). Returns the height (0..1 units, before the caller's scale and any fuzz) and a 0..1
    shade (yarn tops light, valleys dark). The rib repeats every two wales: a ring closes on its seam only with an
    even number of wales round it. The Aerobics leg warmers' worsted rib (wales 5.16 mm, rows 3.4 mm, rib_share
    0.45, scaled to an 11 deg mean NM tilt) passed in game (1.0.0.11)."""
    knit_w = 0.5 + 0.5 * np.cos(np.pi * (w - 0.5))                  # 1 on a knit wale's centre, 0 on a purl's

    def plump(wi, ri):                                              # stitch to stitch, the yarn varies
        cell = np.stack([wi + 0.5, ri + 0.5, np.zeros_like(wi)], 1).astype(np.float32) * 0.731
        return 1 + 0.14 * vnoise(cell, seed)
    legs = v_stitches(w, r, wmm, rmm, plump)
    bumps = purl_bumps(w, r, wmm, rmm)
    stitch = knit_w * legs + (1 - knit_w) * 0.55 * bumps
    h = stitch + rib_share * 2.0 * (knit_w - 1)
    shade = np.clip(0.30 + 0.70 * stitch, 0, 1) * (0.80 + 0.20 * knit_w)
    return h, shade


# ------------------------------------------------------------------------------------- pile and fuzz

def hash01(seed, *keys):
    """Uniform floats in [0, 1) from integer keys (arrays broadcast), the same on every machine: a splitmix64 mix."""
    shape = np.broadcast(*[np.asarray(k) for k in keys]).shape if keys else ()
    with np.errstate(over="ignore"):
        h = np.full(shape, np.uint64(seed) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(1), np.uint64)
        for k in keys:
            h = h ^ (np.asarray(k).astype(np.int64).astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15)
                     + (h << np.uint64(6)) + (h >> np.uint64(2)))
            h = (h ^ (h >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
            h = (h ^ (h >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
            h = h ^ (h >> np.uint64(31))
    return (h >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def fur_tufts(x, a, period, across=2.6, along=4.2, length=(8.0, 12.0), width=(1.3, 1.9), bend=1.0, rise=0.04,
              dome=0.18, fibres=3.0, ramp=1.0, root=0.12, turn=18.0, clump=9.0, jitter=6.0, seed=0):
    """Long-pile fur (faux-fur trims, collars, cuffs) as overlapping tufts lying along +a, the pile's direction, with x
    across it (both mm of cloth). Each tuft roots on a jittered lattice (`across` x `along` mm, alternate columns half a
    step apart), runs `length` mm, tapers from `width` mm (half width) at its root to a point, bends sideways by up to
    `bend` mm at its tip and rises from the base at `rise` mm a mm, so a tuft rooted further back lies over those it
    reaches, as fur shingles. Its sides ease down over `ramp` of its half width and its root over `root` of its length,
    so the height is continuous (a tuft that started at full height drew a step at every root, and 0.45 of the width
    with rise 0.2 gave a 41 deg mean NM tilt, Sock Hop collar). Tufts lean off the pile's line by up to `turn` degrees,
    together over about `clump` mm (a smooth field), plus `jitter` degrees each: straight tufts read as a brush. x repeats
    every `period` mm (a closed ring takes a whole number of columns; pass a large period for an open piece). Returns,
    per point: height (mm, 0 on the bare base between tufts), v (the top tuft's 0 root .. 1 tip, -1 on bare base),
    cover (0..1, the top tuft's own body, soft at its sides) and streaks (-1..1, its fibres, which run together at its
    tip). Sock Hop collar, 2026-11-25: the curly teddy scan read in game as plaster."""
    x = np.asarray(x, np.float64)
    a = np.asarray(a, np.float64)
    n = len(x)
    ncol = max(1, int(round(period / across)))
    cs = period / ncol
    R = period / (2 * math.pi)
    top = np.zeros(n, np.float64)
    V = np.full(n, -1.0)
    C = np.zeros(n)
    S = np.zeros(n)
    p0 = np.floor(x / cs).astype(np.int64)
    reach = int(math.ceil(length[1] / along)) + 1
    lean = math.sin(math.radians(min(turn + jitter, 89.0)))
    side = int(math.ceil((width[1] + bend + length[1] * lean) / cs)) + 1
    for dp in range(-side, side + 1):
        p = p0 + dp
        pk = np.mod(p, ncol)
        shift = (pk % 2) * 0.5 * along
        q0 = np.floor((a - shift) / along).astype(np.int64)
        for dq in range(reach + 1):
            q = q0 - dq

            def r(k):
                return hash01(seed, pk, q, k)
            xr = (p + 0.5 + 0.6 * (r(0) - 0.5)) * cs
            ar = (q + 0.5 + 0.5 * (r(1) - 0.5)) * along + shift
            L = length[0] + (length[1] - length[0]) * r(2)
            # cheap reject: a tuft can't reach a point further than its length from its root
            near = (np.abs(a - ar) < L + width[1]) & (np.abs(x - xr) < L * lean + width[1] + bend)
            if not near.any():
                continue
            phi = 2 * math.pi * xr / period
            field = vnoise(np.stack([R * np.cos(phi), R * np.sin(phi), ar], 1) / clump, seed + 7)
            th = np.radians(turn * field + jitter * (2 * r(6) - 1))
            ct, st = np.cos(th), np.sin(th)
            da, dx = a - ar, x - xr
            al = da * ct + dx * st                          # along the tuft
            v = al / L
            inside = near & (v >= 0) & (v < 1)
            if not inside.any():
                continue
            vc = np.clip(v, 0, 1)
            w0 = width[0] + (width[1] - width[0]) * r(3)
            lat = -da * st + dx * ct - bend * (2 * r(4) - 1) * vc ** 2
            w = w0 * (1 - vc ** 1.5) ** 0.7
            u = lat / np.maximum(w, 1e-4)
            e = np.clip((1 - np.abs(u)) / ramp, 0, 1)
            e = e * e * (3 - 2 * e) * inside
            sr = np.clip(vc / root, 0, 1)
            e = e * sr * sr * (3 - 2 * sr)
            h = e * (rise * al + dome * w0)
            win = h > top
            top = np.where(win, h, top)
            V = np.where(win, vc, V)
            C = np.where(win, e, C)
            S = np.where(win, np.cos(np.pi * fibres * u + 2 * np.pi * r(5)), S)
    return top.astype(np.float32), V.astype(np.float32), C.astype(np.float32), S.astype(np.float32)


def fibre_haze(u, v, cell=2.5, per_cell=2, length=(1.5, 4.5), width=0.30, seed=0):
    """Stray fibres lying on a fuzzy knit (angora, mohair): short straight hairs at random angles, `per_cell` in each
    `cell` mm square, as 0..1 coverage at points (u, v), mm on the map. Keep `width` at least half a texel, or the hairs
    break into dots. The longest hair must be under twice `cell`."""
    u = np.asarray(u, np.float64)
    v = np.asarray(v, np.float64)
    out = np.zeros(len(u))
    i0, j0 = np.floor(u / cell).astype(np.int64), np.floor(v / cell).astype(np.int64)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ci, cj = i0 + di, j0 + dj
            for k in range(per_cell):
                cx = (ci + hash01(seed, ci, cj, 4 * k)) * cell
                cy = (cj + hash01(seed, ci, cj, 4 * k + 1)) * cell
                th = 2 * np.pi * hash01(seed, ci, cj, 4 * k + 2)
                half = 0.5 * (length[0] + (length[1] - length[0]) * hash01(seed, ci, cj, 4 * k + 3))
                dx, dy = u - cx, v - cy
                c, s = np.cos(th), np.sin(th)
                t = np.clip(dx * c + dy * s, -half, half)
                d = np.hypot(dx - t * c, dy - t * s)
                taper = np.sqrt(np.clip(1 - (t / half) ** 2, 0, 1))
                out = np.maximum(out, np.exp(-(d / width) ** 2) * taper)
    return out.astype(np.float32)


# ------------------------------------------------------------------------------------- encode

def check_finite(**arrays):
    for name, arr in arrays.items():
        if not np.isfinite(arr).all():
            raise RuntimeError(f"{name}: {int((~np.isfinite(arr)).sum())} texels are not finite")


def height_steps(size, idx, H, P, max_slope=1.0, near_mm=0.5):
    """Where the height field steps: neighbouring texels (along U or V) that lie within near_mm of each other
    in 3D but differ in height by more than max_slope times that distance (1.0 = 45 deg). Returns their texel
    indexes (positions in idx). A step draws a thin hard line in the NM, which a fold, wrinkle or seam field
    should never do; on Dorothy's v4 shorts a nearest-curve fold field drew Y-shaped lines this way while
    every other check passed (references/folds.md, failure-modes.md). Stitch holes and threads are steep on
    purpose, so read the count per piece and region against the features there."""
    pos = np.full(size * size, -1, np.int64)
    pos[idx] = np.arange(len(idx))
    out = []
    for step in (1, size):
        nb = pos[np.clip(idx + step, 0, size * size - 1)]
        i = np.flatnonzero(nb >= 0)
        j = nb[i]
        dist = np.linalg.norm(P[i] - P[j], axis=1) * 1000
        ok = (dist < near_mm) & (dist > 0)
        i, j, dist = i[ok], j[ok], dist[ok]
        bad = np.abs(H[i] - H[j]) > max_slope * dist
        out.append(i[bad])
    return np.unique(np.concatenate(out))


def height_to_normal(size, idx, H, P, texel_m):
    """Tangent-space normals (n, 3) along +U columns and +V rows from per-texel height H (mm), using
    the 3D distance between neighbouring texels (P, m) as the run, so island borders and texel-density
    changes don't create false slopes. texel_m: per-texel texel size in metres (1 / texels per metre)."""
    valid = np.zeros(size * size, bool)
    valid[idx] = True
    valid = valid.reshape(size, size)
    Hf = np.zeros(size * size, np.float32)
    Hf[idx] = H / 1000                                                   # metres
    Hf = Hf.reshape(size, size)
    Pf = np.zeros((size * size, 3), np.float32)
    Pf[idx] = P
    Pf = Pf.reshape(size, size, 3)
    Tf = np.zeros(size * size, np.float32)
    Tf[idx] = texel_m
    Tf = Tf.reshape(size, size)

    def slope(axis):
        fh = np.roll(Hf, -1, axis) - Hf
        bh = Hf - np.roll(Hf, 1, axis)
        fd = np.linalg.norm(np.roll(Pf, -1, axis) - Pf, axis=2)
        bd = np.linalg.norm(Pf - np.roll(Pf, 1, axis), axis=2)
        f = np.roll(valid, -1, axis) & (fd < 3 * Tf) & (fd > 0)
        b = np.roll(valid, 1, axis) & (bd < 3 * Tf) & (bd > 0)
        num = np.where(f & b, fh + bh, np.where(f, fh, np.where(b, bh, 0)))
        den = np.where(f & b, fd + bd, np.where(f, fd, np.where(b, bd, 1)))
        return (num / den)[valid]
    su, sv = slope(1), slope(0)                                         # +U columns, +V rows
    del Pf, Hf, Tf
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    return nrm


def tilt_degrees(nrm):
    """Per-texel tilt of a tangent-space normal from flat. Report its mean per material: 2-4 deg reads
    as fine leather grain, 6-8 deg as rubber or braid; much more looks noisy in game."""
    return np.degrees(np.arccos(np.clip(nrm[:, 2], -1, 1)))


def fill_index(valid, steps):
    """Index of a nearby valid texel for every texel within `steps` of one (-1 beyond)."""
    near = np.where(valid, np.arange(valid.size, dtype=np.int32).reshape(valid.shape), -1).astype(np.int32)
    for _ in range(steps):
        empty = near < 0
        if not empty.any():
            break
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            nb = np.roll(near, (dy, dx), axis=(0, 1))
            take = empty & (nb >= 0)
            near[take] = nb[take]
            empty &= ~take
    return near


class Atlas:
    """Covered texels of a size x size map and the gutter fill: every texel within `steps` of an island
    takes its nearest island texel's value (mip levels then blend like colours, not with the default).
    full(values, default) spreads per-texel values to the whole map."""

    def __init__(self, size, idx, steps=24):
        self.size, self.idx = size, idx
        valid = np.zeros(size * size, bool)
        valid[idx] = True
        near = fill_index(valid.reshape(size, size), steps).ravel()
        pos = np.full(size * size, -1, np.int64)
        pos[idx] = np.arange(len(idx))
        self.src = np.where(near >= 0, pos[np.maximum(near, 0)], -1)

    def far(self):
        """Texels beyond the gutter fill, as a (size, size) mask."""
        return (self.src < 0).reshape(self.size, self.size)

    def full(self, values, default):
        values = np.asarray(values, np.float32)
        out = np.empty((self.size * self.size,) + values.shape[1:], np.float32)
        out[:] = default
        hit = self.src >= 0
        out[hit] = values[self.src[hit]]
        return out.reshape((self.size, self.size) + values.shape[1:])

    def clear_block(self, block=160, step=32):
        """(x, y) of a block x block square wholly beyond the gutters, searched from the top-right
        corner (y counts from the bottom, V = 0). The alpha-tested shaders need some see-through texels
        (the builder's cut-out check wants 0.1%, with colour under them): 160 px is 0.15% at 4096."""
        far = self.far()
        integral = np.pad(far.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        B, S = block, self.size
        for y0 in list(range(S - B, -1, -step)):
            for x0 in list(range(S - B, -1, -step)):
                if integral[y0 + B, x0 + B] - integral[y0, x0 + B] - integral[y0 + B, x0] + integral[y0, x0] == B * B:
                    return x0, y0
        return None


def free_block(size, idx, block, gutter=24, step=16):
    """(x, y) of a block x block square at least `gutter` texels (chessboard, wrapping as a tiling sampler does)
    from every covered texel, searched from the top-right corner like Atlas.clear_block; None if there is none.
    Atlas.clear_block reads Atlas.far(), what lies beyond the gutter fill's reach, and the fill reaches several
    texels a step (it updates in place) and wraps round the edges: on the Aerobics footwear's densely packed atlas
    (69% fill, 8 px margins) 1.0% of the map was beyond a 24-step fill but 7.8% was over 24 texels from an island,
    and clear_block found no block at all (2026-11-23). Use this when clear_block returns None."""
    cov = np.zeros(size * size, bool)
    cov[idx] = True
    near = cov.reshape(size, size)
    for _ in range(gutter):
        prev = near.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            near |= np.roll(prev, (dy, dx), axis=(0, 1))
    far = ~near
    integral = np.pad(far.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    B = block
    for y0 in list(range(size - B, -1, -step)) + [0]:
        for x0 in list(range(size - B, -1, -step)) + [0]:
            if integral[y0 + B, x0 + B] - integral[y0, x0 + B] - integral[y0 + B, x0] + integral[y0, x0] == B * B:
                return x0, y0
    return None


def encode_maps(atlas, tone, nrm, rough, metal, dye, clear=None, fallback_dye="Leather_Secondary", block=160,
                alpha=None, cast=None):
    """The four maps the builder reads, as float32 (size, size, 4) arrays, rows from V = 0:
    BM (greyscale tone, alpha 1 or the per-texel `alpha` of a cut-out shader, 0 in the clear block), NM
    (bg3-ag: R 0, G = 0.5 - 0.5 y with DirectX green, B = z, A = 0.5 + 0.5 x), PM (R metal, G roughness,
    B and A 1), MSK (the dye cones). dye: per-texel parameter names (CONES keys). Gutters copy the nearest
    island texel, alpha included, so a hole at an island's edge stays open in the mips. cast (n, 3) multiplies the
    base colour: a slight warm or cool shift inside one dye region (a wash that browns as it fades). Keep it within
    a few percent, so any dye still reads as itself; None keeps BM greyscale."""
    n = len(atlas.idx)
    one = np.ones(n, np.float32)
    a = one if alpha is None else np.clip(np.asarray(alpha, np.float32), 0, 1)
    rgb = np.stack([tone] * 3, 1) if cast is None else np.clip(tone[:, None] * cast, 0, 1)
    bm = atlas.full(np.concatenate([rgb, a[:, None]], 1), (0.5, 0.5, 0.5, 1.0))
    if clear is not None:
        x0, y0 = clear
        bm[y0:y0 + block, x0:x0 + block, 3] = 0.0
    nm = atlas.full(np.stack([np.zeros(n, np.float32), 0.5 - 0.5 * nrm[:, 1], nrm[:, 2], 0.5 + 0.5 * nrm[:, 0]], 1),
                    (0.0, 0.5, 1.0, 0.5))
    pm = atlas.full(np.stack([metal, rough, one, one], 1), (0.0, 0.8, 1.0, 1.0))
    cones = np.array([CONES[name] for name in dye], np.float32)
    msk = atlas.full(np.concatenate([cones, one[:, None]], 1), tuple(CONES[fallback_dye]) + (1.0,))
    return {"BM": bm, "NM": nm, "PM": pm, "MSK": msk}


def preview_maps(atlas, tone, nrm, dye, colours, alpha=None, cast=None, as_built=False):
    """Review textures for Blender: albedo = linear BM x the shader's cone-weighted dye sum (unlisted
    parameters 0.5 grey, as an undyed default), stored as sRGB with BM's alpha; and the normal in OpenGL
    convention. as_built: the builder's texconv takes BM.png's values as linear and encodes them to sRGB (measured on
    every built outfit, 2026-11-24: PNG 100 is stored as 167), so the game shows tone itself as the linear value, lighter and
    with less contrast than lin(tone), which is what these previews showed until then."""
    n = len(atlas.idx)
    one = np.ones(n, np.float32)
    a = one if alpha is None else np.clip(np.asarray(alpha, np.float32), 0, 1)
    cones = np.array([CONES[name] for name in dye], np.float32)
    cone_list = np.array(list(CONES.values()), np.float32)
    value = np.array([colours.get(k, [1, 1, 1]) if k in colours else [0.5, 0.5, 0.5] for k in CONES], np.float32)
    mq = q565(cones).astype(np.float32)
    wts = np.clip(1 - 4 * np.linalg.norm(mq[:, None, :] - cone_list[None], axis=2) / math.sqrt(3), 0, None)
    bm = tone[:, None] if cast is None else np.clip(tone[:, None] * cast, 0, 1)
    albedo = (bm if as_built else lin(bm)) * (wts @ value)
    return {"albedo": atlas.full(np.concatenate([srgb(albedo), a[:, None]], 1).astype(np.float32), (0.5, 0.5, 0.5, 1)),
            "normal": atlas.full(np.stack([0.5 + 0.5 * nrm[:, 0], 0.5 + 0.5 * nrm[:, 1], 0.5 + 0.5 * nrm[:, 2], one], 1),
                                 (0.5, 0.5, 1.0, 1.0))}


def write_png(path, array):
    """A float (h, w, 4) array, rows from the bottom, to an 8-bit RGBA PNG as stored (Non-Color).
    Needs Blender."""
    import bpy
    h, w = array.shape[:2]
    image = bpy.data.images.new(path.stem + "_out", width=w, height=h, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.ascontiguousarray(np.clip(array, 0, 1), dtype=np.float32).ravel())
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)
    strip_png_metadata(path)


PNG_DRAWING_CHUNKS = {b"gAMA", b"cHRM", b"sRGB", b"iCCP", b"sBIT", b"tRNS", b"bKGD", b"pHYs"}


def strip_png_metadata(path):
    """Drop a PNG's metadata chunks in place (Blender writes eXIf and oFFs into every PNG it saves): the repo strips
    metadata from every image (AGENTS.md). Keeps the critical chunks and those that change how it draws, so the
    pixels are byte for byte the same. Plain Python, for Blender, which has no Pillow; outside Blender use
    `python outfit.py strip-metadata`, which also checks the pixels."""
    import struct
    from pathlib import Path
    data = Path(path).read_bytes()
    out, i = [data[:8]], 8
    while i < len(data):
        size, kind = struct.unpack(">I", data[i:i + 4])[0], data[i + 4:i + 8]
        if kind[0:1].isupper() or kind in PNG_DRAWING_CHUNKS:
            out.append(data[i:i + 12 + size])
        i += 12 + size
    clean = b"".join(out)
    if clean != data:
        import time
        for attempt in range(6):      # Windows can hold a file Blender has just saved (OSError 22 on a 21 MB NM, 2026-11-28)
            try:
                Path(path).write_bytes(clean)
                break
            except OSError:
                if attempt == 5:
                    raise
                time.sleep(0.5 * (attempt + 1))
