"""Clay review renders of the Tangerine Tide skirt (TT_Skirt) on HUM_F, worn and alone. Reads the workbench, never saves.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/render_tangerine_tide_skirt.py -- [out=projects/tangerine-tide-clothes/review/skirt16] [tee=1]

Then: python outfit.py strip-metadata <out>.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
out = Path(args.get("out", "projects/tangerine-tide-clothes/review/skirt16"))
out = out if out.is_absolute() else ROOT / out
out.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
DZ, SC = float(args.get("dz", 0.0)), float(args.get("sc", 1.0))   # Body Type 3: dz=0.07 sc=1.12
body = bpy.data.objects[args.get("body", "HUM_F") + "_NKD_Body_A_Mesh"]   # body=HUM_FS on the Body Type 3 workbench
skirt = bpy.data.objects["TT_Skirt"]
tee = bpy.data.objects.get("TT_Tee") if args.get("tee") == "1" else None
rings = [bpy.data.objects[n] for n in ("TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops") if n in bpy.data.objects]
shown = [o for o in (body, skirt, tee, *rings) if o]
for o in scene.objects:
    o.hide_render = o not in shown

scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "MATERIAL", True, False
sh.cavity_type = "BOTH"
sh.show_backface_culling = False
scene.display.render_aa = "8"
scene.world = scene.world or bpy.data.worlds.new("Studio")
scene.world.use_nodes = False
scene.world.color = (.89, .87, .84)
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 900, 1100


def clay(o, rgb):
    m = bpy.data.materials.new("clay_review")
    m.diffuse_color = (*rgb, 1)
    o.data.materials.clear()
    o.data.materials.append(m)


clay(skirt, (.81, .245, .063))
for o in rings:
    clay(o, (.75, .75, .76) if o.name in ("TT_Rings", "TT_Buckle") else (.25, .13, .06) if o.name == "TT_RingTabs" else (.42, .28, .15))
clay(body, (.80, .66, .58))
if tee:
    clay(tee, (.90, .89, .86))

cd = bpy.data.cameras.new("review")
cd.type = "ORTHO"
cam = bpy.data.objects.new("review", cd)
scene.collection.objects.link(cam)
scene.camera = cam
centre = Vector((0.0, 0.01, 1.01 if not tee else 1.22))


def shot(name, yaw, pitch=0.0, scale=0.55 if not tee else 0.85, at=centre):
    at, scale = at + Vector((0.0, 0.0, DZ)), scale * SC   # another body: dz= raises every target, sc= widens the frame
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)),
                math.sin(math.radians(pitch))))
    cam.location = at + d * 3.0
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = scale
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


# her front faces +y in Blender (the skirt scripts: y front)
views = dict(front=0, three_quarter=40, left=90, back=180, right=270)
for n, yaw in views.items():
    shot(f"worn-{n}", yaw)
shot("worn-below", 20, pitch=-55, scale=0.6)
body.hide_render = True
if tee:
    tee.hide_render = True
for n in ("front", "left", "back"):
    shot(f"alone-{n}", views[n])
shot("alone-below", 20, pitch=-55, scale=0.6)
if rings:
    body.hide_render = False
    # aimed at each side's rings where they sit on this body (Body Type 3's sit further back than Body Type 1's)
    ro = bpy.data.objects["TT_Rings"]
    rv = [ro.matrix_world @ v.co for v in ro.data.vertices]
    for n_, sgn in (("rings-left", 1), ("rings-right", -1)):
        side = [v for v in rv if v.x * sgn > 0]
        if not side:
            continue
        c = sum(side, Vector()) / len(side)
        shot(n_, math.degrees(math.atan2(c.x, c.y)), scale=0.32, at=c - Vector((0.0, 0.0, DZ)))
print("OUT rendered to", out)
