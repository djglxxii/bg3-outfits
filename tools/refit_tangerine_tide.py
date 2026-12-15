"""Tangerine Tide Outfit on another body: carry the finished Body Type 1 pieces through the body map (2026-12-15).

Writes reference/game/workbench/tangerine-tide-<body>.blend; the Body Type 1 workbench is never saved. Method and options:
tools/refit_to_body.py and .claude/skills/bg3-outfit-blender/references/other-bodies.md. How each piece moves (Body Type 3):
- the skirt and the briefs under it follow the body's field, smoothed in space at 8 mm and pushed back out where
  smoothing pulled them in (--body-clear); the briefs are linked into the skirt's collection for the carry
  (tools/refit_tangerine_tide_link.py), as they ship with the skirt;
- the belt keeps its width (ribbon) riding the skirt; the loops ride belt and skirt both; the buckle rides the belt;
  the ring tabs ride the skirt; the rings keep their size (rigid) riding their tabs, and the buckle keeps its size;
- the tee (TT_ClothesItem) follows the field the same way, when asked for with --tee.
Weights: the skirt again on the new body (skin_tangerine_tide_clothes.py --body=), the briefs from the skirt
(skin_tangerine_tide_briefs.py), the rings and belt from the skirt as their scripts make them.

  python tools/refit_tangerine_tide.py [HUM_FS] [--tee]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
BODY = args[0] if args else "HUM_FS"
SUFFIX = {"HUM_FS": "fs"}[BODY]
WB = ROOT / "reference/game/workbench"
SRC, OUT = WB / "tangerine-tide-copper-study.blend", WB / f"tangerine-tide-{SUFFIX}.blend"
BLENDER = [str(ROOT / "tools/bin/blender.cmd"), "--background"]
cols = "TT_SkirtItem,TT_ClothesItem" if "--tee" in sys.argv else "TT_SkirtItem"
spatial = "TT_SkirtItem:0.008" + (",TT_ClothesItem:0.008" if "--tee" in sys.argv else "")
RIBBONS = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--ribbons=")), "TT_Belt,TT_Skirt:70")   # the waistband keeps its width: carried with the field it grew from 31 to 56 mm
CARRIERS = ("TT_Belt:TT_Skirt,TT_BeltLoops:TT_Belt+TT_Skirt,TT_Buckle:TT_Belt,TT_RingTabs:TT_Skirt,TT_Rings:TT_RingTabs")
subprocess.run(BLENDER + [str(SRC), "--python-exit-code", "1",
                          "--python", str(ROOT / "tools/refit_tangerine_tide_link.py"),
                          "--python", str(ROOT / "tools/refit_to_body.py"), "--",
                          f"--map={ROOT / 'reference/game/bodies' / f'map_HUM_F_{BODY}.npz'}",
                          f"--target={ROOT / 'reference/game/bodies' / BODY / f'{BODY}_reference.blend'}", f"--body={BODY}",
                          f"--collections={cols}", "--rigid=TT_Rings,TT_Buckle",
                          f"--spatial={spatial}", f"--body-clear={cols}",
                          f"--ribbons={RIBBONS}", f"--carriers={CARRIERS}",
                          "--drop=Study_Skirt,Study_Tee,Study_BootSole,Study_BootUpper",
                          f"--out={OUT}",
                          f"--report={ROOT / 'projects/tangerine-tide-clothes/review' / f'refit-{SUFFIX}.json'}"], check=True)
WBARGS = BLENDER + [str(OUT), "--python-exit-code", "1", "--python"]
BODY_OBJ = f"--body-obj={BODY}_NKD_Body_A_Mesh"
# the skirt is graded to the new body by its own recipe, as a maker would re-cut it (2026-12-15): carried, its pleat lines
# bowed with Body Type 3's contours (fresh-eyes review; projects/tangerine-tide-skirt/review/fs-skirt2/compare-bt1-bt3.png)
# and its waistband followed her pelvis (it needed tools/level_tangerine_tide_band.py, no longer run). Same layout as Body
# Type 1's, so its UVs are copied below
subprocess.run(WBARGS + [str(ROOT / "tools/create_tangerine_tide_skirt.py"), "--", f"--body={BODY}", "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/copy_tangerine_tide_uvs.py"), "--", "--save"], check=True)   # its TT_Region, read below
# weights again on the new body: the skirt by its own recipe (pleats turn with the thigh from the same place on the skirt,
# heights mapped to the carried skirt), then the briefs under it take the skirt's; carried from Body Type 1 the outer
# leather met the body in every idle frame (Body Type 1: none)
subprocess.run(WBARGS + [str(ROOT / "tools/skin_tangerine_tide_clothes.py"), "--", f"--body={BODY}", "--skirt-only", "--save"], check=True)
if "--tee" in sys.argv:   # the tee weighted on the new body by its own recipe (skinlib.fitted_top_weights)
    subprocess.run(WBARGS + [str(ROOT / "tools/skin_tangerine_tide_clothes.py"), "--", f"--body={BODY}", "--tee-only", "--save"], check=True)
# the briefs refitted under the levelled skirt (2.5 mm inside its leather, 1.2 off the skin), as on Body Type 1
subprocess.run(WBARGS + [str(ROOT / "tools/fit_tangerine_tide_briefs_under.py"), "--", BODY_OBJ, "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/skin_tangerine_tide_briefs.py"), "--", "--save"], check=True)
# the rings and the belt are rebuilt on the carried skirt by their own scripts, raised to its waistband (DZ: the band's
# seam and centre minus Body Type 1's 1.124 and 1.1395): carried as solids they crossed their tabs (358 face pairs)
# rings: the rings script's own placement on this skirt (its default angle and axis), raised by the band's 70 mm: 0
# crossings. Placed where Body Type 1's sit instead (axis mean, 71 degrees) their tabs crossed the pleats (154-162 face
# pairs, three tries); the painted wear left off round Body Type 1's rings is filled in the shared texture instead
# (fill_ring_holes in texture_tangerine_tide_clothes.py; the user, 2026-12-15, option 1)
DZ = {"HUM_FS": (0.070, 0.072)}[BODY]
subprocess.run(WBARGS + [str(ROOT / "tools/create_tangerine_tide_rings.py"), "--", BODY_OBJ, f"--dz={DZ[0]}", "--save"], check=True)
subprocess.run(WBARGS + [str(ROOT / "tools/create_tangerine_tide_belt.py"), "--", BODY_OBJ, f"--dz={DZ[1]}", "--save"], check=True)
# the rebuilt pieces take Body Type 1's UVs and region tags loop by loop (same topology), so one texture set serves both
subprocess.run(WBARGS + [str(ROOT / "tools/copy_tangerine_tide_uvs.py"), "--", "--save"], check=True)
