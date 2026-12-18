"""Y2K Street Outfit, stage 4: skin weights for the jeans-and-sneakers item (HUM_F; plan section 15).

Run after the create scripts, which rebuild their pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/skin_y2k_jeans.py -- [--save] [--report=<json>] [--knee-front=a,b] [--knee-back=a,b] ...

Then tools/check_y2k_jeans_poses.py (the pose gate) and tools/render_y2k_poses.py.

Another body (2026-12-15): `--body=HUM_FS` on its refitted workbench (tools/refit_y2k.py). The weights are read from that
body's own skin and bones, and its own walk, run and sprint; every height below is Body Type 1's, carried to the body by
its joints (Zm: piecewise linear through the ankle, knee and hip joints and the top of the body), so each zone stays at
the same place on the leg. Distances round a joint (the fans' cores and reaches) keep Body Type 1's numbers. Body Type 1
runs as before, number for number.

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib. Measured on the workbench's HUM_F body
(2026-11-24): bone heads Hip_L (0.0987, 0.0096, 1.0154), Knee_L (0.0987, -0.0134, 0.5632), Ankle_L (0.0987, -0.0562,
0.0729), Toes_L (0.0987, 0.0647, 0.0143). The thigh's skin is Hip, Hip_Twist_02 and Hip_Twist_01 by height; its
Hip/Knee blend runs only from z 0.61 to 0.53, the Root/Hip one from 0.91 to 1.06.

Wide cloth can't take the nearest skin's narrow blends: a ring 270 mm deep would fold over itself behind the knee. So:
- **Legs** (below the hips): a function of position, one per leg. The thigh's part is the body's own mix of Hip and the
  two twist bones by height, so a ring turns as one. The Knee's share is a function of the angle round the knee joint in
  the side view, measured from the thigh's axis (points at one angle keep their places relative to each other at any
  distance; skinning.md, "Closed footwear"): 0 up to KNEE_*[0] degrees, 1 from KNEE_*[1], with a wider span behind,
  inside the bend. It eases to a half within KNEE_CORE of the axis and is held to 0 or 1 beyond KNEE_REACH above or
  below the joint.
- **Hem and shoe** share one function round the ankle (the Aerobics footwear's, with its spans): the shin's share falls
  with the angle from the shin's axis, so the hem, the tongue and the instep under it move together. The rest is the
  foot's: Ankle, with Toes by the angle round the Toes head.
- **Crotch:** left and right mix over a width that grows from LR_LOW at z LR_Z[0] to LR_HIGH at LR_Z[1], so the seam
  under the body's own crotch spreads a stride over the inner legs.
- **Hips** (close fit): the body's weights at the nearest skin, blended with the legs' over HIP_Z and smoothed on the
  mesh over SMOOTH_Z (SMOOTH_N passes). In front of the hip joint the pelvis' share is a straight ramp of the angle round
  the joint (GROIN), because cloth folds over itself where the share changes faster than 1 over the bend's degrees: the
  body's own goes from 0.2 to 0.8 in 30 degrees, the run bends 70, and the fold tore the pocket mouths.
- **Trims:** the waistband and its tab copy the shell at the nearest point; the fly, back pockets and loops are fitted to
  the bound shell over TRIM_POSES (skinlib.fit_to_surface: an offset trim leaves a bending surface with the weights at
  its nearest point); the patch copies the waistband. The button and the rivets take the weights of the surface right
  under each vertex (the tab; the shell or a back pocket): they are 17 and 8 mm wide, and one set each left them 1-2 mm
  in or off the cloth in 40-50 of 66 poses.
- **Cargo pockets and flaps** use the legs' function at their own places, turning into the shell's own weights within
  RIM of it, so the pockets' edges stay on the shell's facets.
- **Sneakers:** upper and sole by the function; the laces are fitted to the bound upper (averaging them over 3 mm or more sank them 0.5-1 mm into it).
Every number without a source is [mine], tuned by tools/check_y2k_jeans_poses.py. At most four influences a vertex,
weights under 0.01 dropped, normalized.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
BODYTYPE = OPT.get("body", "HUM_F")
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review" / ("stage4-skin.json" if BODYTYPE == "HUM_F" else f"stage4-skin-{BODYTYPE.lower()}.json")))


def pair(key, default):
    return tuple(float(v) for v in OPT[key].split(",")) if key in OPT else default


KNEE_FRONT = pair("knee-front", (50.0, 130.0))       # degrees from the thigh's axis, in front: thigh up to [0], shin from [1]
KNEE_BACK = pair("knee-back", (15.0, 165.0))         # and behind
KNEE_CORE = float(OPT.get("knee-core", 0.040))
KNEE_REACH = pair("knee-reach", (0.18, 0.32))        # above or below the joint by [0]..[1] the share eases to 0 or 1
FRONT = pair("front", (10.0, 85.0))                  # the ankle's fan, as the Aerobics footwear: degrees before the shin's axis
BACK = pair("back", (20.0, 110.0))                   # and behind it
CORE, CORE_T = float(OPT.get("core", 0.030)), float(OPT.get("core-t", 0.5))
ANKLE_Z = pair("ankle-z", (0.24, 0.38))              # the foot's share fades out over these heights
TOES = pair("toes", (45.0, 135.0))
TOE_REACH = pair("toe-reach", (0.10, 0.14))
TOE_CORE = float(OPT.get("toe-core", 0.010))
HIP_Z = pair("hip-z", (0.92, 1.03))                  # legs' function below, the body's weights above
GROIN = pair("groin", (30.0, 115.0))                 # in front of the hip joint: pelvis' share 0 at [0] degrees from straight down, 1 at [1]
GROIN_Y = pair("groin-y", (0.0, 0.03))               # for cloth this far in front of the joint
GROIN_X = pair("groin-x", (0.08, 0.13))              # fading into the body's own share this far from the middle (there it is as gentle)
HIP_FRONT = pair("hip-front", (0.86, 0.94))          # HIP_Z in front, where the skin's share is used lower down
HIP_SMOOTH = float(OPT.get("hip-smooth", 0.012))     # the weights over HIP_Z[0]..1.1 averaged over this much (a Gaussian in space)
LR_Z = pair("lr-z", (0.74, 0.95))
LR_LOW, LR_HIGH = float(OPT.get("lr-low", 0.004)), float(OPT.get("lr-high", 0.060))
SMOOTH_Z = pair("smooth-z", (0.78, 1.07))
SMOOTH_N = int(OPT.get("smooth-n", 16))
LACE_SMOOTH = float(OPT.get("lace-smooth", 0.0))
RIG, BODY = "Armature", f"{BODYTYPE}_NKD_Body_A_Mesh"
SHELL = "Y2K_Jeans"
BY_FUNCTION = ("Y2K_CargoPockets", "Y2K_CargoFlaps")
RIM = (0.0015, 0.0060)                               # from the shell: its own weights up to [0], the function from [1]
ON_SHELL = ("Y2K_Fly", "Y2K_BackPockets", "Y2K_FrontLoops", "Y2K_SideLoops", "Y2K_BackLoop")     # fitted
BAND, PATCH = "Y2K_Waistband", "Y2K_Patch"
BUTTON, TAB, RIVETS, BACKS = "Y2K_Button", "Y2K_WaistTab", "Y2K_Rivets", "Y2K_BackPockets"
UPPER, SOLE, LACES = "Y2K_SneakerUpper", "Y2K_SneakerSole", "Y2K_SneakerLaces"

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
have = sorted(o.name for c in ("Y2K_JeansItem", "Y2K_Sneakers") for o in bpy.data.collections[c].objects)
want = sorted((SHELL, BAND, TAB, PATCH, BUTTON, RIVETS, UPPER, SOLE, LACES) + BY_FUNCTION + ON_SHELL)
if have != want:
    raise SystemExit(f"the collections hold {have}, not this script's pieces {want}")
BONES = [b for s in "LR" for b in (f"Hip_{s}", f"Hip_{s}_Twist_01", f"Hip_{s}_Twist_02", f"Knee_{s}", f"Ankle_{s}", f"Toes_{s}")]


def head(bone):
    return rig.matrix_world @ rig.data.bones[bone].head_local


# Body Type 1's heights carried to this body by its joints (identity on Body Type 1: its numbers stand as they were)
CROTCH_SHIFT = 0.0
if BODYTYPE == "HUM_F":
    def Zm(z):
        return z
else:
    _K1 = [0.0, 0.0729, 0.5632, 1.0154, 1.573]          # HUM_F: floor, Ankle_L, Knee_L, Hip_L heads [measured, above], top
    _K2 = [0.0, head("Ankle_L").z, head("Knee_L").z, head("Hip_L").z,
           max((bpy.data.objects[BODY].matrix_world @ v.co).z for v in bpy.data.objects[BODY].data.vertices)]

    def Zm(z):
        return float(np.interp(z, _K1, _K2))
    ANKLE_Z, HIP_Z, HIP_FRONT, LR_Z, SMOOTH_Z = (tuple(Zm(z) for z in t) for t in (ANKLE_Z, HIP_Z, HIP_FRONT, LR_Z, SMOOTH_Z))
    # the zones that start under the crotch start as far under the jeans' own crotch (the lowest point of the middle
    # seam, Body Type 1: 0.8452): carried by the joints they start 3 cm under it on Body Type 1 but over it on Body
    # Type 3 (crotch 0.786), and the left/right mix there was 4 mm wide (edges at the seam stretched 10x in a sprint)
    _sh = np.array([tuple(p) for p in sl.world_verts(bpy.data.objects[SHELL])])
    _cr = float(_sh[(np.abs(_sh[:, 0]) < 0.003) & (_sh[:, 2] > 0.5), 2].min())
    CROTCH_SHIFT = _cr - 0.8452
    LR_Z, SMOOTH_Z = (0.74 + CROTCH_SHIFT, LR_Z[1]), (0.78 + CROTCH_SHIFT, SMOOTH_Z[1])
    print("OUT heights carried by the joints:", dict(ankle_z=ANKLE_Z, hip_z=HIP_Z, hip_front=HIP_FRONT, lr_z=LR_Z, smooth_z=SMOOTH_Z))


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def pts(obj):
    return np.array([tuple(p) for p in sl.world_verts(obj)])


# ------------------------------------------------------------------------------- the thigh's mix by height [measured]
BV, BW = pts(body), sl.vertex_weights(body)
ZS = np.arange(Zm(0.48), Zm(1.02), 0.01)
THIGH = {}
for s, sg in (("L", 1), ("R", -1)):
    names = (f"Hip_{s}", f"Hip_{s}_Twist_01", f"Hip_{s}_Twist_02")
    rows = []
    for z in ZS:
        sel = [i for i in np.flatnonzero((np.abs(BV[:, 2] - z) < 0.012) & (BV[:, 0] * sg > 0.01) & (np.abs(BV[:, 0]) < 0.26))]
        m = np.array([np.mean([BW[i].get(b, 0.0) for i in sel]) if sel else 0.0 for b in names])
        rows.append(m / m.sum() if m.sum() > 1e-6 else np.array([1.0, 0.0, 0.0]))
    rows = np.array(rows)
    k = np.exp(-0.5 * (np.arange(-9, 10) * 0.01 / 0.03) ** 2)
    k /= k.sum()
    THIGH[s] = np.stack([np.convolve(np.pad(rows[:, j], 9, "edge"), k, "valid") for j in range(3)], 1)


def angle_from(P, joint, axis):
    """Signed side-view angle of each point round a joint from an axis (both as y, z), degrees: - in front, + behind."""
    a = np.arctan2(P[:, 2] - joint.z, P[:, 1] - joint.y) - math.atan2(axis.z, axis.y)
    return np.degrees((a + math.pi) % math.tau - math.pi)


def fan(P, joint, axis, front, back, core, core_t):
    """1 along the axis, falling to 0 with the angle from it."""
    d = angle_from(P, joint, axis)
    lo, hi = (np.where(d <= 0, front[k], back[k]) for k in (0, 1))
    t = 1.0 - ss(0.0, 1.0, (np.abs(d) - lo) / (hi - lo))
    r = np.hypot(P[:, 1] - joint.y, P[:, 2] - joint.z)
    k = ss(0.0, core, r)
    return k * t + (1.0 - k) * core_t


def leg(P, s):
    """Weights (points, BONES) of one leg's function of position."""
    W = np.zeros((len(P), len(BONES)))
    ix = {b: k for k, b in enumerate(BONES)}
    hip, knee, ankle, toes = (head(f"{b}_{s}") for b in ("Hip", "Knee", "Ankle", "Toes"))
    z = P[:, 2]
    thigh = fan(P, knee, hip - knee, KNEE_FRONT, KNEE_BACK, KNEE_CORE, 0.5)
    up = ss(KNEE_REACH[0], KNEE_REACH[1], z - knee.z)
    down = ss(KNEE_REACH[0], KNEE_REACH[1], knee.z - z)
    thigh = (thigh + (1.0 - thigh) * up) * (1.0 - down)
    shin = fan(P, ankle, knee - ankle, FRONT, BACK, CORE, CORE_T)
    shin = shin + (1.0 - shin) * ss(ANKLE_Z[0], ANKLE_Z[1], z)
    dy, dz = P[:, 1] - toes.y, P[:, 2] - toes.z
    b = np.abs(np.degrees(np.arctan2(dz, dy)))
    tt = 1.0 - ss(TOES[0], TOES[1], b)
    r = np.hypot(dy, dz)
    tt = tt * (1.0 - ss(TOE_REACH[0], TOE_REACH[1], r))
    k = ss(0.0, TOE_CORE, r)
    tt = k * tt + (1.0 - k) * np.clip(0.5 + dy / (2 * TOE_CORE), 0.0, 1.0)
    for j, bone in enumerate((f"Hip_{s}", f"Hip_{s}_Twist_01", f"Hip_{s}_Twist_02")):
        W[:, ix[bone]] = thigh * np.interp(z, ZS, THIGH[s][:, j])
    W[:, ix[f"Knee_{s}"]] = (1.0 - thigh) * shin
    foot = (1.0 - thigh) * (1.0 - shin)
    W[:, ix[f"Ankle_{s}"]] = foot * (1.0 - tt)
    W[:, ix[f"Toes_{s}"]] = foot * tt
    return W


def legs(P):
    """Both legs' functions, mixed across the middle near the crotch."""
    wb = LR_LOW + (LR_HIGH - LR_LOW) * ss(LR_Z[0], LR_Z[1], P[:, 2])
    sx = ss(-1.0, 1.0, P[:, 0] / wb)[:, None]
    return sx * leg(P, "L") + (1.0 - sx) * leg(P, "R")


def as_dicts(W, names):
    out = []
    for row in W:
        out.append(sl.finish({names[j]: float(row[j]) for j in np.flatnonzero(row > 0)}))
    return out


# ------------------------------------------------------------------------------- the shell
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
shell = bpy.data.objects[SHELL]
P = pts(shell)
arm = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Scapula", "Cup"))}
ARM = np.array([sum(q.weight for q in v.groups if q.group in arm) for v in body.data.vertices])


def hips_only(tri, c):
    return all(ARM[i] < 0.05 for i in tri.vertices) and Zm(0.75) < c.z < Zm(1.30)


source = sl.SkinSource(body, keep=hips_only, weights=BW)
ALL = sorted(set(BONES) | {"Root_M", "Spine1_M", "Spine2_M"})
ALLIX = {b: k for k, b in enumerate(ALL)}
L_ = legs(P)
Wleg = np.zeros((len(P), len(ALL)))
for k, b in enumerate(BONES):
    Wleg[:, ALLIX[b]] = L_[:, k]
Wbody = Wleg.copy()
top = np.flatnonzero(P[:, 2] > HIP_FRONT[0] - 0.02)
for i in top:
    w = source.weights_at(Vector(P[i]))
    Wbody[i] = 0.0
    for b, x in w.items():
        if b in ALLIX:
            Wbody[i, ALLIX[b]] = x
    Wbody[i] /= Wbody[i].sum()
hj = head("Hip_L")
dy, dz = P[:, 1] - hj.y, hj.z - P[:, 2]
hf = ss(GROIN_Y[0], GROIN_Y[1], dy)
h = ((1.0 - hf) * ss(HIP_Z[0], HIP_Z[1], P[:, 2]) + hf * ss(HIP_FRONT[0], HIP_FRONT[1], P[:, 2]))[:, None]
W = Wleg * (1.0 - h) + Wbody * h
# in front of the hip joint the pelvis' share follows the angle round the joint
PEL = [ALLIX[b] for b in ("Root_M", "Spine1_M", "Spine2_M")]
ramp = np.clip((np.degrees(np.arctan2(np.maximum(dy, 1e-6), dz)) - GROIN[0]) / (GROIN[1] - GROIN[0]), 0.0, 1.0)
f = hf * (1.0 - ss(GROIN_X[0], GROIN_X[1], np.abs(P[:, 0]))) * ss(0.70 + CROTCH_SHIFT, 0.78 + CROTCH_SHIFT, P[:, 2])
share = W[:, PEL].sum(1)
s_new = share * (1.0 - f) + ramp * f
pelvis = np.where(Wbody[:, PEL].sum(1, keepdims=True) > 0.02, Wbody[:, PEL] / np.maximum(Wbody[:, PEL].sum(1, keepdims=True), 1e-9), [1.0, 0.0, 0.0])
limb = W.copy()
limb[:, PEL] = 0.0
none = limb.sum(1) < 0.02
limb[none] = Wleg[none]
limb /= limb.sum(1, keepdims=True)
Wn = limb * (1.0 - s_new)[:, None]
Wn[:, PEL] = pelvis * s_new[:, None]
W = np.where((f > 0)[:, None], Wn, W)
# smooth on the mesh over the hips (vertices at one place, across cut seams, count as one)
key = {}
place = np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in P])
E = np.array([e.vertices[:] for e in shell.data.edges])
E = np.unique(np.sort(place[E], axis=1), axis=0)
E = E[E[:, 0] != E[:, 1]]
first = np.zeros(len(key), int)
first[place[::-1]] = np.arange(len(P))[::-1]
Wp, Pp = W[first], P[first]
zone = (ss(SMOOTH_Z[0], SMOOTH_Z[0] + 0.06, Pp[:, 2]) * (1.0 - ss(SMOOTH_Z[1] - 0.05, SMOOTH_Z[1], Pp[:, 2])))[:, None]
deg = np.bincount(E.ravel(), minlength=len(key)).astype(float)[:, None]
for _ in range(SMOOTH_N):
    acc = np.zeros_like(Wp)
    np.add.at(acc, E[:, 0], Wp[E[:, 1]])
    np.add.at(acc, E[:, 1], Wp[E[:, 0]])
    Wp = Wp + zone * 0.5 * (acc / np.maximum(deg, 1.0) - Wp)
if HIP_SMOOTH > 0:                                    # the mesh passes leave the body's facets; cloth folds over on the noise
    near = np.flatnonzero(Pp[:, 2] > Zm(0.90))
    Q, Wq = Pp[near], Wp[near]
    out = np.zeros_like(Wq)
    for a in range(0, len(Q), 1500):
        d2 = ((Q[a:a + 1500, None, :] - Q[None, :, :]) ** 2).sum(2)
        k = np.where(d2 < (3 * HIP_SMOOTH) ** 2, np.exp(-d2 / (2 * HIP_SMOOTH ** 2)), 0.0)
        out[a:a + 1500] = k @ Wq / k.sum(1, keepdims=True)
    hz = ss(Zm(0.93), Zm(0.97), Q[:, 2])[:, None]
    Wp[near] = Wq * (1.0 - hz) + out * hz
W = Wp[place]
results = {SHELL: as_dicts(W, ALL)}
sl.bind(shell, rig, results[SHELL])

# ------------------------------------------------------------------------------- trims and sneakers
ALLBONES = [b.name for b in rig.data.bones]
for o in bpy.data.objects:                            # the poses below update the scene once per move
    for m in o.modifiers:
        m.show_viewport = False
_up, _forward, _lateral = sl.check_garment()["_axes"](rig)
both = lambda bone, axis, l, r=None: [(bone + "_L", axis, l), (bone + "_R", axis, l if r is None else r)]
SKEL = anim_poses.Skeleton(BODYTYPE)


def game_frames(tag, times):
    an = anim_poses.Animation(ROOT / f"reference/game/anims/{BODYTYPE}_Rig_DFLT_{tag}.dae")
    return [sl.game_mats(anim_poses.world_deltas(SKEL, an, t), ALLBONES) for t in times]


def samples(P, weights, mats):
    """fit_to_surface's samples from bone matrices: per pose the surface's deformed vertices and the matrices by bone."""
    W = sl.weight_matrix(weights, ALLBONES)
    return [([Vector(v) for v in sl.deform(P, W, M)], {b: Matrix(M[k]) for k, b in enumerate(ALLBONES)}) for M in mats]


def fitted(points, surface, weights, mats, mu=0.0003 ** 2):
    surface.data.calc_loop_triangles()
    return sl.fit_to_surface(points, sl.world_verts(surface), [tuple(t.vertices) for t in surface.data.loop_triangles], weights,
                             samples(pts(surface), weights, mats), mu)


_std, _bod = sl.standard_poses(rig), sl.body_poses(rig)
TRIM_POSES = [sl.bone_mats(rig, d[k], ALLBONES) for d, names in ((_std, ("stride", "sit", "pelvis-tilt", "pelvis-twist")),
              (_bod, ("leg-side-30", "leg-back-20", "spine-forward-25", "spine-back-15", "spine-side-15", "spine-twist-20"))) for k in names]
TRIM_POSES += game_frames("LOCO_Walk_F_Peace_01", (0.2, 0.7, 1.2, 1.7)) + game_frames("LOCO_Run_F_Peace_01", (0.1, 0.4, 0.8, 1.2)) + game_frames("LOCO_Sprint_F_Combat_01", (0.1, 0.4, 0.8, 1.1))
on_shell = sl.SkinSource(shell, weights=results[SHELL])
fits = {}
for n in BY_FUNCTION:
    V = sl.world_verts(bpy.data.objects[n])
    fn = as_dicts(legs(pts(bpy.data.objects[n])), BONES)
    res = []
    for p, w in zip(V, fn):
        d = on_shell.tree.find_nearest(p)[3]
        k = 1.0 - float(ss(RIM[0], RIM[1], d))
        if k > 0:
            mix = {}
            sl.add(mix, on_shell.weights_at(p), k)
            sl.add(mix, w, 1.0 - k)
            w = sl.finish(mix)
        res.append(w)
    results[n] = res
for n in ON_SHELL:
    results[n], b4, af = fitted(sl.world_verts(bpy.data.objects[n]), shell, results[SHELL], TRIM_POSES)
    fits[n] = dict(copied_mm=b4, fitted_mm=af)
    print(f"OUT {n}: largest misfit to the bent shell, copied weights {b4} mm, fitted {af} mm")


def copied(name, source):
    return [sl.finish(source.weights_at(p)) for p in sl.world_verts(bpy.data.objects[name])]


for n in (BAND, TAB):
    results[n] = copied(n, on_shell)
results[PATCH] = copied(PATCH, sl.SkinSource(bpy.data.objects[BAND], weights=results[BAND]))
results[BUTTON] = copied(BUTTON, sl.SkinSource(bpy.data.objects[TAB], weights=results[TAB]))
on_backs = sl.SkinSource(bpy.data.objects[BACKS], weights=results[BACKS])
results[RIVETS] = []
for p in sl.world_verts(bpy.data.objects[RIVETS]):
    src = min((on_shell, on_backs), key=lambda q: q.tree.find_nearest(p)[3] - (0.004 if q is on_backs else 0.0))
    results[RIVETS].append(sl.finish(src.weights_at(p)))
results[RIVETS] = sl.spatial_smooth(sl.world_verts(bpy.data.objects[RIVETS]), results[RIVETS], 0.0015)   # no tearing where the nearest surface changes
for n in (UPPER, SOLE):
    results[n] = as_dicts(legs(pts(bpy.data.objects[n])), BONES)
upper = bpy.data.objects[UPPER]
sl.bind(upper, rig, results[UPPER])
FIT_POSES = [both("Ankle", _lateral, 20), both("Ankle", _lateral, 25), both("Ankle", _lateral, -30), both("Ankle", _forward, 15, -15),
             both("Ankle", _forward, -12, 12), both("Toes", _lateral, 35), both("Toes", _lateral, 40),
             both("Ankle", _lateral, -15) + both("Toes", _lateral, 30)]
results[LACES], before, after = fitted(sl.world_verts(bpy.data.objects[LACES]), upper, results[UPPER], [sl.bone_mats(rig, m, ALLBONES) for m in FIT_POSES])
print(f"OUT {LACES}: largest misfit to the bent upper, copied weights {before} mm, fitted {after} mm")
if LACE_SMOOTH > 0:
    results[LACES] = sl.spatial_smooth(sl.world_verts(bpy.data.objects[LACES]), results[LACES], LACE_SMOOTH)
summaries = {}
for n, w in results.items():
    o = bpy.data.objects[n]
    sl.bind(o, rig, w)
    summaries[n] = sl.summary(o, w)
    print("OUT " + summaries[n])
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = True
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(
    knee_front=KNEE_FRONT, knee_back=KNEE_BACK, knee_core=KNEE_CORE, knee_reach=KNEE_REACH, ankle_front=FRONT, ankle_back=BACK,
    ankle_z=ANKLE_Z, toes=TOES, toe_reach=TOE_REACH, hip_z=HIP_Z, hip_front=HIP_FRONT, groin=GROIN, groin_y=GROIN_Y, groin_x=GROIN_X, hip_smooth=HIP_SMOOTH,
    lr_z=LR_Z, lr=(LR_LOW, LR_HIGH), smooth_z=SMOOTH_Z, smooth_n=SMOOTH_N, lace_smooth=LACE_SMOOTH,
    laces_fit=dict(copied_mm=before, fitted_mm=after), trim_fit=fits, summaries=summaries), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
