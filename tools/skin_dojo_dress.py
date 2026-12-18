"""Dojo Outfit, stage 8 (assembly) of the blind tailor's dress: skin weights for DJ_Dress and DJ_Obi (HUM_F). Run after
tools/create_dojo_dress_blind.py and tools/create_dojo_obi.py:

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/skin_dojo_dress.py -- [--save] [--skirt-sigma=0.035] [--mid-x=0.05]

Method: references/skinning.md of the outfit skill; each part by the nearest recipe that passed in game.
- The bodice and its collar bands (every face above the panels): skinlib.fitted_top_weights, as the Kunoichi top
  (a close top with no sleeves, made in MD, passed in game): panel_arm 1.01, trims read from the surface.
- The two panels (the build sheet: "skinned to the legs first"): the Dragon Officer skirt's recipe (passed in game):
  the skin's weights at the nearest place on the torso and thighs, smoothed across the panel (SKIRT_SIGMA), shared
  between the legs toward the centre line (MID_X), eased from the waist seam's own weights over EASE below it.
- Since build sheet v5 (2026-12-16) the panels are DJ_Panels (cloth) and DJ_Panels_Proxy: the same recipe held, and
  under the hold the drive's target hangs from the pelvis and thighs (the Kunoichi half-skirt's); the proxy takes the
  panels' weights at its points.
- DJ_Obi: the dress's weights under it, smoothed 30 mm (the Dragon Officer belt's recipe).
Which piece a dress vertex belongs to: the piece of the nearest vertex of the brought-in sheet
(projects/dojo/md/dress-bench-ctl-owners.json).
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
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
TAG = OPT.get("tag", "bench-ctl")
SKIRT_SIGMA = float(OPT.get("skirt-sigma", 0.035))   # m [example: Dragon Officer, passed in game]
MID_X = float(OPT.get("mid-x", 0.05))                # m [example: Dragon Officer]
EASE = float(OPT.get("ease", 0.06))                  # m below the waist seam [example: Dragon Officer]
PANELS = ("FrontPanel", "BackPanel_L", "BackPanel_R")
REPORT = ROOT / "projects/dojo-clothes/review/stage8-skin.json"
MD = ROOT / "projects/dojo/md"

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
dress = bpy.data.objects["DJ_Dress"]
obi = bpy.data.objects["DJ_Obi"]


def out(*a):
    print("OUT", *a, flush=True)


def swap(b):
    for a_, c_ in (("_L_", "_R_"), ("_R_", "_L_")):
        if a_ in b:
            return b.replace(a_, c_)
    if b.endswith("_L"):
        return b[:-2] + "_R"
    if b.endswith("_R"):
        return b[:-2] + "_L"
    return b


def mix(a, b, t):
    acc = {}
    sl.add(acc, a, 1 - t)
    sl.add(acc, b, t)
    return sl.finish(acc)


# which piece each dress vertex is from
sheet = [tuple(float(t) for t in ln.split()[1:4]) for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("v ")]
owners = json.loads((MD / f"dress-{TAG}-owners.json").read_text())
kd = KDTree(len(sheet))
for i, p in enumerate(sheet):
    kd.insert(p, i)
kd.balance()
DV = sl.world_verts(dress)
piece = [owners[kd.find(v)[1]] for v in DV]
# build sheet v5 (2026-12-16): the panels are their own cloth mesh, DJ_Panels, moved by DJ_Panels_Proxy
panels = bpy.data.objects.get("DJ_Panels")
proxy = bpy.data.objects.get("DJ_Panels_Proxy")
if panels is not None:
    piece = ["bodice"] * len(DV)
skirt = [i for i, n in enumerate(piece) if n in PANELS]
top = [i for i, n in enumerate(piece) if n not in PANELS]

# ---- the bodice: the Kunoichi top's recipe
# the armpit (the user, 2026-12-16: "fix ... armpit"): the arm came 16 mm through the back of the armhole's bottom in
# idle, where the drape stands off under the arm. Tried 2026-12-16: 12 passes of the armpit's smoothing over 45 mm round
# the fault (pit-at=0.13,-0.05,1.38): no change (222 crossings, 16-19 mm). The tee's defaults are kept; options stay.
PIT_AT = tuple(float(x) for x in OPT.get("pit-at", "0.150,-0.028,1.396").split(","))
W = sl.fitted_top_weights(dress, body, "DJ_Region", panel_tags=(1, 2), trims="surface", panel_arm=1.01,
                          pit_at=PIT_AT, pit_r=float(OPT.get("pit-r", 0.030)), pit_n=int(OPT.get("pit-n", 4)))

# ---- the panels: the Dragon Officer skirt's recipe
BW = sl.vertex_weights(body)

# the back of the armhole's bottom stands off the side (the drape's gape) where the arm settles in idle: the cloth
# there is pushed by the arm, as a sleeveless armhole is, so it takes a share of the upper arm's own weights, most at
# the edge round PIT_AT and none past ARM_R (pit smoothing alone, 12 passes over 45 mm, left the arm 16 mm through)
# off by default: tried 0.6 on 2026-12-16 and the arm came 8-15 mm through in idle instead of 16, but the side of the
# body 11-13 mm through the same cloth (358 crossings, from 54): no better. The cure is the cut (the gape), not the weights
ARM_R, ARM_SHARE = float(OPT.get("arm-r", 0.05)), float(OPT.get("arm-share", 0.0))
arm_src = sl.SkinSource(body, lambda tri, c: sum(x for i in tri.vertices for b, x in BW[i].items()
                                                  if b.startswith("Shoulder")) / 3 > .5 and c.z > 1.2, BW)
n_arm = 0
for i, p in enumerate(DV):
    q = Vector((abs(p.x), p.y, p.z))
    d = (q - Vector(PIT_AT)).length
    if d >= ARM_R or piece[i] in PANELS:
        continue
    t_ = 1 - d / ARM_R
    t_ = ARM_SHARE * t_ * t_ * (3 - 2 * t_)
    W[i] = mix(W[i], sl.finish(arm_src.weights_at(p)), t_)
    n_arm += 1


def arm_share(tri):
    return max(sum(x for b, x in BW[i].items() if b.startswith(("Shoulder", "Elbow", "Wrist", "Finger")))
               for i in tri.vertices)


src = sl.SkinSource(body, lambda tri, c: abs(c.x) < 0.30 and 0.45 < c.z < 1.25 and arm_share(tri) < 0.05, BW)
kt = KDTree(len(top))
for k, i in enumerate(top):
    kt.insert(DV[i], k)
kt.balance()
# the waist seam's height round the dress: the bodice's points nearest each panel point's column at 1.23
waist = [DV[i] for i in top if DV[i].z < 1.26]
kw = KDTree(len(waist))
for k, p in enumerate(waist):
    kw.insert(p, k)
kw.balance()


def panel_weights(PTS):
    """The Dragon Officer skirt's recipe on the panel points PTS: the skin's smoothed, shared toward the middle,
    eased from the waist seam's own weights"""
    raw = [sl.finish(src.weights_at(p)) for p in PTS]
    smooth = sl.spatial_smooth(PTS, raw, SKIRT_SIGMA)
    res = []
    for k, p in enumerate(PTS):
        m = float(np.clip((MID_X - abs(p.x)) / (MID_X - 0.02), 0, 1))
        m = 0.5 * m * m * (3 - 2 * m)
        if m > 0:
            smooth[k] = mix(smooth[k], {swap(b): x for b, x in smooth[k].items()}, m)
        q, j, _ = kw.find(Vector((p.x, p.y, 1.23)))
        t = float(np.clip((q.z - p.z) / EASE, 0, 1))
        t = t * t * (3 - 2 * t)
        _, jt, _ = kt.find(q)
        res.append(mix(W[top[jt]], smooth[k], t))
    return res


for i, w in zip(skirt, panel_weights([DV[i] for i in skirt])):
    W[i] = w
sl.bind(dress, rig, W)

# ---- the panels as cloth (build sheet v5): the held part as above; under the hold the drive's target hangs from the
# pelvis and the thighs (the Kunoichi half-skirt's, references/cloth.md §3: the skin's weights kept down to HANG_TOP,
# then more and more of each thigh, SKIRT_LEGS of it by .80 above the sole, the rest on the pelvis)
HANG_TOP = tuple(float(x) for x in OPT.get("hang-top", ".84,.89").split(","))   # [example: Kunoichi]
SKIRT_LEGS = float(OPT.get("skirt-legs", .5))                                  # [example: Kunoichi]
SOLE = min(p.z for p in sl.world_verts(body))


def hang(PTS, Wl):
    res = []
    for p, w in zip(PTS, Wl):
        z = p.z - SOLE
        top_ = float(np.clip((z - HANG_TOP[0]) / (HANG_TOP[1] - HANG_TOP[0]), 0, 1))
        top_ = top_ * top_ * (3 - 2 * top_)
        if top_ >= 1:
            res.append(w)
            continue
        f = float(np.clip((1.02 - z) / (1.02 - .80), 0, 1))
        f = SKIRT_LEGS * f * f * (3 - 2 * f)
        lf = float(np.clip((p.x + .06) / .12, 0, 1))
        lf = lf * lf * (3 - 2 * lf)
        tgt = sl.finish({"Root_M": 1 - f, "Hip_L": f * lf, "Hip_R": f * (1 - lf)})
        res.append(mix(tgt, w, top_))
    return res


WP = WX = None
if panels is not None:
    PV_ = sl.world_verts(panels)
    WP = hang(PV_, panel_weights(PV_))
    sl.bind(panels, rig, WP)

# ---- the obi: the dress's weights under it, smoothed along the band
dsrc = sl.SkinSource(dress, None, W, DV)
OV = sl.world_verts(obi)
WO = sl.spatial_smooth(OV, [sl.finish(dsrc.weights_at(p)) for p in OV], 0.03)
sl.bind(obi, rig, WO)

# the dress under the obi and just round it takes the obi's own field (skinning.md, "Stacked layers at one place";
# the user, 2026-12-16: "fix the obi"): it crossed the obi in every frame of every loop on its own weights. Full
# within the obi's height, eased over OBI_EASE above and below.
OBI_Z = (min(p.z for p in OV), max(p.z for p in OV))
OBI_EASE = float(OPT.get("obi-ease", 0.04))
osrc = sl.SkinSource(obi, None, WO, OV)
n_obi = 0
for i, p in enumerate(DV):
    dz = max(OBI_Z[0] - p.z, p.z - OBI_Z[1], 0.0)
    if dz >= OBI_EASE:
        continue
    t_ = 1 - dz / OBI_EASE
    t_ = t_ * t_ * (3 - 2 * t_)
    W[i] = mix(W[i], sl.finish(osrc.weights_at(p)), t_)
    n_obi += 1
sl.bind(dress, rig, W)
if panels is not None:                     # the panels' tops lie under the obi too; then the proxy from the panels
    for i, p in enumerate(PV_):
        dz = max(OBI_Z[0] - p.z, p.z - OBI_Z[1], 0.0)
        if dz < OBI_EASE:
            t_ = 1 - dz / OBI_EASE
            WP[i] = mix(WP[i], sl.finish(osrc.weights_at(p)), t_ * t_ * (3 - 2 * t_))
    sl.bind(panels, rig, WP)
    psrc = sl.SkinSource(panels, None, WP, PV_)
    WX = [sl.finish(psrc.weights_at(p)) for p in sl.world_verts(proxy)]
    sl.bind(proxy, rig, WX)


def mean_w(idx, Wl):
    acc = {}
    for i in idx:
        for b, x in Wl[i].items():
            acc[b] = acc.get(b, 0) + x / len(idx)
    return {b: round(x, 2) for b, x in sorted(acc.items(), key=lambda e: -e[1])[:6]}


if panels is not None:
    hem = [i for i, p in enumerate(PV_) if p.z < min(q.z for q in PV_) + 0.05]
    hem_w = mean_w(hem, WP)
else:
    hem = [i for i in skirt if DV[i].z < min(DV[k].z for k in skirt) + 0.05]
    hem_w = mean_w(hem, W)
rep = dict(top_points=len(top), skirt_points=len(skirt), skirt_sigma_mm=SKIRT_SIGMA * 1000, mid_x_mm=MID_X * 1000,
           ease_mm=EASE * 1000, obi_field_points=n_obi, arm_points=n_arm, pit_at=PIT_AT, hem_mean=hem_w, panels=panels is not None, obi_mean=mean_w(range(len(OV)), WO))
out(json.dumps(rep))
REPORT.write_text(json.dumps(rep, indent=1) + "\n")
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
