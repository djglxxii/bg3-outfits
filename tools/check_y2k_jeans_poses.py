"""Pose tests for the skinned Y2K jeans-and-sneakers item (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      [--python tools/skin_y2k_jeans.py] --python tools/check_y2k_jeans_poses.py
      -- json=<path> [poses=rest,run-0.20,...] [loops=idle,walk,run,sprint] [step=0.1] [synthetic=0]

Everything is deformed in numpy (skinlib.deform: the game's linear blend skinning), because the item has about 200,000
triangles. Per pose:
- fold: the shell's crossings with itself within one leg (or the hips), by rest place (front/back, height), with rest's
  taken off; legs: crossings of the left leg's cloth with the right's, and how far they overlap as they pass (mm);
- pieces: crossings between pieces with their depth (mm) and place; self: the other pieces' own;
- body: crossings with the skin that shows (the body without the item's masked regions), split into hands and arms, torso
  and shins; hands: how many of a hand's vertices are inside the cloth and how deep;
- stretch: the shell's edge lengths against rest, 99th percentile and largest (skinlib.edge_stretch).
Poses: rest, check_garment's eight, skinlib's foot poses and the leg poses of body_poses, then the game's loops of every set that wears the body
every `step` seconds (tools/anim_poses.py), named <loop>-<t>.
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
import anim_poses  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
PIECES = [o.name for c in ("Y2K_JeansItem", "Y2K_Sneakers") for o in bpy.data.collections[c].objects]
SHELL = "Y2K_Jeans"
HIDDEN_REGIONS = opts.get("hidden", "thighs,knees,feet").split(",")
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
# body hide regions by COLOR_0 green (docs/outfit-art-workflow.md): feet 150.5, shins 36, knees 15, thighs 185
GREEN = dict(feet=150.5, shins=36.0, knees=15.0, thighs=184.5)
rig = bpy.data.objects["Armature"]
BODY = opts.get("body", "HUM_F")                   # another body: its refitted workbench (tools/refit_y2k.py)
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
HS = max((body.matrix_world @ v.co).z for v in body.data.vertices) / 1.573   # heights below are Body Type 1's, scaled to the body
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}


def load(o):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    return dict(P=P, T=T, W=W, place=place, C=P[T].mean(1))


M = {n: load(bpy.data.objects[n]) for n in PIECES}
B = load(body)
col = body.data.color_attributes["Color"]
green = np.zeros((len(B["T"]), 3))
for k, t in enumerate(body.data.loop_triangles):
    green[k] = [col.data[li].color[1] * 255 for li in t.loops]
if "greens" in opts:
    print("OUT greens", sorted({round(float(g)) for g in green.ravel()}))
shown = np.ones(len(B["T"]), bool)
for r in HIDDEN_REGIONS:
    shown &= ~(np.abs(green - GREEN[r]) < 2.5).all(1)
ARMB = [IX[b] for b in BONES if any(k in b for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Scapula", "Cup"))]
HANDB = {s: [IX[b] for b in BONES if b.endswith("_" + s) and any(k in b for k in ("Wrist", "Finger", "Thumb"))] for s in "LR"}
armw = B["W"][:, ARMB].sum(1)
hand = {s: np.flatnonzero(B["W"][:, HANDB[s]].sum(1) > 0.6) for s in "LR"}
part_of = np.where(armw[B["T"]].mean(1) > 0.5, "arms", np.where(B["C"][:, 2] > 0.6 * HS, "torso", "shins"))
BT = B["T"][shown]
BPART = part_of[shown]
B["C"] = B["C"][shown]

POSES = {}
ns_up, ns_fw, ns_lat = sl.check_garment()["_axes"](rig)
if opts.get("synthetic", "1") == "1":
    POSES["rest"] = []
    POSES.update(sl.standard_poses(rig))
    POSES.update(sl.foot_poses(rig))
    POSES.update({k: v for k, v in sl.body_poses(rig).items() if k.startswith(("crouch", "kneel", "leg-", "spine-"))})
else:
    POSES["rest"] = []
skel = anim_poses.Skeleton(BODY)
# every animation set that wears the body's mesh (anim_poses.loop_files: on Body Type 1 the elf's loops as well as the
# human's, 2026-12-15); a pose is <loop>-<t> for the body's own rig and <rig>:<loop>-<t> for another
for label, tag, _rig, path in anim_poses.loop_files(BODY, [t for t in opts.get("loops", "idle,walk,run,sprint").split(",") if t]):
    an = anim_poses.Animation(path)
    step = float(opts.get("step", 0.1)) * (5 if tag == "idle" else 1)
    for t in np.arange(0, an.length, step):
        POSES[f"{label}-{t:.2f}"] = (an, float(t))
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
for o in bpy.data.objects:                              # bone_mats updates the scene once per move
    for m in o.modifiers:
        m.show_viewport = False


def mats(v):
    return sl.game_mats(anim_poses.world_deltas(skel, *v), BONES) if isinstance(v, tuple) else sl.bone_mats(rig, v, BONES)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def deepest(P, T, tris, other):
    worst = 0.0
    for i in {int(i) for t in tris for i in T[t]}:
        q, n, _, _ = other.find_nearest(Vector(P[i]), 0.02)
        if q is not None:
            worst = max(worst, -(Vector(P[i]) - q).dot(n))
    return round(worst * 1000, 1)


def where(C, ids, top=3):
    cells = {}
    for i in ids:
        c = C[i]
        k = ("L" if c[0] > 0.02 else "R" if c[0] < -0.02 else "mid", "front" if c[1] > -0.02 else "back", round(float(c[2]) * 20) / 20)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a} {b} {z:.2f}: {n}" for (a, b, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


s0 = M[SHELL]
E = np.array([e.vertices[:] for e in bpy.data.objects[SHELL].data.edges])
rest_self = set()
results = {}
for name, v in POSES.items():
    X = mats(v)
    V = {n: sl.deform(m["P"], m["W"], X) for n, m in M.items()}
    BVp = sl.deform(B["P"], B["W"], X)
    T = {n: tree(V[n], M[n]["T"]) for n in PIECES}
    res = {"fold": {}, "legs": {}, "self": {}, "pieces": {}, "body": {}, "hands": {}}
    # the shell against itself
    pl, C = s0["place"][s0["T"]], s0["C"]
    sets = [frozenset(x) for x in pl.tolist()]
    fold, legs = [], []
    for i, j in T[SHELL].overlap(T[SHELL]):
        if i < j and not (sets[i] & sets[j]):
            if C[i][0] * C[j][0] < 0 and min(abs(C[i][0]), abs(C[j][0])) > 0.004 and max(C[i][2], C[j][2]) < 0.90 * HS:
                legs.append((i, j))
            elif (i, j) not in rest_self:
                fold.append((i, j))
    if name == "rest":
        rest_self = set(fold)
        res["rest_self"] = len(fold)
    elif fold:
        res["fold"] = dict(pairs=len(fold), mm=deepest(V[SHELL], s0["T"], [i for i, _ in fold], T[SHELL]), at=where(C, [i for i, _ in fold]))
    # how far the legs overlap: in 1 cm cells of (y, z)
    L, R = (V[SHELL][(s0["P"][:, 0] * sg > 0.004) & (s0["P"][:, 2] < 0.80 * HS)] for sg in (1, -1))
    grid = {}
    for p in L:
        k = (int(p[1] * 100), int(p[2] * 100))
        grid[k] = min(grid.get(k, 9.0), p[0])
    over = 0.0
    for p in R:
        k = (int(p[1] * 100), int(p[2] * 100))
        if k in grid:
            over = max(over, p[0] - grid[k])
    res["legs"] = dict(pairs=len(legs), overlap_mm=round(over * 1000, 1))
    names = PIECES
    for a, n in enumerate(names):
        if n != SHELL:
            st = [frozenset(x) for x in M[n]["place"][M[n]["T"]].tolist()]
            sp = [(i, j) for i, j in T[n].overlap(T[n]) if i < j and not (st[i] & st[j])]
            cross = [(i, j) for i, j in sp if M[n]["C"][i][0] * M[n]["C"][j][0] < 0]
            sp = [q for q in sp if q not in set(cross)]
            if sp:
                res["self"][n[4:]] = dict(pairs=len(sp), at=where(M[n]["C"], [i for i, _ in sp]))
            if cross:
                res["legs"][n[4:]] = len(cross)
        for m in names[a + 1:]:
            pr = T[n].overlap(T[m])
            lr = [(i, j) for i, j in pr if M[n]["C"][i][0] * M[m]["C"][j][0] < 0 and abs(M[n]["C"][i][0]) > 0.02 and M[n]["C"][i][2] < 0.9 * HS]
            if lr:
                res["legs"][f"{n[4:]} x {m[4:]}"] = len(lr)
                lrs = set(lr)
                pr = [q for q in pr if q not in lrs]
            if pr:
                d = max(deepest(V[n], M[n]["T"], [i for i, _ in pr], T[m]), deepest(V[m], M[m]["T"], [j for _, j in pr], T[n]))
                res["pieces"][f"{n[4:]} x {m[4:]}"] = dict(pairs=len(pr), mm=d, at=where(M[n]["C"], [i for i, _ in pr]))
    tb = tree(BVp, BT)
    for n in names:
        pr = T[n].overlap(tb)
        for part in ("arms", "torso", "shins"):
            q = [(i, j) for i, j in pr if BPART[j] == part]
            if q:
                res["body"][f"{n[4:]} x {part}"] = dict(pairs=len(q), mm=deepest(BVp, BT, [j for _, j in q], T[n]), at=where(M[n]["C"], [i for i, _ in q]))
    # hands against the jeans' shell, pockets and flaps
    cloth = [n for n in (SHELL, "Y2K_CargoPockets", "Y2K_CargoFlaps", "Y2K_BackPockets") if n in M]
    VV, TT, CC, off = [], [], [], 0
    for n in cloth:
        VV.append(V[n])
        TT.append(M[n]["T"] + off)
        CC.append(M[n]["C"])
        off += len(V[n])
    VV, TT, CC = np.concatenate(VV), np.concatenate(TT), np.concatenate(CC)
    for s, sg in (("L", 1), ("R", -1)):
        tr = tree(VV, TT[CC[:, 0] * sg > 0])
        ins = [int(i) for i in hand[s] if tr.ray_cast(Vector(BVp[i]), Vector((sg, 0, 0)), 0.4)[0] is not None]
        if ins:
            res["hands"][s] = dict(verts=len(ins), of=len(hand[s]), mm=round(max(tr.find_nearest(Vector(BVp[i]))[3] for i in ins) * 1000, 1),
                                   z=[round(float(min(BVp[i][2] for i in ins)), 2), round(float(max(BVp[i][2] for i in ins)), 2)])
    sr = sl.edge_stretch(s0["P"], V[SHELL], E)
    res["stretch"] = dict(p01=sr["p1"], p99=sr["p99"], max=sr["max"])
    results[name] = res
    print("OUT", name, json.dumps({k: x for k, x in res.items() if x}))
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
