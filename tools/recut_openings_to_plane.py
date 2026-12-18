"""Put a carried piece's flat-cut openings back on their planes (Harlequin gnome plan, stage D, 2026-12-17).

A flat cut is an opening's own shape: one plane (AGENTS.md, "openings as shapes"). A refit carries the piece through a
body map, and an opening that was flat on Body Type 1 can come out wavy (the glove's top and knuckle openings on the
gnome: up to 2.3 and 2.6 mm off a plane, against 0.3 and 0.6 on Body Type 1). The fix moves the opening, never toward
the body: for each boundary loop that strays more than --tol from its best-fit plane, the deviation round the loop
(smoothed by angle) is taken off every vertex near the opening along the plane's normal, fully within --zone d0 of the
plane and fading to nothing by d1. The hem's roll and the cloth keep their shape; only the wave along the cut goes.

  blender.cmd --background <workbench> --python-exit-code 1 --python tools/recut_openings_to_plane.py --
      --piece=HQ_Glove [--tol=0.0008] [--zone=0.006,0.025] [--floor=0.00025] [--save]

--floor: the move slides the opening along the limb, and where the limb narrows (the knuckles) a hem can end up on the
skin (the glove: 24 hem vertices, 0.24 mm in). Afterwards every vertex nearer the body than the floor (the piece's own
design gap: the glove's hem stays HEM_SKIN 0.25 mm off) goes out to it along the skin's normal, as the refit's gap
floor does.
"""
import collections
import shutil
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
o = bpy.data.objects[opts["piece"]]
TOL = float(opts.get("tol", 0.0008))
D0, D1 = (float(x) for x in opts.get("zone", "0.006,0.025").split(","))
me = o.data
P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
cnt = collections.Counter(k for f in me.polygons for k in f.edge_keys)
adj = collections.defaultdict(list)
for (a, b), c in cnt.items():
    if c == 1:
        adj[a].append(b); adj[b].append(a)
seen, loops = set(), []
for s in adj:
    if s in seen:
        continue
    loop, cur = [s], s
    seen.add(s)
    while True:
        nx = [n for n in adj[cur] if n not in seen]
        if not nx:
            break
        cur = nx[0]; seen.add(cur); loop.append(cur)
    loops.append(loop)


def plane(Q):
    c = Q.mean(0)
    n = np.linalg.svd(Q - c)[2][2]
    return c, n


def frame(n):
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n, a); u /= np.linalg.norm(u)
    return u, np.cross(n, u)


new = P.copy()
for loop in loops:
    Q = P[loop]
    c, n = plane(Q)
    d = (Q - c) @ n
    if np.abs(d).max() <= TOL:
        print(f"OUT loop of {len(loop)} at z {c[2]:.3f}: off its plane {np.abs(d).max() * 1000:.2f} mm, kept")
        continue
    # the side the piece lies on, so the zone reaches into the cloth only
    side = np.sign(np.median((P - c) @ n)) or 1.0
    u, w = frame(n)
    ang = np.arctan2((Q - c) @ w, (Q - c) @ u)
    order = np.argsort(ang)
    ang_s, d_s = ang[order], d[order]
    # smooth the deviation round the loop (a 5-point circular mean twice), then read it at any angle
    for _ in range(2):
        d_s = np.mean([np.roll(d_s, k) for k in (-2, -1, 0, 1, 2)], axis=0)
    a2 = np.concatenate([ang_s - 2 * np.pi, ang_s, ang_s + 2 * np.pi]); d2 = np.tile(d_s, 3)
    h = ((P - c) @ n) * side                       # how far into the cloth from the plane
    rad = np.linalg.norm((P - c) - np.outer((P - c) @ n, n), axis=1)
    r0 = np.linalg.norm((Q - c) - np.outer(d, n), axis=1).max()
    near = (h > -0.004) & (h < D1) & (rad < r0 * 1.6)
    t = np.clip((D1 - h[near]) / (D1 - D0), 0, 1); t = t * t * (3 - 2 * t)
    av = np.arctan2((P[near] - c) @ w, (P[near] - c) @ u)
    corr = np.interp(av, a2, d2)
    new[near] -= np.outer(corr * t, n)
    after = (new[loop] - c) @ n
    print(f"OUT loop of {len(loop)} at z {c[2]:.3f}: off its plane {np.abs(d).max() * 1000:.2f} -> "
          f"{np.abs(after).max() * 1000:.2f} mm (rms {np.sqrt((after ** 2).mean()) * 1000:.2f}); {int(near.sum())} vertices "
          f"moved up to {np.abs(corr * t).max() * 1000:.2f} mm along the plane's normal")
FLOOR = float(opts.get("floor", 0))
if FLOOR > 0:
    from mathutils.bvhtree import BVHTree
    body = next(b for b in bpy.data.objects if b.name.endswith("_NKD_Body_A_Mesh") and "_LOD" not in b.name)
    body.data.calc_loop_triangles()
    tb = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
                              [t.vertices[:] for t in body.data.loop_triangles], all_triangles=True)
    pushed, most = 0, 0.0
    for i in range(len(new)):
        q, nrm, _, _ = tb.find_nearest(Vector(new[i]))
        g = (Vector(new[i]) - q).dot(nrm)
        if g < FLOOR:
            new[i] = np.array(q + nrm * FLOOR); pushed += 1; most = max(most, FLOOR - g)
    print(f"OUT gap floor {FLOOR * 1000:.2f} mm off {body.name}: {pushed} vertices pushed out, up to {most * 1000:.2f} mm")
inv = o.matrix_world.inverted()
for v, p in zip(me.vertices, new):
    v.co = inv @ Vector(p)
me.update()
if "--save" in ARGS:
    path = Path(bpy.data.filepath)
    shutil.copy2(path, path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}"))
    bpy.ops.wm.save_mainfile()
    print("OUT saved", path.name)
