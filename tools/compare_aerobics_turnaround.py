"""Aerobics pieces beside the turnaround sheet's front and back views, on the sheet's torso scale.

The turnaround is a drawn sheet, not a photo, so there is no camera to solve. Each view is scaled by its own
two landmarks (turnaround-landmarks.json): the natural waist to z 1.23 and the gusset bottom to z 0.95, which
gives 4.956 mm/px on the front view and 5.283 on the back. Per view, left to right:
  - the sheet's view at that scale
  - the same with the outline of the pieces over it (red)
  - an orthographic render of the body and the pieces from the same side
Dashed lines mark the sheet's own landmarks at their mapped heights, so a feature that sits on its line matches
the sheet's height. Widths are not expected to match everywhere: the drawn figure is 16-21% wider than HUM_F at
the top of the torso, and the generators scale the sheet's widths by HUM_F's (create_aerobics_leotard.py, k_of).

  python tools/compare_aerobics_turnaround.py --out=<png> --pieces=AER_Leotard [--z=0.90,1.58] [--size=500,700]
      [--blend=reference/game/workbench/aerobics.blend] [--before=tools/create_aerobics_leotard.py]

Runs the portable Blender itself (Workbench, never saves; --before scripts run first in the same session, so an
unsaved generator result can be compared), then composes with Pillow.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANDMARKS = ROOT / "projects/aerobics-leotard/art/source/reference/turnaround-landmarks.json"
SHEET = ROOT / "projects/aerobics-leotard/art/source/reference/aerobics-turnaround.png"
WAIST_Z = 1.23            # HUM_F heights the sheet's waist and gusset bottom map to (landmarks notes)
VIEWS = {"front": (0, 1, 0), "back": (0, -1, 0)}


def opts(argv):
    return dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)


# ----------------------------------------------------------------------------------------- Blender side
def render_in_blender(o):
    import bpy
    from mathutils import Vector

    out_dir = Path(o["render-to"])
    pieces = [bpy.data.objects[n] for n in o["pieces"].split(",")]
    z0, z1 = (float(v) for v in o.get("z", "0.90,1.58").split(","))
    w, h = (int(v) for v in o.get("size", "500,700").split(","))
    assert h >= w, "the ortho scale spans the height: give a portrait size"
    scene = bpy.context.scene
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.cavity_type, sh.show_shadows = True, "BOTH", False
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.045, 0.045, 0.05)       # dark enough for the mask's threshold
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
    tint = bpy.data.materials.new("AER_CompareTint")
    tint.diffuse_color = (0.86, 0.24, 0.52, 1.0)
    purple = bpy.data.materials.new("AER_CompareBelt")       # the belt and its hardware (Cloth_Secondary)
    purple.diffuse_color = (0.42, 0.22, 0.78, 1.0)

    def tint_of(ob):
        return purple if ob.name in ("AER_Belt", "AER_Buckle", "AER_Slider") else tint

    for ob in pieces:
        for slot in ob.material_slots:
            slot.material = tint_of(ob)

    cam_data = bpy.data.cameras.new("AER_CompareCam")
    cam_data.type, cam_data.ortho_scale = "ORTHO", z1 - z0
    cam = bpy.data.objects.new("AER_CompareCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    def shoot(path, show, transparent):
        for ob in scene.objects:
            if ob.type == "MESH":
                ob.hide_render = ob not in show
        scene.render.film_transparent = transparent
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    black = bpy.data.materials.new("AER_CompareBlack")
    black.diffuse_color = (0, 0, 0, 1)
    white = bpy.data.materials.new("AER_CompareWhite")
    white.diffuse_color = (1, 1, 1, 1)
    body_mats = [slot.material for slot in body.material_slots]
    for view, direction in VIEWS.items():
        d = Vector(direction)
        cam.location = Vector((0, 0, (z0 + z1) / 2)) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sh.light, sh.show_cavity = "STUDIO", True
        for slot, m in zip(body.material_slots, body_mats):
            slot.material = m
        for ob in pieces:
            for slot in ob.material_slots:
                slot.material = tint_of(ob)
        shoot(out_dir / f"{view}.png", [body, *pieces], False)
        # The mask: the pieces white and the body black, flat lit, so the body hides what it covers (through the
        # back scoop the inside of the front would otherwise count).
        sh.light, sh.show_cavity = "FLAT", False
        for slot in body.material_slots:
            slot.material = black
        for ob in pieces:
            for slot in ob.material_slots:
                slot.material = white
        shoot(out_dir / f"{view}_mask.png", [body, *pieces], False)
    (out_dir / "frame.json").write_text(json.dumps(dict(z=[z0, z1], size=[w, h])))
    print("OUT renders", out_dir)


# ------------------------------------------------------------------------------------------- compose
def landmarks_of(view):
    """(name, sheet y) for the landmarks the view's sheet records."""
    get = lambda *keys: _dig(view, keys)   # noqa: E731
    marks = [("strap top", get("straps", "top_y")), ("V bottom", get("neckline_v", "bottom_y")),
             ("scoop bottom", get("scoop", "bottom_y")), ("armhole side bottom", get("armhole", "side_meets_silhouette_y")),
             ("belt band", get("belt", "band_y")), ("leg-line apex", get("leg_line", "apex_y")),
             ("gusset bottom", get("body", "gusset_bottom_y"))]
    out = []
    for name, y in marks:
        if y is None:
            continue
        out.append((name, sum(y) / len(y) if isinstance(y, list) else y))
    return out


def _dig(d, keys):
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def compose(o):
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    sys.path.insert(0, str(ROOT))
    from bg3outfits.tools import BLENDER, blender_env

    out = Path(o["out"]).resolve()
    blend = (ROOT / o.get("blend", "reference/game/workbench/aerobics.blend")).resolve()
    with tempfile.TemporaryDirectory(prefix="build-compare-") as tmp:
        args = [str(BLENDER), "--background", str(blend), "--python-exit-code", "1"]
        for script in filter(None, o.get("before", "").split(",")):
            args += ["--python", str(ROOT / script)]
        args += ["--python", str(Path(__file__).resolve()), "--", f"--render-to={tmp}"]
        args += [f"--{k}={v}" for k, v in o.items() if k not in ("out", "blend", "before")]
        result = subprocess.run(args, capture_output=True, text=True, env=blender_env(), timeout=900)
        if result.returncode:
            raise SystemExit(result.stdout[-3000:] + result.stderr[-3000:])
        frame = json.loads((Path(tmp) / "frame.json").read_text())
        renders = {v: Image.open(Path(tmp) / f"{v}.png").convert("RGB") for v in VIEWS}
        masks = {v: Image.open(Path(tmp) / f"{v}_mask.png").convert("L") for v in VIEWS}

    (z0, z1), (w, h) = frame["z"], frame["size"]
    px_per_m = h / (z1 - z0)
    lm = json.loads(LANDMARKS.read_text(encoding="utf-8"))
    src = Image.open(SHEET).convert("RGB")
    panels, lines = [], []
    for view in VIEWS:
        v = lm["views"][view]
        ref_per_m = 1000.0 / v["mm_per_px"]
        waist_y, mid_x = v["body"]["waist_narrowest_y"], v["midline_x"]

        def sheet_y(z, waist_y=waist_y, ref_per_m=ref_per_m):
            return waist_y + (WAIST_Z - z) * ref_per_m

        k = px_per_m / ref_per_m                                 # panel pixels per sheet pixel
        box = (mid_x - w / 2 / k, sheet_y(z1), mid_x + w / 2 / k, sheet_y(z0))
        sheet = src.transform((w, h), Image.EXTENT, box, Image.BICUBIC)
        solid = masks[view].point(lambda a: 255 if a > 127 else 0)
        edge = ImageChops.subtract(solid, solid.filter(ImageFilter.MinFilter(3)))
        outlined = sheet.copy()
        outlined.paste((235, 30, 30), mask=edge.filter(ImageFilter.MaxFilter(3)))
        first = len(panels)
        panels += [(f"sheet {view}, torso scale", sheet), (f"outline on sheet {view}", outlined),
                   (f"render {view}", renders[view])]
        for name, y in landmarks_of(v):
            z = WAIST_Z - (y - waist_y) / ref_per_m
            lines.append((first, first + 3, f"{view}: {name}  y {y:g}  z {z:.3f}", (z1 - z) * px_per_m))

    margin, gap, title = 260, 10, 34
    canvas = Image.new("RGB", (margin + len(panels) * (w + gap), h + title + 8), (31, 31, 33))
    draw = ImageDraw.Draw(canvas, "RGBA")
    for i, (name, im) in enumerate(panels):
        x = margin + i * (w + gap)
        canvas.paste(im, (x, title))
        draw.text((x + 6, 10), name, fill=(235, 235, 235))
    palette = [(255, 210, 60), (255, 150, 60), (120, 230, 120), (90, 170, 255), (200, 140, 255), (230, 230, 230),
               (255, 120, 160)]
    label_y = {}
    for n, (i0, i1, text, yy) in enumerate(lines):
        c = palette[n % len(palette)]
        yy += title
        for i in range(i0, i1):
            x = margin + i * (w + gap)
            for xs in range(x, x + w, 12):
                draw.line((xs, yy, min(xs + 7, x + w), yy), fill=c + (200,), width=1)
        ly = yy - 7
        while any(abs(ly - o_) < 12 for o_ in label_y):
            ly += 12
        label_y[ly] = True
        draw.text((8, ly), text, fill=c)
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
