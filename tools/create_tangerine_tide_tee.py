"""Tangerine Tide tee (HUM_F, rest pose), stage 3 clay: cut from the Y2K Street Outfit's tee, which passed in game.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\tangerine-tide.blend --python-exit-code 1
      --python tools/create_tangerine_tide_tee.py -- [--save | --copy=<blend>] [--report=<json>]
      [--hem=<cm> --tuck=<cm> --press=<cm>,<cm> --hem-paint=<cm> --k-back=<pull> --bust-smooth=<passes> --cleav-deg=<a>,<b> --cleav-z=<z0>,<z1>,<z2>,<z3> --keep-y2k]

2026-12-14 (copper redo), the user: untucked, "a slight gap between the skirt and the tee", skin showing. Run with the
hem above the skirt's waistband and --press below the hem (nothing pressed onto the body); --tuck is then only a ring
of the mesh between the hem and the painted band's top.

Construction: projects/tangerine-tide/reference/pack/pieces.json v6 (tee_body, tee_sleeves; stations). Since 2026-12-11
(the user) the V-neck band and the hem band are painted on the tee, like the stripes: the tee is one piece, TT_Tee, and
it is tucked into the skirt (the skirt's waistband goes over it).

Route (modelling.md, "Reusing a garment that passed in game: lift the shipped mesh, don't regenerate it"): the shipped
Y2K_Tee is read from reference/game/workbench/y2k.blend (same HUM_F body, 0.0 mm apart). Kept: its front, back and sleeve
panels (one connected shell, shoulder, side and armhole seams welded), its neckline at the back and over the shoulders,
its armholes and sleeve caps. Cut: its lettuce hem with the 4 rows above it, the last 3 rows of each sleeve (their hem
flares), its neckband and facings, and the front of its crew neck (recut to a V).
Grown, each from the edge it continues:
- the body, from the cut row down to its turned hem at z 115.9 cm above the sole, one ring per column, level, with rings
  at z 120.0 (the painted hem band's top) and 117.9 (the skirt's waistband top);
- the sleeves, 25 mm further down the arm than the Y2K hem, each column carried on along its own line;
- the V: the tee's own edge, its point placed so a band painted 20 mm wide inside it has its lower point at z 143.5.
The torso is then solved as a stretched membrane (radial moves only, rows and columns kept): it lies 4 mm off the
trunk's tape-measure line (the convex hull of its section) wherever that is convex, spans the cleavage, the spine and
the hollow under the bust, and round the sides and back is drawn gently in to show the waist; behind, it reaches up to
the back neck edge (pass 3). It is handed over to the Y2K tee through a smooth weight, r = Y2K + w (membrane - Y2K).
Below the skirt's waistband top the tee is pressed onto the body (tucked in; its hem at z 115.9). The underarm is
smoothed. Finally her left half is rebuilt as the mirror of her right half (pass 3), welded on the centre line.
Every edge is a turned edge: an inner and an outer layer closed by a rounded fold (meshlib.thick_sheet). Stripes and
bands are texture, not mesh. No weights, no UVs (a later stage).
"""
import json
import math
import sys
from collections import Counter, deque
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdsew  # noqa: E402
import toplib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
# 2026-12-14, the user ("yes, make that change"): keep the shipped Y2K tee's surface where it exists, as the Pop Princess
# covered tee did; only the rows grown below its cut hem are new, each column falling plumb from the cut and kept
# 4 mm off the trunk's smoothed hull. No reshaping of the torso (membrane, cleavage span, rounding, underarm smoothing).
KEEP_Y2K = "--keep-y2k" in ARGS
JOIN_SMOOTH, JOIN_SIGMA = int(OPT.get("join-smooth", 300)), 0.03   # the join's smoothing: passes, band (m) [mine]
REPORT = Path(OPT.get("report", "projects/tangerine-tide-clothes/review/tee-clay.json"))
REPORT = REPORT if REPORT.is_absolute() else ROOT / REPORT
MM = ml.MM
BODY = "HUM_F_NKD_Body_A_Mesh"
Y2K = ROOT / "reference/game/workbench/y2k.blend"
COLL, ATTR = "TT_ClothesItem", "TT_Region"
NAMES = ("TT_Tee",)
ST = json.loads((ROOT / "projects/tangerine-tide/reference/pack/pieces.json").read_text(encoding="utf-8"))["stations"]

# ------------------------------------------------------------------------------------------------ design
OFF = 4.0 * MM               # the Y2K tee's cloth offset off the fit body (its outer face) [source]
T_TEE = 2.0 * MM             # thickness [brief, pieces.json]
PAINT_W = 20.0 * MM          # the painted neck band's width inside the neck edge [pieces.json neck_band]
PAINT_V_CM = 143.5           # the painted band's lower point at the V [audit-sheet edge table]
V_OPEN_CM0 = 146.94          # first guess at the V opening's point (pass 1's band inner mitre point) [coordinator]
HEM_EDGE_CM = float(OPT.get("hem", 115.9))          # the tee's turned hem, its lowest point: tucked into the skirt's waistband (z 114.2-117.9) [coordinator, pass 3]
TUCK_CM = float(OPT.get("tuck", 117.9))              # the waistband's top: a ring of the mesh lies there; visible cloth ends there [coordinator]
PRESS_CM = tuple(float(v) for v in OPT.get("press", "118.5,119.0").split(","))    # pressed onto the body below 118.5, free cloth above 119.0 [coordinator]
HEM_PAINT_CM = float(OPT.get("hem-paint", 120.0))         # the painted hem band's top: a ring of the mesh lies there [coordinator]
Y_JOIN = -0.010              # the V's arm joins the Y2K neckline 24 mm in front of the shoulder seam (y -0.034) [mine]
SLEEVE_EXT = 25.0 * MM       # the sleeves carried on down the arm: Y2K's ends at 0.33 of shoulder-to-elbow, the source's at 0.42-0.44 [mine]
SLV_GAP = 5.0 * MM           # the sleeve's least gap to the arm (the Y2K hem's: 5.4-7.2 mm) [mine]
CUT_ROW = 4                  # the Y2K hem's rows dropped (waves within 15 mm of the edge)
SLV_CUT = 3                  # the Y2K sleeve rows dropped (its last row flares 1.2 mm) [mine]
ROW_H = 4.4 * MM             # the new rows' spacing: the Y2K rows' own near the cut [measured]
FULL_DEG = (60.0, 110.0)     # the first guess: taut from the bust within 60 deg of the front [mine]
W_BACK = 0.3                 # the first guess's share of the hollow spanned at the sides and back [mine]
Z_UH_TOP = 1.41              # the first guess's taut columns' top [mine]
Z_FIELD = (1.34, 1.41)       # the first guess: Y2K rows fully on it below 1.34, the Y2K tee kept above 1.41 [mine]
SIG_Z, SIG_DEG = 4 * MM, 2.0  # the hull's smoothing: 4 mm up and down, 2 deg round [mine]
CLEAV_SPAN = 0.82            # the knit spans 82% of the cleavage's depth (it dips at most about 7 mm) [mine, pass 2]
CLEAV_DEG = tuple(float(v) for v in OPT.get("cleav-deg", "20,35").split(","))
CLEAV_Z = tuple(float(v) for v in OPT.get("cleav-z", "1.32,1.34,1.43,1.45").split(","))   # within 20 deg of the front, between z 1.34 and 1.43 [mine]
ROUND_ITER, ROUND_SINK = 60, 1.5 * MM   # the bust's creases rounded: 60 passes, the cloth may sink 1.5 mm into its offset,
ROUND_DEG, ROUND_Z = (50.0, 80.0), (1.27, 1.30)   # within 50 deg of the front (none past 80), above z 1.30 [mine, pass 2]
MEM_ITER, MEM_LAMBDA = 3000, 0.5   # the membrane's relaxation [mine]
K_BACK, K_DEG = float(OPT.get("k-back", 0.01)), (60.0, 110.0)  # its pull in toward the body: none within 60 deg of the front (taut from the bust),
                                     # 0.01 past 110 deg (it then follows hollows wider than about 15 mm: the waist) [mine]
BUST_SMOOTH = int(OPT.get("bust-smooth", 0))   # 2026-12-14: smoothing passes over the upper bust after the hand-over
BUST_SMOOTH_Z = (1.400, 1.415, 1.475, 1.500)   # its band: above the nipple outline (z 1.39), up to the shoulders [mine]
BUST_SMOOTH_MAX = float(OPT.get("bust-smooth-max", 3.0)) * MM   # how far it may move the cloth either way [mine]
BUST_SMOOTH_DEG = (50.0, 75.0)   # within 50 deg of the front (none past 75) [mine]
MEM_TOP = (1.43, 1.48)       # the membrane fades out to the Y2K tee between these heights (shoulders, back neck) [mine]
MEM_TOP_BACK = (1.505, 1.535)  # behind, it reaches up to the back neck edge (pass 3) [mine]
MEM_BACK_DEG = (60.0, 120.0)   # front to back hand-over of that top, by angle from the front [mine]
HAND_Z = (1.445, 1.478)        # the tape line hands over to the Y2K tee's own line below the table's top [mine]
TUCK_OFF = 4.0 * MM            # the tuck: the outer face 4 mm off the skin under the waistband (limit 4.5) [coordinator]
MEM_ARM = (5 * MM, 30 * MM)  # and toward the armhole seams [mine]
MEM_FLAT = (0.75, 0.92)      # and where the surface faces up or down (|normal z|), where a radial move would slide it
                             # (pass 3: from 0.6-0.85, which handed the upper slope of the bust back to the Y2K tee) [mine]
UA_R, UA_ITER = 0.08, 80     # the underarm smoothing: within 80 mm of the armhole's lowest point, 80 Taubin passes [mine]
ARMBAND = (25 * MM, 50 * MM)  # and within 25 mm (none past 50) of the armhole seams below z 1.44 [mine]
SKIN_MIN = 3.0 * MM          # the smoothing keeps the outer face this far off the skin [mine]
TAGS = dict(front=60, back=61, sleeve=62, inner=70, lip=71)

body = bpy.data.objects[BODY]
BV = np.array([body.matrix_world @ v.co for v in body.data.vertices])
SOLE = float(BV[:, 2].min())


def zw(cm):
    return SOLE + cm / 100.0


Z_PAINT_V, Z_HEM, Z_120 = zw(PAINT_V_CM), zw(HEM_EDGE_CM), zw(HEM_PAINT_CM)
Z_TB = Z_HEM + T_TEE / 2                              # the sheet's bottom ring; the turned edge's fold reaches Z_HEM
Z_TUCK, Z_PRESS = zw(TUCK_CM), (zw(PRESS_CM[0]), zw(PRESS_CM[1]))
print(f"OUT sole {SOLE:.4f}; painted V point z {Z_PAINT_V:.4f}; ring z {Z_120:.4f}; hem fold z {Z_HEM:.4f}, sheet edge {Z_TB:.4f}")

# ------------------------------------------------------------------------------------------------ the body
Vb, Fb = ml.world_mesh(body)
Vh, Fh = tl.grab_head(ROOT / tl.HEAD_B)
SKIN = BVHTree.FromPolygons(Vb + Vh, [tuple(f) for f in tl.tri_list(Fb)] + [tuple(i + len(Vb) for i in f) for f in tl.tri_list(Fh)],
                            all_triangles=True)
ARMG = {g.index for g in body.vertex_groups if any(k in g.name.lower() for k in ("shoulder", "elbow", "wrist", "finger"))}
TRUNK = np.array([sum(e.weight for e in v.groups if e.group in ARMG) <= 0.5 for v in body.data.vertices])
EB = np.array([e.vertices[:] for e in body.data.edges])
EB = EB[TRUNK[EB[:, 0]] & TRUNK[EB[:, 1]]]
EA, EZ = BV[EB[:, 0]], BV[EB[:, 1]]


def section_hull(z):
    m = (EA[:, 2] - z) * (EZ[:, 2] - z) < 0
    a, b = EA[m], EZ[m]
    q = a + (b - a) * ((z - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None]
    return np.array(ml.hull2d([tuple(p) for p in q[:, :2]]))


AXY = float(np.mean([ml.poly_centroid([tuple(p) for p in section_hull(z)])[1] for z in (1.20, 1.25, 1.30)]))
HZ = np.arange(1.140, 1.482, 0.002)
HA = np.radians(np.arange(0, 360, 1.0))           # 0 = her front (+y), 90 = +x


def radii(H):
    a = H - np.array([0.0, AXY])
    e = np.roll(a, -1, 0) - a
    out = np.zeros(len(HA))
    for i, t in enumerate(HA):
        d = np.array([math.sin(t), math.cos(t)])
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / den
            u = (a[:, 0] * d[1] - a[:, 1] * d[0]) / den
        ok = (np.abs(den) > 1e-12) & (s > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
        out[i] = s[ok].max()
    return out


RT = np.array([radii(section_hull(z)) for z in HZ])
print(f"OUT trunk hull table {RT.shape}, axis y {AXY:.4f}")


def table_at(T, z, th):
    """A table over (HZ, 1-degree angles) at height z and angle th (radians), bilinear; arrays."""
    z, th = np.broadcast_arrays(np.asarray(z, float), np.asarray(th, float))
    fz = np.clip((z - HZ[0]) / (HZ[1] - HZ[0]), 0, len(HZ) - 1.001)
    j = np.floor(fz).astype(int)
    tz = fz - j
    fa = (np.degrees(th) % 360.0)
    k = np.floor(fa).astype(int) % 360
    ta = fa - np.floor(fa)
    k1 = (k + 1) % 360
    return (T[j, k] * (1 - ta) + T[j, k1] * ta) * (1 - tz) + (T[j + 1, k] * (1 - ta) + T[j + 1, k1] * ta) * tz


def hull_r(z, th):
    """The trunk hull's radius at height z and angle th (radians): the exact sections (measures)."""
    return table_at(RT, z, th)


def gauss(A, axis, sigma, wrap):
    """A table smoothed along one axis (sigma in samples); the angle axis wraps, the height axis holds its ends."""
    n = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / sigma) ** 2)
    k /= k.sum()
    A = np.moveaxis(A, axis, 0)
    B = np.concatenate([A[-n:], A, A[:n]]) if wrap else np.concatenate([np.repeat(A[:1], n, 0), A, np.repeat(A[-1:], n, 0)])
    out = sum(k[i] * B[i:i + len(A)] for i in range(2 * n + 1))
    return np.moveaxis(out, 0, axis)


# the knit's own line: the sections' hull smoothed up and down (the sections of a triangle mesh kink at its vertex rows)
# and a little round; it may dip under the exact hull by a fraction of a millimetre, inside the 4 mm offset
RTS = gauss(gauss(RT, 0, SIG_Z / (HZ[1] - HZ[0]), False), 1, SIG_DEG, True)
print(f"OUT smoothed hull: dips under the exact hull at most {(RT - RTS).max() / MM:.2f} mm")


def hull_rs(z, th):
    return table_at(RTS, z, th)



def polar(P):
    return np.arctan2(P[:, 0], P[:, 1] - AXY), np.hypot(P[:, 0], P[:, 1] - AXY)


def from_polar(th, r, z):
    return np.c_[r * np.sin(th), AXY + r * np.cos(th), z]


def upper_hull(z, r):
    """The concave majorant of the points (z, r): cloth taut down a column, never inside any point."""
    o = np.argsort(z)
    h = []
    for p in zip(np.asarray(z)[o], np.asarray(r)[o]):
        while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) >= 0:
            h.pop()
        h.append(p)
    h = np.array(h)
    return lambda q: np.interp(q, h[:, 0], h[:, 1])


# ------------------------------------------------------------------------------------------------ the shipped Y2K tee
with bpy.data.libraries.load(str(Y2K), link=False) as (src, dst):
    dst.objects = ["Y2K_Tee"]
src_ob = dst.objects[0]
P0 = np.array([src_ob.matrix_world @ v.co for v in src_ob.data.vertices])
TG0 = np.array([d.value for d in src_ob.data.attributes["Y2K_Region"].data])
F0 = [tuple(p.vertices) for p in src_ob.data.polygons]
src_me = src_ob.data
bpy.data.objects.remove(src_ob, do_unlink=True)
bpy.data.meshes.remove(src_me)
print(f"OUT shipped Y2K_Tee: {len(P0)} vertices, {len(F0)} faces, tags {dict(sorted(Counter(TG0.tolist()).items()))}")
SHELL_F = [i for i, t in enumerate(TG0) if t in (60, 61, 62)]
OLD_BAND_F = [i for i, t in enumerate(TG0) if t == 63]
P = P0.copy()
adj, vtags = {}, {}
for i in SHELL_F:
    f = F0[i]
    for a, b in zip(f, f[1:] + f[:1]):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    for v in f:
        vtags.setdefault(v, set()).add(TG0[i])
ecount = Counter((min(a, b), max(a, b)) for i in SHELL_F for a, b in zip(F0[i], F0[i][1:] + F0[i][:1]))
BOUND = {v for e, c in ecount.items() if c == 1 for v in e}
TORSO = np.array([v in vtags and vtags[v] <= {60, 61} for v in range(len(P0))])
SLEEVE = np.array([v in vtags and 62 in vtags[v] for v in range(len(P0))])

# mirror partners of the shell (the shipped shell is mirror-exact above the waves)
kd = KDTree(len(P0))
for v in adj:
    kd.insert(P0[v], v)
kd.balance()
PART = np.full(len(P0), -1)
for v in adj:
    co, j, d = kd.find((-P0[v, 0], P0[v, 1], P0[v, 2]))
    if d < 1e-5:
        PART[v] = j

# ------------------------------------------------------------------------------------------------ 1. the body carried on to the hem
hem = [v for v in BOUND if TORSO[v] and P0[v, 2] < 1.30]
dist = {v: 0 for v in hem}
q = deque(hem)
while q:
    v = q.popleft()
    for u in adj[v]:
        if u not in dist and TORSO[u]:
            dist[u] = dist[v] + 1
            q.append(u)
base = [v for v, d in dist.items() if d == CUT_ROW]
assert len(base) == len(hem) == 208, (len(base), len(hem))
thb, _ = polar(P[base])
base = [base[i] for i in np.argsort(thb)]
NC = len(base)
th_c, _ = polar(P[base])
N_UP = max(2, int(round((float(np.mean(P[base, 2])) - Z_120) / ROW_H)))
N_D1 = max(2, int(round((Z_120 - Z_TUCK) / ROW_H)))
N_D2 = max(2, int(round((Z_TUCK - Z_TB) / ROW_H)))
N_DN = N_D1 + N_D2
N_NEW = N_UP + N_DN
zs_new = np.array([np.r_[np.linspace(P[base[c], 2], Z_120, N_UP + 1), np.linspace(Z_120, Z_TUCK, N_D1 + 1)[1:],
                         np.linspace(Z_TUCK, Z_TB, N_D2 + 1)[1:]] for c in range(NC)])
print(f"OUT new rings: {N_UP} down to z 120.0, {N_D1} to z 117.9, {N_D2} on to the hem (rings {N_UP} and {N_UP + N_D1})")
# the first guess (the membrane below finishes it): the torso's line from the waist up to the bust: the knit close on the body (the smoothed hull + 4 mm), and down each
# angle's column taut over hollows (the concave majorant from the waist to Z_UH_TOP): fully at the front, where it runs
# from the bust down to the waist, partly round the sides and the back, where a close knit still shows the waist
HSO = RTS + OFF
FT = HSO.copy()
zm = (HZ >= Z_TB - 3 * MM) & (HZ <= Z_UH_TOP)
for k in range(360):
    deg = min(k, 360 - k)
    wth = W_BACK + (1 - W_BACK) * (1 - ml.smoothstep(FULL_DEG[0], FULL_DEG[1], deg))
    uh = upper_hull(HZ[zm], HSO[zm, k])(HZ[zm])
    FT[zm, k] = HSO[zm, k] + wth * (uh - HSO[zm, k])
FT = gauss(gauss(FT, 0, 1.0, False), 1, 1.5, True)
FT = np.maximum(FT, HSO - 0.3 * MM)


def field(z, th):
    return table_at(FT, z, th)


# the Y2K rows from the cut up to the bust: onto the line, fully below Z_FIELD[0], easing to the Y2K tee (spanned) at Z_FIELD[1]
bz = (1 - ml.smoothstep_array(Z_FIELD[0], Z_FIELD[1], P[:, 2])) * TORSO * (0.0 if KEEP_Y2K else 1.0)
mv = np.where(bz > 1e-4)[0]
thm, rm = polar(P[mv])
rnew = rm + bz[mv] * (field(P[mv, 2], thm) - rm)
dmv = (rnew - rm) / MM
if len(mv):
    print(f"OUT rows onto the torso line: {len(mv)} vertices, move mm min {dmv.min():.1f} max {dmv.max():.1f}; "
          f"largest at {P[mv[int(np.argmax(np.abs(dmv)))]].round(4).tolist()}")
else:
    print("OUT rows onto the torso line: none (--keep-y2k)")
P[mv] = from_polar(thm, rnew, P[mv, 2])
profiles = [(lambda t=th_c[c]: (lambda q: field(q, np.full_like(np.asarray(q, float), t))))() for c in range(NC)]
if KEEP_Y2K:
    _, rb_ = polar(P[base])

    def plumb(c):
        def f(q):
            q = np.asarray(q, float)
            h = table_at(HSO, q, np.full_like(q, th_c[c]))
            k = 4 * MM
            return 0.5 * (rb_[c] + h + np.sqrt((rb_[c] - h) ** 2 + k * k))   # a smooth max: plumb, or on the hips
        return f
    profiles = [plumb(c) for c in range(NC)]
# the new rows, one ring per step, columns plumb
NEWR = np.zeros((NC, N_NEW + 1, 3))
for c in range(NC):
    NEWR[c, :, :] = from_polar(np.full(N_NEW + 1, th_c[c]), profiles[c](zs_new[c]), zs_new[c])
NEWR[:, 0] = P[base]

# ------------------------------------------------------------------------------------------------ 2. the sleeves carried on
SH, EL = np.array((0.152, -0.0326, 1.4763)), np.array((0.3783, -0.049, 1.325))   # Y2K's shoulder and elbow joints
ARM = (EL - SH) / np.linalg.norm(EL - SH)
SLV_ONLY = np.array([v in vtags and vtags[v] == {62} for v in range(len(P0))])
hemS = [v for v in BOUND if SLEEVE[v]]
dS = {v: 0 for v in hemS}
q = deque(hemS)
while q:
    v = q.popleft()
    for u in adj[v]:
        if u not in dS and SLV_ONLY[u]:
            dS[u] = dS[v] + 1
            q.append(u)
slv_hem_L = [v for v in hemS if P0[v, 0] > 0.15]
UPv = np.array((0, 0, 1.0)) - ARM * ARM[2]
UPv /= np.linalg.norm(UPv)
FRv = np.cross(UPv, ARM)
FRv = FRv if FRv[1] > 0 else -FRv
phi = [math.atan2((P0[v] - SH) @ FRv, (P0[v] - SH) @ UPv) for v in slv_hem_L]
slv_hem_L = [slv_hem_L[i] for i in np.argsort(phi)]
NS_ = len(slv_hem_L)
slv_ch = []
for v in slv_hem_L:
    ch = [v]
    while len(ch) < SLV_CUT + 7:
        nx = [u for u in adj[ch[-1]] if dS.get(u) == dS[ch[-1]] + 1]
        assert len(nx) == 1, ("sleeve column", v, len(ch))
        ch.append(nx[0])
    slv_ch.append(ch)
slv_base_L = [ch[SLV_CUT] for ch in slv_ch]


def arm_r(cen, d):
    hit = SKIN.ray_cast(Vector(cen), Vector(d), 0.2)[0]
    return np.linalg.norm(np.array(hit) - cen) if hit else 0.0


s_cut = np.array([(P0[ch[SLV_CUT]] - SH) @ ARM for ch in slv_ch])
s_end = np.array([(P0[ch[0]] - SH) @ ARM for ch in slv_ch]) + SLEEVE_EXT
N_SLV = max(2, int(round(float(np.mean(s_end - s_cut)) / ROW_H)))
RAD = np.zeros((NS_, N_SLV + 1))
DIR = np.zeros((NS_, 3))
SS = np.zeros((NS_, N_SLV + 1))
gaps = []
for c, ch in enumerate(slv_ch):
    X = P0[ch] - SH
    s_ = X @ ARM
    radv = X - np.outer(s_, ARM)
    rad = np.linalg.norm(radv, axis=1)
    k = slice(SLV_CUT, SLV_CUT + 6)
    slope = np.polyfit(s_[k], rad[k], 1)[0]           # each column carried on along its own line (the Y2K taper)
    DIR[c] = radv[SLV_CUT] / rad[SLV_CUT]
    SS[c] = np.linspace(s_[SLV_CUT], s_end[c], N_SLV + 1)
    RAD[c] = rad[SLV_CUT] + slope * (SS[c] - s_[SLV_CUT])
    a_r = np.array([arm_r(SH + ARM * t, DIR[c]) for t in SS[c]])
    lack = max(0.0, float((a_r + SLV_GAP - RAD[c]).max()))
    u = (SS[c] - SS[c, 0]) / (SS[c, -1] - SS[c, 0])
    RAD[c] += lack * u ** 2                           # eased out where the arm needs room, level with the Y2K rows at the cut
    gaps.append(float((RAD[c] - a_r)[-1]))
# the new edge round the arm: its five lowest harmonics (the Y2K hem was drawn so); rows eased into it
ft = np.fft.rfft(RAD[:, -1])
ft[5:] = 0
edge = np.fft.irfft(ft, NS_)
edge += max(0.0, float((RAD[:, -1] - edge).max()))
u = (SS - SS[:, :1]) / (SS[:, -1:] - SS[:, :1])
RAD += (edge - RAD[:, -1])[:, None] * u ** 2
SLV = SH + SS[..., None] * ARM + RAD[..., None] * DIR[:, None, :]
SLV[:, 0] = P0[slv_base_L]
print(f"OUT sleeves: {SLV_CUT} Y2K rows dropped, {N_SLV} rows grown; gap to the arm at the new edge mm "
      f"{min(gaps) / MM:.1f}-{max(gaps) / MM:.1f}")

# ------------------------------------------------------------------------------------------------ the shell as one part
keep_f = [i for i in SHELL_F if not any(dist.get(v, 99) < CUT_ROW or dS.get(v, 99) < SLV_CUT for v in F0[i])]
verts = {}
VL, FL, TL = [], [], []


def vid(key, p):
    if key not in verts:
        verts[key] = len(VL)
        VL.append(np.array(p, float))
    return verts[key]


for i in keep_f:
    FL.append(tuple(vid(("o", v), P[v]) for v in F0[i]))
    TL.append(int(TG0[i]))
N_Y2K = len(FL)
ring = [[vid(("o", base[c]), P[base[c]])] + [vid(("n", c, k), NEWR[c, k]) for k in range(1, N_NEW + 1)] for c in range(NC)]


def grid(cols, tagf, closed=True):
    m = len(cols)
    out = []
    for c in range(m if closed else m - 1):
        a, b = cols[c], cols[(c + 1) % m]
        for k in range(len(a) - 1):
            out.append(((a[k], b[k], b[k + 1], a[k + 1]), tagf(c)))
    return out


def oriented(faces, outward):
    """Wind the faces so their normals agree with outward(face centre) on the whole."""
    s = 0.0
    for f, _ in faces:
        a, b, c_, d = (VL[k] for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ outward((a + b + c_ + d) / 4))
    return faces if s > 0 else [(tuple(reversed(f)), t) for f, t in faces]


radial = lambda p: np.array([p[0], p[1] - AXY, 0.0])   # noqa: E731
for f, t in oriented(grid(ring, lambda c: 60 if math.cos(th_c[c]) > 0 else 61), radial):
    FL.append(f)
    TL.append(t)
partner_hem = {}
for side, hem_list in (("L", slv_base_L),):
    cols = [[vid(("o", v), P[v])] + [vid(("s", v, k), SLV[c, k]) for k in range(1, N_SLV + 1)] for c, v in enumerate(hem_list)]
    axis = lambda p: (np.asarray(p) - SH) - ARM * ((np.asarray(p) - SH) @ ARM)   # noqa: E731
    for f, t in oriented(grid(cols, lambda c: 62), axis):
        FL.append(f)
        TL.append(t)
# the right sleeve: the left's new rows mirrored onto the right's hem vertices
slv_base_R = [int(PART[v]) for v in slv_base_L]
assert min(slv_base_R) >= 0
cols = [[vid(("o", v), P[v])] + [vid(("s", v, k), SLV[c, k] * (-1, 1, 1)) for k in range(1, N_SLV + 1)] for c, v in enumerate(slv_base_R)]
axis_r = lambda p: (np.asarray(p) * (-1, 1, 1) - SH) - ARM * ((np.asarray(p) * (-1, 1, 1) - SH) @ ARM)   # noqa: E731
for f, t in oriented(grid(cols, lambda c: 62), lambda p: axis_r(p) * (-1, 1, 1)):
    FL.append(f)
    TL.append(t)
VL = np.array(VL)
ORIGIN = Counter("y2k" if t in (60, 61, 62) and i < N_Y2K else ("rings" if t in (60, 61) else "sleeves") for i, t in enumerate(TL))
print(f"OUT shell before the V: {len(VL)} vertices, {len(FL)} faces {dict(ORIGIN)}")

# make it mirror-exact (the new rings and the right sleeve are built to mirror; this removes float noise)
kd = KDTree(len(VL))
for i, p in enumerate(VL):
    kd.insert(p, i)
kd.balance()
mir = np.array([kd.find((-p[0], p[1], p[2]))[1] for p in VL])
mir_err = np.array([kd.find((-p[0], p[1], p[2]))[2] for p in VL])
print(f"OUT shell mirror error before symmetrising: max {mir_err.max() / MM:.3f} mm")
VL = (VL + VL[mir] * (-1, 1, 1)) / 2
VL[np.abs(VL[:, 0]) < 1e-6, 0] = 0.0

FL_T = list(TL)
nV = len(VL)
adjV = [set() for _ in range(nV)]
vtagV = [set() for _ in range(nV)]
for f, t in zip(FL, FL_T):
    for a, b in zip(f, f[1:] + f[:1]):
        adjV[a].add(b)
        adjV[b].add(a)
    for v in f:
        vtagV[v].add(t)
ecV = Counter(tuple(sorted(e)) for f in FL for e in zip(f, f[1:] + f[:1]))
BNDV = np.zeros(nV, bool)
for e, n in ecV.items():
    if n == 1:
        BNDV[list(e)] = True
maxd = max(len(a) for a in adjV)
NBI = np.array([sorted(a) + [i] * (maxd - len(a)) for i, a in enumerate(adjV)])
NBM = np.array([[1.0] * len(a) + [0.0] * (maxd - len(a)) for a in adjV])
NBC = NBM.sum(1)


def nbr_mean(X):
    return (X[NBI] * NBM[..., None]).sum(1) / NBC[:, None]


def symmetrise(X):
    X = (X + X[mir] * (-1, 1, 1)) / 2
    X[np.abs(X[:, 0]) < 1e-6, 0] = 0.0
    return X


# ------------------------------------------------------------------------------------------------ 3. the knit as a stretched membrane
torso_v = np.array([bool(t) and t <= {60, 61} for t in vtagV])
slv_pts = VL[[v for v in range(nV) if 62 in vtagV[v]]]
kds = KDTree(len(slv_pts))
for i, p_ in enumerate(slv_pts):
    kds.insert(p_, i)
kds.balance()
d_slv = np.array([kds.find(p_)[2] for p_ in VL])
NZ = np.array([n_[:] for n_ in ml.sheet_normals([Vector(p_) for p_ in VL], FL)])[:, 2]
hem_ring = BNDV & torso_v & (VL[:, 2] < Z_120)
thV, rV = polar(VL)
zV = VL[:, 2].copy()
# where the knit is drawn onto the tape-measure line (1) and where it keeps the Y2K tee (0), with smooth hand-overs: the
# membrane's top is at the shoulders in front and at the neck edge behind (pass 3: the upper back is one surface from
# the back neck edge down between the shoulder blades)
degV = np.abs(np.degrees(thV))
backness = ml.smoothstep_array(MEM_BACK_DEG[0], MEM_BACK_DEG[1], degV)
top0 = MEM_TOP[0] + backness * (MEM_TOP_BACK[0] - MEM_TOP[0])
top1 = MEM_TOP[1] + backness * (MEM_TOP_BACK[1] - MEM_TOP[1])
wM = (torso_v * (1 - ml.smoothstep_array(0.0, 1.0, (zV - top0) / (top1 - top0)))
      * ml.smoothstep_array(MEM_ARM[0], MEM_ARM[1], d_slv) * (1 - ml.smoothstep_array(MEM_FLAT[0], MEM_FLAT[1], np.abs(NZ))))
wM[BNDV & ~hem_ring] = 0.0
if KEEP_Y2K:
    wM[:] = 0.0
Hc = np.maximum(hull_rs(zV, thV), hull_r(zV, thV) - 0.5 * MM) + OFF   # the smoothed line, never 0.5 mm inside the exact one
# the skin's own radius on each ray out from the axis (the cleavage's depth, and the tuck below)
SKR0 = np.zeros_like(RT)
for j_, z_ in enumerate(HZ):
    for k_ in range(360):
        t_ = math.radians(k_)
        hit = SKIN.ray_cast(Vector((0.0, AXY, z_)), Vector((math.sin(t_), math.cos(t_), 0.0)), 0.5)[0]
        SKR0[j_, k_] = math.hypot(hit.x, hit.y - AXY) if hit else RT[j_, k_]
SKR0 = np.minimum(SKR0, RT)


def smax(a, b, k):
    """A smooth maximum (C-infinity; within k/2 of max(a, b))."""
    return 0.5 * (a + b + np.sqrt((a - b) ** 2 + k * k))


# across the cleavage the knit spans CLEAV_SPAN of the hollow (taut, but the two forms still read); the hollow's depth
# table smoothed (6 mm, 3 deg) so the line has no corner where the cloth leaves the breast
DEP = gauss(gauss(np.maximum(RT - SKR0, 0.0), 0, 3.0, False), 1, 3.0, True)
wC = ((1 - ml.smoothstep_array(CLEAV_DEG[0], CLEAV_DEG[1], np.abs(np.degrees(thV))))
      * ml.smoothstep_array(CLEAV_Z[0], CLEAV_Z[1], zV) * (1 - ml.smoothstep_array(CLEAV_Z[2], CLEAV_Z[3], zV)))
dip = wC * (1 - CLEAV_SPAN) * table_at(DEP, zV, thV)
Hc = Hc - dip
print(f"OUT cleavage: the line let in by at most {dip.max() / MM:.1f} mm")
# above the trunk table's top (z 1.48: the neck's sections do not surround the trunk's axis) the line is the Y2K tee's own
# (4 mm off its fit body there): the obstacle hands over from one to the other below the table's top
sY = ml.smoothstep_array(HAND_Z[0], HAND_Z[1], zV)
Hc = Hc * (1 - sY) + rV * sY
kap = K_BACK * ml.smoothstep_array(K_DEG[0], K_DEG[1], degV) * (1 - sY)
# the membrane solved on its whole region (every vertex with any weight; the rest hold the Y2K tee), resting on the line
# (an obstacle problem: the surface is smooth, C1, where it leaves the line), then handed over to the Y2K tee through
# the weight: r = Y2K + w (membrane - Y2K). In pass 2 the weight scaled the steps instead, which leaves a crease where
# the region ends (the solution there is the membrane's, pinned to the fixed rows): the back's ledge under the nape.
act = (wM > 0).astype(float)
r_ = np.maximum(rV, Hc * act + rV * (1 - act))
LBa = Hc * act + rV * (1 - act)
uV = np.c_[np.sin(thV), np.cos(thV)]
for it in range(MEM_ITER):
    X = from_polar(thV, r_, zV)
    dr = ((nbr_mean(X) - X)[:, :2] * uV).sum(1)
    r_ = np.maximum(r_ + act * (MEM_LAMBDA * dr - kap * (r_ - Hc)), LBa)
# a knit's stiffness rounds the creases the bare membrane makes over the bust (where it leaves the bust to span the
# cleavage and the hollow under it): smoothing passes over the bust that may let the cloth into its offset a little
wR = act * (1 - ml.smoothstep_array(ROUND_DEG[0], ROUND_DEG[1], degV)) * ml.smoothstep_array(ROUND_Z[0], ROUND_Z[1], zV) \
    * (1 - ml.smoothstep_array(MEM_TOP[0], MEM_TOP[1], zV))
LB2 = LBa - ROUND_SINK * wR
for it in range(ROUND_ITER):
    for fac in (0.5, -0.53):
        X = from_polar(thV, r_, zV)
        dr = ((nbr_mean(X) - X)[:, :2] * uV).sum(1)
        r_ = np.maximum(r_ + wR * fac * dr, LB2)
Mr = r_.copy()
r_ = rV + wM * (Mr - rV)
# 2026-12-14 (the user circled "bubbles" above the bust): the hand-over from the membrane to the Y2K tee leaves a swell
# on the upper slope of each breast; smoothing passes there, after the blend, may move it at most BUST_SMOOTH_MAX either way
if BUST_SMOOTH:
    wB = (torso_v * (1 - ml.smoothstep_array(BUST_SMOOTH_DEG[0], BUST_SMOOTH_DEG[1], degV))
          * ml.smoothstep_array(BUST_SMOOTH_Z[0], BUST_SMOOTH_Z[1], zV) * (1 - ml.smoothstep_array(BUST_SMOOTH_Z[2], BUST_SMOOTH_Z[3], zV)))
    wB[BNDV] = 0.0
    r0_ = r_.copy()
    # plain Laplacian passes (Taubin keeps a swell this broad, about 3 cm: tried first, no visible change)
    for it in range(BUST_SMOOTH):
        X = from_polar(thV, r_, zV)
        dr = ((nbr_mean(X) - X)[:, :2] * uV).sum(1)
        r_ = np.clip(r_ + wB * 0.5 * dr, r0_ - BUST_SMOOTH_MAX, r0_ + BUST_SMOOTH_MAX)
    print(f"OUT upper bust smoothed: {int((wB > 0).sum())} vertices, moved mm {(r_ - r0_).min() / MM:.2f} to {(r_ - r0_).max() / MM:.2f}")
# --keep-y2k: the join between the Y2K tee's waist (curving in) and the new rows (plumb) leaves a line round the body;
# plain smoothing in a band either side of the cut ring, never nearer the trunk than its smoothed hull + 2 mm
if KEEP_Y2K:
    zc = float(np.mean(P[base, 2]))
    wJ = torso_v * np.exp(-0.5 * ((zV - zc) / JOIN_SIGMA) ** 2)
    wJ[BNDV] = 0.0
    lbJ = table_at(HSO, zV, thV) - 2 * MM
    rJ0 = r_.copy()
    for it in range(JOIN_SMOOTH):
        X = from_polar(thV, r_, zV)
        dr = ((nbr_mean(X) - X)[:, :2] * uV).sum(1)
        r_ = np.maximum(r_ + wJ * 0.5 * dr, np.minimum(lbJ, rJ0))
    print(f"OUT waist join (z {zc:.3f}) smoothed: moved mm {(r_ - rJ0).min() / MM:.2f} to {(r_ - rJ0).max() / MM:.2f}")
# 3b. the tuck: below the skirt's waistband top the tee is pressed onto the body (outer face TUCK_OFF off the skin along
# the radial line), easing into the free cloth above
SKR = gauss(gauss(SKR0, 0, 1.0, False), 1, 1.0, True)
bT = 1 - ml.smoothstep_array(Z_PRESS[0], Z_PRESS[1], zV)
r_press = table_at(SKR, zV, thV) + TUCK_OFF
r_ = r_ + bT * (np.minimum(r_press, r_) - r_) * torso_v
VL = symmetrise(from_polar(thV, r_, zV))
mvd = (r_ - rV) / MM
print(f"OUT membrane: {int((wM > 0).sum())} vertices, moved mm {mvd.min():.1f} to {mvd.max():.1f}; off the line + 4 mm "
      f"(full weight): median {np.median((Mr - Hc)[wM > 0.99]) / MM:.2f}; tuck: {int((bT * torso_v > 0).sum())} vertices pressed in")

# ------------------------------------------------------------------------------------------------ 4. the underarm smoothed
seamv = [v for v in range(nV) if 62 in vtagV[v] and vtagV[v] & {60, 61} and VL[v, 0] > 0]
UA = VL[min(seamv, key=lambda v: VL[v, 2])]
dua = np.minimum(np.linalg.norm(VL - UA, axis=1), np.linalg.norm(VL - UA * (-1, 1, 1), axis=1))
wU = (1 - ml.smoothstep_array(0.03, UA_R, dua)) * (0.0 if KEEP_Y2K else 1.0)
# and the band either side of the armhole seams below the shoulder (where the membrane hands over to the Y2K tee)
seam_all = VL[[v for v in range(nV) if 62 in vtagV[v] and vtagV[v] & {60, 61}]]
kdm = KDTree(len(seam_all))
for i, p_ in enumerate(seam_all):
    kdm.insert(p_, i)
kdm.balance()
d_seam = np.array([kdm.find(p_)[2] for p_ in VL])
wU = np.maximum(wU, (1 - ml.smoothstep_array(ARMBAND[0], ARMBAND[1], d_seam)) * (1 - ml.smoothstep_array(1.44, 1.47, VL[:, 2])) * (0.0 if KEEP_Y2K else 1.0))
wU[BNDV] = 0.0
X = VL.copy()
moved_ua = 0.0
for it in range(UA_ITER):
    for fac in (0.5, -0.53):
        X = X + (wU * fac)[:, None] * (nbr_mean(X) - X)
    if it % 5 == 4 or it == UA_ITER - 1:
        for v in np.where(wU > 0)[0]:
            q_ = np.array(SKIN.find_nearest(Vector(X[v]))[0])
            d_ = np.linalg.norm(X[v] - q_)
            if d_ < SKIN_MIN:
                X[v] = q_ + (X[v] - q_) / max(d_, 1e-9) * SKIN_MIN
moved_ua = float(np.linalg.norm(X - VL, axis=1).max())
VL = symmetrise(X)
print(f"OUT underarm at {UA.round(4).tolist()}: {int((wU > 0).sum())} vertices smoothed, moved at most {moved_ua / MM:.1f} mm")

SUP = BVHTree.FromPolygons([Vector(p_) for p_ in VL], [tuple(f) for f in FL])


def march(p, d, length, step=0.5 * MM):
    """Walk `length` over the shell from p, setting out along d: [(point, normal)] every step."""
    p = Vector(p)
    loc, n, _, _ = SUP.find_nearest(p)
    out = [(Vector(loc), Vector(n))]
    p, d = Vector(loc), Vector(d).normalized()
    k = max(1, int(math.ceil(length / step)))
    h = length / k
    for _ in range(k):
        loc, n, _, _ = SUP.find_nearest(p + d * h)
        nd = Vector(loc) - p
        nd -= Vector(n) * nd.dot(Vector(n))
        if nd.length > 1e-9:
            d = nd.normalized()
        p = Vector(loc)
        out.append((p, Vector(n)))
    return out


def opening_side(p, a):
    """a turned to face the neck opening from p."""
    toward = Vector((0.0, -0.012, p.z + 0.06)) - p
    return a if a.dot(toward) > 0 else -a


# ------------------------------------------------------------------------------------------------ 5. the V: the tee's own edge
seam = [v for v in BOUND if P0[v, 2] > 1.48 and not SLEEVE[v]]
yn = float(np.mean(P0[seam, 1]))
half = [v for v in seam if P0[v, 0] >= -1e-9]
half.sort(key=lambda v: math.atan2(P0[v, 0], P0[v, 1] - yn))
S0 = [Vector(VL[verts[("o", v)]]) for v in half]       # the Y2K neckline, centre front -> centre back (left half)
jJ = next(k for k, p_ in enumerate(S0) if p_.y < Y_JOIN)
J = S0[jJ]
tJ = S0[jJ + 1] - S0[jJ - 1]
t1 = Vector((tJ.x, tJ.z)).normalized()
P1v = Vector((J.x, J.z))


def v_edge(z_apex):
    """The V's edge from its point to the join (front view: a Hermite curve meeting the neckline's tangent), on the shell."""
    P0v = Vector((0.0, z_apex))
    chord = (P1v - P0v).length
    T0v, T1v = (P1v - P0v).normalized() * chord * 0.8, t1 * chord * 0.8
    out = []
    for t in np.linspace(0, 1, 120):
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        q2 = P0v * h00 + T0v * h10 + P1v * h01 + T1v * h11
        hit = SUP.ray_cast(Vector((q2.x, 0.5, q2.y)), Vector((0, -1, 0)), 1.0)[0]
        assert hit is not None and hit.y > Y_JOIN - 0.02, ("V line off the shell", q2)
        out.append(Vector(hit))
    out[0].x = 0.0
    return out


def painted_line(E):
    """The painted band's inner boundary, PAINT_W in from the edge over the shell; and its point's height (the left arm's
    line carried straight on to the centre line, front view)."""
    Q = []
    for k in range(1, len(E) - 1):
        t = (E[k + 1] - E[k - 1]).normalized()
        n = Vector(SUP.find_nearest(E[k])[1])
        a = opening_side(E[k], n.cross(t).normalized())
        Q.append(march(E[k], -a, PAINT_W)[-1][0])
    Qa = np.array([q_[:] for q_ in Q])
    m = (Qa[:, 0] > 0.004) & (Qa[:, 0] < 0.03)
    return Qa, float(np.polyval(np.polyfit(Qa[m, 0], Qa[m, 2], 1), 0.0))


z_apex = zw(V_OPEN_CM0)
for it in range(3):
    E = v_edge(z_apex)
    PL, z_paint = painted_line(E)
    print(f"OUT V point z {z_apex:.4f} ({(z_apex - SOLE) * 100:.2f} cm): the painted band's point at {(z_paint - SOLE) * 100:.2f} cm")
    z_apex += Z_PAINT_V - z_paint
E = v_edge(z_apex)
PL, z_paint = painted_line(E)
fr = [p_ for p_ in E if p_.y > Y_JOIN]
xs = np.array([p_.x for p_ in fr])
zs = np.array([p_.z for p_ in fr])
o = np.argsort(xs)
xs, zs = xs[o], zs[o]
X_CUT = float(xs[-1])


def h_cut(x):
    return np.interp(x, xs, zs)


fcut = np.where((VL[:, 1] > Y_JOIN) & (np.abs(VL[:, 0]) <= X_CUT), VL[:, 2] - h_cut(np.abs(VL[:, 0])), -1.0)
print(f"OUT tee V cut: point z {z_apex:.4f}, painted band's point {(z_paint - SOLE) * 100:.2f} cm, "
      f"{int((fcut > 0).sum())} vertices inside the opening; V arm at "
      f"{math.degrees(math.atan2(J.x, J.z - z_apex)):.0f} deg off plumb (chord)")


def cut_part(V, F, T, f, snap=0.3):
    """Keep where f <= 0: whole faces inside stay as they are, faces across the line are clipped (marching triangles)."""
    V = [np.array(p) for p in V]
    f = list(f)
    for face in F:
        for a, b in zip(face, face[1:] + face[:1]):
            if f[a] == 0 or f[b] == 0 or (f[a] > 0) == (f[b] > 0):
                continue
            t = f[a] / (f[a] - f[b])
            if t < snap:
                V[a] = V[a] + (V[b] - V[a]) * t
                f[a] = 0.0
            elif t > 1 - snap:
                V[b] = V[a] + (V[b] - V[a]) * t
                f[b] = 0.0
    cache, outF, outT = {}, [], []

    def mid(a, b):
        if f[a] == 0:
            return a
        if f[b] == 0:
            return b
        key = (min(a, b), max(a, b))
        if key not in cache:
            t = f[a] / (f[a] - f[b])
            V.append(V[a] + (V[b] - V[a]) * t)
            f.append(0.0)
            cache[key] = len(V) - 1
        return cache[key]
    for face, tag in zip(F, T):
        ins = [f[i] <= 0 for i in face]
        if all(ins):
            outF.append(face)
            outT.append(tag)
            continue
        if not any(ins):
            continue
        for k in range(1, len(face) - 1):
            tri = (face[0], face[k], face[k + 1])
            i3 = [f[i] <= 0 for i in tri]
            n_in = sum(i3)
            if n_in == 0:
                continue
            if n_in == 3:
                outF.append(tri)
                outT.append(tag)
                continue
            for r in range(3):
                t3, j3 = tri[r:] + tri[:r], i3[r:] + i3[:r]
                if (n_in == 1 and j3[0]) or (n_in == 2 and not j3[0]):
                    break
            a, b, c_ = t3
            new = [(a, mid(a, b), mid(a, c_))] if n_in == 1 else [(mid(a, b), b, c_), (mid(a, b), c_, mid(a, c_))]
            for t_ in new:
                if len(set(t_)) == 3:
                    outF.append(t_)
                    outT.append(tag)
    return V, outF, outT




Vc, Fc, Tc = cut_part(VL, FL, FL_T, fcut, snap=0.5)   # every crossing edge brings a vertex onto the line: no slivers
shell = ml.Part()
shell.add([Vector(p) for p in Vc], Fc, Tc)
print("OUT shell tidy (vertices dropped, flat triangles):", ml.tidy(shell))

# ------------------------------------------------------------------------------------------------ 5. thickness of the tee
FOLD_DOT = 0.85                  # a quad whose halves meet at more than 32 deg is a kink to relax [mine]


def folded_quads(X, faces):
    """Quads whose two halves face apart (a bow-tie or a quad folded over a diagonal)."""
    bad = []
    for fi, f in enumerate(faces):
        if len(f) != 4:
            continue
        a, b, c, d = (X[i] for i in f)
        n1, n2 = np.cross(b - a, c - a), np.cross(c - a, d - a)
        n3, n4 = np.cross(b - a, d - a), np.cross(c - b, d - b)
        l = [np.linalg.norm(n) for n in (n1, n2, n3, n4)]
        if min(l) < 1e-12 or (n1 @ n2) / (l[0] * l[1]) < FOLD_DOT or (n3 @ n4) / (l[2] * l[3]) < FOLD_DOT:
            bad.append(fi)
    return bad


S = np.array([v[:] for v in shell.verts])
_b0 = folded_quads(P0, [F0[i] for i in range(len(F0)) if TG0[i] in (60, 61, 62)])
print(f"OUT folded quads in the Y2K shell itself: {len(_b0)}")
bad = folded_quads(S, shell.faces)
print(f"OUT folded quads in the shell: {len(bad)}", [np.mean(S[list(shell.faces[f])], 0).round(4).tolist() for f in bad[:6]])
_adj = {}
for f in shell.faces:
    for a, b in zip(f, f[1:] + f[:1]):
        _adj.setdefault(a, set()).add(b)
        _adj.setdefault(b, set()).add(a)
_bnd = set()
for e, n in Counter(tuple(sorted(e)) for f in shell.faces for e in zip(f, f[1:] + f[:1])).items():
    if n == 1:
        _bnd |= set(e)
kdS = KDTree(len(S))
for i, p in enumerate(S):
    kdS.insert(p, i)
kdS.balance()
mirS = np.array([kdS.find((-p[0], p[1], p[2]))[1] for p in S])
okS = np.array([kdS.find((-p[0], p[1], p[2]))[2] < 1e-5 for p in S])
for _ in range(20):                                     # relax the folded quads' corners and their ring among their neighbours
    if not bad:
        break
    ring = {v for f in bad for v in shell.faces[f]}
    ring |= {u for v in ring for u in _adj[v]}
    ring -= _bnd
    for v in ring:
        S[v] = 0.5 * S[v] + 0.5 * S[list(_adj[v])].mean(0)
    bad = folded_quads(S, shell.faces)
print(f"OUT folded quads after relaxing: {len(bad)}")
S[okS] = (S[okS] + S[mirS[okS]] * (-1, 1, 1)) / 2           # the relaxing kept mirror-exact (the Y2K folds are not)
S[okS & (np.abs(S[:, 0]) < 1e-6), 0] = 0.0
print(f"OUT shell vertices with a mirror partner: {okS.mean() * 100:.1f}%")
for i, p in enumerate(S):
    shell.verts[i] = Vector(p)
N = np.array([n[:] for n in ml.sheet_normals(shell.verts, shell.faces)])
adjS, vfaces = {}, {}
for fi, f in enumerate(shell.faces):
    for a, b in zip(f, f[1:] + f[:1]):
        adjS.setdefault(a, set()).add(b)
        adjS.setdefault(b, set()).add(a)
    for v in f:
        vfaces.setdefault(v, []).append(fi)
NBR = [np.array(sorted(adjS[i])) for i in range(len(S))]
for _ in range(4):                                      # the inner face offset along smoothed normals: no folds at the seams' creases
    N = np.array([N[i] + N[NBR[i]].mean(0) for i in range(len(S))])
    N /= np.linalg.norm(N, axis=1, keepdims=True)
FN = np.array([np.array(ml.newell(shell.verts, f)[:]) for f in shell.faces])
FN /= np.maximum(np.linalg.norm(FN, axis=1, keepdims=True), 1e-12)
crease = np.array([min(FN[fi] @ N[i] for fi in vfaces[i]) for i in range(len(S))])
print("OUT crease (least face . smoothed normal) percentiles 0/1/5/50:", np.percentile(crease, [0, 1, 5, 50]).round(3).tolist())
d_skin = np.array([(Vector(p) - SKIN.find_nearest(Vector(p))[0]).length for p in S])
tk = np.clip(d_skin - 1.2 * MM, 0.8 * MM, T_TEE)       # the inner face keeps 1.2 mm off the skin [mine]
tk = tk * np.clip((crease - 0.55) / 0.35, 0.4, 1.0)    # thinner where the shell folds sharply (an armhole's crease) [mine]
for _ in range(6):                                      # spread any thinning so the inner face has no step
    tk = np.minimum(tk, np.array([0.5 * tk[i] + 0.5 * np.mean(tk[list(adjS[i])]) for i in range(len(tk))]))
for rnd in range(6):                                    # where the inner face still meets the outer, thin it there and round it
    inner = ml.Part()
    inner.add([Vector(p) for p in S - N * tk[:, None]], shell.faces, shell.tags)
    tee, side = ml.thick_sheet(inner, list(tk), normals=[Vector(n) for n in N])
    TV_ = tee.verts
    TT_ = [(f[0], f[k], f[k + 1]) for f in tee.faces for k in range(1, len(f) - 1)]
    TF_ = [fi for fi, f in enumerate(tee.faces) for k in range(1, len(f) - 1)]
    tt_ = BVHTree.FromPolygons(TV_, TT_, all_triangles=True)
    sets_ = ml.keyed(TV_, TT_)
    hit = {v for a, b in tt_.overlap(tt_) if a < b and not (sets_[a] & sets_[b])
           for v in shell.faces[tee.src[TF_[a]]] + shell.faces[tee.src[TF_[b]]]}
    print(f"OUT thickness round {rnd}: {len(hit)} sheet vertices where the layers meet")
    if hit and rnd == 0:
        pairs_ = [(tee.src[TF_[a]], tee.src[TF_[b]], side[TF_[a]], side[TF_[b]]) for a, b in tt_.overlap(tt_)
                  if a < b and not (sets_[a] & sets_[b])]
        for fa, fb, sa, sb in pairs_[:6]:
            ca = np.mean(S[list(shell.faces[fa])], 0); cb = np.mean(S[list(shell.faces[fb])], 0)
            print("OUT   face", fa, "verts", S[list(shell.faces[fa])].round(5).tolist(), "tk", tk[list(shell.faces[fa])].round(5).tolist())
            print("OUT   meet: faces", fa, fb, "sides", sa, sb, "centres", ca.round(4).tolist(), cb.round(4).tolist(),
                  "apart mm", round(float(np.linalg.norm(ca - cb)) / MM, 2), "normals dot", round(float(FN[fa] @ FN[fb]), 3))
    if not hit:
        break
    for _ in range(2):
        hit |= {u for v in hit for u in adjS[v]}
    tk[list(hit)] *= 0.6
print(f"OUT tee thickness mm: min {tk.min() / MM:.2f}, {(tk < T_TEE - 1e-6).mean() * 100:.1f}% thinner than {T_TEE / MM:.1f}")
tee.tags = [t if s == 0 else (TAGS["inner"] if s == 1 else TAGS["lip"]) for t, s in zip(tee.tags, side)]

# ------------------------------------------------------------------------------------------------ 6. exact left and right
# her left half rebuilt as the mirror of her right half (outer and inner layers, the V cut, the turned edges), welded on
# the centre line: the steps above are mirror-exact up to the V cut's clipping and the thickness step's thinning, which
# are not (pass 2: a saw-toothed V edge on her left only)
TVm = [np.array(v[:]) for v in tee.verts]
for v_ in TVm:
    if abs(v_[0]) < 1e-5:
        v_[0] = 0.0
Vk, Fk, Tk = cut_part(TVm, list(tee.faces), list(tee.tags), [float(v_[0]) for v_ in TVm], snap=0.0)
used = sorted({i for f in Fk for i in f})
newV, iL, iR = [], {}, {}
for i in used:
    q_ = np.array(Vk[i], float)
    if abs(q_[0]) < 1e-7:
        q_[0] = 0.0
    iL[i] = len(newV)
    newV.append(q_)
for i in used:
    if newV[iL[i]][0] < 0.0:
        iR[i] = len(newV)
        newV.append(newV[iL[i]] * (-1, 1, 1))
    else:
        iR[i] = iL[i]
newF, newT, seen = [], [], set()
for f, t in zip(Fk, Tk):
    for g in (tuple(iL[i] for i in f), tuple(iR[i] for i in reversed(f))):
        key = frozenset(g)
        if len(key) < 3 or key in seen:
            continue
        seen.add(key)
        newF.append(g)
        newT.append(t)
tee = ml.Part()
tee.add([Vector(q_) for q_ in newV], newF, newT)
print(f"OUT mirrored: her right half kept ({len(used)} vertices), her left rebuilt; {len(newV)} vertices, {len(newF)} faces")

# ------------------------------------------------------------------------------------------------ objects
for n_ in ("TT_Tee", "TT_TeeNeckBand", "TT_TeeHemBand"):               # the bands are painted since 2026-12-11
    if n_ in bpy.data.objects:
        me_ = bpy.data.objects[n_].data
        bpy.data.objects.remove(bpy.data.objects[n_], do_unlink=True)
        if me_.users == 0:
            bpy.data.meshes.remove(me_)
if "TT_TeeBand" in bpy.data.materials and bpy.data.materials["TT_TeeBand"].users == 0:
    bpy.data.materials.remove(bpy.data.materials["TT_TeeBand"])
objs = {}
for name, part, mat in ((NAMES[0], tee, "TT_Tee"),):
    ml.tidy(part)
    ob, tris = ml.make_object(name, part, COLL, mat, tag_attr=ATTR, provisional_uv=False)
    for c_ in list(ob.users_collection):
        if c_.name != COLL:
            c_.objects.unlink(ob)
    objs[name] = (ob, tris)
    print(f"OUT {name}: {len(part.verts)} vertices, {tris} triangles")
for o in bpy.data.objects:
    if o.name == "BLK_Tee":
        o.hide_render = True
        o.hide_set(True)

# ================================================================================================ measurements
rep = {"route": "cut from the shipped Y2K_Tee (reference/game/workbench/y2k.blend)", "pieces": {}}
meshes = {n_: ml.world_mesh(objs[n_][0], triangles=True) for n_ in NAMES}
own, between = ml.crossings(meshes)
rep["crossings_self"] = own
rep["crossings_between"] = {f"{a}|{b}": v for (a, b), v in between.items()}
body_x = {}
for n_, (V_, T_) in meshes.items():
    t_ = BVHTree.FromPolygons(V_, T_, all_triangles=True)
    body_x[n_] = len(t_.overlap(SKIN))
rep["crossings_body_and_head"] = body_x
print("OUT crossings: self", own, "between", between, "body", body_x)
allV = [v for n_ in NAMES for v in meshes[n_][0]]
dd = np.array([(v - SKIN.find_nearest(v)[0]).length for v in allV]) / MM
imin = int(np.argmin(dd))
rep["clearance_skin_mm"] = {"min": round(float(dd.min()), 2), "median": round(float(np.median(dd)), 2), "max": round(float(dd.max()), 2),
                            "min_at": [round(x, 4) for x in allV[imin]]}
for n_ in NAMES:
    V_ = meshes[n_][0]
    d_ = np.array([(v - SKIN.find_nearest(v)[0]).length for v in V_]) / MM
    k_ = int(np.argmin(d_))
    rep["pieces"][n_] = {"vertices": len(objs[n_][0].data.vertices), "triangles": objs[n_][1],
                         "clearance_skin_mm": {"min": round(float(d_.min()), 2), "median": round(float(np.median(d_)), 2),
                                               "max": round(float(d_.max()), 2), "min_at": [round(x, 4) for x in V_[k_]]}}
print("OUT clearance from the skin mm", rep["clearance_skin_mm"])

# the bridge: how deep the tee's outer face lies inside the trunk's tape-measure line
teeob = objs["TT_Tee"][0]
tagv = np.zeros(len(teeob.data.vertices), int)
for poly, t in zip(teeob.data.polygons, [d.value for d in teeob.data.attributes[ATTR].data]):
    for v in poly.vertices:
        tagv[v] = t
OUTER = np.array([teeob.matrix_world @ v.co for v in teeob.data.vertices])
outer_m = np.isin(tagv, (60, 61))
TRP = BV[TRUNK] * 1000
hd = mdsew.hull_depth(OUTER * 1000, TRP)
regions = {
    "cleavage": (np.abs(OUTER[:, 0]) < 0.03) & (OUTER[:, 1] > 0.05) & (OUTER[:, 2] > 1.30) & (OUTER[:, 2] < 1.45),
    "under_bust": (np.abs(OUTER[:, 0]) < 0.12) & (OUTER[:, 1] > 0.05) & (OUTER[:, 2] > 1.22) & (OUTER[:, 2] < 1.34),
    "small_of_back": (np.abs(OUTER[:, 0]) < 0.06) & (OUTER[:, 1] < 0.0) & (OUTER[:, 2] > 1.17) & (OUTER[:, 2] < 1.30),
    "between_shoulder_blades": (np.abs(OUTER[:, 0]) < 0.06) & (OUTER[:, 1] < 0.0) & (OUTER[:, 2] > 1.30) & (OUTER[:, 2] < 1.47),
    "whole_body_below_1.47": (OUTER[:, 2] < 1.47),
}
rep["hull_depth_mm"] = {}
for k_, m_ in regions.items():
    m_ = m_ & outer_m & (hd > -1e8)
    j_ = int(np.argmax(np.where(m_, hd, -1e9)))
    rep["hull_depth_mm"][k_] = {"max": round(float(hd[j_]), 1), "p95": round(float(np.percentile(hd[m_], 95)), 1), "at": OUTER[j_].round(4).tolist()}
print("OUT hull depth mm", rep["hull_depth_mm"])
hd4 = mdsew.hull_depth(OUTER * 1000, TRP, dz=4.0)
rep["hull_depth_dz4_mm"] = {}
for k_, m_ in regions.items():
    m_ = m_ & outer_m & (hd4 > -1e8)
    j_ = int(np.argmax(np.where(m_, hd4, -1e9)))
    rep["hull_depth_dz4_mm"][k_] = {"max": round(float(hd4[j_]), 1), "p95": round(float(np.percentile(hd4[m_], 95)), 1), "at": OUTER[j_].round(4).tolist()}
print("OUT hull depth (4 mm slabs) mm", rep["hull_depth_dz4_mm"])
# the same against the trunk's section at each point's own height (the slab measure above reads a sloping surface, such as
# the upper breast, as depth: its hull spans 5 mm below to 15 mm above each 10 mm slab)
th_o, r_o = polar(OUTER)
sec = hull_r(OUTER[:, 2], th_o) - r_o
rep["hull_depth_section_mm"] = {}
for k_, m_ in regions.items():
    m_ = m_ & outer_m & (OUTER[:, 2] < HZ[-1])
    j_ = int(np.argmax(np.where(m_, sec, -1e9)))
    rep["hull_depth_section_mm"][k_] = {"max": round(float(sec[j_]) / MM, 1), "at": OUTER[j_].round(4).tolist()}
print("OUT hull depth by own-height section mm", rep["hull_depth_section_mm"])

# edge heights against the stations (cm above the sole)
TV = OUTER
cfm = (np.abs(TV[:, 0]) < 0.0015) & (TV[:, 1] > 0.05) & (TV[:, 2] > 1.40) & (TV[:, 2] < 1.50)
cbm = (np.abs(TV[:, 0]) < 0.0015) & (TV[:, 1] < 0.0) & (TV[:, 2] > 1.45)
frm = (np.abs(TV[:, 0]) < 0.0015) & (TV[:, 1] > 0.0) & (TV[:, 2] < 1.25)
bkm = (np.abs(TV[:, 0]) < 0.0015) & (TV[:, 1] < 0.0) & (TV[:, 2] < 1.25)
ringz = NEWR[:, N_UP, 2]
rep["edges_cm_above_sole"] = {
    "V_opening_point": round((TV[cfm, 2].max() - SOLE) * 100, 2),
    "painted_band_point": {"built": round((z_paint - SOLE) * 100, 2), "station": PAINT_V_CM},
    "back_neck_edge": round((TV[cbm, 2].max() - SOLE) * 100, 2),
    "hem_fold_front_back": [round((TV[frm, 2].min() - SOLE) * 100, 2), round((TV[bkm, 2].min() - SOLE) * 100, 2)],
    "hem_station": HEM_EDGE_CM,
    "ring_for_the_painted_hem_band": {"z_cm": [round((ringz.min() - SOLE) * 100, 3), round((ringz.max() - SOLE) * 100, 3)], "station": HEM_PAINT_CM},
    "ring_at_the_waistband_top": {"z_cm": [round((NEWR[:, N_UP + N_D1, 2].min() - SOLE) * 100, 3), round((NEWR[:, N_UP + N_D1, 2].max() - SOLE) * 100, 3)], "station": TUCK_CM},
}
print("OUT edges", rep["edges_cm_above_sole"])
# the outer face's stand-off from the skin at the waistband's top (z 117.9) and inside it (z 116.5), and the most anywhere
# below z 118.5 (the limit there is 4.5 mm)
tho, ro = polar(TV)
dsk_out = np.full(len(TV), np.nan)
low = outer_m & (TV[:, 2] < zw(118.5))
dsk_out[low] = [(Vector(p_) - SKIN.find_nearest(Vector(p_))[0]).length / MM for p_ in TV[low]]
for cm_ in (117.9, 116.5):
    so = {}
    for name_, deg_ in (("front", 0), ("her_left", 90), ("back", 180), ("her_right", -90)):
        dth = np.abs(np.angle(np.exp(1j * (tho - math.radians(deg_)))))
        m = low & (np.abs(TV[:, 2] - zw(cm_)) < 1.5 * MM) & (dth < math.radians(4))
        if m.any():
            so[name_] = round(float(np.median(dsk_out[m])), 1)
    rep[f"outer_face_off_the_skin_at_{cm_}_cm_mm"] = so
    print(f"OUT stand-off at z {cm_} cm (mm)", so)
jl = int(np.nanargmax(np.where(low & (TV[:, 2] > Z_TB + 2 * MM), dsk_out, -1)))
rep["outer_face_off_the_skin_below_118.5_cm_mm"] = {"max": round(float(dsk_out[jl]), 2), "at": TV[jl].round(4).tolist(),
                                                     "limit": 4.5, "note": "the hem's turned edge itself (its lowest 2 mm) left out"}
print("OUT stand-off below 118.5 cm: max", rep["outer_face_off_the_skin_below_118.5_cm_mm"])
# the neck edge at the shoulder-neck point: does it lift off the skin?
lipv = np.zeros(len(TV), bool)
for poly, t in zip(teeob.data.polygons, [d.value for d in teeob.data.attributes[ATTR].data]):
    if t == TAGS["lip"]:
        lipv[list(poly.vertices)] = True
neck_lip = lipv & (TV[:, 2] > 1.45) & (np.abs(TV[:, 0]) < 0.11)
jn = int(np.argmax(np.where(neck_lip & (TV[:, 0] < 0), TV[:, 2], -9)))
SNP = TV[jn]
near = neck_lip & (np.linalg.norm(TV - SNP, axis=1) < 8 * MM)
dn = np.array([(Vector(p_) - SKIN.find_nearest(Vector(p_))[0]).length / MM for p_ in TV[near]])
rep["neck_edge_at_the_shoulder_neck_point"] = {"at": SNP.round(4).tolist(), "z_cm": round((SNP[2] - SOLE) * 100, 2),
                                               "edge_off_the_skin_mm": {"least": round(float(dn.min()), 1), "most": round(float(dn.max()), 1)}}
print("OUT neck edge at the shoulder-neck point", rep["neck_edge_at_the_shoulder_neck_point"])
lowest_slv = SLV[:, -1]
upper = float(np.linalg.norm(EL - SH))
sa = (lowest_slv - SH) @ ARM
rep["sleeve_end"] = {"edge_along_arm_from_shoulder_joint_mm": {"top": round(float(sa.min()) * 1000, 1), "under": round(float(sa.max()) * 1000, 1)},
                     "upper_arm_mm": round(upper * 1000), "y2k_edge_mm": {"top": 64, "under": 80},
                     "edge_z_cm_above_sole": {"top": round((lowest_slv[:, 2].max() - SOLE) * 100, 2), "under": round((lowest_slv[:, 2].min() - SOLE) * 100, 2)},
                     "gap_to_arm_mm": {"min": round(min(gaps) / MM, 1), "max": round(max(gaps) / MM, 1)}}
# where the triangles are
tri_by = Counter()
for f, t_ in zip(tee.faces, tee.tags):
    tri_by[{TAGS["inner"]: "inner", TAGS["lip"]: "turned edges"}.get(t_, "outer")] += len(f) - 2
rep["triangles"] = {"TT_Tee": objs["TT_Tee"][1], "by_layer": dict(tri_by),
                    "shell_quads_before_the_V_by_origin": dict(ORIGIN),
                    "note": "each shell quad is 2 triangles in the outer layer and 2 in the inner"}
print("OUT triangles", rep["triangles"])


def mirror_err(V_):
    """Each vertex mirrored in x, to the nearest vertex of the piece (mm)."""
    k2 = KDTree(len(V_))
    for i, v in enumerate(V_):
        k2.insert(v, i)
    k2.balance()
    return np.array([k2.find((-v.x, v.y, v.z))[2] for v in V_]) / MM


def mirror_err_surface(V_, T_):
    """Each vertex mirrored in x, to the piece's surface (mm): the shape's symmetry, whatever the vertex spacing."""
    t_ = BVHTree.FromPolygons(V_, T_, all_triangles=True)
    return np.array([(t_.find_nearest(Vector((-v.x, v.y, v.z)))[0] - Vector((-v.x, v.y, v.z))).length for v in V_]) / MM


me_ = mirror_err([teeob.matrix_world @ v.co for v in teeob.data.vertices])
ms_ = mirror_err_surface(*meshes["TT_Tee"])
arm_m = np.abs(OUTER[:, 0]) > 0.13
rep["mirror_mm"] = {"vertex_max": round(float(me_.max()), 3), "vertex_p99": round(float(np.percentile(me_, 99)), 3),
                    "vertex_max_at": OUTER[int(np.argmax(me_))].round(4).tolist(),
                    "armholes_and_sleeves_vertex_max": round(float(me_[arm_m].max()), 3),
                    "surface_max": round(float(ms_.max()), 3)}
print("OUT mirror", rep["mirror_mm"])
# sections for the review's cut-through pictures
def plane_segments(V_, T_, axis, value):
    V_ = np.array([v[:] for v in V_])
    T_ = np.array(T_)
    d = V_[:, axis] - value
    segs = []
    for t in T_:
        dt = d[t]
        if (dt > 0).all() or (dt < 0).all():
            continue
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, b = dt[i], dt[j]
            if (a > 0) != (b > 0):
                u = a / (a - b)
                pts.append(V_[t[i]] + (V_[t[j]] - V_[t[i]]) * u)
        if len(pts) == 2:
            keep = [k for k in range(3) if k != axis]
            segs.append([pts[0][keep].round(5).tolist(), pts[1][keep].round(5).tolist()])
    return segs


Vbt, Tbt = ml.world_mesh(body, triangles=True)
cz = rep["hull_depth_mm"]["cleavage"]["at"][2]
sec = {"cleavage_z": cz,
       "cleavage": {"skin": plane_segments(Vbt, Tbt, 2, cz), "tee": plane_segments(*meshes["TT_Tee"], 2, cz),
                    "tape": [list(map(float, p_)) for p_ in section_hull(cz)]},
       "centre": {"skin": plane_segments(Vbt, Tbt, 0, 0.0), "tee": plane_segments(*meshes["TT_Tee"], 0, 0.0)},
       "side": {"skin": plane_segments(Vbt, Tbt, 1, AXY), "tee": plane_segments(*meshes["TT_Tee"], 1, AXY)},
       "shoulder_neck": {"skin": plane_segments(Vbt, Tbt, 0, float(SNP[0])), "tee": plane_segments(*meshes["TT_Tee"], 0, float(SNP[0])),
                         "x": float(SNP[0]), "point": SNP.tolist()},
       "armhole": {"skin": plane_segments(Vbt, Tbt, 1, float(SH[1])), "tee": plane_segments(*meshes["TT_Tee"], 1, float(SH[1])),
                   "y": float(SH[1])},
       "tuck_z": float(Z_TUCK),
       "v_point_z": float(TV[cfm, 2].max()), "hem_z": float(Z_HEM), "ring_z": float(Z_120), "painted_v_z": z_paint}
(REPORT.parent / "tee-sections.json").write_text(json.dumps(sec) + "\n", encoding="utf-8")
rep["choices_mine"] = {"cloth_offset_mm": OFF / MM, "inner_face_min_off_skin_mm": 1.2, "v_join_y_m": Y_JOIN,
                       "sleeve_extension_mm": SLEEVE_EXT / MM, "sleeve_min_gap_mm": SLV_GAP / MM, "sleeve_rows_dropped": SLV_CUT,
                       "row_spacing_mm": ROW_H / MM, "rows": {"body_to_120": N_UP, "body_120_to_hem": N_DN, "sleeve": N_SLV},
                       "membrane": {"iterations": MEM_ITER, "lambda": MEM_LAMBDA, "pull_back": K_BACK, "pull_deg": K_DEG,
                                    "fade_z_m": MEM_TOP, "fade_from_armhole_mm": [MEM_ARM[0] / MM, MEM_ARM[1] / MM], "fade_normal_z": MEM_FLAT},
                       "hull_smoothing_mm_deg": (SIG_Z / MM, SIG_DEG), "underarm": {"radius_m": UA_R, "taubin_passes": UA_ITER, "skin_min_mm": SKIN_MIN / MM},
                       "fold_relax_dot": 0.85,
                       "pass_3": {"membrane_top_back_z_m": MEM_TOP_BACK, "line_hands_to_y2k_z_m": HAND_Z, "membrane_fade_normal_z": MEM_FLAT,
                                  "tuck_outer_off_skin_mm": TUCK_OFF / MM, "pressed_below_cm": PRESS_CM, "hem_cm": HEM_EDGE_CM,
                                  "cleavage_span": CLEAV_SPAN, "bust_rounding_passes": ROUND_ITER, "bust_rounding_sink_mm": ROUND_SINK / MM,
                                  "v_cut_snap": 0.5, "left_half": "the mirror of her right half"}}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
print("OUT wrote", REPORT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
elif "copy" in OPT:                                     # a preview copy elsewhere; the workbench is left as it was
    bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
    print("OUT copy saved", OPT["copy"])
