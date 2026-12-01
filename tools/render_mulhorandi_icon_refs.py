"""Mulhorandi Priestess Outfit: item-alone reference renders for the inventory icon art (after
tools/render_hello_owlie_icon_refs.py). Never saves.

  blender.cmd --background reference/game/workbench/mulhorandi-priestess.blend --python-exit-code 1
      --python tools/render_mulhorandi_icon_refs.py -- [--item=regalia|wrap|jewels|crown|crown-jewels|sandals]
      [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py. This outfit's textures are written straight as game maps
(tools/texture_mulhorandi.py), so the previews are made here from them: the albedo is BM's tone times the default dye of
the channel MSK names (reference/game/mulhorandi-priestess/colours.json), the normal map is unpacked from bg3-ag, and PM
is used as it is. The skirt is drawn 75% solid, as its dither is in game. The workbench is mirror-handed, so the
pictures are flipped. They go to projects/<slug>/review/icon-reference.png with a 64 px copy beside it; --out sends
them elsewhere. They are references for an image model, not the icons.

- regalia, wrap: as worn by an invisible figure; the regalia's arms are lowered 35 degrees so the rings and cuffs
  hang beside the skirt.
- jewels: the collar as worn; the arm rings and cuffs sit 60 cm apart on the arms, so each is moved whole and stood
  upright in a row in front of the collar, as a set is shown for sale.
- crown: as worn. crown-jewels: the jewels' arrangement with the crown behind the collar.
- sandals: the right one moved whole beside the left, a little behind it; the foot's skin piece is left out.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402
import skinlib as sl  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
WB = ROOT / "reference/game/workbench"
SOURCES = {"mulhorandi-priestess.blend": ["MP_Belt", "MP_Brief", "MP_Bandeau", "MP_Skirt"],
           "mulhorandi-priestess-jewels.blend": ["MP_Collar", "MP_ArmRings_L", "MP_ArmRings_R", "MP_Cuff_L", "MP_Cuff_R"],
           "mulhorandi-priestess-crown.blend": ["MP_Crown"],
           "mulhorandi-priestess-sandals.blend": ["MP_Sandal_L", "MP_Sandal_R"]}
CLOTH = ["MP_Belt", "MP_Brief", "MP_Bandeau", "MP_Skirt"]
SET = ["MP_ArmRings_L", "MP_Cuff_L", "MP_Cuff_R", "MP_ArmRings_R"]

PIECE = {}
for blend, names in SOURCES.items():
    have = {o.name: o for o in bpy.data.objects}
    if all(n in have for n in names):
        PIECE.update({n: have[n] for n in names})
        continue
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(WB / blend)) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
    for o in dst.objects:
        o.parent = None
        PIECE[o.name.split(".")[0]] = o
    for o in set(bpy.data.objects) - before - set(dst.objects):
        bpy.data.objects.remove(o)
missing = {n for ns in SOURCES.values() for n in ns} - set(PIECE)
if missing:
    sys.exit(f"missing {sorted(missing)}")


def previews(slug, name):
    """Game maps -> preview_albedo/normal/pm in the workbench cache."""
    src, dst = ROOT / "projects" / slug / "art/textures", WB / f"build-mulhorandi-tex-{name}"
    dst.mkdir(parents=True, exist_ok=True)
    colours = json.loads((ROOT / "reference/game/mulhorandi-priestess/colours.json").read_text(encoding="utf-8"))
    bm, msk, nm, pm = (tl.load_png(src / f"{n}.png") for n in ("BM", "MSK", "NM", "PM"))
    dyes = [d for d in colours if d in tl.CONES]
    cones = np.array([tl.CONES[d] for d in dyes], np.float32)
    which = np.argmin(((msk[..., None, :3] - cones[None, None]) ** 2).sum(-1), -1)
    col = np.array([np.array(colours[d]) * tl.cone_weight(tl.CONES[d]) for d in dyes], np.float32)[which]
    alb = np.dstack([tl.srgb(tl.lin(bm[..., :3]) * col), bm[..., 3:]])
    x, y = nm[..., 3] * 2 - 1, 1 - nm[..., 1] * 2
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    nrm = np.dstack([.5 + .5 * x, .5 + .5 * y, .5 + .5 * z, np.ones_like(x)])
    for file, a in (("preview_albedo.png", alb), ("preview_normal.png", nrm), ("preview_pm.png", pm)):
        tl.write_png(dst / file, a.astype(np.float32))
    return dst


BODY = ir.preview_material("mp_body", previews("mulhorandi-regalia", "body"))
SHEER = ir.preview_material("mp_skirt", WB / "build-mulhorandi-tex-body")
if "flat" not in OPTS:                                           # the skirt's alpha blends instead of cutting at 0.5
    nt = SHEER.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = next(l.from_node for l in bsdf.inputs["Base Color"].links)
    for l in list(bsdf.inputs["Alpha"].links):
        nt.links.remove(l)
    nt.links.new(base.outputs["Alpha"], bsdf.inputs["Alpha"])
SANDAL = ir.preview_material("mp_sandal", previews("mulhorandi-sandals", "sandals"))


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


RIG = next(o for o in bpy.data.objects if o.type == "ARMATURE")


def arms_down(deg):
    return [(b, ax, deg / 20 * d) for b, ax, d in sl.body_poses(RIG)["arms-down-20"]]


def worn(names, pose=None):
    objs = []
    for n in names:
        o = ir.still(PIECE[n], RIG, pose) if pose else ir.still(PIECE[n])
        ir.paint([o], SHEER if n == "MP_Skirt" else BODY)
        objs.append(o)
    return objs


def centre(objs):
    p = ir.points(objs)
    return (p.min(0) + p.max(0)) / 2


def jewel_set(extra=()):
    """The collar (and extra) as worn; arm rings and cuffs stood upright in a row in front of it."""
    back = worn(["MP_Collar", *extra])
    lo, hi = ir.points(back[:1]).min(0), ir.points(back[:1]).max(0)
    gap, out, drop = floats("row", ".085,.10,.02")               # spacing (m), in front of the collar (m), below it (m)
    row = []
    for k, n in enumerate(SET):
        o = worn([n])[0]
        side = n[-1]
        axis = Vector(centre(worn_cache("MP_Cuff_" + side)) - centre(worn_cache("MP_ArmRings_" + side))).normalized()
        c = Vector(centre([o]))
        turn = axis.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()          # the hand end down
        ir.move([o], Matrix.Translation(c) @ turn @ Matrix.Translation(-c))
        p = ir.points([o])
        to = Vector(((k - 1.5) * gap, hi[1] + out, lo[2] - drop))
        ir.move([o], Matrix.Translation(to - Vector(((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2, p[:, 2].min()))))
        row.append(o)
    return back + row


_CACHE = {}


def worn_cache(name):
    if name not in _CACHE:
        _CACHE[name] = [PIECE[name]]
    return _CACHE[name]


def sandals():
    left = [ir.still(PIECE["MP_Sandal_L"])]
    right = [ir.still(PIECE["MP_Sandal_R"])]
    ir.paint(left + right, SANDAL)
    gap, back, turn = floats("pair", "0.02,.07,8")
    lo_l, lo_r = ir.points(left)[:, 0].min(), ir.points(right)[:, 0].max()
    ir.move(right, Matrix.Translation(Vector((lo_l - lo_r - gap, -back, 0))))
    c = Vector(ir.points(right).mean(0))
    ir.move(right, Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-c))
    return left + right


JEWELS = ["MP_Collar", "MP_ArmRings_L", "MP_ArmRings_R", "MP_Cuff_L", "MP_Cuff_R"]
ITEMS = {  # key: (slug, make, view direction from the subject)
    "regalia": ("mulhorandi-regalia", lambda: worn(CLOTH + JEWELS + ["MP_Crown"], arms_down(float(OPTS.get("arms", 35)))), "-.45,1.0,.20"),
    "wrap": ("mulhorandi-wrap", lambda: worn(CLOTH), "-.45,1.0,.20"),
    "jewels": ("mulhorandi-jewels", jewel_set, "-.35,1.0,.55"),
    "crown": ("mulhorandi-crown", lambda: worn(["MP_Crown"]), "-.45,1.0,.20"),
    "crown-jewels": ("mulhorandi-crown-jewels", lambda: jewel_set(["MP_Crown"]), "-.35,1.0,.40"),
    "sandals": ("mulhorandi-sandals", sandals, "-.75,1.0,.45"),
    "badge": ("mulhorandi-regalia", lambda: [ir.still(PIECE["MP_Belt"], keep=lambda c: c.y < -.06 and abs(c.x) < .09)], ".25,-1.0,.15"),   # a check view, with --out
}
for key, (slug, make, direction) in ITEMS.items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .45)))
    objs = make()
    if key == "badge":
        ir.paint(objs, BODY)
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / slug / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, floats("dir", direction), out, exposure=float(OPTS.get("exposure", 0.0))))
    for o in objs:
        bpy.data.objects.remove(o)
