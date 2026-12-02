"""Where the arms and hands pass the hips in the game's loops, in the pelvis's own frame (Dragon Officer, stage 1).

  python tools/check_hip_gear_hands.py [BODY=HUM_F] [RIG=HUM_F,ELF_F]

For each loop it poses the skeleton, carries every arm joint (elbow to fingertips, with points along the forearm)
into the pelvis's rest frame (a thing hung on the belt rides with the pelvis), and prints per side the envelope of
those points and their least distance to candidate boxes for a hip piece. Blender axes: x side, y (+y is the front; ignore:
forward in the workbench), z up; metres. Radii: forearm 35 mm, hand 25 mm, fingers 10 mm [mine].
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anim_poses as ap

ROOT = Path(__file__).resolve().parents[1]
body = sys.argv[1] if len(sys.argv) > 1 else "HUM_F"
rigs = (sys.argv[2] if len(sys.argv) > 2 else "HUM_F,ELF_F").split(",")
LOOPS = ["IDLE_Still_Peace_01", "LOCO_Walk_F_Peace_01", "LOCO_Run_F_Peace_01", "LOCO_Sneak_F_Combat_01"]
skel = ap.Skeleton(body)
G = ap.GLTF_TO_BLENDER


def pts(pose, side):
    inv = skel.bind["Root_M"] @ np.linalg.inv(pose["Root_M"])
    out = []
    names = [b for b in skel.bones if b.endswith("_" + side) and any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Index", "Middle", "Ring", "Pinky", "Hand"))]
    for b in names:
        r = 0.035 if "Elbow" in b else 0.025 if ("Wrist" in b or "Hand" in b) else 0.010
        out.append((b, (G @ inv @ pose[b])[:3, 3], r))
    e, w = (next(p for n, p, _ in out if n == k + "_" + side) for k in ("Elbow", "Wrist"))
    for u in (0.25, 0.5, 0.75):
        out.append(("Forearm", e + u * (w - e), 0.032))
    return out


def box_dist(p, lo, hi):
    return float(np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0)))


print("OUT arm bones", [b for b in skel.bones if b.endswith("_R") and any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Index", "Middle", "Ring", "Pinky", "Hand"))][:30])
rest = {b: skel.bind[b] for b in skel.bones}
for s in "RL":
    w = (G @ rest["Wrist_" + s])[:3, 3]
    print(f"OUT rest wrist {s} {np.round(w, 3)}")
# candidate boxes (x half-range is |x|; y: positive = front), metres: name, |x| lo..hi, y lo..hi, z lo..hi
CANDS = {"side as painted": ((0.17, 0.27), (-0.07, 0.07), (0.78, 0.98)),
         "front of hip": ((0.10, 0.20), (0.09, 0.17), (0.78, 0.98)),
         "back of hip": ((0.08, 0.19), (-0.16, -0.09), (0.78, 0.98)),
         "side, flat 4 cm": ((0.17, 0.215), (-0.07, 0.07), (0.78, 0.98)),
         "rear, off-centre": ((0.03, 0.15), (-0.19, -0.10), (0.90, 1.06)),
         "rear, by the side": ((0.10, 0.19), (-0.15, -0.06), (0.88, 1.04)),
         "front, vial": ((0.06, 0.10), (0.09, 0.14), (0.86, 0.98)),
         "front, pouch": ((0.05, 0.16), (0.09, 0.15), (0.84, 1.00)),
         "rear centre": ((0.0, 0.11), (-0.20, -0.10), (0.93, 1.09))}
for rig in rigs:
    for loop in LOOPS:
        dae = ROOT / f"reference/game/anims/{rig}_Rig_DFLT_{loop}.dae"
        if not dae.exists():
            continue
        anim = ap.Animation(dae)
        n = max(2, int(anim.length * 30))
        for side in "RL":
            allp, best = [], {k: (9, None) for k in CANDS}
            for t in np.linspace(0, anim.length, n):
                P = pts(ap.world_pose(skel, anim, t), side)
                for name, p, r in P:
                    q = np.array([abs(p[0]), p[1], p[2]])
                    allp.append(q)
                    for k, (bx, by, bz) in CANDS.items():
                        d = box_dist(q, np.array([bx[0], by[0], bz[0]]), np.array([bx[1], by[1], bz[1]])) - r
                        if d < best[k][0]:
                            best[k] = (d, name)
            A = np.array(allp)
            hand = A[A[:, 2] < 1.02]
            if not len(hand):
                hand = A
            print(f"OUT {rig} {loop[:14]:14s} {side}: below z 1.02 |x| {hand[:,0].min():.3f}..{hand[:,0].max():.3f} y {hand[:,1].min():+.3f}..{hand[:,1].max():+.3f} z {hand[:,2].min():.3f}..{hand[:,2].max():.3f} | "
                  + "; ".join(f"{k} {1000*d:+.0f} mm ({nm})" for k, (d, nm) in best.items()))
