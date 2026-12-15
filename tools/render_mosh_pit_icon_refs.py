"""Mosh Pit Outfit: item-alone reference renders for the inventory icon art. Never saves.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/render_mosh_pit_icon_refs.py -- [--item=top|crop|cutoffs|wraps|boots] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 previews
(tools/texture_mosh_pit.py), which show the maps as the builder stores them. The workbench is mirror-handed, so the
pictures are flipped, as in game. They go to projects/<slug>/review/icon-reference.png with a 64 px copy beside it;
--out sends them elsewhere. They are references for an image model (projects/mosh-pit/icon-brief.md), not the icons.

- The top: the crop top and the cutoffs as worn by an invisible figure; crop and cutoffs: each alone, the same way
  (the items of their own, 2026-12-15).
- The boots stand 20 cm apart on the body: each is cut from the pair and moved whole, the right one beside the left and
  a little behind it, as a pair is shown for sale.
- The wraps sit far apart on the body (both forearms, both thighs), which would render as scattered bits. They are
  arranged as a set laid out for sale (references/release.md, "Pieces that sit apart on the body"): each group is moved
  and turned whole, never reshaped. The glove with its forearm strap stands upright, fingers up; the striped wrap
  with its bracelets and bangles stands upright beside it; the thigh tapes and the crossed wrap sit in front, as worn
  round two invisible thighs.
"""
import math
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
CACHE = ROOT / "reference/game/workbench"
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def pieces(collection, names=None):
    return [o for o in bpy.data.collections[collection].objects if o.type == "MESH" and (names is None or o.name in names)]


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def top():
    objs = [ir.still(o) for o in pieces("MP_Top")]
    ir.paint(objs, ir.preview_material("top", CACHE / "build-mosh-pit-tex-top"))
    return objs, floats("dir", "-.45,1.0,.20")


CROP = {"MP_CropTop", "MP_TopThreads", "MP_Emblems"}


def crop():
    """The crop top alone (projects/mosh-pit-crop-top, 2026-12-15), as worn by an invisible figure."""
    objs = [ir.still(o) for o in pieces("MP_Top", CROP)]
    ir.paint(objs, ir.preview_material("top", CACHE / "build-mosh-pit-tex-top"))
    return objs, floats("dir", "-.45,1.0,.20")


def cutoffs():
    """The cutoffs and belt alone (projects/mosh-pit-cutoffs, 2026-12-15), as worn by an invisible figure."""
    objs = [ir.still(o) for o in pieces("MP_Top") if o.name not in CROP]
    ir.paint(objs, ir.preview_material("top", CACHE / "build-mosh-pit-tex-top"))
    return objs, floats("dir", "-.45,1.0,.20")


def boots():
    src = pieces("MP_Boots")
    left = [ir.still(o, keep=lambda c: c.x > 0) for o in src]
    right = [ir.still(o, keep=lambda c: c.x < 0) for o in src]
    left, right = [o for o in left if len(o.data.polygons)], [o for o in right if len(o.data.polygons)]
    ir.paint(left + right, ir.preview_material("boots", CACHE / "build-mosh-pit-tex-boots"))
    gap, back, turn = floats("boots", "0.01,.07,8")              # the right boot moved this close (m), back (m), turned (deg)
    lo_l, lo_r = ir.points(left)[:, 0].min(), ir.points(right)[:, 0].max()
    ir.move(right, Matrix.Translation(Vector((lo_l - lo_r - gap, -back, 0))))
    c = Vector(ir.points(right).mean(0))
    ir.move(right, Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c))
    return left + right, floats("dir", "-.75,1.0,.40")


def upright(objs, x, y, z0):
    """Turn a group that lies along an arm so its long axis stands up, the hand's end on top, and put it at (x, y) with
    its lowest point at z0."""
    P = ir.points(objs)
    c = P.mean(0)
    axis = np.linalg.svd(P - c, full_matrices=False)[2][0]
    far = P[np.argmax(np.abs(P[:, 0]))] - c                      # the hand is the end furthest from the body's middle
    if axis @ far < 0:
        axis = -axis
    q = Vector(axis).rotation_difference(Vector((0, 0, 1)))
    ir.move(objs, Matrix.Translation(Vector(c)) @ q.to_matrix().to_4x4() @ Matrix.Translation(-Vector(c)))
    P = ir.points(objs)
    ir.move(objs, Matrix.Translation(Vector((x - P[:, 0].mean(), y - P[:, 1].mean(), z0 - P[:, 2].min()))))


def wraps():
    mat = ir.preview_material("wraps", CACHE / "build-mosh-pit-tex-wraps")
    glove = [ir.still(o) for o in pieces("MP_Wraps", {"MP_Glove", "MP_ArmStrap", "MP_ArmBuckle"})]
    wrap = [ir.still(o) for o in pieces("MP_Wraps", {"MP_ArmWrapDark", "MP_ArmWrapLight", "MP_Bracelets", "MP_Bangles"})]
    thigh = [ir.still(o) for o in pieces("MP_Wraps", {"MP_ThighTapes", "MP_CrossWrap"})]
    ir.paint(glove + wrap + thigh, mat)
    spread, front, drop = floats("wraps", ".11,.20,.02")         # the arm groups' half distance, the thigh set forward, up (m)
    upright(glove, -spread, 0.0, 0.16)
    upright(wrap, spread, 0.0, 0.16)
    P = ir.points(thigh)
    ir.move(thigh, Matrix.Translation(Vector((-P[:, 0].mean(), front - P[:, 1].mean(), drop - P[:, 2].min()))))
    return glove + wrap + thigh, floats("dir", "-.35,1.0,.45")


EXPOSURE = dict(top=0.0, crop=0.0, cutoffs=0.0, wraps=0.0, boots=0.25)                  # the boots are near black: a little more light [mine]
SLUG = dict(top="mosh-pit-top", crop="mosh-pit-crop-top", cutoffs="mosh-pit-cutoffs", wraps="mosh-pit-wraps", boots="mosh-pit-boots")
for key, make in dict(top=top, crop=crop, cutoffs=cutoffs, wraps=wraps, boots=boots).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", EXPOSURE[key]))))
    for o in objs:
        bpy.data.objects.remove(o)
