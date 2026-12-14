"""Read-only HUM_F rest measurements for the copper turnaround.
tools/bin/blender.cmd -b reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1 -P tools/measure_tangerine_redo.py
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
groups = {g.index for g in body.vertex_groups if any(
    n in g.name for n in ("Shoulder", "Elbow", "Wrist", "Finger"))}
arm = np.array([sum(g.weight for g in v.groups if g.group in groups) > 0.5
                for v in me.vertices])


def bone(name):
    q = np.array(rig.matrix_world @ rig.data.bones[name].head_local) * 1000
    q[2] -= floor
    return q


def section(edges, points, z):
    a, b = points[edges[:, 0]], points[edges[:, 1]]
    mask = (a[:, 2] > z) != (b[:, 2] > z)
    a, b = a[mask], b[mask]
    q = a + (b-a)*((z-a[:, 2])/(b[:, 2]-a[:, 2]))[:, None]
    hull = pl.hull(q[:, :2])
    return [round(float(i), 1) for i in (pl.perimeter(hull), *np.ptp(hull, axis=0))]


def scan(edges, points, heights):
    return {z: section(edges, points, z) for z in heights}


torso = scan(E[~arm[E].any(1)], V, range(850, 1511, 5))
left = bone("Shoulder_L")
axis = bone("Elbow_L") - left
axis /= np.linalg.norm(axis)
cross = np.cross(axis, [0, 1, 0])
cross /= np.linalg.norm(cross)
arm_points = (V-left) @ np.array([cross, np.cross(axis, cross), axis]).T
arm_edges = E[arm[E].all(1) & (V[E, 0]*left[0] > 0).all(1)]
sleeve = scan(arm_edges, arm_points, range(60, 161, 5))
leg_mask = V[:, 0]*left[0] > 0
leg_edges = E[leg_mask[E].all(1)]
leg = scan(leg_edges, V, range(90, 481, 5))
foot = V[leg_mask & (V[:, 2] < 60)]
# Same heel pivot and oblique tape planes as tools/measure_leg_for_pattern.py.
sign = np.sign(bone("Toes_L")[1]-bone("Ankle_L")[1])
heel = (sign*foot[:, 1]).min()
diagonal = {}
for angle in range(30, 66):
    t = np.radians(angle)
    y, z = sign*V[:, 1]-heel-4, V[:, 2]-4
    local = np.c_[V[:, 0], y*np.sin(t)+z*np.cos(t), y*np.cos(t)-z*np.sin(t)]
    diagonal[angle] = section(leg_edges, local, 0)[0]

data = dict(source="HUM_F_reference.blend, base mesh in rest coordinates, pose armature verified",
            units="mm from lowest sole. Sections give convex tape girth, width and depth. Arm heights are distances along upper arm.",
            bones={n: bone(n).round(1).tolist() for n in ("Shoulder_L", "Knee_L", "Ankle_L")},
            torso=torso, upper_arm=sleeve, left_leg=leg,
            foot_length=round(float(np.ptp(foot[:, 1])), 1), heel_diagonal_by_angle=diagonal)
out = ROOT/"projects/tangerine-tide/pattern/turnaround/measurements.json"
out.parent.mkdir(exist_ok=True, parents=True)
out.write_text(json.dumps(data, indent=1)+"\n", encoding="utf-8")
print(data["bones"], torso[1155], sleeve[80], leg[390], min(diagonal.values()))

