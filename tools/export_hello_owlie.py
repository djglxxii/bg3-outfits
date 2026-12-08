"""Hello Owlie Outfit, stage 7: export each item as one skinned GLB (the workbench's body: HUM_F, or HUM_M from hello-owlie-m.blend) (after tools/export_mosh_pit.py; the steps
are exportlib's, which says what the export refuses). Each item is one mesh on one material. The workbench is never
saved. Then tools/make_lods.py gives the item its distance versions.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1 --python tools/export_hello_owlie.py
      -- [--item boots|top|jacket]
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=hello-owlie-<boots|top|jacket> write=1
"""
import os
import sys

import bpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
ITEMS = {
    # The fur (cuff and pom-poms: a core and see-through fibre shells 3 and 6 mm out) is its own mesh, kept whole at every
    # distance (art/lods.json "keep"): simplified with the boot, its shells collapsed into each other and across their UV
    # islands at the far level (texture slid 702 mm at the 99th percentile), which the user saw as "artifcating or
    # distortion in the boot fur at extreme distances" (1.0.0.20).
    "boots": ("hello-owlie-boots", ("HO_Boots",), [("Body", ["HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot"]),
                                                   ("Fur", ["HO_BootFur", "HO_PomPoms"])]),
    "top": ("hello-owlie-top", ("HO_Top",), [("Body", ["HO_CropTop", "HO_Mascot", "HO_Cutoffs", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly",
                                                       "HO_Yoke", "HO_BackPockets", "HO_Loops", "HO_RipThreads", "HO_PocketBags", "HO_Fringe",
                                                       "HO_Belt", "HO_Buckle", "HO_Eyelets", "HO_Garters", "HO_GarterMetal", "HO_Hearts"])]),
}
# The item "top, shorts and jacket" (project hello-owlie-jacket, since 2026-11-30): the top's pieces as its Body mesh on
# the top's maps, the jacket's as its Jacket mesh on the Jacket_ maps (material.json layer_suffix).
ITEMS["top"][2][0][1][:] = [n_ for n_ in ITEMS["top"][2][0][1] if n_ in bpy.data.objects]     # no rip threads since the openings are hearts
# HO_JACKET_PROJECT: hello-owlie-jacket-md for the Marvelous Designer test item, exported from its own workbench copy
# (tools/make_hello_owlie_mdtest_workbench.py, 2026-12-07)
ITEMS["jacket"] = (os.environ.get("HO_JACKET_PROJECT", "hello-owlie-jacket"), ("HO_Top", "HO_Jacket"),
                   [("Body", ITEMS["top"][2][0][1]),
                    ("Jacket", [n_ for n_ in ("HO_Jacket", "HO_JacketFur", "HO_JacketMascot", "HO_Zip") if n_ in bpy.data.objects])])
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")
# Crossing pairs at rest, counted by the model scripts, there by design since the garment review (2026-12-06): the
# eye pins' stems set into the hearts (225) and the waistband button's shank through the denim (95); the cord's tails
# coming out of the knot (136). In the jacket item, the crop top's thicker binding grazes the jacket's lining at the
# back of each shoulder by 0.12 mm, under the jacket (23): left as it is while an MD jacket is tried (the jacket's
# review/audit.md).
# The Marvelous Designer jacket (the outfit's jacket since 1.0.0.29, the user: "I want to go with the new jacket",
# 2026-12-07; it carries md_pieces) is clear of the crop top at rest: none.
# The body is the workbench's own: hello-owlie(-mdtest).blend wears HUM_F, hello-owlie-m.blend HUM_M (Body Type 2, stage E,
# 2026-12-08), each writing art/mesh/<body>.glb beside the other
BODY = next(o.name.split("_NKD_")[0] for o in bpy.data.objects if o.name.endswith("_NKD_Body_A_Mesh"))
MD_JACKET = "HO_Jacket" in bpy.data.objects and "md_pieces" in bpy.data.objects["HO_Jacket"]
# Body Type 2 (hello-owlie-m.blend, 2026-12-08): the same two joints, fewer pairs as refitted: button shank 82, eye pins 150
TOP_J = {"HUM_F": 320, "HUM_M": 232}[BODY]
JOINTS = {"boots": ({"Body": 136}, {}), "top": ({"Body": TOP_J}, {}),
          "jacket": ({"Body": TOP_J}, {} if MD_JACKET else {("Body", "Jacket"): 23})}
for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="HO_Export", joints=JOINTS[key])
