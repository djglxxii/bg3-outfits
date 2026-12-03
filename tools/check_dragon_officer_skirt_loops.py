"""The Dragon Officer tunic against the legs in the game's loops: how much of the bare thigh, and of the body still drawn,
comes through the tunic, frame by frame, against rest. Never saves.

On Body Type 1 the skirt (skinned, not simulated) passed in game at 1.0.0.4: "The clipping issue is largely resolved and
I'm satisfied" (sneak walk and run had shown the thighs through it). A new body is judged against those numbers, the same
script on each workbench (references/other-bodies.md: measure against the source body, not against zero).

  blender.cmd --background reference/game/workbench/dragon-officer[-fs].blend --python-exit-code 1
      --python tools/check_dragon_officer_skirt_loops.py -- [body=HUM_FS] [loops=walk,run,...] [step=0.1] [json=<path>]

Per loop: frames with any new crossing, the worst frame's face pairs (thigh piece x dress, body x dress), and where.
Loops: the body's own where it has them (idle, walk, run, sprint), Body Type 1's otherwise, on its own skeleton.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sk  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
BODY = opts.get("body", "HUM_F")
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
TAGS = opts.get("loops", "walk,run,sprint,sneak,sneak_walk,jump,landing,pick_up,corpse,sit_ground").split(",")
HIDDEN = (185, 150, 36, 15)          # Thighs (the tunic), feet, shins, knees (the boots)
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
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
    return P, T, W


dress, thigh, B = load(bpy.data.objects["DO_Dress"]), load(bpy.data.objects["DO_Thigh_Skin"]), load(body)
CODE = ml.body_region_codes(body, 185)
hid = np.any([np.abs(CODE - c) <= 2 for c in HIDDEN], axis=0)
BT = B[1][~hid[B[1]].all(1)]
# the skirt's faces only: below the belt (the dress's skirt and its cord), so the doublet's own armhole doesn't count
DT = dress[1][(dress[0][dress[1]][:, :, 2].max(1) < 1.05 * (1.12 if BODY == "HUM_FS" else 1.0))]
skel = anim_poses.Skeleton(BODY)
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def anim_file(tag):
    for b in dict.fromkeys((BODY, "HUM_F")):
        f = (ROOT / f"reference/game/anims/{b}_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS else
             cc.BULK / f"{b}_Rig_DFLT_{cc.ANIMS[tag]}.dae")
        if f.exists():
            return f, b
    raise FileNotFoundError(tag)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def crossings(X):
    Vd, Vt, Vb = (sk.deform(m[0], m[2], X) for m in (dress, thigh, B))
    td = tree(Vd, DT)
    a = td.overlap(tree(Vt, thigh[1]))
    b = td.overlap(tree(Vb, BT))
    return set(a), set(b), Vd


X0 = np.array([np.eye(4)] * len(BONES))
rest_a, rest_b, _ = crossings(X0)
report = {"body": BODY, "rest": [len(rest_a), len(rest_b)], "loops": {}}
print(f"OUT {BODY} rest: thigh piece x skirt {len(rest_a)}, body x skirt {len(rest_b)}")
for tag in TAGS:
    f, src = anim_file(tag)
    an = anim_poses.Animation(f)
    frames, worst = 0, (0, 0, 0.0, None)
    tot = 0
    for t in np.arange(0, an.length, float(opts.get("step", 0.1))):
        X = sk.game_mats(anim_poses.world_deltas(skel, an, float(t)), BONES)
        a, b, Vd = crossings(X)
        a -= rest_a
        b -= rest_b
        n = len(a) + len(b)
        tot += 1
        if n:
            frames += 1
            if n > worst[0] + worst[1]:
                C = Vd[DT[[i for i, _ in a | b]]].mean(1).mean(0)
                worst = (len(a), len(b), float(t), [round(float(c), 2) for c in C])
    report["loops"][tag] = dict(anim=src, frames=tot, frames_with=frames, worst_thigh=worst[0], worst_body=worst[1],
                                worst_t=worst[2], worst_at=worst[3])
    print(f"OUT {tag:11s} ({src}) {frames}/{tot} frames; worst t={worst[2]:.2f}: thigh piece {worst[0]}, body {worst[1]} at {worst[3]}")
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
