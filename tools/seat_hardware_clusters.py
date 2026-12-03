"""Seat clusters of rigid parts again on the strap they hang from, after a refit (Dragon Officer, Body Type 3, 2026-12-03).

tools/seat_rigid_parts.py seats the islands of one object. Here a cluster spans several objects: a ring threaded through
a riveted keeper, with a vial hanging on the ring. The refit moves each object as its own solid, so on the first Body
Type 3 carry the ring crossed its keeper (68 face pairs) and the vial (34), and the keeper the hip strap (30).

Every island of --parts (all objects together) within --merge of another is one cluster, moved as one solid:
- its anchor is the nearest point of --on to the cluster's centre on Body Type 1, carried to this body on the same
  triangle (the strap keeps its topology); the cluster is set from its Body Type 1 shape in the anchor's frame (the
  strap's smooth normal, and up), at its own size;
- then lifted along that normal in 0.05 mm steps, only until it crosses none of --clear (default: --on), 3 mm at most.

  blender.cmd --background reference/game/workbench/dragon-officer-fs.blend --python-exit-code 1
      --python tools/seat_hardware_clusters.py -- --source=reference/game/workbench/dragon-officer.blend
      --parts=DO_Rings,DO_RingKeepers,DO_VialL --on=DO_HipStrap [--clear=DO_HipStrap,DO_Dress] [--merge=0.005] [--save]

Never saves without --save; with it, the workbench is backed up first.
"""
import shutil
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refit_to_body as rb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
PARTS, ON = opts["parts"].split(","), opts["on"]
CLEAR = opts.get("clear", ON).split(",")
MERGE = float(opts.get("merge", "0.005"))
STEP, MAX_LIFT = 0.00005, 0.003
UP = np.array([0.0, 0.0, 1.0])


def world(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def tris(o):
    o.data.calc_loop_triangles()
    return np.array([tuple(t.vertices) for t in o.data.loop_triangles])


def put(o, pos):
    inv = o.matrix_world.inverted()
    for v, p in zip(o.data.vertices, pos):
        v.co = inv @ Vector(p)
    o.data.update()


def frame(n):
    d = UP - n * (UP @ n)
    d /= np.linalg.norm(d)
    return np.stack([n, d, np.cross(n, d)], axis=1)


names = list(dict.fromkeys(PARTS + [ON] + CLEAR))
src_path = Path(opts["source"])
src_path = src_path if src_path.is_absolute() else ROOT / src_path
with bpy.data.libraries.load(str(src_path), link=False) as (_lib, into):
    into.objects = list(names)
src = dict(zip(names, into.objects))
for n in names:
    if len(src[n].data.vertices) != len(bpy.data.objects[n].data.vertices):
        raise SystemExit(f"{n}'s topology differs from Body Type 1's")

# all parts as one mesh
offs, H, H0, HT, E = [0], [], [], [], []
for n in PARTS:
    o = bpy.data.objects[n]
    H.append(world(o)); H0.append(world(src[n])); HT.append(tris(o) + offs[-1])
    E.append(np.array([tuple(e.vertices) for e in o.data.edges]) + offs[-1])
    offs.append(offs[-1] + len(o.data.vertices))
H, H0, HT, E = np.concatenate(H), np.concatenate(H0), np.concatenate(HT), np.concatenate(E)
groups, _ = rb.rigid_groups(H0, E)
groups = [np.concatenate(g) if isinstance(g, list) else np.asarray(g) for g in groups]
# merge groups closer than MERGE (union-find on the groups' nearest vertices)
parent = list(range(len(groups)))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for i, gi in enumerate(groups):
    kd = KDTree(len(gi))
    for k, v in enumerate(gi):
        kd.insert(Vector(H0[v]), k)
    kd.balance()
    for j in range(i + 1, len(groups)):
        if min(kd.find(Vector(H0[v]))[2] for v in groups[j]) < MERGE:
            parent[find(j)] = find(i)
clusters = {}
for i, g in enumerate(groups):
    clusters.setdefault(find(i), []).append(g)
clusters = [np.concatenate(c) for c in clusters.values()]

OT = tris(bpy.data.objects[ON])
on_src, on_now = rb.Surface(world(src[ON]), OT), rb.Surface(world(bpy.data.objects[ON]), OT)
clear = [(world(bpy.data.objects[n]), tris(bpy.data.objects[n])) for n in CLEAR]


def crossing(P, pt):
    t = rb.tree_of(P, pt)
    return sum(len(t.overlap(rb.tree_of(V, T))) for V, T in clear)


def all_pairs(P):
    out = {f"parts x {n[3:]}": len(rb.tree_of(P, HT).overlap(rb.tree_of(V, T))) for n, (V, T) in zip(CLEAR, clear)}
    for a in range(len(PARTS)):
        for b in range(a + 1, len(PARTS)):
            ta = HT[(HT >= offs[a]).all(1) & (HT < offs[a + 1]).all(1)]
            tb = HT[(HT >= offs[b]).all(1) & (HT < offs[b + 1]).all(1)]
            out[f"{PARTS[a][3:]} x {PARTS[b][3:]}"] = len(rb.tree_of(P, ta).overlap(rb.tree_of(P, tb)))
    return out


before = all_pairs(H)
Hn = H.copy()
for k, idx in enumerate(clusters):
    P0 = H0[idx]
    c0 = P0.mean(0, keepdims=True)
    a0, face, _, _ = on_src.nearest(c0)
    t = OT[face]
    bary = rb.barycentric(a0, on_src.pos[t[:, 0]], on_src.pos[t[:, 1]], on_src.pos[t[:, 2]])
    n0 = (bary[:, :, None] * on_src.normals[t]).sum(1)[0]
    n1 = (bary[:, :, None] * on_now.normals[t]).sum(1)[0]
    n0, n1 = n0 / np.linalg.norm(n0), n1 / np.linalg.norm(n1)
    a1 = (bary[:, :, None] * on_now.pos[t]).sum(1)[0]
    R = frame(n1) @ frame(n0).T
    T = a1 - a0[0] @ R.T
    remap = {v: i for i, v in enumerate(idx)}
    pt = np.vectorize(remap.get)(HT[np.isin(HT, idx).all(1)])
    lift = 0.0
    while crossing(P0 @ R.T + T + n1 * lift, pt) and lift < MAX_LIFT:
        lift += STEP
    P1 = P0 @ R.T + T + n1 * lift
    Hn[idx] = P1
    print(f"OUT cluster {k}: {len(idx)} vertices, moved {np.linalg.norm(P1.mean(0) - H[idx].mean(0)) * 1000:.2f} mm from "
          f"the refit, lifted {lift * 1000:.2f} mm, crossings with {','.join(CLEAR)} left {crossing(P1, pt)}")
after = all_pairs(Hn)
print("OUT crossing pairs, refit -> seated:", {k: f"{before[k]} -> {after[k]}" for k in before})
for i, n in enumerate(PARTS):
    put(bpy.data.objects[n], Hn[offs[i]:offs[i + 1]])
for o in into.objects:
    bpy.data.objects.remove(o)
if "--save" in ARGS:
    path = Path(bpy.data.filepath)
    backup = path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}")
    shutil.copy2(path, backup)
    bpy.ops.wm.save_mainfile()
    print("OUT backed up", backup.name, "and saved", path.name)
