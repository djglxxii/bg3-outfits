"""Shape the thigh bows' tails as cloth hangs them, then ship them skinned (Dorothy 1.0.0.12).

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/fit_dorothy_colliders.py -- pad=3 limbs=legs out=reference/game/workbench/build-dorothy-leg-colliders.json
  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      [--python tools/create_dorothy_stocking_bows.py]
      --python tools/bake_dorothy_thigh_tails.py -- collider_json=reference/game/workbench/build-dorothy-leg-colliders.json
      [frames=150] [clear_mm=1.5] [body=HUM_F] [collide=capsules] [tails=thigh] [anim_idle=<DAE>[@s]]
      [start_from=<blend>] [bending=0.5] [--save]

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
gives the bone frames. Body Type 3 (2026-11-20): dorothy-fs.blend, body=HUM_FS, against capsules fitted to its
own legs; its tails start from Body Type 1's settled shape carried over (tools/refit_to_body.py).
The gnome (2026-11-21): dorothy-gno.blend, body=GNO_F, the same way; her drop moves the tails at most 11 mm.
The halfling (2026-11-22): dorothy-hfl.blend, body=HFL_F; the drop moves them at most 11.9 mm and stretches the
edges at the pin line up to 6.8% (0.44 mm), small enough to keep the UVs.
The dwarf (2026-11-23): dorothy-dwr.blend, body=DWR_F; the drop moves them at most 14.8 mm and stretches no
edge more than 0.77% (0.05 mm).
collide [default capsules]: what the tails fall against. "capsules" is the fitted leg set (1.0.0.12).
"stocking" is the stocking mesh itself in the rest pose, with the same 2 mm distance: a round capsule stands
proud of a thigh that is flatter than a circle, up to 20 mm on Body Type 1 and 24 mm on Body Type 3, where the
tails hang (stage E). collider_json is then not needed.
tails [default thigh] (half-orc plan, stage E, 2026-11-23): "shoulder" bakes the shoulder bows' tails
(DOR_VestBows region 4) instead, against the arm capsules in collider_json (tools/fit_dorothy_colliders.py
limbs=arms), with self-collision (1 mm: without it her two right tails settled through each other, 5 crossing
pairs, which cloth moves on from and a skinned shape keeps), and pushes a free vertex off the vest or the arm
skin, whichever is nearer. Why: the half-orc's vanilla set (HRC_F_NKD_Body_ClothCollider) is the first with arm
spheres, 117 mm at each shoulder linked into one capsule across the back, with a 265 mm chest sphere. 138 of the
140 free shoulder tail vertices start inside it, and in the preview it throws a tail out and crumples it (off the
skin median 27.1 mm, against 6.9 with her fitted arms alone), as the leg capsules did the thigh tails. So on her
the shoulder tails ship skinned. Re-skin after a bake (tools/skin_dorothy_outfit.py --body=HRC_F --save): each
shoulder tail vertex takes the vest's or the arm's weights by which is nearer, so its weights follow its new place;
repeat bake and re-skin until the re-skin moves the idle shape about 1 mm (three rounds).
  blender.cmd --background reference/game/workbench/dorothy-hrc.blend --python-exit-code 1
      --python tools/bake_dorothy_thigh_tails.py -- tails=shoulder body=HRC_F bending=20
      collider_json=reference/game/workbench/build-dorothy-hrc-arms-colliders.json
      anim_idle=reference/game/anims/HRC_F_Rig_DFLT_IDLE_Still_Peace_01.dae start_from=<round 1's file> --save
The trials (half-orc plan §16): settled in her idle, the tails hang there as cloth does, but the skin over the top
of the shoulder stretches and compresses as the arm moves, and a hanging shape follows it into folds at the tail
ends away from the idle (rest, arms forward). The carried shape, which lies along the skin, follows it smoothly,
so it is the default and the bake the alternative (reference/game/workbench/dorothy-hrc-shouldertails-baked.blend).
anim_idle [default off]: settle in a pose from a game animation (tools/anim_poses.py) at the given time (default
0 s), not the rest pose, then carry each vertex back to rest through its own skin (the inverse of its blended
bone matrices; the pinned vertices come back within a printed tolerance, a check on the inverse). Settled in the
rest pose, where her upper arm is 34 degrees below level, the shoulder tails hang straight down, and the skin
turns them with the arm as it lowers to her idle, splaying them into a wide V. The cloth starts in the rest pose
and the rig moves into the idle over the first 30 frames [mine], eased, then holds it; the capsules follow their
bones. Blender's cloth takes its spring lengths from its first frame, and the skin over the top of her shoulder
stretches about 20% from the rest pose to her idle (her carried tails: free edges up to 22.6%, p95 19.5%), so a
cloth started in the idle keeps that stretch. Started at rest, the free part keeps its own length (p95 2.1% in
her idle), as the game's cloth does, and the pinned root stretches with the skin, as cloth pins do in game. A rest
shape key does not do this: Blender deforms the key by the Armature modifier too.
start_from [default the open file]: the workbench whose tails the cloth starts from (same topology). Later rounds
start from round 1's starting file, so the lengths stay the tails' own and only the weights differ.
bending [default Blender's 0.5]: the cloth's bending stiffness. A satin ribbon is stiffer than Blender's default
cloth; at 20 the tail ends fold least and the rounds converge a little sooner (after round 3 the re-skin moves
the idle shape 0.94 mm, 1.04 at 5) [mine, from the trials at 0.5, 5 and 20].
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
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
TAILS = opts.get("tails", "thigh")
assert TAILS in ("thigh", "shoulder"), TAILS
assert COLLIDE in ("capsules", "stocking") and not (TAILS == "shoulder" and COLLIDE == "stocking"), COLLIDE
assert not (COLLIDE == "stocking" and "anim_idle" in opts), "the stocking collider stands in the rest pose"
POSE = None
if "anim_idle" in opts:     # {bone: world delta} from a game animation, posed by anim_poses.apply
    import anim_poses  # noqa: E402
    _dae, _, _t = opts["anim_idle"].partition("@")
    POSE = anim_poses.world_deltas(anim_poses.Skeleton(BODY_TYPE), anim_poses.Animation(ROOT / _dae), float(_t or 0))
SPHERES = (json.loads((ROOT / opts["collider_json"]).read_text(encoding="utf-8"))["bodies"][BODY_TYPE]["spheres"]
           if COLLIDE == "capsules" else [])
BONES = cc.gltf_bones(ROOT / f"reference/game/bodies/{BODY_TYPE}/{BODY_TYPE}_NKD_Body_A.gltf")
TAIL_REGION = 4
rig = bpy.data.objects["Armature"]
src = bpy.data.objects["DOR_StockingBows" if TAILS == "thigh" else "DOR_VestBows"]
stock = bpy.data.objects["DOR_Stockings"]
# what a free tail vertex is pushed off: the stocking, or for the shoulder tails the vest and the body's skin
SURFACES = [stock] if TAILS == "thigh" else [bpy.data.objects["DOR_Vest"],
                                             bpy.data.objects[f"{BODY_TYPE}_NKD_Body_A_Mesh"]]
scene = bpy.context.scene

# the tails alone, as the preview splits them
def tails_only(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    tag = bm.faces.layers.int["DOR_Region"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[tag] != TAIL_REGION], context="FACES")
    return bm


part = src.copy()
part.data = src.data.copy()
part.name = part.data.name = "DOR_BakeTails"
scene.collection.objects.link(part)
bm = tails_only(part.data)
bm.to_mesh(part.data)
bm.free()
rest = [part.matrix_world @ v.co for v in part.data.vertices]      # where each tail vertex is now (src)
if "start_from" in opts:        # the same split of another workbench's tails: the same vertex order
    with bpy.data.libraries.load(str(ROOT / opts["start_from"]), link=False) as (_, into):
        into.meshes = [src.data.name]
    rbm = tails_only(into.meshes[0])
    rbm.verts.ensure_lookup_table()
    assert len(rbm.verts) == len(part.data.vertices), "start_from: another topology"
    for v, r in zip(part.data.vertices, rbm.verts):
        v.co = r.co
    rbm.free()
    bpy.data.meshes.remove(into.meshes[0])
start = [part.matrix_world @ v.co for v in part.data.vertices]
free = np.empty(len(part.data.vertices), np.float32)
part.data.attributes["DOR_ClothFree"].data.foreach_get("value", free)
pin = part.vertex_groups.new(name="DOR_Pin")
for i, f in enumerate(free):
    pin.add([i], 1.0 - float(f), "REPLACE")
mod = part.modifiers.new("DOR_Cloth", "CLOTH")      # after the Armature modifier
mod.settings.vertex_group_mass = pin.name
mod.settings.quality = 12
mod.settings.air_damping = 2.0
if "bending" in opts:       # Blender's default 0.5 (docstring)
    mod.settings.bending_stiffness = float(opts["bending"])

# the capsules: each the convex hull of its two spheres in the rest pose; posed, skinned to the spheres' bones
coll = bpy.data.collections.new("DOR_BakeColliders")
scene.collection.children.link(coll)
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=3, radius=1.0)
UNIT = [v.co.copy() for v in ico.verts]
ico.free()
for k, (s1, s2) in enumerate(cc.capsules(SPHERES)):
    parts = [s for s in (s1, s2) if s is not None]
    bmc = bmesh.new()
    owner = bmc.verts.layers.int.new("owner")
    for j, s in enumerate(parts):
        c = Vector(cc.to_blender(cc.centre(s, BONES)))
        for p in UNIT:
            bmc.verts.new(c + p * s["radius"])[owner] = j
    hull = bmesh.ops.convex_hull(bmc, input=bmc.verts[:])
    bmesh.ops.delete(bmc, geom=list({g for g in hull["geom_interior"] + hull["geom_unused"]
                                     if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    cm = bpy.data.meshes.new(f"DOR_BakeCollider_{k}")
    bmc.to_mesh(cm)
    bmc.free()
    ob = bpy.data.objects.new(cm.name, cm)
    coll.objects.link(ob)
    if POSE is not None:
        own = np.empty(len(cm.vertices), np.int32)
        cm.attributes["owner"].data.foreach_get("value", own)
        for j, s in enumerate(parts):
            ob.vertex_groups.new(name=s["bone"]).add([int(x) for x in np.flatnonzero(own == j)], 1.0, "REPLACE")
        ob.modifiers.new("Armature", "ARMATURE").object = rig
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
cs.use_self_collision = TAILS == "shoulder"      # the thigh tails shipped without it (1.0.0.12 on)
if cs.use_self_collision:
    cs.self_distance_min = 0.001
mod.point_cache.frame_start, mod.point_cache.frame_end = 1, FRAMES

RAMP = 30
assert POSE is None or FRAMES > RAMP + 60, "frames: the cloth needs time to settle in the idle"
pp = rig.data.pose_position
saved = {pb.name: (pb.rotation_mode, pb.matrix_basis.copy()) for pb in rig.pose.bones}
frame_range = scene.frame_start, scene.frame_end, scene.frame_current
try:
    if POSE is None:
        rig.data.pose_position = "REST"
    else:                   # rest at frame 1, the idle from RAMP on
        rig.data.pose_position = "POSE"
        rig.animation_data_create()
        for f, posed in ((1, False), (RAMP, True)):
            for pb in rig.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = (1, 0, 0, 0)
                pb.location, pb.scale = (0, 0, 0), (1, 1, 1)
            if posed:
                anim_poses.apply(rig, POSE)
            for pb in rig.pose.bones:
                for path in ("rotation_quaternion", "location", "scale"):
                    pb.keyframe_insert(path, frame=f)
    scene.frame_start, scene.frame_end = 1, FRAMES
    for f in range(1, FRAMES + 1):
        scene.frame_set(f)
    ev = part.evaluated_get(bpy.context.evaluated_depsgraph_get())
    settled = [part.matrix_world @ v.co for v in ev.data.vertices]
    if POSE is not None:    # back to rest through each vertex's own skin (Blender's linear blend, normalised)
        skin = {pb.name: rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ rig.matrix_world.inverted()
                for pb in rig.pose.bones}
        groups = {g.index: g.name for g in part.vertex_groups}
        pin_err = 0.0
        for i, v in enumerate(part.data.vertices):
            ws = [(groups[g.group], g.weight) for g in v.groups if groups[g.group] in skin and g.weight > 0]
            total = sum(w for _, w in ws)
            m = Matrix(((0.0,) * 4,) * 4)
            for bone, w in ws:
                m = m + skin[bone] * (w / total)
            settled[i] = m.inverted() @ settled[i]
            if free[i] < 0.5:
                pin_err = max(pin_err, (settled[i] - start[i]).length)
        print(f"OUT settled in the idle and carried back to rest; pinned vertices back within "
              f"{pin_err * 1000:.3f} mm of where they started")
finally:
    if rig.animation_data is not None:
        rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.rotation_mode, pb.matrix_basis = saved[pb.name]
    rig.data.pose_position = pp
    scene.frame_start, scene.frame_end = frame_range[:2]
    scene.frame_set(frame_range[2])
    bpy.data.objects.remove(part, do_unlink=True)
    for ob in list(coll.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(coll)

sv, sf = [], []
for o in SURFACES:          # in the rest pose: the meshes' own frame
    sf += [tuple(len(sv) + k for k in p.vertices) for p in o.data.polygons]
    sv += [o.matrix_world @ v.co for v in o.data.vertices]
sbvh = BVHTree.FromPolygons(sv, sf)
key = {}                    # rest position -> every vertex there (a tail can share a place with its knot)
for v in src.data.vertices:
    key.setdefault(tuple(round(x, 6) for x in (src.matrix_world @ v.co)), []).append(v.index)
inv = src.matrix_world.inverted()
moved, pushed, offs = [], 0, []
for i, (r, s) in enumerate(zip(rest, settled)):
    js = key[tuple(round(x, 6) for x in r)]
    p = Vector(s)
    if free[i] > 0.5:
        q, n, _, _ = sbvh.find_nearest(p)
        if (p - q).dot(n) < CLEAR:
            p = q + n.normalized() * CLEAR
            pushed += 1
        q, n, _, d = sbvh.find_nearest(p)
        offs.append(d * (1 if (p - q).dot(n) >= 0 else -1) * 1000)
    moved.append((p - r).length * 1000)
    for j in js:
        src.data.vertices[j].co = inv @ p
src.data.update()
offs = np.array(offs)
what = "the stocking" if TAILS == "thigh" else "the vest or skin"
print(f"OUT {src.name} tails baked: {len(moved)} vertices, moved up to {max(moved):.1f} mm, {pushed} pushed "
      f"off {what}; the hanging part stands off {what} min {offs.min():.1f}, median {np.median(offs):.1f}, "
      f"95th percentile {np.percentile(offs, 95):.1f}, max {offs.max():.1f} mm")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
