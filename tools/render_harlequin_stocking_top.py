"""Harlequin Body Type 1 (1.0.0.56 diagnosis): the stockings' tops in the user's character-sheet view, from the BUILT
files: the GR2s converted back to glTF by Divine (LOD0) and the DDS maps decoded by texconv, on the workbench body and
rig, posed by the game's own idle (HUM_F's or the elf's, as a drow plays it) with the game's normals (skinlib.GameNormals).

  blender.exe --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/render_harlequin_stocking_top.py -- --boots=<boots.glb> --boots-maps=<dir with HUM_F_BM/NM/PM.png>
      [--motley=<motley.glb> --motley-maps=<dir>] --out=<dir> [--poses=rest,idle,elf_idle] [--layers=full,mesh,nm,noband]
      [--views=sheet,sheet_close,raking] [--samples=64] [--tag=1055]

Layers: full (BM, NM, PM as built), mesh (flat colour, roughness 0.5, no normal map: the geometry and its normals
alone), nm (flat colour with the built normal map), noband (full, the gold band's faces and the Motley taken away).
Views: sheet (front, 0.45 px/mm, the character sheet's size), sheet_close (front, 2 px/mm), raking (front, the sun
70 degrees up, grazing down the thigh). The key light is a sun from the upper front, 20 degrees to her right and 40 up
[mine, after the user's screenshot], on a near-black world as the character sheet's. Saves nothing in the .blend.
Each PNG is flipped left to right, as the workbench is mirror-handed (her right leg on the picture's left).
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OUT = Path(OPT["out"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
TAG = OPT.get("tag", "")
scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = True
    for m in getattr(o, "modifiers", []):
        if m.type != "ARMATURE":
            m.show_render = False

# the body without what the boots hide (feet, shins, knees)
import bmesh  # noqa: E402
_code = ml.body_region_codes(body, 150)
_hid = {i for i, c in enumerate(_code) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
_bm = bmesh.new()
_bm.from_mesh(body.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if all(v.index in _hid for v in f.verts)], context="FACES")
_bm.to_mesh(body.data)
_bm.free()
body.hide_render = False


def image(path, colour):
    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Non-Color" if not colour else "sRGB"
    return im


def material(name, maps, layer, tint_attr=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tint = nt.nodes.new("ShaderNodeAttribute")
    tint.attribute_name = "tint"
    if layer in ("full", "noband"):
        bm = nt.nodes.new("ShaderNodeTexImage")
        bm.image = image(Path(maps) / "HUM_F_BM.png", False)          # BM reaches the game as linear (handbook 2026-11-29)
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        nt.links.new(bm.outputs["Color"], mul.inputs[6])
        nt.links.new(tint.outputs["Color"], mul.inputs[7])
        nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
        pm = nt.nodes.new("ShaderNodeTexImage")
        pm.image = image(Path(maps) / "HUM_F_PM.png", False)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(pm.outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
        nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.5
        nt.links.new(tint.outputs["Color"], bsdf.inputs["Base Color"])
    if layer in ("full", "noband", "nm"):
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = image(Path(maps) / "HUM_F_NM.png", False)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(nm.outputs["Color"], sep.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(sep.outputs[1], inv.inputs[1])
        comb = nt.nodes.new("ShaderNodeCombineColor")                 # bg3-ag: x in A, y = 1 - G (DirectX green), z in B
        nt.links.new(nm.outputs["Alpha"], comb.inputs[0])
        nt.links.new(inv.outputs[0], comb.inputs[1])
        nt.links.new(sep.outputs[2], comb.inputs[2])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(comb.outputs[0], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def load(path, kind):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    keep = None
    for o in new:
        if o.type == "MESH" and not o.name.endswith(("_LOD1", "_LOD2", "_LOD3")) and o.name.startswith("HUM_F_ARM"):
            keep = o
    for o in new:
        if o is not keep:
            bpy.data.objects.remove(o, do_unlink=True)
    keep.parent = None
    keep.matrix_world = keep.matrix_world.copy()
    for m in list(keep.modifiers):
        keep.modifiers.remove(m)
    mod = keep.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    keep.name = f"DIAG_{kind}"
    # a tint per region, from the rest positions [mine]: gold band (z over 0.8075 on the stocking) and boots (under
    # z 0.26), the purple stocking on her right (x < 0), the black on her left; the Motley a mid grey
    P = np.array([tuple(keep.matrix_world @ v.co) for v in keep.data.vertices])
    col = np.zeros((len(P), 4), np.float32)
    col[:, 3] = 1
    if kind == "boots":
        col[:, :3] = np.where((P[:, 0] < 0)[:, None], (0.32, 0.10, 0.62), (0.16, 0.16, 0.17))
        col[(P[:, 2] > 0.8075) | (P[:, 2] < 0.26), :3] = (0.95, 0.66, 0.20)
    else:
        col[:, :3] = (0.45, 0.30, 0.60)
    a = keep.data.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", col.ravel())
    return keep, P


boots, BP = load(OPT["boots"], "boots")
objs = [boots]
motley = None
if "motley" in OPT:
    motley, _ = load(OPT["motley"], "motley")
    objs.append(motley)
# noband: a copy of the boots without the band's faces (all corners above z 0.8075 on the stocking's thigh)
bpy.ops.object.select_all(action="DESELECT")
noband = boots.copy()
noband.data = boots.data.copy()
scene.collection.objects.link(noband)
noband.name = "DIAG_boots_noband"
_bm = bmesh.new()
_bm.from_mesh(noband.data)
_bm.verts.ensure_lookup_table()
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if all(noband.matrix_world @ v.co for v in f.verts) and
                            all((noband.matrix_world @ v.co).z > 0.8075 for v in f.verts)], context="FACES")
_bm.to_mesh(noband.data)
_bm.free()

LAYERS = OPT.get("layers", "full,mesh,nm,noband").split(",")
MATS = {}
for layer in LAYERS:
    MATS[layer] = {"boots": material(f"boots_{layer}", OPT["boots-maps"], layer)}
    if motley is not None:
        MATS[layer]["motley"] = material(f"motley_{layer}", OPT.get("motley-maps", OPT["boots-maps"]), layer)


def set_mat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)


# skin
sk_m = bpy.data.materials.new("skin")
sk_m.use_nodes = True
_b = next(n for n in sk_m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_b.inputs["Base Color"].default_value = (0.30, 0.27, 0.33, 1)                 # a drow's grey-violet [mine]
_b.inputs["Roughness"].default_value = 0.6
set_mat(body, sk_m)

scene.render.engine = "CYCLES"
scene.cycles.samples = int(OPT.get("samples", 64))
scene.cycles.use_denoising = False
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
bg.inputs[0].default_value = (0.02, 0.02, 0.025, 1)
bg.inputs[1].default_value = 0.6
for o in [o for o in scene.objects if o.type == "LIGHT"]:
    o.hide_render = True
sd = bpy.data.lights.new("DIAG_Sun", "SUN")
sd.energy, sd.angle = 3.5, math.radians(4)
sun = bpy.data.objects.new("DIAG_Sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("DIAG_Cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("DIAG_Cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.use_compositing = True
scene.use_nodes = True
ct = scene.node_tree
for n in list(ct.nodes):
    ct.nodes.remove(n)
rl, fl, comp = ct.nodes.new("CompositorNodeRLayers"), ct.nodes.new("CompositorNodeFlip"), ct.nodes.new("CompositorNodeComposite")
fl.axis = "X"
ct.links.new(rl.outputs["Image"], fl.inputs["Image"])
ct.links.new(fl.outputs["Image"], comp.inputs["Image"])

# name: centre (x, y, z), width m, height m, px a mm, sun (side deg from the camera, up deg)
VIEWS = {"sheet": ((0, 0, 0.78), 0.50, 0.50, 0.45, (20, 40)),
         "sheet_close": ((0, 0, 0.79), 0.40, 0.22, 2.0, (20, 40)),
         "raking": ((0, 0, 0.79), 0.40, 0.22, 2.0, (10, 70))}
POSES = OPT.get("poses", "rest,idle,elf_idle").split(",")
skel = anim_poses.Skeleton("HUM_F")
ANIM = {"idle": ROOT / "reference/game/anims/HUM_F_Rig_DFLT_IDLE_Still_Peace_01.dae",
        "elf_idle": ROOT / "reference/game/anims/ELF_F_Rig_DFLT_IDLE_Still_Peace_01.dae"}
shading = sl.GameNormals(rig)
rig.data.pose_position = "POSE"
for pose in POSES:
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    if pose != "rest":
        an = anim_poses.Animation(ANIM[pose])
        anim_poses.apply(rig, anim_poses.world_deltas(skel, an, 0.0))
    bpy.context.view_layer.update()
    # where the hips went: follow the stocking's top
    e = boots.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    PP = np.array([tuple(boots.matrix_world @ v.co) for v in me.vertices])
    e.to_mesh_clear()
    near = np.abs(BP[:, 2] - 0.79) < 0.03
    shift = Vector((PP[near] - BP[near]).mean(0))
    for layer in LAYERS:
        for o, k in ((boots, "boots"), (noband, "boots"), (motley, "motley")):
            if o is not None:
                set_mat(o, MATS[layer][k])
        shown = [noband] if layer == "noband" else [boots] + ([motley] if motley else [])
        for o in (boots, noband, motley):
            if o is not None:
                o.hide_render = o not in shown
        for vname in OPT.get("views", "sheet,sheet_close,raking").split(","):
            c, w, h, pxmm, (side, up) = VIEWS[vname]
            cen = Vector(c) + shift
            cam.location = cen + Vector((0, 3.0, 0))                    # her front faces +y
            cam.rotation_euler = Vector((0, -1, 0)).to_track_quat("-Z", "Y").to_euler()
            cd.ortho_scale = max(w, h)
            cd.clip_start, cd.clip_end = 0.5, 6.0
            scene.render.resolution_x = int(round(w * 1000 * pxmm))
            scene.render.resolution_y = int(round(h * 1000 * pxmm))
            s, u = math.radians(side), math.radians(up)
            d = Vector((math.sin(-s) * math.cos(u), math.cos(s) * math.cos(u), math.sin(u)))   # toward the light, from her right
            sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = str(OUT / f"{TAG}{'_' if TAG else ''}{pose}_{layer}_{vname}.png")
            with shading.shown([o for o in shown] + [body]):
                bpy.ops.render.render(write_still=True)
            print("OUT", scene.render.filepath)
