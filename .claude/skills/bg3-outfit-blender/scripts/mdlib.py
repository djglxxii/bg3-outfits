"""Marvelous Designer drapes as game meshes (stage 3, 2026-11-30, Hello Owlie jacket). Blender only.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import mdlib

A garment draped in MD (references/modelling.md, "Draped in Marvelous Designer") comes out as one thin sheet per
pattern piece. This turns it into a piece the rest of the pipeline takes like any generated one:

- `read_obj`: MD's OBJ export (thin, unwelded, multiple objects: one group per pattern piece). MD works in mm, +Y up,
  the avatar facing +Z; the workbench is metres, +Z up, front +Y, the wearer's left +X. A point maps
  (X, Y, Z) mm -> (X, Z, Y) / 1000 m; that swap is a mirror, so each face's winding is reversed.
- `garment`: the pieces welded into one sheet. MD's export puts each sewn vertex exactly on its partner (0.00 mm on
  every seam of the Hello Owlie jacket, 2026-11-30), so welding is merging equal positions; turned to face away from
  the body, one decision for the whole garment (MD keeps one winding when every piece is drawn clockwise).
- `shell`: the sheet given its thickness inward, as the generated garments are: the outside, a lining wound inward,
  and a rim strip on every open edge (hem, cuffs, fronts, neck). Seams are not open edges once welded, so they get no
  rim. Where the cloth is closer to the body than its thickness, the lining stays `keep` off the skin.

MD's own "thick" export is no use here: it solidifies each piece on its own (a rim on every seam) by the fabric's
render thickness, 0.5 mm for the quilted knit. Its weld option (`ImportExportOption.weldType`) can't be set from
Python in MD 2025.2 (the enum is not registered).
"""
import math
from collections import defaultdict

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import meshlib as ml

MM = 0.001


def read_obj(path, uv=False):
    """(V, pieces): V an (n, 3) array in workbench metres; pieces a list of (name, faces), each face a list of vertex
    indices into V, wound for the workbench (MD's winding reversed with the axis swap). With uv=True, also UV: MD
    writes one texture vertex per vertex (the piece's flat pattern position, in MD's own texture units)."""
    V, pieces, cur, UV = [], [], None, []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("v "):
            X, Y, Z = (float(t) for t in line.split()[1:4])
            V.append((X * MM, Z * MM, Y * MM))
        elif line.startswith("vt "):
            UV.append(tuple(float(t) for t in line.split()[1:3]))
        elif line[:2] in ("o ", "g "):
            cur = (line.split(None, 1)[1].strip(), [])
            pieces.append(cur)
        elif line.startswith("f "):
            if cur is None:
                cur = ("piece", [])
                pieces.append(cur)
            cur[1].append([int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1])
    out = (np.asarray(V, float), [p for p in pieces if p[1]])
    return out + (np.asarray(UV, float),) if uv else out


def garment(V, pieces, body, digits=5):
    """One welded sheet: (part, piece_of_face, names, flipped, seams). seams: the sheet's edges (a, b), a < b, where MD
    had two vertices (a seam between pieces, or a piece sewn to itself, as a sleeve along its underarm), so the UV
    stage can open each pattern piece as it was cut (mark them with `mark_seams`). Vertices at the same position (to `digits` decimals
    of a metre, 0.01 mm) become one. Faces whose corners collapse are dropped. Turned so the area-weighted majority
    faces away from the nearest body surface (`body`: a BVHTree)."""
    key_of, verts, remap = {}, [], np.empty(len(V), int)
    for i, p in enumerate(V):
        k = tuple(np.round(p, digits))
        if k not in key_of:
            key_of[k] = len(verts)
            verts.append(Vector(p))
        remap[i] = key_of[k]
    part, piece_of, names = ml.Part(), [], []
    faces, orig = [], []
    for pi, (name, F) in enumerate(pieces):
        names.append(name)
        for f in F:
            g = [int(remap[i]) for i in f]
            if len(set(g)) == len(g):
                faces.append(tuple(g))
                orig.append(tuple(f))
                piece_of.append(pi)
    corner = defaultdict(set)                  # welded edge -> the MD vertex pairs that make it
    for f, o in zip(faces, orig):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            oa, ob = o[k], o[(k + 1) % len(f)]
            corner[(min(a, b), max(a, b))].add((oa, ob) if a < b else (ob, oa))
    seams = {e for e, pairs in corner.items() if len(pairs) > 1}
    part.verts = verts
    s = 0.0
    for f in faces:
        a, b, c = (verts[i] for i in f[:3])
        n = (b - a).cross(c - a)
        ctr = (a + b + c) / 3
        q = body.find_nearest(ctr)[0]
        if q is not None:
            s += n.dot(ctr - q) / max((ctr - q).length, 1e-9)
    flipped = s < 0
    part.faces = [tuple(reversed(f)) for f in faces] if flipped else faces
    part.tags = [0] * len(faces)
    return part, piece_of, names, flipped, seams


def mark_seams(obj, seams, offset=0):
    """Mark the sheet's MD seams (from `garment`) as the object's UV seams; with `offset`, also the same edges between
    the vertices `offset` on (a lining made by `shell`)."""
    me = obj.data
    want = set(seams) | ({(a + offset, b + offset) for a, b in seams} if offset else set())
    for e in me.edges:
        a, b = e.vertices
        if (min(a, b), max(a, b)) in want:
            e.use_seam = True


def vertex_normals(verts, faces):
    """Area-weighted vertex normals (unit) of a sheet."""
    N = [Vector((0.0, 0.0, 0.0)) for _ in verts]
    for f in faces:
        for k in range(1, len(f) - 1):
            a, b, c = verts[f[0]], verts[f[k]], verts[f[k + 1]]
            n = (b - a).cross(c - a)
            for i in (f[0], f[k], f[k + 1]):
                N[i] += n
    return [n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)) for n in N]


def open_edges(faces):
    """Edges used by one face only, as (a, b) in that face's winding."""
    count, first = defaultdict(int), {}
    for f in faces:
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            key = (min(a, b), max(a, b))
            count[key] += 1
            first[key] = (a, b)
    return [first[k] for k, n in count.items() if n == 1]


def edge_loops(edges):
    """Open edges chained into loops (lists of vertex indices, in the faces' winding)."""
    nxt = {a: b for a, b in edges}
    loops, seen = [], set()
    for a in nxt:
        if a in seen:
            continue
        loop, v = [], a
        while v not in seen and v in nxt:
            seen.add(v)
            loop.append(v)
            v = nxt[v]
        loops.append(loop)
    return loops


def sheet_body_hits(sheet, body):
    """(vertices of the sheet triangles that cross the body, number of crossing triangle pairs). MD collides cloth
    VERTICES with the avatar, so a sharp crest of the body (the armpit's) can stand up between them through a cloth
    triangle: 280 pairs under the Hello Owlie jacket's sleeves, where the body has no crossings of its own and every
    cloth vertex is outside. Three ways of moving the cloth out in Blender failed there (handbook, 2026-11-30)."""
    tri = [(f[0], f[k], f[k + 1]) for f in sheet.faces for k in range(1, len(f) - 1)]
    t = BVHTree.FromPolygons(sheet.verts, tri, all_triangles=True)
    hits = body.overlap(t)
    return {i for _, q in hits for i in tri[q]}, len(hits)


def clear_layer(sheet, skin, under, clear=2.5 * MM, reach=0.04, sigma=15.0 * MM, rounds=4):
    """Lift the sheet off a garment worn under it that MD never saw (the Hello Owlie jacket over the crop top: its
    outside was under the top's at 303 vertices, down to 7.7 mm). For each sheet vertex, the under-layer's outside is
    found along the skin's normal from the nearest skin point (the last hit within `reach`; a nearest-face test is
    wrong once a vertex is inside the layer); a vertex less than `clear` over it needs lifting along that normal.
    The lifts spread through SPACE, not along the mesh, each vertex taking the largest lift near it weighted by a
    Gaussian of `sigma`, so a turned collar lying a few mm over a lifted patch moves with it and the layers keep
    their spacing. Returns (vertices short of `clear`, largest lift in mm) per round."""
    from mathutils.kdtree import KDTree
    verts = sheet.verts
    out = []
    for _ in range(rounds):
        need = {}
        for i, v in enumerate(verts):
            q, n, _, d = skin.find_nearest(v)
            if q is None or d > reach:
                continue
            o, last = q + n * 1e-4, None
            while True:
                h = under.ray_cast(o, n, reach - (o - q).length)
                if h[0] is None:
                    break
                last = h[0]
                o = h[0] + n * 1e-5
            if last is None:
                continue
            want = (last - q).dot(n) + clear
            have = (v - q).dot(n)
            if have < want:
                need[i] = n * (want - have)
        out.append((len(need), round(max((d.length for d in need.values()), default=0.0) / MM, 1)))
        if not need:
            break
        kd = KDTree(len(need))
        keys = list(need)
        for k, i in enumerate(keys):
            kd.insert(verts[i], k)
        kd.balance()
        moves = {}
        for j, v in enumerate(verts):
            best, bw = None, 0.0
            for co, k, dist in kd.find_range(v, 3 * sigma):
                w = math.exp(-(dist / sigma) ** 2) * need[keys[k]].length
                if w > bw:
                    best, bw = need[keys[k]] * math.exp(-(dist / sigma) ** 2), w
            if best is not None:
                moves[j] = best
        for j, d in moves.items():
            verts[j] = verts[j] + d
    return out


def untangle(sheet, step=0.5 * MM, rounds=20):
    """Clear the sheet's own crossings (a tight MD wrinkle folded through itself: 2 on the Hello Owlie jacket's left
    sleeve): the corners of each crossing pair of triangles move `step` apart, each along its own triangle's normal
    away from the other's centre, until none cross. Returns the count per round."""
    verts = sheet.verts
    counts = []
    for _ in range(rounds):
        tri = [(f[0], f[k], f[k + 1]) for f in sheet.faces for k in range(1, len(f) - 1)]
        t = BVHTree.FromPolygons(verts, tri, all_triangles=True)
        sets = ml.keyed(verts, tri)
        pairs = [(p, q) for p, q in t.overlap(t) if p < q and not (sets[p] & sets[q])]
        counts.append(len(pairs))
        if not pairs:
            break
        move = defaultdict(Vector)
        for p, q in pairs:
            for a, b in ((p, q), (q, p)):
                A = [verts[i] for i in tri[a]]
                n = (A[1] - A[0]).cross(A[2] - A[0]).normalized()
                cb = sum((verts[i] for i in tri[b]), Vector()) / 3
                ca = sum(A, Vector()) / 3
                sgn = 1.0 if (ca - cb).dot(n) >= 0 else -1.0
                for i in tri[a]:
                    move[i] += n * (sgn * step)
        for i, d in move.items():
            verts[i] = verts[i] + d
    return counts


def shell(sheet, piece_of, thick, body=None, keep=1.0 * MM, floor=1.0 * MM, smooth=3,
          tags=(100, 101, 102), resolve=3, least=0.3 * MM, lined=None, flat_rounds=12):
    """The sheet with its thickness inward: (part, info). Faces: the sheet's (tag outside), then the lining's (wound
    inward), then one rim quad per open edge. info: lining_of (vertex -> its lining vertex), depth (m per vertex),
    piece_of (per face of the new part; a rim takes its edge's face's piece), normals (the sheet's vertex normals).

    Depth is `thick`, less where the body is nearer: at most the gap to the skin less `keep`, never under `floor`;
    then evened over `smooth` rounds with the vertex's neighbours, so the lining doesn't step. Then, for up to
    `resolve` rounds, wherever a lining or rim face crosses anything (an inward offset runs through itself in a
    wrinkle tighter than the depth: 5,803 crossings at 3 mm on the Hello Owlie jacket), the depth of its vertices and
    their neighbours drops by 40%, down to `least`. More rounds made it worse there (192 crossings after three, 356
    after twelve: a thinner lining meets the next wrinkle). Then, for up to `flat_rounds`, the vertices of every lining
    face still crossing get depth 0: the lining lies ON the outside there, wound the other way, which a one-sided
    shader draws right from both sides (never use it on a two-sided one: the two fight). A rim between two flat
    vertices is left out, and one with a flat end is a triangle. info['crossings'] gives the count per round,
    info['flat'] the vertices laid flat; crossings among the sheet's own faces are MD's and no depth fixes them
    (info['sheet_crossings']).

    `lined`: a set of piece indices to line (default all). A piece never seen from inside can go without: a sleeve
    behind its rib cuff, whose underside MD crumples in the armpit (1,277 of the jacket's lining crossings). Its open
    edges toward lined pieces get no rim."""
    out_t, in_t, rim_t = tags
    verts, faces = sheet.verts, sheet.faces
    N = vertex_normals(verts, faces)
    depth = np.full(len(verts), float(thick))
    if body is not None:
        for i, p in enumerate(verts):
            q, n, _, _ = body.find_nearest(p)
            if q is not None:
                gap = (p - q).dot(n)
                depth[i] = min(thick, max(floor, gap - keep))
    nb = defaultdict(set)
    for f in faces:
        for k in range(len(f)):
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    for _ in range(smooth):
        depth = np.array([min(depth[i], (depth[i] + sum(depth[j] for j in nb[i]) / max(len(nb[i]), 1)) / 2)
                          for i in range(len(verts))])
    n, nf = len(verts), len(faces)
    face_of_edge = {}
    for fi, f in enumerate(faces):
        for k in range(len(f)):
            face_of_edge[(f[k], f[(k + 1) % len(f)])] = fi
    lined = set(range(max(piece_of) + 1)) if lined is None else set(lined)
    rims = [(a, b) for a, b in open_edges(faces) if piece_of[face_of_edge[(a, b)]] in lined]

    def build(depth):
        part = ml.Part()
        part.verts = [Vector(v) for v in verts] + [verts[i] - N[i] * depth[i] for i in range(n)]
        pf = []
        for f, p in zip(faces, piece_of):
            part.faces.append(tuple(f))
            part.tags.append(out_t)
            pf.append(p)
        for fi, (f, p) in enumerate(zip(faces, piece_of)):
            if p in lined:
                part.faces.append(tuple(i + n for i in reversed(f)))
                part.tags.append(in_t)
                pf.append(p)
        for a, b in rims:
            fa, fb = depth[a] <= 0, depth[b] <= 0
            if fa and fb:
                continue
            part.faces.append((b, a, b + n) if fa else (b, a, a + n) if fb else (b, a, a + n, b + n))
            part.tags.append(rim_t)
            pf.append(piece_of[face_of_edge[(a, b)]])
        return part, pf

    def crossing_pairs(part):
        tri, owner = [], []
        for fi, f in enumerate(part.faces):
            for k in range(1, len(f) - 1):
                tri.append((f[0], f[k], f[k + 1]))
                owner.append(fi)
        t = BVHTree.FromPolygons(part.verts, tri, all_triangles=True)
        sets = ml.keyed(part.verts, tri)
        return [(owner[p], owner[q]) for p, q in t.overlap(t) if p < q and not (sets[p] & sets[q])]

    def lining_verts(part, pairs):
        bad = set()
        for pq in pairs:
            for fi in pq:
                if fi >= nf:
                    bad.update(i - n for i in part.faces[fi] if i >= n)
        return bad

    left, flat = [], set()
    for _ in range(resolve + flat_rounds + 1):
        part, pf = build(depth)
        pairs = crossing_pairs(part)
        left.append(len(pairs))
        bad = lining_verts(part, pairs)
        if not bad or _ == resolve + flat_rounds:
            break
        if _ < resolve:
            grow = set(bad)
            for i in bad:
                grow |= nb[i]
            for i in grow:
                depth[i] = max(least, depth[i] * 0.6)
        else:
            for i in bad:
                depth[i] = 0.0
            flat |= bad
    sheet_only = sum(1 for p, q in pairs if p < nf and q < nf)
    return part, dict(lining_of=list(range(n, 2 * n)), depth=depth, piece_of=pf, normals=N, crossings=left,
                      sheet_crossings=sheet_only, flat=len(flat))


def write_int_attribute(obj, name, values):
    """A per-face INT attribute (e.g. the MD piece of each face, for the UV and texture stages)."""
    me = obj.data
    a = me.attributes.get(name) or me.attributes.new(name, "INT", "FACE")
    a.data.foreach_set("value", [int(v) for v in values])
