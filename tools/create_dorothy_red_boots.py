"""Dorothy's Red Boots: glossy cherry-red patent pull-on boots with a block heel, for HUM_F (camp shoes,
projects/dorothy-red-boots). A second pair beside the lace-up boots (tools/create_dorothy_boots.py), which
stay as they are.

References, in projects/dorothy-red-boots/art/source/reference/:
- red-boots-photo.png sets the height (the user's choice, 2026-11-20, over the sheet's about 0.24 m). Her
  shin and the boot's shaft lie on one line, so a ratio along it survives the foreshortening: on the near
  leg, knee to collar is 0.44 of knee to ground (137 / 310 px). With HUM_F's knee joint at z 0.563 the
  collar is at 0.294 if the heels lift her knee about 4.5 cm, 0.314 if they don't; the far leg reads
  0.27-0.29, but its shin is angled. COLLAR_Z 0.300, level, as both images show it.
- red-boots-turnaround.png gives the profile. Read on 7x crops of its two side views (sheet px, about
  3.9 mm/px for a 26 cm boot): 67 px long; the back line plumb from the collar to the ground; a block heel
  13-14 px tall and about 17 px long with a plumb breast; the sole on the ground from 15 px ahead of the
  heel breast; a straight vamp line at about 43 deg from the instep down to an almond toe; a thin sole.
  The photo's heel reads 0.20 of the boot's height over the ground, the sheet's 0.22. No laces, straps or
  zip are visible in either.

Method, as the lace-up boots (references/modelling.md). The flat foot is hidden in game (the boots mask
`feet`, the body below z 0.095-0.100), and the stockings are footless, ending at z 0.088 inside the shaft,
so the boot is shaped as a boot rather than around the foot. The upper is a solid: a smooth union of a shaft
and a foot box, cut at the insole line. Rings perpendicular to a spine (upright through the shaft, an arc
through the ankle, the foot line, a fan over the toe) find its surface by ray marching. The shaft is a
tube: its section at each height is the hull of the leg's sections from there up to the collar, each
offset by shaft_off and pulled in by TAPER per metre below it, so it narrows only a little toward the ankle
(the photo's shaft is nearly straight) instead of following the leg in. The sole is a thin profile swept
round the upper's footprint. The heel is a block under the heel seat, tapered in width, its back and breast
plumb, with a black top-lift.

Objects (collection DOR_RedBoots), each holding both boots (left, then right):
  DOR_RedBootUpper  shaft, heel counter, vamp, toe; the collar rolled and turned in (Leather_Primary)
  DOR_RedBootSole   sole and footbed (Leather_Secondary), block heel and the sole's edge above it covered
                    in the upper's red (Leather_Primary), a black top-lift (Leather_Secondary); DOR_Region
                    tags them (REGIONS)

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_red_boots.py -- [--save] [--freeze-stocking] [--landmarks=<json>]

The stocking the shaft is shaped from is frozen in projects/dorothy-red-boots/art/source/
stocking-under-boots.json (the v2 stocking, 2026-11-20), so a rebuilt stocking doesn't move these boots;
--freeze-stocking rewrites it from the live mesh. Clearances are reported against the live DOR_Stockings.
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
FREEZE_STOCKING = "--freeze-stocking" in ARGS
LANDMARKS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--landmarks=")), None)
STOCK_FILE = ROOT / "projects/dorothy-red-boots/art/source/stocking-under-boots.json"
STOCK_Z_MIN_BELOW = 0.45          # keep stocking triangles that reach below this (the collar is at 0.30)
MM = 0.001
COLL = "DOR_RedBoots"
PIECES = ("DOR_RedBootUpper", "DOR_RedBootSole")
Z_BODY = 0.095                    # the body's feet region ends at 0.095-0.100
FOOT_TOE_Y, FOOT_HEEL_Y = 0.146, -0.103     # the bare HUM_F foot's extremes (for the report)

# ------------------------------------------------------------------------------- heights and the sole line
COLLAR_Z = 0.300
HEEL_H = 0.060                    # the heel seat's underside: the block's height [sheet 5.1-5.5 cm, photo ~6.9]
HEEL_BREAST_Y = -0.034            # the heel's front face (sheet: 17 px of block behind it)
# The sole's underside: flat under the heel seat, a short shank, on the ground from y 0.040 (sheet: 15 px
# ahead of the breast), toe spring from 0.105 [mine].
ZB_CTRL = ((-0.14, HEEL_H), (HEEL_BREAST_Y, HEEL_H), (-0.025, 0.0565), (-0.010, 0.0465), (0.005, 0.032),
           (0.018, 0.0145), (0.030, 0.0035), (0.040, 0.0), (0.105, 0.0), (0.125, 0.003), (0.145, 0.007),
           (0.170, 0.012))
SOLE_T_CTRL = ((HEEL_BREAST_Y, 0.006), (0.030, 0.008))    # 6 mm under the heel seat, 8 mm forefoot [mine]
# The sole's edge, outward from the upper's footprint: a rounded top, a plumb wall, a bevel underneath.
EDGE_OUT, EDGE_R, EDGE_BEV = 1.5 * MM, 1.0 * MM, 1.2 * MM
SOLE_INNER, SOLE_GAP = 2.0 * MM, 0.3 * MM
TOE_ARC, HEEL_ARC = 0.030, 0.030  # the ends swept along the outline; between them, stations by y
STATION_Y, STATION_ARC = 0.004, 0.003
ACROSS = 8                       # columns across the footbed and the underside
# The block heel: its top just under the sole and flush with the sole's wall (HEEL_INSET 0.3 mm inside it),
# so the heel runs on from the upper as the sheet's side views show it, with no black band between. Its
# width tapers to HEEL_TAPER_X at the ground (sheet back view), the back and breast stay plumb (side views).
# The sole's edge behind the breast is red with the heel; the top-lift, the lowest TOPLIFT_H, is black
# (sheet bottom view: black soles and heel tips).
HEEL_INSET, HEEL_GAP, HEEL_TAPER_X = -(EDGE_OUT - 0.3 * MM), 0.25 * MM, 0.82
TOPLIFT_H, HEEL_BEV, HEEL_N = 6 * MM, 1.0 * MM, 64
HEEL_LEVELS = (1.0, 0.75, 0.5, 0.25)      # side rings, as fractions of the height above the top-lift

# ------------------------------------------------------------------------------- collar
# A plain cut edge: a small rolled top and a lining turned in COLLAR_FACING deep [mine].
COLLAR_T, COLLAR_FACING = 2.4 * MM, 0.015
ROLL = ((0.2 * MM, 1.0 * MM), (-1.2 * MM, 1.6 * MM), (-COLLAR_T, 1.0 * MM))   # out, up from the top line
N_COLLAR_MID = 1                 # rows between the top shaft ring and the collar line
Z_SPINE_TOP = COLLAR_Z - 0.008
Z_ARC = 0.155                    # the shaft rings run down to here; an arc through the ankle meets the foot line

# ------------------------------------------------------------------------------- foot box
# An upright rounded box per y (centre XC, half-width A, top ZT), widest HW above the insole, rounded off
# behind Y_HC and ahead of Y_TC. ZT reads the sheet's vamp line (z over the ground at y, both side views
# averaged): 0.118 at 0.045, 0.095 at 0.070, 0.075 at 0.100, 0.056 at 0.130; the almond toe ends at 0.155
# about 2 cm over the ground. The sheet's vamp leaves the shaft at (0.024, 0.152), but HUM_F's shaft front
# stands about 3 cm further back, and a box top held up to there stood out as a hump on the instep (v1,
# 2026-11-20). So the vamp runs on as one straight line at the sheet's 43 deg (slope -0.93) back into the
# shaft, and the smooth union turns the corner into a concave instep; the line's knee, at y -0.035, lies
# inside the shaft. Ahead of the shaft the top line only straightens or flattens toward the toe, never bends
# down, so nothing bulges. Ball width 8.7 cm [mine]; centre line as the lace-up boots'.
XC_CTRL = ((-0.10, 0.0975), (0.000, 0.1005), (0.080, 0.1040), (0.150, 0.1010))
A_CTRL = ((-0.11, 0.0300), (-0.06, 0.0320), (-0.02, 0.0340), (0.02, 0.0380), (0.05, 0.0415),
          (0.08, 0.0435), (0.10, 0.0430), (0.12, 0.0410))
ZT_CTRL = ((-0.11, 0.150), (-0.065, 0.178), (-0.035, 0.192), (0.000, 0.160), (0.045, 0.118), (0.070, 0.095),
           (0.100, 0.075), (0.125, 0.060), (0.140, 0.053))
Y_FOOT_BACK, Y_HC, Y_TC, Y_TIP = -0.100, -0.060, 0.112, 0.156
PT, PT_H = 1.3, 0.7              # toe rounding in plan and height (1 elliptic; above 1 pointier): almond
HW, HB, NT, NB = 5 * MM, 8 * MM, 2.3, 4.0
FOOT_TOP = max(z for _, z in ZT_CTRL)
K_FILLET = 0.022                 # smooth-union radius between shaft and foot (the instep)
DROP = 0.012                     # the sampled solid runs this far below the insole line before its own cut

# ------------------------------------------------------------------------------- shaft
SHAFT_Z = [round(0.100 + 0.005 * i, 3) for i in range(45)]       # 0.100 .. 0.320 (the stocking ends at 0.087)
ANG = 360
TAPER = 0.15                     # how fast the tube may narrow going down (m per m) [mine]
BULGE_BACK, BULGE_SIDE = 8 * MM, 2 * MM     # the heel counter, behind and beside the ankle below z 0.12


def shaft_off(z):
    """How far the shaft stands off the stocking: 6 mm at the ankle, 11 mm at the collar [mine; the photo's
    shaft stands clear of the leg all round]."""
    return 6 * MM + 5 * MM * ml.smoothstep(0.12, COLLAR_Z, z)


SPINE_FRONT_GAP = 0.028          # shaft spine this far behind the shaft front at Z_ARC
COLS, NR = 64, 256
RING_STEP_SHAFT, RING_STEP_FOOT, RING_STEP_ARC_OUT = 0.012, 0.011, 0.010
TOE_AXIS_DROP = 0.015            # the toe rings' hinge line lies this far under the insole line at Y_TC
TOE_STEP = 0.009

REGIONS = dict(none=0, edge=1, under=2, footbed=3, heel=4, toplift=5, lining=6)
SOLE_BANDS = ["edge"] * 5      # sole_profile's spans: the ledge, the rounded top (2), the wall, the bevel

z_b = ml.pchip(ZB_CTRL)
sole_t = ml.pchip(SOLE_T_CTRL)
XC, AW, ZT = ml.pchip(XC_CTRL), ml.pchip(A_CTRL), ml.pchip(ZT_CTRL)


def z_i(y):
    """The insole line: the sole's top, the upper's bottom edge."""
    return z_b(y) + sole_t(y)


# =============================================================================== scene data
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
live_stock = bpy.data.objects.get("DOR_Stockings")
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")


def lower_leg(V, T):
    keep = [t for t in T if min(V[i].z for i in t) < STOCK_Z_MIN_BELOW]
    used = sorted({i for t in keep for i in t})
    new = {old: k for k, old in enumerate(used)}
    return [V[i] for i in used], [tuple(new[i] for i in t) for t in keep]


BODY_V, BODY_T = ml.world_mesh(body, triangles=True)
if FREEZE_STOCKING:
    fv, ft = lower_leg(*ml.world_mesh(live_stock, triangles=True))
    STOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    STOCK_FILE.write_text(json.dumps({
        "source": "DOR_Stockings (v2), world space, triangles reaching below z %.2f" % STOCK_Z_MIN_BELOW,
        "verts": [[round(float(c), 6) for c in v] for v in fv], "tris": [list(t) for t in ft]}) + "\n",
        encoding="utf-8")
    print(f"OUT froze {len(ft)} stocking triangles into {STOCK_FILE}")
_frozen = json.loads(STOCK_FILE.read_text(encoding="utf-8"))
STOCK_V = [Vector(v) for v in _frozen["verts"]]
STOCK_T = [tuple(t) for t in _frozen["tris"]]
LIVE_V, LIVE_T = lower_leg(*ml.world_mesh(live_stock, triangles=True)) if live_stock else (STOCK_V, STOCK_T)
_col = body.data.color_attributes[0]
_g = np.zeros(len(BODY_V))
for loop in body.data.loops:                        # BYTE_COLOR reads back ~151 for the vanilla code 150
    _g[loop.vertex_index] = _col.data[loop.index].color[1] * 255
BODY_FEET = np.abs(_g - 150.5) < 2.5


def local(v, side):
    return Vector((v.x * side, v.y, v.z))


def side_data(side):
    """This leg's stocking and body in side-local coordinates (x mirrored for the right leg)."""
    sv = [local(v, side) for v in STOCK_V]
    st = [t for t in STOCK_T if all(sv[i].x > 0.02 for i in t)]
    bv = [local(v, side) for v in BODY_V]
    bt = [t for t in BODY_T if all(bv[i].x > 0.02 for i in t) and all(bv[i].z < 0.45 for i in t)]
    visible_bt = [t for t in bt if not all(BODY_FEET[i] for i in t)]
    lv = [local(v, side) for v in LIVE_V]
    live = [t for t in LIVE_T if all(lv[i].x > 0.02 for i in t)]
    return dict(stock=BVHTree.FromPolygons(sv, st, all_triangles=True),
                live_stock=BVHTree.FromPolygons(lv, live, all_triangles=True),
                vis_body=BVHTree.FromPolygons(bv, visible_bt, all_triangles=True))


# =============================================================================== the solid
class Solid:
    def __init__(self, data):
        # the stocking's convex section at each height, about its centroid
        cs, polys = [], []
        for z in SHAFT_Z:
            o = (0.0975, -0.058)
            for _ in range(2):
                pts = []
                for k in range(ANG):
                    a = math.tau * k / ANG
                    hit, _, _, _ = data["stock"].ray_cast(Vector((o[0], o[1], z)),
                                                          Vector((math.cos(a), math.sin(a), 0.0)), 0.25)
                    if hit is not None:
                        pts.append((round(hit.x, 6), round(hit.y, 6)))
                hull = ml.hull2d(pts)
                o = ml.poly_centroid(hull)
            cs.append(o)
            polys.append([ml.ray_poly(o, (math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG)), hull)
                          for k in range(ANG)])
        # the tube: at each height the hull of the offset sections from there up to the collar, each pulled
        # in by TAPER per metre it lies above
        self.c, self.r = [], []
        top = max(i for i, z in enumerate(SHAFT_Z) if z <= COLLAR_Z + 0.005)
        for i, z in enumerate(SHAFT_Z):
            pts = []
            for j in range(i, max(top, i) + 1):
                zj = SHAFT_Z[j]
                grow = shaft_off(zj) - TAPER * (zj - z)
                cx, cy = cs[j]
                for k in range(0, ANG, 2):
                    a = math.tau * k / ANG
                    R = polys[j][k] + grow
                    pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
            hull = ml.hull2d(pts)
            o = ml.poly_centroid(hull)
            self.c.append(o)
            self.r.append([ml.ray_poly(o, (math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG)), hull)
                           for k in range(ANG)])
        self.leg_c, self.leg_r = cs, polys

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

    def f_shaft(self, x, y, z):
        r, th, dy, R = self.section(x, y, z)
        cb = max(0.0, -dy / r) if r > 1e-9 else 0.0          # cos of the angle from straight back
        R += (1 - ml.smoothstep(0.095, 0.13, z)) * (BULGE_BACK * cb ** 3 + BULGE_SIDE * cb)
        return r - R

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
        assert self.f(S) < 0, f"spine point {tuple(round(c, 4) for c in S)} lies outside the boot"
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
        raise RuntimeError(f"ray from {tuple(S)} along {tuple(d)} never left the boot")


# =============================================================================== upper
def frame(T):
    T = T.normalized()
    return T, Vector((0.0, T.z, -T.y)).normalized(), Vector((1.0, 0.0, 0.0))


def resample_ring(S, Bk, Xs, hits):
    """COLS points spaced evenly by length on each half (lateral 0..pi, medial pi..2pi), and their angles."""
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


def clip_upper(vs, fs, snap=0.4 * MM):
    """Keep the shell above the insole line; vertices within `snap` move onto it, crossing edges get one
    shared vertex on it, so the upper has an exact open bottom edge on the line."""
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
    out = []
    for f in fs:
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
    used = sorted({i for f in out for i in f})
    remap = {old: new for new, old in enumerate(used)}
    return [vs[i] for i in used], [tuple(remap[i] for i in f) for f in out]


def build_upper(solid):
    i_arc = min(range(len(SHAFT_Z)), key=lambda i: abs(SHAFT_Z[i] - Z_ARC))
    c = solid.c[i_arc]
    front = solid.march(Vector((c[0], c[1], Z_ARC)), Vector((0, 1, 0)))
    xs, ys = c[0], front.y - SPINE_FRONT_GAP
    rings = []
    down = Vector((0, 0, -1))
    n_sh = max(1, math.ceil((Z_SPINE_TOP - Z_ARC) / RING_STEP_SHAFT))
    for k in range(n_sh):
        rings.append(ring_at(solid, Vector((xs, ys, Z_SPINE_TOP - (Z_SPINE_TOP - Z_ARC) * k / n_sh)), down))
    # the foot line through the box's mid-heights; an arc tangent to the spine and to it
    ya, yb = 0.03, 0.10
    za, zb_ = (z_i(ya) + ZT(ya)) / 2, (z_i(yb) + ZT(yb)) / 2
    k = (zb_ - za) / (yb - ya)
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
    n_foot = max(2, round((Y_TC - B_y) / RING_STEP_FOOT))
    for i in range(1, n_foot + 1):
        y = B_y + (Y_TC - B_y) * i / n_foot
        rings.append(ring_at(solid, Vector((XC(y), y, z0 + k * y)), T_foot))
    # toe: ring planes fan forward about a lateral axis under the toe until a ring lies below the insole line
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

    # collar: a level top line with a small roll, a lining turned in, rows down to the top shaft ring
    top = rings[0]
    top_pts, inner = [], []
    rims = [[] for _ in ROLL]
    mids = [[] for _ in range(N_COLLAR_MID)]
    up = Vector((0, 0, 1))
    for p in top["pts"]:
        d = Vector((p.x - xs, p.y - ys, 0.0)).normalized()
        q = solid.march(Vector((xs, ys, COLLAR_Z)), d)
        top_pts.append(q)
        for m in range(N_COLLAR_MID):
            t = (m + 1) / (N_COLLAR_MID + 1)
            mids[m].append(solid.march(Vector((xs, ys, Z_SPINE_TOP + (COLLAR_Z - Z_SPINE_TOP) * t)), d))
        for m, (o, h) in enumerate(ROLL):
            rims[m].append(q + d * o + up * h)
        inner.append(solid.march(Vector((xs, ys, COLLAR_Z - COLLAR_FACING)), d) - d * COLLAR_T)

    rows = ([inner] + list(reversed(rims)) + [top_pts] + list(reversed(mids))
            + [rg["pts"] for rg in rings] + caps)
    n_head = 1 + len(ROLL) + 1 + N_COLLAR_MID
    vs = [v for row in rows for v in row] + [apex]
    fs, tags = [], []
    for a in range(len(rows) - 1):
        for j in range(COLS):
            j1 = (j + 1) % COLS
            fs.append((a * COLS + j, a * COLS + j1, (a + 1) * COLS + j1, (a + 1) * COLS + j))
            tags.append(REGIONS["lining"] if a == 0 else 0)
    ap = len(vs) - 1
    base = (len(rows) - 1) * COLS
    for j in range(COLS):
        fs.append((base + j, base + (j + 1) % COLS, ap))
        tags.append(0)
    probe = fs[n_head * COLS + COLS // 4]
    cen = sum((vs[i] for i in probe), Vector()) / 4
    if ml.newell(vs, list(probe)).dot(Vector((cen.x - xs, cen.y - ys, 0))) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    cv, cf = clip_upper(vs, fs)
    part = ml.Part()
    # clip_upper keeps the order of the faces it keeps; the lining row is the first COLS faces and lies far
    # above the insole line, so it survives whole and first
    ct = [REGIONS["lining"]] * COLS + [0] * (len(cf) - COLS)
    part.add(cv, cf, ct)
    info = dict(spine=(round(xs, 4), round(ys, 4)), arc_r=round(r, 4), arc_deg=round(math.degrees(th_end), 1),
                arc_rings=n_arc + 1, foot_rings=n_foot, toe_rings=len(toe), rows=len(rows) + 1,
                foot_line_slope=round(k, 3))
    return part, rows, (xs, ys), info


# =============================================================================== sole and heel
def footprint(solid, n=360):
    """The upper's outline just above the insole line, counter-clockwise in plan."""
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
        pts.append((cx + dx * t, cy + dy * t))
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


def edge_sag(upper):
    """How far the upper's open bottom edge, as meshed, dips under the insole line between its vertices."""
    count = {}
    for f in upper.faces:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            count[k] = count.get(k, 0) + 1
    on = lambda p: abs(p.z - z_i(p.y)) < 1e-5
    sag = 0.0
    for (a, b), n in count.items():
        p, q = upper.verts[a], upper.verts[b]
        if n == 1 and on(p) and on(q):
            for t in (0.25, 0.5, 0.75):
                r = p.lerp(q, t)
                sag = max(sag, z_i(r.y) - r.z)
    return sag


def sole_profile(px, py, nx, ny, top):
    """From the footbed's edge under the upper, out over a rounded top edge, down a plumb wall and a bevel
    to the underside's edge (SOLE_BANDS names each span)."""
    out = []

    def P(d, z):
        out.append(Vector((px + nx * d, py + ny * d, z)))
    zt, zb = top(py), z_b(py)
    P(-SOLE_INNER, zt)
    P(EDGE_OUT - EDGE_R, zt)
    P(EDGE_OUT - EDGE_R * (1 - math.cos(math.radians(45))), zt - EDGE_R * (1 - math.sin(math.radians(45))))
    P(EDGE_OUT, zt - EDGE_R)
    P(EDGE_OUT, zb + EDGE_BEV)
    P(EDGE_OUT - EDGE_BEV, zb)
    return out


def stations(u0, u1, step):
    n = max(1, round((u1 - u0) / step))
    return [u0 + (u1 - u0) * i / n for i in range(n + 1)]


def build_sole(solid, upper):
    ol = Outline(smooth_closed(footprint(solid), 2))
    sag = edge_sag(upper)
    top = lambda y: z_i(y) - SOLE_GAP - sag
    ys = [p[1] for p in ol.p]
    y_h, y_t = min(ys) + HEEL_ARC, max(ys) - TOE_ARC
    st = stations(y_h, HEEL_BREAST_Y, STATION_Y) + stations(HEEL_BREAST_Y, y_t, STATION_Y)[1:]   # one at the breast
    n = len(st)
    sA = [ol.cross(y, 1) for y in st]
    sB = [ol.cross(y, -1) for y in st]

    def arc(s0, s1):
        D = (s1 - s0) % ol.L
        return [(s0 + u) % ol.L for u in stations(0.0, D, STATION_ARC)[1:-1]]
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
    assert K - 1 == len(SOLE_BANDS)
    side = [(j * K + k, j * K + k + 1, ((j + 1) % R) * K + k + 1, ((j + 1) % R) * K + k)
            for j in range(R) for k in range(K - 1)]
    j_ref = iA[n // 2]
    f_ref = side[j_ref * (K - 1) + 3]                        # the wall on the outer side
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
        if down:
            return quads + [(a, c, b) for a, b, c in tris]
        return [tuple(reversed(q)) for q in quads] + tris
    # the edge behind the heel breast takes the heel's red
    ring_y = [ol.at(s)[0][1] for s in ring]
    behind = [ring_y[j] < HEEL_BREAST_Y + 1e-5 and ring_y[(j + 1) % R] < HEEL_BREAST_Y + 1e-5 for j in range(R)]
    tags = [REGIONS["heel"] if behind[j] else REGIONS[SOLE_BANDS[k]] for j in range(R) for k in range(K - 1)]
    footbed = cap(0, top, False)
    under = cap(K - 1, z_b, True)
    F = side + footbed + under
    tags += [REGIONS["footbed"]] * len(footbed) + [REGIONS["under"]] * len(under)
    sole = ml.Part()
    sole.add(V, F, tags)
    ball = 0.0
    for y in np.arange(0.045, 0.106, 0.005):
        xs_b = [v.x for v in V if abs(v.y - y) < 0.004]
        if xs_b:
            ball = max(ball, max(xs_b) - min(xs_b))
    ys_v = [v.y for v in V]
    info = dict(edge_sag_mm=round(sag / MM, 2), stations=n, ring=R, length_cm=round((max(ys_v) - min(ys_v)) * 100, 2),
                toe_past_cm=round((max(ys_v) - FOOT_TOE_Y) * 100, 2),
                heel_past_cm=round((FOOT_HEEL_Y - min(ys_v)) * 100, 2), ball_cm=round(ball * 100, 2))
    edge = [V[j * K + 4] for j in range(R)]
    lm = {"toe tip": max(edge, key=lambda v: v.y), "heel back": min(edge, key=lambda v: v.y)}
    return sole, ol, info, lm


def clip_half(poly, y_max):
    """The part of a closed polygon with y <= y_max (Sutherland-Hodgman)."""
    out = []
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        ina, inb = a[1] <= y_max, b[1] <= y_max
        if ina != inb:
            t = (y_max - a[1]) / (b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * t, y_max))
        if inb:
            out.append(b)
    return out


def resample_closed(poly, count, start):
    """count points at equal arc length round a closed polygon, from the point nearest `start`."""
    k0 = min(range(len(poly)), key=lambda i: (poly[i][0] - start[0]) ** 2 + (poly[i][1] - start[1]) ** 2)
    poly = poly[k0:] + poly[:k0]
    loop = poly + poly[:1]
    cum = [0.0]
    for a, b in zip(loop, loop[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, k = [], 0
    for i in range(count):
        s = cum[-1] * i / count
        while cum[k + 1] < s:
            k += 1
        w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
        a, b = loop[k], loop[k + 1]
        out.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
    return out


def build_heel(ol):
    """The block heel: the sole's outline behind the breast, inset, its corners rounded; tapered in width to
    the ground about its centre line; side rings, a bevelled top-lift and caps."""
    inset = [(p[0] - n[0] * HEEL_INSET, p[1] - n[1] * HEEL_INSET) for p, n in zip(ol.p, ol.nrm)]
    poly = clip_half(inset, HEEL_BREAST_Y)
    fine = resample_closed(poly, 400, (XC(-0.2), -1.0))
    fine = smooth_closed(fine, 6)                     # rounds the breast corners by a few mm
    top = resample_closed(fine, HEEL_N, (XC(-0.2), -1.0))
    cx = sum(p[0] for p in top) / len(top)
    bottom = [(cx + (x - cx) * HEEL_TAPER_X, y) for x, y in top]
    z_top = HEEL_H - HEEL_GAP

    def ring(t, z, shrink=0.0):
        pts = []
        for (x0, y0), (x1, y1) in zip(top, bottom):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if shrink:
                dx, dy = x - cx, y - (sum(q[1] for q in bottom) / len(bottom))
                d = math.hypot(dx, dy)
                x, y = x - dx / d * shrink, y - dy / d * shrink
            pts.append(Vector((x, y, z)))
        return pts
    h_side = z_top - TOPLIFT_H
    rows, row_tags = [], []
    for f in HEEL_LEVELS:                            # f = 1 at the top of the heel
        z = TOPLIFT_H + f * h_side
        rows.append(ring((z_top - z) / z_top, z))
        row_tags.append(REGIONS["heel"])
    rows.append(ring((z_top - TOPLIFT_H) / z_top, TOPLIFT_H))      # the top-lift's top edge
    row_tags.append(REGIONS["toplift"])
    rows.append(ring((z_top - HEEL_BEV) / z_top, HEEL_BEV))
    row_tags.append(REGIONS["toplift"])
    rows.append(ring(1.0, 0.0, shrink=HEEL_BEV))
    V = [v for row in rows for v in row]
    F, T = [], []
    m = HEEL_N
    for a in range(len(rows) - 1):
        for j in range(m):
            j1 = (j + 1) % m
            F.append((a * m + j, (a + 1) * m + j, (a + 1) * m + j1, a * m + j1))
            T.append(row_tags[a] if a < len(rows) - 2 else REGIONS["toplift"])
    # caps: fans from the centres; the top faces up (hidden under the sole), the bottom down
    for row_i, z_up in ((0, True), (len(rows) - 1, False)):
        c = len(V)
        cxx = sum(V[row_i * m + j].x for j in range(m)) / m
        cyy = sum(V[row_i * m + j].y for j in range(m)) / m
        V.append(Vector((cxx, cyy, V[row_i * m].z)))
        for j in range(m):
            a, b = row_i * m + j, row_i * m + (j + 1) % m
            F.append((c, a, b) if z_up else (c, b, a))
            T.append(REGIONS["heel"] if z_up else REGIONS["toplift"])
    # outward winding: the first side face, at the back, must point away from the centre
    probe = F[0]
    cen = sum((V[i] for i in probe), Vector()) / 4
    out_dir = Vector((cen.x - cx, cen.y - (sum(q[1] for q in top) / len(top)), 0))
    if ml.newell(V, list(probe)).dot(out_dir) < 0:
        F = [tuple(reversed(f)) for f in F]
    heel = ml.Part()
    heel.add(V, F, T)
    ys_t = [p[1] for p in top]
    xs_t = [p[0] for p in top]
    xs_b = [p[0] for p in bottom]
    info = dict(top_len_cm=round((max(ys_t) - min(ys_t)) * 100, 2), top_w_cm=round((max(xs_t) - min(xs_t)) * 100, 2),
                bottom_w_cm=round((max(xs_b) - min(xs_b)) * 100, 2), height_cm=round(HEEL_H * 100, 2))
    back = min(rows[-2], key=lambda v: v.y)
    breast = max(rows[-2], key=lambda v: (v.y, v.x))
    return heel, info, {"heel tip back": back, "heel tip breast": breast}


# =============================================================================== assemble
parts = {n: ml.Part() for n in PIECES}
infos, checks, landmarks = {}, {}, {}
for side in (1, -1):
    data = side_data(side)
    solid = Solid(data)
    upper, rows, spine, info_u = build_upper(solid)
    sole, ol, info_s, lm_s = build_sole(solid, upper)
    heel, info_h, lm_h = build_heel(ol)
    sole.extend(heel)
    collar = rows[1 + len(ROLL)]                      # the collar's top line
    lm = {**lm_s, **lm_h, "collar back": min(collar, key=lambda v: v.y), "collar front": max(collar, key=lambda v: v.y)}
    for k, v in lm.items():
        landmarks[f"{'L' if side > 0 else 'R'} {k}"] = [round(v.x * side, 5), round(v.y, 5), round(v.z, 5)]
    # the collar's gap to the stocking, and the shaft's width and depth at the collar
    gaps = [(p - data["live_stock"].find_nearest(p)[0]).length for p in rows[0]]
    # The top line over the foot on the centre line, from the solid, where the shaft is not above it: from the
    # instep to the toe it must run straight or flatten (concave), never bend down. hump_mm is the most it
    # stands above the chord of its neighbours 10 mm either side: v1's instep hump read 3.4 mm (y 0.025), the
    # straight vamp 0.1 mm.
    def top_z(y):
        p = lambda z: Vector((XC(y), y, z))
        z = 0.30
        while z > z_i(y) and solid.f(p(z)) >= 0:
            z -= 0.001
        lo, hi = z, z + 0.001
        for _ in range(20):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if solid.f(p(mid)) < 0 else (lo, mid)
        return lo
    line = [(round(float(y), 3), top_z(y)) for y in np.arange(-0.02, Y_TC + 1e-6, 0.005)]
    line = [(y, z) for y, z in line if z < 0.25]                 # ahead of the shaft
    h = 2
    hump = max((z - (line[i - h][1] + line[i + h][1]) / 2, y) for i, (y, z) in enumerate(line[h:-h], h))
    info_u["top_line"] = [(y, round(z, 4)) for y, z in line]
    info_u["hump_mm"] = (round(hump[0] / MM, 2), hump[1])
    infos[side] = dict(upper=info_u, sole=info_s, heel=info_h,
                       collar=dict(z=COLLAR_Z, lining_gap_mm=(round(min(gaps) / MM, 1), round(max(gaps) / MM, 1)),
                                   width_cm=round((max(v.x for v in collar) - min(v.x for v in collar)) * 100, 2),
                                   depth_cm=round((max(v.y for v in collar) - min(v.y for v in collar)) * 100, 2)))
    for name, p in zip(PIECES, (upper, sole)):
        vs = [Vector((v.x * side, v.y, v.z)) for v in p.verts]
        fs = p.faces if side > 0 else [tuple(reversed(f)) for f in p.faces]
        parts[name].add(vs, fs, p.tags)
    for name, p in (("upper", upper), ("sole", sole)):
        t, _ = ml.tree_any(p.verts, p.faces)
        hs = len(t.overlap(data["live_stock"]))
        hb = len(t.overlap(data["vis_body"]))
        d, v = min(((data["live_stock"].find_nearest(v)[3], v) for v in p.verts), key=lambda e: e[0])
        checks[side, name] = (hs, hb, round(d / MM, 2), tuple(round(c, 3) for c in v))

tris = {}
for name, part in parts.items():
    tris[name] = ml.make_object(name, part, COLL, "DOR_RedBoots", tag_attr="DOR_Region",
                                sharp_angle=50 if name == "DOR_RedBootSole" else None)[1]
print(f"OUT red boots tris {sum(tris.values())}: " + ", ".join(f"{k} {v}" for k, v in tris.items()))
for side in (1, -1):
    print("OUT", "L" if side > 0 else "R", json.dumps(infos[side]))
MESHES = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}
own, pairs = ml.crossings(MESHES)
print("OUT crossings: own", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
print("OUT crossings with the live stocking / visible body, nearest stocking distance (mm) and where (local):",
      {f"{'L' if k[0] > 0 else 'R'} {k[1]}": v for k, v in checks.items()})
allz = [v.z for V, _ in MESHES.values() for v in V]
print(f"OUT ground: lowest z {min(allz):.5f}; top {max(allz):.4f}")
print("OUT landmarks", json.dumps(landmarks))
if LANDMARKS:
    Path(LANDMARKS).write_text(json.dumps(landmarks, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
