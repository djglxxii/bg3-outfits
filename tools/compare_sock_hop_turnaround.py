"""Sock Hop pieces beside the turnaround sheet's front, side and back views, on the sheet's torso scale.

The sheet is drawn in a T-pose, HUM_F stands in an A-pose, so the arms and shoulders won't line up; the torso does. Heights:
the belt's middle (sheet row 216.75) at HUM_F's narrowest waist, z 1.234, and the bust's apex (row 190) at hers, z 1.390,
which gives 5.83 mm a pixel (tools/create_sock_hop_top.py). Each view's middle is the belt's middle on the sheet. Per view,
left to right:
  - the sheet's view at that scale
  - the same with the outline of the pieces over it (red)
  - an orthographic render of the body and the pieces from the same side (the side view from her left, front to the right,
    as the sheet's side view faces)
Dashed lines mark heights read off the sheet.

  python tools/compare_sock_hop_turnaround.py --out=<png> --pieces=SH_Top,SH_Collar [--context=SH_Belt,SH_SkirtB1]
      [--z=1.10,1.62] [--size=520,620] [--blend=reference/game/workbench/sock-hop.blend] [--scale=skirt]

--context objects come from reference/game/workbench/sock-hop-test.blend (the rough test), drawn but not outlined.
Runs the portable Blender itself (Workbench, never saves), then composes with Pillow.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "projects/sock-hop-dress/art/source/reference/sock-hop-turnaround.png"
PX = 5.83e-3
WAIST_Z, WAIST_ROW = 1.234, 216.75
MID_X = {"front": 126.0, "side": 478.5, "back": 801.0}   # the belt's middle on each view
VIEWS = {"front": (0, 1, 0), "side": (1, 0, 0), "back": (0, -1, 0)}
MARKS = (("collar, front middle", 177.5), ("collar, back middle", 182), ("bust apex", 190), ("armpit", 185),
         ("belt top", 211.5), ("belt bottom", 221.5))
COLOURS = {"SH_Top": (0.86, 0.42, 0.58), "SH_Collar": (0.93, 0.93, 0.93), "SH_Belt": (0.03, 0.03, 0.03), "SH_Buckle": (0.16, 0.16, 0.17), "SH_Skirt": (0.07, 0.06, 0.08),
           "SH_SkirtB1": (0.07, 0.06, 0.08)}


def opts(argv):
    return dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)


# ----------------------------------------------------------------------------------------- Blender side
def render_in_blender(o):
    import bpy
    from mathutils import Vector

    out_dir = Path(o["render-to"])
    pieces = [bpy.data.objects[n] for n in o["pieces"].split(",")]
    context = []
    names = [n for n in o.get("context", "").split(",") if n]
    if names:
        with bpy.data.libraries.load(str(ROOT / "reference/game/workbench/sock-hop-test.blend")) as (src, dst):
            dst.objects = [n for n in names if n in src.objects]
        for ob in dst.objects:
            ob.modifiers.clear()
            ob.parent = None
            bpy.context.scene.collection.objects.link(ob)
            context.append(ob)
    z0, z1 = (float(v) for v in o.get("z", "1.10,1.62").split(","))
    w, h = (int(v) for v in o.get("size", "520,620").split(","))
    scene = bpy.context.scene
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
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
    skin = bpy.data.materials.new("SH_CompareSkin")
    skin.diffuse_color = (0.72, 0.55, 0.47, 1.0)
    for slot in body.material_slots:
        slot.material = skin
    mats = {}
    for ob in pieces + context:
        m = bpy.data.materials.new("SH_Compare_" + ob.name)
        m.diffuse_color = (*COLOURS.get(ob.name, (0.5, 0.7, 0.9)), 1.0)
        ob.data.materials.clear()
        ob.data.materials.append(m)
        for p in ob.data.polygons:
            p.material_index = 0
        mats[ob.name] = m
    cam_data = bpy.data.cameras.new("SH_CompareCam")
    cam_data.type, cam_data.ortho_scale = "ORTHO", (z1 - z0) * max(w, h) / h
    cam = bpy.data.objects.new("SH_CompareCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    def shoot(path, show):
        for ob in scene.objects:
            if ob.type == "MESH":
                ob.hide_render = ob not in show
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    black = bpy.data.materials.new("SH_CompareBlack")
    black.diffuse_color = (0, 0, 0, 1)
    white = bpy.data.materials.new("SH_CompareWhite")
    white.diffuse_color = (1, 1, 1, 1)
    for view, direction in VIEWS.items():
        d = Vector(direction)
        cam.location = Vector((0, 0, (z0 + z1) / 2)) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sh.light, sh.show_cavity = "STUDIO", True
        body.material_slots[0].material = skin
        for ob in pieces + context:
            ob.material_slots[0].material = mats[ob.name]
        for slot in body.material_slots:
            slot.material = skin
        shoot(out_dir / f"{view}.png", [body, *pieces, *context])
        sh.light, sh.show_cavity = "FLAT", False
        for slot in body.material_slots:
            slot.material = black
        for ob in context:
            ob.material_slots[0].material = black
        for ob in pieces:
            ob.material_slots[0].material = white
        shoot(out_dir / f"{view}_mask.png", [body, *pieces, *context])
    (out_dir / "frame.json").write_text(json.dumps(dict(z=[z0, z1], size=[w, h])))
    print("OUT renders", out_dir)


# ------------------------------------------------------------------------------------------- compose
def compose(o):
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    sys.path.insert(0, str(ROOT))
    from bg3outfits.tools import BLENDER, blender_env

    out = Path(o["out"]).resolve()
    blend = (ROOT / o.get("blend", "reference/game/workbench/sock-hop.blend")).resolve()
    with tempfile.TemporaryDirectory(prefix="build-compare-") as tmp:
        args = [str(BLENDER), "--background", str(blend), "--python-exit-code", "1",
                "--python", str(Path(__file__).resolve()), "--", f"--render-to={tmp}"]
        args += [f"--{k}={v}" for k, v in o.items() if k not in ("out", "blend", "scale")]
        result = subprocess.run(args, capture_output=True, text=True, env=blender_env(), timeout=900)
        if result.returncode:
            raise SystemExit(result.stdout[-3000:] + result.stderr[-3000:])
        frame = json.loads((Path(tmp) / "frame.json").read_text())
        renders = {v: Image.open(Path(tmp) / f"{v}.png").convert("RGB") for v in VIEWS}
        masks = {v: Image.open(Path(tmp) / f"{v}_mask.png").convert("L") for v in VIEWS}

    (z0, z1), (w, h) = frame["z"], frame["size"]
    # --scale=skirt: the rough test's skirt scale, 5.02 mm a pixel with sheet row 307 at z .774 (tools/create_sock_hop_skirt.py)
    px_, waist_z, waist_row = (5.02e-3, .774, 307.0) if o.get("scale") == "skirt" else (PX, WAIST_Z, WAIST_ROW)
    px_per_m = h / (z1 - z0)
    ref_per_m = 1.0 / px_
    k = px_per_m / ref_per_m
    src = Image.open(SHEET).convert("RGB")
    panels = []

    def sheet_y(z):
        return waist_row + (waist_z - z) * ref_per_m
    for view in VIEWS:
        box = (MID_X[view] - w / 2 / k, sheet_y(z1), MID_X[view] + w / 2 / k, sheet_y(z0))
        sheet = src.transform((w, h), Image.EXTENT, box, Image.BICUBIC)
        solid = masks[view].point(lambda a: 255 if a > 127 else 0)
        edge = ImageChops.subtract(solid, solid.filter(ImageFilter.MinFilter(3)))
        outlined = sheet.copy()
        outlined.paste((235, 30, 30), mask=edge.filter(ImageFilter.MaxFilter(3)))
        panels += [(f"sheet {view}", sheet), (f"outline on sheet {view}", outlined), (f"render {view}", renders[view])]
    margin, gap, title = 200, 8, 30
    canvas = Image.new("RGB", (margin + len(panels) * (w + gap), h + title + 8), (31, 31, 33))
    draw = ImageDraw.Draw(canvas, "RGBA")
    for i, (name, im) in enumerate(panels):
        x = margin + i * (w + gap)
        canvas.paste(im, (x, title))
        draw.text((x + 6, 9), name, fill=(235, 235, 235))
    palette = [(255, 210, 60), (255, 150, 60), (120, 230, 120), (90, 170, 255), (200, 140, 255), (230, 230, 230)]
    for n, (name, row) in enumerate(MARKS):
        z = waist_z - (row - waist_row) * px_
        yy = title + (z1 - z) * px_per_m
        c = palette[n % len(palette)]
        for i in range(len(panels)):
            x = margin + i * (w + gap)
            for xs in range(x, x + w, 12):
                draw.line((xs, yy, min(xs + 6, x + w), yy), fill=c + (190,), width=1)
        draw.text((6, yy - 7), f"{name}  z {z:.3f}", fill=c)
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
