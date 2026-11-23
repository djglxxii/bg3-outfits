"""Aerobics sweatbands review sheet: the bands on several of the heads that wear the HUM_F fit, and the wristbands.

Run after tools/create_aerobics_sweatbands.py in the same Blender session (the workbench isn't saved before the
stage is approved):

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/create_aerobics_sweatbands.py --python tools/render_aerobics_sweatbands_review.py
      -- --out projects/aerobics-sweatbands/review/stage3-bands.png [--heads HUM_F_NKD_Head_B,...] [--checker 64]

  then lay the sheet out with plain Python (Blender's has no PIL):
  python tools/render_aerobics_sweatbands_review.py --out projects/aerobics-sweatbands/review/stage3-bands.png

--checker <cells> reviews the UVs (stage 5): the bands get uvlib.checker_material, on one head (Head_B) from the
front, the side and the back (the headband's seam) and the three wrist views (the wristband's seam is on the palm
side). The saved workbench has the bands, so the create script needn't run first.

Workbench renders, studio light, flat colours; the heads come from
reference/game/workbench/build-aerobics-sweatbands/heads/ and are deleted again. The panels and their labels go to
reference/game/workbench/build-aerobics-sweatbands/panels/; the sheet carries no metadata.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = ROOT / (ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else "projects/aerobics-sweatbands/review/stage3-bands.png")
PANELS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/panels"
PANEL = 420
try:
    import bpy
    from mathutils import Vector
except ImportError:                                   # plain Python: lay out the sheet
    from PIL import Image, ImageDraw
    panels = json.loads((PANELS / "panels.json").read_text(encoding="utf-8"))
    cols = 3
    rows = (len(panels) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (PANEL + 8) + 8, rows * (PANEL + 34) + 8), (31, 31, 33))
    draw = ImageDraw.Draw(sheet)
    for k, (label, name) in enumerate(panels):
        x, y = 8 + (k % cols) * (PANEL + 8), 8 + (k // cols) * (PANEL + 34)
        draw.text((x + 4, y + 6), label, fill=(235, 235, 235))
        sheet.paste(Image.open(PANELS / name).convert("RGB"), (x, y + 26))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)
    print(f"OUT review sheet {OUT} {sheet.size}")
    sys.exit(0)
CHECKER = int(ARGS[ARGS.index("--checker") + 1]) if "--checker" in ARGS else 0
HEADS = (ARGS[ARGS.index("--heads") + 1].split(",") if "--heads" in ARGS else
         ["HUM_F_NKD_Head_B"] if CHECKER else
         ["HUM_F_NKD_Head_B", "HUM_F_NKD_Head_J", "ELF_F_NKD_Head_A", "TIF_F_NKD_Head_D"])
HEAD_DIR = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
SHOW = ("HUM_F_NKD_Body_A_Mesh", "AER_Headband", "AER_Wristband")
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "OBJECT"
scene.display.shading.show_cavity = True
scene.render.resolution_x = scene.render.resolution_y = PANEL
scene.render.film_transparent = False
scene.render.use_stamp = False
cam_data = bpy.data.cameras.new("review_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("review_cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
PINK, SKIN = (1.0, 0.45, 0.62, 1), (0.80, 0.72, 0.66, 1)
FACE = 1.0                                            # the face is toward +y in this workbench
tmp = PANELS
tmp.mkdir(parents=True, exist_ok=True)
if CHECKER:                                           # the bands in the checker, everything else plain skin
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvlib
    _checker = uvlib.checker_material("AER_ReviewChecker", CHECKER)
    _plain = bpy.data.materials.new("AER_ReviewSkin")
    _plain.diffuse_color = SKIN
    scene.display.shading.color_type = "TEXTURE"


def shoot(name, target, direction, scale):
    cam.location = target + direction.normalized() * 2.0
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    cam_data.ortho_scale = scale
    scene.render.filepath = str(tmp / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    return f"{name}.png"


def visible(names):
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = not any(o.name.startswith(n) for n in names)
            o.color = PINK if o.name.startswith("AER_") else SKIN
            if CHECKER:
                for slot in o.material_slots:
                    slot.material = _checker if o.name in ("AER_Headband", "AER_Wristband") else _plain


panels = []
head_target = Vector((0, 0.0, 1.745))
for head in HEADS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEAD_DIR / f"{head}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    keep = [f"{head}_{s}" for s in ("Mesh", "Ears_Mesh", "Eyes_Mesh")]
    visible(SHOW + tuple(keep))
    for o in new:
        if o.type == "MESH" and o.name not in keep:
            o.hide_render = True
    views = [("front", Vector((0, FACE, 0))), ("three-quarter", Vector((0.75, 0.7 * FACE, 0.1))),
             ("side", Vector((1, 0, 0)))]
    if CHECKER:
        views = [views[0], views[2], ("back", Vector((0, -FACE, 0))),
                 ("back three-quarter", Vector((0.75, -0.7 * FACE, 0.1)))]
    for label, d in views:
        panels.append((f"{head.replace('_F_NKD_Head_', ' ')} {label}", shoot(f"{head}-{label}", head_target, d, 0.29)))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
visible(SHOW)
wrist = Vector((0.535, 0.006, 1.22))
for label, d in (("wrist, back of hand", Vector((0, 0, 1))), ("wrist, palm side (seam)", Vector((0, 0, -1))),
                 ("wrist, thumb side", Vector((0, FACE, 0)))):
    panels.append((label, shoot("wrist-" + label.split(",")[1].strip().split(" ")[0], wrist, d, 0.20)))

(PANELS / "panels.json").write_text(json.dumps(panels, indent=1), encoding="utf-8")
print(f"OUT {len(panels)} panels in {PANELS}")
