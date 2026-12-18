"""Y2K Street Outfit, stage 4: skin weights for the sunglasses and waist chain (HUM_F; plan section 28).

Run after tools/create_y2k_accessories.py, which rebuilds the pieces and so drops the weights:

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/skin_y2k_accessories.py -- [--save] [--sigma=20] [--report=<json>]

- Frame and lenses: Head_M 1.0, but for one vertex of the lenses. Divine writes a mesh that follows a single bone without
  weights, and the game then leaves it at the rest pose (the glasses hung in the air in 1.0.0.6 and 1.0.0.7; plan section 32).
  The frame is exported in one mesh with the chain; the lenses are a mesh of their own, so one vertex of theirs, hidden inside
  the rim's wire, takes SECOND's weight besides.
- Chain: one weight set a ring (its 12 vertices move as one, so the rope keeps its thickness), copied from the torso's skin
  under the ring's centre, then averaged along the chain (a Gaussian of SIGMA mm of its length, closed). Skin weights change
  from vertex to vertex of the body; a chain that copies them bends at every one of them. The average is cut to four bones
  by subtracting the fifth's weight, so that no weight starts or stops in a step.
Numbers without a source are [mine], tuned by tools/check_y2k_accessories_poses.py.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
BODY = OPT.get("body", "HUM_F")                     # another body: its refitted workbench (tools/refit_y2k.py)
REPORT = Path(OPT.get("report", ROOT / "projects/y2k-accessories/review" / ("stage4-skin.json" if BODY == "HUM_F" else f"stage4-skin-{BODY.lower()}.json")))
SIGMA = float(OPT.get("sigma", 20)) / 1000
SIDES = int(OPT.get("sides", 12))
SECOND = ("Neck_M", 2 / 255)            # the smallest weights that survive the byte format with a step to spare
FRAME, LENSES, CHAIN = "Y2K_GlassesFrame", "Y2K_GlassesLenses", "Y2K_WaistChain"
NOT = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup", "Scapula", "Head", "Neck", "Knee", "Ankle")

rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
HS = max((body.matrix_world @ v.co).z for v in body.data.vertices) / 1.573   # torso heights below are Body Type 1's, scaled
frame, lenses = bpy.data.objects[FRAME], bpy.data.objects[LENSES]
sl.bind(frame, rig, [{"Head_M": 1.0}] * len(frame.data.vertices))
print("OUT", FRAME, len(frame.data.vertices), "verts, Head_M 1.0")
LV = sl.world_verts(lenses)
ends = np.zeros(len(LV), int)
for e, n in Counter(tuple(sorted(k)) for f in lenses.data.polygons for k in f.edge_keys).items():
    if n == 1:
        ends[list(e)] = 1
low = min((i for i in range(len(LV)) if ends[i]), key=lambda i: (LV[i].z, -LV[i].x))      # a sheet's edge, at the rim's bottom
FT = BVHTree.FromPolygons(sl.world_verts(frame), [tuple(f.vertices) for f in frame.data.polygons])
at, normal, _, deep = FT.find_nearest(LV[low])
assert (LV[low] - at).dot(normal) < 0 and deep > .0003, "the lens vertex with a second bone must lie inside the wire"
WL = [{"Head_M": 1.0} for _ in LV]
WL[low] = {"Head_M": 1 - SECOND[1], SECOND[0]: SECOND[1]}
sl.bind(lenses, rig, WL)
print(f"OUT {LENSES} {len(LV)} verts, Head_M 1.0 but for vertex {low} at ({LV[low].x:.4f}, {LV[low].y:.4f}, {LV[low].z:.4f}), "
      f"{deep * 1000:.2f} mm inside the wire: {SECOND[0]} {SECOND[1]}")

chain = bpy.data.objects[CHAIN]
V = np.array([tuple(v) for v in sl.world_verts(chain)])
assert len(V) % SIDES == 0, "the chain's rings"
R = V.reshape(-1, SIDES, 3)
C = R.mean(1)
assert np.linalg.norm(R - C[:, None], axis=2).max() < .0025, "the chain's vertices are not ring by ring"

BW, BV = sl.vertex_weights(body), sl.world_verts(body)
torso = lambda t, c: 1.05 * HS < c.z < 1.32 * HS and not any(b.startswith(NOT) and w > .02 for i in t.vertices for b, w in BW[i].items())   # noqa: E731
SRC = sl.SkinSource(body, torso, BW, BV)
raw = [SRC.weights_at(Vector(c)) for c in C]
BONES = sorted({b for w in raw for b in w})
W = sl.weight_matrix(raw, BONES)
W /= W.sum(1, keepdims=True)

seg = np.linalg.norm(np.roll(C, -1, 0) - C, axis=1)
s = np.concatenate([[0], np.cumsum(seg)])
LEN, s = s[-1], s[:-1]
if SIGMA > 0:
    d = np.abs(s[:, None] - s[None])
    d = np.minimum(d, LEN - d)
    G = np.exp(-.5 * (d / SIGMA) ** 2) * seg[None]
    W = G @ W / G.sum(1, keepdims=True)
o = np.sort(W, axis=1)[:, ::-1]
fifth = o[:, 4:5] if W.shape[1] > 4 else np.zeros((len(W), 1))
print("OUT bones", BONES, "fifth weight at most %.4f" % float(fifth.max()))
W = np.clip(W - fifth, 0, None)
W[W < .004] = 0
W /= W.sum(1, keepdims=True)
step = np.abs(np.roll(W, -1, 0) - W).sum(1) / 2
print("OUT chain weights: largest step from ring to ring %.4f (%.4f a mm), influences at most %d" % (step.max(), (step / (seg * 1000)).max(), (W > 0).sum(1).max()))
weights = [{BONES[k]: float(x) for k, x in enumerate(W[i // SIDES]) if x > 0} for i in range(len(V))]
sl.bind(chain, rig, weights)
print("OUT", sl.summary(chain, weights))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(sigma_mm=SIGMA * 1000, bones=BONES, largest_step=round(float(step.max()), 4), rings=len(C)), indent=1) + "\n", encoding="utf-8", newline="\n")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
