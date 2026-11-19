"""Dorothy pieces beside the turnaround sheet's front view, scaled crotch to knee.

The turnaround is a drawn sheet, not a photo, so there is no camera to solve (photo_match.py solves the
photo's). Its front view is scaled and shifted so the crotch (z 0.95) and the knee (z 0.563) land on the
model's heights. Panels, left to right:
  - the sheet's front view at that scale
  - the same with the outline of the first set's pieces over it (red)
  - an orthographic front render of each set: the current pieces, the archived v1 pieces...
Horizontal lines mark the sheet's own landmarks (turnaround-landmarks.json) at their mapped heights, so a
feature that sits on its line matches the sheet's height. Renders are mirrored so the figure's right is on
the image's left, as on the sheet.

  python tools/compare_dorothy_turnaround.py --out=<png> --sets="v2=A,B;v1=v1_A,v1_B" [--context=C,D]
      [--tint=Piece:r,g,b;...] [--region-tint=Piece:1=r,g,b/2=r,g,b;...] [--z=0.47,1.03] [--size=500,700]
      [--blend=reference/game/workbench/dorothy.blend]

--context pieces (e.g. the shorts) are drawn in every render but left out of the outline. The tint options
work as in render_dorothy_review.py. Runs the portable Blender itself for the renders (Workbench, never
saves), then composes with Pillow.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANDMARKS = ROOT / "projects/dorothy-outfit/art/source/reference/turnaround-landmarks.json"
SHEET = ROOT / "projects/dorothy-outfit/art/source/reference/dorothy-turnaround.png"
CROTCH_Z, KNEE_Z = 0.95, 0.563     # HUM_F heights the sheet's crotch and knee map to (landmarks notes)


def opts(argv):
    return dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)


def parse_sets(text):
    return [(label, [n for n in names.split(",") if n]) for label, names in
            (s.split("=", 1) for s in text.split(";") if s)]


# ----------------------------------------------------------------------------------------- Blender side

def render_in_blender(o):
    import bpy
    from mathutils import Vector

    out_dir = Path(o["render-to"])
    sets = parse_sets(o["sets"])
    context = [n for n in o.get("context", "").split(",") if n]
    z0, z1 = (float(v) for v in o.get("z", "0.47,1.03").split(","))
    w, h = (int(v) for v in o.get("size", "500,700").split(","))
    scene = bpy.context.scene
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    missing = [n for _, names in sets for n in names + context if n not in bpy.data.objects]
    assert not missing, f"not in the workbench: {missing}"
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.cavity_type, sh.show_shadows = True, "BOTH", False
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.045, 0.045, 0.05)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_x, scene.render.resolution_y = w, h
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for slot in body.material_slots:
        if slot.material:
            slot.material.diffuse_color = (0.72, 0.55, 0.47, 1.0)
    for spec in filter(None, o.get("tint", "").split(";")):
        piece, rgb = spec.split(":")
        m = bpy.data.materials.new(f"DOR_CompareTint_{piece}")
        m.diffuse_color = tuple(float(c) for c in rgb.split(",")) + (1.0,)
        for slot in bpy.data.objects[piece].material_slots:
            slot.material = m
    for spec in filter(None, o.get("region-tint", "").split(";")):
        piece, regions = spec.split(":", 1)
        obj = bpy.data.objects[piece]
        tag = obj.data.attributes.get("DOR_Region")
        if tag is None:
            continue
        colours = {int(k): tuple(float(c) for c in rgb.split(",")) for k, rgb in
                   (r.split("=") for r in regions.split("/"))}
        base = len(obj.data.materials)
        for k, rgb in colours.items():
            m = bpy.data.materials.new(f"DOR_CompareRegion_{piece}_{k}")
            m.diffuse_color = rgb + (1.0,)
            obj.data.materials.append(m)
        for poly, d in zip(obj.data.polygons, tag.data):
            if d.value in colours:
                poly.material_index = base + list(colours).index(d.value)

    cam_data = bpy.data.cameras.new("DOR_CompareCam")
    cam_data.type, cam_data.ortho_scale = "ORTHO", z1 - z0      # the taller side spans z0..z1
    assert h >= w, "the ortho scale spans the height: give a portrait size"
    cam = bpy.data.objects.new("DOR_CompareCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    d = Vector((0, 1, 0))
    cam.location = Vector((0, 0, (z0 + z1) / 2)) + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

    def shoot(path, show, transparent):
        for ob in scene.objects:
            if ob.type == "MESH":
                ob.hide_render = ob not in show
        scene.render.film_transparent = transparent
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    ctx = [bpy.data.objects[n] for n in context]
    for label, names in sets:
        shoot(out_dir / f"{label}.png", [body, *ctx, *(bpy.data.objects[n] for n in names)], False)
    label, names = sets[0]
    shoot(out_dir / f"{label}_mask.png", [bpy.data.objects[n] for n in names], True)
    (out_dir / "frame.json").write_text(json.dumps(dict(z=[z0, z1], size=[w, h], sets=[s for s, _ in sets])))
    print("OUT renders", out_dir)


# ------------------------------------------------------------------------------------------- compose

def compose(o):
    import tempfile
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

    sys.path.insert(0, str(ROOT))
    from bg3outfits.tools import BLENDER, blender_env

    out = Path(o["out"]).resolve()
    blend = (ROOT / o.get("blend", "reference/game/workbench/dorothy.blend")).resolve()
    with tempfile.TemporaryDirectory(prefix="build-compare-") as tmp:
        args = [str(BLENDER), "--background", str(blend), "--python-exit-code", "1", "--python",
                str(Path(__file__).resolve()), "--", f"--render-to={tmp}"]
        args += [f"--{k}={v}" for k, v in o.items() if k not in ("out", "blend")]
        result = subprocess.run(args, capture_output=True, text=True, env=blender_env(), timeout=900)
        if result.returncode:
            raise SystemExit(result.stdout[-3000:] + result.stderr[-3000:])
        frame = json.loads((Path(tmp) / "frame.json").read_text())
        renders = {s: ImageOps.mirror(Image.open(Path(tmp) / f"{s}.png").convert("RGB")) for s in frame["sets"]}
        mask = ImageOps.mirror(Image.open(Path(tmp) / f"{frame['sets'][0]}_mask.png").getchannel("A"))

    (z0, z1), (w, h) = frame["z"], frame["size"]
    px_per_m = h / (z1 - z0)
    lm = json.loads(LANDMARKS.read_text(encoding="utf-8"))
    front = lm["views"]["front"]
    crotch_x, crotch_y = front["body"]["crotch"]
    knee_y = front["body"]["knee_R_estimate"][1]
    ref_per_m = (knee_y - crotch_y) / (CROTCH_Z - KNEE_Z)

    def sheet_y(z):
        return crotch_y + (CROTCH_Z - z) * ref_per_m

    def row(z):
        return (z1 - z) * px_per_m

    def z_of(y):
        return CROTCH_Z - (y - crotch_y) / ref_per_m

    k = px_per_m / ref_per_m                                     # panel pixels per sheet pixel
    box = (crotch_x - w / 2 / k, sheet_y(z1), crotch_x + w / 2 / k, sheet_y(z0))
    sheet = Image.open(SHEET).convert("RGB").transform((w, h), Image.EXTENT, box, Image.BICUBIC)
    edge = ImageChops.subtract(mask.point(lambda a: 255 if a > 127 else 0),
                               mask.point(lambda a: 255 if a > 127 else 0).filter(ImageFilter.MinFilter(3)))
    outlined = sheet.copy()
    outlined.paste((235, 30, 30), mask=edge.filter(ImageFilter.MaxFilter(3)))

    legs = front["legs_R"]
    marks = [("shorts hem", legs["shorts_hem_front"][1]), ("frill bottom, garter shows", legs["frill_bottom_front"][1]),
             ("stocking top", legs["stocking_top_front"][1]), ("ribbon", legs["ribbon_front"][1]),
             ("bow knot", legs["bow_knot"][1]), ("knee (estimate)", knee_y),
             ("tail end, inner", legs["tail_end_inner"][1]), ("tail end, outer", legs["tail_end_outer"][1])]
    bow_band = legs["bow_span_y"]

    panels = [("sheet front, scaled crotch-knee", sheet), (f"{frame['sets'][0]} outline on sheet", outlined)]
    panels += [(s, renders[s]) for s in frame["sets"]]
    margin, gap, title = 250, 10, 34
    canvas = Image.new("RGB", (margin + len(panels) * (w + gap), h + title + 8), (31, 31, 33))
    draw = ImageDraw.Draw(canvas, "RGBA")
    for i, (name, im) in enumerate(panels):
        x = margin + i * (w + gap)
        canvas.paste(im, (x, title))
        draw.text((x + 6, 10), name, fill=(235, 235, 235))
        y0, y1 = row(z_of(bow_band[0])) + title, row(z_of(bow_band[1])) + title
        draw.rectangle((x, y0, x + w, y1), fill=(90, 150, 255, 38))
    colours = [(255, 210, 60), (255, 150, 60), (120, 230, 120), (90, 170, 255), (90, 170, 255),
               (230, 230, 230), (200, 140, 255), (200, 140, 255)]
    for (name, y), c in zip(marks, colours):
        z = z_of(y)
        yy = row(z) + title
        for i in range(len(panels)):
            x = margin + i * (w + gap)
            for xs in range(x, x + w, 12):
                draw.line((xs, yy, min(xs + 7, x + w), yy), fill=c + (200,), width=1)
        draw.text((8, yy - 7), f"{name}  {y:g}px  z {z:.3f}", fill=c)
    draw.text((8, h + title - 30), f"blue band: bow span y {bow_band[0]}-{bow_band[1]}px", fill=(90, 170, 255))
    draw.text((8, h + title - 14), f"{k:.2f} panel px per sheet px", fill=(160, 160, 160))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print("OUT", out, canvas.size)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    o = opts(argv)
    if "render-to" in o:
        render_in_blender(o)
    else:
        compose(o)
