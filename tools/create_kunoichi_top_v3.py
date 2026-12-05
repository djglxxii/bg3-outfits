"""Kunoichi Outfit, the top, third build (2026-12-04): two crossing red panels with real thickness, a white binding
band that runs up the neckline and round the neck, a hem band, a back band, the nape bow and the red cords (HUM_F).

Why a third build: the 1.0.0.1 shell (a taut hull) stood 14 mm off the upper chest and read as "painted"; the 1.0.0.2
Marvelous Designer drape bunched at the bust, read as "thin plastic, not satin or cloth", and its red ran into the white
band at the nape. The user, 2026-12-04, pointed at Skirbie's Queen's Garments dresses for the bust and neck, and:
"a common problem with your work is that you don't give things thickness". What those dresses do (measured,
docs/developer-handbook.md, 2026-12-04, "Thickness, and how five well-made dresses build the bust and neck"), and so
what this does:
- The cloth lies close on the upper slope of the bust (they: 3-7 mm), passes over the apex and drops straight from it
  to the band under the bust; it never tucks under the breast. Here: one surface S round the torso, the body's
  section's convex hull at each height (it bridges the cleavage) plus EASE; down each front column taut (the upper
  hull) only from the hem band's top edge up to the apex, and above the apex the body's own shape.
- Every piece has thickness. Each panel is a sheet on S given T_PANEL with a rounded lip on every edge
  (meshlib.thick_sheet); the bands are closed rounded sections BAND_T thick that lie on what is under them (the panel
  edges they bind), their inner face ramping over a panel's edge and their outer face straight across.
- No wide panel round the back of the neck: each panel narrows into a strap beside the white band, and the strap ends
  under the band where the band turns into the ring round the neck. Behind the neck there is only the white band, and
  the bow is tied below it at the nape.
The wrap: her left panel's band runs on over the V to the hem at her right; her right panel ends under that band, as
does her right band. The two panels' edges meet under the band, PANEL_SEAM either side of its middle (no stacking).

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_top_v3.py -- [--save] [render=<folder>]

Numbers: [pack] traced from the painted views (pack cm above the sole, W() turns them into world metres; the outline is
the 1.0.0.1 shell's, which the user approved), [ref] measured on the Queen's Garments dresses, [mine] my choice.
Blender axes: +x her left, +y front, z up, metres; the angle a about the section's centre (0, cy(z)) has
x = r cos a, y = cy + r sin a (front 90, her left 0, the back -90).
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import kunoichi_lib as kl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a.split("=", 1) for a in ARGS if "=" in a)
COLL, MAT = "KN_Clothes", "KN_Clothes"


def W(z_cm):
    """Pack height (cm above the sole) to world z (m)."""
    return z_cm / 100 - kl.SOLE


# --- numbers ------------------------------------------------------------------------------------------------------------
EASE, EASE_BACK = .004, .002                  # S off the body: in front, and on the bare back [ref 3-7 mm on the upper slope; mine]
T_PANEL, LIP = .0015, 4                       # the panels: two faces 1.5 mm apart, a rounded lip [mine, within the ref 1-4 mm]
BAND_T, BAND_GAP = .003, .0004                # bands: thickness, and their inner face off what is under them [ref: straps 3.0-3.8 mm]
PANEL_SEAM = .002                             # the panels' edges under her left band: its middle +- this [mine]
NA, Z_LO, Z_HI, DZS = 288, 1.245, 1.600, .004  # sections: every 1.25 degrees, every 4 mm [mine]
DZ = .005                                     # the panels' level rows [mine]
SMOOTH_K = 20                                 # harmonics kept round each row [mine; as the skirt]
SIDE_Y = .055                                 # the side edge's plane [pack: side views, red ends at y 5.3-5.8 cm at pack 137-143]
HEM_F, HEM_B, HEM_W = W(129.4), W(127.8), .017    # hem band: middle at the front and the back, width [pack: 128.5-130.3, 127.0-128.6]
COLLAR_W = ((W(150), .022), (W(157), .016), (W(158.5), .014))   # collar band width by height [pack: 2.2-2.7 on the chest, 1.3 at the nape]
# neckline (the collar band's middle), |x| cm at pack z, both sides [pack: front view, both bands averaged]
NECK = [(139.0, 0.0), (141, 2.15), (143, 3.35), (145, 4.35), (147, 5.1), (149, 5.6), (151, 5.95), (153, 6.1), (158, 6.1)]
# armhole: from the side edge's top (pack 141) one S-curve up to Z_JOIN; above it the panel is a strap beside the band,
# STRAP_VIS of red outside it [as 1.0.0.1, which the user asked for: "gracefully come up and around and follow the neck"]
Z_ARM_START, Z_JOIN_CM, STRAP_VIS = 141.0, 152.0, .013
# the neck (the user, 2026-12-04, with a picture of the back: "the red part of the top comes around along with the white
# area"): the white band becomes a stand-up collar round the neck, split at the back; each panel's red strap runs on
# round the neck along the collar's lower edge, RED_BACK of it showing below the collar, and the two ends tie in a red
# bow at the nape whose tails end in metal tips
COLLAR_H, COLLAR_GROW, COLLAR_SPLIT = .028, .040, .004   # collar height, over how far past the neckline it grows to it, the split at the back [mine; picture: about half the neck]
RED_BACK, RED_NARROW = .006, .040             # the red below the collar round the back, and over how far (centred where the band leaves the neckline) it narrows to it [mine; pictures]


def collar_half(z):
    return float(np.interp(z, [z_ for z_, _ in COLLAR_W], [w for _, w in COLLAR_W])) / 2


def arm_curve(x0_cm):
    """The armhole, x cm at pack z, from the side edge's top (x0) to the strap's outer edge at Z_JOIN."""
    xn = float(np.interp(Z_JOIN_CM, [z for z, _ in NECK], [x for _, x in NECK]))
    xj = xn + 100 * (collar_half(W(Z_JOIN_CM)) + STRAP_VIS)
    out = []
    for zc in np.linspace(Z_ARM_START, Z_JOIN_CM, 23):
        t = (zc - Z_ARM_START) / (Z_JOIN_CM - Z_ARM_START)
        out.append((float(zc), xj + (x0_cm - xj) * (1 - t * t * (3 - 2 * t))))
    return out


ARM = arm_curve(13.1)                         # redrawn from the side edge's real top below
# her left panel's band below the V, on to the hem at her right: x cm at pack z. Until 2026-12-04 [pack, moved 6 mm to the
# symmetric neckline] it reached the hem at x -9.0, 7 cm short of her right side: the pack's painted guess, since the source
# shows the band going down to the edge of what it shows. The user (1.0.0.5 in game): the front "should come down and
# attach to the end of the side", and the band laps down over the hem band to the garment's bottom edge ("the top half
# needs to completely overlap the bottom"). Now its outer edge meets the side edge (y SIDE_Y, x -11.8) at the bottom corner
# (pack 128.0): its middle line is straight in the surface, an even slope round it (arc from the centre front 1.0 cm at
# 138.15 to 15.4 at 128.0, measured on the 1.0.0.5 drape), so the flat band stays straight; the old line above 138.15 is
# kept [mine]. Drape b ended it at 129.6 and ran it straight down below: the flat band bent and stretched 12% (p95).
WRAP = [(128.0, -11.45), (128.6, -11.15), (129.6, -10.65), (130.6, -9.8), (131.7, -8.5), (132.9, -7.7), (134.3, -6.2),
        (136.2, -3.4), (138.15, -1.0), (140.0, 1.35), (141.0, 2.15)]
SNUG_FROM, SNUG_TO = 1.47, 1.53                  # S goes over to the snug body and neck between these heights [mine]
RING_BACK, RING_FRONT = W(157.4), W(155.0)    # the band's middle line round the neck (the collar's lower edge + half the neckline band): at the nape, and where it leaves the neckline [pack; nape lowered 9 mm so the collar's lower edge sits at the neck's base]
BOW_LOOP, BOW_DROOP = (.030, .012), -.45      # the nape bow's loops [picture: about +-3 cm, drooping]
TAIL_LOW = W(149.5)                           # its tails end, the metal tips below [mine; picture: tails about three loops long]
TIP_L, TIP_R = .011, .0028                    # the metal tips: length, radius [mine; picture]
CORD_R = .0022                                # red cord radius [mine; pack: a little thicker than the white]
CORD_CLEAR = .0010                            # cords kept this clear of the panels and bands [mine]
BACK_END_Y = -.015                            # the back band's ends at the sides [pack: left view, white ends at y -1.5; back view, x 12.5]
EYELET_IN = .007                              # lacing holes in from the panel's side edge [mine]
LACE_FRONT = (137.3, 133.3, 129.3)            # eyelets on the panel's edge [pack: side views]
LACE_BACK = (134.0, 129.6)                    # where the back cords reach the side [pack: side and back views]
BACK_KNOT_Z, BACK_LOOP, BACK_TAIL_LOW = W(130.3), (.038, .018), 125.5   # [pack: back view; tails to 125.5 so the tassels clear the fan]
SIDE_BOW_Y, SIDE_BOW_Z, SIDE_LOOP, SIDE_TAIL_LOW = .010, 127.0, (.026, .013), 122.0  # her left [pack: front and left views]

# --- the body and the neck ----------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
POSE_WAS = rig.data.pose_position
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
for ob in bpy.data.objects:
    if ob.name.endswith("_LOD1"):
        ob.hide_render = ob.hide_viewport = True
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
nz = [z for z in NF.Z if 1.45 <= z <= 1.66]
NAZ = 72
NV = [NF.point(z, 360 * k / NAZ, NF.rad_at(z, 360 * k / NAZ)) for z in nz for k in range(NAZ)]
NT = BVHTree.FromPolygons(NV, [(i * NAZ + k, i * NAZ + (k + 1) % NAZ, (i + 1) * NAZ + (k + 1) % NAZ, (i + 1) * NAZ + k)
                               for i in range(len(nz) - 1) for k in range(NAZ)])
SEC = ml.BodySections(body)


def cy_body(z):
    s = SEC.section(z, xlim=.07)
    return (s[:, 1].min() + s[:, 1].max()) / 2


ZS = np.round(np.arange(Z_LO, Z_HI + 1e-9, DZS), 4)
_bl = ml.smoothstep_array(1.47, 1.53, ZS)
_cy = np.array([(1 - b) * cy_body(min(z, 1.50)) + b * NF.cy_at(z) for z, b in zip(ZS, _bl)])
CY = np.polyval(np.polyfit(ZS, _cy, 3), ZS)


def cy(z):
    return float(np.interp(z, ZS, CY))


# --- S: the surface the panels lie on -------------------------------------------------------------------------------------
ANG = 2 * np.pi * np.arange(NA) / NA
DIRS = [Vector((math.cos(t), math.sin(t), 0)) for t in ANG]


def section(z):
    c = Vector((0, cy(z), z))
    r = np.zeros(NA)
    for i, d in enumerate(DIRS):
        hb = BT.ray_cast(c, d, .35)
        rb = hb[3] if hb[0] is not None else 0.0
        if z >= 1.49:
            hn = NT.ray_cast(c, d, .35)
            rb = max(rb, hn[3] if hn[0] is not None else 0.0)
        r[i] = rb
    return r


RAW = np.array([section(z) for z in ZS])
i140 = int(np.argmin(np.abs(ZS - 1.40)))
for i in range(i140 + 1, len(ZS)):                 # above the armpit the side rays run out along the arm: leave them out
    RAW[i][RAW[i] > RAW[i140] * 1.10] = 0.0
HH = np.array([ml.hull_radii(r, ANG) for r in RAW])


def upper_hull(xs, ys):
    """The least concave function over the points (x ascending): the cloth taut down a column."""
    pts = []
    for p in zip(xs, ys):
        while len(pts) >= 2 and (pts[-1][0] - pts[-2][0]) * (p[1] - pts[-2][1]) - (pts[-1][1] - pts[-2][1]) * (p[0] - pts[-2][0]) >= 0:
            pts.pop()
        pts.append(p)
    a = np.array(pts)
    return np.interp(xs, a[:, 0], a[:, 1])


def hem_mid(a):
    return HEM_B + (HEM_F - HEM_B) * (1 + math.sin(a)) / 2


# each front column is taut only from the hem band's top edge up to its apex (the bust's high point in that column),
# no higher than the bust's own apex height + APEX_OVER; above it the column follows the body. (Uncapped, the columns at
# the side of the bust found their highest point under the arm and were taut all the way up: a crease ran down the
# panel where that switched, 2026-12-04.)
APEX_OVER = .008                                   # [mine]
VH = HH.copy()
APEX = np.full(NA, np.nan)
for k in range(NA):
    a = ANG[k]
    if math.sin(a) < -.35:
        continue
    zb = hem_mid(a) + HEM_W / 2
    m = (ZS >= zb) & (ZS <= zb + .15)
    if m.sum() < 3:
        continue
    j = np.flatnonzero(m)
    APEX[k] = ZS[j[int(np.argmax(HH[m, k]))]]
_bust = [k for k in range(NA) if math.radians(55) <= ANG[k] <= math.radians(80) and not np.isnan(APEX[k])]
Z_APEX = float(np.median(APEX[_bust]))
for k in range(NA):
    if np.isnan(APEX[k]):
        continue
    APEX[k] = min(APEX[k], Z_APEX + APEX_OVER)
    zb = hem_mid(ANG[k]) + HEM_W / 2
    m2 = (ZS >= zb) & (ZS <= APEX[k] + 1e-6)
    if m2.sum() >= 3:
        VH[m2, k] = upper_hull(ZS[m2], HH[m2, k])
front_w = ml.smoothstep_array(-.30, .10, np.sin(ANG))[None, :]
SH = front_w * VH + (1 - front_w) * HH


def smooth_row(r, k=SMOOTH_K, rounds=10):
    """The row's own smooth curve: its lowest k harmonics round the body, refitted to max(curve, row) a few times so it
    rises only where the row stands out, then moved out by what shortfall is left."""
    f = r.copy()
    for _ in range(rounds):
        c = np.fft.rfft(np.maximum(f, r))
        c[k + 1:] = 0
        f = np.fft.irfft(c, len(r))
    return f + max(0.0, float((r - f).max()))


SH = np.array([smooth_row(r) for r in SH])
SHAPE = ml.fit_above(SH.T.copy()).T + (EASE_BACK + (EASE - EASE_BACK) * front_w)
SN = RAW.copy()                                    # near the neck: the snug body and neck (no hull over the shoulders)
for i in range(len(ZS)):
    good = SN[i] > .01
    SN[i] = np.interp(np.arange(NA), np.flatnonzero(good), SN[i][good], period=NA)
SN = ml.fit_above(np.array([smooth_row(r) for r in SN]).T.copy()).T + EASE_BACK
w_neck = ml.smoothstep_array(SNUG_FROM, SNUG_TO, ZS)[:, None]
SHAPE = (1 - w_neck) * SHAPE + w_neck * SN
if "diag" in OPTS:
    np.savez(OPTS["diag"], HH=HH, VH=VH, SHAPE=SHAPE, RAW=RAW, ZS=ZS, APEX=APEX, ANG=ANG)
k90 = NA // 4
k_bust = int(round(NA * math.radians(70) / (2 * math.pi)))
print(f"OUT S: the bust's apex at z {Z_APEX:.3f} (pack {100 * (Z_APEX + kl.SOLE):.1f}); columns taut up to it + {1000 * APEX_OVER:.0f} mm")


FIELD = [SHAPE]                                    # the field radius() reads: S, or the collar's own while it is laid


def radius(a, z):
    F_ = FIELD[0]
    i = float(np.interp(z, ZS, np.arange(len(ZS))))
    k = (a % (2 * math.pi)) / (2 * math.pi) * NA
    i0, k0 = min(int(i), len(ZS) - 2), int(k) % NA
    fi, fk = i - i0, k - int(k)
    return ((1 - fi) * ((1 - fk) * F_[i0, k0] + fk * F_[i0, (k0 + 1) % NA])
            + fi * ((1 - fk) * F_[i0 + 1, k0] + fk * F_[i0 + 1, (k0 + 1) % NA]))


def at(a, z, out=0.0):
    r = radius(a, z) + out
    x = r * math.cos(a)
    return Vector((0.0 if abs(x) < 1e-9 else x, cy(z) + r * math.sin(a), z))


def normal(a, z):
    da, dz = .004, .002
    n = (at(a + da, z) - at(a - da, z)).cross(at(a, z + dz) - at(a, z - dz)).normalized()
    return n if n.dot(Vector((math.cos(a), math.sin(a), 0))) > 0 else -n


def angle_of(q):
    return math.atan2(q.y - cy(q.z), q.x)


def onto(q, out=0.0):
    """q moved onto S along its section's ray, then `out` along S's normal; and that normal."""
    a = angle_of(q)
    n = normal(a, q.z)
    return at(a, q.z) + n * out, n


_SCAN = np.linspace(math.pi / 2, 0.0, 721)


def angle_at_x(x, z):
    """The front angle where S's x is `x` at height z: the first crossing going round from the front centre toward the
    side, refined between scan steps; mirrored for x < 0."""
    s_ = math.copysign(1.0, x) if x else 1.0
    xs = np.array([radius(a, z) * math.cos(a) for a in _SCAN])
    k = int(np.argmax(xs >= abs(x))) if (xs >= abs(x)).any() else len(_SCAN) - 1
    if k == 0:
        a = float(_SCAN[0])
    else:
        a0, a1, x0, x1 = _SCAN[k - 1], _SCAN[k], xs[k - 1], xs[k]
        a = float(a0 + (a1 - a0) * (abs(x) - x0) / max(x1 - x0, 1e-12))
    return a if s_ > 0 else math.pi - a


# --- the outlines -------------------------------------------------------------------------------------------------------
neck_x_of_z = ml.pchip([(W(z), x / 100) for z, x in NECK])
wrap_x_of_z = ml.pchip([(W(z), x / 100) for z, x in WRAP])


def side_angle(z):
    """The side edge: the plane y = SIDE_Y."""
    a = -.2
    for _ in range(40):
        a -= (at(a, z).y - SIDE_Y) / radius(a, z)
    return a


Z_V, Z_ARM0, Z_PEAK = W(NECK[0][0]), W(ARM[0][0]), W(ARM[-1][0])
Z_WRAP = W(141.0)
ARM = arm_curve(100 * at(side_angle(Z_ARM0), Z_ARM0).x)
arm_x_of_z = ml.pchip([(W(z), x / 100) for z, x in ARM])


def inner_left(z):
    """Her left panel's inner edge, x: the band's middle up the neckline, its wrap line below, PANEL_SEAM toward her
    left under the band."""
    return neck_x_of_z(z) if z >= Z_WRAP else wrap_x_of_z(z) + PANEL_SEAM * (1 - ml.smoothstep(W(139.5), Z_WRAP, z))


def inner_right_mirrored(z):
    """Her right panel's inner edge, mirrored to her left: the neckline above the V; below it, under her left band,
    PANEL_SEAM toward her right."""
    return neck_x_of_z(z) if z >= Z_V else -(wrap_x_of_z(z) - PANEL_SEAM)


# --- the band's middle line: up her right neckline, the ring round the neck, down her left neckline, the wrap ----------
def neckline_pt(side, z):
    return at(angle_at_x(side * neck_x_of_z(z), z), z)


def ring_z(a, y_front):
    z = RING_BACK
    yb = at(-math.pi / 2, RING_BACK).y
    for _ in range(20):
        y = at(a, z).y
        z = RING_BACK + (RING_FRONT - RING_BACK) * (y - yb) / (y_front - yb)
    return z


def resample(pts, step):
    L = [0.0]
    for q, r in zip(pts, pts[1:]):
        L.append(L[-1] + (r - q).length)
    out = []
    for s in np.arange(0, L[-1] + 1e-9, step):
        j = max(min(int(np.searchsorted(L, s)) - 1, len(pts) - 2), 0)
        t = (s - L[j]) / max(L[j + 1] - L[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], t))
    return out


def smooth_path(pts, rounds, fixed=2):
    P = [q.copy() for q in pts]
    for _ in range(rounds):
        Q = [q.copy() for q in P]
        for i in range(fixed, len(P) - fixed):
            Q[i] = (P[i - 1] + P[i] * 2 + P[i + 1]) / 4
        P = [onto(q)[0] for q in Q]
    return P


J_FRONT = neckline_pt(1, RING_FRONT)
a_jl = angle_of(J_FRONT)
ring = [at(a, ring_z(a, J_FRONT.y)) for a in np.linspace(math.pi - a_jl, 2 * math.pi + a_jl, 140)]
up_right = [neckline_pt(-1, z) for z in np.linspace(W(138.2), RING_FRONT, 60)]
down_left = [neckline_pt(1, z) for z in np.linspace(RING_FRONT, W(141), 40)]
def side_x_in(z, inset):
    """|x| of the point `inset` (m) round the surface from the side edge toward the front, at height z."""
    a = side_angle(z)
    return at(a + inset / radius(a, z), z).x


wrap = []
for z in np.linspace(W(141), W(127.6), 66):          # on below the hem band's bottom edge (the band laps over it)
    x = wrap_x_of_z(z) if z < W(141) else neck_x_of_z(z)
    # never nearer her right side than half the band: below the bust S narrows, and a fixed x ran off its edge (the
    # line then jumped round the side and the flat band grew 8 cm)
    x = max(x, -side_x_in(z, .011))
    wrap.append(at(angle_at_x(x, z), z))
CL = smooth_path(resample(up_right + ring[1:-1] + down_left + wrap[1:], .002), 30)
I_JL = min(range(len(CL) // 2, len(CL)), key=lambda i: (CL[i] - J_FRONT).length)       # her left: where the ring leaves the neckline
_JR = Vector((-J_FRONT.x, J_FRONT.y, J_FRONT.z))
I_JR = min(range(len(CL) // 2), key=lambda i: (CL[i] - _JR).length)
I_BACK = min(range(I_JR, I_JL), key=lambda i: abs(CL[i].x) - (CL[i].y < cy(CL[i].z)))   # the nape
LC = [0.0]
for _a, _b in zip(CL, CL[1:]):
    LC.append(LC[-1] + (_b - _a).length)
I_RED_END = next(i for i in range(I_BACK, I_JL) if LC[i] - LC[I_BACK] >= .004)        # the strap ends under the knot


# --- the panels: level rows on S from the inner edge to the side edge or the armhole, then the strap up to the ring -----
DA = math.radians(1.25)


def row(z_of, a0, a1):
    n = max(1, int(math.ceil((a0 - a1) / DA)))
    return [at(a, z_of(a)) for a in np.linspace(a0, a1, n + 1)]


def angle_ladder(L, R, base_l, base_r):
    """Faces between two neighbouring rows (each from the inner edge, angle falling), paired by angle."""
    al, ar = [angle_of(q) for q in L], [angle_of(q) for q in R]
    F, i, j = [], 0, 0
    while i < len(L) - 1 or j < len(R) - 1:
        if j >= len(R) - 1 or (i < len(L) - 1 and al[i + 1] >= ar[j + 1]):
            F.append((base_l + i, base_l + i + 1, base_r + j))
            i += 1
        else:
            F.append((base_l + i, base_r + j + 1, base_r + j))
            j += 1
    return F


def panel_sheet(inner):
    """A panel on her left (her right's is built as its mirror) as one sheet on S, faces out; `inner(z)` its inner edge."""
    def ends(z):
        a0 = angle_at_x(inner(z), z)
        a1 = side_angle(z) if z <= Z_ARM0 else angle_at_x(arm_x_of_z(z), z)
        return a0, a1
    z0 = HEM_F
    for _ in range(4):                                  # the bottom row runs along the hem band's middle
        z0 = hem_mid(angle_at_x(inner(z0), z0))
    a_in = angle_at_x(inner(z0), z0)
    rows = [row(hem_mid, a_in, side_angle(hem_mid(side_angle(HEM_F))))]
    z_first = max(hem_mid(angle_of(q)) for q in rows[0]) + .002
    for z in np.arange(math.ceil(z_first / DZ) * DZ, Z_PEAK - .0025, DZ):
        rows.append(row(lambda a, z=z: z, *ends(z)))
    rows.append(row(lambda a: Z_PEAK, *ends(Z_PEAK)))
    p = ml.Part()
    bases = []
    for r in rows:
        bases.append(len(p.verts))
        p.verts += r
    for k in range(len(rows) - 1):
        F = angle_ladder(rows[k], rows[k + 1], bases[k], bases[k + 1])
        p.faces += F
        p.tags += [1] * len(F)
    # the strap: from the top row on along the band's middle line (its inner edge, under the band) up the neckline, then
    # on round the neck under the collar's lower half, RED_BACK of it showing below the collar, to the bow at the nape
    top = rows[-1]
    m = len(top)
    i_top = next(i for i in range(I_JL, len(CL)) if CL[i].z <= Z_PEAK)
    path = [top[0]] + list(reversed(CL[I_RED_END:i_top]))            # up from the top row, round to the nape
    w0 = sum((a - b).length for a, b in zip(top, top[1:]))
    L = [0.0]
    for q, r in zip(path, path[1:]):
        L.append(L[-1] + (r - q).length)
    L_J = L[len(path) - 1 - (I_JL - I_RED_END)]                       # where the band leaves the neckline
    srows = [top]
    prev = None
    spec = []
    for i, c in enumerate(path[1:], 1):
        t = (path[min(i + 1, len(path) - 1)] - path[i - 1]).normalized()
        n = onto(c)[1]
        out_dir = n.cross(t).normalized()
        if (prev is None and out_dir.x < 0) or (prev is not None and out_dir.dot(prev) < 0):
            out_dir = -out_dir                                           # away from the V, toward the shoulder
        prev = out_dir.copy()
        a = angle_of(c)
        level = (at(a - .01, c.z) - at(a + .01, c.z)).normalized()       # along a level row, away from the V
        if level.dot(out_dir) < 0:
            level = -level
        out_dir = level.lerp(out_dir, ml.smoothstep(0.0, .040, L[i])).normalized()
        hb = collar_half(c.z)
        w = w0 + (hb + STRAP_VIS - w0) * ml.smoothstep(0.0, .025, L[i])
        w += (hb + RED_BACK - w) * ml.smoothstep(L_J - RED_NARROW / 2, L_J + RED_NARROW / 2, L[i])
        spec.append((c, out_dir, w))
    # where the path turns from the neckline round the neck the strap's outer edge is on the inside of the turn, and rows
    # square to the path folded into each other there (5 crossings, 2026-12-04): the rows' directions turn over a
    # longer stretch (a running mean over +-ROW_EASE rows), skewed to the path, never folding
    ROW_EASE = 10                                                    # [mine; rows are 2 mm apart]
    dirs = [d for _, d, _ in spec]
    for i, (c, _, w) in enumerate(spec):
        lo, hi = max(0, i - ROW_EASE), min(len(spec), i + ROW_EASE + 1)
        dd = sum(dirs[lo:hi], Vector()).normalized()
        if i < ROW_EASE:                                             # the first rows stay level with the top row
            dd = dirs[i].lerp(dd, i / ROW_EASE).normalized()
        srows.append([onto(c + dd * (w * k / (m - 1)))[0] for k in range(m)])
    base_top = bases[-1]
    for r_prev, r in zip(srows, srows[1:]):
        b0 = base_top if r_prev is top else len(p.verts) - m
        b1 = len(p.verts)
        p.verts += r
        for k in range(m - 1):
            p.faces.append((b0 + k, b0 + k + 1, b1 + k + 1, b1 + k))
            p.tags.append(1)
    p.faces = [ml.orient(p.verts, f, normal(angle_of(p.verts[f[0]]), p.verts[f[0]].z)) for f in p.faces]
    ml.tidy(p)
    print(f"OUT panel sheet: {len(rows)} rows + strap {len(srows) - 1} rows of {m}; strap {1000 * L[-1]:.0f} mm long")
    return p


SHEET_L = panel_sheet(inner_left)
SHEET_R = panel_sheet(inner_right_mirrored).mirrored()
PANEL_L, SIDE_L = ml.thick_sheet(SHEET_L, T_PANEL, LIP)
PANEL_R, SIDE_R = ml.thick_sheet(SHEET_R, T_PANEL, LIP)
PANELS = ml.Part()
PANELS.extend(PANEL_R)
PANELS.extend(PANEL_L)
PIECE = [0] * len(PANEL_R.faces) + [1] * len(PANEL_L.faces)        # KN_Piece: 0 her right, 1 her left
SIDE = SIDE_R + SIDE_L                                              # KN_Side: 0 outer, 1 inner, 2 lip


def tree(part):
    tri = [(f[0], f[k], f[k + 1]) for f in part.faces for k in range(1, len(f) - 1)]
    return BVHTree.FromPolygons(part.verts, tri, all_triangles=True)


T_PANELS = tree(PANELS)


# --- bands: a rounded section that lies on what is under it ------------------------------------------------------------
def height_over_s(q, n, trees, reach=.012):
    """How far above S (along its normal) the highest of `trees` is at q (on S), 0 where nothing lies there."""
    best = 0.0
    for t in trees:
        hit = t.ray_cast(q + n * reach, -n, reach + .001)
        if hit[0] is not None:
            best = max(best, (hit[0] - q).dot(n))
    return best


def fit_above_open(f, rounds=12):
    """Smoothed (3-tap both ways, ends clamped) without dropping below f: a ramp out from every raised patch."""
    g = f.copy()
    for _ in range(rounds):
        h = g.copy()
        h[1:-1, :] = (g[:-2, :] + g[1:-1, :] + g[2:, :]) / 3
        h2 = h.copy()
        h2[:, 1:-1] = (h[:, :-2] + h[:, 1:-1] + h[:, 2:]) / 3
        g = np.maximum(h2, f)
    return g


def band_grid(path, width_of, trees, rows=10, arc=3, fine=1.0e-3, i0=0, rise_of=None):
    """grid[i][j]: the band's rounded section at each station. Its inner face lies BAND_GAP over whatever of `trees` is
    under it (else over S), the floor ramped (never under it); its outer face BAND_T over the inner face's straight line
    from edge to edge where that is higher (a flat top over a panel's edge, not a step). width_of(i0 + i, c); rise_of
    (same arguments) moves the section that far up across the band (the collar grows upward from its lower edge)."""
    n = len(path)
    F = []
    stn = []
    for i, c in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        nrm = onto(c)[1]
        s = nrm.cross(t).normalized()
        w = width_of(i0 + i, c)
        if rise_of is not None:
            c = onto(c + s * (rise_of(i0 + i, c) * (1 if s.z >= 0 else -1)))[0]
        hs = np.arange(-w / 2 - .002, w / 2 + .002 + 1e-9, fine)
        fl = []
        for h in hs:
            q, nq = onto(c + s * h)
            fl.append(height_over_s(q, nq, trees))
        stn.append((c, s, w, hs))
        F.append(fl)
    K = max(len(x) for x in F)
    G = np.array([np.interp(np.linspace(0, 1, K), np.linspace(0, 1, len(x)), x) for x in F])
    D = G.copy()                                    # dilated first (3 mm across, 2 stations along): the band clears an
    for di in range(-2, 3):                         # edge it reaches near, before its ramp starts
        for dj in range(-3, 4):
            D = np.maximum(D, np.roll(np.roll(G, di, 0), dj, 1))
    G = fit_above_open(D) + BAND_GAP
    grid = []
    for i, (c, s, w, hs) in enumerate(stn):
        hk = np.linspace(hs[0], hs[-1], K)
        inner = lambda h: float(np.interp(h, hk, G[i]))                       # noqa: E731
        half = w / 2
        i0, i1 = inner(-half), inner(half)
        out_line = lambda h: i0 + (i1 - i0) * (h + half) / w + BAND_T          # noqa: E731
        row_ = []
        for d, h in ml.stadium(w, BAND_T, rows, arc):
            lo = inner(h)
            hi = max(out_line(h), lo + BAND_T)
            row_.append(onto(c + s * h, lo + (hi - lo) * d / BAND_T)[0])
        grid.append(row_)
    return grid


def trim(grid, keep, at_start, square=False):
    """Each line along the band cut where keep() turns negative, at the start or the end; lines resampled evenly.
    square: every line cut where the first line is (a square end, for an end hidden under another band)."""
    n, m = len(grid), len(grid[0])
    out = [[None] * m for _ in range(n)]

    def cut(j):
        line = [grid[i][j] for i in range(n)]
        if at_start:
            line = line[::-1]
        vals = [keep(q, (n - 1 - i) if at_start else i) for i, q in enumerate(line)]
        for i in range(1, len(line)):
            if vals[i] < 0 <= vals[i - 1]:
                return line, i - 1 + vals[i - 1] / (vals[i - 1] - vals[i])
        return line, len(line) - 1
    end0 = cut(0)[1]
    for j in range(m):
        line, end = cut(j)
        if square:
            end = end0
        for k in range(n):
            u = end * k / (n - 1)
            i0 = min(int(u), len(line) - 2)
            q = line[i0].lerp(line[i0 + 1], u - i0)
            out[(n - 1 - k) if at_start else k][j] = q
    return out


def band_w0(c):
    return float(np.interp(c.z, [z for z, _ in COLLAR_W], [w for _, w in COLLAR_W]))


def collar_grow(i):
    """0 on the neckline, rising to 1 COLLAR_GROW into the ring round the neck."""
    if not I_JR < i < I_JL:
        return 0.0
    return ml.smoothstep(0.0, COLLAR_GROW, min(LC[i] - LC[I_JR], LC[I_JL] - LC[i]))


def collar_w(i, c):
    w0 = band_w0(c)
    return w0 + (COLLAR_H - w0) * collar_grow(i)


def collar_rise(i, c):
    return (collar_w(i, c) - band_w0(c)) / 2


keep_right_end = lambda q, i: wrap_x_of_z(q.z) - q.x if (q.z < W(141) and i < len(CL) / 2) else 1.0     # noqa: E731
keep_left_end = lambda q, i: q.z - (hem_mid(angle_of(q)) + HEM_W / 2 + .0004) if i > len(CL) / 2 else 1.0   # noqa: E731
# her right band's start (its end under her left band) first, on the panels; then the whole band again with that start
# under it, so her left band rides over it at the V
G1 = band_grid(CL, collar_w, [T_PANELS], rise_of=collar_rise)
START = ml.strip_part(trim(G1, keep_right_end, at_start=True, square=True)[:len(CL) // 3], tag=2)
G2 = band_grid(CL[len(CL) // 2:], collar_w, [T_PANELS, tree(START)], i0=len(CL) // 2, rise_of=collar_rise)
G = G1[:len(CL) // 2] + G2                          # her right half keeps its first pass: it lies on nothing of its own
_n = len(G)
G = trim(G, keep_right_end, at_start=True, square=True)
G = trim(G, keep_left_end, at_start=False)
assert len(G) == _n
_cut = [i for i in range(len(CL)) if abs(LC[i] - LC[I_BACK]) < COLLAR_SPLIT / 2]       # the collar's split at the nape
BANDS = ml.Part()
BANDS.extend(ml.outward(ml.strip_part(G[:_cut[0]], tag=2)))
BANDS.extend(ml.outward(ml.strip_part(G[_cut[-1] + 1:], tag=2)))


def angle_at_y(y, z, a):
    for _ in range(40):
        a -= (at(a, z).y - y) / (radius(a, z) * max(math.cos(a), .2))
    return a


def hem_path(a0, a1):
    pts = [at(a, hem_mid(a)) for a in np.linspace(a0, a1, 400)]
    return resample(pts, .002)


A_BAND_F = angle_at_y(SIDE_Y, HEM_F, .3)              # the front band ends with the panels' side edges
A_BAND_B = angle_at_y(BACK_END_Y, HEM_B, -.3)         # the back band's ends
HEM_FRONT = hem_path(A_BAND_F, math.pi - A_BAND_F)
HEM_BACK = hem_path(A_BAND_B, -math.pi - A_BAND_B)
if "md" in OPTS:                                      # the made-to-measure pattern for MD (tools/kunoichi_md_pattern.py)
    exec(compile((ROOT / "tools/kunoichi_md_pattern.py").read_text(), "kunoichi_md_pattern.py", "exec"))
    raise SystemExit(0)
BANDS.extend(ml.outward(ml.strip_part(band_grid(HEM_FRONT, lambda i, c: HEM_W, [T_PANELS], rows=8), tag=3)))
BANDS.extend(ml.outward(ml.strip_part(band_grid(HEM_BACK, lambda i, c: HEM_W, [], rows=8), tag=3)))
print(f"OUT hem band: front {math.degrees(A_BAND_F):.1f}..{180 - math.degrees(A_BAND_F):.1f} deg, back ends at "
      f"{math.degrees(A_BAND_B):.1f} deg; side gap {100 * (at(A_BAND_F, HEM_F) - at(A_BAND_B, HEM_B)).length:.1f} cm")

# --- the cords and the bow lie on S, lifted clear of the panels and the bands -------------------------------------------
_bt = ml.Part()
_bt.extend(PANELS)
_bt.extend(BANDS)
T_ALL = tree(_bt)
_onto_s = onto


def onto_clear(q, out=0.0):
    """onto(), then pushed out along S's normal until CORD_R + CORD_CLEAR clear of the panels and bands."""
    p, n = _onto_s(q, out)
    if out <= 0:
        return p, n
    for _ in range(3):
        hit = T_ALL.find_nearest(p, .03)
        if hit[0] is None:
            break
        s = (p - hit[0]).dot(hit[1])
        need = CORD_R + CORD_CLEAR - s
        if need <= 0:
            break
        p = p + n * need
    return p, n


# the nape bow: the red straps' ends tied at the collar's lower edge, the tails hanging down the back to metal tips
def place(q, lift):
    return onto_clear(q, T_PANEL + CORD_R * 1.05 + lift)


_kc = CL[I_BACK] - Vector((0, 0, band_w0(CL[I_BACK]) / 2 + RED_BACK / 2))      # the middle of the red below the collar
KNOT_Z = _kc.z
knot, n_k = onto_clear(at(-math.pi / 2, KNOT_Z), T_PANEL + CORD_R * 1.9 + .0004)
tails = []
for s in (1, -1):
    pts = []
    for t in np.linspace(0, 1, 24):
        z = KNOT_Z - .003 + (TAIL_LOW - KNOT_Z + .003) * t
        x = s * (.003 + .005 * math.sin(t * math.pi / 2))
        pts.append(onto_clear(Vector((x, at(-math.pi / 2, z).y, z)), T_PANEL + CORD_R * 1.05)[0])
    tails.append(pts)
BOW = kl.bow(knot, n_k, Vector((1, 0, 0)), CORD_R, loop=BOW_LOOP, rise=BOW_DROOP, lift=.0010, tails=tails,
             tassel_scale=0, tag=4, sides=8, place=place)
for tl in tails:                                     # a metal tip on each tail: a capsule a little thicker than the cord
    d = (tl[-1] - tl[-3]).normalized()
    a0 = tl[-1] - d * .002
    rings = [(CORD_R * .9, 0), (TIP_R, .0015), (TIP_R, TIP_L - TIP_R), (TIP_R * .7, TIP_L - TIP_R * .3), (0, TIP_L)]
    V, F = ml.lathe(a0, d, rings, 12)
    BOW.add(V, F, [6] * len(F))

# the red cords: side lacing, two cords across the back to a bow, and a bow at her left side
CORD_OUT = T_PANEL + CORD_R + CORD_CLEAR
onto = onto_clear


def lay(keys, over=(), out=CORD_OUT, step=.002):
    """A cord through the key points, laid on S `out` off it (and clear of the panels and bands), riding over the cords
    in `over` where it crosses them."""
    pts = resample([onto(q)[0] for q in keys], step)
    pts = smooth_path(pts, 3)
    res = []
    for q in pts:
        d = min((min((q - c).length for c in o) for o in over), default=1.0)
        lift = (2 * CORD_R + .0006) * (1 - ml.smoothstep(.004, .016, d))
        res.append(onto(q, out + lift)[0])
    return res


def cord_part(path, tag=5):
    return kl.cord(path, CORD_R, 8, tag, outs=[onto(q)[1] for q in path], tip=.6)


def eyelet(z):
    """A lacing hole on her left panel, EYELET_IN in from its side edge (painted; the cord ends on it)."""
    a = side_angle(z)
    return at(a + EYELET_IN / radius(a, z), z)


def back_pt(z):
    return at(angle_at_y(BACK_END_Y - .005, z, -.3), z)


def back_run(z_side, z_mid, n=40):
    """From the side round the back to the knot: falling or rising smoothly to the knot's height."""
    a0 = angle_at_y(BACK_END_Y - .005, z_side, -.3)
    return [at(a, z_side + (z_mid - z_side) * ml.smoothstep(0, 1, t)) for t, a in
            zip(np.linspace(0, 1, n), np.linspace(a0, -math.pi / 2, n))]


F1, F2, F3 = (eyelet(W(z)) for z in LACE_FRONT)
B_HI, B_LO = (back_pt(W(z)) for z in LACE_BACK)
side_knot = onto(at(angle_at_y(SIDE_BOW_Y, W(SIDE_BOW_Z), .1), W(SIDE_BOW_Z)), CORD_OUT + CORD_R)[0]
upper_back = lay(back_run(W(LACE_BACK[0]), BACK_KNOT_Z)[::-1])
lower_back = lay(back_run(W(LACE_BACK[1]), BACK_KNOT_Z)[::-1])
upper_lace = lay([B_HI, F3])
lower_lace = lay([B_LO, F2], over=[upper_lace])
top_lace = lay([F1, B_HI], over=[upper_lace, upper_back])
tie = lay([F3, side_knot], over=[lower_lace])
CL_LEFT = ml.Part()
for path in (lower_back + lower_lace[1:], top_lace):
    CL_LEFT.extend(cord_part(path))
CORDS = ml.Part()
CORDS.extend(CL_LEFT)
CORDS.extend(CL_LEFT.mirrored())
CORDS.extend(cord_part(upper_back + upper_lace[1:]).mirrored())       # her right: the upper cord ends at the low eyelet
CORDS.extend(cord_part(upper_back + upper_lace[1:] + tie[1:]))         # her left: on down to the side bow, one cord
EYES = [F1, F2, F3] + [Vector((-q.x, q.y, q.z)) for q in (F1, F2, F3)]
bk, bn = onto(at(-math.pi / 2, BACK_KNOT_Z), CORD_OUT + CORD_R * .9)
b_tails = []
for s in (1, -1):
    b_tails.append([onto(Vector((s * (.004 + .006 * math.sin(t * math.pi / 2)), at(-math.pi / 2, z).y, z)), CORD_OUT)[0]
                    for t, z in zip(np.linspace(0, 1, 30), np.linspace(BACK_KNOT_Z - .004, W(BACK_TAIL_LOW), 30))])


def clear_body(q, off):
    c = Vector((0, cy(q.z), q.z))
    d = Vector((q.x - c.x, q.y - c.y, 0))
    h = BT.ray_cast(c + d.normalized() * .35, -d.normalized(), .35)
    if h[0] is not None and d.length < (h[0] - c).length + off:
        return h[0] + d.normalized() * off
    return q


b_down = [(clear_body(tl[-1] - Vector((0, 0, .045)), .0085) - tl[-1]).normalized() for tl in b_tails]   # down the small of the back
CORDS.extend(kl.bow(bk, bn, Vector((1, 0, 0)), CORD_R, loop=BACK_LOOP, rise=-.30, lift=.0012, tails=b_tails,
                    tassel_down=b_down, tassel_scale=.9, tag=5, sides=8, place=lambda q, lf: onto(q, CORD_OUT + lf)))
sn = onto(side_knot)[1]
s_tails = []
for s in (1, -1):
    s_tails.append([clear_body(side_knot + Vector((0, s * (.003 + .005 * math.sin(t * math.pi / 2)), -(.004 + (side_knot.z - W(SIDE_TAIL_LOW)) * t)))
                               + sn * (.001 * t), CORD_R + .0015) for t in np.linspace(0, 1, 30)])
s_down = [(clear_body(tl[-1] - Vector((0, 0, .045)), .0085) - tl[-1]).normalized() for tl in s_tails]
CORDS.extend(kl.bow(side_knot, sn, Vector((0, 1, 0)), CORD_R, loop=SIDE_LOOP, rise=-.25, lift=.0012, tails=s_tails,
                    tassel_down=s_down, tassel_scale=.85, tag=5, sides=8, place=lambda q, lf: onto(q, CORD_OUT + lf)))

# --- objects --------------------------------------------------------------------------------------------------------------
if "--save" in ARGS and "v2_KN_Top" not in bpy.data.objects:   # the 1.0.0.2 drape and its pieces, kept hidden
    old = bpy.data.collections.get("v2_KN_Top") or bpy.data.collections.new("v2_KN_Top")
    if old.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(old)
    for n in ("KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords"):
        o = bpy.data.objects.get(n)
        if o is not None and not n.startswith("v2_"):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            old.objects.link(o)
            o.name = "v2_" + n
            o.hide_render = o.hide_viewport = True
    old.hide_render = True
objs = {}
for name, part in (("KN_Top", PANELS), ("KN_TopBands", BANDS), ("KN_TopBow", BOW), ("KN_TopCords", CORDS)):
    if name != "KN_Top":
        ml.tidy(part)
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    objs[name] = o
    print(f"OUT {name}: {len(part.verts)} v, {tris} tris")
top = objs["KN_Top"]
assert len(top.data.polygons) == len(PIECE), (len(top.data.polygons), len(PIECE))
for attr, vals in (("KN_Piece", PIECE), ("KN_Side", SIDE)):
    a = top.data.attributes.get(attr) or top.data.attributes.new(attr, "INT", "FACE")
    a.data.foreach_set("value", vals)
objs["KN_TopCords"]["KN_Eyelets"] = [c for q in EYES for c in q]

# --- checks ---------------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
for other in ("KN_Skirt", "KN_Belt"):
    if other in bpy.data.objects:
        meshes[other] = ml.world_mesh(bpy.data.objects[other], True)
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}")


def spots(pa, pb):
    Va, Fa = meshes[pa]
    Vb, Fb = meshes[pb]
    ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
    tb = ta if pa == pb else BVHTree.FromPolygons(Vb, Fb, all_triangles=True)
    sets = ml.keyed(Va, Fa) if pa == pb else None
    sp = {}
    for i, j in ta.overlap(tb):
        if pa == pb and (i >= j or sets[i] & sets[j]):
            continue
        c = sum((Vector(Va[k]) for k in Fa[i]), Vector()) / 3
        key = tuple(int(round(100 * x)) for x in c)
        sp[key] = sp.get(key, 0) + 1
    return ", ".join(f"{k}: {n}" for k, n in sorted(sp.items(), key=lambda t: -t[1])[:10])


for (pa, pb), n in pairs.items():
    if n and "KN_Belt" not in (pa, pb):
        print(f"OUT   {pa} x {pb} at (cm): {spots(pa, pb)}")
for pa in ("KN_Top", "KN_TopBands"):
    if own.get(pa):
        print(f"OUT   {pa} self at (cm): {spots(pa, pa)}")
for n, o in objs.items():
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    off = ml.skin_offsets(V, BT)
    if (off < 0).any():
        under = {}
        for v, d in zip(V, off):
            if d < 0:
                key = tuple(int(round(100 * x)) for x in v)
                under[key] = min(under.get(key, 0), round(float(d), 1))
        print(f"OUT   {n} under the skin at (cm): {under}")
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}; "
          f"under the skin {int((off < 0).sum())}")
# the panels' inner face (S) off the skin by region, in front of the body only
sv = np.array([tuple(v) for v in SHEET_L.verts] + [tuple(v) for v in SHEET_R.verts])
so = ml.skin_offsets([Vector(v) for v in sv], BT)
fr = sv[:, 1] > .03
for lab, (zl, zh) in (("under the bust", (1.29, 1.33)), ("bust", (1.34, 1.38)), ("upper slope", (1.40, 1.44)),
                      ("upper chest", (1.44, 1.49))):
    m = fr & (sv[:, 2] > zl) & (sv[:, 2] < zh)
    if m.any():
        print(f"OUT inner face off the skin, {lab}: min {so[m].min():.1f} mm, median {np.median(so[m]):.1f}, max {so[m].max():.1f}")
# thickness, as measured on the reference dresses: the share of vertices (z 1.30-1.60) with a back-facing face within 5 mm
Vt, Ft = ml.world_mesh(top, True)
Nt = [top.matrix_world.to_3x3() @ v.normal for v in top.data.vertices]
tt = BVHTree.FromPolygons(Vt, Ft, all_triangles=True)
cnt = tot = 0
for v, nv in zip(Vt, Nt):
    if not (1.30 <= v.z <= 1.60):
        continue
    tot += 1
    hit = tt.ray_cast(v - nv * 1e-4, -nv, .005)
    if hit[0] is not None:
        cnt += 1
print(f"OUT thickness: {100 * cnt / max(tot, 1):.0f}% of the top's vertices (z 1.30-1.60) have a layer behind them within 5 mm")
# the slice at x = 75 mm through the pieces (as the reference sheet slices_x75.png), for the comparison plot
def slice_x(o, X=.075):
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    out = []
    for p_ in o.data.polygons:
        vs = list(p_.vertices)
        for k in range(len(vs)):
            a, b = V[vs[k]], V[vs[(k + 1) % len(vs)]]
            if (a.x - X) * (b.x - X) < 0:
                t = (X - a.x) / (b.x - a.x)
                q = a.lerp(b, t)
                out.append((round(q.y, 5), round(q.z, 5)))
    return out


import json  # noqa: E402
_bd = ROOT / "reference/game/workbench/build-kunoichi-top-v3"
_bd.mkdir(exist_ok=True)
(_bd / "slice_x75.json").write_text(json.dumps({n: slice_x(objs[n]) for n in ("KN_Top", "KN_TopBands")} | {"body": slice_x(body)}))

if "render" in OPTS:
    OUT = Path(OPTS["render"])
    OUT.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    shown = {body} | set(objs.values())
    if OPTS.get("sgrid") == "1":                 # S itself on a regular grid, in place of the panels (a look at its shading)
        g = ml.Part()
        aa, zz = np.radians(np.arange(-20, 100.1, .5)), np.arange(1.30, 1.47, .002)
        g.verts = [at(a_, z_) for z_ in zz for a_ in aa]
        na = len(aa)
        g.faces = [(i * na + j, i * na + j + 1, (i + 1) * na + j + 1, (i + 1) * na + j) for i in range(len(zz) - 1) for j in range(na - 1)]
        g.faces = [ml.orient(g.verts, f, normal(angle_of(g.verts[f[0]]), g.verts[f[0]].z)) for f in g.faces]
        g.tags = [0] * len(g.faces)
        og, _ = ml.make_object("V3_SGrid", g, COLL, MAT)
        og.data.materials.clear()
        shown.discard(objs["KN_Top"])
        shown.add(og)
        objs["V3_SGrid"] = og
    for n in ("KN_Skirt", "KN_Belt"):
        if n in bpy.data.objects:
            shown.add(bpy.data.objects[n])
    cols = {"KN_Top": (0.78, 0.10, 0.11, 1), "V3_SGrid": (0.78, 0.10, 0.11, 1), "KN_TopBands": (0.92, 0.92, 0.90, 1), "KN_TopBow": (0.62, 0.06, 0.07, 1),
            "KN_TopCords": (0.62, 0.06, 0.07, 1), "KN_Skirt": (0.45, 0.45, 0.47, 1), "KN_Belt": (0.6, 0.6, 0.6, 1)}
    for o in shown:
        if o.name in cols:
            m = bpy.data.materials.new("clay_" + o.name)
            m.diffuse_color = cols[o.name]
            o.data.materials.clear()
            o.data.materials.append(m)
    _bw = objs["KN_TopBow"]                       # the metal tips grey
    _mt = bpy.data.materials.new("clay_metal")
    _mt.diffuse_color = (0.75, 0.75, 0.78, 1)
    _bw.data.materials.append(_mt)
    _rg = _bw.data.attributes["KN_Region"].data
    for _p in _bw.data.polygons:
        _p.material_index = 1 if _rg[_p.index].value == 6 else 0
    skin = bpy.data.materials.new("clay_skin")
    skin.diffuse_color = (0.72, 0.58, 0.50, 1)
    body.data.materials.clear()
    body.data.materials.append(skin)
    for o in scene.objects:
        o.hide_render = o not in shown
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = True
    res = int(OPTS.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("V3_Cam", bpy.data.cameras.new("V3_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    VIEWS = {"front": ((0, 0, 1.41), (0, 1, 0.05), 0.42), "q_left": ((0, 0, 1.41), (0.75, 1, 0.1), 0.42),
             "side": ((0, 0, 1.41), (1, 0.05, 0.05), 0.42), "back": ((0, 0, 1.41), (0, -1, 0.1), 0.42),
             "neck": ((0, 0.0, 1.53), (0.5, 1, 0.45), 0.22), "nape": ((0, -0.02, 1.53), (0.35, -1, 0.35), 0.22),
             "bust_side": ((0.06, 0.05, 1.38), (1, 0.15, 0.0), 0.20)}
    for name, (t, d, s) in VIEWS.items():
        d = Vector(d).normalized()
        cam.location = Vector(t) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = s
        cam.data.clip_start, cam.data.clip_end = 0.1, 10
        cam.scale = (-1, 1, 1)                                     # the game's handedness
        scene.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    print("OUT rendered", OUT, flush=True)

