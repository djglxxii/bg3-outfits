"""Pose tests for the skinned Mosh Pit Wraps and Glove item (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      [--python tools/skin_mosh_pit_wraps.py] --python tools/check_mosh_pit_wraps_poses.py
      -- json=<path> [loops=idle,walk,...] [step=0.1] [synthetic=1]

tools/check_mosh_pit_boots_poses.py is the model. Deformed in numpy (the game's linear blend skinning) on the exporter's
triangles. The item masks nothing: the whole body stays drawn. Per pose, against rest:
- pieces: new crossings within a piece or between two of the item's pieces (the bracer over the wrap's end, the buckle
  on the strap, the ring on the bracer), at the first piece's crossing triangles' rest places;
- top: new crossings with the Crop Top and Cutoffs item's pieces (the hands by the hips, the tapes under the hem);
- body: new crossings of each piece with the body, at the body triangles' rest places; and the baseline from the same
  pose: the arms' own new crossings with the body (an elbow's crook folding, a hand into a thigh), per side;
- glove: the skin under the glove's shell (her right hand and forearm, clear of the lip) out past it: per skin vertex
  the signed distance to the nearest glove face along that face's normal (+ outside), the largest, and how many are
  over 0.5 mm, with the worst one's rest place and bone;
- stretch: each piece's edges against rest (skinlib.edge_stretch, edges over 1.5 mm): p99 and the largest, and where.
Poses: rest; check_garment's eight; skinlib's body, upper-body, wrist and hand poses (a half and a full fist); then
the HUM_F loops every `step` seconds (tools/anim_poses.py), named <loop>-<t>.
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
import anim_poses  # noqa: E402
import cloth_cover as cc  # noqa: E402
import skinlib as sk  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01",
             sprint="LOCO_Sprint_F_Combat_01")
DEFAULT_LOOPS = ("idle,walk,run,sprint,sneak,sneak_walk,jump,landing,fall,pick_up,assist,corpse,inspect,praying,"
                 "sit_ground,flowers")
PIECES = ["MP_ThighTapes", "MP_CrossWrap", "MP_ArmStrap", "MP_ArmBuckle", "MP_ArmWrap", "MP_Bracer", "MP_BracerRing",
          "MP_Glove"]
GLOVE_SKIN_TOP = 0.1547 - 0.006 - 0.005         # t from the wrist joint: the glove's edge, less its facing and 5 mm
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}


def load(o, need=True):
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
    if np.any(W.sum(1) < 0.5):
        if need:
            raise RuntimeError(f"{o.name}: {int((W.sum(1) < 0.5).sum())} vertices without weights "
                               "(run skin_mosh_pit_wraps.py first)")
        return None
    W /= W.sum(1, keepdims=True)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    C = P[T].mean(1)
    E = np.array(sorted({tuple(sorted(e)) for t in T.tolist() for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}))
    return dict(P=P, T=T, W=W, C=C, E=E, sets=[frozenset(s) for s in place[T].tolist()], place=place)


M = {n: load(bpy.data.objects[n]) for n in PIECES}
TOP = {}
for o in bpy.data.collections["MP_Top"].all_objects:
    if o.type == "MESH" and o.name.startswith("MP_"):
        d = load(o, need=False)
        if d is None:
            print("OUT warning: no weights on", o.name, "- left out")
        else:
            TOP[o.name] = d
B = load(body)
REST_BC = B["P"][B["T"]].mean(1)
ARM_T = {s: np.flatnonzero(REST_BC[:, 0] * g > 0.25) for s, g in (("L", 1), ("R", -1))}
W_R = np.array(rig.matrix_world @ rig.data.bones["Wrist_R"].head_local)
E_R = np.array(rig.matrix_world @ rig.data.bones["Elbow_R"].head_local)
A_R = (E_R - W_R) / np.linalg.norm(E_R - W_R)
UNDER = np.flatnonzero((B["P"][:, 0] < -0.25) & ((B["P"] - W_R) @ A_R < GLOVE_SKIN_TOP))
DOM = np.array([BONES[k] for k in B["W"].argmax(1)])
print(f"OUT body {len(B['T'])} triangles; arms L {len(ARM_T['L'])} R {len(ARM_T['R'])}; skin under the glove "
      f"{len(UNDER)} vertices; top item pieces {sorted(TOP)}")

POSES = {"rest": None}
if opts.get("synthetic", "1") == "1":
    POSES.update(sk.standard_poses(rig))
    POSES.update(sk.body_poses(rig))
    POSES.update(sk.upper_poses(rig))
    POSES.update(sk.wrist_poses(rig))
    POSES.update(sk.hand_poses(rig))
skel = anim_poses.Skeleton("HUM_F")
for tag in opts.get("loops", DEFAULT_LOOPS).split(","):
    if not tag:
        continue
    an = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS else
                              cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[tag]}.dae")
    step = float(opts.get("step", 0.1)) * (5 if tag == "idle" else 1)
    for t in np.arange(0, an.length, step):
        POSES[f"{tag}-{t:.2f}"] = (an, float(t))
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def mats(v):
    if v is None:
        return np.array([np.eye(4)] * len(BONES))
    return sk.game_mats(anim_poses.world_deltas(skel, *v), BONES) if isinstance(v, tuple) else sk.bone_mats(rig, v, BONES)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def where(C, ids, top=3):
    cells = {}
    for i in ids:
        c = C[i]
        k = ("L" if c[0] > 0 else "R", round(abs(float(c[0])) * 50) / 50, round(float(c[1]) * 50) / 50,
             round(float(c[2]) * 50) / 50)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a} x{x:.2f} y{y:.2f} z{z:.2f}: {n}" for (a, x, y, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


def apart(TA, TB, pairs):
    pa, pb = B["place"][TA], B["place"][TB]
    return {(i, j) for i, j in pairs if not set(pa[i]) & set(pb[j])}


rest, results = {}, {}
for name, v in POSES.items():
    X = mats(v)
    Vp = {n: sk.deform(M[n]["P"], M[n]["W"], X) for n in PIECES}
    Vt = {n: sk.deform(d["P"], d["W"], X) for n, d in TOP.items()}
    Vb = sk.deform(B["P"], B["W"], X)
    tr = {n: tree(Vp[n], M[n]["T"]) for n in PIECES}
    res = {}
    for a in range(len(PIECES)):
        for b in range(a, len(PIECES)):
            na, nb = PIECES[a], PIECES[b]
            f = tr[na].overlap(tr[nb])
            if a == b:
                s = M[na]["sets"]
                f = [(i, j) for i, j in f if i < j and not (s[i] & s[j])]
            f = set(f)
            key = (na, nb)
            if name == "rest":
                rest[key] = f
                if f:
                    res.setdefault("rest", {})[f"{na}/{nb}"] = len(f)
                continue
            f -= rest[key]
            if f:
                res.setdefault("pieces", {})[f"{na}/{nb}"] = dict(pairs=len(f), at=where(M[na]["C"], [i for i, _ in f], 2))
    for nt, d in TOP.items():
        tt = tree(Vt[nt], d["T"])
        for n in PIECES:
            f = set(tr[n].overlap(tt))
            key = ("top", n, nt)
            if name == "rest":
                rest[key] = f
                if f:
                    res.setdefault("rest", {})[f"{n}/{nt}"] = len(f)
                continue
            f -= rest[key]
            if f:
                res.setdefault("top", {})[f"{n}/{nt}"] = dict(pairs=len(f), at=where(M[n]["C"], [i for i, _ in f], 2))
    tb = tree(Vb, B["T"])
    for n in PIECES:
        f = set(tr[n].overlap(tb))
        if name == "rest":
            rest[("body", n)] = f
            if f:
                res.setdefault("rest", {})[f"{n}/body"] = len(f)
        else:
            f -= rest[("body", n)]
            if f:
                res.setdefault("body", {})[n] = dict(pairs=len(f), at=where(REST_BC, sorted({j for _, j in f}), 2))
    for s, ids in ARM_T.items():
        ab = apart(B["T"][ids], B["T"], tree(Vb, B["T"][ids]).overlap(tb))
        ab = {(int(ids[i]), j) for i, j in ab if int(ids[i]) != j}
        if name == "rest":
            rest[("arm", s)] = ab
        else:
            ab -= rest[("arm", s)]
            if ab:
                res.setdefault("arm_into_body", {})[s] = len(ab)
    gt = tr["MP_Glove"]
    out = []
    for i in UNDER:
        loc, nrm, k, dist = gt.find_nearest(Vector(Vb[i]))
        out.append((Vector(Vb[i]) - loc).dot(nrm))
    out = np.array(out)
    k = int(np.argmax(out))
    res["glove"] = dict(out_max_mm=round(float(out[k]) * 1000, 2), over_half_mm=int((out > 0.0005).sum()),
                        worst=dict(bone=str(DOM[UNDER[k]]), rest=[round(float(x), 3) for x in B["P"][UNDER[k]]]))
    st = {}
    for n in PIECES:
        e = sk.edge_stretch(M[n]["P"], Vp[n], M[n]["E"], over=1.25, under=0.75, worst=1)
        st[n] = dict(p1=e["p1"], p99=e["p99"], min=e["min"], max=e["max"])
        if "worst" in e:
            st[n]["worst_at"] = [round(float(x), 3) for x in e["worst"][0]]
    res["stretch"] = st
    results[name] = res
    if name == "rest" or any(k in res for k in ("pieces", "top", "body")) or res["glove"]["over_half_mm"]:
        print("OUT", name, {k: res[k] for k in ("rest", "pieces", "top", "body", "arm_into_body") if k in res},
              "glove", res["glove"])

summary = {k: sorted(n for n, r in results.items() if k in r and n != "rest")
           for k in ("pieces", "top", "body", "arm_into_body")}
summary["glove_out"] = sorted(n for n, r in results.items() if r["glove"]["over_half_mm"])
worst_glove = max(((r["glove"]["out_max_mm"], n) for n, r in results.items() if n != "rest"), default=None)
worst_stretch = {p: max(((r["stretch"][p]["max"], n) for n, r in results.items() if n != "rest"), default=None)
                 for p in PIECES}
least_stretch = {p: min(((r["stretch"][p]["min"], n) for n, r in results.items() if n != "rest"), default=None)
                 for p in PIECES}
by_piece = {}
for n, r in results.items():
    for kind in ("pieces", "top", "body"):
        for key in r.get(kind, {}):
            by_piece.setdefault(f"{kind}: {key}", []).append(n)
print("OUT summary", {k: len(v) for k, v in summary.items()}, "of", len(POSES) - 1, "poses")
for k, v in sorted(by_piece.items()):
    print(f"OUT   {k}: {len(v)} poses, e.g. {v[:8]}")
print("OUT glove: skin out past it at most", worst_glove, "mm; poses with skin over 0.5 mm out:", len(summary["glove_out"]))
print("OUT stretch max", worst_stretch)
print("OUT stretch min", least_stretch)
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(dict(summary=summary, worst_glove=worst_glove, worst_stretch=worst_stretch,
                                                  least_stretch=least_stretch, by_piece=by_piece, poses=results),
                                             indent=1) + "\n", encoding="utf-8")
    print("OUT wrote", opts["json"])
