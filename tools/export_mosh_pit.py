"""Mosh Pit Outfit, stage 7 (rebuilt 2026-11-29): export each item as one skinned GLB (HUM_F).

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses).
Each item is one mesh on one material: its pieces are copied, joined and exported from a scene holding only that mesh
and the Armature. The workbench is never saved. Then tools/make_lods.py gives the item its distance versions.

Every piece of all three items is laid out whole and unflipped (tools/uv_mosh_pit.py: nothing mirrored), so no triangle
may be wound against its side. No skin piece: the GLBs hold no Larian geometry.
- The top (projects/mosh-pit-top): the crop top, its thread cards and emblems, the cutoffs with their raised pieces,
  rips' threads, pocket bags and fringe, the belt and its buckle (tools/create_mosh_pit_cutoffs.py,
  create_mosh_pit_shorts_details.py, create_mosh_pit_crop_top.py).
- The wraps (projects/mosh-pit-wraps): the glove, thigh tapes, crossed wrap, forearm strap and buckle, the two wound
  strips, bracelets and bangles (tools/create_mosh_pit_wraps.py, create_mosh_pit_glove.py). The two wound strips
  touch at 31 triangle pairs above the elbow, counted by the model script: by design.
- The boots (projects/mosh-pit-boots): upper, sole, straps, buckles (tools/create_mosh_pit_boots.py).
Skinned by tools/skin_mosh_pit.py, maps by tools/texture_mosh_pit.py.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1 --python tools/export_mosh_pit.py
      -- [--item boots|top|crop|cutoffs|wraps]
  Body Type 3 (2026-12-01): the same on reference/game/workbench/mosh-pit-fs.blend (tools/refit_mosh_pit.py, then
      skin_mosh_pit.py -- --body=HUM_FS --save) with --body HUM_FS, and make_lods.py ... body=HUM_FS. The wound strips touch at
      36 pairs on her thicker arm (31 on Body Type 1).
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=mosh-pit-<boots|top|wraps> write=1
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = ARGS[ARGS.index("--body") + 1] if "--body" in ARGS else "HUM_F"

# item: (project slug, its collections, [(mesh name's ending, pieces in export order), ...])
ITEMS = {
    "boots": ("mosh-pit-boots", ("MP_Boots",), [("Body", ["MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles"])]),
    "top": ("mosh-pit-top", ("MP_Top",), [("Body", ["MP_CropTop", "MP_TopThreads", "MP_Emblems", "MP_Cutoffs", "MP_PocketEdges",
                                                    "MP_CoinPocket", "MP_Fly", "MP_Yoke", "MP_BackPockets", "MP_Loops",
                                                    "MP_RipThreads", "MP_PocketBags", "MP_Fringe", "MP_Belt", "MP_Buckle"])]),
    # The crop top and the cutoffs on their own (2026-12-15): the top item's pieces split in two, the same meshes and UVs;
    # they read the top's maps (material.json "textures_from").
    "crop": ("mosh-pit-crop-top", ("MP_Top",), [("Body", ["MP_CropTop", "MP_TopThreads", "MP_Emblems"])]),
    "cutoffs": ("mosh-pit-cutoffs", ("MP_Top",), [("Body", ["MP_Cutoffs", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_Yoke",
                                                            "MP_BackPockets", "MP_Loops", "MP_RipThreads", "MP_PocketBags",
                                                            "MP_Fringe", "MP_Belt", "MP_Buckle"])]),
    "wraps": ("mosh-pit-wraps", ("MP_Wraps",), [("Body", ["MP_Glove", "MP_ThighTapes", "MP_CrossWrap", "MP_ArmStrap",
                                                        "MP_ArmBuckle", "MP_ArmWrapDark", "MP_ArmWrapLight", "MP_Bracelets",
                                                        "MP_Bangles"])]),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")
JOINTS = {"wraps": ({"Body": {"HUM_F": 31, "HUM_FS": 36}[BODY]}, {})}   # the wound strips' contact (stage3-wraps.json; refit-fs.json)

for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="MP_Export",
                       joints=JOINTS.get(key, ({}, {})), part_of=key in ("crop", "cutoffs"))
