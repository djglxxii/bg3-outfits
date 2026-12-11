"""Gladiatrix Outfit: the Costume's pieces so far (GX_Mini, GX_DrapesNS) posed in the synthetic poses and the game's own
loops, elf and human (adapted from tools/check_kunoichi_poses.py). Never saves.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/check_gladiatrix_poses.py -- [json=<path>] [loops=walk,run,...] [step=0.1] [synthetic=0|1] [rig=ELF_F]

Counts, per pose against rest, the new crossing triangle pairs within each piece, between the pieces, and each piece
against the body (and against the arm), with how far the skin stands out past the piece (mm), located by rest centroid.
"""
import json
import sys
import time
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
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
JSON = Path(opts.get("json", ROOT / "projects/gladiatrix-costume/review/poses-drapes-ns2.json"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
TAGS = opts.get("loops", "idle,walk,run,sprint,sneak,sneak_walk,sneak_end,jump,landing,fall,pick_up,assist,corpse,inspect,"
                         "praying,sit_ground,flowers").split(",")
STEP = float(opts.get("step", .1))
# Every animation set that wears the mesh, by default: the human's and the elf's own idle, walk, run and sprint (Body
# Type 1 elves move apart from humans; the Kunoichi skirt clipped at the thigh in game on an elf only, 2026-12-05).
# rig=HUM_F or rig=ELF_F narrows it for a quick look; the gate is the default. Other loops are HUM_F's.
RIGS = opts["rig"].split(",") if "rig" in opts else list(anim_poses.motion_sets("HUM_F"))
PIECES = opts.get("pieces", "GX_Mini,GX_DrapesNS").split(",")   # pieces=GX_DrapesNS_Larian: the baseline
SKIN_PIECES = set()
HIDDEN = ()
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def out(*a):
    print("OUT", *a, flush=True)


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
    return dict(P=P, T=T, W=W)


M = {n: load(bpy.data.objects[n]) for n in PIECES}
for n, m in M.items():                               # faces sharing a rest position are neighbours, not crossings
    key = {}
    vid = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in m["P"]])
    m["key"] = vid[m["T"]]
B = load(body)
CODE = ml.body_region_codes(body, 150)
hid = np.zeros(len(B["P"]), bool)
B["T"] = B["T"][~hid[B["T"]].all(1)]
ARMW = B["W"][:, [IX[b] for b in BONES if b.startswith(("Shoulder", "Elbow", "Wrist")) or "Finger" in b]].sum(1)
arm_tri = ARMW[B["T"]].max(1) > .5                 # the arm and hand, apart from the torso and legs: the arm hangs against the side
BODY = {"body": B["T"][~arm_tri], "arm": B["T"][arm_tri]}
lo = {n: m["P"].min(0) - .05 for n, m in M.items()}
hi = {n: m["P"].max(0) + .05 for n, m in M.items()}
PAIRS = [(a, b) for i, a in enumerate(PIECES) for b in PIECES[i + 1:]
         if (lo[a] < hi[b]).all() and (lo[b] < hi[a]).all()]
out(f"{len(PIECES)} pieces, {len(PAIRS)} pairs within 5 cm, body {len(B['T'])} visible triangles")


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def measure(X):
    V = {n: sl.deform(m["P"], m["W"], X) for n, m in M.items()}
    Vb = sl.deform(B["P"], B["W"], X)
    trees = {n: tree(V[n], M[n]["T"]) for n in M}
    tb = {k: tree(Vb, T) for k, T in BODY.items()}
    res = {}
    for n in PIECES:
        k = M[n]["key"]
        s = {(p, q) for p, q in trees[n].overlap(trees[n]) if p < q and not (set(k[p]) & set(k[q]))}
        res[f"{n} self"] = s
        if n not in SKIN_PIECES:
            for b, t in tb.items():
                res[f"{n} x {b}"] = set(trees[n].overlap(t))
    for a, b in PAIRS:
        res[f"{a} x {b}"] = set(trees[a].overlap(trees[b]))
    return res, V, Vb, trees


def depth(n, part, pairs, V, Vb, trees):
    """How far the body's vertices in the crossing triangles stand out past the piece's nearest face (mm)."""
    vs = np.unique(BODY[part][[q for _, q in pairs]].ravel())
    best = 0.0
    for v in vs:
        q, nrm, _, d = trees[n].find_nearest(Vector(Vb[v]), .03)
        if q is not None:
            best = max(best, (Vector(Vb[v]) - q).dot(nrm) * 1000)
    return round(best, 1)


def place(name, pairs):
    a = name.split(" ")[0]
    if a == "bare":
        T = BARE_LEG if "legs" in name else BODY["arm"]
        return [round(float(c), 3) for c in np.median(B["P"][T[[p for p, _ in pairs]]].mean(1), axis=0)]
    tri = M[a]["T"][[p for p, _ in pairs]]
    return [round(float(c), 3) for c in np.median(M[a]["P"][tri].mean(1), axis=0)]


X0 = np.array([np.eye(4)] * len(BONES))
REST, *_ = measure(X0)
out("rest:", {k: len(v) for k, v in REST.items() if v})
result = dict(rest={k: len(v) for k, v in REST.items() if v}, poses={})
worst = {}


def record(pose, X):
    res, V, Vb, trees = measure(X)
    row = {}
    for k, s in res.items():
        new = s - REST[k]
        if not new:
            continue
        e = dict(n=len(new), at=place(k, new))
        if k.endswith(("x body", "x arm")) and not k.startswith("bare"):
            e["mm"] = depth(k.split(" ")[0], k.split(" ")[-1], new, V, Vb, trees)
        row[k] = e
        w = worst.get(k)
        if w is None or len(new) > w["n"]:
            worst[k] = dict(n=len(new), pose=pose, at=e["at"], **({"mm": e["mm"]} if "mm" in e else {}))
        if "mm" in e and e["mm"] > worst[k].get("mm_max", 0):
            worst[k]["mm_max"], worst[k]["mm_pose"] = e["mm"], pose
    result["poses"][pose] = row
    return row


t0 = time.time()
if opts.get("synthetic", "1") == "1":
    poses = {}
    poses.update(sl.standard_poses(rig))
    poses.update(sl.body_poses(rig))
    poses.update(sl.foot_poses(rig))
    poses.update(sl.upper_poses(rig))
    for name, moves in poses.items():
        row = record(name, sl.bone_mats(rig, moves, BONES))
        out(f"{name:22s}", {k: (v["n"], v.get("mm")) for k, v in row.items()} or "no change")
    out(f"synthetic poses: {time.time() - t0:.0f} s")
skel = anim_poses.Skeleton("HUM_F")
RUNS = [(label, f) for label, _, _, f in anim_poses.loop_files("HUM_F", [t for t in TAGS if t in LOOPS], RIGS)]
RUNS += [(tag, cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[tag]}.dae") for tag in TAGS if tag not in LOOPS]
result["rigs"] = RIGS
for tag, f in RUNS:
    if not f.exists():
        out(f"{tag}: no animation at {f}")
        continue
    an = anim_poses.Animation(f)
    tot = {}
    n = 0
    for t in np.arange(0, an.length, STEP):
        row = record(f"{tag}@{t:.1f}", sl.game_mats(anim_poses.world_deltas(skel, an, float(t)), BONES))
        n += 1
        for k, v in row.items():
            a = tot.setdefault(k, [0, 0, 0.0])
            a[0] += 1
            a[1] = max(a[1], v["n"])
            a[2] = max(a[2], v.get("mm", 0))
    out(f"{tag:12s} {n} frames:", {k: (f"{a[0]}fr", a[1], a[2] or None) for k, a in sorted(tot.items())} or "no change")
out(f"all: {time.time() - t0:.0f} s")
result["worst"] = worst
for k, w in sorted(worst.items()):
    out(f"WORST {k:38s} {w}")
JSON.parent.mkdir(parents=True, exist_ok=True)
JSON.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
out("wrote", JSON)
