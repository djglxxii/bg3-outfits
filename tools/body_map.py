"""Vertex-for-vertex map between two vanilla bodies that share one base mesh (HUM_F and HUM_FS).

Body Types 1 and 3 have the same vertex and triangle counts and the same hide regions, but a different
vertex order, partly different UVs and some flipped diagonals: their vertex valences differ, so
connectivity alone can't carry a match across the whole body
(.claude/skills/bg3-outfit-blender/references/other-bodies.md §2).
This recovers the correspondence from geometry and connectivity together:
1. Weld each body's glTF vertices by position (UV seams split them).
2. Warp A onto B with the skeletons: each A vertex moves by its own skin weights and, per bone, the
   transform from A's rest pose to B's (inverse bind matrices; a bone B lacks uses its nearest ancestor
   that B has, so Shoulder_Twist_L follows Shoulder_L).
3. Seed with vertices whose UV is unique on both bodies, with the same hide code (COLOR_0 green), whose
   warped positions agree within SEED_MM.
4. Grow best first across edges: for a paired vertex x -> y, each unpaired neighbour x' of x is scored
   against each unpaired neighbour y' of y with the same hide code, by how far y' lies from where x'
   should land (its warped position moved by the displacement of x -> y). The best pair under GROW_MM is
   taken first. A last pass widens the search to B's two-ring for vertices next to flipped diagonals.

Output (derived from the local Larian extracts, so it stays in the ignored reference/game/):
  reference/game/bodies/map_<A>_<B>.npz with
    pos_a, pos_b   welded positions in the glTF frame (Y up); row i of one pairs with row i of the other
    tris           A's triangles on those rows
    code           A's hide code per row
  Only paired vertices are kept, and only triangles whose corners are all paired.

  python tools/body_map.py HUM_F HUM_FS
  python tools/body_map.py HUM_F GNO_F --bone-scale
  python tools/body_map.py HUM_F HUM_M --surface      (not one base mesh: build_surface, 2026-12-07)

It takes exactly two body names, both extracted to reference/game/bodies/, and --bone-scale; anything else
stops with the usage before any file is written (--help prints it).

--bone-scale stretches the skeleton warp along each bone (skeleton_warp), for a body whose limbs are a different
length. Without it the gnome map anchored 81.6% and turned 446 triangles over; with it, 93.0% and 24
(projects/dorothy/review/gnome-plan.md §8). HUM_FS is mapped without it, as released.
"""
import heapq
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BODIES = ROOT / "reference/game/bodies"
SEED_MM = 30.0                    # warped A vs B, for a UV-unique seed (the warp's 90th percentile: 34.5 mm)
GROW_MM = 6.0                     # predicted vs actual position, one edge away from a paired vertex
PRUNE_FIT, PRUNE_ROUNDS = 0.75, 12   # unpair a vertex when fewer of its neighbours land near its partner
FILL_ITERS = 400
UNFOLD_ROUNDS = 6
KINDS = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Gltf:
    """The converted reference glTF of one vanilla body. Divine interleaves the vertex attributes in one
    buffer view (72-byte stride): read every accessor with its view's byteStride."""

    def __init__(self, prefix):
        self.path = BODIES / prefix / f"{prefix}_NKD_Body_A.gltf"
        self.json = json.loads(self.path.read_text(encoding="utf-8"))
        self.blob = self.path.with_suffix(".bin").read_bytes()

    def accessor(self, i):
        acc = self.json["accessors"][i]
        view = self.json["bufferViews"][acc["bufferView"]]
        kind, n = KINDS[acc["componentType"]], WIDTHS[acc["type"]]
        size = np.dtype(kind).itemsize * n
        stride = view.get("byteStride") or size
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        raw = np.frombuffer(self.blob, np.uint8, stride * (acc["count"] - 1) + size, start)
        rows = np.lib.stride_tricks.as_strided(raw, (acc["count"], size), (stride, 1)).copy()
        return rows.view(kind).reshape(acc["count"], n)

    def lod0(self):
        mesh = next(m for m in self.json["meshes"] if m["name"].endswith("_Mesh"))
        return mesh["primitives"][0]

    def skin(self):
        """Joint names, rest world matrices (inverse of the inverse bind matrices), node parents."""
        skin = self.json["skins"][0]
        nodes = self.json["nodes"]
        names = [nodes[j]["name"] for j in skin["joints"]]
        ibm = self.accessor(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        parent = {}
        for node in nodes:
            for child in node.get("children", []):
                parent[nodes[child].get("name")] = node.get("name")
        return names, np.linalg.inv(ibm.astype(np.float64)), parent


class Body:
    def __init__(self, prefix):
        self.prefix = prefix
        self.gltf = Gltf(prefix)
        prim = self.gltf.lod0()
        attr = prim["attributes"]
        pos = self.gltf.accessor(attr["POSITION"]).astype(np.float64)
        uv = self.gltf.accessor(attr["TEXCOORD_0"]).astype(np.float64)
        code = self.gltf.accessor(attr["COLOR_0"])[:, 1].astype(int)
        tris = self.gltf.accessor(prim["indices"]).reshape(-1, 3).astype(int)
        self.raw_pos = pos
        self.joints = self.gltf.accessor(attr["JOINTS_0"]).astype(int)
        self.weights = self.gltf.accessor(attr["WEIGHTS_0"]).astype(np.float64)
        keys = np.round(pos, 6)
        _, first, inverse = np.unique(keys, axis=0, return_index=True, return_inverse=True)
        self.wid = inverse.ravel()                      # welded id per glTF vertex
        self.pos = pos[first]
        t = self.wid[tris]
        self.tris = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        self.code = np.zeros(len(self.pos), int)
        self.code[self.wid] = code
        self.uvs = [set() for _ in self.pos]
        for i, w in enumerate(self.wid):
            self.uvs[w].add(tuple(np.round(uv[i], 4)))
        self.ring = [set() for _ in self.pos]
        for a, b, c in self.tris:
            self.ring[a] |= {b, c}
            self.ring[b] |= {a, c}
            self.ring[c] |= {a, b}

    def ring2(self, x):
        out = set(self.ring[x])
        for y in self.ring[x]:
            out |= self.ring[y]
        out.discard(x)
        return out


def segment_bone(name, parent, children):
    """The bone whose segment (its head to its main child's head) a bone's vertices stretch along, or None
    for a rigid bone. A twist bone lies along its limb, so it takes the nearest non-twist ancestor's segment.
    The main child is the one that continues the limb: not a twist bone, Neck_M over the scapulae, the middle
    finger at the wrist. A bone with no such single child (Root_M, end bones) stays rigid."""
    while "Twist" in name:
        name = parent[name]
    kids = [k for k in children.get(name, []) if "Twist" not in k]
    if len(kids) > 1:
        kids = [k for k in kids if k.startswith(("Neck_", "MiddleFinger1_"))]
    return (name, kids[0]) if len(kids) == 1 else None


def skeleton_warp(a, b, bone_scale=False):
    """A's welded positions moved onto B by linear blend skinning with per-bone rest-to-rest transforms.

    The rest-to-rest transforms are rigid, so they can't carry a body with shorter limbs: the gnome's shin is
    48% of Body Type 1's, and shin vertices bound to the knee landed below her floor. With bone_scale, each
    bone's move also stretches along its segment so that the segment's child joint lands on B's child joint;
    offsets across the bone are kept. Off by default, so the released HUM_F -> HUM_FS map reproduces."""
    names_a, rest_a, parent_a = a.gltf.skin()
    names_b, rest_b, _ = b.gltf.skin()
    index_a = {n: i for i, n in enumerate(names_a)}
    index_b = {n: i for i, n in enumerate(names_b)}
    children = {}
    for n in names_a:
        children.setdefault(parent_a.get(n), []).append(n)
    moves = []
    for i, name in enumerate(names_a):
        n = name
        while n not in index_b:
            n = parent_a[n]
        seg = segment_bone(name, parent_a, children) if bone_scale else None
        if seg is None or not all(s in index_b for s in seg):
            moves.append(rest_b[index_b[n]] @ np.linalg.inv(rest_a[i]))
            continue
        bone, child = seg
        ra, rb = rest_a[index_a[bone]], rest_b[index_b[bone]]
        ca = (np.linalg.inv(ra) @ rest_a[index_a[child]][:, 3])[:3]     # child joint in the bone's own frame
        cb = (np.linalg.inv(rb) @ rest_b[index_b[child]][:, 3])[:3]
        stretch = np.eye(4)
        stretch[:3, :3] += np.outer(cb - ca, ca) / (ca @ ca)            # sends ca to cb, keeps offsets across
        moves.append(rb @ stretch @ np.linalg.inv(ra))
    moves = np.array(moves)
    homog = np.c_[a.raw_pos, np.ones(len(a.raw_pos))]
    warped = np.zeros_like(a.raw_pos)
    for k in range(4):
        warped += a.weights[:, k:k + 1] * np.einsum("nij,nj->ni", moves[a.joints[:, k]], homog)[:, :3]
    out = np.zeros_like(a.pos)
    out[a.wid] = warped
    return out


def flips_explained(a, b, m):
    """A edges with no B edge between their partners, and how many of them are the diagonal of a quad
    that B splits along the other diagonal (both bodies triangulate the same quads differently)."""
    tris_of = {}
    for t in a.tris:
        for u, v in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            tris_of.setdefault(frozenset((u, v)), []).append(t)
    missing = flipped = 0
    for e, ts in tris_of.items():
        u, v = tuple(e)
        if u not in m or v not in m or m[v] in b.ring[m[u]]:
            continue
        missing += 1
        if len(ts) == 2:
            p, q = [next(x for x in t if x not in e) for t in ts]
            if p in m and q in m and m[q] in b.ring[m[p]]:
                flipped += 1
    return missing, flipped


def build(pa, pb, bone_scale=False):
    a, b = Body(pa), Body(pb)
    warped = skeleton_warp(a, b, bone_scale)
    if bone_scale:
        print("OUT skeleton warp stretched along each bone (--bone-scale)")
    m, back = {}, {}

    def unique_owner(body):
        owners = {}
        for w, keys in enumerate(body.uvs):
            for k in keys:
                owners.setdefault(k, set()).add(w)
        return {k: next(iter(ws)) for k, ws in owners.items() if len(ws) == 1}

    ua, ub = unique_owner(a), unique_owner(b)
    for k, x in ua.items():
        y = ub.get(k)
        if y is None or x in m or y in back or a.code[x] != b.code[y]:
            continue
        if np.linalg.norm(warped[x] - b.pos[y]) * 1000 < SEED_MM:
            m[x], back[y] = y, x
    seeds = len(m)

    heap = []

    def push(x, wide=False):
        y = m[x]
        shift = b.pos[y] - warped[x]
        for xn in a.ring[x]:
            if xn in m:
                continue
            want = warped[xn] + shift
            for yn in (b.ring2(y) if wide else b.ring[y]):
                if yn in back or b.code[yn] != a.code[xn]:
                    continue
                d = np.linalg.norm(want - b.pos[yn]) * 1000
                if d < GROW_MM * (2 if wide else 1):
                    heapq.heappush(heap, (d, xn, yn, x))

    def drain(wide=False):
        for x in list(m):
            push(x, wide)
        added = 0
        while heap:
            d, xn, yn, _ = heapq.heappop(heap)
            if xn in m or yn in back:
                continue
            m[xn], back[yn] = yn, xn
            added += 1
            push(xn, wide)
        return added

    grown = drain()
    widened = drain(wide=True)

    def fit(x):
        """Share of x's paired neighbours whose partners lie within the two-ring of x's partner (a flipped
        diagonal moves a neighbour to the two-ring, a wrong pair moves it further)."""
        near = b.ring2(m[x])
        paired = [xn for xn in a.ring[x] if xn in m]
        return sum(m[xn] in near for xn in paired) / len(paired) if paired else 0.0

    repaired = 0
    for _ in range(PRUNE_ROUNDS):
        bad = [x for x in list(m) if fit(x) < PRUNE_FIT]
        if not bad:
            break
        for x in bad:
            del back[m[x]]
            del m[x]
        repaired += len(bad)
        drain()
        drain(wide=True)
    missing_edges, flipped = flips_explained(a, b, m)
    rows = sorted(m)
    pos_a, pos_b = a.pos[rows], b.pos[[m[x] for x in rows]]

    edges_a = {frozenset((u, v)) for u in range(len(a.pos)) for v in a.ring[u] if u in m and v in m}
    on_b = sum(1 for e in edges_a if m[min(e)] in b.ring[m[max(e)]])
    tris_b = {frozenset(t) for t in b.tris}
    tri_hit = sum(1 for t in a.tris if all(x in m for x in t) and frozenset(m[x] for x in t) in tris_b)
    uv_agree = [bool(a.uvs[x] & b.uvs[m[x]]) for x in rows if any(k in ub or k in ua for k in a.uvs[x])]
    shift = np.linalg.norm(pos_b - warped[rows], axis=1) * 1000
    jump = [np.linalg.norm((b.pos[m[u]] - warped[u]) - (b.pos[m[v]] - warped[v])) * 1000
            for e in edges_a for u, v in [tuple(e)]]
    print(f"OUT {pa}: {len(a.pos)} welded vertices, {len(a.tris)} triangles; {pb}: {len(b.pos)}, {len(b.tris)}")
    print(f"OUT paired {len(m)} of {len(a.pos)} ({len(m) / len(a.pos):.2%}): {seeds} UV seeds, "
          f"{grown} grown, {widened} from the two-ring pass; {repaired} unpaired and regrown")
    print(f"OUT {pa} edges whose ends pair with a {pb} edge: {on_b} of {len(edges_a)} ({on_b / len(edges_a):.2%})")
    print(f"OUT {pa} triangles pairing with a {pb} triangle: {tri_hit} of {len(a.tris)} "
          f"({tri_hit / len(a.tris):.2%})")
    print(f"OUT unmatched edges that are the other diagonal of the same quad on {pb}: {flipped} of "
          f"{missing_edges}")
    print(f"OUT pairs sharing a UV, where one side has a unique UV: {np.mean(uv_agree):.2%}")
    print(f"OUT skeleton warp's residual at the pairs: median {np.median(shift):.1f} mm, "
          f"95% {np.percentile(shift, 95):.1f}, max {shift.max():.1f}")
    print(f"OUT residual change along an edge: median {np.median(jump):.2f} mm, 99% "
          f"{np.percentile(jump, 99):.2f}, max {max(jump):.2f}")
    missing = np.array(sorted(set(range(len(a.pos))) - set(m)), int)
    if len(missing):
        h = a.pos[missing, 1]
        print(f"OUT unpaired {pa} vertices: {len(missing)}, heights {h.min():.3f}-{h.max():.3f}, codes "
              f"{sorted(set(a.code[missing].tolist()))}")

    # Anchors: pairs whose every paired neighbour lands within the partner's two-ring. (The skeleton warp's
    # residual is no test: it changes by up to an edge length between true pairs, because the warp knows
    # nothing of local shape.) The other vertices are filled smoothly and put back on B's surface; where a
    # triangle comes out turned over, its corners lose their anchors and are filled again.
    anchor = np.array([x in m and fit(x) == 1.0 for x in range(len(a.pos))])
    paired_anchors = int(anchor.sum())
    ring = [np.array(sorted(r), int) for r in a.ring]

    def normals(pos, tris):
        n = np.cross(pos[tris[:, 1]] - pos[tris[:, 0]], pos[tris[:, 2]] - pos[tris[:, 0]])
        return n, np.linalg.norm(n, axis=1)

    na, la = normals(a.pos, a.tris)
    for round_ in range(UNFOLD_ROUNDS):
        shift = np.zeros_like(a.pos)
        shift[anchor] = b.pos[[m[x] for x in np.flatnonzero(anchor)]] - warped[anchor]
        free = np.flatnonzero(~anchor)
        for _ in range(FILL_ITERS):                     # harmonic fill (Jacobi), anchors fixed
            shift[free] = np.array([shift[ring[x]].mean(0) for x in free])
        target = warped + shift
        target[free] = closest_on_surface(target[free], b.pos, b.tris)
        for x in np.flatnonzero(anchor):
            target[x] = b.pos[m[x]]
        nt, lt = normals(target, a.tris)
        turned = np.einsum("ij,ij->i", na, nt) < 0
        corners = np.unique(a.tris[turned])
        if not turned.any() or not anchor[corners].any():
            break
        for x in corners:                               # the corners and their one-ring
            anchor[x] = False
            anchor[ring[x]] = False
    stretch = np.sqrt(lt / np.maximum(la, 1e-12))
    print(f"OUT anchors {anchor.sum()} of {len(a.pos)} ({anchor.mean():.2%}; {paired_anchors - anchor.sum()} "
          f"dropped round turned triangles in {round_ + 1} rounds); filled {len(free)}, put on {pb}'s surface")
    print(f"OUT linear stretch per triangle ({pb} / {pa}): median {np.median(stretch):.3f}, "
          f"1% {np.percentile(stretch, 1):.3f}, 99% {np.percentile(stretch, 99):.3f}; "
          f"triangles turned over: {turned.sum()}")
    out = BODIES / f"map_{pa}_{pb}.npz"
    np.savez_compressed(out, pos_a=a.pos, pos_b=target, tris=a.tris, code=a.code, anchor=anchor)
    print("OUT wrote", out.relative_to(ROOT))
    return a, b, warped, m


def closest_on_surface(points, pos, tris, candidates=24):
    """Closest point on a triangle mesh, searching the triangles around the nearest vertices."""
    vt = [[] for _ in pos]
    for i, t in enumerate(tris):
        for v in t:
            vt[v].append(i)
    out = np.empty_like(points)
    for i, p in enumerate(points):
        near = np.argsort(((pos - p) ** 2).sum(1))[:candidates]
        cand = sorted({t for v in near for t in vt[v]})
        best, best_d = p, np.inf
        for t in cand:
            q = closest_on_triangle(p, *pos[tris[t]])
            d = ((q - p) ** 2).sum()
            if d < best_d:
                best, best_d = q, d
        out[i] = best
    return out


def closest_on_triangle(p, a, b, c):
    """Ericson, Real-Time Collision Detection 5.1.5."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = ab @ ap, ac @ ap
    if d1 <= 0 and d2 <= 0:
        return a
    bp = p - b
    d3, d4 = ab @ bp, ac @ bp
    if d3 >= 0 and d4 <= d3:
        return b
    vc = d1 * d4 - d3 * d2
    if vc <= 0 <= d1 and d3 <= 0:
        return a + ab * (d1 / (d1 - d3))
    cp = p - c
    d5, d6 = ab @ cp, ac @ cp
    if d6 >= 0 and d5 <= d6:
        return c
    vb = d5 * d2 - d1 * d6
    if vb <= 0 <= d2 and d6 <= 0:
        return a + ac * (d2 / (d2 - d6))
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        return b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))
    denom = 1.0 / (va + vb + vc)
    return a + ab * (vb * denom) + ac * (vc * denom)


def closest_batch(points, pos, tris, code_pts=None, code_tris=None, k=8):
    """Closest point on a triangle mesh for many points at once (numpy, no scipy): the triangles round each
    point's k nearest vertices are the candidates, and Ericson's region test runs on all of them together.
    With codes, a point only takes triangles of its own hide region (code_tris: a code per triangle), unless
    its region has none near it. Returns the points and the chosen triangle per point."""
    vt = [[] for _ in pos]
    for i, t in enumerate(tris):
        for v in t:
            vt[v].append(i)
    width = max(len(x) for x in vt)
    vt_pad = np.array([x + [x[0]] * (width - len(x)) for x in vt], int)
    out, chosen = np.empty_like(points), np.empty(len(points), int)
    vcode = None
    if code_tris is not None:
        vcode = np.full(len(pos), -1)
        vcode[tris.ravel()] = np.repeat(code_tris, 3)
    for s in range(0, len(points), 512):
        p = points[s:s + 512]
        d = ((p[:, None, :] - pos[None]) ** 2).sum(-1)
        if vcode is not None:
            own = vcode[None] == code_pts[s:s + 512, None]
            has = own.any(1)
            d = np.where(own | ~has[:, None], d, np.inf)
        near = np.argsort(d, 1)[:, :k]
        cand = vt_pad[near].reshape(len(p), -1)
        if code_tris is not None:
            ok = code_tris[cand] == code_pts[s:s + 512, None]
            ok |= ~ok.any(1, keepdims=True)
            cand = np.where(ok, cand, cand[np.arange(len(p)), ok.argmax(1)][:, None])
        a, b, c = (pos[tris[cand, i]] for i in range(3))
        q = _closest_tri_vec(p[:, None, :], a, b, c)
        dist = ((q - p[:, None, :]) ** 2).sum(-1)
        j = dist.argmin(1)
        out[s:s + 512] = q[np.arange(len(p)), j]
        chosen[s:s + 512] = cand[np.arange(len(p)), j]
    return out, chosen


def _closest_tri_vec(p, a, b, c):
    """closest_on_triangle over broadcast arrays (Ericson 5.1.5, every region at once)."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1)
    bp = p - b
    d3, d4 = (ab * bp).sum(-1), (ac * bp).sum(-1)
    cp = p - c
    d5, d6 = (ab * cp).sum(-1), (ac * cp).sum(-1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    den = np.where(va + vb + vc == 0, 1e-30, va + vb + vc)
    res = a + ab * (vb / den)[..., None] + ac * (vc / den)[..., None]
    safe = lambda x, y: x / np.where(y == 0, 1e-30, y)
    e_bc = b + (c - b) * safe(d4 - d3, (d4 - d3) + (d5 - d6))[..., None]
    e_ac = a + ac * safe(d2, d2 - d6)[..., None]
    e_ab = a + ab * safe(d1, d1 - d3)[..., None]
    sel = lambda m, x, r: np.where(m[..., None], x, r)
    res = sel((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0), e_bc, res)
    res = sel((vb <= 0) & (d2 >= 0) & (d6 <= 0), e_ac, res)
    res = sel((vc <= 0) & (d1 >= 0) & (d3 <= 0), e_ab, res)
    res = sel((d6 >= 0) & (d5 <= d6), np.broadcast_to(c, res.shape), res)
    res = sel((d3 >= 0) & (d4 <= d3), np.broadcast_to(b, res.shape), res)
    res = sel((d1 <= 0) & (d2 <= 0), np.broadcast_to(a, res.shape), res)
    return res


SURF_ROUNDS, SURF_SMOOTH = 12, 25  # projection rounds; Jacobi passes smoothing the displacement each round [mine]
# Hide regions a point may cross into on the target: the neckline bands (decolletage 110 and 130) are far smaller
# on HUM_M (36 vertices to HUM_F's 111), and held to them HUM_F's band squeezed to 0.08 of its size; they join
# the torso (50). The knee band (15) sits at other heights against the shins (36) and thighs (185), and held to it
# HUM_F's knees came 28 mm off HUM_M before the last projection: the leg regions are one group. The torso's border with
# the thighs (185) is at another height too, and held to it the waist sheared into a band of triangles (0.3-1.9 x)
# right under a waistband: torso and legs are one group as well [measured, 2026-12-07].
SURF_GROUPS = {110: 50, 130: 50, 15: 50, 36: 50, 185: 50}


def build_surface(pa, pb):
    """A map between two bodies that are not one base mesh (HUM_F -> HUM_M: 29% of the UV positions shared, so
    nothing pairs vertex for vertex). A is warped onto B's skeleton (stretched along each bone), then pulled onto
    B's surface in rounds: each round every vertex finds its closest point on B in its own hide region, and A
    moves by that displacement smoothed over A's own mesh, so a region with no counterpart (the bust on a flat
    chest) settles as a whole instead of each vertex snapping to its own nearest point. A last round puts every
    vertex on the surface. The output has the shape refit_to_body.py reads: pos_b per A vertex."""
    a, b = Body(pa), Body(pb)
    warped = skeleton_warp(a, b, bone_scale=True)
    group = np.vectorize(lambda c: SURF_GROUPS.get(c, c))
    code_tris, code_a = group(b.code[b.tris[:, 0]]), group(a.code)
    ring = [np.array(sorted(r), int) for r in a.ring]
    x = warped.copy()
    for r in range(SURF_ROUNDS):
        q, _ = closest_batch(x, b.pos, b.tris, code_a, code_tris)
        d = q - x
        for _ in range(SURF_SMOOTH):
            d = 0.5 * d + 0.5 * np.array([d[n].mean(0) for n in ring])
        x = x + d
        gap = np.linalg.norm(q - x + d, axis=1) * 1000
        print(f"OUT round {r + 1}: distance to {pb} before the move median {np.median(gap):.2f} mm, 99% "
              f"{np.percentile(gap, 99):.2f}, max {gap.max():.2f}")
    target, tri = closest_batch(x, b.pos, b.tris, code_a, code_tris)
    last = np.linalg.norm(target - x, axis=1) * 1000
    na = np.cross(a.pos[a.tris[:, 1]] - a.pos[a.tris[:, 0]], a.pos[a.tris[:, 2]] - a.pos[a.tris[:, 0]])
    nt = np.cross(target[a.tris[:, 1]] - target[a.tris[:, 0]], target[a.tris[:, 2]] - target[a.tris[:, 0]])
    la, lt = np.linalg.norm(na, axis=1), np.linalg.norm(nt, axis=1)
    turned = np.einsum("ij,ij->i", na, nt) < 0
    stretch = np.sqrt(lt / np.maximum(la, 1e-12))
    region = code_tris[tri] == code_a
    warp_move = np.linalg.norm(target - warped, axis=1) * 1000
    print(f"OUT {pa}: {len(a.pos)} welded vertices, {len(a.tris)} triangles; {pb}: {len(b.pos)}, {len(b.tris)}")
    print(f"OUT last projection: median {np.median(last):.2f} mm, 99% {np.percentile(last, 99):.2f}, max {last.max():.2f}")
    print(f"OUT from the skeleton warp to {pb}'s surface: median {np.median(warp_move):.1f} mm, 95% "
          f"{np.percentile(warp_move, 95):.1f}, max {warp_move.max():.1f}")
    print(f"OUT vertices landing in their own hide region (grouped as SURF_GROUPS): {region.mean():.2%}")
    far = np.argsort(last)[-5:]
    print("OUT farthest from the surface before the last projection (mm, A position):",
          [(round(float(last[i]), 1), tuple(np.round(a.pos[i], 3).tolist()), int(a.code[i])) for i in far])
    print(f"OUT linear stretch per triangle ({pb} / {pa}): median {np.median(stretch):.3f}, 1% "
          f"{np.percentile(stretch, 1):.3f}, 99% {np.percentile(stretch, 99):.3f}; collapsed (< 0.2) "
          f"{int((stretch < 0.2).sum())}; triangles turned over: {int(turned.sum())}")
    for c in sorted(set(a.code.tolist())):
        sel = np.isin(a.tris, np.flatnonzero(a.code == c)).all(1)
        if sel.any():
            print(f"OUT   region {c:3d}: {sel.sum():5d} triangles, stretch median {np.median(stretch[sel]):.3f}, "
                  f"1% {np.percentile(stretch[sel], 1):.3f}, turned {int(turned[sel].sum())}")
    out = BODIES / f"map_{pa}_{pb}.npz"
    np.savez_compressed(out, pos_a=a.pos, pos_b=target, tris=a.tris, code=a.code, anchor=np.zeros(len(a.pos), bool))
    print("OUT wrote", out.relative_to(ROOT))
    return a, b, warped, target


def parse_args(argv=None):
    """Exactly two body names and --bone-scale. Anything else (a typo, a missing name, --help) stops
    here, before any file is written: the old loose parsing rebuilt the default HUM_F -> HUM_FS map
    over the local copy for any arguments it didn't read (2026-11-22;
    .claude/skills/bg3-outfit-blender/references/other-bodies.md, Tools)."""
    import argparse
    p = argparse.ArgumentParser(
        prog="tools/body_map.py", allow_abbrev=False, description=__doc__.split("\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="examples:\n  python tools/body_map.py HUM_F HUM_FS\n  python tools/body_map.py HUM_F GNO_F --bone-scale\n"
               "Writes reference/game/bodies/map_<SOURCE>_<TARGET>.npz.")
    p.add_argument("source", help="the body the outfit is fitted to, e.g. HUM_F")
    p.add_argument("target", help="the body to map it onto, e.g. HUM_FS or GNO_F")
    p.add_argument("--bone-scale", action="store_true",
                   help="stretch the skeleton warp along each bone, for a body whose limbs are a different "
                        "length (the gnome and halfling); HUM_FS is mapped without it, as released")
    p.add_argument("--surface", action="store_true",
                   help="for two bodies that are not one base mesh (HUM_F -> HUM_M): warp, then settle onto the "
                        "target's surface (build_surface) instead of pairing vertices")
    args = p.parse_args(argv)
    if args.source == args.target:
        p.error("the source and target must be different bodies")
    for name in (args.source, args.target):
        path = BODIES / name / f"{name}_NKD_Body_A.gltf"
        if not path.is_file():
            p.error(f"no reference body {name}: {path} is missing "
                    f"(extract it with: python outfit.py reference --bodies {name})")
    return args


def main(argv=None):
    args = parse_args(argv)
    if args.surface:
        build_surface(args.source, args.target)
    else:
        build(args.source, args.target, bone_scale=args.bone_scale)


if __name__ == "__main__":
    main()
