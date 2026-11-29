"""Mosh Pit Buckle Boots, stage 4: skin weights for the boots' four pieces (HUM_F, projects/mosh-pit-boots).

Run after tools/create_mosh_pit_boot_straps.py (which runs the shell's script, rebuilding the pieces and so dropping their
weights), or on the saved workbench:

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/skin_mosh_pit_boots.py -- [--save] [--report=<json>] [--copy-only]
          [--front=a,b] [--back=a,b] [--core=m] [--core-t=t] [--toes=a,b|none] [--toe-reach=m,m] [--toe-core=m]
          [--buckles=rigid|fitted] [--patch=r_in,r_out|none] [--patch-vary=w] [--patch-straps=0|1] [--fit-extra=1|0]

Then tools/check_mosh_pit_boots_poses.py (the pose gate).

Method: references/skinning.md of the bg3-outfit-blender skill, "Closed footwear", on skinlib:
- The upper (shaft, heel counter, vamp, toe, tongue, rolled rim and facing) and the sole take one function of position,
  sl.FootwearWeights: Knee's share by the side-view angle round the ankle joint from the shin's axis, the rest on the
  foot, with Toes by the angle round the Toes head. The shaft above the ankle comes out Knee 1.0, as the shin's skin
  under it is from z 0.10 up [measured below]: the shin stays drawn under the boot (plan 5.3), so shaft and shin move
  as one wherever both are on the knee alone.
- The ramps are the Aerobics sneakers' (passed in game) but two, widened for the game's other loops
  (tools/anim_poses.py: sneak bends the toes 69 deg, sneak_walk the ankle 45 up, the jump 57; a ramp over s degrees
  folds past s/1.5). Toes 45-135 folded the lugged sole at the ball in sneak; 20-160 cleared it. Front 10-85 folded the
  instep in the jump and sneak walk; 10-100 cleared most of it (a start under 10 put the top straps' shaft on the foot).
  Behind, past 110 the upper and the sole shear at the welt (30-150: 17,234 pairs in the kneel), so the back stays.
  Trials 2026-11-28, docs/developer-handbook.md.
- The straps and their tails lie 0.25-0.55 mm over the upper (create_mosh_pit_boot_straps.py), so they start from the
  upper's weights at the nearest point and are fitted to the bound upper (skinlib.fit_to_surface) over Dorothy's eight
  ankle and toe bends (sl.foot_poses), as the Aerobics facings are.
- Each buckle (frame and prong) is rigid ("rigid"): one weight set (plan 5.2: buckles rigid). The lowest sits on the
  ankle bone, where the shell's weights vary by 0.65 across it: there the shell is stiffened round it (sl.stiff_patch,
  PATCH) and the buckle takes the patch's set; elsewhere it takes the fitted strap's at its centre. "fitted" fits every
  buckle vertex to the bound strap instead, for comparison (its frame bends, and crosses its prong).
Each vertex keeps at most four influences, weights under 0.01 dropped, normalized (skinlib.finish).
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
COPY_ONLY = "--copy-only" in ARGS
RIG, BODY = "Armature", "HUM_F_NKD_Body_A_Mesh"
UPPER, SOLE, STRAPS, BUCKLES = "MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles"
BY_FUNCTION = (UPPER, SOLE)
COLL, ATTR = "MP_Boots", "MP_Region"
FRAME_TAG, PRONG_TAG = 68, 69                         # create_mosh_pit_boots.py REGIONS
REPORT = Path(OPT.get("report", ROOT / "projects/mosh-pit-boots/review/stage4-boots-skin.json"))


def pair(key, default):
    return tuple(float(v) for v in OPT[key].split(",")) if key in OPT else default


FRONT = pair("front", (10.0, 100.0))                  # the Aerobics sneakers' 10-85, widened (trials, below)
BACK = pair("back", (20.0, 110.0))                    # the sneakers'; past 110 the upper and sole shear at the welt
CORE = float(OPT.get("core", 0.030))
CORE_T = float(OPT.get("core-t", 0.5))
TOES = None if OPT.get("toes") == "none" else pair("toes", (20.0, 160.0))   # the sneakers' 45-135, widened
TOE_REACH = pair("toe-reach", (0.10, 0.14))
TOE_CORE = float(OPT.get("toe-core", 0.010))
BUCKLE_MODE = OPT.get("buckles", "rigid")
PATCH = None if OPT.get("patch") == "none" else pair("patch", (0.028, 0.050))   # m round each buckle [mine]
PATCH_VARY = float(OPT.get("patch-vary", 0.02))      # only where the weights under a buckle vary by more [mine]
PATCH_STRAPS = OPT.get("patch-straps", "0") == "1"
FIT_EXTRA = OPT.get("fit-extra", "0") == "1"

rig = bpy.data.objects[RIG]
coll = sorted(o.name for o in bpy.data.collections[COLL].objects)
if coll != sorted((UPPER, SOLE, STRAPS, BUCKLES)):
    raise SystemExit(f"{COLL} holds {coll}, not this script's pieces")
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

FW = sl.FootwearWeights(rig, FRONT, BACK, CORE, CORE_T, TOES, TOE_REACH, TOE_CORE)

# ------------------------------------------------------------------ the shin's skin under the boot, as measured
body = bpy.data.objects[BODY]
_bw, _bv = sl.vertex_weights(body), sl.world_verts(body)
_shin = [w.get("Knee_L", 0.0) for p, w in zip(_bv, _bw) if p.x > 0.03 and 0.10 <= p.z <= 0.37]
print(f"OUT the body's left shin z 0.10-0.37: {len(_shin)} vertices, Knee_L share min {min(_shin):.3f}"
      f" mean {sum(_shin) / len(_shin):.3f}")

# ------------------------------------------------------------------ the buckles: frames and prongs, grouped
bk = bpy.data.objects[BUCKLES]
me = bk.data
tag = me.attributes[ATTR]
BV = sl.world_verts(bk)
parent = list(range(len(me.vertices)))


def root(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for f in me.polygons:
    a = root(f.vertices[0])
    for v in f.vertices[1:]:
        b = root(v)
        if a != b:
            parent[b] = a
vtag = {}
for f in me.polygons:
    for v in f.vertices:
        vtag[v] = tag.data[f.index].value
parts = {}
for i in range(len(me.vertices)):
    parts.setdefault(root(i), []).append(i)
frames = [vs for vs in parts.values() if vtag[vs[0]] == FRAME_TAG]
prongs = [vs for vs in parts.values() if vtag[vs[0]] == PRONG_TAG]
centre = lambda vs: sum((BV[i] for i in vs), Vector()) / len(vs)  # noqa: E731
fc = [centre(vs) for vs in frames]
groups = [list(vs) for vs in frames]
for vs in prongs:
    c = centre(vs)
    k = min(range(len(fc)), key=lambda j: (fc[j] - c).length)
    groups[k] += vs
print(f"OUT {BUCKLES}: {len(frames)} frames, {len(prongs)} prongs, {len(parts)} parts")
if len(frames) != 8 or len(prongs) != 8:
    raise SystemExit("expected four buckles a boot, each one frame and one prong")

# ------------------------------------------------------------------ the shell, by position
results = {n: [FW(p) for p in sl.world_verts(bpy.data.objects[n])] for n in BY_FUNCTION}

# ------------------------------------------------------------------ the leather under each buckle, stiffened
upper = bpy.data.objects[UPPER]
_usrc = sl.SkinSource(upper, weights=results[UPPER])
PATCHES = []
_uv = sl.world_verts(upper)
for c in fc:
    q = _usrc.tree.find_nearest(c)[0]
    wc = FW(q)
    near = [FW(p) for p in _uv if (p - c).length < (PATCH or (0.028,))[0]]
    vary = max((abs(w.get(b, 0.0) - wc.get(b, 0.0)) for w in near for b in set(w) | set(wc)), default=0.0)
    PATCHES.append((c, wc, vary))
    print(f"OUT buckle at ({c.x:+.3f}, {c.y:+.3f}, {c.z:+.3f}): the upper's weights under it vary by {vary:.3f}"
          + (" -> stiffened" if PATCH is not None and vary > PATCH_VARY else ""))


def stiffen(name, weights):
    if PATCH is None:
        return weights
    pts = sl.world_verts(bpy.data.objects[name])
    for c, wc, vary in PATCHES:
        if vary > PATCH_VARY:
            weights = sl.stiff_patch(pts, weights, c, wc, *PATCH)
    return weights


for n in BY_FUNCTION:
    results[n] = stiffen(n, results[n])

# ------------------------------------------------------------------ the straps, fitted to the bound upper
FIT_POSES = list(sl.foot_poses(rig).values())         # Dorothy's eight ankle and toe bends
if FIT_EXTRA:                                         # and the game's bigger ones: sneak_walk's ankle 45 up, jump's
    _lat = sl.check_garment()["_axes"](rig)[2]        # 45-60 either way, sneak's toes 69 (anim_poses.py, 2026-11-28)
    FIT_POSES += [[(f"{b}_{s}", _lat, d) for s in "LR"] for b, d in (("Ankle", 45), ("Ankle", -45), ("Toes", 69))]
FIT_MU = 0.0003 ** 2                                  # a whole weight costs as much as a 0.3 mm misfit (skinlib default)
sl.bind(upper, rig, results[UPPER])
fit = {}


def fit_on(name, surface, samples=None):
    so = bpy.data.objects[surface]
    sv = sl.world_verts(so)
    so.data.calc_loop_triangles()
    st = [tuple(t.vertices) for t in so.data.loop_triangles]
    smp = samples or sl.posed_samples(rig, so, FIT_POSES)
    pts = sl.world_verts(bpy.data.objects[name])
    w, before, after = sl.fit_to_surface(pts, sv, st, results[surface], smp, FIT_MU, COPY_ONLY)
    fit[name] = {"on": surface, "copied_mm": before, "fitted_mm": after}
    print(f"OUT {name}: largest misfit to the bent {surface} over {len(FIT_POSES)} poses, copied weights {before} mm,"
          f" fitted {after} mm")
    return w


results[STRAPS] = fit_on(STRAPS, UPPER)
if PATCH_STRAPS:
    results[STRAPS] = stiffen(STRAPS, results[STRAPS])

# how far the straps lie off the upper (they should all lie on it)
_st = bpy.data.objects[STRAPS]
_src = sl.SkinSource(upper, weights=results[UPPER])
_off = [(_src.tree.find_nearest(p)[3], p) for p in sl.world_verts(_st)]
_far = max(_off, key=lambda e: e[0])
print(f"OUT {STRAPS}: farthest vertex from the upper {_far[0] * 1000:.2f} mm at "
      f"({_far[1].x:+.4f}, {_far[1].y:+.4f}, {_far[1].z:+.4f})")

strap_src = sl.SkinSource(_st, weights=results[STRAPS])
bw = [None] * len(me.vertices)
buckle_report = []
if BUCKLE_MODE == "rigid":
    for vs, c, (_, wp, vary) in zip(groups, fc, PATCHES):
        q = strap_src.tree.find_nearest(c)[0]
        w = wp if PATCH is not None and vary > PATCH_VARY else sl.finish(strap_src.weights_at(c))
        for i in vs:
            bw[i] = w
        buckle_report.append({"centre": [round(x, 4) for x in c], "over_strap_mm": round((c - q).length * 1000, 2),
                              "weights": {b: round(x, 3) for b, x in sorted(w.items(), key=lambda e: -e[1])}})
    results[BUCKLES] = bw
else:
    sl.bind(_st, rig, results[STRAPS])
    results[BUCKLES] = fit_on(BUCKLES, STRAPS)
for r in buckle_report:
    print("OUT buckle", r)

summaries = {}
for name, weights in results.items():
    obj = bpy.data.objects[name]
    sl.bind(obj, rig, weights)
    summaries[name] = sl.summary(obj, weights)
    print("OUT " + summaries[name])

# ------------------------------------------------------------------ where the leg's share falls (left side)
knee = {n: [w.get("Knee_L", 0.0) for p, w in zip(sl.world_verts(bpy.data.objects[n]), results[n]) if p.x > 0]
        for n in results}
share = {n: {"min": round(min(v), 3), "max": round(max(v), 3)} for n, v in knee.items() if v}
print("OUT Knee_L share per piece (left):", share)
uv = sl.world_verts(upper)
landmarks = {}
for z in [0.02 + 0.01 * i for i in range(34)]:        # the upper's front-most and back-most points per height
    ring = [p for p in uv if p.x > 0 and abs(p.z - z) < 0.003]
    if ring:
        f, b = max(ring, key=lambda p: p.y), min(ring, key=lambda p: p.y)
        landmarks[f"{z:.2f}"] = {"front_y": round(f.y, 4), "front_deg": round(FW.from_shin(f), 1),
                                 "front_t": round(FW.leg_share(f), 3), "back_y": round(b.y, 4),
                                 "back_deg": round(FW.from_shin(b), 1), "back_t": round(FW.leg_share(b), 3)}
        print(f"OUT upper z {z:.2f}: front y {f.y:+.4f} {FW.from_shin(f):+6.1f} deg t {FW.leg_share(f):.3f} | "
              f"back y {b.y:+.4f} {FW.from_shin(b):+6.1f} deg t {FW.leg_share(b):.3f}")
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps({
    "front_deg": FRONT, "back_deg": BACK, "core_m": CORE, "core_t": CORE_T, "toes_deg": TOES, "toe_core_m": TOE_CORE,
    "toe_reach_m": TOE_REACH, "buckles": BUCKLE_MODE, "patch_m": PATCH, "shin_axis_deg": round(math.degrees(FW.shin["L"]), 2),
    "joint_L": [round(c, 4) for c in FW.joint["L"]], "toes_L": [round(c, 4) for c in FW.toes["L"]],
    "strap_farthest_from_upper_mm": round(_far[0] * 1000, 2), "fit": fit, "buckle_weights": buckle_report,
    "knee_share_left": share, "upper_landmarks": landmarks, "summaries": summaries}, indent=2) + "\n", encoding="utf-8")
print("OUT report", REPORT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
