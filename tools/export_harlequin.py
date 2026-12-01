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
BODY = "HUM_F"

# item: (project slug, its collections, [(mesh name's ending, pieces in export order), ...])
ITEMS = {
    "motley": ("harlequin-motley", ("HQ_Motley",), [("Body", ["HQ_Motley", "HQ_Band", "HQ_Piping", "HQ_Straps", "HQ_Hardware", "HQ_Choker"])]),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")

for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="HQ_Export")
