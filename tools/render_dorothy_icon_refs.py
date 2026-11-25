"""Derethee (the Dorothy workshop): item-alone reference renders for inventory icon art. Never saves.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/render_dorothy_icon_refs.py -- [--item=outfit|boots|redboots] [--size=1024] [--samples=96]
      [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 preview maps, in the view the
icon brief asks for (projects/dorothy/icon-brief.md): a gentle three-quarter view from slightly above and in front, a
soft upper-left key light and a faint cool rim light, the subject filling about 92% of the square. The renders go to
projects/<slug>/review/icon-reference.png, with a 64 px copy beside it (icon-reference-64.png) to judge readability at
inventory size; --out=<dir> sends them there as icon-<item>.png instead. They are references for an image model, not
the icons.

The pictures are not flipped: the references the icons were made from weren't, though the workbench is mirror-handed
(left and right are swapped in them, compared with the game).
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))

OUTFIT = ["DOR_Stockings", "DOR_StockingBows", "DOR_Garters", "DOR_GarterHardware", "DOR_Shorts", "DOR_ShortsLace",
          "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle", "DOR_Buttons", "DOR_Corset", "DOR_CorsetLace", "DOR_Vest",
          "DOR_VestBows", "DOR_Studs"]
# item: (project slug, texture preview folder, pieces, view direction from the subject, z range kept in frame)
ITEMS = {
    "outfit": ("dorothy-outfit", "build-dorothy-outfit-tex", OUTFIT, (0.55, 1.0, 0.18), (0.56, 1.50)),
    "boots": ("dorothy-boots", "build-dorothy-tex",
              ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"],
              (0.75, 1.0, 0.45), None),
    "redboots": ("dorothy-red-boots", "build-dorothy-redboots-tex", ["DOR_RedBootUpper", "DOR_RedBootSole"],
                 (0.75, 1.0, 0.45), None),
}

cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 96)))
for key, (slug, cache, names, direction, zrange) in ITEMS.items():
    if OPTS.get("item") not in (None, key):
        continue
    objs = [ir.still(bpy.data.objects[n]) for n in names]
    ir.paint(objs, ir.preview_material(f"DOR_IconRef_{key}", ROOT / "reference/game/workbench" / cache,
                                       pm=ROOT / "projects" / slug / "art/textures/PM.png"))
    out = (Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS
           else ROOT / "projects" / slug / "review/icon-reference.png")
    print("OUT", key, out, ir.render(objs, cam, direction, out, flip=False, zrange=zrange))
    for o in objs:
        bpy.data.objects.remove(o)
