"""Crosswind Outfit, stage 3: the suit top's bodysuit as one membrane, every opening cut as a shape (2026-12-17).

The user, 2026-12-17, after the membrane trial on the leotard script (tools/create_crosswind_bodysuit.py --membrane),
whose leg line was still keys pressed on the skin: "Can't you do the entire thing as the membrane version?" So:

1. The garment whole: a membrane round the torso and the tops of the thighs, held OFF outside the skin (the arms left
   out, their gaps closed as a sleeve cap closes them), pulled evenly round and up as stretch cloth on a dress form:
   it spans every hollow that dips in both ways (the base of the throat, the cleavage, the seat's cleft, the groin)
   and lies on what bulges. Left and right are kept mirror images.
2. The openings cut from it as shapes, each placed by its own few numbers (AGENTS.md, "What would a real tailor do?"):
   - the neck: the oval cylinder of the build (create_crosswind_bodysuit.py: centre y -12 mm, radii 80 and 52 mm,
     leaning back 12 deg), above z 1.45;
   - each armhole: the plane of the build (x = 0.1388 - 0.1326 (z - 1.39) + 0.0404 y), above z 1.20;
   - each leg: an oval cylinder (centre, axis, roll, two radii) fitted here to the blind tailor's leg line (build
     sheet: the side at 116, front 8.3 from CF at 111.5 to 2.1 at 97, over the hip bones, back 15.6 round from CB at
     113.5 to 5.4 at 96, the crotch 3.0 across at 95.8), below z 1.20. The gusset is the cloth the two cuts leave.
3. The cut garment relaxed as a membrane once more (the gusset, freed of the thighs, settles onto the crotch), each
   edge sliding on its own shape, EDGE_OFF off the skin near an edge and OFF elsewhere.
4. Every edge turned under: a rounded 1.9 mm rim and an 8 mm facing inside; the 10 mm by each edge is the binding band
   (painted).

  tools\\bin\\blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_bodysuit_membrane.py -- [--save] [--name=CW_SuitTop]

Writes projects/crosswind-clothes/review/stage3-bodysuit-membrane.json and
reference/game/workbench/build-crosswind/bodysuit-outline-membrane.json (the collar reads the neck from it).
Numbers without a source are [mine].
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
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
NAME = OPT.get("name", "CW_SuitTop")
MM = 0.001
Z0 = -0.0068


def zb(h):
    return h / 100.0 + Z0


OFF = 3.0 * MM                 # off the skin: skin tight (the leotard's)
EDGE_OFF, EDGE_ZONE = 4.5 * MM, 10 * MM   # near an edge, room for the facing (the leotard's)
THICK = 1.9 * MM               # shell to facing
FACING_W = 8 * MM
NT, NP = 144, 232              # the tube's columns round and rows up
PS_LO, PS_HI = -89.4, 86.0
C = Vector((0.0, -0.015, 1.25))
T0 = time.time()

# shapes: the neck and armholes as built (create_crosswind_bodysuit.py)
NECK_CY, NECK_ZR, NECK_A, NECK_B, NECK_LEAN = -0.012, 1.53, 0.080, 0.052, math.radians(12)
ARM_X0, ARM_Z0, ARM_DZ, ARM_DY = 0.1388, 1.39, -0.1326, 0.0404
NECK_BELOW, ARM_BELOW, LEG_ABOVE = 1.45, 1.25, 1.22

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
arm_groups = {g.index for g in body.vertex_groups if any(w in g.name for w in ("Shoulder", "Elbow", "Wrist", "Finger"))}
arm_w = [sum(g.weight for g in v.groups if g.group in arm_groups) for v in body.data.vertices]
TORSO_F = [f for f in BF if max(arm_w[i] for i in f) < 0.5]
TORSO = BVHTree.FromPolygons([tuple(v) for v in BV], TORSO_F, all_triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)


def out(*a):
    print("OUT", *a, flush=True)


# =========================================================== 1. the membrane tube
TH = np.array([math.tau * j / NT for j in range(NT)])
PS = np.radians(np.linspace(PS_LO, PS_HI, NP))
THg, PSg = np.meshgrid(TH, PS)
D = np.stack([np.sin(THg) * np.cos(PSg), np.cos(THg) * np.cos(PSg), np.sin(PSg)], -1)
R = np.full((NP, NT), np.nan)
for i in range(NP):
    for j in range(NT):
        d = Vector(D[i, j])
        o, far = C + d * 0.9, 0.9
        for _ in range(6):
            h = TORSO.ray_cast(o, -d, far)
            if h[0] is None:
                break
            if h[1].dot(d) > 0.05:
                R[i, j] = (h[0] - C).length + OFF / max(h[1].dot(d), 0.35)
                break
            o = h[0] - d * 1e-4
            far = (o - C).length
# The crotch: from C the grid's lowest rays run down into the gap between the thighs, below the crotch. Cloth spans
# that gap at the crotch, from thigh to thigh: each such ray is cut short where it meets the crotch's height less OFF
# (the skin's underside on the centre line, front to back) [mine].
GUS_DROP = 8 * MM
_GY = np.arange(-0.12, 0.12, 0.002)
_CZ = []
for _y in _GY:
    _h = TORSO.ray_cast(Vector((0.0, float(_y), 0.5)), Vector((0, 0, 1)), 0.6)
    _CZ.append(_h[0].z if _h[0] is not None and _h[0].z < zb(101) else -1.0)
_CZ = np.array(_CZ)
_GZ = np.where(_CZ > 0, _CZ - GUS_DROP, -1.0)         # the gusset strip's foot
R_CAP = np.full((NP, NT), np.inf)
for i in range(NP):
    if PS[i] > math.radians(-30):
        continue
    for j in range(NT):
        d = D[i, j]
        if np.isnan(R[i, j]):
            continue
        p_ = np.array(tuple(C)) + d * R[i, j]
        if abs(p_[0]) > 0.06:
            continue
        cz = np.interp(p_[1], _GY, _CZ)
        if "--crotch-cap" in ARGS and cz > 0 and p_[2] < cz - OFF and d[2] < -0.2:   # trial 3, failed: folds the grid
            R_CAP[i, j] = (cz - OFF - C.z) / d[2]
            R[i, j] = R_CAP[i, j]
out("crotch: rays cut short at the crotch", int(np.isfinite(R_CAP).sum()))
gap = np.isnan(R)
for _ in range(600):
    if not np.isnan(R).any():
        break
    nb = [np.roll(R, 1, 1), np.roll(R, -1, 1), np.vstack([R[:1], R[:-1]]), np.vstack([R[1:], R[-1:]])]
    ok = [~np.isnan(q) for q in nb]
    cnt = sum(o.astype(float) for o in ok)
    R = np.where(np.isnan(R) & (cnt > 0), sum(np.where(o, q, 0.0) for q, o in zip(nb, ok)) / np.maximum(cnt, 1), R)
for _ in range(200):
    R = np.where(gap, (np.roll(R, 1, 1) + np.roll(R, -1, 1) + np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]])) / 4, R)
JM = (NT - np.arange(NT)) % NT                       # the mirror column (x -> -x)
R = np.maximum(R, R[:, JM])
R_MIN = np.where(gap & gap[:, JM], 0.0, R)
hold = gap & gap[:, JM]
hold[0], hold[-1] = True, True
Cn = np.array(tuple(C))
# Give (the user, 2026-12-17: "it needs to have some give or flex, it cannot be like a hard shell"): stretch cloth is
# tension against the body's push, not a stiff shell. Each step also pulls every point back toward the skin's offset
# by GIVE of the way, so a deep hollow (the throat, between the breasts, the seat's cleft) stays bridged while a shallow
# one is followed part way [mine; 0 = a stiff membrane].
GIVE = float(OPT.get("give", 0.0007))   # tension vs give: bridges hollows up to ~5 cm across, follows ~10 cm curves
M = R.copy()
for it in range(int(OPT.get("tube-iters", 4000))):
    P = Cn + D * M[..., None]
    east, west = np.roll(P, -1, 1), np.roll(P, 1, 1)
    north, south = np.concatenate([P[1:], P[-1:]], 0), np.concatenate([P[:1], P[:-1]], 0)
    ws = [1.0 / np.maximum(np.sum((q - P) ** 2, -1), 1e-8) for q in (east, west, north, south)]
    avg = sum(q * w[..., None] for q, w in zip((east, west, north, south), ws)) / sum(ws)[..., None]
    n = np.cross(east - west, north - south)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    n *= np.sign(np.sum(n * D, -1, keepdims=True))
    step = 0.4 * np.sum((avg - P) * n, -1) / np.maximum(np.sum(n * D, -1), 0.5)
    M = np.where(hold, M, np.maximum(M + step - GIVE * (M - R_MIN), R_MIN))
    M = 0.5 * (M + M[:, JM])
    M = np.maximum(M, R_MIN)
    M = np.minimum(M, R_CAP)
lift = (M - R)[~gap]
out("tube: lift over the skin's offset mm", {"p50": round(float(np.median(lift)) / MM, 2),
                                             "p95": round(float(np.percentile(lift, 95)) / MM, 2),
                                             "max": round(float(lift.max()) / MM, 1)}, f"({time.time() - T0:.0f} s)")
TP = (Cn + D * M[..., None]).reshape(-1, 3)
TF = []
for i in range(NP - 1):
    for j in range(NT):
        a, b = i * NT + j, i * NT + (j + 1) % NT
        c, d = (i + 1) * NT + (j + 1) % NT, (i + 1) * NT + j
        TF += [(a, c, b), (a, d, c)]                  # wound outward
# the bottom closed at its pole (straight below C, between the legs), so the gusset has no hole
_h = TORSO.ray_cast(C, Vector((0, 0, -1)), 1.0)
_pole = len(TP)
TP = np.vstack([TP, [C.x, C.y, _h[0].z - OFF]])
for j in range(NT):
    TF.append((_pole, j, (j + 1) % NT))
TUBE = BVHTree.FromPolygons([tuple(p) for p in TP], TF, all_triangles=True)


# =========================================================== 2. the shapes
class Oval:
    """An oval cylinder: centre c, unit axis ax, radii a (along u1) and b (along u2)."""

    def __init__(self, c, ax, u1, a, b):
        self.c, self.ax = np.array(c, float), np.array(ax, float) / np.linalg.norm(ax)
        u1 = np.array(u1, float)
        u1 = u1 - self.ax * np.dot(u1, self.ax)
        self.u1 = u1 / np.linalg.norm(u1)
        self.u2 = np.cross(self.ax, self.u1)
        self.a, self.b = a, b

    def f(self, P):
        w = P - self.c
        e = np.sqrt((w @ self.u1 / self.a) ** 2 + (w @ self.u2 / self.b) ** 2)
        return (e - 1.0) * min(self.a, self.b)

    def project(self, P):
        w = P - self.c
        c1, c2, s = w @ self.u1, w @ self.u2, w @ self.ax
        e = np.sqrt((c1 / self.a) ** 2 + (c2 / self.b) ** 2) + 1e-12
        return self.c + np.outer(s, self.ax) + np.outer(c1 / e, self.u1) + np.outer(c2 / e, self.u2)


class Plane:
    def __init__(self, x0, z0, dz, dy, side):
        self.s = side
        self.n = np.array([side, -dy, -dz], float)
        self.k = np.linalg.norm(self.n)
        self.x0, self.z0, self.dz, self.dy = x0, z0, dz, dy

    def f(self, P):              # positive inside the garment (between the armhole and the centre line)
        xp = self.x0 + self.dz * (P[:, 2] - self.z0) + self.dy * P[:, 1]
        return (xp - self.s * P[:, 0]) / self.k

    def project(self, P):
        return P + np.outer(self.f(P) / self.k, self.n) * 1.0


neck_ax = np.array([0.0, -math.sin(NECK_LEAN), math.cos(NECK_LEAN)])
NECK = Oval((0.0, NECK_CY, NECK_ZR), neck_ax, (1, 0, 0), NECK_A, NECK_B)
ARM_L, ARM_R = Plane(ARM_X0, ARM_Z0, ARM_DZ, ARM_DY, 1.0), Plane(ARM_X0, ARM_Z0, ARM_DZ, ARM_DY, -1.0)


def tube_y(x, z, front):
    """The tube's surface at (x, z), seen from the front (or back)."""
    o = Vector((x, 0.5 if front else -0.5, z))
    h = TUBE.ray_cast(o, Vector((0, -1 if front else 1, 0)), 1.0)
    return None if h[0] is None else h[0].y


def tube_x(y, z):
    h = TUBE.ray_cast(Vector((0.5, y, z)), Vector((-1, 0, 0)), 1.0)
    return None if h[0] is None else h[0].x


def tube_z_below(x, y):
    h = TUBE.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, 1)), 1.0)
    return None if h[0] is None else h[0].z


# The tailor's leg line, her left leg (x > 0): (x, height) in cm; the back given round from CB, to half-width x by
# 0.88 (HUM_F's seat, 2026-12-17)
TGT = []
for x, h in ((8.3, 111.5), (5.6, 106), (3.4, 100), (2.1, 97), (13.0, 115.2)):
    TGT.append(("front %.1f@%g" % (x, h), (x / 100, tube_y(x / 100, zb(h), True), zb(h)), 1.0))
for rnd, h in ((15.6, 113.5), (13.1, 102), (12.3, 100), (10.8, 98), (5.4, 96)):
    x = 0.88 * rnd / 100
    TGT.append(("back %.1f@%g" % (rnd, h), (x, tube_y(x, zb(h), False), zb(h)), 1.0))
_sy = 0.0275                                         # the side seam at 116 (build sheet, side_y)
TGT.append(("side@116", (tube_x(_sy, zb(116)), _sy, zb(116)), 2.0))
# the crotch, 3.0 across at 95.8 (build sheet), is the gusset: its own straight-sided strip, below
GUS_HALF, GUS_TOP = 0.015, zb(101)
bad = [t[0] for t in TGT if any(v is None for v in t[1])]
assert not bad, f"leg targets off the tube: {bad}"
TP_ = np.array([t[1] for t in TGT], float)
TW = np.array([t[2] for t in TGT])


# Keep points: cloth the leg cut must leave (the centre front and back over the pubic bone and the seat, the waist
# at the side), each at least KEEP_MM outside the oval [mine]
KEEP = []
for h in (100, 104, 110):
    KEEP.append((0.0, tube_y(0.0, zb(h), True), zb(h)))
    KEEP.append((0.0, tube_y(0.0, zb(h), False), zb(h)))
for h in (118, 122):
    KEEP.append((tube_x(_sy, zb(h)), _sy, zb(h)))
KEEP = np.array(KEEP, float)
KEEP_MM = 15.0


class Cut:
    """A flat cut: keep the side where n . P < d (n a unit vector)."""

    def __init__(self, n, d):
        self.n = np.array(n, float) / np.linalg.norm(n)
        self.d = float(d)

    def f(self, P):
        return self.d - P @ self.n

    def project(self, P):
        return P + np.outer(self.f(P), self.n)


def leg_plane(p):
    """The leg opening: one leaning flat cut per leg, as the armhole. Its normal points down and out into the thigh,
    leaning by th (front-back) and ph (out of the vertical)."""
    th, ph, d = p
    n = np.array([math.sin(ph), math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph)])
    return Cut(n, d)


def leg_cost(p):
    o = leg_plane(p)
    keep = np.maximum(0.0, KEEP_MM - o.f(KEEP) / MM)
    return float(np.sum(TW * (o.f(TP_) / MM) ** 2) + 10 * np.sum(keep ** 2))


def nelder_mead(fn, x0, step, iters=6000):
    n = len(x0)
    pts = [np.array(x0, float)] + [np.array(x0, float) + np.eye(n)[k] * step[k] for k in range(n)]
    vals = [fn(p) for p in pts]
    for _ in range(iters):
        order = np.argsort(vals)
        pts, vals = [pts[k] for k in order], [vals[k] for k in order]
        cen = np.mean(pts[:-1], 0)
        xr = cen + (cen - pts[-1])
        fr = fn(xr)
        if fr < vals[0]:
            xe = cen + 2 * (cen - pts[-1])
            fe = fn(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = cen + 0.5 * (pts[-1] - cen)
            fc = fn(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0] + 0.5 * (q - pts[0]) for q in pts]
                vals = [fn(q) for q in pts]
    k = int(np.argmin(vals))
    return pts[k], vals[k]


best = None
for ph0 in (0.6, 0.9, 1.2):
    x0 = [0.0, ph0, 0.0]
    p, v = nelder_mead(leg_cost, x0, [0.2, 0.2, 0.05], 3000)
    p, v = nelder_mead(leg_cost, p, [0.05, 0.05, 0.01], 3000)
    if best is None or v < best[1]:
        best = (p, v)
LEG_P = best[0]
LEG_L = leg_plane(LEG_P)
LEG_R = Cut(LEG_L.n * [-1, 1, 1], LEG_L.d)


class Gusset(Cut):
    """The gusset's side: the flat cut x = side * GUS_HALF, below GUS_TOP; above it the strip keeps nothing."""

    def __init__(self, side):
        super().__init__((side, 0.0, 0.0), GUS_HALF)

    def f(self, P):
        return np.where((P[:, 2] < GUS_TOP) & (P[:, 2] > np.interp(P[:, 1], _GY, _GZ)), super().f(P), -1.0)


class Union:
    """Cloth kept by either shape (the leg cut, or the gusset strip): the edge lies on whichever is active."""

    def __init__(self, a, b):
        self.a, self.b = a, b

    def f(self, P):
        return np.maximum(self.a.f(P), self.b.f(P))

    def project(self, P):
        use_a = self.a.f(P) >= self.b.f(P)
        return np.where(use_a[:, None], self.a.project(P), self.b.project(P))


LEG_L, LEG_R = Union(LEG_L, Gusset(1.0)), Union(LEG_R, Gusset(-1.0))
leg_miss = {t[0]: round(float(LEG_L.a.f(np.array([t[1]]))[0] / MM), 1) for t in TGT}
out("leg plane", {"normal": [round(float(c), 4) for c in LEG_L.a.n], "d": round(LEG_L.a.d, 4)}, "misses mm", leg_miss, "keep points clear mm",
    [round(float(v) / MM, 1) for v in LEG_L.f(KEEP)])

SHAPES = {"neck": NECK, "arm_L": ARM_L, "arm_R": ARM_R, "leg_L": LEG_L, "leg_R": LEG_R}


def keep_fields(P):
    """Each shape's value per point (positive: keep), limited to its own zone."""
    big = 1.0
    return {
        "neck": np.where(P[:, 2] > NECK_BELOW, NECK.f(P), big),
        "arm_L": np.where((P[:, 2] > ARM_BELOW) & (P[:, 0] > 0), ARM_L.f(P), big),
        "arm_R": np.where((P[:, 2] > ARM_BELOW) & (P[:, 0] < 0), ARM_R.f(P), big),
        "leg_L": np.where((P[:, 2] < LEG_ABOVE) & (P[:, 0] > -0.005), LEG_L.f(P), big),
        "leg_R": np.where((P[:, 2] < LEG_ABOVE) & (P[:, 0] < 0.005), LEG_R.f(P), big),
    }


# =========================================================== 3. cut
fl = keep_fields(TP)
names = list(fl)
FV = np.stack([fl[k] for k in names], 1)
fmin = FV.min(1)
fmin = np.where(np.abs(fmin) < 0.8 * MM, -1e-9, fmin)     # no slivers by a cut grazing a vertex
verts = [p for p in TP]
on_shape = {}
cache = {}


def cut_point(a, b):
    k = (min(a, b), max(a, b))
    if k in cache:
        return cache[k]
    t = fmin[a] / (fmin[a] - fmin[b])
    p = TP[a] + (TP[b] - TP[a]) * t
    fv = keep_fields(p[None])
    s = min(fv, key=lambda q: abs(fv[q][0]))
    p = SHAPES[s].project(p[None])[0]
    cache[k] = len(verts)
    on_shape[len(verts)] = s
    verts.append(p)
    return cache[k]


faces = []
for tri in TF:
    poly = []
    for q in range(3):
        a, b = tri[q], tri[(q + 1) % 3]
        if fmin[a] >= 0:
            poly.append(a)
        if (fmin[a] >= 0) != (fmin[b] >= 0):
            poly.append(cut_point(a, b))
    for q in range(1, len(poly) - 1):
        faces.append((poly[0], poly[q], poly[q + 1]))
comp = ml.mesh_components(faces, len(verts))
from collections import Counter  # noqa: E402
main = Counter(comp).most_common(1)[0][0]
faces = [f for f, c in zip(faces, comp) if c == main]
used = sorted({i for f in faces for i in f})
remap = {o: n for n, o in enumerate(used)}
P = np.array([verts[o] for o in used])
F = np.array([[remap[i] for i in f] for f in faces])
SH = {remap[o]: s for o, s in on_shape.items() if o in remap}
out(f"cut: {len(P)} vertices, {len(F)} triangles, {len(SH)} on the edges ({time.time() - T0:.0f} s)")

# =========================================================== 4. relax as a membrane, edges sliding on their shapes
E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
cnt = Counter(map(tuple, np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)))
BE = np.array([e for e, k in cnt.items() if k == 1])
is_b = np.zeros(len(P), bool)
is_b[BE.ravel()] = True
deg = np.zeros(len(P))
np.add.at(deg, E[:, 0], 1)
np.add.at(deg, E[:, 1], 1)
bdeg = np.zeros(len(P))
np.add.at(bdeg, BE[:, 0], 1)
np.add.at(bdeg, BE[:, 1], 1)
shape_of = np.array([SH.get(k, "") for k in range(len(P))])
for k in np.where(is_b & (shape_of == ""))[0]:           # a boundary vertex left from the tube's grid: its nearest shape
    fv = keep_fields(P[k][None])
    shape_of[k] = min(fv, key=lambda q: abs(fv[q][0]))
mirror = np.full(len(P), -1)
_kd = KDTree(len(P))
for k, p in enumerate(P):
    _kd.insert(p, k)
_kd.balance()
for k, p in enumerate(P):
    q, j, d = _kd.find((-p[0], p[1], p[2]))
    if d < 0.5 * MM:
        mirror[k] = j
out("mirror pairs found", int((mirror >= 0).sum()), "of", len(P))


def vnormals(P):
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    vn = np.zeros_like(P)
    for c in range(3):
        np.add.at(vn, F[:, c], fn)
    return vn / (np.linalg.norm(vn, axis=1)[:, None] + 1e-12)


def need_off(P):
    bk = KDTree(int(is_b.sum()))
    for k in np.where(is_b)[0]:
        bk.insert(P[k], int(k))
    bk.balance()
    t = np.array([min(1.0, bk.find(p)[2] / EDGE_ZONE) for p in P])
    s = t * t * (3 - 2 * t)
    return EDGE_OFF + (OFF - EDGE_OFF) * s


def constrain(P, need):
    """Push a vertex too near the skin out along the shell's own smooth normal (not the body's face normal, whose
    facets the shell would copy)."""
    vn_ = vnormals(P)
    for k in range(len(P)):
        p = Vector(P[k])
        loc, nrm, _, _ = TORSO.find_nearest(p)
        if loc is None:
            continue
        dd = (p - loc).length * (1 if (p - loc).dot(nrm) >= 0 else -1)
        if dd < need[k]:
            c = max(float(np.dot(vn_[k], np.array(nrm))), 0.5)
            P[k] = P[k] + vn_[k] * (need[k] - dd) / c


need = need_off(P)
for it in range(int(OPT.get("relax-iters", 300))):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    bavg = np.zeros_like(P)
    np.add.at(bavg, BE[:, 0], P[BE[:, 1]])
    np.add.at(bavg, BE[:, 1], P[BE[:, 0]])
    bavg /= np.maximum(bdeg, 1)[:, None]
    vn = vnormals(P)
    d = avg - P
    dn = np.einsum("ij,ij->i", d, vn)
    move = 0.5 * dn[:, None] * vn + 0.15 * (d - dn[:, None] * vn)     # tension, and a little evening of the triangles
    move[is_b] = 0.5 * (bavg[is_b] - P[is_b])                          # an edge evens out along itself
    if GIVE > 0 and it % 10 == 0:                                       # give: a little toward the skin's offset
        for k in range(len(P)):
            loc, nrm, _, _ = TORSO.find_nearest(Vector(P[k]))
            if loc is not None:
                dd = (Vector(P[k]) - loc).length - need[k]
                if dd > 0:
                    move[k] -= vn[k] * dd * GIVE * 10
    P = P + move
    for s, shp in SHAPES.items():
        ids = np.where(shape_of == s)[0]
        if len(ids):
            P[ids] = shp.project(P[ids])
    if it % 10 == 0 or it > int(OPT.get("relax-iters", 300)) - 5:
        constrain(P, need)
        for s, shp in SHAPES.items():
            ids = np.where(shape_of == s)[0]
            if len(ids):
                P[ids] = shp.project(P[ids])
    if it % 50 == 0:
        need = need_off(P)
    pm = mirror >= 0                                                    # keep the two halves mirror images
    Q = P.copy()
    Q[pm] = 0.5 * (P[pm] + P[mirror[pm]] * [-1, 1, 1])
    P = Q
constrain(P, need)
# The shell held on its offset copies the body's flat polygons. Smooth it without shrinking (Taubin: a step in, a
# step out), then hold only a smaller least offset (SMOOTH_MIN of it), so the smoothing stays [mine].
SMOOTH_MIN = 0.7
for k_ in range(int(OPT.get("smooth", 60))):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    vn_ = vnormals(P)
    dn = np.einsum("ij,ij->i", avg - P, vn_)
    P[~is_b] += (0.5 if k_ % 2 == 0 else -0.53) * (dn[:, None] * vn_)[~is_b]
constrain(P, need * SMOOTH_MIN)
# Pokes: a body point (a nipple) under a triangle the vertices don't feel: the cloth tents over it. Each body point
# within POKE of the shell (or through it) lifts the shell round it, fading over POKE_SPREAD [the leotard's numbers].
POKE, POKE_SPREAD = 2.5 * MM, 6 * MM
body_pts = [v for v in BV if 0.92 < v[2] < 1.58]
for rnd in range(3):
    S_ = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in f) for f in F], all_triangles=True)
    vn_ = vnormals(P)
    kd = KDTree(len(P))
    for k, p in enumerate(P):
        kd.insert(p, k)
    kd.balance()
    lift_ = np.zeros(len(P))
    n_p = 0
    for b in body_pts:
        loc, nrm, fi, dist = S_.find_nearest(b, 0.02)
        if loc is None or is_b[F[fi]].any():
            continue
        off_ = (loc - b) - nrm * (loc - b).dot(nrm)
        if off_.length > 1.0 * MM:                 # beyond the shell's reach (past an edge), not under it
            continue
        sd = (loc - b).dot(nrm)              # how far the shell is outside this body point
        if sd < POKE:
            n_p += 1
            need_ = POKE - sd
            for _co, k, d_ in kd.find_range(loc, POKE_SPREAD):
                if not is_b[k]:
                    w = (1 - d_ / POKE_SPREAD) ** 2
                    lift_[k] = max(lift_[k], need_ * (0.4 + 0.6 * w) if d_ < 2 * MM else need_ * w)
    P += vn_ * lift_[:, None]
    out(f"pokes round {rnd}: {n_p} body points under {POKE / MM} mm")
    if n_p == 0:
        break
out(f"relaxed ({time.time() - T0:.0f} s)")

# =========================================================== 5. turned edges: rim and facing
vn = vnormals(P)
bk = KDTree(int(is_b.sum()))
for k in np.where(is_b)[0]:
    bk.insert(P[k], int(k))
bk.balance()
dist_b = np.array([bk.find(p)[2] for p in P])
REG = dict(shell=1, band=2, rim=3, facing=4)
fd = dist_b[F].max(1)
tags = [REG["band"] if x <= EDGE_ZONE else REG["shell"] for x in fd]
V = [tuple(p) for p in P]
FACES = [tuple(int(i) for i in f) for f in F]
# the rim and facing, as strips along each edge (the leotard's construction): from each edge vertex out over a
# quarter-round bulge of RIM_OUT, in to its copy THICK under the shell, then FACING_W back along the shell's underside
RIM_OUT = 0.9 * MM
FAC_ROWS = (0.0, FACING_W / 2, FACING_W)
edge_dir = {}
for a, b in BE:
    for u, w in ((a, b), (b, a)):
        edge_dir.setdefault(int(u), []).append(P[w] - P[u])
SHELL = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in f) for f in F], all_triangles=True)
mid, rows = {}, {}
fac_ids = []
for k in np.where(is_b)[0]:
    k = int(k)
    ds = edge_dir[k]
    t = ds[0] - ds[1] if len(ds) > 1 else ds[0]
    t = t / (np.linalg.norm(t) + 1e-12)
    o = np.cross(t, vn[k])
    nb = F[(F == k).any(1)]
    fc = P[nb].mean((0, 1))
    if np.dot(o, P[k] - fc) < 0:
        o = -o
    mid[k] = len(V)
    V.append(tuple(P[k] - vn[k] * THICK * 0.5 + o * RIM_OUT))
    rows[k] = []
    for d_ in FAC_ROWS:
        q = Vector(P[k] - o * d_)
        loc, nrm, _, _ = SHELL.find_nearest(q)
        if d_ == 0.0 or loc is None:
            loc, nrm = Vector(P[k]), Vector(vn[k])
        rows[k].append(len(V))
        fac_ids.append(len(V))
        V.append(tuple(loc - nrm * THICK))
for a, b in BE:
    a, b = int(a), int(b)
    f = F[((F == a).any(1)) & ((F == b).any(1))][0]
    ia, ib = list(f).index(a), list(f).index(b)
    if (ib - ia) % 3 != 1:
        a, b = b, a
    FACES.append((b, a, mid[a], mid[b]))
    FACES.append((mid[b], mid[a], rows[a][0], rows[b][0]))
    tags += [REG["rim"], REG["rim"]]
    for r in range(len(FAC_ROWS) - 1):
        FACES.append((rows[b][r], rows[a][r], rows[a][r + 1], rows[b][r + 1]))
        tags.append(REG["facing"])
part = ml.Part()
part.add(V, FACES, tags)
obj, tris = ml.make_object(NAME, part, "CW_SuitTop", "CW_SuitTop", tag_attr="CW_Region")

# =========================================================== 6. report
shell_off = []
inside = 0
for k in range(len(P)):
    loc, nrm, _, _ = SKIN.find_nearest(Vector(P[k]))
    dd = (Vector(P[k]) - loc).dot(nrm)
    shell_off.append(dd)
    inside += dd < 0.5 * MM
shell_off = np.array(shell_off)
fac_off = []
for k in fac_ids:
    loc, nrm, _, _ = SKIN.find_nearest(Vector(V[k]))
    fac_off.append((Vector(V[k]) - loc).dot(nrm))
OV, OT = ml.world_mesh(obj, triangles=True)
otree = BVHTree.FromPolygons(OV, OT, all_triangles=True)
osets = [set(t) for t in OT]
selfx = sum(1 for a_, b_ in otree.overlap(otree) if a_ < b_ and not (osets[a_] & osets[b_]))
edge_err = {}
for s, shp in SHAPES.items():
    ids = np.where(shape_of == s)[0]
    if len(ids):
        edge_err[s] = round(float(np.abs(shp.f(P[ids])).max() / MM), 2)
loops = {}
for s in SHAPES:
    ids = np.where(shape_of == s)[0]
    loops[s] = P[ids]
neck_pts = loops["neck"]
gus = [P[k] for k in np.where(is_b)[0] if abs(P[k][2] - zb(96)) < 0.01]
gus_w = (max(p[0] for p in gus) - min(p[0] for p in gus)) if gus else None
info = {
    "name": NAME, "triangles": tris, "vertices": len(V),
    "tube_lift_mm": {"p50": round(float(np.median(lift)) / MM, 2), "p95": round(float(np.percentile(lift, 95)) / MM, 2)},
    "leg_plane": {"normal": [round(float(c), 4) for c in LEG_L.a.n], "d": round(LEG_L.a.d, 5), "gusset_half_mm": GUS_HALF / MM,
                  "tailor_points_off_the_plane_mm": leg_miss},
    "edges_off_their_shapes_mm": edge_err,
    "shell_skin_offset_mm": {"min": round(float(shell_off.min()) / MM, 2), "p5": round(float(np.percentile(shell_off, 5)) / MM, 2),
                             "median": round(float(np.median(shell_off)) / MM, 2),
                             "p95": round(float(np.percentile(shell_off, 95)) / MM, 2), "max": round(float(shell_off.max()) / MM, 1)},
    "shell_vertices_within_0_5mm_of_skin": int(inside),
    "facing_skin_offset_min_mm": round(float(min(fac_off)) / MM, 2),
    "self_crossings": selfx,
    "neck_z_cm": [round((float(neck_pts[:, 2].min()) - Z0) * 100, 2), round((float(neck_pts[:, 2].max()) - Z0) * 100, 2)],
    "armhole_foot_cm": round((float(loops["arm_L"][:, 2].min()) - Z0) * 100, 2),
    "leg_side_top_cm": round((float(loops["leg_L"][:, 2].max()) - Z0) * 100, 2),
    "gusset_width_at_96_mm": None if gus_w is None else round(gus_w / MM, 1),
}
out("report", json.dumps(info))
REVIEW = ROOT / "projects/crosswind-clothes/review/stage3-bodysuit-membrane.json"
REVIEW.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
_o = ROOT / "reference/game/workbench/build-crosswind/bodysuit-outline-membrane.json"
_o.write_text(json.dumps({"neck": [list(map(float, p)) for p in neck_pts],
                          "arm": [list(map(float, p)) for p in loops["arm_L"]],
                          "leg": [list(map(float, p)) for p in loops["leg_L"]], "cut": []}), encoding="utf-8")
_reg = list(obj.data.attributes["CW_Region"].data) if "CW_Region" in obj.data.attributes else None
if _reg is not None and selfx:
    _ft = [int(x.value) for x in _reg]
    _tri_f = [p_.index for p_ in obj.data.polygons for _ in range(len(p_.vertices) - 2)]
    _pairs = Counter()
    for a_, b_ in otree.overlap(otree):
        if a_ < b_ and not (osets[a_] & osets[b_]):
            za = round(float(np.mean([OV[i][2] for i in OT[a_]])), 2)
            _pairs[(min(_ft[_tri_f[a_]], _ft[_tri_f[b_]]), max(_ft[_tri_f[a_]], _ft[_tri_f[b_]]), za)] += 1
    out("self crossings by (regions, z)", _pairs.most_common(12))
out(f"done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
