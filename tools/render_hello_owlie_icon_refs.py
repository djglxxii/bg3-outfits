"""Hello Owlie Outfit: item-alone reference renders for the inventory icon art (after tools/render_mosh_pit_icon_refs.py).
Never saves.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/render_hello_owlie_icon_refs.py -- [--item=top|jacket|boots] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 previews
(tools/texture_hello_owlie.py). The workbench is mirror-handed, so the pictures are flipped, as in game. They go to
projects/<slug>/review/icon-reference.png with a 64 px copy beside it; --out sends them elsewhere. They are references
for an image model, not the icons.

- top: the crop top, cutoffs, belt and garters as worn by an invisible figure.
- jacket: the item "Top, Shorts and Jacket" (project hello-owlie-jacket): the same pieces with the jacket over them,
  each garment on its own maps.
- boots: they stand 20 cm apart on the body; the right one is moved whole beside the left and a little behind it, as a
  pair is shown for sale.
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
    return [o for o in bpy.data.collections[collection].objects if o.type == "MESH"]


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def top():
    objs = [ir.still(o) for o in pieces("HO_Top")]
    ir.paint(objs, ir.preview_material("top", CACHE / "build-hello-owlie-tex-top"))
    return objs, floats("dir", "-.45,1.0,.20")


def jacket():
    under = [ir.still(o) for o in pieces("HO_Top")]
    ir.paint(under, ir.preview_material("top", CACHE / "build-hello-owlie-tex-top"))
    over = [ir.still(o) for o in pieces("HO_Jacket")]
    ir.paint(over, ir.preview_material("jacket", CACHE / "build-hello-owlie-tex-jacket"))
    return under + over, floats("dir", "-.45,1.0,.20")


def boots():
    src = pieces("HO_Boots")
    left = [ir.still(o, keep=lambda c: c.x > 0) for o in src]
    right = [ir.still(o, keep=lambda c: c.x < 0) for o in src]
    left, right = [o for o in left if len(o.data.polygons)], [o for o in right if len(o.data.polygons)]
    ir.paint(left + right, ir.preview_material("boots", CACHE / "build-hello-owlie-tex-boots"))
    gap, back, turn = floats("boots", "0.02,.09,8")              # the right boot moved this close (m), back (m), turned (deg)
    lo_l, lo_r = ir.points(left)[:, 0].min(), ir.points(right)[:, 0].max()
    ir.move(right, Matrix.Translation(Vector((lo_l - lo_r - gap, -back, 0))))
    c = Vector(ir.points(right).mean(0))
    ir.move(right, Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c))
    return left + right, floats("dir", "-.75,1.0,.40")


SLUG = dict(top="hello-owlie-top", jacket="hello-owlie-jacket", boots="hello-owlie-boots")
for key, make in dict(top=top, jacket=jacket, boots=boots).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", 0.0))))
    for o in objs:
        bpy.data.objects.remove(o)
