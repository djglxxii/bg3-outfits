"""Sock Hop Outfit, stage 4: skin weights for the dress's pieces (HUM_F, projects/sock-hop-dress).

Run after the create scripts (top, belt, skirt, bloomers), which rebuild their pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/skin_sock_hop_dress.py -- [--save]

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib. What the rough test settled in game is kept as it
was (tools/create_sock_hop_test.py; docs/validation.md, Sock Hop 1.0.0.1-1.0.0.10):
- SH_Skirt (and its inside, the petticoat, on the same places) hangs as B1 did (`hang`): the skin's weights, blurred over 2 cm
  (`near`, the thighs' share given to the pelvis), over the held part and the waistband; under the held edge they blend over
  8 cm to the pelvis, with 30% of the thighs by the hem. The anim drive pulls the cloth toward this shape, so it is the skirt
  the user picked: B1's, at AnimDriveSpringForce 500 in the rough test ("B9 Blue is it"), and 100 on the dress, where at 500
  the idle hands sank into the skirt (1.0.0.11-1.0.0.13; projects/sock-hop-dress/art/cloth.json).
- SH_Belt takes `near` too, so it bends as the waistband under it does (the test's belt). SH_Buckle (frame, bar and prong) is
  rigid on those weights at its centre, and what lies under it at the waist (the belt, the waistband and the top's hem) blends
  to them within BUCKLE_BLEND of its centre (the Aerobics buckle's rule).
- SH_Bloomers and SH_Thigh_Skin lean as the test's did (`lean`): the body's weights, half moved to the thigh bone over the outer
  and rear hips, which keeps them inside the game's cloth colliders in every crouch (tools/cloth_cover.py). The bloomers read
  the body at the nearest point of its Thighs region or, above it, of the lower torso (not the arms and hands beside the
  hips); where they bridge (the seat's cleft, the front's envelope) the nearest skin jumps, so their weights are averaged
  there (BRIDGE_SMOOTH, the Aerobics seat rule). Their leg edge's turn and facing follow the shell.
- SH_Top is the Y2K tee's method (tools/skin_y2k_tee.py): the panels read skin the arm moves little, the raglan sleeves skin
  it moves, mixed near the seams; averaged a little everywhere, more in the armpit and where the cloth stands off the skin.
  Under the belt it blends into the waist's weights (WAIST_BLEND), so the top, the waistband and the belt, 1.4 mm apart, bend
  as one. The sleeve hems' facings follow the shell.
- SH_Collar follows what it lies on: the top under it (a trim copies its own shell) and, above the off-shoulder neckline, her
  skin; both and the share between them averaged over COLLAR_SIGMA, so the 12 mm roll keeps its thickness.
At most four influences a vertex, weights under MIN_W dropped (the test's), normalized. Every number without a source is
[mine], to be tuned by tools/check_sock_hop_dress_poses.py.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-dress/review/stage4-skin.json"))
MIN_W = .004                    # the rough test's cut (create_sock_hop_test.py `weight`)
LEGS = .30                      # B1's share of the thighs at the hem (the test's LEGS["B"])
NEAR_SIGMA = .02                # the test's blur of the skin's weights
# The frame is 48 mm wide, so rigid to 26 mm from its centre. The hand-over to the waist ends at 80 mm [mine, measured]: ending at
# 40 mm, a few belt edges at its side stretched 1.87 times in the sprint; at 80 mm 1.24, with no new crossings (2026-11-25).
BUCKLE_BLEND = (float(OPT.get("buckle0", .026)), float(OPT.get("buckle1", .080)))
WAIST_BLEND = (1.300, 1.268)    # the top: its own weights above, the waist's under the belt (its top edge z 1.2646)
PANEL_ARM, SLEEVE_ARM, ARMHOLE_MIX = .65, .15, .030   # the tee's
SMOOTH_N, PIT_N, PIT_R, HANG_N = int(OPT.get("smooth", 2)), int(OPT.get("pit", 4)), .030, int(OPT.get("hang", 40))   # the tee's
FREE_Z = 1.43                   # the tee's: above it both panels and sleeves read any skin
COLLAR_SIGMA = float(OPT.get("collar-sigma", .008))
BRIDGE_SMOOTH = int(OPT.get("bridge-smooth", 10))   # passes at .5 (the Aerobics leotard's seat)
THIGHS = 185
T = dict(front=70, back=71, sleeve=72, sleeve_in=73, band=75, tip=76, frame=77, prong=78, skirt=79, petticoat=80, bloomers=81,
         bloomers_edge=82)

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
BWd = sl.vertex_weights(body)
BVv = sl.world_verts(body)
BV = np.array([tuple(v) for v in BVv])
GROUPS = sorted({b for w in BWd for b in w})
GI = {n: i for i, n in enumerate(GROUPS)}
BW = sl.weight_matrix(BWd, GROUPS)
BW /= np.maximum(BW.sum(1, keepdims=True), 1e-9)
THIGH_BONES = np.array([n.startswith(("Hip_", "Knee_", "Ankle_", "Toes")) for n in GROUPS])


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def row(**w):
    out = np.zeros(len(GROUPS))
    for n, x in w.items():
        out[GI[n]] = x
    return out


def co(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def tags_of(o):
    """Per vertex, the set of SH_Region tags of the faces round it."""
    t = np.zeros(len(o.data.polygons), int)
    o.data.attributes["SH_Region"].data.foreach_get("value", t)
    of = [set() for _ in o.data.vertices]
    for p, x in zip(o.data.polygons, t):
        for i in p.vertices:
            of[i].add(int(x))
    return of


def edges_of(o, sel=None):
    E = np.array([e.vertices[:] for e in o.data.edges])
    if sel is not None:
        E = E[sel[E[:, 0]] & sel[E[:, 1]]]
    deg = np.zeros(len(o.data.vertices))
    np.add.at(deg, E[:, 0], 1)
    np.add.at(deg, E[:, 1], 1)
    return E, deg


def smooth(W, E, deg, n, zone):
    """Mesh averaging, n passes at .5, as much as zone (0..1) per vertex."""
    for _ in range(n):
        S = np.zeros_like(W)
        np.add.at(S, E[:, 0], W[E[:, 1]])
        np.add.at(S, E[:, 1], W[E[:, 0]])
        W = W + .5 * (S / np.maximum(deg, 1)[:, None] - W) * np.asarray(zone, float)[:, None]
    return W


def finish(W):
    """The test's `weight`: the top four, under MIN_W dropped, normalized; as dicts."""
    W = np.array(W, float)
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W[W < MIN_W] = 0
    W /= W.sum(1, keepdims=True)
    return W


def as_dicts(W):
    return [{GROUPS[k]: float(x) for k, x in enumerate(r) if x > 0} for r in W]


# ================================================================================================ the waist (the rough test's)
SEL = (BV[:, 2] > .60) & (BV[:, 2] < 1.45) & (np.abs(BV[:, 0]) < .24)
NQ, NF = BV[SEL], BW[SEL]


def near(P, sigma=NEAR_SIGMA):
    """The weights of the skin round each point: the nearest and what lies a little farther off (create_sock_hop_test.py)."""
    W = np.zeros((len(P), len(GROUPS)))
    for i, q in enumerate(P):
        d = np.linalg.norm(NQ - q, axis=1)
        w = np.exp(-((d - d.min()) / sigma) ** 2 / 2)
        W[i] = w @ NF / w.sum()
    return W


buckle = bpy.data.objects["SH_Buckle"]
BUCKLE_C = co(buckle).mean(0)
W_BUCKLE = finish(near(BUCKLE_C[None]))[0]


def waist(P):
    """`near`, and under the buckle its weights: fully within BUCKLE_BLEND[0] of its centre (across), the waist's own from
    BUCKLE_BLEND[1], at the front, and only near the belt's height."""
    W = near(P)
    t = ss(BUCKLE_BLEND[0], BUCKLE_BLEND[1], np.abs(P[:, 0] - BUCKLE_C[0]))
    t = 1 - (1 - t) * (P[:, 1] > 0) * ss(1.17, 1.20, P[:, 2]) * (1 - ss(1.29, 1.32, P[:, 2]))
    return t[:, None] * W + (1 - t[:, None]) * W_BUCKLE


results, info = {}, {}


def bind(o, W, cloth=False):
    W = finish(W)
    d = as_dicts(W)
    sl.bind(o, rig, d)
    if cloth:
        o.data.ls_properties.cloth = True
    results[o.name] = W
    info[o.name] = sl.summary(o, d)
    print("OUT", info[o.name][:400])


# ================================================================================================ skirt and petticoat
sk = bpy.data.objects["SH_Skirt"]
P = co(sk)
held = np.zeros(len(P))
sk.data.attributes["SH_Held"].data.foreach_get("value", held)
z, x = P[:, 2], P[:, 0]
top = ss(held - .10, held - .02, z)[:, None]
f = (LEGS * ss(1.06, .76, z))[:, None]
left = ss(-.20, .20, x)[:, None]
N = waist(P)
N[:, GI["Root_M"]] += N[:, THIGH_BONES].sum(1)
N[:, THIGH_BONES] = 0
bind(sk, top * N + (1 - top) * ((1 - f) * row(Root_M=1) + f * (left * row(Hip_L=1) + (1 - left) * row(Hip_R=1))), cloth=True)

# ================================================================================================ belt and buckle
belt = bpy.data.objects["SH_Belt"]
bind(belt, waist(co(belt)))
bind(buckle, np.tile(W_BUCKLE, (len(buckle.data.vertices), 1)))
print("OUT buckle rigid on", {GROUPS[k]: round(float(v), 3) for k, v in enumerate(W_BUCKLE) if v > 0})

# ================================================================================================ the top (the Y2K tee's method)
top_o = bpy.data.objects["SH_Top"]
ARM = ("Shoulder", "Elbow")


def share(i, bones):
    return sum(x for b, x in BWd[i].items() if b.startswith(bones))


def arm_share(tri):
    return max(share(i, ARM) for i in tri.vertices)


PANEL = sl.SkinSource(body, lambda t, c: (arm_share(t) < PANEL_ARM or c.z > FREE_Z) and c.z > 1.18, BWd, BVv)
SLEEVE = sl.SkinSource(body, lambda t, c: (min(share(i, ARM) for i in t.vertices) > SLEEVE_ARM or c.z > FREE_Z) and c.z > 1.18
                       and abs(c.x) < .34, BWd, BVv)
V = sl.world_verts(top_o)
P = co(top_o)
of = tags_of(top_o)
shell = np.array([bool(s & {T["front"], T["back"], T["sleeve"]}) for s in of])
sleeve = np.array([T["sleeve"] in s for s in of])
panel = np.array([bool(s & {T["front"], T["back"]}) for s in of])
ring = sleeve & panel
kd = KDTree(int(ring.sum()))
for i in np.flatnonzero(ring):
    kd.insert(V[i], int(i))
kd.balance()
W = np.zeros((len(V), len(GROUPS)))
far = np.zeros(len(V))
for i in np.flatnonzero(shell):
    t = 0.0 if ring[i] else min(1.0, kd.find(V[i])[2] / ARMHOLE_MIX)
    t = t * t * (3 - 2 * t)
    s = .5 + .5 * t if sleeve[i] else .5 - .5 * t
    for src, k in ((PANEL, 1 - s), (SLEEVE, s)):
        if k > 0:
            for b, v in src.weights_at(V[i]).items():
                W[i, GI[b]] += v * k
    far[i] = min(PANEL.tree.find_nearest(V[i])[3], SLEEVE.tree.find_nearest(V[i])[3])
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
E, deg = edges_of(top_o, shell)
U = np.array([.150, -.028, 1.396])                  # HUM_F's armpit (the tee's)
pit = np.exp(-(np.linalg.norm(np.abs(P) * [1, 0, 0] + P * [0, 1, 1] - U, axis=1) / PIT_R) ** 4)
hang = np.clip((far - .006) / .006, 0, 1) * (P[:, 2] < 1.40)
W = smooth(W, E, deg, SMOOTH_N, shell)
W = smooth(W, E, deg, PIT_N, pit * shell)
W = smooth(W, E, deg, HANG_N, hang * shell)
ks = KDTree(int(shell.sum()))
for i in np.flatnonzero(shell):
    ks.insert(V[i], int(i))
ks.balance()
for i in np.flatnonzero(~shell):                     # the sleeve hems' facings follow the shell
    W[i] = W[ks.find(V[i])[1]]
wb = ss(WAIST_BLEND[1], WAIST_BLEND[0], P[:, 2])[:, None]      # 1 above, 0 under the belt
W = wb * W + (1 - wb) * waist(P)
bind(top_o, W)

# ================================================================================================ the collar follows the top
col = bpy.data.objects["SH_Collar"]
TOPSRC = sl.SkinSource(top_o, weights=as_dicts(results["SH_Top"]))
# Above the off-shoulder neckline the collar lies on her skin (2,187 of its 5,280 vertices are nearer the skin than the top, 3-9
# mm off it): there it follows the skin, elsewhere the top; the share is averaged as the weights are, so the roll stays whole.
FORE_ = ("Elbow", "Wrist", "Finger", "Thumb", "Cup")
SKIN_UP = sl.SkinSource(body, lambda t, c: c.z > 1.30 and max(share(i, FORE_) for i in t.vertices) < .05, BWd, BVv)
CV = sl.world_verts(col)
raw = np.array([float(ss(-.002, .002, TOPSRC.tree.find_nearest(p)[3] - SKIN_UP.tree.find_nearest(p)[3])) for p in CV])
kc = KDTree(len(CV))
for i, p in enumerate(CV):
    kc.insert(p, i)
kc.balance()
on_skin = np.zeros(len(CV))
for i, p in enumerate(CV):                            # the share averaged as spatial_smooth averages weights
    near_ = kc.find_range(p, 2 * COLLAR_SIGMA)
    g = np.array([np.exp(-.5 * (d / COLLAR_SIGMA) ** 2) for _, _, d in near_])
    on_skin[i] = g @ raw[[j for _, j, _ in near_]] / g.sum()
Wt = sl.weight_matrix([TOPSRC.weights_at(p) for p in CV], GROUPS)
Ws = sl.weight_matrix([SKIN_UP.weights_at(p) for p in CV], GROUPS)
cw = sl.spatial_smooth(CV, as_dicts(on_skin[:, None] * Ws + (1 - on_skin[:, None]) * Wt), COLLAR_SIGMA)
print("OUT collar on her skin (share 0..1): mean %.2f, over .5 at %d vertices" % (on_skin.mean(), int((on_skin > .5).sum())))
bind(col, sl.weight_matrix(cw, GROUPS))

# ================================================================================================ bloomers and thigh skin (the test's lean)
def toward_thigh(P):
    """create_sock_hop_test.py: how much of a vertex's weight moves to its thigh bone."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    return .5 * ss(.845, .895, z) * (1 - ss(1.035, 1.095, z)) * ss(.030, .075, x) * ss(.050, -.010, y)


def lean(P, W):
    h, L = toward_thigh(P)[:, None], (P[:, 0] > 0)[:, None]
    return (1 - h) * W + h * (L * row(Hip_L=1) + (1 - L) * row(Hip_R=1))


CODE = ml.body_region_codes(body, THIGHS)
THIGH_V = np.abs(CODE - THIGHS) <= 2
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup", "Scapula")
# The bloomers read the skin under them: the Thighs region, and above it the lower torso (their waist lies on the belly and the
# small of the back, outside the region; reading the nearest Thighs skin there swung it with the thigh, 15 mm into the belly
# in the crouch). Arms and hands, which hang beside the hips, are left out.
THIGHS_SRC = sl.SkinSource(body, lambda t, c: all(THIGH_V[i] for i in t.vertices)
                           or (.85 < c.z < 1.30 and max(share(i, LIMB) for i in t.vertices) < .05), BWd, BVv)

ts = bpy.data.objects["SH_Thigh_Skin"]
P = co(ts)
bk = KDTree(len(BV))
for i, p in enumerate(BV):
    bk.insert(p, i)
bk.balance()
idx = [bk.find(p) for p in P]
print("OUT thigh piece matched to the body's vertices: farthest %.2e m" % max(d for _, _, d in idx))
bind(ts, lean(P, BW[[i for _, i, _ in idx]]))

bl = bpy.data.objects["SH_Bloomers"]
V = sl.world_verts(bl)
P = co(bl)
of = tags_of(bl)
bshell = np.array([T["bloomers"] in s for s in of])
W = np.zeros((len(V), len(GROUPS)))
for i in np.flatnonzero(bshell):
    for b, v in THIGHS_SRC.weights_at(V[i]).items():
        W[i, GI[b]] += v
ax, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
zone = np.maximum(ss(.045, .02, ax) * ss(-.01, -.035, y) * ss(.895, .925, z) * (1 - ss(1.06, 1.10, z)),     # the cleft
                  ss(.085, .06, ax) * ss(-.035, -.01, y) * ss(.91, .94, z) * (1 - ss(1.00, 1.03, z)))      # the front
E, deg = edges_of(bl, bshell)
W = smooth(W, E, deg, BRIDGE_SMOOTH, zone * bshell)
ks = KDTree(int(bshell.sum()))
for i in np.flatnonzero(bshell):
    ks.insert(V[i], int(i))
ks.balance()
for i in np.flatnonzero(~bshell):                     # the leg edge's turn and facing follow the shell
    W[i] = W[ks.find(V[i])[1]]
bind(bl, lean(P, W))

# ================================================================================================ report
bad = {n: sorted({GROUPS[k] for k in np.flatnonzero(W_.any(0)) if GROUPS[k].startswith(("Elbow", "Wrist", "Finger", "Thumb", "Knee", "Ankle"))})
       for n, W_ in results.items()}
print("OUT bones that should not be here:", {k: v for k, v in bad.items() if v})
REPORT.write_text(json.dumps(dict(summaries=info, buckle=as_dicts(W_BUCKLE[None])[0], unexpected_bones=bad), indent=1) + "\n",
                  encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
