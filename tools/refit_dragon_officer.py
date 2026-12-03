"""Dragon Officer Outfit on another body: carry the finished Body Type 1 pieces through the body map (2026-12-03).

Writes reference/game/workbench/dragon-officer-<body>.blend; the Body Type 1 workbench is never saved. The method and
each option: tools/refit_to_body.py and .claude/skills/bg3-outfit-blender/references/other-bodies.md. How each piece
moves (Body Type 3, first carry):
- the dress (cut from Larian's doublet) follows the body's field, smoothed in space over the whole tunic at 8 mm and
  pushed back out where smoothing pulled it in (--body-clear);
- the belt and hip strap keep their width (ribbons), riding the dress; the pauldrons ride the dress;
- the buckle, studs, rings, keepers and vial keep their size (rigid), riding their strap (the studs ride the belt and the
  hip strap both, each the nearer: about twenty are on the hip strap; carried by the belt alone, one went 6 mm through the
  strap); the ring, its keeper and the vial are then seated on the hip strap as one cluster
  (tools/seat_hardware_clusters.py: they crossed each other in 102 face pairs as carried);
- the boots take the foot rule (sole and 4 cm heel kept); cuff, eyelets and laces ride the upper; the reshaped leg
  inside them is carried with them (its own Body Type 3 skin piece is cut afterwards from this carry:
  tools/skin_pieces_on_body.py), and so is the thighs' piece;
- weights again on the new body (skin_dragon_officer_tunic.py --body=: Larian's own weights for that body's doublet;
  skin_dragon_officer_boots.py);
- for strong tieflings (Karlach), who wear this mesh over their own body: the tunic keeps its gap over that body too
  (tools/clear_second_body.py), leaving out what the tunic hides (Thighs) and the tail's root, which the tail comes
  through as on Body Type 1.

  python tools/refit_dragon_officer.py [HUM_FS]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BODY = sys.argv[1] if len(sys.argv) > 1 else "HUM_FS"
SUFFIX = {"HUM_FS": "fs"}[BODY]
WB = ROOT / "reference/game/workbench"
SRC, OUT = WB / "dragon-officer.blend", WB / f"dragon-officer-{SUFFIX}.blend"
BLENDER = [str(ROOT / "tools/bin/blender.cmd"), "--background"]
CARRIERS = ("DO_Belt:DO_Dress,DO_HipStrap:DO_Dress,DO_Pauldrons:DO_Dress,DO_Buckle:DO_Belt,DO_Studs:DO_Belt+DO_HipStrap,"
            "DO_RingKeepers:DO_HipStrap,DO_Rings:DO_HipStrap,DO_VialL:DO_HipStrap,"
            "DO_BootCuff:DO_BootUpper,DO_BootEyelets:DO_BootUpper,DO_BootLaces:DO_BootUpper")
subprocess.run(BLENDER + [str(SRC), "--python-exit-code", "1", "--python", str(ROOT / "tools/refit_to_body.py"), "--",
                          f"--map={ROOT / 'reference/game/bodies' / f'map_HUM_F_{BODY}.npz'}",
                          f"--target={ROOT / 'reference/game/bodies' / BODY / f'{BODY}_reference.blend'}", f"--body={BODY}",
                          "--collections=DO_Tunic,DO_BootsItem",
                          "--rigid=DO_Buckle,DO_Studs,DO_Rings,DO_RingKeepers,DO_VialL",
                          "--spatial=DO_Tunic:0.008", "--body-clear=DO_Tunic",
                          "--ribbons=DO_Belt,DO_HipStrap", f"--carriers={CARRIERS}",
                          "--foot=DO_BootsItem:DO_BootSole", "--drop=DO_Thigh_Skin", f"--out={OUT}",
                          f"--report={ROOT / 'projects/dragon-officer/review' / f'refit-{SUFFIX}.json'}"], check=True)
WBARGS = BLENDER + [str(OUT), "--python-exit-code", "1", "--python"]
SRC_ARG, MAP_ARG = f"--source={SRC}", f"--map={ROOT / 'reference/game/bodies' / f'map_HUM_F_{BODY}.npz'}"
subprocess.run(WBARGS + [str(ROOT / "tools/seat_hardware_clusters.py"), "--", SRC_ARG, "--parts=DO_Rings,DO_RingKeepers,DO_VialL",
                         "--on=DO_HipStrap", "--clear=DO_HipStrap,DO_Dress,DO_Belt", "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/skin_pieces_on_body.py"), "--", SRC_ARG, MAP_ARG, "--piece=DO_Leg_Skin",
                         "--collection=DO_BootsItem", "--regions=36,15", "--keep-below=0.46", "--free-above=0.53",
                         "--rigid=0.40,0.48", "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/skin_pieces_on_body.py"), "--", SRC_ARG, MAP_ARG, "--piece=DO_Thigh_Skin",
                         "--collection=DO_Tunic", "--regions=185", "--cut=0.95", "--save"], check=True)
SECOND = {"HUM_FS": "TIF_FS"}.get(BODY)
if SECOND:
    subprocess.run(WBARGS + [str(ROOT / "tools/clear_second_body.py"), "--",
                             f"--body={ROOT / 'reference/game/bodies' / SECOND / f'{SECOND}_NKD_Body_A.gltf'}",
                             "--pieces=DO_Dress,DO_Belt,DO_HipStrap,DO_Pauldrons,DO_Buckle,DO_Studs,DO_Rings,DO_RingKeepers,DO_VialL",
                             "--sigma=0.015", "--hidden=185", "--hidden-outside=0.020", "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/skin_dragon_officer_tunic.py"), "--", f"--body={BODY}", "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/skin_dragon_officer_boots.py"), "--", "--save"], check=True)
print("OUT", OUT)
