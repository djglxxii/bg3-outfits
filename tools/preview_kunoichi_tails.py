"""Kunoichi Outfit: the headband tails dropped as cloth, Blender's cloth standing in for the game's. Never saves.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/skin_kunoichi.py --python tools/preview_kunoichi_tails.py -- outdir=<dir>
      [poses=rest,idle,sneak] [colliders=body,game] [fit=0|1] [seconds=4] [bending=20]

The user chose cloth tails on 2026-12-04: skinned, they stood off a level back like plates in the sneak. This drops
them under gravity as the export will ship them (references/cloth.md §12), so the pin and the colliders can be judged
before a build.
- The free part is KN_ClothFree 1 (tools/skin_kunoichi.py: pinned to 4 mm below the knot's bottom). The pinned part
  follows its skin (Head_M) through the Armature modifier before the cloth.
- poses: "rest" holds still for 90 frames. A game loop (the tags of tools/check_kunoichi_poses.py) starts at rest,
  moves into the loop's first frame over 30 frames (Blender cloth takes its spring lengths from its first frame,
  blender-recipes.md §3b), holds it 30 frames, then plays `seconds` of the loop at 30 fps.
- colliders: "body" is HUM_F's own set (it always acts in game; legs, spine, chest, no neck or arms); "game" adds the
  garment's own set from projects/kunoichi-accessories/art/cloth_collider.json. fit=1 (or no file) fits that set: a
  neck capsule (Neck_M to Head_M) inside the skin, capsules over the upper back and shoulder tops (Chest_M), and a
  sphere over the nape bow on Chest_M [mine].
- Blender's defaults stand in for the game's cloth, whose settings differ. Read where the tails end up (in the neck,
  through the bow, off the back), not how they swing.

Writes <outdir>/<colliders>-<pose>-<frame>-<view>.png and <outdir>/tails.json: per collider set, pose and phase, the
free vertices more than 1 mm inside the body (count, deepest mm, frame), the triangle pairs crossing the nape bow and the
strap (none at rest, skinned), and, at the end of the first hold, how far the free part stands off the body, its edges'
stretch against rest and its lowest point.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_colliders as cc  # noqa: E402
import cloth_cover as ccv  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUTDIR = Path(opts["outdir"]).resolve()
OUTDIR.mkdir(parents=True, exist_ok=True)
POSES = opts.get("poses", "rest,idle,sneak").split(",")
CONFIGS = opts.get("colliders", "body,game").split(",")
SECONDS = float(opts.get("seconds", 4))
RAMP = int(opts.get("ramp", 30))                   # frames from rest into the loop's first frame
DIST = float(opts.get("dist", .002))              # the cloth's distance from the colliders (m)
INNER = float(opts.get("inner", .05))             # the colliders' inner thickness (m): their push reaches this far in
BACK_OUT = float(opts.get("back_out", .003))       # the upper-back spheres this far outside the skin [mine; 2026-12-06]
BACK_R = float(opts.get("back_r", .045))           # their radius [mine]
BACK_X = .045                                     # down each tail's line: the tails' middles at x +-0.036 (nape) to 0.055 (end) [create's TAIL_SPREAD]
BACK_Z = (1.56, 1.51, 1.46, 1.41, 1.36)           # from the shoulders' top to below the long tails' end (1.41; 1.32 in the run) [mine]
BOW_R = float(opts.get("bow_r", .03))             # the nape bow sphere's radius (0: none) [mine]
BOW_IN = float(opts.get("bow_in", .03))           # its centre this far in front of the bow's back [mine]
QUALITY = int(opts.get("quality", 12))            # cloth steps per frame
CQUALITY = int(opts.get("cquality", 4))           # collision steps
BENDING = float(opts.get("bending", 20))         # satin ribbon: 20 folded the Dorothy tails' ends least (§3b) [example]
COLLIDER_JSON = ROOT / "projects/kunoichi-accessories/art/cloth_collider.json"
BODY_GLTF = ROOT / "reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf"
BODY_BANK = (ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans"
             "/[PAK]_Female_Body/_merged.lsx")
BODY_COLLIDER = "36550e8b-4302-b290-954d-626f53ee7c91"
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01",
             sprint="LOCO_Sprint_F_Combat_01")
SHOW = ("KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords", "KN_Headband")
RED, WHITE, SKIN, CAP = (0.62, 0.08, 0.07), (0.86, 0.85, 0.82), (0.72, 0.55, 0.47), (0.2, 0.9, 0.4)
COLOURS = {"KN_Top": RED, "KN_TopBands": WHITE, "KN_TopBow": WHITE, "KN_TopCords": RED, "KN_Headband": RED}
TAIL_COLOUR = (0.95, 0.58, 0.12)                 # the cloth tails, apart from the red they ship in

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
tails = bpy.data.objects[opts.get("tails", "KN_HeadbandTails")]
for o_ in bpy.data.objects:
    if o_.name.startswith("KN_HeadbandTails") and o_ is not tails:
        o_.hide_render = True
scene = bpy.context.scene
BONES = cc.gltf_bones(BODY_GLTF)


def out(*a):
    print("OUT", *a, flush=True)


def world(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    me.calc_loop_triangles()
    P = [e.matrix_world @ v.co for v in me.vertices]
    T = [tuple(t.vertices) for t in me.loop_triangles]
    e.to_mesh_clear()
    return P, T


# --- the garment's own colliders ---------------------------------------------------------------------------------------
def fit_set():
    """A neck capsule a little inside the skin and a sphere over the nape bow [mine]."""
    BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
    spheres = []
    # The workbench body ends at z 1.573 (the head is its own mesh, not here). At z 1.56 the neck's ring (least-squares
    # circle) is centred at y -0.015; its back, which the tails hang behind, at y -0.068. The lower sphere's back sits
    # 2 mm inside it. The upper sphere, on Head_M under the skull at z 1.64, is 45 mm [mine: no skin there to fit].
    sl_ = BV[(np.abs(BV[:, 2] - 1.56) < .005) & (np.abs(BV[:, 0]) < .08) & (np.abs(BV[:, 1] + .01) < .08)]
    A = np.c_[2 * sl_[:, :2], np.ones(len(sl_))]
    cx, cy, _ = np.linalg.lstsq(A, (sl_[:, :2] ** 2).sum(1), rcond=None)[0]
    r = float(cy - sl_[:, 1].min()) - .002
    out(f"neck at z 1.56: centre ({cx:.3f}, {cy:.3f}), back at y {sl_[:, 1].min():.3f}, sides at x +-{np.abs(sl_[:, 0]).max():.3f}; "
        f"sphere {r * 1000:.1f} mm")
    for bone, z, rad in (("Neck_M", 1.56, r), ("Head_M", 1.64, .045)):
        spheres.append(dict(name=f"KN_{bone}", bone=bone, radius=round(rad, 4),
                            position=[round(c, 6) for c in cc.local_position(bone, cc.to_game((0.0, float(cy), z)), BONES)],
                            links=[]))
    spheres[1]["links"] = [spheres[0]["name"]]
    # The upper back under the tails, which the body's set leaves open above its chest sphere: in the sneak the torso
    # pitches forward under the tails and they fell into it (1,658 free vertices inside, 2026-12-04). Until 2026-12-06
    # three spheres (63 and 70 mm) sat with their backs 2 mm inside the skin: in game the tails came to rest inside her
    # back, standing and moving, and with no spheres there (Headband B) too (the user, 1.0.0.26). Three spheres fitted
    # outside the whole patch stood 29-41 mm off the back at their centres (the tails would float). Now a chain down each
    # tail's line: a sphere of BACK_R at each height, touching BACK_OUT outside the skin straight behind, linked to the
    # next (the game draws a tapered capsule between linked spheres), on Chest_M [mine].
    BT_ = BVHTree.FromPolygons([Vector(v) for v in BV], [p_.vertices[:] for p_ in body.data.polygons])
    for side, sx in (("L", 1), ("R", -1)):
        prev = None
        for k, z in enumerate(BACK_Z):
            hit, nrm, *_ = BT_.ray_cast(Vector((sx * BACK_X, 0.0, z)), Vector((0, -1, 0)), .3)
            hit = Vector(hit)
            q, n_, *_ = BT_.find_nearest(hit)
            c = q - n_.normalized() * (BACK_R - BACK_OUT)
            name = f"KN_Back_{side}{k}"
            spheres.append(dict(name=name, bone="Chest_M", radius=BACK_R, links=[prev] if prev else [],
                                position=[round(x, 6) for x in cc.local_position("Chest_M", cc.to_game(tuple(c)), BONES)]))
            out(f"{name}: skin at ({q.x:.3f}, {q.y:.3f}, {q.z:.3f}), centre ({c.x:.3f}, {c.y:.3f}, {c.z:.3f}), {BACK_R * 1000:.0f} mm, "
                f"{BACK_OUT * 1000:.0f} mm off the skin there")
            prev = name
    bw = bpy.data.objects["KN_TopBow"]
    Q = np.array([tuple(bw.matrix_world @ v.co) for v in bw.data.vertices])
    c = (Q.min(0) + Q.max(0)) / 2
    c[1] = Q[:, 1].min() + BOW_IN
    if BOW_R > 0:
        spheres.append(dict(name="KN_NapeBow", bone="Chest_M", radius=BOW_R, links=[],
                            position=[round(x, 6) for x in cc.local_position("Chest_M", cc.to_game(tuple(c)), BONES)]))
    out(f"nape bow: bbox {Q.min(0).round(3)} {Q.max(0).round(3)}; sphere at {c.round(3)}, {BOW_R * 1000:.0f} mm")
    data = {
        "comment": "Kunoichi headband tails' cloth colliders (the tails are cloth: the user, 2026-12-04), fitted by "
                   "tools/preview_kunoichi_tails.py fit=1: a neck capsule whose back is 2 mm inside the neck's at "
                   "z 1.56 (Neck_M), to 45 mm at z 1.64 (Head_M); a chain of 45 mm spheres down each tail's "
                   "line on the upper back on Chest_M, 3 mm outside the skin since 2026-12-06 (three spheres 2 mm "
                   "inside it until then: the tails rested in her back in game); and a 30 mm "
                   "sphere over the nape bow on Chest_M [mine]. "
                   "The body's own set (legs, spine, chest) acts as well. Positions in the game's bone frames "
                   "(tools/cloth_colliders.py).",
        "bodies": {"HUM_F": {"spheres": spheres}},
    }
    COLLIDER_JSON.parent.mkdir(parents=True, exist_ok=True)
    COLLIDER_JSON.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    out("wrote", COLLIDER_JSON)
    return spheres


if opts.get("fit") == "1" or not COLLIDER_JSON.exists():
    OWN = fit_set()
else:
    OWN = json.loads(COLLIDER_JSON.read_text(encoding="utf-8"))["bodies"]["HUM_F"]["spheres"]
BODYSET = cc.read_bank(BODY_BANK)[BODY_COLLIDER]["spheres"]
SETS = {"body": BODYSET, "game": [dict(s, name="vanilla:" + s["name"], links=["vanilla:" + n for n in s["links"]])
                                  for s in BODYSET] + OWN, "none": None}

_ico = bmesh.new()
bmesh.ops.create_icosphere(_ico, subdivisions=3, radius=1.0)
UNIT = [v.co.copy() for v in _ico.verts]
_ico.free()


def build_colliders(label, spheres):
    """Capsules as convex hulls of their spheres, each skinned to its spheres' bones (preview_dorothy_cloth.py)."""
    coll = bpy.data.collections.new("KN_Colliders_" + label)
    scene.collection.children.link(coll)
    for i, (s1, s2) in enumerate(cc.capsules(spheres)):
        parts = [s for s in (s1, s2) if s is not None]
        bmc = bmesh.new()
        src = bmc.verts.layers.int.new("src")
        for k, s in enumerate(parts):
            c = Vector(cc.to_blender(cc.centre(s, BONES)))
            for p in UNIT:
                v = bmc.verts.new(c + p * s["radius"])
                v[src] = k
        hull = bmesh.ops.convex_hull(bmc, input=bmc.verts[:])
        bmesh.ops.delete(bmc, geom=list({g for g in hull["geom_interior"] + hull["geom_unused"]
                                         if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
        me = bpy.data.meshes.new(f"KN_Collider_{label}_{i}")
        bmc.to_mesh(me)
        bmc.free()
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        owner = np.empty(len(me.vertices), np.int32)
        me.attributes["src"].data.foreach_get("value", owner)
        for k, s in enumerate(parts):
            ob.vertex_groups.new(name=s["bone"]).add([int(j) for j in np.flatnonzero(owner == k)], 1.0, "REPLACE")
        ob.modifiers.new("Armature", "ARMATURE").object = rig
        ob.modifiers.new("Collision", "COLLISION")
        ob.collision.thickness_outer = 0.001
        ob.collision.thickness_inner = INNER
        ob.collision.damping = 0.0
        ob.hide_render = True
    return coll


COLL = {k: build_colliders(k, v) if v else None for k, v in SETS.items() if k in CONFIGS}

# --- the cloth tails ---------------------------------------------------------------------------------------------------
free = np.empty(len(tails.data.vertices), np.float32)
tails.data.attributes["KN_ClothFree"].data.foreach_get("value", free)
FREE = np.flatnonzero(free > .5)
pin = tails.vertex_groups.new(name="KN_Pin")
for i, f in enumerate(free):
    pin.add([i], 1.0 - float(f), "REPLACE")
assert any(m.type == "ARMATURE" for m in tails.modifiers)
REST_T = np.array([tuple(tails.matrix_world @ v.co) for v in tails.data.vertices])
EDGES = np.array([e.vertices[:] for e in tails.data.edges])
REST_LEN = np.linalg.norm(REST_T[EDGES[:, 0]] - REST_T[EDGES[:, 1]], axis=1)


def add_cloth(coll, frames):
    for m in [m for m in tails.modifiers if m.type == "CLOTH"]:
        tails.modifiers.remove(m)
    mod = tails.modifiers.new("KN_Cloth", "CLOTH")           # after the Armature modifier: the pin follows the skin
    st = mod.settings
    st.vertex_group_mass = pin.name
    st.quality = QUALITY
    st.air_damping = 2.0
    st.bending_stiffness = BENDING
    cs = mod.collision_settings
    cs.use_collision = coll is not None
    if coll is not None:
        cs.collection = coll
        cs.distance_min = DIST
        cs.collision_quality = CQUALITY
    # no self-collision: each tail is a closed ribbon 1.2 mm thick, and at 1 mm its two faces threw each other apart
    cs.use_self_collision = False
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    return mod


# --- poses: keyframes on every bone --------------------------------------------------------------------------------------
skel = anim_poses.Skeleton("HUM_F")
rig.animation_data_create()


def clear_pose():
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)


def key(frame):
    for pb in rig.pose.bones:
        for path in ("rotation_quaternion", "location", "scale"):
            pb.keyframe_insert(path, frame=frame)


def plan(pose):
    """Keyframes for the pose; returns (last frame, [(label, first, last)] phases)."""
    if rig.animation_data.action:
        bpy.data.actions.remove(rig.animation_data.action)
    rig.animation_data.action = None
    clear_pose()
    key(1)
    if pose == "rest":
        key(90)
        return 90, [("hold", 60, 90)]
    f = (ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[pose]}.dae" if pose in LOOPS else
         ccv.BULK / f"HUM_F_Rig_DFLT_{ccv.ANIMS[pose]}.dae")
    an = anim_poses.Animation(f)
    clear_pose()
    anim_poses.apply(rig, anim_poses.world_deltas(skel, an, 0.0))
    key(RAMP)
    h = RAMP + 30
    key(h)
    n = int(min(an.length, SECONDS) * 30)
    for k in range(1, n + 1):
        clear_pose()
        anim_poses.apply(rig, anim_poses.world_deltas(skel, an, (k / 30) % an.length))
        key(h + k)
    return h + n, [("hold", h - 15, h), ("loop", h + 1, h + n)]


# --- measures ---------------------------------------------------------------------------------------------------------
def inside(P, other):
    """Free vertices' signed distance to a closed `other` (the body) along its nearest face's normal (mm, negative
    inside), within 30 mm."""
    V, T = world(other)
    tr = BVHTree.FromPolygons(V, T, all_triangles=True)
    d = []
    for i in FREE:
        q, n, _, dist = tr.find_nearest(P[i], .03)
        d.append(np.nan if q is None else (P[i] - q).dot(n) * 1000)
    return np.array(d)


TT = [tuple(t.vertices) for t in (tails.data.calc_loop_triangles() or tails.data.loop_triangles)]


def crossings(P, other):
    """Triangle pairs of the tails crossing a thin `other` (the bow, the strap): those are open shells, with no inside."""
    V, T = world(other)
    return len(BVHTree.FromPolygons(P, TT, all_triangles=True).overlap(BVHTree.FromPolygons(V, T, all_triangles=True)))


AGAINST = {"body": body, "bow": bpy.data.objects["KN_TopBow"], "bands": bpy.data.objects["KN_TopBands"]}

# --- renders ------------------------------------------------------------------------------------------------------------
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type = "STUDIO", "OBJECT"
sh.show_cavity, sh.cavity_type = True, "BOTH"
sh.show_backface_culling = False
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
scene.world.color = (0.045, 0.045, 0.05)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = 520
scene.render.film_transparent = False
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in SHOW and o not in (body, tails)
        o.color = (COLOURS.get(o.name, SKIN)) + (1.0,)
tails.color = TAIL_COLOUR + (1.0,)
body.hide_render = tails.hide_render = False
cam_data = bpy.data.cameras.new("KN_TailCam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("KN_TailCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
VIEWS = {"back": (-.35, -1, .15), "side": (1, -.15, .05), "above": (-.2, -.6, 1)}


def shoot(path, centre, view):
    d = Vector(VIEWS[view]).normalized()
    cam.location = centre + d * 3.0
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam_data.ortho_scale = .55
    cam_data.clip_start, cam_data.clip_end = .1, 6
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# --- run ----------------------------------------------------------------------------------------------------------------
report = {}
rig.data.pose_position = "POSE"
for config in CONFIGS:
    report[config] = {}
    for pose in POSES:
        last, phases = plan(pose)
        add_cloth(COLL.get(config), last)
        scene.frame_start, scene.frame_end = 1, last
        shots = {phases[0][2]} | ({phases[1][1] + (phases[1][2] - phases[1][1]) * k // 4 for k in (1, 2, 3, 4)}
                                  if len(phases) > 1 else set())
        row = {ph: {k: dict(n=0, frame=None, **({"mm": 0.0} if k == "body" else {})) for k in AGAINST} for ph, *_ in phases}
        for f in range(1, last + 1):
            scene.frame_set(f)
            ph = [p for p, a, b in phases if a <= f <= b]
            if not ph and f not in shots:
                continue
            P, _ = world(tails)
            if ph:
                for k, o in AGAINST.items():
                    r = row[ph[0]][k]
                    if k == "body":
                        d = inside(P, o)
                        n = int(np.nansum(d < -1))
                        r["mm"] = round(max(r["mm"], float(-np.nanmin(d)) if n else 0.0), 1)
                    else:
                        n = crossings(P, o)
                    if n > r["n"]:
                        r["n"], r["frame"] = n, f
            if f == phases[0][2]:
                Pn = np.array([tuple(p) for p in P])
                L = np.linalg.norm(Pn[EDGES[:, 0]] - Pn[EDGES[:, 1]], axis=1) / REST_LEN
                d = inside(P, body)
                row[phases[0][0]]["off_body_mm"] = dict(median=round(float(np.nanmedian(d)), 1),
                                                        p10=round(float(np.nanpercentile(d, 10)), 1))
                row[phases[0][0]]["stretch"] = [round(float(L.min()), 3), round(float(L.max()), 3)]
                row[phases[0][0]]["lowest_z"] = round(float(Pn[FREE, 2].min()), 3)
            if f in shots:
                c = sum(P, Vector()) / len(P)
                for v in ("back", "side") + (("above",) if pose == "sneak" else ()):
                    shoot(OUTDIR / f"{config}-{pose}-{f:03d}-{v}.png", c, v)
        report[config][pose] = row
        out(config, pose, json.dumps(row))
(OUTDIR / "tails.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
out("wrote", OUTDIR / "tails.json")
