"""Mosh Pit stage 3c, step 2: the five chest pins on the crop top (HUM_F, camp body item, projects/mosh-pit-top).

Runs tools/create_mosh_pit_top.py (step 1) and adds the pins of spec.md item 2 (plan §4.1). Sizes and centres are the
spec's, centres given on the front rest sheet as distance from the centre line (her left +x) and height over the
bare sole; each is cast onto the top from the front:
- her left: the yellow circled-A badge, 7.1 cm, at L9.6 / 142.4: a tin button whose printed face rolls over its edge
  (badge art 22: a lighter ring 6 mm in from the edge) [spec; art 22];
- her right: three dark enamel pins with pewter rims, 2.9 at R8.5 / 145.0, 2.2 at R10.3 / 141.7, 3.3 at R9.7 / 138.7,
  and the 3.7 colour pin at R5.7 / 141.5 [spec]. Their rims, read off art 22 at 100 px a cm: a 1.4-1.5 mm metal band
  and a light inner bevel, 2.4, 2.0, 2.9 and 1.5 mm in all.
About 2.5 mm thick [spec: "about 0.25 cm thick"]: the rims' crowns stand 2.5 mm over the back, the enamel faces dome
0.35 mm and the button's 0.25 mm [mine]. The pin backs are behind the cloth [spec: "concealed"]: not modelled.

The cloth under the badge falls 12 mm away under its sides (her breast's curve across, 52 mm round): a flat disc
would stand that far off at both edges. Each pin's back follows a smooth surface fitted to the cloth under it
(meshlib.badge, bend 1) [mine]; --bend-a=0 builds the badge flat for comparison. The pins are rigid in poses (plan §6,
weights averaged from the top under each, stage 4).

Objects in MP_Top, material MP_Top, face attribute MP_Region: MP_Pins (faces: badge 48, upper 49, small 50,
lower 51, colour 52; the four enamel pins' rims 53; every pin's wall 54).

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_pins.py -- [--save] [--bend-a=1] [--axis-a=front]
"""
import json
import runpy
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
sys.argv = ["blender", "--"] + [a for a in ARGS if a != "--save" and not a.startswith(("--bend-a", "--axis-a"))]
T = runpy.run_path(str(ROOT / "tools/create_mosh_pit_top.py"))
T0 = time.time()
MM, H0 = ml.MM, T["H0"]
COLL, MAT, ATTR = T["COLL"], T["MAT"], T["ATTR"]
REVIEW = ROOT / "projects/mosh-pit-top/review"
TAGS = dict(badge=48, upper=49, small=50, lower=51, colour=52, rim=53, wall=54)
report = {}

# ------------------------------------------------------------------------------------------------ design
# name, x mm (her left +), height mm over the bare sole, diameter mm, rim width mm [spec; art 22]
PINS = [("badge", 96.0, 1424.0, 71.0, None),
        ("upper", -85.0, 1450.0, 29.0, 2.4),
        ("small", -103.0, 1417.0, 22.0, 2.0),
        ("lower", -97.0, 1387.0, 33.0, 2.9),
        ("colour", -57.0, 1415.0, 37.0, 1.5)]
BEND_A = float(OPT.get("bend-a", 1.0))
AXIS_A = (0.0, 1.0, 0.0) if OPT.get("axis-a") == "front" else None   # --axis-a=front: the badge faces the front view
# the button: its face rolls over the edge, 6 mm in (art 22) [mine: the curl's shape]
BUTTON = [(0.0, 0.8), (0.4, 1.6), (1.2, 2.15), (2.5, 2.4), (4.0, 2.5), (6.0, 2.55)]


def enamel(rim):
    """A pewter rim with a rounded crown 2.5 mm up and a bevel down to the enamel at `rim` mm in [mine]."""
    return [(0.0, 1.3), (0.3, 2.1), (0.7, 2.5), (1.1, 2.45), (rim, 2.05)]


TOP_TREE = ml.tree_any(*ml.world_mesh(T["obj"]))[0]
TOP_RAY = BVHTree.FromPolygons(*ml.world_mesh(T["obj"], triangles=True), all_triangles=True)
part = ml.Part()
report["pins"] = {}
for name, x, h, dia, rim in PINS:
    z = h / 1000 - H0
    c, n, _, _ = TOP_RAY.ray_cast(Vector((x * MM, 0.5, z)), Vector((0, -1, 0)))
    assert c is not None, name
    n = n if n.y > 0 else -n
    if rim is None:
        prof, dome, sides, grid, bend, ax = BUTTON, 0.25, 72, (16, 72), BEND_A, AXIS_A
    else:
        prof, dome, sides, grid, bend, ax = enamel(rim), 0.35, 40, (10, 40), 1.0, None
    vs, fs, band, axis, info = ml.badge([TOP_TREE], c, n, dia / 2 * MM, prof, dome_mm=dome, sides=sides, grid=grid,
                                        bend=bend, axis=ax, above=0.04 if ax is None else 0.08,
                                        below=0.04 if ax is None else 0.08)
    tags = [TAGS["wall"] if b == 0 else (TAGS[name] if (rim is None or b >= len(prof)) else TAGS["rim"]) for b in band]
    part.add(vs, fs, tags)
    info.update(centre=(round(c.x * 1000, 1), round(c.y * 1000, 1), round((c.z + H0) * 1000, 1)),
                axis=tuple(round(a, 3) for a in axis), bend=bend, verts=len(vs), faces=len(fs))
    report["pins"][name] = info
    print("OUT pin %-6s %4.1f cm at (%.1f, %.1f, h %.1f) axis (%.2f, %.2f, %.2f): cloth under the rim %s mm, back fit"
          " rms %.2f raised %.2f, wall %s mm" % (name, dia / 10, *info["centre"], *axis, info["cloth_under_rim_mm"],
                                                 info["back_fit_rms_mm"], info["back_raised_mm"], info["wall_mm"]))

obj, tris = ml.make_object("MP_Pins", part, COLL, MAT, tag_attr=ATTR)
report["tris"] = tris
print("OUT pins: verts", len(part.verts), "tris", tris)

# ================================================================================================ gate
me = {"MP_Pins": ml.world_mesh(obj, triangles=True), "MP_CropTop": T["me"]["MP_CropTop"]}
own, between = ml.crossings(me, against=["MP_Pins"])
t_pins = BVHTree.FromPolygons(*me["MP_Pins"], all_triangles=True)
report["crossings_self"] = own["MP_Pins"]
report["crossings_between"] = {"%s/%s" % k: v for k, v in between.items()}
report["crossing_the_body"] = len(t_pins.overlap(T["SKIN"]))
print("OUT self crossings", own["MP_Pins"], "with the top", report["crossings_between"], "crossing the body",
      report["crossing_the_body"])
# how far each pin's wall foot stands off the cloth, along the pin's axis (it should be the lift)
PV = np.array(me["MP_Pins"][0])
off = []
for v in PV:
    loc, _, _, d = TOP_RAY.find_nearest(Vector(v))
    off.append(d * 1000)
report["nearest_cloth_mm"] = dict(min=round(float(np.min(off)), 3), median=round(float(np.median(off)), 3))
print("OUT pin vertices off the cloth mm: min %.3f median %.2f" % (np.min(off), np.median(off)))
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / OPT.get("report-pins", "stage3c-pins.json")).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
print("OUT seconds", report["seconds"])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
