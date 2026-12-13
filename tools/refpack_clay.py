"""Clay render of the scene's pieces on the body in the pack's four views, set under the painted views
(reference-pack workflow, step 6). Run after a create script in the same Blender session; saves nothing.

  blender.cmd --background <workbench.blend> --python tools/create_<x>.py --python tools/refpack_clay.py --
      [create options] --clay-pack=projects/<slug>/reference/pack --clay-out=<sheet.png> --clay-pieces=MP_Cutoffs
      [--clay-z=78,124] [--clay-size=2048x2560 --clay-pxmm=1.3 --clay-mid=91.65] [--clay-suffix=-jacket]
      [--clay-mask=150,36,15]   (hide the body's faces in these region codes, as the item's masks do in game)
      [--clay-cull=1]   (backface culling: a lining copy with flipped normals shows only where the cloth turns out)

Top row: the painted views cropped to the height band. Second row: the same views in clay (body grey, pieces
blue-grey), same scale. Third row: four three-quarter clay views. Renders are flipped left to right, as the
workbench is mirror-handed.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
o = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--clay-") and "=" in a)
W, H = (int(v) for v in o.get("clay-size", "2048x2560").split("x"))
PXMM, MID = float(o.get("clay-pxmm", "1.3")), float(o.get("clay-mid", "91.65")) / 100
z0, z1 = (float(v) for v in o.get("clay-z", "78,124").split(","))
pack, out = ROOT / o["clay-pack"], ROOT / o["clay-out"]
names = o["clay-pieces"].split(",")
scene = bpy.context.scene
pieces = [ob for ob in scene.objects if ob.type == "MESH" and any(ob.name == n or ob.name.startswith(n + ".") for n in names)]
body = next(ob for ob in scene.objects if ob.type == "MESH" and ob.name.endswith("_NKD_Body_A_Mesh"))
sole = min((body.matrix_world @ v.co).z for v in body.data.vertices)
for ob in scene.objects:
    ob.hide_render = ob not in pieces and ob is not body
HO_CLAY = {"HO_JacketFur": (0.94, 0.94, 0.94, 1), "HO_JacketCollar": (0.86, 0.50, 0.62, 1), "HO_JacketMascot": (0.45, 0.33, 0.24, 1), "HO_BootCord": (0.86, 0.50, 0.62, 1), "HO_BootMascot": (0.45, 0.33, 0.24, 1), "HO_Eyelets": (0.62, 0.62, 0.64, 1), "HO_Cutoffs": (0.86, 0.85, 0.84, 1), "HO_Belt": (0.86, 0.50, 0.62, 1), "HO_Buckle": (0.62, 0.62, 0.64, 1),
           "HO_Loops": (0.80, 0.79, 0.78, 1), "HO_PocketBags": (0.86, 0.50, 0.62, 1), "HO_Fringe": (0.92, 0.92, 0.92, 1),
           "HO_RipThreads": (0.92, 0.92, 0.92, 1), "HO_CropTop": (0.86, 0.50, 0.62, 1), "HO_Garters": (0.86, 0.50, 0.62, 1),
           "HO_GarterMetal": (0.62, 0.62, 0.64, 1), "HO_Hearts": (0.90, 0.42, 0.58, 1), "HO_Mascot": (0.45, 0.33, 0.24, 1),
           "HO_BootUpper": (0.86, 0.50, 0.62, 1), "HO_BootSole": (0.90, 0.80, 0.82, 1), "HO_BootFur": (0.94, 0.94, 0.94, 1),
           "HO_PomPoms": (0.90, 0.56, 0.68, 1), "HO_Jacket": (0.90, 0.88, 0.88, 1), "HO_JacketDrape": (0.90, 0.88, 0.88, 1), "HO_JacketPink": (0.86, 0.50, 0.62, 1),
           "HO_Zip": (0.70, 0.70, 0.72, 1)}
CLAY = {"MP_BootUpper": (0.15, 0.15, 0.16, 1), "MP_BootSole": (0.09, 0.09, 0.09, 1), "MP_BootStraps": (0.22, 0.21, 0.21, 1),
        "MP_BootBuckles": (0.62, 0.58, 0.48, 1),
        "MP_ThighTapes": (0.86, 0.83, 0.76, 1), "MP_CrossWrap": (0.80, 0.77, 0.70, 1), "MP_ArmStrap": (0.13, 0.13, 0.14, 1),
        "MP_ArmBuckle": (0.62, 0.55, 0.36, 1), "MP_ArmWrapDark": (0.13, 0.13, 0.14, 1), "MP_ArmWrapLight": (0.86, 0.83, 0.76, 1),
        "MP_Bracelets": (0.16, 0.15, 0.15, 1), "MP_Bangles": (0.66, 0.56, 0.30, 1), "MP_Glove": (0.11, 0.11, 0.12, 1),
        "MP_CropTop": (0.22, 0.20, 0.34, 1), "MP_TopThreads": (0.42, 0.40, 0.56, 1), "MP_Emblems": (0.78, 0.70, 0.36, 1),
        "MP_Belt": (0.13, 0.13, 0.14, 1), "MP_Buckle": (0.62, 0.60, 0.52, 1), "MP_PocketBags": (0.86, 0.83, 0.76, 1),
        "MP_Fringe": (0.70, 0.76, 0.84, 1), "MP_RipThreads": (0.82, 0.84, 0.88, 1), "MP_Cutoffs": (0.30, 0.42, 0.62, 1)}
PP_CLAY = {"PP_WarmerDrop": (0.86, 0.46, 0.62, 1), "PP_Warmer": (0.86, 0.46, 0.62, 1), "PP_ShoeUpper": (0.88, 0.88, 0.90, 1),
           "PP_ShoeSole": (0.80, 0.80, 0.82, 1), "PP_ShoeLaces": (0.95, 0.95, 0.95, 1), "PP_ShoeEyelets": (0.55, 0.55, 0.58, 1)}
KN_RED, KN_WHITE = (0.62, 0.10, 0.10, 1), (0.93, 0.93, 0.93, 1)
KN_CLAY = {"KN_Top": KN_RED, "KN_Skirt": KN_RED, "KN_TopBands": KN_WHITE, "KN_TopBow": KN_WHITE, "KN_TopCords": KN_RED, "KN_SkirtPiping": KN_WHITE,
           "KN_SkirtTassels": KN_WHITE, "KN_Belt": KN_WHITE, "KN_Brief": KN_WHITE,
           "KN_Fan": (0.40, 0.22, 0.12, 1), "KN_FanCord": KN_WHITE, "KN_Headband": KN_RED, "KN_HeadbandTails": KN_RED,
           "KN_Legging": KN_RED, "KN_LegPiping": KN_WHITE, "KN_Sandals": KN_WHITE, "KN_FootSkin": (0.66, 0.66, 0.66, 1)}
TT_CLAY = {"BLK_Tee": (0.92, 0.92, 0.94, 1), "BLK_Skirt": (0.86, 0.42, 0.14, 1), "BLK_Ring": (0.62, 0.62, 0.66, 1),
           "BLK_Boot": (0.66, 0.42, 0.24, 1)}                  # Tangerine Tide block-out
if "clay-mask" in o:                                         # the regions the item hides in game
    import bmesh
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml
    codes = ml.body_region_codes(body)
    hide = [int(c) for c in o["clay-mask"].split(",")]
    gone = {i for i, c in enumerate(codes) if any(abs(c - h) <= 2 for h in hide)}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.index in gone for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()
mb = bpy.data.materials.new("clay_body")
mb.diffuse_color = (0.66, 0.66, 0.66, 1)
body.data.materials.clear()
body.data.materials.append(mb)
for ob in pieces:                                            # one flat colour per piece; other pieces a lighter denim
    m = bpy.data.materials.new("clay_" + ob.name)
    m.diffuse_color = {**CLAY, **HO_CLAY, **PP_CLAY, **KN_CLAY}.get(ob.name.split(".")[0], next(
        (c for k, c in TT_CLAY.items() if ob.name.startswith(k)), (0.36, 0.48, 0.68, 1)))
    ob.hide_viewport = False
    ob.data.materials.clear()
    ob.data.materials.append(m)
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows, sh.show_backface_culling = "STUDIO", "MATERIAL", True, False, False
sh.show_backface_culling = "clay-cull" in o                  # with a flipped inner copy (lining), see tools/import_md_drape.py
sh.cavity_type = "BOTH"
scene.display.render_aa = "16"
scene.render.film_transparent = False
world = scene.world or bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = False
world.color = (1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
cd = bpy.data.cameras.new("clay")
cd.type = "ORTHO"
cd.ortho_scale = max(W, H) / PXMM / 1000
cam = bpy.data.objects.new("clay", cd)
scene.collection.objects.link(cam)
scene.camera = cam
tmp = Path(bpy.app.tempdir) / "refpack_clay.png"
ya, yb = int(H / 2 - (z1 / 100 - MID) * 1000 * PXMM), int(H / 2 - (z0 / 100 - MID) * 1000 * PXMM)


def shot(d):
    cam.location = Vector((0, 0, sole + MID)) + d * 5
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(tmp))
    a = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(H, W, 4)[::-1, ::-1]


def painted(view):
    img = bpy.data.images.load(str(pack / f"{view}{o.get('clay-suffix', '')}.png"))
    a = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(H, W, 4)[::-1]


def gap(h):
    return np.ones((h, 12, 4), dtype=np.float32)


DIRS = {"front": Vector((0, 1, 0)), "left": Vector((1, 0, 0)), "back": Vector((0, -1, 0)), "right": Vector((-1, 0, 0))}
XC = {"front": (640, 1408), "back": (640, 1408), "left": (720, 1328), "right": (720, 1328)}
if "clay-full" in o:                                           # the whole width, for the arms
    XC = {"front": (0, 2048), "back": (0, 2048), "left": (680, 1368), "right": (680, 1368)}
if "clay-wide" in o:                                           # a wider crop, for the chest and shoulders
    XC = {"front": (560, 1488), "back": (560, 1488), "left": (680, 1368), "right": (680, 1368)}
row1, row2 = [], []
for v, d in DIRS.items():
    xa, xb = XC[v]
    row1 += [painted(v)[ya:yb, xa:xb], gap(yb - ya)]
    row2 += [shot(d)[ya:yb, xa:xb], gap(yb - ya)]
row1, row2 = np.concatenate(row1[:-1], 1), np.concatenate(row2[:-1], 1)
row3 = []
for deg in (35, 145, 215, 325):                              # three-quarter views: front-left, back-left, back-right, front-right
    r = math.radians(deg)
    row3 += [shot(Vector((math.sin(r), math.cos(r), 0)))[ya:yb, (0 if "clay-full" in o else 640):(2048 if "clay-full" in o else 1408)], gap(yb - ya)]
row3 = np.concatenate(row3[:-1], 1)
wmax = max(row1.shape[1], row3.shape[1])


def pad(r):
    return np.concatenate([r, np.ones((r.shape[0], wmax - r.shape[1], 4), dtype=np.float32)], 1)


bar = np.ones((12, wmax, 4), dtype=np.float32)
sheet = np.concatenate([pad(row1), bar, pad(row2), bar, pad(row3)], 0)
sheet[..., 3] = 1
res = bpy.data.images.new("clay_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
res.pixels.foreach_set(sheet[::-1].ravel())
res.filepath_raw = str(out)
res.file_format = "PNG"
res.save()
print("OUT clay", out)
