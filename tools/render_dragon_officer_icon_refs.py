"""Dragon Officer Outfit: item-alone reference renders for the inventory icon art (after tools/render_harlequin_icon_refs.py).
Never saves.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/render_dragon_officer_icon_refs.py -- [--item=tunic|boots] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body, no skin piece) with iconref.py, textured with its stage-6 previews. The
workbench is mirror-handed, so the pictures are flipped, as in game. They go to projects/<slug>/review/icon-reference.png
with a 64 px copy beside it; --out sends them elsewhere. They are references for an image model, not the icons.

- tunic: the tunic dress with its pauldrons, belt, hip strap and vial, as worn by an invisible figure.
- boots: the pair as it stands, seen from the front quarter.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
CACHE = ROOT / "reference/game/workbench"
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def pieces(collection):
    return [o for o in bpy.data.collections[collection].objects if o.type == "MESH" and not o.name.endswith("_Skin")]


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def tunic():
    objs = [ir.still(o) for o in pieces("DO_Tunic")]
    ir.paint(objs, ir.preview_material("tunic", CACHE / "build-dragon-officer-tex-tunic"))
    return objs, floats("dir", "-.35,1.0,.15")


def boots():
    objs = [ir.still(o) for o in pieces("DO_BootsItem")]
    ir.paint(objs, ir.preview_material("boots", CACHE / "build-dragon-officer-tex-boots"))
    return objs, floats("dir", "-.70,1.0,.25")


SLUG = dict(tunic="dragon-officer-tunic", boots="dragon-officer-boots")
for key, make in dict(tunic=tunic, boots=boots).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", 0.0))))
    for o in objs:
        bpy.data.objects.remove(o)
