"""Harlequin Outfit: item-alone reference renders for the inventory icon art (after tools/render_hello_owlie_icon_refs.py).
Never saves.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_icon_refs.py -- [--item=motley|boots|glove] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 previews. The workbench is
mirror-handed, so the pictures are flipped, as in game. They go to projects/<slug>/review/icon-reference.png with a
64 px copy beside it; --out sends them elsewhere. They are references for an image model, not the icons.

- motley: the Motley with its straps, garters and choker, as worn by an invisible figure.
- boots: the heels and stockings as a pair; the right leg's is moved whole beside the left and a little behind it.
- glove: the glove turned upright, hand down, as a long glove is shown for sale.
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
    return [o for o in bpy.data.collections[collection].objects if o.type == "MESH" and o.name != "HQ_Leg_Form"]


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def motley():
    objs = [ir.still(o) for o in pieces("HQ_Motley")]
    ir.paint(objs, ir.preview_material("motley", CACHE / "build-harlequin-tex-motley"))
    return objs, floats("dir", "-.35,1.0,.15")


def boots():
    src = pieces("HQ_BootsItem")
    left = [ir.still(o, keep=lambda c: c.x > 0) for o in src]
    right = [ir.still(o, keep=lambda c: c.x < 0) for o in src]
    left, right = [o for o in left if len(o.data.polygons)], [o for o in right if len(o.data.polygons)]
    ir.paint(left + right, ir.preview_material("boots", CACHE / "build-harlequin-tex-boots"))
    gap, back, turn = floats("boots", "0.03,.10,10")             # the right one moved this close (m), back (m), turned (deg)
    lo_l, lo_r = ir.points(left)[:, 0].min(), ir.points(right)[:, 0].max()
    ir.move(right, Matrix.Translation(Vector((lo_l - lo_r - gap, -back, 0))))
    c = Vector(ir.points(right).mean(0))
    ir.move(right, Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c))
    return left + right, floats("dir", "-.70,1.0,.25")


def glove():
    objs = [ir.still(o) for o in pieces("HQ_GloveItem")]
    ir.paint(objs, ir.preview_material("glove", CACHE / "build-harlequin-tex-glove"))
    P = ir.points(objs)
    c = Vector(P.mean(0))
    rig = bpy.data.objects["Armature"]
    a = rig.matrix_world @ rig.data.bones["Shoulder_R"].head_local
    b = rig.matrix_world @ rig.data.bones["Wrist_R"].head_local
    d = (b - a).normalized()
    rot = d.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()           # the arm's line turned plumb, hand down
    ir.move(objs, Matrix.Translation(c) @ rot @ Matrix.Translation(-c))
    return objs, floats("dir", "-.55,1.0,.15")


SLUG = dict(motley="harlequin-motley", boots="harlequin-boots", glove="harlequin-glove")
for key, make in dict(motley=motley, boots=boots, glove=glove).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", 0.0))))
    for o in objs:
        bpy.data.objects.remove(o)
