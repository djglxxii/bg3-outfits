"""Sock Hop Outfit: item-alone reference renders for the inventory icon art. Never saves.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/render_sock_hop_icon_refs.py -- [--item=dress|shoes] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body: the thigh and leg skin pieces are left out) with iconref.py, textured with its
stage-6 previews, which show the maps as the builder stores them (the fur cards and the lace cut at alpha 0.5, as in
game). The workbench is mirror-handed, so the pictures are flipped, as in game. They go to
projects/<slug>/review/icon-reference.png with a 64 px copy beside it (icon-reference-64.png); --out sends them elsewhere.
They are references for an image model (projects/sock-hop/icon-brief.md), not the icons.

The dress is drawn with the arms 20 degrees lower than at rest, so that its sleeves hang, and from the side its poodle is
on. The shoes stand 20 cm apart on the body: each is cut from the pair and moved whole, the right one beside the left and a
little behind it, as a pair is shown for sale.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
CACHE = ROOT / "reference/game/workbench"
SKIN = {"SH_Thigh_Skin", "SH_Leg_Skin"}
rig = bpy.data.objects["Armature"]
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def pieces(collection):
    return [o for o in bpy.data.collections[collection].objects if o.type == "MESH" and o.name not in SKIN]


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def drop_petticoat(o):
    """The petticoat is the skirt's faces again, wound inward on the same places (SH_Region 80): the game culls it from
    outside, Cycles draws both and they fight. Leave it out, as tools/render_sock_hop_poses.py does."""
    attr = o.data.attributes.get("SH_Region")
    if attr is None:
        return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    layer = bm.faces.layers.int["SH_Region"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[layer] == 80], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def dress():
    objs = [ir.still(o, rig, sl.body_poses(rig)["arms-down-20"]) for o in pieces("SH_DressItem")]
    for o in objs:
        drop_petticoat(o)
    ir.paint(objs, ir.preview_material("dress", CACHE / "build-sock-hop-tex"))
    return objs, floats("dir", "-.55,1.0,.22")


def shoes():
    src = pieces("SH_ShoesItem")
    mat = ir.preview_material("shoes", CACHE / "build-sock-hop-shoes-tex")
    left = [ir.still(o, keep=lambda c: c.x > 0) for o in src]
    right = [ir.still(o, keep=lambda c: c.x < 0) for o in src]
    left = [o for o in left if len(o.data.polygons)]
    right = [o for o in right if len(o.data.polygons)]
    ir.paint(left + right, mat)
    gap, back, turn = floats("shoes", "0.0,.05,6")       # mm-free: the right shoe moved this close (m), back (m), turned (deg)
    lo_l, lo_r = ir.points(left)[:, 0].min(), ir.points(right)[:, 0].max()
    ir.move(right, Matrix.Translation(Vector((lo_l - lo_r - gap, -back, 0))))
    c = Vector(ir.points(right).mean(0))
    ir.move(right, Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c))
    return left + right, floats("dir", "-.75,1.0,.45")


EXPOSURE = dict(dress=-.35, shoes=0.0)       # so that the white fur and socks keep their form [mine]
SLUG = dict(dress="sock-hop-dress", shoes="sock-hop-shoes")
for key, make in dict(dress=dress, shoes=shoes).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", EXPOSURE[key]))))
    for o in objs:
        bpy.data.objects.remove(o)
