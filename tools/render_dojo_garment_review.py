"""The Dojo garment review's renders (docs/garment-review.md section 4), after tools/render_harlequin_garment_review.py: for one
item, clay views on the body (front, back, both sides, three-quarter), views with a colour per piece, close-ups of
every overlap, closure and edge, and the garment alone off the body. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/render_dojo_garment_review.py -- item=dress out=<folder> [res=900] [match=<close-up name part>]

Then the labels and a contact sheet (the system Python, with PIL):
  python tools/render_dojo_garment_review.py label <folder> <build>

Renders are flipped to the game's handedness: her left is on the picture's right in a front view. Blender axes in the
workbench: +x her left, +y front, z up, metres.
"""
import sys
from pathlib import Path

ITEMS = {
    "dress": ["DJ_Dress", "DJ_CollarBand", "DJ_Obi", "DJ_Binding"],
    "dress-blind": ["DJ_Dress", "DJ_Panels", "DJ_Obi"],   # the blind tailor's dress (2026-12-16): bands in the dress, bindings painted; panels cloth (v5)
}
WITH = {"dress": [], "dress-blind": []}
PALETTE = [(.35, .3, .7), (.95, .75, .15), (.85, .25, .2), (.2, .75, .8), (.3, .75, .35), (.95, .5, .75),
           (.6, .45, .25), (.9, .9, .9)]
# close-ups: name, target (x, y, z), view direction (from the target toward the camera), width in metres
CLOSE = {
    "dress": [
        ("obi-front", (0, .14, 1.245), (0, 1, .08), .32),
        ("obi-top-edge-band-end-her-right", (-.05, .135, 1.30), (-.3, 1, .35), .10),
        ("obi-top-edge-from-above", (0, .05, 1.30), (0, .35, 1), .34),
        ("obi-back-closure", (0, -.07, 1.245), (0, -1, .08), .32),
        ("obi-side-her-left", (.13, 0, 1.245), (1, 0, .05), .30),
        ("obi-side-her-right", (-.13, 0, 1.245), (-1, 0, .05), .30),
        ("obi-lower-edge-over-front-panel", (0, .12, 1.185), (0, 1, -.45), .30),
        ("obi-lower-edge-over-back-panel", (0, -.09, 1.185), (0, -1, -.45), .30),
        ("obi-from-below", (0, .02, 1.17), (0, .25, -1), .40),
        ("the-crossing", (0, .15, 1.37), (0, 1, .1), .16),
        ("armhole-her-left", (.12, .0, 1.43), (.45, .35, 1), .22),
        ("armhole-her-right", (-.12, .0, 1.43), (-.45, .35, 1), .22),
        ("armhole-her-left-bottom-close", (.115, .02, 1.38), (.4, .6, 1), .08),
        ("panel-side-binding-her-left-front", (.105, .09, .95), (1, .4, .05), .12),
        ("back-neck", (0, -.09, 1.53), (0, -1, .3), .18),
    ],
}
CLOSE["dress-blind"] = [c for c in CLOSE["dress"] if c[0] != "the-crossing"] + [
    ("the-crossing", (0, .14, 1.32), (0, 1, .1), .16),
    ("the-v", (0, .13, 1.42), (0, 1, .15), .26),
    ("collar-band-her-left-shoulder", (.075, .0, 1.53), (.5, .4, 1), .14),
    ("panel-side-gap-her-left", (.15, 0, 1.0), (1, 0, .05), .40),
    ("hem-front", (0, .1, .63), (0, 1, -.3), .40),
    ("hem-back-centre", (0, -.12, .63), (0, -1, -.3), .30),
]


def label(folder, build):
    from PIL import Image, ImageDraw
    folder = Path(folder)
    shots = sorted(folder.glob("*.png"))
    for p in shots:
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0))
        d.text((8, 8), f"Dojo {build} - {folder.name} - {p.stem}", fill=(255, 255, 255))
        im.save(p)
    print("labelled", len(shots))
    tiles = [Image.open(p).convert("RGB").resize((360, 360)) for p in shots]
    cols = 6
    sheet = Image.new("RGB", (cols * 360, ((len(tiles) + cols - 1) // cols) * 360), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 360, (i // cols) * 360))
    sheet.save(folder.parent / f"{folder.name}-sheet.png")
    print("sheet", folder.parent / f"{folder.name}-sheet.png")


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
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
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
    for o in pieces:                           # a mesh the game draws two-sided (the cloth panels): both faces shown
        if o.get("dj_two_sided") and "RV_2S" not in o.modifiers:
            m2 = o.modifiers.new("RV_2S", "SOLIDIFY")
            m2.thickness, m2.offset, m2.use_rim = 0.0002, -1.0, False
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

    if "boots" in opts.get("mask", ""):                          # the boots mask feet, shins and knees in game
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
                colours(True)
                shoot(f"close-{name}-pieces", target, d, width, on)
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
