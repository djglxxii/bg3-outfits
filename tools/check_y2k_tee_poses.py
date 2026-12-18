"""Pose tests for the skinned Y2K tee (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      [--python tools/skin_y2k_tee.py] --python tools/check_y2k_tee_poses.py
      -- json=<path> [poses=rest,run-0.20,...] [loops=idle,walk,run,sprint] [step=0.1] [synthetic=0] [head=0]
         [tee=Y2K_Tee attr=Y2K_Region]   (another close top built the same way: the Pop Princess crop tee is
                                           tee=PP_Top attr=PP_Region; sleeves are regions 62 and 65 in both)

Deformed in numpy (the game's linear blend skinning). Per pose:
- fold: the tee's crossings with itself, rest's taken off, and where;
- skin: crossings of the tee with the body under it (torso, neck and upper arms), sorted by which part meets which cloth:
  pairs, how deep the skin stands out of that cloth (mm, at the body's vertices and face centres) and where. "torso" (her
  torso through the panels) and "sleeve" (her arm through the sleeve) are faults; "arm" (her arm into the panel it hangs
  against) and "side" (her side into the sleeve) are the pose pressing one on the other, like body_self;
  neck: the same for head B's neck;
- arms: crossings with the forearms and hands reaching into the tee (the pose's doing, not the weights');
- body_self: the body's own new crossings above z 1.2, the baseline for the armpits;
- stretch: edge lengths against rest (skinlib.edge_stretch).
Poses: rest, check_garment's eight, skinlib's body poses, the arms raised forward and sideways, the neck turned, then the
game's HUM_F loops every `step` seconds.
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
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
rig = bpy.data.objects["Armature"]
BODY = opts.get("body", "HUM_F")                   # another body: its refitted workbench (tools/refit_y2k.py)
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
HS = max((body.matrix_world @ v.co).z for v in body.data.vertices) / 1.573   # heights below are Body Type 1's, scaled to the body
tee = bpy.data.objects[opts.get("tee", "Y2K_Tee")]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
HEAD = ROOT / ("reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf" if BODY == "HUM_F" else
               f"reference/game/workbench/build-y2k-accessories/heads-fs/{BODY}_NKD_Head_B_Remap.gltf")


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
    W[W.sum(1) < 0.5, IX["Head_M"]] = 1                     # head B's face bones are not in the body's rig
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    return dict(P=P, T=T, W=W, place=place, C=P[T].mean(1))


M, B = load(tee), load(body)
H = None
if opts.get("head", "1") == "1":
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEAD))
    ho = next(o for o in bpy.data.objects if o not in old and o.name.startswith(f"{BODY}_NKD_Head_B") and "LOD" not in o.name)
    H = load(ho)
    k = H["C"][:, 2] < 1.60 * HS
    H["T"], H["C"] = H["T"][k], H["C"][k]
FORE = [IX[b] for b in BONES if any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Cup"))]
fore = B["W"][:, FORE].sum(1)[B["T"]].mean(1) > 0.5
near_ = (B["C"][:, 2] > 1.20 * HS) & ~fore
BT, BC = B["T"][near_], B["C"][near_]
UPARM = [IX[b] for b in BONES if b.startswith("Shoulder_")]
bt_arm = B["W"][:, UPARM].sum(1)[BT].mean(1) > 0.5              # her upper arm, not her torso
AT = B["T"][fore]

POSES = {"rest": []}
if opts.get("synthetic", "1") == "1":
    POSES.update(sl.standard_poses(rig))
    POSES.update({k: v for k, v in sl.body_poses(rig).items() if k.startswith(("arms", "spine", "crouch"))})
    POSES.update(sl.upper_poses(rig))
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
        k = ("L" if c[0] > 0.02 else "R" if c[0] < -0.02 else "mid", round(abs(float(c[0])) * 50) / 50, round(float(c[1]) * 50) / 50, round(float(c[2]) * 50) / 50)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a} x{x:.2f} y{y:.2f} z{z:.2f}: {n}" for (a, x, y, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


def out_of(points, t, reach=0.02):
    """How far points stand out of the cloth (mm): along the nearest cloth face's normal."""
    worst, at = 0.0, None
    for i, p in points:
        q, n, _, d = t.find_nearest(Vector(p), reach)
        if q is not None:
            s = (Vector(p) - q).dot(n)
            if s > worst and s > 0.7 * d:
                worst, at = s, i
    return round(worst * 1000, 1), at


sets = [frozenset(x) for x in M["place"][M["T"]].tolist()]
bsets = [frozenset(x) for x in B["place"][BT].tolist()]
E = np.array([e.vertices[:] for e in tee.data.edges])
reg = np.zeros(len(tee.data.polygons), int)
tee.data.attributes[opts.get("attr", "Y2K_Region")].data.foreach_get("value", reg)
of_poly = np.array([t.polygon_index for t in tee.data.loop_triangles])
t_sleeve = np.isin(reg[of_poly], (62, 65))
rest_self, rest_body = set(), set()
results = {}
for name, v in POSES.items():
    X = mats(v)
    Vt = sl.deform(M["P"], M["W"], X)
    Vb = sl.deform(B["P"], B["W"], X)
    t = tree(Vt, M["T"])
    res = {}
    f = [(i, j) for i, j in t.overlap(t) if i < j and not (sets[i] & sets[j]) and (i, j) not in rest_self]
    if name == "rest":
        rest_self = set(f)
        res["rest_self"] = len(f)
    elif f:
        res["fold"] = dict(pairs=len(f), at=where(M["C"], [i for i, _ in f]))
    tb = tree(Vb, BT)
    pr = t.overlap(tb)
    if pr:
        res["skin"] = {}
        for kind, arm_, slv in (("torso", False, False), ("sleeve", True, True), ("arm", True, False), ("side", False, True)):
            q = [(i, j) for i, j in pr if bt_arm[j] == arm_ and t_sleeve[i] == slv]
            if not q:
                continue
            ids = sorted({j for _, j in q})
            ts = tree(Vt, M["T"][t_sleeve == slv])
            pts = [(j, Vb[k]) for j in ids for k in BT[j]] + [(j, Vb[BT[j]].mean(0)) for j in ids]
            d, at = out_of(pts, ts)
            res["skin"][kind] = dict(pairs=len(q), mm=d, at=where(BC, [j for _, j in q]), worst=None if at is None else BC[at].round(3).tolist())
    if H is not None:
        Vh = sl.deform(H["P"], H["W"], X)
        ph = t.overlap(tree(Vh, H["T"]))
        if ph:
            res["neck"] = dict(pairs=len(ph), mm=out_of([(j, Vh[k]) for j in {j for _, j in ph} for k in H["T"][j]], t)[0], at=where(H["C"], [j for _, j in ph]))
    pa = t.overlap(tree(Vb, AT))
    if pa:
        res["arms"] = len(pa)
    bs = [(i, j) for i, j in tb.overlap(tb) if i < j and not (bsets[i] & bsets[j])]
    if name == "rest":
        rest_body = set(bs)
    bs = [q for q in bs if q not in rest_body]
    if bs:
        res["body_self"] = dict(pairs=len(bs), at=where(BC, [i for i, _ in bs], 2))
    sr = sl.edge_stretch(M["P"], Vt, E)
    res["stretch"] = dict(p01=sr["p1"], p99=sr["p99"], min=sr["min"], max=sr["max"])
    results[name] = res
    print("OUT", name, json.dumps(res))
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
