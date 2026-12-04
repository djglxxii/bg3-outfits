"""Pop Princess Outfit: item-alone reference renders for the inventory icon art (after tools/render_dragon_officer_icon_refs.py).
Never saves.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/render_pop_princess_icon_refs.py -- [--item=clothes|covered|shoes|choker] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 previews (the clothes' badge and
the colours as built: since 2026-12-03 the Colors of Faerun "Wonderbringer" dye on the tee and skirt; white warmers,
black Mary Janes). The workbench is
mirror-handed, so the pictures are flipped, as in game. They go to projects/<slug>/review/icon-reference.png with a 64 px
copy beside it; --out sends them elsewhere. They are references for an image model, not the icons.

- clothes: the crop tee, the pleated mini and the briefs, as worn by an invisible figure, front quarter.
- covered: the Modest Tee and Skirt (the Y2K-length tee), the same way.
- shoes: the pair of Mary Janes with their leg warmers, as they stand, front quarter.
- choker: the lace choker's ring levelled, the navel bar standing in its middle at twice its size [mine], from the front
  quarter and above (--barscale=, --barturn=<deg about z>, --bary=<m>, --dir=).
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
CACHE = ROOT / "reference/game/workbench"
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def pieces(*collections):
    return [o for c in collections for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.name.endswith("_Skin")]


def floats(key, default):
    return [float(x) for x in OPTS.get(key, default).split(",")]


def clothes():
    objs = [ir.still(o) for o in pieces("PP_TopItem", "PP_SkirtItem", "PP_BriefsItem")]
    ir.paint(objs, ir.preview_material("clothes", CACHE / "build-pop-princess-clothes-tex"))
    return objs, floats("dir", "-.25,1.0,.10")


def covered():
    # the Modest Tee and Skirt (2026-12-03): the Y2K-length tee and the skirt and briefs copies, on their own atlas
    objs = [ir.still(o) for o in pieces("PP_TeeCoveredItem")]
    ir.paint(objs, ir.preview_material("covered", CACHE / "build-pop-princess-covered-tex"))
    return objs, floats("dir", "-.25,1.0,.10")


def shoes():
    # since 2026-12-03 the Sock Hop Mary Janes (their own maps' previews) under the warmers (the high-tops' atlas, whose
    # warmer part the refit warmer keeps: its UVs were copied by index, tools/pop_princess_warmer_uv_copy.py)
    objs = [ir.still(o) for o in pieces("PP_ShoesItem")]
    shoe = [o for o in objs if not o.name.startswith("PP_Warmer")]
    ir.paint(shoe, ir.preview_material("maryjanes", CACHE / "build-sock-hop-shoes-tex"))
    ir.paint([o for o in objs if o not in shoe], ir.preview_material("shoes", CACHE / "build-pop-princess-shoes-tex"))
    return objs, floats("dir", "-.70,1.0,.25")


def choker():
    """The choker and the navel bar arranged as for sale (they sit 30 cm apart on the body; references/release.md, "Pieces
    that sit apart"): the choker's ring levelled, its axis up as worn, and the bar standing in its middle as worn, scaled
    BAR_SCALE about its own middle so it reads at 64 px [mine]. Both moved and turned whole, never reshaped."""
    from mathutils import Matrix, Vector
    import numpy as np
    ring = ir.still(bpy.data.objects["PP_Choker"])
    bar = ir.still(bpy.data.objects["PP_NavelBar"])
    ir.paint([ring, bar], ir.preview_material("choker", CACHE / "build-pop-princess-choker-tex"))
    P = ir.points([ring])
    front, back = P[P[:, 1] > P[:, 1].max() - 0.01], P[P[:, 1] < P[:, 1].min() + 0.01]
    tilt = np.arctan2(front[:, 2].mean() - back[:, 2].mean(), front[:, 1].mean() - back[:, 1].mean())
    c = Vector(((P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 1].min() + P[:, 1].max()) / 2, P[:, 2].min()))
    ir.move([ring], Matrix.Rotation(-float(tilt), 4, "X") @ Matrix.Translation(-c))
    Q = ir.points([bar])
    b = Vector(((Q[:, 0].min() + Q[:, 0].max()) / 2, (Q[:, 1].min() + Q[:, 1].max()) / 2, Q[:, 2].min()))
    k = float(OPTS.get("barscale", 2.0))
    ir.move([bar], Matrix.Translation(Vector((0, float(OPTS.get("bary", 0.0)), 0.004))) @ Matrix.Rotation(
        np.radians(float(OPTS.get("barturn", 0.0))), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation(-b))
    print("OUT choker levelled by", round(float(np.degrees(tilt)), 1), "deg; bar x", k)
    return [ring, bar], floats("dir", "-.35,1.0,.75")


SLUG = dict(clothes="pop-princess-clothes", covered="pop-princess-covered", shoes="pop-princess-shoes",
            choker="pop-princess-choker")
for key, make in dict(clothes=clothes, covered=covered, shoes=shoes, choker=choker).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"),
                   env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", 0.0))))
    for o in objs:
        bpy.data.objects.remove(o)
