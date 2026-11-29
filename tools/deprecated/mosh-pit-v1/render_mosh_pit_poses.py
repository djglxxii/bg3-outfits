"""Posed review shots of the skinned Mosh Pit Wraps and Glove item (stage 4), with the game's normals. Never saves.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      [--python tools/skin_mosh_pit_wraps.py] --python tools/render_mosh_pit_poses.py -- outdir=<dir> [shots=a,b,...]
  python tools/render_mosh_pit_poses.py --compose <dir> <sheet.png>

The poses are tools/check_mosh_pit_wraps_poses.py's: skinlib's synthetic sets, and game frames named <loop>-<t>
(tools/anim_poses.py, the same loop files). Each shot follows a rest point on a piece (poserender.Shot); the pictures
read as photos do (flipped: the workbench is mirror-handed, her right arm at -x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import poserender as pr  # noqa: E402

if "--compose" in sys.argv:
    i = sys.argv.index("--compose")
    pr.compose(sys.argv[i + 1], sys.argv[i + 2])
    sys.exit(0)

import bpy  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01",
             sprint="LOCO_Sprint_F_Combat_01")
COLOURS = {"MP_ThighTapes": (0.86, 0.82, 0.72), "MP_CrossWrap": (0.80, 0.76, 0.66), "MP_ArmStrap": (0.22, 0.20, 0.19),
           "MP_ArmBuckle": (0.74, 0.74, 0.77), "MP_ArmWrap": (0.45, 0.42, 0.40), "MP_Bracer": (0.20, 0.19, 0.19),
           "MP_BracerRing": (0.60, 0.51, 0.36), "MP_Glove": (0.24, 0.23, 0.23),
           "MP_CropTop": (0.16, 0.18, 0.24), "MP_Cutoffs": (0.30, 0.38, 0.52)}
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
POSES = {"rest": []}
for f in (sl.standard_poses, sl.body_poses, sl.upper_poses, sl.wrist_poses, sl.hand_poses):
    POSES.update(f(rig))
skel = anim_poses.Skeleton("HUM_F")
_anims = {}


def pose(name):
    if name in POSES:
        return POSES[name]
    tag, t = name.rsplit("-", 1)
    if tag not in _anims:
        _anims[tag] = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae"
                                           if tag in LOOPS else cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[tag]}.dae")
    return anim_poses.world_deltas(skel, _anims[tag], float(t))


S = pr.Shot
J = {b: rig.matrix_world @ rig.data.bones[b].head_local for b in (
    "Elbow_L", "Elbow_R", "Wrist_L", "Wrist_R", "MiddleFinger1_R")}
EL = tuple(J["Elbow_L"])                                         # the left elbow, under the striped wrap
STRAP = (-0.398, -0.047, 1.306)                                  # the strap's middle (its bounds)
HAND = tuple(J["Wrist_R"] + (J["MiddleFinger1_R"] - J["Wrist_R"]).normalized() * 0.055)
BRACER_END = tuple(J["Wrist_L"] + (J["Elbow_L"] - J["Wrist_L"]).normalized() * 0.01)
CROSS = (-0.10, 0.0, 0.75)                                       # the crossed wrap, right thigh
ARM_TOP = (0.26, 0.0, 1.36)                                      # the wrap's top against the crop top (praying)
OUT, FRONT, BACK, BELOW = (1, 0, 0), (0, 1, 0.3), (0, -1, 0), (0, 0, -1)
ROUT = (-1, 0, 0)                                                # the right arm's outside; OUT is the right palm's side
# The frames are the loop check's worst (projects/mosh-pit-wraps/review/stage4-wraps-poses.json). The palm and below views take
# near=None (clipped just in front of the glove: a posed hand isn't cut open, and the thigh in front of the palm is).
SHOTS = {
    # Row 1: the left elbow, in the frames with the most wrap crossings (self and body): run, inspect, flowers.
    "run-elbow-out": S("run-0.70", "MP_ArmWrap", EL, OUT, 0.24, 0.30, "run 0.7 s: left elbow, outside"),
    "run-elbow-front": S("run-0.70", "MP_ArmWrap", EL, FRONT, 0.24, 0.40, "run 0.7 s: left elbow, front"),
    "inspect-elbow-out": S("inspect-11.50", "MP_ArmWrap", EL, OUT, 0.24, 0.30, "inspect 11.5 s: left elbow, outside"),
    "inspect-elbow-front": S("inspect-11.50", "MP_ArmWrap", EL, FRONT, 0.24, 0.40, "inspect 11.5 s: left elbow, front"),
    "flowers-elbow-out": S("flowers-17.90", "MP_ArmWrap", EL, OUT, 0.24, 0.30, "flowers 17.9 s: left elbow, outside"),
    "flowers-elbow-front": S("flowers-17.90", "MP_ArmWrap", EL, FRONT, 0.24, 0.40, "flowers 17.9 s: left elbow, front"),
    # Row 2: the glove, crossing the body the most (sneak 6.3, jump 0.5), skin out the most (inspect 6.4, 3.4 mm),
    # stretched the most (corpse 0.6, 3.8x at the thumb's root).
    "sneak-glove-out": S("sneak-6.30", "MP_Glove", HAND, ROUT, 0.16, 0.08, "sneak 6.3 s: glove, outside"),
    "sneak-glove-palm": S("sneak-6.30", "MP_Glove", HAND, OUT, 0.16, None, "sneak 6.3 s: glove, palm side"),
    "jump-glove-out": S("jump-0.50", "MP_Glove", HAND, ROUT, 0.16, 0.08, "jump 0.5 s: glove, outside"),
    "jump-glove-below": S("jump-0.50", "MP_Glove", HAND, BELOW, 0.16, None, "jump 0.5 s: glove, below"),
    "inspect-glove-palm": S("inspect-6.40", "MP_Glove", HAND, OUT, 0.16, None, "inspect 6.4 s: glove, palm side"),
    "corpse-glove-front": S("corpse-0.60", "MP_Glove", HAND, FRONT, 0.16, 0.08, "corpse 0.6 s: glove, front"),
    # Row 3: the right strap's top edge in the crook (run) and its worst stretch (landing); the bracer's hand end; the
    # wrap's top against the crop top; the crossed wrap in the crouch.
    "run-strap-front": S("run-0.70", "MP_ArmStrap", STRAP, FRONT, 0.16, 0.10, "run 0.7 s: strap, front"),
    "run-strap-out": S("run-0.70", "MP_ArmStrap", STRAP, ROUT, 0.16, 0.10, "run 0.7 s: strap, outside"),
    "landing-strap-back": S("landing-0.10", "MP_ArmStrap", STRAP, BACK, 0.16, 0.10, "landing 0.1 s: strap, back"),
    "inspect-bracer": S("inspect-3.90", "MP_Bracer", BRACER_END, FRONT, 0.16, 0.08, "inspect 3.9 s: bracer, front"),
    "praying-armtop": S("praying-4.30", "MP_ArmWrap", ARM_TOP, FRONT, 0.24, 0.14, "praying 4.3 s: wrap top, front"),
    "sneak-thigh": S("sneak-1.40", "MP_CrossWrap", CROSS, ROUT, 0.30, 0.14, "sneak 1.4 s: right thigh, outside"),
}
if "shots" in opts:
    SHOTS = {k: v for k, v in SHOTS.items() if k in opts["shots"].split(",")}
pr.render(rig, body, COLOURS, SHOTS, pose, opts["outdir"])
