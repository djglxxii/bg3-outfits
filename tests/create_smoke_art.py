"""Blender fixture: original synthetic geometry, two bones, UVs and textures.

This exercises the toolchain, not fitting to a BG3 skeleton or in-game rendering.
"""
import sys
from pathlib import Path
import bpy

output = Path(sys.argv[sys.argv.index("--") + 1])
(output / "art/mesh").mkdir(parents=True, exist_ok=True)
(output / "art/textures").mkdir(parents=True, exist_ok=True)
for body in ("HUM_F", "HUM_M"):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.context.scene.ls_properties.game = "bg3"
    bpy.context.scene.ls_properties.metadata_version = 3
    bpy.context.scene.ls_properties.root_model_name = body + "_SmokeRig"
    armature = bpy.data.armatures.new(body + "_SmokeRig")
    rig = bpy.data.objects.new(body + "_SmokeRig", armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bone = armature.edit_bones.new("Root_M")
    bone.head = (0, 0, 0)
    bone.tail = (0, 0, 1)
    second = armature.edit_bones.new("Spine1_M")
    second.head = (0, 0, 1)
    second.tail = (0, 0, 1.5)
    second.parent = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    armature.bones["Root_M"].ls_properties.export_order = 1
    armature.bones["Spine1_M"].ls_properties.export_order = 2
    bpy.ops.mesh.primitive_cube_add(size=0.5, location=(0, 0, 1))
    mesh = bpy.context.object
    mesh.name = body + "_ARM_ToolchainSmoke_Body"
    mesh.data.name = mesh.name
    mesh.parent = rig
    group = mesh.vertex_groups.new(name="Root_M")
    group.add(list(range(len(mesh.data.vertices))), 0.5, "REPLACE")
    group = mesh.vertex_groups.new(name="Spine1_M")
    group.add(list(range(len(mesh.data.vertices))), 0.5, "REPLACE")
    modifier = mesh.modifiers.new("Armature", "ARMATURE")
    modifier.object = rig
    material = bpy.data.materials.new("Cloth")
    mesh.data.materials.append(material)
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = mesh
    if body == "HUM_F":
        result = bpy.ops.export_scene.gltf(filepath=str(output / "art/mesh/HUM_F.glb"),
            export_format="GLB", export_materials="NONE", export_tangents=True, use_selection=True,
            export_animations=False)
    else:
        result = bpy.ops.export_scene.dos2de_gltf(filepath=str(output / "art/mesh/HUM_M.gr2"),
                                               use_selection=True)
    assert result == {"FINISHED"}, result
for kind, color in (("BM", (0.35, 0.08, 0.04, 1)), ("NM", (0.5, 0.5, 1, 1)),
                    ("PM", (0, 0.8, 1, 1)), ("MSK", (1, 0, 0, 1))):
    image = bpy.data.images.new(kind, width=16, height=16)
    image.pixels = list(color) * 256
    image.filepath_raw = str(output / ("art/textures/" + kind + ".png"))
    image.file_format = "PNG"
    image.save()
print("OUTFITS_SMOKE_ART=OK")
