"""Kunoichi skirt: the held and graded part of the back (the proxy's KN_ClothFree under 1, behind the hips) against the
body in the game's loops, after tools/skin_kunoichi.py has set the weights and the paint in the same session. The drive
pulls that part toward this skinned shape, so where the body comes through it, the cloth is pushed through too. Never
saves. Made for the seat test of 2026-12-08 (the user: the back "looks pinned to the character's butt about half way
down"): A, the current weights, against B, --skirt-back=pelvis.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/skin_kunoichi.py --python tools/check_kunoichi_seat.py -- --only=clothes [--skirt-back=pelvis]
      [--skirt-ease=.12,.12] [label=<name>] [step=0.1] [where=1]

Prints, per loop, the frames whose crossing pairs (held or graded back faces x the visible torso and legs) exceed rest,
the most pairs in a frame, and the deepest the skin stands out past the cloth (mm, capped at 30).
"""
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
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
STEP = float(opts.get("step", .1))
OWN = ["idle", "walk", "run", "sprint"]
EXTRA = ["sneak", "sneak_walk", "sneak_end", "sit_ground", "pick_up", "landing"]
rig = bpy.data.objects["Armature"]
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


px = bpy.data.objects["KN_Skirt_Proxy"]
P, T, W = load(px)
g = np.empty(len(P), np.float32)
px.data.attributes["KN_ClothFree"].data.foreach_get("value", g)
keep = (g[T].min(1) < 1) & (P[T][:, :, 1].mean(1) < -.02)        # held or graded, behind the hips
T = T[keep]
BP, BT, BW = load(bpy.data.objects["HUM_F_NKD_Body_A_Mesh"])
armw = BW[:, [IX[b] for b in BONES if b.startswith(("Shoulder", "Elbow", "Wrist"))]].sum(1)
fing = BW[:, [IX[b] for b in BONES if "Finger" in b]].sum(1)
BT = BT[(armw[BT].max(1) < .5) & (BP[BT][:, :, 2].mean(1) > .6) & (BP[BT][:, :, 2].mean(1) < 1.2)]
print("OUT", opts.get("label", "?"), f"{len(T)} held/graded back faces, proxy grade free from z "
      f"{P[(g >= 1) & (P[:, 1] < -.07)][:, 2].max():.3f} at the back", flush=True)


def pairs(X):
    V, Vb = sl.deform(P, W, X), sl.deform(BP, BW, X)
    tc = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(t) for t in T], all_triangles=True)
    tb = BVHTree.FromPolygons([tuple(p) for p in Vb], [tuple(t) for t in BT], all_triangles=True)
    s = set(tc.overlap(tb))
    mm = 0.0
    for v in np.unique(BT[[q for _, q in s]].ravel()) if s else []:
        q, nrm, _, _ = tc.find_nearest(Vector(Vb[v]), .03)
        if q is not None:
            mm = max(mm, (Vector(Vb[v]) - q).dot(nrm) * 1000)
    return s, mm


rest, _ = pairs(np.array([np.eye(4)] * len(BONES)))
skel = anim_poses.Skeleton("HUM_F")
runs = [(label, f) for label, _, _, f in anim_poses.loop_files("HUM_F", OWN)]
runs += [(t, cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[t]}.dae") for t in EXTRA]
for tag, f in runs:
    an = anim_poses.Animation(f)
    frames, most, deep, n, worst = 0, 0, 0.0, 0, set()
    for t in np.arange(0, an.length, STEP):
        s, mm = pairs(sl.game_mats(anim_poses.world_deltas(skel, an, float(t)), BONES))
        new = s - rest
        n += 1
        if new:
            frames += 1
            if len(new) > most:
                most, worst = len(new), new
            deep = max(deep, mm)
    print("OUT", opts.get("label", "?"), f"{tag:18s} {frames:3d}/{n} frames, most {most:4d} pairs, deepest {deep:5.1f} mm", flush=True)
    if worst and opts.get("where"):                      # where=1: the worst frame's cloth faces, at rest
        C = P[T[sorted({a for a, _ in worst})]].mean(1)
        print("OUT", "   where (rest):", f"x {C[:, 0].min():+.3f}..{C[:, 0].max():+.3f} y {C[:, 1].min():+.3f}..{C[:, 1].max():+.3f} "
              f"z {C[:, 2].min():.3f}..{C[:, 2].max():.3f}, grade {g[T[sorted({a for a, _ in worst})]].mean():.2f}; body faces: "
              f"{len({b for _, b in worst})}, of them the hand's (finger weight > .5) {sum(fing[BT[b]].max() > .5 for b in {b for _, b in worst})}", flush=True)
