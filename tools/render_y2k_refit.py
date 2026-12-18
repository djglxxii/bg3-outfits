"""Y2K Street Outfit on another body: clay renders for the refit's review, Body Type 1 beside the new body (2026-12-15).

Matt clay in Workbench, one colour per piece, the body grey; back faces shown for the tee and jeans (their shader is
two-sided, CHAR_BASE_AlphaTest_2S) and culled for the chain (CHAR_BASE); orthographic
views, mirrored on the sheet to the game's handedness (her left on the right of a front view). Each item is rendered worn and alone (no
body), from the front, back, both sides and above, plus close-ups: the waistband's back, the hems on the sneakers, the
chain's back. Reads the workbench and saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/y2k-fs.blend --python-exit-code 1
      --python tools/render_y2k_refit.py -- tag=fs [res=700]
  (and the same on y2k.blend with tag=bt1, for the comparison)
  python tools/render_y2k_refit.py sheet         projects/y2k/review/body-type-3/*.png (then strip metadata)
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTD = ROOT / "projects/y2k/review/body-type-3"
ITEMS = {
    "tee": ["Y2K_Tee"],
    "jeans": ["Y2K_Jeans", "Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets", "Y2K_CargoPockets", "Y2K_CargoFlaps",
              "Y2K_FrontLoops", "Y2K_SideLoops", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button", "Y2K_Rivets",
              "Y2K_SneakerUpper", "Y2K_SneakerSole", "Y2K_SneakerLaces"],
    "chain": ["Y2K_WaistChain"],
}
COLOURS = {"Y2K_Tee": (0.93, 0.80, 0.84), "Y2K_Jeans": (0.55, 0.62, 0.72), "Y2K_Waistband": (0.62, 0.40, 0.70),
           "Y2K_WaistTab": (0.80, 0.45, 0.60), "Y2K_Fly": (0.35, 0.48, 0.65), "Y2K_BackPockets": (0.30, 0.62, 0.55),
           "Y2K_CargoPockets": (0.86, 0.60, 0.30), "Y2K_CargoFlaps": (0.95, 0.80, 0.35), "Y2K_FrontLoops": (0.25, 0.70, 0.75),
           "Y2K_SideLoops": (0.25, 0.70, 0.75), "Y2K_BackLoop": (0.25, 0.70, 0.75), "Y2K_Patch": (0.75, 0.30, 0.30),
           "Y2K_Button": (0.85, 0.85, 0.55), "Y2K_Rivets": (0.85, 0.85, 0.55), "Y2K_SneakerUpper": (0.92, 0.92, 0.90),
           "Y2K_SneakerSole": (0.65, 0.55, 0.45), "Y2K_SneakerLaces": (0.40, 0.75, 0.40), "Y2K_WaistChain": (0.90, 0.75, 0.25),
           "body": (0.60, 0.60, 0.60)}
# name: (direction the camera looks from, as (x, y, z); z of the frame's centre or None for the item's own; half height or None)
VIEWS = {"front": ((0, 1, 0), None, None), "back": ((0, -1, 0), None, None), "left": ((1, 0, 0), None, None),
         "right": ((-1, 0, 0), None, None), "above": ((0, 0.001, 1), None, None)}
CLOSE = {"jeans": {"band-back": ((0, -1, .25), "Y2K_Waistband", .13), "hems-side": ((1, .2, .1), "Y2K_SneakerUpper", .16),
                   "hems-front": ((0, 1, .15), "Y2K_SneakerUpper", .16)},
         "chain": {"chain-back": ((0, -1, .2), "Y2K_WaistChain", .10), "chain-side": ((1, 0, .1), "Y2K_WaistChain", .10)},
         "tee": {"hem-front": ((0, 1, -.15), "Y2K_Tee", .14)}}


def render(args):
    import bpy
    import numpy as np
    from mathutils import Vector
    opt = dict(a.split("=", 1) for a in args if "=" in a)
    tag, res = opt["tag"], int(opt.get("res", 700))
    OUTD.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_backface_culling = "STUDIO", "OBJECT", True
    sh.show_cavity = False
    sc.render.film_transparent = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new("Review")
    sc.world.color = (0.12, 0.12, 0.13)
    sc.render.resolution_x = sc.render.resolution_y = res
    body = next(o for o in bpy.data.objects if o.name.endswith("NKD_Body_A_Mesh"))
    pieces = {n for v in ITEMS.values() for n in v}
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.color = (*COLOURS.get(o.name, COLOURS["body"] if o == body else (0.5, 0.5, 0.5)), 1)
    cam = bpy.data.objects.new("ReviewCam", bpy.data.cameras.new("ReviewCam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    shown = []

    def show(names, with_body):
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = not ((o.name in names) or (with_body and o == body))
        return [bpy.data.objects[n] for n in names if n in bpy.data.objects]

    def world_pts(objs):
        return np.array([tuple(o.matrix_world @ v.co) for o in objs for v in list(o.data.vertices)[::7]])

    def shoot(path, objs, look, centre_obj=None, half=None):
        P = world_pts([centre_obj] if centre_obj else objs)
        lo, hi = P.min(0), P.max(0)
        c = Vector(((lo + hi) / 2).tolist())
        d = Vector(look).normalized()
        cam.location = c + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        ext = (hi - lo)
        cam.data.ortho_scale = 2 * half if half else max(ext) * 1.12
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        shown.append(path.name)

    for item, names in ITEMS.items():
        sh.show_backface_culling = item == "chain"       # the tee and jeans use a two-sided shader (_2S), the chain doesn't
        for worn in (True, False):
            objs = show(names, worn)
            for v, (look, _, _) in VIEWS.items():
                if worn and v == "above":
                    continue
                shoot(OUTD / f"{tag}-{item}-{'worn' if worn else 'alone'}-{v}.png", objs, look)
        objs = show(names, True)
        for v, (look, centre, half) in CLOSE.get(item, {}).items():
            shoot(OUTD / f"{tag}-{item}-close-{v}.png", objs, look, bpy.data.objects[centre], half)
    (OUTD / f"manifest-{tag}.json").write_text(json.dumps(shown, indent=1) + "\n", encoding="utf-8")


def sheet():
    from PIL import Image, ImageDraw, ImageOps
    out = []
    for item in ITEMS:
        views = [f"{w}-{v}" for w in ("worn", "alone") for v in VIEWS if not (w == "worn" and v == "above")] + \
                [f"close-{v}" for v in CLOSE.get(item, {})]
        tiles = []
        for v in views:
            pair = [OUTD / f"{t}-{item}-{v}.png" for t in ("bt1", "fs")]
            if not all(p.exists() for p in pair):
                continue
            ims = [ImageOps.mirror(Image.open(p).convert("RGB")).resize((340, 340)) for p in pair]   # the game's handedness
            t = Image.new("RGB", (688, 362), (30, 30, 33))
            for k, im in enumerate(ims):
                t.paste(im, (k * 348, 22))
            d = ImageDraw.Draw(t)
            d.text((6, 5), f"{item} {v}: Body Type 1 | Body Type 3", fill=(235, 235, 235))
            tiles.append(t)
        cols = 3
        rows = math.ceil(len(tiles) / cols)
        S = Image.new("RGB", (cols * 696, rows * 370), (20, 20, 22))
        for k, t in enumerate(tiles):
            S.paste(t, ((k % cols) * 696, (k // cols) * 370))
        p = ROOT / "projects/y2k/review/body-type-3" / f"stageA-refit-{item}.png"
        S.save(p)
        out.append(str(p))
    print("\n".join(out))


if __name__ == "__main__":
    if "sheet" in sys.argv[1:2]:
        sheet()
    else:
        render(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
