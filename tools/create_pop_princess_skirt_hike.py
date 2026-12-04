"""Pop Princess Peekaboo test (2026-12-03): the pieces of the two hiked-skirt test items, built into the workbench.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_skirt_hike.py -- [--save]

The user picked two back heights from projects/pop-princess/review/skirt-hike-v1.png: "make two, 0.96 and 0.99, and build
the test". Each skirt is tools/create_pop_princess_skirt.py --hem-back=<z> (the hem one tilted plane, the front at 0.88),
in its own collection for its own export; the briefs are tools/create_pop_princess_briefs.py --strip-top=1.08 (the
thong's back strip kept up the cleft, under both hems), shared by both items and checked against the higher hem. The
tee is the Peekaboo item's PP_Top, unchanged. Weights: tools/skin_pop_princess_clothes.py --skirts=... --only=skirt;
UVs: tools/uv_pop_princess_skirt_hike.py.
"""
import runpy
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BACKS = (0.96, 0.99)
STRIP_TOP = 1.08
argv = list(sys.argv)
for b in BACKS:
    name = f"PP_SkirtHike{round(b * 1000)}"
    sys.argv = ["blender", "--", f"--hem-back={b}", f"--name={name}", f"--coll={name}Item"]
    runpy.run_path(str(ROOT / "tools/create_pop_princess_skirt.py"), run_name="__main__")
sys.argv = ["blender", "--", f"--strip-top={STRIP_TOP}", "--name=PP_BriefsHike", "--coll=PP_BriefsHikeItem",
            f"--skirt=PP_SkirtHike{round(max(BACKS) * 1000)}"]
runpy.run_path(str(ROOT / "tools/create_pop_princess_briefs.py"), run_name="__main__")
sys.argv = argv
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
