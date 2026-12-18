"""Seat clusters of rigid parts again on the strap they hang from, after a refit (Dragon Officer, Body Type 3, 2026-12-03).

tools/seat_rigid_parts.py seats the islands of one object. Here a cluster spans several objects: a ring threaded through
a riveted keeper, with a vial hanging on the ring. The refit moves each object as its own solid, so on the first Body
Type 3 carry the ring crossed its keeper (68 face pairs) and the vial (34), and the keeper the hip strap (30).

Every island of --parts (all objects together) within --merge of another is one cluster, moved as one solid:
- its anchor is the nearest point of --on to the cluster's centre on Body Type 1, carried to this body on the same
  triangle (the strap keeps its topology); the cluster is set from its Body Type 1 shape in the anchor's frame (the
  strap's smooth normal, and up), at its own size;
- then lifted along that normal in 0.05 mm steps, only until it crosses none of --clear (default: --on), 3 mm at most.
- --scale=k (a much smaller body, Harlequin gnome 2026-12-17): the cluster is scaled by k about its anchor first. Hardware
  that threads a strap takes the strap's width ratio (the refit report's across-edge target for the strap), so the ring
  and the strap through it stay a matched pair (other-bodies.md §3, "Hardware that threads a ribbon").
- --keep (Harlequin gnome, 2026-12-17): leave each cluster where the refit put it (its move is the best-fit rotation,
  translation and scale from Body Type 1's shape to the refit's), no seating or lift.
- --ride=<piece>[+<piece>]:d0,d1 (as tools/seat_rigid_parts.py): those pieces' vertices within d0 of a cluster on Body
  Type 1 move with it (Body Type 1's position under the cluster's move), fading to their refitted place by d1. A strap
  looped round a ring then wraps it as on Body Type 1. A part may name regions (--parts=HQ_Garter:11+14) and a ride
  piece may be the same object; the part's own vertices never ride.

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
PART_SPECS = [p.partition(":") for p in opts["parts"].split(",")]
PARTS = [n for n, _, _ in PART_SPECS]
PART_REGIONS = {n: {int(r) for r in rs.split("+")} for n, _, rs in PART_SPECS if rs}
ON = opts.get("on", PARTS[0])
KEEP = "--keep" in ARGS
RIDE, RIDE_D = None, None
if "ride" in opts:
    _r, _, _d = opts["ride"].partition(":")
    RIDE, RIDE_D = _r.split("+"), tuple(float(x) for x in _d.split(","))
CLEAR = opts.get("clear", ON).split(",")
MERGE = float(opts.get("merge", "0.005"))
SCALE = float(opts.get("scale", "1"))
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


names = list(dict.fromkeys(PARTS + [ON] + CLEAR + (RIDE or [])))
src_path = Path(opts["source"])
src_path = src_path if src_path.is_absolute() else ROOT / src_path
with bpy.data.libraries.load(str(src_path), link=False) as (_lib, into):
    into.objects = list(names)
src = dict(zip(names, into.objects))
for n in names:
    if len(src[n].data.vertices) != len(bpy.data.objects[n].data.vertices):
        raise SystemExit(f"{n}'s topology differs from Body Type 1's")

# all parts as one mesh
offs, H, H0, HT, E, SEL = [0], [], [], [], [], []
for n in PARTS:
    o = bpy.data.objects[n]
    H.append(world(o)); H0.append(world(src[n])); HT.append(tris(o) + offs[-1])
    E.append(np.array([tuple(e.vertices) for e in o.data.edges]) + offs[-1])
    sel = np.ones(len(o.data.vertices), bool)
    if n in PART_REGIONS:          # only the named regions' faces' vertices are parts
        reg = [d.value for d in o.data.attributes["HQ_Region"].data]
        sel[:] = False
        for f in o.data.polygons:
            if reg[f.index] in PART_REGIONS[n]:
                sel[list(f.vertices)] = True
    SEL.append(sel)
    offs.append(offs[-1] + len(o.data.vertices))
H, H0, HT, E, SEL = np.concatenate(H), np.concatenate(H0), np.concatenate(HT), np.concatenate(E), np.concatenate(SEL)
SIDX = np.flatnonzero(SEL)            # group the part vertices only (a strap's vertices beside a slider would join it)
_loc = np.full(len(SEL), -1); _loc[SIDX] = np.arange(len(SIDX))
groups, _ = rb.rigid_groups(H0[SIDX], _loc[E[SEL[E].all(1)]])
groups = [SIDX[np.concatenate(g) if isinstance(g, list) else np.asarray(g)] for g in groups]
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


def similarity(A, B):
    """Best-fit s, R, t with B ~ s A R^T + t (Umeyama)."""
    ca, cb = A.mean(0), B.mean(0)
    U, S_, Vt = np.linalg.svd((B - cb).T @ (A - ca))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = (S_ * np.diag(D)).sum() / ((A - ca) ** 2).sum()
    return s, R, cb - s * ca @ R.T


before = all_pairs(H)
Hn = H.copy()
moves = []
for k, idx in enumerate(clusters):
    if KEEP:
        s_, R_, t_ = similarity(H0[idx], H[idx])
        moves.append((idx, s_, R_, t_))
        print(f"OUT cluster {k}: {len(idx)} vertices kept where the refit put them (scale x{s_:.3f}, fit residual "
              f"{np.abs(s_ * H0[idx] @ R_.T + t_ - H[idx]).max() * 1000:.3f} mm)")
        continue
    P0 = H0[idx]
    c0 = P0.mean(0, keepdims=True)
    a0, face, _, _ = on_src.nearest(c0)
    P0 = a0 + (P0 - a0) * SCALE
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
    moves.append((idx,) + similarity(H0[idx], P1))
    print(f"OUT cluster {k}: {len(idx)} vertices, moved {np.linalg.norm(P1.mean(0) - H[idx].mean(0)) * 1000:.2f} mm from "
          f"the refit, lifted {lift * 1000:.2f} mm, crossings with {','.join(CLEAR)} left {crossing(P1, pt)}")
after = all_pairs(Hn)
print("OUT crossing pairs, refit -> seated:", {k: f"{before[k]} -> {after[k]}" for k in before})
for i, n in enumerate(PARTS):
    cur = world(bpy.data.objects[n])
    sel = SEL[offs[i]:offs[i + 1]]
    cur[sel] = Hn[offs[i]:offs[i + 1]][sel]
    put(bpy.data.objects[n], cur)


def self_pairs(P, T):
    tr = rb.tree_of(P, T)
    return sum(1 for i, j in tr.overlap(tr) if i < j and not set(T[i]) & set(T[j]))


if RIDE:
    d0, d1 = RIDE_D
    for n in RIDE:
        o = bpy.data.objects[n]
        S0, S1 = world(src[n]), world(o)
        own = np.zeros(len(S0), bool)
        if n in PARTS:
            i = PARTS.index(n)
            own = SEL[offs[i]:offs[i + 1]]
        best = np.full(len(S0), np.inf)
        new = S1.copy()
        for idx, s_, R_, t_ in moves:
            kd = KDTree(len(idx))
            for k2, v in enumerate(idx):
                kd.insert(Vector(H0[v]), k2)
            kd.balance()
            d = np.array([kd.find(Vector(p))[2] for p in S0])
            w = np.clip((d1 - d) / (d1 - d0), 0, 1)
            w = w * w * (3 - 2 * w)
            take = (d < best) & (w > 0) & ~own
            best[take] = d[take]
            rode = s_ * S0 @ R_.T + t_
            new[take] = w[take, None] * rode[take] + (1 - w[take, None]) * S1[take]
        T_ = tris(o)
        b4 = self_pairs(S1, T_)
        put(o, new)
        print(f"OUT ride {n}: {int(np.isfinite(best).sum())} vertices ride ({int((best < d0).sum())} fully), "
              f"its own crossings {b4} -> {self_pairs(new, T_)}")
for o in into.objects:
    bpy.data.objects.remove(o)
if "--save" in ARGS:
    path = Path(bpy.data.filepath)
    backup = path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}")
    shutil.copy2(path, backup)
    bpy.ops.wm.save_mainfile()
    print("OUT backed up", backup.name, "and saved", path.name)
