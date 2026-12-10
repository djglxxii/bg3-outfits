"""Local dents and bumps on dense, smooth cloth, measured on arrays (numpy only, so it also runs outside Blender;
`meshlib.dents(obj)` is the Blender entry, `check_garment` and the Marvelous Designer import call it).

Found 2026-12-10, in game: a dimple on the Harlequin BT2 waistcoat (`HQM_Waistcoat`), 4 cm above the hem at the foot of
a dart, one point 5.5 mm out of line with the cloth round it. Even-lit clay at whole-torso scale did not show it, and
neither did the reviewer; this measure found it at once.

The measure. For each vertex v with unit normal n (face normals weighted by face area) and edge neighbours N(v):
    s(v) = dot(mean(N(v)) - v, n)         metres; positive = v lies below its neighbours along its own normal
On a smooth surface s is about L^2 / (2 R) / 2 for an edge length L and a radius of curvature R: 0.1 mm for L = 4 mm on
a 100 mm radius, but 10-20 mm on a coarse game mesh (edges 40-70 mm), so the measure only means "dent" where the mesh
is dense. The rule:
    judged       v is interior (every edge on exactly 2 faces), has >= 4 edges, and every adjacent face normal lies
                 within 70 degrees of n [mine: the dimple itself tilts its faces 48-60]: hems, bound edges, creases and the rims of a thick sheet are left out;
    dense        the mean length L of v's edges is <= 8 mm [mine: the waistcoat's own edges are 3-5 mm; the shirt's
                 40-70 mm read 10-20 mm from curvature alone];
    flagged      |s - mean of its neighbours' s| >= max(2.5 mm, 0.3 L) [mine]: the floor keeps a 4 mm mesh from flagging a 2 mm wobble: the waistcoat has mirrored dart tips and a collar crease at 1.8-2.2 mm that nobody saw in game, the
                 fraction keeps a looser mesh from flagging its own curvature. Calibrated on the Harlequin waistcoat
                 (27,775 vertices: p50 0.05 mm, p99 0.92 mm; the dimple 5.5 mm, its mirror 3.1 mm).
Flagged vertices are grouped (union of those within 12 mm of each other [mine: about three edges]) into clusters, each
reported with its centre, worst depth (out of line by, the flagged quantity; `offset_mm` is the plain s), size (largest extent of its vertices), sign and vertex count. Sign: "dent" if
the worst vertex lies below its neighbours along its normal, "bump" if above; on a thick sheet the inner wall's normal
points the other way, so a dent through both walls reads dent on one and bump on the other: the cluster's `signs` says.
"""
import numpy as np

LIMIT_ANGLE = 70.0     # degrees, [mine]: the dimple itself tilts its faces 48-60 degrees from its own normal
MIN_EDGES = 4
MAX_EDGE = 0.008       # m, [mine]
FLOOR = 0.0025         # m, [mine]: half the dimple the user saw (5.5 mm), above the 2.2 mm dart tips he never reported
FRACTION = 0.3         # of the mean edge length, [mine]
JOIN = 0.012           # m, [mine]


def measure(co, edges, fnormal, farea, loop_vert, loop_face, loop_edge):
    """Per vertex: (s, outlier, L, judged) arrays, outlier = s minus the mean of its neighbours' s. co (N,3) m; edges (E,2); per face normal (F,3) and area (F,); per loop its
    vertex, face and edge."""
    n = len(co)
    vn = np.zeros((n, 3))
    np.add.at(vn, loop_vert, fnormal[loop_face] * farea[loop_face][:, None])
    ln = np.linalg.norm(vn, axis=1)
    vn /= np.where(ln > 0, ln, 1)[:, None]
    a, b = edges[:, 0], edges[:, 1]
    deg = np.bincount(np.r_[a, b], minlength=n)
    nbsum = np.zeros((n, 3))
    np.add.at(nbsum, a, co[b])
    np.add.at(nbsum, b, co[a])
    mean = nbsum / np.maximum(deg, 1)[:, None]
    s = np.einsum("ij,ij->i", mean - co, vn)
    elen = np.linalg.norm(co[a] - co[b], axis=1)
    lsum = np.bincount(a, elen, n) + np.bincount(b, elen, n)
    L = lsum / np.maximum(deg, 1)
    faces_on_edge = np.bincount(loop_edge, minlength=len(edges))
    bad_edge = faces_on_edge != 2
    bad = np.bincount(a[bad_edge], minlength=n) + np.bincount(b[bad_edge], minlength=n)
    cosmin = np.ones(n)
    np.minimum.at(cosmin, loop_vert, np.einsum("ij,ij->i", fnormal[loop_face], vn[loop_vert]))
    judged = (bad == 0) & (deg >= MIN_EDGES) & (cosmin >= np.cos(np.radians(LIMIT_ANGLE))) & (ln > 0)
    ssum = np.zeros(n)
    np.add.at(ssum, a, s[b])
    np.add.at(ssum, b, s[a])
    out = s - ssum / np.maximum(deg, 1)       # how far s stands out from its neighbours' own s: a steady curve cancels
    return s, out, L, judged


def clusters(points, join=JOIN):
    """Group point indices: union of points within `join` of each other (grid hash). Returns a list of index arrays."""
    m = len(points)
    parent = list(range(m))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    cells = {}
    for i, p in enumerate(points):
        cells.setdefault(tuple((p // join).astype(int)), []).append(i)
    for i, p in enumerate(points):
        c = (p // join).astype(int)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in cells.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        if j > i and np.linalg.norm(points[j] - p) <= join:
                            parent[find(j)] = find(i)
    groups = {}
    for i in range(m):
        groups.setdefault(find(i), []).append(i)
    return [np.array(g) for g in groups.values()]


def find_dents(co, edges, fnormal, farea, loop_vert, loop_face, loop_edge, floor=FLOOR, fraction=FRACTION,
               max_edge=MAX_EDGE, join=JOIN):
    """{"judged": vertices judged, "dense": of those under max_edge, "p50_mm", "p99_mm" of |s| over the dense ones,
    "clusters": [{"centre": (x, y, z) m, "depth_mm", "offset_mm", "size_mm", "sign", "signs", "verts"}] worst first}."""
    s, out_s, L, judged = measure(co, edges, fnormal, farea, loop_vert, loop_face, loop_edge)
    dense = judged & (L <= max_edge)
    out = {"judged": int(judged.sum()), "dense": int(dense.sum()), "p50_mm": 0.0, "p99_mm": 0.0, "clusters": []}
    if not dense.any():
        return out
    a = np.abs(s[dense]) * 1000
    out["p50_mm"], out["p99_mm"] = float(np.percentile(a, 50)), float(np.percentile(a, 99))
    flagged = np.where(dense & (np.abs(out_s) >= np.maximum(floor, fraction * L)))[0]
    if not len(flagged):
        return out
    for g in clusters(co[flagged], join):
        idx = flagged[g]
        w = idx[np.argmax(np.abs(out_s[idx]))]
        pts = co[idx]
        signs = sorted({"dent" if s[i] > 0 else "bump" for i in idx})
        out["clusters"].append({
            "centre": tuple(float(x) for x in co[w]), "depth_mm": float(abs(out_s[w]) * 1000), "offset_mm": float(abs(s[w]) * 1000),
            "size_mm": float(np.ptp(pts, axis=0).max() * 1000), "sign": "dent" if s[w] > 0 else "bump",
            "signs": signs, "verts": int(len(idx))})
    out["clusters"].sort(key=lambda c: -c["depth_mm"])
    return out


def format_clusters(result, limit=8):
    """One line per cluster, worst first."""
    lines = [f"{c['sign']} {c['depth_mm']:.1f} mm out of line, {c['size_mm']:.0f} mm across, {c['verts']} vertices, at "
             "(%.3f, %.3f, %.3f)" % c["centre"] for c in result["clusters"][:limit]]
    if len(result["clusters"]) > limit:
        lines.append(f"and {len(result['clusters']) - limit} more")
    return lines


def object_dents(obj, world=True, **rule):
    """`find_dents` on a Blender mesh object (read through its arrays, in world space when `world`)."""
    me = obj.data
    n, e, f, l = len(me.vertices), len(me.edges), len(me.polygons), len(me.loops)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(n, 3)
    if world:
        M = np.array(obj.matrix_world)
        co = co @ M[:3, :3].T + M[:3, 3]
    ed = np.empty(e * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", ed)
    fn = np.empty(f * 3)
    me.polygons.foreach_get("normal", fn)
    fn = fn.reshape(f, 3)
    if world:
        fn = fn @ np.array(obj.matrix_world)[:3, :3].T
        fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    fa = np.empty(f)
    me.polygons.foreach_get("area", fa)
    lv = np.empty(l, dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    le = np.empty(l, dtype=np.int64)
    me.loops.foreach_get("edge_index", le)
    ls = np.empty(f, dtype=np.int64)
    lt = np.empty(f, dtype=np.int64)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    lf = np.repeat(np.arange(f), lt)
    return find_dents(co, ed.reshape(e, 2), fn, fa, lv, lf, le, **rule)
