import json
import bpy

addon = bpy.context.preferences.addons.get("io_scene_dos2de")
assert addon is not None, "BG3 exporter is not enabled"
assert addon.preferences.gr2_default_enabled, "GR2 default disabled"
print("OUTFITS_CHECK=" + json.dumps({"version": bpy.app.version_string,
    "addon_enabled": True, "lslib_path": addon.preferences.lslib_path,
    "gr2": addon.preferences.gr2_default_enabled,
    "game": bpy.context.scene.ls_properties.game,
    "xflip": bpy.context.scene.ls_properties.xflip_on_export}))
