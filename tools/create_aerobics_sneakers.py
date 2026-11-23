"""Aerobics sneakers: white leather high-tops for HUM_F (camp shoes, projects/aerobics-footwear), stage 3c.

Reference: the turnaround sheet (projects/aerobics-leotard/art/source/reference/aerobics-turnaround.png), its
sneaker detail and breakdown panels and bottom view, and the leg crops in
projects/aerobics/review/footwear-sheet-heights.png. Plan: projects/aerobics/review/stage1-plan.md §4, §5 and
§12 (approved 2026-11-23, "yes, start with the sneakers").

What the sheet shows, and where it goes:
- a white leather high-top upper. A toe cap and a mudguard band running back into a heel counter form one
  overlay panel with a real step: the panel is cut out of the upper along its edge and raised OVER_T, with its
  own wall. The vamp and quarters between them stay at the base level.
- a padded collar, top z 0.18 at the back (plan §12.2), and a padded tongue standing to 0.20. Its top (FLAP, a
  piece of its own, 2026-11-23) stands on the collar's front, flares forward and rises to 0.222 in front of the
  leg warmer's bottom, as the sheet's front and side views show, with a plain tag
- eyestays (laid strips) with seven eyelets a side and flat laces criss-crossed. The bow is hidden under the
  leg warmer and left out (plan §4): the laces end in a knot above the top eyelets.
- a white cupsole: a rounded lip standing out from the upper, a groove line round the sidewall, and a light
  grey outsole wrapping a few mm up the side. The outsole's dotted tread goes in the NM/BM (stage 6).

The method is the Dorothy boots' (tools/create_dorothy_boots.py). The upper is a solid: a smooth union of a
shaft (the bare leg's convex sections, offset) and a foot box (a rounded box in each upright section). It is
sampled in rings perpendicular to a spine (upright shaft, an arc through the ankle, the foot line, a toe fan)
and cut at the cupsole's top line. The cupsole is a profile swept round the upper's footprint, closed by a
footbed and an underside. Eyestays, eyelets and laces settle on the upper until nothing crosses.

The feet and shins are masked (plan §5.5, Q5), so the body inside is hidden. The shoe is shaped as a sneaker
round a foot raised on its sole, as a real foot is, not wrapped round the game's foot at z 0. The report counts
the bare foot's vertices outside the shoe: they're hidden, but a low count says the proportions hold a foot.

Only the left shoe is built; meshlib.pair mirrors it. The HUM_F legs mirror each other to 0.0001 mm median
(1.5 mm at one vertex), measured 2026-11-23.

Numbers are [mine] unless marked: chosen from the sheet's proportions, the bare foot and real sneakers, for
the review sheet to confirm. [measured] values are the HUM_F body's.

Objects (collection AER_Footwear, material AER_Footwear, face attribute AER_Region), each holding both shoes:
  AER_SneakerUpper    base upper 1, overlay panel 2, its step wall 3, collar roll and lining 4  (Leather_Primary)
  AER_SneakerSole     cupsole 5, groove 6, outsole 7, footbed 8                               (Leather_Secondary)
  AER_SneakerFacings  eyestays 9 (Leather_Primary)
  AER_SneakerEyelets  eyelets 11
  AER_SneakerLaces    flat laces 12 (Cloth_Secondary)
  AER_SneakerTongue   the tongue's padded top 17 (Leather_Primary), its tag 10 (Leather_Secondary: off-white
                      like the soles, the user's pick 2026-11-23; it was pink, Cloth_Tertiary)

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/create_aerobics_sneakers.py -- [--save] [--report=<json>] [--landmarks=<json>]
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
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/aerobics/review/stage3c-sneakers.json"))
LANDMARKS = OPT.get("landmarks")
MM = ml.MM
LIFT = ml.LIFT
COLL, MAT, ATTR = "AER_Footwear", "AER_Footwear", "AER_Region"
REGIONS = dict(none=0, upper=1, overlay=2, step=3, collar=4, cupsole=5, groove=6, outsole=7, footbed=8,
               eyestay=9, tag=10, eyelet=11, lace=12, tongue=17)   # 13-16: the leg warmer's
FOOT_TOE_Y, FOOT_HEEL_Y = 0.146, -0.103     # the bare HUM_F foot's ends [measured]

# ------------------------------------------------------------------------------- cupsole
# Top line of the cupsole (where the upper goes into it) and the underside. The sheet's breakdown panel shows a
# chunky cupsole, about 30% of the shoe's height at the back and 0.7 of the toe box's height at the toe: heel
# 4.0 cm, ball 3.05 cm, the toe lifted 1.5 cm at the tip.
ZI_CTRL = ((-0.125, 0.046), (-0.105, 0.0425), (-0.060, 0.0400), (0.000, 0.0360), (0.050, 0.0320),
           (0.080, 0.0305), (0.100, 0.0310), (0.120, 0.0335), (0.140, 0.0375), (0.160, 0.0430), (0.175, 0.047))
ZB_CTRL = ((-0.125, 0.0075), (-0.115, 0.0030), (-0.104, 0.0), (0.085, 0.0), (0.100, 0.0015), (0.120, 0.0050),
           (0.140, 0.0095), (0.160, 0.0150), (0.175, 0.0185))
# The profile, outward from the upper's footprint. The lip stands CUP_W out, rounded by LIP_R; the sidewall
# flares FLARE more to the bottom; a V groove GROOVE_Z above the bottom; the grey outsole OUT_BAND up the side,
# set in OUT_STEP at its top edge; a bevel BEV onto the underside.
CUP_W, LIP_R, FLARE = 4.0 * MM, 1.6 * MM, 1.5 * MM
GROOVE_Z, GROOVE_H, GROOVE_D = 10.0 * MM, 1.6 * MM, 0.8 * MM
OUT_BAND, OUT_STEP, BEV = 4.0 * MM, 0.4 * MM, 1.5 * MM
SOLE_INNER, SOLE_GAP = 2.5 * MM, 0.3 * MM
SOLE_STEP, ARC_STEP = 5.0 * MM, 3.5 * MM    # stations along the sides by y; round the toe and heel by length
TOE_ARC, HEEL_ARC = 0.030, 0.030            # the ends swept along the outline
ACROSS = 8                                  # columns across the footbed and the underside

# ------------------------------------------------------------------------------- collar and tongue
# Plan §12.2: collar top 0.18 at the back, the tongue to 0.20; the warmer covers the shoe from 0.16 (back) and
# 0.18 (front) up.
COLLAR_BACK, COLLAR_FRONT = 0.180, 0.183
TONGUE, TONGUE_W, TONGUE_P = 0.017, 0.42, 4.0   # the tongue stands this far above the front collar; its
                                            # half-width (rad, round the spine) and the profile's power
TONGUE_LEAN = 1.5 * MM                      # the tongue's top leans back this much (negative: forward)
COLLAR_FACING, COLLAR_T, COLLAR_PAD = 0.008, 4.0 * MM, 3.0 * MM   # turned-in depth, thickness, padding bulge
ROLL = ((0.4 * MM, 1.8 * MM), (-2.0 * MM, 3.0 * MM), (-COLLAR_T, 1.8 * MM))   # the rolled top: out, up
N_COLLAR_MID = 2
Z_SPINE_TOP, Z_ARC = 0.172, 0.125

# ------------------------------------------------------------------------------- foot box
# An upright rounded box per y (centre XC, half-width A, top ZT), widest HW above the cupsole line, a toe
# ellipse from Y_TC to the tip. The bare foot [measured]: ball 8.9 cm wide (x 0.060-0.149 at y 0.08), top 0.068
# at y 0.02, 0.034 at 0.08, 0.024 at 0.12; toes to y 0.150 at x 0.079. Heights over it allow for the foot
# standing on the sole, as in a real shoe. The sheet's toe box is tall and round: about 1.4x the sole's height
# at the toe (breakdown panel), with the vamp rising steeply to the lacing.
XC_CTRL = ((-0.10, 0.0955), (-0.04, 0.0990), (0.02, 0.1030), (0.08, 0.1050), (0.12, 0.1010), (0.155, 0.0910))
A_CTRL = ((-0.10, 0.0330), (-0.06, 0.0365), (-0.02, 0.0390), (0.02, 0.0430), (0.06, 0.0485), (0.085, 0.0500),
          (0.11, 0.0490), (0.13, 0.0465), (0.15, 0.0430))
ZT_CTRL = ((-0.10, 0.118), (-0.03, 0.121), (0.00, 0.117), (0.02, 0.111), (0.04, 0.104), (0.06, 0.097),
           (0.08, 0.090), (0.10, 0.083), (0.12, 0.077), (0.14, 0.072))
Y_FOOT_BACK, Y_HC, Y_TC, Y_TIP = -0.109, -0.065, 0.110, 0.155
PT, PT_H = 0.62, 0.40                       # toe rounding in plan and height (1 = elliptic; lower is blunter)
HW, HB, NT, NB = 4 * MM, 8 * MM, 2.0, 4.0
FOOT_TOP = max(z for _, z in ZT_CTRL)
K_FILLET = 0.020                            # smooth union of shaft and foot (the instep)
DROP = 0.012                                # the solid runs this far under the cupsole line before its cut


def shaft_off(z):
    """The shaft's offset off the leg's convex section: 5 mm at the heel to 8 mm at the collar."""
    return 5.0 * MM + 3.0 * MM * ml.smoothstep(0.11, 0.17, z)


Z_TUBE, K_TUBE = 0.150, 0.006               # below Z_TUBE the shaft is never narrower than its section there
BULGE_BACK, BULGE_SIDE = 8 * MM, 2 * MM     # heel counter, below the ankle
FRONT_FULL = 6 * MM                         # the shaft's front fills forward below the collar: the lacing inclines
SPINE_FRONT_GAP = 0.028
COLS, NR = 64, 256
RING_STEP_SHAFT, RING_STEP_FOOT, RING_STEP_ARC_OUT = 0.012, 0.010, 0.010
TOE_AXIS_DROP = 0.015
TOE_STEP = 0.008

# ------------------------------------------------------------------------------- overlay panel
# One panel: a mudguard band OVER_MUD above the cupsole line all round, a toe cap whose edge crosses the vamp
# at CAP_Y_TOP and sweeps back down the sides to CAP_Y_SIDE, and a quarter overlay round the heel whose front
# edge runs diagonally from the mudguard at mid-foot up to the collar near the back (the sheet's breakdown
# panel; HEEL_EDGE: y by z). Corners rounded by a smooth minimum of OVER_K.
OVER_T = 1.5 * MM
OVER_MUD = 0.013
CAP_Y_TOP, CAP_Y_SIDE = 0.092, 0.070
HEEL_EDGE = ((0.050, 0.004), (0.080, -0.018), (0.110, -0.042), (0.140, -0.068), (0.163, -0.092), (0.172, -0.125))
OVER_K = 0.006

# ------------------------------------------------------------------------------- lacing
LACE_Y0 = 0.052                             # the eyestays start on the vamp here
LACE_RING_AHEAD = 1.5 * MM
FACING_W, FACING_T = 14 * MM, 1.2 * MM
FACING_STATIONS = 28
FACING_TOP_GAP = 3.0 * MM
GAP0, GAP1 = 6.0 * MM, 12.0 * MM            # half gap between the eyestays at the bottom and the top
N_EYELETS = 7                               # plan §4
ROWS_SPAN = (0.05, 0.92)
EYELET = dict(r=2.4 * MM, sides=12, profile=((0.85, 0.45), (0.62, 0.45), (0.52, 0.12), (0.0, 0.12)))
EYELET_IN = 5.0 * MM
LACE_W, LACE_T = 2.2 * MM, 0.7 * MM         # flat lace: half-width, half-thickness (4.4 x 1.4 mm; the sheet's are thin)
LACE_END_W = 0.6                            # the lace narrows to this fraction where it goes into an eyelet
LACE_CLEAR = 0.3 * MM
LACE_SLACK = 1.0 * MM
SECTION = ((1.0, 0.0), (1.0, 0.55), (0.55, 1.0), (-0.55, 1.0), (-1.0, 0.55), (-1.0, 0.0), (-1.0, -0.55),
           (-0.55, -1.0), (0.55, -1.0), (1.0, -0.55))   # (out, side) of a flat lace's section, as fractions
LACE_SIDES = len(SECTION)
KNOT_BELOW = 2.0 * MM                       # the knot's centre this far below the eyestays' top
# The tongue's padded top (2026-11-23): the sheet's front and side views show the tongue standing in front of the
# leg warmer's bottom. A tuck behind the shell's own tongue (fused to the collar) had to squeeze the warmer's 65 mm
# rolls into the 50 mm collar and read as a pinch. So the shell stays as approved and this padded top stands on the
# collar's front, flares forward under the warmer's lifted hem and rises in front of it. Rounded-rectangle outline
# (superellipse power), round edges (a slab whose thickness closes over T_EDGE at the border).
FLAP = dict(half_w=25.0 * MM, z_root=0.1855, z_flare=0.196, z_top=0.222, out=12.0 * MM, lean=2.0 * MM,
            t=6.0 * MM, power=4.0, gap=0.5 * MM, r_ref=0.060, across=23, up=16, edge=(0.8, 2.4, 4.5))
TAG = dict(w=20 * MM, z=(0.204, 0.214), t=0.8 * MM)   # the plain tag on the padded top's front

z_i, z_b = ml.pchip(ZI_CTRL), ml.pchip(ZB_CTRL)
XC, AW, ZT = ml.pchip(XC_CTRL), ml.pchip(A_CTRL), ml.pchip(ZT_CTRL)
HEEL_Y = ml.pchip(HEEL_EDGE)


def any_tree(part):
    return ml.tree_any(part.verts, part.faces)[0]


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k / 4


# =============================================================================== scene data
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_T = ml.world_mesh(body, triangles=True)
_col = body.data.color_attributes[0]
_g = np.zeros(len(BODY_V))
for loop in body.data.loops:                    # BYTE_COLOR reads back ~151 for the vanilla code 150
    _g[loop.vertex_index] = _col.data[loop.index].color[1] * 255
BODY_FEET = np.abs(_g - 150.5) < 2.5
LEG_T = [t for t in BODY_T if all(BODY_V[i].x > 0.02 and BODY_V[i].z < 0.40 for i in t)]
LEG = BVHTree.FromPolygons(BODY_V, LEG_T, all_triangles=True)


# =============================================================================== the solid
SHAFT_Z = [round(0.100 + 0.005 * i, 3) for i in range(24)]       # 0.100 .. 0.215
ANG = 360


class Solid:
    """The upper as a signed field: the shaft from the bare leg's convex sections, the foot box, their smooth
    union, open below the cupsole line."""

    def __init__(self):
        self.c, self.r = [], []
        for z in SHAFT_Z:
            o = (0.096, -0.056)
            for _ in range(2):
                pts = []
                for k in range(ANG):
                    a = math.tau * k / ANG
                    hit, _, _, _ = LEG.ray_cast(Vector((o[0], o[1], z)), Vector((math.cos(a), math.sin(a), 0.0)), 0.2)
                    if hit is not None:
                        pts.append((round(hit.x, 6), round(hit.y, 6)))
                hull = ml.hull2d(pts)
                o = ml.poly_centroid(hull)
            self.c.append(o)
            self.r.append([ml.ray_poly(o, (math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG)), hull,
                                       far=False) for k in range(ANG)])

    def section(self, x, y, z):
        zc = min(max(z, SHAFT_Z[0]), SHAFT_Z[-1])
        f = (zc - SHAFT_Z[0]) / 0.005
        i = min(int(f), len(SHAFT_Z) - 2)
        w = f - i
        cx = self.c[i][0] * (1 - w) + self.c[i + 1][0] * w
        cy = self.c[i][1] * (1 - w) + self.c[i + 1][1] * w
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        th = math.atan2(dy, dx) % math.tau
        fk = th / math.tau * ANG
        k = int(fk) % ANG
        k1 = (k + 1) % ANG
        u = fk - int(fk)
        R0 = self.r[i][k] * (1 - u) + self.r[i][k1] * u
        R1 = self.r[i + 1][k] * (1 - u) + self.r[i + 1][k1] * u
        return r, th, dy, R0 * (1 - w) + R1 * w

    def f_leg(self, x, y, z):
        r, th, dy, R = self.section(x, y, z)
        R += shaft_off(z)
        cb = max(0.0, -dy / r) if r > 1e-9 else 0.0          # cos of the angle from straight back
        R += (1 - ml.smoothstep(0.07, 0.11, z)) * (BULGE_BACK * cb ** 3 + BULGE_SIDE * cb)
        cf = max(0.0, dy / r) if r > 1e-9 else 0.0           # cos of the angle from straight ahead
        R += FRONT_FULL * cf ** 3 * ml.smoothstep(COLLAR_FRONT - 0.005, COLLAR_FRONT - 0.050, z)
        pad = COLLAR_PAD * ml.smoothstep(COLLAR_BACK - 0.024, COLLAR_BACK - 0.010, z)
        lean = TONGUE_LEAN * ml.smoothstep(COLLAR_FRONT - 0.010, COLLAR_FRONT + TONGUE, z)
        if pad > 0 or lean != 0:
            front = math.exp(-(((th - math.pi / 2 + math.pi) % math.tau - math.pi) / 0.6) ** 4)
            R += pad * (1 - front) - lean * front     # no padding on the tongue (front, +y); it leans
        return r - R

    def f_shaft(self, x, y, z):
        f = self.f_leg(x, y, z)
        if z < Z_TUBE:
            r, _, _, R = self.section(x, y, Z_TUBE)
            t = r - R - shaft_off(Z_TUBE)
            k = K_TUBE * ml.smoothstep(Z_TUBE, Z_TUBE - 0.015, z)
            h = max(k - abs(f - t), 0.0) / k if k > 0 else 0.0
            f = min(f, t) - h * h * k / 4
        return f

    @staticmethod
    def f_foot(x, y, z):
        if y <= Y_FOOT_BACK or y >= Y_TIP:
            return max(Y_FOOT_BACK - y, y - Y_TIP, z - FOOT_TOP) + 0.001
        zb = z_i(y)
        zt, a, hb = ZT(y), AW(y), HB
        if y > Y_TC:
            s = math.sqrt(max(0.0, 1 - ((y - Y_TC) / (Y_TIP - Y_TC)) ** 2))
            if s < 1e-4:
                return 0.001
            a *= s ** PT
            zt = zb + (zt - zb) * s ** PT_H
        elif y < Y_HC:
            s = math.sqrt(max(0.0, 1 - ((Y_HC - y) / (Y_HC - Y_FOOT_BACK)) ** 2))
            if s < 1e-4:
                return 0.001
            a *= s ** 0.5
        zw = zb + min(HW, 0.4 * (zt - zb))
        u = abs(x - XC(y)) / a
        if z >= zw:
            v = (z - zw) / (zt - zw)
            rho = (u ** NT + v ** NT) ** (1 / NT)
            return (rho - 1) * min(a, zt - zw)
        v = (zw - z) / hb
        rho = (u ** NB + v ** NB) ** (1 / NB)
        return (rho - 1) * min(a, hb)

    def f(self, p):
        x, y, z = p
        a, b = self.f_shaft(x, y, z), self.f_foot(x, y, z)
        h = max(K_FILLET - abs(a - b), 0.0) / K_FILLET
        u = min(a, b) - h * h * K_FILLET / 4
        return max(u, z_i(y) - DROP - z)

    def march(self, S, d, tmax=0.30, step=0.002):
        assert self.f(S) < 0, f"spine point {tuple(round(c, 4) for c in S)} lies outside the shoe"
        t0, t = 0.0, step
        while t < tmax:
            if self.f(S + d * t) > 0:
                lo, hi = t0, t
                for _ in range(22):
                    mid = (lo + hi) / 2
                    if self.f(S + d * mid) > 0:
                        hi = mid
                    else:
                        lo = mid
                return S + d * hi
            t0, t = t, t + step
        raise RuntimeError(f"ray from {tuple(S)} along {tuple(d)} never left the shoe")


# =============================================================================== upper
def frame(T):
    T = T.normalized()
    return T, Vector((0.0, T.z, -T.y)).normalized(), Vector((1.0, 0.0, 0.0))


def resample_ring(S, Bk, Xs, hits):
    """COLS points spaced evenly by length on each half (outer 0..pi, inner pi..2pi), and their angles."""
    out, angs = [], []
    half = NR // 2
    for lo in (0, half):
        seg = hits[lo:lo + half + 1] if lo == 0 else hits[half:] + hits[:1]
        cum = [0.0]
        for p, q in zip(seg, seg[1:]):
            cum.append(cum[-1] + (q - p).length)
        for j in range(COLS // 2):
            s = cum[-1] * j / (COLS // 2)
            k = max(0, min(len(seg) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
            w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
            p = seg[k].lerp(seg[k + 1], w)
            out.append(p)
            q = p - S
            angs.append(math.atan2(q.dot(Xs), q.dot(Bk)) % math.tau)
    return out, angs


def ring_at(solid, S, T):
    T, Bk, Xs = frame(T)
    hits = [solid.march(S, Bk * math.cos(math.tau * k / NR) + Xs * math.sin(math.tau * k / NR)) for k in range(NR)]
    pts, angs = resample_ring(S, Bk, Xs, hits)
    return dict(S=S, T=T, Bk=Bk, Xs=Xs, pts=pts, angs=angs)


def collar_h(phi):
    """The collar line by ring angle (0 back, pi front), and the tongue standing above it at the front."""
    dphi = (phi % math.tau) - math.pi
    return (COLLAR_BACK + (COLLAR_FRONT - COLLAR_BACK) * (1 - math.cos(phi)) / 2
            + TONGUE * math.exp(-abs(dphi / TONGUE_W) ** TONGUE_P))


def clip_upper(vs, fs, tags, snap=0.4 * MM):
    """Keep the shell above the cupsole line (z >= z_i(y)), cut exactly on it; tags follow their faces."""
    g_of = lambda p: p.z - z_i(p.y)
    vs = [v.copy() for v in vs]
    g = [g_of(v) for v in vs]
    for i, v in enumerate(vs):
        if abs(g[i]) < snap:
            v.z -= g[i]
            g[i] = 0.0
    cut = {}

    def on_edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in cut:
            pa, pb, ga = vs[a], vs[b], g[a]
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if (g_of(pa.lerp(pb, mid)) > 0) == (ga > 0):
                    lo = mid
                else:
                    hi = mid
            p = pa.lerp(pb, (lo + hi) / 2)
            p.z -= g_of(p)
            cut[key] = len(vs)
            vs.append(p)
            g.append(0.0)
        return cut[key]
    out, out_t = [], []
    for f, tg in zip(fs, tags):
        poly = []
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            if g[a] >= 0:
                poly.append(a)
            if g[a] * g[b] < 0:
                poly.append(on_edge(a, b))
        poly = [p for k, p in enumerate(poly) if p != poly[k - 1]]
        if len(set(poly)) >= 3 and any(g[p] > 0 for p in poly):
            out.append(tuple(poly))
            out_t.append(tg)
    used = sorted({i for f in out for i in f})
    remap = {old: new for new, old in enumerate(used)}
    return [vs[i] for i in used], [tuple(remap[i] for i in f) for f in out], out_t


def build_upper(solid):
    c = solid.c[SHAFT_Z.index(Z_ARC)]
    front = solid.march(Vector((c[0], c[1], Z_ARC)), Vector((0, 1, 0)))
    xs, ys = c[0], front.y - SPINE_FRONT_GAP
    rings = []
    down = Vector((0, 0, -1))
    n_sh = max(1, math.ceil((Z_SPINE_TOP - Z_ARC) / RING_STEP_SHAFT))
    for k in range(n_sh):
        rings.append(ring_at(solid, Vector((xs, ys, Z_SPINE_TOP - (Z_SPINE_TOP - Z_ARC) * k / n_sh)), down))
    # the foot line through the sections' mid-heights; an arc tangent to the spine and to it
    ya, yb = 0.03, 0.115
    za, zb = (z_i(ya) + ZT(ya)) / 2, (z_i(yb) + ZT(yb)) / 2
    k = (zb - za) / (yb - ya)
    z0 = za - k * ya
    A = Vector((xs, ys, Z_ARC))
    r = (A.z - z0 - k * A.y) / (math.sqrt(1 + k * k) + k)
    assert r > SPINE_FRONT_GAP * 1.5, f"ankle arc radius {r:.4f} too small: raise Z_ARC"
    cy, cz = A.y + r, A.z
    th_end = math.acos(-k / math.sqrt(1 + k * k))
    B_y = cy - r * math.cos(th_end)
    n_arc = max(8, math.ceil((r + 0.10) * th_end / RING_STEP_ARC_OUT))
    for i in range(n_arc + 1):
        th = th_end * i / n_arc
        y = cy - r * math.cos(th)
        S = Vector((xs + (XC(y) - xs) * i / n_arc, y, cz - r * math.sin(th)))
        rings.append(ring_at(solid, S, Vector((0, math.sin(th), -math.cos(th)))))
    T_foot = Vector((0, 1, k)).normalized()
    foot_ring = lambda y: ring_at(solid, Vector((XC(y), y, z0 + k * y)), T_foot)
    # one foot ring crosses the vamp at the lacing's lower end, the rest evenly either side of it
    y_al = LACE_Y0 + LACE_RING_AHEAD
    for _ in range(6):
        y_al += LACE_Y0 + LACE_RING_AHEAD - foot_ring(y_al)["pts"][COLS // 2].y
    n1 = round((y_al - B_y) / RING_STEP_FOOT)
    if n1 >= 1 and Y_TC - y_al > RING_STEP_FOOT / 2:
        n2 = max(1, round((Y_TC - y_al) / RING_STEP_FOOT))
        ys_foot = ([B_y + (y_al - B_y) * i / n1 for i in range(1, n1 + 1)]
                   + [y_al + (Y_TC - y_al) * i / n2 for i in range(1, n2 + 1)])
    else:
        n_foot = max(2, round((Y_TC - B_y) / RING_STEP_FOOT))
        ys_foot = [B_y + (Y_TC - B_y) * i / n_foot for i in range(1, n_foot + 1)]
    for y in ys_foot:
        rings.append(foot_ring(y))
    # toe: ring planes fan forward about a lateral axis under the toe, until one lies wholly under the line
    last = rings[-1]
    A = last["S"] + last["Bk"] * ((last["S"].z - (z_i(Y_TC) - TOE_AXIS_DROP)) / -last["Bk"].z)
    phi = math.atan2(-last["T"].z, last["T"].y)
    toe = []
    halve = 0
    while True:
        reach = max((p - A).length for p in (toe[-1] if toe else last)["pts"])
        step = TOE_STEP / reach / 2 ** halve
        phi += step
        T = Vector((0, math.cos(phi), -math.sin(phi)))
        U = Vector((0, math.sin(phi), math.cos(phi)))
        t, t_in = 0.0, None
        while t < 0.2:
            p = A + U * t
            p.x = XC(p.y)
            if solid.f(p) < 0:
                t_in = t if t_in is None else t_in
            elif t_in is not None:
                break
            t += 0.001
        S = A + U * ((t_in + t) / 2) if t_in is not None else A
        S.x = XC(S.y)
        if t_in is None or solid.f(S) >= 0:
            assert toe, "no toe rings"
            phi -= step
            halve += 1
            if halve > 6:
                break
            continue
        toe.append(ring_at(solid, S, T))
        if all(p.z < z_i(p.y) + 0.0003 for p in toe[-1]["pts"]):
            break
    apex = toe[-1]["S"]
    caps = [rg["pts"] for rg in toe]

    # collar: rows from the top shaft ring to the collar line, a rolled padded top, a turned-in facing
    top = rings[0]
    top_pts, inner = [], []
    rims = [[] for _ in ROLL]
    mids = [[] for _ in range(N_COLLAR_MID)]
    up = Vector((0, 0, 1))
    for p, a in zip(top["pts"], top["angs"]):
        zc = collar_h(a)
        d = Vector((p.x - xs, p.y - ys, 0.0)).normalized()
        q = solid.march(Vector((xs, ys, zc)), d)
        top_pts.append(q)
        for m in range(N_COLLAR_MID):
            t = (m + 1) / (N_COLLAR_MID + 1)
            mids[m].append(solid.march(Vector((xs, ys, Z_SPINE_TOP + (zc - Z_SPINE_TOP) * t)), d))
        for m, (o, h) in enumerate(ROLL):
            rims[m].append(q + d * o + up * h)
        inner.append(solid.march(Vector((xs, ys, zc - COLLAR_FACING)), d) - d * COLLAR_T)

    rows = ([inner] + list(reversed(rims)) + [top_pts] + list(reversed(mids))
            + [rg["pts"] for rg in rings] + caps)
    n_head = 1 + len(ROLL) + 1 + N_COLLAR_MID
    vs = [v for row in rows for v in row] + [apex]
    fs, tags = [], []
    for a in range(len(rows) - 1):
        for j in range(COLS):
            j1 = (j + 1) % COLS
            fs.append((a * COLS + j, a * COLS + j1, (a + 1) * COLS + j1, (a + 1) * COLS + j))
            tags.append(REGIONS["collar"] if a < 1 + len(ROLL) else REGIONS["upper"])
    ap = len(vs) - 1
    base = (len(rows) - 1) * COLS
    for j in range(COLS):
        fs.append((base + j, base + (j + 1) % COLS, ap))
        tags.append(REGIONS["upper"])
    probe = fs[n_head * COLS + COLS // 4]
    cen = sum((vs[i] for i in probe), Vector()) / 4
    if ml.newell(vs, list(probe)).dot(Vector((cen.x - xs, cen.y - ys, 0))) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    vs, fs, tags = clip_upper(vs, fs, tags)
    info = dict(spine=(round(xs, 4), round(ys, 4)), arc_r=round(r, 4), arc_deg=round(math.degrees(th_end), 1),
                arc_rings=n_arc + 1, foot_rings=len(ys_foot), toe_rings=len(toe), rings=len(rows) + 1,
                arc_end_y=round(B_y, 4))
    return vs, fs, tags, rows, (xs, ys), info


# =============================================================================== overlay panel
def g_overlay(p):
    """Negative inside the overlay panel: the mudguard band, the toe cap and the heel counter, corners rounded."""
    h = p.z - z_i(p.y)
    g_mud = h - OVER_MUD
    zc = z_i(p.y) + 0.010
    psi = math.atan2(max(p.z - zc, 0.0), abs(p.x - XC(min(max(p.y, -0.10), Y_TIP))) + 1e-6)
    g_cap = CAP_Y_SIDE + (CAP_Y_TOP - CAP_Y_SIDE) * ml.smoothstep(0.0, math.pi / 2, psi) - p.y
    g_heel = p.y - HEEL_Y(p.z)
    return smin(smin(g_mud, g_cap, OVER_K), g_heel, OVER_K)


def split_field(vs, fs, tags, gfun):
    """Cut the faces along gfun = 0. A crossing within 12% of an edge's end moves to that end (no slivers).
    Returns vertices, faces, tags and per face whether it lies inside (g <= 0)."""
    vs = [v.copy() for v in vs]
    g = [gfun(v) for v in vs]
    for f in fs:                                  # snap near-crossings onto the nearer vertex
        for a, b in zip(f, f[1:] + f[:1]):
            if g[a] * g[b] < 0:
                t = g[a] / (g[a] - g[b])
                if t < 0.12:
                    g[a] = 0.0
                elif t > 0.88:
                    g[b] = 0.0
    cut = {}

    def on_edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in cut:
            pa, pb, ga = vs[a], vs[b], g[a]
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if (gfun(pa.lerp(pb, mid)) > 0) == (ga > 0):
                    lo = mid
                else:
                    hi = mid
            cut[key] = len(vs)
            vs.append(pa.lerp(pb, (lo + hi) / 2))
            g.append(0.0)
        return cut[key]

    def split(f):
        pin, pout = [], []
        n = len(f)
        for k in range(n):
            a, b = f[k], f[(k + 1) % n]
            if g[a] <= 0:
                pin.append(a)
            if g[a] >= 0:
                pout.append(a)
            if g[a] * g[b] < 0:
                c = on_edge(a, b)
                pin.append(c)
                pout.append(c)
        return [(p, ins) for p, ins in ((pin, True), (pout, False)) if len(set(p)) >= 3]
    out_f, out_t, inside = [], [], []
    for f, tg in zip(fs, tags):
        gs = [g[i] for i in f]
        if all(x >= 0 for x in gs) or all(x <= 0 for x in gs):
            out_f.append(tuple(f))
            out_t.append(tg)
            inside.append(all(x <= 0 for x in gs) and any(x < 0 for x in gs))
            continue
        changes = sum(1 for k in range(len(f)) if gs[k] * gs[(k + 1) % len(f)] < 0
                      or (gs[k] == 0 and gs[k - 1] * gs[(k + 1) % len(f)] < 0))
        pieces = [f] if changes <= 2 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
        for piece in pieces:
            gp = [g[i] for i in piece]
            if all(x >= 0 for x in gp) or all(x <= 0 for x in gp):
                out_f.append(tuple(piece))
                out_t.append(tg)
                inside.append(all(x <= 0 for x in gp) and any(x < 0 for x in gp))
                continue
            for poly, ins in split(piece):
                out_f.append(tuple(poly))
                out_t.append(tg)
                inside.append(ins)
    return vs, out_f, out_t, inside


def raise_panel(vs, fs, tags, inside):
    """Offset the inside faces OVER_T along the vertex normals, with a wall of its own vertices (hard edges)
    along the panel's edge. Vertices on the open bottom edge stay on the cupsole line."""
    nrm = [Vector() for _ in vs]
    for f in fs:
        n = ml.newell(vs, f)
        for i in f:
            nrm[i] += n
    nrm = [n.normalized() for n in nrm]
    on_line = [abs(v.z - z_i(v.y)) < 1e-5 for v in vs]

    def lifted(i):
        p = vs[i] + nrm[i] * OVER_T
        if on_line[i] or p.z < z_i(p.y):          # a normal tilted down near the toe must not take it under
            p.z = z_i(p.y)
        return p
    in_v = {i for f, ins in zip(fs, inside) if ins for i in f}
    out_v = {i for f, ins in zip(fs, inside) if not ins for i in f}
    V = [v.copy() for v in vs]
    up = {}
    for i in in_v:
        if i in out_v:
            up[i] = len(V)
            V.append(lifted(i))
        else:
            V[i] = lifted(i)
            up[i] = i
    F, T = [], []
    for f, tg, ins in zip(fs, tags, inside):
        if ins:
            F.append(tuple(up[i] for i in f))
            T.append(REGIONS["overlay"])
        else:
            F.append(tuple(f))
            T.append(tg)
    edges = {}
    for fi, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append(fi)
    walls = 0
    for (a, b), fl in edges.items():
        if len(fl) != 2 or inside[fl[0]] == inside[fl[1]]:
            continue
        fo = fl[0] if not inside[fl[0]] else fl[1]
        base = len(V)
        V += [vs[a].copy(), vs[b].copy(), V[up[b]].copy(), V[up[a]].copy()]
        cen = sum((vs[i] for i in fs[fo]), Vector()) / len(fs[fo])
        F.append(ml.orient(V, (base, base + 1, base + 2, base + 3), cen - (vs[a] + vs[b]) / 2))
        T.append(REGIONS["step"])
        walls += 1
    return V, F, T, walls


# =============================================================================== sole
def footprint(solid, grow, n=360):
    """The upper's outline just above the cupsole line, counter-clockwise in plan, grown by `grow` (the panel
    raised on it)."""
    cx, cy = XC(0.02), 0.02
    g = lambda x, y: solid.f(Vector((x, y, z_i(y) + 0.0002)))
    assert g(cx, cy) < 0
    pts = []
    for k in range(n):
        a = math.tau * k / n
        dx, dy = math.cos(a), math.sin(a)
        t0, t = 0.0, 0.002
        while g(cx + dx * t, cy + dy * t) < 0:
            t0, t = t, t + 0.002
        for _ in range(24):
            mid = (t0 + t) / 2
            if g(cx + dx * mid, cy + dy * mid) < 0:
                t0 = mid
            else:
                t = mid
        pts.append((cx + dx * (t + grow), cy + dy * (t + grow)))
    return pts


def smooth_closed(pts, passes):
    for _ in range(passes):
        n = len(pts)
        pts = [((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % n][0]) / 4,
                (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % n][1]) / 4) for i in range(n)]
    return pts


class Outline:
    """A closed counter-clockwise plan outline resampled every `step`: points, outward normals, arc length."""

    def __init__(self, pts, step=0.001):
        loop = pts + pts[:1]
        cum = [0.0]
        for a, b in zip(loop, loop[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.L = cum[-1]
        self.n = max(16, round(self.L / step))
        self.ds = self.L / self.n
        self.p = []
        k = 0
        for i in range(self.n):
            s = self.ds * i
            while cum[k + 1] < s:
                k += 1
            w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
            a, b = loop[k], loop[k + 1]
            self.p.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
        self.nrm = []
        for i in range(self.n):
            a, b = self.p[i - 3], self.p[(i + 3) % self.n]
            tx, ty = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(tx, ty)
            self.nrm.append((ty / ln, -tx / ln))

    def at(self, s):
        f = (s % self.L) / self.ds
        i = int(f) % self.n
        j = (i + 1) % self.n
        w = f - int(f)
        p = tuple(self.p[i][c] * (1 - w) + self.p[j][c] * w for c in (0, 1))
        nx, ny = (self.nrm[i][c] * (1 - w) + self.nrm[j][c] * w for c in (0, 1))
        ln = math.hypot(nx, ny)
        return p, (nx / ln, ny / ln)

    def cross(self, y, side):
        best = None
        for i in range(self.n):
            a, b = self.p[i], self.p[(i + 1) % self.n]
            if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
                t = (y - a[1]) / (b[1] - a[1])
                x = a[0] + (b[0] - a[0]) * t
                if best is None or (x - best[0]) * side > 0:
                    best = (x, (i + t) * self.ds)
        return best[1]


def edge_sag(V, F):
    """How far the upper's open bottom edge, as meshed, dips under the cupsole line between its vertices."""
    count = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            count[k] = count.get(k, 0) + 1
    on = lambda p: abs(p.z - z_i(p.y)) < 1e-5
    sag = 0.0
    for (a, b), n in count.items():
        p, q = V[a], V[b]
        if n == 1 and on(p) and on(q):
            for t in (0.25, 0.5, 0.75):
                r = p.lerp(q, t)
                sag = max(sag, z_i(r.y) - r.z)
    return sag


# sole_profile's spans by the index of the point they start at
PROFILE_BANDS = (["cupsole"] * 5 + ["groove"] * 2 + ["cupsole"] + ["outsole"] * 4)
EDGE_OUT = 4                                 # the lip's outermost point


def sole_profile(px, py, nx, ny, top):
    """From the footbed's edge under the upper, over the lip, down the sidewall with its groove, onto the grey
    outsole band and round the bevel to the underside's edge. Each point's height follows the cupsole line
    and the underside at its own y: at the toe the line rises 0.3 mm per mm."""
    out = []

    def P(d, z_fn):
        x, y = px + nx * d, py + ny * d
        out.append(Vector((x, y, z_fn(y))))
    z_lip = lambda y: top(y) - LIP_R

    def w(z, y):
        return CUP_W + FLARE * (z_lip(y) - z) / max(z_lip(y) - z_b(y), 1e-6)
    P(-SOLE_INNER, top)
    P(CUP_W - LIP_R, top)
    for ang in (35, 65):
        a = math.radians(ang)
        P(CUP_W - LIP_R + LIP_R * math.sin(a), lambda y, a=a: z_lip(y) + LIP_R * math.cos(a))
    P(CUP_W, z_lip)
    # the sidewall's offsets are taken at the station's own y (they vary slowly); heights at each point's y
    zb0 = z_b(py)
    for dz, inset in ((GROOVE_Z + GROOVE_H / 2, 0.0), (GROOVE_Z, GROOVE_D), (GROOVE_Z - GROOVE_H / 2, 0.0),
                      (OUT_BAND, 0.0)):
        P(w(zb0 + dz, py) - inset, lambda y, dz=dz: z_b(y) + dz)
    P(w(zb0 + OUT_BAND, py) - OUT_STEP, lambda y: z_b(y) + OUT_BAND - 0.2 * MM)
    P(w(zb0 + BEV, py) - OUT_STEP, lambda y: z_b(y) + BEV)
    P(w(zb0, py) - OUT_STEP - BEV * 0.35, lambda y: z_b(y) + BEV * 0.25)
    P(w(zb0, py) - OUT_STEP - BEV, z_b)
    return out


def build_sole(solid, upper_v, upper_f):
    ol = Outline(smooth_closed(footprint(solid, OVER_T), 2))
    sag = edge_sag(upper_v, upper_f)
    top = lambda y: z_i(y) - SOLE_GAP - sag
    ys = [p[1] for p in ol.p]
    y_h, y_t = min(ys) + HEEL_ARC, max(ys) - TOE_ARC
    n = max(2, round((y_t - y_h) / SOLE_STEP)) + 1
    st = [y_h + (y_t - y_h) * i / (n - 1) for i in range(n)]
    sA = [ol.cross(y, 1) for y in st]
    sB = [ol.cross(y, -1) for y in st]

    def arc(s0, s1):
        D = (s1 - s0) % ol.L
        m = max(2, round(D / ARC_STEP))
        return [(s0 + D * i / m) % ol.L for i in range(1, m)]
    toe, heel = arc(sA[-1], sB[-1]), arc(sB[0], sA[0])
    ring = sA + toe + list(reversed(sB)) + heel
    iA = list(range(n))
    iB = [n + len(toe) + (n - 1 - i) for i in range(n)]
    i_toe = list(range(n, n + len(toe)))
    i_heel = list(range(2 * n + len(toe), len(ring)))
    V = []
    for s in ring:
        (px, py), (nx, ny) = ol.at(s)
        V += sole_profile(px, py, nx, ny, top)
    K = len(V) // len(ring)
    R = len(ring)
    assert K - 1 == len(PROFILE_BANDS), "PROFILE_BANDS does not match sole_profile"
    side = [(j * K + k, j * K + k + 1, ((j + 1) % R) * K + k + 1, ((j + 1) % R) * K + k)
            for j in range(R) for k in range(K - 1)]
    j_ref = iA[n // 2]
    f_ref = side[j_ref * (K - 1) + 4]                        # the sidewall on the outer side
    (px, py), (nx, ny) = ol.at(ring[j_ref])
    if ml.newell(V, list(f_ref)).dot(Vector((nx, ny, 0))) < 0:
        side = [tuple(reversed(f)) for f in side]

    def cap(level, z_fn, down):
        rows = []
        for i in range(n):
            a, b = iA[i] * K + level, iB[i] * K + level
            row = [a]
            for j in range(1, ACROSS):
                p = V[a].lerp(V[b], j / ACROSS)
                p.z = z_fn(p.y)
                row.append(len(V))
                V.append(p)
            rows.append(row + [b])
        quads = [(rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])
                 for i in range(n - 1) for j in range(ACROSS)]

        def fan(loop):
            cx = sum(V[k].x for k in loop) / len(loop)
            cy = sum(V[k].y for k in loop) / len(loop)
            c = len(V)
            V.append(Vector((cx, cy, z_fn(cy))))
            return [(c, loop[j], loop[(j + 1) % len(loop)]) for j in range(len(loop))]
        toe_loop = [rows[-1][0]] + [j * K + level for j in i_toe] + [rows[-1][-1]] + rows[-1][-2:0:-1]
        heel_loop = [rows[0][-1]] + [j * K + level for j in i_heel] + [rows[0][0]] + rows[0][1:-1]
        tris = fan(toe_loop) + fan(heel_loop)
        faces = quads + tris
        ref = Vector((0, 0, -1 if down else 1))
        return [ml.orient(V, f, ref) for f in faces]
    tags = [REGIONS[PROFILE_BANDS[k]] for j in range(R) for k in range(K - 1)]
    footbed = cap(0, top, False)
    under = cap(K - 1, z_b, True)
    F = side + footbed + under
    tags += [REGIONS["footbed"]] * len(footbed) + [REGIONS["outsole"]] * len(under)
    sole = ml.Part()
    sole.add(V, F, tags)
    ys_v = [v.y for v in V]
    ball = 0.0
    for y in np.arange(0.045, 0.106, 0.005):
        xs_b = [v.x for v in V if abs(v.y - y) < 0.004]
        if xs_b:
            ball = max(ball, max(xs_b) - min(xs_b))
    outline = [(V[j * K + EDGE_OUT].x, V[j * K + EDGE_OUT].y) for j in range(R)]
    info = dict(edge_sag_mm=round(sag / MM, 2), stations=n, ring=R,
                toe_past_cm=round((max(ys_v) - FOOT_TOE_Y) * 100, 2),
                heel_past_cm=round((FOOT_HEEL_Y - min(ys_v)) * 100, 2), length_cm=round((max(ys_v) - min(ys_v)) * 100, 2),
                ball_cm=round(ball * 100, 2),
                height_mm={f"y {y:+.2f}": round((z_i(y) - z_b(y)) / MM, 1) for y in (-0.08, 0.0, 0.08, 0.14)})
    lip = [V[j * K + EDGE_OUT] for j in range(R)]
    lm = {"toe lip": max(lip, key=lambda v: v.y), "heel lip": min(lip, key=lambda v: v.y)}
    return sole, outline, info, lm


# =============================================================================== lacing
def lace_path(trees, up_tree, pts, w, n_dense=24):
    """A dense path along the polyline pts: per sample the surface point and normal under it, the direction,
    the side, and the highest surface across the lace's width (5 samples)."""
    dense = []
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + (b - a).length)
    for i in range(n_dense + 1):
        s = total * i / n_dense
        k = max(0, min(len(pts) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
        f = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
        dense.append(pts[k].lerp(pts[k + 1], f))
    out = []
    for i, p in enumerate(dense):
        q, n, _, _ = up_tree.find_nearest(p)
        a = dense[min(i + 1, n_dense)] - dense[max(i - 1, 0)]
        side = a.cross(n).normalized()
        h = max(ml.top_of(trees, q + side * s, n) for s in (-w, -w / 2, 0.0, w / 2, w))
        out.append((q, n, a.normalized(), side, h, total * i / n_dense))
    return out, total


def lace_stations(path, total, idx, extra, taper):
    sts = []
    for j, i in enumerate(idx):
        lo = idx[j - 1] if j > 0 else i
        hi = idx[j + 1] if j + 1 < len(idx) else i
        h = max(p[4] for p in path[lo:hi + 1]) + extra[j]
        q, n, along, side, _, s = path[i]
        end = min(s, total - s)
        w = LACE_W * (LACE_END_W + (1 - LACE_END_W) * ml.smoothstep(0.0, 0.006, end)) if taper else LACE_W
        sts.append(dict(c=q + n * (h + LACE_CLEAR + LACE_T), out=n, side=side, along=along, w=w))
    return sts


def flat_tube(sts):
    """A flat lace along stations: SECTION scaled by LACE_T (out) and the station's half-width (side), ends
    capped. Faces: (len - 1) * LACE_SIDES quads, then 2 * LACE_SIDES cap triangles."""
    V, F = [], []
    n = len(sts)
    for st in sts:
        V += [st["c"] + st["out"] * (o * LACE_T) + st["side"] * (s * st["w"]) for o, s in SECTION]
    for s in range(n - 1):
        mid = (sts[s]["c"] + sts[s + 1]["c"]) / 2
        for k in range(LACE_SIDES):
            k1 = (k + 1) % LACE_SIDES
            q = [s * LACE_SIDES + k, s * LACE_SIDES + k1, (s + 1) * LACE_SIDES + k1, (s + 1) * LACE_SIDES + k]
            cen = sum((V[i] for i in q), Vector()) / 4
            F.append(ml.orient(V, q, cen - mid))
    for s, sign in ((0, -1), (n - 1, 1)):
        apex = len(V)
        V.append(sts[s]["c"] + sts[s]["along"] * (sign * LACE_T * 0.8))
        for k in range(LACE_SIDES):
            F.append(ml.orient(V, (s * LACE_SIDES + k, s * LACE_SIDES + (k + 1) % LACE_SIDES, apex),
                               sts[s]["along"] * sign))
    return V, F


def build_lacing(upper, rows):
    up_tree = any_tree(upper)
    centre = list(reversed([row[COLS // 2] for row in rows[1 + len(ROLL):]]))
    i0 = next(i for i, p in enumerate(centre) if p.y <= LACE_Y0 + 1e-9 and p.z > 0.05)
    line = centre[max(0, i0 - 1):]
    at, length = ml.polyline(line)
    s0 = next(s for s in np.linspace(0, length, 2000) if at(s)[0].y <= LACE_Y0)
    s1 = next(s for s in np.linspace(length, 0, 2000) if at(s)[0].z <= COLLAR_FRONT - FACING_TOP_GAP)
    facings, metal = ml.Part(), ml.Part()
    settled = {}
    ns = FACING_STATIONS
    offs = (0.0, FACING_W / 2, FACING_W)
    tops = {}
    for sign in (1, -1):
        secs = []
        for i in range(ns + 1):
            s = s0 + (s1 - s0) * i / ns
            c, t = at(s)
            q, n, _, _ = up_tree.find_nearest(c)
            lat = t.cross(n).normalized()
            if lat.x * sign < 0:
                lat = -lat
            g = GAP0 + (GAP1 - GAP0) * i / ns
            sec = []
            for o in offs:
                p, nrm, _, _ = up_tree.find_nearest(q + lat * (g + o))
                sec.append((p, nrm))
            secs.append(sec)
        for _ in range(3):
            secs = [secs[0]] + [[up_tree.find_nearest((secs[s - 1][k][0] + secs[s][k][0] * 2 + secs[s + 1][k][0])
                                                      / 4)[:2] for k in range(len(offs))]
                                for s in range(1, ns)] + [secs[-1]]
        V, F, settled[f"eyestay {sign:+d}"], tops[sign] = ml.lay_strap(secs, [up_tree], FACING_T)
        facings.add(V, F, [REGIONS["eyestay"]] * len(F))
    f_tree = any_tree(facings)
    anchor, marks = {}, {}
    a_in = EYELET_IN / (FACING_W / 2)
    for sign in (1, -1):
        for e in range(N_EYELETS):
            f = (ROWS_SPAN[0] + (ROWS_SPAN[1] - ROWS_SPAN[0]) * e / (N_EYELETS - 1)) * ns
            i, w = min(int(f), ns - 1), f - min(int(f), ns - 1)
            sec0, sec1 = tops[sign][i], tops[sign][i + 1]
            corners = [sec0[0], sec0[1], sec1[0], sec1[1]]
            wts = [(1 - w) * (1 - a_in), (1 - w) * a_in, w * (1 - a_in), w * a_in]
            c = sum((p * k for (p, _), k in zip(corners, wts)), Vector())
            nrm = sum((nn * k for (_, nn), k in zip(corners, wts)), Vector()).normalized()
            V, F, hb, axis = ml.dome([f_tree], c, nrm, EYELET["r"], EYELET["sides"], EYELET["profile"])
            metal.add(V, F, [REGIONS["eyelet"]] * len(F))
            anchor[sign, e] = c + axis * (hb + EYELET["profile"][-1][1] * MM)
            marks[sign, e] = c
    m_tree = any_tree(metal)
    laces = ml.Part()

    def add_lace(pts, n_st=tuple(range(0, 25, 3)), name=None, slack=0.0, taper=True):
        laid = [any_tree(laces)] if laces.faces else []
        trees_now = [up_tree, f_tree, m_tree] + laid
        path, total = lace_path(trees_now, up_tree, pts, LACE_W)
        n = len(n_st)
        arch = [slack * math.sin(math.pi * j / (n - 1)) for j in range(n)]
        extra = [0.0] * n
        for _ in range(16):
            V, F = flat_tube(lace_stations(path, total, list(n_st), [a + x for a, x in zip(arch, extra)], taper))
            t, owner = ml.tree_any(V, F)
            bad = {owner[i] for tr in trees_now for i, _ in t.overlap(tr)}
            if not bad:
                break
            for fi in bad:
                seg = (fi // LACE_SIDES if fi < LACE_SIDES * (n - 1)
                       else (0 if fi < LACE_SIDES * n else n - 2))
                extra[seg] += 0.2 * MM
                extra[seg + 1] += 0.2 * MM
        settled[name or f"lace {len(settled)}"] = round(max(extra) / MM, 2)
        laces.add(V, F, [REGIONS["lace"]] * len(F))

    L = lambda e: anchor[-1, e]
    Rr = lambda e: anchor[1, e]
    cross = dict(slack=LACE_SLACK)
    add_lace([L(0), Rr(0)], name="bottom bar", **cross)
    for e in range(N_EYELETS - 1):
        first, second = (([L(e), Rr(e + 1)], [Rr(e), L(e + 1)]) if e % 2 == 0
                         else ([Rr(e), L(e + 1)], [L(e), Rr(e + 1)]))
        add_lace(first, **cross)
        add_lace(second, **cross)
    # the knot: both ends meet on the tongue between the eyestays' tops; the bow above it is under the warmer
    kc, kt = at(s1 - KNOT_BELOW)
    kq, kn, _, _ = up_tree.find_nearest(kc)
    e_u = (kt - kn * kt.dot(kn)).normalized()
    e_l = e_u.cross(kn).normalized()
    if e_l.x < 0:
        e_l = -e_l
    on = lambda u, v: kq + e_l * (u * MM) + e_u * (v * MM)
    top_e = N_EYELETS - 1
    add_lace([L(top_e), on(-3.0, 0.0)], name="knot in L")
    add_lace([Rr(top_e), on(3.0, 0.0)], name="knot in R")
    add_lace([on(-5.5, 1.0), on(5.5, 1.0)], name="knot", taper=False)
    info = dict(lacing_mm=round((s1 - s0) * 1000), rows_z=[round(marks[1, e].z, 4) for e in range(N_EYELETS)],
                settle_mm={k: v for k, v in settled.items() if v > 0.3})
    lm = {f"{'outer' if sg > 0 else 'inner'} eyelet {e}": marks[sg, e] for sg in (1, -1) for e in range(N_EYELETS)}
    lm["tongue top"] = max(centre, key=lambda p: p.z)
    return facings, metal, laces, info, lm


def build_flap(solid, trees):
    """The tongue's padded top (FLAP), on the collar's front, with the tag on its front. Returns (part, info)."""
    F = FLAP
    cx, cy = solid.c[SHAFT_Z.index(0.190)]

    def d_of(a):
        return Vector((math.sin(a), math.cos(a), 0.0))

    def r_root(a):
        """The shell's outermost face at the root's heights, plus the gap and half the thickness."""
        d, best = d_of(a), 0.0
        for z in np.linspace(F["z_root"] - 0.0045, F["z_root"] + 0.002, 8):
            o = Vector((cx, cy, z)) + d * 0.15
            for tr in trees:
                hit = tr.ray_cast(o, -d, 0.15)[0]
                if hit is not None:
                    best = max(best, (Vector((hit.x, hit.y, 0)) - Vector((cx, cy, 0))).length)
        assert best > 0, f"no shell under the tongue's top at {math.degrees(a):.1f} deg"
        return best + F["gap"] + F["t"] / 2

    vs = np.linspace(-1.0, 1.0, 81)
    rr = [r_root(v * F["half_w"] / F["r_ref"]) for v in vs]
    rr = np.convolve(np.pad(rr, 4, mode="edge"), np.ones(9) / 9, mode="valid")    # a smooth root line

    def top_z(v):
        return F["z_flare"] + (F["z_top"] - F["z_flare"]) * max(0.0, 1 - abs(v) ** F["power"]) ** (1 / F["power"])

    def mid(v, s):
        a = v * F["half_w"] / F["r_ref"]
        z = F["z_root"] + (top_z(v) - F["z_root"]) * s
        u = min(1.0, (z - F["z_root"]) / (F["z_flare"] - F["z_root"]))
        r = float(np.interp(v, vs, rr)) + F["out"] * (1 - (1 - u) ** 2)
        r += F["lean"] * max(0.0, (z - F["z_flare"]) / (F["z_top"] - F["z_flare"]))
        return Vector((cx, cy, z)) + d_of(a) * r

    def normal(v, s, e=1e-3):
        dv = mid(min(v + e, 1), s) - mid(max(v - e, -1), s)
        ds = mid(v, min(s + e, 1)) - mid(v, max(s - e, 0))
        n = dv.cross(ds).normalized()
        p = mid(v, s)
        return n if n.dot(Vector((p.x - cx, p.y - cy, 0))) > 0 else -n

    def half_t(v, s):
        h = (top_z(v) - F["z_root"]) * 1000                         # mm, the height of this column
        d = min((1 - abs(v)) * F["half_w"] * 1000, s * h, (1 - s) * h)
        rho = F["t"] / 2 * 1000
        x = min(d, rho) / rho
        return F["t"] / 2 * math.sqrt(max(0.0, 1 - (1 - x) ** 2))

    def params(n, length_mm):
        e = [d / length_mm for d in F["edge"] if d / length_mm < 0.3]
        inner = list(np.linspace(e[-1] if e else 0.0, 1 - (e[-1] if e else 0.0), n - 2 * len(e)))
        return [0.0] + e[:-1] + inner + [1 - x for x in reversed(e[:-1])] + [1.0]

    v_list = [2 * x - 1 for x in params(F["across"], 2 * F["half_w"] * 1000)]
    U = len(v_list)
    grid_s = []
    for v in v_list:
        h = (top_z(v) - F["z_root"]) * 1000
        sl = params(F["up"], h)
        grid_s.append(sl)
    V_ = len(grid_s[0])
    assert all(len(sl) == V_ for sl in grid_s), "the rows per column differ: raise FLAP['up']"
    verts, index = [], {}
    for i, v in enumerate(v_list):
        for j, s in enumerate(grid_s[i]):
            p, n, h = mid(v, s), normal(v, s), half_t(v, s)
            if i in (0, U - 1) or j in (0, V_ - 1):
                index[i, j, 0] = index[i, j, 1] = len(verts)
                verts.append(p)
            else:
                index[i, j, 0] = len(verts)
                verts.append(p + n * h)
                index[i, j, 1] = len(verts)
                verts.append(p - n * h)
    faces = []
    for i in range(U - 1):
        for j in range(V_ - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            faces.append(tuple(index[a, b, 0] for a, b in q))
            faces.append(tuple(index[a, b, 1] for a, b in reversed(q)))
    # outward on the front: the middle front face's normal points away from the axis
    f0 = faces[2 * ((U // 2) * (V_ - 1) + V_ // 2)]
    cen = sum((verts[k] for k in f0), Vector()) / 4
    if ml.newell(verts, list(f0)).dot(Vector((cen.x - cx, cen.y - cy, 0))) < 0:
        faces = [tuple(reversed(f)) for f in faces]
    part = ml.Part()
    part.add(verts, faces, [REGIONS["tongue"]] * len(faces))
    # the tag, laid on the front
    flap_tree = ml.tree_any(verts, faces)[0]
    half = TAG["w"] / 2 / F["half_w"]

    def front(v, z):
        s = (z - F["z_root"]) / (top_z(v) - F["z_root"])
        return mid(v, s) + normal(v, s) * half_t(v, s), normal(v, s)
    secs = [[front(v, z) for z in np.linspace(TAG["z"][0], TAG["z"][1], 4)] for v in np.linspace(-half, half, 9)]
    tv, tf, lift, _ = ml.lay_strap(secs, [flap_tree], TAG["t"])
    part.add(tv, tf, [REGIONS["tag"]] * len(tf))
    root_mm = [round(float(r - F["t"] / 2 - F["gap"]) * 1000, 1) for r in (rr[0], rr[40], rr[-1])]
    return part, dict(centre=(round(cx, 4), round(cy, 4)), shell_at_root_mm=root_mm, faces=len(faces),
                      top=F["z_top"], tag_lift_mm=lift)


# =============================================================================== assemble
solid = Solid()
uv, uf, ut, rows, spine, info_u = build_upper(solid)
uv, uf, ut, inside = split_field(uv, uf, ut, g_overlay)
uv, uf, ut, n_walls = raise_panel(uv, uf, ut, inside)
upper = ml.Part()
upper.add(uv, uf, ut)
info_u["overlay"] = dict(faces=sum(1 for t in ut if t == REGIONS["overlay"]), walls=n_walls)
sole, sole_outline, info_s, lm_s = build_sole(solid, uv, uf)
facings, eyelets, laces, info_l, lm_l = build_lacing(upper, rows)
tongue, info_t = build_flap(solid, [any_tree(upper), any_tree(facings), any_tree(laces), any_tree(eyelets)])

PIECES = {"AER_SneakerUpper": (upper, None), "AER_SneakerSole": (sole, 50), "AER_SneakerFacings": (facings, 50),
          "AER_SneakerEyelets": (eyelets, 50), "AER_SneakerLaces": (laces, 50), "AER_SneakerTongue": (tongue, None)}
tris = {}
for name, (part, sharp) in PIECES.items():
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
coll_names = sorted(o.name for o in bpy.data.collections[COLL].objects)
print(f"OUT sneakers tris {sum(tris.values())} (both shoes): " + ", ".join(f"{k} {v}" for k, v in tris.items()))
print("OUT collection", COLL, coll_names)

# ------------------------------------------------------------------------------- checks
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}
own, pairs = ml.crossings(meshes)
print("OUT crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
for (a, b) in pairs:                             # where, for a fix
    Va, Fa = meshes[a]
    Vb, Fb = meshes[b]
    ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
    tb = BVHTree.FromPolygons(Vb, Fb, all_triangles=True)
    hits = ta.overlap(tb)
    cen = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in hits})
    print(f"OUT   {a} x {b} at", cen[:12])
allz = [v.z for V, _ in meshes.values() for v in V]
print(f"OUT ground: lowest z {min(allz):.5f}; top {max(allz):.4f}")


def in_poly(x, y, poly):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            c = not c
    return c


foot = [BODY_V[i] for i in range(len(BODY_V)) if BODY_FEET[i] and BODY_V[i].x > 0.02]
outside, below = [], 0
for p in foot:
    if p.z < z_b(p.y):
        below += 1
        continue
    if solid.f(p) < 0 or (p.z <= z_i(p.y) and in_poly(p.x, p.y, sole_outline)):
        continue
    outside.append(p)
print(f"OUT bare foot (hidden, feet code): {len(foot)} vertices, {len(outside)} outside the shoe, "
      f"{below} under the sole's underside")
upper_world = meshes["AER_SneakerUpper"][0]
heights = dict(collar_back=round(collar_h(0.0), 4), collar_front=round(collar_h(math.pi), 4),
               upper_top=round(max(v.z for v in upper_world), 4))
print("OUT heights", heights)
print("OUT upper", info_u)
print("OUT sole", info_s)
print("OUT lacing", info_l)
print("OUT tongue top", info_t)

report = dict(tris=tris, total_tris=sum(tris.values()), crossings_self=own,
              crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()},
              lowest_z=round(min(allz), 5), heights=heights, upper=info_u, sole=info_s, lacing=info_l, tongue_top=info_t,
              bare_foot=dict(vertices=len(foot), outside=len(outside), under_sole=below,
                             outside_examples=[[round(c, 4) for c in p] for p in outside[:8]]))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
print("OUT report", REPORT)
if LANDMARKS:
    lms = {k: [round(c, 5) for c in v] for k, v in {**lm_s, **lm_l}.items()}
    Path(LANDMARKS).write_text(json.dumps(lms, indent=1), encoding="utf-8")
    print("OUT landmarks", LANDMARKS, len(lms))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
