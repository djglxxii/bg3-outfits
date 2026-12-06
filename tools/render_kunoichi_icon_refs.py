"""Kunoichi Outfit: item-alone reference renders for the inventory icon art (after tools/render_pop_princess_icon_refs.py).
Never saves.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/render_kunoichi_icon_refs.py -- [--item=clothes|footwear|accessories] [--size=1024] [--samples=128]
      [--dir=x,y,z] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 previews
(reference/game/workbench/build-kunoichi-tex-<item>). The workbench is mirror-handed, so the pictures are flipped, as in
game. They go to projects/<slug>/review/icon-reference.png with a 64 px copy beside it; --out sends them elsewhere. They
are references for an image model, not the icons.

- clothes: the Top, Skirt and Fan as worn by an invisible figure, front quarter: the wrap top, the front panel and the
  brief read best there, and the fan's top shows behind the waistband (the back quarter and both sides were tried
  2026-12-06). The fan is painted on the Headband's atlas, so it takes the accessories' previews.
- footwear: the Leggings and Sandals as they stand, front quarter (the skin piece left out).
- accessories: the Headband as worn, from behind and above, so the tied knot and its tails show.
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
TEX = ROOT / "reference/game/workbench"
FAN = ("KN_Fan", "KN_FanCord")
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def pieces(collection, keep=lambda o: True):
    return [o for o in bpy.data.collections[collection].objects if o.type == "MESH" and o.name != "KN_FootSkin"
            and keep(o)]


def floats(default):
    return [float(x) for x in OPTS.get("dir", default).split(",")]


def material(item):
    return ir.preview_material(item, TEX / f"build-kunoichi-tex-{item}")


def clothes():
    objs = [ir.still(o) for o in pieces("KN_Clothes")]
    fan = [ir.still(o) for o in pieces("KN_Accessories", lambda o: o.name in FAN)]
    ir.paint(objs, material("clothes"))
    ir.paint(fan, material("accessories"))
    return objs + fan, floats("-.45,1.0,.15")


def footwear():
    objs = [ir.still(o) for o in pieces("KN_Footwear")]
    ir.paint(objs, material("footwear"))
    return objs, floats("-.70,1.0,.25")


def accessories():
    objs = [ir.still(o) for o in pieces("KN_Accessories", lambda o: o.name not in FAN)]
    ir.paint(objs, material("accessories"))
    return objs, floats("-.45,-1.0,.55")


SLUG = dict(clothes="kunoichi-clothes", footwear="kunoichi-footwear", accessories="kunoichi-accessories")
for key, make in dict(clothes=clothes, footwear=footwear, accessories=accessories).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    print("OUT", key, [o.name for o in objs])
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", 0.0))))
    for o in objs:
        bpy.data.objects.remove(o)
