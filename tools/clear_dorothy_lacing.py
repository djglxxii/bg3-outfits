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

Each step moves as little as it can [mine]:
1. Eyelet groups that cross the facings move out whole, away from the facing: the nearest facing face's
   normal, turned to their side, by LIFT_STEP a round and LIFT_MAX at most. Islands within RIGID_GROUP of
   each other form one group, as in tools/refit_to_body.py, so a hook stays on its washer.
2. The laces near a moved group move with it, by its vector times a taper over CARRY_RADIUS from the group,
   so a lace round a hook keeps its place on it. Pushed off it instead, the laces went into the next part
   (eyelets x laces 100 -> 110 pairs, laces x laces 55 -> 89).
3. Laces still crossing an eyelet, the facings or the upper lift outward, along the upper's normal at each
   vertex's nearest point, as tools/refit_to_body.py lifts a carried piece off its carrier. Each round,
   every lace vertex within LIFT_RADIUS of a crossing face's vertex, measured along the lace's edges, moves
   by LIFT_STEP, tapering with that distance, LACE_MAX at most. Moved off each eyelet's own surface instead,
   the laces went into the next parts (eyelets x laces 16 -> 51 pairs).
4. A lace folded on itself is relaxed: its vertices within FOLD_RADIUS of the folded faces, along the lace,
   move toward the mean of their neighbours (half way a round, tapered), which opens the bend and thins the
   tube there a little, until the fold is gone. Lifting it instead kept the fold and moved it (55 -> 119).
Steps 3 and 4 repeat until neither finds anything.
5. An eyelet group still crossing a lace slides off it whole, along the facing: away from the crossing lace
   faces' centre, flattened onto the facing's plane, by LIFT_STEP a round and SLIDE_MAX at most. The tip of
   the right boot's inner top hook pierced a lace that crosses it on the slant, and a lace lifted outward only
   slid along the tip. At the end, every face of the boot is tested against
every other, as check_garment tests the joined mesh. Weights, UVs and topology are untouched.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
PIECES = ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"]
LIFT_STEP, LIFT_MAX = 0.00005, 0.0015     # metres a round, and in all [mine]
LACE_MAX = 0.0025                         # a lace lifts this much at most [mine]: the right boot's inner top
                                          # hook went 2.1 mm into its lace, and 1.5 mm left 25 pairs
LIFT_RADIUS = 0.003                       # a lace lift tapers to nothing this far along the lace [mine]
FOLD_RADIUS = 0.004                       # a fold's relaxing tapers to nothing this far along the lace [mine]
FOLD_ROUNDS = 60                          # relaxing rounds at most per pass [mine]
SLIDE_MAX = 0.002                         # an eyelet group slides this far at most along the facing [mine]
RIGID_GROUP = 0.0006                      # as tools/refit_to_body.py
CARRY_RADIUS = 0.003                      # laces this near a moved eyelet group move with it, tapering [mine]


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
        import heapq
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


def lift_laces(lace, obstacles, upper, lifted):
    """Step 3. obstacles: pieces the laces must not cross; lifted: how far each lace vertex has lifted so far.
    Returns whether anything moved."""
    utree = upper.tree()
    any_moved = False
    for _ in range(int(round(LACE_MAX / LIFT_STEP))):
        seeds = set()                               # lace vertices of crossing faces
        for ob in obstacles:
            for i, _ in crossings(lace, ob):
                seeds.update(int(v) for v in lace.T[i])
        if not seeds:
            break
        step = np.zeros((len(lace.V), 3))
        for i, dist in lace.along(sorted(seeds), LIFT_RADIUS).items():
            loc, nrm, _, _ = utree.find_nearest(Vector(lace.V[i]))
            room = max(0.0, LACE_MAX - lifted[i])
            step[i] = np.array(nrm[:]) * min(room, LIFT_STEP * float(smoothstep(1 - dist / LIFT_RADIUS)))
        if np.abs(step).max() <= 1e-9:
            break
        lace.V += step
        lifted += np.linalg.norm(step, axis=1)
        any_moved = True
    return any_moved


def slide_eyelets(eye, lace, facings, others):
    """Step 5. others: pieces the sliding group must not cross. Returns {group: mm}."""
    groups = eyelet_groups(eye)
    owner = np.full(len(eye.V), -1)
    for k, g in enumerate(groups):
        owner[g] = k
    ftree = facings.tree()
    slid = {}
    for _ in range(int(round(SLIDE_MAX / LIFT_STEP))):
        hits = {}
        for i, j in crossings(eye, lace):
            hits.setdefault(int(owner[eye.T[i][0]]), []).append(j)
        hits = {k: js for k, js in hits.items() if slid.get(k, 0.0) < SLIDE_MAX - 1e-9}
        if not hits:
            break
        for k, js in hits.items():
            g = groups[k]
            c = eye.V[g].mean(0)
            away = c - lace.V[lace.T[js]].reshape(-1, 3).mean(0)
            _, nrm, _, _ = ftree.find_nearest(Vector(c))
            n = np.array(nrm[:])
            away -= n * (away @ n)
            eye.V[g] += away / max(np.linalg.norm(away), 1e-12) * LIFT_STEP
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
    groups_moved, carried = lift_eyelets(eye, fac)
    print(f"OUT eyelet groups moved out (mm): {groups_moved}")
    c = carry_laces(lace, carried)
    print(f"OUT lace vertices carried with them: {int((c > 1e-9).sum())}, up to {c.max() * 1000:.2f} mm")
    lifted = np.zeros(len(lace.V))
    for k in range(6):
        lifted_now = lift_laces(lace, [eye, fac, up], up, lifted)
        n, r = relax_folds(lace)
        print(f"OUT pass {k + 1}: laces lifted {lifted_now}, up to {lifted.max() * 1000:.2f} mm; folds relaxed: "
              f"{n} vertices in {r} rounds")
        if not lifted_now and not n:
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
