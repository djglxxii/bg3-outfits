"""Pose tests for the skinned Sock Hop scarf, part of the dress (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      [--python tools/skin_sock_hop_scarf.py] --python tools/check_sock_hop_scarf_poses.py
      -- [json=<path>] [poses=rest,neck-down-25,...] [loops=idle,walk,...] [step=0.1] [synthetic=0]

Deformed in numpy (the game's linear blend skinning), on the exporter's triangles, as tools/check_sock_hop_dress_poses.py
does. Per pose, each against rest:
- self: a scarf piece's new crossings with itself;
- between: new crossings between two scarf pieces, and between a scarf piece and the dress under it (SH_Top, SH_Collar,
  SH_CollarFur), with how far the dress stands out through the scarf piece (mm, along its normal);
- body: the drawn body (not the forearms and hands) through a scarf piece, mm out. For the band and knot, closed round the
  neck, an upper bound: skin beside them counts too. The pick-up's 14-18 mm at the band's side is that (2026-11-27: the
  render shows nothing through it; the bare body pokes 10-14 mm out of head B's neck there in the same poses);
- head: head B (its neck, jaw and chin) through a scarf piece, mm out: the chin coming down onto the knot. For the band
  and knot, closed round the neck, an upper bound (skin beside their inside counts too);
- head_body: the baseline, the bare body through head B's neck in the same pose (mm out of the head): where the two
  meshes part on their own, a scarf on either cannot do better;
- arms: crossings with the forearms and hands (the pose's doing, not the weights');
- stretch: per scarf piece, edge lengths against rest (p1, p99, max), and where the 20 longest are.
Loops are the game's HUM_F idle, walk, run and sprint, and tools/cloth_cover.py's animations (sneak, jump, praying...):
long ones are sampled at most 40 times.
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
import cloth_cover as cc_  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
JSON = Path(opts.get("json", ROOT / "projects/sock-hop-dress/review/stage4-scarf-poses.json"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
SCARF = ["SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds"]
UNDER = ["SH_Top", "SH_Collar", "SH_CollarFur"]
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
item = {o.name for o in bpy.data.collections["SH_DressItem"].objects}
assert set(SCARF + UNDER) <= item, f"not in SH_DressItem: {set(SCARF + UNDER) - item}"


def load(o, head=False):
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
    if head:                                                    # the face's own bones (jaw, gullet...) hang under Head_M
        W[:, IX["Head_M"]] += np.maximum(0, 1 - W.sum(1))
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    return dict(P=P, T=T, W=W, place=place, C=P[T].mean(1), sets=[frozenset(s) for s in place[T].tolist()])


M = {n: load(bpy.data.objects[n]) for n in SCARF + UNDER}
for n in SCARF:
    assert bpy.data.objects[n].vertex_groups, f"{n} has no weights: run tools/skin_sock_hop_scarf.py first"
B = load(body)
FORE = [IX[b] for b in BONES if any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Cup"))]
fore = B["W"][:, FORE].sum(1)[B["T"]].mean(1) > 0.5
near_neck = B["C"][:, 2] > 1.30                                # the body near the scarf; the rest cannot reach it
BT, AT = B["T"][~fore & near_neck], B["T"][fore]
BC = B["P"][BT].mean(1)
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
ho = next(o for o in bpy.data.objects if o not in old and o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
H = load(ho, head=True)
k = H["C"][:, 2] < 1.68                                        # the neck, jaw and chin
H["T"], H["C"] = H["T"][k], H["C"][k]

POSES = {"rest": []}
if opts.get("synthetic", "1") == "1":
    POSES.update(sl.standard_poses(rig))
    POSES.update(sl.body_poses(rig))
    POSES.update(sl.upper_poses(rig))
skel = anim_poses.Skeleton("HUM_F")
step = float(opts.get("step", 0.1))
for tag in opts.get("loops", "idle,walk,run,sprint,sneak,jump,landing,pick_up,praying,sit_ground,corpse").split(","):
    if not tag:
        continue
    an = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS
                              else cc_.BULK / f"HUM_F_Rig_DFLT_{cc_.ANIMS[tag]}.dae")
    for t in np.arange(0, an.length, max(step, an.length / 40)):
        POSES[f"{tag}-{t:.2f}"] = (an, float(t))
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def mats(v):
    return sl.game_mats(anim_poses.world_deltas(skel, *v), BONES) if isinstance(v, tuple) else sl.bone_mats(rig, v, BONES)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def where(C, ids, top=3):
    cells = {}
    for i in ids:
        c = C[i]
        k = ("L" if c[0] > 0.005 else "R" if c[0] < -0.005 else "mid", round(abs(float(c[0])) * 100) / 100,
             round(float(c[1]) * 100) / 100, round(float(c[2]) * 100) / 100)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a} x{x:.2f} y{y:.2f} z{z:.2f}: {n}" for (a, x, y, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


def out_of(points, t, reach=0.02):
    """How far points stand out of a piece (mm): along the nearest face's normal."""
    worst = 0.0
    for p in points:
        q, n, _, d = t.find_nearest(Vector(p), reach)
        if q is not None:
            s = (Vector(p) - q).dot(n)
            if s > worst and s > 0.7 * d:
                worst = s
    return round(worst * 1000, 1)


def edges(n):
    o = bpy.data.objects[n]
    E = np.array([e.vertices[:] for e in o.data.edges])
    L = np.linalg.norm(M[n]["P"][E[:, 0]] - M[n]["P"][E[:, 1]], axis=1)
    return E[L > 0.0003], L[L > 0.0003]


EDGES = {n: edges(n) for n in SCARF}
rest, results = {}, {}
worst = {}


def note(kind, key, value):
    """The worst pose per check, for the summary."""
    w = worst.setdefault(kind, {}).setdefault(key, [0, None])
    if value > w[0]:
        w[0], w[1] = value, name


for name, v in POSES.items():
    X = mats(v)
    Vp = {n: sl.deform(M[n]["P"], M[n]["W"], X) for n in SCARF + UNDER}
    Vb = sl.deform(B["P"], B["W"], X)
    Vh = sl.deform(H["P"], H["W"], X)
    tr = {n: tree(Vp[n], M[n]["T"]) for n in SCARF + UNDER}
    res = {}
    for n in SCARF:                                           # self
        s = M[n]["sets"]
        f = {(i, j) for i, j in tr[n].overlap(tr[n]) if i < j and not (s[i] & s[j])}
        if name == "rest":
            rest[("self", n)] = f
            if f:
                res.setdefault("rest_self", {})[n] = len(f)
        else:
            f -= rest[("self", n)]
            if f:
                res.setdefault("self", {})[n] = dict(pairs=len(f), at=where(M[n]["C"], [i for i, _ in f], 2))
                note("self", n, len(f))
    pairs = [(a, b) for i, a in enumerate(SCARF) for b in SCARF[i + 1:]] + [(a, b) for a in SCARF for b in UNDER]
    for na, nb in pairs:                                      # between
        f = set(tr[na].overlap(tr[nb]))
        key = ("between", na, nb)
        if name == "rest":
            rest[key] = f
            if f:
                res.setdefault("rest_between", {})[f"{na}/{nb}"] = len(f)
        else:
            f -= rest[key]
            if f:
                ids = sorted({j for _, j in f})
                mm = out_of([Vp[nb][q] for j in ids for q in M[nb]["T"][j]], tr[na])
                res.setdefault("between", {})[f"{na}/{nb}"] = dict(pairs=len(f), mm=mm, at=where(M[na]["C"], [i for i, _ in f], 2))
                note("between_mm", f"{na}/{nb}", mm)
    for label, Vs, Ts, Cs in (("body", Vb, BT, BC), ("head", Vh, H["T"], H["C"])):
        ts = tree(Vs, Ts)
        for n in SCARF:
            f = set(tr[n].overlap(ts))
            key = (label, n)
            if name == "rest":
                rest[key] = f
                if f:
                    res.setdefault("rest_" + label, {})[n] = len(f)
            else:
                f -= rest[key]
                if f:
                    ids = sorted({j for _, j in f})
                    pts = [Vs[q] for j in ids for q in Ts[j]] + [Vs[Ts[j]].mean(0) for j in ids]
                    mm = out_of(pts, tr[n])
                    res.setdefault(label, {})[n] = dict(pairs=len(f), mm=mm, at=where(Cs, ids, 2))
                    note(label + "_mm", n, mm)
    tb, th = tree(Vb, BT), tree(Vh, H["T"])                   # the baseline: the bare body through head B's neck
    f = set(th.overlap(tb))
    if name == "rest":
        rest["head_body"] = f
    else:
        f -= rest["head_body"]
        if f:
            ids = sorted({j for _, j in f})
            mm = out_of([Vb[q] for j in ids for q in BT[j]] + [Vb[BT[j]].mean(0) for j in ids], th)
            res["head_body"] = dict(pairs=len(f), mm=mm, at=where(BC, ids, 2))
            note("head_body_mm", "body through head", mm)
    ta = tree(Vb, AT)
    arms = {n: len(tr[n].overlap(ta)) for n in SCARF}
    arms = {n: c for n, c in arms.items() if c}
    if arms:
        res["arms"] = arms
        for n, c in arms.items():
            note("arms", n, c)
    st, sat = {}, {}
    for n in SCARF:
        E, L0 = EDGES[n]
        r = np.linalg.norm(Vp[n][E[:, 0]] - Vp[n][E[:, 1]], axis=1) / L0
        st[n] = [round(float(np.percentile(r, 1)), 2), round(float(np.percentile(r, 99)), 2), round(float(r.max()), 2)]
        note("stretch_max", n, float(r.max()))
        note("squash_min_inv", n, float(1 / max(r.min(), 1e-6)))
        if r.max() > 1.3 or r.min() < 0.75:
            kk = np.argsort(-np.abs(np.log(r)))[:20]
            P0 = M[n]["P"]
            sat[n] = where((P0[E[kk, 0]] + P0[E[kk, 1]]) / 2, range(len(kk)), 2)
    res["stretch_p1_p99_max"] = st
    if sat:
        res["stretch_at"] = sat
    results[name] = res
    print("OUT", name, json.dumps({k: v for k, v in res.items() if k != "stretch_p1_p99_max"}))

summary = {kind: {k: [round(v, 2), p] for k, (v, p) in d.items()} for kind, d in worst.items()}
counts = {}
for name, res in results.items():
    for kind in ("self", "between", "body", "head", "arms", "head_body"):
        if kind in res:
            counts[kind] = counts.get(kind, 0) + 1
print("OUT poses", len(POSES), "with new crossings by kind:", counts)
print("OUT worst per check (value, pose):", json.dumps(summary))
JSON.write_text(json.dumps(dict(summary=summary, poses_with=counts, n_poses=len(POSES), results=results), indent=1) + "\n",
                encoding="utf-8")
