"""Tangerine Tide tee for HUM_F (rest pose), clay: the Y2K tee's GENERATOR rerun with new design numbers. Forked from
tools/create_y2k_tee.py (unchanged); that file's header has the method. No surgery on any finished mesh: every ring is
drawn before the surface is made and the shell is relaxed over a fit body exactly as there (toplib.FitBody, toplib.relax).
Pass 2 (2026-12-12, the user chose this tee): the fresh-eyes faults fixed in the settings and the method.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-tee-y2k.blend --python-exit-code 1
      --python tools/create_tangerine_tide_tee_gen.py -- [--save] [--iters=900] [--v=144.77] [--density=1.0]
          [--dump=<npz>] [--ref=<npz>] [--surface=<npz>] [--report=projects/tangerine-tide-clothes/review/tee-y2k/tee-gen-build.json]
  --dump writes the outer shell (vertices, quads) to an .npz; --ref measures this shell against such a dump (the dense
  surface: build once with --density=1.6 --dump=..., then the shipped density with --ref=...).

Kept from the Y2K generator: the fit body (PN triangles, Taubin fairing, the nipple capped and the bust's corner rounded,
head B's neck joined on), the membrane and its bridging length, the shoulder seam on the plane y = SHOULDER_Y, the
armhole drawn on its tilted plane down to the underarm point, the sleeve hem ring (radius FFT-smoothed), one connected
half shell of Coons panels (front, back, sleeve) welded on the seams, mirrored.
Changed (each number below carries its source):
- THE TAPE BODY. The fit body's torso is filled out to the tape-measure line before the cloth is relaxed over it: every
  level section to its convex hull (the arms left out), so the knit spans the spine furrow, blade to blade, the belly's
  midline and the sternum between the breasts; the belly's relief smoothed vertically (a closing, the front only); and
  at the centre back the profile from the shoulder blades down to the waistband's top drawn to its straight tape (an
  upper hull), the cloth allowed to dip at most DIP under it. The sides keep the waist's outline. (Pass 1 pushed the
  cloth out of a hull only inside hand-drawn zones; their edges made the ledges and steps the review found.)
- the neck is the tee's own edge, no neckband: a neck RING with a narrow deep V in front (a straight line in the front
  view), then one smooth curve over the shoulder to the round back neck: its height a C1 Hermite curve in the angle
  round the neck, highest at the shoulder seam with a level tangent, and every point found along a ray from the neck's
  axis (pass 1 searched along y, which grazes the side of the neck and made the notch and horn there);
- the hem is a level RING at z 116.9 cm above the sole, 10 mm inside the waistband, no waves and no bead;
- the body's rows are level from the hem to z 134.4 cm (their heights held in the relaxation), with exact rings at
  z 117.9 (the skirt's waistband top) and 120.0 (the painted hem band's top), so the painted stripes and bands sit on
  level rows;
- the fit under the bust: the bridging length stays 75 mm down to the underbust and eases to 30 mm over z 134-124;
- no nipple outline (FitBody outline=None): the cap only;
- sleeves: the MD tee's length, 5 mm off the arm at the hem, a shorter bridging length so they follow the arm;
- thickness: the whole shell gets an inner layer 2 mm under it, closed at every edge by the generator's rolled rim
  (toplib.turned_edge's 0.36 / 0.32 / 0.77 rim profile);
- TT_NeckDist (POINT float): each vertex's distance from the neck edge along the outer surface, mm, for the texture.
Stripes and bands are texture, not mesh. No weights, no UVs.
"""
import heapq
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
import toplib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", "projects/tangerine-tide-clothes/review/tee-y2k/tee-gen-build.json"))
REPORT = REPORT if REPORT.is_absolute() else ROOT / REPORT
ITERS = int(OPT.get("iters", 900))
MM = ml.MM
COLL, MAT, ATTR, NAME = "TT_ClothesItem", "TT_TeeY2K", "TT_Region", "TT_TeeY2K"
TAGS = dict(front=60, back=61, sleeve=62, inner=64, rim=65)
BODY = "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / tl.HEAD_B
SOLE = -0.00676              # the body's sole (world z), as tools/render_tangerine_tide_md_tee.py


def W(cm):
    """World z of a height in cm above the sole."""
    return SOLE + cm / 100


# ------------------------------------------------------------------------------------------------ design [source]
OFF = 4.0 * MM               # cloth (outer face) off the fit body: Y2K [source]
T = 2.0 * MM                 # thickness: pieces.json tee_body/tee_sleeves 2 layers, 2 mm [source]
BRIDGE = 75 * MM             # bridging on the chest, back, and from the bust down to the underbust: Y2K's BRIDGE [source]
L_WAIST = 30 * MM            # below the underbust: modelling.md, "30 mm follows the body" [source]
Z_UB0, Z_UB1 = W(134.0), W(124.0)            # L eases from BRIDGE to L_WAIST over these heights [mine]; pass 1's 3 cm
#                                              ramp (131-128) made a step across the back
# (pass 1's BRIDGE_FRONT, the Sock Hop top's 200 mm across the cleavage, is gone: the tape body spans the cleavage itself,
#  and the long bridge there let the cloth under the V point sag back into a groove)
L_TUCK = 15 * MM             # under the waistband, pressed to the body [mine]
L_SLEEVE = 22 * MM           # the sleeve follows the arm down its slope (Y2K 60, pass 2 35 still stood out as tubes) [mine]
# The neck ring. Back and side: the Y2K ring's heights (its band top at the base of the neck: 141 mm across, the MD tee
# 142) [source]. Front: a V, a straight line in the front view at V_HALF to the vertical [source: the MD tee's V, about
# 33 degrees, tee-construction.md], straight round to the side of the neck, then levelling off over the shoulder (pass 3). The point is set so the band painted 20 mm inside the edge has its lower point at
# z 143.5 (pieces.json v_band_lower_point) [source], measured by render_tangerine_tide_tee_gen.py.
# pass 3: the V's sides straight in the front view round to the side of the neck; the turn over the shoulder is the
# last PHI_TURN of angle round the neck before the shoulder seam [mine: about 20 mm of edge]; the back neck BACK_DROP under
# the side-neck points at the centre back [source: the MD draft, tee-construction.md, back neck 20 mm deep]
PHI_TURN = math.radians(float(OPT.get("phiturn", 16.0)))  # the turn at the neck point, about 18 mm radius in the front view
BACK_DROP = 0.020
ZV = W(float(OPT.get("v", 144.77)))
V_HALF = math.radians(33.0)
SHOULDER_Y = -0.034          # the shoulder seam's plane: Y2K [source]
TIP_X = 0.162                # shoulder point on the shoulder's edge: tee-construction.md (x 162) [source]
UNDER = Vector((0.150, -0.028, 1.396))  # Y2K's underarm point, 13 mm under HUM_F's armpit [source]
Z_HEM, Z_TUCK, Z_BAND, Z_LT = W(116.9), W(117.9), W(120.0), W(134.4)   # hem 10 mm inside the band (the coordinator,
#                                       pass 2), waistband top (pieces.json), hem band top (pieces.json); the level rows
#                                       end 7 mm over stripe 1's top 133.7 [mine]
HEM_SIDE_Y = 0.024           # the side seam meets the hem on the hip's widest line [measured at z 115.9]
# sleeve hem along the arm's axis from Shoulder_L: the MD tee's targets, 100 mm on top, 112 under (render_tangerine_tide_md_tee)
S_TOP, S_BOT = 0.100, 0.112
SLEEVE_GAP = 5.0 * MM        # off the arm at the sleeve hem: the coordinator's 5 mm (pass 2; tee-construction.md 7.5)
ROUND = 12 * MM              # Y2K [source]
FAIR = 20                    # Y2K [source]
OFF_TUCK = 3.5 * MM          # under the waistband, ramping to OFF over z 118.2-119.5: margin under the 4.5 mm cap [mine]
Z_TK0, Z_TK1 = W(119.5), W(118.2)            # the tuck's ramp [mine]; pass 1 ramped over 121-118.5
VERT_W = 0.35                # below the underbust, edges up the body weigh 0.35 of those round it, so the knit follows the waist
#                              in at the sides instead of bridging it: the Aerobics leotard's back (handbook 2026-11-22) [source]
# the tape body [all mine]: hulls full to z 146 (150 at the back), fading out over 4 cm above (the neck and shoulder tops
# keep the fit body); the
# arms left out of the sections (|x| under 0.20 up to the armpit, 0.14 above); the belly's closing 50 mm tall below
# z 130.5; the centre back's straight tape from the waistband's top (117.9) to z 144, the cloth dipping at most DIP
DIP = 4.0 * MM
DIP_F = 1.0 * MM
BELLY_WIN = 50 * MM

DEN = float(OPT.get("density", 1.0))
NFN, NFS, NBN = round(22 * DEN), round(14 * DEN), round(18 * DEN)   # neckline front (the V), shoulder, neckline back
JF, JB = round(26 * DEN), round(24 * DEN)                           # front armhole, back armhole (rows)
NS = round(14 * DEN)                                                 # sleeve rows
NF, NB = NFN + NFS, NBN + NFS


def level_rows():
    """Row heights from the hem to Z_LT: exact rings at Z_TUCK and Z_BAND; in the stripe zone 8 mm apart on average,
    closing from about 11 mm at the band to about 5 mm at Z_LT, so the rows meet the panels' rows above (3 mm at the
    centre front, 6 to 7 at the sides and back) without a jump in spacing: the relaxation's stiffness goes with the
    spacing, and the jump from 8 to 3 mm creased the cloth along Z_LT at the sternum [mine]."""
    zs = [Z_HEM]
    for z0, z1, n in ((Z_HEM, Z_TUCK, max(2, round(2 * DEN))), (Z_TUCK, Z_BAND, max(2, round(3 * DEN)))):
        zs += [z0 + (z1 - z0) * (i + 1) / n for i in range(n)]
    n = round(18 * DEN)
    s = np.linspace(9.0, 5.0, n)               # relative spacings, scaled to fill Z_BAND .. Z_LT exactly (pass 4: 11 to 5 before; the
    #                                            rows near the hem graded more gently: banding; 5 kept under the bust) [mine]
    zs += list(Z_BAND + (Z_LT - Z_BAND) * np.cumsum(s) / s.sum())
    return zs


LEVELS = level_rows()
NL = len(LEVELS) - 1                       # level rows above the hem
JU = NL + round(8 * DEN)                   # side seam rows: the level rows, then on to the underarm
RF, RB = JU + JF, JU + JB


def lerp(a, b, t):
    return a + (b - a) * t


def sstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ================================================================================================ the smooth fit body
body = bpy.data.objects[BODY]
FB = tl.FitBody(body, head=tl.grab_head(HEAD), z=(1.10, 1.615), round_=ROUND, passes=FAIR, outline=None)
SKIN, nip = FB.SKIN, FB.nip
for sunk, stood in FB.rounded:
    print("OUT breast rounded: sank at most mm %.2f, stood out %.2f" % (sunk * 1000, stood * 1000))
print("OUT fairing moved the fit body mm p1 %.2f p99 %.2f" % (np.percentile(FB.moved, 1), np.percentile(FB.moved, 99)))
NIP = Vector(nip[0])


# ------------------------------------------------------------------------------------------------ the tape body
def hull_radii(q, yc, A):
    """Radii of the convex hull of 2D points q along rays from (0, yc) at angles A (0 = +y, 90 = +x)."""
    H = np.array(ml.hull2d(q))
    P0, P1 = H, np.roll(H, -1, axis=0)
    d = np.c_[np.sin(A), np.cos(A)]
    o = np.array([0.0, yc])
    ex, ey = (P1 - P0)[:, 0], (P1 - P0)[:, 1]
    den = d[:, :1] * ey[None] - d[:, 1:] * ex[None]
    den = np.where(np.abs(den) < 1e-12, np.nan, den)
    t = ((P0[:, 0] - o[0])[None] * ey[None] - (P0[:, 1] - o[1])[None] * ex[None]) / den
    s = ((P0[:, 0] - o[0])[None] * d[:, 1:] - (P0[:, 1] - o[1])[None] * d[:, :1]) / den
    ok = (t > 0) & (s >= -1e-9) & (s <= 1 + 1e-9)
    return np.nanmax(np.where(ok, t, np.nan), axis=1)


def xlim(z):
    return np.interp(z, [1.385, 1.40], [0.20, 0.14])


def under(g, dip):
    """How far out to fill a body g under its tape, the cloth left at most dip under the tape: g - dip(1 - e^(-g/dip)), 0
    where the body touches the tape and g - dip far from it. A smooth max: max(0, g - dip) put a slope break where the
    body crossed the line dip under the tape (the dent at the sternum, z 133 cm) [mine]."""
    g = np.maximum(g, 0)
    return g - dip * (1 - np.exp(-g / dip))


def tape_body(PF, E):
    """The fit body filled out to the tape line (see the header). Moves vertices out only, so it holds the fit body."""
    ZS = np.arange(1.102, 1.552, 0.002)
    A = np.radians(np.arange(0.0, 360.0, 1.0))
    pa, pb = PF[E[:, 0]], PF[E[:, 1]]
    RH = np.zeros((len(ZS), len(A)))
    YCZ = np.zeros(len(ZS))
    for j, z in enumerate(ZS):
        m = (pa[:, 2] - z) * (pb[:, 2] - z) < 0
        t = (z - pa[m, 2]) / (pb[m, 2] - pa[m, 2])
        q = (pa[m] + (pb[m] - pa[m]) * t[:, None])[:, :2]
        q = q[np.abs(q[:, 0]) < xlim(z)]
        mid = q[np.abs(q[:, 0]) < 0.02]
        YCZ[j] = (mid[:, 1].max() + mid[:, 1].min()) / 2
    YCZ = np.convolve(np.pad(YCZ, 5, mode="edge"), np.ones(11) / 11, mode="valid")    # the centre moves smoothly
    for j, z in enumerate(ZS):
        m = (pa[:, 2] - z) * (pb[:, 2] - z) < 0
        t = (z - pa[m, 2]) / (pb[m, 2] - pa[m, 2])
        q = (pa[m] + (pb[m] - pa[m]) * t[:, None])[:, :2]
        q = q[np.abs(q[:, 0]) < xlim(z)]
        r = hull_radii(q, YCZ[j], A)
        bad = np.isnan(r)
        if bad.any():
            r[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), r[~bad], period=len(A))
        RH[j] = r
    th = np.degrees(A)
    RH0 = RH.copy()
    tf = np.minimum(th, 360 - th)                     # 0 at the front, 180 at the back
    # the belly: a closing (dilate then erode) of each front column, 50 mm tall, below z 130.5 [mine]
    zb = (ZS >= 1.13) & (ZS <= W(130.5))
    n = int(round(BELLY_WIN / 0.002)) | 1
    h = n // 2
    for k in np.flatnonzero(tf < 75):
        c = math.cos(A[k])                            # in y, not r: the section's middle moves forward with the bust
        col = YCZ[zb] + c * RH[zb, k]
        pad = np.pad(col, h, mode="edge")
        dil = np.array([pad[i:i + n].max() for i in range(len(col))])
        pad = np.pad(dil, h, mode="edge")
        clo = np.array([pad[i:i + n].min() for i in range(len(col))])
        g = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2)
        clo = np.convolve(np.pad(clo, 9, mode="edge"), g / g.sum(), mode="valid")
        w = float(np.clip((75 - tf[k]) / 25, 0, 1))
        top = sstep((W(130.5) - ZS[zb]) / 0.015)      # nothing at the underbust, all of it 15 mm lower
        RH[zb, k] = (col + w * top * np.maximum(0, clo - col) - YCZ[zb]) / c
    # the centre back: the straight tape from the waistband's top to the blades (the upper hull of r(z)), less DIP
    zl = (ZS >= Z_TUCK) & (ZS <= W(144.0))
    for k in np.flatnonzero(tf > 95):
        w = float(sstep((tf[k] - 95) / 75))           # full within 10 degrees of the centre back, none past 85: blended into the
        #                                               sides over 75 degrees (pass 3's 45 left a panel's edges) [mine]
        c = math.cos(A[k])
        zz, rr = ZS[zl], -(YCZ[zl] + c * RH[zl, k])     # depth behind y = 0, in y (the section's middle moves)
        up = []
        for p in zip(zz, rr):
            while len(up) >= 2 and ((up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0])) >= 0:
                up.pop()
            up.append(p)
        env = np.interp(zz, [u[0] for u in up], [u[1] for u in up])
        RH[zl, k] = (-(rr + w * under(env - rr, DIP)) - YCZ[zl]) / c
    # the front, up and down: the straight tape from the bust down to where it meets the body, and from the bust up to
    # the upper chest (the upper hull of y(z) from z 124 to 147.5), the cloth at most DIP_F under it, so the knit spans
    # from the bust down past the underbust and across the sternum there, and from the bust up to the V without the
    # step where the level hulls start between the breasts (the groove under the V point) [mine]
    zf = (ZS >= W(124.0)) & (ZS <= W(147.5))
    for k in np.flatnonzero(tf < 80):
        w = float(sstep((80 - tf[k]) / 30))
        c = math.cos(A[k])
        zz, rr = ZS[zf], YCZ[zf] + c * RH[zf, k]
        up = []
        for p in zip(zz, rr):
            while len(up) >= 2 and ((up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0])) >= 0:
                up.pop()
            up.append(p)
        env = np.interp(zz, [u[0] for u in up], [u[1] for u in up])
        RH[zf, k] = (rr + w * under(env - rr, DIP_F) - YCZ[zf]) / c
    # the vertical fills end where their weights end round the side (under the breast, beside the spine): the fill itself
    # (never the hull under it) blurred round each level over 6 degrees, so it runs out gradually, no ridge where it stops.
    # Round each level only: blurred up the body as well, the fill lost the exact shape that cancels the level hulls' kink
    # under the breasts (z 133), and that came back as a dent at the sternum [mine]
    dl = RH - RH0
    ga = np.exp(-0.5 * (np.arange(-18, 19) / 6.0) ** 2)
    dl = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-18:], r, r[:18]], ga / ga.sum(), mode="valid"), 1, dl)
    RH = RH0 + np.maximum(dl, 0)
    # round the belly and the small of the back across: the hull's chords meet the body in corners (a plateau, edges at
    # x +-50 mm); each section's radii smoothed round it (sigma 8 degrees) and never taken in [mine]
    gk = np.exp(-0.5 * (np.arange(-24, 25) / 8.0) ** 2)
    gk /= gk.sum()
    rz = sstep((W(132.0) - ZS) / 0.04)                # below the underbust, all of it 4 cm lower (pass 3: 2 cm, an oval
    #                                                   patch at z 132 where it came in) [mine]
    rz8 = sstep((W(139.0) - ZS) / 0.02)               # the light rounding up to the bust
    gk2 = np.exp(-0.5 * (np.arange(-48, 49) / 16.0) ** 2)
    gk2 /= gk2.sum()
    wfr = np.clip((70 - tf) / 30, 0, 1)
    # and the small of the back the same way (pass 4): the hull bridges the spine's groove with a straight chord that meets
    # the back in corners at x +-45 mm, which read as a flat panel's edges [mine]
    # Above the tuck only (none at Z_TK0, all of it 15 mm higher): the tuck's stand-off stays as the band is cut to it
    wbk = np.clip((tf - 110) / 30, 0, 1)
    for j in np.flatnonzero((rz8 > 0) | (rz > 0)):
        sm = np.convolve(np.r_[RH[j, -24:], RH[j], RH[j, :24]], gk, mode="valid")
        RH[j] = RH[j] + rz8[j] * np.maximum(0, sm - RH[j])
        # the front (within 40 degrees of the middle, none past 70) once more, wider (sigma 16 degrees): the belly's flat
        # front and its corners at x +-45 mm round into one barrel [mine]
        sm = np.convolve(np.r_[RH[j, -48:], RH[j], RH[j, :48]], gk2, mode="valid")
        RH[j] = RH[j] + rz[j] * np.maximum(wfr, wbk * sstep((ZS[j] - Z_TK0) / 0.015)) * np.maximum(0, sm - RH[j])
    # level sections convex again, then a light smoothing up the body (the 2 mm sections' jitter)
    for j in range(len(ZS)):
        q = np.c_[np.sin(A) * RH[j], YCZ[j] + np.cos(A) * RH[j]]
        RH[j] = np.maximum(RH[j], hull_radii(q, YCZ[j], A))
    g = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
    RH = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), g / g.sum(), mode="valid"), 0, RH)
    # out to it, fading out at the top and next to the arms
    P = PF.copy()
    z = P[:, 2]
    sel = np.flatnonzero((z > ZS[0]) & (z < ZS[-1]) & (np.abs(P[:, 0]) < xlim(z)))
    zs, xs, ys = z[sel], P[sel, 0], P[sel, 1]
    yc = np.interp(zs, ZS, YCZ)
    a = np.degrees(np.arctan2(xs, ys - yc)) % 360
    r = np.hypot(xs, ys - yc)
    fz = (zs - ZS[0]) / 0.002
    j0 = np.clip(fz.astype(int), 0, len(ZS) - 2)
    tz = fz - j0
    k0 = a.astype(int) % 360
    ta = a - np.floor(a)
    k1 = (k0 + 1) % 360
    R = (RH[j0, k0] * (1 - ta) + RH[j0, k1] * ta) * (1 - tz) + (RH[j0 + 1, k0] * (1 - ta) + RH[j0 + 1, k1] * ta) * tz
    ztop = 1.50 + 0.04 * np.clip((np.abs(a - 180) * -1 + 90) / 40, 0, 1)   # the back's hulls reach 4 cm higher, to the neck
    w = sstep((ztop - zs) / 0.04) * np.clip((xlim(zs) - np.abs(xs)) / 0.03, 0, 1)
    # into the waistband the front and sides lie on the fit body again (a tuck sits flat under the band, about 4 mm off
    # the skin); the back keeps its straight tape down to the band [mine: from z 119.5 to 117.9, back +-50 deg kept]
    back = np.clip((50 - np.abs(a - 180)) / 30, 0, 1)
    w = w * (1 - (1 - back) * sstep((Z_TK0 - zs) / (Z_TK0 - Z_TUCK)))
    rn = r + w * np.maximum(0, R - r)
    P[sel, 0] = np.sin(np.radians(a)) * rn
    P[sel, 1] = yc + np.cos(np.radians(a)) * rn
    return P, (rn - r) * 1000, P[sel]


PF0 = FB.PF.copy()
PT, FILLED, _ = tape_body(FB.PF, FB.E)
FB.PF = PT
FB.FIT = BVHTree.FromPolygons([Vector(p) for p in PT], [tuple(t) for t in FB.TF.tolist()], all_triangles=True)
FIT = FB.FIT


def shoulder_tape(PF):
    """In front of the shoulder joint, on its upper face (a terrace in the hollow between the chest and the shoulder: from
    above, x 120-140 mm, y about +10): a tape laid across the top of the shoulder from the neck's side to the sleeve cap.
    For each row y (-30 to +45 mm, fading over its last 10 mm each side), the top surface's height along x (80-200 mm) to
    its concave envelope, less a 0.5 mm dip (under()); the vertices on top are raised by it, both sides. The level hulls
    cannot span it: they leave the shoulder out above the armpit (|x| under 140 mm), and it faces up [mine, pass 3]."""
    xs = np.arange(0.080, 0.2001, 0.0025)
    ys = np.arange(-0.030, 0.0451, 0.0025)
    H = np.full((len(ys), len(xs)), np.nan)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            h = FB.FIT.ray_cast(Vector((x, y, 1.70)), Vector((0, 0, -1)), 0.4)[0]
            if h is not None and h.z > 1.44:
                H[j, i] = h.z
    F = np.zeros_like(H)
    for j in range(len(ys)):
        ok = np.flatnonzero(~np.isnan(H[j]))
        if len(ok) < 3:
            continue
        ok = ok[: np.argmax(np.diff(np.r_[ok, 10 ** 6]) > 1) + 1]     # the first unbroken run from the neck's side outward
        up = []
        for p_ in zip(xs[ok], H[j, ok]):
            while len(up) >= 2 and ((up[-1][0] - up[-2][0]) * (p_[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p_[0] - up[-2][0])) >= 0:
                up.pop()
            up.append(p_)
        env = np.interp(xs[ok], [u[0] for u in up], [u[1] for u in up])
        F[j, ok] = under(env - H[j, ok], 0.0005)
    wy = sstep((ys - ys[0]) / 0.010) * sstep((ys[-1] - ys) / 0.010)
    F *= wy[:, None]
    P = PF.copy()
    moved = 0
    for k in np.flatnonzero((np.abs(P[:, 0]) > xs[0]) & (np.abs(P[:, 0]) < xs[-1]) & (P[:, 1] > ys[0]) & (P[:, 1] < ys[-1])):
        x, y = abs(P[k, 0]), P[k, 1]
        fi, fj_ = (x - xs[0]) / 0.0025, (y - ys[0]) / 0.0025
        i0_, j0_ = min(int(fi), len(xs) - 2), min(int(fj_), len(ys) - 2)
        tx, ty = fi - i0_, fj_ - j0_
        hz = H[j0_:j0_ + 2, i0_:i0_ + 2]
        if np.isnan(hz).any() or P[k, 2] < np.nanmin(hz) - 0.003:
            continue                                  # not on the top surface
        f = (F[j0_, i0_] * (1 - tx) * (1 - ty) + F[j0_, i0_ + 1] * tx * (1 - ty) + F[j0_ + 1, i0_] * (1 - tx) * ty
             + F[j0_ + 1, i0_ + 1] * tx * ty)
        if f > 0:
            P[k, 2] += f
            moved += 1
    jm, im = np.unravel_index(np.argmax(F), F.shape)
    print("OUT shoulder tape (over the front of the shoulder): filled max %.2f mm at x %.0f y %.0f, %d fit-body vertices raised" % (
        F.max() * 1000, xs[im] * 1000, ys[jm] * 1000, moved))
    return P


PT = shoulder_tape(PT)
FB.PF = PT
FB.FIT = BVHTree.FromPolygons([Vector(p) for p in PT], [tuple(t) for t in FB.TF.tolist()], all_triangles=True)
FIT = FB.FIT
if "cfprofile" in OPT:                       # the tape body's centre-front profile (a check, --cfprofile=1)
    for xx in (0.0, 0.02, 0.04):
        yy = []
        for zz in np.arange(128, 143.01, 0.5):
            hh = FIT.ray_cast(Vector((xx, 0.4, W(zz))), Vector((0, -1, 0)), 1)[0]
            yy.append(hh.y * 1000 if hh else np.nan)
        yy = np.array(yy)
        print("OUT tape CF x %d d2:" % (xx * 1000), " ".join("%.2f" % v for v in yy[:-2] - 2 * yy[1:-1] + yy[2:]))
    raise SystemExit
print("OUT tape body: filled mm p50 %.2f p95 %.2f max %.2f" % (np.median(FILLED), np.percentile(FILLED, 95), FILLED.max()))
near, cast = FB.near, FB.cast
smooth_ring, smooth_open, cum, at_k = tl.smooth_ring, tl.smooth_open, tl.cum, tl.at_k
TIP_OUT = near(NIP)[2]                     # how far the true nipple stands out of the fit body
print("OUT true nipple out of the fit body mm %.2f" % (TIP_OUT * 1000))


# ================================================================================================ fixed curves
def y_from(x, z, off):
    """y where (x, z) is `off` off the fit body, searched from the front (Y2K's neck_ring)."""
    best = (1e9, None)
    for y in np.arange(0.17, -0.034, -0.0002):
        d = near(Vector((x, y, z)))[2]
        if d < best[0]:
            best = (d, y)
        if d < off:
            break
    return best[1]


def ray_off(c, d, off):
    """From c (inside the neck) out along d to `off` off the fit body."""
    q, _ = cast(c, d)
    p = (q if q is not None else c).copy()
    while near(p)[2] < off:
        p += d * 0.0001
    return p


# the neck's axis: the middle of the fit body's section at z 155.5 cm [measured]
_e = FB.E
_pa, _pb = PT[_e[:, 0]], PT[_e[:, 1]]
_m = (_pa[:, 2] - 1.555) * (_pb[:, 2] - 1.555) < 0
_q = _pa[_m] + (_pb[_m] - _pa[_m]) * ((1.555 - _pa[_m, 2]) / (_pb[_m, 2] - _pa[_m, 2]))[:, None]
_q = _q[np.abs(_q[:, 0]) < 0.012]
NCY = float((_q[:, 1].max() + _q[:, 1].min()) / 2)


def ring_pt(phi, z):
    d = Vector((math.sin(phi), math.cos(phi), 0))
    return ray_off(Vector((0, NCY, z)), d, OFF)


def neck_ring():
    """From the V point (0) round her left to the centre back (last), every point along a level ray from the neck's axis,
    OFF off the fit body. The V side: straight in the front view at V_HALF to the vertical, all the way round to the side
    of the neck (each point's height solved so z = ZV + x / tan(V_HALF)); it ends PHI_TURN short of the shoulder seam and
    the height then levels off along a parabola (its slope continuous) to the shoulder seam's point, the ring's highest
    point; then down round the back to BACK_DROP under it at the centre back, level there (pass 2 ended the line at
    x 40 mm and climbed a steep Hermite to a peak at the shoulder; its back neck was only 9 mm lower, a chord in the air)."""
    tn = math.tan(V_HALF)

    def line_pt(f):
        """The lowest height where the ray at angle f meets the line: g(z) = ZV + x(z) / tn - z changes sign."""
        g = lambda z: ZV + ring_pt(f, z).x / tn - z    # noqa: E731
        if f < 1e-9:
            return ring_pt(0.0, ZV)
        lo_, g0 = ZV, g(ZV)
        hi_ = lo_
        while True:
            hi_ = lo_ + 0.002
            g1 = g(hi_)
            if g1 <= 0 or hi_ > 1.60:
                break
            lo_, g0 = hi_, g1
        for _ in range(30):
            m_ = (lo_ + hi_) / 2
            if g(m_) > 0:
                lo_ = m_
            else:
                hi_ = m_
        return ring_pt(f, (lo_ + hi_) / 2)
    # the shoulder seam's angle at the side of the neck
    z_side = ZV + 0.070 / tn
    lo, hi = math.radians(70), math.radians(130)
    for _ in range(30):
        mid_ = (lo + hi) / 2
        if ring_pt(mid_, z_side).y > SHOULDER_Y:
            lo = mid_
        else:
            hi = mid_
    fs = (lo + hi) / 2
    fj = fs - PHI_TURN
    pj, pj2 = line_pt(fj), line_pt(fj - 0.01)
    mj = (pj.z - pj2.z) / 0.01                     # dz/dphi where the line ends
    z_top = pj.z + mj * PHI_TURN / 2               # the parabola: slope mj at fj, level at fs
    out = [line_pt(f) for f in np.linspace(0.0, fj, 90)]
    k_line = len(out) - 1
    for f in np.linspace(fj, math.pi, 160)[1:]:
        if f <= fs:
            t = (f - fj) / PHI_TURN
            z = pj.z + mj * PHI_TURN * (t - t * t / 2)
        else:
            t = (f - fs) / (math.pi - fs)
            z = z_top - BACK_DROP * (3 * t * t - 2 * t ** 3)
        out.append(ring_pt(f, z))
    out[0].x = 0.0
    out[-1].x = 0.0
    return out, k_line, dict(phi_line_end_deg=round(math.degrees(fj), 1), phi_shoulder_deg=round(math.degrees(fs), 1),
                             slope_line=round(mj, 4), z_line_top=pj.z, z_top=z_top)


ring, K_LINE, RINGINFO = neck_ring()
if "ringonly" in OPT:                        # the ring's checks only (--ringonly=1)
    tn_ = math.tan(V_HALF)
    dev = [abs(p.z - (ZV + p.x / tn_)) * math.sin(V_HALF) for p in ring[:K_LINE + 1]]
    kt = int(np.argmax([p.z for p in ring]))
    devall = [abs(p.z - (ZV + p.x / tn_)) * math.sin(V_HALF) for p in ring[:kt + 1]]
    print("OUT ring", RINGINFO, "| top", ring[kt].to_tuple(4), "width mm %.0f" % (2 * ring[kt].x * 1000),
          "| front-view dev on the line mm %.2f, to the top %.2f" % (max(dev) * 1000, max(devall) * 1000),
          "| CB", ring[-1].to_tuple(4), "| off-body near(): ", " ".join("%.1f" % (near(p)[2] * 1000) for p in ring[::25]))
    S0 = cum(ring)
    # turn radius over the shoulder: circumradius of points 10 mm apart along the ring
    rr = []
    for k in range(len(ring)):
        a_ = float(np.interp(S0[k] - 0.010, S0, range(len(ring))))
        c_ = float(np.interp(S0[k] + 0.010, S0, range(len(ring))))
        if S0[k] < 0.011 or S0[k] > S0[-1] - 0.011:
            continue
        A_, B_, C_ = at_k(ring, a_), ring[k], at_k(ring, c_)
        ab, bc, ca = (B_ - A_).length, (C_ - B_).length, (A_ - C_).length
        ar = (B_ - A_).cross(C_ - A_).length / 2
        rr.append((ab * bc * ca / (4 * ar) if ar > 1e-12 else 9.9, k))
    rr.sort()
    print("OUT tightest turns (radius mm, z cm, phi):", [(round(r * 1000, 1), round((ring[k].z - SOLE) * 100, 1)) for r, k in rr[:5]])
    raise SystemExit
NR = len(ring)
ring[0].x = 0.0
S_ = cum(ring)
ks = next(k for k in range(1, NR) if ring[k].y < SHOULDER_Y)
ks = ks - 1 + (ring[ks - 1].y - SHOULDER_Y) / (ring[ks - 1].y - ring[ks].y)
s_sh = float(np.interp(ks, range(NR), S_))
kf = [float(np.interp(s, S_, range(NR))) for s in np.linspace(0, s_sh, NFN + 1)]
kb = [float(np.interp(s, S_, range(NR))) for s in np.linspace(S_[-1], s_sh, NBN + 1)]
NECKPT = at_k(ring, ks)
print("OUT neck: V point", ring[0].to_tuple(4), "| neck point", NECKPT.to_tuple(4), "| back", ring[-1].to_tuple(4),
      "| half length mm", round(S_[-1] * 1000), "| axis y", round(NCY, 4), RINGINFO)

q, n = cast(Vector((TIP_X, SHOULDER_Y, 1.47)), Vector((0, 0, 1)))
TIP = q + n * OFF
TIP = Vector((TIP_X, SHOULDER_Y, TIP.z))
PLANE = lambda z: TIP_X + (TIP.z - z) / (TIP.z - UNDER.z) * (UNDER.x - TIP_X)   # noqa: E731
SIDE_Y = lambda z: UNDER.y + (UNDER.z - z) / (UNDER.z - Z_HEM) * (HEM_SIDE_Y - UNDER.y)   # noqa: E731
print("OUT shoulder tip", TIP.to_tuple(4))
shoulder = []
for t in np.linspace(0, 1, 60):
    p = NECKPT.lerp(TIP, t)
    q, n = cast(Vector((p.x, p.y, 1.45)), Vector((0, 0, 1)))
    shoulder.append(Vector((p.x, p.y, max(q.z + OFF, p.z - 0.001))))
shoulder[0], shoulder[-1] = NECKPT, TIP
shoulder = ml.resample(smooth_open(shoulder, 10), NFS)


def armhole(front):
    """TIP -> UNDER on the armhole's plane, dense (Y2K)."""
    C = Vector((PLANE(1.465), -0.030, 1.465))
    out = [TIP.copy()]
    for a in np.linspace(8, 150, 72):
        r = math.radians(a)
        d = Vector((0, (1 if front else -1) * math.sin(r), math.cos(r)))
        d.x = -d.z * (UNDER.x - TIP_X) / (TIP.z - UNDER.z)
        q, n = cast(C, d)
        p = q + d.normalized() * OFF * 1.1
        w = ml.smoothstep(105, 150, a)
        line = C + d * ((UNDER.z - C.z) / d.z) if d.z < -0.2 else p
        if line.z < p.z - 1e-4 and w > 0:
            p = p.lerp(Vector((line.x, np.clip(p.y, -0.085, 0.03), UNDER.z + 0.006)), w * 0.5)
        out.append(Vector((PLANE(p.z), p.y, p.z)))
    out.append(UNDER.copy())
    return out


ah_f = ml.resample(smooth_open(armhole(True), 40), JF)[::-1]    # UNDER -> TIP
ah_b = ml.resample(smooth_open(armhole(False), 40), JB)[::-1]
print("OUT armhole lengths mm front %.0f back %.0f" % (cum(ah_f)[-1] * 1000, cum(ah_b)[-1] * 1000))

# hem: a level ring OFF_TUCK off the fit body
HC = Vector((0, 0.027, Z_HEM))             # the middle of the body's section at the hem [measured]


def hem_at(deg):
    th = math.radians(deg)
    d = Vector((math.sin(th), math.cos(th), 0))
    q, n = cast(HC, d)
    p = q.copy()
    while near(p)[2] < OFF_TUCK:            # out along the level ray until OFF_TUCK off the fit body
        p += d * 0.0001
    return Vector((p.x, p.y, Z_HEM))


hem = smooth_ring([hem_at(k) for k in range(181)], 60)
for p in hem:                               # the smoothing drew convex places in: out again, level
    p.z = Z_HEM
    d = Vector((p.x - HC.x, p.y - HC.y, 0)).normalized()
    while near(p)[2] < OFF_TUCK:
        p += d * 0.0001
Sh = cum(hem)
k_side = next(k for k in range(1, 181) if hem[k].y < HEM_SIDE_Y)
k_side = k_side - 1 + (hem[k_side - 1].y - HEM_SIDE_Y) / (hem[k_side - 1].y - hem[k_side].y)
s_side = float(np.interp(k_side, range(181), Sh))
hem_f = [at_k(hem, float(np.interp(s, Sh, range(181)))) for s in np.linspace(0, s_side, NF + 1)]
hem_b = [at_k(hem, float(np.interp(s, Sh, range(181)))) for s in np.linspace(Sh[-1], s_side, NB + 1)]
HEMPT = hem_f[-1]
print("OUT hem half length mm %.0f, front %.0f; front %s side %s back %s" % (Sh[-1] * 1000, s_side * 1000, hem[0].to_tuple(4),
                                                                           HEMPT.to_tuple(4), hem[-1].to_tuple(4)))

# sleeve hem ring (Y2K), from the underarm round the front to the top and back
SH, EL = Vector((0.152, -0.0326, 1.4763)), Vector((0.3783, -0.049, 1.325))
ARM = (EL - SH).normalized()
UP = (Vector((0, 0, 1)) - ARM * ARM.z).normalized()
FR = UP.cross(ARM)
if FR.y < 0:
    FR = -FR


def sleeve_raw(phi):
    s = lerp(S_BOT, S_TOP, 0.5 + 0.5 * math.cos(math.radians(phi)))
    cen = SH + ARM * s
    d = UP * math.cos(math.radians(phi)) + FR * math.sin(math.radians(phi))
    q, n = cast(cen, d, 0.2)
    return cen, d, (q - cen).length + SLEEVE_GAP


phis = np.arange(0, 360, 3.0)
rad = np.array([sleeve_raw(p)[2] for p in phis])
ft = np.fft.rfft(rad)
ft[4:] = 0                                  # a smooth oval round the arm: 4 harmonics (pass 2's 7 followed the arm's section into
#                                             a D with a flat side and a corner underneath; 3 stood 12 mm off under the arm) [mine]
rad_s = np.fft.irfft(ft, len(rad))
rad_s += max(0.0, (rad - SLEEVE_GAP + 4.5 * MM - rad_s).max())


def sleeve_pt(phi):
    cen, d, _ = sleeve_raw(phi)
    return cen + d * float(np.interp(phi % 360, np.append(phis, 360), np.append(rad_s, rad_s[0])))


ring_fr = ml.resample([sleeve_pt(p) for p in np.linspace(180, 0, 91)], JF)
ring_bk = ml.resample([sleeve_pt(p) for p in np.linspace(-180, 0, 91)], JB)
slv = ring_fr + ring_bk[::-1][1:]
print("OUT sleeve hem round mm %.0f, arm gap %.1f..%.1f" % (sum((slv[i + 1] - slv[i]).length for i in range(len(slv) - 1)) * 1000,
                                                            (rad_s - rad + SLEEVE_GAP).min() * 1000, (rad_s - rad + SLEEVE_GAP).max() * 1000))

# ================================================================================================ the half shell's vertices
V, FIXED, KIND, HOLDZ = [], [], [], []      # KIND: 0 free, 1 x = 0, 2 armhole plane, 4 shoulder plane


def new(p, kind=0, fixed=False, holdz=False):
    V.append(Vector(p))
    FIXED.append(fixed)
    KIND.append(kind)
    HOLDZ.append(holdz)
    return len(V) - 1


def inner(x, z):
    return Vector((0.35 * x, -0.005, min(z, 1.43)))


def out_from(p):
    a = inner(p.x, p.z)
    q, n = cast(a, p - a)
    return q + n * OFF if q is not None else p


def side_pt(z):
    """The side seam's start at height z: OFF off the fit body, found from inside along +x."""
    y = SIDE_Y(z)
    q, n = cast(Vector((0.0, y, z)), Vector((1, 0, 0)))
    x = (q + n * OFF).x if q is not None else UNDER.x
    return Vector((x, y, z))


SIDE_Z = LEVELS + [Z_LT + (UNDER.z - Z_LT) * j / (JU - NL) for j in range(1, JU - NL)]   # rows 0 .. JU-1
hem_F = [new(p, 1 if i == 0 else 0, True) for i, p in enumerate(hem_f)]
hem_B = [new(p, 1 if i == 0 else 0, True) if i < NB else hem_F[-1] for i, p in enumerate(hem_b)]
# the side seam is free to find its own line (pass 1 held it on a slanted plane: the ridge under the arm)
side = [hem_F[-1]] + [new(side_pt(SIDE_Z[j]), 0, False, j <= NL) for j in range(1, JU)] + [new(UNDER, 2, True)]
AF = [side[-1]] + [new(p, 2) for p in ah_f[1:-1]] + [new(TIP, 4, True)]
AB = [side[-1]] + [new(p, 2) for p in ah_b[1:-1]] + [AF[-1]]
neck_F = [new(at_k(ring, k), 1 if i == 0 else 4 if i == NFN else 0, True) for i, k in enumerate(kf)]
LINE = []                                   # (pass 1 freed the V edges' depth; here they stay on the ring, OFF off the tape body)
neck_B = [new(at_k(ring, k), 1 if i == 0 else 0, True) if i < NBN else neck_F[-1] for i, k in enumerate(kb)]
sh = [neck_F[-1]] + [new(p, 4) for p in shoulder[1:-1]] + [AF[-1]]


def panel(hemrow, right, neckrow, n_cols, n_rows, front):
    """Vertex grid [row][col] of a panel, its inside new. The middle column: the level rows, then evenly to the neck; the
    rows up to NL are level (their heights held)."""
    top = neckrow + sh[1:]
    z1 = V[neckrow[0]].z
    zl = LEVELS + [Z_LT + (z1 - Z_LT) * j / (n_rows - NL) for j in range(1, n_rows - NL)]
    left = [hemrow[0]]
    for j in range(1, n_rows):
        z = zl[j]
        a = Vector((0, -0.005, min(z, 1.43)))
        d = Vector((0, 1 if front else -1, max(0.0, z - 1.43) * 6))
        q, n = cast(a, d)
        y = (q + n * OFF).y if q else V[hemrow[0]].y
        left.append(new(Vector((0, y, z)), 1, False, True))
    left.append(neckrow[0])
    G = ml.coons([V[i][:] for i in hemrow], [V[i][:] for i in top], [V[i][:] for i in left], [V[i][:] for i in right])
    grid = [list(hemrow)]
    for j in range(1, n_rows):
        row = [left[j]]
        for i in range(1, n_cols):
            p = out_from(Vector(G[j, i]))
            if j <= NL:
                p.z = LEVELS[j]
            row.append(new(p, 0, False, j <= NL))
        row.append(right[j])
        grid.append(row)
    grid.append(list(top))
    return grid


GF = panel(hem_F, side + AF[1:], neck_F, NF, RF, True)
GB = panel(hem_B, side + AB[1:], neck_B, NB, RB, False)
arm_ring = AF + AB[::-1][1:]
NA = len(arm_ring) - 1
assert NA == JF + JB == len(slv) - 1
GS = [arm_ring]
for r in range(1, NS + 1):
    t = r / NS
    row = [new(V[arm_ring[c_]].lerp(slv[c_], t), 0, r == NS) for c_ in range(NA)]
    GS.append(row + [row[0]])
print("OUT half shell vertices", len(V), "level rows", NL, "front rows", RF, "back rows", RB)

# ------------------------------------------------------------------------------------------------ faces (half)
P = np.array([v[:] for v in V])
quads, qtag = [], []


def grid_quads(G, tag, out):
    fs = [(G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]) for j in range(len(G) - 1) for i in range(len(G[0]) - 1)]
    s = 0.0
    for f in fs:
        a, b, c_, d = (P[k] for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ out((a + b + c_ + d) / 4))
    if s < 0:
        fs = [tuple(reversed(f)) for f in fs]
    quads.extend(fs)
    qtag.extend([tag] * len(fs))


def from_body(p):
    q, n, _ = near(Vector(p))
    return np.array(n[:])


grid_quads(GF, TAGS["front"], from_body)
grid_quads(GB, TAGS["back"], from_body)
grid_quads(GS, TAGS["sleeve"], lambda p: np.array((Vector(p) - SH - ARM * (Vector(p) - SH).dot(ARM))[:]))

# ------------------------------------------------------------------------------------------------ relaxation
pairs = set()
for f in quads:
    for a, b in zip(f, f[1:] + f[:1]):
        pairs.add((min(a, b), max(a, b)))
E = np.array(sorted(pairs))
n_v = len(P)
KIND_ = np.array(KIND)
FIX = np.array(FIXED)
HZ = np.array(HOLDZ) & ~FIX
Z0 = P[:, 2].copy()
X0 = P[:, 0].copy()
HX = np.zeros(n_v, bool)
HX[LINE] = True
mid = KIND_ == 1
HZ |= mid & ~FIX & (np.abs(P[:, 2] - ZV) < 0.03) & (P[:, 1] > 0)   # the middle column keeps its heights under the V point
#      (modelling.md, a V's reflex corner); elsewhere it finds them with the cloth (held all the way, pass 1 left a ridge
#      down the centre between the breasts)
w_ab, w_ba = tl.mid_weights(E, mid)
DENSE = 2.6                                  # Y2K [source]
is_sleeve = np.zeros(n_v, bool)
is_sleeve[[i for r in GS[1:] for i in r]] = True


def weights(P):
    m_ = (P[E[:, 0]] + P[E[:, 1]]) / 2
    r = np.linalg.norm(m_ - np.array(NIP[:]), axis=1)
    g = 1 + (DENSE - 1) * np.exp(-(r / 0.026) ** 2)
    dv = P[E[:, 1]] - P[E[:, 0]]
    up = np.abs(dv[:, 2]) > np.linalg.norm(dv[:, :2], axis=1)
    t = sstep((Z_UB0 - m_[:, 2]) / (Z_UB0 - Z_UB1))
    g = g * np.where(up & ~is_sleeve[E[:, 0]], 1 + (VERT_W - 1) * t, 1.0)
    return w_ab * g, w_ba * g


W_STEP = 0.8
VPT = P[neck_F[0]].copy()
L_V = 15 * MM                                # [mine]
hloc = tl.local_h(P, E, n_v)


def fields(P):
    tk = sstep((Z_TK0 - P[:, 2]) / (Z_TK0 - Z_TK1))
    off = OFF + (OFF_TUCK - OFF) * tk
    t = sstep((Z_UB0 - P[:, 2]) / (Z_UB0 - Z_UB1))
    L = BRIDGE + (L_WAIST - BRIDGE) * t
    L = L + (L_TUCK - L) * tk
    # round the V point the cloth lies on the tape body (which already spans the cleavage and the bust's upper slope): with
    # the long bridge the sheared quads there pulled a crease down the middle under the point [measured]
    rv = np.linalg.norm((P - VPT) * [1, 1, 0.6], axis=1)
    L = L + (L_V - L) * sstep((0.07 - rv) / 0.03)
    L[is_sleeve] = L_SLEEVE
    return off, W_STEP / 4 * (hloc / L) ** 2


move = ~FIX
_st = {}


def state(P, it):
    if it % 25 == 0:
        wa, wb = weights(P)
        deg = np.zeros(n_v)
        np.add.at(deg, E[:, 0], wa)
        np.add.at(deg, E[:, 1], wb)
        global hloc
        hloc = tl.local_h(P, E, n_v)
        _st.update(wa=wa, wb=wb, deg=deg)
    off, kap = fields(P)
    _st["off"] = off
    return _st["wa"], _st["wb"], _st["deg"], off, kap


# the directions a constrained vertex may still move in (the rest is reset by `constrain`): held height -> no z; the
# middle line -> no x; armhole plane -> no x; shoulder plane -> no y
FREE = np.ones((n_v, 3))
FREE[HZ, 2] = 0
FREE[HX, 0] = 0
FREE[KIND_ == 1, 0] = 0
FREE[KIND_ == 2, 0] = 0
FREE[KIND_ == 4, 1] = 0
KEEP_OFF = np.flatnonzero(move & (FREE.sum(1) < 3))


def constrain(Q):
    Q[HZ, 2] = Z0[HZ]
    Q[HX, 0] = X0[HX]
    k = KIND_
    Q[k == 1, 0] = 0
    a = (k == 2) & move
    Q[a, 0] = PLANE(Q[a, 2])
    a = (k == 4) & move
    Q[a, 1] = SHOULDER_Y
    # the resets can take a vertex nearer the fit body than its offset: out again, along what it may still move in
    off = _st["off"]
    for i in KEEP_OFF:
        p = Vector(Q[i])
        q, n, _, _ = FIT.find_nearest(p)
        d = (p - q).dot(n)
        if d < off[i]:
            m = np.array(n[:]) * FREE[i]
            c = m @ np.array(n[:])
            if c > 0.2:
                Q[i] += m / c * (off[i] - d)


P = tl.relax(P, E, move, mid, ITERS, FIT, state, constrain, step=W_STEP, log=print)

d_fit = np.array([near(Vector(p))[2] for p in P]) * 1000
for name, ids in (("front", [i for r in GF for i in r]), ("back", [i for r in GB for i in r]), ("sleeve", [i for r in GS[1:] for i in r])):
    ids = np.array(sorted(set(ids)))
    d = d_fit[ids]
    w = P[ids[np.argmin(d)]]
    print("OUT off the fit body mm %-6s min %.2f median %.2f p90 %.2f max %.2f; least at z %.1f cm x %.0f y %.0f mm" % (
        name, d.min(), np.median(d), np.percentile(d, 90), d.max(), (w[2] - SOLE) * 100, w[0] * 1000, w[1] * 1000))

# the shipped grid sampled onto the dense solve (--surface=<npz>, a --density=1.6 --dump of this same script): the membrane's
# rest shape depends a little on its spacing (under the arm up to 1.5 mm between densities 1.0 and 1.6), so the coarse grid
# takes the dense one's surface, each vertex moved only along its normal and only in the directions it may move [mine]
SNAP = None
if "surface" in OPT:
    S_ = np.load(OPT["surface"])
    Xs, Fs = S_["X"], S_["F"]
    bs = BVHTree.FromPolygons([Vector(q) for q in Xs], [(f[0], f[1], f[2]) for f in Fs] + [(f[0], f[2], f[3]) for f in Fs],
                              all_triangles=True)
    NH = tl.quad_normals(P, [tuple(int(k) for k in f) for f in quads], mid=True)
    SNAP = []
    for i in np.flatnonzero(move):
        dvec = NH[i] * FREE[i]
        ln = np.linalg.norm(dvec)
        if ln < 0.3:
            continue
        dvec = Vector(dvec / ln)
        best = None
        for sg in (1, -1):
            hit = bs.ray_cast(Vector(P[i]), dvec * sg, 0.004)
            if hit[0] is not None and (best is None or hit[3] < best[1]):
                best = (np.array(hit[0][:]), hit[3])
        if best is not None:
            SNAP.append(best[1])
            P[i] = best[0]
    SNAP = np.array(SNAP) * 1000
    print("OUT sampled onto the dense surface: %d vertices moved, mm p50 %.3f p95 %.3f max %.3f" % (
        len(SNAP), np.median(SNAP), np.percentile(SNAP, 95), SNAP.max()))

# ================================================================================================ whole shell, inner layer, rims
half_n = len(P)
onmid = np.abs(P[:, 0]) < 1e-9
mirror = np.arange(half_n)
extra = np.flatnonzero(~onmid)
mirror[extra] = half_n + np.arange(len(extra))
X = np.vstack([P, P[extra] * [-1, 1, 1]])
outer = [tuple(int(k) for k in f) for f in quads] + [tuple(reversed([int(mirror[k]) for k in f])) for f in quads]
otag = qtag + qtag
N_out = len(X)
VN = tl.quad_normals(X, outer, mid=True)

# boundary loops of the outer shell, each in order
ecount = {}
for f in outer:
    for a, b in zip(f, f[1:] + f[:1]):
        ecount[(min(a, b), max(a, b))] = ecount.get((min(a, b), max(a, b)), 0) + 1
bnd = [e for e, c in ecount.items() if c == 1]
adj = {}
for a, b in bnd:
    adj.setdefault(a, []).append(b)
    adj.setdefault(b, []).append(a)
assert all(len(v) == 2 for v in adj.values()), "the shell's border is not a set of simple loops"
loops, seen = [], set()
for s in adj:
    if s in seen:
        continue
    lp, prev, cur = [s], None, s
    seen.add(s)
    while True:
        nxt = [b for b in adj[cur] if b != prev][0] if prev is not None else adj[cur][0]
        if nxt == s:
            break
        lp.append(nxt)
        seen.add(nxt)
        prev, cur = cur, nxt
    loops.append(lp)
print("OUT border loops", sorted(len(lp) for lp in loops))
neck_loop = max(loops, key=lambda lp: X[lp, 2].mean())

# TT_NeckDist: distance from the neck edge along the outer surface (Dijkstra over the quads' edges and diagonals), mm
nbr_d = {}
for f in outer:
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[3]), (f[3], f[0]), (f[0], f[2]), (f[1], f[3])):
        L_ = float(np.linalg.norm(X[a] - X[b]))
        nbr_d.setdefault(a, []).append((b, L_))
        nbr_d.setdefault(b, []).append((a, L_))
ND = np.full(N_out, np.inf)
hq = []
for k in neck_loop:
    ND[k] = 0.0
    heapq.heappush(hq, (0.0, k))
while hq:
    d0, a = heapq.heappop(hq)
    if d0 > ND[a]:
        continue
    for b, L_ in nbr_d[a]:
        if d0 + L_ < ND[b]:
            ND[b] = d0 + L_
            heapq.heappush(hq, (ND[b], b))
ND *= 1000

nbr = {}
for f in outer:
    for k, a in enumerate(f):
        nbr.setdefault(a, set()).update((f[k - 1], f[(k + 1) % 4]))
pts = [X, X - VN * T]                       # inner layer: vertex i + N_out
ndist = [ND, ND]
faces, ftags = list(outer), list(otag)
faces += [tuple(reversed([k + N_out for k in f])) for f in outer]
ftags += [TAGS["inner"]] * len(outer)
nxt_i = 2 * N_out
for lp in loops:
    on = set(lp)
    n_ = len(lp)
    r0, r1 = [], []
    for k, e in enumerate(lp):
        p, nn = X[e], VN[e]
        # mitred: the edge's in-surface normals of the edges before and after, their bisector, lengthened 1 / cos(half the
        # turn) so the two sides' rolls meet on the bisector at a corner (the V point) instead of folding [pass 3]
        ins = []
        for a_, b_ in ((X[lp[k - 1]], p), (p, X[lp[(k + 1) % n_]])):
            d_ = np.cross(nn, b_ - a_)
            ins.append(d_ / np.linalg.norm(d_))
        d = ins[0] + ins[1]
        ln_ = np.linalg.norm(d)
        cosh = ln_ / 2
        # a mitre only where the edge turns gently (at most 1.15 times the roll's depth); at the V point (a 114 degree turn,
        # 1 / cos = 1.83) a round join instead: the full mitre's spike stood below the point as a small tab [pass 4, mine]
        d = d / ln_ * min(1 / cosh, 1.15)
        inn = [b for b in nbr[e] if b not in on]
        if inn and d @ (X[inn].mean(0) - p) < 0:
            d = -d
        q0 = p - d * 0.36 * T - nn * 0.32 * T
        q1 = p - d * 0.36 * T - nn * 0.77 * T
        if abs(p[0]) < 1e-9:
            q0[0] = q1[0] = 0.0
        r0.append(q0)
        r1.append(q1)
    pts += [np.array(r0), np.array(r1)]
    ndist += [ND[lp], ND[lp]]
    i0 = list(range(nxt_i, nxt_i + n_))
    i1 = list(range(nxt_i + n_, nxt_i + 2 * n_))
    nxt_i += 2 * n_
    fs = tl.strip_faces(outer, lp, [i0, i1, [k + N_out for k in lp]], cyclic=True)
    faces += fs
    ftags += [TAGS["rim"]] * len(fs)
XX = np.vstack(pts)
NDALL = np.concatenate(ndist)
part = ml.Part()
part.add([Vector(p) for p in XX], faces, ftags)
for o in [o for o in bpy.data.objects if o.name.startswith("TT_Tee")]:
    bpy.data.objects.remove(o, do_unlink=True)
obj, tris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR, provisional_uv=False)
nd_attr = obj.data.attributes.new("TT_NeckDist", "FLOAT", "POINT")
nd_attr.data.foreach_set("value", NDALL.astype(np.float32))
print("OUT tee: verts", len(part.verts), "tris", tris, "| TT_NeckDist max mm %.0f" % NDALL.max())

if "dump" in OPT:
    np.savez(OPT["dump"], X=X, F=np.array(outer))
    print("OUT dumped the outer shell to", OPT["dump"])

# ================================================================================================ the dense surface
dense = None
if "ref" in OPT and Path(OPT["ref"]).exists():
    R_ = np.load(OPT["ref"])
    Xd, Fd = R_["X"], R_["F"]
    tri_d = [(f[0], f[1], f[2]) for f in Fd] + [(f[0], f[2], f[3]) for f in Fd]
    tri_c = [(f[0], f[1], f[2]) for f in outer] + [(f[0], f[2], f[3]) for f in outer]
    bd = BVHTree.FromPolygons([Vector(p) for p in Xd], tri_d, all_triangles=True)
    bc = BVHTree.FromPolygons([Vector(p) for p in X], tri_c, all_triangles=True)
    c2d = np.array([(Vector(p) - bd.find_nearest(Vector(p))[0]).length for p in X]) * 1000
    # the coarse faces' insides too: each quad's middle
    mids = np.array([X[list(f)].mean(0) for f in outer])
    m2d = np.array([(Vector(p) - bd.find_nearest(Vector(p))[0]).length for p in mids]) * 1000
    d2c = np.array([(Vector(p) - bc.find_nearest(Vector(p))[0]).length for p in Xd]) * 1000
    # ignore the last 3 mm next to the borders (the rims there are built from each grid's own border)
    bset = set(int(k) for lp in loops for k in lp)
    keep = np.array([k not in bset for k in range(N_out)])
    allc = np.concatenate([c2d[keep], m2d])
    wmax = np.argmax(d2c)
    dense = dict(coarse_to_dense_mm=dict(p50=round(float(np.median(allc)), 3), p99=round(float(np.percentile(allc, 99)), 3),
                                         max=round(float(allc.max()), 3)),
                 dense_to_coarse_mm=dict(p50=round(float(np.median(d2c)), 3), p99=round(float(np.percentile(d2c, 99)), 3),
                                         max=round(float(d2c.max()), 3),
                                         max_at=dict(z_cm=round((Xd[wmax, 2] - SOLE) * 100, 1), x_mm=round(Xd[wmax, 0] * 1000, 1),
                                                     y_mm=round(Xd[wmax, 1] * 1000, 1))),
                 dense_outer_vertices=len(Xd), this_outer_vertices=N_out)
    # where: the dense surface's points over 0.15 mm off this one, by place
    zd, xd, yd = (Xd[:, 2] - SOLE) * 100, Xd[:, 0], Xd[:, 1]
    place = np.where(np.abs(xd) > 0.165, "sleeves", np.where(zd > 147, "neck and shoulders",
                     np.where(np.abs(xd) > 0.120, "sides and underarm", np.where(yd > 0, "front", "back"))))
    dense["over_0_15_mm_by_place"] = {pl: dict(share_pct=round(float((d2c[place == pl] > 0.15).mean() * 100), 1),
                                               p95=round(float(np.percentile(d2c[place == pl], 95)), 3),
                                               max=round(float(d2c[place == pl].max()), 3)) for pl in sorted(set(place))}
    print("OUT against the dense surface:", dense)

# ================================================================================================ gate
me = {NAME: ml.world_mesh(obj, triangles=True)}
others = {o.name: ml.world_mesh(o, triangles=True) for o in bpy.data.collections[COLL].objects if o.name != NAME}
own, between = ml.crossings(dict(me, **others), against=[NAME])
fullbody = ml.world_mesh(body, triangles=True)
BODYT = BVHTree.FromPolygons(fullbody[0], fullbody[1], all_triangles=True)
t_tee = BVHTree.FromPolygons(me[NAME][0], me[NAME][1], all_triangles=True)
xb = len(t_tee.overlap(BODYT))
print("OUT self crossings", own[NAME], "| with the skirt pieces", dict(between), "| with the true body", xb)
so = ml.skin_offsets(me[NAME][0], BODYT)
print("OUT off the true skin mm, outer: min %.2f median %.2f max %.2f; inner: min %.2f" % (
    so[:N_out].min(), np.median(so[:N_out]), so[:N_out].max(), so[N_out:2 * N_out].min()))
for lab, lo, hi in (("outer", 0, N_out), ("inner", N_out, 2 * N_out), ("rims", 2 * N_out, len(so))):
    i = lo + int(np.argmin(so[lo:hi]))
    w = me[NAME][0][i]
    print("OUT least off the true skin, %s: %.2f mm at z %.1f cm x %.0f y %.0f mm" % (lab, so[i], (w.z - SOLE) * 100, w.x * 1000, w.y * 1000))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(
    tris=tris, verts=len(part.verts), crossings_self=own[NAME], crossings_true_body=xb,
    crossings_skirt={f"{a}|{b}": v for (a, b), v in between.items()},
    neck_ring=dict(RINGINFO, z_line_top_cm=round((RINGINFO["z_line_top"] - SOLE) * 100, 2), axis_y=round(NCY, 4)),
    tape_body_filled_mm=dict(p50=round(float(np.median(FILLED)), 2), p95=round(float(np.percentile(FILLED, 95)), 2),
                             max=round(float(FILLED.max()), 2)),
    dense_surface=dense, density=DEN,
    nipple_out_of_fit_body_mm=round(TIP_OUT * 1000, 2), level_rows=NL, levels_cm=[round((z - SOLE) * 100, 2) for z in LEVELS],
    outer_vertices=N_out, iters=ITERS, settings=dict(OFF_mm=OFF * 1000, T_mm=T * 1000, BRIDGE_mm=BRIDGE * 1000,
                                                     L_WAIST_mm=L_WAIST * 1000, DIP_F_mm=DIP_F * 1000,
                                                     L_SLEEVE_mm=L_SLEEVE * 1000, DIP_mm=DIP * 1000,
                                                     V_cm=round((ZV - SOLE) * 100, 2), V_half_deg=math.degrees(V_HALF),
                                                     hem_cm=round((Z_HEM - SOLE) * 100, 2), TIP_X=TIP_X, S_TOP=S_TOP, S_BOT=S_BOT,
                                                     SLEEVE_GAP_mm=SLEEVE_GAP * 1000)), indent=1) + "\n",
    encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
