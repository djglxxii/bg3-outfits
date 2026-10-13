"""Convert authored datablock libraries into ordinary editable Blender scenes."""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
for slug in ["neon-leotard", "neon-leggings"]:
    path = ROOT / "projects" / slug / "art/source/HUM_F.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path))
    source = bpy.data.scenes[slug + "_Authoring"]
    bpy.context.window.scene = source
    for scene in list(bpy.data.scenes):
        if scene != source:
            bpy.data.scenes.remove(scene)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    assert len(meshes) == 1 and meshes[0].name.startswith("HUM_F_ARM_Neon")
    for obj in source.objects:
        obj.select_set(False)
    meshes[0].select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    source.world = bpy.data.worlds.new(slug + "_World")
    source.world.color = (0.15, 0.15, 0.15)
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    print("OUTFITS_SOURCE=" + slug + " editable scene; vanilla body excluded")
