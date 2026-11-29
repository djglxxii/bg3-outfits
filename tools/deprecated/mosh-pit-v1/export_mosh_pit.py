"""Mosh Pit Outfit, stage 7: export each item as one skinned GLB (HUM_F).

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses).
Each mesh's pieces are copied, joined with one material and exported from a scene holding only the item's meshes and the
Armature (references/blender-recipes.md section 4). The workbench is never saved. Then tools/make_lods.py gives the item
its distance versions (art/lods.json).

- **The boots** (projects/mosh-pit-boots) are one mesh: the upper, the sole, the straps and the buckles
  (tools/create_mosh_pit_boots.py and create_mosh_pit_boot_straps.py; skinned by tools/skin_mosh_pit_boots.py, UVs
  tools/uv_mosh_pit_boots.py, maps tools/texture_mosh_pit_boots.py). Every piece is a mirrored pair, so no triangle may be
  wound against its side. No skin piece: the lower leg is the body's own (the user's suggestion to swap it was not needed
  at stage 4), so the GLB holds no Larian geometry and is committed.
- **The top** (projects/mosh-pit-top) is one mesh of 13 pieces on one material: the crop top, the cutoffs with their raised
  panels, loops, pocket bags and fringe cards, the belt, the buckle and the pins (tools/create_mosh_pit_top.py,
  create_mosh_pit_cutoffs*.py, create_mosh_pit_belt.py, create_mosh_pit_pins.py; skinned by tools/skin_mosh_pit_top.py,
  UVs tools/uv_mosh_pit_top.py, maps tools/texture_mosh_pit_top.py). Everything is laid out whole, so no triangle may be
  wound against the rest but the yoke's two wall slivers (4 triangles): 0.15 mm tall at tight inner corners, folded in
  the model itself, which stage 5 counted (uvlib.wall_strips' wound_wrong; docs/developer-handbook.md, 2026-11-28, "A
  raised panel's walls"). No skin piece.
- **The wraps** (projects/mosh-pit-wraps) are one mesh of 8 pieces on one material: the glove, the forearm strap and its
  buckle on her right arm, the striped wrap, the bracer and its ring on her left, the two thigh tapes and the crossed wrap
  (tools/create_mosh_pit_thigh_wraps.py, create_mosh_pit_forearm_strap.py, create_mosh_pit_arm_wrap.py,
  create_mosh_pit_bracer.py, create_mosh_pit_glove.py; skinned by tools/skin_mosh_pit_wraps.py, UVs
  tools/uv_mosh_pit_wraps.py, maps tools/texture_mosh_pit_wraps.py). No piece has a twin and every one is laid out whole,
  unflipped (stage 5: 0 flipped), so no triangle may be wound against its side. No skin piece.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1 --python tools/export_mosh_pit.py
      -- [--item boots|top|wraps]
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=mosh-pit-<boots|top|wraps> write=1
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None

# item: (project slug, its collections, [(mesh name's ending, pieces in export order), ...])
ITEMS = {
    "boots": ("mosh-pit-boots", ("MP_Boots",), [("Body", ["MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles"])]),
    "top": ("mosh-pit-top", ("MP_Top",), [("Body", ["MP_CropTop", "MP_Cutoffs", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly",
                                                    "MP_Yoke", "MP_BackPockets", "MP_Loops", "MP_PocketBags", "MP_Fringe",
                                                    "MP_Belt", "MP_Buckle", "MP_Pins"])]),
    "wraps": ("mosh-pit-wraps", ("MP_Wraps",), [("Body", ["MP_Glove", "MP_ArmStrap", "MP_ArmBuckle", "MP_ArmWrap", "MP_Bracer",
                                                        "MP_BracerRing", "MP_ThighTapes", "MP_CrossWrap"])]),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: not exported yet; items: {', '.join(ITEMS)}")

AGAINST = {"top": {"Body": 4}}

for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body="HUM_F", material="MP_Export",
                       against=AGAINST.get(key))
