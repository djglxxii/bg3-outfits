"""Harlequin 1.0.0.57 review renders: the items as built (art/mesh GLBs, LOD 0, with their art/textures maps and the
material.json dye defaults, BM read as linear as the game does), on the workbench body at rest.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_1057.py -- --out=<dir> [--shots=motley,choker,combo,outfit] [--samples=64]

Shots (each PNG flipped left to right, as the workbench is mirror-handed: her right on the picture's left in a front view):
- motley_front/back: the Motley alone; choker_front/side/back/close: the Choker alone; combo_front/close: the Choker and
  Glove; outfit_front/back/q: Motley, Heels and Stockings, Choker and Glove. Saves nothing in the .blend.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
CACHE = ROOT / "reference/game/workbench/build-harlequin-1057"
CACHE.mkdir(parents=True, exist_ok=True)
SHOTS = OPT.get("shots", "motley,choker,combo,outfit").split(",")
scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = True
body.hide_render = False


def albedo(project, prefix=""):
    """The dyed base colour as built: BM / 255 (linear) x the default dye of the channel MSK names."""
    dst = CACHE / f"{project}{('-' + prefix) if prefix else ''}_albedo.png"
    tex = ROOT / "projects" / project / "art/textures"
    if not dst.exists():
        colours = json.loads((ROOT / "projects" / project / "art/material.json").read_text(encoding="utf-8"))["colors"]
        bm = tl.load_png(tex / f"{prefix}BM.png")
        msk = tl.load_png(tex / f"{prefix}MSK.png")[..., :3]
        dyes = [d for d in colours if d in tl.CONES]
        cones = np.array([tl.CONES[d] for d in dyes], np.float32)
        which = np.argmin(((msk[..., None, :] - cones[None, None]) ** 2).sum(-1), -1)
        col = np.array([colours[d] for d in dyes], np.float32)[which]
        lin = np.clip(bm[..., :3] * col, 0, 1)
        out = np.dstack([tl.srgb(lin), bm[..., 3:]])
        tl.write_png(dst, out.astype(np.float32))
    return dst


def image(path, colour):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return im


def material(project, prefix=""):
    name = f"{project}{prefix}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    tex = ROOT / "projects" / project / "art/textures"
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bm = nt.nodes.new("ShaderNodeTexImage")
    bm.image = image(albedo(project, prefix), True)
    nt.links.new(bm.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bm.outputs["Alpha"], bsdf.inputs["Alpha"])
    pm = nt.nodes.new("ShaderNodeTexImage")
    pm.image = image(tex / f"{prefix}PM.png", False)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeTexImage")
    nm.image = image(tex / f"{prefix}NM.png", False)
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
    m.blend_method = "CLIP" if hasattr(m, "blend_method") else None
    return m


def load(project, layer=None):
    """The item's LOD 0 meshes, each on its material (a `layer` suffix on the second set of maps)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "projects" / project / "art/mesh/HUM_F.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    keep = [o for o in new if o.type == "MESH" and o.name.startswith("HUM_F_ARM") and "_LOD" not in o.name]
    for o in new:
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        for mod in list(o.modifiers):
            o.modifiers.remove(mod)
        o.data.materials.clear()
        o.data.materials.append(material(project, layer[1:] + "_" if layer and o.name.endswith(layer) else ""))
        o.hide_render = True
    return keep


ITEMS = {"motley": load("harlequin-motley"), "boots": load("harlequin-boots"), "choker": load("harlequin-choker"),
         "combo": load("harlequin-choker-glove", "_Choker")}

# body: clay, without what the boots hide when the boots are worn (feet, shins, knees)
skin = bpy.data.materials.new("skin")
skin.use_nodes = True
_b = next(n for n in skin.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_b.inputs["Base Color"].default_value = (0.55, 0.47, 0.42, 1)
_b.inputs["Roughness"].default_value = 0.6
body.data.materials.clear()
body.data.materials.append(skin)
legless = body.copy()
legless.data = body.data.copy()
scene.collection.objects.link(legless)
_code = ml.body_region_codes(body, 150)
_hid = {i for i, c in enumerate(_code) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
_bm = bmesh.new()
_bm.from_mesh(legless.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if all(v.index in _hid for v in f.verts)], context="FACES")
_bm.to_mesh(legless.data)
_bm.free()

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


def shot(name, objs, centre, direction, width, height, px=1000, legs=False):
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = True
    (legless if legs else body).hide_render = False
    for o in objs:
        o.hide_render = False
    d = Vector(direction).normalized()
    cam.location = Vector(centre) + d * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = max(width, height)
    scene.render.resolution_x = int(px * width / max(width, height))
    scene.render.resolution_y = int(px * height / max(width, height))
    side = Vector((d.y, -d.x, 0)).normalized() if abs(d.z) < .99 else Vector((1, 0, 0))
    s = (d * math.cos(math.radians(35)) + side * math.sin(math.radians(30)) + Vector((0, 0, .9))).normalized()
    sun.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("OUT", name)


M, B, C, G = ITEMS["motley"], ITEMS["boots"], ITEMS["choker"], ITEMS["combo"]
F, BK, SIDE, Q = (0, 1, 0), (0, -1, 0), (1, 0, 0), (.7, 1, .15)          # workbench: +y front, +x her left
if "motley" in SHOTS:
    shot("motley_front", M, (0, 0, 1.22), F, .62, .80)
    shot("motley_back", M, (0, 0, 1.22), BK, .62, .80)
    shot("motley_neck_front", M, (0, 0, 1.50), F, .30, .22)
if "choker" in SHOTS:
    shot("choker_front", C, (0, 0, 1.40), F, .50, .45)
    shot("choker_side", C, (0, 0, 1.54), (1, .15, .05), .22, .18)
    shot("choker_back", C, (0, 0, 1.55), (0, -1, .1), .22, .16)
    shot("choker_close", C, (0, .04, 1.54), (0, 1, .05), .14, .12)
if "combo" in SHOTS:
    shot("combo_front", G, (0, 0, 1.22), F, 1.30, .80)
    shot("combo_close", G, (0, .04, 1.54), (.3, 1, .05), .16, .14)
if "outfit" in SHOTS:
    shot("outfit_front", M + B + G, (0, 0, .88), F, 1.30, 1.80, 1400, legs=True)
    shot("outfit_back", M + B + G, (0, 0, .88), BK, 1.30, 1.80, 1400, legs=True)
    shot("outfit_q", M + B + G, (0, 0, .88), Q, 1.30, 1.80, 1400, legs=True)
