"""Mosh Pit Buckle Boots, stage 3 step 1: the boot's shell (upper and lugged sole), for HUM_F (camp boots,
projects/mosh-pit-boots). Step 2 adds the four straps and buckles.

Plan: projects/mosh-pit/review/stage1-plan.md sections 4.4, 5.1-5.3 and 6 (agreed 2026-11-27). Reference: the spec's item
11 and edge table, the body fit diagram 01 (the shaft, 1 px = 1 mm) and the detail fit diagram 02 (the foot, sole and
plan outline, 3 px = 1 mm), both in reference/game/mosh-pit/ (ignored); images 12-14 for the look. Heights h are over the
bare sole, which lies H0 under z 0.

What the drawings give, and what this script takes:
- The shaft, from 01: front, back, inner and outer lines by height. It runs nearly straight from the opening down to the
  ankle, so it stands about 2 cm off the shin in front and behind at the ankle, 6-8 mm at the sides; at the opening 9-10
  mm. 02 draws the shaft tighter at the ankle (89 mm deep at h 150 against 01's 116); images 13 and 14 show the straight
  shaft, so 01 holds above the heel [mine]. Each section is a superellipse through the four lines, joined (convex hull)
  with the leg's own section 5 mm out, so it never comes closer than that.
- The opening: 35.4-35.8 at the sides and back, the tongue's peak 36.7 [spec]; a rolled rim [spec "rolled uneven"].
- The foot, from 02: the plan outline (114 mm at the ball, 86 at the heel, 81 at the waist, 278-280 long) [02], the
  toe box's top over the welt (45 mm behind the toe, 51 at y 0.10, 62 at y 0.06) [02].
- The sole keeps its drawn sizes (references/footwear.md: a sole has its own size): 26 mm under the ball and 53 at the
  heel [02: welt -5.7 and +5, treads -32 and -48]. A heel can't lift her (plan 5.1), so both treads stand on the floor
  and the welt line rises 27 mm from the ball to the heel instead of the drawing's 11; the upper between the welt and the
  shaft is that much shorter. The arch notch under the waist is 16 mm [mine; 02 9 mm, image 13 about 20]. Lugs every
  24 mm, 9 mm deep [02's sidewall ticks], none under the notch.

Method: scripts/shoelib.py (Solid from the drawn sections, build_upper with its rolled collar and tongue, build_sole with
lugs). Only the left boot is built; meshlib.pair mirrors it.

Objects (collection MP_Boots, material MP_Boots, face attribute MP_Region), both boots each:
  MP_BootUpper   shaft, heel counter, vamp, toe and tongue (upper 60); rolled rim and facing (collar 61)
  MP_BootSole    welt 62, midsole 63, lugged outsole 64, footbed 65

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_boots.py -- [--save] [--report=<json>]
The numbers marked [mine] are my choices, matched by eye to the references.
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
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/mosh-pit-boots/review/stage3-boots-shell.json"))
MM = ml.MM
H0 = 0.0068                     # the bare sole lies this far under z 0
COLL, MAT, ATTR = "MP_Boots", "MP_Boots", "MP_Region"
REGIONS = dict(none=0, upper=60, collar=61, welt=62, midsole=63, outsole=64, footbed=65, strap=66, tail=67, buckle=68,
               prong=69, keeper=70)
z_of = lambda h: h * MM - H0    # noqa: E731  height over the bare sole (mm) to z (m)

# ------------------------------------------------------------------------------- the shaft (01, mm)
# Lines read off the body fit diagram's front and left views (straps and buckles left out); held below their first
# height. The back follows 02 under h 160 (the heel counter: -100 to -112 there), 01 above.
SH_FRONT = ((140, 3.0), (160, 4.0), (175, 6.0), (210, 10.0), (360, 11.0))
SH_BACK = ((100, -109.0), (160, -112.0), (200, -113.5), (230, -116.0), (260, -119.0), (290, -124.0), (320, -130.0),
           (380, -130.0))
SH_INNER = ((140, 62.0), (150, 61.0), (200, 57.0), (250, 50.0), (300, 43.0), (330, 37.0), (380, 36.0))
SH_OUTER = ((140, 130.0), (150, 130.0), (210, 138.0), (230, 142.0), (290, 151.0), (300, 153.0), (330, 158.0),
            (380, 160.0))
SH_N = 2.4                      # the sections' superellipse exponent: an oval with fuller corners [mine]
def sh_min(h):
    """Never closer to the leg than this: 5 mm, 7 at the opening (plan 5.2: 5-7 mm there; spec ease 7). 01's outer line
    there is 3-4 mm off [measured]."""
    return (5.0 + 2.0 * ml.smoothstep(300, 345, h)) * MM

# ------------------------------------------------------------------------------- the opening (spec), mm over the bare sole
RIM_BACK, RIM_FRONT, TONGUE_PEAK = 355.6, 355.0, 366.7
ROLL = ((0.8 * MM, 2.0 * MM), (-0.4 * MM, 4.2 * MM), (-2.8 * MM, 4.8 * MM), (-4.5 * MM, 2.4 * MM))
ROLL_UP = max(u for _, u in ROLL) / MM          # the collar line lies this far under the rim's top

# ------------------------------------------------------------------------------- the sole line and underside (game z, m)
# The welt's top: 26 mm over the floor under the ball, 53 at the heel [02's sole heights], rising through the waist [mine];
# 2.7 mm of toe spring at the tip [02].
ZI_CTRL = ((-0.125, 0.048), (-0.110, 0.050), (-0.095, 0.0515), (-0.060, 0.053), (-0.020, 0.053), (-0.010, 0.051),
           (0.000, 0.047), (0.010, 0.042), (0.021, 0.037), (0.035, 0.033), (0.048, 0.031), (0.060, 0.0295),
           (0.080, 0.028), (0.100, 0.0265), (0.140, 0.026), (0.155, 0.0268), (0.175, 0.031))
# the underside: the heel block and the forefoot on the floor, the arch notch between them, the toe's round [02; mine]
ZB_CTRL = ((-0.130, 0.0), (-0.018, 0.0), (-0.014, 0.010), (-0.010, 0.015), (-0.004, 0.016), (0.006, 0.0135),
           (0.016, 0.009), (0.028, 0.004), (0.040, 0.001), (0.050, 0.0), (0.140, 0.0), (0.150, 0.004), (0.158, 0.010),
           (0.166, 0.020), (0.175, 0.030))
NOTCH = (-0.022, 0.040)         # no lugs here [02: the last sidewall ticks at y +35 and -29 mm]

# ------------------------------------------------------------------------------- the foot box
# The plan outline's half-width [02, mm] less the welt (WELT_OUT) and the footprint's growth (OVER_T); the box's top over
# the welt [02, mm], unrounded (the toe's rounding takes it down to 42 at y 0.150 and 38 at 0.156).
WELT_OUT, OVER_T = 3.5 * MM, 1.5 * MM
OUTLINE = ((-0.080, 42.6), (-0.070, 43.2), (-0.060, 42.6), (-0.040, 40.8), (-0.020, 40.4), (0.000, 41.6), (0.010, 43.2),
           (0.020, 45.4), (0.030, 48.5), (0.040, 50.9), (0.050, 53.2), (0.060, 55.0), (0.070, 56.3), (0.080, 57.0),
           (0.090, 56.9), (0.100, 56.3), (0.110, 54.9), (0.120, 53.2), (0.140, 51.5), (0.160, 50.0))
OVER_WELT = ((0.012, 85.0), (0.027, 74.5), (0.045, 68.0), (0.060, 62.6), (0.080, 54.0), (0.100, 51.0), (0.120, 48.0),
             (0.140, 46.4), (0.160, 46.0))
_zi = ml.pchip(ZI_CTRL)
A_FIT = 1.6 * MM                 # the box's width at the cut and the outline's smoothing take this off [measured: 110.7 mm]
A_CTRL = tuple((y, (w * MM - WELT_OUT - OVER_T + A_FIT)) for y, w in OUTLINE)
# behind the instep the box's top stays under the shaft's column, low at the heel so its flare to the welt stays low [mine]
ZT_CTRL = (((-0.110, 0.092), (-0.080, 0.098), (-0.040, 0.104), (-0.010, 0.114), (0.003, 0.122))
           + tuple((y, float(_zi(y)) + o * MM) for y, o in OVER_WELT))
# the bare foot's centre line (HUM_F, measured), a little in at the toe as the 02 outline is
XC_CTRL = ((-0.110, 0.100), (-0.060, 0.101), (0.000, 0.103), (0.050, 0.105), (0.100, 0.105), (0.140, 0.103),
           (0.165, 0.102))

sl.configure(
    REGIONS=REGIONS, ZI_CTRL=ZI_CTRL, ZB_CTRL=ZB_CTRL, XC_CTRL=XC_CTRL, A_CTRL=A_CTRL, ZT_CTRL=ZT_CTRL,
    Y_FOOT_BACK=-0.108, Y_HC=-0.070, FILLET_FADE=0.040, Y_TC=0.120, Y_TIP=0.160, PT=0.50, PT_H=0.22, HW=5 * MM, HB=9 * MM, NT=2.3, NB=4.0,
    K_FILLET=0.022, SHAFT_OFF=lambda z: 0.0, BULGE_BACK=0.0, BULGE_SIDE=0.0, FRONT_FULL=0.0,
    COLLAR_BACK=z_of(RIM_BACK - ROLL_UP), COLLAR_FRONT=z_of(RIM_FRONT - ROLL_UP), TONGUE=(TONGUE_PEAK - RIM_FRONT) * MM,
    TONGUE_W=0.42, TONGUE_P=4.0, TONGUE_LEAN=0.0, COLLAR_FACING=0.018, COLLAR_T=4.5 * MM, COLLAR_PAD=2.0 * MM,
    # the rolled rim: out over the shaft, up, over and down into the facing [mine; image 12's rolled opening]
    ROLL=ROLL,
    N_COLLAR_MID=2, Z_SPINE_TOP=0.335, Z_ARC=0.150, SHAFT_Z0=0.100, SHAFT_N=55, OVER_T=OVER_T,
    COLS=64, RING_STEP_SHAFT=0.012, RING_STEP_FOOT=0.008, RING_STEP_ARC_OUT=0.008, TOE_STEP=0.006,
    SOLE_STEP=4 * MM, ARC_STEP=3 * MM, TOE_ARC=0.030, HEEL_ARC=0.030, ACROSS=8, SOLE_GAP=0.3 * MM)

# ------------------------------------------------------------------------------- the sole's profile [mine; images 12-13]
WELT_H, WELT_R = 5.0 * MM, 1.5 * MM          # a stitched welt ledge, 5 mm tall
MID = WELT_OUT - 1.0 * MM                    # the stacked midsole, 1 mm in under the welt
OUT_H, OUT_OUT = 13.0 * MM, WELT_OUT - 0.5 * MM     # the lugged outsole: 13 mm tall, its wall 0.5 mm in from the welt's
LUG_DEPTH, LUG_INSET, SOLE_BEV = 9.0 * MM, 1.5 * MM, 2.0 * MM
LUG_PITCH, LUG_LAND, LUG_WALL = 24 * MM, 17 * MM, 2 * MM
SOLE_INNER = 2.0 * MM
SOLE_FULL = WELT_H + 8.0 * MM + OUT_H   # the sole under the ball (26 mm); thinner than this, the profile scales


def sole_profile(px, py, nx, ny, top, s, L, g=0):
    """The footbed's edge under the upper, the welt's rounded ledge, the midsole stepped in under it, the outsole stepped
    out, its wall down to the ground: a bevelled land, or a groove ending LUG_DEPTH up and set in (a sidewall lug)."""
    out = []

    def P(d, z_fn):
        x, y = px + nx * d, py + ny * d
        out.append(Vector((x, y, z_fn(y))))
    # Round the toe the sole thins to a few mm (02: 12 mm at y 156, 3 at 162): every height scales down with it.
    f = min(1.0, (top(py) - sl.z_b(py)) / SOLE_FULL)
    wh, wr, oh, lug, bev = WELT_H * f, WELT_R * f, OUT_H * f, LUG_DEPTH * f, SOLE_BEV * f
    z_w = lambda y: top(y) - wh                                   # noqa: E731
    z_o = lambda y: sl.z_b(y) + oh                                # noqa: E731
    P(-SOLE_INNER, top)
    P(0.8 * MM, top)
    P(WELT_OUT - wr, top)
    P(WELT_OUT, lambda y: top(y) - wr)
    P(WELT_OUT, lambda y: z_w(y) + wr)
    P(WELT_OUT - wr, z_w)
    P(MID, lambda y: z_w(y) - 0.4 * MM * f)
    P(MID, lambda y: z_o(y) + 0.6 * MM * f)
    P(OUT_OUT, z_o)
    P(OUT_OUT, lambda y: sl.z_b(y) + lug + bev + 1.0 * MM * f)
    if g:
        P(OUT_OUT - LUG_INSET, lambda y: sl.z_b(y) + lug + bev)
        P(OUT_OUT - LUG_INSET - bev, lambda y: sl.z_b(y) + lug)
    else:
        P(OUT_OUT, lambda y: sl.z_b(y) + bev)
        P(OUT_OUT - bev, sl.z_b)
    return out


BANDS = ["welt"] * 5 + ["midsole"] * 3 + ["outsole"] * 3
EDGE_OUT = 3

# ================================================================================ the leg and the shaft's sections
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_T = ml.world_mesh(body, triangles=True)
LEG = BVHTree.FromPolygons(BODY_V, [t for t in BODY_T if all(BODY_V[i].x > 0.02 and BODY_V[i].z < 0.45 for i in t)],
                           all_triangles=True)
CODE = np.zeros(len(BODY_V))
for loop_ in body.data.loops:
    CODE[loop_.vertex_index] = body.data.color_attributes[0].data[loop_.index].color[1] * 255
leg = sl.Solid(LEG)                                               # the bare leg's convex sections at SHAFT_Z


def line(table, h):
    hs, vs = zip(*table)
    return float(np.interp(h, hs, vs)) * MM


def section(i):
    """The shaft's section at SHAFT_Z[i]: the drawn oval joined with the leg's own sections sh_min(h) out, those from
    15 mm under to 15 mm over it (the calf widens fast near the opening: one section alone left the shell 3.1 mm off the
    skin there)."""
    z = sl.SHAFT_Z[i]
    h = (z + H0) / MM
    xi, xo, yf, yb = line(SH_INNER, h), line(SH_OUTER, h), line(SH_FRONT, h), line(SH_BACK, h)
    cx, cy, a, b = (xi + xo) / 2, (yf + yb) / 2, (xo - xi) / 2, (yf - yb) / 2
    pts = []
    for k in range(180):
        t = math.tau * k / 180
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + a * math.copysign(abs(c) ** (2 / SH_N), c), cy + b * math.copysign(abs(s) ** (2 / SH_N), s)))
    m = sh_min(h)
    for i2 in range(max(0, i - 3), min(len(sl.SHAFT_Z), i + 4)):
        o, rr = leg.c[i2], leg.r[i2]
        for k in range(0, sl.ANG, 4):
            t = math.tau * k / sl.ANG
            px, py = o[0] + rr[k] * math.cos(t), o[1] + rr[k] * math.sin(t)
            for j in range(12):
                u = math.tau * j / 12
                pts.append((px + m * math.cos(u), py + m * math.sin(u)))
    return pts


SECTIONS = [section(i) for i in range(len(sl.SHAFT_Z))]
solid = sl.Solid(LEG, hulls=SECTIONS)
for h in (110, 150, 200, 250, 300, 340, 355):
    i = min(range(len(sl.SHAFT_Z)), key=lambda k: abs(sl.SHAFT_Z[k] - z_of(h)))
    o, rr, lo, lr = solid.c[i], solid.r[i], leg.c[i], leg.r[i]
    ext = lambda c, r, k: (c[0] + r[k] * math.cos(math.tau * k / sl.ANG), c[1] + r[k] * math.sin(math.tau * k / sl.ANG))  # noqa: E731
    pts_s = [ext(o, rr, k) for k in range(sl.ANG)]
    pts_l = [ext(lo, lr, k) for k in range(sl.ANG)]
    xs, ys = [p[0] for p in pts_s], [p[1] for p in pts_s]
    xl, yl = [p[0] for p in pts_l], [p[1] for p in pts_l]
    print(f"OUT shaft h {h}: x {min(xs) * 1000:.1f}..{max(xs) * 1000:.1f}, y {max(ys) * 1000:.1f}..{min(ys) * 1000:.1f} mm; "
          f"off the leg: inner {(min(xl) - min(xs)) * 1000:.1f}, outer {(max(xs) - max(xl)) * 1000:.1f}, "
          f"front {(max(ys) - max(yl)) * 1000:.1f}, back {(min(yl) - min(ys)) * 1000:.1f}")

# ================================================================================ the upper and the sole
uv, uf, ut, rows, spine, info_u = sl.build_upper(solid)
print("OUT upper rings", info_u)
upper = ml.Part()
upper.add(uv, uf, ut)
lugs = (sl.lug_pattern(LUG_PITCH, LUG_LAND, LUG_WALL), NOTCH, LUG_DEPTH)
sole, sole_outline, info_s, lm_s = sl.build_sole(solid, uv, uf, sole_profile, BANDS, EDGE_OUT, ref_span=6, lugs=lugs)
print("OUT sole", info_s)

# ================================================================================ objects and checks
PIECES = {"MP_BootUpper": (upper, None), "MP_BootSole": (sole, 60)}
SHARP_TAGS = {"MP_BootUpper": [(REGIONS["upper"], REGIONS["collar"])]}
if bpy.data.materials.get(MAT) is None:
    bpy.data.materials.new(MAT)
tris = {}
for name, (part, sharp) in PIECES.items():
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp,
                                   sharp_tags=SHARP_TAGS.get(name, ()))
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}
own, pairs = ml.crossings(meshes)
print("OUT tris", tris, sum(tris.values()), "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
for nm, (Va, Fa) in meshes.items():
    if own[nm]:
        _t = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
        _k = ml.keyed(Va, Fa)
        _x = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[p]), Vector()) / 3) for p, q in _t.overlap(_t)
                     if p < q and not (_k[p] & _k[q])})
        print(f"OUT   {nm} self crossings at", [x for x in _x if x[0] > 0][:20])
for (a, b) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b))
    Va, Fa = meshes[a]
    cen = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in ta.overlap(tb)})
    print(f"OUT   {a} x {b} at", [c for c in cen if c[0] > 0][:30])
allz = [v.z for V_, _ in meshes.values() for v in V_]

# the body: crossing it, and the shins (drawn) that stand outside the boot under its rim
skin_tree = BVHTree.FromPolygons(BODY_V, BODY_T, all_triangles=True)
FEET = {i for i in range(len(BODY_V)) if abs(CODE[i] - 150.5) < 2.5}
shown_tree = BVHTree.FromPolygons(BODY_V, [t for t in BODY_T if not all(i in FEET for i in t)], all_triangles=True)
through = {n: len(BVHTree.FromPolygons(*m, all_triangles=True).overlap(shown_tree)) for n, m in meshes.items()}
shins = [BODY_V[i] for i in range(len(BODY_V)) if abs(CODE[i] - 36) < 2.5 and BODY_V[i].x > 0.02]
rim_at = lambda p: sl.collar_h(math.atan2(p.x - spine[0], -(p.y - spine[1])) % math.tau)   # noqa: E731
shin_out = [p for p in shins if p.z < rim_at(p) - 0.004 and solid.f(p) > 0]
# the upper's clearance over the leg, by height band
UV, _ = meshes["MP_BootUpper"]
gaps = {}
for lo_, hi_ in ((0.10, 0.15), (0.15, 0.25), (0.25, 0.32), (0.32, 0.37)):
    near = [(skin_tree.find_nearest(v)[3], v) for v in UV if v.x > 0 and lo_ <= v.z < hi_]
    if near:
        ds = [d for d, _ in near]
        d0, v0 = min(near, key=lambda t: t[0])
        gaps[f"z {lo_:.2f}-{hi_:.2f}"] = dict(min_mm=round(d0 / MM, 1), median_mm=round(float(np.median(ds)) / MM, 1),
                                              at=tuple(round(c, 4) for c in v0))
foot = [BODY_V[i] for i in range(len(BODY_V)) if abs(CODE[i] - 150.5) < 2.5 and BODY_V[i].x > 0.02]
foot_out = [p for p in foot if solid.f(p) > 0 and p.z > sl.z_i(p.y)]
print(f"OUT ground {min(allz):.5f}, top {max(allz):.4f}; crossing the body (its drawn regions) {through}; shins under the rim outside the "
      f"boot {len(shin_out)} of {len(shins)}; bare foot outside the upper (above the welt) {len(foot_out)} of {len(foot)}")
print("OUT clearance over the skin", gaps)
rim = [v for v in UV if v.x > 0]
print(f"OUT rim: highest z {max(v.z for v in rim):.4f} (h {(max(v.z for v in rim) + H0) / MM:.1f} mm)")
report = dict(tris=tris, total_tris=sum(tris.values()), crossings_self=own,
              crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()}, crossing_body=through,
              lowest_z=round(min(allz), 5), shins_outside=len(shin_out), foot_outside=len(foot_out), clearance=gaps,
              upper=info_u, sole=info_s)
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
