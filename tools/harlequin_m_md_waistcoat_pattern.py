"""Harlequin Body Type 2 (HUM_M) waistcoat: the flat pattern, drafted from the body's measurements (2026-12-08).

A man's single-breasted waistcoat cut as a tailor cuts one: two fronts and a back in two halves, each a flat piece
drafted from tape measurements of the wearer (HUM_M in the game's rest pose with his shirt on: avatar.npz from
tools/harlequin_m_md_waistcoat.py avatar). Nothing is traced off a surface and nothing comes from the old waistcoat.

The measurements (all on the tape line: the convex hull of a slice, so hollows are spanned):
- half girths front and back at every centimetre from the hem to the chest (the front from the centre front to the
  side line, the back from the centre back to it);
- the over-shoulder lengths: from the chest level up the front and up the back to the shoulder seam, at the side of
  the neck and at the shoulder's end (a tailor's front and back balance);
- the neck's width at the collar's base, the shoulder seam's length, the armhole's depth, the side's length;
- the stations of each cut edge (neckline, armhole) where the design puts it on the body, each as two tape lengths:
  across from the centre line and up from the chest line.
The design lines themselves (where the V point, the buttons' lap, the points and the hems are) are the brief's heights.

After a fitting (a drape in Marvelous Designer measured by tools/harlequin_m_md_waistcoat.py measure) the cut edges are
re-marked: the measure step writes, for each free edge, where the design line fell on the draped cloth in the pattern's
own coordinates (a tailor's chalk line on the toile), and `fit=<file>` redraws those edges through the marks. Seams,
darts and girths change only by the numbers below.

Runs under Blender's Python (for its constrained Delaunay triangulator; no .blend is opened):
  python tools/harlequin_m_md_waistcoat.py pattern [fit=<fit.json>] [key=value ...]
Writes under reference/game/harlequin-bt2/md-waistcoat/: measurements.json, design.json, outlines.json, seams.json,
<piece>.obj (each piece placed round the body, its flat pattern as UVs), placed.npz, pattern.json, and the pattern
sheet projects/harlequin/review/bt2/wc-md-r1/pattern-sheet.png.

The fitting recuts use isolated copies of the four-panel cut:
  tools/bin/blender.cmd --background --python-exit-code 1 --python tools/harlequin_m_md_waistcoat_pattern.py -- recut=2
Use recut=3 to add the upper-back armhole correction. The pattern and sheet
data are written to reference/game/harlequin-bt2/md-waistcoat/pattern-r<recut>/.

Units: the flat pattern is in mm (u across from the centre line, v up from the chest line); the body is in metres,
x his left, y front, z up. Numbers marked [mine] are my choices, [brief] the piece's brief, [measured] off the avatar.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl  # noqa: E402

D = ROOT / "reference/game/harlequin-bt2/md-waistcoat"
REVIEW = ROOT / "projects/harlequin/review/bt2/wc-md-r1"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
RECUT = OPT.get("recut")
if RECUT not in (None, "2", "3") or (RECUT and OPT.get("fit")):
    raise ValueError("Use recut=2, recut=3, or fit=<file> for a separate fitting.")
OUT = D / f"pattern-r{RECUT}" if RECUT else D
if RECUT:
    REVIEW = OUT
PACK = ROOT / "projects/harlequin/reference/bt2/pack/pieces.json"
STATIONS = json.loads(PACK.read_text(encoding="utf-8"))["stations"]


def opt(name, default):
    return type(default)(OPT.get(name, default))


# ---------------------------------------------------------------------------------------------------- design numbers
Z_CHEST = STATIONS["chest"] / 100
Z_V = STATIONS["waistcoat_v_point"] / 100
STAND = opt("stand", 18.0)       # each front's button stand past the centre front, mm [brief: his left front 18 mm past
                                 # the centre; the right front is cut the same, as a pair of fronts is]
Z_LAP_LO = opt("z_lap_lo", 1.176)  # the fronts are closed down to here: 16 mm under the lowest button's centre (119.2) [mine]
Z_TIP = STATIONS["waistcoat_points"] / 100
U_TIP = opt("u_tip", 55.0)       # the tip's distance from the centre front, mm [mine, from the design's front view]
Z_BACK_HEM = STATIONS["waistcoat_back_hem"] / 100
BELT_COVER = 0.008               # the side hem lies this far under the belt's top edge [mine]
ARMPIT_DROP = opt("armpit_drop", 0.075)  # the armhole's bottom under the armpit, m [mine, in the brief's 60-80 mm; the old one's 70 rubbed]
NECK_GAP = opt("neck_gap", 0.003)        # the neck edge beside the collar's base, m [mine]
Y_SEAM = opt("y_seam", -0.028)   # the shoulder seam's line seen from above: along the top of the shoulder from the side of
                                 # the neck, 2 cm forward of the crest (a waistcoat's back comes over the shoulder) [mine]
X_SEAM_END = opt("x_end", 0.190)  # the shoulder seam's outer end, 14 mm inside the shoulder joint's x (0.2036) [mine]
ARM_B = opt("arm_b", 0.099)      # the armhole oval's half width front to back, m [mine: clear of the sleeve's root, measured]
ARM_Y_TOP, ARM_Y_BOT = opt("arm_y_top", -0.030), opt("arm_y_bot", -0.010)   # the oval's top and bottom, y [mine]
# waist shaping [mine]: how the measured girth difference between chest and waist is shared
DART_F_U = opt("dart_f_u", 105.0)     # the front dart's line from the centre front, mm (under the chest's fullest point)
DART_F_APEX = opt("dart_f_apex", 1.365)
DART_F_W = opt("dart_f_w", 10.0)      # its intake at the waist, mm
DART_F_HEM = opt("dart_f_hem", 4.0)   # and at the hem (the points lie out over the belt)
DART_B_U = opt("dart_b_u", 100.0)     # the back dart's line from the centre back, mm (under the shoulder blade)
DART_B_APEX = opt("dart_b_apex", 1.425)
DART_B_W = opt("dart_b_w", 24.0)
DART_B_HEM = opt("dart_b_hem", 20.0)
CB_IN = opt("cb_in", 14.0)            # the centre-back seam's shaping at the waist, mm
CB_HEM = opt("cb_hem", 12.0)
Z_WAIST = opt("z_waist", 1.265)       # the girths follow the body's tape line down to here; below it the cloth runs to
                                      # the belt and hem (it does not follow the shirt into the hollow above the belt) [mine]
EASE = opt("ease", 0.0)               # ease on each half girth, mm [mine: fitted, lying on the shirt]
SKIN = opt("skin", 1.0)               # the cloth's distance off the shirt in MD (the avatar's skin offset), mm
Z_C = 1.460                           # above this the pieces are measured up the body (over the shoulder), below it round it
X_REF, K_SH = 0.130, 1.05             # past this x the shoulder is measured along its own slope (20 degrees [measured])
LIFT, LIFT_OVER = 0.014, 0.026        # the pieces are placed this far off the body; his left front further (it laps over)
BOARD = {"front_l": 60.0, "front_r": -60.0, "back_l": 460.0, "back_r": -460.0}   # each piece's shift on MD's 2D board, mm
STEP = 4.0                            # outline points every 4 mm (patternlib.md_outline's)
GRID = opt("grid", 9.0)               # the placed mesh's inside points, mm
NOTCH = 1.5

# ---------------------------------------------------------------------------------------------------- the body (form)
_d = np.load(D / "avatar.npz")
AV, AF, APART, AARM, PARTS = _d["V"], _d["F"], _d["part"], _d["arm"], list(_d["parts"])
BODYJ = json.loads((D / "body.json").read_text())
Z_ARMPIT = BODYJ["armpit_z"]
Z_U = Z_ARMPIT - ARMPIT_DROP
_pid = PARTS.index
SEL_TORSO = (~AARM) & (APART != _pid("neck")) & (APART != _pid("body"))        # what the tape goes round
SEL_SHIRT_ALL = (APART == _pid("shirt")) & (np.abs(AV[AF].mean(1)[:, 0]) < 0.215)
SEL_UNDER = (APART != _pid("neck")) & (APART != _pid("collar"))
from mathutils import Vector  # noqa: E402
from mathutils import geometry as G  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def tree_of(sel):
    return BVHTree.FromPolygons([tuple(p) for p in AV], [tuple(f) for f in AF[sel]], all_triangles=True)


T_SHIRT = tree_of(SEL_SHIRT_ALL)
T_UNDER = tree_of(SEL_UNDER)                    # shirt, body, trousers, belt: what the cloth lies on, without the collar
T_ALL = tree_of(APART != _pid("neck"))
T_COLLAR = tree_of(APART == _pid("collar"))


def ray(tree, o, d, far=1.0):
    h = tree.ray_cast(Vector(o), Vector(d), far)
    return None if h[0] is None else np.array(h[0])


def slice_segments(sel, axis, value, mirror=True):
    """Where the selected triangles cross coordinate[axis] == value: points in the other two coordinates. With
    `mirror`, the other side's slice (x -> -x) is added, so every measure is the same left and right."""
    T = AV[AF[sel]]
    out = []
    for sgn in ((1, -1) if mirror else (1,)):
        P = T.copy()
        if axis == 0:
            P = P[(P[:, :, 0] * sgn > -0.01).any(1)]
            h = P[:, :, 0] * sgn - value
        else:
            P[:, :, 0] *= sgn
            h = P[:, :, axis] - value
        other = [a for a in range(3) if a != axis]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            m = (h[:, a] * h[:, b]) < 0
            t = h[m, a] / (h[m, a] - h[m, b])
            out.append((P[m, a] + (P[m, b] - P[m, a]) * t[:, None])[:, other])
    return np.concatenate(out) if out else np.zeros((0, 2))


class Ring:
    """A closed polygon by arc length, starting at vertex 0, in the order given."""

    def __init__(self, P):
        self.P = np.asarray(P, float)
        Q = np.vstack([self.P, self.P[:1]])
        self.seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
        self.cum = np.concatenate([[0], np.cumsum(self.seg)])
        self.L = float(self.cum[-1])
        self.Q = Q

    def at(self, s):
        s = np.mod(s, self.L)
        i = int(min(np.searchsorted(self.cum, s, side="right") - 1, len(self.seg) - 1))
        t = (s - self.cum[i]) / max(self.seg[i], 1e-12)
        return self.Q[i] + (self.Q[i + 1] - self.Q[i]) * t

    def tangent(self, s):
        s = np.mod(s, self.L)
        i = int(min(np.searchsorted(self.cum, s, side="right") - 1, len(self.seg) - 1))
        d = self.Q[i + 1] - self.Q[i]
        return d / max(np.linalg.norm(d), 1e-12)

    def project(self, q):
        a, b = self.Q[:-1], self.Q[1:]
        ab = b - a
        t = np.clip(((q - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-18), 0, 1)
        d = np.linalg.norm(a + ab * t[:, None] - q, axis=1)
        i = int(np.argmin(d))
        return float(self.cum[i] + t[i] * self.seg[i]), float(d[i])

    def crossings(self, axis, value):
        """Arc positions where coordinate[axis] == value."""
        h = self.Q[:, axis] - value
        out = []
        for i in range(len(self.seg)):
            if h[i] == 0 or h[i] * h[i + 1] < 0:
                t = h[i] / (h[i] - h[i + 1]) if h[i] != h[i + 1] else 0.0
                out.append(float(self.cum[i] + t * self.seg[i]))
        return out


def resample_closed(P, step):
    R = Ring(P)
    n = max(8, int(round(R.L / step)))
    return np.array([R.at(R.L * k / n) for k in range(n)])


def offset_convex(P, d, step=0.002):
    """A convex polygon moved out by d (its points every `step`, each along its smoothed normal)."""
    Q = resample_closed(P, step)
    t = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    c = Q.mean(0)
    if ((Q - c) * n).sum() < 0:
        n = -n
    for _ in range(8):
        n = n + np.roll(n, 1, 0) + np.roll(n, -1, 0)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return pl.hull(Q + n * d)


_HZ, _SX = {}, {}


def hz(z, lift=0.0):
    """The tape line round the torso at height z: its hull as a Ring in metres (x, y), starting at the centre front and
    running to his left (+x), round the back, to his right. Symmetric. `lift` moves it out."""
    key = (round(z * 1000), round(lift * 1e4))
    if key not in _HZ:
        pts = slice_segments(SEL_TORSO, 2, key[0] / 1000)
        pts = pts[np.abs(pts[:, 0]) < 0.26]
        H = pl.hull(pts)                                    # counter-clockwise
        if lift:
            H = offset_convex(H, lift)
        H = H[::-1]                                         # clockwise: from the front towards +x
        R = Ring(H)
        s = [c for c in R.crossings(0, 0.0) if R.at(c)[1] > 0][0]
        cf = R.at(s)
        i = int(np.searchsorted(R.cum, s, side="right"))
        H2 = np.vstack([cf, H[i:], H[:i]])
        _HZ[key] = Ring(H2)
    return _HZ[key]


def sx(x, lift=0.0):
    """The tape line over the shoulder at x: the hull of the body's section by the plane at x (z above 1.30), as a
    Ring in (y, z) running from the front up over the top to the back. Symmetric left and right."""
    key = (round(abs(x) * 1000), round(lift * 1e4))
    if key not in _SX:
        xx = key[0] / 1000
        pts = slice_segments(SEL_TORSO if xx < 0.165 else SEL_SHIRT_ALL | SEL_TORSO, 0, max(xx, 0.0005))
        pts = pts[pts[:, 1] > 1.30]
        H = pl.hull(pts)                                    # counter-clockwise in (y, z): front, up, back
        if lift:
            H = offset_convex(H, lift)
        _SX[key] = Ring(H)
    return _SX[key]


def sx_start(R, front):
    """Where the section's ring crosses the level Z_C at the front (or the back)."""
    cs = R.crossings(1, Z_C)
    ys = [R.at(c)[0] for c in cs]
    if not cs:                                              # the section does not reach down to Z_C here: its lowest
        j = int(np.argmin(R.P[:, 1]))                       # point at the front or back
        return float(R.cum[j])
    return cs[int(np.argmax(ys))] if front else cs[int(np.argmin(ys))]


def arc_zc(x, front, lift=0.0):
    """Arc along the tape line at Z_C from the centre front (or back) to its point at x (0 <= x)."""
    R = hz(Z_C, lift)
    xs = R.P[:, 0]
    half = R.L / 2
    k = int(np.argmax(xs))                                  # the widest point
    xm = xs[k] - 1e-5
    x = min(x, xm)
    cs = R.crossings(0, x)
    cs = [c for c in cs if c < half + 1e-6]
    c_front = min(cs) if cs else R.cum[k]
    c_back = max(cs) if cs else R.cum[k]
    return c_front if front else half - c_back


def u_up(x, front, lift=0.0):
    """Across measure for a point above Z_C at x >= 0: the arc at Z_C as far as X_REF, then along the shoulder."""
    return arc_zc(min(x, X_REF), front, lift) * 1000 + max(0.0, x - X_REF) * 1000 * K_SH


def x_of_u_up(u, front, lift=0.0):
    lo, hi = 0.0, 0.25
    for _ in range(40):
        mid = (lo + hi) / 2
        if u_up(mid, front, lift) < u:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


BLEND = 0.05     # over this height above Z_C the across measure goes from round the body to along the shoulder
V_C = (Z_C - Z_CHEST) * 1000


def measure(Q, front):
    """A point on the body as two tape lengths (u across from the centre front or back, v up from the chest line), mm."""
    x, y, z = Q
    sgn = -1.0 if x < 0 else 1.0
    ax = abs(x)
    if z <= Z_C:
        R = hz(z)
        s, _ = R.project(np.array([ax, y]))
        u = s if front else R.L / 2 - s
        return sgn * u * 1000, (z - Z_CHEST) * 1000
    S = sx(ax)
    s0 = sx_start(S, front)
    s, _ = S.project(np.array([y, z]))
    # The hull starts wherever its leftmost vertex lies. Shoulder lengths may cross
    # that origin, but their distance from the chest line is still the short arc.
    dv = (s - s0 + S.L / 2) % S.L - S.L / 2
    dv = dv if front else -dv
    t = min(1.0, (z - Z_C) / BLEND)
    u_round = arc_zc(ax, front) * 1000
    return sgn * ((1 - t) * u_round + t * u_up(ax, front)), V_C + dv * 1000


def place(u, v, front, lift):
    """The inverse of `measure`, `lift` off the body: where a pattern point starts in 3D (x >= 0 side; u may be < 0)."""
    sgn = -1.0 if u < 0 else 1.0
    au = abs(u)
    if v <= V_C:
        z = Z_CHEST + v / 1000
        R = hz(z, lift)
        s = au / 1000 if front else R.L / 2 - au / 1000
        p = R.at(s)
        return np.array([sgn * p[0], p[1], z])
    # above Z_C: find x whose blended across measure is u at the height the section gives
    x = x_of_u_up(au, front)
    for _ in range(4):
        S = sx(x, lift)
        s0 = sx_start(S, front)
        dv = (v - V_C) / 1000
        q = S.at(s0 + dv if front else s0 - dv)
        t = min(1.0, max(0.0, (q[1] - Z_C) / BLEND))
        lo, hi = 0.0, 0.25
        for _ in range(30):
            mid = (lo + hi) / 2
            if (1 - t) * arc_zc(mid, front) * 1000 + t * u_up(mid, front) < au:
                lo = mid
            else:
                hi = mid
        x = (lo + hi) / 2
    S = sx(x, lift)
    s0 = sx_start(S, front)
    q = S.at(s0 + dv if front else s0 - dv)
    # the section's start and the tape line at Z_C differ by a few mm: carried, so the placed piece has no step
    Rz = hz(Z_C, lift)
    base_arc = arc_zc(x, front)
    base = Rz.at(base_arc if front else Rz.L / 2 - base_arc)
    q0 = S.at(s0)
    fade = max(0.0, 1.0 - (q[1] - Z_C) / 0.08)
    return np.array([sgn * (x + (base[0] - x) * fade), q[0] + (base[1] - q0[0]) * fade, q[1]])


M = {}          # the measurements, written to measurements.json
DESIGN = {}     # the design lines in 3D, for the measure step (the chalk lines of a fitting)

# ---------------------------------------------------------------------------------------------------- landmarks
# the side line: the armhole's lowest point and the side seam under it
Y_SIDE = ARM_Y_BOT


def top_z(x, y):
    for t in (T_SHIRT, T_UNDER, T_ALL):
        h = ray(t, (x, y, 1.9), (0, 0, -1))
        if h is not None:
            return float(h[2])
    raise ValueError(f"nothing under ({x:.3f}, {y:.3f})")


def collar_out(y, z_lo=0.0):
    """The collar's outer surface at y, on his left: the largest x."""
    best = 0.0
    for z in np.arange(1.60, 1.70, 0.004):
        h = ray(T_COLLAR, (0.3, y, z), (-1, 0, 0))
        if h is not None:
            best = max(best, h[0])
    return best


def half_girth(z, front):
    R = hz(z)
    half = R.L / 2
    cs = [c for c in R.crossings(1, Y_SIDE) if c < half]
    s = cs[0]
    return (s if front else half - s) * 1000


ZS = np.round(np.arange(1.10, 1.4601, 0.01), 3)
M["half_girth_mm"] = {f"{z:.2f}": [round(half_girth(z, True), 1), round(half_girth(z, False), 1)] for z in ZS}
M["girth_mm"] = {k: round(hz(z).L * 1000, 1) for k, z in (("chest_1.40", 1.40), ("waist_1.21", 1.21), ("hem_1.175", 1.175))}
M["armpit_z"] = Z_ARMPIT
M["armhole_bottom_z"] = round(Z_U, 4)

# the belt's top edge round the body (the hems lie over it)
_belt = AV[np.unique(AF[APART == _pid("belt")])]


def belt_top(y):
    m = np.abs(_belt[:, 1] - y) < 0.012
    return float(_belt[m][:, 2].max())


Z_SIDE_HEM = round(belt_top(Y_SIDE) - BELT_COVER, 4)
M["belt_top_z"] = {"back": round(belt_top(-0.10), 4), "side": round(belt_top(Y_SIDE), 4), "front": round(belt_top(0.13), 4)}
M["side_hem_z"] = Z_SIDE_HEM

X_NECK = collar_out(Y_SEAM) + NECK_GAP
SNP = np.array([X_NECK, Y_SEAM, top_z(X_NECK, Y_SEAM)])
SEND = np.array([X_SEAM_END, ARM_Y_TOP, top_z(X_SEAM_END, ARM_Y_TOP)])
_seam3 = np.array([[x, Y_SEAM + (ARM_Y_TOP - Y_SEAM) * (x - X_NECK) / (X_SEAM_END - X_NECK),
                    top_z(x, Y_SEAM + (ARM_Y_TOP - Y_SEAM) * (x - X_NECK) / (X_SEAM_END - X_NECK))]
                   for x in np.linspace(X_NECK, X_SEAM_END, 40)])
L_SH = float(np.linalg.norm(np.diff(_seam3, axis=0), axis=1).sum()) * 1000
X_JOINT = BODYJ["bones"]["Shoulder_L"][0]
_c0 = collar_out(Y_SEAM)
_full = np.array([[x, Y_SEAM, top_z(x, Y_SEAM)] for x in np.linspace(_c0, X_JOINT, 50)])
M["shoulder"] = dict(collar_base_x=round(_c0, 4), side_neck_point=[round(c, 4) for c in SNP], seam_end=[round(c, 4) for c in SEND],
                     seam_length_mm=round(L_SH, 1), shoulder_joint_x=X_JOINT,
                     collar_base_to_shoulder_point_mm=round(float(np.linalg.norm(np.diff(_full, axis=0), axis=1).sum()) * 1000, 1))
DESIGN["seam3"] = _seam3.tolist()

# the armhole: an oval seen from the side (the plane through the seam's end and the armhole's bottom, across the body),
# laid on the body along x. Its top is the shoulder seam's end, its bottom the top of the side seam.
_top, _bot = np.array([ARM_Y_TOP, SEND[2]]), np.array([ARM_Y_BOT, Z_U])
ARM_C = (_top + _bot) / 2
ARM_A = float(np.linalg.norm(_top - _bot)) / 2
ARM_AX = (_top - _bot) / (2 * ARM_A)
ARM_PERP = np.array([ARM_AX[1], -ARM_AX[0]])            # towards the front
DESIGN["armhole"] = dict(centre_yz=ARM_C.tolist(), axis_yz=ARM_AX.tolist(), a=ARM_A, b=ARM_B)
M["armhole_oval"] = dict(height_mm=round(2 * ARM_A * 1000, 1), width_mm=round(2 * ARM_B * 1000, 1), centre_y=round(ARM_C[0], 4),
                         centre_z=round(ARM_C[1], 4), lean_deg=round(math.degrees(math.atan2(-ARM_AX[0], ARM_AX[1])), 1))


# the front neckline: straight from the side-neck point to the V point seen from the front, and on to the stand's edge
Z_VC = Z_V - STAND / 1000 * (SNP[2] - Z_V) / SNP[0]
DESIGN["neck_front"] = dict(snp=SNP.tolist(), z_v=Z_V, z_corner=Z_VC, stand=STAND)
M["v_corner_z"] = round(Z_VC, 4)


def neck_front_point(t):
    """t 0 at the side-neck point, 1 at the stand's edge."""
    z = SNP[2] + (Z_VC - SNP[2]) * t
    x = SNP[0] * (z - Z_V) / (SNP[2] - Z_V)
    h = ray(T_UNDER, (x, 0.4, z), (0, -1, 0))
    return np.array([x, h[1], z])


# the back neckline: round the collar's base, NECK_GAP outside it
_cv = AV[np.unique(AF[APART == _pid("collar")])]
_cv = _cv[_cv[:, 0] >= -0.002]
NECK_CY = -0.02


def neck_back_points(n=24):
    a0 = math.atan2(SNP[0], SNP[1] - NECK_CY)
    out = []
    for a in np.linspace(a0, math.pi, n):
        d = np.array([math.sin(a), math.cos(a)])
        az = np.arctan2(_cv[:, 0], _cv[:, 1] - NECK_CY)
        m = np.abs(az - a) < 0.14
        low = _cv[m][_cv[m][:, 2] < _cv[m][:, 2].min() + 0.012]
        r = float(((low[:, :2] - [0, NECK_CY]) @ d).max()) + NECK_GAP
        p = np.array([0, NECK_CY]) + d * r
        out.append([max(p[0], 0.0), p[1], top_z(max(p[0], 0.0005), p[1])])
    out = np.array(out)
    out[0] = SNP
    for _ in range(3):                                   # the collar's base is faceted: smoothed, ends held
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
        out[:, 2] = [top_z(max(p[0], 0.0005), p[1]) for p in out]
        out[0] = SNP
    return out


NECK_B3 = neck_back_points()
DESIGN["neck_back"] = NECK_B3.tolist()
M["back_neck_z"] = round(float(NECK_B3[-1][2]), 4)

# ---------------------------------------------------------------------------------------------------- the draft


def smooth_step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def dart_w(z, apex, wmax, whem, z_hem):
    """A dart's intake at height z: nothing at its apex, most at the waist, a little less at the hem."""
    if z >= apex:
        return 0.0
    if z >= Z_WAIST - 0.03:
        return wmax * smooth_step(apex, Z_WAIST - 0.03, z) if apex > Z_WAIST - 0.03 else wmax
    return whem + (wmax - whem) * smooth_step(z_hem, Z_WAIST - 0.03, z)


def cb_in(z):
    """The centre-back seam's shaping: straight above the blades, in at the waist."""
    if z >= 1.44:
        return 0.0
    if z >= Z_WAIST:
        return CB_IN * smooth_step(1.44, Z_WAIST, z)
    return CB_HEM + (CB_IN - CB_HEM) * smooth_step(Z_BACK_HEM, Z_WAIST, z)


def girth_f(z):
    """The front's half girth the cloth is cut to: the body's tape line to Z_WAIST... the front lies on the shirt to
    1.20 and runs from there to the belt."""
    zlo = 1.20
    if z >= zlo:
        return half_girth(z, True)
    t = (zlo - z) / (zlo - Z_SIDE_HEM)
    return half_girth(zlo, True) + (half_girth(Z_SIDE_HEM, True) - half_girth(zlo, True)) * min(max(t, 0), 1.6)


def girth_b(z):
    """The back's: the body's tape line down to Z_WAIST, from there straight to its girth on the belt at the hem."""
    if z >= Z_WAIST:
        return half_girth(z, False)
    g0, g1 = half_girth(Z_WAIST, False), max(half_girth(Z_SIDE_HEM, False), half_girth(Z_BACK_HEM, False))
    return g0 + (g1 - g0) * (Z_WAIST - z) / (Z_WAIST - Z_SIDE_HEM)


def vz(z):
    return (z - Z_CHEST) * 1000


def bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n + 1)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def unit(v):
    return v / max(np.linalg.norm(v), 1e-12)


def polylen(P):
    return float(np.linalg.norm(np.diff(np.asarray(P), axis=0), axis=1).sum())


def smooth_open(P, rounds=30):
    P = np.array(P, float)
    for _ in range(rounds):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P


def stations(points3, front):
    return np.array([measure(p, front) for p in points3])


def dart_legs(hem, apex, width, hem_width):
    """True the dart about its axis, so its two legs sew one-to-one."""
    direction = unit(apex - hem)
    normal = np.array([direction[1], -direction[0]])
    axis = np.linspace(hem, apex, 45)
    z0, z1 = Z_CHEST + np.array([hem[1], apex[1]]) / 1000
    intake = np.array([dart_w(z, z1, width, hem_width, z0) for z in np.linspace(z0, z1, len(axis))])
    offset = intake[:, None] * normal / 2
    return axis - offset, axis + offset


def armhole_edge(side, snp, send, front):
    """Draft the scoop tangent to the side-seam normal and square to the shoulder.

    A side-view ellipse bounds the sleeve clearance. On a flat cut use a cubic,
    sized by the measured balance and ellipse, so the sleeve's relief stays smooth
    when the lateral cuts across the shirt pass onto the shoulder.
    """
    under = side[-1]
    height = send[1] - under[1]
    side_tangent = unit(under - side[-2])
    shoulder_tangent = unit(send - snp)
    into_scoop = np.array([-side_tangent[1], side_tangent[0]])
    into_shoulder = np.array([-shoulder_tangent[1], shoulder_tangent[0]])
    lower_handle = ARM_B * (1.45 if front else 1.30) * 1000
    upper_handle = height * (0.43 if front else 0.39)
    return bez(under, under + into_scoop * lower_handle, send - into_shoulder * upper_handle, send, 64)


def draft_front():
    """His left front, flat: u from the centre front towards the side, v up from the chest line. Counter-clockwise from
    the stand's top corner."""
    E = {}
    v_corner, v_lap = vz(Z_VC), vz(Z_LAP_LO)
    c_v = np.array([-STAND, v_corner])
    c_lap = np.array([-STAND, v_lap])
    c_tip = np.array([U_TIP, vz(Z_TIP)])
    # the side seam, from the side hem up to the armhole's bottom
    zs = np.linspace(Z_SIDE_HEM, Z_U, 48)
    z_hem_at_dart = Z_TIP + (Z_SIDE_HEM - Z_TIP) * (DART_F_U - U_TIP) / (girth_f(Z_SIDE_HEM) + DART_F_HEM - U_TIP)
    side = np.array([[girth_f(z) + EASE + dart_w(z, DART_F_APEX, DART_F_W, DART_F_HEM, z_hem_at_dart), vz(z)] for z in zs])
    side = smooth_open(side, 12)
    c_sh, c_u = side[0], side[-1]
    # the hem: straight from the tip to the side hem; the dart's mouth on it
    def hem_at(u):
        t = (u - c_tip[0]) / (c_sh[0] - c_tip[0])
        return c_tip + (c_sh - c_tip) * t
    apex = np.array([DART_F_U, vz(DART_F_APEX)])
    leg1, leg2 = dart_legs(hem_at(DART_F_U), apex, DART_F_W, DART_F_HEM)
    d1, d2 = leg1[0], leg2[0]
    # the shoulder seam: its neck end by the two tape lengths, its length the body's, its slope the seam end's measure
    snp = np.array(measure(SNP, True))
    dirn = unit(np.array(measure(SEND, True)) - snp)
    send = snp + dirn * L_SH
    # the armhole: through the oval's stations on the body, square to the shoulder seam and to the side seam
    arm = armhole_edge(side, snp, send, True)
    # the neckline: through its stations on the body
    t_v = (SNP[2] - Z_V) / (SNP[2] - Z_VC)
    n_v = np.array([0.0, vz(Z_V)])
    upper_neck = stations([neck_front_point(t) for t in np.linspace(0, t_v, 26)], True)
    upper_neck[0], upper_neck[-1] = snp, n_v
    neck = np.vstack([smooth_open(upper_neck, 6), c_v])
    E["lap"] = np.array([c_v, c_lap])
    E["cutaway"] = np.array([c_lap, c_tip])
    E["hem_a"] = np.array([c_tip, d1])
    E["dart_a"] = leg1
    E["dart_b"] = leg2[::-1]
    E["hem_b"] = np.array([d2, c_sh])
    E["side"] = side
    E["armhole"] = arm
    E["shoulder"] = np.array([send, snp])
    E["neck"] = neck
    order = ["lap", "cutaway", "hem_a", "dart_a", "dart_b", "hem_b", "side", "armhole", "shoulder", "neck"]
    corners = ["v", "lap", "tip", "dart_a", "dart_tip", "dart_b", "side_hem", "under", "send", "snp"]
    M["front"] = dict(snp_uv=[round(c, 1) for c in snp], send_uv=[round(c, 1) for c in send],
                      shoulder_slope_deg=round(math.degrees(math.atan2(-dirn[1], dirn[0])), 1),
                      side_top_u=round(float(c_u[0]), 1), side_waist_u=round(float(np.interp(vz(1.22), side[:, 1], side[:, 0])), 1),
                      side_hem_u=round(float(c_sh[0]), 1), dart_waist_mm=DART_F_W, dart_hem_mm=DART_F_HEM)
    return dict(edges=E, order=order, corners=corners)


def draft_back():
    """His left back, flat: u from the centre back towards the side, v up from the chest line. Counter-clockwise from
    the centre back at the hem."""
    E = {}
    zs = np.linspace(Z_SIDE_HEM, Z_U, 48)
    side = np.array([[girth_b(z) + EASE + cb_in(z) + dart_w(z, DART_B_APEX, DART_B_W, DART_B_HEM, Z_BACK_HEM), vz(z)] for z in zs])
    side = smooth_open(side, 12)
    c_sh, c_u = side[0], side[-1]
    c_cb0 = np.array([cb_in(Z_BACK_HEM), vz(Z_BACK_HEM)])
    # the hem: level from the centre back to past the dart, then down to the side hem in a smooth line
    u_lvl = DART_B_U + cb_in(Z_BACK_HEM) + 30.0
    hem_curve = bez(np.array([u_lvl, c_cb0[1]]), np.array([u_lvl + (c_sh[0] - u_lvl) * 0.5, c_cb0[1]]),
                    c_sh + np.array([-(c_sh[0] - u_lvl) * 0.35, 0.0]), c_sh, 24)
    ud = DART_B_U + cb_in(Z_BACK_HEM)
    apex = np.array([DART_B_U + cb_in(DART_B_APEX), vz(DART_B_APEX)])
    leg1, leg2 = dart_legs(np.array([ud, c_cb0[1]]), apex, DART_B_W, DART_B_HEM)
    d1, d2 = leg1[0], leg2[0]
    snp = np.array(measure(SNP, False))
    dirn = unit(np.array(measure(SEND, False)) - snp)
    send = snp + dirn * L_SH
    arm = armhole_edge(side, snp, send, False)
    N = stations(NECK_B3, False)
    N[0] = snp
    N[-1][0] = 0.0
    neck = smooth_open(N, 4)
    nape = neck[-1]
    zc = np.linspace(Z_BACK_HEM, 1.44, 30)
    cb = np.array([[cb_in(z), vz(z)] for z in zc])
    cb = np.vstack([cb, [nape]])[::-1]                   # from the nape down
    cb[-1] = c_cb0
    E["hem_a"] = np.array([c_cb0, d1])
    E["dart_a"] = leg1
    E["dart_b"] = leg2[::-1]
    E["hem_b"] = np.vstack([d2, hem_curve])
    E["hem_b"][-1] = c_sh
    E["side"] = side
    E["armhole"] = arm
    E["shoulder"] = np.array([send, snp])
    E["neck"] = neck
    E["cb"] = cb
    order = ["hem_a", "dart_a", "dart_b", "hem_b", "side", "armhole", "shoulder", "neck", "cb"]
    corners = ["cb_hem", "dart_a", "dart_tip", "dart_b", "side_hem", "under", "send", "snp", "nape"]
    M["back"] = dict(snp_uv=[round(c, 1) for c in snp], send_uv=[round(c, 1) for c in send],
                     shoulder_slope_deg=round(math.degrees(math.atan2(-dirn[1], dirn[0])), 1), nape_v=round(float(nape[1]), 1),
                     side_top_u=round(float(c_u[0]), 1), side_waist_u=round(float(np.interp(vz(Z_WAIST), side[:, 1], side[:, 0])), 1),
                     side_hem_u=round(float(c_sh[0]), 1), dart_waist_mm=DART_B_W, dart_hem_mm=DART_B_HEM,
                     cb_in_waist_mm=CB_IN, cb_in_hem_mm=CB_HEM)
    return dict(edges=E, order=order, corners=corners)


def recut_front(front):
    """Mirror these chalk marks from the first sewn fitting onto both flat fronts.

    Arc stations start at the named corner and follow the original cut. The
    seam endpoints and the slopes into them are retained. Corrections in u
    are positive towards the side seam, and corrections in v are up the grain.
    """
    edges = front["edges"]
    arm = edges["armhole"]
    from_under = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(arm, axis=0), axis=1))]
    from_shoulder = from_under[-1] - from_under

    def bump(distance, start, peak, end):
        return smooth_step(start, peak, distance) * smooth_step(end, peak, distance)

    # side-profile pinch and bulge at roughly 50 and 145 mm; extra cloth
    # approaching the shoulder restores the 20–30 mm front strap sections.
    lower = -3.5 * bump(from_under, 0.0, 50.0, 105.0)
    middle = 7.0 * bump(from_under, 95.0, 147.0, 220.0)
    upper = 5.0 * bump(from_shoulder, 0.0, 33.0, 95.0)
    arm[:, 0] += lower + middle + upper

    # Raise the V near centre front only, preserving the button stations and
    # the upper neckline balance. Keep the stand straight by lifting its top.
    neck = edges["neck"]
    neck[:, 1] += 5.0 * (1.0 - smooth_step(14.0, 58.0, neck[:, 0]))
    edges["lap"][0] = neck[-1]

    # Lower the two tips and blend into the original hem before the dart.
    tip, dart_mouth = edges["hem_a"]
    t = np.linspace(0.0, 1.0, 21)
    hem = tip + (dart_mouth - tip) * t[:, None]
    hem[:, 1] -= 5.5 * (1.0 - smooth_step(0.0, 1.0, t))
    edges["hem_a"] = hem
    edges["cutaway"][-1] = hem[0]


def recut_back(back):
    """Soften the upper rear of the armhole without moving the shoulder seam.

    In the second fitting the rear edge rose just behind the shoulder. Its
    local UV correspondence showed that more width towards the sleeve and
    less height on the grain both lower the edge where it is worn.
    """
    arm = back["edges"]["armhole"]
    spans = np.linalg.norm(np.diff(arm, axis=0), axis=1)
    from_shoulder = np.r_[np.cumsum(spans[::-1])[::-1], 0.0]
    tangent = unit(arm[-1] - arm[-2])
    outward = np.array([tangent[1], -tangent[0]])
    # Keep the original tangent and curvature at both ends of the correction.
    # The broad taper keeps the trace smooth just behind the shoulder corner.
    width = 68.0
    peak = 30.0 / width
    power = 3.0 * (1.0 - peak) / peak
    t = np.clip(from_shoulder / width, 0.0, 1.0)
    bump = (t / peak) ** 3 * ((1.0 - t) / (1.0 - peak)) ** power
    arm += 6.0 * bump[:, None] * outward


FREE = {"front": ["cutaway", "hem_a", "hem_b", "armhole", "neck"], "back": ["hem_a", "hem_b", "armhole", "neck"]}

# ---------------------------------------------------------------------------------------------------- fitting marks


def seg_hit(p, r, q, s):
    """Lines p + t r and q + w s: (t, w), or None when parallel."""
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-12:
        return None
    d = q - p
    return (d[0] * s[1] - d[1] * s[0]) / den, (d[0] * r[1] - d[1] * r[0]) / den


def meet(A, B, near, ext=60.0):
    """Where polyline A (ending at a corner) and polyline B (starting at it) meet: each may be trimmed, or run on
    straight by up to `ext` mm. Returns (A trimmed, B trimmed)."""
    A2 = np.vstack([A, [A[-1] + unit(A[-1] - A[-2]) * ext]])
    B2 = np.vstack([[B[0] - unit(B[1] - B[0]) * ext], B])
    best = None
    for i in range(len(A2) - 1):
        for j in range(len(B2) - 1):
            h = seg_hit(A2[i], A2[i + 1] - A2[i], B2[j], B2[j + 1] - B2[j])
            if h and -1e-9 <= h[0] <= 1 + 1e-9 and -1e-9 <= h[1] <= 1 + 1e-9:
                x = A2[i] + (A2[i + 1] - A2[i]) * h[0]
                d = np.linalg.norm(x - near)
                if best is None or d < best[0]:
                    best = (d, i, j, x)
    if best is None:
        x = (A[-1] + B[0]) / 2
        return np.vstack([A[:-1], [x]]), np.vstack([[x], B[1:]])
    _, i, j, x = best
    An = np.vstack([A2[:i + 1], [x]]) if i < len(A2) - 2 or True else A
    Bn = np.vstack([[x], B2[j + 1:]])
    if i == len(A2) - 2:                                 # A ran on past its end
        An = np.vstack([A, [x]]) if np.linalg.norm(x - A[-1]) > 1e-6 else A.copy()
        An[-1] = x
    if j == 0:                                           # B ran back before its start
        Bn = np.vstack([[x], B]) if np.linalg.norm(x - B[0]) > 1e-6 else B.copy()
        Bn[0] = x
    return An, Bn


def tidy(P, min_gap=0.5):
    out = [P[0]]
    for p in P[1:]:
        if np.linalg.norm(p - out[-1]) > min_gap:
            out.append(p)
    if len(out) < 2:
        out.append(P[-1])
    out[-1] = P[-1]
    return np.array(out)


def apply_fit(piece, key, fit):
    """Redraw the free edges through a fitting's chalk marks, then make each corner where its two edges meet."""
    E, order = piece["edges"], piece["order"]
    for name in FREE[key]:
        k = f"{key}.{name}"
        if k in fit:
            E[name] = np.array(fit[k], float)
    n = len(order)
    for i in range(n):
        a, b = order[i], order[(i + 1) % n]
        if a.startswith("dart") and b.startswith("dart"):
            continue                                    # the dart's tip stays
        if (f"{key}.{a}" in fit) or (f"{key}.{b}" in fit):
            E[a], E[b] = meet(tidy(E[a]), tidy(E[b]), E[a][-1])
    return piece


# ---------------------------------------------------------------------------------------------------- outlines, meshes


def resample(P, step):
    P = np.asarray(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n = max(1, int(round(cum[-1] / step)))
    t = np.linspace(0, cum[-1], n + 1)
    return np.stack([np.interp(t, cum, P[:, 0]), np.interp(t, cum, P[:, 1])], 1)


def outline_of(piece, step=STEP):
    """(points [u, v, type], corner names, the index of each corner): type 0 at corners, 2 between, every `step` mm."""
    pts, idx = [], []
    for name in piece["order"]:
        R = resample(piece["edges"][name], step)
        idx.append(len(pts))
        pts.append([R[0][0], R[0][1], 0])
        for q in R[1:-1]:
            pts.append([q[0], q[1], 2])
    return pts, list(piece["corners"]), idx


def turn_at(pts, i):
    n = len(pts)
    a, b, c = np.array(pts[i - 1][:2]), np.array(pts[i][:2]), np.array(pts[(i + 1) % n][:2])
    t1, t2 = b - a, c - b
    return math.degrees(abs(math.atan2(t1[0] * t2[1] - t1[1] * t2[0], t1 @ t2)))


def mesh_piece(pts, idx, grid=GRID, notch_under=50.0):
    """The flat piece as triangles (constrained Delaunay: the outline's points and a grid inside). Corners where the
    outline turns less than `notch_under` degrees are pushed NOTCH mm into the piece, so MD's tracer starts a new line
    there (marvelous-designer.md §8, §9). Returns (UV mm, triangles, outline loop indices, notched corner indices)."""
    B = np.array([p[:2] for p in pts], float)
    nb = len(B)
    notched = []
    for i in idx:
        if turn_at(pts, i) < notch_under:
            a, c = B[i - 1], B[(i + 1) % nb]
            t = unit(c - a)
            nrm = np.array([-t[1], t[0]])                 # counter-clockwise outline: the inside is to the left
            B[i] = B[i] + nrm * NOTCH
            notched.append(i)
    lo, hi = B.min(0), B.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0] + grid / 2, hi[0], grid), np.arange(lo[1] + grid / 2, hi[1], grid))
    C = np.stack([gx.ravel(), gy.ravel()], 1)
    inside = np.zeros(len(C), bool)
    for i in range(nb):
        a, b = B[i], B[(i + 1) % nb]
        cr = ((a[1] > C[:, 1]) != (b[1] > C[:, 1])) & (C[:, 0] < (b[0] - a[0]) * (C[:, 1] - a[1]) / (b[1] - a[1] + 1e-30) + a[0])
        inside ^= cr
    C = C[inside]
    if len(C):
        dmin = np.full(len(C), 1e9)
        for i in range(0, nb, 1):
            dmin = np.minimum(dmin, np.linalg.norm(C - B[i], axis=1))
        C = C[dmin > grid * 0.55]
    allp = [Vector((float(x), float(y))) for x, y in np.vstack([B, C])]
    vo, eo, fo, ov, oe, of = G.delaunay_2d_cdt(allp, [(i, (i + 1) % nb) for i in range(nb)], [list(range(nb))], 1, 1e-6)
    assert len(vo) == len(allp), f"the triangulator merged or added points: {len(vo)} vs {len(allp)}"
    o2n = {}
    for ni, olist in enumerate(ov):
        for oi in olist:
            o2n[oi] = ni
    UV = np.array([[v[0], v[1]] for v in vo])
    T = []
    for f in fo:
        f = list(f)
        for k in range(1, len(f) - 1):
            tri = [f[0], f[k], f[k + 1]]
            a, b, c = UV[tri]
            if (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]) < 0:
                tri = tri[::-1]
            T.append(tri)
    return UV, np.array(T), [o2n[i] for i in range(nb)], notched


def body_uv(piece, front, u, v):
    """Close the dart and the shaped back seam for placement, preserving both in the flat cut."""
    a, b = piece["edges"]["dart_a"], piece["edges"]["dart_b"][::-1]
    inner = np.interp(v, a[:, 1], a[:, 0])
    outer = np.interp(v, b[:, 1], b[:, 0])
    # Leave a 1 mm gap between the dart legs to give the solver separate edges.
    intake = max(outer - inner - 1, 0)
    t = np.clip((u - inner) / max(outer - inner, 1e-6), 0, 1)
    c = 0 if front else cb_in(Z_CHEST + v / 1000)
    return u - intake * t - c, v


def write_obj(path, V, T, UV, name):
    """V in metres (x, y front, z up) -> MD's frame (x, z, y); the swap mirrors, so faces are reversed. UVs in metres."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    lines += [f"vt {u / 1000:.6f} {v / 1000:.6f}" for u, v in UV]
    lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in T]
    path.write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------------------------------------------- the sheet


def sheet(pieces, seams, path, notes):
    """The pattern sheet's contents, for tools/harlequin_m_md_waistcoat.py to draw (Blender's Python has no OpenCV)."""
    (OUT / "sheet.json").write_text(json.dumps(dict(
        path=str(path), notes=notes, seams=[[nm, list(a), list(b)] for nm, a, b in seams],
        pieces={n: dict(order=pc["order"], corners=pc["corners"], edges={e: np.asarray(pc["edges"][e]).tolist() for e in pc["order"]})
                for n, pc in pieces.items()})))


# ---------------------------------------------------------------------------------------------------- main


def mirror_piece(p):
    """His right piece from his left: u flipped; the outline still counter-clockwise from the same first corner."""
    order = [p["order"][0 - 1 - i] for i in range(len(p["order"]))]          # edges reversed
    E = {n: (p["edges"][n] * [-1, 1])[::-1] for n in p["order"]}
    corners = [p["corners"][0]] + p["corners"][1:][::-1]
    return dict(edges=E, order=order, corners=corners)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)
    fit = json.loads(Path(OPT["fit"]).read_text()) if OPT.get("fit") else {}
    front, back = draft_front(), draft_back()
    drafted = {k: {e: p.copy() for e, p in pc["edges"].items()} for k, pc in (("front", front), ("back", back))}
    if fit:
        front, back = apply_fit(front, "front", fit), apply_fit(back, "back", fit)
    if RECUT:
        recut_front(front)
    if RECUT == "3":
        recut_back(back)
    pieces = {"front_l": front, "front_r": mirror_piece(front), "back_l": back, "back_r": mirror_piece(back)}
    # seams: (name, (piece, edge), (piece, edge)); corners for mdsew: A's first corner sews to B's first
    seam_edges, seam_spec = [], []
    for s in "lr":
        seam_edges += [(f"shoulder {s}", (f"front_{s}", "shoulder"), (f"back_{s}", "shoulder")),
                       (f"side {s}", (f"front_{s}", "side"), (f"back_{s}", "side")),
                       (f"front dart {s}", (f"front_{s}", "dart_a"), (f"front_{s}", "dart_b")),
                       (f"back dart {s}", (f"back_{s}", "dart_a"), (f"back_{s}", "dart_b"))]
        seam_spec += [(f"front_{s}", "send", "snp", f"back_{s}", "send", "snp"),
                      (f"front_{s}", "side_hem", "under", f"back_{s}", "side_hem", "under"),
                      (f"front_{s}", "dart_a", "dart_tip", f"front_{s}", "dart_b", "dart_tip"),
                      (f"back_{s}", "dart_a", "dart_tip", f"back_{s}", "dart_b", "dart_tip")]
    seam_edges.append(("centre back", ("back_l", "cb"), ("back_r", "cb")))
    seam_spec.append(("back_l", "nape", "cb_hem", "back_r", "nape", "cb_hem"))
    # A sewn facing is not a closure. The five buttons temporarily constrain
    # the lap in MD using coincident locations on the two fronts' centre lines.
    lap = front["edges"]["lap"]
    x_lap = float(lap[0][0]) + BOARD["front_r"]
    buttons = [dict(z=float(z), left=[BOARD["front_l"], float(vz(z))], right=[BOARD["front_r"], float(vz(z))])
               for z in np.linspace(*(np.asarray(STATIONS["waistcoat_buttons"]) / 100), 5)]
    lap_spec = dict(piece="front_r", line=[[x_lap, float(p[1])] for p in lap], left="front_l",
                    left_corners=["v", "lap"], buttons=buttons)
    M["design"] = dict(stand_mm=STAND, z_lap_lo=Z_LAP_LO, z_tip=Z_TIP, u_tip=U_TIP, z_back_hem=Z_BACK_HEM, z_side_hem=Z_SIDE_HEM,
                       z_v=Z_V, ease_mm=EASE, z_waist=Z_WAIST, fit=OPT.get("fit", ""))
    if RECUT:
        M["design"]["recut"] = dict(front_armhole_u_mm=[-3.5, 7.0, 5.0], centre_v_rise_mm=5.0, tip_drop_mm=5.5)
    if RECUT == "3":
        M["design"]["recut"]["upper_back_armhole"] = dict(outward_mm=6.0, peak_from_shoulder_mm=30.0, span_mm=[0.0, 68.0])
    outlines = {n: outline_of(pc) for n, pc in pieces.items()}
    pp = []
    for name, pc in pieces.items():
        pts, corners, idx = outlines[name]
        edges = {e: (idx[i], idx[(i + 1) % len(idx)]) for i, e in enumerate(pc["order"])}
        pp.append(pl.Piece(name, [p[:2] for p in pts], edges))
    seams_pl = []
    for (label, a, b), (_, a0, _, _, b0, _) in zip(seam_edges, seam_spec, strict=True):
        a_first = pieces[a[0]]["corners"][pieces[a[0]]["order"].index(a[1])]
        b_first = pieces[b[0]]["corners"][pieces[b[0]]["order"].index(b[1])]
        seams_pl.append(pl.Seam(a, b, (a_first == a0) != (b_first == b0), label))
    pat = pl.Pattern("Harlequin BT2 waistcoat", pp, seams_pl, notes=M["design"])
    problems, rows = pat.check()
    for r in rows:
        print(f"OUT seam {r['seam']}: {r['a']} / {r['b']} mm (diff {r['diff']})")
    if problems:
        raise ValueError("; ".join(problems))
    outl, placed, areas = {}, {}, {}
    for name, pc in pieces.items():
        key, side = name.split("_")
        pts, corners, idx = outlines[name]
        sgn = 1.0 if side == "l" else -1.0
        UV, T, loop, notched = mesh_piece(pts, idx)
        lift = LIFT_OVER if name == "front_l" else LIFT
        P3 = np.zeros((len(UV), 3))
        for i, (u, v) in enumerate(UV):
            ub, vb = body_uv(front if key == "front" else back, key == "front", sgn * u, v)
            p = place(ub, vb, key == "front", lift)
            P3[i] = [sgn * p[0], p[1], p[2]]
        if key == "front":
            T = T[:, ::-1]                               # u increases towards his left on all four board pieces
        off = BOARD[name]
        UVb = UV + [off, 0.0]
        write_obj(OUT / f"{name}.obj", P3, T, UVb, name)
        outl[name] = dict(points=[[round(p[0] + off, 3), round(p[1], 3), p[2]] for p in pts], corners=corners, notched=[corners[idx.index(i)] for i in notched])
        placed[name + "_uv"], placed[name + "_p"], placed[name + "_t"] = UVb, P3, T
        poly = np.array([p[:2] for p in pts])
        areas[name] = round(abs(pl.signed_area(poly)), 1)
        clear = [T_ALL.find_nearest(Vector(p))[3] for p in P3]
        print(f"OUT {name}: {len(UV)} points, {len(T)} triangles placed; {len(pts)} outline points, corners {corners}, "
              f"notched {outl[name]['notched']}; area {areas[name] / 100:.1f} cm2; placed {1000 * min(clear):.1f}-{1000 * max(clear):.1f} mm off the body")
    (OUT / "outlines.json").write_text(json.dumps(outl))
    (OUT / "seams.json").write_text(json.dumps(dict(seams=seam_spec, lengths_mm=rows, lap=lap_spec, areas_mm2=areas, board=BOARD)))
    np.savez(OUT / "placed.npz", **placed)
    M["seams_mm"] = rows
    M["areas_cm2"] = {k: round(v / 100, 1) for k, v in areas.items()}
    (OUT / "measurements.json").write_text(json.dumps(M, indent=1))
    DESIGN.update(z_u=Z_U, y_side=Y_SIDE, z_tip=Z_TIP, u_tip=U_TIP, z_side_hem=Z_SIDE_HEM, z_back_hem=Z_BACK_HEM, z_lap_lo=Z_LAP_LO,
                  stand=STAND, z_v=Z_V, z_chest=Z_CHEST, board=BOARD, send=SEND.tolist(), snp=SNP.tolist(), l_sh=L_SH,
                  dart_f_u=DART_F_U, dart_b_u=DART_B_U, skin=SKIN,
                  hem_front=dict(u0=U_TIP, z0=Z_TIP, u1=float(front["edges"]["side"][0][0]), z1=Z_SIDE_HEM),
                  hem_back=dict(u_level=float(DART_B_U + cb_in(Z_BACK_HEM) + 30.0), u1=float(back["edges"]["side"][0][0])),
                  drafted={k: {e: np.asarray(v).tolist() for e, v in d.items()} for k, d in drafted.items()},
                  pieces={n: {e: np.asarray(pc["edges"][e]).tolist() for e in pc["order"]} for n, pc in pieces.items()},
                  order={n: pc["order"] for n, pc in pieces.items()})
    if RECUT:
        DESIGN["recut"] = M["design"]["recut"]
    (OUT / "design.json").write_text(json.dumps(DESIGN))
    # patternlib's pattern (JSON) and the sheet
    pl.to_json(pat, OUT / "pattern.json")
    hg = M["half_girth_mm"]
    notes = [f"Harlequin Body Type 2 waistcoat: flat pattern drafted from HUM_M's measurements (mm). Left pieces drafted, right pieces their mirror.",
             f"Half girths front/back (tape line, centre to the side line): chest 1.40 {hg['1.40']}, 1.30 {hg['1.30']}, waist 1.22 {hg['1.22']}, 1.18 {hg['1.18']}; "
             f"whole girth chest {M['girth_mm']['chest_1.40']}, waist {M['girth_mm']['waist_1.21']}. Ease {EASE} mm a half.",
             f"Shoulder seam {L_SH:.0f} (collar base to the shoulder joint's x {M['shoulder']['collar_base_to_shoulder_point_mm']}); "
             f"armhole oval {M['armhole_oval']['height_mm']} x {M['armhole_oval']['width_mm']}, bottom {ARMPIT_DROP * 1000:.0f} under the armpit (z {Z_U:.4f}).",
             f"Front dart {DART_F_W} at the waist, {DART_F_HEM} at the hem; back dart {DART_B_W} / {DART_B_HEM}; centre-back seam in {CB_IN} / {CB_HEM}.",
             f"V point {Z_V * 100:.1f} cm; button stand {STAND:.0f} each front (his left over his right); points {Z_TIP * 100:.1f}; back hem {Z_BACK_HEM * 100:.1f}; side hem {Z_SIDE_HEM * 100:.1f}.",
             "Right and left shoulder, side and dart seams are paired; the two backs meet at the centre.",
             f"Centre-front overlap {2 * STAND:.0f} mm. Five buttons at 119.2-139.8 cm. Grain: straight up. Fitting marks: {OPT.get('fit', 'none')}."]
    if RECUT:
        notes.append("Second cut from fitting: front armhole -3.5/+7/+5 mm, V raised 5 mm near centre, tips lowered 5.5 mm.")
    if RECUT == "3":
        notes.append("Third cut from fitting: upper back armhole 6 mm toward sleeve, tapering over 68 mm from shoulder.")
    sheet(pieces, [(nm, a, b) for nm, a, b in seam_edges], REVIEW / "pattern-sheet.png", notes)
    print("OUT measurements", json.dumps({k: M[k] for k in ("girth_mm", "shoulder", "armhole_oval", "front", "back", "belt_top_z", "side_hem_z", "v_corner_z", "back_neck_z", "seams_mm")}))


main()
