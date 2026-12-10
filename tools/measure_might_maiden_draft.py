"""Measure both local Body Type 1 blocks for Might Maiden's knit bodice draft.

Run with tools/bin/blender.cmd --background --python-exit-code 1 --python
tools/measure_might_maiden_draft.py. The workbenches are opened read-only.
"""

import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
WORKBENCH = ROOT / "reference/game/workbench"
OUT = ROOT / "projects/might-maiden/pattern/measurements.json"
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib
import patternlib


HEIGHTS = {
    "neckline": 1.548,
    "top_of_chest": 1.465,
    "bust": 1.377,
    "underbust": 1.334,
    "waist_join": 1.200,
    "hip": 1.050,
}
TORSO_REGIONS = (50, 109, 130, 184)


def mesh_arrays(obj):
    obj.data.calc_loop_triangles()
    vertices = np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
    triangles = np.array([tuple(t.vertices) for t in obj.data.loop_triangles])
    return vertices, triangles


def arm_girth(vertices, triangles, point, axis):
    side = axis.cross(Vector((0, 1, 0))).normalized()
    across = side.cross(axis).normalized()
    local = (vertices - np.array(point)) @ np.array((side, across, axis)).T
    samples = patternlib.slice_points(local, triangles, 0.0)
    samples = samples[np.linalg.norm(samples, axis=1) < 0.090]
    if len(samples) < 6:
        raise ValueError("Insufficient skin at the requested arm station")
    return round(patternlib.perimeter(patternlib.hull(samples)) * 1000, 1)


def measure(fit):
    filename = f"might-maiden-reference-{fit}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(WORKBENCH / filename))
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    rig = bpy.data.objects["Armature"]
    vertices, triangles = mesh_arrays(body)
    mask_codes = meshlib.body_region_codes(body)
    is_torso = np.isin(mask_codes, TORSO_REGIONS)

    def bone(name):
        return rig.matrix_world @ rig.data.bones[name].head_local

    shoulder, elbow, wrist = (bone(k + "_L") for k in ("Shoulder", "Elbow", "Wrist"))
    upper_axis = (elbow - shoulder).normalized()
    forearm_axis = (wrist - elbow).normalized()
    cuff = elbow.lerp(wrist, 0.40)
    neck_only = {"neckline": lambda samples: abs(samples[:, 0]) < 0.085}
    torso = patternlib.measurements(
        vertices, triangles[is_torso[triangles].all(axis=1)], HEIGHTS, keep=neck_only,
    )
    if min(torso.values()) <= 0:
        raise ValueError(f"Empty torso section for {fit}: {torso}")
    return {
        "reference": filename,
        "torso_girth_mm": torso,
        "shoulder_half_span_mm": round(abs(shoulder.x) * 1000, 1),
        "shoulder_world_z_m": round(shoulder.z, 5),
        "sleeve_axis_mm": round(((elbow - shoulder).length + (cuff - elbow).length) * 1000, 1),
        "arm_girth_mm": {
            "upper_arm": arm_girth(vertices, triangles, shoulder.lerp(elbow, 0.48), upper_axis),
            "elbow": arm_girth(vertices, triangles, elbow, (upper_axis + forearm_axis).normalized()),
            "under_gauntlet": arm_girth(vertices, triangles, cuff, forearm_axis),
        },
    }


if __name__ == "__main__":
    report = {
        "method": "Girths trace the convex hull of each body section in rest pose. Heights are measured in Blender world metres. The shoulder and sleeve length follow the HUM_F bones. The cuff station is 40% of the elbow-to-wrist length, under the Mosh Pit glove donor's cuff.",
        "torso_station_world_z_m": HEIGHTS,
        "fit": {fit: measure(fit) for fit in ("standard", "fuller")},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"OUT {OUT}")
