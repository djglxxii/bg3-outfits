"""Kunoichi Outfit, stage 3: the top, first pass: the crossover halter's shell, its collar strap, the hem band and the
white bow at the nape (HUM_F). The side lacing, the red cords across the back and their bows come in the second pass.

The objects (projects/kunoichi/reference/pack/objects.md, the top):
- The shell is the front of one taut surface round the torso: at each height the convex hull of the body's section
  (it bridges the cleavage), and down each column the upper hull of the radius (taut from the bust to the hem band and
  from the bust up to the neck strap), plus an ease. Its edges are flat cuts: the neckline is the collar band's centre
  line (a V, its bottom under the left panel's band), the armhole an S-curve from the side up into a halter strap beside the collar band, round the neck with it and
  tucked under it behind the neck (since 2026-12-04), the side edge
  the plane y = SIDE_Y, the bottom the hem band's middle. Symmetric: left half built and mirrored.
  The wrap is told by the bands: the left panel's band runs on over the V to the hem at her right; the right panel's
  ends under it. One cloth under them (the overlap is painted).
- The collar strap is one folded band: from under the left band at the V up her right neckline, round the back of the
  neck in a tilted ring (a halter's neck loop: low at the front of the neck, high at the nape), down her left neckline,
  over the V and on to the hem band at her right. Its two ends are cut along what they meet.
- The hem band is a ring round the ribs, a little lower at the back, on the shell in front and on the body at the back.
- The nape bow: a white cord knot below the strap at the back centre, two drooping loops lying on the neck, and two
  tails down the upper back ending in tassels.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_top.py -- [--save]

Numbers: [pack] traced from the painted views (pack cm above the sole, W() turns them into world metres),
[example] a garment that passed in game, [mine] my choice. Blender axes: +x her left, +y front, z up, metres; the angle
a about the section's centre (0, cy(z)) has x = r cos a, y = cy + r sin a (front 90, her left 0, the back -90).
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
COLL, MAT = "KN_Clothes", "KN_Clothes"


def W(z_cm):
    """Pack height (cm above the sole) to world z (m)."""
    return z_cm / 100 - kl.SOLE


# --- numbers ------------------------------------------------------------------------------------------------------------
EASE, EASE_BACK = .005, .002                  # off the taut hull: the cloth in front; the bare back, where only the strap and bow lie [mine; skill 4-7 mm]
NA, Z_LO, Z_HI, DZS = 288, 1.245, 1.600, .004  # sections: every 1.25 degrees, every 4 mm [mine]
DZ = .005                                     # the shell's level rows [mine]
SMOOTH_K = 20                                 # harmonics kept round each row [mine; as the skirt]
SIDE_Y = .055                                 # the side edge's plane [pack: side views, red ends at y 5.3-5.8 cm at pack 137-143]
HEM_F, HEM_B, HEM_W = W(129.4), W(127.8), .017    # hem band: middle at the front and the back, width [pack: 128.5-130.3, 127.0-128.6]
BAND_T, BAND_GAP = .0025, .0008               # bands: folded thickness, inner face off the shell [mine]
COLLAR_W = ((W(150), .022), (W(157), .016), (W(158.5), .014))   # collar band width by height [pack: 2.2-2.7 on the chest, 1.3 at the nape]
# neckline (the collar band's middle), |x| cm at pack z, both sides [pack: front view, both bands averaged]
NECK = [(139.0, 0.0), (141, 2.15), (143, 3.35), (145, 4.35), (147, 5.1), (149, 5.6), (151, 5.95), (153, 6.1), (158, 6.1)]
# armhole and halter strap (the user, 2026-12-04, in game on 1.0.0.1: the red stuck out past the band at the neck, and the
# edge "needs to gracefully come up and around and follow the neck"). The red's outer edge leaves the side edge's top
# (pack 141) upright and rises in one S-curve (1 - smoothstep) to Z_JOIN, upright again; from there the red is a strap
# beside the collar band, STRAP_VIS of red showing outside it [mine; the source shows about the band's width], round the
# neck with the band, narrowing behind the neck until it is under the band (the nape stays white, as the pack's back
# view). Was 1.0.0.1: the pack's trace (141, 13.1) ... (156.9, 6.1), a point above where the band leaves the neckline.
Z_ARM_START, Z_JOIN_CM, STRAP_VIS = 141.0, 152.0, .013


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


ARM = arm_curve(13.1)                         # the side edge's top x is found below, and the curve redrawn from it
# the left panel's band below the V, on to the hem at her right: x cm at pack z [pack, moved 6 mm to the symmetric neckline]
WRAP = [(129.6, -9.0), (131.7, -7.25), (134.3, -4.3), (138.15, -1.0), (140.0, 1.35), (141.0, 2.15)]
SNUG_FROM, SNUG_TO = 1.47, 1.53                  # the shell goes over to the snug body and neck between these heights [mine]
RING_BACK, RING_FRONT = W(158.3), W(155.0)    # the strap's ring: its middle at the nape, and where it leaves the neckline [pack]
CORD_W = .0020                                # white cord radius [mine; pack: thin]
KNOT_Z, BOW_LOOP, BOW_DROOP = W(156.8), (.034, .012), -.45     # [pack: back view, knot at 156.6, loops +-3.4 cm, hanging]
TAIL_LOW = W(151.5)                           # tails end, tassels below to about 147 [pack]
CORD_R = .0022                                # red cord radius [mine; pack: a little thicker than the white]
BACK_END_Y = -.015                            # the back band's ends at the sides [pack: left view, white ends at y -1.5; back view, x 12.5]
EYELET_IN = .007                              # lacing holes in from the panel's side edge [mine]
LACE_FRONT = (137.3, 133.3, 129.3)            # eyelets on the panel's edge [pack: side views]
LACE_BACK = (134.0, 129.6)                    # where the back cords reach the side [pack: side and back views]
BACK_KNOT_Z, BACK_LOOP, BACK_TAIL_LOW = W(130.3), (.038, .018), 125.5   # [pack: back view, knot 130, loops to 127; tails to 125.5 so the tassels (to about 121) clear the fan]
SIDE_BOW_Y, SIDE_BOW_Z, SIDE_LOOP, SIDE_TAIL_LOW = .010, 127.0, (.026, .013), 122.0  # her left [pack: front and left views]

# --- the body and the neck ----------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
for ob in bpy.data.objects:
    if ob.name.endswith("_LOD1"):
        ob.hide_render = ob.hide_viewport = True
bpy.context.view_layer.update()
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
print(f"OUT neck field z {NF.Z[0]:.3f}..{NF.Z[-1]:.3f}")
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
_cy = np.array([cy_body(z) if z <= 1.50 else NF.cy_at(z) for z in ZS])
_bl = ml.smoothstep_array(1.47, 1.53, ZS)
_cy = np.array([(1 - b) * cy_body(min(z, 1.50)) + b * NF.cy_at(z) for z, b in zip(ZS, _bl)])
CY = np.polyval(np.polyfit(ZS, _cy, 3), ZS)
print("OUT centre cy: " + ", ".join(f"z {z:.2f} {1000 * c:.0f} mm" for z, c in zip(ZS[::15], CY[::15])))


def cy(z):
    return float(np.interp(z, ZS, CY))


# --- the taut shape round the torso -----------------------------------------------------------------------------------------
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


# each column is taut only where the cloth is: from the hem band's top edge (snug on the ribs) up to its own top edge
_nz = [(x / 100, W(z)) for z, x in NECK[:-2]] + [(.0612, W(158))]
_arm = [(x / 100, W(z)) for z, x in reversed(ARM)]


def _top_from(xs, zs):
    f_n, f_a = ml.pchip(_nz), ml.pchip(_arm)
    lim = np.array([min(f_n(abs(x)), f_a(abs(x)) if abs(x) > .0611 else 9.0) for x in xs])
    over = np.flatnonzero(zs > lim)
    return zs[over[0]] if len(over) else zs[-1]


VH = HH.copy()
for k in range(NA):
    a = ANG[k]
    if math.sin(a) < -.35:
        continue
    zt = _top_from(HH[:, k] * math.cos(a), ZS) + .010
    zb = HEM_B + (HEM_F - HEM_B) * (1 + math.sin(a)) / 2 + HEM_W / 2
    m = (ZS >= zb) & (ZS <= zt)
    if m.sum() >= 3:
        VH[m, k] = upper_hull(ZS[m], HH[m, k])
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


SH0 = SH.copy()
SH = np.array([smooth_row(r) for r in SH])
SHAPE = ml.fit_above(SH.T.copy()).T + (EASE_BACK + (EASE - EASE_BACK) * front_w)
# near the neck the cloth and the strap are held on the body by the strap: the snug surface (no hull over the shoulders)
SN = RAW.copy()
for i in range(len(ZS)):
    good = SN[i] > .01
    SN[i] = np.interp(np.arange(NA), np.flatnonzero(good), SN[i][good], period=NA)
SN = ml.fit_above(np.array([smooth_row(r) for r in SN]).T.copy()).T + EASE_BACK
w_neck = ml.smoothstep_array(SNUG_FROM, SNUG_TO, ZS)[:, None]
SHAPE = (1 - w_neck) * SHAPE + w_neck * SN
fr = (np.sin(ANG) > .3)
dif = (SHAPE - (EASE_BACK + (EASE - EASE_BACK) * front_w) - SH0)[ZS < SNUG_FROM]
print(f"OUT shape: smoothing moved the front out by median {1000 * np.median(dif[:, fr]):.1f} mm, max {1000 * dif[:, fr].max():.1f}")
for i in range(0, 0):
    k = 0
    print(f"DBG z {ZS[i]:.3f}: front push max {1000 * dif[i, k]:.1f} mm at {math.degrees(ANG[k]):.0f} deg; raw-hull {1000 * (SH0[i, k] - HH[i, k]):.1f}; "
          f"hull r {1000 * HH[i, k]:.0f}; front r(90) raw {1000 * RAW[i, NA // 4]:.0f} hh {1000 * HH[i, NA // 4]:.0f} vh {1000 * SH0[i, NA // 4]:.0f}")


def radius(a, z):
    i = float(np.interp(z, ZS, np.arange(len(ZS))))
    k = (a % (2 * math.pi)) / (2 * math.pi) * NA
    i0, k0 = min(int(i), len(ZS) - 2), int(k) % NA
    fi, fk = i - i0, k - int(k)
    return ((1 - fi) * ((1 - fk) * SHAPE[i0, k0] + fk * SHAPE[i0, (k0 + 1) % NA])
            + fi * ((1 - fk) * SHAPE[i0 + 1, k0] + fk * SHAPE[i0 + 1, (k0 + 1) % NA]))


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
    """q moved onto the shell along its section's ray, then `out` along the shell's normal; and that normal."""
    a = angle_of(q)
    n = normal(a, q.z)
    return at(a, q.z) + n * out, n


_SCAN = np.linspace(math.pi / 2, 0.0, 721)


def angle_at_x(x, z):
    """The front angle where the shell's x is `x` at height z: the first crossing going round from the front centre
    toward her left side, refined between scan steps. (Until 2026-12-04 a fixed-point iteration, which near the neck,
    where the section narrows, settled on the wrong angle: 5.2 cm for 8.3 at pack 151, the armhole's top rows.)"""
    s_ = math.copysign(1.0, x) if x else 1.0
    xs = np.array([radius(a, z) * math.cos(a) for a in _SCAN])
    k = int(np.argmax(xs >= abs(x))) if (xs >= abs(x)).any() else len(_SCAN) - 1
    if k == 0:
        a = float(_SCAN[0])
    else:
        a0, a1, x0, x1 = _SCAN[k - 1], _SCAN[k], xs[k - 1], xs[k]
        a = float(a0 + (a1 - a0) * (abs(x) - x0) / max(x1 - x0, 1e-12))
    return a if s_ > 0 else math.pi - a


# --- the shell's outline -------------------------------------------------------------------------------------------------
neck_z_of_x = ml.pchip([(x / 100, W(z)) for z, x in NECK[:-2]] + [(.0612, W(158))])      # x -> z, rising
neck_x_of_z = ml.pchip([(W(z), x / 100) for z, x in NECK])
arm_z_of_x = ml.pchip([(x / 100, W(z)) for z, x in reversed(ARM)])                         # x -> z, falling outwards
wrap_x_of_z = ml.pchip([(W(z), x / 100) for z, x in WRAP])


def hem_mid(a):
    return HEM_B + (HEM_F - HEM_B) * (1 + math.sin(a)) / 2


def side_angle(z):
    """The side edge: the plane y = SIDE_Y."""
    a = -.2
    for _ in range(40):
        a -= (at(a, z).y - SIDE_Y) / radius(a, z)
    return a


Z_V, Z_ARM0, Z_PEAK = W(NECK[0][0]), W(ARM[0][0]), W(ARM[-1][0])
ARM = arm_curve(100 * at(side_angle(Z_ARM0), Z_ARM0).x)               # the armhole starts where the side edge stops
arm_x_of_z = ml.pchip([(W(z), x / 100) for z, x in ARM])


def row_ends(z):
    """The row's angles on her left at height z: from the front centre or the neckline, to the side or the armhole."""
    a0 = math.pi / 2 if z <= Z_V else angle_at_x(neck_x_of_z(z), z)
    a1 = side_angle(z) if z <= Z_ARM0 else angle_at_x(arm_x_of_z(z), z)
    return a0, a1


DA = math.radians(1.25)


def row(z_of, a0, a1):
    n = max(1, int(math.ceil((a0 - a1) / DA)))
    return [at(a, z_of(a)) for a in np.linspace(a0, a1, n + 1)]


def angle_ladder(L, R, base_l, base_r):
    """Faces between two neighbouring rows (each from the front, angle falling), paired by angle."""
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


def shell_left():
    rows = [row(hem_mid, math.pi / 2, side_angle(hem_mid(side_angle(HEM_F))))]
    for z in np.arange(math.ceil((HEM_F + .002) / DZ) * DZ, Z_PEAK - .0025, DZ):
        rows.append(row(lambda a, z=z: z, *row_ends(z)))
    rows.append(row(lambda a: Z_PEAK, *row_ends(Z_PEAK)))       # a full top row: the strap goes on from it
    p = ml.Part()
    bases = []
    for r in rows:
        bases.append(len(p.verts))
        p.verts += r
    for k in range(len(rows) - 1):
        F = angle_ladder(rows[k], rows[k + 1], bases[k], bases[k + 1])
        p.faces += F
        p.tags += [1] * len(F)
    p.faces = [ml.orient(p.verts, f, normal(angle_of(p.verts[f[0]]), p.verts[f[0]].z)) for f in p.faces]
    return p, rows


print(f"OUT side edge at {math.degrees(side_angle(W(135))):.1f} deg (x {100 * at(side_angle(W(135)), W(135)).x:.1f} cm at pack 135, "
      f"{100 * at(side_angle(Z_ARM0), Z_ARM0).x:.1f} at its top)")
SL, SL_ROWS = shell_left()
SHELL, counts = ml.pair_welded(SL)
print(f"OUT shell: {len(SHELL.verts)} v, {len(SHELL.faces)} faces, {len(SL_ROWS)} rows; tidy {counts}")


# --- bands: a stadium section swept along a path on the shell -----------------------------------------------------------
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


def band_grid(path, width_of, lift_of, rows=6, arc=3):
    """grid[i][j]: the band's cross-section (meshlib.stadium) at each station, its inner face on the shell + gap."""
    grid = []
    for i, c in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = onto(c)[1]
        s = n.cross(t).normalized()
        row = []
        for d, h in ml.stadium(width_of(i, c), BAND_T, rows, arc):
            q, nq = onto(c + s * h, BAND_GAP + lift_of(i, c))
            row.append(q + nq * d)
        grid.append(row)
    return grid


def trim(grid, keep, at_start, square=False):
    """Each line along the band cut where keep() turns negative, at the start or the end; lines resampled evenly.
    square: every line cut where the inner face's middle line is (a square end, for an end hidden under another band)."""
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


# the collar strap's centre line: her right neckline up, the ring round the back of the neck, her left neckline down, the wrap
def neckline_pt(side, z):
    x = side * neck_x_of_z(z)
    return at(angle_at_x(x, z), z)


def ring_z(a, y_front):
    """The ring's plane: RING_BACK at the nape, RING_FRONT where it leaves the neckline (y there = y_front)."""
    z = RING_BACK
    yb = at(-math.pi / 2, RING_BACK).y
    for _ in range(20):
        y = at(a, z).y
        z = RING_BACK + (RING_FRONT - RING_BACK) * (y - yb) / (y_front - yb)
    return z


J_FRONT = neckline_pt(1, RING_FRONT)
a_jl = angle_of(J_FRONT)                              # where the ring meets her left neckline (her right: mirror)
ring = [at(a, ring_z(a, J_FRONT.y)) for a in np.linspace(math.pi - a_jl, 2 * math.pi + a_jl, 140)]
up_right = [neckline_pt(-1, z) for z in np.linspace(W(138.2), RING_FRONT, 60)]
down_left = [neckline_pt(1, z) for z in np.linspace(RING_FRONT, W(141), 40)]
wrap = []
for z in np.linspace(W(141), W(128.6), 60):
    x = wrap_x_of_z(z) if z < W(141) else neck_x_of_z(z)
    wrap.append(at(angle_at_x(x, z), z))
raw = up_right + ring[1:-1] + down_left + wrap[1:]
CL = smooth_path(resample(raw, .002), 30)
idx_v = int(np.argmin([(q - at(math.pi / 2, W(139))).length + (0 if i > len(CL) / 2 else 9) for i, q in enumerate(CL)]))


def collar_w(i, c):
    return float(np.interp(c.z, [z for z, _ in COLLAR_W], [w for _, w in COLLAR_W]))


def collar_lift(i, c):
    """The left band rides over the right band's end near the V."""
    if i < len(CL) / 2:
        return 0.0
    d = math.hypot(c.x, c.z - W(139))
    return (BAND_T + .0006) * (1 - ml.smoothstep(.030, .050, d))


G = band_grid(CL, collar_w, collar_lift)
G = trim(G, lambda q, i: wrap_x_of_z(q.z) - q.x if (q.z < W(141) and i < len(G) / 2) else 1.0, at_start=True, square=True)     # her right band's end, under the left band's middle
G = trim(G, lambda q, i: q.z - (hem_mid(angle_of(q)) + HEM_W / 2 + .0004) if i > len(G) / 2 else 1.0, at_start=False)  # the left band's end, on the hem band's top edge
BANDS = ml.outward(ml.strip_part(G, tag=2))


# the halter strap: the shell's red on from its top row (Z_JOIN) up her right neckline, round the neck beside the band
# and down her left neckline to the left top row, one cloth layer on the shell's surface; its inner edge is the band's
# middle line (under the band), its outer edge STRAP_VIS outside the band, narrowing to under the band behind the neck.
# Across, it has as many points as the shell's top row, and its first and last rows are those rows (welded).
def strap_part(shell, top_row_left):
    m = len(top_row_left)
    ends = [(Vector((-q.x, q.y, q.z))) for q in top_row_left], list(top_row_left)
    zj = Z_PEAK
    iR = next(i for i in range(1, len(CL)) if CL[i - 1].z < zj <= CL[i].z and CL[i].x < 0)
    iL = next(i for i in range(len(CL) - 1, 0, -1) if CL[i].z <= zj < CL[i - 1].z and CL[i].x > 0)
    path = [neckline_pt(-1, zj)] + CL[iR:iL] + [neckline_pt(1, zj)]
    w0 = sum(((a - b).length for a, b in zip(ends[1], ends[1][1:])))           # the top row's width over the surface
    rows = []
    for i, c in enumerate(path):
        if i == 0:
            rows.append(ends[0])
            continue
        if i == len(path) - 1:
            rows.append(ends[1])
            continue
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = onto(c)[1]
        out_dir = -n.cross(t).normalized()                                    # away from the V; below the ring at the back
        a = angle_of(c)
        # near the shell the rows lie level, as its top row does, turning square to the band over 40 mm: square rows over
        # the sloping shoulder dipped under the level row and folded into it (36 crossings, 2026-12-04)
        d_end = min(i, len(path) - 1 - i) and min((c - path[0]).length, (c - path[-1]).length)
        side = 1.0 if c.x > 0 else -1.0
        level = (at(a - side * .01, c.z) - at(a + side * .01, c.z)).normalized()       # along the row, away from the V
        if level.dot(out_dir) < 0:
            level = -level
        out_dir = level.lerp(out_dir, ml.smoothstep(0.0, .040, d_end)).normalized()
        behind = ml.smoothstep(0.0, -0.75, math.sin(a))                       # 0 at the sides of the neck, 1 well behind it
        hb = collar_half(c.z)
        w_full = hb + STRAP_VIS
        d_join = min((c - path[0]).length, (c - path[-1]).length)
        w = w0 + (w_full - w0) * ml.smoothstep(0.0, .025, d_join)             # from the top row's width to the strap's
        w = w * (1 - behind) + (hb - .002) * behind
        rows.append([onto(c + out_dir * (w * k / (m - 1)))[0] for k in range(m)])
    part = ml.Part()
    base = len(shell.verts)
    for r in rows[1:-1]:
        part.verts += r
    index = {}
    kd_v = [shell.verts[k] for k in range(len(shell.verts))]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(kd_v))
    for k, q in enumerate(kd_v):
        kd.insert(q, k)
    kd.balance()

    def vid(i, k):
        if i == 0 or i == len(rows) - 1:
            co, j, dist = kd.find(rows[i][k])
            assert dist < 1e-6, f"strap end row {i} point {k} is {1000 * dist:.3f} mm off the shell's top row"
            return j
        return base + (i - 1) * m + k
    faces = []
    for i in range(len(rows) - 1):
        for k in range(m - 1):
            f = (vid(i, k), vid(i, k + 1), vid(i + 1, k + 1), vid(i + 1, k))
            faces.append(f)
    allv = shell.verts + part.verts
    for f in faces:
        q = allv[f[0]]
        shell.faces.append(ml.orient(allv, f, onto(q)[1]))
        shell.tags.append(1)
    shell.verts += part.verts
    vis = [(rows[i][-1] - rows[i][0]).length for i in range(len(rows))]
    print(f"OUT strap: {len(rows)} rows of {m}, {len(faces)} faces; width at the join {1000 * w0:.1f} mm, "
          f"widest {1000 * max(vis):.1f}, narrowest {1000 * min(vis):.1f}")
    return shell


SHELL = strap_part(SHELL, SL_ROWS[-1])


# the hem band: round the ribs, open at each side between the panel's edge and the back band's end, each section a
# straight line from edge to edge clear of the shell
def angle_at_y(y, z, a):
    for _ in range(40):
        a -= (at(a, z).y - y) / (radius(a, z) * max(math.cos(a), .2))
    return a


def hem_band(a0, a1, n):
    secs = ml.stadium(HEM_W, BAND_T, 6, 3)
    angs = np.linspace(a0, a1, n)
    lines = []
    for a in angs:
        zm = hem_mid(a)
        z0, z1 = zm - HEM_W / 2, zm + HEM_W / 2
        r0, r1 = radius(a, z0), radius(a, z1)
        short = max(radius(a, z) - (r0 + (r1 - r0) * (z - z0) / HEM_W) for z in np.linspace(z0, z1, 9))
        lines.append((r0 + max(short, 0) + BAND_GAP, r1 + max(short, 0) + BAND_GAP))
    lines = np.array(lines)
    for _ in range(3):
        pad = np.vstack([lines[:1], lines, lines[-1:]])
        lines = np.maximum(lines, (pad[:-2] + pad[1:-1] + pad[2:]) / 3)
    grid = []
    for a, (r0, r1) in zip(angs, lines):
        zm = hem_mid(a)
        rad = Vector((math.cos(a), math.sin(a), 0))
        nrm = Vector((math.cos(a), math.sin(a), -(r1 - r0) / HEM_W)).normalized()
        row = []
        for d, h in secs:
            rr = r0 + (r1 - r0) * (h + HEM_W / 2) / HEM_W
            row.append(Vector((0, cy(zm + h), zm + h)) + rad * rr + nrm * d)
        grid.append(row)
    return ml.outward(ml.strip_part(grid, tag=3))


A_BAND_F = angle_at_y(SIDE_Y, HEM_F, .3)              # the front band ends with the panel's side edge
A_BAND_B = angle_at_y(BACK_END_Y, HEM_B, -.3)         # the back band's ends
BANDS.extend(hem_band(A_BAND_F, math.pi - A_BAND_F, 200))
BANDS.extend(hem_band(A_BAND_B, -math.pi - A_BAND_B, 160))
print(f"OUT hem band: front {math.degrees(A_BAND_F):.1f}..{180 - math.degrees(A_BAND_F):.1f} deg, back ends at "
      f"{math.degrees(A_BAND_B):.1f} deg; side gap {100 * (at(A_BAND_F, HEM_F) - at(A_BAND_B, HEM_B)).length:.1f} cm")

# --- since 2026-12-04 the top and its bands are a Marvelous Designer drape (tools/kunoichi_md_top.py,
# tools/import_kunoichi_md_top.py): --cords-only lays the bow and the cords again on it and keeps KN_Top and KN_TopBands.
# Each laid point is lifted off the drape's surfaces where it would come nearer than a cord's radius + CORD_CLEAR, and
# the eyelets sit EYELET_IN in from the drape's own side edges.
CORDS_ONLY = "--cords-only" in ARGS
CORD_CLEAR = .0020                                    # [mine: 0.8 mm left the back knot and the side tie through the bands, 42 and 16 pairs]
if CORDS_ONLY:
    _dv, _df = [], []
    for _n in ("KN_Top", "KN_TopBands"):
        _o = bpy.data.objects[_n]
        _b = len(_dv)
        _dv += [_o.matrix_world @ v.co for v in _o.data.vertices]
        _df += [tuple(i + _b for i in p.vertices) for p in _o.data.polygons]
    DRAPE = BVHTree.FromPolygons(_dv, _df)
    _onto_shell = onto

    def onto(q, out=0.0):  # noqa: F811 - the drape's version
        p, n = _onto_shell(q, out)
        if out <= 0:
            return p, n
        hit = DRAPE.find_nearest(p, .03)
        if hit[0] is not None:
            s = (p - hit[0]).dot(hit[1])
            need = CORD_R + CORD_CLEAR - s
            if need > 0:
                p = p + n * need
        return p, n

    import bmesh as _bm
    _top = bpy.data.objects["KN_Top"]
    _b = _bm.new()
    _b.from_mesh(_top.data)
    _TV = np.array([tuple(_top.matrix_world @ v.co) for v in _top.data.vertices])
    _SIDE = np.array([_TV[v.index] for v in _b.verts if v.is_boundary and abs(_TV[v.index][0]) > .09
                      and .03 < _TV[v.index][1] < .09 and 1.29 < _TV[v.index][2] < 1.38])
    _b.free()


# --- the nape bow -----------------------------------------------------------------------------------------------------------
def place(q, lift):
    p, n = onto(q, BAND_GAP + CORD_W * 1.05 + lift)
    return p, n


knot, n_k = onto(at(-math.pi / 2, KNOT_Z), BAND_GAP + CORD_W * 1.9 + .0004)
tails = []
for s in (1, -1):
    pts = []
    for t in np.linspace(0, 1, 24):
        z = KNOT_Z - .003 + (TAIL_LOW - KNOT_Z + .003) * t
        x = s * (.003 + .007 * math.sin(t * math.pi / 2))
        pts.append(onto(Vector((x, at(-math.pi / 2, z).y, z)), BAND_GAP + CORD_W * 1.05)[0])
    tails.append(pts)
BOW = kl.bow(knot, n_k, Vector((1, 0, 0)), CORD_W, loop=BOW_LOOP, rise=BOW_DROOP, lift=.0010, tails=tails,
             tassel_scale=.75, tag=4, sides=8, place=place)


# --- the red cords: side lacing, two cords across the back to a bow, and a bow at her left side ---------------------------
CORD_OUT = BAND_GAP + BAND_T + CORD_R + .0005        # cords lie over the bands' height everywhere, so they clear them


def lay(keys, over=(), out=CORD_OUT, step=.002):
    """A cord through the key points, laid on the shell `out` off it, riding over the cords in `over` where it crosses them."""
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


def eyelet(z, s=1):
    """A lacing hole on the panel, EYELET_IN from its side edge (painted; the cord ends on it). s: 1 her left, -1 her
    right (the drape only: the 1.0.0.1 shell's right side is the left's mirror)."""
    if CORDS_ONLY:                                   # on the drape: that side edge's point at z, EYELET_IN forward
        e = _SIDE[(_SIDE[:, 0] * s > 0)]
        b = e[np.argmin(np.abs(e[:, 2] - z))]
        d = np.linalg.norm(_TV - b, axis=1)
        ring = (d > EYELET_IN - .0015) & (d < EYELET_IN + .0015)
        lvl = ring & (np.abs(_TV[:, 2] - z) < .004)     # level with its height: the most forward alone slid 1.1 cm down on her right
        c = _TV[lvl if lvl.any() else ring]
        return Vector(c[np.argmax(c[:, 1])])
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

upper_back = lay(back_run(W(LACE_BACK[0]), BACK_KNOT_Z)[::-1])                  # knot -> side
lower_back = lay(back_run(W(LACE_BACK[1]), BACK_KNOT_Z)[::-1])
upper_lace = lay([B_HI, F3])                                                      # back, high -> front, low
lower_lace = lay([B_LO, F2], over=[upper_lace])                                   # back, low -> front, middle: over the first
top_lace = lay([F1, B_HI], over=[upper_lace, upper_back])
tie = lay([F3, side_knot], over=[lower_lace])                                     # her left only: on down to the side bow

CL_LEFT = ml.Part()
for path in (lower_back + lower_lace[1:], top_lace):
    CL_LEFT.extend(cord_part(path))
CORDS = ml.Part()
CORDS.extend(CL_LEFT)
if CORDS_ONLY:     # her right laid on its own panel's edge: the drape isn't symmetric (mirrored, its eyelets stood 2.7-4.8 mm off)
    def _m(q):
        return Vector((-q.x, q.y, q.z))
    R1, R2, R3 = (eyelet(W(z), -1) for z in LACE_FRONT)
    r_upper_back = lay([_m(q) for q in back_run(W(LACE_BACK[0]), BACK_KNOT_Z)[::-1]])
    r_lower_back = lay([_m(q) for q in back_run(W(LACE_BACK[1]), BACK_KNOT_Z)[::-1]])
    r_upper_lace = lay([_m(B_HI), R3])
    r_lower_lace = lay([_m(B_LO), R2], over=[r_upper_lace])
    r_top_lace = lay([R1, _m(B_HI)], over=[r_upper_lace, r_upper_back])
    for path in (r_lower_back + r_lower_lace[1:], r_top_lace, r_upper_back + r_upper_lace[1:]):
        CORDS.extend(cord_part(path))                                             # her right: the upper cord ends at the low eyelet
    EYES = [F1, F2, F3, R1, R2, R3]
else:
    CORDS.extend(CL_LEFT.mirrored())
    CORDS.extend(cord_part(upper_back + upper_lace[1:]).mirrored())               # her right: the upper cord ends at the low eyelet
    EYES = [F1, F2, F3] + [Vector((-q.x, q.y, q.z)) for q in (F1, F2, F3)]
# her left: on down to the side bow, one cord. It turns back at the low eyelet (from the back to the eyelet and back to
# the side bow), so the tube's inside of that hairpin dips into the panel at the eyelet: 8 pairs, read as the cord
# threading the painted eyelet. Rounding the turn made it 12.
CORDS.extend(cord_part(upper_back + upper_lace[1:] + tie[1:]))                                                  # her left: on down to the side bow, one cord

bk, bn = onto(at(-math.pi / 2, BACK_KNOT_Z), CORD_OUT + CORD_R * .9)
b_tails = []
for s in (1, -1):
    b_tails.append([onto(Vector((s * (.004 + .006 * math.sin(t * math.pi / 2)), at(-math.pi / 2, z).y, z)), CORD_OUT)[0]
                    for t, z in zip(np.linspace(0, 1, 30), np.linspace(BACK_KNOT_Z - .004, W(BACK_TAIL_LOW), 30))])
CORDS.extend(kl.bow(bk, bn, Vector((1, 0, 0)), CORD_R, loop=BACK_LOOP, rise=-.30, lift=.0012, tails=b_tails,
                    tassel_scale=.9, tag=5, sides=8, place=lambda q, lf: onto(q, CORD_OUT + lf)))
def clear_body(q, off):
    """q, or where it would be inside the body, on the body `off` out along the ray from the section's axis (the hip
    widens below the waist: a plumb tail lies on it there)."""
    c = Vector((0, cy(q.z), q.z))
    d = Vector((q.x - c.x, q.y - c.y, 0))
    h = BT.ray_cast(c + d.normalized() * .35, -d.normalized(), .35)
    if h[0] is not None and d.length < (h[0] - c).length + off:
        return h[0] + d.normalized() * off
    return q


sn = onto(side_knot)[1]
s_tails = []
for s in (1, -1):                                       # hang plumb from the knot, a little apart
    s_tails.append([clear_body(side_knot + Vector((0, s * (.003 + .005 * math.sin(t * math.pi / 2)), -(.004 + (side_knot.z - W(SIDE_TAIL_LOW)) * t)))
                               + sn * (.001 * t), CORD_R + .0015) for t in np.linspace(0, 1, 30)])
s_down = [(clear_body(tl[-1] - Vector((0, 0, .045)), .0085) - tl[-1]).normalized() for tl in s_tails]
CORDS.extend(kl.bow(side_knot, sn, Vector((0, 1, 0)), CORD_R, loop=SIDE_LOOP, rise=-.25, lift=.0012, tails=s_tails,
                    tassel_down=s_down, tassel_scale=.85, tag=5, sides=8, place=lambda q, lf: onto(q, CORD_OUT + lf)))
print(f"OUT lacing: eyelets at z {', '.join(f'{100 * (q.z + kl.SOLE):.1f}' for q in (F1, F2, F3))}, x {100 * F1.x:.1f} y {100 * F1.y:.1f}; "
      f"back points y {100 * B_HI.y:.1f}; side bow knot x {100 * side_knot.x:.1f} y {100 * side_knot.y:.1f}")

# --- objects ----------------------------------------------------------------------------------------------------------------
objs = {}
for name, part in (("KN_Top", SHELL), ("KN_TopBands", BANDS), ("KN_TopBow", BOW), ("KN_TopCords", CORDS)):
    if CORDS_ONLY and name in ("KN_Top", "KN_TopBands"):
        objs[name] = bpy.data.objects[name]          # the drape, kept
        continue
    ml.tidy(part)
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    if CORDS_ONLY:                                   # skinned later; keep it on the rig as the drape is
        o.parent = rig
        o.modifiers.new("Armature", "ARMATURE").object = rig
    objs[name] = o
    print(f"OUT {name}: {len(part.verts)} v, {tris} tris")
    if name == "KN_TopCords":                        # the eyelets, for texture_kunoichi.py: her left's and their mirror
        eyes = EYES
        o["KN_Eyelets"] = [c for q in eyes for c in q]
        if CORDS_ONLY:
            print("OUT eyelets off the drape (mm): " + ", ".join(f"{1000 * DRAPE.find_nearest(q)[3]:.1f}" for q in eyes))

# --- checks -----------------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
for other in ("KN_Skirt", "KN_Belt"):
    if other in bpy.data.objects:
        meshes[other] = ml.world_mesh(bpy.data.objects[other], True)
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}")
if CORDS_ONLY:                                       # where the drape's pairs are, by the centimetre
    for (pa, pb) in [k for k in pairs if "KN_Top" in k or "KN_TopBands" in k]:
        Va, Fa = meshes[pa]
        Vb, Fb = meshes[pb]
        ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
        tb = BVHTree.FromPolygons(Vb, Fb, all_triangles=True)
        spots = {}
        for i, _j in ta.overlap(tb):
            c = sum((Vector(Va[k]) for k in Fa[i]), Vector()) / len(Fa[i])
            key = tuple(int(round(100 * x)) for x in c)
            spots[key] = spots.get(key, 0) + 1
            if "--detail" in ARGS:
                cb = sum((Vector(Vb[k]) for k in Fb[_j]), Vector()) / 3
                h = ta.find_nearest(cb)
                print(f"OUT     {pb} tri at {[round(100 * x, 2) for x in cb]} off {1000 * (cb - h[0]).dot(h[1]):.1f} mm")
        print(f"OUT   {pa} x {pb} at (cm): " + ", ".join(f"{k}: {n}" for k, n in sorted(spots.items(), key=lambda t: -t[1])[:8]))
for n, o in objs.items():
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    off = ml.skin_offsets(V, BT)
    neck_in = sum(1 for v in V if v.z > 1.50 and NF.clearance(v) < 0)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}; "
          f"under the skin {int((off < 0).sum())}; inside the largest neck {neck_in}")
sv = np.array([tuple(v.co) for v in objs["KN_Top"].data.vertices])
so = ml.skin_offsets([Vector(v) for v in sv], BT)
for lab, (zl, zh) in (("under the bust", (1.30, 1.34)), ("bust", (1.35, 1.39)), ("upper chest", (1.43, 1.49))):
    m = (sv[:, 2] > zl) & (sv[:, 2] < zh)
    print(f"OUT shell off the skin, {lab}: min {so[m].min():.1f} mm, median {np.median(so[m]):.1f}, max {so[m].max():.1f}")
print(f"OUT collar strap: {len(CL)} stations, {2 * len(CL) / 1000:.2f} m; V station {idx_v}")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
