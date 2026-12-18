"""Y2K sunglasses on another body: the Body Type 1 pair made in a wider size and set on the new body's heads (2026-12-15).

The strong female heads (HUM/ELF/HEL/TIF_FS, 34 of them: tools/measure_y2k_heads.py --heads=.../heads-fs) are Body Type
1's heads made 1.107 times as wide (the pupils' spread and the head's width at the temples both, medians), at the same
depth and height. An optician would sell the same frame in a wider size, so the pair is scaled across (x) by that much
about the middle line: the lenses, bridge and the arms' spread grow by 10.7%, and the wire's 0.85 mm grows by 0.09 mm
across only. Then it is moved by the two sets' median pupils (31 mm forward, 189 mm up) and FORWARD mm further.
Measured on the shifted heads (create_y2k_accessories.py --heads=.../heads-fs-x1107.npz --per-head): with no extra
offset 31 of the 34 heads stand as Body Type 1's 31 do (front parts -3.7 mm at worst, Body Type 1's worst -3.3); Karlach
is at -5.8 and the two creator heads not remapped from Body Type 1's (HUM_FS_A, TIF_FS_A) at -8.9 and -10.4, at the
bridge and pads.

Reads the pair from the Body Type 1 workbench every run (so it can be rerun), writes it into the target workbench.

  blender.cmd --background reference/game/workbench/y2k-fs.blend --python-exit-code 1
      --python tools/fit_y2k_glasses_body.py -- --body=HUM_FS [--forward=3.0] [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OPT = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)
BODY = OPT.get("body", "HUM_FS")
WIDTH = {"HUM_FS": 1.107}[BODY]                       # the heads' width ratio [measured, medians]
HEADS = ROOT / "reference/game/workbench/build-y2k-accessories" / {"HUM_FS": "heads-fs.npz"}[BODY]
FORWARD = float(OPT.get("forward", 3.0)) * 0.001        # [mine]: see the docstring and projects/y2k/review/body-type-3
SRC = ROOT / "reference/game/workbench/y2k.blend"
PIECES = ("Y2K_GlassesFrame", "Y2K_GlassesLenses")

shift = np.load(HEADS)["shift"]                         # the heads' median pupil minus Body Type 1's (x stays 0)
with bpy.data.libraries.load(str(SRC)) as (src, dst):
    dst.meshes = list(PIECES)
for name, mesh in zip(PIECES, dst.meshes):
    obj = bpy.data.objects[name]
    co = np.array([v.co[:] for v in mesh.vertices])
    assert len(co) == len(obj.data.vertices), name     # same topology: UVs, tags and groups stay
    co[:, 0] *= WIDTH
    co[:, 1] += shift[1] + FORWARD
    co[:, 2] += shift[2]
    assert obj.matrix_world.is_identity if hasattr(obj.matrix_world, "is_identity") else True
    obj.data.vertices.foreach_set("co", co.ravel())
    obj.data.update()
    bpy.data.meshes.remove(mesh)
    print(f"OUT {name}: x {WIDTH}, moved ({shift[1] * 1000 + FORWARD * 1000:.1f}, {shift[2] * 1000:.1f}) mm (y, z)")
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
