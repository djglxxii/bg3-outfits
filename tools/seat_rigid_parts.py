"""Seat rigid parts again on the piece they sit on, after a refit (dwarf plan, C1, 2026-11-23).

The refit moves a rigid part by its vertices' mean motion and a ribbon by the body's field, separately. Where a
ribbon wraps a part, they can drift apart. On the female dwarf the garter clip plates sank 1.3 mm into the stocking's
welt (24 crossing pairs), and the garter strap folded over each plate's top bar crossed the plate (32 pairs). Lifting
the plates off the welt (keep_layer_clear.py --rigid) cleared the welt but drove them further into the strap (75).

So, for each part of --parts that sits on --on on Body Type 1 (within --near of it):
- its anchor is the nearest point of --on to the part's centre on Body Type 1, carried to this body on the same
  triangle (the piece keeps its topology);
- the part is set from its Body Type 1 shape in the anchor's frame (the smooth normal, and up) at its own size;
- it is then lifted along the normal, in 0.05 mm steps, only until none of its faces cross --on. A part that stands
  above the piece's edge (a clip's top bar over the welt) reads as under it by the nearest face, so the lift looks for
  real crossings, not signed gaps;
- with --ride=<piece>:d0,d1, that piece's vertices within d0 of the part on Body Type 1 move with it (Body Type 1's
  position under the part's move), fading to their refitted place by d1. A strap folded over a clip then wraps it as
  on Body Type 1.

  blender.cmd --background reference/game/workbench/dorothy-dwr-c1-test.blend --python-exit-code 1
      --python tools/seat_rigid_parts.py -- --source=reference/game/workbench/dorothy.blend
      --parts=DOR_GarterHardware --on=DOR_Stockings [--near=0.001] [--ride=DOR_Garters:0.003,0.030] [--save]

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
SAVE = "--save" in ARGS
PARTS, ON = opts["parts"], opts["on"]
NEAR = float(opts.get("near", "0.001"))
RIDE, _, _RD = opts.get("ride", "").partition(":")
D0, D1 = (map(float, _RD.split(","))) if RIDE else (0.0, 0.0)
STEP, MAX_LIFT = 0.00005, 0.003
UP = np.array([[0.0, 0.0, 1.0]])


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


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def frame(n, up):
    d = up - n * (up * n).sum(1, keepdims=True)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return np.stack([n, d, np.cross(n, d)], axis=2)


def kd_of(P):
    kd = KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert(Vector(p), i)
    kd.balance()
    return kd


def crossings(A, At, B, Bt):
    return len(rb.tree_of(A, At).overlap(rb.tree_of(B, Bt)))


names = list(dict.fromkeys([PARTS, ON] + ([RIDE] if RIDE else [])))   # --ride may name the --on piece itself
src_path = Path(opts["source"])
src_path = src_path if src_path.is_absolute() else ROOT / src_path
with bpy.data.libraries.load(str(src_path), link=False) as (_lib, into):
    into.objects = list(names)
src = dict(zip(names, into.objects))
for n in names:
    if len(src[n].data.vertices) != len(bpy.data.objects[n].data.vertices):
        raise SystemExit(f"{n}'s topology differs from Body Type 1's")

hw, on = bpy.data.objects[PARTS], bpy.data.objects[ON]
H, HT, H0 = world(hw), tris(hw), world(src[PARTS])
OT = tris(on)
on_src, on_now = rb.Surface(world(src[ON]), OT), rb.Surface(world(on), OT)
groups, _ = rb.rigid_groups(H, np.array([tuple(e.vertices) for e in hw.data.edges]))
if RIDE:
    rider = bpy.data.objects[RIDE]
    G, GT, G0 = world(rider), tris(rider), world(src[RIDE])
    Gn = G.copy()
Hn = H.copy()
seated = []
for k, g in enumerate(groups):
    idx = np.concatenate(g) if isinstance(g, list) else np.asarray(g)
    P0 = H0[idx]
    if np.abs(on_src.signed(P0)).min() > NEAR:
        continue
    seated.append(k)
    c0 = P0.mean(0, keepdims=True)
    a0, face, _, _ = on_src.nearest(c0)
    t = OT[face]
    bary = rb.barycentric(a0, on_src.pos[t[:, 0]], on_src.pos[t[:, 1]], on_src.pos[t[:, 2]])
    n0 = np.einsum("nk,nkj->nj", bary, on_src.normals[t])
    n0 /= np.linalg.norm(n0, axis=1, keepdims=True)
    a1 = np.einsum("nk,nkj->nj", bary, on_now.pos[t])
    n1 = np.einsum("nk,nkj->nj", bary, on_now.normals[t])
    n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
    R = frame(n1, UP)[0] @ frame(n0, UP)[0].T
    T = a1[0] - a0[0] @ R.T
    remap = {v: i for i, v in enumerate(idx)}
    pt = np.vectorize(remap.get)(HT[np.isin(HT, idx).all(1)])
    lift = 0.0
    while crossings(P0 @ R.T + T + n1[0] * lift, pt, on_now.pos, OT) and lift < MAX_LIFT:
        lift += STEP
    T = T + n1[0] * lift
    P1 = P0 @ R.T + T
    Hn[idx] = P1
    msg = ""
    if RIDE:
        kd = kd_of(P0)
        dist = np.array([kd.find(Vector(p))[2] for p in G0])
        w = 1.0 - smooth((dist - D0) / (D1 - D0))
        r = w > 0
        Gn[r] = (1 - w[r, None]) * Gn[r] + w[r, None] * (G0[r] @ R.T + T)
        msg = (f"; {RIDE[4:]} riding with it: {int(r.sum())} vertices ({int((w > 0.999).sum())} fully), moved up to "
               f"{np.linalg.norm(Gn[r] - G[r], axis=1).max() * 1000:.2f} mm")
    g_src, g_now = on_src.signed(P0), on_now.signed(P1)
    print(f"OUT {PARTS} part {k}: moved {np.linalg.norm(P1.mean(0) - H[idx].mean(0)) * 1000:.2f} mm from the refit, "
          f"lifted {lift * 1000:.2f} mm to clear {ON[4:]}; gap over it p5 {np.percentile(g_src, 5) * 1000:.2f} (Body Type 1)"
          f" -> {np.percentile(g_now, 5) * 1000:.2f} mm{msg}")
if not seated:
    raise SystemExit(f"no part of {PARTS} sits within {NEAR * 1000:.1f} mm of {ON} on Body Type 1")

checks = {f"{PARTS[4:]} x {ON[4:]}": (crossings(H, HT, on_now.pos, OT), crossings(Hn, HT, on_now.pos, OT))}
if RIDE:
    checks[f"{PARTS[4:]} x {RIDE[4:]}"] = (crossings(H, HT, G, GT), crossings(Hn, HT, Gn, GT))
    checks[f"{RIDE[4:]} x {ON[4:]}"] = (crossings(G, GT, on_now.pos, OT), crossings(Gn, GT, on_now.pos, OT))
    checks[f"{RIDE[4:]} self"] = (rb.self_crossings(G, GT), rb.self_crossings(Gn, GT))
    for o in bpy.data.collections["DOR_Garment"].all_objects if "DOR_Garment" in bpy.data.collections else []:
        if o.type == "MESH" and o.name not in names:
            ot = tris(o)
            ow = world(o)
            b, a = crossings(G, GT, ow, ot) + crossings(H, HT, ow, ot), crossings(Gn, GT, ow, ot) + crossings(Hn, HT, ow, ot)
            if a or b:
                checks[f"{PARTS[4:]}+{RIDE[4:]} x {o.name[4:]}"] = (b, a)
print("OUT crossing pairs, refit -> seated:", {k: f"{a} -> {b}" for k, (a, b) in checks.items()})

put(hw, Hn)
if RIDE:
    put(rider, Gn)
for o in into.objects:
    bpy.data.objects.remove(o)
if SAVE:
    path = Path(bpy.data.filepath)
    backup = path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}")
    shutil.copy2(path, backup)
    bpy.ops.wm.save_mainfile()
    print("OUT backed up", backup.name, "and saved", path.name)
