"""Aerobics Instructor Outfit, stage 4: skin weights for the footwear item's seven pieces (HUM_F).

Run after create_aerobics_sneakers.py and create_aerobics_legwarmers.py, which rebuild their pieces and so drop
the weights:

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/skin_aerobics_footwear.py -- [--save] [--report=<json>] [--copy-only]
          [--front=a,b] [--back=a,b] [--core=m] [--core-t=t] [--toes=a,b] [--toe-reach=m,m] [--toe-core=m]
          [--lace-smooth=m] [--eyelets-on=facings|upper]

Then tools/check_aerobics_footwear_poses.py (the pose gate) and tools/render_aerobics_poses.py item=footwear.

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib. tools/skin_dorothy_boots.py is the
model; its boots shipped in Derethee. Measured on the workbench's HUM_F body (2026-11-23):
- bone heads Knee_L (0.0987, -0.0134, 0.5632), Ankle_L (0.0987, -0.0562, 0.0729), Toes_L (0.0987, 0.0647,
  0.0143); the right side mirrors them. In the side view the shin's axis (Ankle head to Knee head) stands 85 deg
  above the forward horizontal.
- the body's skin below the knee is Knee_L 1.0 from z 0.10 up to 0.52. Its Knee/Ankle blend runs from z 0.04
  (Knee 0.05) through 0.06 (0.15-0.20) and 0.08 (0.53-0.73) to 0.10. The foot is Ankle, with Toes across the
  ball (0.81 at the front at z 0).
- the item masks feet (150) and shins (36, z 0.095-0.371), so none of the skin under the shoe or the warmer's
  lower part is drawn. The visible skin beside the item is the calf above 0.371, under the warmer's cuff.
- the game's HUM_F loops [measured, tools/anim_poses.py and the pose check]: ankle up to 19 deg (run), pointed
  to 40 (sprint), toes up to 32 (sprint) and down to 8 (walk), knee to 135 (sprint).

One function of position weights the upper, sole, padded tongue top and warmer (skinning.md: give one weight
function to parts that meet):
- Knee's share t is a function of the angle round the ankle joint in the side view, measured from the shin's
  axis: 1 up to FRONT[0] deg in front and 0 from FRONT[1]; behind, the same with BACK; a smoothstep between. The
  ankle is a hinge, so points at one angle from it keep their places relative to each other whatever their
  distance from it: the warmer's hem, the collar under it and the padded top in front of it move together. A
  smoothstep over s degrees is steepest at 1.5/s, so cloth in it folds over itself once the joint turns past
  about s/1.5. FRONT's 75 deg span holds to 50 deg up and BACK's 90 to 60 down, past the game's 19 and 40.
- Within CORE of the joint's axis the angle turns full circle in a few millimetres (on the side walls, at the
  malleoli). There t eases to the constant CORE_T: a roll moves the side walls up and down by about a centimetre,
  and a sharp angle field there folded the overlay panel in rolls (2026-11-23, v1).
- The rest of the weight is the foot's: Ankle, with Toes by the angle round the Toes head from forward (Toes up
  to TOES[0], Ankle from TOES[1]), eased to a ramp in y within TOE_CORE and faded out between TOE_REACH distances,
  so the shaft and the padded top carry no Toes. The sneaker's toe box stands 8 cm over the joint; Dorothy's
  y-only blend folded it at a 40-deg toe bend.
- The leg's part is Knee 1.0, as the shin's skin is [measured]: the warmer's cuff over the visible calf comes out
  Knee-only (rigid with the skin under it); the cupsole, the heel counter and the toe box come out foot-only.
  The body's own height blend would put the sneaker's tall vamp on the shin; the angle keeps it on the foot.
- The padded top's tag (region 10, 0.8 mm on it) copies the top's weights at the nearest point: weighted on its
  own it slid through the top in bends.
Facings and laces start from the upper's weights at the nearest point and are fitted to the bound upper
(skinlib.fit_to_surface) over Dorothy's eight ankle and toe bends. The eyelets sit on the eyestays, so they are
fitted to the bound facings (EYELETS_ON): fitted to the upper they touched the facings in 9 poses (0.5 mm).
The laces are then averaged over 6 mm (LACE_SMOOTH), as Dorothy's are, so the strands at each X move as one.
FRONT, BACK, CORE*, TOES, TOE_* and LACE_SMOOTH are [mine], tuned by tools/check_aerobics_footwear_poses.py
(review/stage1-plan.md §12.6 has the trials). Each vertex keeps at most four influences, weights under 0.01
dropped, normalized (skinlib.finish).
"""
import json
import math
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
COPY_ONLY = "--copy-only" in ARGS
RIG, BODY = "Armature", "HUM_F_NKD_Body_A_Mesh"
UPPER, SOLE, FACINGS, EYELETS, LACES, TONGUE, WARMER = (
    "AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings", "AER_SneakerEyelets", "AER_SneakerLaces",
    "AER_SneakerTongue", "AER_LegWarmer")
BY_FUNCTION = (UPPER, SOLE, TONGUE, WARMER)          # weighted by position
FITTED = (FACINGS, EYELETS, LACES)                   # fitted to the bound upper (eyelets: to the facings)
COLL = "AER_Footwear"


def pair(key, default):
    return tuple(float(v) for v in OPT[key].split(",")) if key in OPT else default


FRONT = pair("front", (10.0, 85.0))                  # degrees forward of the shin's axis: leg up to [0], foot from [1]
BACK = pair("back", (20.0, 110.0))                   # degrees behind it
CORE = float(OPT.get("core", 0.030))                 # within this of the ankle's axis (side view) the angle eases
CORE_T = float(OPT.get("core-t", 0.5))               # into this constant leg share
TOES = pair("toes", (45.0, 135.0))                   # degrees round the Toes head from forward: Toes up to [0],
                                                     # Ankle from [1]
TOE_REACH = pair("toe-reach", (0.10, 0.14))          # the Toes share fades out between these distances from its head
TOE_CORE = float(OPT.get("toe-core", 0.010))
LACE_SMOOTH = float(OPT.get("lace-smooth", 0.006))
EYELETS_ON = OPT.get("eyelets-on", "facings")        # the surface the eyelets are fitted to: facings or upper
REPORT = Path(OPT.get("report", ROOT / "projects/aerobics/review/stage4-footwear-skin.json"))

rig = bpy.data.objects[RIG]
coll = sorted(o.name for o in bpy.data.collections[COLL].objects)
if coll != sorted(BY_FUNCTION + FITTED):
    raise SystemExit(f"{COLL} holds {coll}, not this script's pieces")


def head(bone):
    return rig.matrix_world @ rig.data.bones[bone].head_local


def side_of(p):
    return "L" if p.x >= 0 else "R"


JOINT = {s: head(f"Ankle_{s}") for s in "LR"}
SHIN = {s: math.atan2((head(f"Knee_{s}") - JOINT[s]).z, (head(f"Knee_{s}") - JOINT[s]).y) for s in "LR"}
TOE_FAN = TOES
TOES = {s: head(f"Toes_{s}") for s in "LR"}


def from_shin(p):
    """Signed side-view angle of p round the ankle joint from the shin's axis, degrees: - in front, + behind."""
    s = side_of(p)
    a = math.atan2(p.z - JOINT[s].z, p.y - JOINT[s].y) - SHIN[s]
    return math.degrees((a + math.pi) % math.tau - math.pi)


def leg_share(p):
    s = side_of(p)
    d = from_shin(p)
    lo, hi = FRONT if d <= 0 else BACK
    t = 1.0 - sl.smooth((abs(d) - lo) / (hi - lo))
    r = math.hypot(p.y - JOINT[s].y, p.z - JOINT[s].z)
    if r < CORE:                                     # the angle turns full circle round the axis: ease it out
        k = sl.smooth(r / CORE)
        t = k * t + (1.0 - k) * CORE_T
    return t


def toes_share(p):
    s = side_of(p)
    dy, dz = p.y - TOES[s].y, p.z - TOES[s].z
    b = abs(math.degrees(math.atan2(dz, dy)))
    t = 1.0 - sl.smooth((b - TOE_FAN[0]) / (TOE_FAN[1] - TOE_FAN[0]))
    r = math.hypot(dy, dz)
    t *= 1.0 - sl.smooth((r - TOE_REACH[0]) / (TOE_REACH[1] - TOE_REACH[0]))
    if r < TOE_CORE:
        k = sl.smooth(r / TOE_CORE)
        t = k * t + (1.0 - k) * min(1.0, max(0.0, 0.5 + dy / (2 * TOE_CORE)))
    return t


def foot_weights(p):
    s = side_of(p)
    t = toes_share(p)
    return {f"Ankle_{s}": 1.0 - t, f"Toes_{s}": t}


def item_weights(p):
    t = leg_share(p)
    w = sl.add({}, foot_weights(p), 1.0 - t)
    if t > 0:
        sl.add(w, {f"Knee_{side_of(p)}": 1.0}, t)
    return sl.finish(w)


# ------------------------------------------------------------------ the shin's skin under the item, as measured
body = bpy.data.objects[BODY]
_bw = sl.vertex_weights(body)
_shin = [w.get("Knee_L", 0.0) for p, w in zip(sl.world_verts(body), _bw) if p.x > 0.03 and 0.10 <= p.z <= 0.40]
print(f"OUT the body's left shin z 0.10-0.40: {len(_shin)} vertices, Knee_L share min {min(_shin):.3f}"
      f" mean {sum(_shin) / len(_shin):.3f}")

# ------------------------------------------------------------------ apply
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
results = {n: [item_weights(p) for p in sl.world_verts(bpy.data.objects[n])] for n in BY_FUNCTION}


def follow_shell(name, shell_tags, trim_tags):
    """The trim's vertices take the shell's weights at the nearest shell point (skinning.md: trims copy their own
    shell). The padded top's tag lies 0.8 mm on it: weighted on its own it slid through the top in bends."""
    obj = bpy.data.objects[name]
    tag = obj.data.attributes["AER_Region"]
    V = sl.world_verts(obj)
    trim = {i for f in obj.data.polygons if tag.data[f.index].value in trim_tags for i in f.vertices}
    src = sl.SkinSource(obj, keep=lambda t, c: tag.data[t.polygon_index].value in shell_tags, weights=results[name],
                        verts=V)
    for i in trim:
        results[name][i] = sl.finish(src.weights_at(V[i]))
    print(f"OUT {name}: {len(trim)} trim vertices follow the shell")


follow_shell(TONGUE, {17}, {10})

upper = bpy.data.objects[UPPER]
uv = sl.world_verts(upper)
upper.data.calc_loop_triangles()
utris = [tuple(t.vertices) for t in upper.data.loop_triangles]
_up, _forward, _lateral = sl.check_garment()["_axes"](rig)
FIT_POSES = [                                        # Dorothy's: the ankle and toe bends of her boots' pose check
    [("Ankle_L", _lateral, 20), ("Ankle_R", _lateral, 20)],
    [("Ankle_L", _lateral, 25), ("Ankle_R", _lateral, 25)],
    [("Ankle_L", _lateral, -30), ("Ankle_R", _lateral, -30)],
    [("Ankle_L", _forward, 15), ("Ankle_R", _forward, -15)],
    [("Ankle_L", _forward, -12), ("Ankle_R", _forward, 12)],
    [("Toes_L", _lateral, 35), ("Toes_R", _lateral, 35)],
    [("Toes_L", _lateral, 40), ("Toes_R", _lateral, 40)],
    [("Ankle_L", _lateral, -15), ("Toes_L", _lateral, 30), ("Ankle_R", _lateral, -15), ("Toes_R", _lateral, 30)],
]
FIT_MU = 0.0003 ** 2     # pull toward the copied weights: a whole weight costs as much as a 0.3 mm misfit
sl.bind(upper, rig, results[UPPER])                  # the fit poses the bound upper
samples = sl.posed_samples(rig, upper, FIT_POSES)
fit = {}


def fit_on(name, surface):
    """Fit a piece to the bound surface it lies on (skinlib.fit_to_surface over FIT_POSES)."""
    so = bpy.data.objects[surface]
    sv = sl.world_verts(so)
    so.data.calc_loop_triangles()
    st = [tuple(t.vertices) for t in so.data.loop_triangles]
    smp = samples if surface == UPPER else sl.posed_samples(rig, so, FIT_POSES)
    results[name], before, after = sl.fit_to_surface(sl.world_verts(bpy.data.objects[name]), sv, st,
                                                     results[surface], smp, FIT_MU, COPY_ONLY)
    fit[name] = {"on": surface, "copied_mm": before, "fitted_mm": after}
    print(f"OUT {name}: largest misfit to the bent {surface} over {len(FIT_POSES)} poses, copied weights {before} mm,"
          f" fitted {after} mm")


fit_on(FACINGS, UPPER)
if EYELETS_ON == "facings":                          # the eyelets sit on the eyestays: they follow them
    sl.bind(bpy.data.objects[FACINGS], rig, results[FACINGS])
    fit_on(EYELETS, FACINGS)
else:
    fit_on(EYELETS, UPPER)
fit_on(LACES, UPPER)
if LACE_SMOOTH > 0:
    results[LACES] = sl.spatial_smooth(sl.world_verts(bpy.data.objects[LACES]), results[LACES], LACE_SMOOTH)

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
_cuff = [w.get("Knee_L", 0.0) for p, w in zip(sl.world_verts(bpy.data.objects[WARMER]), results[WARMER])
         if p.x > 0 and p.z > 0.36]
share["warmer_above_0.36"] = {"min": round(min(_cuff), 4)}
print(f"OUT the warmer above z 0.36 (over the visible calf): Knee_L share min {min(_cuff):.4f}")
landmarks = {}
for z in [0.04 + 0.01 * i for i in range(17)]:       # the upper's front-most and back-most points per height
    ring = [p for p in uv if p.x > 0 and abs(p.z - z) < 0.003]
    if ring:
        f, b = max(ring, key=lambda p: p.y), min(ring, key=lambda p: p.y)
        landmarks[f"{z:.2f}"] = {"front_y": round(f.y, 4), "front_deg": round(from_shin(f), 1),
                                 "front_t": round(leg_share(f), 3), "back_y": round(b.y, 4),
                                 "back_deg": round(from_shin(b), 1), "back_t": round(leg_share(b), 3)}
        print(f"OUT upper z {z:.2f}: front y {f.y:+.4f} {from_shin(f):+6.1f} deg t {leg_share(f):.3f} | "
              f"back y {b.y:+.4f} {from_shin(b):+6.1f} deg t {leg_share(b):.3f}")
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps({
    "front_deg": FRONT, "back_deg": BACK, "core_m": CORE, "core_t": CORE_T, "toes_deg": TOE_FAN, "toe_core_m": TOE_CORE, "toe_reach_m": TOE_REACH,
    "lace_smooth": LACE_SMOOTH, "eyelets_on": EYELETS_ON, "shin_axis_deg": round(math.degrees(SHIN["L"]), 2),
    "joint_L": [round(c, 4) for c in JOINT["L"]], "toes_L": [round(c, 4) for c in TOES["L"]], "fit": fit,
    "knee_share_left": share, "upper_landmarks": landmarks, "summaries": summaries}, indent=2) + "\n",
    encoding="utf-8")
print("OUT report", REPORT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
