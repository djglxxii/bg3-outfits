"""Mosh Pit stage 3, item 2 (rebuilt from nothing, 2026-11-29): the bands, straps, wound strips and bracelets.

Every piece here is a separate thing, so each is made on its own, flat, at its real size, and then worn
(docs/reference-pack-workflow.md; projects/mosh-pit/reference/pack/objects.md rows 20-26). A limb is a tube of skin
read taut (tools/mp_objlib.py, Limb); a strap is worn along a path round it (Path):
- a band round a limb lies in a plane: square to the limb, or leaning (one sine round the limb);
- the crossed thigh wrap is one strip making two leaning turns, the second over the first, which cross in front and
  behind;
- the striped arm wrap is two strips wound side by side, one dark and one light, so the stripes are the strips
  (the user, 2026-11-29: "striped wrap is a wound strip");
- a bracelet is a short band; a bangle is a rigid circle, which keeps its own roundness and does not follow the arm.
These pieces hold on by their own tension, so they sit snug on the limb and span its hollows. The glove (row 19) is
built by tools/create_mosh_pit_glove.py.

Readings (front view with a 1 cm grid; cm above the sole and from the centre line; her right is negative):
her left thigh band 79.7-82.2, level; her right upper band, middle 88.0 at the outer side (x -20) and 85.2 at the
inner (x -2.5), 2.8 wide; crossed wrap 3.2 wide, one turn from 82.0 at the inner side (x -3) to 73.0 at the outer
(x -18), the other from 79.5 at the outer (x -18.5) to 71.7 at the inner (x -4.5); forearm strap 2.2 wide, 1.6 cm
below her right elbow; striped wrap from about 11 cm above her left elbow to 52% of the way down the forearm,
stripes about 2 cm; bracelets from there to the wrist.

Objects (collection MP_Wraps, material MP_Wraps, tags in MP_Region): MP_ThighTapes 60, MP_CrossWrap 61, MP_ArmStrap
62, MP_ArmBuckle 63, MP_ArmWrapDark 64, MP_ArmWrapLight 65, MP_Bracelets 66, MP_Bangles 67. Flat pieces to look at:
MP_WrapsFlat in MP_Flat.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_wraps.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path as FsPath

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = FsPath(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/mosh-pit-wraps/review"
report = {"flat_mm": {}}
Z = lambda h_cm: h_cm * CM - H0
ss = ml.smoothstep

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local

made, tris, flats = {}, {}, []
GAP = 1.5                                                       # mm between a snug piece and the skin: under 1 mm the piece's flat
                                                                # facets and the skin's own roundness let the skin through [measured]


def finish(name, part, sharp=50, coll="MP_Wraps"):
    ob.weld(part)
    ml.tidy(part)
    obj, n = ml.make_object(name, part, coll, "MP_Wraps", tag_attr="MP_Region", sharp_angle=sharp)
    if coll == "MP_Wraps":
        made[name], tris[name] = part, n


def lay_flat(name, part, length_mm):
    """Keep a flat piece to look at, and note its size."""
    flats.append((name, part, length_mm))
    report["flat_mm"][name] = round(length_mm, 1)


def band(limb, s_of, width, thick, tag, name, phi0=math.pi, overlap=25.0, gap=GAP, tip=0.0):
    """A strap made flat to go once round `limb` on the path s_of and overlap itself, then worn. Returns the path."""
    path = ob.Path(limb, s_of, phi0=phi0)
    L = path.length / MM
    flat = ob.flat_strap(L + overlap, width, thick, tag, tag, tip_mm=tip, ease_mm=min(0.4, thick / 3))
    lay_flat(name, flat, L + overlap)
    lift = lambda q: (thick + 0.3) * MM * ss(L - 30.0, L - 6.0, q.x / MM)      # its end rides over its start
    return path, ob.worn(flat, lambda q: path.wear(q, gap=gap * MM, lift=lift(q)))


def plane_ring(limb, h0_cm, kx=0.0, x_ref_cm=0.0):
    """Where a flat cut meets the limb: its height h0 at x_ref, leaning kx cm per cm of x."""
    memo = {}

    def s_of(phi):
        k = round(phi, 5)
        if k not in memo:
            s = limb.s_at_z(Z(h0_cm))
            for _ in range(5):
                p, _d = limb.point(s, phi)
                s = limb.s_at_z(Z(h0_cm + kx * (p.x / CM - x_ref_cm)))
            memo[k] = s
        return memo[k]
    return s_of


# ---- the thighs --------------------------------------------------------------------------------------------------
THIGH = {s: ob.Limb(SKIN, [J("Hip" + n), J("Knee" + n)]) for s, n in ((1, "_L"), (-1, "_R"))}
XA = {s: J("Hip" + n).x / CM for s, n in ((1, "_L"), (-1, "_R"))}
TAPE_T = 1.2                                                    # mm: cotton tape [mine]
tapes = ml.Part()
_, w = band(THIGH[1], plane_ring(THIGH[1], 81.0), 24.0, TAPE_T, 60, "thigh band, her left")
tapes.extend(w)
kx = (88.0 - 85.2) / (-20.0 + 2.5)                              # 0.8 cm higher than read, clear of the crossed wrap [mine]
_, w = band(THIGH[-1], plane_ring(THIGH[-1], 86.0 + kx * (XA[-1] + 2.5), kx, XA[-1]), 28.0, TAPE_T, 60, "thigh band, her right")
tapes.extend(w)
finish("MP_ThighTapes", tapes)

# the crossed wrap: one strip, two leaning turns; they cross in front and behind, the second turn over the first
ka = (73.0 - 82.0) / (-18.0 + 3.0)
kb = (79.5 - 71.7) / (-18.5 + 4.5)
ring_a = plane_ring(THIGH[-1], 82.0 + ka * (XA[-1] + 3.0), ka, XA[-1])
ring_b = plane_ring(THIGH[-1], 71.7 + kb * (XA[-1] + 4.5), kb, XA[-1])
lo, hi = math.pi * 0.6, math.pi * 1.4                           # where the two turns meet behind the thigh
f = lambda ph: ring_a(ph) - ring_b(ph)
for _ in range(40):
    mid = (lo + hi) / 2
    if f(lo) * f(mid) <= 0:
        hi = mid
    else:
        lo = mid
PHI_X = (lo + hi) / 2
pa, pb = ob.Path(THIGH[-1], ring_a, phi0=PHI_X), ob.Path(THIGH[-1], ring_b, phi0=PHI_X)
LA, LB = pa.length / MM, pb.length / MM
CROSS_W = 32.0
cross = ml.Part()
for n, (path, L, lift_) in enumerate(((pa, LA, 0.0), (pb, LB, TAPE_T + 1.8))):
    flat = ob.flat_strap(L + 12.0, CROSS_W, TAPE_T, 61, 61, ease_mm=0.4)     # a turn and 12 mm, to tuck under where they meet
    lay_flat(f"crossed wrap, her right thigh, turn {n + 1}", flat, L + 12.0)
    cross.extend(ob.worn(flat, lambda q, path=path, lift_=lift_, L=L: path.wear(
        q, gap=GAP * MM, x0=-6.0 * MM, lift=(lift_ + (TAPE_T + 0.3) * ss(L - 14.0, L - 2.0, q.x / MM)) * MM)))   # its end over its start
finish("MP_CrossWrap", cross)
report["crossed_wrap"] = dict(turns_mm=[round(LA, 1), round(LB, 1)], they_meet_behind_at_deg=round(math.degrees(PHI_X), 1))

# ---- her right forearm: a strap with a buckle, just below the elbow ----------------------------------------------
ER, WR = J("Elbow_R"), J("Wrist_R")
ARM_R = ob.Limb(SKIN, [ER + (ER - WR).normalized() * 0.03, WR])
fore_r = (WR - ER).length
s_strap = 0.03 + 0.07 * fore_r
# the buckle sits where the strap faces forward and up
best = max(np.linspace(0, math.tau, 72, endpoint=False), key=lambda ph: ARM_R.point(s_strap, ph)[1].dot(Vector((0, 0.6, 0.8))))
STRAP_W, STRAP_T = 22.0, 2.4
path_s, w = band(ARM_R, lambda ph: s_strap, STRAP_W, STRAP_T, 62, "forearm strap, her right", phi0=float(best), overlap=30.0, tip=10.0)
finish("MP_ArmStrap", w, sharp=50)
frame = ob.cast_buckle(27.0, 30.0, 3.5, 3.4, 2 * STRAP_T + 0.8, 63, 63, seed=63)       # cast, with a prong (the user: all buckles)
lay_flat("forearm strap's buckle", frame, 27.0)
finish("MP_ArmBuckle", ob.worn(frame, lambda q: path_s.wear(q, gap=GAP * MM)), sharp=40)

# ---- her left arm: two strips wound side by side, then bracelets ---------------------------------------------------
SL, EL, WL = J("Shoulder_L"), J("Elbow_L"), J("Wrist_L")
UP = 0.12                                                       # m of upper arm in the limb's axis
ARM_L = ob.Limb(SKIN, [EL + (SL - EL).normalized() * UP, EL, WL])
fore_l = (WL - EL).length
S_ELBOW = float(ARM_L.cum[np.argmin([(p - EL).length for p in ARM_L.pts])])
s_top, s_end = S_ELBOW - 0.105, S_ELBOW + 0.52 * fore_l         # [pack: about 11 cm above the elbow to 52% of the forearm]
STRIPE = 20.0                                                   # mm [pack: stripes about 2 cm]
PITCH = 2 * STRIPE * MM                                         # each strip climbs two stripes a turn; the other fills between
turns = (s_end - s_top) / PITCH
for name, tag, half, thick in (("MP_ArmWrapDark", 64, 0.0, 1.6), ("MP_ArmWrapLight", 65, 0.5, 1.2)):
    s_of = lambda ph, half=half: s_top + PITCH * (ph / math.tau + half)
    path = ob.Path(ARM_L, s_of, turns=turns - half, phi0=0.0, per_turn=72)      # the second strip starts half a turn's climb lower
    flat = ob.flat_strap(path.length / MM, STRIPE + (0.4 if tag == 65 else -0.4), thick, tag, tag, ease_mm=0.4)
    lay_flat("arm wrap strip, " + ("dark" if tag == 64 else "light"), flat, path.length / MM)
    over = (1.6 + 0.9) if tag == 65 else 0.0                    # the light strip is wound second: it rides over the dark one's edges
    finish(name, ob.worn(flat, lambda q, path=path, over=over: path.wear(q, gap=(GAP + over) * MM)))
report["arm_wrap"] = dict(turns_each=round(turns, 2), stripe_mm=STRIPE, covers_mm=round((s_end - s_top) / MM, 1))

bracelets, bangles = ml.Part(), ml.Part()
for t in (0.60, 0.68, 0.76, 0.84, 0.92):                        # five leather bands [pack: black bands 1.2-1.5 cm]
    s_b = S_ELBOW + t * fore_l
    _, w = band(ARM_L, lambda ph, s_b=s_b: s_b, 12.0, 2.2, 66, f"bracelet at {t:.2f}", overlap=0.0)
    bracelets.extend(w)
finish("MP_Bracelets", bracelets, sharp=50)
for n, t in enumerate((0.64, 0.72, 0.80, 0.88, 0.96)):     # five brass bangles: rigid circles
    s_b = S_ELBOW + t * fore_l
    o, a, e1, e2, hull = ARM_L.ring(s_b)[:5]
    cx, cy = (sum(v) / len(hull) for v in zip(*hull))
    R = max(math.hypot(x - cx, y - cy) for x, y in hull) + (1.0 + 1.6) * MM              # just clear of the wrist's widest point
    tilt = Matrix.Rotation(math.radians(2.0 if n % 2 else -2.0), 3, e1)
    tube, seg, sides = 1.6 * MM, 56, 8
    rings = []
    for k in range(seg):
        ph = math.tau * k / seg
        d = e1 * math.cos(ph) + e2 * math.sin(ph)
        rings.append([o + e1 * cx + e2 * cy + tilt @ (d * (R + tube * math.cos(math.tau * j / sides)) + a * (tube * math.sin(math.tau * j / sides)))
                      for j in range(sides)])
    for k in range(seg):
        k2 = (k + 1) % seg
        for j in range(sides):
            j2 = (j + 1) % sides
            mid = (rings[k][j] + rings[k2][j2]) / 2
            ob.quad(bangles, [rings[k][j], rings[k2][j], rings[k2][j2], rings[k][j2]],
                    mid - (o + e1 * cx + e2 * cy + tilt @ ((e1 * math.cos(math.tau * (k + 0.5) / seg) + e2 * math.sin(math.tau * (k + 0.5) / seg)) * R)), 67)
    report.setdefault("bangle_inner_diameter_mm", []).append(round(2 * (R - tube) / MM, 1))
finish("MP_Bangles", bangles)

# ---- the flat pieces, laid out to look at -----------------------------------------------------------------------
laid = ml.Part()
for row, (name, part, length) in enumerate(flats):
    laid.extend(ob.moved(part, -length * MM / 2, 0.95 + 0.05 * row))
ob.weld(laid)
ml.tidy(laid)
ml.make_object("MP_WrapsFlat", laid, "MP_Flat", "MP_Wraps", tag_attr="MP_Region", sharp_angle=50)

# ---- checks ---------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
skin_hits = {}
for n, (V, F) in meshes.items():
    t = BVHTree.FromPolygons(V, F, all_triangles=True)
    hits = len(t.overlap(SKIN))
    if hits:
        skin_hits[n] = hits
report["cut_into_the_skin"] = skin_hits
report["smooth_ring_moved_out_mm_at_most"] = {"thigh, her left": round(THIGH[1].proud / MM, 2), "thigh, her right": round(THIGH[-1].proud / MM, 2),
                                              "arm, her right": round(ARM_R.proud / MM, 2), "arm, her left": round(ARM_L.proud / MM, 2)}
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-wraps.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
