"""Mosh Pit stage 3c, step 1: the crop top, for HUM_F (camp body item, projects/mosh-pit-top). The pins are step 2
(tools/create_mosh_pit_pins.py, which runs this first).

The plan (projects/mosh-pit/review/stage1-plan.md §4.1, §5.2, §6) and the fit diagram (reference/game/mosh-pit/
01-body-fit-diagram.png, 1 px = 1 mm on HUM_F; heights there are over the bare sole, which sits H0 under z 0). The
outlines are read off the diagram's magenta lines (line centres; the front view at column 980 + x, the back at
3047.8 - x, the left side view at 2029 - y, the right at 4066 + y, the side views' columns fitted to her silhouette):
- V-neck: the tip at 141.1 [spec; diagram 141.15], 105 mm wide at 154.0 [spec; diagram 105], the edge read every 5-10 mm.
- back: a shallow scoop down to 151.2 at the middle [spec; diagram], 110 mm wide.
- shoulders: the diagram draws each strap's top flat at 154.0, but on HUM_F the trapezius rises steeply into the neck
  there (her ridge is 155.8 at x 74 mm, 157.0 at 58). The strap crosses her ridge at the neck base, x 60 mm [mine],
  157.3 (4 mm off her), and at the armhole's top, x 113 [diagram], 154.4; the V edge and the back scoop run on up to
  the neck base, the scoop's end rounded into the rise. The strap is 60.5 mm across her ridge [diagram 60.5 at 154.0;
  spec 6.6 cm].
- armholes: from the side, a loop from the shoulder's top down to 141.5 [spec; diagram 141.5], 123 mm deep; from the
  front, out from x 113 at the top to 152 near the armpit [diagram]. Its 3D points take their height and depth from the
  side view and their x from her skin there (her torso's side under the armpit, the nearest skin above it).
- hem: 127.0 at the front middle, 124.2 at the sides, 125.2 at the back [spec; diagram 127.0, 124.2, 125.2], read
  per 10 mm of x in the front and back views.

Built as the Y2K tee (tools/create_y2k_tee.py) with the skill's toplib: front and back panels share the shoulder and
side seams; each starts as a Coons patch and relaxes as a membrane over a smooth copy of her body, OFF out, bridging
about BRIDGE. Below the V's tip the cloth spans the cleavage on the hull of her sections, as the Sock Hop top does
(plan §5.2: "4 mm, bridging the cleavage"). The faint nipple outline is the tee's (plan §10 Q3). Every edge is turned:
a rim rolled over the cut and a facing inside, 1 mm thick [spec 0.10 cm]: the V 6 mm deep (a narrow facing [spec]),
the armholes 9 mm and the hem 12 mm (the diagram's stitch lines lie 8-9 mm in) [mine].

What the membrane may move, learned on this top (2026-11-28): the drawn edges, the shoulder seam and the middle columns'
heights are held; the side seam's vertices keep their heights. Left free, the front middle column slid up past the V's
tip (a reflex corner) and folded the cloth into the opening, and the seams' vertices drifted to the armhole's corners.
The gate prints each edge's tuck (the cloth beside it rising over it) and tightest bend against its facing's depth.
Objects (MP_Top): MP_CropTop (material MP_Top). Region tags (MP_Region): front 40, back 41, V and back neck rim 42 and
facing 43, armhole rim 44 and facing 45, hem rim 46 and facing 47.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_top.py -- [--save] [--iters=700]
"""
import json
import math
import sys
import time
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
T0 = time.time()
ITERS = int(OPT.get("iters", 700))
MM = ml.MM
H0 = 0.0068                  # the bare sole's depth under z 0 [measured]
REVIEW = ROOT / "projects/mosh-pit-top/review"
COLL, MAT, ATTR = "MP_Top", "MP_Top", "MP_Region"
TAGS = dict(front=40, back=41, neck_rim=42, neck_facing=43, arm_rim=44, arm_facing=45, hem_rim=46, hem_facing=47)
BODY = "HUM_F_NKD_Body_A_Mesh"
report = {}


def z_of(h):
    """Diagram height (mm over the bare sole) to z."""
    return h / 1000 - H0


# ------------------------------------------------------------------------------------------------ design
OFF = 4.0 * MM               # off the skin: the Y2K tee's, passed in game [plan §5.2]
BRIDGE = float(OPT.get("bridge", 75)) * MM     # the tee's bridging length [mine]
ROUND = 12 * MM              # the bust's corner rounded: the tee's
NIP = (1.0 * MM, 12 * MM, float(OPT.get("nip", 1.6)) * MM, 4.6 * MM)   # the tee's faint outline (plan §10 Q3)
THICK = 1.0 * MM             # twill [spec: ~0.10 cm]
DEPTH = dict(neck=6 * MM, arm=9 * MM, hem=12 * MM)   # facings [mine; the diagram's stitch lines]
SHOULDER_Y = -0.036          # her shoulder's ridge line [measured: the highest y from x 74 to 170 mm]
NECK_X = 0.060               # where the neckline crosses the ridge: her neck base [mine; measured ridge]
TIP_X = 0.113                # where the armhole crosses it [diagram: the front view's top corner]
HEM_SIDE_Y = 0.020           # where the side seam meets the hem: the tee's

# Diagram keys (mm over the bare sole; x and y in mm)
V_EDGE = ((1411, 0.0), (1415, 5.5), (1420, 11.5), (1425, 15.5), (1430, 19.5), (1435, 22.5), (1440, 25.5),
          (1450, 29.5), (1460, 32.5), (1470, 36.5), (1480, 39.5), (1490, 42.5), (1500, 44.5), (1510, 47.5),
          (1520, 49.5), (1530, 50.5), (1540, 52.5))         # front view, h -> x of the V's edge
SCOOP = ((0, 1512), (10, 1513.5), (20, 1517), (30, 1522), (40, 1529.5), (50, 1537.5), (57, 1541))   # back view, x -> h
ARM_X = ((1415, 151), (1420, 151.5), (1430, 152), (1440, 151), (1450, 147), (1460, 141.5), (1470, 137.5),
         (1480, 132), (1490, 128), (1500, 125), (1510, 124), (1520, 123), (1525, 122), (1530, 119), (1536, 113))
# the side view's loop (y, h), from the top of the shoulder round the front, under the arm, up the back
ARM_LOOP = ((-36, 1543), (-12, 1538), (10, 1529), (12, 1520), (14, 1510), (15.5, 1500), (19, 1490), (24.5, 1480),
            (31, 1470), (35, 1460), (37, 1450), (35.5, 1440), (29, 1430), (20, 1423), (10, 1417.5), (-5, 1415),
            (-20, 1416), (-30, 1419), (-40, 1421), (-50, 1425), (-60, 1431.5), (-72, 1440), (-79.5, 1450),
            (-85, 1460), (-86, 1470), (-86, 1480), (-83.5, 1490), (-78.5, 1500), (-71.5, 1510), (-62, 1520),
            (-55, 1530), (-48, 1538), (-36, 1543))
HEM_FRONT = ((0, 1270), (10, 1270), (20, 1269), (30, 1267.5), (40, 1265), (50, 1262.5), (60, 1259), (70, 1255.5),
             (80, 1251.5), (90, 1248.5), (100, 1245), (110, 1242))
HEM_BACK = ((0, 1252), (20, 1252), (30, 1251), (40, 1250), (50, 1249.5), (60, 1248), (70, 1247), (80, 1246.5),
            (90, 1245.5), (100, 1244), (110, 1242))

NFN, NBN, NFS = 34, 24, 11   # columns: V edge, back neck, shoulder (about 5 mm each)
JU, JF, JB = 34, 30, 36      # rows: side seam, front armhole, back armhole
NF, NB = NFN + NFS, NBN + NFS
RF, RB = JU + JF, JU + JB

# ================================================================================================ the smooth fit body
body = bpy.data.objects[BODY]
FB = tl.FitBody(body, head=tl.grab_head(ROOT / tl.HEAD_B), round_=ROUND, outline=NIP)
SKIN, FIT, nip = FB.SKIN, FB.FIT, FB.nip
near, cast = FB.near, FB.cast
HULLS = tl.FrontHulls(FB.PF, FB.E)
print("OUT fit body", len(FB.PF), "verts; moved mm p1 %.2f p99 %.2f; nipples" % (np.percentile(FB.moved, 1), np.percentile(FB.moved, 99)),
      [x.round(4) for x in nip])


def onto(p, off=OFF):
    return FB.onto(p, off)


def cleavage(P):
    """1 in front between and round the breasts, 0 elsewhere (the Sock Hop top's)."""
    return (np.clip((P[:, 1] - 0.04) / 0.04, 0, 1) * np.clip((0.11 - np.abs(P[:, 0])) / 0.05, 0, 1)
            * np.clip((P[:, 2] - 1.29) / 0.03, 0, 1) * np.clip((1.455 - P[:, 2]) / 0.03, 0, 1))


def spanned(p):
    """p moved out onto the cleavage's hull where the cloth spans it."""
    a = np.array([p[:]])
    w = cleavage(a)
    if w[0] > 0:
        a[:, :2] += HULLS.push(a, w, OFF)
    return Vector(a[0])


def from_front(x, z, sign=1):
    """The point OFF out from the skin, along its normal, that the front view (sign -1: the back view) sees at (x, z):
    the ray's height corrected until the offset point is at z."""
    xr, zr = x, z
    for _ in range(4):
        q, n = cast(Vector((xr, 0.4 * sign, zr)), Vector((0, -sign, 0)))
        p = q + n * OFF
        xr -= p.x - x
        zr -= p.z - z
    return p


def lateral(y, z):
    """Her torso's side at (y, z), from inside: the first skin a ray along +x meets, OFF out."""
    q, n = cast(Vector((0.05, y, z)), Vector((1, 0, 0)))
    return q + n * OFF


def resample_open(R, count):
    return ml.resample([Vector(p) for p in R], count)


# ================================================================================================ fixed curves
vx = ml.pchip([(h, x) for h, x in V_EDGE])
scoop = ml.pchip(SCOOP)


def v_point(h):
    """The V's edge at height h as the front view draws it, on the cleavage's hull where the cloth spans it: the ray's
    x corrected for the hull's push, which is radial."""
    x = vx(h) * MM
    xr = x
    for _ in range(4):
        p = spanned(from_front(xr, z_of(h)))
        xr -= p.x - x
    return p


# the V's edge, from the tip up to 154.0
front = [v_point(h) for h in np.arange(1411, 1540.01, 1.0)]
front[0].x = 0.0
# the back scoop, from the middle out to x 57 mm
back = [from_front(x * MM, z_of(scoop(x)), -1) for x in np.arange(0, 57.01, 1.0)]
back[0].x = 0.0


def on_ridge(x):
    """The point over her shoulder's ridge line at x, OFF off the fit body (found up the line x, SHOULDER_Y: where she
    rises steeply into the neck, the offset along her normal would run sideways)."""
    q, n = cast(Vector((x, SHOULDER_Y, 1.45)), Vector((0, 0, 1)))
    p = Vector((x, SHOULDER_Y, q.z))
    while near(p)[2] < OFF:
        p.z += 0.0001
    return p


# over the shoulder at the neck base: an arch from the V's top to the scoop's, through the ridge at NECK_X [mine]
NECKPT = on_ridge(NECK_X)
a_, b_ = front[-1], back[-1]
arch = []
for t in np.linspace(0, 1, 61)[1:-1]:
    if t < 0.5:                                       # front of the neck base, up to the ridge
        s = t / 0.5
        g = a_.lerp(NECKPT, s)
        g.z = a_.z + (NECKPT.z - a_.z) * math.sin(s * math.pi / 2)
    else:
        s = (t - 0.5) / 0.5
        g = NECKPT.lerp(b_, s)
        g.z = NECKPT.z + (b_.z - NECKPT.z) * (1 - math.cos(s * math.pi / 2))
    arch.append(onto(g))
neck = front + arch[:29] + [NECKPT] + arch[30:] + back[::-1]
# smooth where the arch joins the drawn lines; the V (its tip a corner), most of the scoop and the neck point stay. The
# scoop's end turns about 60 degrees into the arch, the cloth outside the turn: left sharp, the facings from either side
# ran into each other there. Rounded over about 16 mm it moves about 2 mm [mine].
nf_, na_, nb_ = len(front), len(arch), len(back)
NECK_ROUNDS = int(OPT.get("neck_rounds", 12))
mask = np.array([ml.smoothstep(nf_ - 22, nf_ - 2, i) for i in range(nf_)]
                + [ml.smoothstep(1, 12, abs(k - 29)) for k in range(na_)]
                + [ml.smoothstep(25, 45, j) for j in range(nb_)][::-1])
for _ in range(NECK_ROUNDS):
    R = np.array([p[:] for p in neck])
    for _ in range(4):
        S = R.copy()
        S[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
        R = R + mask[:, None] * (S - R)
    neck = [spanned(onto(Vector(p))) if m > 0 else Vector(p) for p, m in zip(R, mask)]
    neck[0].x = neck[-1].x = 0.0
kn = nf_ + 29
neck[kn] = NECKPT.copy()
SN = tl.cum(neck)
neck_f = [tl.at_s(neck, SN, s) for s in np.linspace(0, SN[kn], NFN + 1)]
neck_b = [tl.at_s(neck, SN, s) for s in np.linspace(SN[-1], SN[kn], NBN + 1)]
neck_f[0].x = neck_b[0].x = 0.0
report["neckline_mm"] = dict(front=round(SN[kn] * 1000), back=round((SN[-1] - SN[kn]) * 1000))
print("OUT neckline: V tip", neck_f[0].to_tuple(4), "neck point", NECKPT.to_tuple(4), "back middle", neck_b[0].to_tuple(4),
      "| half lengths mm front %.0f back %.0f" % (SN[kn] * 1000, (SN[-1] - SN[kn]) * 1000))

# the shoulder seam on her ridge, NECKPT -> TIP: OFF over the ridge, or the straight strap 1 mm under the chord where
# that is higher (it spans the dip between her neck and shoulder). Fixed: left to relax, its vertices slid out to the
# armhole and bunched at the corner; relaxed, it came 0.6-1.0 mm over this line [measured 2026-11-28].
TIP = on_ridge(TIP_X)
shoulder = []
for t in np.linspace(0, 1, 60):
    p = NECKPT.lerp(TIP, t)
    shoulder.append(Vector((p.x, p.y, max(on_ridge(p.x).z, p.z - 0.001))))
shoulder[0], shoulder[-1] = NECKPT, TIP
shoulder = ml.resample(shoulder, NFS)
report["strap_at_ridge_mm"] = round(tl.cum(shoulder)[-1] * 1000, 1)
print("OUT shoulder: tip", TIP.to_tuple(4), "strap across the ridge mm %.1f" % (tl.cum(shoulder)[-1] * 1000))

# the armhole: the side view's loop, x from her skin
ax = ml.pchip(ARM_X)
keys = []
under_k = next(k for k, (y, h) in enumerate(ARM_LOOP) if h == 1415)
for k, (y, h) in enumerate(ARM_LOOP):
    z = z_of(h)
    if k in (0, len(ARM_LOOP) - 1):
        keys.append(TIP.copy())
    elif k <= under_k and h < 1445:                   # the front under the arm and the bottom: her torso's side
        keys.append(lateral(y * MM, z))
    else:                                             # elsewhere the nearest skin to the drawn point
        keys.append(onto(Vector((ax(h) * MM, y * MM, z))))
dense = []
for a, b in zip(keys, keys[1:]):
    for t in np.linspace(0, 1, 12, endpoint=False):
        dense.append(a.lerp(b, t))
dense.append(keys[-1])
iu = under_k * 12
UNDER = dense[iu].copy()
for _ in range(4):
    dense = tl.smooth_open(dense, 6)
    dense = [onto(p) if i not in (0, len(dense) - 1) else p for i, p in enumerate(dense)]
    dense[0] = dense[-1] = TIP.copy()
UNDER = dense[iu].copy()
ah_f = resample_open(dense[:iu + 1][::-1], JF)       # UNDER -> TIP, round the front
ah_b = resample_open(dense[iu:], JB)                  # UNDER -> TIP, round the back
ah_f[0] = ah_b[0] = UNDER
ah_f[-1] = ah_b[-1] = TIP
report["armhole_mm"] = dict(front=round(tl.cum(ah_f)[-1] * 1000), back=round(tl.cum(ah_b)[-1] * 1000))
print("OUT armhole: under the arm", UNDER.to_tuple(4), "lengths mm front %.0f back %.0f" % (tl.cum(ah_f)[-1] * 1000, tl.cum(ah_b)[-1] * 1000))

# the hem: her section's hull at its height, OFF out; the height read from the front view in front, the back view behind
BS = ml.BodySections(body)
hf, hb = ml.pchip(HEM_FRONT), ml.pchip(HEM_BACK)
AXY = 0.042                  # the tee's axis
_hulls = {}


def hull_at(z):
    k = round(z / 5e-4)
    if k not in _hulls:
        _hulls[k] = BS.hull(k * 5e-4, 0.15)
    return _hulls[k]


def hem_at(deg):
    th = math.radians(deg)
    d = (math.sin(th), math.cos(th))
    w = ml.smoothstep(-0.35, 0.35, d[1])
    z = z_of(1258)
    for _ in range(3):
        r = ml.ray_poly((0.0, AXY), d, hull_at(z)) + OFF
        x = abs(d[0] * r) / MM
        z = z_of(w * hf(min(x, 110)) + (1 - w) * hb(min(x, 110)))
    return Vector((d[0] * r, AXY + d[1] * r, z))


hem = tl.smooth_ring([hem_at(k) for k in np.arange(0, 180.01, 1.0)], 20)
Sh = tl.cum(hem)
ys = np.array([p.y for p in hem])
k = int(np.argmax(ys < HEM_SIDE_Y))
s_side = float(np.interp(HEM_SIDE_Y, [ys[k], ys[k - 1]], [Sh[k], Sh[k - 1]]))
hem_f = [tl.at_s(hem, Sh, s) for s in np.linspace(0, s_side, NF + 1)]
hem_b = [tl.at_s(hem, Sh, s) for s in np.linspace(Sh[-1], s_side, NB + 1)]
HEMPT = hem_f[-1]
hem_f[0].x = hem_b[0].x = 0.0
SIDE_Y = lambda z: UNDER.y + (UNDER.z - z) / (UNDER.z - HEMPT.z) * (HEMPT.y - UNDER.y)   # noqa: E731
report["hem_mm"] = dict(half_round=round(Sh[-1] * 1000), front=round(s_side * 1000))
print("OUT hem: half round mm %.0f, front %.0f; front middle %s side %s back middle %s" % (
    Sh[-1] * 1000, s_side * 1000, hem_f[0].to_tuple(4), HEMPT.to_tuple(4), hem_b[0].to_tuple(4)))

# ================================================================================================ the half shell
V, FIXED, KIND = [], [], []      # KIND: 0 free, 1 x = 0, 3 side seam plane, 4 shoulder plane


def new(p, kind=0, fixed=False):
    p = Vector(p)
    if kind == 1:
        p.x = 0.0
    V.append(p)
    FIXED.append(fixed)
    KIND.append(kind)
    return len(V) - 1


def out_from(p):
    a = Vector((0.35 * p.x, -0.005, min(p.z, 1.43)))
    q, n = cast(a, p - a)
    return q + n * OFF if q is not None else p


hem_F = [new(p, 1 if i == 0 else 3 if i == NF else 0, True) for i, p in enumerate(hem_f)]
hem_B = [new(p, 1 if i == 0 else 0, True) if i < NB else hem_F[-1] for i, p in enumerate(hem_b)]
side = [hem_F[-1]] + [new(HEMPT.lerp(UNDER, j / JU), 3) for j in range(1, JU)] + [new(UNDER, 0, True)]
AF = [side[-1]] + [new(p, 0, True) for p in ah_f[1:-1]] + [new(TIP, 4, True)]
AB = [side[-1]] + [new(p, 0, True) for p in ah_b[1:-1]] + [AF[-1]]
neck_F = [new(p, 1 if i == 0 else 0, True) for i, p in enumerate(neck_f)]
neck_B = [new(p, 1 if i == 0 else 0, True) if i < NBN else neck_F[-1] for i, p in enumerate(neck_b)]
sh = [neck_F[-1]] + [new(p, 4, True) for p in shoulder[1:-1]] + [AF[-1]]


def panel(hemrow, right, neckrow, n_cols, n_rows, front):
    """Vertex grid [row][col] of a panel, its inside new (the tee's)."""
    top = neckrow + sh[1:]
    z0, z1 = V[hemrow[0]], V[neckrow[0]]
    left = [hemrow[0]]
    for j in range(1, n_rows):
        p = z0.lerp(z1, j / n_rows)
        q, n = cast(Vector((0, -0.005, min(p.z, 1.43))), Vector((0, 1 if front else -1, max(0.0, p.z - 1.43) * 6)))
        left.append(new(Vector((0, q.y + n.y * OFF, p.z)) if q else p, 1))
    left.append(neckrow[0])
    G = ml.coons([V[i][:] for i in hemrow], [V[i][:] for i in top], [V[i][:] for i in left], [V[i][:] for i in right])
    grid = [list(hemrow)]
    for j in range(1, n_rows):
        row = [left[j]]
        for i in range(1, n_cols):
            row.append(new(out_from(Vector(G[j, i]))))
        row.append(right[j])
        grid.append(row)
    grid.append(list(top))
    return grid


GF = panel(hem_F, side + AF[1:], neck_F, NF, RF, True)
GB = panel(hem_B, side + AB[1:], neck_B, NB, RB, False)
print("OUT half shell vertices", len(V))
P = np.array([v[:] for v in V])


def from_body(p):
    return np.array(near(Vector(p))[1][:])


quads = tl.oriented(P, tl.grid_faces(GF), from_body) + tl.oriented(P, tl.grid_faces(GB), from_body)
qtag = [TAGS["front"]] * (NF * RF) + [TAGS["back"]] * (NB * RB)

# ------------------------------------------------------------------------------------------------ relaxation
pairs = set()
for f in quads:
    for a, b in zip(f, f[1:] + f[:1]):
        pairs.add((min(a, b), max(a, b)))
E = np.array(sorted(pairs))
n_v = len(P)
KIND_ = np.array(KIND)
FIX = np.array(FIXED)
mid = KIND_ == 1
Z_MID = P[mid, 2].copy()
w_ab, w_ba = tl.mid_weights(E, mid)
DENSE = 2.6                  # the tee's: edges drawn together toward the nipple for the outline's dome
W_STEP = 0.8


def weights(P):
    m_ = (P[E[:, 0]] + P[E[:, 1]]) / 2
    r = np.linalg.norm(m_ - nip[0], axis=1)
    g = 1 + (DENSE - 1) * np.exp(-(r / 0.026) ** 2)
    return w_ab * g, w_ba * g


move = ~FIX
SIDE = (KIND_ == 3) & move
P0 = P.copy()
P0[SIDE, 1] = SIDE_Y(P0[SIDE, 2])
OFFV = np.full(n_v, OFF)
_st = {}


def state(P, it):
    if it % 25 == 0:
        wa, wb = weights(P)
        deg = np.zeros(n_v)
        np.add.at(deg, E[:, 0], wa)
        np.add.at(deg, E[:, 1], wb)
        _st.update(wa=wa, wb=wb, deg=deg, kap=tl.kappa(tl.local_h(P, E, n_v), BRIDGE, W_STEP))
    return _st["wa"], _st["wb"], _st["deg"], OFFV, _st["kap"]


def constrain(Q):
    a = move & (cleavage(Q) > 0)
    Q[a, :2] += HULLS.push(Q[a], cleavage(Q[a]), OFF)
    Q[KIND_ == 1, 0] = 0
    Q[mid, 2] = Z_MID              # the middle columns keep their heights: free, the front one slid up past the V's tip
                                   # and the cloth folded over into the opening (a reflex corner; the tee's neck had none)
    # the side seam's vertices keep their heights, free only to rest on the cloth: free to slide, the seams' vertices
    # drifted toward the armhole and bunched at its corners (the shoulder's 0.4 mm from the strap's corner)
    Q[SIDE, 1:] = P0[SIDE, 1:]


P = tl.relax(P, E, move, mid, ITERS, FIT, state, constrain, step=W_STEP, log=print)

d_fit = np.array([near(Vector(p))[2] for p in P]) * 1000
for name, ids in (("front", [i for r in GF for i in r]), ("back", [i for r in GB for i in r])):
    d = d_fit[sorted(set(ids))]
    print("OUT off the fit body mm %-6s min %.2f median %.2f p90 %.2f max %.2f" % (name, d.min(), np.median(d), np.percentile(d, 90), d.max()))
VF = BVHTree.FromPolygons([Vector(p) for p in P], quads)
valley = {}
for h in (1400, 1390, 1380, 1370, 1360, 1340):
    row = [VF.ray_cast(Vector((x, 0.4, z_of(h))), Vector((0, -1, 0)), 0.5)[0] for x in np.arange(0.0005, 0.12, 0.004)]
    ys_ = [q.y * 1000 if q else -999 for q in row]
    valley[h] = round(max(ys_) - ys_[0], 1)
report["cleavage_valley_mm"] = valley
print("OUT cleavage valley mm (cloth's middle under its farthest point) by height", valley)

# ================================================================================================ turned edges
N = tl.quad_normals(P, quads)
shell = tl.Shell(P, quads, N)
n_q_shell = len(quads)
VL = [Vector(p) for p in P]
nbr_ = {}
for f in quads:
    for k_, a in enumerate(f):
        nbr_.setdefault(a, set()).update((f[k_ - 1], f[(k_ + 1) % 4]))


def tuck(edge):
    """How far the cloth next to an edge rises above it, as an angle off the shell's tangent plane (degrees; > 0: the
    edge is tucked under its neighbours, which folds a facing into the shell)."""
    on = set(edge)
    out = []
    for e in edge:
        inner = [b for b in nbr_[e] if b not in on]
        if inner:
            v = P[inner].mean(0) - P[e]
            out.append(math.degrees(math.asin(np.clip(v @ N[e] / np.linalg.norm(v), -1, 1))))
        else:
            out.append(0.0)
    return np.array(out)


def bend_radius(edge, cyclic):
    """Each edge vertex's circumradius with its two neighbours (mm): a facing deeper than the radius on a turn with the
    cloth outside it runs into itself."""
    Q = P[edge]
    if cyclic:
        a, b, c = np.roll(Q, 1, 0), Q, np.roll(Q, -1, 0)
    else:
        a, b, c = Q[:-2], Q[1:-1], Q[2:]
    la, lb, lc = (np.linalg.norm(u, axis=1) for u in (b - c, a - c, a - b))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    r = la * lb * lc / np.maximum(4 * area, 1e-15) * 1000
    return r if cyclic else np.r_[np.inf, r, np.inf]


report["edge_bend_mm"] = {}
for name, edge, cyc in (("neck", neck_F + neck_B[::-1][1:], False), ("arm", AF + AB[::-1][1:-1], True),
                        ("hem", hem_F + hem_B[::-1][1:], False)):
    r = bend_radius(edge, cyc)
    order = np.argsort(r)[:3]
    report["edge_bend_mm"][name] = [(round(float(r[i]), 1), [round(float(v) * 1000, 1) for v in P[edge[i]]]) for i in order]
    print("OUT edge bend radius mm %-4s" % name, ", ".join("%.1f at %s" % (r[i], tuple(np.round(P[edge[i]] * 1000, 1))) for i in order))
report["edge_tuck_deg"] = {}
for name, edge in (("neck", neck_F + neck_B[::-1][1:]), ("arm", AF + AB[::-1][1:-1]), ("hem", hem_F + hem_B[::-1][1:])):
    t = tuck(edge)
    w = edge[int(np.argmax(t))]
    report["edge_tuck_deg"][name] = dict(max=round(float(t.max()), 1), p90=round(float(np.percentile(t, 90)), 1))
    print("OUT edge tuck deg %-4s max %.1f at x %.1f y %.1f h %.0f; p90 %.1f; over 10: %d of %d" % (
        name, t.max(), P[w][0] * 1000, P[w][1] * 1000, (P[w][2] + H0) * 1000, np.percentile(t, 90), (t > 10).sum(), len(t)))


def add_rows(rows):
    out = []
    for r in rows:
        idx = []
        for p in r:
            VL.append(Vector(p))
            idx.append(len(VL) - 1)
        out.append(idx)
    return out


neck_edge = neck_F + neck_B[::-1][1:]
arm_edge = AF + AB[::-1][1:-1]
hem_edge = hem_F + hem_B[::-1][1:]
for name, edge, cyc, mids in (("neck", neck_edge, False, True), ("arm", arm_edge, True, False), ("hem", hem_edge, False, True)):
    rows = tl.turned_edge(shell, quads, edge, DEPTH[name], THICK, cyclic=cyc, mid_ends=mids)
    idx = add_rows(rows)
    fs = tl.strip_faces(quads, edge, idx, cyclic=cyc)
    per = len(edge) if cyc else len(edge) - 1
    quads_rim, quads_fac = fs[:3 * per], fs[3 * per:]
    quads += quads_rim + quads_fac
    qtag += [TAGS[name + "_rim"]] * len(quads_rim) + [TAGS[name + "_facing"]] * len(quads_fac)

if "dump" in OPT:                                   # the half shell for plotting (debug)
    np.savez(OPT["dump"], P=P, VL=np.array([v[:] for v in VL]), quads=np.array(quads), tags=np.array(qtag),
             neck=np.array(neck_F + neck_B[::-1][1:]), kind=KIND_, nq=n_q_shell)
left = ml.Part()
left.add(VL, quads, qtag)
top_part, dropped = ml.pair_welded(left, [i for i, v in enumerate(VL) if abs(v.x) < 1e-9])
obj, tris = ml.make_object("MP_CropTop", top_part, COLL, MAT, tag_attr=ATTR)
report["tris"] = tris
print("OUT crop top: verts", len(top_part.verts), "tris", tris, "tidy", dropped)

# ================================================================================================ gate
me = {"MP_CropTop": ml.world_mesh(obj, triangles=True)}
others = {o.name: ml.world_mesh(o, triangles=True) for o in bpy.data.collections[COLL].objects
          if o.type == "MESH" and o.name != "MP_CropTop" and not o.name.startswith("MP_Pin")}
own, between = ml.crossings(dict(me, **others), against=["MP_CropTop"])
t_top = BVHTree.FromPolygons(me["MP_CropTop"][0], me["MP_CropTop"][1], all_triangles=True)
report["crossings_self"] = own["MP_CropTop"]
report["crossings_between"] = {"%s/%s" % k: v for k, v in between.items()}
report["crossing_the_body"] = len(t_top.overlap(SKIN))
print("OUT self crossings", own["MP_CropTop"], "with the item's other pieces", report["crossings_between"],
      "crossing the body", report["crossing_the_body"])
if own["MP_CropTop"]:
    TV, TT = me["MP_CropTop"]
    sets = ml.keyed(TV, TT)
    poly_of = [t.polygon_index for t in obj.data.loop_triangles]
    name_of = {v: k for k, v in TAGS.items()}
    by_pair = {}
    for a, b in t_top.overlap(t_top):
        if a < b and not (sets[a] & sets[b]):
            key = tuple(sorted((name_of[top_part.tags[poly_of[a]]], name_of[top_part.tags[poly_of[b]]])))
            c = sum((TV[k] for k in TT[a]), Vector()) / 3
            by_pair.setdefault(key, []).append(c)
    report["crossings_self_by_part"] = {"/".join(k): len(v) for k, v in by_pair.items()}
    for k, v in sorted(by_pair.items(), key=lambda kv: -len(kv[1])):
        c = np.array([p[:] for p in v])
        print("OUT   %-26s %4d  x %.1f..%.1f y %.1f..%.1f h %.0f..%.0f" % (
            "/".join(k), len(v), c[:, 0].min() * 1000, c[:, 0].max() * 1000, c[:, 1].min() * 1000, c[:, 1].max() * 1000,
            (c[:, 2].min() + H0) * 1000, (c[:, 2].max() + H0) * 1000))
so = ml.skin_offsets(me["MP_CropTop"][0], SKIN)
TV_ = [v[:] for v in me["MP_CropTop"][0]]
tagv = np.zeros(len(top_part.verts), int)
for f, t in zip(top_part.faces, top_part.tags):
    for k_ in f:
        tagv[k_] = t
report["off_the_skin_mm"] = {}
for name, t in TAGS.items():
    d = so[tagv == t]
    if len(d):
        report["off_the_skin_mm"][name] = dict(min=round(float(d.min()), 2), median=round(float(np.median(d)), 2),
                                               max=round(float(d.max()), 2))
        w = np.flatnonzero(tagv == t)[int(np.argmin(d))]
        print("OUT off the skin mm %-12s min %.2f median %.2f max %.2f; least at x %.1f y %.1f h %.0f" % (
            name, d.min(), np.median(d), d.max(), TV_[w][0] * 1000, TV_[w][1] * 1000, (TV_[w][2] + H0) * 1000))

# the outline against the diagram: the front view's V and armhole, the back view's scoop, the hem
TV = me["MP_CropTop"][0]
VLf = np.array([v[:] for v in VL])
cmp = {}
vf = np.array([VLf[i] for i in neck_F])
cmp["V_edge_x_mm"] = [(h, round(float(np.interp(z_of(h), vf[:, 2], vf[:, 0])) * 1000, 1), x) for h, x in V_EDGE[::2]]
vb = np.array([VLf[i] for i in neck_B])
cmp["scoop_h_mm"] = [(x, round((float(np.interp(x * MM, vb[:, 0], vb[:, 2])) + H0) * 1000, 1), h) for x, h in SCOOP]
af = np.array([VLf[i] for i in arm_edge + arm_edge[:1]])
cmp["armhole_x_mm_by_h"] = []
for h, x in ARM_X[::2]:
    z = z_of(h)
    a, b = af[:-1], af[1:]
    m = (a[:, 2] - z) * (b[:, 2] - z) <= 0
    t = (z - a[m, 2]) / np.where(np.abs(b[m, 2] - a[m, 2]) < 1e-12, 1, b[m, 2] - a[m, 2])
    xs = a[m, 0] + (b[m, 0] - a[m, 0]) * t
    cmp["armhole_x_mm_by_h"].append((h, round(float(xs.max()) * 1000, 1) if len(xs) else None, x))
cmp["armhole_top_corner_mm"] = (round(TIP.x * 1000, 1), round((TIP.z + H0) * 1000, 1), "diagram 113 at 1535-1541")
hh = np.array([VLf[i] for i in hem_F])
cmp["hem_front_h_mm"] = [(x, round((float(np.interp(x * MM, hh[:, 0], hh[:, 2])) + H0) * 1000, 1), h) for x, h in HEM_FRONT[::2]]
hb_ = np.array([VLf[i] for i in hem_B])
cmp["hem_back_h_mm"] = [(x, round((float(np.interp(x * MM, hb_[:, 0], hb_[:, 2])) + H0) * 1000, 1), h) for x, h in HEM_BACK[::2]]
report["outline_vs_diagram"] = cmp
for k_, v in cmp.items():
    print("OUT %s (model, diagram):" % k_, v)
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / OPT.get("report", "stage3c-top.json")).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
print("OUT seconds", report["seconds"])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
