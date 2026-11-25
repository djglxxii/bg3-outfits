"""Posed review renders of the skinned Dorothy clothes (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py --python tools/render_dorothy_poses.py -- outdir=<dir>
      [shots=<name>,...] [normals=game]

Workbench, one flat colour per piece, on the visible body (the knees and shins masks removed, as in
tools/check_dorothy_outfit_poses.py, whose poses these are). Each shot's camera follows a rest point on a
piece: it aims at that point plus the mean posed displacement of the piece's vertices within 3 cm of it,
and clips everything more than `near` metres in front of it, so a raised arm does not hide the shot.
Writes <outdir>/<shot>.png and <outdir>/shots.json (name, pose, label) for a sheet. The redboot-* shots
(Dorothy's Red Boots, run after tools/skin_dorothy_red_boots.py) and laceboot-* shots (the lace-up boots)
render only when named in shots=. body=HUM_FS renders the Body Type 2 workbench (dorothy-fs.blend): the boot
shots then aim at the same places on the refitted boots and frame 15% wider (the foot is 16% longer).

normals=game draws the meshes with the normals the game shades with (skinlib.GameNormals: rest normals turned by the
blended bone rotations) instead of Blender's, which are recomputed from the bent faces and show slopes in the weights as
lumps the game doesn't draw (references/skinning.md, "Test in poses"). Off by default, so that a sheet can be compared
with Derethee's earlier ones, which were all drawn with Blender's; judge lumps in the cloth with it on.

anim=<LSLib DAE> times=t1,... [anim_tag=run] adds poses sampled from a vanilla animation (tools/anim_poses.py) and,
for each, <tag>-<time>-knee (the back of the left knee, as stride-knee) and <tag>-<time>-legs (Body Type 2 plan
§17, 2026-11-20)."""
import json
import sys
from contextlib import nullcontext
from pathlib import Path

import bmesh
import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ns = {"__name__": "bg3_check_garment"}
exec(open(r"C:\src\Outfits\.claude\skills\bg3-outfit-blender\scripts\check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUTDIR = Path(opts["outdir"]).resolve()
OUTDIR.mkdir(parents=True, exist_ok=True)
MASKED = (15, 36)
COLOURS = {
    "DOR_Stockings": (0.82, 0.82, 0.86), "DOR_StockingBows": (0.75, 0.18, 0.28),
    "DOR_Garters": (0.12, 0.12, 0.14), "DOR_GarterHardware": (0.85, 0.72, 0.30),
    "DOR_Shorts": (0.22, 0.36, 0.62), "DOR_ShortsLace": (0.96, 0.96, 0.92),
    "DOR_Belt": (0.33, 0.20, 0.10), "DOR_BeltLoops": (0.16, 0.27, 0.48), "DOR_Buckle": (0.85, 0.72, 0.30),
    "DOR_Buttons": (0.85, 0.72, 0.30), "DOR_Corset": (0.55, 0.09, 0.11), "DOR_CorsetLace": (0.08, 0.08, 0.08),
    "DOR_Vest": (0.30, 0.21, 0.15), "DOR_VestBows": (0.92, 0.55, 0.12), "DOR_Studs": (0.80, 0.80, 0.82),
}
SKIN = (0.72, 0.55, 0.47)

BODY_TYPE = opts.get("body", "HUM_F")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY_TYPE}_NKD_Body_A_Mesh"]
up, forward, lateral = ns["_axes"](rig)
b = rig.data.bones


def arm_axis(side, toward):
    return (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized().cross(toward).normalized()


POSES = {"rest": []}
POSES.update(ns["_poses"](rig))
POSES.update({
    "arms-up-100": [("Shoulder_L", arm_axis("L", up), 100), ("Shoulder_R", arm_axis("R", up), 100)],
    "arms-forward-90": [("Shoulder_L", arm_axis("L", forward), 90), ("Shoulder_R", arm_axis("R", forward), 90)],
    "arms-back-35": [("Shoulder_L", arm_axis("L", forward), -35), ("Shoulder_R", arm_axis("R", forward), -35)],
    "arms-down-20": [("Shoulder_L", arm_axis("L", up), -20), ("Shoulder_R", arm_axis("R", up), -20)],
    # the spine poses of tools/check_dorothy_outfit_poses.py (added 2026-11-19 for the vest's open fronts)
    "bend-forward-36": [(s, lateral, -12) for s in ("Spine1_M", "Spine2_M", "Chest_M")],
    "twist-36": [(s, up, 12) for s in ("Spine1_M", "Spine2_M", "Chest_M")],
    "side-bend-24": [(s, forward, 8) for s in ("Spine1_M", "Spine2_M", "Chest_M")],
    "crouch": [("Hip_L", lateral, 75), ("Hip_R", lateral, 75), ("Knee_L", lateral, -110), ("Knee_R", lateral, -110)],
    "kneel": [("Hip_L", lateral, 95), ("Knee_L", lateral, -125), ("Hip_R", lateral, -10), ("Knee_R", lateral, -95)],
    # the boots' ankle and toe bends (skinlib.foot_poses), for Dorothy's Red Boots (2026-11-20)
    "ankle-up-25": [("Ankle_L", lateral, 25), ("Ankle_R", lateral, 25)],
    "ankle-down-30": [("Ankle_L", lateral, -30), ("Ankle_R", lateral, -30)],
    "toe-off": [("Ankle_L", lateral, -15), ("Toes_L", lateral, 30), ("Ankle_R", lateral, -15), ("Toes_R", lateral, 30)],
    "toes-up-40": [("Toes_L", lateral, 40), ("Toes_R", lateral, 40)],
    "crouch-ankle": [("Hip_L", lateral, 100), ("Hip_R", lateral, 100), ("Knee_L", lateral, -120),
                     ("Knee_R", lateral, -120), ("Ankle_L", lateral, 25), ("Ankle_R", lateral, 25)],
})

# shot: (pose, followed piece, rest target, direction from target to camera, ortho scale, near, label)
BOW_FRONT, BOW_BACK, BOW = (0.45, 1, 0.3), (0.45, -1, 0.3), (0.17, -0.03, 1.49)
SHOTS = {}
for pose in ("rest", "arms-raised", "arms-up-100", "arms-forward-90", "arms-back-35", "arms-down-20"):
    SHOTS[f"bow-{pose}-front"] = (pose, "DOR_VestBows", BOW, BOW_FRONT, 0.24, 0.30, f"{pose}, front")
    SHOTS[f"bow-{pose}-back"] = (pose, "DOR_VestBows", BOW, BOW_BACK, 0.24, 0.30, f"{pose}, back")
    # The half-orc, stage E (2026-11-23): her right shoulder tails, skinned, touch each other with the arms up.
    # The right bow, mirrored; rendered only when named in shots=.
    _m = lambda v: (-v[0],) + tuple(v[1:])
    SHOTS[f"bowR-{pose}-front"] = (pose, "DOR_VestBows", _m(BOW), _m(BOW_FRONT), 0.24, 0.30, f"{pose}, right bow front")
    SHOTS[f"bowR-{pose}-back"] = (pose, "DOR_VestBows", _m(BOW), _m(BOW_BACK), 0.24, 0.30, f"{pose}, right bow back")
# ribbon revision (2026-11-19): the left thigh bow's hanging tails from the front-outer side, followed at the knot
THIGH, THIGH_SIDE = (0.108, 0.042, 0.70), (1, 0.7, 0.15)
for pose in ("rest", "walk", "stride", "sit", "crouch", "kneel"):
    SHOTS[f"thighbow-{pose}"] = (pose, "DOR_StockingBows", THIGH, THIGH_SIDE, 0.40, 0.30, f"{pose}: left thigh bow")
# open fronts (2026-11-19): the left vest front, which hangs off the bust, from the front-outer side
VEST, VEST_SIDE = (0.11, 0.12, 1.30), (1, 0.85, 0.1)
for pose in ("rest", "walk", "sit", "arms-down-20", "arms-forward-90", "bend-forward-36", "twist-36", "side-bend-24"):
    SHOTS[f"vestfront-{pose}"] = (pose, "DOR_Vest", VEST, VEST_SIDE, 0.36, 0.12, f"{pose}: left vest front")
# The dwarf, stage D (2026-11-23): the vest's lower front corner with its studs, where her sprint and the bends fold
# it, and the back of the right armhole, which her arm presses when it hangs or swings back.
VEST_CORNER = (0.121, 0.125, 1.27)
for pose in ("rest", "bend-forward-36", "twist-36", "side-bend-24"):
    SHOTS[f"vestcorner-{pose}"] = (pose, "DOR_Vest", VEST_CORNER, (0.7, 1, -0.15), 0.16, 0.10,
                                   f"{pose}: left vest corner and studs")
# The half-orc, stage D (2026-11-23): arms-raised too, where her vest folds at the back of the right armhole.
for pose in ("rest", "arms-back-35", "arms-down-20", "arms-raised"):
    SHOTS[f"{pose}-armpit-back"] = (pose, "DOR_Vest", (-0.146, -0.04, 1.379), (-0.25, -1, 0.05), 0.30, 0.40,
                                    f"{pose}: right armpit from behind")
for pose in ("rest", "twist-36", "bend-forward-36"):
    SHOTS[f"{pose}-buckle"] = (pose, "DOR_Buckle", (0.0, 0.132, 1.215), (0.0, 1, 0.1), 0.12, 0.10, f"{pose}: buckle")
SHOTS.update({
    "sit-hip":("sit", "DOR_Shorts", (-0.13, 0.08, 1.02), (-0.55, 1, 0.45), 0.42, 0.5, "sit: right hip crease"),
    "crouch-hip": ("crouch", "DOR_Shorts", (-0.13, 0.08, 1.02), (-0.55, 1, 0.45), 0.42, 0.5,
                   "crouch: right hip crease"),
    "kneel-front": ("kneel", "DOR_Shorts", (0.0, 0.08, 0.97), (0.25, 1, 0.35), 0.50, 0.6, "kneel: front"),
    "stride-knee": ("stride", "DOR_Stockings", (0.07, -0.06, 0.58), (0.35, -1, 0.1), 0.34, 0.3,
                    "stride: back of left knee"),
    "arms-forward-90-armpit": ("arms-forward-90", "DOR_Vest", (0.13, 0.04, 1.44), (0.75, 0.35, -0.55), 0.34, 0.25,
                               "arms-forward-90: left armpit"),
    "walk-legs": ("walk", "DOR_Shorts", (0.0, 0.0, 0.80), (0.8, 0.6, 0.1), 1.0, 0.8, "walk: three-quarter"),
    # v3 fold pass (2026-11-19): the fold relief where stride bends it, under the seat of the leg that goes back
    # and in the front hip crease of the leg that goes forward.
    "stride-seat": ("stride", "DOR_Shorts", (-0.05, -0.08, 0.95), (-0.35, -1, -0.15), 0.34, 0.4,
                    "stride: under the right seat"),
    "stride-hip": ("stride", "DOR_Shorts", (0.08, 0.09, 1.0), (0.5, 1, 0.3), 0.34, 0.4, "stride: left hip crease"),
    # Body Type 2, stage D (2026-11-20): the crotch, from in front and below, where the leg panels cross in the
    # pelvis poses on Body Type 2, and the cleavage, where the cup-seam cord crossed the panel in bend-forward.
    "pelvis-twist-crotch": ("pelvis-twist", "DOR_Shorts", (0.0, -0.01, 0.935), (0.0, 0.55, -1), 0.20, 0.12,
                            "pelvis-twist: crotch from below"),
    "contrapposto-crotch": ("contrapposto", "DOR_Shorts", (0.0, -0.01, 0.935), (0.0, 0.55, -1), 0.20, 0.12,
                            "contrapposto: crotch from below"),
    "bend-forward-36-cleavage": ("bend-forward-36", "DOR_Corset", (0.0, 0.15, 1.34), (0.0, 1, 0.35), 0.26, 0.2,
                                 "bend-forward-36: cleavage"),
})
for _pose in ("rest", "walk"):           # stride-seat's view in the poses around it (stage D)
    SHOTS[f"{_pose}-seat"] = (_pose, "DOR_Shorts", (-0.05, -0.08, 0.95), (-0.35, -1, -0.15), 0.34, 0.4,
                              f"{_pose}: under the right seat")
# Dorothy's Red Boots (2026-11-20): the left boot from the outer side, its instep from the front, and the back
# of its collar where a deep knee bend brings the calf and thigh down onto it. They render only when asked
# for (shots=redboot-...), with the boots shown and the body's feet masked as the boots mask them.
# The lace-up boots (Body Type 2, 2026-11-20): the same three views.
RED_BOOTS = ("DOR_RedBootUpper", "DOR_RedBootSole")
LACE_BOOTS = ("DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces")
# Rest targets (side, instep, collar) per body. Body Type 2's are Body Type 1's carried by the refit
# (tools/refit_to_body.py), read off the refitted uppers' nearest vertices.
BOOT_TARGETS = {
    "HUM_F": {"redboot": ((0.10, 0.0, 0.13), (0.11, 0.03, 0.13), (0.095, -0.12, 0.29)),
              "laceboot": ((0.10, 0.0, 0.11), (0.11, 0.04, 0.12), (0.095, -0.11, 0.19))},
    "HUM_FS": {"redboot": ((0.115, 0.020, 0.147), (0.126, 0.051, 0.147), (0.103, -0.115, 0.304)),
               "laceboot": ((0.112, 0.019, 0.121), (0.124, 0.063, 0.130), (0.109, -0.107, 0.207))},
    # The gnome female (gnome plan §9, 2026-11-21): the same, with the offset off the vertex x0.6 as the heights.
    "GNO_F": {"redboot": ((0.092, 0.036, 0.078), (0.103, 0.057, 0.078), (0.097, -0.054, 0.162)),
              "laceboot": ((0.096, 0.042, 0.074), (0.104, 0.065, 0.077), (0.091, -0.060, 0.116))},
    # The halfling female (halfling plan stage D, 2026-11-22): carried the same way onto her refitted uppers.
    "HFL_F": {"redboot": ((0.094, 0.031, 0.078), (0.104, 0.060, 0.078), (0.076, -0.060, 0.166)),
              "laceboot": ((0.094, 0.035, 0.069), (0.104, 0.071, 0.073), (0.091, -0.064, 0.115))},
    # The dwarf female (dwarf plan stage D, 2026-11-23): carried the same way, with the offset's height x0.72 as hers.
    "DWR_F": {"redboot": ((0.118, 0.019, 0.111), (0.136, 0.044, 0.114), (0.110, -0.106, 0.208)),
              "laceboot": ((0.121, 0.016, 0.100), (0.140, 0.049, 0.109), (0.112, -0.106, 0.148))},
}["HUM_FS" if BODY_TYPE == "HRC_F" else BODY_TYPE]   # the half-orc wears Body Type 2's boots (half-orc plan, answer 2)
K = {"HUM_FS": 1.15, "HRC_F": 1.15, "GNO_F": 0.85, "HFL_F": 0.85, "DWR_F": 1.1}.get(BODY_TYPE, 1.0)    # the boot shots' frame, with the foot's length
for kind, upper, what in (("redboot", "DOR_RedBootUpper", "red boot"), ("laceboot", "DOR_BootUpper", "lace-up")):
    side, instep, collar = BOOT_TARGETS[kind]
    for pose in ("rest", "walk", "stride", "sit", "ankle-up-25", "ankle-down-30", "toe-off", "toes-up-40",
                 "crouch-ankle", "kneel"):
        SHOTS[f"{kind}-{pose}-side"] = (pose, upper, side, (1, 0.15, 0.1), 0.42 * K, 0.25, f"{pose}: left {what}")
    for pose in ("rest", "ankle-up-25", "crouch-ankle"):
        SHOTS[f"{kind}-{pose}-instep"] = (pose, upper, instep, (0.8, 0.9, 0.5), 0.16 * K, 0.15,
                                          f"{pose}: left instep")
    for pose in ("crouch-ankle", "kneel"):
        SHOTS[f"{kind}-{pose}-collar"] = (pose, upper, collar, (0.6, -1, 0.3), 0.30 * K, 0.25,
                                          f"{pose}: back of the left collar")
# The stocking's hem over the bare foot (gnome plan, stage C1, 2026-11-21): the front of each ankle from the inner
# and the outer side, where the body's own mask boundary must stay under the hem (tools/lower_stocking_hem.py).
# A Body Type 1 point, carried to the refitted stocking on other bodies like the other clothes targets.
HEM_TARGET = (0.10, 0.03, 0.10)


def hem_shots(pose):
    for s in "LR":
        m = 1 if s == "L" else -1
        for view, d in (("inner", (-0.8 * m, 0.9, 0.35)), ("outer", (0.8 * m, 0.9, 0.35))):
            SHOTS[f"hem-{pose}-{view}-{s}"] = (pose, "DOR_Stockings", (HEM_TARGET[0] * m, *HEM_TARGET[1:]), d,
                                               0.14 * K, 0.15, f"{pose}: {s} hem, {view} side")


for _pose in ("rest", "ankle-up-25", "ankle-down-30"):
    hem_shots(_pose)
if "anim" in opts:
    sys.path.insert(0, str(Path(r"C:\src\Outfits") / "tools"))
    import anim_poses
    _skel, _anim = anim_poses.Skeleton(BODY_TYPE), anim_poses.Animation(Path(opts["anim"]))
    _tag = opts.get("anim_tag", "anim")
    for _t in map(float, opts["times"].split(",")):
        _pose = f"{_tag}-{_t:.2f}"
        POSES[_pose] = anim_poses.world_deltas(_skel, _anim, _t)
        SHOTS[f"{_pose}-knee"] = (_pose, "DOR_Stockings", (0.07, -0.06, 0.58), (0.35, -1, 0.1), 0.34, 0.3,
                                  f"{_pose}: back of left knee")
        # The gnome, stage D (2026-11-21): her own loops move the shoulder blades and swing the arms against the
        # torso, so the shoulder bows, the vest front, the side under the arm and the crotch get shots too.
        SHOTS[f"bow-{_pose}-front"] = (_pose, "DOR_VestBows", BOW, BOW_FRONT, 0.24, 0.30, f"{_pose}, bow front")
        SHOTS[f"bow-{_pose}-back"] = (_pose, "DOR_VestBows", BOW, BOW_BACK, 0.24, 0.30, f"{_pose}, bow back")
        SHOTS[f"vestfront-{_pose}"] = (_pose, "DOR_Vest", VEST, VEST_SIDE, 0.36, 0.12, f"{_pose}: left vest front")
        SHOTS[f"{_pose}-side"] = (_pose, "DOR_Vest", (-0.15, -0.02, 1.38), (-1, 0.1, -0.25), 0.30, 0.10,
                                  f"{_pose}: right side under the arm")
        SHOTS[f"{_pose}-crotch"] = (_pose, "DOR_Shorts", (0.0, -0.01, 0.935), (0.0, 0.55, -1), 0.20, 0.12,
                                    f"{_pose}: crotch from below")
        # The dwarf, stage D (2026-11-23): her hanging arm presses the vest's back armhole, and the buckle.
        SHOTS[f"{_pose}-armpit-back"] = (_pose, "DOR_Vest", (-0.146, -0.04, 1.379), (-0.25, -1, 0.05), 0.30, 0.40,
                                         f"{_pose}: right armpit from behind")
        SHOTS[f"{_pose}-buckle"] = (_pose, "DOR_Buckle", (0.0, 0.132, 1.215), (0.0, 1, 0.1), 0.12, 0.10,
                                    f"{_pose}: buckle")
        SHOTS[f"vestcorner-{_pose}"] = (_pose, "DOR_Vest", VEST_CORNER, (0.7, 1, -0.15), 0.16, 0.10,
                                        f"{_pose}: left vest corner and studs")
        SHOTS[f"vestcornerside-{_pose}"] = (_pose, "DOR_Vest", VEST_CORNER, (1, 0.25, -0.35), 0.16, 0.10,
                                            f"{_pose}: left vest corner from the side, below the arm")
        SHOTS[f"{_pose}-legs"] = (_pose, "DOR_Stockings", (0.07, -0.06, 0.58), (1, -0.25, 0.1), 1.0, 0.8,
                                  f"{_pose}: left side")
        hem_shots(_pose)
        for _v, _d in (("back", (0, -1, 0.3)), ("inner", (-0.7, -1, 0.15)), ("outer", (1, -0.7, 0.15)),
                       ("below", (0.1, -1, -0.6))):
            SHOTS[f"{_pose}-knee-{_v}"] = (_pose, "DOR_Stockings", (0.07, -0.06, 0.58), _d, 0.20, 0.25,
                                           f"{_pose}: back of left knee, {_v}")
        for _kind, _upper, _what in (("redboot", "DOR_RedBootUpper", "red boot"), ("laceboot", "DOR_BootUpper", "lace-up")):
            _side, _instep, _collar = BOOT_TARGETS[_kind]       # the boots in game frames (gnome plan §9)
            for _s in "LR":
                _m = 1 if _s == "L" else -1
                _p = lambda t: (t[0] * _m, t[1], t[2])
                SHOTS[f"{_kind}-{_pose}-side-{_s}"] = (_pose, _upper, _p(_side), (_m, 0.15, 0.1), 0.42 * K, 0.25,
                                                       f"{_pose}: {_s} {_what}")
                SHOTS[f"{_kind}-{_pose}-instep-{_s}"] = (_pose, _upper, _p(_instep), (0.8 * _m, 0.9, 0.5), 0.16 * K, 0.15,
                                                         f"{_pose}: {_s} instep")
                SHOTS[f"{_kind}-{_pose}-collar-{_s}"] = (_pose, _upper, _p(_collar), (0.6 * _m, -1, 0.3), 0.30 * K, 0.25,
                                                         f"{_pose}: back of the {_s} collar")
chosen = opts["shots"].split(",") if "shots" in opts else [s for s in SHOTS
                                                          if not s.startswith(("redboot-", "laceboot-", "hem-", "bowR-"))]
if any(SHOTS[s][1] in RED_BOOTS for s in chosen):
    COLOURS.update({"DOR_RedBootUpper": (0.55, 0.06, 0.07), "DOR_RedBootSole": (0.06, 0.06, 0.06)})
if any(SHOTS[s][1] in LACE_BOOTS for s in chosen):
    COLOURS.update({"DOR_BootUpper": (0.36, 0.22, 0.14), "DOR_BootSole": (0.30, 0.25, 0.20),
                    "DOR_BootFacings": (0.24, 0.14, 0.09), "DOR_BootEyelets": (0.85, 0.72, 0.30),
                    "DOR_BootLaces": (0.07, 0.07, 0.07)})
if any(SHOTS[s][1] in RED_BOOTS + LACE_BOOTS for s in chosen):
    MASKED += (150,)                                  # the boots' `feet` mask

# the visible body: a deforming copy without the masked faces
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

scene = bpy.context.scene
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in COLOURS and o is not vis
        o.color = (COLOURS.get(o.name, SKIN)) + (1.0,)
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
cd = bpy.data.cameras.new("DOR_PoseCam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("DOR_PoseCam", cd)
scene.collection.objects.link(cam)
scene.camera = cam

REST = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices]
        for n in {s[1] for s in SHOTS.values()} if n in bpy.data.objects}
if BODY_TYPE != "HUM_F":
    # Body Type 2 plan, stage D (2026-11-20): the clothes' rest targets are Body Type 1 points. Each is carried
    # to the same place on the refitted piece: its nearest vertex on the piece in the Body Type 1 workbench
    # (source=, the same mesh), that vertex here, plus the same offset.
    clothes = sorted({SHOTS[s][1] for s in chosen} - set(RED_BOOTS + LACE_BOOTS))
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(Path(opts.get("source", r"C:\src\Outfits\reference\game\workbench\dorothy.blend"))),
                                 link=False) as (_, into):
        into.objects = list(clothes)             # a copy: the loader fills the list it is given with objects
    src = {n: [o.matrix_world @ v.co for v in o.data.vertices] for n, o in zip(clothes, into.objects)}
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    # The dwarf takes Body Type 2's 1.25: her corset's side seam is 285 mm round from the front (Body Type 2: 283).
    KC = {"GNO_F": 1.0, "HFL_F": 1.1}.get(BODY_TYPE, 1.25)   # the clothes' frame and near clip, wider: Body Type 2's torso and
                                 # thighs are x1.2-1.35 Body Type 1's (body-type-2-plan.md §12); the gnome's torso is
                                 # as wide as Body Type 1's and shorter, so her frames stay; the halfling's is
                                 # fuller (her corset's side seam 241 mm round from the front, the gnome's 211) [mine]
    for s in chosen:
        pose, follow, target, d, scale, near, label = SHOTS[s]
        if follow in src:
            t = Vector(target)
            i = min(range(len(src[follow])), key=lambda k: (src[follow][k] - t).length)
            SHOTS[s] = (pose, follow, tuple(REST[follow][i] + (t - src[follow][i])), d, scale * KC, near * KC, label)
GAME_NORMALS = opts.get("normals", "blender") == "game"
shading = sl.GameNormals(rig)
saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy()) for pb in rig.pose.bones}
pp = rig.data.pose_position
done = []
try:
    rig.data.pose_position = "POSE"
    for name in chosen:
        pose, follow, target, d, scale, near, label = SHOTS[name]
        for n in RED_BOOTS + LACE_BOOTS:            # only the shot's own boots (both pairs carry the feet mask)
            if n in bpy.data.objects and n in COLOURS:
                bpy.data.objects[n].hide_render = not (n in RED_BOOTS) == (follow in RED_BOOTS) or                     follow not in RED_BOOTS + LACE_BOOTS
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
        if isinstance(POSES[pose], dict):              # sampled from a game animation
            anim_poses.apply(rig, POSES[pose])
        else:
            for bone, axis, deg in POSES[pose]:
                ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        o = bpy.data.objects[follow]
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = e.to_mesh()
        posed = [o.matrix_world @ v.co for v in m.vertices]
        e.to_mesh_clear()
        tgt = Vector(target)
        idx = [i for i, p in enumerate(REST[follow]) if (p - tgt).length < 0.03]
        shift = sum((posed[i] - REST[follow][i] for i in idx), Vector()) / max(1, len(idx))
        dv = Vector(d).normalized()
        if "turn" in opts:
            # turn=<bone>: the view turns with that bone from rest to the pose. The dwarf's sprint pitches her torso
            # far forward (dwarf plan stage D, 2026-11-23), and a fixed front view then looks down onto her chest.
            pb = rig.pose.bones[opts["turn"]]
            dv = ((rig.matrix_world @ pb.matrix).to_quaternion()
                  @ (rig.matrix_world @ pb.bone.matrix_local).to_quaternion().inverted()) @ dv
        cam.location = tgt + shift + dv * 2.0
        cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        cd.ortho_scale = scale
        cd.clip_start, cd.clip_end = 2.0 - near, 4.0
        scene.render.filepath = str(OUTDIR / f"{name}.png")
        drawn = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
        with shading.shown(drawn) if GAME_NORMALS else nullcontext():
            bpy.ops.render.render(write_still=True)
        done.append({"name": name, "pose": pose, "label": label})
        print("OUT", scene.render.filepath, f"target {tuple(round(c, 3) for c in tgt)}, {len(idx)} vertices near it, "
              f"shift {tuple(round(c, 3) for c in shift)}")
finally:
    for pb in rig.pose.bones:
        pb.rotation_mode, pb.rotation_quaternion, pb.location = saved[pb.name]
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
(OUTDIR / "shots.json").write_text(json.dumps(done, indent=1), encoding="utf-8")
