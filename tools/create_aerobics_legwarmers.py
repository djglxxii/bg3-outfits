"""Aerobics leg warmers: bulky scrunched knit tubes over the sneakers for HUM_F (projects/aerobics-footwear), stage 3d.

Reference: the turnaround sheet's leg crops (projects/aerobics/review/footwear-sheet-heights.png). Plan:
projects/aerobics/review/stage1-plan.md §4, §5.2, §5.9, Q5 and §12 (approved 2026-11-23). The user's brief: "nice and
bulky", overlapping the top of the shoe.

What the sheet shows, and where it goes:
- a flatter cuff band at the top, then 5-6 scrunched rolls down to the shoe. The rolls change the outline, so they
  are modelled; the rib knit and stitches go in the NM (stage 6).
- the warmer about as wide at the bottom as at the top (front view 26 px, 13 cm at 5 mm/px [measured]): the knit
  tube keeps much of the calf's girth down to the narrow ankle, and the slack bunches into the rolls.
- its bottom over the shoe's collar: z 0.16 at the back, 0.18 at the front (§12.2, approved), except at the front,
  where the tongue's padded top (AER_SneakerTongue) stands in front of the warmer (the sheet's 0 and 90 views; the
  user asked for it, 2026-11-23): there the warmer's hem lifts clear of the top's root and its low rolls flatten
  behind it. The top is raised
  above the sheet's 0.35 so the `shins` region can be masked (Q5): 0.395 [mine], 2.4-3.1 cm above that region's
  top edge (z 0.364-0.371 [measured]).

The warmer is one surface per leg, a radial field round the leg's smoothed axis: for each column (an angle round
the axis) a path runs up the inside lining, over the turned top edge, down the cuff, through the rolls and under the
turned bottom edge to a short lining inside. Each roll sits between two creases; the rows follow the creases, which
wave round the leg, so every crease lies on a row. Below the cuff the valleys keep to a loose tube (TUBE of the
cuff's own section), never closer than OFF_MIN to the leg nor than T + CLR to the shoe. A radial field over (angle,
height) can't fold through itself.

The shoe's top is read from a frozen data file (plan §5.9): projects/aerobics-footwear/art/source/
sneaker-under-warmers.json, the left shoe's triangles reaching above z 0.125, and the tongue's padded top on its own
("flap"). --freeze-sneaker rewrites it from the live AER_Sneaker* pieces: only for a deliberate rebuild. Crossings
are still checked against the live shoes.

The feet and shins are masked (plan §5.5, Q5): the leg under the warmer is hidden in game. The report counts the
shins vertices not covered by the warmer or the shoe (looking in from outside), and the warmer's crossings with the
visible skin above the shins region.

Numbers are [mine] unless marked, for the review sheet to confirm. Only the left warmer is built; meshlib.pair
mirrors it (the HUM_F legs mirror to 0.0001 mm median [measured 2026-11-23]).

Object (collection AER_Footwear, material AER_Footwear, face attribute AER_Region), both warmers:
  AER_LegWarmer   rolls 13, cuff 14, top edge and lining 15, bottom edge and lining 16   (Cloth_Primary)

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/create_aerobics_legwarmers.py -- [--save] [--freeze-sneaker] [--report=<json>]
      [--depth-scale=<f>]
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
FREEZE = "--freeze-sneaker" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/aerobics/review/stage3d-warmers.json"))
SHOE_FILE = ROOT / "projects/aerobics-footwear/art/source/sneaker-under-warmers.json"
SHOE_PIECES = ("AER_SneakerUpper", "AER_SneakerFacings", "AER_SneakerLaces", "AER_SneakerEyelets")
FLAP_PIECE = "AER_SneakerTongue"            # the tongue's padded top, kept apart: the warmer goes behind it
SHOE_Z_MIN = 0.125                          # frozen: the left shoe's triangles reaching above this
MM = ml.MM
COLL, MAT, ATTR, NAME = "AER_Footwear", "AER_Footwear", "AER_Region", "AER_LegWarmer"
REGIONS = dict(rolls=13, cuff=14, top=15, bottom=16)
CODE_FEET, CODE_SHINS = 150, 36             # the body's hide-region codes (G channel) [measured]

# ------------------------------------------------------------------------------- heights
Z_TOP = 0.395                               # Q5: above the shins region's top edge, 0.364-0.371 [measured]
CUFF_H = 0.040                              # the sheet's flat cuff band, the top 4 cm (§12.1 [measured])
Z_CUFF = Z_TOP - CUFF_H
Z_BOT_BACK, Z_BOT_FRONT = 0.160, 0.180      # §12.2, approved


def z_bot(th):
    """The bottom edge: 0.16 at the back (th -90 deg), 0.18 at the front (+90)."""
    return 0.5 * (Z_BOT_BACK + Z_BOT_FRONT) + 0.5 * (Z_BOT_FRONT - Z_BOT_BACK) * math.sin(th)


# ------------------------------------------------------------------------------- fit and bulk
T = 4.0 * MM                                # a bulky knit's thickness: the turned edges' diameter
OFF_CUFF = 7.0 * MM                         # the cuff off the calf's convex section; its lining sits T inside it
OFF_MIN = 6.0 * MM                          # the valleys never closer to the leg (§5.2: 6-15 mm off the calf)
CLR = 2.0 * MM                              # the knit's inner face off the shoe (§5.2: at least 1.5 mm)
TUBE = 0.83                                 # the valleys' loose tube, a fraction of the cuff's section: tuned so the
                                            # roll crests make the sheet's 13 cm width at the bottom
K_SMAX = 4.0 * MM
LINING_TOP, LINING_BOT = 0.020, 0.012       # the turned-in linings
CUFF_SECTION_Z = 0.375                      # the section the loose tube copies (the calf, nearly its widest)

# ------------------------------------------------------------------------------- rolls
N_ROLLS = 6                                 # the sheet: 5-6
ROLL_DEPTH = (11.0, 12.0, 11.0, 10.0, 9.0, 8.0)       # mm, bottom to top (§12.2: 8-12 mm)
ROLL_SPAN = (1.12, 0.95, 1.06, 0.90, 1.02, 0.95)      # relative heights, bottom to top
# Each roll hangs over the crease under it (the sheet's detail tile and leg views): its crest is low (PEAK_AT), its
# upper flank a long gentle slope, its underside a round turn-under. (1 - t^2)^e on each side.
PEAK_AT = 0.32
EXP_UNDER, EXP_OVER = 0.5, 1.0
EDGE_ROLL = 0.55                            # the bottom edge stands at this fraction of the bottom roll's depth
WAVE = 0.30                                 # the creases wave round the leg by up to this fraction of a roll's height
FILL = (0.10, 0.72)                         # a crease's floor, as a fraction of the shallower roll beside it: deep
                                            # on part of the leg, filling in elsewhere, so rolls merge and part
DEPTH_VAR = (0.28, 0.12)                    # the depth varies round the leg (once and three times round)
SEED = 23
ROLL_U = (0.0, 0.06, 0.15, 0.24, 0.32, 0.44, 0.60, 0.80)   # rows in a roll, crease (0) to crease (1)

BAND, BAND_PTS = 4.0 * MM, 3                # a short straight hem band under the bottom roll

# Behind the tongue's padded top (frozen with the shoe) the warmer keeps CLR_IN inside the top's back face: a smooth
# minimum (K_CLIP) with an allowed radius that widens round the top's edges at RATE_K per degree and above and below
# it at RATE_Z, so the low rolls ease out instead of stepping. Where that leaves no room over the shoe (near the
# top's root, close over the collar), the hem lifts clear (HEM: per angle, then rising at most HEM_SLOPE per degree
# beside the top). The warmer never goes inside the shoe.
CLR_IN, K_CLIP = 1.5 * MM, 3.0 * MM
RATE_K, RATE_Z = 0.8 * MM, 0.5              # per degree round the leg; per metre up or down
HEM_SLOPE = 1.0 * MM                        # per degree

COLS = 80                                   # columns round the leg; column 0 at the back (the plan's seam line)
CUFF_ROWS = 7
FOLD_PTS = 5

# =============================================================================== scene data
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_T = ml.world_mesh(body, triangles=True)
_col = body.data.color_attributes[0]
_g = np.zeros(len(BODY_V))
for loop in body.data.loops:                    # BYTE_COLOR reads back ~151 for the vanilla code 150
    _g[loop.vertex_index] = _col.data[loop.index].color[1] * 255
HIDDEN = (np.abs(_g - (CODE_FEET + 0.5)) < 2.5) | (np.abs(_g - (CODE_SHINS + 0.5)) < 2.5)
SHINS = np.abs(_g - (CODE_SHINS + 0.5)) < 2.5
LEG_T = [t for t in BODY_T if all(BODY_V[i].x > 0.02 and BODY_V[i].z < 0.50 for i in t)]
LEG = BVHTree.FromPolygons(BODY_V, LEG_T, all_triangles=True)


def world_left(names, z_min):
    """The left shoe's triangles (x > 0.02) reaching above z_min, from live objects, reindexed."""
    V, T3 = [], []
    for n in names:
        Vs, Fs = ml.world_mesh(bpy.data.objects[n], triangles=True)
        keep = [t for t in Fs if all(Vs[i].x > 0.02 for i in t) and max(Vs[i].z for i in t) > z_min]
        used = sorted({i for t in keep for i in t})
        new = {old: len(V) + k for k, old in enumerate(used)}
        V += [Vs[i] for i in used]
        T3 += [tuple(new[i] for i in t) for t in keep]
    return V, T3


if FREEZE:
    fv, ft = world_left(SHOE_PIECES, SHOE_Z_MIN)
    gv, gt = world_left((FLAP_PIECE,), SHOE_Z_MIN)
    SHOE_FILE.parent.mkdir(parents=True, exist_ok=True)
    SHOE_FILE.write_text(json.dumps({
        "source": "%s, world space, the left shoe's triangles reaching above z %.3f; flap: %s" % (
            ", ".join(SHOE_PIECES), SHOE_Z_MIN, FLAP_PIECE),
        "verts": [[round(float(c), 6) for c in v] for v in fv], "tris": [list(t) for t in ft],
        "flap": {"verts": [[round(float(c), 6) for c in v] for v in gv], "tris": [list(t) for t in gt]}}) + "\n",
        encoding="utf-8")
    print(f"OUT froze {len(ft)} shoe triangles and {len(gt)} of the tongue's top into {SHOE_FILE}")
if not SHOE_FILE.exists():
    raise SystemExit(f"{SHOE_FILE} is missing: run once with --freeze-sneaker")
_frozen = json.loads(SHOE_FILE.read_text(encoding="utf-8"))
SHOE_V = [Vector(v) for v in _frozen["verts"]]
SHOE_T = [tuple(t) for t in _frozen["tris"]]
SHOE = BVHTree.FromPolygons(SHOE_V, SHOE_T, all_triangles=True)
FLAP_V = [Vector(v) for v in _frozen["flap"]["verts"]]
FLAP = BVHTree.FromPolygons(FLAP_V, [tuple(t) for t in _frozen["flap"]["tris"]], all_triangles=True)

# =============================================================================== leg sections and axis
ANG = 360
LEG_Z = [round(0.100 + 0.005 * i, 3) for i in range(71)]          # 0.100 .. 0.450


def leg_hull(z, o):
    pts = []
    for k in range(ANG):
        a = math.tau * k / ANG
        hit, _, _, _ = LEG.ray_cast(Vector((o[0], o[1], z)), Vector((math.cos(a), math.sin(a), 0.0)), 0.2)
        if hit is not None:
            pts.append((round(hit.x, 6), round(hit.y, 6)))
    return ml.hull2d(pts)


_hulls, _cents = [], []
for z in LEG_Z:
    o = (0.097, -0.058)
    for _ in range(2):
        h = leg_hull(z, o)
        o = ml.poly_centroid(h)
    _hulls.append(h)
    _cents.append(o)
_c = np.array(_cents)
_cs = np.array([_c[max(0, i - 3):i + 4].mean(axis=0) for i in range(len(_c))])   # smoothed over +-15 mm
AX_X = ml.pchip(list(zip(LEG_Z, _cs[:, 0])))
AX_Y = ml.pchip(list(zip(LEG_Z, _cs[:, 1])))
LEG_R = np.array([[ml.ray_poly((AX_X(z), AX_Y(z)), (math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG)),
                               h, far=False) for k in range(ANG)] for z, h in zip(LEG_Z, _hulls)])
# The hull's long straight edges (across the shin's hollows) read as facets on a snug cuff: smooth round the leg
# (+-8 degrees) and up it (+-5 mm). Smoothing alone dips under the calf's bulges (the top lining came to 1.1 mm off
# the skin), so the smoothed radius is raised back to the hull's wherever it fell short and smoothed again lightly.
_raw = LEG_R


def _smooth(R, da, dz):
    R = np.mean([np.roll(R, s, axis=1) for s in range(-da, da + 1)], axis=0)
    return np.array([R[max(0, i - dz):i + dz + 1].mean(axis=0) for i in range(len(R))])


LEG_R = _smooth(np.maximum(_smooth(_raw, 8, 1), _raw), 4, 0)


def grid(table, zs, z, th):
    """Bilinear lookup in a (height, angle) table, angles 0..ANG round."""
    zc = min(max(z, zs[0]), zs[-1])
    f = (zc - zs[0]) / (zs[1] - zs[0])
    i = min(int(f), len(zs) - 2)
    w = f - i
    fk = (th % math.tau) / math.tau * ANG
    k = int(fk) % ANG
    k1 = (k + 1) % ANG
    u = fk - int(fk)
    a = table[i][k] * (1 - u) + table[i][k1] * u
    b = table[i + 1][k] * (1 - u) + table[i + 1][k1] * u
    return a * (1 - w) + b * w


def r_leg(th, z):
    return grid(LEG_R, LEG_Z, z, th)


def axis(z):
    return AX_X(z), AX_Y(z)


# =============================================================================== the shoe's envelope
SHOE_Z = [round(0.130 + 0.002 * i, 3) for i in range(50)]          # 0.130 .. 0.228
_rs = np.zeros((len(SHOE_Z), ANG))
for i, z in enumerate(SHOE_Z):
    cx, cy = axis(z)
    for k in range(ANG):
        d = Vector((math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG), 0.0))
        o = Vector((cx, cy, z))
        hit, _, _, _ = SHOE.ray_cast(o + d * 0.2, -d, 0.2)
        _rs[i, k] = (Vector((hit.x, hit.y, 0)) - Vector((cx, cy, 0))).length if hit is not None else 0.0
# the envelope: the outermost shoe surface within 2 degrees, from 4 mm below to 14 mm above (the bottom lining)
_ang = np.max([np.roll(_rs, s, axis=1) for s in range(-2, 3)], axis=0)
SHOE_R = np.array([_ang[max(0, i - 2):i + 8].max(axis=0) for i in range(len(SHOE_Z))])


def r_shoe(th, z):
    if z > SHOE_Z[-1] or z < SHOE_Z[0] - 0.004:
        return 0.0
    return grid(SHOE_R, SHOE_Z, z, th)


def table1(tab, th):
    fk = (th % math.tau) / math.tau * ANG
    k = int(fk) % ANG
    u = fk - int(fk)
    return tab[k] * (1 - u) + tab[(k + 1) % ANG] * u


def front_deg(th):
    """Signed degrees from straight ahead (+y), positive toward the outside (+x)."""
    return -(((math.degrees(th) - 90.0) + 180.0) % 360.0 - 180.0)


# The padded top's back face (rays out from the axis), less CLR_IN: the allowed radius, then widened as a cone.
FZ = [round(0.170 + 0.002 * i, 3) for i in range(36)]              # 0.170 .. 0.240
_fb = np.full((len(FZ), ANG), np.inf)
for i, z in enumerate(FZ):
    cx, cy = axis(z)
    for k in range(ANG):
        d = Vector((math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG), 0.0))
        hit = FLAP.ray_cast(Vector((cx, cy, z)), d, 0.2)[0]
        if hit is not None:
            _fb[i, k] = (Vector((hit.x, hit.y, 0)) - Vector((cx, cy, 0))).length - CLR_IN
ALLOW = _fb.copy()
for dz in range(-12, 13):
    src = np.full_like(_fb, np.inf)
    if dz >= 0:
        src[:len(FZ) - dz] = _fb[dz:]
    else:
        src[-dz:] = _fb[:dz]
    for dk in range(-20, 21):
        ALLOW = np.minimum(ALLOW, np.roll(src, -dk, axis=1) + math.hypot(RATE_K * dk, RATE_Z * 0.002 * dz))
# the hem's lowest edge per angle: above the highest height where the allowed radius leaves no room over the shoe
_hem = np.zeros(ANG)
for k in range(ANG):
    th = math.tau * k / ANG
    for i in range(len(FZ) - 1, -1, -1):
        if ALLOW[i, k] < r_shoe(th, FZ[i]) + T + CLR + 0.5 * MM:
            _hem[k] = FZ[i] + 0.002 + T / 2 + 0.5 * MM
            break
HEM = np.max([np.roll(_hem, s) - HEM_SLOPE * abs(s) for s in range(-25, 26)], axis=0)
HEM = np.mean([np.roll(HEM, s) for s in range(-3, 4)], axis=0)
_span = [front_deg(math.tau * k / ANG) for k in range(ANG) if np.isfinite(_fb[:, k]).any()]
FLAP_SPAN = (min(_span), max(_span))


def allow(th, z):
    if z < FZ[0] or z > FZ[-1]:
        return math.inf
    return grid(ALLOW, FZ, z, th)


def smin(a, b, k=K_CLIP):
    if not math.isfinite(b):
        return a
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k / 4


def smax(a, b, k=K_SMAX):
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k / 4


# =============================================================================== rolls
rng = np.random.RandomState(SEED)
_span = np.array(ROLL_SPAN) / sum(ROLL_SPAN)
B0 = np.concatenate([[0.0], np.cumsum(_span)])                     # crease heights in s (0 bottom edge, 1 cuff)
PH = rng.uniform(0, math.tau, (N_ROLLS + 1, 8))


def creases(th):
    """The creases' heights in s at angle th: the ends fixed, the inner ones waving round the leg (once, twice
    and three times round). Neighbours keep at least 40% of a roll between them."""
    b = B0.copy()
    for k in range(1, N_ROLLS):
        span = min(_span[k - 1], _span[k])
        b[k] += WAVE * span * (0.5 * math.sin(th + PH[k, 0]) + 0.3 * math.sin(2 * th + PH[k, 1])
                               + 0.2 * math.sin(3 * th + PH[k, 4]))
    return b


DEPTH_SCALE = float(OPT.get("depth-scale", 1.0))   # a trial: every roll's depth times this


def depth(k, th):
    return DEPTH_SCALE * ROLL_DEPTH[k] * MM * (1 + DEPTH_VAR[0] * math.sin(th + PH[k, 2]) + DEPTH_VAR[1] * math.sin(3 * th + PH[k, 3]))


def floor(c, th):
    """The height of crease c's floor over the valley tube: the bottom edge stands out as a hem roll, the cuff's
    junction is flush, and an inner crease fills in over part of the leg."""
    if c == 0:
        return EDGE_ROLL * depth(0, th)
    if c == N_ROLLS:
        return 0.0
    w = ml.smoothstep(-0.3, 1.0, 0.7 * math.sin(th + PH[c, 5]) + 0.3 * math.sin(2 * th + PH[c, 6]))
    return (FILL[0] + (FILL[1] - FILL[0]) * w) * min(depth(c - 1, th), depth(c, th))


def bump(k, u, th):
    """Roll k's bulge at u (0 the crease under it, 1 the crease over it), from each crease's floor up to the
    crest. Each side matches the roll next to it at their shared crease."""
    d = depth(k, th)
    if u < PEAK_AT:
        t, e, base = (u - PEAK_AT) / PEAK_AT, EXP_UNDER, floor(k, th)
    else:
        t, e, base = (u - PEAK_AT) / (1 - PEAK_AT), EXP_OVER, floor(k + 1, th)
    return base + (d - base) * max(0.0, 1 - t * t) ** e


def r_cuff(th, z):
    return r_leg(th, z) + OFF_CUFF


def r_valley(th, z, s):
    tube = TUBE * r_cuff(th, CUFF_SECTION_Z)
    r = smax(smax(r_leg(th, z) + OFF_MIN, tube), r_shoe(th, z) + T + CLR)
    w = ml.smoothstep(B0[-2] + PEAK_AT * _span[-1], 1.0, s)          # the top roll's upper flank meets the cuff
    return r * (1 - w) + r_cuff(th, Z_CUFF) * w


# =============================================================================== the surface
def column(th):
    """The path at angle th: [(r, z, region)], from the top lining's lower end to the bottom lining's upper end."""
    path = []
    rc = r_cuff(th, Z_TOP - T / 2)
    for i in range(3):                                             # top lining, going up
        z = Z_TOP - LINING_TOP + i * (LINING_TOP - T / 2) / 3
        path.append((r_cuff(th, z) - T, z, "top"))
    for i in range(FOLD_PTS):                                      # over the top edge, inside to outside
        a = math.pi * (1 - i / (FOLD_PTS - 1))
        path.append((rc - T / 2 + T / 2 * math.cos(a), Z_TOP - T / 2 + T / 2 * math.sin(a), "top"))
    for i in range(1, CUFF_ROWS + 1):                              # down the cuff
        z = Z_TOP - T / 2 - i * (Z_TOP - T / 2 - Z_CUFF) / CUFF_ROWS
        path.append((r_cuff(th, z), z, "cuff"))
    b = creases(th)
    zb = max(z_bot(th), table1(HEM, th))                           # lifted clear of the tongue's top at the front
    ze = zb + BAND                                                 # where the rolls end
    for k in range(N_ROLLS - 1, -1, -1):                           # the rolls, top to bottom; each from just
        for u in reversed(ROLL_U):                                 # under its upper crease (the roll over it,
            s = b[k] + u * (b[k + 1] - b[k])                       # or the cuff's last row) down to its lower one
            z = ze + s * (Z_CUFF - ze)
            path.append((smin(r_valley(th, z, s) + bump(k, u, th), allow(th, z)), z, "rolls"))
    re_ = path[-1][0]
    for i in range(1, BAND_PTS + 1):                               # the hem band
        z = ze - BAND * i / BAND_PTS
        path.append((smin(re_, allow(th, z)), z, "bottom"))
    r0, z0 = path[-1][0], path[-1][1]
    for i in range(1, FOLD_PTS):                                   # under the bottom edge, outside to inside
        a = -math.pi * i / (FOLD_PTS - 1)
        path.append((r0 - T / 2 + T / 2 * math.cos(a), z0 + T / 2 * math.sin(a), "bottom"))
    for i in range(1, 4):                                          # bottom lining, going up
        path.append((r0 - T, z0 + i * LINING_BOT / 3, "bottom"))
    return path


def column_rows(th):
    out = []
    for r, z, reg in column(th):
        cx, cy = axis(z)
        out.append((Vector((cx + r * math.cos(th), cy + r * math.sin(th), z)), reg))
    return out


thetas = [-math.pi / 2 + math.tau * j / COLS for j in range(COLS)]   # column 0 at the back
cols = [column_rows(th) for th in thetas]
NR = len(cols[0])
assert all(len(c) == NR for c in cols)
verts = [p for c in cols for p, _ in c]
faces, tags = [], []
for j in range(COLS):
    j1 = (j + 1) % COLS
    for i in range(NR - 1):
        a, b, c, d = j * NR + i, j1 * NR + i, j1 * NR + i + 1, j * NR + i + 1
        faces.append((a, b, c, d))
        tags.append(REGIONS[cols[j][i + 1][1]])                    # the region of the row it runs down to
# outward on the cuff: flip every face if the first cuff face at the back points in
i_cuff = next(i for i in range(NR - 1) if cols[0][i][1] == "cuff" and cols[0][i + 1][1] == "cuff")
f0 = faces[i_cuff]
n0 = ml.newell(verts, f0)
radial = verts[f0[0]] - Vector((*axis(verts[f0[0]].z), verts[f0[0]].z))
if n0.dot(radial) < 0:
    faces = [tuple(reversed(f)) for f in faces]
left = ml.Part()
left.add(verts, faces, tags)
_, n_tris = ml.make_object(NAME, ml.pair(left), COLL, MAT, tag_attr=ATTR, sharp_angle=None)
print(f"OUT warmers tris {n_tris} (both legs); rows {NR}, columns {COLS}")
_zb = [max(z_bot(th), table1(HEM, th)) - z_bot(th) for th in thetas]
TUCK_INFO = dict(flap_span_deg=[round(x, 1) for x in FLAP_SPAN],
                 hem_lift_mm=round(max(_zb) * 1000, 1), columns_lifted=sum(1 for x in _zb if x > 0.001),
                 columns_clipped=sum(1 for th in thetas if any(allow(th, z) < 0.2 for z in FZ)),
                 allowed_front_mm={f"{z:.3f}": round(min(allow(math.pi / 2 + math.radians(d), z) for d in
                                                         range(-5, 6)) * 1000, 1) for z in (0.20, 0.21, 0.22)})
print("OUT tuck", TUCK_INFO)

# =============================================================================== checks
W = ml.world_mesh(bpy.data.objects[NAME], triangles=True)
live = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in
        ("AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings", "AER_SneakerEyelets", "AER_SneakerLaces",
         FLAP_PIECE)}
own, pairs = ml.crossings({NAME: W, **live}, against=list(live))
own = {NAME: own[NAME]}
pairs = {f"{a} x {b}": v for (a, b), v in pairs.items() if a == NAME}
print("OUT crossings: self", own, "with the live shoes", pairs)
# visible skin: body triangles not wholly in the hidden codes
VIS_T = [t for t in BODY_T if not all(HIDDEN[i] for i in t) and all(BODY_V[i].x > 0.02 and BODY_V[i].z < 0.5
                                                                     for i in t)]
_, skin_pairs = ml.crossings({NAME: W, "visible skin": (BODY_V, VIS_T)}, against=["visible skin"])
skin_x = sum(v for (a, b), v in skin_pairs.items() if a == NAME)
print("OUT crossings with the visible skin", skin_x)
# the cuff's offsets off the skin, and its lining's
cuff_v = [verts[j * NR + i] for j in range(COLS) for i in range(NR) if cols[j][i][1] == "cuff"]
lin_v = [verts[j * NR + i] for j in range(COLS) for i in range(3)]
off_c = ml.skin_offsets(cuff_v, LEG)
off_l = ml.skin_offsets(lin_v, LEG)
print(f"OUT cuff off the skin: min {off_c.min():.1f} median {np.median(off_c):.1f} mm; "
      f"top lining min {off_l.min():.1f} median {np.median(off_l):.1f} mm")
# clearance of the bottom edge and lining off the live shoe
shoe_tree = BVHTree.FromPolygons(*world_left(SHOE_PIECES, SHOE_Z_MIN), all_triangles=True)
low_v = [verts[j * NR + i] for j in range(COLS) for i in range(NR) if cols[j][i][1] in ("bottom", "rolls")
         and verts[j * NR + i].z < 0.215]
d_shoe, p_shoe = ml.clearance(low_v, shoe_tree)
print(f"OUT nearest the shoe: {d_shoe:.2f} mm at {[round(c, 4) for c in p_shoe]}")
flap_tree = BVHTree.FromPolygons(*world_left((FLAP_PIECE,), SHOE_Z_MIN), all_triangles=True)
d_flap, p_flap = ml.clearance([v for v in verts if v.z < 0.26], flap_tree)
print(f"OUT nearest the tongue's top: {d_flap:.2f} mm at {[round(c, 4) for c in p_flap]}")
# coverage: a horizontal sight line from outside toward the axis, through each shins vertex, meets the warmer or the
# shoe (the hidden shin itself draws nothing, so what is behind it counts: the tuck lies inside the shin's front)
wt = BVHTree.FromPolygons(*W, all_triangles=True)
shoe_all = BVHTree.FromPolygons(*world_left(("AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings",
                                             "AER_SneakerLaces", "AER_SneakerEyelets", FLAP_PIECE), -1.0),
                                all_triangles=True)
shin_pts = [BODY_V[i] for i in range(len(BODY_V)) if SHINS[i] and BODY_V[i].x > 0.02]
bare = []
for p in shin_pts:
    cx, cy = axis(p.z)
    d = Vector((p.x - cx, p.y - cy, 0.0))
    if d.length < 1e-6:
        continue
    d.normalize()
    far = Vector((cx, cy, p.z)) + d * 0.2
    hit_w = wt.ray_cast(far, -d, 0.2)[0]
    hit_s = shoe_all.ray_cast(far, -d, 0.2)[0]
    if hit_w is None and hit_s is None:
        bare.append(p)
print(f"OUT shins vertices: {len(shin_pts)}, {len(bare)} with nothing on their sight line from outside",
      [[round(c, 4) for c in p] for p in bare[:6]])
# outline: width and depth of the crests and of the cuff, per height band
lv = [v for v in verts]
bands = {}
for lo, hi in ((0.17, 0.20), (0.20, 0.24), (0.24, 0.28), (0.28, 0.32), (0.32, 0.355), (0.355, 0.395)):
    sel = [v for v in lv if lo <= v.z < hi]
    if sel:
        bands[f"{lo:.3f}-{hi:.3f}"] = dict(width_cm=round((max(v.x for v in sel) - min(v.x for v in sel)) * 100, 1),
                                          depth_cm=round((max(v.y for v in sel) - min(v.y for v in sel)) * 100, 1))
print("OUT outline", bands)
zs = [v.z for v in lv]
report = dict(tris=n_tris, rows=NR, columns=COLS, crossings_self=own, crossings_shoes=pairs,
              crossings_visible_skin=skin_x, z_range=[round(min(zs), 4), round(max(zs), 4)],
              cuff_off_skin_mm=dict(min=round(float(off_c.min()), 1), median=round(float(np.median(off_c)), 1)),
              top_lining_off_skin_mm=dict(min=round(float(off_l.min()), 1), median=round(float(np.median(off_l)), 1)),
              nearest_shoe_mm=round(d_shoe, 2), nearest_tongue_top_mm=round(d_flap, 2), shins=dict(vertices=len(shin_pts), not_covered=len(bare)),
              outline=bands, z_top=Z_TOP, z_bottom=[Z_BOT_BACK, Z_BOT_FRONT], rolls=N_ROLLS,
              roll_depth_mm=list(ROLL_DEPTH), tuck=TUCK_INFO, frozen_shoe=str(SHOE_FILE.relative_to(ROOT)))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
print("OUT report", REPORT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
