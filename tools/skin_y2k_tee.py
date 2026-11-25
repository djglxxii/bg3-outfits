"""Y2K Street Outfit, stage 4: skin weights for the tee (HUM_F; plan section 21).

Run after tools/create_y2k_tee.py, which rebuilds the piece and so drops the weights:

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/skin_y2k_tee.py -- [--save] [--report=<json>]

Method: references/skinning.md of the bg3-outfit-blender skill. The tee lies on the skin, so it copies the body's weights
at the nearest allowed point:
- The panels and the neckband read skin the arm moves by less than PANEL_ARM; the sleeves read skin it moves by more than
  SLEEVE_ARM. Round the armhole, where they share vertices, the two are mixed by the distance from it (ARMHOLE_MIX).
- Weights are averaged on the mesh: a little everywhere (the body's own facets), more where the cloth spans a hollow instead
  of lying on skin: the armpit, and under the bust to the hem, where the nearest skin can jump.
- The hem's bead, the neckband's and the sleeve hems' facings take the weights of the nearest shell vertex, so an edge
  moves as one.
Every number without a source is [mine], tuned by tools/check_y2k_tee_poses.py. At most four influences a vertex, weights
under 0.01 dropped, normalized.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review/stage4-tee-skin.json"))
PANEL_ARM, SLEEVE_ARM = float(OPT.get("panel-arm", 0.65)), float(OPT.get("sleeve-arm", 0.15))
ARMHOLE_MIX = float(OPT.get("mix", 0.030))
SMOOTH_N = int(OPT.get("smooth", 2))                 # passes everywhere
PIT_N, PIT_R = int(OPT.get("pit", 4)), float(OPT.get("pit-r", 0.030))
HANG_N = int(OPT.get("hang", 40))                    # more where the cloth stands far off the skin
FREE_Z = float(OPT.get("free-z", 1.43))              # above this both read any skin: no armpit there to confuse them
TAGS = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, bead=66)
NAME = "Y2K_Tee"

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
tee = bpy.data.objects[NAME]
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
ARM = ("Shoulder", "Elbow")
NOT = ("Elbow", "Wrist", "Finger", "Thumb", "Cup", "Hip", "Knee")


def share(i, bones):
    return sum(x for b, x in BW[i].items() if b.startswith(bones))


def arm_share(tri):
    return max(share(i, ARM) for i in tri.vertices)


PANEL = sl.SkinSource(body, lambda t, c: (arm_share(t) < PANEL_ARM or c.z > FREE_Z) and c.z > 1.18, BW, BV)
SLEEVE = sl.SkinSource(body, lambda t, c: (min(share(i, ARM) for i in t.vertices) > SLEEVE_ARM or c.z > FREE_Z) and c.z > 1.18 and abs(c.x) < 0.34, BW, BV)

V = sl.world_verts(tee)
P = np.array([v[:] for v in V])
tags = np.zeros(len(tee.data.polygons), int)
tee.data.attributes["Y2K_Region"].data.foreach_get("value", tags)
of = [set() for _ in V]
for p, t in zip(tee.data.polygons, tags):
    for i in p.vertices:
        of[i].add(int(t))
SHELL = {TAGS[k] for k in ("front", "back", "sleeve", "band")}
shell = np.array([bool(s & SHELL) for s in of])
sleeve = np.array([TAGS["sleeve"] in s for s in of])
panel = np.array([bool(s & {TAGS["front"], TAGS["back"], TAGS["band"]}) for s in of])
ring = sleeve & panel
kd = KDTree(int(ring.sum()))
for i in np.flatnonzero(ring):
    kd.insert(V[i], int(i))
kd.balance()
BONES = sorted({b for w in BW for b in w})
W = np.zeros((len(V), len(BONES)))
ix = {b: k for k, b in enumerate(BONES)}


def put(i, w, k):
    for b, x in w.items():
        W[i, ix[b]] += x * k


far = np.zeros(len(V))
for i in np.flatnonzero(shell):
    d = kd.find(V[i])[2]
    t = 0.0 if ring[i] else min(1.0, d / ARMHOLE_MIX)
    t = t * t * (3 - 2 * t)
    s = 0.5 + 0.5 * t if sleeve[i] else 0.5 - 0.5 * t        # the sleeve's share
    if s < 1:
        put(i, PANEL.weights_at(V[i]), 1 - s)
    if s > 0:
        put(i, SLEEVE.weights_at(V[i]), s)
    far[i] = min(PANEL.tree.find_nearest(V[i])[3], SLEEVE.tree.find_nearest(V[i])[3])
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)

E = np.array([e.vertices[:] for e in tee.data.edges])
E = E[shell[E[:, 0]] & shell[E[:, 1]]]
deg = np.zeros(len(V))
np.add.at(deg, E[:, 0], 1)
np.add.at(deg, E[:, 1], 1)


def smooth(W, n, zone):
    for _ in range(n):
        S = np.zeros_like(W)
        np.add.at(S, E[:, 0], W[E[:, 1]])
        np.add.at(S, E[:, 1], W[E[:, 0]])
        W = W + 0.5 * (S / np.maximum(deg, 1)[:, None] - W) * zone[:, None]
    return W


U = np.array([0.150, -0.028, 1.396])
Q = np.abs(P) * [1, 0, 0] + P * [0, 1, 1]
pit = np.exp(-(np.linalg.norm(Q - U, axis=1) / PIT_R) ** 4)
hang = np.clip((far - 0.006) / 0.006, 0, 1) * (P[:, 2] < 1.40)
W = smooth(W, SMOOTH_N, np.where(shell, 1.0, 0.0))
W = smooth(W, PIT_N, pit * shell)
W = smooth(W, HANG_N, hang * shell)
ks = KDTree(int(shell.sum()))
for i in np.flatnonzero(shell):
    ks.insert(V[i], int(i))
ks.balance()
for i in np.flatnonzero(~shell):
    W[i] = W[ks.find(V[i])[1]]
weights = [sl.finish({BONES[k]: float(x) for k, x in enumerate(row) if x > 0}) for row in W]
sl.bind(tee, rig, weights)
print("OUT", sl.summary(tee, weights))
bad = [b for w in weights for b in w if b.startswith(NOT)]
print("OUT bones that should not be here:", sorted(set(bad)), len(bad))
# the steepest weight step along an edge
Wn = np.zeros_like(W)
for i, w in enumerate(weights):
    for b, x in w.items():
        Wn[i, ix[b]] = x
Ea = np.array([e.vertices[:] for e in tee.data.edges])
L = np.linalg.norm(P[Ea[:, 0]] - P[Ea[:, 1]], axis=1)
g = np.abs(Wn[Ea[:, 0]] - Wn[Ea[:, 1]]).sum(1) / 2
k = np.argsort(-g)[:4]
print("OUT largest weight steps", [(round(float(g[j]), 3), round(float(L[j] * 1000), 1), P[Ea[j, 0]].round(3).tolist()) for j in k])
REPORT.write_text(json.dumps(dict(verts=len(V), largest_step=round(float(g.max()), 3)), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
