"""Crosswind Outfit, stage 3: the suit top's skin-tight leotard shell and turned edges (HUM_F).

A fork of tools/create_harlequin_motley.py (the Harlequin Motley, passed in game; itself a fork of the Aerobics
leotard): the same two charts, fit bodies (nipple dome, crotch and belly envelopes), membrane relaxation, turned
edges, and the Motley's high-cut legs, crotch and crease keys unchanged. Its openings are not drawn on the skin
(v3, 2026-12-17; AGENTS.md, "What would a real tailor do?"): the garment is made whole first (shape_tube: the torso
without its arms, the arm gaps closed as a sleeve cap closes them) and each opening is a shape cut through it, placed by
its own numbers, its edge held where the shape cuts:
- the neck: an oval cylinder leaning back (NECK_*), the collar's seam (suit_collar is its own piece)
- each armhole: one leaning plane (ARM_*)
- each waist window: a rounded rectangle round the side seam, two level planes and two leaning ones (WIN_*), z
  1.158-1.305 (station suit_cutout)
- front and back joined over the shoulders, under the arms and below the windows over the hips and crotch
Leg line key types: X front view, Y back view (HUM_F half-widths), P (psi deg, z) below Z_SPH, S side depth
fraction, G and C the gusset (Harlequin's).

Object (CW_SuitTop collection): CW_SuitTop, material CW_SuitTop, face attribute CW_Region: shell 1, binding band 2,
rim 3, facing 4.

  blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_leotard.py -- [--save]
"""
import json
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d, delaunay_2d_cdt
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import toplib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001
T0 = time.time()
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
REVIEW = Path(OPT["review"]) if "review" in OPT else ROOT / "projects/crosswind-clothes/review/stage3-bodysuit.json"

# --- charts ---------------------------------------------------------------------------------------
Z_SPH, R_C = 1.40, 0.12      # chart P: horizontal rays below Z_SPH, a fan from the axis above it [vest v1]
XLIM = 0.16                  # torso sections stop short of the arms (arm gap at z 1.40: 0.145-0.175) [vest v1]
Z_LOW = 1.06                 # chart R below: the crotch strip, rays from the torso axis at this height [mine]
SP, SR = 0.12, 0.10          # chart scales (m per radian) for the 2D triangulation; beautify fixes the rest [mine]

# --- mesh and fit [all mine unless marked] ----------------------------------------------------------
D_IN, D_EDGE = 6.0 * MM, 4.5 * MM   # interior Poisson spacing; outline spacing (curves read finer at edges)
OFF = 3.0 * MM               # off the skin: skin tight (Shadowheart's camp clothes ~3 mm; plan)
EDGE_OFF = float(OPT.get("edge-off", 4.5)) * MM   # within EDGE_ZONE of an edge: room for the facing under the shell;
                             # 4.5 with the 2 mm edge keeps the lining 1.9 mm off the skin at the rim [agreed 2026-11-23,
                             # option B; 3.5 through 1.0.0.8]
EDGE_ZONE = 10 * MM
POKE = 2.5 * MM              # body points along the ray under the shell keep at least this
POKE_SPREAD = 6 * MM         # a push lifts the cloth round it, fading out over this [mine]
ITERS, LAM = 600, 0.5
# --membrane (2026-12-17, the user: "try the membrane version and show both"): the garment as a stretched membrane held
# outside the body, as on a dress form, not laid on the skin. The tube is a membrane in both directions (it spans the
# hollow at the base of the throat, which each level hull did not), the relaxation pulls evenly both ways (no V_BACK)
# and runs until it settles. The openings are the same shapes with the same numbers.
MEMBRANE = "--membrane" in ARGS
if MEMBRANE:
    ITERS = int(OPT.get("membrane-iters", 2500))
# The cloth's tension across the back: vertical edges weigh V_BACK of horizontal ones behind the side (psi < 60),
# rising to full at the front (psi > 120), so the leotard follows the small of the back and the spine and bridges
# the underbust fold, as the plan asks (stage1-plan.md 5.2). Isotropic weights bridged the lumbar curve by 7-11 mm
# (first run, 2026-11-22).
V_BACK = 1.0 if MEMBRANE else 0.35
# Nipples: the cloth keeps OFF off a fit body whose nipples are replaced by a low dome, and SKIN_MIN off the real skin
# (NIP_MIN on the nipple). The fit body: round each nipple the skin's distance along chart P's rays is blurred
# (Gaussian, NIP_SIGMA) to the breast without the nipple, plus a Gaussian dome (NIP_DOME wide) just tall enough that
# the cloth OFF over it clears the real tip by NIP_MIN; body points within NIP_R of the tip move to it along their
# rays. The cloth rests on the dome, so it keeps a soft rise of (relief + NIP_MIN - OFF) instead of a cone over the
# tip. The user (2026-11-22): "some slight nipple formation but nothing overt". The first run kept the whole relief
# (3.9 mm, a cone); smoothing the mesh itself slid HUM_F's dense nipple vertices (1-2 mm apart) sideways.
NIP_SEARCH = dict(z=(1.36, 1.43), x=(0.04, 0.14), y=0.05)   # the tip: the point standing highest over the
                             # mean of the skin within 15 mm, along its normal (the plan's nipple height: 1.390)
NIP_R = (0.030, 0.042)       # the fit body follows the dome within the first radius of the tip, the skin past the second
NIP_SIGMA, NIP_DOME, NIP_MIN, SKIN_MIN = 5 * MM, 12 * MM, 0.4 * MM, 1.0 * MM
# A 7 mm dome with the interior's 6 mm spacing still read as a point (rise 2.3 mm: the cloth tented between the
# vertices round the apex). The interior is sampled every D_NIP within NIP_FINE of the tip, back to D_IN past the
# second radius [mine].
D_NIP, NIP_FINE = 3.0 * MM, (0.016, 0.028)
# The least rise that clears the tip at OFF is relief + NIP_MIN - OFF (1.35 mm), and it still read as a defined tip
# in the side view. So the cloth stands a little farther off the breast round the nipple, up to NIP_LIFT more at the
# tip and fading as a Gaussian NIP_LIFT_R wide, and the dome drops by as much [mine].
NIP_LIFT, NIP_LIFT_R = 0.7 * MM, 25 * MM
SMOOTH_ROUNDS = 3            # even-out passes along the skin after the triangulation
# The crotch: the cloth over the vulva rests on a smooth envelope of the skin (crotch_fit), as Primrose Lace's panel
# is one smooth surface there (slgerie, HUM_F_SLG_Primrose_Body_Queen_Squished_Ribbed, object Body.Panties; the user,
# 2026-11-22: "structure this area similar to that"). Over HUM_F's labia the cloth kept OFF off the skin itself and
# showed two lobes, a dimple between them and a dent across: "an odd bulge. Makes it look like a male is wearing it"
# (the user). Primrose's body is cut open under its panel, so its smoothness is the cloth's own shape [measured].
CROTCH_SIGMA = 11 * MM       # the envelope's blur: rounds the mound's front (its "nose") as Primrose's profile turns
                             # gradually (slope 0.5 to 1.9 over y 0.05-0.09; HUM_F's skin 0.5 to 2.3 within 1 cm) [mine]
CROTCH_EDGE = (2 * MM, 8 * MM)    # the skin itself within the first distance of the leg line, the envelope past
                             # the second, so the elastic edge still rests in the groin crease [mine]
CROTCH_Y = (-0.035, -0.010)  # the envelope fades in over this depth from behind (the perineum) [mine]
CROTCH_Z = (1.015, 1.045)    # and out over this height toward the mons [mine]
CROTCH_STEP = math.radians(0.5)   # grid of chart R's rays [mine]
# Below the belt the cloth rests on a smooth envelope of the skin (belly_fit). HUM_F's lower belly is faceted, its
# flat faces 4 deg off its smooth normals on average (up to 10), and the cloth OFF over the facets took half of that
# (2.2 deg mean, 7 max off the smooth normals). In game on 1.0.0.3 the gloss broke into blotches there: "below the
# belt I don't understand what we're seeing" (the user, 2026-11-22; review/lower-front-diagnosis.png: the mesh alone
# shows them, the bare body in the same gloss doesn't). A rounder skin (Phong tessellation through the body's own
# normals) only softened them: the cloth still hugged the lower belly's two lobes and bridged the groove between,
# reading as two blobs and a stripe. So the cloth rests on a smooth envelope there, as over the vulva. Above the belt
# it still follows the body: the user likes the ribcage read there ("looks natural") [mine].
BELLY_FIT = "--no-belly-fit" not in ARGS
BELLY_Z = (1.045, 1.065, 1.185, 1.200)   # fades in over the first pair (above the crotch envelope), out under the belt
BELLY_X = (0.09, 0.12)                   # and out toward the sides over this |x|
BELLY_EDGE = (4 * MM, 15 * MM)            # back to the skin within the first distance of the leg line, as CROTCH_EDGE
BELLY_SIGMA = float(OPT.get("belly-sigma", 25)) * MM   # the envelope's blur: at 15 mm the cloth still showed the
                             # lower belly's two lobes, at 25 one broad highlight (review/lower-front-fix.png) [mine]
BELLY_LIFT_R = float(OPT.get("belly-lift", 1.0))      # the lift clears the skin's highest point within this many sigmas [mine]
BELLY_O_Z = 1.12                         # the rays' origin: on the torso axis at this height
BELLY_STEP = math.radians(0.5)           # grid of rays, about 1 mm on the belly

# --- belt cinch (stage 3b) -------------------------------------------------------------------------
# The belt (create_aerobics_belt.py) presses the leotard in under its band (plan §5.2).
BELT_Z = (1.190, 1.215)      # the band, level all round [measured: front 1.190-1.215, back 1.190-1.217;
                             # turnaround-landmarks.json]
CINCH = 0.0 * MM  # no belt on the Motley
_UNUSED = 1.0 * MM             # [doc: garment-details, a ribbon cinches what it ties 1 mm; plan]
CINCH_FADE = 6 * MM          # back to the shell's own surface over this, above and below the band [mine]
CINCH_SKIN = 1.5 * MM        # the cinched cloth keeps at least this off the skin [mine]

# --- turned edges [mine] ----------------------------------------------------------------------------
R_TURN = float(OPT.get("turn-r", 1.0)) * MM   # a 2 mm edge [agreed 2026-11-23; 0.5 (1 mm) through 1.0.0.8]
TURN_ANGLES = (40, -40, -90)  # round the rim from the top surface to the underside, about its centre
TURN_THICK = 2 * R_TURN      # facing under the shell
TURN_DEPTH = 8 * MM          # facing depth, at most 0.45 of the cloth's width across from the edge
# Between the thighs the gusset's edges keep 1.0.0.8's 1 mm edge and 3.5 mm offset: with 2 mm there the run's
# thighs pressed through its rims (stage 4, 2026-11-23), and nobody sees that edge. The leg line below THIN_Z[0]
# takes the thin edge, above THIN_Z[1] the full one, eased between (--thin-z=<z0>,<z1>, metres) [mine].
THIN_Z = tuple(float(v) for v in OPT.get("thin-z", "0.98,1.02").split(","))
THIN_R, THIN_OFF = 0.5 * MM, 3.5 * MM

# --- outline: the sheet's views (sheet metres; x scaled to HUM_F per height) ------------------------
STRAP_W = 20 * MM            # [measured: front view 4 px at 4.956 mm/px, back 3-4 px at 5.283]
# Sheet outline half-widths (both sides averaged) for the x scale; above the top row the arms join the outline.
SIL_FRONT = [(1.364, 0.151), (1.344, 0.146), (1.324, 0.141), (1.304, 0.1335), (1.285, 0.126), (1.265, 0.121),
             (1.245, 0.116), (1.225, 0.112), (1.205, 0.116), (1.185, 0.126), (1.166, 0.136), (1.146, 0.1435),
             (1.126, 0.1535), (1.106, 0.161)]
SIL_BACK = [(1.375, 0.161), (1.354, 0.148), (1.333, 0.1425), (1.312, 0.1375), (1.291, 0.1295), (1.270, 0.124),
            (1.248, 0.119), (1.227, 0.1165), (1.206, 0.119), (1.185, 0.124), (1.164, 0.140), (1.143, 0.1505),
            (1.122, 0.1585), (1.101, 0.1665)]
# Key points. F/B: (x, z) on the front/back view; S: (depth fraction back->front, z) on the side view (y 4.956
# mm/px, waist y 187 -> z 1.23); G: (y) the gusset edge on HUM_F's crotch ridge.
V_KEYS = [(0.0, 1.361), (0.020, 1.372), (0.040, 1.390), (0.059, 1.413), (0.085, 1.443)]   # front view y 144-161
STRAP_CENTRE = dict(front=[(0.110, 1.453), (0.110, 1.490)], back=[(0.129, 1.490), (0.129, 1.386)])
SCOOP_KEYS = [(0.111, 1.375), (0.100, 1.354), (0.095, 1.333), (0.087, 1.3225), (0.082, 1.312), (0.069, 1.301),
              (0.050, 1.291), (0.025, 1.282), (0.0, 1.278)]                              # back view y 160-179
ARM_KEYS = [("S", 0.21, 1.348), ("S", 0.27, 1.344), ("S", 0.34, 1.346), ("S", 0.48, 1.354)]   # side view y 160-164
# The armhole's front, from the last key up to the front strap's outer edge: one smooth arc in the side view (y, z),
# leaving the bottom forward and reaching the strap along it, ARM_ARC points on it. The sheet's side-view
# fractions there (0.58-0.80 at z 1.364-1.433) followed HUM_F's bust, deepest at the nipple, and pushed the edge
# 2 cm forward at z 1.394 and back again. The user (2026-11-22): it "shouldn't dip in like that, should be a smooth
# rounded area" [mine: the arc's shape].
ARM_ARC = (0.2, 0.4, 0.6, 0.8)
# The leg line: the front and back views' pink rows (y 204-236, every other row kept, so a pixel's step doesn't
# make a wiggle), the side view over the hip (y 198-202), and the gusset on the crotch ridge, no wider than the
# front view's last rows (y 240-242: 18 and 14 mm at the ridge's front).
# The gusset: behind (y <= -0.03) on the crotch ridge, narrowing into the seat cleft ("G"); from y -0.015 forward,
# CREASE_IN inside the groin crease where the vulva meets the thigh ("C"), up to the front leg line. The user
# (2026-11-22): "widened just enough to cover the vulva but without disturbing the rear cheekyness". The first
# gusset kept to the ridge's flat underside and the sheet's narrow front view (14-18 mm), 3-14 mm inside the crease.
# The sheet's lowest front row (y 236: x 0.047 at z 1.027, 43.6 mm on HUM_F) is left out: HUM_F's groin crease is
# already 39 mm out at z 0.988, so through it the outline ran nearly parallel for 4 cm over a round bottom, a pouch's
# outline (the user, 2026-11-22: "makes it look like a male is wearing it"). Without it the leg line widens steadily
# from the crease to the next row, as Primrose Lace's panel keeps widening above its bottom (front view: 44.7 mm
# half-width 33 mm above its bottom, 52 at 48 mm, 56 at 58 [measured]).
# The leg line's apex over the hip, at the side seam. Harlequin's 1.148 left a strip only 10 mm deep between it and
# the waist window's bottom (z 1.158): too narrow to hold the back to the front there (garment review, 2026-12-17).
# At 1.120 the strip is 38 mm [mine]; the leggings cover the leg line.
HIP_Z = float(OPT.get("hip-z", 1.153))   # the tailor: the leg line leaves the side seam at 116 (build sheet)
# The leg line from the tailor's pattern 1 ("How it sits"): front 2.1 from CF at 97, 3.4 at 100, 5.6 at 106, 8.3 at
# 111.5, over the hip bones 12-14.5 at 114.8-115.6; back 15.6 round from CB at 113.5, 13.1 at 102, 12.3 at 100,
# 10.8 at 98 (round from CB to half-width x by 0.88, measured on HUM_F's seat, 2026-12-17). The crotch keeps
# Harlequin's gusset and crease keys (passed in game; the tailor's crotch is 3 cm).
LEG_KEYS = [("X", 0.056, 1.053), ("X", 0.083, 1.108), ("X", 0.120, 1.141),
            ("S", 0.50, HIP_Z),
            ("Y", 0.137, 1.128), ("Y", 0.126, 1.07), ("Y", 0.115, 1.013), ("Y", 0.095, 0.973),
            ("G", -0.060, None), ("G", -0.045, None), ("G", -0.030, None),
            ("C", -0.015), ("C", 0.0), ("C", 0.015), ("C", 0.030), ("C", 0.045), ("C", 0.060)]
# The openings are cut as shapes through the whole garment, each placed by its own few numbers (AGENTS.md, "What would a
# real tailor do?"; the user, 2026-12-17: "even the neck area looks like you're cutting around rather than making a
# smooth oval/circular opening"). v1 and v2 drew every outline as keys pressed onto the skin, so the edges followed the
# body: the armhole strayed 12.6 mm from any plane, out and in over the back armpit fold, and folded into a hook there.
# The whole garment (shape_tube) is the torso without its arms, the arm gaps closed as a sleeve cap would close them, and
# EDGE_OFF off the skin (the Hello Owlie tank's tube, tools/create_hello_owlie_crop_top.py). Each edge is where its
# shape cuts that surface, and the relaxation holds it there.
NECK_AXIS_Y = -0.020          # the neck zone's level rays below (bridging the hollow at the base of the throat)
# The neck: an oval cylinder leaning back NECK_LEAN, centre (0, NECK_CY) at z NECK_ZR, radii NECK_A across and NECK_B
# front to back, cutting the tube made taut across hollows (each section's convex hull, as cloth spans the throat).
# The edge comes out at z 1.491 at the front, 1.542-1.559 over the sides and 1.538 behind, 3.5-4.8 mm off the skin;
# the stand collar (suit_collar, 45 mm) is sewn to it. HUM_F's throat runs straight up to where its neck mesh ends
# (z 1.518 front, 1.524 at 30 deg, 1.538 at 60, 1.558 at the side), so an oval hugging the neck met it above that end at
# the front corners; these numbers are the closest oval whose edge stays 5.6 mm or more under it all round, the collar
# standing 4-8 mm off the neck [mine: searched over centre, radii and lean, 2026-12-17].
NECK_CY, NECK_ZR, NECK_A, NECK_B, NECK_LEAN = -0.012, 1.53, 0.080, 0.052, math.radians(12)
# Bodysuit (2026-12-17): the tailor's neckline is on the neck base (153.0 CF, 156.8 at the side, 158.0 CB), which on
# HUM_F is where the body mesh ends. This oval is the closest whose edge stays 4.5 mm or more under that end all round:
# 151.1 CF, 155.2 at the side, 156.9 CB (searched over centre, radii and lean 0-30 deg; the collar foot comes down to it).
# The armhole: one flat cut, x = ARM_X0 + ARM_DZ (z - ARM_Z0) + ARM_DY y: leaning in going up and out going forward.
# Its foot comes out at z 1.386 (24 mm under the armpit crease at 1.41), the shoulder strap 123 mm out at the top, the
# edge 2.0-4.2 mm off the skin all round [mine, 2026-12-17 study; a plane 4 mm farther out put the edge into the skin].
ARM_X0, ARM_Z0, ARM_DZ, ARM_DY = 0.1388, 1.39, -0.1326, 0.0404
# Bodysuit (2026-12-17): the plane fitted to where the tailor's armhole edge falls: the top on the shoulder ridge at
# 154.0, the foot at the side seam at 140.5 (y -4.4), the front edge 12.6-13.6 from centre and the back 11.8-14.2 round
# from CB between 142 and 152 (least squares; the plane misses those positions by up to 9 mm).
# The waist window each side: a rounded rectangle round the side seam, cut by two level planes (station suit_cutout,
# z 1.158-1.305), a leaning plane in front, x = WIN_XF + WIN_LEAN (z - 1.23), and one behind, x = WIN_XB + WIN_LEAN
# (z - 1.23), its corners rounded WIN_R in the front and back views [pack: the front panel about 116 mm across and the
# back 132 at the belt, both wider under the bust; the lean and the corners mine].
WIN_ZB, WIN_ZT, WIN_XF, WIN_XB, WIN_LEAN, WIN_R = 1.158, 1.305, 0.060, 0.066, 0.10, 0.015
# Halfway's front key over the mons (HUM_F half-width, height): without it the outline from the last crease key
# up to the 1.066 row stays 3-4 mm per side wider than halfway [measured by trial]. It moves out with --widen.
LEG_KEYS += [("X", 0.0445 + 0.5 * float(OPT.get("widen", 0.0)) * MM, 1.012)]
if "leg-x" in OPT:          # trial front keys "x:z,x:z" (HUM_F half-width, height), after the crease keys
    LEG_KEYS += [("X", float(a), float(b)) for a, b in (kv.split(":") for kv in OPT["leg-x"].split(","))]
# The edge's inset from the groin crease, along the skin, per crease key (y). 1.0.0.1 kept 2.5 mm everywhere
# (CREASE_IN): its front outline was 6-9 mm per side wider than the sheet's in the bottom 7 cm (34 mm across at
# the tip against the sheet's 19 [measured], projects/aerobics/review/groin-options.png). The user (2026-11-22)
# chose "C", halfway between the two, "and then incrementally increase it if it's too narrow". These insets put
# the front outline within about 1 mm of halfway [measured by trial; the same inset moves the outline in more
# at the crotch's bottom, where the skin turns toward the front, than up the crease]. --widen=<mm> takes that
# much off every inset (none below CREASE_IN), for the user's widening steps.
CREASE_IN = 2.5 * MM
CREASE_IN_AT = {-0.015: 6.3, 0.0: 6.3, 0.015: 5.0, 0.030: 5.5, 0.045: 8.0, 0.060: 9.0}
WIDEN = float(OPT.get("widen", 0.0))
if "crease-in" in OPT:      # a trial: one inset everywhere
    CREASE_IN_AT = {y: float(OPT["crease-in"]) for y in CREASE_IN_AT}
CREASE_IN_AT = {y: max(CREASE_IN, (mm - WIDEN) * MM) for y, mm in CREASE_IN_AT.items()}
RIDGE_DROP, RIDGE_IN = 6 * MM, 1.5 * MM   # lip: the first x where the underside falls 6 mm
# The gusset's least half-width behind, on the ridge. 3 mm through 1.0.0.15 necked the gusset to 8 mm across at
# y -0.06, narrower than between the legs (15-19 mm), and it stood 6 mm off the skin there: a twisted knot where it
# entered the seat (garment review, 2026-12-06). A gusset is narrowest between the legs and widens into the seat;
# 8.5 mm keeps the width there no less than in front [mine].
RIDGE_MIN = float(OPT.get("ridge-min", 8.5)) * MM
REGION = dict(shell=1, band=2, rim=3, facing=4)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
SECTIONS = ml.BodySections(body)
random.seed(7)


def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# =============================================================================== charts
_axis = {}


def torso_axis(z):
    key = round(z, 3)
    if key not in _axis:
        _axis[key] = ml.poly_centroid(SECTIONS.hull(key, XLIM))[1]
    return Vector((0.0, _axis[key], z))


A_SPH = torso_axis(Z_SPH)
A_LOW = torso_axis(Z_LOW)


def ray(c, a, b):
    """Origin and unit direction of chart c's ray: P (psi, h) or R (alpha, beta)."""
    if c == "P":
        psi, h = a, b
        if h <= Z_SPH:
            return torso_axis(h), ml.pdir(psi)
        e = (h - Z_SPH) / R_C
        return A_SPH.copy(), Vector((math.sin(psi) * math.cos(e), -math.cos(psi) * math.cos(e), math.sin(e)))
    alpha, beta = a, b
    return A_LOW.copy(), Vector((math.sin(beta), math.cos(beta) * math.cos(alpha), -math.cos(beta) * math.sin(alpha)))


def chart_P(p):
    if p.z <= Z_SPH:
        return math.atan2(p.x, -(p.y - torso_axis(p.z).y)), p.z
    v = p - A_SPH
    return math.atan2(v.x, -v.y), Z_SPH + R_C * math.atan2(v.z, math.hypot(v.x, v.y))


def chart_R(p):
    v = p - A_LOW
    return math.atan2(-v.z, v.y), math.atan2(v.x, math.hypot(v.y, v.z))


def chart_of(p):
    return ("P",) + chart_P(p) if p.z >= Z_LOW else ("R",) + chart_R(p)


def hit(c, a, b):
    o, d = ray(c, a, b)
    loc, _, _, dist = bvh.ray_cast(o, d, 0.6)
    if loc is None:
        raise RuntimeError(f"no skin on chart {c} ray ({a:.4f}, {b:.4f})")
    return loc, dist


def to_skin(p):
    return hit(*chart_of(p))[0]


def emb(c, a, b):
    return (a * SP, b) if c == "P" else (b * SR, a * SR)


# =============================================================================== fit body (nipples)
NIP = {}


def fit_body():
    """The body with its nipples pressed in along chart P's rays (all but NIP_KEEP of their relief)."""
    P = BVN
    sel = ((P[:, 2] > NIP_SEARCH["z"][0]) & (P[:, 2] < NIP_SEARCH["z"][1]) & (P[:, 0] > NIP_SEARCH["x"][0])
           & (P[:, 0] < NIP_SEARCH["x"][1]) & (P[:, 1] > NIP_SEARCH["y"]))
    kd = KDTree(len(P))
    for i, q in enumerate(P):
        kd.insert(q, i)
    kd.balance()
    best, tip = -1.0, None
    for i in np.nonzero(sel)[0]:
        q = Vector(P[i])
        nrm = bvh.find_nearest(q)[1]
        near = [Vector(c) for c, _, _ in kd.find_range(q, 0.015)]
        sc = (q - sum(near, Vector()) / len(near)).dot(nrm)
        if sc > best:
            best, tip = sc, q
    # A chart of its own, rays from one point: chart P's origin, torso_axis(h), is the section hull's centroid per mm
    # of height and jumps up to 2 mm between rows at the bust, which rippled a blur of distances along its rays.
    psi_t, h_t = chart_P(tip)
    o_n = torso_axis(h_t)
    r_t = (tip - o_n).length

    def nray(psi, h):
        e = (h - h_t) / r_t
        return o_n.copy(), Vector((math.sin(psi) * math.cos(e), -math.cos(psi) * math.cos(e), math.sin(e)))

    def nchart(q):
        v = q - o_n
        return math.atan2(v.x, -v.y), h_t + r_t * math.atan2(v.z, math.hypot(v.x, v.y))

    def nhit(psi, h):
        loc, _, _, dist = bvh.ray_cast(*nray(psi, h), 0.6)
        return loc, dist

    dpsi, dh, half = 0.7 * MM / r_t, 0.7 * MM, 100      # the grid reaches 70 mm: past NIP_R and the blur's reach
    ps = psi_t + np.arange(-half, half + 1) * dpsi
    hs = h_t + np.arange(-half, half + 1) * dh
    R = np.array([[nhit(a, b)[1] for b in hs] for a in ps])
    k = np.arange(-15, 16) * 0.7 * MM
    g = np.exp(-0.5 * (k / NIP_SIGMA) ** 2)
    g /= g.sum()
    pad = np.pad(R, 15, mode="edge")
    blur = np.apply_along_axis(lambda r: np.convolve(r, g, mode="valid"), 0, pad)
    blur = np.apply_along_axis(lambda r: np.convolve(r, g, mode="valid"), 1, blur)
    relief = R - blur
    win = 12                                   # the apex: the relief's peak within 8 mm of the tip estimate
    sub = relief[half - win:half + win + 1, half - win:half + win + 1]
    ia, ja = np.unravel_index(int(np.argmax(sub)), sub.shape)
    peak = float(sub[ia, ja])
    tip = nhit(float(ps[half - win + ia]), float(hs[half - win + ja]))[0]
    dome_h = max(0.0, peak + NIP_MIN + 0.1 * MM - OFF - NIP_LIFT)

    def grid_at(F, psi, h):
        i, j = (psi - ps[0]) / dpsi, (h - hs[0]) / dh
        i = min(max(i, 0.0), len(ps) - 1.001)
        j = min(max(j, 0.0), len(hs) - 1.001)
        i0, j0 = int(i), int(j)
        fi, fj = i - i0, j - j0
        return float(F[i0, j0] * (1 - fi) * (1 - fj) + F[i0 + 1, j0] * fi * (1 - fj)
                     + F[i0, j0 + 1] * (1 - fi) * fj + F[i0 + 1, j0 + 1] * fi * fj)

    verts = [v.copy() for v in BV]
    moved = 0.0
    for i, v in enumerate(BV):
        q = Vector((abs(v.x), v.y, v.z))
        d_tip = (q - tip).length
        if d_tip >= NIP_R[1]:
            continue
        psi, h = nchart(q)
        o, d = nray(psi, h)
        r_real = (q - o).length
        target = grid_at(blur, psi, h) + dome_h * math.exp(-0.5 * (d_tip / NIP_DOME) ** 2)
        w = 1 - smoothstep(NIP_R[0], NIP_R[1], d_tip)
        r_new = r_real + w * (target - r_real)
        moved = max(moved, r_real - r_new)
        q = o + d * r_new
        verts[i] = Vector((q.x if v.x >= 0 else -q.x, q.y, q.z))
    NIP.update(ps=ps, hs=hs, blur=blur, grid_at=grid_at, ray=nray, chart=nchart, apex=(float(ps[half - win + ia]), float(hs[half - win + ja])),
               r_t=r_t)
    return BVHTree.FromPolygons(verts, BF, all_triangles=True), verts, peak, tip, moved, dome_h


fit_bvh, FIT_V, NIP_RELIEF, NIP_AT, NIP_MAXMOVE, NIP_DOME_H = fit_body()
print(f"OUT fit body: nipple tip at {tuple(round(c, 4) for c in NIP_AT)}, relief over the {NIP_SIGMA / MM:.0f} mm "
      f"blur {NIP_RELIEF / MM:.2f} mm; dome {NIP_DOME_H / MM:.2f} mm; skin pressed in at most {NIP_MAXMOVE / MM:.2f} mm")


def skin_min(p):
    """Least offset off the real skin: NIP_MIN on the nipples, SKIN_MIN elsewhere."""
    q = Vector((abs(p.x), p.y, p.z))
    return NIP_MIN if (q - NIP_AT).length < NIP_R[0] else SKIN_MIN


# =============================================================================== key points
def body_half_width(z):
    return float(np.abs(SECTIONS.section(z, XLIM)[:, 0]).max())


def k_of(table, z):
    zs = [t[0] for t in table][::-1]
    ws = [t[1] for t in table][::-1]
    zc = min(max(z, zs[0]), zs[-1])
    return body_half_width(zc) / float(np.interp(zc, zs, ws))


def from_view(view, xs, z):
    """The skin point a front (F) or back (B) view shows at sheet x, height z."""
    x = xs * k_of(SIL_FRONT if view == "F" else SIL_BACK, z)
    s = 1.0 if view == "F" else -1.0
    loc = bvh.ray_cast(Vector((x, 0.6 * s, z)), Vector((0.0, -s, 0.0)), 1.2)[0]
    if loc is None:
        raise RuntimeError(f"no skin at {view} ({xs}, {z})")
    return loc


_side = {}


def side_point(f, z):
    """The skin point on the body's left side at depth fraction f (0 back, 1 front) of the torso at height z: the
    side-most point at that depth, found round the horizontal rays from the torso axis."""
    key = round(z, 4)
    if key not in _side:
        sec = SECTIONS.section(z, XLIM)
        psis = np.radians(np.arange(0.0, 180.01, 0.25))
        pts = [bvh.ray_cast(torso_axis(z), ml.pdir(p), 0.6)[0] for p in psis]
        _side[key] = (float(sec[:, 1].min()), float(sec[:, 1].max()), pts)
    y0, y1, pts = _side[key]
    yt = y0 + f * (y1 - y0)
    mid = len(pts) // 2
    order = range(mid, len(pts)) if f >= 0.5 else range(mid, -1, -1)
    prev = None
    for i in order:
        p = pts[i]
        if (p.y >= yt) if f >= 0.5 else (p.y <= yt):
            if prev is None:
                return p.copy()
            w = (yt - prev.y) / (p.y - prev.y) if abs(p.y - prev.y) > 1e-9 else 0.0
            return to_skin(prev.lerp(p, w))
        prev = p
    return pts[-1 if f >= 0.5 else 0].copy()


RIDGE = {}


def ridge_point(y, cap=None):
    """The gusset edge at depth y: RIDGE_IN inside the lip of the crotch ridge (at most cap), seen from below."""
    def under(x):
        loc = bvh.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, 1)), 0.6)[0]
        return loc
    z0 = under(0.0).z
    lip = 0.0
    for x in np.arange(0.0005, 0.04, 0.0005):
        loc = under(float(x))
        if loc is None or loc.z < z0 - RIDGE_DROP:
            break
        lip = float(x)
    xe = max(RIDGE_MIN, lip - RIDGE_IN)
    if cap is not None:
        xe = min(xe, cap)
    RIDGE[y] = (lip, xe, z0)
    return under(xe)


CREASE = {}
EDGE_LIMIT = []      # (alpha, beta) on chart R of each crease key's edge point, the gusset's outer limit between them


def crease_point(y):
    """The gusset edge at depth y: in the frontal slice at y, rays from inside the pelvis turn from straight down
    toward +x and cross the skin until they pass over the groin crease into the thigh (the hit jumps or goes); the
    edge is CREASE_IN back from the last skin point along the slice."""
    o = Vector((0.0, y, 1.00))
    hits = []
    for deg in np.arange(0.0, 85.0, 0.25):
        t = math.radians(float(deg))
        loc = bvh.ray_cast(o, Vector((math.sin(t), 0.0, -math.cos(t))), 0.3)[0]
        if loc is None or (hits and (loc - hits[-1]).length > 0.01):
            break
        hits.append(loc)
    inset = CREASE_IN_AT.get(round(y, 3), CREASE_IN)
    run, i = 0.0, len(hits) - 1
    while i > 0 and run < inset:
        run += (hits[i] - hits[i - 1]).length
        i -= 1
    al_, be = chart_R(hits[i])
    on_ray = hit("R", al_, be)[0]
    CREASE[y] = (hits[-1], hits[i], (on_ray - hits[i]).length)
    EDGE_LIMIT.append((al_, be))
    EDGE_LIMIT.sort()
    return hits[i].copy()


def on_crotch(p):
    """p on the skin; on chart R no farther out than the crease keys' edge (a ray past it lands on the thigh)."""
    c, a, b = chart_of(p)
    if c == "R" and EDGE_LIMIT and EDGE_LIMIT[0][0] <= a <= EDGE_LIMIT[-1][0]:
        for (a0, b0), (a1, b1) in zip(EDGE_LIMIT, EDGE_LIMIT[1:]):
            if a0 <= a <= a1:
                b = min(b, b0 + (b1 - b0) * (a - a0) / max(a1 - a0, 1e-9))
                break
    return hit(c, a, b)[0]


def front_point(x, z):
    """The skin point a front view shows at HUM_F half-width x, height z (no sheet scaling)."""
    loc = bvh.ray_cast(Vector((x, 0.6, z)), Vector((0.0, -1.0, 0.0)), 1.2)[0]
    if loc is None:
        raise RuntimeError(f"no skin at front ({x}, {z})")
    return loc


def key_point(k):
    t = k[0]
    if t == "C":
        return crease_point(k[1])
    if t == "X":
        return front_point(k[1], k[2])
    if t == "P":
        return hit("P", math.radians(k[1]), k[2])[0]
    if t == "Y":
        loc = bvh.ray_cast(Vector((k[1], -0.6, k[2])), Vector((0.0, 1.0, 0.0)), 1.2)[0]
        if loc is None:
            raise RuntimeError(f"no skin at back {k}")
        return loc
    if t in ("F", "B"):
        return from_view(t, k[1], k[2])
    if t == "S":
        return side_point(k[1], k[2])
    if t == "G":
        return ridge_point(k[1], k[2])
    raise ValueError(k)


# =============================================================================== curves
def catmull(keys, closed=False, step=1.0 * MM):
    """Centripetal Catmull-Rom through 3D points, sampled about every `step`."""
    P = [Vector(k) for k in keys]
    ext = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]])
    out = []
    for i in range(len(P) if closed else len(P) - 1):
        p0, p1, p2, p3 = ext[i:i + 4]
        t0 = 0.0
        t1 = t0 + max((p1 - p0).length, 1e-6) ** 0.5
        t2 = t1 + max((p2 - p1).length, 1e-6) ** 0.5
        t3 = t2 + max((p3 - p2).length, 1e-6) ** 0.5
        n = max(2, int((p2 - p1).length / step))
        for j in range(n):
            t = t1 + (t2 - t1) * j / n
            a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0))
            a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1))
            a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
            b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
            b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
            out.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    if not closed:
        out.append(P[-1].copy())
    return out


def on_skin(pts, midline_ends=False):
    out = [to_skin(p) for p in pts]
    if midline_ends:
        for q in (out[0], out[-1]):
            q.x = 0.0
    return out


def arc(pts):
    return float(sum((b - a).length for a, b in zip(pts, pts[1:])))


def resample_skin(pts, spacing, closed=False):
    """Points every ~spacing along a skin polyline (ends kept; a closed loop is returned without its repeat)."""
    src = pts + [pts[0]] if closed else pts
    n = max(2 if not closed else 6, round(arc(src) / spacing))
    out = ml.resample(src, n)
    out = [to_skin(p) for p in out]
    if closed:
        out = out[:-1]
    return out


def subsample(pts, every):
    """Every ~`every` along a dense polyline, ends included (keys for a smoother re-interpolation)."""
    n = max(1, round(arc(pts) / every))
    return ml.resample(pts, n)


# --- outlines (dense, on the skin) ------------------------------------------------------------------
# --- the whole garment and the shapes cut from it ---------------------------------------------------
def shape_tube():
    """The whole garment as a radial grid round SHAPE_C: the torso without its arms (arm faces dropped), each gap where
    an arm leaves filled from its rim inward and smoothed (as a sleeve cap closes it), EDGE_OFF off the skin along its
    normal. Returns two
    BVH trees: as it lies, and taut across hollows (each row's convex hull, for the neck)."""
    arm_groups = {g.index for g in body.vertex_groups if any(w in g.name for w in ("Shoulder", "Elbow", "Wrist", "Finger"))}
    arm_w = [sum(g.weight for g in v.groups if g.group in arm_groups) for v in body.data.vertices]
    torso = BVHTree.FromPolygons([tuple(v) for v in BV], [f for f in BF if max(arm_w[i] for i in f) < 0.5],
                                 all_triangles=True)
    th = [math.tau * j / SHAPE_NT for j in range(SHAPE_NT)]
    ps = np.radians(np.linspace(-60.0, 84.0, SHAPE_NP))

    def direction(t, e):
        return Vector((math.sin(t) * math.cos(e), math.cos(t) * math.cos(e), math.sin(e)))

    R = np.full((SHAPE_NP, SHAPE_NT), np.nan)
    for i, e in enumerate(ps):
        for j, t in enumerate(th):
            d = direction(t, e)
            o, far = SHAPE_C + d * 0.6, 0.6
            for _ in range(5):                      # from outside in: the outermost torso face turned outward
                h_ = torso.ray_cast(o, -d, far)
                if h_[0] is None:
                    break
                if h_[1].dot(d) > 0.05:          # EDGE_OFF along the skin's normal, not along the slanted ray
                    R[i, j] = (h_[0] - SHAPE_C).length + EDGE_OFF / max(h_[1].dot(d), 0.35)
                    break
                o = h_[0] - d * 1e-4
                far = (o - SHAPE_C).length
    gap = np.isnan(R)
    for _ in range(400):
        if not np.isnan(R).any():
            break
        nb = [np.roll(R, 1, 1), np.roll(R, -1, 1), np.vstack([R[:1], R[:-1]]), np.vstack([R[1:], R[-1:]])]
        ok = [~np.isnan(q) for q in nb]
        cnt = sum(o.astype(float) for o in ok)
        mean = sum(np.where(o, q, 0.0) for q, o in zip(nb, ok)) / np.maximum(cnt, 1)
        R = np.where(np.isnan(R) & (cnt > 0), mean, R)
    for _ in range(150):
        mean = (np.roll(R, 1, 1) + np.roll(R, -1, 1) + np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]])) / 4
        R = np.where(gap, mean, R)
    if MEMBRANE:
        # a membrane over the grid: each point moves along its ray by the normal part of its neighbours' average (each
        # neighbour weighted by 1 / its spacing squared, so the pull is even round and up), never inside the skin's
        # offset; the arm gaps keep their filled cap, the top and bottom rows stay put.
        TH_, PS_ = np.meshgrid(np.array(th), ps)
        D = np.stack([np.sin(TH_) * np.cos(PS_), np.cos(TH_) * np.cos(PS_), np.sin(PS_)], -1)
        C_ = np.array(tuple(SHAPE_C))
        r_min = R.copy()
        hold = gap.copy()
        hold[0], hold[-1] = True, True
        M_ = R.copy()
        lam = float(OPT.get("tube-lam", 0.4))
        for it_ in range(int(OPT.get("tube-iters", 6000))):
            P_ = C_ + D * M_[..., None]
            east, west = np.roll(P_, -1, 1), np.roll(P_, 1, 1)
            north = np.concatenate([P_[1:], P_[-1:]], 0)
            south = np.concatenate([P_[:1], P_[:-1]], 0)
            def w_(q):
                return 1.0 / np.maximum(np.sum((q - P_) ** 2, -1), 1e-8)
            we, ww, wn, ws = w_(east), w_(west), w_(north), w_(south)
            avg = (east * we[..., None] + west * ww[..., None] + north * wn[..., None] + south * ws[..., None]) / \
                (we + ww + wn + ws)[..., None]
            nrm = np.cross(east - west, north - south)
            nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-12
            nrm *= np.sign(np.sum(nrm * D, -1, keepdims=True))
            cos_ = np.maximum(np.sum(nrm * D, -1), 0.5)
            stepr = lam * np.sum((avg - P_) * nrm, -1) / cos_
            M_ = np.where(hold, M_, np.maximum(M_ + stepr, r_min))
        lift = (M_ - R)[~gap]
        print("OUT membrane tube: lift over the skin's offset mm",
              {"p50": round(float(np.median(lift)) * 1000, 2), "p95": round(float(np.percentile(lift, 95)) * 1000, 2),
               "max": round(float(lift.max()) * 1000, 1)})
        R = M_
    taut = R.copy()
    for i in range(SHAPE_NP):
        xy = [(math.sin(t) * R[i, j], math.cos(t) * R[i, j]) for j, t in enumerate(th)]
        hull = [xy[k] for k in convex_hull_2d(xy)]
        for j, t in enumerate(th):
            dx, dy = math.sin(t), math.cos(t)
            for k in range(len(hull)):
                (x0, y0), (x1, y1) = hull[k], hull[(k + 1) % len(hull)]
                ex, ey = x1 - x0, y1 - y0
                den = dx * ey - dy * ex
                if abs(den) < 1e-12:
                    continue
                r = (x0 * ey - y0 * ex) / den
                s_ = ((dx * r - x0) * ex + (dy * r - y0) * ey) / (ex * ex + ey * ey)
                if r > 0 and -1e-6 <= s_ <= 1 + 1e-6:
                    taut[i, j] = max(taut[i, j], r)
    faces = []
    for i in range(SHAPE_NP - 1):
        for j in range(SHAPE_NT):
            a, b = i * SHAPE_NT + j, i * SHAPE_NT + (j + 1) % SHAPE_NT
            c, d = (i + 1) * SHAPE_NT + (j + 1) % SHAPE_NT, (i + 1) * SHAPE_NT + j
            faces += [(a, b, c), (a, c, d)]
    trees = []
    for G in (R, taut):
        vs = [SHAPE_C + direction(t, e) * G[i, j] for i, e in enumerate(ps) for j, t in enumerate(th)]
        trees.append(BVHTree.FromPolygons(vs, faces, all_triangles=True))
    return trees, int(gap.sum())


SHAPE_C, SHAPE_NT, SHAPE_NP = Vector((0.0, -0.015, 1.40)), 180, 140
(TUBE, TUBE_TAUT), _gap_cells = shape_tube()

# The neck: rulings of the oval cylinder, each followed up its axis to where it leaves the taut tube; front to back
# over her left side (x >= 0), 0.5 degrees apart round the oval.
NECK_AX = Vector((0.0, -math.sin(NECK_LEAN), math.cos(NECK_LEAN)))
NECK_U1 = Vector((1.0, 0.0, 0.0))
NECK_U2 = NECK_AX.cross(NECK_U1).normalized()
if NECK_U2.y < 0:
    NECK_U2 = -NECK_U2
NECK_BASE = Vector((0.0, NECK_CY, NECK_ZR)) - NECK_AX * 0.15
neck_held = []
for t in np.radians(np.arange(0.0, 180.01, 0.5)):
    q = NECK_BASE + NECK_U2 * (NECK_B * math.cos(t)) + NECK_U1 * (NECK_A * math.sin(t))
    h_ = TUBE_TAUT.ray_cast(q, NECK_AX, 0.4)
    if h_[0] is None:
        raise RuntimeError(f"the neck's oval misses the garment at {math.degrees(t):.1f} deg")
    neck_held.append(h_[0])
neck_held[0].x = neck_held[-1].x = 0.0

# The armhole: rays in the plane from a point inside the shoulder, round to where they leave the tube.
ARM_N = Vector((1.0, -ARM_DY, -ARM_DZ)).normalized()
ARM_P0 = Vector((ARM_X0, 0.0, ARM_Z0))
_e2 = Vector((0.0, 0.0, 1.0))
_e2 = (_e2 - ARM_N * _e2.dot(ARM_N)).normalized()
_e1 = _e2.cross(ARM_N).normalized()
_q = ARM_P0 + _e2 * 0.05
arm_held = []
for t in np.radians(np.arange(0.0, 360.0, 0.5)):
    h_ = TUBE.ray_cast(_q, _e1 * math.cos(t) + _e2 * math.sin(t), 0.3)
    if h_[0] is None:
        raise RuntimeError(f"the armhole's plane misses the garment at {math.degrees(t):.1f} deg")
    arm_held.append(h_[0])

# The waist window: level rays from a fixed upright axis, out to EDGE_OFF past the skin.
WIN_YC = torso_axis(1.23).y


def win_surface(z, a):
    """The garment at height z, angle a round the window's axis from the front (her left side for a in 0..pi)."""
    d = Vector((math.sin(a), math.cos(a), 0.0))
    o = Vector((0.0, WIN_YC, z))
    h_ = bvh.ray_cast(o, d, 0.4)
    if h_[0] is None:
        raise RuntimeError(f"no skin for the window at z {z:.3f}, {math.degrees(a):.1f} deg")
    return h_[0] + d * EDGE_OFF


def win_at_x(z, x, front):
    """The garment point at height z whose x is x, on the front or the back."""
    side = max(np.linspace(0.3, 2.8, 60), key=lambda a: win_surface(z, a).x)
    lo, hi = (0.0, side) if front else (side, math.pi)
    for _ in range(40):
        m = 0.5 * (lo + hi)
        inner = win_surface(z, m).x < x
        if inner == front:
            lo = m
        else:
            hi = m
    return win_surface(z, 0.5 * (lo + hi))


def win_xf(z):
    return WIN_XF + WIN_LEAN * (z - 1.23)


def win_xb(z):
    return WIN_XB + WIN_LEAN * (z - 1.23)


def win_loop(step=1.0 * MM):
    """Top edge front to back, the back edge down, the bottom edge back to front, the front edge up; each corner a
    quarter circle in that edge's view, measured from the edge's own leaning line."""
    pts = []
    corner = np.radians(np.linspace(0.0, 90.0, 19))
    # front-top corner: from the front edge (u = 0) up to the top edge (z = ZT)
    for th_ in corner:
        z = WIN_ZT - WIN_R + WIN_R * math.sin(th_)
        pts.append(win_at_x(z, win_xf(z) + WIN_R - WIN_R * math.cos(th_), True))
    a0 = math.atan2(pts[-1].x, pts[-1].y - WIN_YC)
    tail = win_at_x(WIN_ZT, win_xb(WIN_ZT) + WIN_R, False)
    a1 = math.atan2(tail.x, tail.y - WIN_YC)
    n = max(2, int(abs(a1 - a0) * 0.13 / step))
    pts += [win_surface(WIN_ZT, a) for a in np.linspace(a0, a1, n)[1:-1]]
    for th_ in corner[::-1]:                    # back-top corner, then down the back edge
        z = WIN_ZT - WIN_R + WIN_R * math.sin(th_)
        pts.append(win_at_x(z, win_xb(z) + WIN_R - WIN_R * math.cos(th_), False))
    zs = np.linspace(WIN_ZT - WIN_R, WIN_ZB + WIN_R, max(2, int((WIN_ZT - WIN_ZB - 2 * WIN_R) / step)))
    pts += [win_at_x(z, win_xb(z), False) for z in zs[1:-1]]
    for th_ in corner:                          # back-bottom corner
        z = WIN_ZB + WIN_R - WIN_R * math.sin(th_)
        pts.append(win_at_x(z, win_xb(z) + WIN_R - WIN_R * math.cos(th_), False))
    a0 = math.atan2(pts[-1].x, pts[-1].y - WIN_YC)
    head = win_at_x(WIN_ZB, win_xf(WIN_ZB) + WIN_R, True)
    a1 = math.atan2(head.x, head.y - WIN_YC)
    n = max(2, int(abs(a1 - a0) * 0.13 / step))
    pts += [win_surface(WIN_ZB, a) for a in np.linspace(a0, a1, n)[1:-1]]
    for th_ in corner[::-1]:                    # front-bottom corner, then up the front edge
        z = WIN_ZB + WIN_R - WIN_R * math.sin(th_)
        pts.append(win_at_x(z, win_xf(z) + WIN_R - WIN_R * math.cos(th_), True))
    pts += [win_at_x(z, win_xf(z), True) for z in zs[::-1][1:-1]]
    return pts


cut_held = []          # the bodysuit has no waist windows


def opening_errors(neck, arm, cut):
    """Each opening's largest distance from its own shape, mm: the armhole from its plane, the neck from its oval seen
    along the cylinder's axis, the window from its rounded rectangle in the front and back views."""
    e_arm = max(abs((p - ARM_P0).dot(ARM_N)) for p in arm)
    e_neck = 0.0
    for p in neck:
        w = Vector((p.x, p.y, p.z)) - NECK_BASE
        c1, c2 = w.dot(NECK_U1), w.dot(NECK_U2)
        r = math.hypot(c1 / NECK_A, c2 / NECK_B)
        e_neck = max(e_neck, abs(r - 1.0) * min(NECK_A, NECK_B))
    e_cut = 0.0
    for p in cut:
        u = abs(p.x) - (win_xf(p.z) if p.y > WIN_YC else win_xb(p.z))
        if u >= WIN_R:
            d = min(abs(p.z - WIN_ZT), abs(p.z - WIN_ZB))
        elif p.z > WIN_ZT - WIN_R:
            d = abs(math.hypot(u - WIN_R, p.z - (WIN_ZT - WIN_R)) - WIN_R)
        elif p.z < WIN_ZB + WIN_R:
            d = abs(math.hypot(u - WIN_R, p.z - (WIN_ZB + WIN_R)) - WIN_R)
        else:
            d = abs(u)
        e_cut = max(e_cut, d)
    return {"neck_off_its_oval_mm": round(e_neck / MM, 2), "armhole_off_its_plane_mm": round(e_arm / MM, 2),
            "window_off_its_rounded_rectangle_mm": round(e_cut / MM, 2)}


print("OUT shapes: tube gap cells", _gap_cells, "; dense edges as cut", opening_errors(neck_held, arm_held, cut_held))


leg_key_pts = [key_point(k) for k in LEG_KEYS]


# The hip: the leg line's arc over the hip is drawn as two Hermite arcs on chart P (psi * SP, z), level at the apex
# (side view, z 1.172) and meeting the front's F 1.116 key and the back's B 1.1006 key along their own lines. The
# sheet's rows there are 5 mm apart, so the side keys at 1.166 and 1.156 and the front's 1.146 key put a corner on
# the front of the hip: the side key at 1.166 sat about 4 mm above a smooth arc through its neighbours. The user
# (2026-11-22, three-quarter view): "the arc of the leg opening isn't smooth ... openings are smooth arcs" [the
# arcs' shape mine]. --no-hip-arc keeps the keys.
HIP_ARC = (0.2, 0.4, 0.6, 0.8)
HIP_FRONT = (("X", 0.083, 1.108), [("X", 0.120, 1.141)])
HIP_APEX = ("S", 0.50, HIP_Z)
HIP_BACK = ([], ("Y", 0.137, 1.128))


def _uz(p):
    psi, z = chart_P(p)
    return np.array([psi * SP, z])


def hermite_on_P(a, ma, b, mb):
    out = []
    for t in HIP_ARC:
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        u, z = h00 * a + h10 * ma + h01 * b + h11 * mb
        out.append(hit("P", float(u) / SP, float(z))[0])
    return out


if "--no-hip-arc" not in ARGS:
    kp = dict(zip(LEG_KEYS, leg_key_pts))
    f_end, f_drop = HIP_FRONT
    b_drop, b_end = HIP_BACK
    f_prev = LEG_KEYS[LEG_KEYS.index(f_end) - 1]        # the key before it, going up the front
    b_next = LEG_KEYS[LEG_KEYS.index(b_end) + 1]        # the key after it, going down the back
    a, apex, b = _uz(kp[f_end]), _uz(kp[HIP_APEX]), _uz(kp[b_end])
    level = np.array([-1.0, 0.0])                       # psi falls from the front round to the back
    sf, sb = float(np.linalg.norm(apex - a)), float(np.linalg.norm(b - apex))
    mf = a - _uz(kp[f_prev])
    mb = _uz(kp[b_next]) - b
    front_arc = hermite_on_P(a, sf * mf / np.linalg.norm(mf), apex, sf * level)
    back_arc = hermite_on_P(apex, sb * level, b, sb * mb / np.linalg.norm(mb))
    keys2 = []
    for k in LEG_KEYS:
        if k in f_drop or k in b_drop:
            continue
        keys2.append(kp[k])
        if k == f_end:
            keys2 += front_arc
        if k == HIP_APEX:
            keys2 += back_arc
    leg_key_pts = keys2
    print("OUT hip arcs (z):", [round(q.z, 4) for q in front_arc], [round(q.z, 4) for q in back_arc])
leg_dense = [on_crotch(q) for q in catmull(leg_key_pts, closed=True)]
print("OUT groin crease (y: crease x, z; edge x; edge off its chart R ray, mm)",
      {f"{y:+.3f}": (round(c.x / MM, 1), round(c.z, 4), round(e.x / MM, 1), round(off / MM, 2))
       for y, (c, e, off) in sorted(CREASE.items())})

# Split the leg loop at the junction (z = Z_LOW): the part over the hip on chart P, the gusset on chart R.
cross = []
n_leg = len(leg_dense)
for i in range(n_leg):
    a, b = leg_dense[i], leg_dense[(i + 1) % n_leg]
    if (a.z - Z_LOW) * (b.z - Z_LOW) < 0:
        w = (Z_LOW - a.z) / (b.z - a.z)
        psi = chart_P(a.lerp(b, w))[0]
        cross.append((i, psi))
assert len(cross) == 2, f"the leg line crosses z {Z_LOW} {len(cross)} times"
(i_f, psi_f), (i_b, psi_b) = sorted(cross, key=lambda c: -c[1])     # front (larger psi) first
cf, cb = hit("P", psi_f, Z_LOW)[0], hit("P", psi_b, Z_LOW)[0]


def loop_between(dense, i0, p0, i1, p1):
    """The loop's points from the crossing after index i0 to the crossing after index i1, going forward."""
    n = len(dense)
    out = [p0]
    k = (i0 + 1) % n
    while k != (i1 + 1) % n:
        out.append(dense[k])
        k = (k + 1) % n
    out.append(p1)
    return out


leg_a = loop_between(leg_dense, i_f, cf, i_b, cb)
leg_b = loop_between(leg_dense, i_b, cb, i_f, cf)
leg_P, leg_R = (leg_a, leg_b) if max(p.z for p in leg_a) > max(p.z for p in leg_b) else (leg_b, leg_a)
if leg_P[0] is not cf:
    leg_P = leg_P[::-1]            # front crossing -> over the hip -> back crossing
if leg_R[0] is not cb:
    leg_R = leg_R[::-1]            # back crossing -> gusset -> front crossing


# =============================================================================== fit body (crotch)
def gauss_rows(a, sig):
    """Gaussian blur along axis 0 (reflected ends)."""
    k = np.arange(-int(3 * sig) - 1, int(3 * sig) + 2)
    w = np.exp(-0.5 * (k / sig) ** 2)
    w /= w.sum()
    pad = len(k) // 2
    ap = np.pad(a, ((pad, pad), (0, 0)), mode="reflect")
    return sum(w[i] * ap[i:i + a.shape[0]] for i in range(len(k)))


def blur2(a, sig):
    return gauss_rows(gauss_rows(a, sig).T, sig).T


def max2(a, n):
    out = a.copy()
    for di in range(-n, n + 1):
        for dj in range(-n, n + 1):
            out = np.maximum(out, np.roll(np.roll(a, di, 0), dj, 1))
    return out


def crotch_fit():
    """Over the vulva the fit body is a smooth envelope of the skin: on a grid of chart R's rays, the skin's distance
    blurred (CROTCH_SIGMA, inside the leg line only) and lifted by the local excess of the skin over the blur, so it
    clears the labia everywhere; back to the skin within CROTCH_EDGE of the leg line, behind CROTCH_Y and above
    CROTCH_Z. Body vertices seen from A_LOW move out along their rays to it."""
    al = np.arange(math.radians(5.0), math.radians(125.0), CROTCH_STEP)
    be = np.arange(-math.radians(40.0), math.radians(40.0) + 1e-9, CROTCH_STEP)
    nb0 = len(be) // 2                                       # index of beta 0
    R = np.full((len(al), len(be)), np.nan)
    HY = np.full((len(al), len(be)), np.nan)                 # the hit's y and z, for the region
    HZ = np.full((len(al), len(be)), np.nan)
    for i, a in enumerate(al):
        for j in range(nb0, len(be)):
            o, d = ray("R", float(a), float(be[j]))
            loc, _, _, dist = bvh.ray_cast(o, d, 0.6)
            if loc is not None:
                R[i, j], HY[i, j], HZ[i, j] = dist, loc.y, loc.z
    for g in (R, HY, HZ):
        g[:, :nb0] = g[:, len(be) - 1:nb0:-1]                # the right half mirrors the left
    edge = sorted(chart_R(p) for p in leg_R)
    eb = np.interp(al, [e[0] for e in edge], [abs(e[1]) for e in edge])
    # The region: inside the leg line, in front of the perineum, below the mons
    M = ((np.abs(be)[None, :] < eb[:, None]) & np.isfinite(R) & (np.nan_to_num(HY, nan=-1) >= CROTCH_Y[0])
         & (np.nan_to_num(HZ, nan=9) <= CROTCH_Z[1]))
    Rf = np.where(M, R, 0.0)
    r_typ = float(np.nanmedian(R[M]))
    sig = CROTCH_SIGMA / (r_typ * CROTCH_STEP)
    Mw = blur2(M.astype(float), sig)
    base = blur2(Rf, sig) / np.maximum(Mw, 1e-6)
    excess = np.where(M, R - base, 0.0)
    lift = blur2(max2(np.maximum(excess, 0.0), int(2 * sig)), sig) / np.maximum(Mw, 1e-6) * M
    env = np.where(M, np.maximum(base + lift, R), R)

    def at(grid, a, b):
        fi = (a - al[0]) / CROTCH_STEP
        fj = (b - be[0]) / CROTCH_STEP
        i0, j0 = int(math.floor(fi)), int(math.floor(fj))
        if not (0 <= i0 < len(al) - 1 and 0 <= j0 < len(be) - 1):
            return None
        ti, tj = fi - i0, fj - j0
        q = grid[i0:i0 + 2, j0:j0 + 2]
        if not np.all(np.isfinite(q)):
            return None
        return float((q[0, 0] * (1 - tj) + q[0, 1] * tj) * (1 - ti) + (q[1, 0] * (1 - tj) + q[1, 1] * tj) * ti)

    lkd = KDTree(len(leg_dense))
    for i, q in enumerate(leg_dense):
        lkd.insert(Vector((abs(q.x), q.y, q.z)), i)
    lkd.balance()
    moved, n = [], 0
    for i, v in enumerate(BV):
        q = Vector((abs(v.x), v.y, v.z))
        if q.z >= Z_LOW or q.y < CROTCH_Y[0] or q.z > CROTCH_Z[1] or q.x > 0.08:
            continue
        a, b = chart_R(q)
        r_real = (q - A_LOW).length
        r_grid, e = at(R, a, b), at(env, a, b)
        if r_grid is None or e is None or abs(r_grid - r_real) > 1.0 * MM:
            continue                                         # hidden from A_LOW (the thigh's wall) or off the grid
        w = (smoothstep(*CROTCH_EDGE, lkd.find(q)[2]) * smoothstep(*CROTCH_Y, q.y)
             * (1 - smoothstep(*CROTCH_Z, q.z)))
        r_new = r_real + w * max(0.0, e - r_real)
        if r_new - r_real > 1e-5:
            p = A_LOW + (q - A_LOW).normalized() * r_new
            FIT_V[i] = Vector((p.x if v.x >= 0 else -p.x, p.y, p.z))
            moved.append(r_new - r_real)
            n += 1
    lifted = (env - R)[M]
    for name, bdeg in (("midline", 0.0), ("beta_8deg", 8.0)):
        j = nb0 + int(round(math.radians(bdeg) / CROTCH_STEP))
        CROTCH[f"profile_{name} (alpha deg: y, skin z, envelope over skin mm)"] = {
            int(round(math.degrees(al[i]))): (round(float(HY[i, j]), 3), round(float(HZ[i, j]), 4),
                                               round(float(env[i, j] - R[i, j]) / MM, 1))
            for i in range(0, len(al), 10) if M[i, j]}
    CROTCH.update(sigma_cells=round(sig, 1), lift_max_mm=round(float(lift.max()) / MM, 2),
                  env_over_skin_mm={"p50": round(float(np.percentile(lifted, 50)) / MM, 2),
                                    "p95": round(float(np.percentile(lifted, 95)) / MM, 2),
                                    "max": round(float(lifted.max()) / MM, 2)},
                  body_vertices_moved=n, moved_max_mm=round(max(moved) / MM, 2) if moved else 0.0)
    return BVHTree.FromPolygons(FIT_V, BF, all_triangles=True)


CROTCH = {}
fit_bvh = crotch_fit()
print("OUT crotch fit body", CROTCH)


def conv_sep(a, k0, k1):
    """Separable convolution: kernel k0 along axis 0, k1 along axis 1 (odd lengths, zero padding)."""
    p0, p1 = len(k0) // 2, len(k1) // 2
    ap = np.pad(a, ((p0, p0), (0, 0)))
    b = sum(k0[i] * ap[i:i + a.shape[0]] for i in range(len(k0)))
    bp = np.pad(b, ((0, 0), (p1, p1)))
    return sum(k1[j] * bp[:, j:j + a.shape[1]] for j in range(len(k1)))


def local_quadratic(vals, mask, sig):
    """Value at each cell of a quadratic fitted by weighted least squares to the masked cells round it (Gaussian
    weights, sig cells): a smoother that keeps slopes and curvature, also at the mask's edge (Savitzky-Golay in 2D)."""
    r = int(3 * sig) + 1
    d = np.arange(-r, r + 1) / sig
    g = np.exp(-0.5 * d * d)
    pw = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2)]          # du^p dv^q, u along axis 0
    # moments in (u_c - u_k): the odd powers' sign flips the slope terms only, not the fitted value at the centre
    mom = {}
    for p_ in range(5):
        for q_ in range(5 - p_):
            mom[(p_, q_)] = conv_sep(mask, g * (-d) ** p_, g * (-d) ** q_)
    rhs = np.stack([conv_sep(vals * mask, g * (-d) ** p_, g * (-d) ** q_) for p_, q_ in pw], -1)
    A = np.stack([np.stack([mom[(p_ + s_, q_ + t_)] for s_, t_ in pw], -1) for p_, q_ in pw], -2)
    A = A + np.eye(6) * 1e-9
    ok = mask > 0
    out = np.zeros(vals.shape)
    out[ok] = np.linalg.solve(A[ok], rhs[ok][..., None])[..., 0, 0]
    return out


def belly_fit():
    """Below the belt the cloth rests on a smooth envelope of the skin, as over the vulva (crotch_fit): on a grid of
    rays from one point inside the belly (BELLY_O), the skin's distance blurred (BELLY_SIGMA, inside the region only)
    and lifted by the local excess of the skin over the blur, so it clears the skin everywhere; blended back to the
    skin as the weight fades (BELLY_Z, BELLY_X). The grid's own fine mesh (BELLY_STEP) joins the fit body; outside the
    region it lies on the skin. One origin, not chart P's per-row axis, which jumps up to 2 mm between rows."""
    o = Vector((0.0, torso_axis(BELLY_O_Z).y, BELLY_O_Z))
    ph = np.arange(-math.radians(70.0), math.radians(70.0) + 1e-9, BELLY_STEP)
    th = np.arange(-math.radians(45.0), math.radians(45.0) + 1e-9, BELLY_STEP)
    D = np.stack(np.broadcast_arrays(np.sin(ph)[None, :] * np.cos(th)[:, None],
                                     np.cos(ph)[None, :] * np.cos(th)[:, None], np.sin(th)[:, None] + 0 * ph[None, :]), -1)
    R = np.full(D.shape[:2], np.nan)
    Hp = np.full(D.shape, np.nan)
    for i in range(D.shape[0]):
        for j in range(D.shape[1]):
            loc, _, _, dist = bvh.ray_cast(o, Vector(D[i, j]), 0.4)
            if loc is not None:
                R[i, j], Hp[i, j] = dist, tuple(loc)

    # Only inside the leg opening: past the leg line the rays reach the thigh, where the distance jumps (up to 20 mm,
    # which the lift spread round). The front of the leg line in the front view: its half-width rises with height.
    front = sorted((q.z, abs(q.x)) for q in leg_dense if q.y > 0.0)
    lz = np.array([z for z, _ in front])
    lx = np.maximum.accumulate(np.array([x for _, x in front]))
    lkd = KDTree(len(leg_dense))
    for i, q in enumerate(leg_dense):
        lkd.insert(Vector((abs(q.x), q.y, q.z)), i)
    lkd.balance()

    def weight(p):
        w = (smoothstep(*BELLY_Z[:2], p[2]) * (1 - smoothstep(*BELLY_Z[2:], p[2]))
             * (1 - smoothstep(*BELLY_X, abs(p[0]))) * smoothstep(0.0, 0.03, p[1]))
        if w <= 0.0:
            return 0.0
        if p[2] < lz[-1] and abs(p[0]) > float(np.interp(p[2], lz, lx)):
            return 0.0                                       # on the thigh, outside the leg opening
        return w * smoothstep(*BELLY_EDGE, lkd.find(Vector((abs(p[0]), p[1], p[2])))[2])
    ok = np.isfinite(R)
    W = np.zeros(R.shape)
    for i, j in zip(*np.nonzero(ok)):
        W[i, j] = weight(Hp[i, j])
    M = ok & (W > 0)
    r_typ = float(np.median(R[M]))
    sig = BELLY_SIGMA / (r_typ * BELLY_STEP)
    Mw = np.maximum(blur2(M.astype(float), sig), 1e-6)

    def blur_m(a):
        return blur2(np.where(M, a, 0.0), sig) / Mw
    # The smooth skin: a local quadratic fit in a Gaussian window (sig) round each ray, over the region only. A plain
    # blur rode 0.7 mm over the belly's curve and up to 7 mm over the steep rise in ray length at the region's edge.
    base = local_quadratic(np.where(M, R, 0.0), M.astype(float), sig)
    excess = np.where(M, R - base, 0.0)
    lift = np.where(M, blur_m(max2(np.maximum(excess, 0.0), int(BELLY_LIFT_R * sig))), 0.0)
    env = np.where(M, np.maximum(base + lift, R), R)
    E = np.where(ok, R + W * (env - R), np.nan)
    verts, faces, vid = [], [], -np.ones(R.shape, np.int64)
    for i, j in zip(*np.nonzero(ok)):
        vid[i, j] = len(verts)
        verts.append(o + Vector(D[i, j]) * float(E[i, j]))
    for i in range(R.shape[0] - 1):
        for j in range(R.shape[1] - 1):
            q = vid[i:i + 2, j:j + 2]
            if (q < 0).any() or W[i:i + 2, j:j + 2].max() <= 0:
                continue
            # outward: rows go up (theta), columns go round to +x, so (j, j+1, up) winds toward the origin's view
            faces += [(q[0, 0], q[1, 0], q[0, 1]), (q[0, 1], q[1, 0], q[1, 1])]
    v0 = [verts[k] for k in faces[len(faces) // 2]]
    if (v0[1] - v0[0]).cross(v0[2] - v0[0]).dot(v0[0] - o) < 0:
        faces = [(a, c, b) for a, b, c in faces]
    up = (E - R)[M] / MM
    ex_mm = excess[M] / MM
    im = np.unravel_index(np.argmax(np.where(M, excess, -1.0)), R.shape)
    iu = np.unravel_index(np.argmax(np.where(M, E - R, -1.0)), R.shape)
    BELLY.update(excess_mm={"p5": round(float(np.percentile(ex_mm, 5)), 2), "p50": round(float(np.percentile(ex_mm, 50)), 2),
                            "p95": round(float(np.percentile(ex_mm, 95)), 2), "max": round(float(ex_mm.max()), 2),
                            "max_at": [round(float(c), 3) for c in Hp[im]]},
                 lift_mm_p50=round(float(np.percentile(lift[M], 50)) / MM, 2),
                 highest_at=[round(float(c), 3) for c in Hp[iu]])
    BELLY.update(sigma_cells=round(sig, 1), grid=list(R.shape), triangles=len(faces),
                 env_over_skin_mm={"p50": round(float(np.percentile(up, 50)), 2), "p95": round(float(np.percentile(up, 95)), 2),
                                   "max": round(float(up.max()), 2)})
    n0 = len(FIT_V)
    allv = list(FIT_V) + verts
    allf = list(BF) + [(a + n0, b + n0, c + n0) for a, b, c in faces]
    return BVHTree.FromPolygons(allv, allf, all_triangles=True)


BELLY = {}
if BELLY_FIT:
    fit_bvh = belly_fit()
print("OUT belly fit body", BELLY if BELLY_FIT else "off")

# =============================================================================== vertices
VERTS = []       # skin point per vertex
CH = []          # chart per vertex: "P", "R" or "J" (the junction: both)
CO = []          # chart coordinates (P: psi, h; R: alpha, beta; J: psi, h with h = Z_LOW)


def add_vertex(p, c=None):
    """A vertex on chart c's ray through p (on the skin), its coordinates kept inside the chart's domain."""
    if c is None:
        c = chart_of(p)[0]
    if c == "J":
        co = (chart_P(p)[0], Z_LOW)
    elif c == "P":
        psi, h = chart_P(p)
        co = (psi, max(h, Z_LOW + 1e-5))
    else:
        al_, be = chart_R(p)
        co = (min(max(al_, 1e-4), math.pi - 1e-4), max(be, 0.0))
    VERTS.append(hit("P" if c == "J" else c, *co)[0])
    CH.append(c)
    CO.append(co)
    return len(VERTS) - 1


def emb_in(chart, k):
    c, (a, b) = CH[k], CO[k]
    if c == "J":
        psi = a
        if chart == "P":
            return emb("P", psi, Z_LOW)
        return emb("R", 0.0 if psi > math.pi / 2 else math.pi, (math.pi - psi) if psi > math.pi / 2 else psi)
    assert c == chart, f"vertex {k} on chart {c} used in chart {chart}"
    return emb(c, a, b)


def chain(pts, spacing, first=None, last=None, chart=None, closed=False):
    """Vertex ids along a dense skin polyline resampled every ~spacing; first/last reuse existing vertices."""
    rs = resample_skin(pts, spacing, closed=closed)
    ids = []
    for j, p in enumerate(rs):
        if j == 0 and first is not None:
            ids.append(first)
        elif j == len(rs) - 1 and last is not None and not closed:
            ids.append(last)
        else:
            ids.append(add_vertex(p, chart))
    return ids


HELD = {}          # vertex id -> its place on the shape that cuts it: the relaxation leaves these where they are


def chain_held(pts, spacing, first=None, last=None, closed=False):
    """Vertex ids every ~spacing along an edge cut by a shape, each on chart P's ray through its point and held there."""
    src = pts + [pts[0]] if closed else pts
    n = max(6 if closed else 2, round(arc(src) / spacing))
    rs = ml.resample(src, n)
    if closed:
        rs = rs[:-1]
    ids = []
    for j, p in enumerate(rs):
        if j == 0 and first is not None:
            k = first
        elif j == len(rs) - 1 and last is not None and not closed:
            k = last
        else:
            k = add_vertex(p, "P")
        HELD[k] = p.copy()
        ids.append(k)
    return ids


def dense_P(psis, hs):
    return [hit("P", a, b)[0] for a, b in zip(psis, hs)]


v_bottom = add_vertex(neck_held[0], "P")
s_bottom = add_vertex(neck_held[-1], "P")
j_front_mid = add_vertex(hit("P", math.pi, Z_LOW)[0], "J")
j_back_mid = add_vertex(hit("P", 0.0, Z_LOW)[0], "J")
j_front_leg = add_vertex(cf, "J")
j_back_leg = add_vertex(cb, "J")

NECK = chain_held(neck_held, D_EDGE, first=v_bottom, last=s_bottom)
ARM = chain_held(arm_held, D_EDGE, closed=True)
CUT = []
LEG_P = chain(leg_P, D_EDGE, first=j_front_leg, last=j_back_leg, chart="P")
LEG_R = chain(leg_R, D_EDGE, first=j_back_leg, last=j_front_leg, chart="R")
hs = np.linspace(CO[v_bottom][1], Z_LOW, 400)
MID_F = chain(dense_P([math.pi] * len(hs), hs), 0.9 * D_IN, first=v_bottom, last=j_front_mid, chart="P")
hs = np.linspace(Z_LOW, CO[s_bottom][1], 400)
MID_B = chain(dense_P([0.0] * len(hs), hs), 0.9 * D_IN, first=j_back_mid, last=s_bottom, chart="P")
al = np.linspace(0.0, math.pi, 721)
MID_R = chain([hit("R", a, 0.0)[0] for a in al], 0.9 * D_IN, first=j_front_mid, last=j_back_mid, chart="R")
ps = np.linspace(math.pi, psi_f, 200)
JUN_F = chain(dense_P(ps, [Z_LOW] * len(ps)), 0.9 * D_IN, first=j_front_mid, last=j_front_leg, chart="J")
ps = np.linspace(psi_b, 0.0, 200)
JUN_B = chain(dense_P(ps, [Z_LOW] * len(ps)), 0.9 * D_IN, first=j_back_leg, last=j_back_mid, chart="J")
MIDLINE = set(MID_F) | set(MID_B) | set(MID_R)
for k in MIDLINE:                     # exactly on the midline rays (psi 0 or 180, beta 0)
    a, b = CO[k]
    if CH[k] == "R":
        CO[k] = (a, 0.0)
    else:
        CO[k] = (math.pi if a > math.pi / 2 else 0.0, b)
    VERTS[k] = hit("R" if CH[k] == "R" else "P", *CO[k])[0]
    VERTS[k].x = 0.0
OUTLINE = set(NECK) | set(ARM) | set(CUT) | set(LEG_P) | set(LEG_R)
FIXED = OUTLINE | MIDLINE | set(JUN_F) | set(JUN_B)

# Polygons per chart (vertex loops; the even-odd rule makes the armhole a hole in P).
POLY_P = [MID_F + JUN_F[1:] + LEG_P[1:] + JUN_B[1:] + MID_B[1:] + NECK[::-1][1:-1], ARM]
POLY_R = [MID_R + JUN_B[::-1][1:] + LEG_R[1:] + JUN_F[::-1][1:-1]]


def inside(pts, loops):
    """Even-odd point-in-polygon in a chart's 2D embedding: pts (N x 2), loops of (x, y)."""
    px, py = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    for loop in loops:
        q = np.array(loop)
        x0, y0 = q[:, 0], q[:, 1]
        x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
        for a0, b0, a1, b1 in zip(x0, y0, x1, y1):
            if b0 == b1:
                continue
            c = (b0 > py) != (b1 > py)
            xi = a0 + (py - b0) * (a1 - a0) / (b1 - b0)
            res ^= c & (px < xi)
    return res


loops_P = [[emb_in("P", k) for k in loop] for loop in POLY_P]
loops_R = [[emb_in("R", k) for k in loop] for loop in POLY_R]

# --- interior: Poisson-disk on the skin ------------------------------------------------------------
fixed_kd = KDTree(len(FIXED))
for i, k in enumerate(FIXED):
    fixed_kd.insert(VERTS[k], i)
fixed_kd.balance()


def candidates(chart, loops, a_rng, b_rng, da, db):
    A, B = np.meshgrid(np.arange(a_rng[0], a_rng[1], da), np.arange(b_rng[0], b_rng[1], db), indexing="ij")
    A = A.ravel() + (np.random.rand(A.size) - 0.5) * da
    B = B.ravel() + (np.random.rand(B.size) - 0.5) * db
    E = np.array([emb(chart, a, b) for a, b in zip(A, B)])
    keep = inside(E, loops)
    out = []
    for a, b in zip(A[keep], B[keep]):
        if chart == "P" and b <= Z_LOW + 0.5 * MM:
            continue
        p = hit(chart, float(a), float(b))[0]
        if fixed_kd.find(p)[2] >= 0.8 * D_IN:
            out.append((chart, float(a), float(b), p))
    return out


np.random.seed(7)
hP = [CO[k][1] if CH[k] != "J" else Z_LOW for loop in POLY_P for k in loop]
cand = candidates("P", loops_P, (0.0, math.pi), (Z_LOW, max(hP) + 0.002), 1.6 * MM / SP, 1.6 * MM)
cand += candidates("R", loops_R, (0.0, math.pi), (0.0, 1.0), 1.6 * MM / SR, 1.6 * MM / SR)
random.shuffle(cand)
cand.insert(0, ("P",) + chart_P(NIP_AT) + (to_skin(NIP_AT),))   # a vertex on the nipple's apex, so the dome's top is in
grid = {}
accepted = []


def spacing(p):
    """Poisson spacing: D_NIP over the nipple, D_IN elsewhere."""
    d = (Vector((abs(p.x), p.y, p.z)) - NIP_AT).length
    return D_NIP + (D_IN - D_NIP) * smoothstep(NIP_FINE[0], NIP_FINE[1], d)


for c, a, b, p in cand:
    g = (int(p.x // D_IN), int(p.y // D_IN), int(p.z // D_IN))
    rp = spacing(p)
    ok = True
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for q in grid.get((g[0] + dx, g[1] + dy, g[2] + dz), ()):
                    if (q - p).length < 0.5 * (rp + spacing(q)):
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            break
    if ok:
        grid.setdefault(g, []).append(p)
        accepted.append(add_vertex(p, c))
print(f"OUT outline: neck {len(NECK)}, armhole {len(ARM)}, cutout {len(CUT)}, leg {len(LEG_P)}+{len(LEG_R)}, midline {len(MIDLINE)}, "
      f"junction {len(JUN_F)}+{len(JUN_B)}; interior {len(accepted)} of {len(cand)} candidates "
      f"({time.time() - T0:.0f} s)")


# --- triangulate per chart ---------------------------------------------------------------------------
def triangulate(chart, polys, interior):
    ids = []
    for loop in polys:
        ids += [k for k in loop if k not in ids]
    ids += interior
    pos = {k: i for i, k in enumerate(ids)}
    coords = [Vector(emb_in(chart, k)) for k in ids]
    edges = []
    for loop in polys:
        for a, b in zip(loop, loop[1:] + loop[:1]):
            edges.append((pos[a], pos[b]))
    vo, eo, fo, ov, oe, of = delaunay_2d_cdt(coords, edges, [], 0, 1e-12, True)
    assert len(vo) == len(coords), f"chart {chart}: the outlines cross ({len(vo) - len(coords)} new vertices)"
    back = [ids[o[0]] for o in ov]
    loops = [[emb_in(chart, k) for k in loop] for loop in polys]
    cents = np.array([[sum(vo[i][0] for i in f) / len(f), sum(vo[i][1] for i in f) / len(f)] for f in fo])
    keep = inside(cents, loops)
    return [tuple(back[i] for i in f) for f, kp in zip(fo, keep) if kp]


if "dump" in OPT:
    Path(OPT["dump"]).write_text(json.dumps({"P": loops_P, "R": loops_R, "neck": [list(VERTS[k]) for k in NECK],
                                             "leg": [list(VERTS[k]) for k in LEG_P + LEG_R]}), encoding="utf-8")
int_P = [k for k in accepted if CH[k] == "P"]
int_R = [k for k in accepted if CH[k] == "R"]
TRI = triangulate("P", POLY_P, int_P) + triangulate("R", POLY_R, int_R)


def ray_of(k):
    c, (a, b) = CH[k], CO[k]
    return ray("P" if c == "J" else c, a, b)


def orient(tris):
    out = []
    for t in tris:
        nrm = (VERTS[t[1]] - VERTS[t[0]]).cross(VERTS[t[2]] - VERTS[t[0]])
        u = sum((ray_of(k)[1] for k in t), Vector())
        out.append(t if nrm.dot(u) > 0 else (t[0], t[2], t[1]))
    return out


TRI = orient(TRI)


def beautify(tris):
    bm = bmesh.new()
    bv = [bm.verts.new(VERTS[k]) for k in range(len(VERTS))]
    for t in tris:
        bm.faces.new([bv[k] for k in t])
    bm.verts.index_update()
    bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=bm.edges[:], use_restrict_tag=False, method="ANGLE")
    out = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return out


TRI = orient(beautify(TRI))

# --- even out along the skin ----------------------------------------------------------------------
for rnd in range(SMOOTH_ROUNDS):
    nb = {}
    for t in TRI:
        for a, b in zip(t, t[1:] + t[:1]):
            nb.setdefault(a, set()).add(b)
            nb.setdefault(b, set()).add(a)
    old = {}
    for k, ns in nb.items():
        if k in FIXED or (VERTS[k] - NIP_AT).length < NIP_FINE[1]:
            continue                       # (evening out a graded patch pushes its fine vertices apart)
        m = sum((VERTS[j] for j in ns), Vector()) / len(ns)
        if CH[k] == "P":
            psi, h = chart_P(m)
            h = max(h, Z_LOW + 0.5 * MM)
            co = (psi, h)
        else:
            al_, be = chart_R(m)
            co = (min(max(al_, 0.01), math.pi - 0.01), max(be, 0.002))
        old[k] = (VERTS[k], CO[k])
        VERTS[k], CO[k] = hit(CH[k], *co)[0], co
    bad = set()
    for t in TRI:
        nrm = (VERTS[t[1]] - VERTS[t[0]]).cross(VERTS[t[2]] - VERTS[t[0]])
        if nrm.dot(sum((ray_of(k)[1] for k in t), Vector())) <= 0:
            bad |= {k for k in t if k in old}
    for k in bad:
        VERTS[k], CO[k] = old[k]
    TRI = orient(beautify(TRI))
nL = len(VERTS)
print(f"OUT left shell: {nL} vertices, {len(TRI)} triangles ({time.time() - T0:.0f} s)")

# =============================================================================== relaxation (left half)
O = np.array([tuple(ray_of(k)[0]) for k in range(nL)])
U = np.array([tuple(ray_of(k)[1]) for k in range(nL)])
# v2: the zone is the whole front above Z_SPH (the bust's top to the neck), with one hull, so no seam is left between
# the two kinds of ray (v1's zone started at z 1.465 and left a pit on the sternum there, and its sideways fade put
# corners in the neckline).
# The front of the neck: chart P's fan from z 1.40 meets the throat almost along the skin (80 degrees up), so a move
# along it to bridge the hollow at the base of the throat would lift the cloth up the neck. There each vertex moves
# along a level ray from the neck's axis instead, and keeps OFF outside the hull of the body's section at its height
# (NECK_HULLS), so the neckline runs straight across the hollow: a bound edge under tension does. The first build's
# edge dipped 4 mm into it, a small V at the centre front (garment review, 2026-12-17).
NECK_SECTOR = math.radians(55)       # round the neck's axis from the front; past it a level ray grazes the shoulder's top
NECK_ZONE = [k for k in range(nL) if k not in HELD and VERTS[k].z > Z_SPH and abs(VERTS[k].x) < 0.08
             and math.atan2(abs(VERTS[k].x), VERTS[k].y - NECK_AXIS_Y) < NECK_SECTOR]
for k in NECK_ZONE:
    o_ = Vector((0.0, NECK_AXIS_Y, VERTS[k].z))
    U[k] = tuple((Vector((VERTS[k].x, VERTS[k].y, VERTS[k].z)) - o_).normalized())
    O[k] = tuple(o_)
NZ = np.zeros(nL, bool)
NZ[NECK_ZONE] = True
RAD = np.array([(VERTS[k] - Vector(O[k])).length for k in range(nL)]) + OFF
HM = np.zeros(nL, bool)
HM[list(HELD)] = True
for k, p in HELD.items():                 # on its own ray, where its shape cut the garment
    RAD[k] = float(np.dot(np.array(tuple(p)) - O[k], U[k]))
edges = set()
for t in TRI:
    for a, b in zip(t, t[1:] + t[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
mid = np.zeros(nL, bool)
mid[list(MIDLINE)] = True
# The right half mirrors the left: a midline vertex has each off-midline neighbour twice (it and its mirror; their
# x cancels and the midline rays have no x), so those edges count double for it.
wa = np.where(mid[E[:, 0]] & ~mid[E[:, 1]], 2.0, 1.0)   # weight of b in a's average
wb = np.where(mid[E[:, 1]] & ~mid[E[:, 0]], 2.0, 1.0)
aniso = np.ones(len(E))
for i, (a, b) in enumerate(E):
    if CH[a] == "R" or CH[b] == "R" or max(CO[a][1], CO[b][1]) > Z_SPH:
        continue
    d = VERTS[b] - VERTS[a]
    psi = 0.5 * (CO[a][0] + CO[b][0])
    vw = V_BACK + (1 - V_BACK) * smoothstep(math.radians(60), math.radians(120), psi)
    cz = (d.z / max(d.length, 1e-9)) ** 2
    aniso[i] = 1 - (1 - vw) * cz
wa, wb = wa * aniso, wb * aniso
deg = np.zeros(nL)
np.add.at(deg, E[:, 0], wa)
np.add.at(deg, E[:, 1], wb)
nbrs = [[] for _ in range(nL)]
for a, b in E:
    nbrs[a].append(b)
    nbrs[b].append(a)
OUTLINE_L = list(OUTLINE)
LEG_R_SET = set(LEG_R)


def edge_full(k, p):
    """1 where outline vertex k (at p) takes the full edge, 0 for the thin one between the thighs."""
    return smoothstep(THIN_Z[0], THIN_Z[1], p.z) if k in LEG_R_SET else 1.0


def edge_off(k):
    """The least offset of vertex k: EDGE_OFF (THIN_OFF between the thighs) near an edge, else OFF."""
    q, i, dq = okd.find(VERTS[k])
    if dq >= EDGE_ZONE:
        return OFF
    return THIN_OFF + edge_full(OUTLINE_L[i], q) * (EDGE_OFF - THIN_OFF)


okd = KDTree(len(OUTLINE_L))
for i, k in enumerate(OUTLINE_L):
    okd.insert(VERTS[k], i)
okd.balance()
tmin = np.array([max(edge_off(k),
                     OFF + NIP_LIFT * math.exp(-0.5 * ((VERTS[k] - NIP_AT).length / NIP_LIFT_R) ** 2))
                 for k in range(nL)])
smin = np.array([skin_min(VERTS[k]) for k in range(nL)])


def constrain(k):
    """Push vertex k out along its ray: tmin off the fit body, SKIN_MIN off the real skin. A held edge stays put."""
    if HM[k]:
        return
    # The step divides by the ray's cosine to the surface, floored at 0.5 and repeated: a floor of 0.2 in one step
    # overshot up to 5x where the ray grazes a steep face (the nipple's flank) and left the cloth ~1 mm high there.
    # A surface the ray runs along or toward (the thigh's wall across the groin crease, U.n < 0.3) can't be cleared
    # by moving out along the ray: pushing there ran the gusset's edge away down between the legs.
    for tree_, need in ((fit_bvh, tmin[k]), (bvh, smin[k])):
        for _ in range(4):
            p = Vector(O[k] + U[k] * RAD[k])
            loc, nrm, _, _ = tree_.find_nearest(p)
            dd = (p - loc).dot(nrm)
            cos_n = Vector(U[k]).dot(nrm)
            if dd >= need or cos_n < 0.3:
                break
            RAD[k] += min(0.003, (need - dd) / max(0.5, cos_n))


# The cleavage. A stretch top with a high neck lies on the hull of each horizontal section across the bust: it spans the
# valley between the breasts instead of following the sternum (close-fitting.md section 1, "Bridging a groove is
# right"; modelling.md, "Spanning the cleavage"). The membrane alone left the first run 26 mm inside the tape line at
# z 1.40. Each vertex in front between and round the breasts keeps OFF outside the fit body's section hull, by the Sock
# Hop top's hull_push (toplib.FrontHulls), weighted by CLEAVAGE_W. --cleavage=follow leaves the valley.
SPAN = OPT.get("cleavage", "span") == "span"
_BFA = np.array(BF)
_FE = np.unique(np.sort(np.vstack([_BFA[:, [0, 1]], _BFA[:, [1, 2]], _BFA[:, [2, 0]]]), axis=1), axis=0)
HULLS = tl.FrontHulls(np.array([tuple(v) for v in FIT_V]), _FE)


def cleavage_w(P):
    """1 in front between and round the breasts, 0 elsewhere (the Sock Hop top's weights)."""
    return (np.clip((P[:, 1] - 0.04) / 0.04, 0, 1) * np.clip((0.11 - np.abs(P[:, 0])) / 0.05, 0, 1)
            * np.clip((P[:, 2] - 1.29) / 0.03, 0, 1) * np.clip((1.455 - P[:, 2]) / 0.03, 0, 1))


NECK_HULLS = tl.FrontHulls(np.array([tuple(v) for v in FIT_V]), _FE, z0=1.38, z1=1.56, hc=NECK_AXIS_Y, xmax=0.10,
                           ymin=NECK_AXIS_Y)


def neck_w(P):
    """1 across the front above the bust, fading out toward the armholes."""
    ang = np.arctan2(np.abs(P[:, 0]), P[:, 1] - NECK_AXIS_Y)
    return np.clip((0.08 - np.abs(P[:, 0])) / 0.03, 0, 1) * np.clip((NECK_SECTOR - ang) / math.radians(20), 0, 1)


def neck_lift():
    """Level rays in NECK_ZONE: out to OFF past the section's hull."""
    P_ = O[NZ] + U[NZ] * RAD[NZ, None]
    mv = NECK_HULLS.push(P_, neck_w(P_), OFF)
    RAD[NZ] += np.linalg.norm(mv, axis=1)


def hull_lift():
    """Move each weighted vertex out along its ray until it lies OFF outside the section hull."""
    neck_lift()
    if not SPAN:
        return
    for _ in range(3):
        P_ = O + U * RAD[:, None]
        mv = HULLS.push(P_, cleavage_w(P_) * ~NZ * ~HM, OFF)
        need = np.linalg.norm(mv, axis=1)
        a = need > 1e-6
        if not a.any():
            return
        dirn = mv[a] / need[a, None]
        cos_ = np.maximum(0.5, np.einsum("ij,ij->i", U[a, :2], dirn))
        RAD[a] += need[a] / cos_


TRI_A = np.array(TRI)
# The neckline's binding (V, straps, back scoop) hugs the body like an elastic edge: it keeps its least offset off
# the skin and takes no membrane step. Free, it stood 18 mm off the sternum at the V's point and 14.5 mm off the
# spine at the scoop's bottom (2026-11-22) [mine].
free = np.ones(nL)
free[HM] = 0.0


def cloth_normals(P):
    """Area-weighted vertex normals of the left shell; the midline's lie in the mirror plane."""
    fn = np.cross(P[TRI_A[:, 1]] - P[TRI_A[:, 0]], P[TRI_A[:, 2]] - P[TRI_A[:, 0]])
    vn = np.zeros_like(P)
    for c in range(3):
        np.add.at(vn, TRI_A[:, c], fn)
    vn[mid, 0] = 0.0
    vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12
    return vn


# The membrane step moves each vertex along its ray by the normal part of its umbrella offset. Taking the offset's
# part along the ray let the tangential part through wherever the ray is slanted to the cloth: on the nipple (24 deg)
# it held the apex 0.4 mm over its constraint before any push.
Pp = O + U * RAD[:, None]
for it in range(ITERS):
    avg = np.zeros_like(Pp)
    np.add.at(avg, E[:, 0], Pp[E[:, 1]] * wa[:, None])
    np.add.at(avg, E[:, 1], Pp[E[:, 0]] * wb[:, None])
    avg /= deg[:, None]
    vn = cloth_normals(Pp)
    cos_u = np.einsum("ij,ij->i", U, vn)
    RAD += LAM * np.einsum("ij,ij->i", avg - Pp, vn) / np.maximum(0.7, cos_u) * free
    for k in range(nL):
        constrain(k)
    hull_lift()
    Pp = O + U * RAD[:, None]
for it in range(30):
    for k in range(nL):
        constrain(k)
    hull_lift()
print(f"OUT relaxed {ITERS} steps ({time.time() - T0:.0f} s)")


def full_shell():
    """Left shell positions mirrored to the right, midline shared: (verts, faces, mirror map)."""
    pos = [Vector(O[k] + U[k] * RAD[k]) for k in range(nL)]
    for k in MIDLINE:
        pos[k].x = 0.0
    mir = {}
    verts = list(pos)
    for k in range(nL):
        if k in MIDLINE:
            mir[k] = k
        else:
            mir[k] = len(verts)
            verts.append(Vector((-pos[k].x, pos[k].y, pos[k].z)))
    faces = list(TRI) + [tuple(mir[k] for k in reversed(t)) for t in TRI]
    return verts, faces, mir


# Body points still too close under the shell, along their own chart ray: push the faces over them out.
probe_rays = []
for real, fit in zip(BV, FIT_V):
    if not (0.90 < real.z < 1.58 and abs(real.x) < 0.22):
        continue
    for p, need in ((fit, POKE), (real, skin_min(real))):
        q = Vector((abs(p.x), p.y, p.z))
        c, a, b = chart_of(q)
        o, d = ray(c, a, b)
        if bvh.find_nearest(q)[1].dot(d) < 0.2:
            continue           # skin facing back along the ray (the thigh's wall across the groin crease) is beyond
        probe_rays.append((o, d, (q - o).length, need))            # the cloth, not under it
poke_rounds = []
held_poked = {}
for _ in range(10):
    verts, faces, mir = full_shell()
    inv = {v: k for k, v in mir.items()}
    tree = BVHTree.FromPolygons(verts, faces, all_triangles=True)
    shift = {}
    for o, d, r_p, need in probe_rays:
        h_ = tree.ray_cast(o, d, 0.6)
        if h_[0] is None or h_[3] < r_p - 0.015 or h_[3] >= r_p + need:
            continue
        for v in faces[h_[2]]:
            k = inv.get(v, v) if v >= nL else v
            shift[k] = max(shift.get(k, 0.0), r_p + need - h_[3] + 0.3 * MM)
    poke_rounds.append(len(shift))
    if not shift:
        break
    # Spread each push over POKE_SPREAD round it, so it lifts the cloth softly instead of standing one face up (a
    # 0.5 mm single-face push over the nipple's tip read as a point).
    cur = [Vector(O[k] + U[k] * RAD[k]) for k in range(nL)]
    kd_ = KDTree(nL)
    for k in range(nL):
        kd_.insert(cur[k], k)
    kd_.balance()
    spread = {}
    for j, amount in shift.items():
        for _, k, dist in kd_.find_range(cur[j], POKE_SPREAD):
            spread[k] = max(spread.get(k, 0.0), amount * (1 - smoothstep(0.0, POKE_SPREAD, dist)))
    for k, amount in spread.items():
        if HM[k]:
            held_poked[k] = max(held_poked.get(k, 0.0), amount)
        else:
            RAD[k] += amount
# The belt's cinch, after the pokes: the cloth under the band moves in CINCH along its normal (along its ray, divided by
# the ray's cosine to the cloth), easing back over CINCH_FADE, and never closer than CINCH_SKIN to the skin.
Pp = O + U * RAD[:, None]
vn_c = cloth_normals(Pp)
CINCH_AT = {}
for k in range(nL):
    z = Pp[k][2]
    w = smoothstep(BELT_Z[0] - CINCH_FADE, BELT_Z[0], z) * (1 - smoothstep(BELT_Z[1], BELT_Z[1] + CINCH_FADE, z))
    if w <= 0.0 or HM[k]:
        continue
    r0 = RAD[k]
    RAD[k] -= CINCH * w / max(0.7, float(U[k] @ vn_c[k]))
    for _ in range(4):
        p = Vector(O[k] + U[k] * RAD[k])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd >= CINCH_SKIN:
            break
        RAD[k] += (CINCH_SKIN - dd) / max(0.5, Vector(U[k]).dot(nrm))
    CINCH_AT[k] = (r0 - RAD[k], w)
verts, faces, mir = full_shell()
shell_left = verts[:nL]
band_ids = [k for k, (_, w) in CINCH_AT.items() if w >= 1.0]
band_offs = ml.skin_offsets([verts[k] for k in band_ids], bvh)
CINCH_INFO = {"vertices": len(CINCH_AT), "in_band": len(band_ids),
              "moved_mm": {"min": round(min(m for m, _ in CINCH_AT.values()) / MM, 2),
                           "max": round(max(m for m, _ in CINCH_AT.values()) / MM, 2)},
              "band_skin_offset_mm": {"min": round(float(band_offs.min()), 2),
                                      "median": round(float(np.median(band_offs)), 2),
                                      "max": round(float(band_offs.max()), 2)}}
print("OUT belt cinch", CINCH_INFO)

# =============================================================================== turned edges
nS = len(verts)
vn = [Vector() for _ in verts]
for f in faces:
    nrm = (verts[f[1]] - verts[f[0]]).cross(verts[f[2]] - verts[f[0]])
    for v in f:
        vn[v] += nrm
vn = [n.normalized() for n in vn]
shell_tree = BVHTree.FromPolygons(verts, faces, all_triangles=True)
directed = set()
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        directed.add((a, b))
bverts = [mir[k] for k in OUTLINE] + list(OUTLINE)
bkd = KDTree(len(bverts))
for i, v in enumerate(bverts):
    bkd.insert(verts[v], i)
bkd.balance()


def edge_inward(a, b, n):
    if (a, b) in directed:
        return n.cross(verts[b] - verts[a]).normalized()
    assert (b, a) in directed, f"{a}-{b} is not a shell edge"
    return n.cross(verts[a] - verts[b]).normalized()


LV = list(verts[:nL])          # left vertices (shell, then rings), in the left numbering
ring = {}
depth_used = []
r_used = []


def rings_for(ch, closed):
    for idx, e in enumerate(ch):
        if e in ring:
            continue
        if closed:
            prev, nxt = ch[idx - 1], ch[(idx + 1) % len(ch)]
        else:
            prev = ch[idx - 1] if idx > 0 else mir[ch[1]]
            nxt = ch[idx + 1] if idx < len(ch) - 1 else mir[ch[-2]]
        p, n = verts[e], vn[e]
        inward = edge_inward(prev, e, n) + edge_inward(e, nxt, n)
        inward = (inward - n * inward.dot(n)).normalized()
        beyond = -inward
        width = 1.0
        for q, _, _ in bkd.find_range(p, 0.022):
            dq = q - p
            if dq.length > 1.5 * MM and dq.dot(inward) > 0.6 * dq.length:
                width = min(width, dq.length)
        depth = min(TURN_DEPTH, 0.45 * width)
        depth_used.append(depth)
        r_e = THIN_R + edge_full(e, p) * (R_TURN - THIN_R)
        r_used.append(r_e)
        c0 = p - n * r_e
        pts = [c0 + (n * math.sin(math.radians(a)) + beyond * math.cos(math.radians(a))) * r_e for a in TURN_ANGLES]
        for frac in (0.5, 1.0):               # two segments, so the facing follows curved cloth
            loc, nrm, _, _ = shell_tree.find_nearest(p + inward * depth * frac)
            if nrm.dot(n) < 0:
                nrm = -nrm
            pts.append(loc - nrm * 2 * r_e)
        if e in MIDLINE:
            for q in pts:
                q.x = 0.0
        ids = []
        for q in pts:
            LV.append(q)
            ids.append(len(LV) - 1)
        ring[e] = ids


CHAINS = [(NECK, False), (ARM, True), (LEG_P + LEG_R[1:-1], True)]
for ch, closed in CHAINS:
    rings_for(ch, closed)
ring_mid = {i for e in (v_bottom, s_bottom) for i in ring[e]}
left_faces = [tuple(t) for t in TRI]
left_tags = [REGION["shell"]] * len(TRI)
for ch, closed in CHAINS:
    pairs = list(zip(ch, ch[1:])) + ([(ch[-1], ch[0])] if closed else [])
    for a, b in pairs:
        ra, rb = [a] + ring[a], [b] + ring[b]
        fwd = (a, b) in directed
        for k in range(len(ra) - 1):
            left_faces.append((rb[k], ra[k], ra[k + 1], rb[k + 1]) if fwd else (ra[k], rb[k], rb[k + 1], ra[k + 1]))
            left_tags.append(REGION["rim"] if k < len(TURN_ANGLES) else REGION["facing"])
# The binding band: shell triangles within the facing's depth of an edge.
for i, t in enumerate(TRI):
    cen = sum((verts[k] for k in t), Vector()) / 3
    if bkd.find(cen)[2] < TURN_DEPTH:
        left_tags[i] = REGION["band"]

# =============================================================================== the whole piece (left first)
MIDSET = set(MIDLINE) | ring_mid
part = ml.Part()
full_index = {}
allv = []
for k, p in enumerate(LV):
    full_index[k] = len(allv)
    allv.append(p)
right_index = {}
for k, p in enumerate(LV):
    if k in MIDSET:
        right_index[k] = full_index[k]
    else:
        right_index[k] = len(allv)
        allv.append(Vector((-p.x, p.y, p.z)))
faces_out = [tuple(full_index[k] for k in f) for f in left_faces]
faces_out += [tuple(right_index[k] for k in reversed(f)) for f in left_faces]
part.add(allv, faces_out, left_tags + left_tags)
n_left = len(left_faces)
bad = []
for f in range(n_left):
    a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
    if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
        bad.append(f)
assert not bad, f"{len(bad)} right faces don't mirror the left"
for coll_name in ("CW_SuitTop",):
    if bpy.data.collections.get(coll_name) is None:
        c_ = bpy.data.collections.new(coll_name)
        bpy.context.scene.collection.children.link(c_)
obj, tris = ml.make_object("CW_SuitTop", part, "CW_SuitTop", "CW_SuitTop", tag_attr="CW_Region")
obj["cw_stage"] = "3"

# =============================================================================== checks
meshes = {"CW_SuitTop": ml.world_mesh(obj, triangles=True)}
own, _ = ml.crossings(meshes)
shell_offs = ml.skin_offsets(shell_left, bvh)
facing_pts = [LV[ring[e][-1]] for e in ring]
rim_pts = [LV[i] for e in ring for i in ring[e][:-1]]
facing_offs = ml.skin_offsets(facing_pts, bvh)
rim_offs = ml.skin_offsets(rim_pts, bvh)
lo = ml.skin_offsets(verts, bvh)
thin = int(sum(o_ * MM < skin_min(v_) - 0.01 * MM for o_, v_ in zip(lo, verts)))   # under its own least offset
on_nipple = int(sum(o_ < 1.0 and skin_min(v_) < SKIN_MIN for o_, v_ in zip(lo, verts)))
# Coverage: body points the shell should cover, inside it, along their rays (after the pokes).
through = 0
for o, d, r_p, _ in probe_rays:
    h_ = shell_tree.ray_cast(o, d, 0.6)
    if h_[0] is not None and r_p - 0.015 <= h_[3] < r_p:
        through += 1


def zr(ids):
    zs = [verts[k].z for k in ids]
    return round(min(zs), 4), round(max(zs), 4)


info = {
    "triangles": tris,
    "vertices": len(part.verts),
    "left_shell_triangles": len(TRI),
    "self_crossings": own["CW_SuitTop"],
    "shell_skin_offset_mm": {"min": round(float(shell_offs.min()), 2), "p5": round(float(np.percentile(shell_offs, 5)), 2),
                             "median": round(float(np.median(shell_offs)), 2),
                             "p95": round(float(np.percentile(shell_offs, 95)), 2),
                             "max": round(float(shell_offs.max()), 2)},
    "vertices_under_their_least_offset": thin,
    "nipple_vertices_under_1mm": on_nipple,
    "facing_skin_offset_min_mm": round(float(facing_offs.min()), 2),
    # the facing's spread and its closest points (x, y, z mm), for the edge thickness (2026-11-23)
    "facing_skin_offset_mm": {k_: round(float(np.percentile(facing_offs, q_)), 2) for k_, q_ in (("p1", 1), ("p5", 5), ("median", 50))},
    "facing_under_1_5mm_at": [[round(c_ * 1000) for c_ in facing_pts[i_]] for i_ in np.argsort(facing_offs)[:8] if facing_offs[i_] < 1.5],
    "rim_skin_offset_min_mm": round(float(rim_offs.min()), 2),
    "turn_depth_mm": {"min": round(min(depth_used) / MM, 2), "max": round(max(depth_used) / MM, 2)},
    "edge_mm": {"thin_z": list(THIN_Z), "min": round(2 * min(r_used) / MM, 2), "max": round(2 * max(r_used) / MM, 2),
                "thin_vertices": sum(1 for r in r_used if r < R_TURN - 1e-6)},
    "pokes_per_round": poke_rounds,
    "crotch_fit": CROTCH,
    "belt_cinch": CINCH_INFO,
    "body_points_through_shell": through,
    "landmarks": {
        "neck_front_z": round(verts[v_bottom].z, 4),
        "neck_back_z": round(verts[s_bottom].z, 4),
        "neck_z": zr(NECK),
        "armhole_z": zr(ARM),
        "leg_line_z": zr(LEG_P + LEG_R),
        "leg_crossings_psi_deg": [round(math.degrees(psi_f), 1), round(math.degrees(psi_b), 1)],
        "gusset_ridge": {f"{y:+.3f}": {"lip_mm": round(l / MM, 1), "edge_mm": round(xe / MM, 1), "z": round(z0, 4)}
                         for y, (l, xe, z0) in sorted(RIDGE.items())},
        "groin_crease": {f"{y:+.3f}": {"crease_x_mm": round(c.x / MM, 1), "crease_z": round(c.z, 4),
                                       "edge_x_mm": round(e.x / MM, 1)} for y, (c, e, _) in sorted(CREASE.items())},    },
    "keys": {"leg": [[round(c, 4) for c in p] for p in leg_key_pts]},
    "openings": {"shapes": {"neck_oval": {"cy": NECK_CY, "zr": NECK_ZR, "a": NECK_A, "b": NECK_B,
                                          "lean_deg": round(math.degrees(NECK_LEAN), 1)},
                            "armhole_plane": {"x0": ARM_X0, "z0": ARM_Z0, "dz": ARM_DZ, "dy": ARM_DY},
                            "window": {"zb": WIN_ZB, "zt": WIN_ZT, "xf": WIN_XF, "xb": WIN_XB, "lean": WIN_LEAN,
                                       "r": WIN_R}},
                 "built_edges_off_their_shapes": opening_errors([verts[k] for k in NECK], [verts[k] for k in ARM],
                                                                [verts[k] for k in CUT]),
                 "edge_off_skin_mm": {n_: [round(float(min(ml.skin_offsets([verts[k] for k in ch_], bvh))), 2),
                                           round(float(max(ml.skin_offsets([verts[k] for k in ch_], bvh))), 2)]
                                      for n_, ch_ in (("neck", NECK), ("armhole", ARM))},
                 "held_vertices_a_body_point_wanted_moved": len(held_poked),
                 "held_poke_max_mm": round(max(held_poked.values(), default=0.0) / MM, 2)},
}
me = obj.data
me.calc_loop_triangles()
tag = me.attributes.get("CW_Region")
Vw, Tw = meshes["CW_SuitTop"]
tr = BVHTree.FromPolygons(Vw, Tw, all_triangles=True)
sets = ml.keyed(Vw, Tw)
where = []
for a_, b_ in [(a_, b_) for a_, b_ in tr.overlap(tr) if a_ < b_ and not (sets[a_] & sets[b_])][:12]:
    pa, pb = me.loop_triangles[a_].polygon_index, me.loop_triangles[b_].polygon_index
    cp = sum((Vw[i] for i in Tw[a_]), Vector()) / 3
    where.append([tag.data[pa].value, tag.data[pb].value, [round(c, 4) for c in cp]])
info["crossings_where"] = where
nip = Vector((abs(NIP_AT[0]), NIP_AT[1], NIP_AT[2]))
c_, a_, b_ = chart_of(nip)
o_, d_ = ray(c_, a_, b_)
h_ = shell_tree.ray_cast(o_, d_, 0.6)
around = []
for dpsi in (-0.12, 0.12):
    for dh in (-0.02, 0.02):
        o2, d2 = ray(c_, a_ + dpsi, b_ + dh)
        hs_ = shell_tree.ray_cast(o2, d2, 0.6)
        bs_ = bvh.ray_cast(o2, d2, 0.6)
        if hs_[0] is not None and bs_[0] is not None:
            around.append((hs_[3] - bs_[3]) / MM)
hf = fit_bvh.ray_cast(o_, d_, 0.6)
prof = {}
pa, ha = NIP["apex"]
for axis_name, (dpa, dha) in (("across", (1.0 / NIP["r_t"], 0.0)), ("down", (0.0, -1.0))):
    row, rr, rf = [], [], []
    for dmm in range(-20, 21, 4):
        a2, b2 = pa + dpa * dmm * MM, ha + dha * dmm * MM
        o2, d2 = NIP["ray"](a2, b2)
        bl = NIP["grid_at"](NIP["blur"], a2, b2)
        hs_ = shell_tree.ray_cast(o2, d2, 0.6)
        row.append(round((hs_[3] - bl) / MM - OFF / MM, 2) if hs_[0] else None)
        rr.append(round((bvh.ray_cast(o2, d2, 0.6)[3] - bl) / MM, 2))
        rf.append(round((fit_bvh.ray_cast(o2, d2, 0.6)[3] - bl) / MM, 2))
    prof[axis_name] = row
    prof[axis_name + " real skin"] = rr
    prof[axis_name + " fit body"] = rf
info["nipple_cloth_rise_mm_every_4mm"] = prof
info["nipple"] = {"relief_mm": round(NIP_RELIEF / MM, 2), "at": [round(c, 4) for c in nip],
                  "cloth_over_fit_at_tip_mm": round((h_[3] - hf[3]) / MM, 2) if h_[0] is not None else None,
                  "dome_mm": round(NIP_DOME_H / MM, 2), "pressed_in_mm": round(NIP_MAXMOVE / MM, 2),
                  "cloth_off_tip_mm": round((h_[3] - (nip - o_).length) / MM, 2) if h_[0] is not None else None,
                  "cloth_off_skin_around_mm": [round(v, 2) for v in around]}
# The outline chains of the left half (final shell positions), for the piping (create_harlequin_motley_details.py).
_out = ROOT / ("reference/game/workbench/build-crosswind/bodysuit-outline" + ("-membrane" if MEMBRANE else "") + ".json")
_out.parent.mkdir(parents=True, exist_ok=True)
_out.write_text(json.dumps({"neck": [list(verts[k]) for k in NECK],
                            "arm": [list(verts[k]) for k in ARM], "cut": [list(verts[k]) for k in CUT],
                            "leg": [list(verts[k]) for k in LEG_P + LEG_R[1:-1]]}), encoding="utf-8")
REVIEW.parent.mkdir(parents=True, exist_ok=True)
REVIEW.write_text(json.dumps(info, indent=1), encoding="utf-8")
print(f"OUT tris {tris} (left shell {len(TRI)}), verts {len(part.verts)}; no cap")
print(f"OUT self crossings {own}; where (regions, at) {where}")
print(f"OUT shell skin offset mm {info['shell_skin_offset_mm']}; {thin} vertices under their least offset ({on_nipple} on the nipples under 1 mm, least {NIP_MIN / MM} mm); facing min "
      f"{info['facing_skin_offset_min_mm']} rim min {info['rim_skin_offset_min_mm']}; turn depth {info['turn_depth_mm']}")
print(f"OUT pokes per round {poke_rounds}; body points through the shell {through}; nipple {info['nipple']}")
print("OUT nipple rise (cloth over the smooth breast + OFF, -20..20 mm)", info["nipple_cloth_rise_mm_every_4mm"])
print("OUT landmarks", json.dumps(info["landmarks"]))
print("OUT keys", json.dumps(info["keys"]))
print("OUT openings", json.dumps(info["openings"]))
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
