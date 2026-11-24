"""Shape the thigh bows' tails as cloth hangs them, then ship them skinned (Dorothy 1.0.0.12).

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/fit_dorothy_colliders.py -- pad=3 limbs=legs out=reference/game/workbench/build-dorothy-leg-colliders.json
  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      [--python tools/create_dorothy_stocking_bows.py]
      --python tools/bake_dorothy_thigh_tails.py -- collider_json=reference/game/workbench/build-dorothy-leg-colliders.json
      [frames=150] [clear_mm=1.5] [body=HUM_F] [collide=capsules] [--save]

Why (2026-11-19): the thigh tails shipped as cloth in 1.0.0.8-1.0.0.11, and in game each one "sticks out then
drops down at nearly a 90 degree angle" (the user). 1.0.0.11, with no leg capsules of Dorothy's own, kept
the L, so the HUM_F body's leg capsules (10-13 cm on a 6-7 cm thigh) act on a mod's cloth and push any free
part near the thigh out to their surface (docs/validation.md). So the thigh tails ship skinned, moving with
their knot (tools/skin_dorothy_outfit.py), in the shape Blender's cloth hangs them standing: the user chose it
over the generator's shape ("go with the settled shape", review/thigh-skinned-shapes.png).

The tails' faces (DOR_Region 4) are split off as tools/preview_dorothy_cloth.py splits them, pinned where
DOR_ClothFree is 0 (the knot and the first 32 mm on the stocking, create_dorothy_stocking_bows.py) and dropped
for `frames` frames in the rest pose, the mesh's own frame, against Dorothy's fitted leg capsules (the cloth
keeps 2 mm off them; the preview's settings). The settled positions go back into DOR_StockingBows, matched on
rest position; UVs, weights and topology are kept. A free vertex closer than clear_mm [mine] to the stocking
is pushed out to it. Run tools/retarget_dorothy_tail_uvs.py afterwards, so the UV spacing follows the new
3D spacing. The cloth paint stays on the mesh for this bake; the export no longer makes these tails cloth.
body [default HUM_F]: the body in the open scene, whose sphere set is read from collider_json and whose glTF
gives the bone frames. Body Type 2 (2026-11-20): dorothy-fs.blend, body=HUM_FS, against capsules fitted to its
own legs; its tails start from Body Type 1's settled shape carried over (tools/refit_to_body.py).
The gnome (2026-11-21): dorothy-gno.blend, body=GNO_F, the same way; her drop moves the tails at most 11 mm.
The halfling (2026-11-22): dorothy-hfl.blend, body=HFL_F; the drop moves them at most 11.9 mm and stretches the
edges at the pin line up to 6.8% (0.44 mm), small enough to keep the UVs.
The dwarf (2026-11-23): dorothy-dwr.blend, body=DWR_F; the drop moves them at most 14.8 mm and stretches no
edge more than 0.77% (0.05 mm).
collide [default capsules]: what the tails fall against. "capsules" is the fitted leg set (1.0.0.12).
"stocking" is the stocking mesh itself in the rest pose, with the same 2 mm distance: a round capsule stands
proud of a thigh that is flatter than a circle, up to 20 mm on Body Type 1 and 24 mm on Body Type 2, where the
tails hang (stage E). collider_json is then not needed.
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(r"C:\src\Outfits")
sys.path.insert(0, str(ROOT / "tools"))
import cloth_colliders as cc  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a.split("=", 1) for a in ARGS if "=" in a and not a.startswith("--"))
SAVE = "--save" in ARGS
FRAMES = int(opts.get("frames", 150))
CLEAR = float(opts.get("clear_mm", 1.5)) / 1000
BODY_TYPE = opts.get("body", "HUM_F")
COLLIDE = opts.get("collide", "capsules")
assert COLLIDE in ("capsules", "stocking"), COLLIDE
SPHERES = (json.loads((ROOT / opts["collider_json"]).read_text(encoding="utf-8"))["bodies"][BODY_TYPE]["spheres"]
           if COLLIDE == "capsules" else [])
BONES = cc.gltf_bones(ROOT / f"reference/game/bodies/{BODY_TYPE}/{BODY_TYPE}_NKD_Body_A.gltf")
TAIL_REGION = 4
rig = bpy.data.objects["Armature"]
src = bpy.data.objects["DOR_StockingBows"]
stock = bpy.data.objects["DOR_Stockings"]
scene = bpy.context.scene

# the tails alone, as the preview splits them
part = src.copy()
part.data = src.data.copy()
part.name = part.data.name = "DOR_BakeTails"
scene.collection.objects.link(part)
bm = bmesh.new()
bm.from_mesh(part.data)
tag = bm.faces.layers.int["DOR_Region"]
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[tag] != TAIL_REGION], context="FACES")
bm.to_mesh(part.data)
bm.free()
free = np.empty(len(part.data.vertices), np.float32)
part.data.attributes["DOR_ClothFree"].data.foreach_get("value", free)
pin = part.vertex_groups.new(name="DOR_Pin")
for i, f in enumerate(free):
    pin.add([i], 1.0 - float(f), "REPLACE")
mod = part.modifiers.new("DOR_Cloth", "CLOTH")      # after the Armature modifier
mod.settings.vertex_group_mass = pin.name
mod.settings.quality = 12
mod.settings.air_damping = 2.0

# the leg capsules: each the convex hull of its two spheres, still in the rest pose
coll = bpy.data.collections.new("DOR_BakeColliders")
scene.collection.children.link(coll)
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=3, radius=1.0)
UNIT = [v.co.copy() for v in ico.verts]
ico.free()
for k, (s1, s2) in enumerate(cc.capsules(SPHERES)):
    bmc = bmesh.new()
    for s in (s1, s2):
        if s is not None:
            c = Vector(cc.to_blender(cc.centre(s, BONES)))
            for p in UNIT:
                bmc.verts.new(c + p * s["radius"])
    hull = bmesh.ops.convex_hull(bmc, input=bmc.verts[:])
    bmesh.ops.delete(bmc, geom=list({g for g in hull["geom_interior"] + hull["geom_unused"]
                                     if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    cm = bpy.data.meshes.new(f"DOR_BakeCollider_{k}")
    bmc.to_mesh(cm)
    bmc.free()
    ob = bpy.data.objects.new(cm.name, cm)
    coll.objects.link(ob)
    ob.modifiers.new("Collision", "COLLISION")
    ob.collision.thickness_outer = 0.001
    ob.collision.thickness_inner = 0.05
if COLLIDE == "stocking":       # the stocking as it stands in the rest pose (its own frame: no armature)
    sm = bpy.data.meshes.new("DOR_BakeCollider_Stocking")
    sm.from_pydata([stock.matrix_world @ v.co for v in stock.data.vertices], [],
                   [tuple(p.vertices) for p in stock.data.polygons])
    ob = bpy.data.objects.new(sm.name, sm)
    coll.objects.link(ob)
    ob.modifiers.new("Collision", "COLLISION")
    ob.collision.thickness_outer = 0.001
    ob.collision.thickness_inner = 0.005
cs = mod.collision_settings
cs.use_collision = True
cs.collection = coll
cs.distance_min = 0.002
cs.collision_quality = 4
cs.use_self_collision = False
mod.point_cache.frame_start, mod.point_cache.frame_end = 1, FRAMES

pp = rig.data.pose_position
frame_range = scene.frame_start, scene.frame_end, scene.frame_current
try:
    rig.data.pose_position = "REST"
    scene.frame_start, scene.frame_end = 1, FRAMES
    for f in range(1, FRAMES + 1):
        scene.frame_set(f)
    ev = part.evaluated_get(bpy.context.evaluated_depsgraph_get())
    settled = [part.matrix_world @ v.co for v in ev.data.vertices]
    rest = [part.matrix_world @ v.co for v in part.data.vertices]
finally:
    rig.data.pose_position = pp
    scene.frame_start, scene.frame_end = frame_range[:2]
    scene.frame_set(frame_range[2])
    bpy.data.objects.remove(part, do_unlink=True)
    for ob in list(coll.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(coll)

sv = [stock.matrix_world @ v.co for v in stock.data.vertices]
sbvh = BVHTree.FromPolygons(sv, [tuple(p.vertices) for p in stock.data.polygons])
key = {tuple(round(x, 6) for x in (src.matrix_world @ v.co)): v.index for v in src.data.vertices}
inv = src.matrix_world.inverted()
moved, pushed, offs = [], 0, []
for i, (r, s) in enumerate(zip(rest, settled)):
    j = key[tuple(round(x, 6) for x in r)]
    p = Vector(s)
    if free[i] > 0.5:
        q, n, _, _ = sbvh.find_nearest(p)
        if (p - q).dot(n) < CLEAR:
            p = q + n.normalized() * CLEAR
            pushed += 1
        q, n, _, d = sbvh.find_nearest(p)
        offs.append(d * (1 if (p - q).dot(n) >= 0 else -1) * 1000)
    moved.append((p - r).length * 1000)
    src.data.vertices[j].co = inv @ p
src.data.update()
offs = np.array(offs)
print(f"OUT DOR_StockingBows tails baked: {len(moved)} vertices, moved up to {max(moved):.1f} mm, {pushed} pushed "
      f"off the stocking; the hanging part stands off the stocking min {offs.min():.1f}, median {np.median(offs):.1f}, "
      f"95th percentile {np.percentile(offs, 95):.1f}, max {offs.max():.1f} mm")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
