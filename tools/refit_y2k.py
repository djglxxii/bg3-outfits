"""Y2K Street Outfit on another body: carry the finished Body Type 1 pieces through the body map (2026-12-15).

Writes reference/game/workbench/y2k-<body>.blend; the Body Type 1 workbench is never saved. The method and each option:
tools/refit_to_body.py and .claude/skills/bg3-outfit-blender/references/other-bodies.md. Mosh Pit's refit
(tools/refit_mosh_pit.py) is the recipe this follows: a knit top, denim with pockets and hardware, footwear.
How each piece moves (Body Type 3):
- the tee and the jeans follow the body's field, smoothed in space at 8 mm and pushed back out where smoothing pulled them
  in (--body-clear), as a tailor grades the same pattern up a size;
- the waistband and the belt loops keep their width (ribbons); the waistband rides the jeans, the loops ride waistband and
  jeans, the tab and the patch ride the waistband, the fly and both kinds of pocket ride the jeans, the cargo flaps ride
  their pockets;
- the button and the rivets keep their size (rigid), riding the tab, and the jeans and back pockets;
- the sneakers keep their soles (--foot); the laces ride the upper; the jeans' hems, which lie on the shoes, move with them;
- the jeans are untangled where the map's crotch slivers fold them (Mosh Pit's cutoffs: 20 pairs).
The waist chain and the glasses are not carried: the chain is rebuilt by its own recipe on the new body (its links keep
their size, so the chain grows longer), and the glasses are made in a wider size for the new body's heads
(tools/fit_y2k_glasses_body.py). Review renders: tools/render_y2k_refit.py, tools/render_y2k_glasses_heads.py.

  python tools/refit_y2k.py [HUM_FS]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
BODY = args[0] if args else "HUM_FS"
SUFFIX = {"HUM_FS": "fs"}[BODY]
WB = ROOT / "reference/game/workbench"
SRC, OUT = WB / "y2k.blend", WB / f"y2k-{SUFFIX}.blend"
BLENDER = [str(ROOT / "tools/bin/blender.cmd"), "--background"]
CARRIERS = ("Y2K_Waistband:Y2K_Jeans,Y2K_WaistTab:Y2K_Waistband,Y2K_Patch:Y2K_Waistband,Y2K_Fly:Y2K_Jeans,"
            "Y2K_BackPockets:Y2K_Jeans,Y2K_CargoPockets:Y2K_Jeans,Y2K_CargoFlaps:Y2K_CargoPockets,"
            "Y2K_FrontLoops:Y2K_Waistband+Y2K_Jeans,Y2K_SideLoops:Y2K_Waistband+Y2K_Jeans,Y2K_BackLoop:Y2K_Waistband+Y2K_Jeans,"
            "Y2K_Button:Y2K_WaistTab,Y2K_Rivets:Y2K_Jeans+Y2K_BackPockets,Y2K_SneakerLaces:Y2K_SneakerUpper")
subprocess.run(BLENDER + [str(SRC), "--python-exit-code", "1", "--python", str(ROOT / "tools/refit_to_body.py"), "--",
                          f"--map={ROOT / 'reference/game/bodies' / f'map_HUM_F_{BODY}.npz'}",
                          f"--target={ROOT / 'reference/game/bodies' / BODY / f'{BODY}_reference.blend'}", f"--body={BODY}",
                          "--collections=Y2K_TeeItem,Y2K_JeansItem,Y2K_Sneakers",
                          "--rigid=Y2K_Button,Y2K_Rivets",
                          "--spatial=Y2K_TeeItem:0.008,Y2K_JeansItem:0.008", "--body-clear=Y2K_TeeItem,Y2K_JeansItem",
                          "--ribbons=Y2K_Waistband,Y2K_FrontLoops,Y2K_SideLoops,Y2K_BackLoop", f"--carriers={CARRIERS}",
                          # the jeans' stacked hems lie on the sneakers, so below the ankle they take the shoe's transform:
                          # carried by the body's field they crossed the larger sneakers (Jeans x Upper 231 pairs, x Laces 128).
                          # The blend starts at 0.15 m: from 0.10 m it turned the upper's collar over on itself (40 pairs)
                          "--foot=Y2K_Sneakers:Y2K_SneakerSole,Y2K_JeansItem:Y2K_SneakerSole", "--foot-blend=0.15,0.22",
                          "--untangle=Y2K_Jeans,Y2K_CargoPockets",
                          f"--out={OUT}", f"--report={ROOT / 'projects/y2k/review' / f'refit-{SUFFIX}.json'}"], check=True)
# Strong tieflings (Karlach) wear this mesh over their own skin, with a ridge up the lower spine (Mosh Pit's top clipped
# there, 1.0.0.14): both items keep their gap over that body too (tools/clear_second_body.py). For the jeans, what they
# hide (Thighs, 185) and the tail's root are left out: the tail comes through there, as it does through Body Type 1's
# jeans on tieflings, which passed in game (TIF_F's root stands 40 mm inside those jeans). Left in at 20 mm outside the
# human body, the root pushed the seat out 44 mm; at 10 mm the rest moves 2.9 mm at most.
SECOND = {"HUM_FS": "TIF_FS"}.get(BODY)
if SECOND:
    JEANS = ("Y2K_Jeans,Y2K_Waistband,Y2K_WaistTab,Y2K_Fly,Y2K_BackPockets,Y2K_CargoPockets,Y2K_CargoFlaps,Y2K_FrontLoops,"
             "Y2K_SideLoops,Y2K_BackLoop,Y2K_Patch,Y2K_Button,Y2K_Rivets")
    for extra in (["--pieces=Y2K_Tee", "--sigma=0.02"],
                  [f"--pieces={JEANS}", "--sigma=0.015", "--hidden=185", "--hidden-outside=0.010"]):
        subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/clear_second_body.py"), "--",
                                  f"--body={ROOT / 'reference/game/bodies' / SECOND / f'{SECOND}_NKD_Body_A.gltf'}",
                                  *extra, "--save"], check=True)
    # that push moved the jeans' top edge more than the waistband over it, at the back (4 crossing pairs): the waistband
    # and what rides on it take back their Body Type 1 gaps over the jeans
    subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/keep_layer_clear.py"), "--",
                              f"--source={SRC}", "--under=Y2K_Jeans", "--over=Y2K_Waistband",
                              "--riders=Y2K_WaistTab,Y2K_Patch,Y2K_FrontLoops,Y2K_SideLoops,Y2K_BackLoop,Y2K_Button",
                              "--rigid=Y2K_Button", "--save"], check=True)
# Body Type 3's own pattern change, from the in-game check on Karlach: a taller rise (the hidden hips showed above the
# waistband); fuller sleeve caps for her shoulder plates are an option there, off (tools/regrade_y2k_fs.py)
if BODY == "HUM_FS":
    subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/regrade_y2k_fs.py"), "--",
                              "--save"], check=True)
    # the grade closes the waistband onto the jeans by up to 0.18 mm (6 crossing pairs at rest): the gaps again
    subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/keep_layer_clear.py"), "--",
                              f"--source={SRC}", "--under=Y2K_Jeans", "--over=Y2K_Waistband",
                              "--riders=Y2K_WaistTab,Y2K_Patch,Y2K_FrontLoops,Y2K_SideLoops,Y2K_BackLoop,Y2K_Button",
                              "--rigid=Y2K_Button", "--save"], check=True)
# the waist chain by its own recipe on the new body and the carried waistband: the same strand, twist and rise, so its
# links keep their size and the chain grows longer (Body Type 1: 689 mm, 86 twists)
second = [f"--second={ROOT / 'reference/game/bodies' / SECOND / f'{SECOND}_NKD_Body_A.gltf'}"] if SECOND else []
subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/create_y2k_accessories.py"), "--",
                          f"--body={BODY}", "--chain-only", *second, "--save"], check=True)
# the glasses: the same pair in a wider size, on the new body's heads (tools/fit_y2k_glasses_body.py)
subprocess.run(BLENDER + [str(OUT), "--python-exit-code", "1", "--python", str(ROOT / "tools/fit_y2k_glasses_body.py"), "--",
                          f"--body={BODY}", "--save"], check=True)
print("OUT", OUT)
