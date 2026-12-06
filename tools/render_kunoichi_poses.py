"""Kunoichi stage 4: posed review shots of the three items, with the game's normals (scripts/poserender.py). Never saves.

Run after tools/skin_kunoichi.py in the same Blender session (or on a workbench saved with its weights):

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/render_kunoichi_poses.py -- frames=run@0.3,sprint@0.4,... [shots=front,back,left,right,hips,...]
      [out=<folder>] [sheet=<png>] [cols=6] [rig=ELF_F] [hide=KN_Fan,KN_FanCord]

frames: synthetic pose names (skinlib's standard, body, foot and upper poses) or <loop>@<seconds> from the game's loops
(the tags of tools/check_kunoichi_poses.py). The body's faces in the regions the footwear masks are removed first, as in
game. Colours as the clay sheets (tools/refpack_clay.py, KN_CLAY).
"""
import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc  # noqa: E402
import meshlib as ml  # noqa: E402
import poserender as pr  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUT = ROOT / opts.get("out", "reference/game/workbench/build-kunoichi-poses")   # relative to the repository, not Blender's folder
FRAMES = opts.get("frames", "run@0.3").split(",")
SHOTS = opts.get("shots", "front,back,left,right").split(",")
RIG = opts.get("rig", "HUM_F")      # rig=ELF_F: the elves' own idle, walk, run and sprint (as tools/check_kunoichi_poses.py)
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
RED, WHITE, WOOD = (0.62, 0.08, 0.07), (0.86, 0.85, 0.82), (0.40, 0.22, 0.12)
COL = {"KN_Top": RED, "KN_Skirt": RED, "KN_TopBands": WHITE, "KN_TopBow": WHITE, "KN_TopCords": RED, "KN_Sash": WHITE,
       "KN_Brief": WHITE, "KN_Fan": WOOD, "KN_FanCord": WHITE, "KN_Headband": RED,
       "KN_HeadbandTails": RED, "KN_Legging": RED, "KN_LegPiping": WHITE, "KN_Sandals": WHITE, "KN_FootSkin": pr.SKIN}
for n in filter(None, opts.get("hide", "").split(",")):     # hide=KN_Fan,KN_FanCord: a piece left out of every shot
    COL.pop(n)
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
codes = ml.body_region_codes(body, 150)
gone = {i for i, c in enumerate(codes) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in gone for v in f.verts)], context="FACES")
bm.to_mesh(body.data)
bm.free()

skel = anim_poses.Skeleton("HUM_F")
synthetic = {}
for f in (sl.standard_poses, sl.body_poses, sl.foot_poses, sl.upper_poses):
    synthetic.update(f(rig))


def pose(name):
    if "@" not in name:
        return synthetic[name]
    tag, t = name.split("@")
    f = (ROOT / f"reference/game/anims/{RIG}_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS else
         cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[tag]}.dae")
    return anim_poses.world_deltas(skel, anim_poses.Animation(f), float(t))


VIEWS = {  # name: (piece followed, rest target, direction, ortho scale, near)
    "front": ("KN_Skirt", (0, 0, .95), (.25, 1, .05), 1.9, 4.0),
    "back": ("KN_Skirt", (0, 0, .95), (-.25, -1, .05), 1.9, 4.0),
    "left": ("KN_Skirt", (0, 0, .95), (1, .15, .05), 1.9, 4.0),
    "right": ("KN_Skirt", (0, 0, .95), (-1, .15, .05), 1.9, 4.0),
    "hips": ("KN_Skirt", (0, .05, .90), (.5, 1, .1), .75, 4.0),
    "hips-back": ("KN_Skirt", (0, -.05, .95), (-.4, -1, .1), .75, 4.0),
    "hips-side": ("KN_Skirt", (.18, 0, .90), (1, .1, .05), .75, 4.0),
    "seat-above": ("KN_Skirt", (0, -.08, .90), (.1, -1, .65), .55, 4.0),   # the game's camera behind and above her (sneak, 2026-12-06)
    "top": ("KN_Top", (0, .05, 1.42), (.4, 1, .05), .55, 4.0),
    "top-above": ("KN_Top", (0, .05, 1.42), (.3, 1, .9), .55, 4.0),     # for loops that pitch the torso forward
    "top-hem": ("KN_Top", (0, .12, 1.29), (.2, 1, -.6), .22, 4.0),        # the wrap's front hem, from below
    "top-back": ("KN_TopBands", (0, -.06, 1.40), (-.3, -1, .05), .55, 4.0),
    "top-side": ("KN_TopCords", (.13, 0, 1.33), (1, -.2, .05), .45, 4.0),
    "head-back": ("KN_HeadbandTails", (0, -.11, 1.60), (-.4, -1, .05), .50, 4.0),
    "knot": ("KN_HeadbandTails", (0, -.11, 1.68), (-.3, -1, .05), .16, 4.0),
    "knot-side": ("KN_HeadbandTails", (0, -.11, 1.68), (1, -.25, .05), .16, 4.0),
    "fan": ("KN_Fan", (0, -.13, 1.08), (-.6, -1, .1), .55, 4.0),
    "fan-side": ("KN_Fan", (0, -.13, 1.08), (1, -.2, .05), .55, 4.0),
    "hip-knot": ("KN_FanCord", (.07, -.12, 1.09), (.35, -1, .05), .16, 4.0),        # the hip cord's knot and tails, her back left
    "fan-above": ("KN_Fan", (0, -.13, 1.12), (.05, -.35, 1), .22, 4.0),        # the hip cord over the fan's guards, from above
    "hip-knot-side": ("KN_FanCord", (.07, -.12, 1.09), (1, -.3, .05), .16, 4.0),
    "feet": ("KN_Sandals", (.09, .03, .06), (.6, 1, .35), .50, 4.0),
    "legs": ("KN_Legging", (0, 0, .45), (.4, 1, .05), 1.0, 4.0),
    "legs-back": ("KN_Legging", (0, 0, .45), (-.4, -1, .05), 1.0, 4.0),
}
shots = {}
if "list" in opts:          # explicit frame:view pairs, e.g. list=run@0.3:hips,sneak@10.7:head-back
    FRAMES = []
    for item in opts["list"].split(","):
        fr, v = item.rsplit(":", 1)
        follow, tgt, d, sc, near = VIEWS[v]
        shots[f"{fr.replace('@', '-')}-{v}"] = pr.Shot(fr, follow, tgt, d, sc, near, f"{fr}: {v}")
if "rest" in FRAMES or "rest" in opts.get("list", ""):
    synthetic["rest"] = []
for fr in FRAMES:
    for v in SHOTS:
        follow, tgt, d, sc, near = VIEWS[v]
        shots[f"{fr.replace('@', '-')}-{v}"] = pr.Shot(fr, follow, tgt, d, sc, near, f"{fr}: {v}")
pr.render(rig, body, COL, shots, pose, OUT)
print("OUT rendered", OUT, len(shots), flush=True)
if "sheet" in opts:
    try:
        pr.compose(OUT, opts["sheet"], cols=int(opts.get("cols", 6)))
    except ImportError:
        print("OUT compose with the system Python: PIL is not in Blender's", flush=True)
