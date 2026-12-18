"""Harlequin Outfit, stage 7: export each item as one skinned GLB (HUM_F). A fork of tools/export_mosh_pit.py.

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses).
Each item is one mesh on one material: its pieces are copied, joined and exported from a scene holding only that mesh
and the Armature. The workbench is never saved. Then tools/make_lods.py gives the item its distance versions.

Every piece is laid out whole and unflipped (tools/uv_harlequin.py: nothing mirrored), so no triangle may be wound
against its side. No skin piece: the GLB holds no Larian geometry.
- The Motley (projects/harlequin-motley): shell, overlaid band, piping, straps, hardware, choker
  (tools/create_harlequin_motley.py, create_harlequin_motley_details.py, create_harlequin_straps.py,
  create_harlequin_choker.py). Skinned by tools/skin_harlequin_motley.py, maps by tools/texture_harlequin.py.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1 --python tools/export_harlequin.py
      -- [--item motley]
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=harlequin-motley write=1
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = ARGS[ARGS.index("--body") + 1] if "--body" in ARGS else "HUM_F"
# Another body (gnome plan stage F, on reference/game/workbench/harlequin-gno.blend): the Motley is exported with its
# choker, as before 1.0.0.57, and tools/split_harlequin_choker.py --body=<body> splits it into the Motley, the Choker and
# the Choker and Glove items as it did Body Type 1's.

# item: (project slug, its collections, [(mesh name's ending, pieces in export order), ...])
ITEMS = {
    "motley": ("harlequin-motley", ("HQ_Motley",), [("Body", ["HQ_Motley", "HQ_Piping", "HQ_Straps", "HQ_Hardware", "HQ_Garter", "HQ_Choker"])]),
    # the heels and stockings (tools/create_harlequin_boots.py, skin_harlequin_boots.py, texture_harlequin_boots.py); the
    # reshaped leg (HQ_Leg_Form) is a form only and is not exported
    # the glove (tools/create_harlequin_glove.py, skin_harlequin_glove.py, texture_harlequin_glove.py)
    "glove": ("harlequin-glove", ("HQ_GloveItem",), [("Body", ["HQ_Glove"])]),
    "boots": ("harlequin-boots", ("HQ_BootsItem",), [("Body", ["HQ_BootUpper", "HQ_BootSole", "HQ_BootStrap", "HQ_BootBuckle", "HQ_BootZip", "HQ_Stocking"])]),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")

for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        if key == "boots":                                       # the form leaves the item's collection for this session (never saved)
            import bpy
            form = bpy.data.objects.get("HQ_Leg_Form")
            if form is not None and form.name in bpy.data.collections["HQ_BootsItem"].objects:
                bpy.data.collections["HQ_BootsItem"].objects.unlink(form)
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="HQ_Export")
