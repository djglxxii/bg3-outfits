"""Aerobics Instructor Outfit: item-alone reference renders for the inventory icon art. Never saves.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/render_aerobics_icon_refs.py -- [--item=leotard|footwear|sweatbands|headband|wristbands] [--size=1024]
      [--samples=96] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 preview maps (the dye-mixed
defaults), in the view the icon brief asks for (projects/aerobics/icon-brief.md): a gentle three-quarter view from
slightly above and in front, a soft upper-left key light and a faint cool rim light, the subject filling about 92% of
the square. The renders go to projects/<slug>/review/icon-reference.png, with a 64 px copy beside it
(icon-reference-64.png) to judge readability at inventory size; --out=<dir> sends them there as icon-<item>.png
instead. They are references for an image model, not the icons.

The sweatbands sit far apart on the body (on the head and at the wrists), so they are arranged as a set is shown: the
headband lying as it is worn, ring level, and the two wristbands standing upright in front of it. They are copies of
the rest-pose meshes, moved and turned whole; nothing is reshaped.

The pictures are not flipped: the references the icons were made from weren't, though the workbench is mirror-handed
(left and right are swapped in them, compared with the game).
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))

# item: (project slug, texture preview folder, pieces, view direction from the subject)
ITEMS = {
    "leotard": ("aerobics-leotard", "build-aerobics-tex", ["AER_Leotard", "AER_Belt", "AER_Buckle", "AER_Slider"],
                (0.55, 1.0, 0.18)),
    "footwear": ("aerobics-footwear", "build-aerobics-footwear-tex",
                 ["AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings", "AER_SneakerEyelets",
                  "AER_SneakerLaces", "AER_SneakerTongue", "AER_LegWarmer"], (0.75, 1.0, 0.45)),
    "sweatbands": ("aerobics-sweatbands", "build-aerobics-sweatbands-tex", ["AER_Headband", "AER_Wristband"],
                   (0.45, 1.0, 1.1)),
    # the same pieces as items of their own (2026-11-29): the headband as in the set, the wristbands side by side
    "headband": ("aerobics-headband", "build-aerobics-sweatbands-tex", ["AER_Headband"], (0.45, 1.0, 1.1)),
    "wristbands": ("aerobics-wristbands", "build-aerobics-sweatbands-tex", ["AER_Wristband"], (0.45, 1.0, 0.7)),
}
# the wristbands in front of the headband [mine]: (side, x, y) of each band's base centre, m, from the headband's
# centre on the table, clear of its front edge; the forearm's elbow end down
SET_LAYOUT = (("L", -0.045, 0.175), ("R", 0.050, 0.150))
# the wristbands on their own: the set's two places, centred [mine]
PAIR_LAYOUT = (("L", -0.0475, 0.0125), ("R", 0.0475, -0.0125))

rig = bpy.data.objects["Armature"]


def stand(obj, x, y):
    """Put a piece's base centre at (x, y) on the table (z 0)."""
    P = ir.points([obj])
    base = Vector(((P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 1].min() + P[:, 1].max()) / 2, P[:, 2].min()))
    ir.move([obj], Matrix.Translation(Vector((x, y, 0)) - base))


def headband():
    """The headband level on the table."""
    hb = ir.still(bpy.data.objects["AER_Headband"])
    P = ir.points([hb])
    # worn, its front sits higher than its back (the forehead line); level it on the table, turned whole about x
    front, back = P[P[:, 1] > P[:, 1].max() - 0.02], P[P[:, 1] < P[:, 1].min() + 0.02]
    tilt = np.arctan2(front[:, 2].mean() - back[:, 2].mean(), front[:, 1].mean() - back[:, 1].mean())
    ir.move([hb], Matrix.Rotation(-float(tilt), 4, "X"))
    stand(hb, 0, 0)
    print("OUT headband levelled by", round(float(np.degrees(tilt)), 1), "deg")
    return hb


def wristbands(layout):
    """The two wristbands upright, the forearm's elbow end down, at `layout`'s (side, x, y)."""
    out = []
    for side, x, y in layout:
        wb = ir.still(bpy.data.objects["AER_Wristband"],
                      keep=(lambda c: c.x > 0) if side == "L" else (lambda c: c.x < 0))
        wrist = rig.matrix_world @ rig.data.bones[f"Wrist_{side}"].head_local
        elbow = rig.matrix_world @ rig.data.bones[f"Elbow_{side}"].head_local
        axis = (wrist - elbow).normalized()                       # toward the hand: turned to point up
        turn = axis.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
        ir.move([wb], turn @ Matrix.Translation(-wrist))
        stand(wb, x, y)
        out.append(wb)
    return out


def sweatband_set():
    """The headband level on the table and the two wristbands upright in front of it."""
    return [headband()] + wristbands(SET_LAYOUT)


ARRANGE = {"sweatbands": sweatband_set, "headband": lambda: [headband()], "wristbands": lambda: wristbands(PAIR_LAYOUT)}


cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 96)))
for key, (slug, cache, names, direction) in ITEMS.items():
    if OPTS.get("item") not in (None, key):
        continue
    objs = ARRANGE[key]() if key in ARRANGE else [ir.still(bpy.data.objects[n]) for n in names]
    ir.paint(objs, ir.preview_material(f"AER_IconRef_{key}", ROOT / "reference/game/workbench" / cache,
                                       pm=ROOT / "projects" / slug / "art/textures/PM.png"))
    out = (Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS
           else ROOT / "projects" / slug / "review/icon-reference.png")
    print("OUT", key, out, ir.render(objs, cam, direction, out, flip=False))
    for o in objs:
        bpy.data.objects.remove(o)
