"""Mosh Pit Wraps and Glove, stage 3 step 4: the bracer on the left wrist (HUM_F, underwear slot,
projects/mosh-pit-wraps; plan 4.3, 5.2, 6). Runs after create_mosh_pit_arm_wrap.py (saved): it lies over the wrap's end.

What the references give, and what this script takes:
- A cuff of glossy black leather from over the striped wrap's end to the wrist, the fingers and palm bare [spec item 8;
  images 10, 19]. Where (the turnaround's left arm straightened, fingertip to fingertip, as for the wrap): its top
  13.2 cm below the elbow joint [turnaround]; its hand end where the hand begins to widen [the turnaround draws the edge
  there; its own measure, 2.1 cm past the wrist joint, lands 1 cm onto the body's widening hand, so the place is taken
  from the body: the first t past the joint where the girth is 5% over the wrist's, mine].
- Leather wound in overlapping turns, their lower edges five oblique ridges between level bound rims [spec "spiral-like
  overlay with five visible oblique black ridges"; image 19 front and side]. One strip, 1.8 mm [spec "0.18 cm"], an
  even helix [image 19 slants the ridges alike in its front and side views]; 28 mm wide, 8 lapped [mine]. Rims 6 mm
  wide, 2 mm thick [mine; image 19 draws thin bound edges].
- 4 mm off the skin at the wrap's end, 3 mm at the hand [plan 5.2]; over the wrap 0.3 mm clear.
- Four brass wire arcs round the front, level, their ends in balls [image 19: at 0.14, 0.34, 0.66 and 0.85 of the cuff's
  length]; each 80 degrees either side of the front [image 19's side view puts the balls 0.42-0.47 of the cuff's width
  from its front edge, 80-87 degrees round; image 10's ring view ends them just short of the staple; a first guess of
  100 ran them past the ring's line]. Image 19's front view droops their ends a little toward the hand, image 10's
  hardly: level [mine]. 2 mm wire [spec "0.15-0.25 cm"], 3 mm balls [spec "spots ~0.30 cm"; image 19 draws eight, a
  ball at each end, where the spec counts six spots]. They bridge the ridges, as a wire pinned at its ends does.
- A ring 16 mm across [spec "1.6 cm"] on the arm's outer side, through a staple 4.8 mm high [image 19 draws a block
  about that tall]; the ring tilted 60 degrees off the cuff toward the hand [the turnaround's front view draws it leaning
  toward the hand; a ring hangs, mine]. The staple at 0.73 of the cuff from its top, the ring's centre at 0.75
  [turnaround: 19.3 cm from the fingertip on a cuff from 30 to 15.7, between the third and fourth arcs]. Images 19 and
  10 draw it mid-cuff, but they show the bracer alone; a first build there (0.52) sat 3 cm above the turnaround's.

Shown 2026-11-28 (stage3d-bracer.png, stage3d-bracer-vs-turnaround.png); the user: "I approve. proceed". Saved.

Method: a straight axis fitted to the forearm's section centres (ml.limb_axis's centres from 11 to 19 cm below the elbow:
near the hand the thumb pulls the centres aside and tilts a curved frame's sections). The wrap's outer face is read by
rays from outside (ml.limb_outer), its end ramped (ml.ramp_under): the leather bridges the step. The strip is ml.limb_wrap over it with a graded gap; the rims are ml.limb_band over
the strip; the arcs are tubes over the strip's outer field (ml.tube, ml.ball_end); the ring is ml.torus round the
staple's bar.

Objects (collection MP_Wraps, material MP_Wraps, face attribute MP_Region):
  MP_Bracer      leather strip 92, top rim 93, hand rim 94, brass arcs 95
  MP_BracerRing  staple 96, ring 97 (rigid)

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_bracer.py -- [--bot=<mm below the elbow>] [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = ml.MM
COLL, MAT, ATTR = "MP_Wraps", "MP_Wraps", "MP_Region"
REGIONS = dict(leather=92, top=93, hand=94, arcs=95, staple=96, ring=97)
REPORT = ROOT / "projects/mosh-pit-wraps/review/stage3d-bracer.json"

# ------------------------------------------------------------------------------------------------ design
T_TOP = -132 * MM                               # the top, below the elbow joint [turnaround]
WRAP_END = -157 * MM                            # the striped wrap's lower end (create_mosh_pit_arm_wrap.py T_BOT)
GAP_WRAP, GAP_HAND = 4.0 * MM, 3.0 * MM         # [plan 5.2]
OVER_GAP = 0.3 * MM
RAMP_SLOPE = 0.25                               # the leather over the wrap's end [mine]
LEATHER_T, STRIP_W, RIDGES = 1.8 * MM, 28 * MM, 5          # [spec]; [mine]; [spec]
RIM_W, RIM_T, TUCK = 6 * MM, 2.0 * MM, 3 * MM   # rims; the strip's ends under them [mine]
ARC_AT, ARC_SPAN = (0.14, 0.34, 0.66, 0.85), math.radians(80)   # share of the cuff from the top; each side of the front
WIRE_R, BALL_R = 1.0 * MM, 1.5 * MM             # [spec]
RING_AT, RING_R, RING_W = 0.73, 6.75 * MM, 1.25 * MM      # the staple [turnaround]; 16 mm across [spec]
RING_TILT = math.radians(60)                    # off the cuff, toward the hand [see above]
STAPLE_R, STAPLE_H, STAPLE_SPAN = 1.0 * MM, 4.8 * MM, 7.0 * MM   # bar radius, bar centre over the leather, feet apart
N, ROWS = int(OPT.get("n", 48)), int(OPT.get("rows", 6))

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
J = {b: rig.matrix_world @ rig.data.bones[b].head_local for b in ("Wrist_L", "Elbow_L")}
WRIST_T = -(J["Wrist_L"] - J["Elbow_L"]).length
BODY_V, BODY_F = ml.world_mesh(body, triangles=True)
BODY_TREE = ml.tree(BODY_V, BODY_F)
WRAP_V, WRAP_F = ml.world_mesh(bpy.data.objects["MP_ArmWrap"], triangles=True)
WRAP_TREE = ml.tree(WRAP_V, WRAP_F)

# ------------------------------------------------------------------------------------------------ the axis
_, info = ml.limb_axis(BODY_TREE, (J["Wrist_L"], J["Elbow_L"]), -215 * MM, -100 * MM, zero=1)
sel = (info["t"] > -190 * MM) & (info["t"] < -110 * MM)
coef, *_ = np.linalg.lstsq(np.c_[np.ones(sel.sum()), info["t"][sel]], info["centres"][sel], rcond=None)
AXIS = Vector(coef[1]).normalized()             # toward the elbow: t grows up the arm, 0 level with the elbow
ORIGIN = Vector(coef[0])
E0 = (Vector((0, 0, 1)) - AXIS * AXIS.z).normalized()
E1 = AXIS.cross(E0)
FRAME = ml.straight_frame(ORIGIN, AXIS, E0, E1)


def phi_of(direction):
    d = Vector(direction)
    return math.atan2(d.dot(E1), d.dot(E0))


S_OUT = AXIS.cross(Vector((0, 1, 0)))           # the arm's edge in the front view: + x is her outer side
S_OUT = S_OUT if S_OUT.x > 0 else -S_OUT
PHI_OUT, PHI_IN, PHI_FRONT = phi_of(S_OUT), phi_of(-S_OUT), phi_of((0, 1, 0))

# ------------------------------------------------------------------------------------------------ the hand end
PHIS72 = np.arange(72) * 2 * math.pi / 72
T_PROBE = np.arange(WRIST_T - 20 * MM, WRIST_T + 40 * MM, 1.5 * MM)
_sk = ml.limb_skin(BODY_TREE, None, None, None, None, PHIS72, T_PROBE, 0.12, frame=FRAME)
GIRTH = np.array([float(ml.loop_lengths([(r * math.cos(p), r * math.sin(p), 0.0) for r, p in zip(_sk[:, j], PHIS72)])[-1])
                  for j in range(len(T_PROBE))])
G_WRIST = float(np.interp(WRIST_T, T_PROBE, GIRTH))
past = np.flatnonzero((T_PROBE < WRIST_T) & (GIRTH > 1.05 * G_WRIST))
T_BOT = -float(OPT["bot"]) * MM if "bot" in OPT else float(T_PROBE[past.max()]) if len(past) else WRIST_T


def gap(T):
    """4 mm at the wrap's end, 3 at the hand, straight between [plan 5.2]."""
    f = np.clip((np.asarray(T) - T_BOT) / (WRAP_END - T_BOT), 0, 1)
    return GAP_HAND + (GAP_WRAP - GAP_HAND) * f


def wrap_outer(phis, T):
    """The striped wrap's outer face, its end ramped as stiff leather bridges it (1 in 4, mine)."""
    return ml.ramp_under(ml.limb_outer(WRAP_TREE, FRAME, phis, T, 0.12), T, RAMP_SLOPE)


# ------------------------------------------------------------------------------------------------ the leather
LENGTH = T_TOP - T_BOT
PITCH = (LENGTH - 2 * RIM_W) / RIDGES
strip = ml.limb_wrap(BODY_TREE, FRAME, T_BOT + RIM_W - TUCK, T_TOP - RIM_W + TUCK,
                     [dict(width=STRIP_W, thick=LEATHER_T, tag=REGIONS["leather"])], PITCH, gap,
                     (PHI_FRONT, T_BOT + LENGTH / 2, 0), kappa=0.0, n=N, rows=ROWS, over_gap=OVER_GAP, phi0=PHI_IN,
                     reach=0.12, under=wrap_outer)


def under_rims(phis, T):
    return np.maximum(strip["outer"](phis, T), wrap_outer(phis, T))


rims = {}
for name, tc in (("top", T_TOP - RIM_W / 2), ("hand", T_BOT + RIM_W / 2)):
    rims[name] = ml.limb_band(BODY_TREE, None, None, None, None, lambda phi, tc=tc: tc, RIM_W, RIM_T, gap, n=N, rows=4,
                              arc=2, reach=0.12, over_gap=OVER_GAP, tag=REGIONS[name], phi0=PHI_IN, frame=FRAME,
                              under=under_rims)

# ------------------------------------------------------------------------------------------------ the arcs
T_FINE = np.arange(T_BOT - 6 * MM, T_TOP + 6 * MM, 0.5 * MM)
OUTER = ml._dilate_under(strip["outer"](strip["phis"], T_FINE), 0)       # the strip's outer face, both neighbours


def leather_top(phi, t, half=3 * MM):
    """The highest the strip's outer face reaches near (phi, t): at the two angles either side, within `half` of t."""
    x = ((phi - PHI_IN) % (2 * math.pi)) / (2 * math.pi / N)
    i0 = int(math.floor(x)) % N
    on = np.abs(T_FINE - t) <= half
    return float(max(OUTER[i0, on].max(), OUTER[(i0 + 1) % N, on].max()))


def point(phi, t, r):
    o, a0, a1 = FRAME(t)
    return o + (a0 * math.cos(phi) + a1 * math.sin(phi)) * r


def radial(phi):
    return E0 * math.cos(phi) + E1 * math.sin(phi)


brass = ml.Part()
arc_info = []
for f in ARC_AT:
    t = T_TOP - f * LENGTH
    ph = np.linspace(PHI_FRONT - ARC_SPAN, PHI_FRONT + ARC_SPAN, 64)
    top = np.array([leather_top(float(p), t, WIRE_R + 2 * MM) for p in ph])
    top = np.maximum.reduce([np.roll(top, k) for k in range(-3, 4)])        # bridge the steps, as a pinned wire does
    for _ in range(6):
        top[1:-1] = np.maximum(top[1:-1], (top[:-2] + top[1:-1] + top[2:]) / 3)
    r_c = top + OVER_GAP + BALL_R                   # the wire's centre: the balls' bottoms 0.3 mm over the leather
    pts = [point(float(p), t, float(r)) for p, r in zip(ph, r_c)]
    sts = []
    for i, (p, c) in enumerate(zip(ph, pts)):
        along = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = radial(float(p))
        out = (out - along * out.dot(along)).normalized()
        sts.append(dict(c=c, out=out, side=along.cross(out).normalized(), along=along))
    first = dict(sts[0], along=-sts[0]["along"])
    sts = ml.ball_end(first, BALL_R, WIRE_R)[::-1] + sts + ml.ball_end(sts[-1], BALL_R, WIRE_R)
    for st in sts[:5]:
        st["along"] = -st["along"]                  # the first ball's stations point along the wire again
    v, fc = ml.tube(sts, WIRE_R, 8, tip=0.35)
    brass.add(v, fc, [REGIONS["arcs"]] * len(fc))
    arc_info.append(dict(at=f, below_elbow_mm=round(-t / MM, 1), wire_over_leather_mm=round(float((r_c - top).min() / MM - WIRE_R / MM), 2)))

# ------------------------------------------------------------------------------------------------ staple and ring
T_RING = T_TOP - RING_AT * LENGTH
r0 = leather_top(PHI_OUT, T_RING, STAPLE_SPAN)
n_ = radial(PHI_OUT)
s_ = AXIS.cross(n_).normalized()                # round the arm: the staple's bar runs this way
base = point(PHI_OUT, T_RING, r0)
sts = []
for u in np.linspace(-1, 1, 15):
    h = OVER_GAP + STAPLE_R + (STAPLE_H - OVER_GAP - STAPLE_R) * (1 - abs(float(u)) ** 4) ** 0.5
    sts.append(base + s_ * (float(u) * STAPLE_SPAN / 2) + n_ * h)
stp = []
for i, c in enumerate(sts):
    along = (sts[min(i + 1, len(sts) - 1)] - sts[max(i - 1, 0)]).normalized()
    out = (AXIS - along * AXIS.dot(along)).normalized()
    stp.append(dict(c=c, out=out, side=along.cross(out).normalized(), along=along))
v, fc = ml.tube(stp, STAPLE_R, 8, tip=0.5)
ring_part = ml.Part()
ring_part.add(v, fc, [REGIONS["staple"]] * len(fc))
bar = base + n_ * STAPLE_H
u_dir = (-AXIS * math.cos(RING_TILT) + n_ * math.sin(RING_TILT)).normalized()   # from the bar to the ring's centre
delta = RING_R - RING_W - STAPLE_R - OVER_GAP
ring_c = bar + u_dir * delta
ring_part.extend(ml.torus(ring_c, s_, u_dir, RING_R, RING_W, n=32, m=8, tag=REGIONS["ring"]))
ring_low = min((ring_c + (u_dir * math.cos(a) + s_.cross(u_dir) * math.sin(a)) * RING_R - base).dot(n_)
               for a in np.linspace(0, 2 * math.pi, 181)) - RING_W

# ================================================================================================ objects and checks
leather = ml.Part()
for p in strip["parts"] + [rims["top"]["part"], rims["hand"]["part"]]:
    leather.extend(p)
leather.extend(brass)
tris = {}
for name, part, sharp in (("MP_Bracer", leather, None), ("MP_BracerRing", ring_part, None)):
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)

pieces = {"strip": strip["parts"][0], "top rim": rims["top"]["part"], "hand rim": rims["hand"]["part"],
          "arcs": brass, "staple and ring": ring_part}
own, pairs = ml.crossings({k: (list(p.verts), ml.any_tris(p.faces)[0]) for k, p in pieces.items()})
ITEM = ("MP_Bracer", "MP_BracerRing")
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ITEM}
obj_own, obj_pairs = ml.crossings(meshes)
others = [o.name for c in ("MP_Top", "MP_Wraps") for o in bpy.data.collections[c].all_objects
          if o.type == "MESH" and o.name not in ITEM]
_, with_others = ml.crossings({**meshes, **{n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in others}},
                              against=others)
with_others = {f"{a}|{b}": v for (a, b), v in with_others.items() if a in meshes}


def offsets(name):
    V, _ = ml.world_mesh(bpy.data.objects[name])
    off = ml.skin_offsets([Vector(v) for v in V], BODY_TREE)
    return round(float(off.min()), 2), int((off < 0).sum())


report = {
    "stage": "3d (left bracer)",
    "axis": [round(a, 3) for a in AXIS], "wrist_joint_below_elbow_mm": round(-WRIST_T / MM, 1),
    "wrist_girth_mm": round(G_WRIST / MM, 1),
    "span_below_elbow_mm": [round(-T_TOP / MM, 1), round(-T_BOT / MM, 1)],
    "hand_end_past_wrist_mm": round((WRIST_T - T_BOT) / MM, 1),
    "girth_at_hand_end_mm": round(float(np.interp(T_BOT, T_PROBE, GIRTH)) / MM, 1),
    "ridge_pitch_mm": round(PITCH / MM, 1), "strip_width_mm": STRIP_W / MM,
    "angles_deg": {"outer": round(math.degrees(PHI_OUT), 1), "inner": round(math.degrees(PHI_IN), 1),
                   "front": round(math.degrees(PHI_FRONT), 1)},
    "strip_base_min_gap_mm": round(strip["min_gap_mm"], 2),
    "rims_min_gap_mm": {k: round(b["min_gap_mm"], 2) for k, b in rims.items()},
    "arcs": arc_info,
    "ring": dict(below_elbow_mm=round(-T_RING / MM, 1), lowest_over_leather_mm=round(ring_low / MM, 2),
                 across_mm=round(2 * (RING_R + RING_W) / MM, 1)),
    "skin_offset_min_mm": {n: offsets(n)[0] for n in ITEM},
    "vertices_inside_skin": {n: offsets(n)[1] for n in ITEM},
    "crossings": {"pieces_self": own, "pieces_between": {f"{a}|{b}": v for (a, b), v in pairs.items()},
                  "objects_self": obj_own, "objects_between": {f"{a}|{b}": v for (a, b), v in obj_pairs.items()},
                  "with_top_and_wraps": with_others},
    "triangles": tris,
    "piece_triangles": {k: sum(len(f) - 2 for f in p.faces) for k, p in pieces.items()},
}
print("OUT", json.dumps(report))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved the workbench")
