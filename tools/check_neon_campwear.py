"""Blender validation of the fitted originals and transferred skin binding."""
from pathlib import Path
import json
import math
import bpy
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "reference/game/workbench/neon-campwear.blend"))
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["HUM_F_NeonCampwear_Rig"]
objects = {slug: bpy.data.objects[name] for slug, name in [
    ("neon-leotard", "HUM_F_ARM_NeonLeotard_Body"), ("neon-leggings", "HUM_F_ARM_NeonLeggings_Body")]}
report = {"body": "HUM_F", "checks": {}, "poses": {}, "in_game_tested": False}
baseline = {}
for slug, obj in objects.items():
    assert len(obj.data.materials) == 1
    assert obj.data.uv_layers.active is not None
    assert all(len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < 0.0001 for v in obj.data.vertices)
    assert {g.name for g in obj.vertex_groups}.issubset({b.name for b in rig.data.bones})
    assert obj.modifiers[0].type == "ARMATURE" and obj.modifiers[0].object == rig
    obj.data.calc_loop_triangles()
    degenerate = sum((obj.data.vertices[t.vertices[1]].co - obj.data.vertices[t.vertices[0]].co).cross(
        obj.data.vertices[t.vertices[2]].co - obj.data.vertices[t.vertices[0]].co).length < 1e-10 for t in obj.data.loop_triangles)
    report["checks"][slug] = {"vertices": len(obj.data.vertices), "triangles": len(obj.data.loop_triangles),
        "normalized_weights": True, "max_influences": 4, "material_count": 1, "degenerate_triangles": degenerate}
    assert not degenerate, (slug, degenerate)


def pose(name, rotations):
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = Quaternion((1, 0, 0, 0))
    for bone, values in rotations.items():
        # Imported BG3 joint axes differ from Blender's conventional bone axes.
        # Convert anatomical armature-space axes into each joint's local frame.
        target = rig.pose.bones[bone]
        inverse = target.bone.matrix_local.to_3x3().inverted()
        rotation = Quaternion((1, 0, 0, 0))
        for axis, angle in zip([Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))], values):
            rotation = Quaternion((inverse @ axis).normalized(), math.radians(angle)) @ rotation
        target.rotation_quaternion = rotation
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    reference = BVHTree.FromObject(body, graph)
    result = {}
    for slug, obj in objects.items():
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        if name == "rest":
            baseline[slug] = [v.co.copy() for v in mesh.vertices]
        displacement = max((v.co - baseline[slug][v.index]).length for v in mesh.vertices)
        if name in {"walking", "seated"}:
            assert displacement > 0.001, (name, slug, displacement, "Pose did not deform the garment")
        penetration = 0
        deepest = 0
        garment_penetration = 0
        garment_deepest = 0
        for v in mesh.vertices:
            point, normal, _, distance = reference.find_nearest(v.co)
            signed = (v.co - point).dot(normal)
            if signed < -0.0015:
                penetration += 1
                deepest = max(deepest, -signed)
                if obj.data.vertices[v.index].co.z > 0.18:
                    garment_penetration += 1
                    garment_deepest = max(garment_deepest, -signed)
        result[slug] = {"vertices_below_skin_by_1_5mm": penetration,
                        "deepest_mm": round(deepest * 1000, 2), "vertex_count": len(mesh.vertices),
                        "max_pose_displacement_mm": round(displacement * 1000, 2),
                        "above_footwear_region": {"penetrating_vertices": garment_penetration,
                           "deepest_mm": round(garment_deepest * 1000, 2)}}
        evaluated.to_mesh_clear()
    report["poses"][name] = result


pose("rest", {})
pose("walking", {"Hip_L": (25, 0, 0), "Knee_L": (-35, 0, 0), "Hip_R": (-18, 0, 0),
                 "Knee_R": (-12, 0, 0), "Spine1_M": (0, 4, 0)})
pose("seated", {"Hip_L": (65, 0, 0), "Hip_R": (65, 0, 0), "Knee_L": (-85, 0, 0), "Knee_R": (-85, 0, 0)})
pose("rest-final", {})
for slug in objects:
    path = ROOT / "projects" / slug / "review"
    path.mkdir(exist_ok=True)
    (path / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
print("OUTFITS_FIT=" + json.dumps(report))
