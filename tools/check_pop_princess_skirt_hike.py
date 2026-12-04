"""Pop Princess Peekaboo test (2026-12-03): the hiked skirts against the passed level skirt in the game's loops. Never saves.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/check_pop_princess_skirt_hike.py -- [skirts=PP_Skirt,PP_SkirtHike960,PP_SkirtHike990] [tag=hike]

The measure of the rough tests (tools/create_pop_princess_test.py --measure), on the workbench's skirts as weighted:
each skirt is posed by the game's linear blend skinning (pop_princess_lib.skin) in the HUM_F idle, walk, run, sprint,
sneak walk and sneak, and the elves' idle, walk and run (their own loops), every 1/30 s (at most 90 frames a loop), and
- the body through the skirt: skirt points inside the body (no arms; the item hides nothing), the worst depth and by
  zone (waist above 1.08, the seat and the hips 0.95-1.08, the thighs below), and the frames with any point over 3 mm;
- the hands inside the skirt;
- the seat bare: the share of the body's seat (z 0.86-1.08, behind the hip joints, |x| < 0.18) that a ray toward a camera
  behind reaches without meeting the skirt, level and from 40 degrees above (the body's own occlusion ignored). This is
  the peekaboo itself, and it is 0 for none of them: the level skirt leaves the thighs under its hem bare.
Writes projects/pop-princess/review/skirt-<tag>-measure.json.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import anim_poses as ap  # noqa: E402
import pop_princess_lib as pl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
NAMES_S = opts.get("skirts", "PP_Skirt,PP_SkirtHike960,PP_SkirtHike990").split(",")
OUT = ROOT / f"projects/pop-princess/review/skirt-{opts.get('tag', 'hike')}-measure.json"
G = pl.G
IX = {n: k for k, n in enumerate(pl.NAMES)}
LOOPS = [("HUM_F", "IDLE_Still_Peace_01"), ("HUM_F", "LOCO_Walk_F_Peace_01"), ("HUM_F", "LOCO_Run_F_Peace_01"),
         ("HUM_F", "LOCO_Sprint_F_Combat_01"), ("HUM_F", "LOCO_Sneak_F_Combat_01"), ("HUM_F", "STAT_Sneak_Combat_01_Loop"),
         ("ELF_F", "IDLE_Still_Peace_01"), ("ELF_F", "LOCO_Walk_F_Peace_01"), ("ELF_F", "LOCO_Run_F_Peace_01")]
ZONES = ("waist", "seat", "hips", "front thigh", "back thigh")


def load(name):
    o = bpy.data.objects[name]
    me = o.data
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    gname = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(pl.NAMES)))
    for v in me.vertices:
        for g in v.groups:
            if gname[g.group] in IX and g.weight > 0:
                W[v.index, IX[gname[g.group]]] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    me.calc_loop_triangles()
    F = [tuple(t.vertices) for t in me.loop_triangles]
    return dict(P=P, W=W, F=F)


def zones(P):
    out = []
    for x, y, z in P:
        if z > 1.08:
            out.append("waist")
        elif z > 0.95:
            out.append("seat" if y < -0.02 and abs(x) < 0.09 else "hips")
        else:
            out.append("back thigh" if y < 0 else "front thigh")
    return np.array(out)


SK = {n: load(n) for n in NAMES_S}
for s in SK.values():
    s["zone"] = zones(s["P"])
hipy = float((G @ pl.skel.bind["Hip_L"][:3, 3])[1])
seat = (~pl.arm) & (pl.BV[:, 2] > 0.86) & (pl.BV[:, 2] < 1.08) & (pl.BV[:, 1] < hipy) & (np.abs(pl.BV[:, 0]) < 0.18)
near_f = pl.BF[~pl.arm[pl.BF].any(1) & (pl.BV[pl.BF][:, :, 2].max(1) < 1.30)]
cams = {"40 down": Vector((0, -math.cos(math.radians(40)), math.sin(math.radians(40)))), "level": Vector((0, -1, 0))}
print(f"OUT {len(near_f)} body triangles (no arms, below z 1.30); seat {int(seat.sum())} points; hip joints at y {hipy:.3f}")


def measure(deltas, s):
    Bp = pl.skin(pl.BPg, pl.BW, deltas) @ G.T
    Sp = pl.skin(s["P"] @ G, s["W"], deltas) @ G.T
    TB = BVHTree.FromPolygons([tuple(v) for v in Bp], [tuple(f) for f in near_f])
    res = {"in": 0.0, "in_n": 0, "hand": 0.0, **{"zone " + z: 0.0 for z in ZONES}}
    for k, p in enumerate(Sp):
        loc, nrm, _, dist = TB.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(nrm) < 0:
            res["in"] = max(res["in"], dist)
            res["in_n"] += dist > 0.003
            res["zone " + s["zone"][k]] = max(res["zone " + s["zone"][k]], dist)
    TS = BVHTree.FromPolygons([tuple(v) for v in Sp], s["F"])
    root = G @ (deltas["Root_M"] @ pl.skel.bind["Root_M"])[:3, 3]
    for i in np.flatnonzero(pl.hand):
        p = Bp[i]
        u = np.r_[p[:2] - root[:2], 0]
        u /= max(np.linalg.norm(u), 1e-6)
        hit = TS.ray_cast(Vector(p), Vector(u), 1.0)
        if hit[0] is not None and Sp[:, 2].min() < p[2] < Sp[:, 2].max():
            res["hand"] = max(res["hand"], hit[3])
    sv = np.flatnonzero(seat)
    for name, d in cams.items():
        res["seat " + name] = sum(TS.ray_cast(Vector(Bp[i]), d, 2.0)[0] is None for i in sv) / len(sv)
    return res


report = {}
rest = {n: measure({b: np.eye(4) for b in pl.NAMES}, s) for n, s in SK.items()}
for n, r in rest.items():
    report[f"rest | {n}"] = r
    print(f"OUT rest {n:16s}: {r['in_n']} points inside, worst {r['in'] * 1000:.1f} mm; seat bare level "
          f"{r['seat level'] * 100:.0f}%, 40 down {r['seat 40 down'] * 100:.0f}%")
for rig_name, loop in LOOPS:
    path = next((p for d in ("reference/game/anims", "reference/game/anims-bulk/dae")
                 for p in [ROOT / d / f"{rig_name}_Rig_DFLT_{loop}.dae"] if p.is_file()), None)
    an = ap.Animation(path)
    times = np.arange(0, an.length + 1e-9, 1 / 30)
    if len(times) > 90:
        times = np.linspace(0, an.length, 90)
    deltas = [ap.world_deltas(pl.skel, an, t) for t in times]
    for n, s in SK.items():
        rs = [measure(d, s) for d in deltas]
        r = {"frames": len(rs), "inside_mm": max(x["in"] for x in rs) * 1000,
             "inside_frames": sum(x["in_n"] > 0 for x in rs), "inside_points_worst": max(x["in_n"] for x in rs),
             "hand_mm": max(x["hand"] for x in rs) * 1000,
             "seat40_max": max(x["seat 40 down"] for x in rs) * 100, "seat_level_max": max(x["seat level"] for x in rs) * 100,
             "seat40_mean": float(np.mean([x["seat 40 down"] for x in rs])) * 100,
             "seat_level_mean": float(np.mean([x["seat level"] for x in rs])) * 100,
             **{"zone " + z: max(x["zone " + z] for x in rs) * 1000 for z in ZONES}}
        report[f"{rig_name} {loop} | {n}"] = r
        print(f"OUT {rig_name} {loop[:22]:22s} {n:16s}: through in {r['inside_frames']:2d}/{r['frames']} frames, worst "
              f"{r['inside_mm']:4.0f} mm; hands {r['hand_mm']:3.0f}; seat bare level {r['seat_level_mean']:3.0f}% "
              f"(max {r['seat_level_max']:3.0f}), 40 down {r['seat40_mean']:3.0f}%; zones mm: "
              + ", ".join(f"{z} {r['zone ' + z]:.0f}" for z in ZONES), flush=True)
OUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
print("OUT wrote", OUT)
