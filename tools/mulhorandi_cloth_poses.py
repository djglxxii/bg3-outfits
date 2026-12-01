"""Mulhorandi Priestess Outfit: the skirt's held part against the moving body and the brief's cords.

The skirt below its hold is simulated in game, so only the part that follows the skeleton can be checked here: the faces
whose vertices are all under `limit` on the proxy's paint. For each pose it prints how many body vertices and brief
vertices stand outside that part of the skirt (they would show through it), the farthest in mm, and where the worst
body vertex is on the rest body. Called by create_mulhorandi_cloth.py with --poses; read-only.
"""
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import anim_poses as ap
from mulhorandi_lib import BV, ROOT, _skel, body, co, rig

MOVES = (("run", "LOCO_Run_F_Peace_01", 8), ("walk", "LOCO_Walk_F_Peace_01", 4), ("sneak", "LOCO_Sneak_F_Combat_01", 8), ("idle", "IDLE_Still_Peace_01", 2))


def posed(ob):
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    P = np.array([tuple(e.matrix_world @ v.co) for v in me.vertices])
    e.to_mesh_clear()
    return P


def check(skirt, grade, brief, limit=.5, quiet=False, moves=MOVES):
    rest = co(skirt)
    faces = [tuple(p.vertices) for p in skirt.data.polygons if max(grade[i] for i in p.vertices) < limit]
    sign = []
    for f in faces:                                               # outward: away from the body's axis, read off the rest shape
        a, b, c = rest[f[0]], rest[f[1]], rest[f[2]]
        n = np.cross(b - a, c - a)
        m = (a + b + c) / 3
        sign.append(1 if n[0] * m[0] + n[1] * m[1] > 0 else -1)
    near_body = np.flatnonzero((BV[:, 2] > .86) & (BV[:, 2] < 1.125) & (np.hypot(BV[:, 0], BV[:, 1]) > .05) & (np.hypot(BV[:, 0], BV[:, 1]) < .21))   # not the hands
    poses = [("rest", None)]
    for lab, stem, n in moves:
        f = ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{stem}.dae"
        if f.is_file():
            an = ap.Animation(f)
            poses += [(f"{lab} {k}/{n}", (an, an.length * k / n)) for k in range(n)]
    worst = {}
    for name, pose in poses:
        for pb in rig.pose.bones:
            pb.matrix_basis.identity()
        if pose:
            ap.apply(rig, ap.world_deltas(_skel, *pose))
        bpy.context.view_layer.update()
        S = posed(skirt)
        tree = BVHTree.FromPolygons([tuple(v) for v in S], faces)
        out = []
        for lab, P, idx in (("body", posed(body)[near_body], near_body), ("brief", posed(brief), None)):
            best, where, count = 0.0, None, 0
            for j, q in enumerate(P):
                c, n, fi, d = tree.find_nearest(Vector(q), .03)
                if c is None or d < 1e-6:
                    continue
                v = np.array(Vector(q) - c)
                h = float(v @ np.array(n)) * sign[fi]
                if abs(h) < .9 * d:                               # off the held part's edge, not over it
                    continue
                if h > 0:
                    count += 1
                    if h > best:
                        best, where = h, (idx[j] if idx is not None else j)
            out.append((lab, count, best, where))
            key = (lab, name.split(" ")[0])
            if best > worst.get(key, (0, 0, None))[1]:
                worst[key] = (count, best, where, name)
        if not quiet:
            b = out[0]
            at_ = ""
            if b[3] is not None:
                r = BV[b[3]]
                at_ = f" (rest: {math.degrees(math.atan2(r[1], r[0])) % 360:.0f} deg, z {r[2]:.3f})"
            print(f"OUT {name:10s} body {b[1]:4d} v {1000 * b[2]:5.1f} mm{at_}; brief {out[1][1]:4d} v {1000 * out[1][2]:5.1f} mm")
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    print("OUT worst by move: " + "; ".join(f"{k[1]} {k[0]} {v[0]} v {1000 * v[1]:.1f} mm" for k, v in sorted(worst.items(), key=lambda kv: (kv[0][1], kv[0][0]))))
    return worst


def hands(skirt, stems=("LOCO_Run_F_Peace_01", "LOCO_Walk_F_Peace_01", "IDLE_Still_Peace_01"), step=1 / 30):
    """How far the garment's own arm and hand colliders (art/cloth_collider.json) reach into the skirt's skinned shape
    in the game's loops, and how much room the skin leaves behind the cloth there. A collider pushes the cloth out of
    itself; with less room behind than its reach, the cloth is pressed onto or into the leg."""
    import json
    import cloth_colliders as cc
    from mathutils.bvhtree import BVHTree as _B
    sph = json.loads((ROOT / "projects/mulhorandi-regalia/art/cloth_collider.json").read_text(encoding="utf-8"))["bodies"]["HUM_F"]["spheres"]
    rest = co(skirt)
    for stem in stems:
        f = ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{stem}.dae"
        if not f.is_file():
            continue
        an = ap.Animation(f)
        best = {}
        for t in np.arange(0, an.length, step):
            d = ap.world_deltas(_skel, an, t)
            for pb in rig.pose.bones:
                pb.matrix_basis.identity()
            ap.apply(rig, d)
            bpy.context.view_layer.update()
            S, Bp = posed(skirt), posed(body)
            tree = _B.FromPolygons([tuple(v) for v in Bp], [tuple(p.vertices) for p in body.data.polygons])
            for q in sph:
                c = np.array(cc.to_blender((d[q["bone"]] @ _skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3]))
                depth = q["radius"] - np.linalg.norm(S - c, axis=1)
                i = int(np.argmax(depth))
                if depth[i] > best.get(q["name"], (0,))[0]:
                    hit = tree.find_nearest(Vector(S[i]))
                    best[q["name"]] = (depth[i], t, rest[i], hit[3], int((depth > 0).sum()))
        for n, (dep, t, r, room, cnt) in sorted(best.items()):
            print(f"OUT {stem[5:]:22s} {n:12s} reaches {1000 * dep:5.1f} mm into the skirt at t {t:.2f} s ({cnt} v; rest {math.degrees(math.atan2(r[1], r[0])) % 360:.0f} deg, z {r[2]:.3f}); skin {1000 * room:.1f} mm behind the cloth there")
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
