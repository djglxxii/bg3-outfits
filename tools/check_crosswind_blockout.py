"""Crosswind block-out in the game's loops (reference-pack step 6). Run after the create script, same session.
Never saves. After tools/check_santa_enchantress_blockout.py.

  tools/bin/blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_blockout.py --python tools/check_crosswind_blockout.py -- [step=0.0667]

Throwaway weights [mine]: pouches, belt and jacket take the nearest trunk skin's weights, smoothed (sigma 40 mm); the
thigh straps the nearest skin's (legs included), smoothed 30 mm. Loops: anim_poses.loop_files("HUM_F") (human and
elf idle, walk, run, sprint; a missing loop is an error). Per frame: each hand's least distance to the pouches and how
deep it goes inside one; each hand's least distance to the jacket shell; each strap's length belt to belt against
its rest length (a fixed-length strap that must stretch shows where the U pulls); how far the thigh skin stands out
past the strap. Writes projects/crosswind/review/blockout-loops.json.
"""
import json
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
OUTJ = ROOT / "projects/crosswind/review/blockout-loops.json"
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
LEGSRC = sl.SkinSource(body, keep=lambda tri, c: not IS_ARM[list(tri.vertices)].any() and c.z < 1.20, weights=bw, verts=bv)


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


def load(name, src, sigma):
    ob = bpy.data.objects[name]
    P = np.array([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])
    W = sl.spatial_smooth([Vector(p) for p in P], [sl.finish(src.weights_at(Vector(p))) for p in P], sigma)
    return P, tris(ob), mat(W)


POU, POU_T, POU_W = load("CW_Pouches", TRUNK, 0.04)
JAC, JAC_T, JAC_W = load("CW_Jacket", TRUNK, 0.04)
STR, STR_T, STR_W = load("CW_ThighStraps", LEGSRC, 0.03)
NS = len(STR) // 2                                         # two straps, each a ribbon of pairs along its path
SIDES = {"left": np.arange(0, NS), "right": np.arange(NS, 2 * NS)}


def strap_len(V, idx):
    mid = (V[idx[0::2]] + V[idx[1::2]]) / 2
    return float(np.linalg.norm(np.diff(mid, axis=0), axis=1).sum())


REST = {s: strap_len(STR, i) for s, i in SIDES.items()}
BP = np.array([tuple(p) for p in bv])
BWM = mat(bw)


def wsum(keys, side):
    cols = [IX[b] for b in BONES if (b.endswith("_" + side) or f"_{side}_" in b) and any(k in b for k in keys)]
    return BWM[:, cols].sum(1)


HAND = {s: np.flatnonzero(wsum(("Wrist", "Finger"), s) > 0.5) for s in "LR"}
LEGW = {s: wsum(("Hip", "Knee"), s) for s in "LR"}
THIGH = {s: np.flatnonzero((LEGW[s] > 0.5) & (BP[:, 2] > 0.86) & (BP[:, 2] < 1.08)) for s in "LR"}
out(f"hand verts {len(HAND['L'])}/{len(HAND['R'])}, rest strap lengths "
    + ", ".join(f"{s} {v * MM:.0f} mm" for s, v in REST.items()))


def tree(P_, T_):
    return BVHTree.FromPolygons([tuple(p) for p in P_], [tuple(t) for t in T_], all_triangles=True)


# the ribbon's face normals may point either way: at rest the skin lies under the strap, so set the sign from that
_ts0 = tree(STR, STR_T)
_offs = [(Vector(p) - q[0]).dot(q[1]) for s in "LR" for p in BP[THIGH[s]]
         for q in [_ts0.find_nearest(Vector(p), 0.05)] if q[0] is not None and q[3] < 0.03]
SGN = -1.0 if (np.median(_offs) if _offs else -1) > 0 else 1.0
out(f"strap normal sign {SGN:+.0f} from {len(_offs)} thigh points at rest")


skel = ap.Skeleton("HUM_F")
res = {"weights": "pouches, jacket: nearest trunk skin, sigma 40 mm; straps: nearest skin with legs, 30 mm [mine]",
       "rest_strap_mm": {s: round(v * MM, 1) for s, v in REST.items()}, "loops": {}}
for label, tag, rigname, path in ap.loop_files("HUM_F"):
    an = ap.Animation(path)
    L = dict(frames=0, hand_pouch_min_mm={}, hand_in_pouch_mm=0.0, hand_in_pouch_frames=0, hand_jacket_min_mm={},
             strap_stretch_pct={"left": [0.0, 0.0], "right": [0.0, 0.0]}, thigh_out_mm=0.0, thigh_out_frames=0,
             worst={})
    for t in np.arange(0, an.length, STEP):
        X = sl.game_mats(ap.world_deltas(skel, an, float(t)), BONES)
        Vb = sl.deform(BP, BWM, X)
        Vp = sl.deform(POU, POU_W, X)
        Vj = sl.deform(JAC, JAC_W, X)
        Vs = sl.deform(STR, STR_W, X)
        tp, tj, ts = tree(Vp, POU_T), tree(Vj, JAC_T), tree(Vs, STR_T)
        L["frames"] += 1
        inside_f = False
        for s in "LR":
            dp, dj, pen = 9.0, 9.0, 0.0
            for p in Vb[HAND[s]]:
                q = tp.find_nearest(Vector(p), 0.5)
                if q[0] is not None:
                    dp = min(dp, q[3])
                    if (Vector(p) - q[0]).dot(q[1]) < 0 and q[3] < 0.04:     # behind a face of the closed box
                        pen = max(pen, q[3])
                qj = tj.find_nearest(Vector(p), 0.5)
                if qj[0] is not None:
                    dj = min(dj, qj[3])
            L["hand_pouch_min_mm"][s] = round(min(L["hand_pouch_min_mm"].get(s, 9e3), dp * MM), 1)
            L["hand_jacket_min_mm"][s] = round(min(L["hand_jacket_min_mm"].get(s, 9e3), dj * MM), 1)
            if pen > 0.001:
                inside_f = True
                if pen * MM > L["hand_in_pouch_mm"]:
                    L["hand_in_pouch_mm"] = round(pen * MM, 1)
                    L["worst"]["hand_in_pouch"] = f"{label}@{t:.2f}s {s} hand"
        L["hand_in_pouch_frames"] += inside_f
        for side, idx in SIDES.items():
            pct = (strap_len(Vs, idx) / REST[side] - 1) * 100
            lo, hi = L["strap_stretch_pct"][side]
            L["strap_stretch_pct"][side] = [round(min(lo, pct), 1), round(max(hi, pct), 1)]
        best = 0.0
        for s in "LR":
            for p in Vb[THIGH[s]]:
                q = ts.find_nearest(Vector(p), 0.05)
                if q[0] is not None and q[3] < 0.03:
                    off = SGN * (Vector(p) - q[0]).dot(q[1])
                    if off > 0:
                        best = max(best, off)
        if best > 0.001:
            L["thigh_out_frames"] += 1
        if best * MM > L["thigh_out_mm"]:
            L["thigh_out_mm"] = round(best * MM, 1)
            L["worst"]["thigh_through_strap"] = f"{label}@{t:.2f}s"
    res["loops"][label] = L
    out(label, json.dumps(L, default=lambda o: o.item()))
OUTJ.parent.mkdir(parents=True, exist_ok=True)
OUTJ.write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
out("wrote", OUTJ)
