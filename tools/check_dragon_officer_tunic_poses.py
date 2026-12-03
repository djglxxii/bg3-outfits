"""Pose tests for the skinned Dragon Officer tunic and its leather (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/skin_dragon_officer_tunic.py --python tools/check_dragon_officer_tunic_poses.py
      -- json=<path> [render=<folder>]

skinlib.pose_crossings over check_garment's eight poses and the wider body poses: crossings within each piece and
between pieces, each pose against rest (Larian's doublet crosses itself 485 times at rest: the sleeves through the body
wall). render=<folder> draws the poses with the game's normals (scripts/poserender.py).
"""
import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
PIECES = ["DO_Dress", "DO_Belt", "DO_Buckle", "DO_HipStrap", "DO_Rings", "DO_Studs", "DO_Pauldrons", "DO_RingKeepers", "DO_VialL"]
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{opts.get('body', 'HUM_F')}_NKD_Body_A_Mesh"]
pieces = [bpy.data.objects[n] for n in PIECES]
poses = {"rest": []}
poses.update(sl.standard_poses(rig))
poses.update(sl.body_poses(rig))
res = sl.pose_crossings(rig, pieces, poses)
rest = res.get("rest", {})


def flat(r):
    d = {k: v for k, v in r.get("self", {}).items()}
    d.update(r.get("pairs", {}))
    return d


r0 = flat(rest)
print("OUT rest:", r0)
table = {}
for name, r in res.items():
    if name == "rest":
        continue
    d = flat(r)
    new = {k: v - r0.get(k, 0) for k, v in d.items() if v - r0.get(k, 0) != 0}
    table[name] = new
    print(f"OUT {name:18s} against rest:", new if new else "no change")
if "json" in opts:
    Path(opts["json"]).parent.mkdir(parents=True, exist_ok=True)
    Path(opts["json"]).write_text(json.dumps(dict(rest=r0, poses=table), indent=1) + "\n", encoding="utf-8")
    print("OUT wrote", opts["json"])
if "render" in opts:
    import poserender as pr
    colours = {"DO_Dress": (0.45, 0.08, 0.08), "DO_Belt": (0.30, 0.18, 0.10), "DO_Buckle": (0.85, 0.65, 0.2), "DO_HipStrap": (0.30, 0.18, 0.10),
               "DO_Rings": (0.85, 0.65, 0.2), "DO_Studs": (0.85, 0.65, 0.2), "DO_Pauldrons": (0.36, 0.22, 0.12)}
    want = [n for n in ("arms-up-100", "arms-forward-90", "spine-twist-20", "crouch", "stride", "sit") if n in poses]
    shots = [dict(name=f"{p}-{v}", pose=p, view=v) for p in want for v in ("front", "back")]
    try:
        pr.render(rig, body, colours, shots, poses, opts["render"])
        pr.compose(opts["render"], str(Path(opts["render"]) / "sheet.png"), cols=4)
        print("OUT rendered", opts["render"])
    except Exception as e:      # the helper's shot format differs between outfits: report, don't fail the numbers
        print("OUT render skipped:", type(e).__name__, str(e)[:200])
