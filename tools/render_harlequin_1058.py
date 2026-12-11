"""Harlequin Choker 1.0.0.58 review renders: the painted side hinges (tools/paint_harlequin_choker_hinges.py), before and
after. The Choker as built (art/mesh/HUM_F.glb LOD 0), with the maps from --tex (default the project's art/textures),
lit and shaded as tools/render_harlequin_1057.py does, on the workbench body at rest.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_1058.py -- --out=<dir> --tag=<before|after> [--tex=<dir>] [--samples=64]

Shots (flipped left to right as the workbench is mirror-handed): side (the user's angle, from her left), front, back,
q (three-quarter), hinge_left / hinge_right (straight onto the band's outer face at each hinge), game (the bust at
about the size the game shows her in the camp view, ~400 px a metre). Saves nothing in the .blend.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
TAG = OPT.get("tag", "after")
PROJECT = ROOT / "projects/harlequin-choker"
TEX = Path(OPT.get("tex", PROJECT / "art/textures")).resolve()
CACHE = ROOT / "reference/game/workbench/build-harlequin-1058"
CACHE.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = True
body.hide_render = False


def albedo():
    """The dyed base colour as built: BM / 255 (linear) x the default dye MSK names (Metal_Primary)."""
    key = hashlib.sha256((TEX / "BM.png").read_bytes() + (TEX / "MSK.png").read_bytes()).hexdigest()[:12]
    dst = CACHE / f"albedo-{key}.png"
    if not dst.exists():
        colours = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))["colors"]
        bm, msk = tl.load_png(TEX / "BM.png"), tl.load_png(TEX / "MSK.png")[..., :3]
        dyes = [d for d in colours if d in tl.CONES]
        cones = np.array([tl.CONES[d] for d in dyes], np.float32)
        which = np.argmin(((msk[..., None, :] - cones[None, None]) ** 2).sum(-1), -1)
        col = np.array([colours[d] for d in dyes], np.float32)[which]
        tl.write_png(dst, np.dstack([tl.srgb(np.clip(bm[..., :3] * col, 0, 1)), bm[..., 3:]]).astype(np.float32))
    return dst


def image(path, colour):
    im = bpy.data.images.load(str(path), check_existing=False)
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return im


def material():
    m = bpy.data.materials.new("choker-" + TAG)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bm = nt.nodes.new("ShaderNodeTexImage")
    bm.image = image(albedo(), True)
    nt.links.new(bm.outputs["Color"], bsdf.inputs["Base Color"])
    pm = nt.nodes.new("ShaderNodeTexImage")
    pm.image = image(TEX / "PM.png", False)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeTexImage")
    nm.image = image(TEX / "NM.png", False)
    sep2 = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(nm.outputs["Color"], sep2.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(sep2.outputs[1], inv.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineColor")                 # bg3-ag: x in A, y = 1 - G (DirectX green), z in B
    nt.links.new(nm.outputs["Alpha"], comb.inputs[0])
    nt.links.new(inv.outputs[0], comb.inputs[1])
    nt.links.new(sep2.outputs[2], comb.inputs[2])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(comb.outputs[0], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m


before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(PROJECT / "art/mesh/HUM_F.glb"))
new = [o for o in bpy.data.objects if o not in before]
C = [o for o in new if o.type == "MESH" and o.name.startswith("HUM_F_ARM") and "_LOD" not in o.name]
for o in new:
    if o not in C:
        bpy.data.objects.remove(o, do_unlink=True)
mat = material()
for o in C:
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
    for mod in list(o.modifiers):
        o.modifiers.remove(mod)
    o.data.materials.clear()
    o.data.materials.append(mat)

skin = bpy.data.materials.new("skin")
skin.use_nodes = True
_b = next(n for n in skin.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_b.inputs["Base Color"].default_value = (0.55, 0.47, 0.42, 1)
_b.inputs["Roughness"].default_value = 0.6
body.data.materials.clear()
body.data.materials.append(skin)

scene.render.engine = "CYCLES"
scene.cycles.samples = int(OPT.get("samples", 64))
scene.cycles.use_denoising = True
try:
    scene.cycles.device = "GPU"
except Exception:
    pass
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.35, 0.35, 0.37, 1)
bg.inputs[1].default_value = 0.7
for o in [o for o in scene.objects if o.type == "LIGHT"]:
    o.hide_render = True
sd = bpy.data.lights.new("R_Sun", "SUN")
sd.energy, sd.angle = 3.0, math.radians(6)
sun = bpy.data.objects.new("R_Sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("R_Cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("R_Cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
scene.use_nodes = True
ct = scene.node_tree
for n in list(ct.nodes):
    ct.nodes.remove(n)
rl, fl, comp = ct.nodes.new("CompositorNodeRLayers"), ct.nodes.new("CompositorNodeFlip"), ct.nodes.new("CompositorNodeComposite")
fl.axis = "X"
ct.links.new(rl.outputs["Image"], fl.inputs["Image"])
ct.links.new(fl.outputs["Image"], comp.inputs["Image"])


def shot(name, centre, direction, width, height, px=1000):
    d = Vector(direction).normalized()
    cam.location = Vector(centre) + d * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = max(width, height)
    scene.render.resolution_x = int(px * width / max(width, height))
    scene.render.resolution_y = int(px * height / max(width, height))
    side = Vector((d.y, -d.x, 0)).normalized() if abs(d.z) < .99 else Vector((1, 0, 0))
    s = (d * math.cos(math.radians(35)) + side * math.sin(math.radians(30)) + Vector((0, 0, .9))).normalized()
    sun.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{name}-{TAG}.png")
    bpy.ops.render.render(write_still=True)
    print("OUT", name, TAG, flush=True)


# workbench: +y front, +x her left; the hinges at x +-0.0606, y -0.0255 (glTF z +25.5 mm), the band's middle z 1.574
HY, HZ = -0.0255, 1.574
shot("side", (0, 0, 1.54), (1, .15, .05), .22, .18)                       # the user's angle (tools/render_harlequin_1057.py)
shot("front", (0, .01, 1.53), (0, 1, .05), .20, .15)
shot("back", (0, 0, 1.55), (0, -1, .1), .22, .16)
shot("q", (0, 0, 1.54), (.7, 1, .15), .22, .18)
shot("hinge_left", (.058, HY, HZ), (.96, 0, .27), .045, .035)
shot("hinge_right", (-.058, HY, HZ), (-.96, 0, .27), .045, .035)
shot("game", (0, 0, 1.36), (.7, 1, .15), .55, .55, 220)                  # ~400 px a metre
