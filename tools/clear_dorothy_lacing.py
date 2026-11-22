"""Clear the lace-up boots' lacing of crossings at rest, on a refitted body. Never saves without --save.

  blender.cmd --background reference/game/workbench/dorothy-gno.blend --python-exit-code 1
      --python tools/clear_dorothy_lacing.py -- [--save]

Why (gnome plan, stage F, 2026-11-21): the foot rule squeezed the gnome's lacing from 90 mm tall into about
30 (stage B), and 149 faces of the lace-up boot still crossed others at rest. Exporting failed on them
(check_garment: "no self-intersecting faces"). The crossings were in three places on each boot:
  - the top hook and its washer, 0.4-0.9 mm into the facing (107 triangle pairs)
  - two hooks against the lace that runs round them (100)
  - the lowest lace, folded on itself in a tight bend (55). The crossing faces lie 1-13 mm apart along the
    same lace, so it is one tube collapsing, not two strands crossing.
Body Types 1 and 2 have none, and this changes nothing there.

The halfling (halfling plan, stage F, 2026-11-22): 231 faces crossed, most of them her top hooks against the
laces round them (350 pairs). Her lacing is squeezed to 0.57 of Body Type 1's height but her hooks only to
0.90, so the laces crowd them. The earlier step 3 lifted every crossing lace outward, and the laces caught
under a hook's tip, as on Body Type 1, went up into the tip (their centres from 1.6-2.6 mm above the facing to
4.0-5.1); 138 faces still crossed. Step 3 now moves the laces ring by ring, off the hook part they cross
(below). Her right boot's heel tab also grazed itself, 0.14 mm: step 0. Run on the gnome's workbench before its
fix (dorothy-gno-20261121-142941-pre-lacing.blend), this version clears it too, the laces moving up to 3.2 mm
as the earlier one did; the gnome's shipped boots come from the earlier version (68a1883).

Each step moves as little as it can [mine]:
0. A boot shell piece (upper, sole, facings) crossing itself is parted: for each crossing pair, the vertices
   of one triangle that lie behind the other's plane move to PART_CLEAR in front of it, along its normal,
   taking whichever triangle and side needs the smallest move. Relaxing the fold instead (as in step 4) moved
   the halfling's heel tab 1.85 mm for a 0.14 mm graze.
1. Eyelet groups that cross the facings move out whole, away from the facing: the nearest facing face's
   normal, turned to their side, by LIFT_STEP a round and LIFT_MAX at most. Islands within RIGID_GROUP of
   each other form one group, as in tools/refit_to_body.py, so a hook stays on its washer.
2. The laces near a moved group move with it, by its vector times a taper over CARRY_RADIUS from the group,
   so a lace round a hook keeps its place on it. Pushed off it instead, the laces went into the next part
   (eyelets x laces 100 -> 110 pairs, laces x laces 55 -> 89).
3. The laces move ring by ring: a ring is one cross-section of the lace's tube, and it moves whole, so the tube
   keeps its shape. Each round:
   - A span between two rings that crosses an eyelet moves off the eyelet part it crosses (the hook's post,
     tip or washer): from that part's centre towards the span's point nearest the eyelet, square to the span,
     and never into the upper. A long span can run through a hook's flat tip front to back. Moved away from
     the nearest surface, it went along itself and stayed in the tip.
   - A ring crossing the facings or the upper lifts outward, along the upper's normal at its centre.
   Each moving ring takes its neighbours along the lace with it, by LIFT_STEP tapering to nothing at
   LIFT_RADIUS (measured between ring centres along the lace), LACE_MAX in all at most.
   Dead ends: lifting every crossing lace outward, vertex by vertex, as the gnome's fix did, sent the
   halfling's laces into the hooks' tips (above). Moving each lace vertex off each eyelet's own surface sent
   the gnome's laces into the next parts (eyelets x laces 16 -> 51 pairs). Re-seating the laces near each hook
   where Body Type 1 has them, through the hook's own scale and turn, left 558 lace pairs crossing.
4. A lace folded on itself is relaxed: its vertices within FOLD_RADIUS of the folded faces, along the lace,
   move toward the mean of their neighbours (half way a round, tapered), which opens the bend and thins the
   tube there a little, until the fold is gone. Lifting it instead kept the fold and moved it (55 -> 119).
Steps 3 and 4 repeat until neither finds anything.
5. An eyelet group still crossing a lace slides off it whole, along the facing: away from the crossing lace
   faces' centre, flattened onto the facing's plane, by LIFT_STEP a round and SLIDE_MAX at most, and never into
   the facings or the upper. With the earlier step 3, the tip of the gnome's right inner top hook pierced a lace
   that crosses it on the slant, and a lace lifted outward only slid along the tip. At the end, every face of
   the boot is tested against every other, as check_garment tests the joined mesh. Weights, UVs and topology
   are untouched.
"""
import heapq
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
PIECES = ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"]
SHELL = ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings"]
LIFT_STEP, LIFT_MAX = 0.00005, 0.0015     # metres a round, and in all [mine]
LACE_MAX = 0.003                          # a lace ring moves this much at most, summed over rounds [mine]: the
                                          # halfling's right outer top hook took 2.7 mm, and 2.5 left 2 spans
LIFT_RADIUS = 0.003                       # a ring's move tapers to nothing this far along the lace [mine]
FOLD_RADIUS = 0.004                       # a fold's relaxing tapers to nothing this far along the lace [mine]
FOLD_ROUNDS = 60                          # relaxing rounds at most per pass [mine]
SLIDE_MAX = 0.002                         # an eyelet group slides this far at most along the facing [mine]
RIGID_GROUP = 0.0006                      # as tools/refit_to_body.py
CARRY_RADIUS = 0.003                      # laces this near a moved eyelet group move with it, tapering [mine]
PART_CLEAR, PART_ROUNDS = 0.00005, 10     # step 0: how far in front a parted vertex ends, and rounds [mine]


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


class Piece:
    def __init__(self, name):
        self.obj = bpy.data.objects[name]
        me = self.obj.data
        me.calc_loop_triangles()
        self.V = np.array([self.obj.matrix_world @ v.co for v in me.vertices])
        self.T = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int64)
        self.F = np.array([t.polygon_index for t in me.loop_triangles])
        par = list(range(len(self.V)))

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        for e in me.edges:
            a, b = find(e.vertices[0]), find(e.vertices[1])
            if a != b:
                par[a] = b
        roots = np.array([find(i) for i in range(len(self.V))])
        self.island = np.unique(roots, return_inverse=True)[1]
        self.edges = [(e.vertices[0], e.vertices[1]) for e in me.edges]

    def along(self, seeds, radius, source=None):
        """{vertex: distance along the mesh's edges from the nearest seed}, up to radius (Dijkstra). With a
        dict `source`, it is filled with each reached vertex's nearest seed."""
        if not hasattr(self, "adj"):
            self.adj = [[] for _ in self.V]
            for a, b in self.edges:
                self.adj[a].append(b)
                self.adj[b].append(a)
        dist = {s: 0.0 for s in seeds}
        if source is not None:
            source.update({s: s for s in seeds})
        heap = [(0.0, s) for s in seeds]
        heapq.heapify(heap)
        while heap:
            d, v = heapq.heappop(heap)
            if d > dist.get(v, np.inf):
                continue
            for w in self.adj[v]:
                nd = d + float(np.linalg.norm(self.V[v] - self.V[w]))
                if nd < radius and nd < dist.get(w, np.inf):
                    dist[w] = nd
                    if source is not None:
                        source[w] = source[v]
                    heapq.heappush(heap, (nd, w))
        return dist

    def tree(self):
        return BVHTree.FromPolygons([Vector(v) for v in self.V], self.T.tolist(), all_triangles=True)

    def write(self):
        inv = self.obj.matrix_world.inverted()
        for v, p in zip(self.obj.data.vertices, self.V):
            v.co = inv @ Vector(p)
        self.obj.data.update()


class Rings:
    """The laces as tubes: each lace runs from an end cap (a fan vertex) through rings of 4-valent vertices to
    the other cap. verts[r]: ring r's vertices; nb[r]: the rings next to it along its lace; caps[r]: the cap
    vertices that follow ring r."""

    def __init__(self, lace):
        adj = [set() for _ in lace.V]
        for a, b in lace.edges:
            adj[a].add(b)
            adj[b].add(a)
        deg = np.array([len(x) for x in adj])
        self.of = np.full(len(lace.V), -1)
        self.verts, self.nb, self.caps = [], [], {}
        for cap in np.flatnonzero(deg > 4):
            cur = sorted(adj[cap])
            if self.of[cur[0]] >= 0:
                continue
            prev, first = {int(cap)}, len(self.verts)
            while cur:
                k = len(self.verts)
                self.of[cur] = k
                self.verts.append(np.array(cur))
                self.nb.append([k - 1] if k > first else [])
                if k > first:
                    self.nb[k - 1].append(k)
                nxt = set()
                for v in cur:
                    nxt |= {w for w in adj[v] if deg[w] == 4 and self.of[w] < 0 and w not in prev}
                prev, cur = set(cur), sorted(nxt)
        for cap in np.flatnonzero(deg > 4):
            self.caps.setdefault(int(self.of[next(iter(adj[cap]))]), []).append(int(cap))
        if (self.of[deg == 4] < 0).any():
            raise SystemExit("DOR_BootLaces is not tubes of rings between end caps; step 3 cannot run")

    def centres(self, lace):
        return np.array([lace.V[r].mean(0) for r in self.verts])

    def along(self, C, seed, radius):
        """{ring: distance along the lace between ring centres C from the seed ring}, up to radius."""
        dist = {seed: 0.0}
        heap = [(0.0, seed)]
        while heap:
            d, r = heapq.heappop(heap)
            if d > dist.get(r, np.inf):
                continue
            for w in self.nb[r]:
                nd = d + float(np.linalg.norm(C[r] - C[w]))
                if nd < radius and nd < dist.get(w, np.inf):
                    dist[w] = nd
                    heapq.heappush(heap, (nd, w))
        return dist

    def move(self, lace, r, vec):
        lace.V[self.verts[r]] += vec
        for c in self.caps.get(r, ()):
            lace.V[c] += vec


def crossings(a, b, same=False):
    """Triangle pairs (i in a, j in b) that cross, not counting triangles that share a corner position."""
    pairs = a.tree().overlap(b.tree())
    if not same:
        return pairs
    key = [tuple(np.round(v, 5)) for v in a.V]
    corners = [{key[i] for i in t} for t in a.T]
    return [(i, j) for i, j in pairs if i != j and not (corners[i] & corners[j])]


def report(pieces):
    """Crossing triangle pairs between and within the pieces, and the faces involved (check_garment's count)."""
    out, faces = {}, set()
    names = list(pieces)
    for k, n in enumerate(names):
        for m in names[k:]:
            pairs = crossings(pieces[n], pieces[m], same=(n == m))
            if n == m:
                pairs = [(i, j) for i, j in pairs if i < j]
            if pairs:
                out[f"{n} x {m}"] = len(pairs)
                faces.update((n, int(pieces[n].F[i])) for i, _ in pairs)
                faces.update((m, int(pieces[m].F[j])) for _, j in pairs)
    return out, len(faces)


def part_self(piece):
    """Step 0. Returns {vertex: mm moved}."""
    moved = {}
    for _ in range(PART_ROUNDS):
        pairs = [(i, j) for i, j in crossings(piece, piece, same=True) if i < j]
        if not pairs:
            break
        for i, j in pairs:
            best = None
            for a, b in ((i, j), (j, i)):
                p0 = piece.V[piece.T[a][0]]
                n = np.cross(piece.V[piece.T[a][1]] - p0, piece.V[piece.T[a][2]] - p0)
                n /= np.linalg.norm(n)
                s = (piece.V[piece.T[b]] - p0) @ n
                for side in (1.0, -1.0):
                    need = np.clip(PART_CLEAR - side * s, 0.0, None)
                    if best is None or need.max() < best[0]:
                        best = (need.max(), b, side * n, need)
            _, b, n, need = best
            for v, m in zip(piece.T[b], need):
                if m > 0:
                    piece.V[v] += n * m
                    moved[int(v)] = moved.get(int(v), 0.0) + m
    return {v: round(m * 1000, 3) for v, m in moved.items()}


def eyelet_groups(eye):
    """Islands within RIGID_GROUP of each other, joined: [vertex index arrays]."""
    n = eye.island.max() + 1
    kd = KDTree(len(eye.V))
    for i, v in enumerate(eye.V):
        kd.insert(Vector(v), i)
    kd.balance()
    par = list(range(n))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i, v in enumerate(eye.V):
        for _, j, _ in kd.find_range(Vector(v), RIGID_GROUP):
            a, b = find(eye.island[i]), find(eye.island[j])
            if a != b:
                par[a] = b
    root = np.array([find(eye.island[i]) for i in range(len(eye.V))])
    return [np.flatnonzero(root == r) for r in np.unique(root)]


def lift_eyelets(eye, facings):
    groups = eyelet_groups(eye)
    owner = np.full(len(eye.V), -1)
    for k, g in enumerate(groups):
        owner[g] = k
    ftree = facings.tree()
    moved = {}
    start = eye.V.copy()
    for _ in range(int(round(LIFT_MAX / LIFT_STEP))):
        hit = {int(owner[eye.T[i][0]]) for i, _ in crossings(eye, facings)}
        hit = [k for k in hit if moved.get(k, 0.0) < LIFT_MAX - 1e-9]
        if not hit:
            break
        for k in hit:
            g = groups[k]
            c = Vector(eye.V[g].mean(0))
            loc, nrm, _, _ = ftree.find_nearest(c)
            d = np.array(nrm[:]) * (1.0 if (c - loc).dot(nrm) >= 0 else -1.0)
            eye.V[g] += d / np.linalg.norm(d) * LIFT_STEP
            moved[k] = moved.get(k, 0.0) + LIFT_STEP
    shift = np.zeros((len(groups), 3))
    for k in moved:
        shift[k] = eye.V[groups[k]].mean(0) - start[groups[k]].mean(0)
    return {k: round(v * 1000, 2) for k, v in moved.items()}, [(start[groups[k]], shift[k]) for k in moved]


def carry_laces(lace, carried):
    """Step 2: each lace vertex moves by the nearest moved group's vector, tapered over CARRY_RADIUS."""
    step = np.zeros_like(lace.V)
    for pts, vec in carried:
        tree = KDTree(len(pts))
        for i, q in enumerate(pts):
            tree.insert(Vector(q), i)
        tree.balance()
        for i, v in enumerate(lace.V):
            _, _, d = tree.find(Vector(v))
            w = float(smoothstep(1 - d / CARRY_RADIUS))
            if w > 0 and w * np.linalg.norm(vec) > np.linalg.norm(step[i]):
                step[i] = vec * w
    lace.V += step
    return np.linalg.norm(step, axis=1)


def push_laces(lace, rings, eye, others, upper, moved):
    """Step 3. others: pieces a ring lifts off outward; moved: how far each ring has moved so far.
    Returns whether anything moved."""
    utree = upper.tree()
    parts = {i: eye.V[eye.island == i].mean(0) for i in np.unique(eye.island)}
    any_moved = False
    for _ in range(4 * int(round(LACE_MAX / LIFT_STEP))):
        spans, lifted = set(), set()
        for i, _ in crossings(lace, eye):
            rs = sorted({int(rings.of[v]) for v in lace.T[i] if rings.of[v] >= 0})
            spans.add((rs[0], rs[-1]))
        for ob in others:
            for i, _ in crossings(lace, ob):
                lifted.update(int(rings.of[v]) for v in lace.T[i] if rings.of[v] >= 0)
        if not spans and not lifted:
            break
        C = rings.centres(lace)
        etree = eye.tree()
        push = {}                                   # ring: [direction sum, weight]

        def add(r, vec, w):
            p = push.setdefault(r, [np.zeros(3), 0.0])
            p[0] += vec * w
            p[1] = max(p[1], w)
        for a, b in spans:
            near = []
            for t in np.linspace(0.0, 1.0, 11):
                q = C[a] * (1 - t) + C[b] * t
                loc, nrm, face, d = etree.find_nearest(Vector(q))
                near.append((d, t, q, np.array(loc[:]), np.array(nrm[:]), face))
            _, t, q, loc, nrm, face = min(near, key=lambda x: x[0])
            vec = q - parts[eye.island[eye.T[face][0]]]
            if a != b:
                span = (C[b] - C[a]) / max(np.linalg.norm(C[b] - C[a]), 1e-12)
                vec -= span * (vec @ span)
            if np.linalg.norm(vec) < 1e-6:
                vec = q - loc if np.linalg.norm(q - loc) > 1e-6 else nrm
            vec /= np.linalg.norm(vec)
            _, un, _, _ = utree.find_nearest(Vector(q))
            un = np.array(un[:])
            vec -= un * min(0.0, vec @ un)          # never into the upper
            vec = vec / np.linalg.norm(vec) if np.linalg.norm(vec) > 1e-6 else un
            for r, w in ((a, min(1.0, 2 * (1 - t))), (b, min(1.0, 2 * t))):
                if w > 0:
                    add(r, vec, w)
        for r in lifted:
            _, un, _, _ = utree.find_nearest(Vector(C[r]))
            add(r, np.array(un[:]), 1.0)
        step = {}
        for r0, (vec, w0) in push.items():
            if np.linalg.norm(vec) < 1e-12:
                continue
            vec = vec / np.linalg.norm(vec)
            for r, dist in rings.along(C, r0, LIFT_RADIUS).items():
                s = vec * min(max(0.0, LACE_MAX - moved[r]), LIFT_STEP * w0 * float(smoothstep(1 - dist / LIFT_RADIUS)))
                if r not in step or np.linalg.norm(s) > np.linalg.norm(step[r]):
                    step[r] = s
        if not step or max(np.linalg.norm(s) for s in step.values()) <= 1e-9:
            break
        for r, s in step.items():
            rings.move(lace, r, s)
            moved[r] += np.linalg.norm(s)
        any_moved = True
    return any_moved


def slide_eyelets(eye, lace, facings, others):
    """Step 5. others: pieces the sliding group must not cross; a group that would stops. Returns {group: mm}."""
    groups = eyelet_groups(eye)
    owner = np.full(len(eye.V), -1)
    for k, g in enumerate(groups):
        owner[g] = k
    ftree = facings.tree()
    otrees = [o.tree() for o in others]
    slid, stopped = {}, set()
    for _ in range(int(round(SLIDE_MAX / LIFT_STEP))):
        hits = {}
        for i, j in crossings(eye, lace):
            hits.setdefault(int(owner[eye.T[i][0]]), []).append(j)
        hits = {k: js for k, js in hits.items() if slid.get(k, 0.0) < SLIDE_MAX - 1e-9 and k not in stopped}
        if not hits:
            break
        for k, js in hits.items():
            g = groups[k]
            c = eye.V[g].mean(0)
            away = c - lace.V[lace.T[js]].reshape(-1, 3).mean(0)
            _, nrm, _, _ = ftree.find_nearest(Vector(c))
            n = np.array(nrm[:])
            away -= n * (away @ n)
            vec = away / max(np.linalg.norm(away), 1e-12) * LIFT_STEP
            eye.V[g] += vec
            gset = set(g.tolist())
            tris = [t for t in eye.T.tolist() if t[0] in gset]
            gtree = BVHTree.FromPolygons([Vector(v) for v in eye.V], tris, all_triangles=True)
            if any(gtree.overlap(t) for t in otrees):
                eye.V[g] -= vec
                stopped.add(k)
                continue
            slid[k] = slid.get(k, 0.0) + LIFT_STEP
    return {k: round(v * 1000, 2) for k, v in slid.items()}


def relax_folds(lace):
    """Step 4. Returns (vertices moved, rounds) of this pass."""
    lace.along([], 0.0)                             # builds the adjacency
    moved, rounds = set(), 0
    for rounds in range(1, FOLD_ROUNDS + 1):
        seeds = {int(v) for i, _ in crossings(lace, lace, same=True) for v in lace.T[i]}
        if not seeds:
            return len(moved), rounds - 1
        new = lace.V.copy()
        for i, dist in lace.along(sorted(seeds), FOLD_RADIUS).items():
            mean = lace.V[lace.adj[i]].mean(0)
            new[i] = lace.V[i] + 0.5 * float(smoothstep(1 - dist / FOLD_RADIUS)) * (mean - lace.V[i])
            moved.add(i)
        lace.V = new
    return len(moved), rounds


pieces = {n: Piece(n) for n in PIECES}
before, faces_before = report(pieces)
print(f"OUT before: {faces_before} faces cross: {before}")
if faces_before:
    eye, fac, lace, up = (pieces[n] for n in ("DOR_BootEyelets", "DOR_BootFacings", "DOR_BootLaces", "DOR_BootUpper"))
    start = {n: p.V.copy() for n, p in pieces.items()}
    for n in SHELL:
        parted = part_self(pieces[n])
        if parted:
            print(f"OUT {n} parted from itself (vertex: mm): {parted}")
    groups_moved, carried = lift_eyelets(eye, fac)
    print(f"OUT eyelet groups moved out (mm): {groups_moved}")
    c = carry_laces(lace, carried)
    print(f"OUT lace vertices carried with them: {int((c > 1e-9).sum())}, up to {c.max() * 1000:.2f} mm")
    rings = Rings(lace)
    moved = np.zeros(len(rings.verts))
    for k in range(6):
        pushed = push_laces(lace, rings, eye, [fac, up], up, moved)
        n, r = relax_folds(lace)
        print(f"OUT pass {k + 1}: laces moved {pushed}, {int((moved > 0).sum())} of {len(moved)} rings so far, up to "
              f"{moved.max() * 1000:.2f} mm; folds relaxed: {n} vertices in {r} rounds")
        if not pushed and not n:
            break
    print(f"OUT eyelet groups slid along the facing (mm): {slide_eyelets(eye, lace, fac, [fac, up])}")
    after, faces_after = report(pieces)
    print(f"OUT after: {faces_after} faces cross: {after}")
    for n, p in pieces.items():
        d = np.linalg.norm(p.V - start[n], axis=1)
        if d.max() > 0:
            print(f"OUT   {n}: {int((d > 1e-9).sum())} vertices moved, up to {d.max() * 1000:.2f} mm")
    for p in pieces.values():
        p.write()
    if SAVE:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
