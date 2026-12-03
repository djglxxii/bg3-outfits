"""Pop Princess leg warmers: the warmer's shape as an object, for tools/create_pop_princess_warmers.py. The left leg;
Blender coordinates (x her left, y front, z up, metres). Pure numpy.

The object: a straight chunky rib tube. From the top (52 cm) to 38 cm it is smooth on the calf; below, its extra length
is five folds stacked on each other, each a bulge between two creases that wander round the leg and fade in places;
under them a bottom band falls over the shoe and curls in to the hem, a little off the shoe, low behind and high in
front. A cloth drop of a too-long tube (the Y2K jeans' method,
trousers.md §5) crumpled it lengthwise or did not settle in 20 minutes (handbook, 2026-12-02); the user: "I thought you
could make this object that looks like crumpled leg warmer material and be done".

Read off the approved pack (projects/pop-princess/reference/pack, 1.3 px/mm; the side views placed by the painted
heel) against the bare HUM_F leg [measured 2026-12-02]:
- top 52 cm (the source; the knee head 56.3). From 38 to 52 cm a smooth tube 122-129 mm across and 135-143 deep: on
  the calf at its widest (116 x 126 at z 0.38-0.40), then straight up, bridging the hollow behind the knee.
- the folds, z 0.14-0.36: 141-166 across and 160-187 deep; five in the front view, creases near 33, 29, 25 and 21 cm
  under a bunch starting about 37 cm, over a bottom band that curls in onto the shoe; centred about 8 mm outward of
  the leg's own centre (front view).
- the hem: about 4.5 cm up at the back, 7 mm behind the heel; about 13 at the front, over the laces; in plan about
  137 across and 163 deep, 10-14 mm outside the sole at the sides.
"""
import math

import numpy as np

TOP_Z = 0.520
N_COLS = 80                     # columns round the tube; column 0 at the front, then her outer side [the
                                # Aerobics warmers' 80, passed in game; v1 had 128]
P_EXP = 2.3                     # superellipse exponent of every section [mine]
EASE = 0.006                    # the top band's least room off the skin [mine]
FRONT_EASE = 0.010              # off the shin in front [measured: painted 8-14 mm]
# the bare left leg's extent by height, (z, x0, x1, y0, y1): ray sections of HUM_F_NKD_Body_A_Mesh [measured]
LEG = np.array((
    (0.10, 0.065, 0.124, -0.094, -0.010), (0.12, 0.069, 0.123, -0.094, -0.015), (0.14, 0.070, 0.124, -0.094, -0.018),
    (0.16, 0.069, 0.125, -0.096, -0.019), (0.18, 0.068, 0.127, -0.098, -0.018), (0.20, 0.066, 0.130, -0.100, -0.017),
    (0.22, 0.064, 0.134, -0.103, -0.015), (0.24, 0.061, 0.139, -0.105, -0.013), (0.26, 0.058, 0.142, -0.108, -0.010),
    (0.28, 0.056, 0.146, -0.111, -0.007), (0.30, 0.052, 0.149, -0.114, -0.004), (0.32, 0.048, 0.152, -0.118, -0.001),
    (0.34, 0.046, 0.155, -0.120, 0.001), (0.36, 0.044, 0.156, -0.121, 0.003), (0.38, 0.042, 0.157, -0.122, 0.004),
    (0.40, 0.041, 0.157, -0.120, 0.006), (0.42, 0.041, 0.155, -0.118, 0.007), (0.44, 0.043, 0.152, -0.113, 0.008),
    (0.46, 0.045, 0.150, -0.108, 0.010), (0.48, 0.048, 0.147, -0.101, 0.012), (0.50, 0.049, 0.144, -0.093, 0.015),
    (0.52, 0.047, 0.140, -0.083, 0.025), (0.54, 0.043, 0.136, -0.077, 0.033), (0.56, 0.040, 0.134, -0.074, 0.042),
    (0.58, 0.039, 0.136, -0.072, 0.044)))
TOP_W = 0.126                   # the top band across [measured, painted 122-129]
TOP_XC = 0.098                  # its centre across: the calf's at z 0.42 [measured]
BACK_LINE = ((0.40, -0.124), (0.52, -0.108))   # its back hangs straight from the calf [measured, painted -0.105 at 0.50]
BAND_LOW, ROLL_TOP = 0.385, 0.330               # the smooth band ends, the rolls' envelope is reached [measured 0.33-0.38]
ROLLS = (0.067, 0.079, (0.104, -0.058))         # the creases' envelope: half across, half deep, centre [measured: painted
                                                # means about 150 x 178 at the crests]
HEM_W, HEM_D, HEM_C = 0.126, 0.163, (0.106, -0.046)    # the hem in plan [measured: deep 163 in the side views; across
                                                       # 126, the front view's lower corners, where the band curls in
                                                       # (v1-v3 used 137, the plan at the sole, and the band read as a pipe)]
HEM_W_BACK = 0.118              # it narrows behind, over the heel [measured, back view at z 0.04-0.06]
HEM_BACK, HEM_FRONT, HEM_K = 0.045, 0.115, 1.0         # the hem's height behind and in front, how it rises round [measured:
                                                       # in front it rests on the laces (the side views, 11-12 cm; where the
                                                       # laces reach the warmer's front, 7.3 cm out at 11.5 cm). v1 tucked it
                                                       # into the collar at 13.5 cm, under the folds: a shelf]
# The folds: the painted front view has five about 4 cm apart (creases near 33, 29, 25 and 21 cm, the bunch from about
# 37 cm) over a bottom band [measured, 1.29 px/mm]. Their shape is the Aerobics warmers' (tools/create_aerobics_
# legwarmers.py; modelling.md, "Scrunched rolls"; passed in game): each crest a third of the way up, a long gentle
# upper slope and a round turn-under, so each hangs over the crease below; the creases wave round the leg; each
# crease's floor fills in over part of the leg, so neighbouring folds merge and part.
# The creases, top to bottom: mean height and waviness round the leg (amplitude m, harmonic, phase) [heights
# measured, waviness mine, within the Aerobics' 30% of a fold]
CREASES = ((0.372, ((0.004, 1, 0.3), (0.003, 2, 1.1))),
           (0.333, ((0.010, 1, 2.2), (0.004, 2, 0.4), (0.003, 3, 2.0))),
           (0.291, ((0.012, 1, 4.0), (0.005, 2, 2.6), (0.003, 3, 0.7))),
           (0.249, ((0.011, 1, 0.9), (0.005, 2, 5.1), (0.003, 3, 3.9))),
           (0.209, ((0.010, 1, 3.0), (0.004, 2, 1.5), (0.003, 3, 5.6))),
           (0.170, ((0.006, 1, 5.3), (0.004, 2, 3.4))))
GAP = 0.016                     # the least height between two creases [Aerobics: 40% of a fold]
FILL = (0.10, 0.72)             # a crease's floor, as a share of the shallower fold beside it [Aerobics]
FILL_PH = ((0.0, 0.0), (1.0, 2.2), (3.5, 0.2), (5.5, 1.7), (2.4, 4.6), (0.8, 3.0))   # its phases [mine]
FILL_BACK = (0, 0, 0, 0, 0.2, 0.9)   # and how much more it fills toward the back: the last crease fades there, the
                                     # bottom band flaring over the heel [mine]
PEAK_AT, EXP_OVER, EXP_UNDER = 0.32, 1.0, 0.5   # the fold's crest and its two sides' roundness [Aerobics]
DEPTH_VAR = (0.28, 0.12)        # each fold's depth varies round the leg, once and three times round [Aerobics]
# the folds, top to bottom, then the bottom band: depth beyond the crease envelope (m), the depth's phases, how much
# it shrinks toward the back [depths mine, as v1: they make the painted widths]
BULGES = ((0.007, (0.7, 1.3), 0.0), (0.011, (3.1, 4.1), 0.0), (0.012, (5.0, 0.6), 0.0), (0.012, (1.8, 2.9), 0.0),
          (0.011, (4.2, 0.4), 0.3), (0.010, (1.1, 5.0), 0.6))
BAND_PEAK, BAND_OVER, BAND_UNDER = 0.60, 0.9, 0.8   # the bottom band: a soft roll curling in to the hem [mine; 0.5 turned
                                                    # under tighter than the knit is thick: the lining crossed it]
ROLL_U = (0.0, 0.06, 0.15, 0.24, 0.32, 0.44, 0.60, 0.80)   # rows in a fold, lower crease (0) to upper [Aerobics]
BAND_U = (0.0, 0.08, 0.20, 0.35, 0.50, 0.60, 0.72, 0.86)   # rows in the bottom band, hem (0) to its crease [mine]
ROWS = dict(band=9, join=3)     # rows down the smooth top band and into the folds [mine]

# the painted warmer by height (m): across in the front view, deep in the side views (her left and right averaged)
PAINTED_ACROSS = {0.16: 128, 0.18: 145, 0.20: 166, 0.24: 157, 0.26: 143, 0.30: 150, 0.32: 154, 0.34: 144, 0.36: 141,
                  0.38: 133, 0.40: 124, 0.44: 129, 0.48: 127, 0.52: 122}
PAINTED_DEEP = {0.08: 88, 0.10: 121, 0.12: 152, 0.14: 180, 0.16: 168, 0.18: 181, 0.20: 178, 0.22: 182, 0.24: 175,
                0.26: 180, 0.28: 187, 0.30: 182, 0.32: 160, 0.34: 175, 0.36: 162, 0.38: 137, 0.40: 140, 0.44: 144,
                0.48: 139, 0.52: 133}


def ss(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def leg_at(z):
    """(x0, x1, y0, y1) of the bare leg at height z."""
    return [float(np.interp(z, LEG[:, 0], LEG[:, k])) for k in range(1, 5)]


def band_section(z):
    """(cx, cy, rx, ry) of the top band at height z: the calf's widest, straight up, the shin's front plus ease."""
    x0, x1, y0, y1 = leg_at(z)
    yf = y1 + FRONT_EASE
    yb = min(y0 - EASE, float(np.interp(z, [p[0] for p in BACK_LINE], [p[1] for p in BACK_LINE])))
    xa, xb = min(x0 - EASE, TOP_XC - TOP_W / 2), max(x1 + EASE, TOP_XC + TOP_W / 2)
    return np.array(((xa + xb) / 2, (yf + yb) / 2, (xb - xa) / 2, (yf - yb) / 2))


def envelope(z):
    """(cx, cy, rx, ry) of the smooth tube under the folds at height z."""
    rolls = np.array((ROLLS[2][0], ROLLS[2][1], ROLLS[0], ROLLS[1]))
    if z >= BAND_LOW:
        return band_section(z)
    return band_section(BAND_LOW) + (rolls - band_section(BAND_LOW)) * ss(BAND_LOW, ROLL_TOP, z)


def hem_ellipse(th):
    """The hem's point in plan at column angle th when no shoe is given."""
    hw = HEM_W_BACK + (HEM_W - HEM_W_BACK) * (1 + math.cos(th)) / 2
    r = radius(hw / 2, HEM_D / 2, th)
    return np.array((HEM_C[0] + r * math.sin(th), HEM_C[1] + r * math.cos(th)))


def radius(rx, ry, th, p=P_EXP):
    """Distance from the centre to a superellipse (rx across, ry deep) in direction th (0 front, pi/2 her outer side)."""
    s, c = abs(math.sin(th)), abs(math.cos(th))
    return 1.0 / ((s / rx) ** p + (c / ry) ** p) ** (1.0 / p)


def hem_height(th):
    """The hem's designed height at column angle th (0 the front, pi the back)."""
    return HEM_BACK + (HEM_FRONT - HEM_BACK) * ((1 + math.cos(th)) / 2) ** HEM_K


def wave(terms, th):
    return sum(a * math.sin(n * th + p) for a, n, p in terms)


def back(th):
    """0 at the front, 1 at the back."""
    return (1 - math.cos(th)) / 2


def creases(th):
    """The heights of the folds' creases at column angle th, top to bottom, each at least GAP under the last and above
    the hem."""
    zs = []
    for z, w in CREASES:
        z = z + wave(w, th)
        if zs:
            z = min(z, zs[-1] - GAP)
        zs.append(z)
    floor = hem_height(th) + GAP
    for k in range(len(zs) - 1, -1, -1):
        floor = max(floor, zs[k])
        zs[k] = floor
        floor += GAP
    return zs


def fill(k, th):
    """Crease k's floor as a share of the shallower fold beside it."""
    a, b = FILL_PH[k]
    w = ss(-0.3, 1.0, 0.7 * math.sin(th + a) + 0.3 * math.sin(2 * th + b))
    return min(FILL[0] + (FILL[1] - FILL[0]) * w + FILL_BACK[k] * back(th), 1.0)


def bulge(k, th):
    d, (a, b), shrink = BULGES[k]
    return d * (1 + DEPTH_VAR[0] * math.sin(th + a) + DEPTH_VAR[1] * math.sin(3 * th + b)) * (1 - shrink * back(th))


def point(z, th, extra=0.0, z_hem=None, hem=None, z_band=None):
    """The point at height z on column th, extra beyond the envelope. Below z_band the envelope moves toward the hem
    point hem (x, y) at z_hem."""
    cx, cy, rx, ry = envelope(z)
    r = radius(rx, ry, th)
    p = np.array((cx + r * math.sin(th), cy + r * math.cos(th)))
    if z_band is not None and z < z_band:
        p = p + (hem - p) * ss(z_band, z_hem, z)
    d = np.array((math.sin(th), math.cos(th)))
    return np.array((*(p + d * extra), z))


def column(th, hem=None):
    """One column of the warmer, top to hem: its points (rows, 3) and the rest length down it at each row."""
    hem = hem_ellipse(th) if hem is None else np.asarray(hem, float)
    cz = creases(th) + [hem_height(th)]
    zh, zb = cz[-1], cz[-2]
    nb = len(BULGES)

    def at(z, extra=0.0):
        return point(z, th, extra, zh, hem, zb)

    pts = [at(z) for z in np.linspace(TOP_Z, BAND_LOW, ROWS["band"] + 1)]
    pts += [at(z) for z in np.linspace(BAND_LOW, cz[0], ROWS["join"] + 1)[1:]]
    A = [bulge(k, th) for k in range(nb)]
    Rc = [0.0] + [fill(k, th) * min(A[k - 1], A[k]) for k in range(1, nb)] + [0.0]   # each crease's floor
    for k in range(nb):                                         # each fold, top to bottom, then the bottom band
        top, low = cz[k], cz[k + 1]
        peak, over, under, us = (PEAK_AT, EXP_OVER, EXP_UNDER, ROLL_U) if k < nb - 1 else \
            (BAND_PEAK, BAND_OVER, BAND_UNDER, BAND_U)
        for u in reversed(us):                                  # u: 0 the lower crease (or the hem), 1 the upper
            if u < peak:
                t, e, base = (u - peak) / peak, under, Rc[k + 1]
            else:
                t, e, base = (u - peak) / (1 - peak), over, Rc[k]
            pts.append(at(low + u * (top - low), base + (A[k] - base) * max(0.0, 1 - t * t) ** e))
    P = np.array(pts)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return P, s


def grid(n=N_COLS, hem=None):
    """The warmer's outer surface: (rows, n, 3), column 0 at the front, and the rest length down column 0. hem: the
    hem's points in plan, (n, 2), one per column (default: the measured ellipse)."""
    cols = [column(math.tau * j / n, None if hem is None else hem[j]) for j in range(n)]
    return np.stack([c[0] for c in cols], 1), cols[0][1]
