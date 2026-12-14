"""Clay renders of the Body Type 2 candidates on the HUM_M body (run in Blender).

  tools/bin/blender.cmd --background --python tools/render_kunoichi_bt2_candidates.py
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
CAND = ROOT / "reference/game/kunoichi-bt2/candidates"
OUT = CAND / "renders"; OUT.mkdir(exist_ok=True)
BODY = ROOT / "reference/game/bodies/HUM_M/HUM_M_NKD_Body_A.gltf"

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "ARMATURE": o.hide_render = True
    keep = []
    for o in new:
        if o.type == "MESH" and ("_LOD" in o.name or o.name.startswith("Icosphere")):
            bpy.data.objects.remove(o)
        elif o.type == "MESH":
            keep.append(o)
    return keep

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.7
    return m

def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

for glb in sorted(CAND.glob("*.glb")):
    clear()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 700, 900
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.45, 0.47, 1)
    body = imp(BODY); gar = imp(glb)
    mb, mg = mat("body", (0.35, 0.35, 0.37)), mat("gar", (0.85, 0.85, 0.83))
    for o in body: o.data.materials.clear(); o.data.materials.append(mb)
    for o in gar: o.data.materials.clear(); o.data.materials.append(mg)
    blo, bhi = bounds(body); H = (bhi - blo).z
    n = glb.stem
    lo_f, hi_f = (0.0, 0.2) if ("Footwear" in n) else ((0.0, 0.66) if ("Pants" in n and "Scarf" not in n) else ((0.44, 0.68) if "Scarf" in n else (0.36, 0.93)))
    zc = blo.z + H * (lo_f + hi_f) / 2
    c = Vector(((blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2, zc)); size = H * (hi_f - lo_f) * 1.15
    if "Footwear" in n: size = max(size, 0.45)
    for ang, tag in ((0, "front"), (180, "back"), (60, "side")):
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
        cam.data.type = "ORTHO"; cam.data.ortho_scale = size * 1.0
        a = math.radians(ang); d = 5
        cam.location = c + Vector((math.sin(a) * d, -math.cos(a) * d, 0)) * -1
        cam.rotation_euler = (math.radians(90), 0, math.radians(180 + ang)) if True else 0
        sc.camera = cam
        for L in [l for l in bpy.data.objects if l.type == "LIGHT"]: bpy.data.objects.remove(L)
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
        sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(180 + ang + 30))
        sc.render.filepath = str(OUT / f"{glb.stem}_{tag}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)
    print("RENDERED", glb.stem)
