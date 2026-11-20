"""Dorothy clothes v2, stage 3d: the cropped denim vest, its silver studs and the satin shoulder bows.

Redo of v1 (review/stage1-redo-plan.md, approved 2026-11-18; v1 is in commit 4aa7f9d). As the plan's Q5
default says, the turnaround sets shape and placement and the photo sets front construction and hardware
(art/source/reference/). The turnaround's views are read at 3.0 mm per sheet pixel, anchored on the corset's
dip (y 140 -> 1.366) and V point (y 182 -> 1.240):
- fronts hanging straight down over the outer bust, their edges at x +-0.091 from the hem to z 1.40 (front
  view: 209.2 and 270 px, +-30.4 px), then up the straps to the neck point (v1)
- the front edge meets the hem in a rounded corner, 12 mm (photo: about 10 x 18 px)
- a deep V side opening: the front and back panels meet only below z 1.282 (side view: the V's bottom at
  y 168); the opening is 25 mm across at z 1.30, 45 at 1.336 and 66 at 1.372 (side view)
- the back panel's armhole edge at x +-0.108..0.104 above the underarm (back view), a high round back neck at
  1.515 (v1; back view y 88-91), and a hem band 27 mm tall (back view y 171-180) carrying a half-belt tab,
  54 x 12 mm, at the centre back (y 171-175)
- the hem at z 1.243 at the front (front view 181.7 px) and 1.246 at the back
- edges rolled over a 2.8 mm bead into a facing (plan: 3 mm rolled edges)
- 13 domed studs down each front in rows of 2, 1, 2, 1, 2, 1, 2, 2 from the top (photo, 2.5x crops)
- a satin bow at the outer end of each shoulder strap, its two loops lying front and back over the
  shoulder and two notched tails, about 16 cm, lying down the outside of the upper arm (photo; plan Q3)

Shell (as v1): on each side a back patch (centre back to the side seam and the back armhole, up to the back
neck and the shoulder seam) and a front patch (side seam and front armhole to the front edge, up to the
shoulder seam), Coons patches on a chart (psi, h) round the torso: below Z_SPH rays run horizontally from the
torso axis at height h, above it they fan from the axis point at Z_SPH so they climb over the shoulders.
Every vertex moves only along its own ray, relaxed as a taut membrane 5 mm off the skin and, along the ray, 4
mm outside the corset, its lace and the shorts. v2 has about 8 mm quads (24 + 12 columns, 36 rows), the
outline above, and builds the left half first with the right half mirrored face for face (uvlib.mirror_uvs).

Bows: laid out in bow-local coordinates (t round the shoulder, + to the front; u along it, + toward the
neck; n off the surface) and wrapped onto the surface they lie on: the vest's strap at the knot, then the
shoulder and upper arm. The chart is a core curve from inside the shoulder through the shoulder joint and
down the arm, with rays round it; the surface under each ray is the outermost of the vest and the skin, made
taut (its slope limited) so ribbons bridge the step at the vest's armhole edge. The parts are those of the
thigh bows (create_dorothy_stocking_bows.py): a knot, two loops, two tails.

Open fronts (2026-11-19, after 1.0.0.12; OPEN, OPEN_SIM): below z 1.40 each front falls open off the bust
instead of following the torso. The shell's front patch is recut there: from each column's most forward
point down, y moves `hang` (0.6) of the way to plumb and x moves out by up to `spread` (15 mm) at the hem,
both fading out over the half of the panel nearest the side seam. Blender cloth then settles the recut panel
for 150 frames (pinned above z 1.40, its rest shape the recut) against one envelope collider: the outermost
skin or under-layer along the chart rays. The front hem is only 50 mm wide and joins the back by a 38 mm
side seam, so without the recut, inextensible cloth only swings the hem out (14 mm) and can't hang forward.
The garments themselves as colliders let the cloth through, and an envelope that faces inward throws it
through, so the envelope's faces are checked against the outward horizontal direction from the torso axis.
Folds, studs and bows follow the settled shell; the right half is mirrored. OPEN = False rebuilds 1.0.0.12.

Folds (v3, 2026-11-19; references/folds.md): drag folds round the armholes, where the body field compresses
as the arms move, most at the back (VFOLD: 30 mm apart, 3 mm deep, valleys held off the skin and the layers
under). The fronts hang flat, as in the photo. Finer creases are in the normal map (TEX_FOLDS).

Objects (DOR_Garment): DOR_Vest (Cloth_Primary; DOR_Region back 1, front 2, back hem band 3, binding 4,
facings 5, tab 6), DOR_Studs (Metal_Primary), DOR_VestBows (Cloth_Secondary; knot 2, loops 3, tails 4, as
the thigh bows). The v1 pieces are moved to DOR_Garment_v1.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_vest.py -- [--save] [--landmarks=<json>]
"""
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import foldlib as fl  # noqa: E402
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
LANDMARKS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--landmarks=")), None)
MM = 0.001
T0 = time.time()

# --- shell ----------------------------------------------------------------------------------------
Z_SPH, R_C = 1.40, 0.12  # chart: horizontal rays below Z_SPH, a fan from the axis above it [v1]
XLIM = 0.16              # torso sections stop short of the arms (inner arm x >= 0.174 below z 1.40) [v1]
NB_U, NF_U = 24, 12      # columns: back patch (centre back .. side), front patch (side .. front edge)
NV, K_AB = 44, 5         # rows from the hem to the top (6.4 mm at the centre back, 8-10 mm along the armholes
                         # and the front edge); the side seam is rows 0..K_AB (7.6 mm)
OFF = 5.0 * MM           # off the skin [v1]
EDGE_OFF = 6.0 * MM      # at the edges, room for the bead and facing under them [v1]
UNDER_GAP = 4.0 * MM     # along the ray, outside the layers under the vest [plan gate]
# ... and at least this far from their nearest point: over the bust's slope the ray runs oblique, and the bead
# and facing (1.75 / 1.5 mm inside the shell) came within 0.78 mm of the corset (2026-11-18 first run) [mine]
UNDER_NEAR, UNDER_NEAR_EDGE = 2.5 * MM, 4.0 * MM
EDGE_ZONE = 12 * MM      # vertices this close to an edge carry the bead and facing under them
POKE_BODY = 3.0 * MM
ITERS, LAM = 1000, 0.5   # 2x v1's density per axis needs about 3x its 300 steps (the corset's lesson)
# Folds (below) [all mine, 2026-11-19]: drag folds round the armholes. Compression seeds a fold at 0.008 and
# ends it under 0.003, full depth at 0.014 (the vest's own range: p95 0.013, p99 0.019; the shorts' p99 is 0.20).
# 30 mm apart, as broad as the vest's 6-10 mm quads can carry (finer ones go in the normal map), 3 mm deep, at
# 25-90 mm long (the compressed zone is short). Valleys sink 0.3 of the depth but stay 3 mm off the skin and 1.5 mm
# off the corset and lace; nothing within 6 mm of a bound edge.
VFOLD = dict(spacing=30 * MM, depth=3.0 * MM, seed=0.008, stop=0.003, full=0.014, min_len=25 * MM, max_len=90 * MM,
             bias=0.3, edge=6 * MM, skin_room=3.0 * MM, under_room=1.5 * MM)
BAND_ROWS = 4            # back hem band: back-panel rows 0..3, z 1.246..1.275 [turnaround back view, 27 mm]
UNDER = ("DOR_Corset", "DOR_CorsetLace", "DOR_Shorts", "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle")
# Open fronts (the user, 2026-11-19: the sides should be "naturally falling open from her breasts"; the relaxed
# shell follows the corset in under the bust). Each front below z_pin is recut to hang from the bust: below
# each column's most forward point it comes `hang` of the way to the plumb line and moves `spread` out to the
# side at the hem, both fading toward the side seam (open fronts, below). Blender's cloth then settles it for
# `frames` frames, `distance` off an envelope of the body and the layers under the vest; the back patch, the
# seams and everything above z_pin stay where the relaxation put them. Denim-like stiffness. Plumb (hang 1.0)
# looked boxy; hang 0.6 with spread 15 mm reads as fallen open (review/vest-open-stage3.png). OPEN = False
# rebuilds 1.0.0.12's vest. DOR_VEST_OPEN='{"hang": 0.8}' (JSON) overrides OPEN_SIM for a preview. [all mine]
OPEN = True
OPEN_SIM = dict(z_pin=1.40, frames=150, quality=12, mass=0.3, tension=40.0, shear=40.0, bending=10.0,
                air_damping=2.0, distance=3.0 * MM, env_psi=(40, 221, 1.0), env_h=(1.20, 1.4301, 0.0025),
                env_off=0.5 * MM, hang=0.6, lean=0.0, w_cols=0.5, spread=15 * MM)

# --- outline (left side) --------------------------------------------------------------------------
FX = 0.091               # the fronts' edges [turnaround front view, +-30.4 px]
Z_HEM_F, Z_HEM_S, Z_HEM_B = 1.243, 1.245, 1.246   # hem: front edge, side seam, centre back [turnaround]
R_CORNER = 12 * MM       # the front edge turns into the hem round this radius [photo]
Z_AB, PSI_SIDE = 1.282, 88   # the side opening's V bottom, on the side seam [turnaround side view; v1 psi]

# --- bound edges ----------------------------------------------------------------------------------
BEAD_R = 1.4 * MM        # the rolled edge, 2.8 mm thick [plan: 3 mm rolled edges]
BEAD_ANGLES = (90, 35, -20, -90)   # round the bead from its top over the edge to its inner side (corset)
TURN_THICK, TURN_DEPTH = 1.5 * MM, 8 * MM

# --- back tab -------------------------------------------------------------------------------------
TAB_HALF, TAB_Z = 27 * MM, (1.261, 1.273)   # [turnaround back view: 18 x 4 px at y 171-175]
TAB_THICK, TAB_STEP = 1.2 * MM, 4.5 * MM

# --- studs ----------------------------------------------------------------------------------------
# Photo (2.5x crops of the image-left front): rows at y 509, 534, 575, 603, 643, 674, 712, 757 with pairs
# at 509, 575, 643, 712 and 757. The pair's inner stud and the singles are about 13 px from the front edge,
# the pair's outer stud about 33 px (0.71 mm per px: 9 and 23 mm, the outer one foreshortened round the
# side); the turnaround's front view puts a stud 4 px (12 mm) in from the edge. Heights: the end rows at the
# corset's own photo mapping (757 -> 1.258, 509 -> 1.419: photo_z and photo_z_cup in create_dorothy_corset.py,
# so the top row sits as far over the outer neckline as in the photo), evenly between them (0.649 mm per px),
# as the photo's rows are. Size: the photo's studs are 8-10 px across [photo; v1 r 4.0].
STUD_PX = (509, 534, 575, 603, 643, 674, 712, 757)
STUD_PAIR = (True, False, True, False, True, False, True, True)
STUD_IN, STUD_OUT = 11 * MM, 27 * MM        # from the front edge, along the shell [photo, turnaround]
STUD = dict(r=3.5 * MM, sides=12, profile=((1.0, 0.4), (0.84, 0.55), (0.72, 1.35), (0.44, 2.15), (0.0, 2.45)))
LIFT = 0.25 * MM


def stud_z(y):
    return 1.258 + (757 - y) * 0.649 * MM


# --- shoulder bows (bow-local mm; [mine] unless marked) --------------------------------------------
BOW_X = 0.113            # the knot's centre on the shoulder seam: 0.85 of the way from the neck point (x
                         # 0.072) to the shoulder point (0.120). The turnaround's back view has the knots at
                         # +-123 mm in T-pose, the photo at the outer shoulder; the knot stays on the strap.
CORE_A = Vector((0.07, -0.035, 1.49))       # the bow chart's core starts inside the shoulder, under the strap
SLOPE = 0.35             # the ribbons' surface: its height may fall at most this much per unit length
N_REST = 2.0 * MM        # tails at rest off that surface (thigh bows: 1.5 off the stocking)
N_MIN = 1.5 * MM
# The bow (knot and loops) is about 55 mm front to back: turnaround side view 18 px (54 mm), photo about
# 57 mm; the back view has it about 15 px (45 mm) across the shoulder. Loop length and width are fitted to
# that extent [mine]. Flat loops: 30 mm measured 107 mm, 18 mm 79 mm, 12 mm 62 x 35 x 19 (front to back,
# across, tall); h_out 30 on 10 mm loops reached past the knot's edge and cut it. Standing loops (below):
# 32 mm bent up 105 degrees measure 55 x 36 x 35 mm.
KNOT = dict(half_t=8.5 * MM, a_u=11 * MM, a_n=3.0 * MM, n=6.5 * MM, power=4, sides=24, swell=1.08)
LOOP = dict(a0=5 * MM, length=32 * MM, h_in=9 * MM, h_out=26 * MM, droop=8 * MM, width=13 * MM,
            w_knot=2.5 * MM, flare=math.radians(50), cup=1.5 * MM, n_knot=4.5 * MM, n_in=3.5 * MM,
            segments=48, rows=5)
# The loop stays a narrow strip until it has left the knot's open end, then widens over 0.26 of its length
# (the thigh bows' 46 mm loops widen at 0.04-0.30; these are shorter, and widening there cut the knot).
LOOP["e_knot"] = (KNOT["half_t"] - LOOP["a0"]) / LOOP["length"] + 0.02
LOOP["e_open"] = LOOP["e_knot"] + 0.26
# Standing loops (the user, 2026-11-18: "make the bow loops taller"; the turnaround's back view has them about
# 40 mm tall, the photo's stand up off the shoulder): past the knot's open end each loop bends up off the
# shoulder round a radius, like a ribbon leaving the knot, then runs straight at the full angle [mine].
# Past 90 degrees: the bow-local n runs along rays that fan out round the shoulder, so a loop bent to 90 leans
# out front and back (75 mm front to back); 105 stands it about upright.
LOOP.update(bend_t0=KNOT["half_t"], bend_r=7 * MM, bend=math.radians(105), flare=math.radians(30))
# Bend about the ribbon's mid-width: the loop's band is bent edgewise, and a point further above the pivot
# than the bend radius turns inside out (pivot at the band's lower edge folded 8 faces).
LOOP["bend_n0"] = LOOP["n_in"] + LOOP["width"] * math.cos(LOOP["flare"]) / 2


def loop_bend(sigma, t, n):
    """Bend a loop point (bow-local t, n) up about the knot's open end (a bend deformer in the t-n plane)."""
    d = sigma * t - LOOP["bend_t0"]
    if d <= 0:
        return t, n
    rb, h = LOOP["bend_r"], n - LOOP["bend_n0"]
    a = min(d / rb, LOOP["bend"])
    rest = d - rb * a
    tt = (rb - h) * math.sin(a) + rest * math.cos(a)
    nn = rb - (rb - h) * math.cos(a) + rest * math.sin(a)
    return sigma * (LOOP["bend_t0"] + tt), LOOP["bend_n0"] + nn
# Tails: the photo's long tail runs about 240-270 px down the arm from the knot (0.69 mm per px at the
# shoulders: 16.5-18.6 cm); plan Q3: reference length, about 15 cm, resting on the vest and upper arm.
TAIL = dict(t0=3.5 * MM, u0=-7 * MM, w0=4.5 * MM, w1=16 * MM, flare=30 * MM, notch=13 * MM,
            settle=(5 * MM, 32 * MM), ripple=0.4 * MM, across=5,
            rows=(0, 1.5, 3, 5, 8, 12, 17, 23, 30, 38, 47, 57, 68, 80, 92, 104, 116, 128, 140, 150, 158),
            spread={1: math.radians(10), -1: math.radians(14)},      # sigma +1 toward the front, -1 the back
            length={1: 165 * MM, -1: 150 * MM})
# Free tails (2026-11-19; the user on 1.0.0.7: the ribbons are "plastered to the legs and arms", they should
# float free like the Deathstalker's cloth streamers, and chose cloth physics). Each tail lies over the
# shoulder out of the knot for `drape`, on the 1.0.0.7 route, then leaves the arm along its own line (`kick`
# off it), leaned `lean` off the arm over `bend`, turning `twist` about its length, with a small sway. The
# rest pose holds the arm 34 deg below level, so the tails run along it rather than hang; when the arm is
# down the cloth hangs them beside it. HANG = False rebuilds 1.0.0.7's tails. [all mine]
# 1.0.0.8 lifted each tail off the shoulder's top 5 mm out of the knot and pinned 20 mm, and the cloth
# dropped the rest through the shoulder: in game they "are falling inside the shoulders. They need to flow
# naturally over the shoulders" (the user, 2026-11-19). 1.0.0.9 drapes them over the shoulder's cap and pins
# that part, so the cloth hangs the rest from the outside of the arm (tools/preview_dorothy_cloth.py).
HANG = True
TAIL.update(drape=85 * MM, kick=0.0, bend=60 * MM, lean=math.radians(4), sway=(1.5 * MM, 110 * MM),
            twist={1: math.radians(25), -1: math.radians(-25)})
# The pinned part rises `rise` = (length, height) off the arm before the drape ends, so the cloth starts its hang
# clear of an arm that hangs a little out from plumb (the preview's idle: the arm 76-90 deg below level).
TAIL["rise"] = (30 * MM, 8 * MM)
# Cloth paint (DOR_ClothFree, per vertex): 0 = pinned to the skin, 1 = free. Pinned through the knot and over
# the shoulder (s <= PIN). [mine]
PIN = TAIL["drape"]
# The V notch tapers in over the last notch_ramp x notch of the tail, so the middle column moves at half
# speed there. Cut into the last row alone (1.0.0.7), it reached past the row before it (notch 12-13 mm,
# last row 7.5-10.4 mm long), and the two middle tip quads folded over (2026-11-19, the UV gate's
# stretched islands). The tip itself is unchanged. [mine]
TAIL["notch_ramp"] = 2.0

REGION = dict(back=1, front=2, band=3, binding=4, facing=5, tab=6)
BOW_REGION = dict(knot=2, loop=3, tail=4)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
assert bpy.data.objects["DOR_Corset"].get("dor_v2"), "build the v2 corset first (create_dorothy_corset.py)"
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
SECTIONS = ml.BodySections(body)
rig = bpy.data.objects["Armature"]


def archive_v1(name):
    obj = bpy.data.objects.get(name)
    if obj is None or obj.get("dor_v2"):
        return False
    coll = bpy.data.collections.get("DOR_Garment_v1") or bpy.data.collections.new("DOR_Garment_v1")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    mw = obj.matrix_world.copy()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    obj.parent = None
    obj.matrix_world = mw
    obj.name = obj.data.name = "v1_" + name
    obj.hide_render = obj.hide_viewport = True
    return True


archived = [n for n in ("DOR_Vest", "DOR_VestBows", "DOR_Studs") if archive_v1(n)]

# =============================================================================== chart
_axis = {}


def torso_axis(z):
    """Centroid of the torso's convex cross-section at z (on the midline) [v1]."""
    key = round(z, 3)
    if key not in _axis:
        _axis[key] = ml.poly_centroid(SECTIONS.hull(key, XLIM))[1]
    return Vector((0.0, _axis[key], z))


A_SPH = torso_axis(Z_SPH)


def chart_ray(psi, h):
    if h <= Z_SPH:
        return torso_axis(h), ml.pdir(psi)
    b = (h - Z_SPH) / R_C
    return A_SPH.copy(), Vector((math.sin(psi) * math.cos(b), -math.cos(psi) * math.cos(b), math.sin(b)))


def chart_of(p):
    """Chart coordinates of the ray through p."""
    if p.z <= Z_SPH:
        return math.atan2(p.x, -(p.y - torso_axis(p.z).y)), p.z
    v = p - A_SPH
    return math.atan2(v.x, -v.y), Z_SPH + R_C * math.atan2(v.z, math.hypot(v.x, v.y))


def skin_hit(psi, h):
    o, d = chart_ray(psi, h)
    hit = bvh.ray_cast(o, d, 0.5)
    if hit[0] is None:
        raise RuntimeError(f"no skin at psi {math.degrees(psi):.1f} h {h:.3f}")
    return hit[0], hit[3], o, d


def K(psi_deg, h):
    return math.radians(psi_deg), h


def P(x, y, z):
    return chart_of(Vector((x, y, z)))


def x_key(x, z, front):
    """Chart point of the skin point at height z (<= Z_SPH) whose x is x, on the front (psi 90..180) or the
    back (0..90): a position read off the turnaround's front or back view."""
    lo, hi = (math.pi / 2, math.pi) if front else (0.0, math.pi / 2)
    for _ in range(40):
        mid = (lo + hi) / 2
        px = skin_hit(mid, z)[0].x
        if front:
            lo, hi = (mid, hi) if px > x else (lo, mid)
        else:
            lo, hi = (mid, hi) if px < x else (lo, mid)
    return (lo + hi) / 2, z


def back_key(x, z):
    if z <= Z_SPH:
        return x_key(x, z, False)
    hit = bvh.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)), 1.0)[0]
    return P(x, hit.y, z)


def arc_pt(theta_deg):
    """The front corner's arc in the front view (x, z): centre (FX + R, Z_HEM_F + R), 270 on the hem, 180 on
    the front edge."""
    th = math.radians(theta_deg)
    return x_key(FX + R_CORNER * (1 + math.cos(th)), Z_HEM_F + R_CORNER * (1 + math.sin(th)), True)


# =============================================================================== outline (left side)
NP = P(0.072, -0.035, 1.548)        # neck point: inner end of the shoulder seam [v1; back view 1.546 at 0.075]
SP = P(0.120, -0.035, 1.530)        # shoulder point: outer end, top of the armhole [v1]
CBN = P(0.0, -0.084, 1.515)         # centre-back neck [v1; back view y 88-91]
CBH, SH = K(0, Z_HEM_B), K(PSI_SIDE, Z_HEM_S)
AB = K(PSI_SIDE, Z_AB)
CORNER = arc_pt(225)
OUTLINE = dict(
    hem_b=[CBH, SH],
    hem_f=[SH, arc_pt(270), arc_pt(247.5), CORNER],
    cb=[CBH, CBN],
    side=[SH, AB],
    # The opening's back edge: psi from its width in the side view (25 / 45 / 66 mm across at 1.30 / 1.336 /
    # 1.372, the front edge nearly upright) up to the underarm, then in to the strap [turnaround side view].
    # The back view can't place it: the bow tails hang over it there (x 37-49 px, 0.111-0.147); its x 0.130
    # -> 0.116 is 39-43 px, just behind them. Easing straight to the back view's 0.108 at 1.41 folded the back
    # panel (2026-11-18 first run).
    arm_b=[AB, K(80, 1.30), K(74, 1.336), K(69, 1.372), back_key(0.128, Z_SPH), back_key(0.124, 1.45),
           back_key(0.117, 1.486), P(0.115, -0.068, 1.512), SP],
    arm_f=[AB, K(92, 1.30), K(95, 1.336), K(98, 1.372), K(101, 1.40), P(0.125, 0.05, 1.44),
           P(0.122, 0.035, 1.48), P(0.12, 0.0, 1.515), SP],
    front=[CORNER, arc_pt(202.5), arc_pt(180), x_key(FX, 1.30, True), x_key(FX, 1.35, True),
           x_key(FX, Z_SPH, True), P(0.088, 0.085, 1.45), P(0.08, 0.045, 1.50), P(0.076, 0.005, 1.535), NP],
    neck_b=[CBN, P(0.03, -0.082, 1.519), P(0.055, -0.069, 1.533), P(0.067, -0.05, 1.544), NP],
    seam=[NP, SP],
)
# The back neckline leaves the centre back level: it meets its mirror image without a point [v1].
GHOSTS = dict(neck_b=(-OUTLINE["neck_b"][1][0], OUTLINE["neck_b"][1][1]))


def spline(keys, per_seg=60, ghost=None):
    """Centripetal Catmull-Rom through chart points (psi scaled to metres at r 0.13); `ghost` is an
    optional lead-in point before the first key [v1]."""
    pts = [np.array((k[0] * 0.13, k[1])) for k in keys]
    if len(pts) == 2:
        out = [pts[0] + (pts[1] - pts[0]) * t for t in np.linspace(0.0, 1.0, per_seg + 1)]
    else:
        lead = np.array((ghost[0] * 0.13, ghost[1])) if ghost else 2 * pts[0] - pts[1]
        ext = [lead] + pts + [2 * pts[-1] - pts[-2]]
        out = []
        for k in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[k - 1:k + 3]
            t1 = np.linalg.norm(p1 - p0) ** 0.5
            t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5
            t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5
            ts = np.linspace(t1, t2, per_seg + 1)
            for t in ts if k == len(ext) - 3 else ts[:-1]:
                a1 = (t1 - t) / t1 * p0 + t / t1 * p1
                a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
                a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
                b1 = (t2 - t) / t2 * a1 + t / t2 * a2
                b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
                out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return [(c[0] / 0.13, c[1]) for c in out]


def resample(keys, count, ghost=None):
    """count + 1 chart points at equal arc length on the skin along the curve through the keys [v1]."""
    dense = spline(keys, ghost=ghost)
    pts = [skin_hit(*c)[0] for c in dense]
    arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    targets = np.linspace(0.0, arc[-1], count + 1)
    out = np.stack([np.interp(targets, arc, [c[0] for c in dense]), np.interp(targets, arc, [c[1] for c in dense])], 1)
    out[0], out[-1] = dense[0], dense[-1]
    return out, arc[-1]


counts = dict(hem_b=NB_U, hem_f=NF_U, cb=NV, side=K_AB, arm_b=NV - K_AB, arm_f=NV - K_AB, front=NV,
              neck_b=NB_U - NF_U, seam=NF_U)
B = {}
lengths = {}
for name, keys in OUTLINE.items():
    B[name], lengths[name] = resample(keys, counts[name], GHOSTS.get(name))


def skin_grid(G):
    return [[skin_hit(*G[j, i])[0] for i in range(G.shape[1])] for j in range(G.shape[0])]


def folded(G, S, j, i):
    """Whether quad (j, i) faces into the body (by its corners' skin points) [v1]."""
    n = ml.newell([S[j][i], S[j][i + 1], S[j + 1][i + 1], S[j + 1][i]], [0, 1, 2, 3])
    return n.dot(chart_ray(*((G[j, i] + G[j + 1, i + 1]) / 2))[1]) <= 0


def folds(G):
    S = skin_grid(G)
    return [(j, i) for j in range(G.shape[0] - 1) for i in range(G.shape[1] - 1) if folded(G, S, j, i)]


def equalize(G, rows):
    """Respace the interior points of every interior row (or column) at equal arc length on the skin,
    sliding them along the line's own path [v1]."""
    G = G.copy()
    nj, ni = G.shape[:2]
    for line in range(1, (nj if rows else ni) - 1):
        idx = [(line, i) for i in range(ni)] if rows else [(j, line) for j in range(nj)]
        chart = [G[a] for a in idx]
        dense = [a + (b - a) * t for a, b in zip(chart, chart[1:]) for t in np.linspace(0.0, 1.0, 8, endpoint=False)]
        dense.append(chart[-1])
        pts = [skin_hit(*c)[0] for c in dense]
        arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
        targets = np.linspace(0.0, arc[-1], len(idx))
        for k in range(1, len(idx) - 1):
            G[idx[k]] = (np.interp(targets[k], arc, [c[0] for c in dense]),
                         np.interp(targets[k], arc, [c[1] for c in dense]))
    return G


def even_out(G):
    """Rows, then columns, then rows again; a pass that would fold the grid is skipped [v1]."""
    for rows in (True, False, True):
        new = equalize(G, rows)
        if not folds(new):
            G = new
    return G


GB0 = ml.coons(B["hem_b"], np.concatenate([B["neck_b"], B["seam"][1:]]), B["cb"],
               np.concatenate([B["side"], B["arm_b"][1:]]))
GF0 = ml.coons(B["hem_f"], B["seam"][::-1], np.concatenate([B["side"], B["arm_f"][1:]]), B["front"])
GB, GF = even_out(GB0), even_out(GF0)
print(f"OUT chart grids: back {GB.shape[1] - 1}x{GB.shape[0] - 1}, front {GF.shape[1] - 1}x{GF.shape[0] - 1}; "
      f"folded quads Coons back {len(folds(GB0))} front {len(folds(GF0))}, evened back {folds(GB)} front {folds(GF)}")
print("OUT outline lengths cm", " ".join(f"{k} {v * 100:.1f}" for k, v in lengths.items()))


def opening_width(z):
    """Arc on the skin across the side opening at height z, between the back and front armhole curves."""
    def psi_at(curve):
        dense = spline(OUTLINE[curve])
        hs = [c[1] for c in dense]
        k = next(i for i in range(len(hs) - 1) if (hs[i] - z) * (hs[i + 1] - z) <= 0)
        t = (z - hs[k]) / (hs[k + 1] - hs[k])
        return dense[k][0] + (dense[k + 1][0] - dense[k][0]) * t
    a, b = psi_at("arm_b"), psi_at("arm_f")
    pts = [skin_hit(a + (b - a) * s, z)[0] for s in np.linspace(0, 1, 41)]
    return sum((q - p).length for p, q in zip(pts, pts[1:]))


print("OUT side opening across (mm) at z 1.30/1.336/1.372:",
      " / ".join(f"{opening_width(z) / MM:.0f}" for z in (1.30, 1.336, 1.372)), "(side view 25 / 45 / 66)")
print("OUT back armhole keys x:", " ".join(f"{skin_hit(*k)[0].x:.3f}@{skin_hit(*k)[0].z:.3f}"
                                         for k in OUTLINE["arm_b"][1:-1]))

# =============================================================================== topology
chart_pts = []
index = {}


def canon(patch, j, i):
    """The seams and the centre-back column are shared: the front patch's side-seam column is the back's
    armhole column, its top row the back's top row read backwards."""
    if patch == "F" and i == 0 and j <= K_AB:
        return "B", j, NB_U
    if patch == "F" and j == NV:
        return "B", NV, NB_U - i
    return patch, j, i


def vid(side, patch, j, i):
    patch, j, i = canon(patch, j, i)
    if patch == "B" and i == 0:
        side = 1
    key = (side, patch, j, i)
    if key not in index:
        psi, h = (GB if patch == "B" else GF)[j, i]
        index[key] = len(chart_pts)
        chart_pts.append((side * psi, h))
    return index[key]


def V(patch, j, i):
    return vid(1, patch, j, i)


left, left_tags = [], []
for patch, nu in (("B", NB_U), ("F", NF_U)):
    for j in range(NV):
        for i in range(nu):
            left.append((V(patch, j, i), V(patch, j, i + 1), V(patch, j + 1, i + 1), V(patch, j + 1, i)))
            left_tags.append(REGION["front"] if patch == "F" else
                             (REGION["band"] if j < BAND_ROWS else REGION["back"]))
n_left_verts = len(chart_pts)
MIR = {}
for key, k in list(index.items()):
    side, patch, j, i = key
    MIR[k] = vid(-1, patch, j, i)
for k, m in list(MIR.items()):
    MIR[m] = k


def mirrored(faces):
    return [tuple(reversed([MIR[i] for i in f])) for f in faces]


shell = left + mirrored(left)
nv = len(chart_pts)

# =============================================================================== relaxation
O = np.zeros((nv, 3))
U = np.zeros((nv, 3))
RAD = np.zeros(nv)
for k, (psi, h) in enumerate(chart_pts):
    hit, dist, o, d = skin_hit(psi, h)
    O[k], U[k], RAD[k] = o, d, dist + OFF

outer_chain = ([V("B", 0, i) for i in range(NB_U + 1)]                  # centre-back hem -> side seam
               + [V("F", 0, i) for i in range(1, NF_U + 1)]             # -> front corner
               + [V("F", j, NF_U) for j in range(1, NV + 1)]            # up the front edge -> neck point
               + [V("B", NV, i) for i in range(NB_U - NF_U - 1, -1, -1)])   # back neck -> centre-back neck
arm_chain = [V("B", j, NB_U) for j in range(K_AB, NV + 1)] + [V("F", j, 0) for j in range(NV - 1, K_AB, -1)]
CHAINS = [(outer_chain, False), (arm_chain, True)]
edges = set()
for f in shell:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)
nbrs = [[] for _ in range(nv)]
for a, b in E:
    nbrs[a].append(b)
    nbrs[b].append(a)
edge_verts = set()
for chain, _ in CHAINS:
    for v in chain:
        edge_verts |= {v, MIR[v]}
near_edge = set(edge_verts)
for v in edge_verts:
    near_edge |= set(nbrs[v])
tmin = np.array([EDGE_OFF if k in near_edge else OFF for k in range(nv)])

under_objs = [bpy.data.objects[n] for n in UNDER if bpy.data.objects.get(n)]
UVt, UFt = [], []
for ob in under_objs:
    ov, of = ml.world_mesh(ob, triangles=True)
    base = len(UVt)
    UVt += ov
    UFt += [tuple(base + i for i in f) for f in of]
utree = BVHTree.FromPolygons(UVt, UFt, all_triangles=True)


def outer_hit(o, d, maxd=0.45):
    """Distance along the ray to its last crossing of an under-layer garment [v1]."""
    last, start, went = None, Vector(o), 0.0
    for _ in range(16):
        hit = utree.ray_cast(start, d, maxd - went)
        if hit[0] is None:
            break
        went += hit[3]
        last = went
        start = hit[0] + d * 1e-5
        went += 1e-5
    return last


RADMIN = np.zeros(nv)
for k in range(nv):
    t = outer_hit(Vector(O[k]), Vector(U[k]))
    if t is not None:
        RADMIN[k] = t + UNDER_GAP


def radial_step(k, amount, nrm):
    """At most 3 mm a step: a ray nearly tangent to the skin jumps far for a small deficit (the shorts)."""
    return max(-0.003, min(0.003, amount / max(0.2, Vector(U[k]).dot(nrm))))


kd = KDTree(len(edge_verts))
for i, k in enumerate(edge_verts):
    kd.insert(Vector(O[k] + U[k] * RAD[k]), i)
kd.balance()
near_u = np.array([UNDER_NEAR_EDGE if kd.find(Vector(O[k] + U[k] * RAD[k]))[2] < EDGE_ZONE else UNDER_NEAR
                   for k in range(nv)])


def constrain(k):
    """Push vertex k out along its ray: off the skin by tmin, off the nearest under-layer point by near_u."""
    p = Vector(O[k] + U[k] * RAD[k])
    loc, nrm, _, _ = bvh.find_nearest(p)
    dd = (p - loc).dot(nrm)
    if dd < tmin[k]:
        RAD[k] += radial_step(k, tmin[k] - dd, nrm)
    hit = utree.find_nearest(p, near_u[k])
    if hit[0] is not None:
        RAD[k] += min(1 * MM, near_u[k] - hit[3] + 0.05 * MM)


RAD = np.maximum(RAD, RADMIN)
Pp = O + U * RAD[:, None]
for it in range(ITERS):
    avg = np.zeros_like(Pp)
    np.add.at(avg, E[:, 0], Pp[E[:, 1]])
    np.add.at(avg, E[:, 1], Pp[E[:, 0]])
    avg /= deg[:, None]
    RAD += LAM * np.einsum("ij,ij->i", avg - Pp, U)
    RAD = np.maximum(RAD, RADMIN)
    for k in range(nv):
        constrain(k)
    Pp = O + U * RAD[:, None]
for it in range(30):                 # settle the offsets the last umbrella step left short (the corset)
    for k in range(nv):
        constrain(k)
verts = [Vector(O[k] + U[k] * RAD[k]) for k in range(nv)]
print(f"OUT relaxed {ITERS} steps, {nv} vertices ({int((RADMIN > 0).sum())} over an under-layer) in "
      f"{time.time() - T0:.0f} s")

# Body and under-layer points still too close under the vest: push the faces over them out [v1].
probes = [(Vector(p), POKE_BODY) for p in BVN[(BVN[:, 2] > 1.23) & (BVN[:, 2] < 1.60) & (np.abs(BVN[:, 0]) < 0.2)]]
probes += [(p, UNDER_GAP) for p in UVt if 1.22 < p.z < 1.42]
probe_rays = []
for p, need in probes:
    o, d = chart_ray(*chart_of(p))
    probe_rays.append((o, d, (p - o).length, need))
poke_rounds = []
for _ in range(8):
    tree = BVHTree.FromPolygons(verts, shell, all_triangles=False)
    shift = {}
    for o, d, r_p, need in probe_rays:
        hit = tree.ray_cast(o, d, 0.6)
        if hit[0] is None or hit[3] < r_p - 0.015:
            continue
        if hit[3] < r_p + need:
            for k in shell[hit[2]]:
                shift[k] = max(shift.get(k, 0.0), r_p + need - hit[3] + 0.5 * MM)
    poke_rounds.append(len(shift))
    if not shift:
        break
    for k, amount in shift.items():
        RAD[k] += amount
        verts[k] = Vector(O[k] + U[k] * RAD[k])
shell_n = nv

# =============================================================================== open fronts
OPEN_SIM.update(json.loads(os.environ.get("DOR_VEST_OPEN", "{}")))
open_info = {}
if OPEN:
    scene = bpy.context.scene
    left_k = sorted({k for key, k in index.items() if key[0] == 1})
    free_k = {k for key, k in index.items() if key[0] == 1 and key[1] == "F" and verts[k].z < OPEN_SIM["z_pin"]}
    loc_of = {k: n for n, k in enumerate(left_k)}
    # The cut: the relaxed fronts have too little cloth below the bust to hang (each front meets the back only at
    # the 38 mm side seam, and its hem is 50 mm wide): dropped as they are, they only swung 14 mm out at the hem,
    # still following the corset in, whatever the bending stiffness (0.1-10). So the cloth starts from a hung
    # shape and takes it as its rest shape. Below each front column's most forward point the cloth comes
    # forward to the plumb line from it, leaned back by `lean`, by the fraction `hang` of the way, and out to
    # the side by `spread` at the hem (in proportion to the drop); columns near the side seam move less
    # (smoothstep over the first `w_cols` of the panel's width).
    col_of = {k: (key[2], key[3]) for key, k in index.items() if k in free_k}
    apex = {}
    for k, (j, i) in col_of.items():
        if i not in apex or verts[k].y > verts[apex[i]].y:
            apex[i] = k
    hung = {k: verts[k].copy() for k in left_k}
    z_hem = verts[V("F", 0, NF_U)].z
    for k, (j, i) in col_of.items():
        a, p = verts[apex[i]], verts[k]
        if p.z < a.z:
            plumb = a.y - (a.z - p.z) * math.tan(math.radians(OPEN_SIM["lean"]))
            w = fl.smoothstep(0.0, OPEN_SIM["w_cols"], i / NF_U)
            down = min(1.0, (a.z - p.z) / max(1e-6, a.z - z_hem))
            hung[k] = Vector((p.x + OPEN_SIM["spread"] * w * down, p.y + max(0.0, plumb - p.y) * w * OPEN_SIM["hang"],
                              p.z))
    # The cloth starts from the hung shape, which is also its rest shape. (Starting from the relaxed shell with
    # the hung shape as rest_shape_key gave the relaxed run's result exactly: Blender 4.5 ignored the key.)
    sim_me = bpy.data.meshes.new("DOR_VestOpenSim")
    sim_me.from_pydata([hung[k] for k in left_k], [], [tuple(loc_of[k] for k in f) for f in left])
    sim = bpy.data.objects.new(sim_me.name, sim_me)
    scene.collection.objects.link(sim)
    pin = sim.vertex_groups.new(name="DOR_Pin")
    for k in left_k:
        pin.add([loc_of[k]], 0.0 if k in free_k else 1.0, "REPLACE")
    cloth = sim.modifiers.new("DOR_Cloth", "CLOTH")
    st = cloth.settings
    st.vertex_group_mass = pin.name
    st.quality, st.mass, st.air_damping = OPEN_SIM["quality"], OPEN_SIM["mass"], OPEN_SIM["air_damping"]
    st.tension_stiffness = st.compression_stiffness = OPEN_SIM["tension"]
    st.shear_stiffness, st.bending_stiffness = OPEN_SIM["shear"], OPEN_SIM["bending"]
    # The collider is one envelope round the torso: along each horizontal chart ray, the outermost of the skin
    # and the layers under the vest. With the layers themselves as colliders the cloth went through the corset
    # (2026-11-19 first runs; their facings face inward, a likely cause).
    env_psi = np.radians(np.arange(*OPEN_SIM["env_psi"]))
    env_h = np.arange(*OPEN_SIM["env_h"])
    env_v = []
    for h in env_h:
        for psi in env_psi:
            o, d = chart_ray(psi, h)
            hit = bvh.ray_cast(o, d, 0.5)
            r = max(hit[3] if hit[0] is not None else 0.0, outer_hit(o, d) or 0.0) + OPEN_SIM["env_off"]
            env_v.append(o + d * r)
    n_psi = len(env_psi)
    env_f = [(j * n_psi + i, j * n_psi + i + 1, (j + 1) * n_psi + i + 1, (j + 1) * n_psi + i)
             for j in range(len(env_h) - 1) for i in range(n_psi - 1)]

    def facing_out(f):
        c = sum((env_v[k] for k in f), Vector()) / len(f)
        out_ = c - torso_axis(min(c.z, Z_SPH))
        out_.z = 0.0
        return ml.newell(env_v, f).dot(out_) > 0
    if sum(facing_out(f) for f in env_f) < len(env_f) / 2:
        env_f = [tuple(reversed(f)) for f in env_f]
    open_info["envelope_out"] = round(sum(facing_out(f) for f in env_f) / len(env_f), 3)
    coll = bpy.data.collections.new("DOR_VestOpenColliders")
    scene.collection.children.link(coll)
    cm = bpy.data.meshes.new("DOR_VestOpenEnvelope")
    cm.from_pydata(env_v, [], env_f)
    co_ = bpy.data.objects.new(cm.name, cm)
    coll.objects.link(co_)
    co_.modifiers.new("Collision", "COLLISION")
    co_.collision.thickness_outer = 0.0005
    co_.collision.thickness_inner = 0.02
    cs = cloth.collision_settings
    cs.use_collision, cs.collection, cs.distance_min = True, coll, OPEN_SIM["distance"]
    cs.collision_quality, cs.use_self_collision = 4, False
    cloth.point_cache.frame_start, cloth.point_cache.frame_end = 1, OPEN_SIM["frames"]
    frames = scene.frame_start, scene.frame_end, scene.frame_current
    try:
        scene.frame_start, scene.frame_end = 1, OPEN_SIM["frames"]
        for fr in range(1, OPEN_SIM["frames"] + 1):
            scene.frame_set(fr)
        ev = sim.evaluated_get(bpy.context.evaluated_depsgraph_get())
        settled = [Vector(v.co) for v in ev.data.vertices]
    finally:
        scene.frame_start, scene.frame_end = frames[:2]
        scene.frame_set(frames[2])
        bpy.data.objects.remove(sim, do_unlink=True)
        bpy.data.meshes.remove(sim_me)
        for ob in list(coll.objects):
            me_ = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.meshes.remove(me_)
        bpy.data.collections.remove(coll)
    before = {k: verts[k].copy() for k in free_k}
    pushed = 0
    for k in free_k:
        p = settled[loc_of[k]]
        for _ in range(4):                   # the shell's own clearances: off the skin, off the layers under it
            loc, nrm, _, _ = bvh.find_nearest(p)
            s = (p - loc).dot(nrm)
            q, _, _, t = utree.find_nearest(p)     # the corset's facings face in: go by the direction to p
            if s >= tmin[k] and t >= near_u[k]:
                break
            p = p + nrm * max(0.0, tmin[k] - s)
            if t < near_u[k]:
                p = q + (p - q).normalized() * near_u[k]
            pushed += 1
        verts[k] = p
        m = verts[MIR[k]]
        m.x, m.y, m.z = -p.x, p.y, p.z
    def ratios(ref):
        r = np.array([(verts[a] - verts[b]).length / (ref[a] - ref[b]).length for a, b in E
                      if (a in free_k or b in free_k) and (ref[a] - ref[b]).length > 1e-9])
        return round(float(r.min()), 3), round(float(r.max()), 3)
    relaxed = {k: before.get(k, verts[k]) for k in range(nv)}
    edge_rows = [(before[k], verts[k]) for k in (V("F", j, NF_U) for j in range(NV + 1)) if k in free_k]
    open_info.update(free=len(free_k), pushed=pushed,
                     moved_mm=round(max((verts[k] - before[k]).length for k in free_k) / MM, 1),
                     cut_vs_relaxed=ratios(relaxed), settled_vs_rest=ratios({**relaxed, **hung}),
                     front_edge_mm=[(round(b.z / MM), round(b.x / MM), round(b.y / MM), "->", round(a.z / MM),
                                     round(a.x / MM), round(a.y / MM)) for b, a in edge_rows[::4] + edge_rows[-1:]])
    _fn = [ml.newell(verts, f).normalized() for f in shell]
    _vn = [Vector() for _ in range(nv)]
    for f, n in zip(shell, _fn):
        for k in f:
            _vn[k] += n
    open_folded = [i for i, f in enumerate(shell) if _fn[i].dot(sum((_vn[k] for k in f), Vector()).normalized()) < 0.3]
    assert not open_folded, f"{len(open_folded)} vest faces fold over after the open fronts' drop"

# =============================================================================== folds
# The user (2026-11-19): "fabric creases around joints". The vest barely compresses in foldlib's pose set: only
# round the armholes (x 0.11-0.15, z 1.38-1.54) as the arms move, most at the back, where the folds fan from
# the armhole toward the shoulder blades. Fold curves along the body field's ridges on the left half, mirrored,
# at thresholds for the vest's own range. The fronts get no drape folds: in the photo they hang flat, and the
# field has nothing there. Valleys keep the vest's clearances; the folds fade out at the bound edges, which
# carry a bead and a facing.
field = fl.body_field(body, rig)
left_k = sorted({k for key, k in index.items() if key[0] == 1})
edge_kd = KDTree(len(edge_verts))
for i, k in enumerate(edge_verts):
    edge_kd.insert(verts[k], i)
edge_kd.balance()
edge_dist = lambda p: edge_kd.find(p)[2]
arm_curves = fl.trace(BVHTree.FromPolygons(verts, left), lambda p, n: field.sample(p, n, side=1),
                      [verts[k] for k in left_k if verts[k].x > 2 * MM], VFOLD["spacing"], VFOLD["seed"],
                      VFOLD["stop"], allowed=lambda p: p.x >= 0 and edge_dist(p) >= VFOLD["edge"],
                      min_len=VFOLD["min_len"], max_len=VFOLD["max_len"])
fold_h = np.zeros(nv)
if arm_curves:
    hh, _, _ = fl.relief([verts[k] for k in left_k], arm_curves + fl.mirror_curves(arm_curves), VFOLD["spacing"],
                         VFOLD["depth"], lambda c: fl.smoothstep(VFOLD["stop"], VFOLD["full"], c), bias=VFOLD["bias"])
    fold_h[left_k] = hh
fold_n = [Vector() for _ in range(nv)]
for f in shell:
    fn = ml.newell(verts, f)
    for k in f:
        fold_n[k] += fn
clamped = 0
for k in left_k:
    p = verts[k]
    h = fold_h[k] * fl.smoothstep(0.0, VFOLD["edge"], edge_dist(p))
    if h < 0:
        loc, nrm, _, _ = bvh.find_nearest(p)
        room = min((p - loc).dot(nrm) - VFOLD["skin_room"], utree.find_nearest(p)[3] - VFOLD["under_room"])
        if -h > max(0.0, room):
            h = -max(0.0, room)
            clamped += 1
    fold_h[k] = h
left_set = set(left_k)
for k in range(nv):
    if k not in left_set:
        fold_h[k] = fold_h[MIR[k]]
for k in range(nv):
    p = verts[k] + fold_n[k].normalized() * fold_h[k]
    if abs(verts[k].x) < 1e-9:
        p.x = 0.0
    verts[k] = p
fn_ = [ml.newell(verts, f).normalized() for f in shell]
vn_ = [Vector() for _ in range(nv)]
for f, n in zip(shell, fn_):
    for k in f:
        vn_[k] += n
fold_folded = [i for i, f in enumerate(shell) if fn_[i].dot(sum((vn_[k] for k in f), Vector()).normalized()) < 0.3]
assert not fold_folded, f"{len(fold_folded)} vest faces fold over after the fold relief"
curve_len = lambda cs: [round(sum((b[0] - a[0]).length for a, b in zip(cv, cv[1:])) * 1000) for cv in cs]
vfold_info = dict(curves=curve_len(arm_curves), clamped=clamped,
                  h_mm=(round(float(fold_h.min()) * 1000, 2), round(float(fold_h.max()) * 1000, 2)))

# =============================================================================== bound edges
vnorm = [Vector() for _ in verts]
for f in shell:
    fn = ml.newell(verts, f)
    for k in f:
        vnorm[k] += fn
vnorm = [n.normalized() for n in vnorm]
shell_tree = BVHTree.FromPolygons(verts, shell, all_triangles=False)
directed = set()
for f in shell:
    for a, b in zip(f, f[1:] + f[:1]):
        directed.add((a, b))


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


def edge_inward(a, b, n):
    """Into the cloth from the boundary edge a-b: the faces wind anticlockwise seen from outside, so the
    cloth lies to the left of each edge in its face's direction."""
    if (a, b) in directed:
        return n.cross(verts[b] - verts[a]).normalized()
    assert (b, a) in directed, f"{a}-{b} is not a shell edge"
    return n.cross(verts[a] - verts[b]).normalized()


def rings_for(chain, closed):
    """Bead and facing ring vertices for each vertex of an edge chain (corset's piped edge). The inward
    direction bisects the inward sides of the two boundary edges at the vertex, which holds at the bottom
    of the side opening too, where the cloth wraps more than half way round the vertex: a mean of the face
    centres there landed in the opening (taller rows above it) and turned the bead into the cloth."""
    out = []
    n_ch = len(chain)
    for k, e in enumerate(chain):
        if closed:
            prev, nxt = chain[k - 1], chain[(k + 1) % n_ch]
        else:
            prev = chain[k - 1] if k > 0 else MIR[chain[1]]
            nxt = chain[k + 1] if k < n_ch - 1 else MIR[chain[-2]]
        p, n = verts[e], vnorm[e]
        inward = edge_inward(prev, e, n) + edge_inward(e, nxt, n)
        inward = (inward - n * inward.dot(n)).normalized()
        beyond = -inward
        c0 = p + beyond * (0.55 * MM) - n * (0.35 * MM)
        pts = [c0 + (n * math.sin(math.radians(a)) + beyond * math.cos(math.radians(a))) * BEAD_R for a in BEAD_ANGLES]
        loc, nrm, _, _ = shell_tree.find_nearest(p + inward * TURN_DEPTH)
        if nrm.dot(n) < 0:
            nrm = -nrm
        pts.append(loc - nrm * TURN_THICK)
        if abs(p.x) < 1e-9:
            for q in pts:
                q.x = 0.0
        out.append(pts)
    return out


RING = {}
for chain, closed in CHAINS:
    for side in (1, -1):
        ch = chain if side > 0 else [MIR[v] for v in chain]
        for e, pts in zip(ch, rings_for(ch, closed)):
            if e in RING:
                continue
            RING[e] = [add(q) for q in pts]
for chain, _ in CHAINS:
    for e in chain:
        for a, b in zip(RING[e], RING[MIR[e]]):
            MIR[a], MIR[b] = b, a

for chain, closed in CHAINS:
    pairs = list(zip(chain, chain[1:])) + ([(chain[-1], chain[0])] if closed else [])
    for a, b in pairs:
        ra, rb = [a] + RING[a], [b] + RING[b]
        fwd = (a, b) in directed
        for k in range(len(ra) - 1):
            left.append((rb[k], ra[k], ra[k + 1], rb[k + 1]) if fwd else (ra[k], rb[k], rb[k + 1], ra[k + 1]))
            left_tags.append(REGION["binding"] if k < len(BEAD_ANGLES) else REGION["facing"])
assert ml.newell(verts, left[NV // 2 * NB_U + NB_U // 2]).y < 0, "vest winding is inverted"

# =============================================================================== back tab
vest_any, _ = ml.tree_any(verts, left + mirrored(left))


def tab_sections():
    out = []
    n_st = round(TAB_HALF / TAB_STEP)
    for s in range(n_st + 1):
        x = TAB_HALF * s / n_st
        sec = []
        for z in (TAB_Z[0], (TAB_Z[0] + TAB_Z[1]) / 2, TAB_Z[1]):
            loc, nrm = ml.from_outside(vest_any, Vector((x, torso_axis(z).y, z)), Vector((0, -1, 0)))
            if s == 0:                       # the centre section stays on x = 0, where the right half meets it
                loc.x, nrm.x = 0.0, 0.0
                nrm.normalize()
            sec.append((loc, nrm))
        out.append(sec)
    return out


tab_secs = tab_sections()
tV, tF, tab_lift, _ = ml.lay_strap(tab_secs, [vest_any], TAB_THICK)
n_st = len(tab_secs)
n_top, n_wall = (n_st - 1) * 2, n_st - 1
cap0 = set(range(n_top + 2 * n_wall, n_top + 2 * n_wall + 2))   # the end cap at x = 0 meets the right half
tF = [f for k, f in enumerate(tF) if k not in cap0]
t_used = sorted({i for f in tF for i in f})          # strap_n gives each cap its own vertices: drop them too
t_map = {old: new for new, old in enumerate(t_used)}
tab = ml.Part()
tab.add([tV[i] for i in t_used], [tuple(t_map[i] for i in f) for f in tF])
for v in tab.verts:
    if abs(v.x) < 1e-7:
        v.x = 0.0
tab_pair = ml.pair(tab)

vest = ml.Part()
vest.add(verts, left + mirrored(left), left_tags * 2)
n_vest_left = len(left)
vest_t0 = len(vest.faces)
vest.extend(tab_pair)
vest.tags[vest_t0:] = [REGION["tab"]] * len(tab_pair.faces)
n_tab_left = len(tab.faces)

# =============================================================================== studs
vest_any, _ = ml.tree_any(vest.verts, vest.faces)
shell_only = BVHTree.FromPolygons(verts[:shell_n], shell, all_triangles=False)
front_edge = [verts[V("F", j, NF_U)] for j in range(NV + 1)]


def edge_point(side, z):
    pts = front_edge if side > 0 else [Vector((-p.x, p.y, p.z)) for p in front_edge]
    for a, b in zip(pts, pts[1:]):
        if (a.z - z) * (b.z - z) <= 0:
            return a.lerp(b, (z - a.z) / (b.z - a.z))
    raise RuntimeError(f"no front edge at z {z}")


def shell_at(side, psi, z):
    loc, nrm = ml.from_outside(shell_only, torso_axis(z), ml.pdir(side * psi))
    return loc, nrm


def stud_spot(side, z, dist):
    """The shell point `dist` along the shell from the front edge at height z, toward the side."""
    e = edge_point(side, z)
    a = torso_axis(z)
    psi = abs(math.atan2(e.x, -(e.y - a.y)))
    prev, went = e, 0.0
    while True:
        psi -= math.radians(0.2)
        p, n = shell_at(side, psi, z)
        if p is None:
            continue
        step = (p - prev).length
        if went + step >= dist:
            q = prev.lerp(p, (dist - went) / step)
            return q, n
        went += step
        prev = p


studs = ml.Part()
stud_at = {}
n_stud_left = 0
for side in (1, -1):
    for row, (y, pair) in enumerate(zip(STUD_PX, STUD_PAIR)):
        for col, dist in (("in", STUD_IN), ("out", STUD_OUT)) if pair else (("in", STUD_IN),):
            c, n = stud_spot(side, stud_z(y), dist)
            sv, sf, hb, axis = ml.dome([vest_any], c, n, STUD["r"], STUD["sides"], STUD["profile"], lift=LIFT,
                                       handed=side)
            studs.add(sv, sf, [1] * len(sf))
            stud_at[(row, col, "L" if side > 0 else "R")] = (c, hb)
    if side > 0:
        n_stud_left = len(studs.faces)

# =============================================================================== shoulder bows
vest_tree_plain = BVHTree.FromPolygons(vest.verts, ml.any_tris(vest.faces)[0], all_triangles=True)


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


J = joint("Shoulder_L")
ELBOW = joint("Elbow_L")
ARM = (ELBOW - J).normalized()
CORE_C = J + ARM * 0.09
core_pts = [(1 - t) ** 2 * CORE_A + 2 * (1 - t) * t * J + t * t * CORE_C for t in (k / 200 for k in range(201))]
core_pts += [CORE_C.lerp(ELBOW, k / 100) for k in range(1, 101)]
core_at, core_len = ml.polyline(core_pts)


def frame(s):
    p, c = core_at(s)
    out0 = Vector((-c.z, 0.0, c.x))
    out0 = (out0 - c * out0.dot(c)).normalized()
    return p, out0, out0.cross(c).normalized()


def bow_ray(side, s, phi):
    p, out0, fr = frame(s)
    d = out0 * math.cos(phi) + fr * math.sin(phi)
    if side < 0:
        p, d = Vector((-p.x, p.y, p.z)), Vector((-d.x, d.y, d.z))
    return p, d


def outer_surface(o, d, far=0.16):
    """Distance from o along d to the outermost of the vest and the skin."""
    best = None
    for t in (vest_tree_plain, bvh):
        hit = t.ray_cast(o + d * far, -d, far)
        if hit[0] is not None and (best is None or hit[3] < best):
            best = hit[3]
    return None if best is None else far - best


# u along the shoulder: surface arc length at phi 0 from the knot, + toward the neck.
s_fine = np.linspace(0.0, core_len, 1501)
top = []
for s in s_fine:
    o, d = bow_ray(1, s, 0.0)
    top.append(o + d * outer_surface(o, d))
arc_top = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(top, top[1:])])])
s_knot = float(np.interp(BOW_X, [p.x for p in top], s_fine))
arc_knot = float(np.interp(s_knot, s_fine, arc_top))
U_GRID = np.arange(40, -241, -1) * MM            # u from +40 mm (neck side) to -240 mm (down the arm)
PHI_GRID = np.radians(np.arange(-100, 101, 2))
S_OF_U = np.interp(arc_knot - U_GRID, arc_top, s_fine)
H = {}
for side in (1, -1):
    h = np.zeros((len(U_GRID), len(PHI_GRID)))
    for iu, s in enumerate(S_OF_U):
        for ip, phi in enumerate(PHI_GRID):
            o, d = bow_ray(side, s, phi)
            r = outer_surface(o, d)
            h[iu, ip] = r if r is not None else 0.0
    # Taut along the shoulder only: the height falls at most SLOPE per mm of u, so a ribbon leaving the strap
    # slopes down onto the arm instead of stepping off the vest's edge. Not round the shoulder: rays far round
    # (|phi| ~ 100) meet the chest 0.1 m out, and a pass round carried that over the strap (2026-11-18 first
    # run: the bows 14 mm off the vest).
    for i in range(1, len(U_GRID)):
        h[i] = np.maximum(h[i], h[i - 1] - SLOPE * MM)
    for i in range(len(U_GRID) - 2, -1, -1):
        h[i] = np.maximum(h[i], h[i + 1] - SLOPE * MM)
    H[side] = h


def h_at(side, u, phi):
    fu = (U_GRID[0] - u) / MM
    fp = (phi - PHI_GRID[0]) / (PHI_GRID[1] - PHI_GRID[0])
    assert 0 <= fu <= len(U_GRID) - 1 and 0 <= fp <= len(PHI_GRID) - 1, f"bow off its chart: u {u}, phi {phi}"
    i, j = min(int(fu), len(U_GRID) - 2), min(int(fp), len(PHI_GRID) - 2)
    a, b = fu - i, fp - j
    h = H[side]
    return ((1 - a) * (1 - b) * h[i, j] + a * (1 - b) * h[i + 1, j] + (1 - a) * b * h[i, j + 1]
            + a * b * h[i + 1, j + 1])


def local(side, t, u, n):
    """Bow-local (t round the shoulder, + front; u along it, + toward the neck; n off the surface) to world."""
    s = float(np.interp(arc_knot - u, arc_top, s_fine))
    phi = t / h_at(side, u, 0.0)
    o, d = bow_ray(side, s, phi)
    return o + d * (h_at(side, u, phi) + n)


def build_bow(side, bverts, bfaces, btags, spans):
    """One shoulder's knot, loops and tails, in a fixed order (create_dorothy_stocking_bows.py)."""
    def addb(p):
        bverts.append(p)
        return len(bverts) - 1

    k = KNOT
    slit = k["sides"] * 3 // 4                   # the knot's bottom (toward the arm): the tails' slit
    rings = []
    for t, swell in ((-k["half_t"], 1.0), (-k["half_t"] / 2, (1 + k["swell"]) / 2), (0.0, k["swell"]),
                     (k["half_t"] / 2, (1 + k["swell"]) / 2), (k["half_t"], 1.0)):
        ring = []
        for i in range(k["sides"]):
            if i == slit:
                ring.append(None)
                continue
            a = math.tau * i / k["sides"]
            c, s = math.cos(a), math.sin(a)
            sn = math.copysign(abs(c) ** (2 / k["power"]), c) * k["a_n"] * swell
            su = math.copysign(abs(s) ** (2 / k["power"]), s) * k["a_u"] * swell
            ring.append(addb(local(side, t, su, k["n"] + sn)))
        rings.append(ring)
    f0 = len(bfaces)
    for a, b in zip(rings, rings[1:]):
        for i in range(k["sides"]):
            j = (i + 1) % k["sides"]
            if slit in (i, j):
                continue
            bfaces.append((a[i], a[j], b[j], b[i]))
            btags.append(BOW_REGION["knot"])
    spans.append(("knot", f0, len(bfaces)))

    lp = LOOP
    for sigma in (1, -1):
        def outline(s):
            e = (1 - math.cos(s)) / 2
            half = lp["h_in"] / 2 + (lp["h_out"] - lp["h_in"]) / 2 * abs(math.sin(s / 2))
            return sigma * (lp["a0"] + lp["length"] * e), half * math.sin(s) - lp["droop"] * e * e, e
        cols = []
        for i in range(lp["segments"]):
            s = math.tau * i / lp["segments"]
            t, u, e = outline(s)
            (ta, ua, _), (tb, ub, _) = outline(s - 1e-4), outline(s + 1e-4)
            ln = math.hypot(tb - ta, ub - ua)
            mt, mu = -sigma * (ub - ua) / ln, sigma * (tb - ta) / ln
            g = ml.smoothstep(lp["e_knot"], lp["e_open"], e)
            ww = lp["w_knot"] + (lp["width"] - lp["w_knot"]) * g
            th = lp["flare"] * g
            n_in = lp["n_knot"] + (lp["n_in"] - lp["n_knot"]) * g
            col = []
            for r in range(lp["rows"]):
                f = r / (lp["rows"] - 1)
                cup = lp["cup"] * math.sin(math.pi * f) * g
                m_off = f * ww * math.sin(th) - cup * math.cos(th)
                n = n_in + f * ww * math.cos(th) + cup * math.sin(th)
                tb_, nb_ = loop_bend(sigma, t + mt * m_off, n)
                col.append(addb(local(side, tb_, u + mu * m_off, max(N_MIN, nb_))))
            cols.append(col)
        f0 = len(bfaces)
        for i in range(lp["segments"]):
            a, b = cols[i], cols[(i + 1) % lp["segments"]]
            for r in range(lp["rows"] - 1):
                bfaces.append((a[r], b[r], b[r + 1], a[r + 1]))
                btags.append(BOW_REGION["loop"])
        spans.append((f"loop{sigma:+d}", f0, len(bfaces)))

    tl = TAIL
    for sigma in (1, -1):
        alpha = tl["spread"][sigma]
        d = (sigma * math.sin(alpha), -math.cos(alpha))
        q = (math.cos(alpha), sigma * math.sin(alpha))
        s0, s1 = tl["settle"]
        stretch = (tl["length"][sigma] / MM - 30) / (tl["rows"][-1] - 30)
        s_end = (30 + (tl["rows"][-1] - 30) * stretch) * MM            # the last row
        ramp = tl["notch_ramp"] * tl["notch"]

        def tu(along, f, w):
            return sigma * tl["t0"] + d[0] * along + q[0] * f * w, tl["u0"] + d[1] * along + q[1] * f * w

        def width(s):
            return tl["w0"] + (tl["w1"] - tl["w0"]) * ml.smoothstep(0, 1, s / tl["flare"])

        sd = tl["drape"] if HANG else None

        def lift(s):                                # off the surface: out of the knot, settled on it, rising
            if s <= s0:
                return k["n"]
            if s < s1:
                return N_REST + (k["n"] - N_REST) * (1 - ml.smoothstep(0, 1, (s - s0) / (s1 - s0)))
            n = N_REST + tl["ripple"] * math.sin(math.pi * (s - s1) / (40 * MM)) ** 2
            if HANG:
                n += tl["rise"][1] * ml.smoothstep(0, 1, (s - sd + tl["rise"][0]) / tl["rise"][0])
            return n
        if HANG:
            # The frame where the tail leaves the arm, from the part lying over the shoulder, so the two join
            # smoothly; it carries on along that line, leaned off the arm.
            w_x = width(sd)
            p0 = local(side, *tu(sd, 0.0, w_x), lift(sd))
            d0 = p0 - local(side, *tu(sd - 1 * MM, 0.0, w_x), lift(sd - 1 * MM))
            w0 = local(side, *tu(sd, 0.5, w_x), lift(sd)) - local(side, *tu(sd, -0.5, w_x), lift(sd))
            out = local(side, *tu(sd, 0.0, w_x), lift(sd) + 1 * MM) - p0
            at = ml.hang_ribbon(p0, d0, w0, out, d0, tl["length"][sigma] - sd, tl["kick"], tl["bend"],
                                lean=tl["lean"], twist=side * tl["twist"][sigma], sway=tl["sway"])
        rows = []
        for i, s_mm in enumerate(tl["rows"]):
            s = (s_mm if s_mm <= 30 else 30 + (s_mm - 30) * stretch) * MM
            w = width(s)
            n = lift(s)
            row = []
            for c in range(tl["across"]):
                f = c / (tl["across"] - 1) - 0.5
                along = s - tl["notch"] * (1 - 2 * abs(f)) * min(1.0, max(0.0, (s - s_end + ramp) / ramp))
                if HANG and along > sd:
                    p, wd = at(along - sd)
                    row.append(addb(p + wd * (f * w)))
                else:
                    row.append(addb(local(side, *tu(along, f, w), n)))
                FREE[row[-1]] = 1.0 if along > PIN else 0.0
            rows.append(row)
        f0 = len(bfaces)
        for a, b in zip(rows, rows[1:]):
            for r in range(tl["across"] - 1):
                bfaces.append((a[r], a[r + 1], b[r + 1], b[r]))
                btags.append(BOW_REGION["tail"])
        spans.append((f"tail{sigma:+d}", f0, len(bfaces)))


bverts, bfaces, btags, spans = [], [], [], []
FREE = {}                                         # vertex -> cloth paint (tails only; everything else pinned)
build_bow(1, bverts, bfaces, btags, spans)
n_bow_left = len(bfaces)
build_bow(-1, bverts, bfaces, btags, spans)
assert len(bfaces) == 2 * n_bow_left
used = sorted({i for f in bfaces for i in f})
remap = {old: new for new, old in enumerate(used)}
bverts = [bverts[i] for i in used]
bfaces = [tuple(remap[i] for i in f) for f in bfaces]
FREE = {remap[i]: v for i, v in FREE.items()}


def core_near(p):
    return min((q for q in core_pts), key=lambda q: (q - p).length)


for name, f0, f1 in spans[:len(spans) // 2]:       # orient the left bow's parts away from the core
    pf = range(f0, f1)
    if name.startswith("tail"):
        probe = pf[len(pf) // 2]
    else:
        probe = max(pf, key=lambda f: sum(((bverts[i] - core_near(bverts[i])).length for i in bfaces[f])))
    fc = sum((bverts[i] for i in bfaces[probe]), Vector()) / len(bfaces[probe])
    flip = ml.newell(bverts, bfaces[probe]).dot(fc - core_near(fc)) < 0
    for f in pf:                                  # mirroring reverses orientation: exactly one side is flipped
        g = f if flip else f + n_bow_left
        bfaces[g] = tuple(reversed(bfaces[g]))
bows = ml.Part()
bows.add(bverts, bfaces, btags)


# =============================================================================== objects and checks
def check_mirror(part, n_left, name, first=0):
    bad = []
    for f in range(first, first + n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    assert not bad, f"{name}: {len(bad)} right faces don't mirror the left (faces {bad[:12]})"


check_mirror(vest, n_vest_left, "vest")
check_mirror(vest, n_tab_left, "tab", first=vest_t0)
check_mirror(studs, n_stud_left, "studs")
check_mirror(bows, n_bow_left, "bows")
tris = {}
for name, part, sharp in (("DOR_Vest", vest, None), ("DOR_Studs", studs, 60), ("DOR_VestBows", bows, None)):
    obj, tris[name] = ml.make_object(name, part, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region",
                                     sharp_angle=sharp)
    obj["dor_v2"] = True
    if name == "DOR_VestBows" and HANG:
        free_attr = obj.data.attributes.new("DOR_ClothFree", "FLOAT", "POINT")
        free_attr.data.foreach_set("value", [FREE.get(i, 0.0) for i in range(len(obj.data.vertices))])

NEW = ["DOR_Vest", "DOR_Studs", "DOR_VestBows"]
OTHERS = ["DOR_Corset", "DOR_CorsetLace", "DOR_Shorts", "DOR_ShortsLace", "DOR_Belt", "DOR_BeltLoops",
          "DOR_Buckle", "DOR_Buttons", "DOR_Stockings", "DOR_StockingBows", "DOR_Garters", "DOR_GarterHardware"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in NEW + OTHERS if bpy.data.objects.get(n)}
own, pairs = ml.crossings({n: meshes[n] for n in NEW})
_, more = ml.crossings(meshes, against=[n for n in OTHERS if n in meshes])
pairs.update({k: v for k, v in more.items() if k[0] in NEW})

shell_offs = ml.skin_offsets(verts[:shell_n], bvh)
gap = RAD - (RADMIN - UNDER_GAP)
over = RADMIN > 0
vV, vF = meshes["DOR_Vest"]
v_tree = BVHTree.FromPolygons(vV, vF, all_triangles=True)
under_near = {}
for n in ("DOR_Corset", "DOR_CorsetLace", "DOR_Shorts"):
    uv_, uf_ = meshes[n]
    d, p = ml.clearance(vV, BVHTree.FromPolygons(uv_, uf_, all_triangles=True))
    under_near[n] = (d, p)
bV, _ = meshes["DOR_VestBows"]
bow_vest, bow_vest_at = ml.clearance(bV, v_tree)
bow_skin = ml.skin_offsets(bV, bvh)
total_other = sum(len(meshes[n][1]) for n in OTHERS if n in meshes)
print("OUT v1 archived:", archived or "none (already)")
print(f"OUT tris vest {tris['DOR_Vest']} (tab {2 * sum(len(f) - 2 for f in tab.faces)}), studs {tris['DOR_Studs']} "
      f"({len(stud_at)} x {tris['DOR_Studs'] // max(1, len(stud_at))}), bows {tris['DOR_VestBows']}; all v2 pieces "
      f"{sum(tris.values()) + total_other} of 68,968 (stage 3d had {68968 - 39212} left)")
print(f"OUT verts vest {len(vest.verts)} studs {len(studs.verts)} bows {len(bows.verts)}")
print(f"OUT shell skin offset mm min {shell_offs.min():.2f} p5 {np.percentile(shell_offs, 5):.1f} median "
      f"{np.median(shell_offs):.1f} p95 {np.percentile(shell_offs, 95):.1f} max {shell_offs.max():.1f}; "
      f"pokes per round {poke_rounds}")
print(f"OUT shell along-ray clearance over the under-layers mm: min {gap[over].min() / MM:.2f} median "
      f"{np.median(gap[over]) / MM:.1f}")
print("OUT nearest vest vertex to " + ", ".join(f"{n} {d:.2f} mm at {tuple(round(c, 3) for c in p)}"
                                                for n, (d, p) in under_near.items()))
print(f"OUT tab lift {tab_lift:.2f} mm; studs base over the vest mm "
      f"{min(h for _, h in stud_at.values()) / MM:.2f}..{max(h for _, h in stud_at.values()) / MM:.2f}")
print("OUT studs L (z: x)", " ".join(f"{c.z:.3f}:{c.x:.3f}" for (r, col, s), (c, _) in stud_at.items() if s == "L"))
print(f"OUT bows: to the vest {bow_vest:.2f} mm at {tuple(round(c, 3) for c in bow_vest_at)}; skin offset min "
      f"{bow_skin.min():.2f} mm; knot at s {s_knot:.3f} of {core_len:.3f}")
lb = {name: [bows.verts[i] for f in range(f0, f1) for i in bows.faces[f]] for name, f0, f1 in spans[:len(spans) // 2]}
for name in ("tail+1", "tail-1"):
    end = max(lb[name], key=lambda v: v.x)
    print(f"OUT {name}: end at {tuple(round(c, 3) for c in end)}")
if HANG:
    off = ml.skin_offsets([bows.verts[i] for i in FREE], bvh)
    to_vest = [v_tree.find_nearest(bows.verts[i])[3] / MM for i in FREE]
    free_v = [k for k, (i, v) in enumerate(FREE.items()) if v > 0.5]
    print(f"OUT tails hang: {len(free_v)} free vertices (cloth paint 1), {len(FREE) - len(free_v)} pinned; free "
          f"part off the skin mm min {min(off[k] for k in free_v):.1f} median {np.median([off[k] for k in free_v]):.1f} "
          f"max {max(off[k] for k in free_v):.1f}; off the vest min {min(to_vest[k] for k in free_v):.1f}")
bowpts = lb["knot"] + lb["loop+1"] + lb["loop-1"]
print("OUT bow L extent mm: x %.0f y %.0f z %.0f" % tuple((max(getattr(v, a) for v in bowpts) -
                                                          min(getattr(v, a) for v in bowpts)) / MM for a in "xyz"))
print(f"OUT open fronts ({OPEN_SIM}): {open_info}")
print(f"OUT folds: {vfold_info}")
print(f"OUT self crossings {own}; pairs {pairs or 'none'}")
if "--where" in ARGS:                 # where the self crossings are: region tags, polygons and positions
    for name in NEW:
        me = bpy.data.objects[name].data
        me.calc_loop_triangles()
        tag = me.attributes.get("DOR_Region")
        Vw, Tw = meshes[name]
        tr = BVHTree.FromPolygons(Vw, Tw, all_triangles=True)
        sets = ml.keyed(Vw, Tw)
        hits = [(p, q) for p, q in tr.overlap(tr) if p < q and not (sets[p] & sets[q])]
        for p, q in hits[:24]:
            pp, pq = me.loop_triangles[p].polygon_index, me.loop_triangles[q].polygon_index
            cp = sum((Vw[i] for i in Tw[p]), Vector()) / 3
            print(f"OUT where {name}: poly {pp} (region {tag.data[pp].value if tag else 0}) x poly {pq} "
                  f"(region {tag.data[pq].value if tag else 0}) at {tuple(round(c, 4) for c in cp)}")

if LANDMARKS:
    lm = {f"stud_{r}{col}_{s}": c for (r, col, s), (c, _) in stud_at.items()}
    lm["vest_corner_L"] = verts[V("F", 0, NF_U)]
    lm["vest_corner_R"] = verts[MIR[V("F", 0, NF_U)]]
    Path(LANDMARKS).write_text(json.dumps({k: [round(c, 5) for c in v] for k, v in lm.items()}, indent=1),
                               encoding="utf-8")
    print("OUT landmarks", LANDMARKS, len(lm))
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
