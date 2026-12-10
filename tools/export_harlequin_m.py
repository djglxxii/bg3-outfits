"""Harlequin Outfit, Body Type 2 (HUM_M), stage 7: export the suit and the riding boots as skinned GLBs (HUM_M): since
build 1.0.0.33 (2026-12-10) the Body Type 2 versions of the Harlequin Costume and the Harlequin Boots, so each goes to
art/mesh/HUM_M.glb of the merged item beside Body Type 1's HUM_F.glb, and its checks to review/export-check*-HUM_M.json.
A fork of tools/export_harlequin.py on exportlib (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says
what the export refuses). The workbench is never saved. Then tools/make_lods.py gives each its distance
versions.

- The suit (projects/harlequin-motley, was harlequin-suit): the top (shirt, collar, waistcoat, buttons; tools/create_harlequin_m_shirt.py),
  the cravat (tools/create_harlequin_m_cravat.py), the trousers, waistband, belt and buckle
  (tools/create_harlequin_m_trousers.py). Two meshes: the top and the trousers, for the 16-bit vertex limit.
- The boots (projects/harlequin-boots, was harlequin-riding-boots): shell, sole, strap, buckle (tools/create_harlequin_m_boots.py).
UVs: tools/uv_harlequin_m.py (nothing mirrored); maps: tools/texture_harlequin_m_painted.py. A rerun names the meshes
HUM_M_ARM_HarlequinMotley_* (HarlequinBoots_*) where 1.0.0.32's GLBs, moved in unchanged, say HarlequinSuit_* (RidingBoots_*).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/export_harlequin_m.py -- [--item suit|boots]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = "HUM_M"
ITEMS = {
    "suit": ("harlequin-motley", ("HQM_Top", "HQM_Neck", "HQM_Suit"),
             [("Body", ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]),
              ("Pants", ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"])]),
    "boots": ("harlequin-boots", ("HQM_Boots",),
              [("Body", ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"])]),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")
for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        # by design at rest, in the Body mesh (2026-12-09, the Marvelous Designer waistcoat r6; projects/harlequin-motley/review/audit-HUM_M.md,
        # "Fifth Blender trial"): 1344 = waistcoat 30-31 388 (the welt backings seated 0.12 mm into the fronts) + waistcoat x buttons
        # 842 (the shanks seated 0.37-0.45 mm into the underlap) + cravat 53 (2026-12-09, r2: Larian's Magpie Davys jabot, its
        # sculpted frills crossing each other as shipped; reference/game/harlequin-bt2/vanilla-cravat/build-r2.json). Pants 0.
        joints = ({"Body": 1283}, {}) if key == "suit" else ({}, {})
        print("OUT", key, xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="HQM_Export",
                                         joints=joints))
