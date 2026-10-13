"""Run inside the portable Blender through outfit.py install."""
import json
from pathlib import Path
import bpy
import addon_utils

root = Path(__file__).resolve().parents[1]
addon_utils.modules_refresh()
addon_utils.enable("io_scene_dos2de", default_set=True, persistent=True)
prefs = bpy.context.preferences.addons["io_scene_dos2de"].preferences
# Native Windows accepts the quoted executable path with spaces. No Wine patch.
prefs.lslib_path = str(root / "tools/external/lslib/Packed/Tools/Divine.exe")
prefs.gr2_default_enabled = True
prefs.default_preset = "MODEL"
bpy.context.scene.ls_properties.game = "bg3"
bpy.context.scene.ls_properties.xflip_on_export = False
bpy.ops.wm.save_userpref()
bpy.ops.wm.save_homefile()
print("OUTFITS_CONFIG=" + json.dumps({"addon": "io_scene_dos2de", "enabled": True,
    "lslib_path": prefs.lslib_path, "gr2_default_enabled": prefs.gr2_default_enabled,
    "game": bpy.context.scene.ls_properties.game, "xflip": False, "yup": True}))
