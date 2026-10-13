"""Blender: save isolated, local body reference scenes alongside extracted glTF."""
import sys
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
bodies = sys.argv[sys.argv.index("--") + 1:]
for body in bodies:
    folder = root / "reference/game/bodies" / body
    gltf = folder / (body + "_NKD_Body_A.gltf")
    if not gltf.is_file():
        raise FileNotFoundError(gltf)
    bpy.ops.wm.read_homefile(use_empty=True)
    result = bpy.ops.import_scene.gltf(filepath=str(gltf))
    assert result == {"FINISHED"}, result
    rigs = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    assert rigs and meshes, "Missing body or skeleton after reference import"
    # The glTF importer adds an Icosphere for custom bone display. Remove helper
    # geometry so it cannot accidentally become a weight-transfer source.
    for rig in rigs:
        for bone in rig.pose.bones:
            bone.custom_shape = None
    for obj in list(meshes):
        if not obj.name.startswith(body + "_NKD_"):
            bpy.data.objects.remove(obj, do_unlink=True)
            meshes.remove(obj)
    # Keep the high-detail reference and suppress lower LODs to avoid doubled bodies.
    for obj in meshes:
        if "LOD" in obj.name.upper():
            obj.hide_set(True)
            obj.hide_render = True
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    rigs[0].show_in_front = True
    bpy.context.view_layer.objects.active = rigs[0]
    bpy.context.scene.ls_properties.game = "bg3"
    bpy.context.scene.ls_properties.xflip_on_export = False
    bpy.context.scene["workshop_note"] = (
        "Local Larian reference for fitting and weight transfer. "
        "Keep vanilla meshes out of authored projects and export selections.")
    target = folder / (body + "_reference.blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    print(f"OUTFITS_REFERENCE={body} rigs={len(rigs)} meshes={len(meshes)} bones={len(rigs[0].data.bones)} path={target}")
