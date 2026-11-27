"""Sock Hop Outfit, stage 4: skin weights for the dress's neck scarf (HUM_F, projects/sock-hop-dress).

Run after tools/create_sock_hop_scarf.py, which rebuilds the scarf and so drops its weights, and after
tools/skin_sock_hop_dress.py (the ends copy the collar's weights):

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/skin_sock_hop_scarf.py -- [--save]

Method: references/skinning.md of the bg3-outfit-blender skill (everything follows what it sits on), on skinlib:
- SH_ScarfBand follows the neck skin under it: the body above its top edge and head B's neck (the 31 heads share the
  body's neck bones; head B is the one the dress's checks use). The face's own bones (jaw, gullet...), which the body's
  rig does not have, are left out of the source: under the jaw the skin is theirs, so those triangles are not read. The
  weights are averaged over BAND_SIGMA so the band's two faces and its width move as one. Toward the knot (from A_LIFT
  to the knot's open end, A_K, by azimuth from the neck's centre) they hand over to the knot's.
- SH_ScarfKnot is rigid: the average of the throat skin behind it (Neck_M 0.61, Chest_M 0.28, Head_M 0.11), moved
  KNOT_CHEST of the way toward what the ribbons land on (Chest_M and the shoulder blades, which on the middle go to
  Chest_M so it stays symmetric).
- SH_ScarfEnds hang from the knot and land on the dress's fur and collar (tools/create_sock_hop_scarf.py, SH_Hang). Where
  they lie, they copy what is under them: her chest, or the collar and fur as skin_sock_hop_dress.py bound them, the
  nearer surface's weights. Along the hanging span they blend from the knot's weights to their landing's by SH_Hang, as
  a cloth held at both ends moves with both. Averaged a little (END_SIGMA).
At most four influences a vertex, weights under MIN_W dropped (the dress's), normalized. Numbers without a source are
[mine], tuned by tools/check_sock_hop_scarf_poses.py over 310 poses (2026-11-27, review/stage4-scarf-poses.json):
- the knot on the throat alone (KNOT_CHEST 0) went 20 mm into her chest when she prays; at 0.3 the knot crosses nothing
  in any pose; at 0.5 the band crossed itself in the sneak;
- ribbons lying on her (v1) had to choose between stretching under the knot in the sneak and sinking under her chest
  skin when she prays. Hanging, they cross neither her nor the head in any pose; the sneak stretches them 1.9 times at
  most (p99, her throat skin 1.9), and when she prays or kneels their lower outer edge presses up to 4 mm into the fur.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-dress/review/stage4-scarf-skin.json"))
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
NECK = ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz"
MIN_W = .004                                          # the dress's cut (skin_sock_hop_dress.py)
BAND_SIGMA = float(OPT.get("band-sigma", .006))       # [mine] twice the band's thickness
END_SIGMA = float(OPT.get("end-sigma", .003))         # [mine] little: the ends copy the skin under them
A_LIFT, A_K = 26.0, 9.7                               # degrees, create_sock_hop_scarf.py (A_K as built, its report's a_knot_deg)
KNOT_CHEST = float(OPT.get("knot-chest", .3))         # [mine] the knot's weights moved this far toward the ends' chest
FACE_MAX = .05                                        # head triangles with more face-bone weight than this are not neck skin
NAMES = ("SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds")

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
RIG = {b.name for b in rig.data.bones}
nk = np.load(NECK)


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def share(w, bones):
    return sum(x for b, x in w.items() if b.startswith(bones))


class Merged:
    """A skin source over several meshes: their kept triangles in one tree, weights interpolated as SkinSource does."""

    def __init__(self, parts):
        self.verts, self.weights, self.tris = [], [], []
        for verts, weights, tris in parts:
            k = len(self.verts)
            self.verts += list(verts)
            self.weights += list(weights)
            self.tris += [tuple(i + k for i in t) for t in tris]
        self.tree = BVHTree.FromPolygons(self.verts, self.tris, all_triangles=True)

    def near(self, p):
        q, _, k, d = self.tree.find_nearest(p)
        return sl.interp(q, self.tris[k], self.verts, self.weights), d


def kept(obj, verts, weights, keep):
    me = obj.data
    me.calc_loop_triangles()
    out = []
    for t in me.loop_triangles:
        c = sum((verts[i] for i in t.vertices), Vector()) / 3
        if keep([weights[i] for i in t.vertices], c):
            out.append(tuple(t.vertices))
    return out


# ================================================================================================ the neck skin
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup")
BWd, BVv = sl.vertex_weights(body), sl.world_verts(body)
body_part = (BVv, BWd, kept(body, BVv, BWd, lambda ws, c: c.z > 1.40 and max(share(w, LIMB) for w in ws) < .05))
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new = [o for o in bpy.data.objects if o not in old]
ho = next(o for o in new if o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
HWd_raw, HVv = sl.vertex_weights(ho), sl.world_verts(ho)
face = [sum(x for b, x in w.items() if b not in RIG) for w in HWd_raw]
HWd = [sl.finish({b: x for b, x in w.items() if b in RIG}) if sum(x for b, x in w.items() if b in RIG) > 0 else {"Head_M": 1.0}
       for w in HWd_raw]
head_tris = []
ho.data.calc_loop_triangles()
for t in ho.data.loop_triangles:
    c = sum((HVv[i] for i in t.vertices), Vector()) / 3
    if c.z < 1.63 and max(face[i] for i in t.vertices) < FACE_MAX and max(HWd[i].get("Head_M", 0) for i in t.vertices) < .5:
        head_tris.append(tuple(t.vertices))
NECK_SRC = Merged([body_part, (HVv, HWd, head_tris)])
print(f"OUT neck skin: {len(body_part[2])} body and {len(head_tris)} head B triangles")


def neck_az(p):
    cy = float(np.interp(p.z, nk["Z"], nk["cy"]))
    return abs(math.degrees(math.atan2(p.x, p.y - cy)))


results, info = {}, {}


def bind(o, W):
    W = [sl.finish(w, min_w=MIN_W) for w in W]
    sl.bind(o, rig, W)
    results[o.name] = W
    info[o.name] = sl.summary(o, W)
    print("OUT", info[o.name][:400])


def blend(w0, w1, t):
    out = {}
    sl.add(out, w0, 1 - t)
    sl.add(out, w1, t)
    return out


# ================================================================================================ what the ends lie on
ends = bpy.data.objects["SH_ScarfEnds"]
EV = sl.world_verts(ends)
SKIN_UP = Merged([(BVv, BWd, kept(body, BVv, BWd, lambda ws, c: c.z > 1.40 and c.y > 0 and max(share(w, LIMB) for w in ws) < .05)),
                  (HVv, HWd, head_tris)])


def bound(n):
    o = bpy.data.objects[n]
    Vo, Wo = sl.world_verts(o), sl.vertex_weights(o)
    return Vo, Wo, kept(o, Vo, Wo, lambda ws, c: True)


DRESS = Merged([bound("SH_Collar"), bound("SH_CollarFur")])     # as skin_sock_hop_dress.py bound them
on_dress, mixed = [], []
for v in EV:
    a, da = SKIN_UP.near(v)
    b, db = DRESS.near(v)
    t = float(ss(-.002, .002, da - db))
    on_dress.append(t)
    mixed.append(blend(a, b, t))
# SH_Hang (tools/create_sock_hop_scarf.py): 1 in the knot, falling along the hanging span to 0 where the ribbon lands. Each
# vertex's landing is the nearest landed vertex of its own end (or that end's lowest row, where nothing lands before the tip).
HANG = np.zeros(len(EV))
ends.data.attributes["SH_Hang"].data.foreach_get("value", HANG)
P_E = np.array([tuple(v) for v in EV])
landed = HANG < 1e-6
for side in (P_E[:, 0] < 0, P_E[:, 0] >= 0):
    landed |= side & (P_E[:, 2] < P_E[side, 2].min() + .001)
LAND = []
for side in (P_E[:, 0] < 0, P_E[:, 0] >= 0):
    idx = np.flatnonzero(landed & side)
    kd = KDTree(len(idx))
    for j, i in enumerate(idx):
        kd.insert(EV[i], j)
    kd.balance()
    LAND += [(i, mixed[idx[kd.find(EV[i])[1]]]) for i in np.flatnonzero(side)]
LAND = [w for _, w in sorted(LAND, key=lambda e: e[0])]
acc = {}
for i in np.flatnonzero(landed):
    sl.add(acc, mixed[i], 1 / int(landed.sum()))
W_LAND = sl.finish(acc, min_w=MIN_W)                  # what the ribbons land on

# ================================================================================================ knot (rigid)
knot = bpy.data.objects["SH_ScarfKnot"]
KV = sl.world_verts(knot)
yk = sum(v.y for v in KV) / len(KV)
acc = {}
back = [v for v in KV if v.y < yk]
for v in back:
    sl.add(acc, NECK_SRC.near(v)[0])
W_THROAT = sl.finish({b: x / len(back) for b, x in acc.items()}, min_w=MIN_W)
W_KNOT = blend(W_THROAT, W_LAND, KNOT_CHEST)
W_KNOT["Chest_M"] = W_KNOT.get("Chest_M", 0) + W_KNOT.pop("Scapula_L", 0) + W_KNOT.pop("Scapula_R", 0)   # on the middle: symmetric
W_KNOT = sl.finish(W_KNOT, min_w=MIN_W)
bind(knot, [dict(W_KNOT)] * len(KV))
print("OUT knot rigid on", {b: round(x, 3) for b, x in sorted(W_KNOT.items(), key=lambda e: -e[1])},
      "(the throat's", {b: round(x, 3) for b, x in sorted(W_THROAT.items(), key=lambda e: -e[1])}, "and the landing's",
      {b: round(x, 3) for b, x in sorted(W_LAND.items(), key=lambda e: -e[1])}, f"at {KNOT_CHEST})")


# ================================================================================================ band
band = bpy.data.objects["SH_ScarfBand"]
BV = sl.world_verts(band)
raw, far = [], []
for v in BV:
    w, d = NECK_SRC.near(v)
    raw.append(w)
    far.append(d)
W = sl.spatial_smooth(BV, raw, BAND_SIGMA)
tk = [float(ss(A_LIFT, A_K, neck_az(v))) for v in BV]
bind(band, [blend(w, W_KNOT, t) for w, t in zip(W, tk)])
print("OUT band: nearest neck skin %.1f-%.1f mm; %d vertices fully on the knot's weights"
      % (1000 * min(far), 1000 * max(far), sum(t > .999 for t in tk)))

# ================================================================================================ ends
W = sl.spatial_smooth(EV, [blend(w, W_KNOT, float(h)) for w, h in zip(LAND, HANG)], END_SIGMA)
bind(ends, W)
print("OUT ends: %d of %d vertices landed (on the dress: %d); hanging share mean %.2f"
      % (int(landed.sum()), len(EV), int(sum(on_dress[i] > .5 for i in np.flatnonzero(landed))), HANG.mean()))

# ================================================================================================ report
for o in new:
    bpy.data.objects.remove(o, do_unlink=True)
bad = {n: sorted({b for w in W_ for b in w if b.startswith(("Elbow", "Wrist", "Finger", "Thumb", "Knee", "Ankle", "Hip"))})
       for n, W_ in results.items()}
print("OUT bones that should not be here:", {k: v for k, v in bad.items() if v})
REPORT.write_text(json.dumps(dict(summaries=info, knot={b: round(x, 4) for b, x in W_KNOT.items()}, unexpected_bones=bad,
                                  settings=dict(band_sigma=BAND_SIGMA, end_sigma=END_SIGMA, knot_chest=KNOT_CHEST,
                                                a_lift=A_LIFT, a_k=A_K)), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
