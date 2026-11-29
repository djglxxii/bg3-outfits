"""Mosh Pit Wraps and Glove, stage 3 step 2: the strap round the right forearm, with its buckle, prong, keeper and tail
(HUM_F, underwear slot, projects/mosh-pit-wraps; plan 4.3, 5.2, 6). Runs after create_mosh_pit_thigh_wraps.py (saved).

What the references give, and what this script takes:
- One leather strap round the forearm below the elbow, 2.9 cm wide [spec]; 3.5 mm thick [image 16's top view; the spec
  says 2.3 mm, and the user found the boots' 2.4 mm straps "almost tape-like"].
- Where: its centre 2.7 cm below the elbow joint along the forearm [the turnaround: its centre 1.7-2.7 cm below by view,
  scaled by hand length (the turnaround's hand 194 mm, the body's 192.5); the lower end keeps the strap's upper edge
  1.25 cm off the joint, for the bend, mine]. Square to the forearm [the turnaround, image 09].
  Straightened and set fingertip to fingertip (tools/compare_mosh_pit_arm.py), the turnaround draws its centre 0.2 cm
  below the joint, where the skin bends with the elbow. Shown both (review/stage3b-strap-vs-turnaround.png, B was
  --t=2), the user kept 2.7 cm, 2026-11-28: "A".
- The buckle on top of the forearm, turned 17 degrees toward the back [the turnaround's front view draws it on the arm's
  upper edge; diagram 01's side view puts it toward the back; the angle is mine]. A rounded-rectangle frame 2.9 cm
  along the strap and 3.2 across [spec], 4.5 mm rims [image 16], corners 5 mm round (image 16 draws about 4; under
  the rim width a corner folds into itself), 4.5 mm deep [mine], one prong
  hinged on the bar at the tail's side and resting toward the holes [image 16].
- Holes toward the front, left to the texture (two show beside the buckle) [image 16; which side faces front is mine,
  from image 09's view of the arm]. The tongue end runs on from under the buckle, through a keeper 9 mm wide [image 16's
  side view] 2 mm past the frame [mine], and ends 5 mm past the keeper: a stub 16 mm past the frame [image 16's front
  view].
- 2 mm off the skin [plan 5.2]. Metal and leather 0.3 mm over what they lie on [the belt's and the boots'].

Method: the strap is a band round the forearm's axis (ml.limb_band: rays from the elbow-to-wrist axis find the skin at
72 angles and every 1.5 mm along it; the inner face is that field plus the gap, smoothed without dropping below it).
The tail and keeper are built in the band's own frame (ml.band_at), so they follow it exactly: the tail is the band's
own section laid 0.3 mm over it, the keeper a loop round both, 0.3 mm clear. The buckle is rigid, in a frame bent round
the tail (ml.bent_frame, ml.buckle_frame), its back 0.3 mm over whatever is highest under its rim, as the boots' are.

Objects (collection MP_Wraps, material MP_Wraps, face attribute MP_Region):
  MP_ArmStrap   band 84, tail 85, keeper 86
  MP_ArmBuckle  frame 87, prong 88

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_forearm_strap.py -- [--t=<mm below the elbow>] [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = ml.MM
COLL, MAT, ATTR = "MP_Wraps", "MP_Wraps", "MP_Region"
REGIONS = dict(band=84, tail=85, keeper=86, frame=87, prong=88)
REPORT = ROOT / "projects/mosh-pit-wraps/review/stage3b-strap.json"

# ------------------------------------------------------------------------------------------------ design
T_C = float(OPT.get("t", 27.0)) * MM            # the strap's centre below the elbow joint, along the forearm
STRAP_W, STRAP_T = 29 * MM, 3.5 * MM            # [spec]; [image 16]
GAP = 2.0 * MM                                  # [plan 5.2]
OVER_GAP = 0.3 * MM                             # leather or metal over what it lies on
N, ROWS = 72, 8                                 # round the band (3.5 mm at the strap's outer face), across it [mine]
PHI_B = math.radians(-17)                       # the buckle: 0 is the forearm's top, -100 its back [see above]
FRAME_HU, FRAME_HV = 14.5 * MM, 16.0 * MM       # half the frame along and across the strap [spec 2.9 x 3.2]
BAR, FRAME_T, FRAME_RC, FRAME_CH = 4.5 * MM, 4.5 * MM, 5.0 * MM, 1.3 * MM   # rims, depth, corners (> BAR), bars' corners
FRAME_STEP, FRAME_CORNER = 6.0 * MM, 4
PRONG_R, PRONG_F = 1.4 * MM, 0.70               # [mine]; the prong's length as a share of the opening [the boots']
KEEPER_W, KEEPER_T, KEEPER_OFF = 9 * MM, 1.0 * MM, 2 * MM     # [image 16]; [mine]; past the frame [mine]
TAIL_PAST = 5 * MM                              # past the keeper [image 16: a 16 mm stub past the frame]

# ------------------------------------------------------------------------------------------------ the forearm
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
ELBOW = rig.matrix_world @ rig.data.bones["Elbow_R"].head_local
WRIST = rig.matrix_world @ rig.data.bones["Wrist_R"].head_local
AXIS = (WRIST - ELBOW).normalized()
FOREARM = (WRIST - ELBOW).length
E0 = (Vector((0, 0, 1)) - AXIS * AXIS.z).normalized()      # the forearm's top, square to it
E1 = AXIS.cross(E0)                                         # toward the front
BODY_V, BODY_F = ml.world_mesh(body, triangles=True)
BODY_TREE = ml.tree(BODY_V, BODY_F)


def d_out(phi):
    return E0 * math.cos(phi) + E1 * math.sin(phi)


# ------------------------------------------------------------------------------------------------ the band
band = ml.limb_band(BODY_TREE, ELBOW, AXIS, E0, E1, lambda phi: T_C, STRAP_W, STRAP_T, GAP, n=N, rows=ROWS, arc=2,
                    reach=0.12, tag=REGIONS["band"], phi0=PHI_B - math.radians(40))   # the seam under the keeper
prof = band["prof"]
TAIL_D = STRAP_T + OVER_GAP                     # the tail's inner face over the band's inner face
TOP_D = TAIL_D + STRAP_T                        # the tail's outer face
axis_pt = ELBOW + AXIS * T_C
r_top = (ml.band_at(band, PHI_B, 0.0, TOP_D) - axis_pt).length      # radius of the stack's top at the buckle
r_mid = (ml.band_at(band, PHI_B, 0.0, TAIL_D + STRAP_T / 2) - axis_pt).length


def phi_past(s, r=None):
    """The angle `s` metres along the strap from the buckle's centre (+ toward the holes, - toward the tail)."""
    return PHI_B + s / (r or r_mid)


# ------------------------------------------------------------------------------------------------ tail and keeper
phi_t0 = phi_past(FRAME_HU - 0.5 * MM)          # under the frame's edge on the holes' side
phi_k = phi_past(-(FRAME_HU + KEEPER_OFF + KEEPER_W / 2))
phi_t1 = phi_past(-(FRAME_HU + KEEPER_OFF + KEEPER_W + TAIL_PAST))
inner = [float(p) for p in band["phis"] - 2 * math.pi * np.round((band["phis"] - PHI_B) / (2 * math.pi))
         if phi_t1 < p < phi_t0]
tail_phis = [phi_t0] + sorted(inner, reverse=True) + [phi_t1]
tail_grid = [[tuple(ml.band_at(band, ph, h, TAIL_D + d)) for d, h in prof] for ph in tail_phis]
tail = ml.outward(ml.strip_part(tail_grid, REGIONS["tail"]))


def keeper_loop(rc=1.0 * MM, step=1.5 * MM, corner_steps=4):
    """The keeper's inner outline round the stack (band and tail) in the band's (d, h) frame, 0.3 mm clear, corners
    round: [(d, h, normal d, normal h)], going round once."""
    d0, d1 = -OVER_GAP, TOP_D + OVER_GAP
    h1 = STRAP_W / 2 + OVER_GAP
    corners = [(d1 - rc, h1 - rc, 0), (d0 + rc, h1 - rc, 90), (d0 + rc, -h1 + rc, 180), (d1 - rc, -h1 + rc, 270)]
    pts = []
    for k, (cd, ch, a0) in enumerate(corners):
        for j in range(corner_steps):
            a = math.radians(a0 + 90 * j / (corner_steps - 1))
            pts.append((cd + rc * math.cos(a), ch + rc * math.sin(a), math.cos(a), math.sin(a)))
        nd, nh = math.cos(a), math.sin(a)
        p0 = pts[-1][:2]
        nxt = corners[(k + 1) % 4]
        a1 = math.radians(nxt[2])
        p1 = (nxt[0] + rc * math.cos(a1), nxt[1] + rc * math.sin(a1))
        m = max(1, int(round(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / step)))
        for j in range(1, m):
            f = j / m
            pts.append((p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f, nd, nh))
    return pts


R_K = (ml.band_at(band, phi_k, 0.0, 0.0) - axis_pt).length          # the band's inner radius at the keeper
kprof = ml.stadium(KEEPER_W, KEEPER_T, 2, 2)    # (out from the loop, along the strap)
keeper_grid = []
for d_, h_, nd, nh in keeper_loop():
    row = []
    for dp, hp in kprof:
        d = d_ + nd * dp
        row.append(tuple(ml.band_at(band, phi_k + hp / (R_K + d), h_ + nh * dp, d)))
    keeper_grid.append(row)
keeper = ml.outward(ml.ring_part(keeper_grid, REGIONS["keeper"]))

strap = ml.Part()
for p in (band["part"], tail, keeper):
    strap.extend(p)

# ------------------------------------------------------------------------------------------------ the buckle
STACK = BVHTree.FromPolygons(list(band["part"].verts) + list(tail.verts),
                             list(band["part"].faces) + [tuple(i + len(band["part"].verts) for i in f)
                                                         for f in tail.faces])


def top_mid(phi):
    return ml.band_at(band, phi, 0.0, TOP_D)


c0 = top_mid(PHI_B)
eps = 2 * MM / r_top
t0 = (top_mid(PHI_B + eps) - top_mid(PHI_B - eps)).normalized()           # along the strap, toward the holes
w_dir = (ml.band_at(band, PHI_B, 10 * MM, TOP_D) - ml.band_at(band, PHI_B, -10 * MM, TOP_D)).normalized()
n0 = t0.cross(w_dir).normalized()
if n0.dot(d_out(PHI_B)) < 0:
    n0 = -n0
w_dir = n0.cross(t0).normalized()
t0 = w_dir.cross(n0).normalized()


def _flat(p):
    q = p - c0
    return q.dot(t0), q.dot(n0)


RC = ml.bend_radius([_flat(top_mid(PHI_B + ds / r_top)) for ds in (-12 * MM, 0.0, 12 * MM)])
place, out, w0 = ml.bent_frame(c0, t0, n0, RC, up=AXIS)


def height_under(u, w):
    o = place(u, w, 0.03)
    loc, _, _, _ = STACK.ray_cast(o, -out(u), 0.06)
    return -1.0 if loc is None else 0.03 - (loc - o).length


hx, hy = FRAME_HU - BAR / 2, FRAME_HV - BAR / 2
foot = [height_under(float(u), float(w)) for u in np.linspace(-FRAME_HU, FRAME_HU, 16)
        for w in np.linspace(-FRAME_HV, FRAME_HV, 21)
        if abs(u) >= hx - BAR / 2 - 0.5 * MM or abs(w) >= hy - BAR / 2 - 0.5 * MM]
HB = max(foot) + OVER_GAP
fv, ff = ml.buckle_frame(place, FRAME_HU, FRAME_HV, BAR, FRAME_T, FRAME_RC, FRAME_CH, HB, step=FRAME_STEP,
                         corner_steps=FRAME_CORNER)
buckle = ml.Part()
buckle.add(fv, ff, [REGIONS["frame"]] * len(ff))
# the prong: hinged on the bar at the tail's side (-u), across the opening toward the holes, down onto the tail
u_a = -(hx - BAR / 2) + 0.3 * MM + PRONG_R * 0.5
u_b = u_a + PRONG_F * 2 * (hx - BAR / 2)
h_a = HB + FRAME_T / 2
sts = []
for t in np.linspace(0, 1, 9):
    u = u_a + (u_b - u_a) * float(t)
    h_lin = h_a + (height_under(u_b, 0.0) + PRONG_R + ml.LIFT - h_a) * float(t)
    h_ = max(h_lin, max(height_under(u, dw) for dw in (-PRONG_R, 0.0, PRONG_R)) + PRONG_R + ml.LIFT)
    sts.append((place(u, 0.0, h_), out(u)))
st_out = []
for i, (c, o_) in enumerate(sts):
    along = (sts[min(i + 1, len(sts) - 1)][0] - sts[max(i - 1, 0)][0]).normalized()
    o2 = (o_ - along * o_.dot(along)).normalized()
    st_out.append(dict(c=c, out=o2, side=along.cross(o2).normalized(), along=along))
pv, pf = ml.tube(st_out, PRONG_R, 8, tip=0.5)
buckle.add(pv, pf, [REGIONS["prong"]] * len(pf))

# ================================================================================================ objects and checks
tris = {}
for name, part, sharp in (("MP_ArmStrap", strap, None), ("MP_ArmBuckle", buckle, 50)):
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)

ITEM = ("MP_ArmStrap", "MP_ArmBuckle")
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ITEM}
own, pairs = ml.crossings(meshes)
others = [o.name for c in ("MP_Top", "MP_Wraps") for o in bpy.data.collections[c].all_objects
          if o.type == "MESH" and o.name not in ITEM]
_, with_others = ml.crossings({**meshes, **{n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in others}},
                              against=others)
with_others = {f"{a}|{b}": v for (a, b), v in with_others.items() if a in meshes}


def offsets(name):
    V, _ = ml.world_mesh(bpy.data.objects[name])
    off = ml.skin_offsets(V, BODY_TREE)
    return round(float(off.min()), 2), int((off < 0).sum())


def along(p):
    return (p - ELBOW).dot(AXIS) / MM


sv = [Vector(v) for v in meshes["MP_ArmStrap"][0]]
circ = float(ml.loop_lengths([ml.band_at(band, p, 0.0, STRAP_T) for p in band["phis"]])[-1])
report = {
    "stage": "3b (right forearm strap)",
    "forearm_mm": round(FOREARM / MM, 1), "axis": [round(a, 3) for a in AXIS],
    "strap_centre_below_elbow_mm": round(T_C / MM, 1),
    "strap_span_along_forearm_mm": [round(min(along(v) for v in sv), 1), round(max(along(v) for v in sv), 1)],
    "strap_outer_length_cm": round(circ * 100, 1),
    "gap_mm": GAP / MM, "band_min_gap_mm": round(band["min_gap_mm"], 2),
    "buckle": dict(angle_deg=round(math.degrees(PHI_B), 1), bend_radius_mm=round(RC / MM, 1),
                   back_over_band_inner_mm=round((HB + (c0 - axis_pt).length - (ml.band_at(band, PHI_B, 0, 0)
                                                                               - axis_pt).length) / MM, 2),
                   top_off_skin_mm=None),
    "tail_past_frame_mm": round((KEEPER_OFF + KEEPER_W + TAIL_PAST) / MM, 1),
    "skin_offset_min_mm": {n: offsets(n)[0] for n in ITEM},
    "vertices_inside_skin": {n: offsets(n)[1] for n in ITEM},
    "crossings": {"self": own, "between": {f"{a}|{b}": v for (a, b), v in pairs.items()},
                  "with_top_and_wraps": with_others},
    "triangles": tris,
}
bv = [Vector(v) for v in meshes["MP_ArmBuckle"][0]]
report["buckle"]["top_off_skin_mm"] = round(float(ml.skin_offsets(bv, BODY_TREE).max()), 1)
print("OUT", json.dumps(report))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved the workbench")
