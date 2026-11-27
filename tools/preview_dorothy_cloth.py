"""Cloth preview of the Dorothy bow tails: Blender's cloth solver standing in for the game's. Never saves.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      [--python tools/create_dorothy_stocking_bows.py --python tools/create_dorothy_vest.py
       --python tools/skin_dorothy_outfit.py]
      --python tools/preview_dorothy_cloth.py -- outdir=<dir> [frames=150] [arms_down=42] [shots=<name>,...]
      [colliders=none,body,fitted,game] [collider_json=projects/dorothy-outfit/art/cloth_collider.json]
      [cloth=DOR_StockingBows,DOR_VestBows] [body=HUM_F] [source=reference/game/workbench/dorothy.blend]
      [anim_idle=<LSLib DAE>[@seconds]] [skinned=DOR_VestBows]

Why (ribbon revision, 2026-11-19): on 1.0.0.8 the user saw the game's cloth do what the rest shape did not
show: the thigh tails "stick out slightly like an upside down L" and the shoulder tails "are falling inside
the shoulders". This drops the tails under gravity, as the export ships them, so a new shape can be judged
on where the cloth takes it before a build.
- The tails (DOR_Region 4 of DOR_StockingBows and DOR_VestBows) are split off as tools/export_dorothy.py
  splits them, pinned where DOR_ClothFree is 0 (a pin group of 1 - free) and skinned as saved.
- Static poses ("rest", "idle", "walk") are held still from the first frame for `frames` frames, so the
  tails settle. "moves" is animated instead (on 1.0.0.9 the user saw the shoulder tails "clip inside the
  arms when the character moves about"): it settles in idle, walks two strides with the arms swinging,
  raises both arms out to the side and lowers them, raises them forward with the elbows bent, then settles.
  Its angles and timings are mine, stand-ins for the game's animations.
- Blender's cloth defaults stand in for the game's cloth, whose stiffness and damping are unknown. Read the
  result for where the tails end up (in the arm, out from the leg), not for how they swing.
- "idle" lowers the arms 42 degrees from the rest pose's 34 below level, to about 76 [mine: a stand-in for
  the game's idle, whose arms hang near the body]. "walk" is check_garment's walk with the idle arms.
- Colliders (docs/windows-workflow.md, "Cloth colliders"), one run each:
  - none: no colliders.
  - body: the vanilla HUM_F body's set (HUM_F_NKD_Body_ClothCollider), read from the extracted bank under
    reference/game/vanilla/banks/ (legs and torso, no arms).
  - fitted: Dorothy's own set, from collider_json (tools/fit_dorothy_colliders.py).
  - game: body and fitted together, as the game is believed to apply them (1.0.0.11: the body's set adds to
    the visual's; docs/validation.md).
  Each capsule is the convex hull of its two spheres, skinned to the spheres' bones, as a Blender collision
  object; the cloth keeps 2 mm off it. Whether the game honours a mod's set, and with what margin, is not
  yet known.
- cloth [default both bows]: whose tails drop as cloth. Since 1.0.0.12 the thigh tails ship skinned, so
  `cloth=DOR_VestBows` previews what ships: the stocking bows stay whole and move with their skin.
- skinned [default none] (half-orc plan, stage E, 2026-11-23): bows of `cloth` whose tails are split off and
  measured as cloth tails are, but get no cloth: they move with their skin, as tails baked by
  tools/bake_dorothy_thigh_tails.py ship. Run it with colliders=none; the shots and numbers then compare with
  another body's cloth run.
- body [default HUM_F] (Body Type 3 plan, stage E, 2026-11-20): the body in the open scene; its glTF gives the
  bone frames and its own vanilla set is "body" (HUM_FS_NKD_Body_ClothCollider for Body Type 3: larger at the
  chest, hips and root, docs/outfit-art-workflow.md). On another body than HUM_F each shot aims at the same
  place on the bow: the nearest pinned tail root to its Body Type 1 point, read in source= (the Body Type 1
  workbench, same meshes), plus the same offset, framed as render_dorothy_poses.py does [mine]: x1.25, the
  gnome (GNO_F, gnome plan stage E, 2026-11-21) x1.0, with her own vanilla set (GNO_F_NKD_Body_ClothCollider),
  and the halfling (HFL_F, halfling plan stage E, 2026-11-22) x1.1, with hers (HFL_F_NKD_Body_ClothCollider).
  The dwarf (DWR_F, dwarf plan stage E, 2026-11-23) takes Body Type 3's x1.25 (her torso is as wide), with her
  own set (DWR_F_NKD_Body_ClothCollider).
  The half-orc (HRC_F, half-orc plan stage E, 2026-11-23) takes Body Type 3's x1.25, with her own set
  (HRC_F_NKD_Body_ClothCollider, in SharedDev), whose shoulder spheres (117 mm) are the first arm spheres in a
  vanilla set.
- anim_idle [default off] (gnome plan stage E, 2026-11-21): a static pose "gameidle" taken from a game animation
  (tools/anim_poses.py) at the given time (default 0 s), held still like "idle", with shots of both shoulders.
  The stand-in idle matches Body Type 1's standing idle (upper arm 76-78 degrees below level) and the gnome's
  neutral idle (65-71; the stand-in gives her 67), but her still idle (GNO_F_Rig_DFLT_IDLE_Still_Peace_01) holds
  the right hand on the hip, the upper arm 15-18 degrees below level [measured].

Writes <outdir>/<colliders>/<shot>.png (the colliders hidden, so they hide no tail), colliders-front.png and
colliders-side.png (the set itself, rest pose) and <outdir>/cloth.json: per collider set, pose and tail object, how
many free vertices end inside the body (more than 1 mm) and the deepest; for static poses also how far the
free part stands off the skin; for "moves" the worst sampled frame of each phase. "clearance" is how far
the free tail vertices start outside the collider set, skinned, before the cloth moves them."""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(r"C:\src\Outfits")
sys.path.insert(0, str(ROOT / "tools"))
import cloth_colliders as cc  # noqa: E402

ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUTDIR = Path(opts["outdir"]).resolve()
OUTDIR.mkdir(parents=True, exist_ok=True)
FRAMES = int(opts.get("frames", 150))
CONFIGS = opts.get("colliders", "none").split(",")
COLLIDER_JSON = ROOT / opts.get("collider_json", "projects/dorothy-outfit/art/cloth_collider.json")
BODY_TYPE = opts.get("body", "HUM_F")
BODY_GLTF = ROOT / f"reference/game/bodies/{BODY_TYPE}/{BODY_TYPE}_NKD_Body_A.gltf"
_HUMANS = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans"
BODY_BANK, BODY_COLLIDER = {     # the body's own set (local game data)
    "HUM_F": (_HUMANS / "[PAK]_Female_Body/_merged.lsx", "36550e8b-4302-b290-954d-626f53ee7c91"),
    "HUM_FS": (_HUMANS / "[PAK]_FemaleStrong_Body/_merged.lsx", "3a2117ae-6a3b-3afb-1249-8d894e45f6b6"),
    "GNO_F": (_HUMANS.parent / "Gnomes/[PAK]_Female_Body/_merged.lsx", "9b7be97b-9415-ba19-1bff-08dd0aa4a3fb"),
    "HFL_F": (_HUMANS.parent / "Halflings/[PAK]_Female_Body/_merged.lsx", "a432994f-aa4d-a5b6-a027-ac66ab0900ff"),
    "DWR_F": (_HUMANS.parent / "Dwarves/[PAK]_Female_Body/_merged.lsx", "11e45752-2461-7620-717d-75c527e448f0"),
    # the half-orc female's set is in SharedDev, and it is the first with arm spheres: 117 mm at each shoulder
    "HRC_F": (ROOT / "reference/game/vanilla/banks/Shared/Public/SharedDev/Content/Assets/Characters/HalfOrcs"
              "/[PAK]_Female_Body/_merged.lsx", "4510b02c-e7b6-7be0-b2f3-f8552a7d7f9e"),
}[BODY_TYPE]
TAIL_REGION = 4
ALL_BOWS = ("DOR_StockingBows", "DOR_VestBows")
BOWS = tuple(opts["cloth"].split(",")) if "cloth" in opts else ALL_BOWS
assert set(BOWS) <= set(ALL_BOWS) and BOWS, BOWS
SKINNED = set(opts["skinned"].split(",")) if "skinned" in opts else set()
assert SKINNED <= set(BOWS), SKINNED
MASKED = (15, 36)
COLOURS = {
    "DOR_Stockings": (0.82, 0.82, 0.86), "DOR_Garters": (0.12, 0.12, 0.14), "DOR_GarterHardware": (0.85, 0.72, 0.30),
    "DOR_Shorts": (0.22, 0.36, 0.62), "DOR_ShortsLace": (0.96, 0.96, 0.92), "DOR_Belt": (0.33, 0.20, 0.10),
    "DOR_BeltLoops": (0.16, 0.27, 0.48), "DOR_Buckle": (0.85, 0.72, 0.30), "DOR_Buttons": (0.85, 0.72, 0.30),
    "DOR_Corset": (0.55, 0.09, 0.11), "DOR_CorsetLace": (0.08, 0.08, 0.08), "DOR_Vest": (0.30, 0.21, 0.15),
    "DOR_Studs": (0.80, 0.80, 0.82),
}
BOW_COLOUR, TAIL_COLOUR, SKIN, COLLIDER_COLOUR = (0.36, 0.48, 0.70), (0.95, 0.58, 0.12), (0.72, 0.55, 0.47), (0.2, 0.9, 0.4)

rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY_TYPE}_NKD_Body_A_Mesh"]
assert rig.matrix_world == rig.matrix_world.Identity(4)
up, forward, lateral = ns["_axes"](rig)
b = rig.data.bones


def arm_axis(side, toward):
    return (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized().cross(toward).normalized()


def elbow_axis(side):   # +angle bends the forearm forward
    return (b["Wrist_" + side].head_local - b["Elbow_" + side].head_local).normalized().cross(forward).normalized()


ARMS_DOWN = float(opts.get("arms_down", 42))
IDLE_ARMS = [("Shoulder_L", arm_axis("L", up), -ARMS_DOWN), ("Shoulder_R", arm_axis("R", up), -ARMS_DOWN)]
POSES = {"rest": [], "idle": IDLE_ARMS, "walk": ns["_poses"](rig)["walk"] + IDLE_ARMS}
if "anim_idle" in opts:                 # {bone: world delta} from a game animation, posed by anim_poses.apply
    import anim_poses
    _dae, _, _t = opts["anim_idle"].partition("@")
    POSES["gameidle"] = anim_poses.world_deltas(anim_poses.Skeleton(BODY_TYPE), anim_poses.Animation(Path(_dae)),
                                                float(_t or 0))
_arm = b["Elbow_L"].head_local - b["Shoulder_L"].head_local
print(f"OUT {BODY_TYPE} upper arm at rest {math.degrees(math.asin(-_arm.normalized().dot(up))):.1f} degrees below level; "
      f"idle lowers it {ARMS_DOWN:g} more")

# "moves": (phase, first frame, last frame); angles in degrees [mine]
PHASES = [("settle", 1, 30), ("walk", 31, 90), ("raise-side", 91, 140), ("raise-forward", 141, 190), ("end", 191, 210)]
MOVE_FRAMES = PHASES[-1][2]
SWING, RAISE, FORWARD, BEND = 30.0, 62.0, 50.0, 80.0


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(f, a, rise, hold, fall):
    """0 -> 1 over `rise` frames from a, hold, back to 0 over `fall` frames."""
    if f < a + rise:
        return ease((f - a) / rise)
    if f < a + rise + hold:
        return 1.0
    return 1.0 - ease((f - a - rise - hold) / fall)


def moves_pose(f):
    rot = list(IDLE_ARMS)
    if 31 <= f <= 90:
        phi = 2 * math.pi * (f - 31) / 30
        amp = min(1.0, (f - 31) / 8) * (1.0 if f <= 82 else max(0.0, (90 - f) / 8))
        s = math.sin(phi) * amp
        rot += [("Shoulder_L", lateral, -SWING * s), ("Shoulder_R", lateral, SWING * s),
                ("Elbow_L", elbow_axis("L"), 10 + 15 * max(0.0, s)), ("Elbow_R", elbow_axis("R"), 10 + 15 * max(0.0, -s)),
                ("Hip_L", lateral, 25 * s), ("Hip_R", lateral, -25 * s),
                ("Knee_L", lateral, -(8 + 32 * max(0.0, math.cos(phi)) * amp)),
                ("Knee_R", lateral, -(8 + 32 * max(0.0, -math.cos(phi)) * amp))]
    elif 91 <= f <= 140:
        k = ramp(f, 91, 15, 10, 15)
        rot += [("Shoulder_L", arm_axis("L", up), RAISE * k), ("Shoulder_R", arm_axis("R", up), RAISE * k)]
    elif 141 <= f <= 190:
        k = ramp(f, 141, 12, 13, 15)
        rot += [("Shoulder_L", lateral, FORWARD * k), ("Shoulder_R", lateral, FORWARD * k),
                ("Elbow_L", elbow_axis("L"), BEND * k), ("Elbow_R", elbow_axis("R"), BEND * k)]
    return rot


MOVE_BONES = sorted({n for f in range(1, MOVE_FRAMES + 1) for n, _, _ in moves_pose(f)})

# shot: (pose, frame or None for the last, followed point on a bow at rest, direction to the camera, ortho, label)
THIGH, SHOULDER = (0.108, 0.042, 0.62), (0.17, -0.03, 1.45)
SHOTS = {
    "thigh-idle-side": ("idle", None, THIGH, (1, 0, 0.06), 0.40, "idle: left thigh from the side"),
    "thigh-idle-front": ("idle", None, THIGH, (0.35, 1, 0.08), 0.40, "idle: left thigh from the front"),
    "thigh-walk-side": ("walk", None, THIGH, (1, 0, 0.06), 0.46, "walk: left thigh forward, from the side"),
    "shoulder-idle-front": ("idle", None, SHOULDER, (0.15, 1, 0.08), 0.36, "idle: left shoulder from the front"),
    "shoulder-idle-side": ("idle", None, SHOULDER, (1, 0, 0.08), 0.36, "idle: left shoulder from the side"),
    "shoulder-idle-back": ("idle", None, SHOULDER, (0.15, -1, 0.08), 0.36, "idle: left shoulder from the back"),
    "shoulder-rest-front": ("rest", None, SHOULDER, (0.15, 1, 0.08), 0.36, "rest pose: left shoulder from the front"),
    "moves-walk-back": ("moves", 68, SHOULDER, (1, 0, 0.08), 0.40, "walking, left arm back (frame 68)"),
    "moves-walk-forward": ("moves", 83, SHOULDER, (1, 0, 0.08), 0.40, "walking, left arm forward (frame 83)"),
    "moves-walk-thigh": ("moves", 75, THIGH, (1, 0, 0.06), 0.46, "walking, left thigh (frame 75)"),
    "moves-raise-side": ("moves", 111, SHOULDER, (0.15, 1, 0.3), 0.40, "arms raised to the side (frame 111)"),
    "moves-lowering": ("moves", 128, SHOULDER, (0.15, 1, 0.1), 0.40, "arms coming down (frame 128)"),
    "moves-raise-forward": ("moves", 159, SHOULDER, (1, 0, 0.08), 0.40, "arms forward, elbows bent (frame 159)"),
    "moves-end": ("moves", MOVE_FRAMES, SHOULDER, (0.15, 1, 0.08), 0.36, "settled again (frame 210)"),
}
if "gameidle" in POSES:
    SHOULDER_R = (-SHOULDER[0],) + SHOULDER[1:]
    SHOTS.update({
        "shoulder-gameidle-front": ("gameidle", None, SHOULDER, (0.15, 1, 0.08), 0.36, "game idle: left shoulder from the front"),
        "shoulder-gameidle-R-front": ("gameidle", None, SHOULDER_R, (-0.15, 1, 0.08), 0.36, "game idle: right shoulder from the front"),
        "shoulder-gameidle-R-side": ("gameidle", None, SHOULDER_R, (-1, 0, 0.08), 0.36, "game idle: right shoulder from the side"),
        "shoulder-gameidle-R-back": ("gameidle", None, SHOULDER_R, (-0.15, -1, 0.08), 0.36, "game idle: right shoulder from the back"),
    })
chosen = opts["shots"].split(",") if "shots" in opts else list(SHOTS)
if BODY_TYPE != "HUM_F":
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(ROOT / opts.get("source", "reference/game/workbench/dorothy.blend")),
                                 link=False) as (_, into):
        into.objects = list(ALL_BOWS)            # a copy: the loader fills the list it is given with objects
    pinned = []              # (Body Type 1 point, this body's point) of each tail's pinned root, by the knot
    for n, o in zip(ALL_BOWS, into.objects):
        here = bpy.data.objects[n]
        assert len(o.data.vertices) == len(here.data.vertices), n
        f = np.empty(len(o.data.vertices), np.float32)
        o.data.attributes["DOR_ClothFree"].data.foreach_get("value", f)
        reg = np.empty(len(o.data.polygons), np.int32)
        o.data.attributes["DOR_Region"].data.foreach_get("value", reg)
        roots = {v for p in o.data.polygons if reg[p.index] == TAIL_REGION for v in p.vertices if f[v] < 0.5}
        pinned += [(o.matrix_world @ o.data.vertices[i].co, here.matrix_world @ here.data.vertices[i].co)
                   for i in sorted(roots)]
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    KC = {"GNO_F": 1.0, "HFL_F": 1.1}.get(BODY_TYPE, 1.25)
    for k, (pose, frame, target, d, scale, label) in SHOTS.items():
        t = Vector(target)
        a, b2 = min(pinned, key=lambda ab: (ab[0] - t).length)
        SHOTS[k] = (pose, frame, tuple(b2 + (t - a)), d, scale * KC, label)


def split(obj, keep_tails, name):
    """A copy of obj with only its tail faces (keep_tails) or only the rest; weights and attributes kept."""
    part = obj.copy()
    part.data = obj.data.copy()
    part.name = part.data.name = name
    bpy.context.scene.collection.objects.link(part)
    bm = bmesh.new()
    bm.from_mesh(part.data)
    tag = bm.faces.layers.int["DOR_Region"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f[tag] == TAIL_REGION) != keep_tails], context="FACES")
    bm.to_mesh(part.data)
    bm.free()
    return part


def add_cloth(obj, colliders, frames, cloth=True):
    me = obj.data
    free = np.empty(len(me.vertices), np.float32)
    me.attributes["DOR_ClothFree"].data.foreach_get("value", free)
    if not cloth:          # skinned: measured over the same vertices, moved only by the skin
        return free > 0.5
    vg = obj.vertex_groups.new(name="DOR_Pin")
    for i, f in enumerate(free):
        vg.add([i], 1.0 - float(f), "REPLACE")
    mod = obj.modifiers.new("DOR_Cloth", "CLOTH")      # after the Armature modifier: pins follow the skin
    st = mod.settings
    st.vertex_group_mass = vg.name
    st.quality = 12
    st.air_damping = 2.0
    cs = mod.collision_settings
    cs.use_collision = colliders is not None
    if colliders is not None:
        cs.collection = colliders
        cs.distance_min = 0.002
        cs.collision_quality = 4
    cs.use_self_collision = False
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    return free > 0.5


# the visible body: a deforming copy without the masked faces (render_dorothy_poses.py)
vis = body.copy()
vis.data = body.data.copy()
vis.name = "DOR_RenderBody"
bpy.context.scene.collection.objects.link(vis)
col = vis.data.color_attributes["Color"]
masked = {p.index for p in vis.data.polygons
          if all(any(abs(col.data[li].color[1] * 255 - m) < 2.5 for m in MASKED) for li in p.loop_indices)}
bm = bmesh.new()
bm.from_mesh(vis.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in masked], context="FACES")
bm.to_mesh(vis.data)
bm.free()

# collider sets: name -> list of spheres (tools/cloth_colliders.py form)
BONES = cc.gltf_bones(BODY_GLTF)
SETS = {"none": None}
if {"body", "game"} & set(CONFIGS):
    SETS["body"] = cc.read_bank(BODY_BANK)[BODY_COLLIDER]["spheres"]
if {"fitted", "game"} & set(CONFIGS):
    SETS["fitted"] = json.loads(COLLIDER_JSON.read_text(encoding="utf-8"))["bodies"][BODY_TYPE]["spheres"]
if "game" in CONFIGS:
    # The two sets are separate resources in game (the body's and the visual's), so a capsule never links across
    # them. The half-orc's vanilla set has shoulder spheres named as Dorothy's are: its names are prefixed here.
    _vanilla = [dict(s, name="vanilla:" + s["name"], links=["vanilla:" + n for n in s.get("links", [])])
                for s in SETS["body"]]
    assert not {s["name"] for s in _vanilla} & {s["name"] for s in SETS["fitted"]}
    SETS["game"] = _vanilla + SETS["fitted"]

_ico = bmesh.new()
bmesh.ops.create_icosphere(_ico, subdivisions=3, radius=1.0)
UNIT = [v.co.copy() for v in _ico.verts]
_ico.free()


def build_colliders(label, spheres):
    """A collection of capsule objects, each skinned to its spheres' bones, with a Collision modifier."""
    coll = bpy.data.collections.new("DOR_Colliders_" + label)
    bpy.context.scene.collection.children.link(coll)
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
        me = bpy.data.meshes.new(f"DOR_Collider_{label}_{i}")
        bmc.to_mesh(me)
        bmc.free()
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        owner = np.empty(len(me.vertices), np.int32)
        me.attributes["src"].data.foreach_get("value", owner)
        for k, s in enumerate(parts):
            g = ob.vertex_groups.new(name=s["bone"])
            g.add([int(j) for j in np.flatnonzero(owner == k)], 1.0, "REPLACE")
        ob.modifiers.new("Armature", "ARMATURE").object = rig
        ob.modifiers.new("Collision", "COLLISION")
        ob.collision.thickness_outer = 0.001
        ob.collision.thickness_inner = 0.05
        ob.collision.damping = 0.0
        ob.color = COLLIDER_COLOUR + (1.0,)
    return coll


def posed_capsules(spheres):
    """[(c1, r1, c2, r2)] in the current pose: each sphere follows its bone."""
    out = []
    for s1, s2 in cc.capsules(spheres):
        ends = []
        for s in (s1, s2 if s2 is not None else s1):
            pb = rig.pose.bones[s["bone"]]
            rest = Vector(cc.to_blender(cc.centre(s, BONES)))
            ends.append((rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ rest, s["radius"]))
        out.append((ends[0][0], ends[0][1], ends[1][0], ends[1][1]))
    return out


def clearance(points, caps):
    """Signed distance (mm) from each point to the nearest capsule surface (radius lerped along the axis)."""
    best = np.full(len(points), np.inf)
    for c1, r1, c2, r2 in caps:
        ax = c2 - c1
        L2 = max(ax.length_squared, 1e-12)
        for i, p in enumerate(points):
            t = min(1.0, max(0.0, (p - c1).dot(ax) / L2))
            d = (p - (c1 + ax * t)).length - (r1 + (r2 - r1) * t)
            best[i] = min(best[i], d)
    return best * 1000


scene = bpy.context.scene
statics = {n: split(bpy.data.objects[n], False, n + "_Static") for n in BOWS}
statics.update({n: bpy.data.objects[n] for n in ALL_BOWS if n not in BOWS})   # skinned whole, as shipped
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in COLOURS and o is not vis and o.name not in {s.name for s in statics.values()}
        o.color = (COLOURS.get(o.name, BOW_COLOUR if o in statics.values() else SKIN)) + (1.0,)
COLL = {k: (build_colliders(k, v) if v is not None else None) for k, v in SETS.items() if k in CONFIGS}
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type = "STUDIO", "OBJECT"
sh.show_cavity, sh.cavity_type = True, "BOTH"
sh.show_backface_culling = False
sh.show_shadows = False
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
scene.world.color = (0.045, 0.045, 0.05)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = 520
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
cd = bpy.data.cameras.new("DOR_ClothCam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("DOR_ClothCam", cd)
scene.collection.objects.link(cam)
scene.camera = cam


def world(obj):
    e = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    out = [obj.matrix_world @ v.co for v in m.vertices]
    m.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return out, tris


VIS_BONE = {}      # vis vertex -> the bone that weighs most on it, for "where" below


def inside(tails, free):
    """Per tail object: free vertices more than 1 mm inside the posed body, the deepest, offsets (mm), and
    where: the bone that weighs most on the skin under each of them (stage E, 2026-11-20)."""
    if not VIS_BONE:
        names = {g.index: g.name for g in vis.vertex_groups}
        VIS_BONE.update({v.index: names[max(v.groups, key=lambda g: g.weight).group] if v.groups else ""
                         for v in vis.data.vertices})
    bV, bT = world(vis)
    tree = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    out = {}
    for n, t in tails.items():
        V, _ = world(t)
        offs, where = [], {}
        for v in (V[i] for i in np.flatnonzero(free[n])):
            hit, normal, face, _ = tree.find_nearest(v)
            offs.append((v - hit).dot(normal) * 1000)
            if offs[-1] < -1:
                bone = VIS_BONE[min(bT[face], key=lambda k: (bV[k] - hit).length)]
                where[bone] = where.get(bone, 0) + 1
        offs = np.array(offs)
        out[n] = {"free_vertices": int(len(offs)), "inside_1mm": int((offs < -1).sum()),
                  "deepest_mm": round(float(-offs.min()), 1) if (offs < 0).any() else 0.0,
                  "off_skin_mm": [round(float(np.percentile(offs, q)), 1) for q in (5, 50, 95)],
                  **({"where": where} if where else {})}
    return out


def render(name, label, config):
    spose, frame, target, d, scale, _ = SHOTS[name]
    # follow the bow: the mean posed displacement of the static bow vertices within 3 cm of the target
    tgt = Vector(target)
    shift, count = Vector(), 0
    for n, s in statics.items():
        posed, _ = world(s)
        for p, q in zip(REST_STATIC[n], posed):
            if (p - tgt).length < 0.03:
                shift += q - p
                count += 1
    shift /= max(1, count)
    dv = Vector(d).normalized()
    cam.location = tgt + shift + dv * 2.0
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = scale
    cd.clip_start, cd.clip_end = 1.7, 4.0
    snap(OUTDIR / config / f"{name}.png")
    print(f"OUT   aimed at {[round(x, 3) for x in tgt + shift]} (target {[round(x, 3) for x in tgt]}, "
          f"{count} bow vertices followed, shift {shift.length * 1000:.0f} mm)")
    done.append({"name": name, "colliders": config, "pose": spose, "frame": scene.frame_current, "label": label})


def snap(path):
    path.parent.mkdir(exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("OUT", path)


# (centre height, frame) in m [mine]; the halfling is 1.064 m tall, the gnome 1.074, the dwarf 1.225 (her
# frame is the halfling's in proportion)
OVERVIEW = {"GNO_F": (0.58, 1.33), "HFL_F": (0.58, 1.33), "DWR_F": (0.67, 1.53)}.get(BODY_TYPE, (0.85, 1.95))


def overview(config):
    """The collider set itself over the body, rest pose, from the front three-quarter and the side."""
    COLL[config].hide_render = False
    set_pose([])
    bpy.context.view_layer.update()
    for name, d in (("colliders-front", (0.35, 1, 0.12)), ("colliders-side", (1, 0.05, 0.08))):
        dv = Vector(d).normalized()
        cam.location = Vector((0, 0, OVERVIEW[0])) + dv * 2.0
        cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        cd.ortho_scale = OVERVIEW[1]
        cd.clip_start, cd.clip_end = 0.5, 4.0
        snap(OUTDIR / config / f"{name}.png")
    COLL[config].hide_render = True


def set_pose(rotations):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location, pb.scale = (0, 0, 0), (1, 1, 1)      # a game-animation pose moves bones too
    if isinstance(rotations, dict):
        anim_poses.apply(rig, rotations)
        return
    for bone, axis, deg in rotations:
        ns["_rotate"](rig, bone, axis, deg)


REST_STATIC = {n: [s.matrix_world @ v.co for v in s.data.vertices] for n, s in statics.items()}
saved = {pb.name: (pb.rotation_mode, pb.matrix_basis.copy()) for pb in rig.pose.bones}
pp = rig.data.pose_position
report, done = {}, []
poses = list(dict.fromkeys(SHOTS[s][0] for s in chosen))
try:
    rig.data.pose_position = "POSE"
    for c in COLL.values():
        if c is not None:
            c.hide_render = True                 # shown only in the overview, so they hide no tail
    for config in CONFIGS:
        if COLL[config] is not None:
            overview(config)
        report[config] = {}
        for pose in poses:
            frames = MOVE_FRAMES if pose == "moves" else FRAMES
            scene.frame_start, scene.frame_end = 1, frames
            scene.frame_set(1)
            if pose == "moves":
                rig.animation_data_create()
                for f in range(1, frames + 1):
                    set_pose(moves_pose(f))
                    for n in MOVE_BONES:
                        rig.pose.bones[n].keyframe_insert("rotation_quaternion", frame=f)
                scene.frame_set(1)
            else:
                set_pose(POSES[pose])
            tails = {n: split(bpy.data.objects[n], True, n + "_Tails") for n in BOWS}
            free = {n: add_cloth(t, COLL[config], frames, n not in SKINNED) for n, t in tails.items()}
            for t in tails.values():
                t.hide_render = False
                t.color = TAIL_COLOUR + (1.0,)
            bpy.context.view_layer.update()
            entry = {}
            if SETS.get(config) is not None:
                caps = posed_capsules(SETS[config])
                entry["clearance"] = {}
                for n, t in tails.items():
                    V, _ = world(t)
                    d = clearance([V[i] for i in np.flatnonzero(free[n])], caps)
                    entry["clearance"][n] = {"inside_collider": int((d < 0).sum()), "within_2mm": int((d < 2).sum()),
                                             "min_mm": round(float(d.min()), 1),
                                             "p5_p50_mm": [round(float(np.percentile(d, q)), 1) for q in (5, 50)]}
            samples = {}
            shot_frames = {}
            for name in chosen:
                if SHOTS[name][0] == pose:
                    shot_frames.setdefault(SHOTS[name][1] or frames, []).append(name)
            for f in range(1, frames + 1):
                scene.frame_set(f)
                if pose == "moves" and (f % 2 == 0 or f in shot_frames):
                    samples[f] = inside(tails, free)
                for name in shot_frames.get(f, []):
                    render(name, SHOTS[name][5], config)
            if pose == "moves":
                entry["phases"] = {}
                for phase, a, z in PHASES:
                    entry["phases"][phase] = {}
                    for n in BOWS:
                        fs = [f for f in samples if a <= f <= z]
                        worst = max(fs, key=lambda f: (samples[f][n]["inside_1mm"], samples[f][n]["deepest_mm"]))
                        entry["phases"][phase][n] = {"worst_frame": worst,
                                                     "inside_1mm": samples[worst][n]["inside_1mm"],
                                                     "deepest_mm": max(samples[f][n]["deepest_mm"] for f in fs),
                                                     "frames_with_any_inside": sum(samples[f][n]["inside_1mm"] > 0 for f in fs),
                                                     "frames_sampled": len(fs)}
                entry["per_frame"] = {f: {n: [s[n]["inside_1mm"], s[n]["deepest_mm"]] + ([s[n]["where"]] if "where" in s[n] else [])
                                          for n in BOWS}
                                      for f, s in sorted(samples.items())}
            else:
                entry.update(inside(tails, free))
            report[config][pose] = entry
            print(f"OUT {config} {pose}: " + json.dumps({k: v for k, v in entry.items() if k != "per_frame"}))
            scene.frame_set(1)
            for t in tails.values():
                bpy.data.objects.remove(t, do_unlink=True)
            if rig.animation_data is not None:
                rig.animation_data_clear()
finally:
    if rig.animation_data is not None:
        rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.rotation_mode, pb.matrix_basis = saved[pb.name]
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
(OUTDIR / "cloth.json").write_bytes(json.dumps({"shots": done, "report": report}, indent=1).encode("utf-8"))
