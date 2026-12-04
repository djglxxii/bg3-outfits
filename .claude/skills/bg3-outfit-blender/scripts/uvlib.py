"""UV layout helpers (stage 5) and the UV-safe export split (stage 7) for BG3 garments. Blender only.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvlib as ul

references/uv-layout.md has the method; tools/uv_dorothy_boots.py is the worked example (its seam
layouts are the boots' own; everything here is not).

- Seams: `edge_graph` + `dijkstra` with a cost that keeps a path on a real seam line (the back of a
  heel, a side seam: cost grows with distance from it). `disc_cuts` opens tubes and closed parts into
  discs along such a cost (`cut_topology` counts a part's boundary loops and Euler characteristic).
- Unique parts of a mirrored garment (a placket, a buckle): `split_faces` specs (nl, tail); `unflip`,
  `mirror_uvs` and `uv_report` take them.
- Grids: `grid_column` walks one column of a quad grid (a tube's cut where regions meet, a sleeve's underarm),
  `grid_loop` one closed loop; `ring_cut` picks the loop that cuts a ring already cut across lengthwise, the one
  nearest what the ring lies on; `straighten` lays a strip of quads out as a rectangle (a neckband, a belt).
- After unwrapping: `islands`, `folded_islands` (islands that fold over themselves: re-unwrap those;
  `stretch_outliers` also flags uneven density, which is no fold), `scale_islands` (each island to its group's relative texel density, before packing),
  `orient_islands` (the garment's vertical up the map on every island, so weave and knit keep their grain; then
  pack with rotate=False).
- `pack_outlines`: packs the islands by their triangulated outlines (seconds on dense cloth, where Blender's pack of the
  faces takes minutes); a callback pins the angle of islands with a grain.
- `unflip`: the exporter splits quads along loop_triangles; a concave UV quad split on the other
  diagonal folds one triangle over. Moves the off-diagonal corner until no exported triangle flips.
- Mirrored garments: build the right side as the left mirrored with its vertex order reversed, faces in
  the same order after all left faces; `mirror_uvs` copies the UVs, with an in-island fallback where the
  two sides' faces differ.
- `uv_report`: the gate numbers (overlap, flips on exporter triangles on both sides, zero-area faces,
  density per group, stretched islands).
- A part added to a finished layout (a badge patch, a late piece): `free_room` finds a clear box by rasterising the
  other islands, `place_islands` moves islands into such boxes, largest first, and `uv_hash` proves that no other UV
  or vertex moved.
- Export: `uv_ear_clip` triangulates n-gons in UV space; `uv_winding` counts exported triangles wound
  against their side. Blender's own splits work in 3D and a mirrored n-gon can split differently.
"""
import heapq
import math
from collections import defaultdict

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform, closest_point_on_tri

INF = float("inf")


def mirror_x(p):
    return Vector((-p.x, p.y, p.z))


# ------------------------------------------------------------------------------------- seams

def edge_key(e):
    """A stable sort key, so ties in a path are cut the same way on every run."""
    return tuple(sorted(v.index for v in e.verts))


def edge_graph(faces, keep=None):
    """Vertex adjacency over the faces' edges ({vertex: [(neighbour, edge)]}), optionally restricted to
    vertex indices in keep."""
    adj = defaultdict(list)
    for e in sorted({e for f in faces for e in f.edges}, key=edge_key):
        a, b = (v.index for v in e.verts)
        if keep is None or (a in keep and b in keep):
            adj[a].append((b, e))
            adj[b].append((a, e))
    return adj


def dijkstra(adj, sources, targets, cost):
    """Edges of the cheapest path from any source vertex to any target vertex. cost(v, u) is the price
    of stepping from v to u: length times a penalty for leaving the seam line you want."""
    dist = {s: 0.0 for s in sources}
    prev = {}
    heap = [(0.0, s) for s in sources]
    targets = set(targets)
    while heap:
        d, v = heapq.heappop(heap)
        if d > dist.get(v, INF):
            continue
        if v in targets:
            path = []
            while v in prev:
                v, e = prev[v]
                path.append(e)
            return path
        for u, e in adj[v]:
            nd = d + cost(v, u)
            if nd < dist.get(u, INF):
                dist[u], prev[u] = nd, (v, e)
                heapq.heappush(heap, (nd, u))
    raise RuntimeError("no seam path")


def components(faces, seams):
    """Face sets joined across edges that aren't seams (both faces in `faces`)."""
    fs = set(faces)
    parent = {f: f for f in fs}

    def find(f):
        while parent[f] != f:
            parent[f] = parent[parent[f]]
            f = parent[f]
        return f
    for f in fs:
        for e in f.edges:
            if e in seams:
                continue
            for g in e.link_faces:
                if g is not f and g in fs:
                    parent[find(g)] = find(f)
    out = defaultdict(list)
    for f in faces:
        out[find(f)].append(f)
    return list(out.values())


def cut_topology(comp, seams):
    """(Euler characteristic, boundary loops as vertex-index sets) of the face set `comp` cut open along
    `seams`. A disc has characteristic 1 and one loop; a tube 0 and two; a closed shell 2 and none. A vertex
    on a seam splits into one copy per fan of faces between seams ("wedges")."""
    cs = set(comp)
    wedge, nw = {}, 0
    # sorted, so the loops come in the same order on every run (a set of BMesh elements iterates in memory order: the
    # Sock Hop shoes' cuts moved a few edges between runs before, 2026-11-28)
    for v in sorted({v for f in comp for v in f.verts}, key=lambda v: v.index):
        fl = [f for f in v.link_faces if f in cs]
        par = {f: f for f in fl}

        def find(f):
            while par[f] != f:
                par[f] = par[par[f]]
                f = par[f]
            return f
        for e in v.link_edges:
            lf = [f for f in e.link_faces if f in cs]
            if e not in seams and len(lf) == 2:
                par[find(lf[0])] = find(lf[1])
        roots = {}
        for f in fl:
            r = find(f)
            if r not in roots:
                roots[r], nw = nw, nw + 1
            wedge[(v, f)] = roots[r]
    n_edges, bnd = 0, []
    for e in sorted({e for f in comp for e in f.edges}, key=edge_key):
        lf = [f for f in e.link_faces if f in cs]
        if len(lf) == 2 and e not in seams:
            n_edges += 1
            continue
        n_edges += len(lf)
        a, b = e.verts
        bnd += [(wedge[(a, f)], wedge[(b, f)], a.index, b.index) for f in lf]
    par = list(range(nw))

    def root(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for wa, wb, _, _ in bnd:
        par[root(wa)] = root(wb)
    loops = defaultdict(set)
    for wa, _, va, vb in bnd:
        loops[root(wa)] |= {va, vb}
    return nw - n_edges + len(comp), list(loops.values())


def disc_cuts(faces, seams, cost, rounds=64):
    """Extra seam edges that open every component of `faces` (cut along `seams`) into a disc: while a
    component has two or more boundary loops, cut the cheapest path (cost(v, u) on vertex indices, as for
    dijkstra) from one loop to the others; a closed one (a capped cord) is cut between its two farthest
    points. Use a cost that keeps cuts where they hide (the back of a stocking, an inseam, under a knot, the
    side of a cord facing what it lies on). Returns (cut edges, components still not discs). A closed ring cut
    across (a rolled collar, a belt) is one: cut it lengthwise along one grid loop (ring_cut), and smart-project
    only what is still odd after that."""
    cut = set()
    for _ in range(rounds):
        progress = False
        for comp in components(faces, seams | cut):
            chi, loops = cut_topology(comp, seams | cut)
            closed = chi == 2 and not loops
            if not closed and (chi >= 1 or len(loops) < 2):
                continue
            adj = defaultdict(list)
            for e in sorted({e for f in comp for e in f.edges} - seams - cut, key=edge_key):
                a, b = (v.index for v in e.verts)
                adj[a].append((b, e))
                adj[b].append((a, e))
            if closed:
                # a capped tube or a bead: one cut between its two farthest points opens it into a disc
                vs = sorted({v for f in comp for v in f.verts}, key=lambda v: v.index)   # the same cut on every run
                a = max(vs, key=lambda v: (v.co - vs[0].co).length)
                b = max(vs, key=lambda v: (v.co - a.co).length)
                src, dst = {a.index}, {b.index}
            else:
                first, rest = loops[0], set().union(*loops[1:])
                src, dst = first - rest, rest - first
            if not src or not dst:
                continue
            try:
                path = dijkstra(adj, src, dst, cost)
            except RuntimeError:
                continue
            if path:
                cut |= set(path)
                progress = True
        if not progress:
            break
    odd = []
    for comp in components(faces, seams | cut):
        chi, loops = cut_topology(comp, seams | cut)
        if chi != 1 or len(loops) != 1:
            odd.append(comp)
    return cut, odd


def grid_column(v, inside):
    """The column of a quad grid that starts at vertex v: at each vertex the edge across, never one sharing a face with the
    edge before. inside(edge) -> True for edges the column may use (both faces in the regions it runs through). Returns
    (edges, the last vertex); assert that vertex is on the boundary where the cut must reach a free edge. Cut a tube or
    ring this way, not with a shortest path: a path that tracks a drifting line crosses columns in steps
    (tools/uv_y2k_tee.py, the sleeves' underarm seams and the neckband's join)."""
    start = [e for e in v.link_edges if len(e.link_faces) == 2 and inside(e)]
    assert len(start) == 1, f"{len(start)} columns start at {tuple(round(c, 4) for c in v.co)}"
    e, path = start[0], []
    while True:
        path.append(e)
        v = e.other_vert(v)
        fe = set(e.link_faces)
        across = [x for x in v.link_edges if x is not e and len(x.link_faces) == 2 and inside(x) and not (set(x.link_faces) & fe)]
        if not across:
            return path, v
        assert len(across) == 1 and len(path) < 4000
        e = across[0]


def grid_loop(v, e):
    """The edge loop of a quad grid from vertex v along edge e: at each vertex the edge across, until it comes back to v or
    reaches a boundary. Returns the edges. A closed ring (a rolled collar, a belt) cut across at one place still can't be
    opened by disc_cuts, since both sides of that cut are the same vertices: cut it lengthwise along one of these loops,
    the one that lies where the cut hides (ring_cut: nearest what the ring sits on)."""
    start, path = v, [e]
    while True:
        v = e.other_vert(v)
        if v is start:
            return path
        fe = set(e.link_faces)
        across = [x for x in v.link_edges if x is not e and not (set(x.link_faces) & fe)]
        if len(across) != 1:
            return path
        e = across[0]
        path.append(e)
        assert len(path) < 100000


def ring_cut(ring, dist):
    """The lengthwise cut of a closed ring of quads (a rolled collar, a belt) already cut across along the edges `ring`:
    of the grid loops (grid_loop) through each vertex of the cross cut, the one lying nearest, on average, to what the ring
    sits on. dist(point) -> m is the distance to that surface, e.g. a BVH tree of the garment under it:
    lambda p: tree.find_nearest(p)[3]. The cut is one straight row of the grid, not a path stepping across columns, and it
    lies against what hides it. Returns (edges, dict(edges, mean_mm, max_mm, at)): the loop, its length in edges, its mean
    and largest distance (at each edge's first vertex) and the cross-cut vertex it starts from. The Sock Hop collar's loop
    runs 1.4 mm from the top on average (2.1 at most), the belt's 1.6 mm from the skirt's outside (2.3)
    (tools/uv_sock_hop_dress.py; projects/sock-hop-dress/review/stage5-uv.json, "lengthwise")."""
    best = None
    for v in sorted({v for e in ring for v in e.verts}, key=lambda v: v.index):   # ties: the same loop every run
        e = next(x for x in v.link_edges if x not in ring)
        path = grid_loop(v, e)
        d = sum(dist(x.verts[0].co) for x in path) / len(path)
        if best is None or d < best[0]:
            best = (d, path, v)
    d, path, v = best
    ds = [dist(x.verts[0].co) for x in path]
    assert v in path[-1].verts, "the lengthwise loop doesn't close"
    return path, dict(edges=len(path), mean_mm=round(d * 1000, 1), max_mm=round(max(ds) * 1000, 1),
                      at=[round(c, 3) for c in v.co])


# --------------------------------------------------------- seams of pieces built left first (footwear)
# Moved here from the shoe scripts (tools/uv_sock_hop_shoes.py, uv_aerobics_footwear.py, uv_y2k_jeans.py), where each
# had its own copy. A piece made by meshlib.pair lays out its left faces; the seam costs keep each cut on a real seam.

def split_spec(o, tol=0.003):
    """nl of a piece built left first and mirrored (meshlib.pair): the faces before the first whose centre is at x <= 0,
    each matched by the face nl further on, with as many corners and its centre mirrored within tol. Asserts that the whole
    piece is such a pair. The spec split_faces, unflip, mirror_uvs and uv_report take."""
    P = o.data.polygons
    nl = 0
    while nl < len(P) and P[nl].center.x > 0:
        nl += 1
    k = 0
    while (k < nl and nl + k < len(P) and len(P[k].vertices) == len(P[nl + k].vertices)
           and (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length < tol):
        k += 1
    assert nl and k == nl and 2 * nl == len(P), f"{o.name}: not built left first and mirrored ({nl}, {k})"
    return nl


def seam_cost(co, pen, weight=30):
    """A cost for dijkstra and disc_cuts: an edge's length times 1 + weight x pen(its far end). co: vertex positions by
    index; pen(point) -> 0 on the seam line, up to 1 away from it. The weight 30 is Dorothy's (tools/uv_dorothy_boots.py):
    an edge fully off the line costs 31 times its length."""
    return lambda v, u: (co[v] - co[u]).length * (1 + weight * pen(co[u]))


def line_pen(faces, front=False, z_bin=0.002, width=0.005):
    """Penalty for leaving the centre back (or with front=True the middle of the front): |x - x of the rearmost (frontmost)
    vertex at that height| over width, the heights binned by z_bin. For a shoe's heel, a sock, a shaft's back seam."""
    bins = defaultdict(list)
    for f in faces:
        for v in f.verts:
            bins[int(math.floor(v.co.z / z_bin))].append(v.co)
    pick = max if front else min
    edge_x = {k: pick(ps, key=lambda p: p.y).x for k, ps in bins.items()}
    keys = sorted(edge_x)

    def pen(p):
        k = int(math.floor(p.z / z_bin))
        x0 = edge_x[k] if k in edge_x else edge_x[min(keys, key=lambda j: abs(j - k))]
        return min(1.0, abs(p.x - x0) / width)
    return pen


def point_pen(faces, front=False, width=0.010):
    """Penalty for leaving the rearmost (frontmost) point of the whole set of faces: its distance over width. For a strip
    that climbs as it goes round (the Sock Hop shoe's facing follows the top line from the counter down to the throat): at
    each height its own side is the rearmost, so line_pen would let a short cut fall anywhere (that script's trial 1: the
    inner side)."""
    pick = max if front else min
    p0 = pick((v.co for f in faces for v in f.verts), key=lambda p: p.y).copy()
    return lambda p: min(1.0, (p - p0).length / width)


def group_seams(laid, groups, tag, joined=()):
    """Edges between faces of different groups (groups: face index -> group), or of different regions (the face attribute
    tag) not listed in joined as one surface (pairs of region codes)."""
    laid_set = set(laid)
    joined = {frozenset(p) for p in joined}
    out = set()
    for e in {e for f in laid for e in f.edges}:
        lf = [f for f in e.link_faces if f in laid_set]
        if len(lf) == 2 and (groups[lf[0].index] != groups[lf[1].index]
                             or (lf[0][tag] != lf[1][tag] and frozenset((lf[0][tag], lf[1][tag])) not in joined)):
            out.add(e)
    return out


def cut_each(laid, seams, co, front=False, by_point=(), weight=30, z_bin=0.002):
    """Every component of laid (cut along seams) that is still not a disc, opened along its own centre back (or front):
    disc_cuts per component, so each follows its own line (the Sock Hop sock's ruffle stands 15 mm off the sock it hangs
    over). by_point = (tag, region codes): components whose first face's region is in them take point_pen, the rest
    line_pen. Returns (cut edges, components still not discs)."""
    cuts, odd = set(), []
    for comp in components(laid, seams):
        use_point = by_point and comp[0][by_point[0]] in by_point[1]
        pen = point_pen(comp, front) if use_point else line_pen(comp, front, z_bin)
        c, o = disc_cuts(comp, seams | cuts, seam_cost(co, pen, weight))
        cuts |= c
        odd += o
    return cuts, odd


def cut_x_mm(co, edges):
    """[min x, max x] in mm of the vertices of edges (co by index), or None: where a cut runs, for a report."""
    pts = [co[v.index] for e in edges for v in e.verts]
    return [round(min(p.x for p in pts) * 1000, 1), round(max(p.x for p in pts) * 1000, 1)] if pts else None


def sole_ring_cuts(laid, tag, band_codes, span=4):
    """The side of a sole swept by shoelib.build_sole: its first faces, station by station round the footprint, one per
    profile span, band_codes[k] the region code of span k (asserted). Returns (side faces, the cut columns at the heel's
    back and the toe's tip, info). Both columns cut lay the side as two half rings, inner and outer, as the Dorothy,
    Aerobics, Sock Hop and Mosh Pit soles. span: the profile span whose shared edge places each station along y (one on
    the wall). The ring's station count comes from band_codes[0]'s faces, a region the caps don't use."""
    spans = len(band_codes)
    ring = sum(1 for f in laid if f[tag] == band_codes[0]) // band_codes.count(band_codes[0])
    for j in range(ring):
        for k in range(spans):
            assert laid[j * spans + k][tag] == band_codes[k], "sole face order changed"
    side = ring * spans

    def column(j):                               # one station column across all spans, between stations j-1 and j
        out = []
        for k in range(spans):
            a, b = laid[((j - 1) % ring) * spans + k], laid[j * spans + k]
            shared = set(a.edges) & set(b.edges)
            assert len(shared) == 1, f"sole stations {j - 1}, {j} span {k}: {len(shared)} shared edges"
            out.append(shared.pop())
        return out
    mid_y = [sum((v.co for v in column(j)[span].verts), Vector()).y / 2 for j in range(ring)]
    j_heel = min(range(ring), key=lambda j: mid_y[j])
    j_toe = max(range(ring), key=lambda j: mid_y[j])
    cols = set(column(j_heel)) | set(column(j_toe))
    return side, cols, dict(ring_stations=ring, side_faces=side, heel_station=j_heel, toe_station=j_toe,
                            heel_y_mm=round(mid_y[j_heel] * 1000, 1), toe_y_mm=round(mid_y[j_toe] * 1000, 1))


def split_faces(n, spec):
    """(faces laid out, faces mirrored) of a piece with n faces. spec is nl (faces 0..nl-1 laid out, the
    rest their mirrors) or (nl, tail): faces 0..nl-1 and tail..n-1 laid out, nl..tail-1 mirrored. The tail
    is a part with no twin, such as a centre-front placket, a fly button or a centre-back belt loop."""
    if isinstance(spec, int):
        return list(range(spec)), range(spec, n)
    nl, tail = spec
    return list(range(nl)) + list(range(tail, n)), range(nl, tail)


# ------------------------------------------------------------------------------------- islands

def islands(bm, faces, uvl):
    """Faces joined across edges whose two sides share UVs: a list of face lists."""
    parent = {f.index: f.index for f in faces}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for f in faces:
        for loop in f.loops:
            e = loop.edge
            ev = {v.index for v in e.verts}
            fuv = {l.vert.index: l[uvl].uv.copy() for l in f.loops if l.vert.index in ev}
            for g in e.link_faces:
                if g.index == f.index or g.index not in parent:
                    continue
                guv = {l.vert.index: l[uvl].uv for l in g.loops if l.vert.index in ev}
                if all((fuv[k] - guv[k]).length < 1e-6 for k in ev):
                    parent[find(g.index)] = find(f.index)
    out = defaultdict(list)
    for f in faces:
        out[find(f.index)].append(f)
    return list(out.values())


def straighten(isl, uvl, spread=False, fit="mean", across="mean"):
    """A UV island that is a grid of quads (a strip with long rows: a neckband, a rolled hem, a belt) laid out as a
    rectangle: each column and each row gets its mean 3D length. Stitches and ribs stay square and the strip packs
    thin. Walks the grid from the first face across edges that aren't seams; asserts it is a grid. Returns dict(rows,
    columns, length_mm, width_mm). The rows of a strip whose edges differ in length (a cone) take their mean, so its
    long edges are off by half the difference: spread=True adds each row's own length over the laid length along the
    strip (min, max), so measure it (tools/uv_sock_hop_dress.py's belt and collar).
    fit="longest" lays the strip at its longest line's length instead: a gathered strip (a lace ruffle, a frill), which is
    straight cloth drawn in along one edge, keeps its pattern square along that free edge and shows the gathering as
    compression along the other (the Sock Hop ruffle: its hem 1.36 x the mean, its gathered edge 0.76 x).
    across="widest" does the same across the strip: it is laid at its widest cross line, the cloth's open width, so a band
    that narrows where it is gathered (a neckerchief drawn into its knot) keeps its pattern round where it lies open and
    shows the gathering as the pattern crowding together (the Sock Hop scarf's band: widest 1.28 x the mean, at the back
    sides; narrowest at the knot)."""
    fs = set(isl)
    idx = {isl[0]: (0, 0)}                       # face -> (row, column); corner order per face kept in `turn`
    turn = {isl[0]: 0}
    todo = [isl[0]]
    while todo:
        f = todo.pop()
        r, c = idx[f]
        ls = list(f.loops)
        for k in range(4):
            l = ls[(turn[f] + k) % 4]            # k 0: bottom, 1: right, 2: top, 3: left
            e = l.edge
            if e.seam:
                continue
            for g in e.link_faces:
                if g is f or g not in fs or g in idx:
                    continue
                d = [(-1, 0), (0, 1), (1, 0), (0, -1)][k]
                idx[g] = (r + d[0], c + d[1])
                gl = list(g.loops)
                j = next(i for i, x in enumerate(gl) if x.edge is e)
                turn[g] = (j - (k + 2)) % 4      # that edge is the neighbour's opposite side
                todo.append(g)
    assert len(idx) == len(fs) and len(set(idx.values())) == len(fs), "not a grid"
    rows = [r for r, _ in idx.values()]
    cols = [c for _, c in idx.values()]
    r0, c0 = min(rows), min(cols)
    nr, nc = max(rows) - r0 + 1, max(cols) - c0 + 1
    h = [[] for _ in range(nr)]
    w = [[] for _ in range(nc)]
    for f, (r, c) in idx.items():
        ls = list(f.loops)
        L = [ls[(turn[f] + k) % 4].edge.calc_length() for k in range(4)]
        w[c - c0] += [L[0], L[2]]
        h[r - r0] += [L[1], L[3]]
    H, W = [0.0], [0.0]
    for x in h:
        H.append(H[-1] + sum(x) / len(x))
    for x in w:
        W.append(W[-1] + sum(x) / len(x))
    for f, (r, c) in idx.items():
        r, c = r - r0, c - c0
        ls = list(f.loops)
        for k, (u, v) in enumerate(((W[c], H[r]), (W[c + 1], H[r]), (W[c + 1], H[r + 1]), (W[c], H[r + 1]))):
            ls[(turn[f] + k) % 4][uvl].uv = Vector((u, v))
    out = dict(rows=nr, columns=nc, length_mm=round(W[-1] * 1000) if W[-1] > H[-1] else round(H[-1] * 1000),
               width_mm=round(min(W[-1], H[-1]) * 1000, 1))
    if spread or fit == "longest":               # each line along the strip: its own 3D length over the laid one
        along = defaultdict(float)
        for f, (r, c) in idx.items():
            ls = list(f.loops)
            if W[-1] > H[-1]:
                along[("r", r)] += ls[turn[f] % 4].edge.calc_length()
            else:
                along[("c", c)] += ls[(turn[f] + 1) % 4].edge.calc_length()
        laid = max(W[-1], H[-1])
        out["along_ratio"] = [round(min(along.values()) / laid, 3), round(max(along.values()) / laid, 3)]
        if fit == "longest":                     # stretch the laid strip along its length to its longest line's
            k = max(along.values()) / laid
            axis = 0 if W[-1] > H[-1] else 1
            for f in idx:
                for lp in f.loops:
                    uv = lp[uvl].uv.copy()
                    uv[axis] *= k
                    lp[uvl].uv = uv
            out["fit_longest_scale"] = round(k, 3)
            out["length_mm"] = round(laid * k * 1000)
    elif fit != "mean":
        raise ValueError(f"fit {fit!r}: mean or longest")
    if across == "widest":                       # each line across the strip: its own 3D length; lay the widest
        cross = defaultdict(float)
        for f, (r, c) in idx.items():
            ls = list(f.loops)
            L = [ls[(turn[f] + k) % 4].edge.calc_length() for k in range(4)]
            if W[-1] > H[-1]:
                cross[("c", c)] += (L[1] + L[3]) / 2
            else:
                cross[("r", r)] += (L[0] + L[2]) / 2
        laid = min(W[-1], H[-1])
        k = max(cross.values()) / laid
        axis = 1 if W[-1] > H[-1] else 0
        for f in idx:
            for lp in f.loops:
                uv = lp[uvl].uv.copy()
                uv[axis] *= k
                lp[uvl].uv = uv
        out["across_ratio"] = [round(min(cross.values()) / laid, 3), round(k, 3)]
        out["width_mm"] = round(laid * k * 1000, 1)
    elif across != "mean":
        raise ValueError(f"across {across!r}: mean or widest")
    return out


def uv_area(f, uvl, signed=False):
    pts = [l[uvl].uv for l in f.loops]
    a = 0.5 * sum(pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y for i in range(len(pts)))
    return a if signed else abs(a)


def stretch_outliers(isl, uvl, lo=0.6, hi=1.6):
    """Face indices of islands whose per-face density leaves lo..hi of the island's own: a
    minimum-stretch unwrap folded them (a looped strap with no seam to open it). Re-project those with
    Smart UV Project (about 50 degrees) and rescale them."""
    folded = []
    for faces in isl:
        rs = [math.sqrt(uv_area(f, uvl) / f.calc_area()) for f in faces if f.calc_area() > 1e-12]
        m = math.sqrt(sum(uv_area(f, uvl) for f in faces) / max(1e-12, sum(f.calc_area() for f in faces)))
        if rs and m > 0 and (min(rs) / m < 0.6 or max(rs) / m > 1.6):
            folded += [f.index for f in faces]
    return folded


def folded_islands(isl, uvl, grid=256, cells=4):
    """Face indices of islands that fold over themselves in UV: a face wound against the island's majority,
    or more than `cells` cells of a grid over the island's bounds covered by two of its faces. Uneven density
    alone is no fold: a ribbon tail gathered into a knot unwraps with tiny faces at its start, and
    re-projecting it by angle (stretch_outliers) broke it into slivers (Dorothy's thigh bows, 2026-11-18)."""
    out = []
    for faces in isl:
        signs = [uv_area(f, uvl, True) for f in faces]
        major = 1 if sum(1 for s in signs if s > 0) >= len(signs) / 2 else -1
        bad = any(s * major < 0 for s in signs)
        if not bad:
            pts = [lp[uvl].uv for f in faces for lp in f.loops]
            u0, v0 = min(p.x for p in pts), min(p.y for p in pts)
            span = max(max(p.x for p in pts) - u0, max(p.y for p in pts) - v0, 1e-12)
            tris = []
            for k, f in enumerate(faces):
                ls = [((lp[uvl].uv.x - u0) / span, (lp[uvl].uv.y - v0) / span) for lp in f.loops]
                tris += [(k, (ls[0], ls[i], ls[i + 1])) for i in range(1, len(ls) - 1)]
            bad = overlap_raster(tris, grid)[1] > cells
        if bad:
            out += [f.index for f in faces]
    return out


def unfold_islands(o, faces, grid=1024, rings=3, rounds=4, dart_mm=10.0):
    """Re-solve the folds inside a piece's islands, before the pack: faces of one island that overlap each other in UV
    (on a grid of `grid` cells over the island's bounds), with every face within `rings` face rings of them, unwrapped
    angle-based with the rest of the island pinned. A seam that turns back sharply pinches the faces in the turn: the
    Mosh Pit glove's side seam folded four face pairs at each of two finger webs, about 40 px each at 2048, too small for
    folded_islands to see (2026-11-28). Where a fold survives one re-solve the surface there has more angle than a flat
    sheet takes (a web between fingers is a saddle), and no solve opens it: a dart is cut, a seam of about dart_mm from
    the island's edge nearest the fold straight into the island (each step to the neighbour farthest from the edge),
    and the patch solved again. Object mode; faces: the laid face indices. Returns dict(resolved faces, darts, dart
    edges, pairs_left)."""
    import bpy
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.view_layer.objects:
        x.select_set(x is o)
    bpy.ops.object.mode_set(mode="EDIT")
    out = dict(resolved=0, darts=0, dart_edges=0, pairs_left=0)
    for k in range(rounds + 1):
        bm = bmesh.from_edit_mesh(o.data)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        tris_of = defaultdict(list)
        for t in bm.calc_loop_triangles():
            tris_of[t[0].face.index].append(tuple(tuple(lp[uvl].uv) for lp in t))
        for f in bm.faces:
            f.select_set(False)
        left, region = 0, set()
        for isl in islands(bm, [bm.faces[i] for i in faces], uvl):
            pts = [p for f in isl for tr in tris_of[f.index] for p in tr]
            u0, v0 = min(p[0] for p in pts), min(p[1] for p in pts)
            span = max(max(p[0] for p in pts) - u0, max(p[1] for p in pts) - v0, 1e-12)
            tris = [(f.index, tuple(((x - u0) / span, (y - v0) / span) for x, y in tr))
                    for f in isl for tr in tris_of[f.index]]
            pairs = overlap_raster(tris, grid)[2]
            left += len(pairs)
            if not pairs or k == rounds:
                continue
            in_isl = set(isl)
            bad = {bm.faces[i] for pr in pairs for i in pr}
            ring = set(bad)
            if k > 0 and dart_mm:                # folded again after a re-solve: a dart
                inner = lambda e: not e.seam and len(e.link_faces) == 2 and all(g in in_isl for g in e.link_faces)
                verts = {v for f in isl for v in f.verts}
                edge_v = [v for v in verts if not all(inner(e) for e in v.link_edges)]
                dist = {v: 0.0 for v in edge_v}           # each vertex's distance from the island's edge, along edges
                heap = [(0.0, v.index, v) for v in edge_v]
                heapq.heapify(heap)
                while heap:
                    d, _, v = heapq.heappop(heap)
                    if d > dist[v]:
                        continue
                    for e in v.link_edges:
                        if inner(e):
                            u = e.other_vert(v)
                            nd = d + e.calc_length()
                            if nd < dist.get(u, INF):
                                dist[u] = nd
                                heapq.heappush(heap, (nd, u.index, u))
                c = sum((f.calc_center_median() for f in bad), Vector()) / len(bad)
                v = min(edge_v, key=lambda w: (w.co - c).length)
                walked = 0.0
                while walked < dart_mm / 1000:
                    step = max(((e, e.other_vert(v)) for e in v.link_edges if inner(e)),
                               key=lambda s: dist.get(s[1], 0.0), default=None)
                    if step is None or dist.get(step[1], 0.0) <= dist.get(v, 0.0):
                        break
                    step[0].seam = True
                    walked += step[0].calc_length()
                    ring |= set(step[0].link_faces)
                    out["dart_edges"] += 1
                    v = step[1]
                out["darts"] += 1
            for _ in range(rings):
                ring |= {g for f in ring for w in f.verts for g in w.link_faces if g in in_isl}
            free = {w for f in ring for w in f.verts}
            for f in isl:                        # the whole island solved, all but the folded patch pinned
                f.select_set(True)
                for lp in f.loops:
                    lp[uvl].pin_uv = lp.vert not in free
            region |= ring
        out["pairs_left"] = left
        if not region:
            break
        bmesh.update_edit_mesh(o.data)
        bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
        bm = bmesh.from_edit_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].pin_uv = False
        bmesh.update_edit_mesh(o.data)
        out["resolved"] += len(region)
    bpy.ops.object.mode_set(mode="OBJECT")
    return out


def scale_islands(isl, uvl, groups, density):
    """Scale each island about its UV centre to its group's relative density (density[group]; the
    group is the island's majority over groups[face index]). Pack afterwards with scale=True, so the
    ratios between groups survive."""
    for faces in isl:
        a3 = sum(f.calc_area() for f in faces)
        auv = sum(uv_area(f, uvl) for f in faces)
        g = max(set(groups[f.index] for f in faces), key=lambda k: sum(1 for f in faces if groups[f.index] == k))
        if auv <= 0 or a3 <= 0:
            continue
        s = density[g] / math.sqrt(auv / a3)
        c = sum((l[uvl].uv for f in faces for l in f.loops), Vector((0, 0))) / sum(len(f.loops) for f in faces)
        for f in faces:
            for l in f.loops:
                l[uvl].uv = c + (l[uvl].uv - c) * s


def outline_loops(faces, uvl, digits=7):
    """The closed outlines of one UV island (outer edge and holes) as lists of (u, v): face edges whose reverse no other
    face of the island has."""
    half = {}
    for f in faces:
        pts = [(round(lp[uvl].uv.x, digits), round(lp[uvl].uv.y, digits)) for lp in f.loops]
        if uv_area(f, uvl, True) < 0:
            pts.reverse()
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if a != b:
                half[(a, b)] = half.get((a, b), 0) + 1
    nxt = defaultdict(list)
    for a, b in half:
        if (b, a) not in half:
            nxt[a].append(b)
    loops = []
    while nxt:
        a0 = next(iter(nxt))
        loop, a = [], a0
        while a in nxt:
            b = nxt[a].pop()
            if not nxt[a]:
                del nxt[a]
            loop.append(a)
            a = b
            if a == a0:
                break
        if len(loop) >= 3:
            loops.append(loop)
    return loops


def pack_outlines(objs, laid, pinned, margin, rotate_method="ANY", name="uv_outlines", units=None):
    """Pack the laid-out islands of several objects into one square through a light stand-in: each island's outline,
    triangulated, is packed by Blender (concave, scaled), and the island follows its outline. Blender's own pack of the
    faces takes minutes per run on dense cloth (the Y2K jeans' two 8,000-face panels: not done after four minutes).
    Object mode. laid: {object name: face indices}; pinned(object, faces) -> True keeps the island's angle (cloth with
    a grain). units(object) -> lists of face indices that move as one rigid unit, packed by their UV bounding box: faces
    laid out side by side that share no vertices, such as a raised panel's walls laid as a strip (wall_strips). Their
    faces need not be in laid. An island whose outline crosses itself (its tessellation's area off the island's by over
    1%) stands in as its own faces. Returns dict(islands, outline_triangles, scale, scale_spread, as_faces, seconds)."""
    import time
    import bmesh
    import bpy
    from mathutils.geometry import tessellate_polygon
    t0 = time.time()
    V, F, keep, pin = [], [], [], []
    as_faces = 0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        in_units = set()
        for fl in (units(o) if units else ()):
            in_units |= set(fl)
            pts = [tuple(lp[uvl].uv) for fi in fl for lp in bm.faces[fi].loops]
            lo = (min(p[0] for p in pts), min(p[1] for p in pts))
            hi = (max(p[0] for p in pts), max(p[1] for p in pts))
            base = len(V)
            V += [lo, (hi[0], lo[1]), hi, (lo[0], hi[1])]
            F += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
            keep.append((o.name, list(fl), base, base + 2))
            pin += [bool(pinned(o, [bm.faces[i] for i in fl]))] * 2
        for faces in islands(bm, [bm.faces[i] for i in laid[o.name] if i not in in_units], uvl):
            loops = outline_loops(faces, uvl)
            base = len(V)
            pts = [p for lp in loops for p in lp]
            tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in lp] for lp in loops]) if loops else []
            tris = [tr for tr in tris if len({pts[i] for i in tr}) == 3]
            tri_area = sum(abs((pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1])
                               - (pts[c][0] - pts[a][0]) * (pts[b][1] - pts[a][1])) / 2 for a, b, c in tris)
            area = sum(uv_area(f, uvl) for f in faces)
            if not tris or abs(tri_area - area) > 0.01 * area:
                # An outline that crosses itself (a seam's sharp turn pinched in the unwrap: the Mosh Pit glove's
                # finger webs, 2026-11-28) tessellates into pieces that don't cover the island, and the pieces
                # packed apart moved the island wrongly. Such an island stands in as its own faces.
                at, own = {}, []
                for f in faces:
                    ids = [at.setdefault((round(lp[uvl].uv.x, 7), round(lp[uvl].uv.y, 7)), len(at)) for lp in f.loops]
                    own += [(ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)]
                pts = sorted(at, key=at.get)
                tris = [tr for tr in own if len({pts[i] for i in tr}) == 3]
                as_faces += 1
            V += pts
            tris = [tuple(base + i for i in tr) for tr in tris]
            assert tris, f"{o.name}: an island of {len(faces)} faces has no outline"
            used = sorted({i for tr in tris for i in tr})
            # two far points of the outline, to read the island's move back from
            far = lambda j: max(used, key=lambda i: (V[i][0] - V[j][0]) ** 2 + (V[i][1] - V[j][1]) ** 2)
            a = far(used[0])
            keep.append((o.name, [f.index for f in faces], a, far(a)))
            pin += [bool(pinned(o, faces))] * len(tris)
            F += tris
        bm.free()
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, 0.0) for x, y in V], [], F)
    assert len(me.polygons) == len(F)
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        uv.data[lp.index].uv = V[lp.vertex_index]
    tmp = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(tmp)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    for f, p in zip(bm.faces, pin):
        f.select_set(True)
        for lp in f.loops:
            lp[uvl].pin_uv = p
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method=rotate_method, scale=True, merge_overlap=False,
                            margin_method="FRACTION", margin=margin, pin=True, pin_method="ROTATION", shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = tmp.data.uv_layers.active.data
    new = {lp.vertex_index: complex(*uv[lp.index].uv) for lp in tmp.data.loops}
    moves, scales = defaultdict(list), []
    for n, faces, a, b in keep:
        za, zb = complex(*V[a]), complex(*V[b])
        k = (new[b] - new[a]) / (zb - za)
        moves[n].append((faces, za, new[a], k))
        scales.append(abs(k))
    for o in objs:
        me_o, uvd = o.data, o.data.uv_layers.active.data
        for faces, za, wa, k in moves[o.name]:
            for fi in faces:
                for li in me_o.polygons[fi].loop_indices:
                    w = wa + (complex(*uvd[li].uv) - za) * k
                    uvd[li].uv = (w.real, w.imag)
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(me)
    mid = sorted(scales)[len(scales) // 2]
    return dict(islands=len(keep), outline_triangles=len(F), scale=mid, scale_spread=round(max(scales) / min(scales) - 1, 5),
                as_faces=as_faces, seconds=round(time.time() - t0, 1))


def wall_strips(walls, tops, uvl, density, seg_len=0.12, digits=7):
    """Lay the walls of a raised panel out as straight strips. shoelib's panel stands one quad on each outline edge, each
    with four vertices of its own (so every edge renders hard): unwrapped, every wall is an island of one quad, and a
    pocket's outline packs as hundreds of specks. Here the walls are chained along the outline (consecutive walls share
    their top corners' positions with each other and with the panel, tops), each laid as a trapezoid with its top
    edge's length along u and its two corners' heights along v, side by side, at `density` UV units per metre, and the
    chain cut into units of about seg_len metres. Pack each unit as one rigid piece (pack_outlines' units). Each unit
    is mirrored if needed so its faces wind as the panel's (lay the panel out first). Bmesh in either mode; uvl its UV
    layer.
    Returns (units: lists of face indices, info)."""
    key = lambda co: (round(co.x, digits), round(co.y, digits), round(co.z, digits))      # noqa: E731
    top_keys = {key(v.co) for f in tops for v in f.verts}
    corners, ends = {}, defaultdict(list)
    for f in walls:
        tv = [lp for lp in f.loops if key(lp.vert.co) in top_keys]
        assert len(tv) == 2 and len(f.loops) == 4, f"wall {f.index}: {len(tv)} of {len(f.loops)} corners on its panel"
        c = {}
        for lp in tv:
            low = [m for m in (lp.link_loop_next, lp.link_loop_prev) if m not in tv]
            assert len(low) == 1, f"wall {f.index}: its top corners aren't adjacent"
            c[key(lp.vert.co)] = (lp, low[0])
        corners[f] = c
        for k in c:
            ends[k].append(f)
    seen, chains = set(), []

    def walk(f, k_in):
        chain = []
        while f is not None:
            seen.add(f)
            k_out = next(k for k in corners[f] if k != k_in)
            chain.append((f, k_in, k_out))
            nxt = [g for g in ends[k_out] if g not in seen]
            f, k_in = (nxt[0], k_out) if nxt else (None, None)
        return chain
    order = sorted(walls, key=lambda f: f.index)
    for f in order:                                     # open chains from their free ends first, then closed loops
        for k in corners[f]:
            if f not in seen and len(ends[k]) == 1:
                chains.append(walk(f, k))
    for f in order:
        if f not in seen:
            chains.append(walk(f, next(iter(corners[f]))))
    units, flipped = [], 0
    for chain in chains:
        unit, u = [], 0.0
        for f, k_in, k_out in chain:
            if unit and u > seg_len:
                units.append(unit)
                unit, u = [], 0.0
            (t_in, l_in), (t_out, l_out) = corners[f][k_in], corners[f][k_out]
            length = (t_out.vert.co - t_in.vert.co).length
            l_in[uvl].uv = Vector((u, 0.0)) * density
            t_in[uvl].uv = Vector((u, (t_in.vert.co - l_in.vert.co).length)) * density
            l_out[uvl].uv = Vector((u + length, 0.0)) * density
            t_out[uvl].uv = Vector((u + length, (t_out.vert.co - l_out.vert.co).length)) * density
            unit.append(f)
            u += length
        if unit:
            units.append(unit)
    ref = 1.0 if sum(uv_area(f, uvl, signed=True) for f in tops) >= 0 else -1.0   # the panel's winding, unwrapped first
    out = []
    for unit in units:
        if sum(uv_area(f, uvl, signed=True) for f in unit) * ref < 0:
            for f in unit:
                for lp in f.loops:
                    lp[uvl].uv.x = -lp[uvl].uv.x
            flipped += 1
        out.append([f.index for f in unit])
    wrong = sum(1 for unit in units for f in unit if uv_area(f, uvl, signed=True) * ref <= 0)
    return out, dict(walls=len(walls), chains=len(chains), units=len(out), mirrored_units=flipped, wound_wrong=wrong)


# ------------------------------------------------------------------------------------- flips

def orient_islands(isl, uvl, up=Vector((0, 0, 1)), min_strength=0.5):
    """Rotate each island about its UV centre so the 3D `up` direction runs toward +V (the garment's
    vertical up the map). Texture detail sampled in real-world mm along the UVs (texlib `bilinear` over a
    weave or knit scan) then keeps its grain on every island; pack with rotate=False afterwards. The
    direction is the UV-area-weighted mean of each triangle's gradient of p.up in UV space; an island
    whose gradients disagree (strength = |mean| / mean |gradient| under min_strength: a ring lying flat,
    a bow knot) keeps its unwrap angle. Returns {"rotated": n, "kept": n}."""
    rotated = kept = 0
    for faces in isl:
        acc, mag = Vector((0, 0)), 0.0
        for f in faces:
            ls = f.loops
            for k in range(1, len(ls) - 1):
                a, b, c = ls[0], ls[k], ls[k + 1]
                du1, du2 = b[uvl].uv - a[uvl].uv, c[uvl].uv - a[uvl].uv
                det = du1.x * du2.y - du2.x * du1.y
                if abs(det) < 1e-14:
                    continue
                h1, h2 = (b.vert.co - a.vert.co).dot(up), (c.vert.co - a.vert.co).dot(up)
                # gradient g with g.du1 = h1, g.du2 = h2
                g = Vector(((h1 * du2.y - h2 * du1.y) / det, (du1.x * h2 - du2.x * h1) / det))
                w = abs(det) * 0.5
                if g.length > 1e-12:
                    acc += g.normalized() * w
                    mag += w
        if mag <= 0 or acc.length / mag < min_strength:
            kept += 1
            continue
        turn = math.pi / 2 - math.atan2(acc.y, acc.x)
        cs, sn = math.cos(turn), math.sin(turn)
        cen = sum((l[uvl].uv for f in faces for l in f.loops), Vector((0, 0))) / sum(len(f.loops) for f in faces)
        for f in faces:
            for l in f.loops:
                d = l[uvl].uv - cen
                l[uvl].uv = cen + Vector((cs * d.x - sn * d.y, sn * d.x + cs * d.y))
        rotated += 1
    return {"rotated": rotated, "kept": kept}


def detach_folds(o, shrink=0.5, rounds=4):
    """The last resort for faces that unflip() cannot clear: any face with an exported (loop) triangle wound against
    the majority of its UV island gets UVs of its own: a regular polygon (convex, so whichever diagonal the exporter
    splits it on, its triangles agree) of `shrink` of its UV area, wound the island's way, centred where it was. It
    becomes an island of one face sampling the texels it sat on. For plain parts only (a cord, a knot): the Kunoichi
    side lacing kept 2 such triangles where a 2.2 mm cord turns tighter than its radius into an eyelet, and the export
    refuses any (2026-12-04; its own bent 3D shape still folded one quad on the other diagonal). Repeats until none is
    left (a detached face changes its old island's vote). Object mode. Returns the faces detached."""
    me = o.data
    uv = me.uv_layers.active.data
    done = []
    for _ in range(rounds):
        me.calc_loop_triangles()
        tris = me.loop_triangles
        parent = list(range(len(tris)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        seen, sign = {}, []
        for ti, t in enumerate(tris):
            a, b, c = (uv[i].uv for i in t.loops)
            ar = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)
            sign.append(0 if abs(ar) < 1e-12 else (1 if ar > 0 else -1))
            for k in range(3):
                l1, l2 = t.loops[k], t.loops[(k + 1) % 3]
                e1 = (me.loops[l1].vertex_index, round(uv[l1].uv.x, 6), round(uv[l1].uv.y, 6))
                e2 = (me.loops[l2].vertex_index, round(uv[l2].uv.x, 6), round(uv[l2].uv.y, 6))
                j = seen.setdefault((e1, e2) if e1 < e2 else (e2, e1), ti)
                if j != ti:
                    parent[find(ti)] = find(j)
        vote = defaultdict(int)
        for ti in range(len(tris)):
            vote[find(ti)] += sign[ti]
        bad = {}
        for ti, t in enumerate(tris):
            maj = 1 if vote[find(ti)] >= 0 else -1
            if sign[ti] and sign[ti] != maj:
                bad[t.polygon_index] = maj
        if not bad:
            break
        for pi, maj in bad.items():
            li = list(me.polygons[pi].loop_indices)
            U = [uv[i].uv.copy() for i in li]
            c = sum(U, Vector((0, 0))) / len(U)
            area_uv = abs(0.5 * sum(U[i - 1].x * U[i].y - U[i].x * U[i - 1].y for i in range(len(U))))
            m = len(li)
            R = math.sqrt(max(shrink * area_uv, 1e-14) / (0.5 * m * math.sin(math.tau / m)))
            for k, i in enumerate(li):
                a = maj * math.tau * k / m
                uv[i].uv = c + Vector((math.cos(a), math.sin(a))) * R
        done += sorted(bad)
    return done


def split_concave(o):
    """Quads still concave in UV after unflip, each split into two triangles on the diagonal that keeps both wound as
    the quad is (a concave quad always has one), so the exporter's own split can't fold one. Same vertices, same UVs,
    face attributes copied. The Kunoichi side lacing, 2026-12-04: 6 cord quads, one exported folded. Object mode.
    Returns the number split."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.active

    def sarea(pts):
        return 0.5 * sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    todo = []
    for f in bm.faces:
        if len(f.loops) != 4:
            continue
        ls = list(f.loops)
        pts = [tuple(lp[uvl].uv) for lp in ls]
        s = sarea(pts)
        ok = [all(sarea([pts[i] for i in t]) * s > 0 for t in tris)
              for tris in (((0, 1, 2), (0, 2, 3)), ((1, 2, 3), (1, 3, 0)))]
        if all(ok) or not any(ok):
            continue
        a, b = (0, 2) if ok[0] else (1, 3)
        todo.append((f, ls[a].vert, ls[b].vert))
    for f, va, vb in todo:
        bmesh.utils.face_split(f, va, vb)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return len(todo)


def unflip(o, nl, both_diagonals=False):
    """The unwrap solves a quad on one diagonal; the exporter may split it on the other (loop triangles),
    and a concave UV quad then gives a flipped triangle (Dorothy's sole lug grooves at the inner toe).
    Move the triangle's off-diagonal corner to the mean of its UV neighbours in that island until none
    flips; give an n-gon alone in its island its own flat shape fitted to its UVs. Works on the first
    nl faces, or the laid-out faces of a split_faces spec (object mode). Returns (corners moved, triangles
    still flipped).
    both_diagonals: also move the reflex corner of any laid-out quad that is concave in UV, whichever
    diagonal its own loop triangles use. The mirrored twin of a left quad has its vertex order reversed and
    may split on the other diagonal: a left quad that exports clean can flip on the right (the Aerobics
    footwear, 2026-11-23: one right face). Use it on mirrored pieces.
    Off by default because it would move a released UV. Run from every UV script that leaves it off, on the
    saved workbenches (2026-11-25), it changes Dorothy's clothes and nothing else: one corner of the vest
    moves 17 px at 4096. That quad (left face 623 and its twin 3057) is concave in UV but exports clean on
    both halves, so the released maps fit as they are. The boots, red boots, leotard, the Y2K pieces and tee
    come out the same either way. A new outfit's script should pass it."""
    me = o.data
    uv = me.uv_layers.active.data
    P = me.polygons
    laid = split_faces(len(P), nl)[0]
    laid_set = set(laid)

    def sarea(pts):
        return 0.5 * sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    vloops = defaultdict(list)
    for p in (P[i] for i in laid):
        for li in p.loop_indices:
            vloops[me.loops[li].vertex_index].append((p.index, li))
    moved = 0
    for _ in range(10):
        me.calc_loop_triangles()
        by_poly = defaultdict(list)
        for t in me.loop_triangles:
            if t.polygon_index in laid_set:
                by_poly[t.polygon_index].append(t)
        bad, ngons = [], []
        for pi, ts in by_poly.items():
            s = sarea([tuple(uv[li].uv) for li in P[pi].loop_indices])
            for t in ts:
                if sarea([tuple(uv[li].uv) for li in t.loops]) * s < 0:
                    if len(ts) == 2:
                        other = ts[1] if t is ts[0] else ts[0]
                        corner = next(li for li in t.loops if me.loops[li].vertex_index not in
                                      {me.loops[k].vertex_index for k in other.loops})
                        bad.append(corner)
                    else:
                        ngons.append(pi)
        if both_diagonals:            # concave quads: their reflex corner, whatever the loop triangles
            for pi in laid:
                lis = list(P[pi].loop_indices)
                if len(lis) != 4:
                    continue
                pts = [tuple(uv[li].uv) for li in lis]
                s = sarea(pts)
                for j in range(4):
                    a, b, c = pts[j - 1], pts[j], pts[(j + 1) % 4]
                    turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
                    if turn * s < 0 and lis[j] not in bad:
                        bad.append(lis[j])
        for pi in set(ngons):         # an n-gon alone in its island (a strap's end wall): its flat shape
            lis = list(P[pi].loop_indices)
            alone = all((uv[k].uv - uv[li].uv).length > 1e-7 for li in lis
                        for q, k in vloops[me.loops[li].vertex_index] if q != pi)
            if not alone:
                continue
            pts = [me.vertices[me.loops[li].vertex_index].co for li in lis]
            n = P[pi].normal
            e1 = (pts[1] - pts[0]).normalized()
            e2 = n.cross(e1)
            src = [Vector(((p - pts[0]).dot(e1), (p - pts[0]).dot(e2))) for p in pts]
            dst = [uv[li].uv.copy() for li in lis]
            if sarea([tuple(p) for p in src]) * sarea([tuple(p) for p in dst]) < 0:
                src = [Vector((p.x, -p.y)) for p in src]
            cs, cd = sum(src, Vector((0, 0))) / len(src), sum(dst, Vector((0, 0))) / len(dst)
            a = sum(((s - cs).dot(d - cd) for s, d in zip(src, dst)), 0.0)
            b = sum(((s - cs).x * (d - cd).y - (s - cs).y * (d - cd).x for s, d in zip(src, dst)), 0.0)
            ss = sum(((s - cs).length_squared for s in src), 0.0)
            ca, sa = a / ss, b / ss            # least-squares rotation and scale onto the current UVs
            for li, s in zip(lis, src):
                r = s - cs
                uv[li].uv = cd + Vector((ca * r.x - sa * r.y, sa * r.x + ca * r.y))
            moved += 1
        if not bad and not ngons:
            break
        for li in bad:
            v, here = me.loops[li].vertex_index, uv[li].uv.copy()
            same = [k for _, k in vloops[v] if (uv[k].uv - here).length < 1e-7]
            nbr = []
            for pi, k in vloops[v]:
                if k not in same:
                    continue
                lis = list(P[pi].loop_indices)
                j = lis.index(k)
                nbr += [uv[lis[j - 1]].uv.copy(), uv[lis[(j + 1) % len(lis)]].uv.copy()]
            new = sum(nbr, Vector((0, 0))) / len(nbr)
            for k in same:
                uv[k].uv = new
            moved += 1
    me.calc_loop_triangles()
    left, tris_of = 0, defaultdict(list)
    for t in me.loop_triangles:
        tris_of[t.polygon_index].append(tuple(t.loops))
    for p in (P[i] for i in laid):
        s = sarea([tuple(uv[li].uv) for li in p.loop_indices])
        left += sum(1 for ls in tris_of[p.index] if sarea([tuple(uv[k].uv) for k in ls]) * s < 0) if len(p.vertices) > 3 else 0
        if both_diagonals and len(p.vertices) == 4:
            pts = [tuple(uv[li].uv) for li in p.loop_indices]
            left += any(((pts[j][0] - pts[j - 1][0]) * (pts[(j + 1) % 4][1] - pts[j][1])
                         - (pts[j][1] - pts[j - 1][1]) * (pts[(j + 1) % 4][0] - pts[j][0])) * s < 0 for j in range(4))
    return moved, left


# ------------------------------------------------------------------------------------- mirrored sides

def uv_patch(P, uv, g, vert_faces, rings=2):
    """Left faces reached from face g through shared vertices whose UVs match, so no seam is crossed."""
    def uv_at(f, v):
        p = P[f]
        return uv[p.loop_start + list(p.vertices).index(v)].uv
    patch, frontier = {g}, [g]
    for _ in range(rings):
        step = []
        for h in frontier:
            for v in P[h].vertices:
                for f in vert_faces[v]:
                    if f not in patch and (uv_at(f, v) - uv_at(h, v)).length < 1e-6:
                        patch.add(f)
                        step.append(f)
        frontier = step
    return patch


def mirror_uvs(o, nl, group, mirror=mirror_x):
    """Right face nl + i was built as left face i mirrored with its vertex order reversed; copy loop UVs
    in reverse. Position doesn't decide the match (Dorothy's straps and laces settle up to 16 mm apart on
    the two sides). Where the face sizes differ, each corner takes the UV of the nearest point on the
    left faces around the one nearest the mirrored centre, inside that face's UV island. (Extrapolating
    one face's UVs to corners outside it sent a quad across the atlas.) group: {left face: group}.
    Returns (faces interpolated, {right face: group}). nl may be a split_faces spec: the tail is left alone."""
    if not isinstance(nl, int):
        assert nl[1] == 2 * nl[0], "mirrored faces must follow the left faces one for one"
        nl = nl[0]
    me = o.data
    uv = me.uv_layers.active.data
    V = me.vertices
    P = me.polygons
    tree = BVHTree.FromPolygons([v.co.copy() for v in V], [list(p.vertices) for p in P[:nl]])
    right_group = {}
    fallback = 0
    vert_faces = tris_of = None
    for i in range(nl):
        pl, pr = P[i], P[nl + i]
        n = len(pl.vertices)
        if len(pr.vertices) == n:
            for j in range(n):
                uv[pr.loop_start + j].uv = uv[pl.loop_start + n - 1 - j].uv
            right_group[nl + i] = group[i]
            continue
        fallback += 1
        if vert_faces is None:
            vert_faces, tris_of = defaultdict(list), defaultdict(list)
            for p in P[:nl]:
                for v in p.vertices:
                    vert_faces[v].append(p.index)
            me.calc_loop_triangles()
            for t in me.loop_triangles:
                if t.polygon_index < nl:
                    tris_of[t.polygon_index].append(tuple(t.loops))
        g = tree.find_nearest(mirror(pr.center))[2]
        patch = uv_patch(P, uv, g, vert_faces)
        for j, vi in enumerate(pr.vertices):
            q = mirror(V[vi].co)
            best, best_uv = INF, None
            for f in patch:
                for la, lb, lc in tris_of[f]:
                    a, b, c = (V[me.loops[k].vertex_index].co for k in (la, lb, lc))
                    cp = closest_point_on_tri(q, a, b, c)
                    if (cp - q).length < best:
                        w = barycentric_transform(cp, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
                        best, best_uv = (cp - q).length, w.x * uv[la].uv + w.y * uv[lb].uv + w.z * uv[lc].uv
            uv[pr.loop_start + j].uv = best_uv
        right_group[nl + i] = group[g]
    return fallback, right_group


# ------------------------------------------------------------------------------------- the gate

def overlap_raster(tris_uv, n):
    """Cells covered, and cells covered by triangles of two different faces (pixel centres), on an
    n x n grid. Takes the loop triangles, which are what the exporter writes; a fan split of a concave
    UV quad is not. tris_uv: [(face id, ((u, v), (u, v), (u, v)))].
    A pixel centre within 0.001 px of a triangle's edge covers but never clashes: two faces sharing an
    edge that runs exactly through a centre are no overlap. Without this rule an upright, unrotated pack
    reported 0 or 1 overlapping cells on the Dorothy belt from run to run, with no triangles crossing
    (2026-11-18)."""
    import numpy as np
    owner = np.full((n, n), -1, dtype=np.int64)
    firm = np.zeros((n, n), dtype=bool)
    over = np.zeros((n, n), dtype=bool)
    pairs = set()
    tol = 1e-3
    for fid, tri in tris_uv:
        (ax, ay), (bx, by), (cx, cy) = [(p[0] * n, p[1] * n) for p in tri]
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-12:
            continue
        x0, x1 = max(0, math.floor(min(ax, bx, cx))), min(n - 1, math.ceil(max(ax, bx, cx)))
        y0, y1 = max(0, math.floor(min(ay, by, cy))), min(n - 1, math.ceil(max(ay, by, cy)))
        if x1 < x0 or y1 < y0:
            continue
        ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        px, py = xs + 0.5, ys + 0.5
        l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
        l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
        l3 = 1 - l1 - l2
        inside = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if not inside.any():
            continue
        # distance in pixels to each edge: barycentric times the altitude onto that edge
        h1 = abs(det) / max(math.hypot(bx - cx, by - cy), 1e-12)
        h2 = abs(det) / max(math.hypot(cx - ax, cy - ay), 1e-12)
        h3 = abs(det) / max(math.hypot(ax - bx, ay - by), 1e-12)
        strict = (l1 * h1 > tol) & (l2 * h2 > tol) & (l3 * h3 > tol)
        yy, xx, st = ys[inside], xs[inside], strict[inside]
        cur = owner[yy, xx]
        clash = (cur >= 0) & (cur != fid) & st & firm[yy, xx]
        over[yy[clash], xx[clash]] = True
        for other in set(cur[clash].tolist()):
            pairs.add((other, fid))
        take = (cur < 0) | (st & ~firm[yy, xx])
        owner[yy[take], xx[take]] = fid
        firm[yy[take], xx[take]] = st[take]
    return int((owner >= 0).sum()), int(over.sum()), pairs


def uv_report(objs, left, face_group, size, margin_px, density, info=None, label=lambda name: name):
    """The stage-5 gate numbers for pieces sharing one atlas. left: {object name: faces laid out (the
    left side of a mirrored garment, or all faces)}; face_group: {object name: {face: group}}.
    left[name] may be a split_faces spec: a unique tail is laid out with the left faces and checked with them.
    Returns (report, layout). The gate: left_overlap_cells, zero_area_faces, flipped_faces_left,
    flipped_triangles_left and flipped_right all 0; loops_outside_0_1 0; stretched_islands empty or
    explained; texels_per_m per group at or above the floor (1,300 at 2048 on visible cloth)."""
    info = info or {}
    report = dict(size=size, margin_px=margin_px, density_relative=density, pieces={}, groups={})
    layout = []
    tris_uv = []
    flipped_tris = flipped_right = 0
    gstat = defaultdict(lambda: dict(a3=0.0, auv=0.0, faces=[]))
    zero = flipped = outside = 0
    fid = 0
    meta = []            # fid -> (piece, group, 3D centre in mm)
    island_rows = []     # (piece, group, faces, centre mm, [(a3, auv) per face])
    for o in objs:
        me = o.data
        uv = me.uv_layers.active.data
        laid, mirrored = split_faces(len(me.polygons), left[o.name])
        laid_set, mirrored = set(laid), set(mirrored)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        lf = [bm.faces[i] for i in laid]
        me.calc_loop_triangles()
        tris_of = defaultdict(list)
        for t in me.loop_triangles:
            if t.polygon_index in laid_set:
                tris_of[t.polygon_index].append(tuple(tuple(uv[i].uv) for i in t.loops))
        for faces in islands(bm, lf, uvl):
            signs = [uv_area(f, uvl, True) for f in faces]
            major = 1 if sum(1 for s in signs if s > 0) >= len(signs) / 2 else -1
            flipped += sum(1 for s in signs if s * major < 0)
            for f in faces:
                for (ax, ay), (bx, by), (cx, cy) in tris_of[f.index]:
                    if ((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) * major < 0:
                        flipped_tris += 1
            c = sum((f.calc_center_median() for f in faces), Vector()) / len(faces) * 1000
            island_rows.append((label(o.name), face_group[o.name][faces[0].index], len(faces), [round(x) for x in c],
                                [(f.calc_area(), uv_area(f, uvl)) for f in faces]))
        # a mirrored side has one winding throughout: quads and triangles as the exporter splits them
        # (loop triangles), n-gons by their outline, since the export triangulates those in UV space
        rsign = []
        for t in me.loop_triangles:
            if t.polygon_index in mirrored and me.polygons[t.polygon_index].loop_total <= 4:
                (ax, ay), (bx, by), (cx, cy) = (uv[i].uv for i in t.loops)
                rsign.append((bx - ax) * (cy - ay) - (cx - ax) * (by - ay))
        rsign += [uv_area(bm.faces[i], uvl, True) for i in mirrored if len(bm.faces[i].verts) > 4]
        pos = sum(1 for s in rsign if s > 1e-14)
        flipped_right += min(pos, sum(1 for s in rsign if s < -1e-14))
        for f in bm.faces:
            a_uv = uv_area(f, uvl)
            if a_uv < 1e-12:
                zero += 1
            outside += sum(1 for l in f.loops if not (-1e-4 <= l[uvl].uv.x <= 1.0001 and -1e-4 <= l[uvl].uv.y <= 1.0001))
        for f in lf:
            g = face_group[o.name][f.index]
            a3, a_uv = f.calc_area(), uv_area(f, uvl)
            st = gstat[g]
            st["a3"] += a3
            st["auv"] += a_uv
            st["faces"].append((a3, a_uv))
            pts = [(round(l[uvl].uv.x, 5), round(l[uvl].uv.y, 5)) for l in f.loops]
            tris_uv += [(fid, tri) for tri in tris_of[f.index]]
            meta.append((label(o.name), g, [round(x * 1000) for x in f.calc_center_median()]))
            layout.append(dict(piece=label(o.name), group=g, uv=pts))
            fid += 1
        report["pieces"][o.name] = info.get(o.name, {})
        bm.free()
    for g, st in gstat.items():
        d = math.sqrt(st["auv"] / st["a3"]) * size if st["a3"] else 0
        ratios = sorted((math.sqrt(auv / a3) * size / d if a3 > 0 and d > 0 else 0, a3) for a3, auv in st["faces"])
        total = sum(a for _, a in ratios)

        def pct(q):
            acc = 0
            for r, a in ratios:
                acc += a
                if acc >= q * total:
                    return round(r, 2)
            return round(ratios[-1][0], 2)
        report["groups"][g] = dict(area_cm2=round(st["a3"] * 1e4, 1), texels_per_m=round(d),
                                   face_density_p5=pct(0.05), face_density_p95=pct(0.95))
    covered, over, pairs = overlap_raster(tris_uv, 2048)
    report.update(fill_percent=round(100 * covered / 2048 ** 2, 1), left_overlap_cells=over,
                  zero_area_faces=zero, flipped_faces_left=flipped, flipped_triangles_left=flipped_tris,
                  flipped_right=flipped_right, loops_outside_0_1=outside)
    report["overlap_pairs"] = [[meta[a], meta[b]] for a, b in sorted(pairs)[:30]]
    bad = []
    for piece, g, nf, c, fa in island_rows:        # islands with faces far off their group's density
        d = report["groups"][g]["texels_per_m"]
        r = sorted(math.sqrt(auv / a3) * size / d for a3, auv in fa if a3 > 1e-12)
        if r and (r[0] < 0.6 or r[-1] > 1.6):
            bad.append(dict(piece=piece, group=g, faces=nf, centre_mm=c, min=round(r[0], 2), max=round(r[-1], 2)))
    report["stretched_islands"] = bad
    return report, layout



def checker_material(name, cells, n=2048):
    """A review material for stage 5: a checker of `cells` squares across an n x n map, its squares tinted by which
    eighth of the map they lie in, so neighbouring eighths differ in hue. Even squares on the garment mean even
    texel density; squares that don't line up mark a UV seam. Drawn unfiltered (Closest), in Workbench's TEXTURE
    colour mode (render_dorothy_review.py, render_aerobics_review.py)."""
    import bpy
    import numpy as np
    yy, xx = np.mgrid[0:n, 0:n]
    odd = ((xx * cells // n + yy * cells // n) % 2).astype(np.float32)
    h = ((xx * 8 // n) + (yy * 8 // n) * 3) % 8 / 8.0
    rgb = np.stack([0.55 + 0.4 * np.cos(2 * np.pi * (h + k / 3)) for k in range(3)], axis=-1)
    rgba = np.concatenate([rgb * (0.45 + 0.55 * odd)[..., None], np.ones((n, n, 1))], axis=-1)
    img = bpy.data.images.new(name, n, n, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    node.interpolation = "Closest"
    mat.node_tree.nodes.active = node
    return mat


# ------------------------------------------------------------------------------------- adding a part to a finished item
# references/uv-layout.md, "Adding a part to a finished item": move or add islands after the pack, prove the rest by a hash.

def free_room(objs, w_px, h_px, size, skip=(), margin=24, q=4, extra=()):
    """The lower left corner (px) of a free w x h px box on the size x size map, or None: clear of every island of objs
    (the loop triangles of their active UV map, but the (object name, face index) pairs in skip) and of the UV triangles
    in extra (3 x 2 arrays: islands placed already, a reserved block) by about `margin` px, and of the map's edge by as
    much. Searched on a 1/q map, row by row from the bottom and then from the left, so it is the lowest box that fits and
    late parts stack upward. Object mode. The Sock Hop dress's badge patch (385 x 686 px) and the scarf's four islands
    went in this way at 4096, margin 24 and q 4 [mine] (tools/uv_sock_hop_dress.py --badge, --scarf)."""
    import numpy as np
    import texlib as tl
    n = size // q
    tris = list(extra)
    for o in objs:
        me = o.data
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            if (o.name, t.polygon_index) not in skip:
                tris.append(uv[list(t.loops)])
    tri, _ = tl.raster(np.array(tris), n)
    occ = (tri >= 0).reshape(n, n)
    r = math.ceil(margin / q) + 1
    grow = occ.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            grow |= np.roll(np.roll(occ, dy, 0), dx, 1)
    grow[:r], grow[-r:], grow[:, :r], grow[:, -r:] = True, True, True, True
    sat = np.pad(grow.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    bw, bh = math.ceil(w_px / q), math.ceil(h_px / q)
    best = None
    for y in range(0, n - bh):
        row = sat[y + bh, bw:] - sat[y, bw:] - sat[y + bh, :n + 1 - bw] + sat[y, :n + 1 - bw]
        free = np.flatnonzero(row == 0)
        if len(free):
            best = (int(free[0]) * q, y * q)
            break
    return best


def place_islands(o, isl_faces, objs, size, placed, keep_clear=(), margin=24):
    """Move each UV island of o (lists of face indices), largest in 3D first, into free room on the size x size map
    (free_room): clear of the islands of objs (the finished item's pieces, not o), of keep_clear (UV triangles, 3 x 2: a
    reserved block such as a fur-card sprite) and of `placed`, upright or turned 90 degrees, whichever box lies lower
    (upright on a tie). It only moves: lay each island out at the item's density first. placed collects the UV triangles
    of every island placed; pass the same list for each object of the part, so they clear each other. Object mode.
    Returns per island dict(faces, turn, corner_px, size_px). The Sock Hop scarf (band, knot and two ends) went into the
    room the dress's layout left, round the collar's fur block (tools/uv_sock_hop_dress.py --scarf; stage5-uv.json,
    "scarf")."""
    import numpy as np
    me, uvs = o.data, o.data.uv_layers.active.data
    out = []
    for faces in sorted(isl_faces, key=lambda fs: -sum(me.polygons[f].area for f in fs)):
        loops = [l for f in faces for l in me.polygons[f].loop_indices]
        uv = np.array([tuple(uvs[l].uv) for l in loops])
        lo, hi = uv.min(0), uv.max(0)
        c = (lo + hi) / 2
        best = None
        for turn in (0, 90):
            w, h = (hi - lo) * size if turn == 0 else (hi - lo)[::-1] * size
            corner = free_room(objs, w, h, size, margin=margin, extra=list(keep_clear) + placed)
            if corner is not None and (best is None or corner[1] < best[1][1]):
                best = (turn, corner, (w, h))
        assert best is not None, f"{o.name}: no free room for an island of {len(faces)} faces"
        turn, corner, (w, h) = best
        to = (np.array(corner, float) + np.array([w, h]) / 2) / size
        d = uv - c
        if turn:
            d = np.stack([-d[:, 1], d[:, 0]], 1)
        new = d + to
        for l, p in zip(loops, new):
            uvs[l].uv = tuple(p)
        me.calc_loop_triangles()
        fs = set(faces)
        placed.extend(np.array([tuple(uvs[l].uv) for l in t.loops]) for t in me.loop_triangles if t.polygon_index in fs)
        out.append(dict(faces=len(faces), turn=turn, corner_px=list(corner), size_px=[round(float(w), 1), round(float(h), 1)]))
    return out


def uv_hash(objs, skip=None):
    """An md5 hex digest over objs' UVs (the active map per loop, float32, but the loops of the faces in skip[object
    name]) and their vertex positions (float32), object by object in objs' order. Take it before and after adding a part:
    equal digests mean no other UV and no vertex moved. The Sock Hop dress's --badge and --scarf report it as
    rest_unchanged (tools/uv_sock_hop_dress.py; stage5-uv.json)."""
    import hashlib
    import numpy as np
    skip = skip or {}
    h = hashlib.md5()
    for o in objs:
        me = o.data
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        keep = np.ones(len(me.loops), bool)
        for f in skip.get(o.name, ()):
            keep[list(me.polygons[f].loop_indices)] = False
        h.update(uv[keep].tobytes())
        co = np.zeros(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        h.update(co.tobytes())
    return h.hexdigest()


# ------------------------------------------------- one item's pieces, built left first, laid out together
# Stage 5's run as tools/uv_sock_hop_shoes.py did it, so each item's script keeps only its seams (one layout per piece)
# and its numbers. A run is reproducible since cut_topology sorts what it walks (2026-11-28: before, the Sock Hop shoes'
# cuts moved a few edges from run to run, and the pack with them), so uv_hash before and after proves a refactor.

def lay_out(objs, laid, layouts, tag_name, density, grain=(), straight_fit=None, info=None, smart_angle=66.0,
            refold_angle=50.0, given=None):
    """Unwrap each piece's laid faces (laid: name -> face indices) up to the pack, piece by piece in objs' order:
    - layouts[name](bm, laid faces, co, tag) -> (groups {face index: group}, seam edges, faces to smart-project, info);
      its info's "straight" lists the region codes (tag_name, a face int attribute) whose quad grids are laid straight,
      "straight_faces" face indices (an island all in it is laid straight: a facing that shares its region);
    - every seam cleared, the layout's set, the rest unwrapped MINIMUM_STRETCH, the listed faces smart-projected;
    - islands that fold over themselves (folded_islands) re-unwrapped angle-based, then smart-projected;
    - grids of 8 quads or more in a straight region laid straight (straighten, spread; straight_fit(region) -> its fit,
      "mean" by default);
    - the pieces in grain oriented (orient_islands), every island scaled to its group's density (scale_islands), islands
      with faces off 0.6-1.6 of their own density reported ("uneven_islands"), the grain pieces' UVs pinned for the pack.
    - given {name: corner attribute}: that piece's UVs are the attribute's x, y (a FLOAT_VECTOR corner attribute: its
      flat pattern, e.g. a Marvelous Designer drape's), not an unwrap; the layout's seams must part its pieces.
    Returns (face_group {name: groups}, info {name: dict}); info starts from the given dict."""
    import bpy
    info = {} if info is None else info
    straight_fit = straight_fit or (lambda region: "mean")
    face_group = {}
    for o in objs:
        oi = info.setdefault(o.name, {})
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        me = o.data
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        bm.normal_update()
        tag = bm.faces.layers.int.get(tag_name)
        faces_laid = [bm.faces[i] for i in laid[o.name]]
        laid_set = set(faces_laid)
        co = {v.index: v.co.copy() for v in bm.verts}
        for e in bm.edges:
            e.seam = False
        groups, seams, smart, li = layouts[o.name](bm, faces_laid, co, tag)
        straight_tags = set(li.pop("straight", ()))
        straight_faces = set(li.pop("straight_faces", ()))
        oi.update(li)
        for e in seams:
            e.seam = True
        oi["seam_edges"] = len(seams)
        smart_idx = {f.index for f in smart}
        for f in bm.faces:
            f.select_set(f in laid_set and f.index not in smart_idx)
        bmesh.update_edit_mesh(me)
        if len(smart_idx) < len(faces_laid):
            bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=20,
                              no_flip=True)
        if smart_idx:
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            for f in bm.faces:
                f.select_set(f.index in smart_idx)
            bmesh.update_edit_mesh(me)
            bpy.ops.uv.smart_project(angle_limit=math.radians(smart_angle), margin_method="FRACTION", island_margin=0.0,
                                     area_weight=0.0, correct_aspect=True, scale_to_bounds=False)

        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        if given and o.name in given:               # its own flat pattern
            src = bm.loops.layers.float_vector[given[o.name]]
            for i in laid[o.name]:
                for lp in bm.faces[i].loops:
                    lp[uvl].uv = (lp[src].x, lp[src].y)
            bmesh.update_edit_mesh(me)
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            uvl = bm.loops.layers.uv.active
            oi["given_uv"] = given[o.name]
        tag = bm.faces.layers.int.get(tag_name)
        faces_laid = [bm.faces[i] for i in laid[o.name]]
        isl = islands(bm, faces_laid, uvl)
        for method in ("ANGLE_BASED", "SMART"):     # islands the unwrap folded over themselves
            folded = [i for i in folded_islands(isl, uvl) if i not in smart_idx]
            if not folded:
                break
            fs = set(folded)
            for f in bm.faces:
                f.select_set(f.index in fs)
            bmesh.update_edit_mesh(me)
            if method == "SMART":
                bpy.ops.uv.smart_project(angle_limit=math.radians(refold_angle), margin_method="FRACTION",
                                         island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
            else:
                bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            uvl = bm.loops.layers.uv.active
            tag = bm.faces.layers.int.get(tag_name)
            faces_laid = [bm.faces[i] for i in laid[o.name]]
            isl = islands(bm, faces_laid, uvl)
            oi[f"reunwrapped_{method.lower()}"] = len(folded)
        straightened = []
        for faces in isl:
            straight = faces[0][tag] in straight_tags or all(f.index in straight_faces for f in faces)
            if straight and len(faces) >= 8 and all(len(f.verts) == 4 for f in faces):
                try:
                    straightened.append(dict(region=faces[0][tag],
                                             **straighten(faces, uvl, spread=True, fit=straight_fit(faces[0][tag]))))
                except AssertionError:
                    straightened.append(dict(not_a_grid=len(faces), region=faces[0][tag]))
        if straightened:
            oi["straightened"] = straightened
        if o.name in grain:
            oi["oriented"] = orient_islands(isl, uvl)
        scale_islands(isl, uvl, groups, density)
        uneven = []                                 # islands with faces off 0.6-1.6 of their own density: how much, where
        for faces in isl:
            a3, auv = sum(f.calc_area() for f in faces), sum(uv_area(f, uvl) for f in faces)
            if a3 <= 0 or auv <= 0:
                continue
            d = math.sqrt(auv / a3)
            rs = [(math.sqrt(uv_area(f, uvl) / f.calc_area()) / d, f) for f in faces if f.calc_area() > 1e-12]
            if not any(r > 1.6 or r < 0.6 for r, _ in rs):
                continue
            off = [f for r, f in rs if r > 1.25 or r < 0.8]
            c = sum((f.calc_center_median() for f in off), Vector()) / max(1, len(off)) * 1000
            uneven.append(dict(faces=len(faces), group=groups[faces[0].index], min=round(min(r for r, _ in rs), 2),
                               max=round(max(r for r, _ in rs), 2),
                               area_share_off_0_8_to_1_25=round(sum(f.calc_area() for f in off) / a3, 3),
                               off_faces_centre_mm=[round(x) for x in c]))
        if uneven:
            oi["uneven_islands"] = uneven
        for f in faces_laid:                        # pinned islands keep their angle in the pack
            for lp in f.loops:
                lp[uvl].pin_uv = o.name in grain
        bmesh.update_edit_mesh(me)
        face_group[o.name] = groups
        oi["islands"] = len(isl)
        oi["smart_faces"] = len(smart_idx)
        bpy.ops.object.mode_set(mode="OBJECT")
        o.select_set(False)
        print(f"OUT {o.name}: laid out {len(laid[o.name])} faces, {len(isl)} islands", oi)
    return face_group, info


def pack_item(objs, laid, size, margin_px, rotate_method="ANY", shape_method="CONCAVE"):
    """Blender's pack of every laid face of objs into one square, margin_px apart at size; pinned islands (lay_out's grain)
    keep their angle. Unpins everything after."""
    import bpy
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        bm.faces.ensure_lookup_table()
        keep = set(laid[o.name])
        for f in bm.faces:
            f.select_set(f.index in keep)
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method=rotate_method, scale=True,
                            merge_overlap=False, margin_method="FRACTION", margin=margin_px / size, pin=True,
                            pin_method="ROTATION", shape_method=shape_method)
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].pin_uv = False
        bmesh.update_edit_mesh(o.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in objs:
        o.select_set(False)


def mirror_item(objs, spec, face_group, group_names, attr_name, info):
    """After the pack: unflip each piece's exported triangles (both diagonals), copy the left UVs to the right
    (mirror_uvs), and write each face's group index (group_names' order) to the face attribute attr_name for the texture
    stage. Records unflip_moves/flipped_after and right_interpolated_faces in info[name]."""
    for o in objs:
        moved, left = unflip(o, spec[o.name], both_diagonals=True)
        if moved or left:
            info[o.name].update(unflip_moves=moved, flipped_after=left)
        fb, rg = mirror_uvs(o, spec[o.name], face_group[o.name])
        info[o.name]["right_interpolated_faces"] = fb
        me = o.data
        attr = me.attributes.get(attr_name) or me.attributes.new(attr_name, "INT", "FACE")
        attr.data.foreach_set("value", [group_names.index(face_group[o.name].get(i) or rg[i])
                                        for i in range(len(me.polygons))])


# ------------------------------------------------------------------------------------- export

def uv_ear_clip(bm, faces):
    """Triangulate n-gons by clipping ears that are valid in UV space, so that no exported UV triangle
    flips. Blender's own splits (BEAUTY, EAR_CLIP, loop_triangles) work in 3D, and a mirrored n-gon can split
    differently from its twin (the right boot's UVs are the left's, mirrored). Of the valid ears, clip the
    one with the shortest diagonal in 3D: taking the first one made two lace-facing triangles cut through
    neighbouring faces (2026-11-18). Run check_garment's crossing test afterwards all the same."""
    uv = bm.loops.layers.uv.active

    def cross(a, b, c):
        return (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)
    for face in faces:
        while len(face.verts) > 3:
            loops = list(face.loops)
            pts = [lp[uv].uv.copy() for lp in loops]
            n = len(pts)
            sign = 1 if sum(pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y for i in range(n)) > 0 else -1
            best = None
            for i in range(n):
                a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
                if cross(a, b, c) * sign <= 1e-14:
                    continue
                others = [p for j, p in enumerate(pts) if j not in ((i - 1) % n, i, (i + 1) % n)]
                if any(cross(a, b, p) * sign >= 0 and cross(b, c, p) * sign >= 0 and cross(c, a, p) * sign >= 0
                       for p in others):
                    continue
                d = (loops[i - 1].vert.co - loops[(i + 1) % n].vert.co).length
                if best is None or d < best[0]:
                    best = (d, i)
            if best is None:
                raise RuntimeError("an n-gon's UV outline is not simple; no ear to clip")
            i = best[1]
            new, _ = bmesh.utils.face_split(face, loops[i - 1].vert, loops[(i + 1) % n].vert)
            face = new if len(face.verts) == 3 else face


def uv_winding(obj, side=lambda c: c.x > 0):
    """Exported triangles whose UV winding disagrees with the majority on their side of the body
    (side(face centre) -> bool). A garment that isn't mirrored has one side; any count above 0 is a
    triangle that samples its texture mirrored."""
    import numpy as np
    me = obj.data
    me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    bad = 0
    for s in (True, False):
        signs = []
        for tri in me.loop_triangles:
            if side(me.polygons[tri.polygon_index].center) != s:
                continue
            a, b, c = (uv[i] for i in tri.loops)
            area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(area) > 1e-12:
                signs.append(area > 0)
        bad += min(sum(signs), len(signs) - sum(signs))
    return bad
