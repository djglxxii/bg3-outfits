"""Dojo Outfit: read-only HUM_F rest measurements for the pieces file's stations (intake, pack step 7).

After tools/measure_tangerine_redo.py (same sections and heel diagonals). Writes projects/dojo/reference/pack/body.json.
  tools/bin/blender.cmd -b reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1 -P tools/measure_dojo_body.py
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = body.find_armature()
assert rig.data.pose_position == "POSE"
me = body.data
V = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices]) * 1000
floor = V[:, 2].min()
V[:, 2] -= floor
E = np.array(me.edge_keys)
arm_groups = {g.index for g in body.vertex_groups if any(n in g.name for n in ("Shoulder", "Elbow", "Wrist", "Finger"))}
arm = np.array([sum(g.weight for g in v.groups if g.group in arm_groups) > 0.5 for v in me.vertices])


def bone(name):
    q = np.array(rig.matrix_world @ rig.data.bones[name].head_local) * 1000
    q[2] -= floor
    return q


def section(edges, points, z):
    a, b = points[edges[:, 0]], points[edges[:, 1]]
    mask = (a[:, 2] > z) != (b[:, 2] > z)
    a, b = a[mask], b[mask]
    if len(a) < 3:
        return None
    q = a + (b-a)*((z-a[:, 2])/(b[:, 2]-a[:, 2]))[:, None]
    hull = pl.hull(q[:, :2])
    return [round(float(i), 1) for i in (pl.perimeter(hull), *np.ptp(hull, axis=0))]


torso_edges = E[~arm[E].any(1)]
torso = {z: section(torso_edges, V, z) for z in range(700, 1451, 5)}
names = [b.name for b in rig.data.bones]
want = [n for n in names if any(k in n for k in ("Neck", "Head", "Shoulder_L", "Elbow_L", "Wrist_L", "Hip_L", "Knee_L",
                                                    "Ankle_L", "Toes_L", "Spine", "Pelvis", "Root"))]
bones = {n: bone(n).round(1).tolist() for n in want}

# Natural waist: the smallest torso girth between 950 and 1150 mm; hip: the largest between 800 and 1000;
# bust: the deepest section between 1150 and 1350; underarm: the lowest height where the arm leaves the torso.
waist = min((z for z in torso if 950 <= z <= 1150 and torso[z]), key=lambda z: torso[z][0])
hip = max((z for z in torso if 800 <= z <= 1000 and torso[z]), key=lambda z: torso[z][0])
bust = max((z for z in torso if 1150 <= z <= 1350 and torso[z]), key=lambda z: torso[z][2])
arm_low = float(V[arm & (np.abs(V[:, 0]) < 250), 2].min())

leg_mask = V[:, 0] * bone("Knee_L")[0] > 0
leg_edges = E[leg_mask[E].all(1) & ~arm[E].any(1)]
leg = {z: section(leg_edges, V, z) for z in range(40, 561, 10)}
foot = V[leg_mask & (V[:, 2] < 60)]
sign = np.sign(bone("Toes_L")[1] - bone("Ankle_L")[1])
heel = (sign*foot[:, 1]).min()
diagonal = {}
for angle in range(30, 66):
    t = np.radians(angle)
    y, z = sign*V[:, 1]-heel-4, V[:, 2]-4
    local = np.c_[V[:, 0], y*np.sin(t)+z*np.cos(t), y*np.cos(t)-z*np.sin(t)]
    s = section(leg_edges, local, 0)
    diagonal[angle] = s[0] if s else None
ankle_bone = float(V[leg_mask & (V[:, 2] < 150), 2][np.argmax(np.abs(V[leg_mask & (V[:, 2] < 150), 0]))])

data = dict(
    source="HUM_F_reference.blend, rest coordinates, pose armature verified; read-only",
    units="mm above the lowest sole; sections = convex tape girth, width, depth",
    height=round(float(V[:, 2].max()), 1),
    stations_mm=dict(natural_waist=waist, hip_line=hip, bust_line=bust, underarm=round(arm_low, 1),
                     ankle_bone=round(ankle_bone, 1)),
    bones=bones, torso=torso, left_leg=leg, foot_length=round(float(np.ptp(foot[:, 1])), 1),
    heel_diagonal_by_angle=diagonal, min_heel_diagonal=min(v for v in diagonal.values() if v))
out = ROOT / "projects/dojo/reference/pack/body.json"
out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: data[k] for k in ("height", "stations_mm", "foot_length", "min_heel_diagonal")}))
print({k: v for k, v in bones.items()})
print("waist", torso[waist], "hip", torso[hip], "bust", torso[bust])
print("leg", {z: leg[z] for z in (80, 100, 120, 140, 160, 180, 200)})
