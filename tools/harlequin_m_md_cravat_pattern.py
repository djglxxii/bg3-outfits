"""Harlequin Body Type 2 (HUM_M) cravat: the flat pattern from run-e on (2026-12-09), for tools/harlequin_m_md_cravat.py.

The user's construction (2026-12-09, after runs a-d; their pattern script is kept in md-cravat/run-d/):
- tie: one long piece cut as the board's "Flat Reference": a straight neckband that turns at each end into a long
  blade, which widens smoothly to a pointed end. No interfacing (no MD Strengthen). It wraps once round the standing
  collar, cut taller than the collar so it lies in soft folds; its ends come round to the front, turn down and cross
  at the throat: the end from his left side over (it hangs on his right: his right blade), the end from his right
  under (his left blade). The blades' lower parts go under the waistcoat's fronts, between the shirt and the
  waistcoat, above its top button.
- wrap: a short piece of the same cloth sewn into a ring round the crossing as the knot (the board's "Wrap & Tie"
  step 3); cut longer round its middle than at its edges, so it pinches round the crossed ends; seamed at the back,
  tacked to the over end at the crossing.
Flat: the tie's centreline is straight along the band, turns 65 degrees (inner edge radius 3 mm) and 5 more down the
blade, so the blades splay 20 degrees from the vertical (the board's flat). Placed (frame 0): the band on its form
(moulage on the collar: the collar's outer face 1 mm out, 3 mm under its base, 2 mm over its top, the tape line
across the open throat), its lower edge the cut length, so its upper part is gathered; at the front, a chart laid on
the tape line of the throat and chest (the convex hull of each level of the body, shirt, collar and neck): the turns,
the crossing gathered to 18 mm inside the ring, the blades flat on the chest, under the waistcoat's fronts.

Runs under Blender's Python, no .blend:  python tools/harlequin_m_md_cravat.py pattern [key=value ...]
Reads reference/game/harlequin-bt2/md-cravat/avatar.npz and body.json; writes there outlines.json, seams.json,
pattern.json, tie.obj and wrap.obj (placed, the flat pattern as UVs), placed.npz, measurements.json, sheet.json.
Units: flat mm; the body metres, x his left, y front, z up. [measured] off the meshes, [board] the cravat board,
[pack] pieces.json, [mine] my choice.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl  # noqa: E402
import meshlib as ml  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

D = ROOT / "reference/game/harlequin-bt2/md-cravat"
REVIEW = ROOT / "projects/harlequin/review/bt2/cravat-md-r4"     # run-e/f: cravat-md-r2, run-g/g2: cravat-md-r3
NECK = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
PACK = ROOT / "projects/harlequin/reference/bt2/pack/pieces.json"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
STATIONS = json.loads(PACK.read_text(encoding="utf-8"))["stations"]


def opt(name, default):
    return type(default)(OPT.get(name, default))


# ---------------------------------------------------------------------------------------------------- design numbers
# the band's form (as runs a-d): moulage on the collar
GAP = opt("gap", 1.0) / 1000        # the form off the collar's outer face [mine]
M_LO = opt("m_lo", 3.0) / 1000      # under the collar's base [mine]
M_HI = opt("m_hi", 2.0) / 1000      # over its top [mine]
TUCK = opt("tuck", 1.0) / 1000      # under the waistcoat's neck edge where that is higher [mine]
DEEP = opt("deep", 1)               # 1: the band's lower edge under the collar's base all round, under the waistcoat
NT_F, DA = 13, 1.5                  # the form's rows across, degrees between its columns
SMOOTH_DEG = 6.0
# the tie
W_BAND = opt("w_band", 46.0)        # the band cut, mm: the form 29 (front) to 42 (back) high [measured] + room to fold [mine]
LIFT_BAND = opt("lift_band", 2.0) / 1000    # placed off its form (none at its lower edge, under the waistcoat) [mine]
X_TURN = opt("x_turn", 15.0) / 1000         # each end leaves the form here and turns down: its upper edge then covers
                                            # the throat's middle above the knot [mine]
TAPER = opt("taper", 15.0)          # mm of band before the turn over which it gathers in to the knot's width
R3 = opt("r3", 10.0)                # the turn's centreline radius as placed, mm [mine]
PHI_K = opt("phi_k", 65.0)          # the ends' heading through the knot, degrees down from the horizontal [mine]
PHI_B = opt("phi_b", 70.0)          # the blades' heading: 20 degrees off the vertical, each to its own side [board]
L_K = opt("l_k", 50.0)              # the straight through the knot, mm
L_G = opt("l_g", 25.0)              # then the last 5 degrees over this
W_KNOT = opt("w_knot", 18.0)        # the ends gathered to this inside the ring, mm [mine; board: knot ~0.4x the blade]
R_F = opt("r_f", 26.0)              # the flat turn's centreline radius: inner edge 3 mm [board: a tight inner corner]
BLADE_MAX = opt("blade_max", 105.0) # the blades' widest, mm [board: about 2.3x the band]
WIDEN = opt("widen", 110.0)         # reached this far below the knot's straight [board]
TIP_Z = opt("tip_z", 1.415)         # the points' height, m: under the waistcoat, above its top button (139.8 cm,
                                    # pieces.json) [mine, from the user's rule]
TIP_T = opt("tip_t", 0.3)           # the point across the blade from its inner edge [board: near the inner edge]
OFF_KNOT = dict(under=opt("off_ku", 4.5), over=opt("off_ko", 7.5))      # off the chart inside the ring, mm
OFF_BLADE = dict(under=opt("off_bu", 1.6), over=opt("off_bo", 4.0))     # on the chest, mm (the waistcoat 4-12 mm off
                                                                        # the shirt [measured])
WC_CLEAR = opt("wc_clear", 1.3)     # at least this under the waistcoat's inner face, mm (skin offset + collision)
# the wrap (the knot)
WRAP_H = opt("wrap_h", 38.0)        # cut height, mm [board: knot 35-50 tall, scaled; mine]
WRAP_MID = opt("wrap_mid", 104.0)   # round its middle, mm: two gathered ends, about 40 x 18 [mine]
WRAP_EDGE = opt("wrap_edge", 88.0)  # round its top and bottom edges (pinched) [mine]
WRAP_GAP = opt("wrap_gap", 40.0)    # placed open at the back by this; the seam closes it [mine]
RING_TOP = opt("ring_top", 11.0)    # its top this far down the chart from the band's centre at the turn, mm
RING_BACK = opt("ring_back", 1.2)   # its back this far off the chart (skin offset 1 mm) [mine]
TACK_LEN = opt("tack_len", 12.0)
# run-g (the user's options 1 + 2, 2026-12-09): nothing placed compressed. The band's extra height is a rolled top edge
# (a soft fold over the collar's top, R_ROLL round, then FLAP down outside), unrolling into the turns; the cut is the
# placement flattened (edge lengths relaxed), so the placed tie carries no strain the drape would spring out of
R_ROLL = opt("r_roll", 1.5)         # the roll's radius over the collar's top, mm [mine]
FLAP = opt("flap", 4.0)             # then down outside the band, mm [mine]
ROLL = opt("roll", 1)
FLATTEN = opt("flatten", 1)         # 1: the cut is the placement flattened; 0: runs e-f's drawn flat
WRAP_DRAW = opt("wrap_draw", 0.68)  # the wrap drawn in to this share of its placed round (MD width shrinkage, in steps);
                                    # its real cut is the drawn size [mine]
# run-h (the user, 2026-12-09: a padded knot form, as ready-tied cravats are made): a small rounded pad over the
# crossing, a collider in MD (a hidden form), and the wrap cut larger than the pad's girth, drawn in on elastics at its
# top and bottom edges so its gathers run into a pinch above and below the pad
PAD = opt("pad", 1)
PAD_W, PAD_H, PAD_D = opt("pad_w", 40.0), opt("pad_h", 40.0), opt("pad_d", 20.0)   # mm [mine; the board's knot]
PAD_FRONT = opt("pad_front", 0.6)   # the share of its depth in front of its middle (a pillow, fuller in front) [mine]
PAD_TOP = opt("pad_top", 19.0)      # its top this far down the chart from the band's centre, mm (under the wrap's top)
PAD_GAP = opt("pad_gap", 2.5)       # its back this far off the crossed ends, mm (skin offset + collision + a little)
WRAP_CLR = opt("wrap_clr", 2.5)     # the wrap placed this far round the pad and the ends, mm [mine]
WRAP_SNUG = opt("wrap_snug", 10.0)  # its cut this much shorter round than where it is placed; its back seam closes it
EL_TOP = opt("el_top", 0.45)        # the elastics: the top edge drawn to this share of its length, the bottom to EL_BOT
EL_BOT = opt("el_bot", 0.5)         # [mine: round the two gathered ends, about 55-65 mm]
# run-i (the user approved one fix pass on run-h, 2026-12-09): the wrap cut taller and its lower edge tacked under the
# pad to the over end (a clip-on knot is stitched so); the band's lower edge tacked to the collar's base across the front
# either side of the knot. MD can't tack cloth to an OBJ avatar (no avatar measures, no pin API): the collar's base
# there is stood in for by two narrow frozen strips on its outer face ("stays"), the band tacked to them
WRAP_SEC_H = opt("wrap_sec_h", 0.0)  # the height the wrap's section is fitted over, from its top (0: all of it)
TACK_UNDER_PAD = opt("tack_under_pad", 0)   # 1: the wrap's lower front edge tacked to the over end under the pad
TUP_U = opt("tup_u", 4.0)           # that tack this far below the pad's bottom, mm [mine]
TUP_W = opt("tup_w", 28.0)          # its length on the wrap, mm (across the over end on the tie) [mine]
STAYS = opt("stays", 0)
STAY_AZ = (opt("stay_a0", 27.0), opt("stay_a1", 60.0))   # azimuths, degrees either side [measured: run-h's worst]
STAY_H = opt("stay_h", 6.0)         # the strip's height from the band's lower edge, mm; the tack at half of it [mine]
STAY_IN = opt("stay_in", 0.6)       # the strip this far off the collar's outer face, mm (the band's form is GAP off)
STEP = 4.0
NT, ROW = opt("nt", 15), opt("row", 4.0)        # the tie's grid: columns across, mm between rows
BOARD = dict(tie=(0.0, 0.0), wrap=(0.0, -420.0))
PIECES = ["tie", "wrap"]

# ---------------------------------------------------------------------------------------------------- the body
_d = np.load(D / "avatar.npz")
AV, AF, APART, PARTS = _d["V"], _d["F"], _d["part"], list(_d["parts"])
BODYJ = json.loads((D / "body.json").read_text())
NF = ml.NeckField(NECK)
CY = BODYJ["neck_centre_y"]
T_ALL = BVHTree.FromPolygons([tuple(p) for p in AV], [tuple(f) for f in AF], all_triangles=True)


def part_tree(names):
    m = np.isin(APART, [PARTS.index(n) for n in names])
    return BVHTree.FromPolygons([tuple(p) for p in AV], [tuple(f) for f in AF[m]], all_triangles=True)


T_WC = part_tree(["waistcoat"])
T_COL = part_tree(["collar"])
T_UNDER = part_tree(["body", "shirt", "collar", "neck"])
M = dict(stations=dict(waistcoat_v_point_cm=STATIONS["waistcoat_v_point"], top_button_cm=STATIONS["waistcoat_buttons"][1]))


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def resample(P, step):
    P = np.asarray(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n = max(1, int(round(cum[-1] / step)))
    t = np.linspace(0, cum[-1], n + 1)
    return np.stack([np.interp(t, cum, P[:, k]) for k in range(P.shape[1])], 1)


# ---------------------------------------------------------------------------------------------------- band (moulage)
def band_form():
    """The band's form, as runs a-d: rows (0 its lower edge .. NT_F-1 its upper) by columns (azimuth -180..180 by DA,
    + his left), metres."""
    tab = [c for c in BODYJ["collar"] if "z_base" in c]
    A = np.array([((c["a"] + 180) % 360) - 180 for c in tab], float)
    order = np.argsort(A)
    A = A[order]
    tab = [tab[i] for i in order]
    a_end_r, a_end_l = A[A < 0].max(), A[A > 0].min()
    wc = APART == PARTS.index("waistcoat")
    Cw = AV[AF[wc]].mean(1)
    aw = np.degrees(np.arctan2(Cw[:, 0], Cw[:, 1] - CY))
    rw = np.hypot(Cw[:, 0], Cw[:, 1] - CY)
    lines = []
    for c, a in zip(tab, A):
        rb, zb, rt, zt = c["r_out_base_mm"] / 1000, c["z_base"], c["r_out_top_mm"] / 1000, c["z_top"]
        m = (np.abs((aw - a + 180) % 360 - 180) < 3) & (rw < rb + 0.02) & (Cw[:, 2] < zt)
        zw = float(Cw[m, 2].max()) if m.any() else -1.0
        d = unit([rt - rb, zt - zb])
        nrm = np.array([d[1], -d[0]])
        # run-e: the band goes down to the collar's base all round, under the waistcoat's neck where that rises over it
        # (the collar's outer face is 4.3-7.3 mm inside the waistcoat there [measured 2026-12-09]): the cravat is put
        # on before the waistcoat. DEEP=0 keeps runs a-d's line (1 mm under the waistcoat's edge).
        # where the waistcoat covers the collar's base, the band stops at the base (below it the shirt's yoke slopes away)
        z_lo = (zb if zw > zb + 0.003 else zb - M_LO) if DEEP else max(zb - M_LO, zw - TUCK)
        lo = np.array([rb, zb]) + d * (z_lo - zb) / d[1] + nrm * GAP
        hi = np.array([rt, zt]) + d * M_HI + nrm * GAP
        lines.append((lo, hi))
    lines = np.array(lines)
    S = np.arange(0, 360 + 1e-9, DA)
    az = S - 180.0
    P = np.zeros((NT_F, len(S), 3))
    Ap = np.concatenate([A - 360, A, A + 360])
    for it, t in enumerate(np.linspace(0, 1, NT_F)):
        rz = lines[:, 0] * (1 - t) + lines[:, 1] * t
        rr = np.interp(az, Ap, np.tile(rz[:, 0], 3))
        zz = np.interp(az, Ap, np.tile(rz[:, 1], 3))
        gap = (az > a_end_r) & (az < a_end_l)
        z_r, z_l = float(np.interp(a_end_r, A, rz[:, 1])), float(np.interp(a_end_l, A, rz[:, 1]))
        zz[gap] = z_r + (z_l - z_r) * (az[gap] - a_end_r) / (a_end_l - a_end_r)
        pts = [[r * math.sin(math.radians(a)), CY + r * math.cos(math.radians(a))] for r, a in zip(rr[~gap], az[~gap])]
        zf = float(np.mean(zz[gap]))
        for a in np.arange(a_end_r, a_end_l + 0.1, 2.0):
            r = NF.rad_at(zf, a) + GAP
            pts.append([r * math.sin(math.radians(a)), CY + r * math.cos(math.radians(a))])
        H = pl.hull(np.array(pts))
        for j, a in enumerate(az):
            d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])
            best = None
            for k in range(len(H)):
                p, q = H[k] - [0, CY], H[(k + 1) % len(H)] - [0, CY]
                e = q - p
                den = d[0] * e[1] - d[1] * e[0]
                if abs(den) < 1e-12:
                    continue
                tt = (p[0] * e[1] - p[1] * e[0]) / den
                uu = (p[0] * d[1] - p[1] * d[0]) / den
                if tt > 0 and -1e-9 <= uu <= 1 + 1e-9:
                    best = tt if best is None else max(best, tt)
            P[it, j] = [best * d[0], CY + best * d[1], zz[j]]
    ka = np.arange(-4 * SMOOTH_DEG, 4 * SMOOTH_DEG + 1e-9, DA)
    kern = np.exp(-0.5 * (ka / SMOOTH_DEG) ** 2)
    kern /= kern.sum()
    h = len(ka) // 2
    for it in range(NT_F):
        ring = P[it, :-1]
        r_raw = np.hypot(ring[:, 0], ring[:, 1] - CY)
        ext = lambda v: np.concatenate([v[-h:], v, v[:h]])  # noqa: E731
        z_s = np.convolve(ext(ring[:, 2]), kern, "valid")
        r_s = np.maximum(np.convolve(ext(r_raw), kern, "valid"), r_raw)
        r_s = np.maximum(np.convolve(ext(r_s), kern, "valid"), r_raw)
        a = np.radians(az[:-1])
        P[it, :-1] = np.stack([r_s * np.sin(a), CY + r_s * np.cos(a), z_s], 1)
        P[it, -1] = P[it, 0] * [-1, 1, 1]
    pts = []
    for part in ("collar", "shirt"):
        T = AF[APART == PARTS.index(part)]
        for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1 / 3, 1 / 3, 1 / 3),
                  (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
            pts.append(np.einsum("k,nkd->nd", np.array(w), AV[T]))
    Q = np.vstack(pts)
    rq = np.hypot(Q[:, 0], Q[:, 1] - CY)
    Q = Q[(Q[:, 2] > 1.57) & (rq < 0.13)]
    aq, rq, zq = np.degrees(np.arctan2(Q[:, 0], Q[:, 1] - CY)), np.hypot(Q[:, 0], Q[:, 1] - CY), Q[:, 2]
    for it in range(NT_F):
        for j in range(len(S) - 1):
            r = math.hypot(P[it, j, 0], P[it, j, 1] - CY)
            # only what lies under the band or just through it (run-e: the shirt's shoulder further out at the same
            # height pushed the lower rows out to 13 cm)
            m = (np.abs((aq - az[j] + 180) % 360 - 180) < 2.0) & (np.abs(zq - P[it, j, 2]) < 0.002) & (rq < r + 0.006)
            if not m.any():
                continue
            r_need = rq[m].max() + GAP
            if r < r_need:
                a = math.radians(az[j])
                P[it, j, :2] = [r_need * math.sin(a), CY + r_need * math.cos(a)]
        P[it, -1] = P[it, 0] * [-1, 1, 1]
    M["band_form"] = dict(collar_open_between_deg=[float(a_end_r), float(a_end_l)],
                          front_z_lo_hi=[round(float(P[0, len(S) // 2, 2]), 4), round(float(P[-1, len(S) // 2, 2]), 4)],
                          back_z_lo_hi=[round(float(P[0, 0, 2]), 4), round(float(P[-1, 0, 2]), 4)])
    return P, az


class Form:
    """The band's form sampled at a fractional row (0 lower edge .. 1 upper) and any azimuth."""

    def __init__(self, P, az):
        self.P, self.az = P, az

    def at(self, t, a):
        a = ((a + 180) % 360) - 180
        j = float(np.interp(a, self.az, np.arange(len(self.az))))
        j0 = min(int(math.floor(j)), len(self.az) - 2)
        fj = j - j0
        i = float(np.clip(t, 0, 1)) * (NT_F - 1)
        i0 = min(int(math.floor(i)), NT_F - 2)
        fi = i - i0
        P = self.P
        return ((1 - fi) * ((1 - fj) * P[i0, j0] + fj * P[i0, j0 + 1]) +
                fi * ((1 - fj) * P[i0 + 1, j0] + fj * P[i0 + 1, j0 + 1]))

    def radial(self, a):
        return np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0])


# ---------------------------------------------------------------------------------------------------- the front chart
class Chart:
    """The tape line of the throat and chest as a chart: at each level the convex hull (in plan) of the body, shirt,
    collar and neck, its front taken as y(x, z). Chart coordinates (u, s): u the length across from x = 0 along the
    level, s the length down from z = Z0 along the profile at that x. A flat piece laid in (u, s) is nearly unstretched
    on the surface (it is a hull: it bridges every hollow)."""
    Z0, Z1 = 1.645, 1.36

    def __init__(self):
        self.xs = np.arange(-0.14, 0.14001, 0.002)
        self.zs = np.arange(self.Z0, self.Z1 - 1e-9, -0.001)
        m = np.isin(APART, [PARTS.index(n) for n in ("body", "shirt", "collar", "neck")])
        F = AF[m]
        Y = np.full((len(self.xs), len(self.zs)), np.nan)
        for k, z in enumerate(self.zs):
            S = pl.slice_points(AV, F, z)
            S = S[np.abs(S[:, 0]) < 0.16]
            if len(S) < 3:
                continue
            H = pl.hull(S)
            E = np.stack([H, np.roll(H, -1, 0)], 1)
            for i, x in enumerate(self.xs):
                a, b = E[:, 0], E[:, 1]
                mm = ((a[:, 0] - x) * (b[:, 0] - x) <= 0) & (np.abs(b[:, 0] - a[:, 0]) > 1e-9)
                if mm.any():
                    t = (x - a[mm, 0]) / (b[mm, 0] - a[mm, 0])
                    Y[i, k] = float((a[mm, 1] + t * (b[mm, 1] - a[mm, 1])).max())
        # smooth along z (5 mm) where the level exists
        Ys = Y.copy()
        for i in range(len(self.xs)):
            v = Y[i]
            ok = ~np.isnan(v)
            if ok.sum() > 5:
                w = np.convolve(np.where(ok, v, 0), np.ones(5), "same") / np.maximum(np.convolve(ok.astype(float), np.ones(5), "same"), 1e-9)
                Ys[i, ok] = w[ok]
        self.Y = Ys
        dz = np.abs(np.diff(self.zs))[None, :]
        dy = np.diff(self.Y, axis=1)
        self.S = np.concatenate([np.zeros((len(self.xs), 1)), np.nancumsum(np.sqrt(dz ** 2 + dy ** 2), axis=1)], 1)
        dx = np.diff(self.xs)[:, None]
        du = np.sqrt(dx ** 2 + np.diff(self.Y, axis=0) ** 2)
        U = np.concatenate([np.zeros((1, len(self.zs))), np.nancumsum(du, axis=0)], 0)
        i0 = int(np.argmin(np.abs(self.xs)))
        self.U = U - U[i0]
        M["chart"] = dict(levels=len(self.zs), x_mm=[-140, 140], nan_share=round(float(np.isnan(Y).mean()), 3),
                          y_mm_at_x0={f"{z:.3f}": round(1000 * float(self.Y[i0, k]), 1) for k, z in enumerate(self.zs) if k % 20 == 0})

    def _col(self, x):
        i = float(np.clip((x - self.xs[0]) / 0.002, 0, len(self.xs) - 1.001))
        return int(i), i - int(i)

    def _row(self, z):
        k = float(np.clip((self.Z0 - z) / 0.001, 0, len(self.zs) - 1.001))
        return int(k), k - int(k)

    def _bil(self, A, x, z):
        i, fi = self._col(x)
        k, fk = self._row(z)
        v = (1 - fi) * ((1 - fk) * A[i, k] + fk * A[i, k + 1]) + fi * ((1 - fk) * A[i + 1, k] + fk * A[i + 1, k + 1])
        if not np.isfinite(v):
            raise ValueError(f"the chart has no surface at x {x:.4f} z {z:.4f}")
        return float(v)

    def xz(self, u, s):
        x, z = u, self.Z0 - s
        for _ in range(6):
            i, fi = self._col(x)
            col = (1 - fi) * self.S[i] + fi * self.S[i + 1]
            z = float(np.interp(s, col, self.zs))
            k, fk = self._row(z)
            row = (1 - fk) * self.U[:, k] + fk * self.U[:, k + 1]
            x = float(np.interp(u, row, self.xs))
        return x, z

    def point(self, u, s, off_mm=0.0):
        """3D point at chart (u, s) (m), off_mm along the surface's normal."""
        x, z = self.xz(u, s)
        y = self._bil(self.Y, x, z)
        e = 0.0015
        yx = (self._bil(self.Y, x + e, z) - self._bil(self.Y, x - e, z)) / (2 * e)
        yz = (self._bil(self.Y, x, z + e) - self._bil(self.Y, x, z - e)) / (2 * e)
        n = unit([-yx, 1.0, -yz])
        return np.array([x, y, z]) + n * off_mm / 1000, n

    def inverse(self, p):
        x, z = float(p[0]), float(p[2])
        return self._bil(self.U, x, z), self._bil(self.S, x, z)


# ---------------------------------------------------------------------------------------------------- the tie
def blade_width(sb):
    """The flat width at sb mm past the knot's straight (negative: still in it)."""
    return W_BAND + (BLADE_MAX - W_BAND) * float(smoothstep(sb / WIDEN))


class End:
    """One end of the tie past its band: the turn, the knot's straight, the last few degrees, the blade. side +1: the end
    from his left side (over, hangs on his right: his right blade); -1 the end from his right (under: his left blade).
    Flat (u along the band toward this end, v up) and chart coordinates as functions of q, the flat length past the
    turn's start (mm)."""

    def __init__(self, side, chart, start_uv_chart, Lh):
        self.side, self.ch, self.Lh = side, chart, Lh
        self.layer = "over" if side > 0 else "under"
        self.u0, self.s0 = start_uv_chart          # chart (m) of the band's centre at the turn's start
        th = math.radians(PHI_K)
        self.q1 = R_F * th                          # flat lengths of the segments
        self.q2 = self.q1 + L_K
        self.q3 = self.q2 + L_G

    def heading(self, q):
        """Degrees down from the band's direction."""
        if q <= self.q1:
            return PHI_K * q / self.q1
        if q <= self.q2:
            return PHI_K
        if q <= self.q3:
            return PHI_K + (PHI_B - PHI_K) * float(smoothstep((q - self.q2) / L_G))
        return PHI_B

    def centre(self, q, flat):
        """The centreline at q: flat (u, v) mm from the turn's start, or chart (du, ds) mm, by integrating the heading
        (the placed turn is R3, the flat R_F: the turn is gathered lengthwise as placed)."""
        n = max(2, int(q / 0.5) + 1)
        qs = np.linspace(0, q, n)
        hs = np.radians([self.heading(x) for x in qs])
        ds = np.full(n, q / (n - 1))
        if not flat:
            ds = np.where(qs <= self.q1, ds * R3 / R_F, ds)
        c, s_ = np.cos(hs), np.sin(hs)
        a = float(np.sum(ds[1:] * (c[1:] + c[:-1]) / 2))
        b = float(np.sum(ds[1:] * (s_[1:] + s_[:-1]) / 2))
        return np.array([a, b]), hs[-1]

    def flat(self, q, t):
        """Flat point (mm) at q past the turn's start and t across (0 the inner/lower edge, 1 the outer/upper), as the
        band runs toward +u from the centre back (u = Lh at the turn's start)."""
        (a, b), h = self.centre(q, True)
        w = W_BAND if q <= self.q2 else blade_width(q - self.q2)
        C = np.array([self.Lh + a, -b])
        up = np.array([math.sin(h), math.cos(h)])
        return C + up * w * (t - 0.5), w

    def width3(self, q):
        w = W_BAND if q <= self.q2 else blade_width(q - self.q2)
        if q <= self.q2:
            return W_KNOT
        return W_KNOT + (w - W_KNOT) * float(smoothstep((q - self.q2) / 40.0))

    def offset(self, q):
        if q <= self.q1:
            return OFF_KNOT[self.layer] * float(smoothstep(q / self.q1 * 1.5))
        if q <= self.q2:
            return OFF_KNOT[self.layer]
        return OFF_KNOT[self.layer] + (OFF_BLADE[self.layer] - OFF_KNOT[self.layer]) * float(smoothstep((q - self.q2) / 25.0))

    def chart_uv(self, q, t):
        """Chart (u, s) in m: toward his centre first (the end from his left heads -x), then down."""
        (a, b), h = self.centre(q, False)
        C = np.array([self.u0 - self.side * a / 1000, self.s0 + b / 1000])
        up = np.array([-self.side * math.sin(h), -math.cos(h)])          # toward the upper/outer edge
        return C + up * self.width3(q) / 1000 * (t - 0.5)


def flatten_grid(P, UV0, iters=4000):
    """The cut of a placed grid: P (rows, cols, 3) mm as placed, UV0 (rows, cols, 2) the drawn flat (for orientation
    and layout). Unfold the triangle strip row by row (each point from its two distances to placed neighbours, on the
    side the drawn flat has it), then relax every edge and both diagonals of each cell toward its placed length, and
    lay the result over the drawn flat (rotation and shift). Returns the flat and its strain against the placement."""
    nr, nc = P.shape[:2]
    idx = np.arange(nr * nc).reshape(nr, nc)
    Pf = P.reshape(-1, 3)
    # ARAP (as rigid as possible): each triangle's own flat shape, laid by its best rotation, and a global solve of the
    # positions (uniform edge weights, conjugate gradients without scipy), started from the drawn flat
    Tq = []
    for i in range(nr - 1):
        for j in range(nc - 1):
            a, b, c, d = idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]
            Tq += [[a, b, c], [a, c, d]]
    Tq = np.array(Tq)
    p0, p1, p2 = Pf[Tq[:, 0]], Pf[Tq[:, 1]], Pf[Tq[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    l1 = np.linalg.norm(e1, axis=1)
    ok = l1 > 1e-6
    ex = e1 / np.maximum(l1, 1e-9)[:, None]
    nn = np.cross(e1, e2)
    area = np.linalg.norm(nn, axis=1) / 2
    ok &= area > 1e-4
    ey = np.cross(nn / np.maximum(2 * area, 1e-12)[:, None], ex)
    Q = np.zeros((len(Tq), 3, 2))
    Q[:, 1, 0] = l1
    Q[:, 2, 0] = (e2 * ex).sum(1)
    Q[:, 2, 1] = (e2 * ey).sum(1)
    Tq, Q = Tq[ok], Q[ok]
    A0 = UV0.reshape(-1, 2)
    s0 = ((A0[Tq[:, 1], 0] - A0[Tq[:, 0], 0]) * (A0[Tq[:, 2], 1] - A0[Tq[:, 0], 1])
          - (A0[Tq[:, 2], 0] - A0[Tq[:, 0], 0]) * (A0[Tq[:, 1], 1] - A0[Tq[:, 0], 1]))
    if (s0 < 0).mean() > 0.5:                     # the drawn flat winds the other way: lay the triangles mirrored
        Q[:, :, 1] *= -1
    HE = [(0, 1), (1, 2), (2, 0)]
    I = np.concatenate([Tq[:, a] for a, b in HE])
    J = np.concatenate([Tq[:, b] for a, b in HE])
    Dq = np.concatenate([Q[:, a] - Q[:, b] for a, b in HE])            # (3T, 2) the triangle's own edges
    n = nr * nc
    deg = np.bincount(np.concatenate([I, J]), minlength=n).astype(float)[:, None]

    def lap(x):
        d = x[I] - x[J]
        out = np.zeros_like(x)
        np.add.at(out, I, d)
        np.add.at(out, J, -d)
        return out

    X = UV0.reshape(-1, 2).astype(float).copy()
    for it in range(int(opt("arap_iters", 60))):
        # local: best rotation per triangle
        Dx = X[I] - X[J]
        S = np.einsum("ki,kj->kij", Dq, Dx).reshape(3, len(Tq), 2, 2).sum(0)
        Us, _, Vt = np.linalg.svd(S)
        Rm = np.einsum("kji,kjl->kil", Vt, np.transpose(Us, (0, 2, 1)))  # V U^T
        bad = np.linalg.det(Rm) < 0
        if bad.any():
            Vt2 = Vt.copy()
            Vt2[bad, 1] *= -1
            Rm = np.einsum("kji,kjl->kil", Vt2, np.transpose(Us, (0, 2, 1)))
        Rk = np.tile(Rm, (3, 1, 1))
        r = np.einsum("kij,kj->ki", Rk, Dq)
        b = np.zeros_like(X)
        np.add.at(b, I, r)
        np.add.at(b, J, -r)
        # global: lap(X) = b by conjugate gradients (Jacobi preconditioned)
        x = X.copy()
        res = b - lap(x)
        z = res / np.maximum(deg, 1)
        pdir = z.copy()
        rz = (res * z).sum(0)
        for _ in range(400):
            Ap = lap(pdir)
            al = rz / np.maximum((pdir * Ap).sum(0), 1e-30)
            x += pdir * al
            res -= Ap * al
            if np.abs(res).max() < 1e-6:
                break
            z = res / np.maximum(deg, 1)
            rz2 = (res * z).sum(0)
            pdir = z + pdir * (rz2 / np.maximum(rz, 1e-30))
            rz = rz2
        X = x
    # edges: along, across, both diagonals (for the strain report)
    E = np.concatenate([np.stack([idx[:-1, :].ravel(), idx[1:, :].ravel()], 1), np.stack([idx[:, :-1].ravel(), idx[:, 1:].ravel()], 1),
                        np.stack([idx[:-1, :-1].ravel(), idx[1:, 1:].ravel()], 1), np.stack([idx[:-1, 1:].ravel(), idx[1:, :-1].ravel()], 1)])
    L0 = np.linalg.norm(Pf[E[:, 0]] - Pf[E[:, 1]], axis=1)
    # over the drawn flat: best rotation and shift (no mirror)
    A0 = UV0.reshape(-1, 2)
    ca, cb = X.mean(0), A0.mean(0)
    Hm = (X - ca).T @ (A0 - cb)
    Us, _, Vt = np.linalg.svd(Hm)
    Rm = (Us @ Vt).T
    if np.linalg.det(Rm) < 0:
        Vt[-1] *= -1
        Rm = (Us @ Vt).T
    X = (X - ca) @ Rm.T + cb
    ln = np.linalg.norm(X[E[:, 1]] - X[E[:, 0]], axis=1)
    st = L0 / np.maximum(ln, 1e-9) - 1                     # placed against cut: + stretched as placed
    T = []
    for i in range(nr - 1):
        for j in range(nc - 1):
            a, b, c, d = idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]
            T += [[a, b, c], [a, c, d]]
    T = np.array(T)
    a2 = (X[T[:, 1], 0] - X[T[:, 0], 0]) * (X[T[:, 2], 1] - X[T[:, 0], 1]) - (X[T[:, 2], 0] - X[T[:, 0], 0]) * (X[T[:, 1], 1] - X[T[:, 0], 1])
    a0 = (A0[T[:, 1], 0] - A0[T[:, 0], 0]) * (A0[T[:, 2], 1] - A0[T[:, 0], 1]) - (A0[T[:, 2], 0] - A0[T[:, 0], 0]) * (A0[T[:, 1], 1] - A0[T[:, 0], 1])
    info = dict(strain_pct_p1_p5_p50_p95_p99=[round(100 * float(np.percentile(st, p)), 2) for p in (1, 5, 50, 95, 99)],
                strain_pct_min_max=[round(100 * float(st.min()), 2), round(100 * float(st.max()), 2)],
                folded_cells=int((np.sign(a2) != np.sign(a0)).sum()))
    return X.reshape(nr, nc, 2), info


def main():
    D.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)
    P, az = band_form()
    form = Form(P, az)
    chart = Chart()
    print("OUT chart", json.dumps(M["chart"]))

    # ---- the band part of each end: azimuth by the form's lower edge from the centre back
    a_grid = {}
    for side in (1, -1):
        A = np.arange(180.0, 0.0, -0.25) * side                     # from the centre back round to the front
        lo = np.array([form.at(0.0, a) for a in A])
        mid = np.array([form.at(0.5, a) for a in A])
        k_end = int(np.argmax((np.abs(mid[:, 0]) <= X_TURN) & (np.abs(A) < 90)))   # the first front column inside X_TURN
        A, lo, mid = A[:k_end + 1], lo[:k_end + 1], mid[:k_end + 1]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(lo, axis=0), axis=1))]) * 1000
        a_grid[side] = (A, L)
    # the tie is cut the same both sides (the mean of the two sides' lower edges); each side's band is laid along its
    # own lower edge in proportion
    L_side = {side: float(a_grid[side][1][-1]) for side in (1, -1)}
    Lh_cut = (L_side[1] + L_side[-1]) / 2
    for side in (1, -1):
        A, L = a_grid[side]
        a_grid[side] = (A, L * Lh_cut / L_side[side])
    M["band_lower_edge_as_placed_mm"] = {"his left": round(L_side[1], 1), "his right": round(L_side[-1], 1)}
    Lh = {side: Lh_cut for side in (1, -1)}
    M["band"] = dict(cut_width_mm=W_BAND, half_length_mm={"his left (over end)": round(Lh[1], 1),
                                                        "his right (under end)": round(Lh[-1], 1)},
                     turn_start_azimuth_deg={"his left": round(float(a_grid[1][0][-1]), 2), "his right": round(float(a_grid[-1][0][-1]), 2)})

    def form_height(a):
        return float(np.linalg.norm(form.at(1.0, a) - form.at(0.0, a))) * 1000

    def band3d(side, u, t):
        """3D point of the band at u mm from the centre back toward this end (lower-edge length) and t across."""
        A, L = a_grid[side]
        a = float(np.interp(u, L, A))
        H = form_height(a)
        to_turn = Lh[side] - u
        W3 = H if to_turn >= TAPER else W_KNOT + (H - W_KNOT) * float(smoothstep(to_turn / TAPER))
        if not ROLL:
            tt = 0.5 + (t - 0.5) * W3 / H
            lift = LIFT_BAND * min(1.0, 1.5 * t)
            return form.at(tt, a) + form.radial(a) * lift
        # the profile across: up the form over W3 (centred), then the roll over its top and the flap down outside;
        # the roll unrolls over the TAPER before the turn
        rho = 1.0 if to_turn >= TAPER else float(smoothstep(to_turn / TAPER))
        arc = math.pi * rho * R_ROLL
        Ptot = W3 + arc + rho * FLAP
        s = t * Ptot
        t0 = 0.5 - W3 / (2 * H)
        if s <= W3:
            return form.at(t0 + s / H, a)
        top = form.at(t0 + W3 / H, a)
        tup = unit(top - form.at(t0 + W3 / H - 0.08, a))
        rad = form.radial(a)
        n = unit(rad - (rad @ tup) * tup)
        s2 = s - W3                                   # mm past the form's top
        R = R_ROLL / 1000
        if s2 <= arc + 1e-9:
            th = s2 / R_ROLL
            return top + n * R * (1 - math.cos(th)) + tup * R * math.sin(th)
        th = math.pi * rho
        base = top + n * R * (1 - math.cos(th)) + tup * R * math.sin(th)
        dvec = n * math.sin(th) + tup * math.cos(th)
        return base + dvec * (s2 - arc) / 1000

    # ---- the ends past the band
    ends = {}
    for side in (1, -1):
        p_mid = band3d(side, Lh[side], 0.5)
        ends[side] = End(side, chart, chart.inverse(p_mid), Lh[side])
    s_band = float(np.mean([ends[s].s0 for s in (1, -1)]))

    def end3d(e, q, t):
        u, s = e.chart_uv(q, t)
        p, n = chart.point(u, s, e.offset(q))
        return p, n

    # the blades' length: the point (t = TIP_T) at TIP_Z
    tip = {}
    for side in (1, -1):
        e = ends[side]
        qs = np.arange(e.q3, 400.0, 1.0)
        zz = np.array([end3d(e, q, TIP_T)[0][2] for q in qs])
        tip[side] = float(np.interp(-TIP_Z, -zz, qs))
    # the point: its end edges at 45 degrees in the flat (the board's points, near the inner edge)
    w_end = {s: blade_width(tip[s] - ends[s].q2) for s in (1, -1)}
    a_in = {s: TIP_T * w_end[s] for s in (1, -1)}
    a_out = {s: (1 - TIP_T) * w_end[s] for s in (1, -1)}

    def q_end(side, t):
        """Where the end edge is, for column t: the point at TIP_T, the end edges at 45 degrees."""
        if t <= TIP_T:
            return tip[side] - a_in[side] * (TIP_T - t) / TIP_T
        return tip[side] - a_out[side] * (t - TIP_T) / (1 - TIP_T)

    # ---- the grid: rows along the tie (s from his left blade's end through the centre back to his right blade's)
    Smax = {s: Lh[s] + tip[s] for s in (1, -1)}
    Slin = {s: Lh[s] + tip[s] - a_out[s] - 20.0 for s in (1, -1)}
    n_neg, n_pos = int(round(Smax[-1] / ROW)), int(round(Smax[1] / ROW))
    sig = np.concatenate([-Smax[-1] * np.arange(n_neg, 0, -1) / n_neg, [0.0], Smax[1] * np.arange(1, n_pos + 1) / n_pos])
    ts = np.linspace(0, 1, NT)
    NR = len(sig)
    V3 = np.zeros((NR, NT, 3))
    UVf = np.zeros((NR, NT, 2))
    S_of = np.zeros((NR, NT))
    region = np.zeros((NR, NT), int)               # 0 band, +1 his right blade (the over end), -1 his left blade
    for i, sg in enumerate(sig):
        side = 1 if sg >= 0 else -1
        for j, t in enumerate(ts):
            a = abs(sg)
            if a > Slin[side]:                     # the rows bunch to the slanted end edges
                qe = Lh[side] + q_end(side, t)
                a = Slin[side] + (a - Slin[side]) * (qe - Slin[side]) / (Smax[side] - Slin[side])
            S_of[i, j] = side * a
            if a <= Lh[side]:
                uv = np.array([side * a, (t - 0.5) * W_BAND])
                p = band3d(side, a, t)
            else:
                e = ends[side]
                q = a - Lh[side]
                f, _ = e.flat(q, t)
                uv = np.array([side * f[0], f[1]])
                p, _ = end3d(e, q, t)
                # blend from the band's end into the chart over the first 15 mm of the turn
                lam = float(smoothstep(q / 15.0))
                if lam < 1:
                    p0, _ = end3d(e, 0.0, t)
                    p = p + (band3d(side, Lh[side], t) - p0) * (1 - lam)
                region[i, j] = side
            UVf[i, j] = uv
            V3[i, j] = p
    # the end from his left (side +1) runs to +u in the flat; mirror v for the end from his right so that both blades
    # hang down in the flat: the flat is (u, v) with v up for the whole strip
    M["tie"] = dict(rows=NR, columns=NT, flat_mm=[round(float(np.ptp(UVf[..., 0])), 1), round(float(np.ptp(UVf[..., 1])), 1)],
                    blade_length_past_turn_mm={"his right blade": round(tip[1], 1), "his left blade": round(tip[-1], 1)},
                    blade_width_at_point_mm={"his right": round(w_end[1], 1), "his left": round(w_end[-1], 1)})

    # crossing: where the over end's centreline crosses x = 0 (chart u = 0)
    e = ends[1]
    qs = np.arange(0, e.q3, 0.25)
    us = np.array([e.chart_uv(q, 0.5)[0] for q in qs])
    q_c = float(np.interp(0.0, -us, qs))
    s_c = float(e.chart_uv(q_c, 0.5)[1])
    M["knot"] = dict(crossing_chart_s_below_band_centre_mm=round(1000 * (s_c - s_band), 1),
                     crossing_point=[round(float(c), 4) for c in end3d(e, q_c, 0.5)[0]])

    # ---- the wrap: a ring round the crossing, axis down the chart, open WRAP_GAP at the back
    NK, NC = 9, 25
    s_top = s_band + RING_TOP / 1000
    Vw, UVw = np.zeros((NK, NC, 3)), np.zeros((NK, NC, 2))
    rows = []
    for k in range(NK):
        f = k / (NK - 1)                           # 0 bottom, 1 top
        bump = 1 - (2 * f - 1) ** 2
        Pr = WRAP_EDGE + (WRAP_MID - WRAP_EDGE) * bump
        r = 8.0 + 2.0 * bump
        half_straight = ((Pr + WRAP_GAP) - 2 * math.pi * r) / 4      # (a - r)
        sk = s_top + (WRAP_H * (1 - f)) / 1000
        rows.append(dict(perimeter=round(Pr, 1), half_width=round(half_straight + r, 1), depth=round(2 * r + RING_BACK, 1)))
        for c in range(NC):
            p = (c / (NC - 1) - 0.5) * Pr               # along the row from the front centre (+: his left)
            UVw[k, c] = [p, WRAP_H * f]
            sgn = 1 if p >= 0 else -1
            d = abs(p)
            # the stadium from the front centre: front straight, side half circle, back straight
            if d <= half_straight:
                uu, oo = d, RING_BACK + 2 * r
            elif d <= half_straight + math.pi * r:
                ang = (d - half_straight) / r
                uu, oo = half_straight + r * math.sin(ang), RING_BACK + r + r * math.cos(ang)
            else:
                uu, oo = half_straight - (d - half_straight - math.pi * r), RING_BACK
            Vw[k, c] = chart.point(sgn * uu / 1000, sk, oo)[0]
    M["wrap"] = dict(cut_height_mm=WRAP_H, round_middle_mm=WRAP_MID, round_edges_mm=WRAP_EDGE, placed_open_at_back_mm=WRAP_GAP,
                     placed_rows=rows[::4], top_chart_s_below_band_centre_mm=RING_TOP)

    # ---- the blades under the waistcoat: on the shirt itself (not its tape line), their offset off it, but never
    # nearer the waistcoat's inner face than WC_CLEAR; the change smoothed along the grid so the blade has no step at the
    # waistcoat's edge
    # Each blade point's height off the shirt itself: in the V its tape-line place; under the waistcoat a share of the
    # gap between the shirt and the waistcoat's inner face (the under blade 0.4, the over 0.6: the shirt's wrinkles stay
    # clear), at least 1.2 mm off either; the heights smoothed along the grid with the under-waistcoat ones held
    FRAC = dict(under=opt("frac_u", 0.5), over=opt("frac_o", 0.62))
    under = np.zeros((NR, NT), bool)
    blade = np.zeros((NR, NT), bool)
    A_ = np.zeros((NR, NT, 3))
    N_ = np.zeros((NR, NT, 3))
    H_ = np.zeros((NR, NT))
    gaps = []
    for i in range(NR):
        for j in range(NT):
            side = region[i, j]
            if side == 0:
                continue
            e = ends[side]
            q = abs(S_of[i, j]) - Lh[side]
            if q <= e.q2:
                continue
            u, s = e.chart_uv(q, ts[j])
            base, n = chart.point(u, s, 0.0)
            # the shirt's highest point within 8 mm (its front is pleated: vertical ridges about 25 mm apart, and a blade
            # laid between them crossed them, run-e frame 0); the tape line in the V bridges them already
            tg = unit(np.cross(n, [0.0, 0.0, 1.0]))
            bt = np.cross(n, tg)
            hs = []
            for rr, k_n in ((0.0, 1), (0.004, 6), (0.008, 8)):
                for k in range(k_n):
                    ang = 2 * math.pi * k / k_n
                    o = base + (tg * math.cos(ang) + bt * math.sin(ang)) * rr
                    h = T_UNDER.ray_cast(Vector(o + n * 0.03), Vector(-n), 0.06)
                    if h[0] is not None:
                        hs.append(float((np.array(h[0]) - base) @ n))
            a = base + n * (max(hs) if hs else 0.0)
            blade[i, j] = True
            A_[i, j], N_[i, j] = a, n
            H_[i, j] = float((V3[i, j] - a) @ n) * 1000              # as placed on the tape line
            # the waistcoat's inner face, its lowest point over the same disc
            gw = []
            for rr, k_n in ((0.0, 1), (0.004, 6), (0.008, 8)):
                for k in range(k_n):
                    ang = 2 * math.pi * k / k_n
                    o = a + (tg * math.cos(ang) + bt * math.sin(ang)) * rr
                    hit = T_WC.ray_cast(Vector(o - n * 0.002), Vector(n), 0.03)
                    if hit[0] is not None:
                        gw.append(float((np.array(hit[0]) - a) @ n))
            if not gw:
                continue
            g = min(gw) * 1000
            gaps.append(g)
            under[i, j] = True
            H_[i, j] = float(np.clip(FRAC[e.layer] * g, min(1.2, g / 2), max(g - WC_CLEAR, min(1.2, g / 2))))
    # a ramp over the 3 grid steps next to the waistcoat's edge, from the height under it to the tape line (wider, the
    # over blade's ramp reached the under blade's in the V's middle and crossed it)
    dist = np.where(under, 0.0, np.inf)
    H_edge = np.where(under, H_, 0.0)
    for _ in range(4):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dn = np.roll(np.roll(dist, di, 0), dj, 1) + 1
            hn = np.roll(np.roll(H_edge, di, 0), dj, 1)
            ok = blade & (np.roll(np.roll(region, di, 0), dj, 1) == region) & (dn < dist)
            dist = np.where(ok, dn, dist)
            H_edge = np.where(ok, hn, H_edge)
    w = np.where(blade & ~under & np.isfinite(dist), np.clip(1 - dist / 4, 0, 1), 0.0)
    H_ = np.where(w > 0, w * H_edge + (1 - w) * H_, H_)
    V3 = np.where(blade[..., None], A_ + N_ * H_[..., None] / 1000, V3)
    # his right blade over his left wherever they lap: at least 2 mm over it along the normal
    Tg = []
    for i in range(NR - 1):
        for j in range(NT - 1):
            if region[i, j] == -1 and region[i + 1, j + 1] == -1:
                a_, b_, c_, d_ = i * NT + j, i * NT + j + 1, (i + 1) * NT + j + 1, (i + 1) * NT + j
                Tg += [[a_, b_, c_], [a_, c_, d_]]
    Vf = V3.reshape(-1, 3)
    t_under = BVHTree.FromPolygons([tuple(v) for v in Vf], Tg, all_triangles=True)
    raised = 0
    for i in range(NR):
        for j in range(NT):
            if not blade[i, j] or region[i, j] != 1:
                continue
            a, n = A_[i, j], N_[i, j]
            h = t_under.ray_cast(Vector(a - n * 0.002), Vector(n), 0.03)
            if h[0] is None:
                continue
            need = (h[3] * 1000 - 2.0) + 2.0           # the under blade's height off the shirt, then 2 mm more
            if H_[i, j] < need:
                H_[i, j] = need
                raised += 1
    V3 = np.where(blade[..., None], A_ + N_ * H_[..., None] / 1000, V3)
    M["tie"]["points_under_the_waistcoat"] = int(under.sum())
    M["tie"]["over_blade_points_raised_over_the_under"] = raised
    M["tie"]["shirt_to_waistcoat_gap_mm_p5_p50_p95"] = [round(float(np.percentile(gaps, p)), 1) for p in (5, 50, 95)] if gaps else None
    if FLATTEN:
        UVf, fl = flatten_grid(V3 * 1000, UVf)
        M["tie"]["flattened"] = fl
        print("OUT flattened tie", json.dumps(fl))

    # ---- run-h: the knot pad and the wrap round it
    pad = None
    if PAD:
        # the pad's frame at its middle: on the chart's centre line (x = 0), e_n out of the chart, e_x his left, e_u up
        s_mid = s_band + (PAD_TOP + PAD_H / 2) / 1000
        b0, e_n = chart.point(0.0, s_mid, 0.0)
        e_x = unit(np.array([1.0, 0.0, 0.0]) - e_n * e_n[0])
        e_u = unit(np.cross(e_n, e_x))
        if e_u[2] < 0:
            e_u = -e_u
        Vt_all = V3.reshape(-1, 3)
        reg_all = region.reshape(-1)

        def local(P, O):
            d = P - O
            return np.stack([d @ e_x, d @ e_u, d @ e_n], -1) * 1000          # mm: X, U, N

        a_, c_ = PAD_W / 2, PAD_H / 2
        df, db = PAD_D * PAD_FRONT, PAD_D * (1 - PAD_FRONT)

        # its back on the crossed ends: start with the back on the chart, push it out until every tie point is PAD_GAP
        # outside it (on the ellipsoid's own scale: the gap along the depth axis behind it)
        off = db
        for _ in range(200):
            O = b0 + e_n * off / 1000
            L = local(Vt_all, O)
            near = (np.abs(L[:, 0]) < a_ + 5) & (np.abs(L[:, 1]) < c_ + 5)
            # the back surface's depth at each tie point's (X, U); the point must be PAD_GAP behind it
            q = 1 - (L[:, 0] / a_) ** 2 - (L[:, 1] / c_) ** 2
            back = -db * np.sqrt(np.clip(q, 0, None))
            bad = near & (q > 0) & (L[:, 2] > back - PAD_GAP)
            if not bad.any():
                break
            off += 0.25
        O = b0 + e_n * off / 1000
        # the mesh: a UV sphere scaled to the pillow (16 round, 10 down)
        nlon, nlat = 16, 10
        Vp = [O + e_u * c_ / 1000]
        for i in range(1, nlat):
            th = math.pi * i / nlat
            for j in range(nlon):
                ph = 2 * math.pi * j / nlon
                X, U, Nn = a_ * math.sin(th) * math.sin(ph), c_ * math.cos(th), math.sin(th) * math.cos(ph)
                Nn = Nn * (df if Nn >= 0 else db)
                Vp.append(O + (e_x * X + e_u * U + e_n * Nn) / 1000)
        Vp.append(O - e_u * c_ / 1000)
        Vp = np.array(Vp)
        Fp = []
        for j in range(nlon):
            Fp.append([0, 1 + (j + 1) % nlon, 1 + j])
        for i in range(nlat - 2):
            for j in range(nlon):
                a, b = 1 + i * nlon + j, 1 + i * nlon + (j + 1) % nlon
                c, d = a + nlon, b + nlon
                Fp += [[a, b, d], [a, d, c]]
        last = len(Vp) - 1
        for j in range(nlon):
            a, b = 1 + (nlat - 2) * nlon + j, 1 + (nlat - 2) * nlon + (j + 1) % nlon
            Fp.append([a, b, last])
        Fp = np.array(Fp)
        # faces out of the pad
        cen = Vp[Fp].mean(1)
        nrm = np.cross(Vp[Fp[:, 1]] - Vp[Fp[:, 0]], Vp[Fp[:, 2]] - Vp[Fp[:, 0]])
        if np.mean(((cen - O) * nrm).sum(1) > 0) < 0.5:
            Fp = Fp[:, ::-1]
        pad = dict(V=Vp, F=Fp, O=O, e_x=e_x, e_u=e_u, e_n=e_n)
        np.savez(D / "pad.npz", V=Vp, F=Fp, O=O, e_x=e_x, e_u=e_u, e_n=e_n)
        # the wrap: a straight tube round the pad and the ends between its top (RING_TOP under the band's centre) and
        # its bottom (WRAP_H lower), a stadium in the pad's (X, N) plane
        U_top = (PAD_TOP + PAD_H / 2 - RING_TOP)
        U_bot = U_top - WRAP_H
        L = local(Vt_all, O)
        U_sec = U_top - WRAP_SEC_H if WRAP_SEC_H > 0 else U_bot
        inband = (L[:, 1] <= U_top + 1) & (L[:, 1] >= U_sec - 1) & (np.abs(L[:, 0]) < 45) & (L[:, 2] < 0)
        ends = inband & (reg_all != 0)
        band_in = inband & (reg_all == 0)
        X_ext = float(np.abs(L[ends, 0]).max())
        N_back = float(L[ends, 2].min())

        def sec_params(X_ext, N_back, rb_=None):
            Xh = max(X_ext, a_) + WRAP_CLR
            Nb, Nf = N_back - 2.0, df + WRAP_CLR
            # a rounded rectangle in section: round in front over the pad (corner rf), nearly square behind, where the
            # two ends lie flat across (corner rb; a stadium's round back cut through the ends' outer edges)
            rf = min(opt("wrap_rf", 14.0), Xh, (Nf - Nb) - 4.0)
            rb = min(rb_ if rb_ is not None else opt("wrap_rb", 4.0), Xh, (Nf - Nb) - rf)
            side = (Nf - Nb) - rf - rb
            segs = [("line", Xh - rf), ("arc_f", rf * math.pi / 2), ("line_s", side), ("arc_b", rb * math.pi / 2),
                    ("line_b", Xh - rb)]
            return Xh, Nb, Nf, rf, rb, segs
        Xh, Nb, Nf, rf, rb, segs = sec_params(X_ext, N_back)
        half = sum(L for _, L in segs)
        P_s = 2 * half
        Pr = P_s - WRAP_SNUG
        L_all = L

        def row_params(Uk):
            """run-i: rows below the fitted height placed on the section the ends there need (wider; the cut the same, so
            those rows lie open wider at the back, unstretched)."""
            if Uk >= U_sec - 1e-6:
                return Xh, Nb, Nf, rf, rb, segs
            m = (L_all[:, 1] <= U_top + 1) & (L_all[:, 1] >= Uk - 4) & (np.abs(L_all[:, 0]) < 50) & (L_all[:, 2] < 0) & (reg_all != 0)
            ml = m & (L_all[:, 1] <= Uk + 4)            # the back: the ends at this row's own level (the chest comes forward)
            return sec_params(max(X_ext, float(np.abs(L_all[m, 0]).max())), float(L_all[ml, 2].min()), opt("low_rb", 12.0))

        def section(d, prm):
            """(X >= 0, N) at d mm round from the front centre toward his left."""
            Xh, Nb, Nf, rf, rb, segs = prm
            for kind, L in segs:
                if d <= L + 1e-9:
                    break
                d -= L
            if kind == "line":
                return d, Nf
            if kind == "arc_f":
                a = d / rf
                return Xh - rf + rf * math.sin(a), Nf - rf + rf * math.cos(a)
            if kind == "line_s":
                return Xh, Nf - rf - d
            if kind == "arc_b":
                a = d / rb
                return Xh - rb + rb * math.cos(a), Nb + rb - rb * math.sin(a)
            return Xh - rb - min(d, Xh - rb), Nb
        NK, NC = 9, int(round(Pr / 4.0)) + 1
        Vw, UVw = np.zeros((NK, NC, 3)), np.zeros((NK, NC, 2))
        for k in range(NK):
            f = k / (NK - 1)
            Uk = U_bot + WRAP_H * f
            prm = row_params(Uk)
            for c in range(NC):
                p = (c / (NC - 1) - 0.5) * Pr
                UVw[k, c] = [p, WRAP_H * f]
                sgn = 1 if p >= 0 else -1
                X, Nn = section(abs(p), prm)
                Vw[k, c] = O + (e_x * sgn * X + e_u * Uk + e_n * Nn) / 1000
        girth = 2 * math.pi * math.sqrt((a_ ** 2 + ((df + db) / 2) ** 2) / 2)
        M["pad"] = dict(size_mm=[PAD_W, PAD_H, PAD_D], front_back_depth_mm=[round(df, 1), round(db, 1)],
                        centre=[round(float(c), 4) for c in O], centre_x_mm=round(1000 * float(O[0]), 2),
                        off_chart_mm=round(off, 2), top_below_band_centre_mm=PAD_TOP, triangles=int(len(Fp)),
                        girth_mm_approx=round(girth, 1),
                        crossing_above_pad_centre_mm=round(PAD_TOP + PAD_H / 2 - 1000 * (s_c - s_band), 1))
        M["wrap"] = dict(cut_height_mm=WRAP_H, cut_round_mm=round(Pr, 1), placed_round_mm=round(P_s, 1),
                         placed_half_width_mm=round(Xh, 1), placed_depth_mm=round(Nf - Nb, 1),
                         ends_half_width_in_it_mm=round(X_ext, 1), ends_back_mm=round(N_back, 1),
                         band_points_in_its_box=int(band_in.sum()),
                         elastic_top_bottom_share=[EL_TOP, EL_BOT],
                         elastic_top_bottom_mm=[round(Pr * EL_TOP, 1), round(Pr * EL_BOT, 1)],
                         top_chart_s_below_band_centre_mm=RING_TOP)
        print("OUT pad", json.dumps(M["pad"]))
        print("OUT wrap", json.dumps(M["wrap"]))
        # run-i: where the over end's centre line passes TUP_U below the pad's bottom (its local U), for the tack
        jm_ = NT // 2
        S_mid_ = S_of[:, jm_]
        rows1 = [i for i in range(NR) if region[i, jm_] == 1]
        Uc = np.array([local(V3[i, jm_][None], O)[0, 1] for i in rows1])
        target = -(c_ + TUP_U)
        k = next(k for k in range(1, len(Uc)) if Uc[k - 1] > target >= Uc[k])
        f_ = (Uc[k - 1] - target) / (Uc[k - 1] - Uc[k])
        S_t = S_mid_[rows1[k - 1]] + f_ * (S_mid_[rows1[k]] - S_mid_[rows1[k - 1]])
        q_under = abs(S_t) - Lh[1]
        M["wrap"]["tack_under_pad_on_over_end_q_mm"] = round(float(q_under), 1)

    # ---- run-i: the stays (frozen strips on the collar's base under the band's lower edge, front either side)
    stays = {}
    if STAYS:
        for side, name in ((1, "stay_l"), (-1, "stay_r")):
            az_ = np.linspace(STAY_AZ[0], STAY_AZ[1], 12) * side
            rows_h = np.array([0.0, STAY_H / 2, STAY_H])
            Vs = np.zeros((3, len(az_), 3))
            UVs = np.zeros((3, len(az_), 2))
            lo = np.array([form.at(0.0, a) for a in az_])
            ul = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(lo, axis=0), axis=1))]) * 1000
            A_, Lg_ = a_grid[side]
            for j, a in enumerate(az_):
                H = form_height(a)
                u_ = float(np.interp(abs(a), np.abs(A_)[::-1], Lg_[::-1]))
                for r_, h in enumerate(rows_h):
                    # between the collar and the band as placed: STAY_IN share of the way out from the collar
                    pb = band3d(side, u_, h / H)
                    cn = np.array(T_COL.find_nearest(Vector(pb))[0])
                    Vs[r_, j] = cn + (pb - cn) * STAY_IN
                    UVs[r_, j] = [side * ul[j], h]
            stays[name] = dict(side=side, az=az_, V=Vs, UV=UVs, ul=ul)

    # ---- meshes
    def grid_tris(nr, nc):
        T = []
        for i in range(nr - 1):
            for j in range(nc - 1):
                a, b, c, d = i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j
                T += [[a, b, c], [a, c, d]]
        return np.array(T)
    Tt = grid_tris(NR, NT)
    Tw = grid_tris(NK, NC)
    pieces = dict(tie=dict(V=V3.reshape(-1, 3), UV=UVf.reshape(-1, 2), T=Tt, nr=NR, nc=NT),
                  wrap=dict(V=Vw.reshape(-1, 3), UV=UVw.reshape(-1, 2), T=Tw, nr=NK, nc=NC))
    for name, s in stays.items():
        na = s["V"].shape[1]
        pieces[name] = dict(V=s["V"].reshape(-1, 3), UV=s["UV"].reshape(-1, 2), T=grid_tris(3, na), nr=3, nc=na)
        BOARD[name] = (0.0, -520.0) if s["side"] > 0 else (0.0, -600.0)
    # each piece's triangles counter-clockwise in its flat
    for p in pieces.values():
        UV, T = p["UV"], p["T"]
        a2 = (UV[T[:, 1], 0] - UV[T[:, 0], 0]) * (UV[T[:, 2], 1] - UV[T[:, 0], 1]) - (UV[T[:, 2], 0] - UV[T[:, 0], 0]) * (UV[T[:, 1], 1] - UV[T[:, 0], 1])
        if (a2 < 0).mean() > 0.5:
            p["T"] = T[:, ::-1]
            a2 = -a2
        p["flipped_in_flat"] = int((a2 <= 0).sum())

    # ---- outlines: the grid's boundary, corners named
    def boundary(nr, nc):
        """Indices round the grid: column 0 up the rows, the last row across, the last column back, row 0 back."""
        idx = [i * nc for i in range(nr)] + [(nr - 1) * nc + j for j in range(1, nc)]
        idx += [i * nc + nc - 1 for i in range(nr - 2, -1, -1)] + [j for j in range(nc - 2, 0, -1)]
        return idx
    jt = int(np.argmin(np.abs(ts - TIP_T)))
    corner_idx = dict(tie={0: "l_in", (NR - 1) * NT: "r_in", (NR - 1) * NT + jt: "r_tip", (NR - 1) * NT + NT - 1: "r_out",
                           NT - 1: "l_out", jt: "l_tip"},
                      wrap={0: "w_b0", NC - 1: "w_b1", (NK - 1) * NC + NC - 1: "w_t1", (NK - 1) * NC: "w_t0"})
    for name in stays:
        nc_ = pieces[name]["nc"]
        corner_idx[name] = {0: "s_b0", nc_ - 1: "s_b1", 2 * nc_ + nc_ - 1: "s_t1", 2 * nc_: "s_t0"}
    outl, placed = {}, {}
    for name, p in pieces.items():
        loop = boundary(p["nr"], p["nc"])
        UV = p["UV"]
        if pl.signed_area(UV[loop]) < 0:
            loop = [loop[0]] + loop[1:][::-1]
        named = corner_idx[name]
        start = next(k for k, v in enumerate(loop) if v in named)
        loop = loop[start:] + loop[:start]
        pts, cn, last = [], [], None
        for k, v in enumerate(loop):
            q = UV[v]
            if v in named:
                pts.append([float(q[0]), float(q[1]), 0])
                cn.append(named[v])
                last = q
            elif np.linalg.norm(q - last) >= STEP:
                nxt = next((loop[(k + m) % len(loop)] for m in range(1, len(loop)) if loop[(k + m) % len(loop)] in named), None)
                if nxt is None or np.linalg.norm(UV[nxt] - q) >= STEP * 0.6:
                    pts.append([float(q[0]), float(q[1]), 2])
                    last = q
        off = np.array(BOARD[name])
        outl[name] = dict(points=[[round(a + off[0], 3), round(b + off[1], 3), t] for a, b, t in pts], corners=cn, notched=[])
        placed[name + "_uv"], placed[name + "_p"], placed[name + "_t"] = UV + off, p["V"], p["T"]
    placed["tie_s"], placed["tie_region"] = S_of.reshape(-1), region.reshape(-1)

    # ---- frame-0 checks: clearances and crossings
    def tree(V, T):
        return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in T], all_triangles=True)
    tt_, tw_ = tree(pieces["tie"]["V"], pieces["tie"]["T"]), tree(pieces["wrap"]["V"], pieces["wrap"]["T"])
    chk = {}
    for name, tr, p in (("tie", tt_, pieces["tie"]), ("wrap", tw_, pieces["wrap"])):
        clear = np.array([T_ALL.find_nearest(Vector(v))[3] for v in p["V"]]) * 1000
        part_hits = {}
        for pi, part in enumerate(PARTS):
            ov = tr.overlap(part_tree([part]))
            if ov:
                part_hits[part] = len(ov)
        chk[name] = dict(clear_min_mm=round(float(clear.min()), 2), clear_p5_mm=round(float(np.percentile(clear, 5)), 2),
                         crossings_with_avatar=part_hits)
    ov = tt_.overlap(tw_)
    dmin = min(tw_.find_nearest(Vector(v))[3] for v in pieces["tie"]["V"]) * 1000
    chk["tie~wrap"] = dict(crossings=len(ov), min_gap_mm=round(dmin, 2))
    Tt_ = pieces["tie"]["T"]
    Vt_ = pieces["tie"]["V"]
    self_x = 0
    for a, b in tt_.overlap(tt_):
        if a < b and not set(Tt_[a]) & set(Tt_[b]):
            if np.min(np.linalg.norm(Vt_[Tt_[a]][:, None] - Vt_[Tt_[b]][None], axis=2)) > 0.0005:
                self_x += 1
    chk["tie_self_crossings"] = self_x
    for name in stays:
        ts_ = tree(pieces[name]["V"], pieces[name]["T"])
        chk[name] = dict(tie_crossings=len(tt_.overlap(ts_)),
                         tie_min_gap_mm=round(1000 * min(ts_.find_nearest(Vector(v))[3] for v in pieces["tie"]["V"]), 2),
                         avatar_crossings={part: len(ts_.overlap(part_tree([part]))) for part in PARTS
                                           if ts_.overlap(part_tree([part]))},
                         clear_min_mm=round(1000 * min(T_ALL.find_nearest(Vector(v))[3] for v in pieces[name]["V"]), 2))
    if pad is not None:
        tp_ = tree(pad["V"], pad["F"])
        chk["pad"] = dict(tie_crossings=len(tt_.overlap(tp_)), wrap_crossings=len(tw_.overlap(tp_)),
                          tie_min_gap_mm=round(1000 * min(tp_.find_nearest(Vector(v))[3] for v in pieces["tie"]["V"]), 2),
                          wrap_min_gap_mm=round(1000 * min(tp_.find_nearest(Vector(v))[3] for v in pieces["wrap"]["V"]), 2),
                          avatar_crossings={part: len(tp_.overlap(part_tree([part]))) for part in PARTS
                                            if tp_.overlap(part_tree([part]))})
    # strain of the placed tie against its flat (edges), by region
    E = {(min(a, b), max(a, b)) for f in Tt_ for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
    E = np.array(sorted(E))
    l3 = np.linalg.norm(Vt_[E[:, 0]] - Vt_[E[:, 1]], axis=1) * 1000
    l2 = np.linalg.norm(pieces["tie"]["UV"][E[:, 0]] - pieces["tie"]["UV"][E[:, 1]], axis=1)
    st = l3 / np.maximum(l2, 1e-9) - 1
    reg = region.reshape(-1)
    chk["tie_edge_strain_pct"] = {nm: [round(100 * float(np.percentile(st[(reg[E[:, 0]] == r)], p)), 1) for p in (5, 50, 95, 99)]
                                  for nm, r in (("band", 0), ("his right end", 1), ("his left end", -1))}
    M["frame0"] = chk
    print("OUT frame0", json.dumps(chk))

    # ---- write
    for name, p in pieces.items():
        V3_, T3 = p["V"], p["T"]
        cy = float(V3_[:, 1].mean()) if name == "wrap" else CY
        if inward(V3_, T3, cy) < 0.5:
            T3 = T3[:, ::-1]
            p["T"] = T3
            placed[name + "_t"] = T3
        write_obj(D / f"{name}.obj", V3_, T3, p["UV"] + np.array(BOARD[name]), name)
        print(f"OUT {name}: {len(V3_)} points, {len(T3)} triangles, corners {outl[name]['corners']}, facing in "
              f"{inward(V3_, T3, cy):.2f}, flipped in the flat {p['flipped_in_flat']}")
    (D / "outlines.json").write_text(json.dumps(outl))
    # the tack: the wrap's front centre to the over end at the crossing (flat lines, board coordinates)
    jm = NT // 2
    S_mid = S_of[:, jm]

    def flat_at(side, q, t):
        """The cut (flattened) at q past the turn's start on this end, t across: from the grid."""
        fi = float(np.interp(side * (Lh[side] + q), S_mid, np.arange(NR)))
        i0 = min(int(fi), NR - 2)
        fr = fi - i0
        fj = t * (NT - 1)
        j0 = min(int(fj), NT - 2)
        fc = fj - j0
        G = UVf
        return ((1 - fr) * ((1 - fc) * G[i0, j0] + fc * G[i0, j0 + 1]) + fr * ((1 - fc) * G[i0 + 1, j0] + fc * G[i0 + 1, j0 + 1])), None
    f0, _ = flat_at(1, q_c - TACK_LEN / 2, 0.5)
    f1, _ = flat_at(1, q_c + TACK_LEN / 2, 0.5)
    tie_line = [(np.array([f0[0], f0[1]]) + BOARD["tie"]).tolist(), (np.array([f1[0], f1[1]]) + BOARD["tie"]).tolist()]
    v_c = WRAP_H - (s_c - s_top) * 1000                         # the crossing's height on the wrap
    v_c = float(np.clip(v_c, TACK_LEN / 2 + 1.5, WRAP_H - TACK_LEN / 2 - 1.5))
    wrap_line = [[BOARD["wrap"][0], BOARD["wrap"][1] + v_c + TACK_LEN / 2], [BOARD["wrap"][0], BOARD["wrap"][1] + v_c - TACK_LEN / 2]]
    # run-h: the pad lies between the wrap's front and the over end: no front tack
    tacks = [] if PAD else [dict(a="wrap", a_pts=wrap_line, b="tie", b_pts=tie_line, label="the wrap's front to the over end at the crossing")]
    if opt("tack_under", 1):
        # and its back to the under end (run-e: tacked to the over end only, the wrap slid down that end off the crossing)
        # (run-f took these from the drawn flat without mirroring it for this end: the line was on the wrong end)
        g0, _ = flat_at(-1, q_c - TACK_LEN / 2, 0.5)
        g1, _ = flat_at(-1, q_c + TACK_LEN / 2, 0.5)
        f_v = v_c / WRAP_H
        Pr_v = WRAP_EDGE + (WRAP_MID - WRAP_EDGE) * (1 - (2 * f_v - 1) ** 2)
        if PAD:
            Pr_v = M["wrap"]["cut_round_mm"]
        xb = Pr_v / 2 - 8.0                                   # 8 mm round from the back seam, on his left half
        tacks.append(dict(a="wrap", a_pts=[[BOARD["wrap"][0] + xb, BOARD["wrap"][1] + v_c + TACK_LEN / 2],
                                           [BOARD["wrap"][0] + xb, BOARD["wrap"][1] + v_c - TACK_LEN / 2]],
                          b="tie", b_pts=[(np.array([g0[0], g0[1]]) + BOARD["tie"]).tolist(),
                                          (np.array([g1[0], g1[1]]) + BOARD["tie"]).tolist()],
                          label="the wrap's back to the under end at the crossing"))
    M["knot"]["tack_on_wrap_height_mm"] = round(v_c, 1)
    if PAD and TACK_UNDER_PAD:
        # the wrap's lower front edge (3 mm in from it), his left to his right, onto the over end across its width under
        # the pad (t 0.05 -> 0.95 runs his left to his right on that end)
        qu = M["wrap"]["tack_under_pad_on_over_end_q_mm"]
        w_pts = [[BOARD["wrap"][0] + p_, BOARD["wrap"][1] + 3.0] for p_ in (TUP_W / 2, 0.0, -TUP_W / 2)]
        t_pts = [(np.array(flat_at(1, qu, t_)[0]) + BOARD["tie"]).tolist() for t_ in (0.05, 0.5, 0.95)]
        tacks.append(dict(a="wrap", a_pts=w_pts, b="tie", b_pts=t_pts,
                          label="the wrap's lower front edge to the over end under the pad"))
    for name, s in stays.items():
        # the band's lower edge, STAY_H/2 up, onto the stay's middle line, azimuth by azimuth
        side = s["side"]
        A, Lg = a_grid[side]
        b_pts, a_pts = [], []
        for j in range(0, len(s["az"]), 2 if len(s["az"]) > 6 else 1):
            a = float(s["az"][j])
            u = float(np.interp(abs(a), np.abs(A)[::-1], Lg[::-1]))
            H = form_height(a)
            b_pts.append((np.array(flat_at(side, u - Lh[side], (STAY_H / 2) / H)[0]) + BOARD["tie"]).tolist())
            a_pts.append([BOARD[name][0] + side * s["ul"][j], BOARD[name][1] + STAY_H / 2])
        if abs(float(s["az"][-1])) != abs(float(s["az"][j])):
            a = float(s["az"][-1])
            u = float(np.interp(abs(a), np.abs(A)[::-1], Lg[::-1]))
            b_pts.append((np.array(flat_at(side, u - Lh[side], (STAY_H / 2) / form_height(a))[0]) + BOARD["tie"]).tolist())
            a_pts.append([BOARD[name][0] + side * s["ul"][-1], BOARD[name][1] + STAY_H / 2])
        tacks.append(dict(a=name, a_pts=a_pts, b="tie", b_pts=b_pts,
                          label=f"the band's lower edge to the collar's base ({'his left' if side > 0 else 'his right'} front)"))
    seams = [("wrap", "w_b0", "w_t0", "wrap", "w_b1", "w_t1")]
    pp, edges_of = [], {}
    for name, o in outl.items():
        P2 = [q[:2] for q in o["points"]]
        ci = [i for i, q in enumerate(o["points"]) if q[2] == 0]
        n = len(ci)
        ed = {f"{o['corners'][k]}>{o['corners'][(k + 1) % n]}": (ci[k], ci[(k + 1) % n]) for k in range(n)}
        if pl.signed_area(P2) < 0:
            m_ = len(P2)
            P2 = P2[::-1]
            ed = {k: ((m_ - 1 - j) % m_, (m_ - 1 - i) % m_) for k, (i, j) in ed.items()}
        edges_of[name] = ed
        pp.append(pl.Piece(name, P2, ed))

    def edge_name(piece, c1, c2):
        ed = edges_of[piece]
        return f"{c1}>{c2}" if f"{c1}>{c2}" in ed else f"{c2}>{c1}"
    labels = ["the wrap's back seam"]
    seams_pl = [pl.Seam((a, edge_name(a, a1, a2)), (b, edge_name(b, b1, b2)), True, lab)
                for (a, a1, a2, b, b1, b2), lab in zip(seams, labels)]
    pat = pl.Pattern("Harlequin BT2 cravat (tie and wrap)", pp, seams_pl, notes={})
    problems, rows_ = pat.check()
    for r in rows_:
        print(f"OUT seam {r['seam']}: {r['a']} / {r['b']} mm (diff {r['diff']})")
    if problems:
        raise ValueError("; ".join(problems))
    pl.to_json(pat, D / "pattern.json")
    areas = {p.name: round(abs(pl.signed_area(p.points)), 1) for p in pp}
    elastic = [dict(piece="wrap", c1="w_t0", c2="w_t1", ratio=EL_TOP, label="the wrap's top edge"),
               dict(piece="wrap", c1="w_b0", c2="w_b1", ratio=EL_BOT, label="the wrap's bottom edge")] if PAD else []
    (D / "seams.json").write_text(json.dumps(dict(seams=seams, inner=[], tacks=tacks, elastic=elastic, lengths_mm=rows_, areas_mm2=areas,
                                                  board=BOARD, band_half_length_mm={"1": Lh[1], "-1": Lh[-1]})))
    np.savez(D / "placed.npz", **placed)
    M["seams_mm"] = rows_
    M["areas_cm2"] = {k: round(v / 100, 1) for k, v in areas.items()}
    M["total_area_cm2"] = round(sum(areas.values()) / 100, 1)
    M["design"] = dict(w_band=W_BAND, lift_band_mm=LIFT_BAND * 1000, x_turn_mm=X_TURN * 1000, taper=TAPER, r3=R3, r_f=R_F,
                       phi_k=PHI_K, phi_b=PHI_B, l_k=L_K, l_g=L_G, w_knot=W_KNOT, blade_max=BLADE_MAX, widen=WIDEN,
                       tip_z=TIP_Z, tip_t=TIP_T, off_knot=OFF_KNOT, off_blade=OFF_BLADE, wrap_h=WRAP_H, wrap_mid=WRAP_MID,
                       wrap_edge=WRAP_EDGE, wrap_gap=WRAP_GAP, ring_top=RING_TOP, ring_back=RING_BACK)
    (D / "measurements.json").write_text(json.dumps(M, indent=1, default=float))
    band_w = [round(float(np.linalg.norm(UVf[i, -1] - UVf[i, 0])), 1) for i in (int(np.argmin(np.abs(S_mid))),)]
    M["tie"]["band_cut_width_at_centre_back_mm"] = band_w[0]
    notes = [
        "Harlequin Body Type 2 cravat: the tie (one piece) and the wrap (the knot). Black silk satin; no interfacing.",
        (f"Tie: the band cut to the collar: {band_w[0]:.0f} wide at the back"
         + (f" (its height, a rolled top edge {R_ROLL:.1f} mm and {FLAP:.0f} mm folded down outside)" if ROLL else
            " (its height; the top edge rolled 2-3 mm when it is thickened)")
         + f", {Lh[-1] + Lh[1]:.0f} long between the turns along its lower edge; the ends"
         f" {W_KNOT:.0f} wide through the knot, turning {PHI_K:.0f} degrees down, then {PHI_B:.0f} into blades widening to"
         f" {BLADE_MAX:.0f}, pointed. The cut is the placement laid flat." if FLATTEN else
         f"Tie: band {W_BAND:.0f} wide, {Lh[-1] + Lh[1]:.0f} long between the turns (the collar's base round, measured on its form);"
         f" each end turns {PHI_K:.0f} + {PHI_B - PHI_K:.0f} degrees down into a blade widening to {BLADE_MAX:.0f}, pointed."),
        f"Blades past the turn: his right {tip[1]:.0f}, his left {tip[-1]:.0f} to the point; points {TIP_Z * 100:.1f} cm,"
        f" under the waistcoat, above its top button ({STATIONS['waistcoat_buttons'][1]} cm).",
        (f"Knot pad: a pillow {PAD_W:.0f} wide, {PAD_H:.0f} tall, {PAD_D:.0f} deep over the crossing, its back on the crossed"
         f" ends (a hidden form; in MD a collider). Wrap: {WRAP_H:.0f} high, {M['wrap']['cut_round_mm']:.0f} round (sewn ring,"
         f" seam at the back), round the pad and the ends; elastics on its top and bottom edges drawn to"
         f" {M['wrap']['elastic_top_bottom_mm'][0]:.0f} and {M['wrap']['elastic_top_bottom_mm'][1]:.0f} mm (gathered pinches above"
         f" and below the pad); its back tacked {TACK_LEN:.0f} mm to the under end at the crossing." if PAD else
         f"Wrap: {WRAP_H:.0f} high, {WRAP_MID * WRAP_DRAW:.0f} round (sewn ring, seam at the back), drawn tight round the"
         f" crossed ends: in MD placed {WRAP_MID:.0f} round and shrunk to {100 * WRAP_DRAW:.0f}% across; tacked {TACK_LEN:.0f} mm"
         f" to each end at the crossing." if WRAP_DRAW < 1 else
         f"Wrap: {WRAP_H:.0f} high, {WRAP_MID:.0f} round its middle, {WRAP_EDGE:.0f} at its edges; seamed at the back into a ring"
         f" round the crossing; tacked {TACK_LEN:.0f} mm to the over end at the crossing."),
        "Worn: the band round the collar, the end from his left over the end from his right at the throat, the wrap round"
        " the crossing; the blades' lower parts under the waistcoat's fronts.",
        "[measured] off the workbench; proportions [board]; the rest [mine]."]
    (D / "sheet.json").write_text(json.dumps(dict(
        path=str(REVIEW / "pattern-sheet.png"), notes=notes,
        seams=[[lab, [a, edge_name(a, a1, a2)], [b, edge_name(b, b1, b2)]] for (a, a1, a2, b, b1, b2), lab in zip(seams, labels)],
        tacks=tacks, inner=[],
        pieces={p.name: dict(order=list(edges_of[p.name]), corners=outl[p.name]["corners"],
                             edges={e: np.asarray(p.edge_points(e)).tolist() for e in edges_of[p.name]}) for p in pp})))
    print("OUT measurements", json.dumps({k: M[k] for k in ("band_form", "band", "tie", "knot", "wrap", "areas_cm2", "total_area_cm2")}, default=float))


def write_obj(path, V, T, UV, name):
    """V in metres (x, y front, z up) -> MD's frame (x, z, y); the swap mirrors, so faces are reversed. UVs in metres."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    lines += [f"vt {u / 1000:.6f} {v / 1000:.6f}" for u, v in UV]
    lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in T]
    path.write_text("\n".join(lines) + "\n")


def inward(V, T, centre_y=CY):
    """The share of triangles whose 3D normal faces the neck's / torso's axis (or the ring's own)."""
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    c = V[T].mean(1)
    out = c - np.array([0.0, centre_y, 0.0])
    out[:, 2] = 0
    return float(np.mean((n * out).sum(1) < 0))


main()
