"""Distance versions (LODs) of an exported, skinned mesh: numpy only, no Blender.

The game draws a mesh's LOD 0 up to its `LODDistance` (metres from the camera), then LOD 1 up to its own, and the last
level at every distance beyond. Larian's clothes nearly all have them; `docs/windows-workflow.md`, "Distance versions", has
the form the builder writes.

How a level is made here:
- **Half-edge collapses.** A vertex is only ever moved onto a neighbour that was already there, so every vertex of a level
  is a vertex of the close-up mesh, with its own UV, normal, tangent and bone weights. Nothing is interpolated.
- **Seams stay seams.** The exporter splits a vertex where the UVs or normals part. Such a vertex may only slide along its
  seam, both sides together; an open edge slides along the edge; a vertex where seams meet, end or cross an edge stays. A
  plain edge collapse (Blender's Decimate) tears them: jagged stitching, wrong highlights.
- **The error is a distance.** Quadrics measure, in metres, how far the surface moves, how far the texture slides on it
  (UV_SHARE), how far the normals turn (NORMAL_LEVER metres for a whole unit, less on
  small forms: `levers`) and how far the surface moves in the given
  poses (POSE_SHARE), so a joint keeps the loops it bends on. A level stops at its tolerance.
- **Layers keep their order.** `cap` limits the error of a vertex beside another layer to a share of the gap, so the waistband
  doesn't come through the tab on it, nor the skin through the cloth, at a level whose tolerance is wider than the gap.
- **What nobody sees goes first.** The caller drops the triangles no one can see (inner walls, cloth under another piece)
  before collapsing. `spread` keeps a border of them, or the simplified rims show gaps.

The quadrics are Garland and Heckbert's, with attributes after Hoppe (1999), and the collapse rules are the ones
meshoptimizer uses; the code is this repository's own.
"""
import heapq
import json
import struct
from pathlib import Path

import numpy as np

UV_SHARE, POSE_SHARE, NORMAL_LEVER = 0.5, 0.5, 0.005      # [mine]
FULL_ROUND = 0.010                                         # m: forms rounder than this weigh their normals in proportion [mine]
BORDER_PULL, SEAM_PULL = 4.0, 2.0                          # how hard an open edge and a seam hold their line [mine]
FLIP = 0.2                                                 # a triangle may turn by at most acos(FLIP) in one collapse [mine]
COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


# ------------------------------------------------------------------------------------------------ GLB in and out

def read_glb(path):
    """(gltf, binary) of a GLB file."""
    blob = Path(path).read_bytes()
    n = struct.unpack_from("<I", blob, 12)[0]
    gltf = json.loads(blob[20:20 + n])
    start = 20 + n
    size = struct.unpack_from("<I", blob, start)[0]
    return gltf, blob[start + 8:start + 8 + size]


def write_glb(path, gltf, binary):
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    binary += b"\0" * (-len(binary) % 4)
    gltf["buffers"][0]["byteLength"] = len(binary)
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    total = 12 + 8 + len(text) + 8 + len(binary)
    Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(text), b"JSON") + text
                           + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def accessor(gltf, binary, index):
    a = gltf["accessors"][index]
    view = gltf["bufferViews"][a["bufferView"]]
    width = WIDTH[a["type"]]
    kind = np.dtype(COMP[a["componentType"]])
    size = kind.itemsize * width
    start, stride = view.get("byteOffset", 0) + a.get("byteOffset", 0), view.get("byteStride", size)
    if stride == size:
        data = np.frombuffer(binary, kind, a["count"] * width, start)
    else:                                                            # interleaved, as LSLib writes it
        raw = np.frombuffer(binary, np.uint8, stride * (a["count"] - 1) + size, start)
        rows = np.lib.stride_tricks.as_strided(raw, (a["count"], size), (stride, 1))
        data = np.frombuffer(rows.tobytes(), kind)
    return data.reshape(a["count"], width) if width > 1 else data


def mesh_arrays(gltf, binary, mesh):
    """A mesh's attributes by glTF name (as stored) and its triangles under "T"."""
    p = mesh["primitives"][0]
    out = {k: accessor(gltf, binary, i) for k, i in p["attributes"].items()}
    out["T"] = accessor(gltf, binary, p["indices"]).astype(np.int64).reshape(-1, 3)
    return out


def joint_names(gltf, mesh):
    """Bone names of mesh number `mesh`, by joint index. LSLib gives every mesh a skin of its own, with its own order."""
    node = next(n for n in gltf["nodes"] if n.get("mesh") == mesh)
    return [gltf["nodes"][j]["name"] for j in gltf["skins"][node["skin"]]["joints"]]


def drop_lods(gltf, binary):
    """The GLB without its LOD meshes (those whose profile says LOD > 0) and their data; a clean start for a new set."""
    keep = [i for i, m in enumerate(gltf["meshes"]) if not m["extensions"]["EXT_lslib_profile"].get("LOD", 0)]
    gone = {i for i in range(len(gltf["meshes"]))} - set(keep)
    if gone:
        nodes = [i for i, n in enumerate(gltf["nodes"]) if n.get("mesh") not in gone]
        index = {old: new for new, old in enumerate(nodes)}
        for n in gltf["nodes"]:
            if "children" in n:
                n["children"] = [index[c] for c in n["children"] if c in index]
        for s in gltf["scenes"]:
            s["nodes"] = [index[c] for c in s["nodes"] if c in index]
        for s in gltf.get("skins", []):
            s["joints"] = [index[c] for c in s["joints"]]
            if "skeleton" in s:
                s["skeleton"] = index[s["skeleton"]]
        gltf["nodes"] = [gltf["nodes"][i] for i in nodes]
        meshes = {old: new for new, old in enumerate(keep)}
        for n in gltf["nodes"]:
            if "mesh" in n:
                n["mesh"] = meshes[n["mesh"]]
        gltf["meshes"] = [gltf["meshes"][i] for i in keep]
    used = sorted({a for m in gltf["meshes"] for p in m["primitives"] for a in [*p["attributes"].values(), p["indices"]]}
                  | {s["inverseBindMatrices"] for s in gltf.get("skins", []) if "inverseBindMatrices" in s})
    views, blob, remap = [], b"", {}
    accessors = []
    for i in used:
        a = dict(gltf["accessors"][i])
        data = accessor(gltf, binary, i).tobytes()
        view = {k: v for k, v in gltf["bufferViews"][a["bufferView"]].items() if k == "target"}
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), **view})
        a["bufferView"] = len(views) - 1
        a.pop("byteOffset", None)
        blob += data + b"\0" * (-len(data) % 4)
        remap[i] = len(accessors)
        accessors.append(a)
    for m in gltf["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: remap[v] for k, v in p["attributes"].items()}
            p["indices"] = remap[p["indices"]]
    for s in gltf.get("skins", []):
        if "inverseBindMatrices" in s:
            s["inverseBindMatrices"] = remap[s["inverseBindMatrices"]]
    gltf["accessors"], gltf["bufferViews"], gltf["buffers"] = accessors, views, [{"byteLength": len(blob)}]
    return gltf, blob


def add_lod(gltf, binary, source, name, level, order, T):
    """Append one LOD mesh (the close-up mesh `source` with the triangles T on its vertices) and its node. Returns the binary."""
    src = gltf["meshes"][source]
    p = src["primitives"][0]
    used, flat = np.unique(T, return_inverse=True)

    def put(data, like, **extra):
        nonlocal binary
        view = {k: v for k, v in gltf["bufferViews"][like["bufferView"]].items() if k == "target"}
        raw = data.tobytes()
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(raw), **view})
        binary += raw + b"\0" * (-len(raw) % 4)
        a = {"bufferView": len(gltf["bufferViews"]) - 1, "componentType": like["componentType"], "count": len(data),
             "type": like["type"], **extra}
        for k in ("normalized",):
            if k in like:
                a[k] = like[k]
        gltf["accessors"].append(a)
        return len(gltf["accessors"]) - 1
    attributes = {}
    for k, i in p["attributes"].items():
        data = accessor(gltf, binary, i)[used]
        extra = {"min": data.min(0).tolist(), "max": data.max(0).tolist()} if k == "POSITION" else {}
        attributes[k] = put(data, gltf["accessors"][i], **extra)
    like = dict(gltf["accessors"][p["indices"]], type="SCALAR")
    indices = put(flat.reshape(-1).astype(COMP[like["componentType"]]), like)
    profile = dict(src["extensions"]["EXT_lslib_profile"], LOD=level, LODDistance=0, ExportOrder=order)
    gltf["meshes"].append({"name": name, "primitives": [dict(p, attributes=attributes, indices=indices)],
                           "extensions": {"EXT_lslib_profile": profile}})
    node = next(i for i, n in enumerate(gltf["nodes"]) if n.get("mesh") == source)
    gltf["nodes"].append(dict(gltf["nodes"][node], mesh=len(gltf["meshes"]) - 1, name=name))
    parent = next((n for n in gltf["nodes"] if node in n.get("children", [])), None)
    (parent["children"] if parent is not None else gltf["scenes"][0]["nodes"]).append(len(gltf["nodes"]) - 1)
    return binary


# ------------------------------------------------------------------------------------------------ what can go unseen

def weld(P):
    """Position id of every exported vertex (vertices at exactly one place share it)."""
    _, first, ids = np.unique(P, axis=0, return_index=True, return_inverse=True)
    return ids.reshape(-1)


def spread(P, T, seen, reach):
    """The triangles of `seen`, those touching one, and all within `reach` metres of these along the surface (centre to centre)."""
    ids = weld(P)
    touched = np.zeros(ids.max() + 1, bool)
    touched[ids[T[seen]]] = True
    seen = seen | touched[ids[T]].any(1)
    C = P[T].mean(1)
    edge = {}
    near = [[] for _ in range(len(T))]
    for t, tri in enumerate(ids[T]):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = (tri[a], tri[b]) if tri[a] < tri[b] else (tri[b], tri[a])
            for other in edge.setdefault(k, []):
                near[t].append(other)
                near[other].append(t)
            edge[k].append(t)
    dist = np.where(seen, 0.0, np.inf)
    heap = [(0.0, int(t)) for t in np.flatnonzero(seen)]
    heapq.heapify(heap)
    while heap:
        d, t = heapq.heappop(heap)
        if d > dist[t]:
            continue
        for o in near[t]:
            e = d + float(np.linalg.norm(C[o] - C[t]))
            if e < dist[o] and e <= reach:
                dist[o] = e
                heapq.heappush(heap, (e, o))
    return np.isfinite(dist)


def levers(P, N, T):
    """How much a unit of normal weighs at every vertex, in metres: NORMAL_LEVER, less on a part (connected component) whose
    typical radius is under FULL_ROUND. A wire of 0.5 mm shades wrongly over 0.5 mm, whichever way its normals point; at the full
    lever a chain keeps every side of every link at any distance."""
    part = components(P, T)
    out = np.full(len(P), NORMAL_LEVER)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    which = np.concatenate([part] * 3)
    length = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
    bend = np.linalg.norm(N[e[:, 0]] - N[e[:, 1]], axis=1)
    for c in range(part.max() + 1):
        k = (which == c) & (bend > 1e-3)
        if k.sum() >= 12:
            radius = float(np.percentile(length[k] / bend[k], 25))           # the rounder way: along a tube it is straight
            out[np.unique(T[part == c])] = NORMAL_LEVER * min(1.0, radius / FULL_ROUND)
    return out


# ------------------------------------------------------------------------------------------------ the collapses

class Simplifier:
    """One mesh being simplified. `run(tolerance)` collapses until the next collapse would exceed it (metres) and may be
    called again with a larger one; `triangles()` is the current level, on the mesh's own vertices."""

    def __init__(self, P, N, UV, T, posed=(), metres_per_uv=None, lock=None, cap=None):
        """P, N, UV per exported vertex; T triangles; posed: the vertices' positions in each test pose; lock: vertices that
        stay; cap: the largest error (metres) each vertex may take whatever the level's tolerance (near another layer); run's
        `least` loosens it for the far levels."""
        P = np.asarray(P, float)
        self.P, self.T0 = P, np.asarray(T)
        self.place = weld(P)
        n, m = len(P), self.place.max() + 1
        self.X4 = np.ones((m, 4))
        self.X4[self.place, :3] = P
        E1, E2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
        cr = np.cross(E1, E2)
        area2 = np.linalg.norm(cr, axis=1)
        ok = area2 > 1e-14
        self.tri = [list(map(int, t)) if k else None for t, k in zip(T, ok)]
        if metres_per_uv is None:
            e1, e2 = UV[T[:, 1]] - UV[T[:, 0]], UV[T[:, 2]] - UV[T[:, 0]]
            uva = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
            good = (uva > 1e-14) & ok
            metres_per_uv = float(np.median(np.sqrt(area2[good] / uva[good]))) if good.any() else 1.0
        self.metres_per_uv = metres_per_uv
        S = [UV * metres_per_uv * UV_SHARE, N * levers(P, np.asarray(N, float), self.T0)[:, None]] + [(np.asarray(q, float) - P) * POSE_SHARE for q in posed]
        self.S = np.concatenate(S, 1)
        K = self.S.shape[1]
        self.UV = [tuple(map(float, u)) for u in UV]
        self.XYZ = [tuple(map(float, x)) for x in self.X4[:, :3]]
        # triangle planes and attribute gradients
        area = area2 / 2
        nrm = np.zeros_like(cr)
        nrm[ok] = cr[ok] / area2[ok, None]
        d = -(nrm * P[T[:, 0]]).sum(1)
        plane = np.concatenate([nrm, d[:, None]], 1)
        Qt = plane[:, :, None] * plane[:, None, :] * area[:, None, None]
        self.Q = np.zeros((m, 4, 4))
        self.W = np.zeros(m)
        for k in range(3):
            np.add.at(self.Q, self.place[T[:, k]], Qt)
            np.add.at(self.W, self.place[T[:, k]], area)
        A = np.stack([E1, E2, nrm], 1)                               # rows: g.E1 = s1-s0, g.E2 = s2-s0, g.n = 0
        A[~ok] = np.eye(3)
        s0 = self.S[T[:, 0]]
        rhs = np.stack([self.S[T[:, 1]] - s0, self.S[T[:, 2]] - s0, np.zeros_like(s0)], 1)
        rhs[~ok] = 0
        g = np.linalg.solve(A, rhs).transpose(0, 2, 1)               # (t, K, 3)
        gd = s0 - np.einsum("tki,ti->tk", g, P[T[:, 0]])
        G = np.concatenate([g, gd[:, :, None]], 2) * np.sqrt(area)[:, None, None]
        M = np.einsum("tki,tkj->tij", G, G)
        G *= np.sqrt(area)[:, None, None]
        self.M, self.G, self.Wa = np.zeros((n, 4, 4)), np.zeros((n, K, 4)), np.zeros(n)
        for k in range(3):
            np.add.at(self.M, T[:, k], M)
            np.add.at(self.G, T[:, k], G)
            np.add.at(self.Wa, T[:, k], area)
        # topology on places
        self.around = [set() for _ in range(m)]
        edges = {}
        for t, tri in enumerate(self.tri):
            if tri is None:
                continue
            pl = [int(self.place[i]) for i in tri]
            if len(set(pl)) < 3:
                self.tri[t] = None
                continue
            for p in pl:
                self.around[p].add(t)
            for a, b in ((0, 1), (1, 2), (2, 0)):
                u, v = (a, b) if pl[a] < pl[b] else (b, a)
                edges.setdefault((pl[u], pl[v]), []).append((tri[u], tri[v], t))
        wedges = [set() for _ in range(m)]
        for t, tri in enumerate(self.tri):
            if tri:
                for i in tri:
                    wedges[self.place[i]].add(i)
        self.wedges = wedges
        border, seam, bad = np.zeros(m, int), np.zeros(m, int), np.zeros(m, bool)
        self.special = {}
        for (a, b), uses in edges.items():
            if len(uses) > 2:
                bad[[a, b]] = True
            elif len(uses) == 1:
                border[[a, b]] += 1
                self.special.setdefault(a, set()).add(b)
                self.special.setdefault(b, set()).add(a)
                self._hold(a, b, uses, nrm, BORDER_PULL)
            elif uses[0][:2] != uses[1][:2]:
                seam[[a, b]] += 1
                self.special.setdefault(a, set()).add(b)
                self.special.setdefault(b, set()).add(a)
                self._hold(a, b, uses, nrm, SEAM_PULL)
        count = np.array([len(w) for w in wedges])
        self.kind = np.full(m, -1)                                   # -1 stays, 0 free, 1 open edge, 2 seam
        self.kind[(border == 0) & (seam == 0) & (count == 1)] = 0
        self.kind[(border == 2) & (seam == 0) & (count == 1)] = 1
        self.kind[(border == 0) & (seam == 2) & (count == 2)] = 2
        self.kind[bad] = -1
        if lock is not None:
            self.kind[self.place[np.flatnonzero(lock)]] = -1
        self.least = 0.0
        self.cap = np.full(m, np.inf)
        if cap is not None:
            np.minimum.at(self.cap, self.place, np.asarray(cap, float))
        self.version = [0] * m
        self.heap = []
        for p in range(m):
            if self.kind[p] >= 0 and self.around[p]:
                self._push(p)

    def _hold(self, a, b, uses, nrm, pull):
        """An open edge or seam holds its line: planes through the edge, square to its triangles."""
        pa, pb = self.X4[a, :3], self.X4[b, :3]
        e = pb - pa
        length2 = float(e @ e)
        for _, _, t in uses:
            k = np.cross(nrm[t], e)
            size = np.linalg.norm(k)
            if size < 1e-12:
                continue
            k = k / size
            pl = np.array([*k, -float(k @ pa)])
            q = np.outer(pl, pl) * length2 * pull
            self.Q[a] += q
            self.Q[b] += q

    # -- candidates

    def _partners(self, p):
        """{neighbour place: {wedge of p: wedge there}} for the collapses p may make."""
        out = {}
        kind = self.kind[p]
        special = self.special.get(p, ())
        for t in self.around[p]:
            tri = self.tri[t]
            mine = next(i for i in tri if self.place[i] == p)
            for i in tri:
                q = int(self.place[i])
                if q == p or (kind > 0 and q not in special):
                    continue
                pairs = out.setdefault(q, {})
                if pairs.get(mine, i) != i:
                    pairs["split"] = True
                pairs[mine] = i
        want = 2 if kind == 2 else 1
        return {q: w for q, w in out.items() if "split" not in w and len(w) == want}

    def _push(self, p, skip=()):
        cand = [(q, w) for q, w in self._partners(p).items() if q not in skip]
        if not cand:
            return
        X = self.X4[[q for q, _ in cand]]
        E = ((X @ self.Q[p]) * X).sum(1)
        for a in cand[0][1]:
            S = self.S[[w[a] for _, w in cand]]
            E += ((X @ self.M[a]) * X).sum(1) + self.Wa[a] * (S * S).sum(1) - 2 * (S * (X @ self.G[a].T)).sum(1)
        k = int(E.argmin())
        cost = max(float(E[k]), 0.0) / max(self.W[p], 1e-16)
        if cost > max(self.cap[p], self.least) ** 2:
            return
        heapq.heappush(self.heap, (cost, p, self.version[p], cand[k][0], tuple(skip)))

    # -- validity

    def _ring(self, p):
        return {int(self.place[i]) for t in self.around[p] for i in self.tri[t]} - {p}

    def _valid(self, p, q, pairs):
        shared = [t for t in self.around[p] if any(self.place[i] == q for i in self.tri[t])]
        if len(shared) != (1 if self.kind[p] == 1 else 2):
            return False
        if len(self._ring(p) & self._ring(q)) != len(shared):
            return False
        XYZ, UV, place = self.XYZ, self.UV, self.place
        qx, qy, qz = XYZ[q]
        px, py, pz = XYZ[p]
        for t in self.around[p]:
            if t in shared:
                continue
            tri = self.tri[t]
            k = 0 if place[tri[0]] == p else 1 if place[tri[1]] == p else 2
            w0, w1, w2 = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
            ax, ay, az = XYZ[place[w1]]
            bx, by, bz = XYZ[place[w2]]
            ux, uy, uz = ax - px, ay - py, az - pz
            vx, vy, vz = bx - px, by - py, bz - pz
            n0x, n0y, n0z = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ux, uy, uz = ax - qx, ay - qy, az - qz
            vx, vy, vz = bx - qx, by - qy, bz - qz
            n1x, n1y, n1z = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            dot = n0x * n1x + n0y * n1y + n0z * n1z
            l1 = n1x * n1x + n1y * n1y + n1z * n1z
            if dot <= FLIP * ((n0x * n0x + n0y * n0y + n0z * n0z) * l1) ** 0.5 or l1 < 1e-22:
                return False
            a, b = UV[w1], UV[w2]
            o, r = UV[w0], UV[pairs[w0]]
            f0 = (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
            f1 = (a[0] - r[0]) * (b[1] - r[1]) - (a[1] - r[1]) * (b[0] - r[0])
            if f0 * f1 <= 0 and abs(f0) > 1e-12:
                return False
        return True

    def run(self, tolerance, floor=0, least=0.0):
        """Collapse while the cheapest collapse stays within `tolerance` metres and more than `floor` triangles are left; no
        vertex's cap counts below `least` metres."""
        if least > self.least:
            self.least = least
            for p in range(len(self.around)):
                if self.kind[p] >= 0 and self.around[p]:
                    self.version[p] += 1
                    self._push(p)
        limit = tolerance * tolerance
        left = sum(t is not None for t in self.tri)
        heap = self.heap
        done = 0
        while heap and left > floor:
            cost, p, version, q, skip = heap[0]
            if cost > limit:
                break
            heapq.heappop(heap)
            if version != self.version[p] or not self.around[p]:
                continue
            pairs = self._partners(p).get(q)
            if pairs is None:                                       # the neighbour has gone since
                self.version[p] += 1
                self._push(p)
                continue
            if not self._valid(p, q, pairs):
                self._push(p, skip + (q,))
                continue
            for t in list(self.around[p]):
                tri = self.tri[t]
                if any(self.place[i] == q for i in tri):
                    for i in tri:
                        self.around[self.place[i]].discard(t)
                    self.tri[t] = None
                    left -= 1
                else:
                    for k in range(3):
                        if self.place[tri[k]] == p:
                            tri[k] = pairs[tri[k]]
                    self.around[q].add(t)
            self.around[p].clear()
            self.Q[q] += self.Q[p]
            self.W[q] += self.W[p]
            self.cap[q] = min(self.cap[q], self.cap[p])
            for a, b in pairs.items():
                self.M[b] += self.M[a]
                self.G[b] += self.G[a]
                self.Wa[b] += self.Wa[a]
            if self.kind[p] > 0:                                    # the line p was on now runs from its other neighbour to q
                for o in self.special.pop(p, set()):
                    self.special[o].discard(p)
                    if o != q:
                        self.special[o].add(q)
                        self.special.setdefault(q, set()).add(o)
            self.version[p] += 1
            self.version[q] += 1
            if self.kind[q] >= 0:
                self._push(q)
            done += 1
        return done

    def triangles(self):
        return np.array([t for t in self.tri if t is not None], np.int64).reshape(-1, 3)


# ------------------------------------------------------------------------------------------------ measuring

def pixels(error, distance, height=2160, fov=30.0):
    """How many pixels `error` metres fill at `distance` metres, on a picture `height` pixels high with a vertical field of
    view of `fov` degrees (30 is a close dialogue lens; the wider the lens, the fewer pixels) [mine]."""
    return error * height / (2 * distance * np.tan(np.radians(fov) / 2))


def components(P, T):
    """Component number of every triangle (joined through shared places)."""
    ids = weld(P)[T]
    parent = np.arange(ids.max() + 1)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b, c in ids:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(i) for i in ids[:, 0]])
    return np.unique(roots, return_inverse=True)[1].reshape(-1)
