"""Mosh Pit Outfit on another body: carry the finished Body Type 1 pieces through the body map, seat the arm buckle, and
clear the top of the strong tiefling's spine.

Writes reference/game/workbench/mosh-pit-<body>.blend; the Body Type 1 workbench is never saved. The method and each
option: tools/refit_to_body.py and .claude/skills/bg3-outfit-blender/references/other-bodies.md. Why each piece moves as
it does (Body Type 3, 2026-12-01):
- rigid, at their own size: the pins, the belt buckle, the arm buckle, the boot buckles;
- the bangles follow the wrist (rigid, they sat 1,307 vertices inside Body Type 3's thicker wrist);
- the fringe cards follow the hem and the pocket bags together (on the hem alone they crossed the bags, 48 pairs), and
  stay cloth (as rigid islands the whole fringe turned as one solid);
- the shorts are untangled (the map's crotch slivers folded them, 20 pairs);
- the arm strap is threaded through its buckle, so the buckle is seated on the strap again and the strap near it rides
  with it (tools/seat_rigid_parts.py: 226 crossing pairs to 0).

  python tools/refit_mosh_pit.py [HUM_FS]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BODY = sys.argv[1] if len(sys.argv) > 1 else "HUM_FS"
SUFFIX = {"HUM_FS": "fs"}[BODY]
WB = ROOT / "reference/game/workbench"
SRC, OUT = WB / "mosh-pit.blend", WB / f"mosh-pit-{SUFFIX}.blend"
BLENDER = [str(ROOT / "tools/bin/blender.cmd"), "--background"]
CARRIERS = ("MP_TopThreads:MP_CropTop,MP_Emblems:MP_CropTop,MP_Belt:MP_Cutoffs,MP_Buckle:MP_Belt,MP_Loops:MP_Belt+MP_Cutoffs,"
            "MP_Yoke:MP_Cutoffs,MP_BackPockets:MP_Cutoffs,MP_PocketEdges:MP_Cutoffs,MP_CoinPocket:MP_Cutoffs,MP_Fly:MP_Cutoffs,"
            "MP_RipThreads:MP_Cutoffs,MP_Fringe:MP_Cutoffs+MP_PocketBags,MP_BootStraps:MP_BootUpper,"
            "MP_BootBuckles:MP_BootStraps,MP_ArmBuckle:MP_ArmStrap")
subprocess.run(BLENDER + [str(SRC), "--python-exit-code", "1", "--python", str(ROOT / "tools/refit_to_body.py"), "--",
                          f"--map={ROOT / 'reference/game/bodies' / f'map_HUM_F_{BODY}.npz'}",
                          f"--target={ROOT / 'reference/game/bodies' / BODY / f'{BODY}_reference.blend'}", f"--body={BODY}",
                          "--collections=MP_Top,MP_Boots,MP_Wraps",
                          "--rigid=MP_Emblems,MP_Buckle,MP_ArmBuckle,MP_BootBuckles",
                          "--spatial=MP_Top:0.008,MP_Wraps:0.008", "--body-clear=MP_Top,MP_Wraps",
                          "--ribbons=MP_Belt,MP_Loops,MP_ThighTapes,MP_ArmStrap,MP_BootStraps", f"--carriers={CARRIERS}",
                          "--foot=MP_Boots:MP_BootSole", "--untangle=MP_Cutoffs,MP_Bangles",
                          "--drop=v1_MP_Cutoffs,v1_MP_Top,v1_MP_Wraps,v1_MP_Boots,MP_Flat", f"--out={OUT}",
                          f"--report={ROOT / 'projects/mosh-pit/review' / f'refit-{SUFFIX}.json'}"], check=True)
subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/seat_rigid_parts.py"), "--",
                          f"--source={SRC}", "--parts=MP_ArmBuckle", "--on=MP_ArmStrap", "--near=0.002",
                          "--ride=MP_ArmStrap:0.004,0.030", "--save"], check=True)
# Strong tieflings (Karlach) wear this mesh over their own skin, which has a ridge up the lower spine that the human
# body lacks: the top keeps its gap over that body too (tools/clear_second_body.py; in game on 1.0.0.14 her back came
# through the top's lower back).
SECOND = {"HUM_FS": "TIF_FS"}.get(BODY)
if SECOND:
    # ...and so do the arm pieces: her arm is up to 6 mm fuller and her hand differs ("as if they are a bit too small",
    # the user on 1.0.0.15). The glove's field is 3 mm wide, less than a finger; her claw tips still show at its fingertips.
    for pieces, sigma in (("MP_CropTop,MP_TopThreads", "0.02"), ("MP_Glove", "0.003"),
                          ("MP_ArmStrap,MP_ArmBuckle,MP_ArmWrapDark,MP_ArmWrapLight,MP_Bracelets,MP_Bangles", "0.01")):
        subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/clear_second_body.py"), "--",
                                  f"--body={ROOT / 'reference/game/bodies' / SECOND / f'{SECOND}_NKD_Body_A.gltf'}",
                                  f"--pieces={pieces}", f"--sigma={sigma}", "--save"], check=True)
print("OUT", OUT)
