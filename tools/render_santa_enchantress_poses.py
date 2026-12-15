"""Santa's Enchantress stage 4: posed review shots of the skirt (a copy of tools/render_kunoichi_poses.py), with the game's normals (scripts/poserender.py). Never saves.

Run after tools/skin_santa_enchantress_skirt.py in the same Blender session (or on a workbench saved with its weights):

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/render_santa_enchantress_poses.py -- frames=run@0.3,sprint@0.4,... [shots=front,back,left,right,hips,...]
      [out=<folder>] [sheet=<png>] [cols=6] [rig=ELF_F] [hide=SE_SkirtFurCards]

frames: synthetic pose names (skinlib's standard, body, foot and upper poses) or <loop>@<seconds> from the game's loops
(the tags of tools/check_santa_enchantress_poses.py). No body region is masked yet (the boots item will mask the feet), as in
game. Colours as the clay sheets (dye colours, roughly).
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
OUT = ROOT / opts.get("out", "reference/game/workbench/build-santa-enchantress-poses")   # relative to the repository, not Blender's folder
FRAMES = opts.get("frames", "run@0.3").split(",")
SHOTS = opts.get("shots", "front,back,left,right").split(",")
RIG = opts.get("rig", "HUM_F")      # rig=ELF_F: the elves' own idle, walk, run and sprint (as tools/check_santa_enchantress_poses.py)
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
RED, WHITE, BLACK, GOLD = (0.55, 0.05, 0.06), (0.88, 0.87, 0.84), (0.05, 0.05, 0.05), (0.75, 0.55, 0.15)
COL = {"SE_Skirt": RED, "SE_SkirtFur": WHITE, "SE_SkirtFurCards": WHITE, "SE_SkirtPom": WHITE, "SE_SkirtBow": RED,
       "SE_SkirtBell": GOLD, "SE_BeltLoops": RED}
for n in filter(None, opts.get("hide", "").split(",")):
    COL.pop(n)
for n in filter(None, opts.get("add", "").split(",")):     # add=PULL_...: another skinned piece in the shots (a baseline)
    COL[n] = RED
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
codes = ml.body_region_codes(body, 150)
gone = {i for i, c in enumerate(codes) if any(abs(c - h) <= 2.5 for h in ())}   # no masks yet: the boots come later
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
    "front": ("SE_Skirt", (0, 0, .95), (.25, 1, .05), 1.2, 4.0),
    "back": ("SE_Skirt", (0, 0, .95), (-.25, -1, .05), 1.2, 4.0),
    "hem-back": ("SE_Skirt", (0, -.10, .88), (0, -1, -.15), .45, 4.0),
    "hem-back-left": ("SE_Skirt", (.11, -.13, .87), (.55, -1, -.1), .22, 4.0),
    "hem-back-right": ("SE_Skirt", (-.11, -.13, .87), (-.55, -1, -.1), .22, 4.0),
    "hem-below": ("SE_Skirt", (0, -.08, .86), (0, -.7, -1), .45, 4.0),
    "hips-front": ("SE_Skirt", (0, .08, 1.0), (.3, 1, .05), .45, 4.0),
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
