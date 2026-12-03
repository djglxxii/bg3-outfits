"""Dragon Officer Outfit, stage 7: export each item as one skinned GLB (HUM_F). A fork of tools/export_harlequin.py.

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py). The workbench is never saved. Then
tools/make_lods.py gives each item its distance versions.
- The tunic (projects/dragon-officer-tunic): the dress with its edge cord, belt, buckle, hip strap, rings in their keepers, a vial, studs and
  pauldrons, one mesh. The dress is cut from Larian's HUM_F_CLT_Doublet_Rich_A, so this GLB holds an edited Larian mesh and
  is not in Git (.gitignore; AGENTS.md). Larian's doublet crosses itself at rest where each sleeve runs through the body
  wall at the armhole: OWN_TUNIC pairs, counted by tools/create_dragon_officer_dress_details.py, pass as by design.
- The boots (projects/dragon-officer-boots): upper, sole, cuff, eyelets and laces as one mesh, and the reshaped lower leg
  (DO_Leg_Skin) as the Skin mesh on the wearer's own skin (art/material.json skin_suffix).

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/export_dragon_officer.py -- [--item tunic|boots]
  blender.cmd --background reference/game/workbench/dragon-officer-fs.blend ... -- --body HUM_FS
      (a refitted body: tools/refit_dragon_officer.py; Larian's doublet crosses itself there 495 times at rest, the same
      armhole and collar zone, 10 more than on Body Type 1)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = ARGS[ARGS.index("--body") + 1] if "--body" in ARGS else "HUM_F"
OWN_TUNIC = int(ARGS[ARGS.index("--own") + 1]) if "--own" in ARGS else {"HUM_F": 485, "HUM_FS": 495}[BODY]
ITEMS = {
    "tunic": ("dragon-officer-tunic", ("DO_Tunic",),
              [("Body", ["DO_Dress", "DO_Belt", "DO_Buckle", "DO_HipStrap", "DO_Rings", "DO_RingKeepers", "DO_Studs", "DO_VialL", "DO_Pauldrons"]), ("Skin", ["DO_Thigh_Skin"])],
              ({"Body": OWN_TUNIC}, {})),
    "boots": ("dragon-officer-boots", ("DO_BootsItem",),
              [("Body", ["DO_BootUpper", "DO_BootSole", "DO_BootCuff", "DO_BootEyelets", "DO_BootLaces"]), ("Skin", ["DO_Leg_Skin"])], ({}, {})),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")
for key, (slug, collections, meshes, joints) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="DO_Export", joints=joints)
