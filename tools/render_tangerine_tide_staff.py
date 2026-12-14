"""Review renders of the Tangerine Tide bo staff: the GLTF the builder converts, with its BM/NM/PM, in Blender.

  tools/bin/blender.cmd --background --python tools/render_tangerine_tide_staff.py -- out=<dir> [clay=1]

Views: the whole staff (front, and turned 90 degrees), the grip close up, an end close up, and a raking-light
close-up of the grip. The NM is bg3-ag (X in alpha, Y in green, DirectX): decoded to an RGB normal for Cycles.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
OUT = Path(opts.get("out", str(ROOT / "projects/tangerine-tide-staff/review/renders")))
CLAY = opts.get("clay") == "1"
OUT.mkdir(parents=True, exist_ok=True)
TEX = ROOT / "projects/tangerine-tide-staff/art/textures"

bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "projects/tangerine-tide-staff/art/mesh/WPN.gltf"))
staff = next(o for o in bpy.context.scene.objects if o.type == "MESH")
for o in bpy.context.scene.objects:
    if o.type == "ARMATURE":
        o.hide_render = True

mat = bpy.data.materials.new("staff")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
if CLAY:
    bsdf.inputs["Base Color"].default_value = (0.6, 0.6, 0.6, 1)
    bsdf.inputs["Roughness"].default_value = 0.5
else:
    def img(name, colour):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(TEX / name))
        t.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        return t
    bm, nm, pm = img("BM.png", True), img("NM.png", False), img("PM.png", False)
    nt.links.new(bm.outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    # bg3-ag: x = 2A - 1, y = -(2G - 1) (DirectX green), z = B
    sn = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(nm.outputs["Color"], sn.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 2; mx.inputs[2].default_value = -1
    nt.links.new(nm.outputs["Alpha"], mx.inputs[0])
    my = nt.nodes.new("ShaderNodeMath"); my.operation = "MULTIPLY_ADD"; my.inputs[1].default_value = -2; my.inputs[2].default_value = 1
    nt.links.new(sn.outputs["Green"], my.inputs[0])
    # to Blender's OpenGL tangent space: y up = -(DirectX y) -> our y is already flipped back to "up"
    rx = nt.nodes.new("ShaderNodeMath"); rx.operation = "MULTIPLY_ADD"; rx.inputs[1].default_value = 0.5; rx.inputs[2].default_value = 0.5
    ry = nt.nodes.new("ShaderNodeMath"); ry.operation = "MULTIPLY_ADD"; ry.inputs[1].default_value = 0.5; ry.inputs[2].default_value = 0.5
    nt.links.new(mx.outputs[0], rx.inputs[0]); nt.links.new(my.outputs[0], ry.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    nt.links.new(rx.outputs[0], comb.inputs["Red"]); nt.links.new(ry.outputs[0], comb.inputs["Green"])
    nt.links.new(sn.outputs["Blue"], comb.inputs["Blue"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(comb.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
staff.data.materials.clear()
staff.data.materials.append(mat)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
try:
    scene.cycles.device = "GPU"
except Exception:
    pass
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.82, 0.82, 0.84, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
scene.collection.objects.link(sun)

# world positions of the staff (glTF import turns the game's z-up model into Blender's frame)
vs = [staff.matrix_world @ v.co for v in staff.data.vertices]
lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
ext = hi - lo
axis = max(range(3), key=lambda i: ext[i])
centre = (lo + hi) / 2


def along(t):
    """The point at fraction t along the staff's length, from its low end."""
    p = centre.copy(); p[axis] = lo[axis] + t * ext[axis]
    return p


cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"


def shot(name, target, scale, side=(0, -1, 0), rx=None):
    d = Vector(side).normalized()
    cam.location = target + d * 3
    look = (target - cam.location)
    cam.rotation_euler = look.to_track_quat("-Z", "Y" if axis != 1 else "Z").to_euler()
    if rx is not None:
        cam.rotation_euler.rotate_axis("Z", rx)
    cam.data.ortho_scale = scale
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)


up = [0, 0, 0]; up[axis] = 1
side_a = (1, 0, 0) if axis != 0 else (0, 1, 0)
side_b = (0, 1, 0) if axis == 2 else (0, 0, 1)
grip_mid = along((0.411 - 0.0) / 1.904 if True else 0.5)      # the hand's attachment, z -0.411 of 1.904 from the bottom
grip_mid = along((-0.411 - (-1.363)) / 1.904)
shot("whole-a", centre, ext[axis] * 1.06, side_a, rx=math.pi / 2 if axis == 2 else None)
shot("whole-b", centre, ext[axis] * 1.06, side_b, rx=math.pi / 2 if axis == 2 else None)
shot("grip", grip_mid, 0.48, side_a, rx=math.pi / 2 if axis == 2 else None)
shot("end-top", along(0.975), 0.16, side_a, rx=math.pi / 2 if axis == 2 else None)
shot("end-bottom", along(0.025), 0.16, side_b, rx=math.pi / 2 if axis == 2 else None)
sun.rotation_euler = (math.radians(84), 0, math.radians(90))   # raking light along the grip
shot("grip-raking", grip_mid, 0.20, side_a, rx=math.pi / 2 if axis == 2 else None)
print("OUT rendered", OUT)

# ---- icon reference: the staff alone on a diagonal, transparent, square (an image model's reference, not the icon)
if opts.get("icon") == "1":
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    sun.rotation_euler = (math.radians(45), math.radians(-20), math.radians(-35))    # upper-left key
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
    rim.data.energy = 1.2; rim.data.color = (0.8, 0.88, 1.0)
    rim.rotation_euler = (math.radians(-60), 0, math.radians(150))
    scene.collection.objects.link(rim)
    # turn the staff about the view axis so it runs corner to corner (lower left to upper right)
    view = Vector(side_a)
    staff.rotation_mode = "QUATERNION"
    long_axis = Vector(up)
    target = Vector((1, 0, 1)).normalized() if axis != 2 else None
    import mathutils
    rot = mathutils.Matrix.Rotation(math.radians(45), 4, view)
    staff.matrix_world = rot @ staff.matrix_world
    bpy.context.view_layer.update()
    vs = [staff.matrix_world @ v.co for v in staff.data.vertices]
    c = sum(vs, Vector()) / len(vs)
    span = max((v - c).length for v in vs) * 2
    shot("icon-reference", c, span * 0.74, side_a)
