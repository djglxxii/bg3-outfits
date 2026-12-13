"""The Tangerine Tide tee's clay review (docs/garment-review.md section 4): clay on the body from the front, back, both
sides and three-quarter, the tee alone off the body, close-ups of the V, the back neck, a sleeve hem, the armhole, the
underarm and the hem; matte close-ups with the wireframe over them; raking-light glossy tiles lit from above, below and
the side (a dim fill so no side goes black). Reads the workbench and saves nothing. The V-neck band and the hem band are
painted on (the user, 2026-12-11): the tee is one piece.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/render_tangerine_tide_tee_review.py -- out=projects/tangerine-tide-clothes/review [res=800]

Then the sheet and the cut-through pictures (the system Python, with PIL), the source crop beside the front clay:
  python tools/render_tangerine_tide_tee_review.py sheet projects/tangerine-tide-clothes/review "<title>"

Renders are flipped to the game's handedness: her left is on the picture's right in a front view. Workbench axes:
+x her left, +y front, z up, metres.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIECES = ["TT_Tee"]
SOURCE = ROOT / "projects/tangerine-tide/reference/source/outfit.png"
SOURCE_CROP = (220, 300, 760, 760)          # the tee in the user's source picture (pixels)
SH, ARM = (.152, -.0326, 1.4763), (.830, -.060, -.555)
SLV = tuple(SH[i] + ARM[i] * .085 for i in range(3))
CLOSE = [
    ("v-point-front", (0, .15, 1.445), (0, 1, .05), .12),
    ("v-point-from-above", (0, .14, 1.445), (0, .6, 1), .12),
    ("v-point-side-on", (0, .14, 1.45), (1, .35, .1), .14),
    ("neck-left-shoulder", (.07, .0, 1.53), (.6, .5, .5), .14),
    ("neck-back", (0, -.07, 1.535), (0, -1, .25), .18),
    ("sleeve-hem-her-left", SLV, (.3, 1, .1), .12),
    ("sleeve-hem-end-on-her-left", SLV, ARM, .14),
    ("sleeve-hem-underside-her-left", SLV, (.25, .2, -1), .12),
    ("armhole-front-her-left", (.135, .05, 1.43), (.4, 1, .05), .16),
    ("armhole-back-her-left", (.135, -.06, 1.43), (.4, -1, .05), .16),
    ("underarm-her-left", (.15, -.02, 1.38), (.25, .3, -1), .16),
    ("bust-side-her-left", (.12, .09, 1.33), (.8, .6, 0), .18),
    ("hem-front", (0, .09, 1.18), (0, 1, .05), .22),
    ("hem-side-her-left", (.13, 0, 1.18), (1, .15, .05), .14),
    ("hem-from-below", (0, .02, 1.16), (0, .45, -1), .30),
    ("hem-back", (0, -.06, 1.18), (0, -1, .05), .22),
    ("underarm-back-straight-on-her-left", (.135, -.05, 1.40), (0, -1, 0), .14),
]
ALONE_CLOSE = [   # the same cameras with the tee alone (is it skin through the cloth, or the bare arm?)
    ("alone-underarm-back-straight-on-her-left", (.135, -.05, 1.40), (0, -1, 0), .14),
]
WIRE = [
    ("wire-v-edge", (0, .15, 1.45), (0, 1, .1), .08),
    ("wire-sleeve-cap-her-left", (.17, -.03, 1.48), (.6, .8, .35), .12),
    ("wire-sleeve-cap-from-above", (.16, -.03, 1.48), (.3, .2, 1), .12),
    ("wire-hem-front", (0, .10, 1.18), (0, 1, .05), .08),
]
RAKE = [   # name, centre, view (toward the camera), size, lights
    ("front-upper", (0, .12, 1.40), (0, 1, 0), .28, ("above", "below", "side")),
    ("front-lower", (0, .10, 1.24), (0, 1, 0), .28, ("above", "below", "side")),
    ("bust-side-her-left", (.12, .09, 1.33), (.8, .6, 0), .20, ("above", "below", "side")),
    ("back-upper", (0, -.09, 1.42), (0, -1, 0), .28, ("above", "below", "side")),
    ("back-lower", (0, -.07, 1.24), (0, -1, 0), .28, ("above", "below", "side")),
    ("underarm-her-left", (.15, -.02, 1.37), (.6, .1, -.8), .16, ("above", "below", "side")),
    ("underarm-her-right", (-.15, -.02, 1.37), (-.6, .1, -.8), .16, ("above", "below", "side")),
    ("sleeve-underside-her-left", SLV, (.3, .2, -1), .14, ("above", "below", "side")),
    ("v-point", (0, .15, 1.445), (0, 1, 0), .14, ("above", "below", "side")),
    ("hem-front", (0, .10, 1.185), (0, 1, 0), .14, ("above", "below", "side")),
    ("hem-side-her-left", (.13, 0, 1.185), (1, 0, 0), .14, ("above", "below", "side")),
    ("hem-side-her-right", (-.13, 0, 1.185), (-1, 0, 0), .14, ("above", "below", "side")),
    ("hem-back", (0, -.07, 1.185), (0, -1, 0), .14, ("above", "below", "side")),
    ("bust-side-her-right", (-.12, .09, 1.33), (-.8, .6, 0), .20, ("above", "below", "side")),
    ("sleeve-cap-her-left", (.17, -.03, 1.47), (.55, .1, .85), .16, ("above", "below", "side")),
    ("sleeve-top-her-left", (.20, -.035, 1.45), (.3, .95, .25), .16, ("above", "below", "side")),
    ("shoulder-neck-her-left", (.08, -.03, 1.53), (.15, .1, 1), .16, ("above", "below", "side")),
    ("neck-side-her-left", (.065, -.01, 1.52), (1, .25, .3), .14, ("above", "below", "side")),
]


def render(opts):
    import bpy
    import numpy as np
    from mathutils import Vector

    out = Path(opts["out"])
    out = out if out.is_absolute() else ROOT / out
    clay_dir, rake_dir = out / "tee-clay", out / "raking"
    clay_dir.mkdir(parents=True, exist_ok=True)
    rake_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    pieces = [bpy.data.objects[n] for n in PIECES]

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    CLAY, SKIN, WIREM = mat("RV_Clay", (.82, .80, .76)), mat("RV_Skin", (.72, .58, .50)), mat("RV_Wire", (.05, .05, .08))

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()
    for o in pieces:
        paint(o, CLAY)
    paint(body, SKIN)
    wire = bpy.data.objects.new("RV_Wire", pieces[0].data.copy())
    scene.collection.objects.link(wire)
    wire.matrix_world = pieces[0].matrix_world
    paint(wire, WIREM)
    mod = wire.modifiers.new("w", "WIREFRAME")
    mod.thickness, mod.use_even_offset, mod.use_replace = 0.00018, False, True   # even offset spikes at sharp corners

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    sh.show_backface_culling = True            # the game culls back faces: an open side shows as a hole
    res = int(opts.get("res", 800))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("RV_Cam", bpy.data.cameras.new("RV_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    allp = np.vstack([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in pieces])
    lo, hi = allp.min(0), allp.max(0)
    centre = (lo + hi) / 2
    span = float(max(hi[2] - lo[2], hi[0] - lo[0]) * 1.12 + .04)

    def shoot(name, target, d, scale, shown, folder=clay_dir):
        for o in scene.objects:
            o.hide_render = o not in shown and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = .1, 10
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        scene.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    on = set(pieces) | {body}
    for name, d in (("clay-front", (0, 1, .05)), ("clay-back", (0, -1, .08)), ("clay-her-left", (1, .05, .05)),
                    ("clay-her-right", (-1, .05, .05)), ("clay-three-quarter", (.7, 1, .25)),
                    ("clay-three-quarter-back", (-.7, -1, .25))):
        shoot(name, centre, d, span, on)
    for name, d in (("alone-front", (0, 1, .05)), ("alone-back", (0, -1, .08)), ("alone-her-left", (1, .05, .05)),
                    ("alone-from-below", (.15, .3, -1))):
        shoot(name, centre, d, span, set(pieces))
    for name, target, d, width in ALONE_CLOSE:
        shoot(name, target, d, width, set(pieces))
    for name, target, d, width in CLOSE:
        shoot(f"close-{name}", target, d, width, on)
    sh.show_cavity = False
    for name, target, d, width in WIRE:
        shoot(name, target, d, width, on | {wire})
    sh.show_cavity = True
    wire.hide_render = True
    cam.scale = (1, 1, 1)

    # raking light: rakelib's stage (glossy override, one sun 17 deg off the surface), with a fill so no side goes black
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import rakelib
    with rakelib._Stage(PIECES) as st:
        bg = next(n for n in st.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (.20, .20, .20, 1)   # a fill: the far sides read, not black
        st.sun.data.use_shadow = False   # the relief reads from the light's angle; EEVEE's grazing shadow map steps in patches
        for name, target, d, size, lights in RAKE:
            n = Vector(d).normalized()
            st.cam.location = Vector(target) + n * 3.0
            st.cam.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
            st.cam.data.ortho_scale = size
            st.cam.scale = (-1, 1, 1)
            bpy.context.view_layer.update()
            up = st.cam.matrix_world.col[1].xyz.normalized()
            right = st.cam.matrix_world.col[0].xyz.normalized()
            for light in lights:
                t = {"above": up, "below": -up, "side": right}[light]
                s = n * math.sin(math.radians(rakelib.ELEVATION)) + t * math.cos(math.radians(rakelib.ELEVATION))
                st.sun.rotation_euler = s.to_track_quat("Z", "Y").to_euler()
                st.scene.render.filepath = str(rake_dir / f"TT_Tee_{name}_{light}.png")
                bpy.ops.render.render(write_still=True)
    print("RENDERED", out)


def sections(review):
    """Cut-through pictures from the generator's tee-sections.json: skin, tape-measure line and cloth."""
    from PIL import Image, ImageDraw
    sec = json.loads((review / "tee-sections.json").read_text(encoding="utf-8"))
    made = []

    def draw(name, data, window, px_mm, labels, tape=None):
        (u0, u1), (v0, v1) = window
        W, H = int((u1 - u0) * 1000 * px_mm), int((v1 - v0) * 1000 * px_mm)
        im = Image.new("RGB", (W, H + 30), (25, 25, 28))
        d = ImageDraw.Draw(im)

        def P(p):
            return ((p[0] - u0) * 1000 * px_mm, 30 + (v1 - p[1]) * 1000 * px_mm)
        if tape:
            pts = [P(p) for p in tape] + [P(tape[0])]
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=(230, 60, 60), width=2)
        for a, b in data["skin"]:
            d.line([P(a), P(b)], fill=(205, 160, 130), width=2)
        for a, b in data["tee"]:
            d.line([P(a), P(b)], fill=(120, 200, 255), width=2)
        for y in range(0, int((v1 - v0) * 1000) + 1, 10):
            d.line([(0, 30 + y * px_mm), (6, 30 + y * px_mm)], fill=(150, 150, 150))
        d.line([(10, H + 20), (10 + 10 * px_mm, H + 20)], fill=(255, 255, 255), width=3)
        d.text((12 + 10 * px_mm, H + 13), "10 mm", fill=(255, 255, 255))
        d.text((6, 6), labels, fill=(255, 255, 255))
        p = review / f"{name}.png"
        im.save(p)
        made.append(p)

    cz = sec["cleavage_z"]
    draw("tee-section-cleavage", sec["cleavage"], ((-.09, .09), (.04, .20)), 5,
         f"Horizontal cut at z {cz:.4f} (the default hull-depth maximum): skin tan, tape line red, tee blue; front up, her left right",
         tape=sec["cleavage"]["tape"])
    vz = sec["v_point_z"]
    draw("tee-section-v-point", sec["centre"], ((.08, .20), (vz - .06, vz + .04)), 8,
         f"Cut on the centre line at the V (her front to the right): the turned edge at z {vz:.4f}")
    draw("tee-section-hem-front", sec["centre"], ((.02, .16), (1.135, 1.215)), 8,
         "Centre line, front hem (front to the right): turned hem z 115.9 cm, waistband top 117.9 (pressed in below 118.5), ring 120.0")
    draw("tee-section-hem-back", sec["centre"], ((-.16, -.02), (1.135, 1.215)), 8,
         "Centre line, back hem (back to the left): turned hem 115.9 cm, pressed in below 118.5")
    draw("tee-section-hem-side", sec["side"], ((.06, .20), (1.135, 1.215)), 8,
         "Across her side (plane through the body's axis, front-back), her left to the right: the hem at the side seam")
    sn = sec["shoulder_neck"]
    draw("tee-section-shoulder-neck", sn, ((sn["point"][1] - .06, sn["point"][1] + .06), (sn["point"][2] - .07, sn["point"][2] + .02)), 7,
         f"Front-back cut at x {sn['x']:.4f} through the shoulder-neck point (front to the right): does the neck edge lift?")
    ah = sec["armhole"]
    draw("tee-section-armhole", ah, ((.05, .22), (1.34, 1.53)), 5,
         f"Side-to-side cut at y {ah['y']:.4f} (through the shoulder joint), her left: across the armhole seam, top and underarm")
    return made


def sheet(review, title):
    from PIL import Image, ImageDraw
    review = Path(review)
    clay, rake = review / "tee-clay", review / "raking"
    sec = sections(review)
    T = 360

    def tile(img, caption):
        img = img.convert("RGB")
        img.thumbnail((T, T))
        t = Image.new("RGB", (T, T + 22), (20, 20, 20))
        t.paste(img, ((T - img.width) // 2, 22 + (T - img.height) // 2))
        ImageDraw.Draw(t).text((6, 5), caption, fill=(255, 255, 255))
        return t

    rows = [[tile(Image.open(SOURCE).crop(SOURCE_CROP), "source (the user's picture)")] +
            [tile(Image.open(clay / f"{n}.png"), n) for n in ("clay-front", "clay-back", "clay-her-left", "clay-her-right", "clay-three-quarter")]]
    rows.append([tile(Image.open(clay / f"{n}.png"), n) for n in
                 ("clay-three-quarter-back", "alone-front", "alone-back", "alone-her-left", "alone-from-below")])
    names = [f"close-{c[0]}" for c in CLOSE] + [c[0] for c in ALONE_CLOSE] + [w[0] for w in WIRE]
    for i in range(0, len(names), 6):
        rows.append([tile(Image.open(clay / f"{n}.png"), n) for n in names[i:i + 6]])
    rk = sorted(rake.glob("*.png"))
    for i in range(0, len(rk), 6):
        rows.append([tile(Image.open(p), "raking " + p.stem.replace("TT_Tee_", "")) for p in rk[i:i + 6]])
    for i in range(0, len(sec), 6):
        rows.append([tile(Image.open(p), p.stem) for p in sec[i:i + 6]])
    W = 6 * T
    H = 40 + sum(T + 22 for _ in rows)
    S = Image.new("RGB", (W, H), (35, 35, 35))
    ImageDraw.Draw(S).text((8, 12), title, fill=(255, 255, 255))
    y = 40
    for r in rows:
        for j, t in enumerate(r):
            S.paste(t, (j * T, y))
        y += T + 22
    dest = review / "tee-clay-sheet.png"
    S.save(dest)
    print("sheet", dest, S.size)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sheet":
        sheet(sys.argv[2], sys.argv[3])
    else:
        args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        render(dict(a.split("=", 1) for a in args))
