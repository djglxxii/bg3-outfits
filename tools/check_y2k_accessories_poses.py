"""Pose tests for the skinned sunglasses and waist chain (stage 4, plan section 28). Never saves.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      [--python tools/skin_y2k_accessories.py] --python tools/check_y2k_accessories_poses.py
      -- json=<path> [poses=rest,run-0.20,...] [loops=idle,walk,run,sprint] [step=0.1] [synthetic=0] [chain=Y2K_WaistChain] [sides=12]

Deformed in numpy (the game's linear blend skinning). Per pose, for the chain:
- gap: the rope's inner edge over the skin, mm (its centre's distance to the nearest torso skin, along the skin's normal,
  less its radius): least, median, largest, and how many of its rings have their centre under the skin;
- kink: how fast the line turns, degrees a mm over windows of 8 mm, largest and 99% (rest's is the baseline), and the bump:
  how far the line departs from its own average over 30 mm, mm;
- stretch: segment lengths against rest, least and largest (skinlib.edge_stretch on the centre line);
- crossings with the jeans and the tee, with the arms and hands, and with itself (rest's taken off).
For the glasses: rigid by construction; the check is that every vertex carries Head_M 1.0 (but one of the lenses', hidden in the
wire, 0.992: tools/skin_y2k_accessories.py); stray is how far that takes any vertex from where the head alone would (mm).
Poses: rest, check_garment's eight, skinlib's body poses, the sit-like ones, then the game's loops of every set that wears the body every `step` seconds.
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
SIDES = int(opts.get("sides", 12))
RADIUS = float(opts.get("radius", 1.6))
rig = bpy.data.objects["Armature"]
BODY = opts.get("body", "HUM_F")                   # another body: its refitted workbench (tools/refit_y2k.py)
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
HS = max((body.matrix_world @ v.co).z for v in body.data.vertices) / 1.573   # heights below are Body Type 1's, scaled to the body
chain = bpy.data.objects[opts.get("chain", "Y2K_WaistChain")]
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


C, B = load(chain), load(body)
NOTTORSO = [IX[b] for b in BONES if any(k in b for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup", "Knee", "Ankle", "Toes", "Head", "Neck"))]
inner = (B["W"][:, NOTTORSO].sum(1)[B["T"]].mean(1) < .3) & (B["C"][:, 2] > 1.0 * HS) & (B["C"][:, 2] < 1.45 * HS)
BT = B["T"][inner]
ARMS = [IX[b] for b in BONES if any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Cup"))]
AT = B["T"][B["W"][:, ARMS].sum(1)[B["T"]].mean(1) > .5]
GLASSES = {n: load(bpy.data.objects[n]) for n in ("Y2K_GlassesFrame", "Y2K_GlassesLenses") if n in bpy.data.objects}
HEAD_ONLY = np.zeros((max((len(g["P"]) for g in GLASSES.values()), default=0), len(BONES)))
HEAD_ONLY[:, IX["Head_M"]] = 1
GARMENTS = {}
for coll in ("Y2K_JeansItem", "Y2K_TeeItem"):
    ob = [load(o) for o in bpy.data.collections[coll].objects if o.type == "MESH"]
    GARMENTS[coll] = ob

POSES = {"rest": []}
if opts.get("synthetic", "1") == "1":
    POSES.update(sl.standard_poses(rig))
    POSES.update(sl.body_poses(rig))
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


def line_stats(L):
    """The closed line's turning over 8 mm windows (degrees a mm), and its departure from its own average over 30 mm (mm)."""
    n = len(L)
    seg = np.linalg.norm(np.roll(L, -1, 0) - L, axis=1)
    k = max(1, int(round(.004 / seg.mean())))
    a, b = L - np.roll(L, k, 0), np.roll(L, -k, 0) - L
    u = a / np.linalg.norm(a, axis=1, keepdims=True)
    v = b / np.linalg.norm(b, axis=1, keepdims=True)
    turn = np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1))) / (2 * k * seg.mean() * 1000)
    m = max(1, int(round(.015 / seg.mean())))
    w = np.hanning(2 * m + 3)[1:-1]
    ext = np.concatenate([L[-m:], L, L[:m]])
    avg = np.stack([np.convolve(ext[:, j], w / w.sum(), "valid") for j in range(3)], 1)
    return turn, np.linalg.norm(L - avg, axis=1) * 1000, np.abs(turn - np.median(turn))


cset = [frozenset(x) for x in C["place"][C["T"]].tolist()]
ix = np.arange(len(C["P"]) // SIDES)
SEG = np.c_[np.roll(ix, -1), ix]                     # the centre line's segments, ring i + 1 to ring i
rest_self = set()
results = {}
for name, v in POSES.items():
    X = mats(v)
    Vc = sl.deform(C["P"], C["W"], X)
    Vb = sl.deform(B["P"], B["W"], X)
    ring = Vc.reshape(-1, SIDES, 3).mean(1)
    tb = tree(Vb, BT)
    gap, buried, where = [], 0, []
    for p in ring:
        q, n, i, d = tb.find_nearest(Vector(p))
        s = (Vector(p) - q).dot(n) * 1000
        g = (d * 1000 if s >= 0 else -d * 1000) - RADIUS
        gap.append(g)
        buried += s < 0
    gap = np.array(gap)
    res = {"gap_mm": [round(float(gap.min()), 1), round(float(np.median(gap)), 1), round(float(gap.max()), 1)], "buried": int(buried),
           "worst_at": ring[gap.argmin()].round(3).tolist()}
    turn, bump, _ = line_stats(ring)
    res["kink_deg_mm"] = [round(float(np.percentile(turn, 50)), 2), round(float(np.percentile(turn, 99)), 2), round(float(turn.max()), 2)]
    res["bump_mm"] = [round(float(np.percentile(bump, 99)), 3), round(float(bump.max()), 3)]
    if name == "rest":
        ring0 = ring
    sr = sl.edge_stretch(ring0, ring, SEG, min_len=None, digits=3)
    res["stretch"] = [sr["min"], sr["max"]]
    t = tree(Vc, C["T"])
    f = {(i, j) for i, j in t.overlap(t) if i < j and not (cset[i] & cset[j])}
    if name == "rest":
        rest_self = f
        res["rest_self"] = len(f)
    elif f - rest_self:
        res["self"] = len(f - rest_self)
    for coll, obs in GARMENTS.items():
        n = sum(len(t.overlap(tree(sl.deform(o["P"], o["W"], X), o["T"]))) for o in obs)
        if n:
            res[coll] = n
    n = len(t.overlap(tree(Vb, AT)))
    if n:
        res["arms"] = n
    for n, g in GLASSES.items():                     # how far any vertex strays from a glass that follows the head alone
        away = np.linalg.norm(sl.deform(g["P"], g["W"], X) - sl.deform(g["P"], HEAD_ONLY[: len(g["P"])], X), axis=1).max() * 1000
        res[n + "_stray_mm"] = round(float(away), 2)
    results[name] = res
    print("OUT", name, json.dumps(res))
for n in GLASSES:
    w = max(results, key=lambda k: results[k][n + "_stray_mm"])
    print("OUT", n, "strays from the head at most", results[w][n + "_stray_mm"], "mm, in", w)
gl = {}
for n in ("Y2K_GlassesFrame", "Y2K_GlassesLenses"):
    o = bpy.data.objects.get(n)
    if o is not None and o.vertex_groups:
        h = o.vertex_groups["Head_M"].index
        gl[n] = round(min(sum(g.weight for g in v.groups if g.group == h) for v in o.data.vertices), 4)
print("OUT glasses, least Head_M weight", gl)
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
