"""Santa's Enchantress block-out in the game's loops (reference-pack step 6). Run after the create script, same session.
Never saves.

  tools/bin/blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_blockout.py --python tools/check_santa_enchantress_blockout.py -- [step=0.0667]

Throwaway weights: the skirt, its fur and the belt take the nearest trunk skin's weights, smoothed (sigma 40 mm) [mine].
The slit's bow and bell are a 45 mm ball on the skirt at the slit top, her right [pieces.json: bow 80 mm, bell 32 mm].
Loops: anim_poses.loop_files("HUM_F") (human and elf idle, walk, run, sprint; a missing loop is an error). Per frame:
each hand's least distance to the skirt (and how deep it goes behind the skirt's surface) and to the bow ball; how far
the thigh skin near the hem stands out past the skirt. Writes projects/santa-enchantress/review/blockout-loops.json.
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
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
STEP = float(opts.get("step", 1 / 15))
OUTJ = ROOT / "projects/santa-enchantress/review/blockout-loops.json"
MM = 1000.0
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}


def out(*a):
    print("OUT", *a, flush=True)


bw = sl.vertex_weights(body)
bv = sl.world_verts(body)
ARM_KEYS = ("Shoulder", "Elbow", "Wrist", "Finger", "Clavicle")
IS_ARM = np.array([sum(w for g, w in d.items() if any(k in g for k in ARM_KEYS)) > 0.5 for d in bw])
TRUNK = sl.SkinSource(body, keep=lambda tri, c: not IS_ARM[list(tri.vertices)].any() and c.z < 1.50, weights=bw, verts=bv)


def mat(W):
    M = np.zeros((len(W), len(BONES)))
    for i, d in enumerate(W):
        for g, w in d.items():
            if g in IX:
                M[i, IX[g]] = w
    return M / np.maximum(M.sum(1, keepdims=True), 1e-9)


def tris(ob):
    me = ob.data
    me.calc_loop_triangles()
    return np.array([t.vertices[:] for t in me.loop_triangles])


# the skirt, fur and belt as one surface
parts = [bpy.data.objects[n] for n in ("SE_Skirt", "SE_SkirtFur", "SE_Belt")]
P, T, n0 = [], [], 0
for ob in parts:
    p = np.array([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])
    P.append(p)
    T.append(tris(ob) + n0)
    n0 += len(p)
SP, ST = np.vstack(P), np.vstack(T)
SW = sl.spatial_smooth([Vector(p) for p in SP], [sl.finish(TRUNK.weights_at(Vector(p))) for p in SP], 0.04)
SWM = mat(SW)

# the bow-and-bell ball at the slit top, her right (-x), on the skirt's surface
th = math.radians(300.0)
d = Vector((math.sin(th), math.cos(th), 0))
cy = float(SP[:, 1].mean())
hit = BVHTree.FromPolygons([tuple(p) for p in SP], [tuple(t) for t in ST], all_triangles=True).ray_cast(
    Vector((0, cy, 1.02)) + d * 0.4, -d, 0.4)
BOW_C = np.array(hit[0]) + np.array(d) * 0.025
BOW_R = 0.0225
BOW_W = mat([sl.finish(TRUNK.weights_at(Vector(BOW_C)))])

BP = np.array([tuple(p) for p in bv])
BT = tris(body)
BWM = mat(bw)


def wsum(keys, side):
    cols = [IX[b] for b in BONES if (b.endswith("_" + side) or f"_{side}_" in b) and any(k in b for k in keys)]
    return BWM[:, cols].sum(1)


HAND = {s: np.flatnonzero(wsum(("Wrist", "Finger"), s) > 0.5) for s in "LR"}
LEGW = wsum(("Hip", "Knee"), "L") + wsum(("Hip", "Knee"), "R")
THIGH = np.flatnonzero((LEGW > 0.5) & (BP[:, 2] > 0.875) & (BP[:, 2] < 0.98))   # from 1 cm above the hem
TRUNK_T = BT[~IS_ARM[BT].any(1)]
HEM_F = np.flatnonzero(SP[ST].mean(1)[:, 2] < 0.94)
out(f"hand verts {len(HAND['L'])}/{len(HAND['R'])}, thigh verts {len(THIGH)}, skirt verts {len(SP)}, bow at "
    f"{np.round(BOW_C, 3).tolist()}")


def tree(P_, T_):
    return BVHTree.FromPolygons([tuple(p) for p in P_], [tuple(t) for t in T_], all_triangles=True)


def outward(tr, p, centre):
    """(distance to the nearest face, signed offset along its normal, + away from the body's middle)."""
    q, n, i, dd = tr.find_nearest(Vector(p), 0.3)
    if q is None:
        return None
    radial = Vector((p[0] - centre[0], p[1] - centre[1], 0))
    sgn = 1.0 if n.dot(radial) >= 0 else -1.0
    return dd, (Vector(p) - q).dot(n) * sgn, i


skel = ap.Skeleton("HUM_F")
res = {"weights": "skirt, fur, belt: nearest trunk skin, sigma 40 mm [mine]", "bow_ball_mm": 45, "loops": {}}
for label, tag, rigname, path in ap.loop_files("HUM_F"):
    an = ap.Animation(path)
    L = dict(frames=0, hand_skirt_min_mm={}, hand_in_skirt_mm=0.0, hand_in_frames=0, hand_bow_min_mm=9e3,
             bow_touch_frames=0, thigh_out_mm=0.0, thigh_out_frames=0, worst={})
    for t in np.arange(0, an.length, STEP):
        X = sl.game_mats(ap.world_deltas(skel, an, float(t)), BONES)
        Vb = sl.deform(BP, BWM, X)
        Vs = sl.deform(SP, SWM, X)
        bow = sl.deform(BOW_C[None], BOW_W, X)[0]
        ts = tree(Vs, ST)
        tb = tree(Vb, TRUNK_T)
        centre = Vs.mean(0)
        L["frames"] += 1
        inside_f, bow_f = False, False
        for s in "LR":
            dmin, pen, dbody = 9.0, 0.0, 9.0
            for p in Vb[HAND[s]]:
                qb = tb.find_nearest(Vector(p), 0.3)
                if qb[0] is not None:
                    dbody = min(dbody, qb[3])
                a = outward(ts, p, centre)
                if a:
                    dmin = min(dmin, a[0])
                    if a[1] < 0 and a[0] < 0.03:
                        pen = max(pen, -a[1])
                db = np.linalg.norm(p - bow) - BOW_R
                if db < L["hand_bow_min_mm"] / MM:
                    L["hand_bow_min_mm"] = round(db * MM, 1)
                    L["worst"]["bow"] = f"{label}@{t:.2f}s {s} hand"
                bow_f |= db < 0
            L.setdefault("hand_body_min_mm", {})[s] = round(min(L.get("hand_body_min_mm", {}).get(s, 9e3), dbody * MM), 1)
            if pen > 0.001:
                L.setdefault("hand_in_skirt_by", {})[s] = round(max(L.get("hand_in_skirt_by", {}).get(s, 0.0), pen * MM), 1)
            L["hand_skirt_min_mm"][s] = round(min(L["hand_skirt_min_mm"].get(s, 9e3), dmin * MM), 1)
            if pen > 0.001:
                inside_f = True
                if pen * MM > L["hand_in_skirt_mm"]:
                    L["hand_in_skirt_mm"] = round(pen * MM, 1)
                    L["worst"]["hand_in_skirt"] = f"{label}@{t:.2f}s {s} hand"
        L["hand_in_frames"] += inside_f
        L["bow_touch_frames"] += bow_f
        th_ = tree(Vs, ST[HEM_F])
        best = 0.0
        for p in Vb[THIGH]:
            a = outward(th_, p, centre)
            if a and a[1] > 0 and a[0] < 0.05:
                best = max(best, a[1])
        if best > 0.001:
            L["thigh_out_frames"] += 1
        if best * MM > L["thigh_out_mm"]:
            L["thigh_out_mm"] = round(best * MM, 1)
            L["worst"]["thigh"] = f"{label}@{t:.2f}s"
    res["loops"][label] = L
    out(label, json.dumps(L, default=lambda o: o.item()))
OUTJ.parent.mkdir(parents=True, exist_ok=True)
OUTJ.write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
out("wrote", OUTJ)
