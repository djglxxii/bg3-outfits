"""Tangerine Tide Outfit: item-alone reference renders for the inventory icon art (after tools/render_hello_owlie_icon_refs.py).
Never saves.

  blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/render_tangerine_tide_icon_refs.py -- --item=clothes [--size=1024] [--samples=128] [--out=<dir>]
  blender.cmd --background reference/game/workbench/tangerine-tide-boots-hq.blend --python-exit-code 1
      --python tools/render_tangerine_tide_icon_refs.py -- --item=boots [...]

Each item alone (no body), textured with its stage-6 previews and its built PM; references for an image model, not the
icons. clothes: the tee, skirt, belt and rings as worn by an invisible figure (the briefs, hidden by the skirt, left out).
boots: the pair moved side by side, the right a little behind, as a pair is shown for sale; the leg skin left out.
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
WB = ROOT / "reference/game/workbench"
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def mat(name, cache, slug):
    return ir.preview_material(name, WB / cache, pm=str(ROOT / "projects" / slug / "art/textures/PM.png"))


def clothes():
    names = ["TT_Tee", "TT_Skirt", "TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops"]
    objs = [ir.still(bpy.data.objects[n]) for n in names]
    ir.paint(objs, mat("clothes", "build-tangerine-tide-tex-clothes", "tangerine-tide-clothes"))
    return objs, floats("dir", "-.40,1.0,.15")


def tee():
    objs = [ir.still(bpy.data.objects["TT_Tee"])]
    ir.paint(objs, mat("clothes", "build-tangerine-tide-tex-clothes", "tangerine-tide-clothes"))
    return objs, floats("dir", "-.40,1.0,.15")


def skirt():
    names = ["TT_Skirt", "TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops"]
    objs = [ir.still(bpy.data.objects[n]) for n in names]
    ir.paint(objs, mat("clothes", "build-tangerine-tide-tex-clothes", "tangerine-tide-clothes"))
    return objs, floats("dir", "-.40,1.0,.35")


def boots():
    src = [o for o in bpy.data.collections["TT_BootsItem"].objects if o.type == "MESH" and o.name != "TT_Leg_Skin"]
    left = [ir.still(o, keep=lambda c: c.x > 0) for o in src]
    right = [ir.still(o, keep=lambda c: c.x < 0) for o in src]
    left, right = [o for o in left if len(o.data.polygons)], [o for o in right if len(o.data.polygons)]
    ir.paint(left + right, mat("boots", "build-tangerine-tide-tex-boots", "tangerine-tide-boots"))
    gap, back, turn = floats("boots", "0.02,.09,8")
    lo_l, lo_r = ir.points(left)[:, 0].min(), ir.points(right)[:, 0].max()
    ir.move(right, Matrix.Translation(Vector((lo_l - lo_r - gap, -back, 0))))
    c = Vector(ir.points(right).mean(0))
    ir.move(right, Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c))
    return left + right, floats("dir", "-.75,1.0,.40")


SLUG = dict(clothes="tangerine-tide-clothes", boots="tangerine-tide-boots", tee="tangerine-tide-tee", skirt="tangerine-tide-skirt")
key = OPTS.get("item", "clothes")
cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
               env_power=float(OPTS.get("envpower", .30)))
objs, direction = dict(clothes=clothes, boots=boots, tee=tee, skirt=skirt)[key]()
out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", 0.0))))
