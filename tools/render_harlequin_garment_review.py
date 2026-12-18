"""The Harlequin garment review's renders (docs/garment-review.md §4): for one item, clay views on the body (front,
back, both sides, three-quarter), views with a colour per piece, close-ups of every overlap, closure and strap end, and
the garment alone off the body; each picture labelled with the build. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_garment_review.py -- item=motley|boots|glove|choker out=<folder> [res=900] [body=GNO_F]

body=GNO_F (gnome plan stage F, on reference/game/workbench/harlequin-gno.blend): her body, and each close-up's target
carried to her by the body map (the nearest pair's move plus the offset scaled by SCALE), its width scaled by SCALE; the
garter's ring and clip and the stocking's top 21 mm lower again, as tools/harlequin_refit/lower_suspender.py set them.

Then the labels (the system Python, with PIL):  python tools/render_harlequin_garment_review.py label <folder> <build>

Renders are flipped to the game's handedness: her left is on the picture's right in a front view. Blender axes in the
workbench: +x her left, +y front, z up, metres.
"""
import sys
from pathlib import Path

ITEMS = {
    "motley": ["HQ_Motley", "HQ_Piping", "HQ_Straps", "HQ_Hardware", "HQ_Garter"],      # the choker its own item since 1.0.0.57
    "boots": ["HQ_BootUpper", "HQ_BootSole", "HQ_BootStrap", "HQ_BootBuckle", "HQ_BootZip", "HQ_Stocking"],
    "glove": ["HQ_Glove"],
    "choker": ["HQ_Choker"],
}
WITH = {"motley": ITEMS["boots"] + ITEMS["glove"], "boots": ITEMS["motley"], "glove": ITEMS["motley"], "choker": []}
PALETTE = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.2, .75, .8), (.3, .75, .35), (.95, .5, .75),
           (.6, .45, .25), (.9, .9, .9)]
# close-ups: name, target (x, y, z), view direction (from the target toward the camera), width in metres
CLOSE = {
    "motley": [
        ("neck-v-front", (0, .10, 1.36), (0, 1, .1), .30),
        ("cup-ring-her-left", (.102, .047, 1.483), (.3, 1, .2), .10),
        ("cup-ring-her-left-side", (.102, .047, 1.483), (1, .3, .1), .10),
        ("shoulder-strap-from-above", (0, -.02, 1.54), (0, .2, 1), .40),
        ("back-straps-cross", (0, -.09, 1.38), (0, -1, .1), .34),
        ("back-straps-into-seat-edge", (0, -.08, 1.22), (0, -1, .15), .26),
        ("back-strap-low-back-side-on", (.06, -.05, 1.26), (1, -.5, .05), .22),
        ("side-strap-her-left", (.103, .026, 1.25), (1, .2, .05), .22),
        ("side-strap-her-right", (-.103, .026, 1.25), (-1, .2, .05), .22),
        ("hip-garter-her-left", (.12, .07, 1.03), (.8, 1, .1), .26),
        ("garter-ring-her-left-front", (.10, .09, .95), (.1, 1, .05), .14),
        ("garter-ring-her-left-side-on", (.10, .09, .95), (1, .15, .05), .14),
        ("garter-ring-her-left-from-above", (.10, .09, .95), (.3, .6, 1), .14),
        ("garter-clip-at-stocking-her-left", (.102, .087, .87), (.2, 1, .1), .12),
        ("garter-clip-at-stocking-side-on", (.102, .087, .87), (1, .2, .05), .12),
        ("leg-opening-hip-her-left", (.13, 0, 1.10), (1, .3, .1), .24),
        ("leg-opening-front-low", (0, .07, .99), (0, 1, -.35), .22),
        ("leg-opening-from-below-front", (0, .02, .95), (0, .6, -1), .22),
        ("leg-opening-back-low", (0, -.10, 1.0), (0, -1, -.3), .26),
        ("back-edge-low", (0, -.07, 1.18), (.4, -1, .3), .26),
    ],
    "boots": [
        # the garter, the shoes item's since 1.0.0.20: its loop round the Motley's ring, the connector, the clip
        ("garter-ring-her-left-front", (.10, .09, .95), (.1, 1, .05), .14),
        ("garter-ring-her-left-side-on", (.10, .09, .95), (1, .15, .05), .14),
        ("garter-clip-at-stocking-her-left", (.102, .087, .87), (.2, 1, .1), .12),
        ("garter-clip-at-stocking-her-left-side-on", (.102, .087, .87), (1, .15, .05), .12),
        ("collar-outer-buckle-her-left", (.135, -.06, .235), (1, .1, .15), .16),
        ("buckle-her-left", (.134, -.050, .228), (1, .05, .1), .06),
        ("buckle-her-left-from-front", (.134, -.050, .228), (.7, .8, .25), .06),
        ("buckle-her-left-from-behind", (.134, -.050, .228), (.6, -.8, .2), .07),
        ("strap-carrier-back", (.097, -.105, .228), (.1, -1, .1), .07),
        ("welt-fold-outer-her-left", (.17, .0, .846), (1, .1, .35), .07),
        ("welt-fold-front-her-left", (.10, .07, .846), (.15, 1, .35), .07),
        ("collar-inner-zip-her-left", (.07, -.03, .19), (-1, .25, .1), .24),
        ("collar-from-above-her-left", (.097, -.06, .25), (.3, .4, 1), .16),
        ("collar-back-her-left", (.097, -.10, .235), (.2, -1, .15), .16),
        ("sole-and-heel-side-her-left", (.10, -.03, .06), (1, 0, .05), .32),
        ("heel-back", (0, -.10, .06), (0, -1, .1), .34),
        ("toe-front", (0, .10, .05), (0, 1, .2), .34),
        ("stocking-top-front-her-left", (.10, .08, .83), (.2, 1, .1), .20),
        ("stocking-top-outer-her-left", (.18, 0, .83), (1, .1, .1), .20),
        ("stocking-top-from-above-her-left", (.10, 0, .85), (.5, .7, 1), .26),
        ("stocking-top-back", (0, -.09, .83), (0, -1, .25), .40),
        ("stocking-top-inner-thighs", (0, .05, .84), (0, 1, .3), .24),
        ("stocking-into-boot-her-left", (.097, -.05, .25), (.7, 1, .5), .18),
        ("knee-her-left", (.09, .03, .50), (.5, 1, 0), .30),
    ],
    "choker": [
        ("choker-front", (0, .04, 1.55), (0, 1, .05), .16),
        ("choker-side", (0, 0, 1.56), (1, .2, .05), .18),
        ("choker-back-clasp", (0, -.07, 1.575), (0, -1, .1), .12),
        ("pendant-side-on", (0, .042, 1.53), (1, .1, .05), .07),
        ("pendant-from-above", (0, .042, 1.53), (.2, .5, 1), .08),
        ("bail-under-band", (0, .04, 1.56), (.3, 1, -.4), .05),
        ("choker-from-above", (0, 0, 1.57), (0, .2, 1), .16),
    ],
    "glove": [
        ("top-band-front", (-.26, -.04, 1.40), (0, 1, .1), .18),
        ("top-band-back", (-.26, -.04, 1.40), (0, -1, .1), .18),
        ("top-band-from-above", (-.26, -.04, 1.40), (-.45, .2, 1), .16),
        ("top-band-hem-close", (-.26, .0, 1.405), (-.2, 1, .45), .05),
        ("elbow", (-.40, -.05, 1.30), (0, -1, .1), .26),
        ("knuckle-edge-back-of-hand", (-.64, .04, 1.16), (-.2, .3, 1), .16),
        ("knuckle-edge-palm", (-.64, .04, 1.14), (.2, -.3, -1), .16),
        ("thumb-opening", (-.605, .08, 1.155), (0, 1, .4), .12),
        ("thumb-opening-from-palm", (-.605, .08, 1.155), (-.3, .4, -1), .12),
        ("knuckle-hem-close", (-.655, .06, 1.155), (-1, .6, .5), .05),
        ("hand-end-on", (-.66, .04, 1.15), (-1, .2, .1), .14),
    ],
}


def label(folder, build):
    from PIL import Image, ImageDraw
    folder = Path(folder)
    shots = sorted(folder.glob("*.png"))
    for p in shots:
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0))
        d.text((8, 8), f"Harlequin {build} - {folder.name} - {p.stem}", fill=(255, 255, 255))
        im.save(p)
    print("labelled", len(shots))


def render(opts):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    item, out = opts["item"], Path(opts["out"])
    if not out.is_absolute():
        out = Path(__file__).resolve().parents[1] / out
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    BODY = opts.get("body", "HUM_F")
    body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
    if BODY != "HUM_F":
        m_ = np.load(Path(__file__).resolve().parents[1] / f"reference/game/bodies/map_HUM_F_{BODY}.npz")
        A_ = np.c_[m_["pos_a"][:, 0], -m_["pos_a"][:, 2], m_["pos_a"][:, 1]]
        B_ = np.c_[m_["pos_b"][:, 0], -m_["pos_b"][:, 2], m_["pos_b"][:, 1]]
        SCALE = {"GNO_F": 0.6}[BODY]                          # her height at the hip over Body Type 1's: .576/1.015 [measured]
        LOWER = ("garter-ring", "garter-clip", "stocking-top", "welt-fold")

        def carry(name, t, w):
            k = int(np.argmin(((A_ - np.array(t)) ** 2).sum(1)))
            t2 = B_[k] + (np.array(t) - A_[k]) * SCALE
            if any(x in name for x in LOWER):
                t2[2] -= 0.021
            return tuple(t2), w * SCALE
        CLOSE[item] = [(n, *carry(n, t, w)[:1], d, carry(n, t, w)[1]) for n, t, d, w in CLOSE[item]]
    pieces = [bpy.data.objects[n] for n in ITEMS[item]]
    worn = [bpy.data.objects[n] for n in WITH[item]]

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    CLAY, SKIN, GREY = mat("RV_Clay", (.82, .80, .76)), mat("RV_Skin", (.72, .58, .50)), mat("RV_Grey", (.45, .45, .47))
    COLS = [mat(f"RV_C{i}", c) for i, c in enumerate(PALETTE)]

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()

    def colours(piece_colours):
        for i, o in enumerate(pieces):
            paint(o, COLS[i % len(COLS)] if piece_colours else CLAY)
        for o in worn:
            paint(o, GREY)
        paint(body, SKIN)

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    sh.show_backface_culling = True            # the game culls back faces: an open underside shows as a hole
    res = int(opts.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("RV_Cam", bpy.data.cameras.new("RV_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    def P(o):
        return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    allp = np.vstack([P(o) for o in pieces])
    lo, hi = allp.min(0), allp.max(0)
    centre = (lo + hi) / 2
    span = float(max(hi[2] - lo[2], hi[0] - lo[0]) * 1.15 + .05)

    def shoot(name, target, d, scale, shown):
        for o in scene.objects:
            o.hide_render = o not in shown and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = .1, 10
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    if item == "boots" or "boots" in opts.get("mask", "boots"):   # the boots mask feet, shins and knees in game
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import meshlib as ml_
        code = ml_.body_region_codes(body, 150)
        hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
        bm.to_mesh(body.data)
        bm.free()
    on = set(pieces) | set(worn) | {body}
    side = (-1, .05, .05) if item == "glove" else (1, .05, .05)
    match = opts.get("match")
    if match:                                                    # only the close-ups whose names hold it, for a quick look
        for name, target, d, width in CLOSE[item]:
            if match in name:
                colours(False)
                shoot(f"close-{name}", target, d, width, on)
        print("RENDERED", out)
        return
    colours(False)
    for name, d in (("clay-front", (0, 1, .05)), ("clay-back", (0, -1, .08)), ("clay-her-left", (1, .05, .05)),
                    ("clay-her-right", (-1, .05, .05)), ("clay-three-quarter", (.7, 1, .25)),
                    ("clay-three-quarter-back", (-.7, -1, .25))):
        shoot(name, centre, d, span, on)
    for name, d in (("alone-front", (0, 1, .05)), ("alone-back", (0, -1, .08)), ("alone-side", side),
                    ("alone-from-above", (.2, .5, 1))):
        shoot(name, centre, d, span, set(pieces))
    colours(True)
    shoot("pieces-front", centre, (.35, 1, .1), span, on)
    shoot("pieces-back", centre, (-.35, -1, .1), span, on)
    for name, target, d, width in CLOSE[item]:
        colours(False)
        shoot(f"close-{name}", target, d, width, on)
        colours(True)
        shoot(f"close-{name}-pieces", target, d, width, on)
    print("RENDERED", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "label":
        label(sys.argv[2], sys.argv[3])
    else:
        args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        render(dict(a.split("=", 1) for a in args))
