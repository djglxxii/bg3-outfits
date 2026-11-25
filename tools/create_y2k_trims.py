"""Y2K baggy cargo jeans, stage 3c: waistband, fly, belt loops, back pockets, cargo pockets, patch and hardware.

Runs tools/create_y2k_jeans.py (the shell with its front pocket mouths and turned hems) and lays everything else on it.
Plan: projects/y2k/review/stage1-plan.md sections 4.2 and 13. Sizes are the sheet's, x 0.884 round the body; heights as
drawn, unless marked [mine].

Objects (collection Y2K_JeansItem): Y2K_Waistband, Y2K_BackPockets, Y2K_CargoPockets, Y2K_CargoFlaps, Y2K_FrontLoops and
Y2K_SideLoops are pairs, left first; Y2K_Rivets too. Y2K_BackLoop is centred. Y2K_Fly, Y2K_WaistTab, Y2K_Patch and
Y2K_Button are single (the fly and the tab on the wearer's left, the patch on the right).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/create_y2k_trims.py -- [--save]
"""
import json
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("trims_report", ROOT / "projects/y2k/review/stage3c-trims.json"))
sys.argv = ["blender", "--"] + [a for a in ARGS if a != "--save"]
if "report" not in OPT:
    sys.argv.append("--report=%s" % (ROOT / "projects/y2k/review/stage3c-shell.json"))
G = runpy.run_path(str(ROOT / "tools/create_y2k_jeans.py"))
MM, COLL, MAT, ATTR, ss = ml.MM, G["COLL"], G["MAT"], G["ATTR"], G["ss"]
V0, F0, VN0, index = G["V0"], G["F0"], G["VN0"], G["index"]
N_OUT, HIP_ROWS = G["N_OUT"], G["HIP_ROWS"]
chart_s, polygon_sd, polyline_dist = G["chart_s"], G["polygon_sd"], G["polyline_dist"]
LIFT = 0.25 * MM
TAGS = dict(band=20, band_rim=21, band_inside=22, fly=23, tab=24, pocket=25, pocket_wall=26, cargo=27, cargo_wall=28,
            flap=29, flap_edge=30, flap_inside=31, loop=32, patch=33, rivet=34, button=35)
made, tris = {}, {}


def make(name, part, mirror=True, weld=False, sharp=None):
    p = ml.pair(part) if mirror else part
    obj, n = ml.make_object(name, p, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
    if weld:                                                       # each centre vertex with its own mirror image only
        half = len(obj.data.vertices) // 2
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        pairs = {bm.verts[i + half]: bm.verts[i] for i in range(half) if abs(bm.verts[i].co.x) < 1e-6}
        assert all((a.co - b.co).length < 1e-6 for a, b in pairs.items())
        bmesh.ops.weld_verts(bm, targetmap=pairs)
        bm.to_mesh(obj.data)
        bm.free()
    made[name], tris[name] = obj, n
    return obj


# ================================================================================ the waistband's chart
COLS = [[V0[index[("hip", r, j)]] for r in range(HIP_ROWS + 1)] for j in range(N_OUT + 1)]
COLN = [[VN0[index[("hip", r, j)]] for r in range(HIP_ROWS + 1)] for j in range(N_OUT + 1)]


def col_point(j, d):
    P, N = COLS[j], COLN[j]
    if d <= 0:
        t = (P[1] - P[0]).normalized()
        return P[0] + t * d, N[0]
    for a, b, na, nb in zip(P, P[1:], N, N[1:]):
        L = (b - a).length
        if d <= L:
            return a.lerp(b, d / L), na.lerp(nb, d / L).normalized()
        d -= L
    return P[-1], N[-1]


def band_point(c, d, off=0.0):
    """Column c (float: 0 the centre front, N_OUT the centre back), d metres down from the shell's top edge, off it."""
    c = min(max(c, 0.0), float(N_OUT))
    j = min(int(c), N_OUT - 1)
    (p, n), (q, m) = col_point(j, d), col_point(j + 1, d)
    nn = n.lerp(m, c - j).normalized()
    return p.lerp(q, c - j) + nn * off, nn


def col_at(s, d=0.017, back=False):
    """The column at arc length s from the centre front (or back), measured along the band's middle."""
    acc, js = 0.0, range(N_OUT) if not back else range(N_OUT, 0, -1)
    for j in js:
        k = j + 1 if not back else j - 1
        L = (band_point(j, d)[0] - band_point(k, d)[0]).length
        if acc + L >= s:
            return j + (k - j) * (s - acc) / L
        acc += L
    return float(js[-1])


BAND_D, BAND_T = 33.5 * MM, 1.75 * MM                             # deep (sheet 38 x 0.884), and proud of the shell [mine]
OUTER = ((33.5, 1.75), (26, 1.85), (17, 1.9), (8, 1.85), (2.5, 1.75), (0.6, 1.5))      # (d, off the shell) mm
RIM = ((-0.7, 0.95), (-1.25, 0.2), (-0.8, -0.6), (0.4, -1.1))
INSIDE = ((10, -1.2), (22, -1.2))
SECTION = OUTER + RIM + INSIDE


def grid_faces(nr, nc, base=0, flip=False):
    out = []
    for r in range(nr - 1):
        for c in range(nc - 1):
            q = (base + r * nc + c, base + r * nc + c + 1, base + (r + 1) * nc + c + 1, base + (r + 1) * nc + c)
            out.append(tuple(reversed(q)) if flip else q)
    return out


band = ml.Part()
nc = N_OUT + 1
vs = [band_point(j, d * MM, o * MM)[0] for d, o in SECTION for j in range(nc)]
fs = grid_faces(len(SECTION), nc)
n0 = ml.newell(vs, list(fs[nc + 4]))
flip = n0.dot(VN0[index[("hip", 2, 4)]]) < 0
fs = grid_faces(len(SECTION), nc, flip=flip)
tg = []
for r in range(len(SECTION) - 1):
    tg += [TAGS["band" if r < len(OUTER) - 1 else "band_rim" if r < len(OUTER) + len(RIM) - 1 else "band_inside"]] * (nc - 1)
for k, v in enumerate(vs):
    if k % nc in (0, nc - 1):
        v.x = 0.0
band.add(vs, fs, tg)
wall = [band_point(j, BAND_D, LIFT)[0] for j in range(nc)] + [Vector(vs[j]) for j in range(nc)]
for k in (0, nc - 1, nc, 2 * nc - 1):
    wall[k].x = 0.0
wf = grid_faces(2, nc)
if ml.newell(wall, list(wf[4])).z > 0:
    wf = [tuple(reversed(f)) for f in wf]
band.add(wall, wf, [TAGS["band"]] * len(wf))
make("Y2K_Waistband", band, weld=True)

# the waistband's left end over the right one: thickest at the centre front, fading out under the front loop
TAB_T, TAB_END = 1.3 * MM, 0.0705
c_end = col_at(TAB_END)
tab_c = np.linspace(0, c_end, 10)
sec = np.array(SECTION[:-1]) * MM
tan = np.gradient(sec, axis=0)
nrm2 = np.stack([tan[:, 1], -tan[:, 0]], 1)                       # (d, off) normal: outward on the outer face
nrm2 /= np.linalg.norm(nrm2, axis=1)[:, None]
if nrm2[1, 1] < 0:
    nrm2 = -nrm2
tab = ml.Part()
top, low = [], []
for c in tab_c:
    h = LIFT + TAB_T * (1 - ss(0.35 * c_end, c_end, c)) + 0.05 * MM
    o = sec + nrm2 * h
    b = sec + nrm2 * LIFT
    top.append([band_point(c, d, f)[0] for d, f in o])
    low.append([band_point(c, d, f)[0] for d, f in b])
m = len(sec)
vs = [p for row in top for p in row]
fs = grid_faces(len(tab_c), m)
if ml.newell(vs, list(fs[1])).dot(band_point(0.5, 0.02)[1]) < 0:
    fs = [tuple(reversed(f)) for f in fs]
tab.add(vs, fs, [TAGS["tab"]] * len(fs))


def wall_strip(part, a, b, tag, out):
    """A row of quads between point rows a and b, facing `out` (a vector, or a function of the quad's centre)."""
    base = part.add(list(a) + list(b), [], [])
    n = len(a)
    for k in range(n - 1):
        q = (base + k, base + k + 1, base + n + k + 1, base + n + k)
        cen = sum((part.verts[i] for i in q), Vector()) / 4
        o = out(cen) if callable(out) else out
        part.faces.append(ml.orient(part.verts, q, o))
        part.tags.append(tag)


wall_strip(tab, low[0], top[0], TAGS["tab"], Vector((-1, 0, 0)))
wall_strip(tab, low[-1], top[-1], TAGS["tab"], (top[-1][2] - top[-2][2]))
wall_strip(tab, [r[0] for r in low], [r[0] for r in top], TAGS["tab"], Vector((0, 0, -1)))
wall_strip(tab, [r[-1] for r in low], [r[-1] for r in top], TAGS["tab"], Vector((0, 0, -1)))
make("Y2K_WaistTab", tab, mirror=False)

# ================================================================================ panels cut out of the shell's own faces
T0, OWN0 = ml.tree_any(V0, F0)
TRI0, _ = ml.any_tris(F0)


def normal_at(p):
    loc, _, k, _ = T0.find_nearest(p)
    a, b, c = TRI0[k]
    A, B, C = V0[a], V0[b], V0[c]
    v0, v1, v2 = B - A, C - A, loc - A
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-18:
        return VN0[a]
    w1, w2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    n = VN0[a] * (1 - w1 - w2) + VN0[b] * w1 + VN0[c] * w2
    if abs(p.x) < 1e-6:
        n.x = 0.0
    return n.normalized()


def subdivide(vs, fs):
    vs = list(vs)
    mid, out = {}, []

    def m(a, b):
        key = (min(a, b), max(a, b))
        if key not in mid:
            mid[key] = len(vs)
            vs.append((vs[a] + vs[b]) / 2)
        return mid[key]
    for f in fs:
        c = len(vs)
        vs.append(sum((vs[i] for i in f), Vector()) / len(f))
        for k in range(len(f)):
            a, b, z = f[k], f[(k + 1) % len(f)], f[k - 1]
            out.append((a, m(a, b), c, m(z, a)))
    return vs, out


def onto(p, g):
    """p moved along the shell onto the field's zero line."""
    for _ in range(2):
        n = normal_at(p)
        a = n.orthogonal().normalized()
        b = n.cross(a)
        e = 0.4 * MM
        grad = a * ((g(p + a * e) - g(p - a * e)) / (2 * e)) + b * ((g(p + b * e) - g(p - b * e)) / (2 * e))
        if grad.length < 0.2:
            return p
        p = p - grad * (g(p) / grad.length_squared)
    return p


def quads(f, P):
    """An n-gon cut into quads and triangles at its flattest diagonals, so that the mirrored copy splits the same way."""
    out = []
    f = list(f)
    while len(f) > 4:
        best = None
        for k in range(len(f)):
            a, b, c = (P[f[(k + i) % len(f)]] for i in range(3))
            u, v = (a - b).normalized(), (c - b).normalized()
            area = (a - b).cross(c - b).length
            if area > 1e-9 and (best is None or u.dot(v) < best[0]):
                best = (u.dot(v), k)
        k = best[1]
        # the corner's neighbour: take a quad that swallows the flattest corner
        n = len(f)
        q = [f[(k - 1) % n], f[k], f[(k + 1) % n], f[(k + 2) % n]]
        out.append(tuple(q))
        f = [f[i] for i in range(n) if i not in (k, (k + 1) % n)]
    return out + [tuple(f)]


def panel(gs, near, height, tag, tag_wall, subdiv=1, lift=LIFT):
    """The part of the shell inside every field of gs (<= 0), laid `lift` + height(p) over it, with walls down to lift.
    Cutting one field after another keeps the corners where two of them meet sharp."""
    fs = [f for f in F0 if any(near(V0[i]) for i in f)]
    used = sorted({i for f in fs for i in f})
    re = {i: k for k, i in enumerate(used)}
    vs, fs = [V0[i].copy() for i in used], [tuple(re[i] for i in f) for f in fs]
    for _ in range(subdiv):
        vs, fs = subdivide(vs, fs)
    for g in gs:
        vs, fs, _, ins = sl.split_field(vs, fs, [0] * len(fs), g)
        fs = [f for f, i in zip(fs, ins) if i]
    keep = fs
    used = sorted({i for f in keep for i in f})
    re = {i: k for k, i in enumerate(used)}
    P = [vs[i].copy() for i in used]
    count = {}
    for f in keep:
        for a, b in zip(f, f[1:] + f[:1]):
            count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
    for i in {i for e, n in count.items() if n == 1 for i in e}:     # the cut's small snaps, put back on the line
        p = P[re[i]]
        if abs(p.x) > 1e-6:
            for _ in range(2):
                for g in gs:
                    if abs(g(p)) < 0.9 * MM:
                        p = onto(p, g)
            P[re[i]] = p
    N = [normal_at(p) for p in P]
    top = [p + n * (lift + height(p)) for p, n in zip(P, N)]
    low = [p + n * lift for p, n in zip(P, N)]
    keep = [tuple(re[i] for i in f) for f in keep]
    keep = [q for f in keep for q in quads(f, top)]
    part = ml.Part()
    part.add(top, keep, [tag] * len(keep))
    edges = {}
    for fi, f in enumerate(keep):
        for a, b in zip(f, f[1:] + f[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append((fi, a, b))
    for (_, _), l in edges.items():
        if len(l) == 1:
            fi, a, b = l[0]
            cen = sum((top[i] for i in keep[fi]), Vector()) / len(keep[fi])
            base = part.add([low[a], low[b], top[b], top[a]], [], [])
            part.faces.append(ml.orient(part.verts, (base, base + 1, base + 2, base + 3), (top[a] + top[b]) / 2 - cen))
            part.tags.append(tag_wall)
    return part


def rounded(poly, r):
    """A convex polygon's corners rounded by r: (n, 2) points."""
    out, n = [], len(poly)
    P = [np.array(p, float) for p in poly]
    for k in range(n):
        a, b, c = P[k - 1], P[k], P[(k + 1) % n]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        half = math.acos(np.clip(u @ v, -1, 1)) / 2
        rr = min(r[k] if hasattr(r, "__len__") else r, 0.45 * min(np.linalg.norm(a - b), np.linalg.norm(c - b)) * math.tan(half))
        t = rr / math.tan(half)
        cen = b + (u + v) / np.linalg.norm(u + v) * (rr / math.sin(half))
        p0, p1 = b + u * t, b + v * t
        a0, a1 = math.atan2(*(p0 - cen)[::-1]), math.atan2(*(p1 - cen)[::-1])
        da = (a1 - a0 + math.pi) % math.tau - math.pi
        out += [cen + rr * np.array([math.cos(a0 + da * i / 6), math.sin(a0 + da * i / 6)]) for i in range(7)]
    return np.array(out)


# the fly: the left front's placket, a J from the waistband to z 0.936 [sheet's share of the rise]
FLY_W, FLY_T = 33 * MM, 1.3 * MM
zb = [band_point(c, BAND_D + 0.6 * MM)[0] for c in np.linspace(0, 5, 11)]
fly_poly = np.array([(-0.004, 1.2), (FLY_W, 1.2)] + [(FLY_W * math.cos(a), 0.980 - 0.044 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 12)]
                    + [(-0.004, 0.936)])
fly = panel([lambda p: p.z - float(np.interp(p.x, [q.x for q in zb], [q.z for q in zb])),
             lambda p: polygon_sd(np.array([p.x, p.z]), fly_poly) if p.y > 0 else 0.05],
            lambda p: p.y > 0.05 and p.x < 0.06 and 0.91 < p.z < 1.09,
            lambda p: FLY_T * (1 - 0.5 * ss(3 * MM, 26 * MM, p.x)), TAGS["fly"], TAGS["fly"])
make("Y2K_Fly", fly, mirror=False)

# back pockets: 114 wide, 122 high (130 along the seat), a shallow V bottom, the outer side 4 degrees lower; the mouth
# gapes 1.2 mm [mine]
PK_S, PK_TOP, PK_TILT, PK_T = 0.111, 1.051, math.radians(-4), 1.3 * MM
pk = np.array([(-57.5, 30), (57.5, 30), (51, -104), (0, -122), (-51, -104)]) * MM
pk = rounded(pk[::-1], [15 * MM, 30 * MM, 15 * MM, 1 * MM, 1 * MM])
rot = np.array([[math.cos(PK_TILT), -math.sin(PK_TILT)], [math.sin(PK_TILT), math.cos(PK_TILT)]])


def pk_uv(p):
    s, L = chart_s(p)
    return (np.array([L - s - PK_S, p.z - PK_TOP]) @ rot)


def pk_g(p):
    if p.y > 0 or p.z < 0.90:
        return 0.05
    return polygon_sd(pk_uv(p), pk)


def pk_h(p):
    u, v = pk_uv(p)
    return PK_T + 1.2 * MM * (1 - ss(0, 26 * MM, -v)) * (1 - ss(20 * MM, 56 * MM, abs(u)))


pocket = panel([lambda p: pk_uv(p)[1] if p.y < 0 else 0.05, pk_g], lambda p: p.y < 0.0 and 0.91 < p.z < 1.075 and p.x > 0.02, pk_h, TAGS["pocket"], TAGS["pocket_wall"])
make("Y2K_BackPockets", pocket)

# ================================================================================ cargo pockets
CZ0, CZ1, CW = 0.790, 0.557, 180 * MM                              # mouth and bottom z, width [sheet x 0.884; lowered, §5.1]
CY = 0.58                                                          # its middle, as a fraction of the leg's depth from the back
XI, XS, YF, YB = G["XI"], G["XS"], G["YF"], G["YB"]
_sec = {}


def leg_section(i):
    """Closed section of the left leg at z = 2 mm x i as arc length from the pocket's middle (+ to the front): (u, points)."""
    if i not in _sec:
        z = i * 0.002
        cx, cy = (XI(z) + XS(z)) / 2, (YF(z) + YB(z)) / 2
        P = []
        for k in range(361):
            a = math.tau * k / 360 - math.pi                         # from the inside, through the back, round the outside
            d = Vector((math.cos(a), math.sin(a), 0))
            hit = T0.ray_cast(Vector((cx, cy, z)) + d * 0.22, -d, 0.22)[0]
            P.append((hit.x, hit.y) if hit is not None else (P[-1] if P else (cx, cy)))
        P = np.array(P)
        S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        ym = YB(z) + CY * (YF(z) - YB(z))
        k = next(i for i in range(360) if P[i, 0] > cx and P[i, 1] <= ym < P[i + 1, 1])
        s0 = S[k] + (ym - P[k, 1]) / (P[k + 1, 1] - P[k, 1]) * (S[k + 1] - S[k])
        _sec[i] = (S - s0, P)
    return _sec[i]


def leg_point(u, z):
    i = int(math.floor(z / 0.002))
    f = z / 0.002 - i
    out = []
    for k in (i, i + 1):
        S, P = leg_section(k)
        out.append(Vector((float(np.interp(u, S, P[:, 0])), float(np.interp(u, S, P[:, 1])), z)))
    return out[0].lerp(out[1], f)


def leg_normal(u, z, e=0.016):
    n = (leg_point(u + e, z) - leg_point(u - e, z)).cross(leg_point(u, z + e) - leg_point(u, z - e)).normalized()
    return n if n.x > 0 else -n


def lay(u, z, h):
    return leg_point(u, z) + leg_normal(u, z) * h


CH, CR = CZ0 - CZ1, 26 * MM                                        # height, lower corners' radius
EDGE = 5.5 * MM                                                    # from the front panel's edge to the seam on the leg
PW_, PH_, PR_ = CW / 2 - EDGE, CH - EDGE, CR - EDGE                # the panel: half width, height, corner radius
PLEAT = 38 * MM                                                    # half of the box pleat


def ridge(u, v, pts, w, amp):
    """A soft fold along a polyline (mm), fading out at its ends."""
    q = np.array([u, v]) / MM
    P = np.array(pts, float)
    A, d = P[:-1], np.diff(P, axis=0)
    L = np.linalg.norm(d, axis=1)
    t = np.clip(((q - A) * d).sum(1) / (L * L), 0, 1)
    e = np.linalg.norm(A + d * t[:, None] - q, axis=1)
    k = int(np.argmin(e))
    s = (L[:k].sum() + t[k] * L[k]) / L.sum()
    return amp * MM * math.exp(-(e[k] / w) ** 2) * ss(0, 0.22, s) * ss(1.0, 0.78, s)


def tail(u, v, pts, w, amp):
    """The same, fading only at the far end, and slimmer there (folds that run out of a seam)."""
    q = np.array([u, v]) / MM
    P = np.array(pts, float)
    A, d = P[:-1], np.diff(P, axis=0)
    L = np.linalg.norm(d, axis=1)
    t = np.clip(((q - A) * d).sum(1) / (L * L), 0, 1)
    e = np.linalg.norm(A + d * t[:, None] - q, axis=1)
    k = int(np.argmin(e))
    s = (L[:k].sum() + t[k] * L[k]) / L.sum()
    return amp * MM * math.exp(-(e[k] / (w * (1 - 0.25 * s))) ** 2) * ss(1.0, 0.35, s)


# drape on the panels, pulls under the pleat's hem, gathers along the bottom seam: (points in mm, width, height) [mine,
# after the sheet's 45 and 90 degree views; nothing narrower than the grid can carry]
DRAPE = (([(-80, 62), (-62, 110), (-50, 178)], 7.5, 2.1), ([(-50, 52), (-64, 104), (-76, 158)], 6.5, -1.3),
         ([(-74, 150), (-60, 182), (-46, 214)], 6.0, 1.3),
         ([(78, 62), (62, 112), (52, 176)], 7.5, 2.0), ([(52, 54), (64, 104), (74, 150)], 6.5, -1.2),
         ([(74, 150), (60, 182), (47, 212)], 6.0, 1.2),
         ([(-28, 130), (-19, 170), (-22, 204)], 8, 1.0), ([(24, 118), (15, 160), (19, 206)], 8, -0.9),
         ([(-4, 136), (4, 180)], 10, 0.8),
         ([(-35, 80), (-16, 92), (0, 96), (16, 91), (35, 79)], 4.6, 1.7), ([(-35, 90), (-15, 102), (0, 106), (15, 101), (34, 90)], 5.0, -1.2),
         ([(-30, 104), (-10, 115), (12, 116), (29, 103)], 6, 1.0))
# the gathers: (place along the bottom, how far up, sideways lean of the top end, width, height), fanning out at the corners
GATHER = ((-80, 30, 26, 5.0, 1.9), (-71, 21, 13, 4.6, 2.5), (-58, 15, 5, 4.8, 1.5), (-49, 25, 3, 5.0, 2.3), (-33, 17, 3, 5.4, 2.0), (-21, 13, -2, 4.6, 1.4),
          (-10, 23, -4, 5.6, 2.3), (5, 15, 3, 5.0, 1.6), (16, 20, 2, 5.4, 2.1), (29, 14, -2, 4.6, 1.5), (46, 22, -2, 5.2, 2.3), (57, 14, -5, 4.6, 1.4),
          (69, 22, -13, 4.8, 2.5), (80, 31, -27, 5.0, 2.0))


def gather_line(x, up, lean):
    v0 = 231 - max(abs(x) - 62, 0) * 0.95
    return [(x, v0), (x + 0.45 * lean, v0 - 0.62 * up), (x + lean, v0 - up - 6)]


BUNCH = tuple((gather_line(x, up, lean), w, h) for x, up, lean, w, h in GATHER)
SIDES = (([(-86, 112), (-70, 118)], 7.0, 0.7), ([(-86, 148), (-68, 140)], 7.0, 0.9), ([(-86, 182), (-66, 168)], 7.0, 1.2),
         ([(86, 100), (71, 106)], 7.0, 0.7), ([(86, 138), (69, 130)], 7.0, 0.9), ([(86, 176), (67, 164)], 7.0, 1.2))


def panel_h(u, v):
    """Height (m) of the pocket's front panel over the leg at (u from the middle, v down from the mouth)."""
    depth = 3.6 * MM + 9.6 * MM * ss(0, 0.85 * CH, v)
    e = min(PW_ - abs(u), PH_ - v)
    if abs(u) > PW_ - PR_ and v > PH_ - PR_:
        e = PR_ - math.hypot(abs(u) - (PW_ - PR_), v - (PH_ - PR_))
    e = max(e, 0.0)
    h = LIFT + depth + 3.4 * MM * ss(0, 34 * MM, e) * ss(0, 60 * MM, v) + 1.2 * MM * ss(120 * MM, 190 * MM, v) * ss(0, 22 * MM, e)
    side = 1 if u > 0 else -1
    au = abs(u) - side * 1.1 * MM * math.sin(v / (33 * MM) + (0.4 if u > 0 else 2.1)) * ss(40 * MM, 80 * MM, v)      # the fold wanders
    low = ss(0, 14 * MM, PH_ - v) * ss(14 * MM, 46 * MM, v)        # the pleat flattens into the bottom seam and the mouth
    h += low * (2.7 * MM * (1 - ss(PLEAT - 0.2 * MM, PLEAT + 0.9 * MM, au))        # the box pleat and its folded edge
                + 0.5 * MM * math.exp(-((au - PLEAT + 1.6 * MM) / (1.3 * MM)) ** 2)
                - 1.6 * MM * math.exp(-((au - PLEAT - 3.0 * MM) / (4.5 * MM)) ** 2))
    if au < PLEAT - 0.5 * MM:
        h += 0.6 * MM * ss(79 * MM, 77.4 * MM, v) * low            # the pleat's own hem
    off = 1 - math.exp(-((au - PLEAT) / (2.6 * MM)) ** 2)          # no drape on the folded edge itself
    h += off * sum(ridge(u, v, *r) for r in DRAPE) * ss(0, 8 * MM, e)
    h += sum(tail(u, v, *r) for r in BUNCH) * ss(-1.5 * MM, 6 * MM, e) * (0.35 + 0.65 * off)
    h += sum(ridge(u, v, *r) for r in SIDES) * ss(-1.5 * MM, 6 * MM, e) * off
    return h


def cargo_uz(u, v):
    """Pocket (u, v) to the leg's chart: a little narrower at the gathered mouth, the bottom hanging lower in the middle."""
    wander = 0.9 * MM * math.sin(v / (26 * MM) + (1.0 if u > 0 else 2.6)) * ss(0.5 * PW_, PW_, abs(u)) * ss(40 * MM, 90 * MM, v) * ss(PH_, PH_ - 40 * MM, v)
    return (u * (0.975 + 0.045 * ss(0, 0.6 * CH, v)) + wander,
            CZ0 - v * (1 + 0.022 * (1 - (u / (CW / 2)) ** 2)))


cu = np.array([0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 32.6, 34.8, 36.2, 37.3, 38.0, 38.6, 39.3, 40.6, 42.4, 44, 46.5, 49.2, 52, 54.8, 57.6,
               60.4, 63.2, 66, 68.8, 71.6, 74.4, 77, 79.2, 81.2, 83, 84.5]) * MM
cu = np.concatenate([-cu[:0:-1], cu])
cv = np.concatenate([[0, 14, 28, 42, 50], np.arange(55, 77, 3.6), [78.2, 80, 82.6], np.arange(85.4, 176, 3.4),
                     np.arange(178, 224, 2.7), [225.2, 226.2, 226.9, 227.3, 227.5]]) * MM
cv *= PH_ / cv[-1]


def half_width(v):
    k = max(min(v, PH_ - 0.04 * MM) - (PH_ - PR_), 0.0)
    return PW_ - PR_ + math.sqrt(max(PR_ * PR_ - k * k, 0.0)) if k > 0 else PW_


ncu = len(cu)
grid_uv = []
for v in cv:
    hw = half_width(v)
    row = []
    for u in cu:
        a = abs(u)
        uu = u if a <= 44 * MM else math.copysign(44 * MM + (hw - 44 * MM) * (a - 44 * MM) / (PW_ - 44 * MM), u)
        row.append((uu, v))
    grid_uv.append(row)
cargo = ml.Part()
pts = [lay(*cargo_uz(u, v), panel_h(u, v)) for row in grid_uv for u, v in row]
fs = grid_faces(len(cv), ncu)
if ml.newell(pts, list(fs[5 * ncu + 12])).x < 0:
    fs = [tuple(reversed(f)) for f in fs]
cargo.add(pts, fs, [TAGS["cargo"]] * len(fs))
# the gusset: from the panel's edge round and in under it (its fold), then out to the seam on the leg
border = [r * ncu for r in range(len(cv))] + [(len(cv) - 1) * ncu + j for j in range(1, ncu - 1)] \
    + [r * ncu + ncu - 1 for r in range(len(cv) - 1, -1, -1)]
flat = [q for row in grid_uv for q in row]
buv = np.array([flat[i] for i in border])
tan2 = np.gradient(buv, axis=0)
nor2 = np.stack([-tan2[:, 1], tan2[:, 0]], 1)
nor2 /= np.linalg.norm(nor2, axis=1)[:, None]
if nor2[3, 0] > 0:
    nor2 = -nor2
for _ in range(3):
    nor2[1:-1] = (nor2[:-2] + 2 * nor2[1:-1] + nor2[2:]) / 4
    nor2 /= np.linalg.norm(nor2, axis=1)[:, None]
arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(buv, axis=0), axis=1))]) / MM
GUSSET = ((0.8, 0.975), (1.5, 0.93), (1.8, 0.86), (1.5, 0.77), (0.5, 0.63), (0.5, 0.50), (1.8, 0.37), (3.6, 0.24), (4.8, 0.12), (5.5, 0.0))
rowsg = [border]
for o, f in GUSSET:
    row = []
    for k, i in enumerate(border):
        u, v = buv[k]
        top = panel_h(u, v)
        pucker = 0.35 * math.sin(arc[k] / 4.1 + 1.3 * math.sin(arc[k] / 15.0)) * (1 - abs(2 * f - 1)) * (0.5 + 0.5 * ss(120 * MM, 210 * MM, v))
        uu, vv = buv[k] + nor2[k] * (o + pucker) * MM
        row.append(len(cargo.verts))
        cargo.add([lay(*cargo_uz(uu, vv), LIFT + (top - LIFT) * f)], [], [])
    rowsg.append(row)
for a, b in zip(rowsg, rowsg[1:]):
    for k in range(len(border) - 1):
        q = (a[k], a[k + 1], b[k + 1], b[k])
        c3 = sum((cargo.verts[i] for i in q), Vector()) / 4
        out3 = lay(*cargo_uz(*(buv[k] + nor2[k] * 12 * MM)), 0.004) - lay(*cargo_uz(*buv[k]), 0.004)
        if a is border:
            out3 = leg_normal(*cargo_uz(*buv[k]))
        cargo.faces.append(q)
        cargo.tags.append(TAGS["cargo_wall"])
# one winding for the whole gusset, the panel's
wf = cargo.faces[len(fs):]
p0 = next(f for f in fs if border[2] in f and border[3] in f)
fwd = (p0.index(border[3]) - p0.index(border[2])) % 4 == 1
if fwd:                                                            # a shared edge runs the other way in its neighbour
    cargo.faces[len(fs):] = [tuple(reversed(f)) for f in wf]
make("Y2K_CargoPockets", cargo)

# the flap: sewn on 12 mm over the mouth, 72 mm deep, 5 mm wider than the pocket on each side, lying on it
FZ0, FD, FW, FT = CZ0 + 12 * MM, 72 * MM, 95 * MM, 2.4 * MM
fd = np.array([0, 1.2, 2.6, 4.6, 7, 10, 12.6, 14, 15.4, 18, 22, 26, 30, 34, 38, 42, 46, 50, 54, 58, 61.5, 63.2, 64.4, 65.6, 67, 68.8, 70.2, 71.2, 71.8, 72]) * MM
fu = np.concatenate([np.arange(0, 78.1, 3.0), [80.5, 82.8, 85, 86.6, 87.6, 88.6, 90, 91.8, 93.2, 94.2, 94.8, 95]]) * MM
fu = np.concatenate([-fu[:0:-1], fu])
FRAD = 7 * MM                                                      # its lower corners' radius
FFOLD = (([(-90, 10), (-74, 30), (-58, 54)], 6.5, 1.5), ([(90, 10), (72, 32), (54, 56)], 6.5, 1.5), ([(-26, 16), (-8, 40), (4, 64)], 9, -1.1),
         ([(28, 16), (40, 38), (50, 62)], 8, 1.1), ([(-54, 18), (-46, 40), (-38, 66)], 8, 1.0), ([(-76, 50), (-42, 60), (0, 55)], 6, -0.9),
         ([(10, 44), (36, 58), (70, 56)], 6, -0.8), ([(-10, 14), (14, 34), (20, 52)], 7, 0.8))


def flap_hw(d):
    k = max(min(d, FD - 0.15 * MM) - (FD - FRAD), 0.0)
    return FW - FRAD + math.sqrt(max(FRAD * FRAD - k * k, 0.0))


def flap_e(u, d):
    """Distance from the flap's free edge, round its corners."""
    if abs(u) > FW - FRAD and d > FD - FRAD:
        return max(FRAD - math.hypot(abs(u) - (FW - FRAD), d - (FD - FRAD)), 0.0)
    return min(FW - abs(u), FD - d)


def flap_in(u, d):
    """Height of the flap's underside over the leg."""
    z = FZ0 - d
    base = LIFT + 4.4 * MM * ss(0, 11 * MM, d) + 10.6 * MM * ss(8 * MM, 72 * MM, d)
    uu = u / 0.985
    v = (CZ0 - z) / (1 + 0.022 * (1 - min(abs(uu) / (CW / 2), 1) ** 2))
    under = 0.0
    if v > -14 * MM:
        under = max(panel_h(max(-PW_ + 2 * MM, min(PW_ - 2 * MM, uu + o)), max(v, 0.0)) for o in (-5 * MM, 0.0, 5 * MM))
        under = (under + 1.5 * MM) * ss(-11 * MM, -2.5 * MM, v)
    low = ss(24 * MM, 72 * MM, d)
    pleat = 1.6 * MM * (1 - ss(PLEAT - 8 * MM, PLEAT + 12 * MM, abs(u))) * ss(16 * MM, 60 * MM, d)
    corner = 2.4 * MM * ss(58 * MM, 95 * MM, abs(u)) * low                        # the corners stick out a little
    wave = 1.1 * MM * math.sin(u / (19 * MM) + 0.7 + 0.6 * math.sin(u / (47 * MM))) * low
    folds = sum(ridge(u, d, *r) for r in FFOLD)
    e = flap_e(u, d) / MM                                          # the stitching draws the edge and the top strip in little puckers
    folds += 0.35 * MM * math.sin(u / (4.2 * MM) + 1.2 * math.sin(u / (17 * MM))) * math.exp(-((e - 9) / 5) ** 2) * ss(20 * MM, 40 * MM, d)
    folds += 0.4 * MM * math.sin(u / (4.8 * MM) + 1.5 * math.sin(u / (23 * MM))) * math.exp(-((d / MM - 20) / 5) ** 2)
    h = base + pleat + corner + wave + folds
    k = 2.0 * MM                                                    # a soft maximum, so the pocket shows through smoothly
    return 0.5 * (h + under + math.sqrt((h - under) ** 2 + k * k)) if under > 0 else h


def flap_top(u, d):
    """The flap's thickness: a turned, stitched edge along its three free sides, rounded over, and the sewn strip on top."""
    e = flap_e(u, d) / MM
    t = FT * ss(-1.5 * MM, 4 * MM, d)
    t += MM * (0.55 * math.exp(-((e - 3.4) / 2.4) ** 2) - 0.6 * math.exp(-((e - 7.6) / 1.2) ** 2)) * ss(4 * MM, 12 * MM, d)
    t -= 0.55 * MM * math.exp(-((d / MM - 14) / 1.3) ** 2)
    q = max(1 - e / 1.3, 0.0)
    return t - 1.3 * MM * (1 - math.sqrt(max(1 - q * q, 0.0))) * ss(0, 3 * MM, d)


flap = ml.Part()
outer, inner = [], []
for d in fd:
    ro, ri = [], []
    hw = flap_hw(d)
    for u in fu:
        if abs(u) > 78 * MM:
            u = math.copysign(78 * MM + (hw - 78 * MM) * (abs(u) - 78 * MM) / (FW - 78 * MM), u)
        dd = d * (1 + 0.065 * (abs(u) / FW) ** 2.5 + 0.012 * math.sin(u / (24 * MM) + 2.0) * ss(40 * MM, 72 * MM, d))      # its corners hang lower [sheet]
        h = flap_in(u, d)
        ro.append(lay(u, FZ0 - dd, h + flap_top(u, d)))
        ri.append(lay(u, FZ0 - dd, h))
    outer.append(ro)
    inner.append(ri)
nfu = len(fu)
vs = [p for r in outer for p in r]
fs = grid_faces(len(fd), nfu)
if ml.newell(vs, list(fs[5 * nfu + 12])).x < 0:
    fs = [tuple(reversed(f)) for f in fs]
flap.add(vs, fs, [TAGS["flap"]] * len(fs))
cen = leg_point(0, FZ0 - FD / 2)
wall_strip(flap, [r[0] for r in inner], [r[0] for r in outer], TAGS["flap_edge"], outer[5][0] - outer[5][3])
wall_strip(flap, [r[-1] for r in inner], [r[-1] for r in outer], TAGS["flap_edge"], outer[5][-1] - outer[5][-4])
wall_strip(flap, inner[-1], outer[-1], TAGS["flap_edge"], Vector((0, 0, -1)))
wall_strip(flap, inner[0], outer[0], TAGS["flap_edge"], Vector((0, 0, 1)))
kr = [k for k, d in enumerate(fd) if d >= 17.9 * MM]                # the underside, from 18 mm down to the lower edge
vs = [p for k in kr for p in inner[k]]
fs = grid_faces(len(kr), nfu)
if ml.newell(vs, list(fs[2 * nfu + 12])).x > 0:
    fs = [tuple(reversed(f)) for f in fs]
flap.add(vs, fs, [TAGS["flap_inside"]] * len(fs))
make("Y2K_CargoFlaps", flap)

# ================================================================================ belt loops
LOOP_W, LOOP_T = 12 * MM, 1.8 * MM
LOOP_PATH = ((0.2, 2.9), (1.6, 3.0), (5, 3.8), (12, 4.5), (22, 4.6), (30, 4.0), (35, 3.1), (40, 1.9), (45.5, 1.45))


def round_strap(path, side, w, t):
    """A folded strip with rounded edges along path [(centre, out normal)]: (verts, faces), ends capped."""
    half, th, sec = w / 2, t / 2, []
    for cx, cy, a0 in ((half - th * 0.8, 1, 90), (half - th * 0.8, -1, 0), (-half + th * 0.8, -1, -90), (-half + th * 0.8, 1, -180)):
        for k in range(4):
            a = math.radians(a0 - 30 * k)
            sec.append((cx + math.cos(a) * th * 0.8, cy * th * 0.2 + math.sin(a) * th * 0.8))
    m, V, F = len(sec), [], []
    for c, nrm in path:
        V += [c + side * x + nrm * y for x, y in sec]
    for s in range(len(path) - 1):
        for k in range(m):
            F.append((s * m + k, s * m + (k + 1) % m, (s + 1) * m + (k + 1) % m, (s + 1) * m + k))
    if ml.newell(V, list(F[m // 8])).dot(sum((V[i] for i in F[m // 8]), Vector()) / 4 - (path[0][0] + path[1][0]) / 2) < 0:
        F = [tuple(reversed(f)) for f in F]
    for s, o in ((0, 1), (len(path) - 1, len(path) - 2)):
        q = [s * m + k for k in range(m)]
        if ml.newell(V, q).dot(path[s][0] - path[o][0]) < 0:
            q.reverse()
        F += [tuple(q[a] for a in (0, b, b + 1)) for b in range(1, m - 1)]
    return V, F


SHELL_T, _ = ml.tree_any(G["V"], G["F"])                          # with the raised pocket mouths


def loop(c, centre=False):
    P = np.array(LOOP_PATH) * MM
    for _ in range(1):                                              # a smooth path through twice the stations
        Q = [P[0]]
        for k in range(len(P) - 1):
            a, b = P[k], P[k + 1]
            p_, q_ = (P[k - 1] if k else 2 * a - b), (P[k + 2] if k + 2 < len(P) else 2 * b - a)
            Q += [(9 * (a + b) - (p_ + q_)) / 16, b]
        P = np.array(Q)
    tan = np.gradient(P, axis=0)
    N2 = np.stack([tan[:, 1], -tan[:, 0]], 1)
    N2 /= np.linalg.norm(N2, axis=1)[:, None]
    if N2[6, 1] < 0:
        N2 = -N2
    e = 0.25
    side = (band_point(min(c + e, N_OUT), 0.017)[0] - band_point(max(c - e, 0), 0.017)[0]).normalized()
    if centre:
        side = Vector((1, 0, 0))
    path = []
    for (d, o), (nd, no) in zip(P, N2):
        p, n = band_point(c, d, o)
        q, _ = band_point(c, d + 0.002, o)
        dn = (q - p).normalized()
        path.append((p, (dn * nd + n * no).normalized()))
    for rounds in range(30):
        V, F = ml.box_strap(path, side, LOOP_W + 0.6 * MM, LOOP_T + 0.5 * MM)       # with 0.25 mm of room all round
        t, owner = ml.tree_any(V, F)
        bad = {owner[i] for tr in (SHELL_T, BAND_T_TREE, TAB_TREE) for i, _ in t.overlap(tr)}
        if not bad:
            break
        st = {min(fi // 4, len(path) - 1) for fi in bad} | {min(fi // 4 + 1, len(path) - 1) for fi in bad}      # the check's plain box
        path = [(p + n * 0.15 * MM, n) if k in st else (p, n) for k, (p, n) in enumerate(path)]
    assert not bad, ("loop still cuts", c, bad)
    V, F = round_strap(path, side, LOOP_W, LOOP_T)
    part = ml.Part()
    part.add(V, F, [TAGS["loop"]] * len(F))
    return part, rounds


BAND_T_TREE, _ = ml.tree_any(*ml.world_mesh(made["Y2K_Waistband"]))
TAB_TREE, _ = ml.tree_any(*ml.world_mesh(made["Y2K_WaistTab"]))
c_front = col_at(0.071)
c_side = next(c for c in np.arange(N_OUT, N_OUT / 2, -0.05) if band_point(c, 0.017)[0].x > 0.134)
lf, r1 = loop(c_front)
ls, r2 = loop(c_side)
lb, r3 = loop(float(N_OUT), centre=True)
make("Y2K_FrontLoops", lf, sharp=40)
make("Y2K_SideLoops", ls, sharp=40)
make("Y2K_BackLoop", lb, mirror=False, sharp=40)
print("OUT loops: front at x %.3f, side at (%.3f, %.3f); lifts %s" % (
    band_point(c_front, 0.017)[0].x, *band_point(c_side, 0.017)[0].xy, (r1, r2, r3)))

# ================================================================================ leather patch (right back), on the band
PATCH_W, PATCH_D0, PATCH_D1, PATCH_T = 56 * MM, 5.0 * MM, 28.5 * MM, 0.9 * MM
cp = [col_at(0.087 + x, back=True) for x in np.linspace(-PATCH_W / 2, PATCH_W / 2, 8)]
dp = np.linspace(PATCH_D1, PATCH_D0, 4)


def band_off(d):
    ds = np.array([x for x, _ in OUTER][::-1]) * MM
    return float(np.interp(d, ds, np.array([y for _, y in OUTER][::-1]) * MM))


patch = ml.Part()
top = [[band_point(c, d, band_off(d) + LIFT + PATCH_T)[0] for c in cp] for d in dp]
low = [[band_point(c, d, band_off(d) + LIFT)[0] for c in cp] for d in dp]
vs = [p for r in top for p in r]
fs = grid_faces(len(dp), len(cp))
if ml.newell(vs, list(fs[2])).dot(band_point(cp[3], 0.017)[1]) < 0:
    fs = [tuple(reversed(f)) for f in fs]
patch.add(vs, fs, [TAGS["patch"]] * len(fs))
pc = sum(vs, Vector()) / len(vs)
for a, b in ((low[0], top[0]), (low[-1], top[-1]), ([r[0] for r in low], [r[0] for r in top]), ([r[-1] for r in low], [r[-1] for r in top])):
    wall_strip(patch, a, b, TAGS["patch"], lambda c: c - pc)
make("Y2K_Patch", patch.mirrored(), mirror=False)

# ================================================================================ button and rivets
TREES = [SHELL_T] + [ml.tree_any(*ml.world_mesh(made[n]))[0] for n in ("Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets")]
BUTTON = ((1.0, 1.0), (1.0, 1.5), (0.975, 1.9), (0.92, 2.2), (0.84, 2.32), (0.76, 2.25), (0.70, 1.95), (0.66, 1.8),
          (0.50, 1.9), (0.28, 2.05), (0.0, 2.1))
p, n = band_point(col_at(0.015), 0.0165)
vs, fs, _, _ = ml.dome(TREES, p, n, 8.5 * MM, 40, BUTTON)
button = ml.Part()
button.add(vs, fs, [TAGS["button"]] * len(fs))
make("Y2K_Button", button, mirror=False, sharp=35)

RIVET = ((1.0, 0.35), (0.97, 0.65), (0.86, 0.92), (0.66, 1.05), (0.54, 1.05), (0.47, 1.28), (0.34, 1.5), (0.18, 1.6), (0.0, 1.62))
rivets = ml.Part()


def shell_at(s, z):
    """The shell's point at arc s from the centre front, height z."""
    Q = G["hip_outline"](z)
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    q = Vector((float(np.interp(s, S, Q[:, 0])), float(np.interp(s, S, Q[:, 1])), z))
    loc, _, _, _ = T0.find_nearest(q)
    return loc, normal_at(loc)


uv_in = np.array([-57 * MM + 6.5 * MM, -6.5 * MM]) @ rot.T
uv_out = np.array([57 * MM - 6.5 * MM, -6.5 * MM]) @ rot.T
spots = [(G["S_SEAM"] - 7 * MM, 1.0040), (0.0835, float(G["MOUTH"][0][1]) - 0.052)]
for q in (uv_in, uv_out):
    spots.append((chart_s(Vector((0, -0.13, PK_TOP + q[1])))[1] - (PK_S + q[0]), PK_TOP + q[1]))
for s, z in spots:
    p, n = shell_at(s, z)
    vs, fs, _, _ = ml.dome(TREES, p, n, 4.2 * MM, 24, RIVET)
    rivets.add(vs, fs, [TAGS["rivet"]] * len(fs))
    print("OUT rivet at", [round(x, 3) for x in p])
make("Y2K_Rivets", rivets, sharp=35)

# ================================================================================ the shell under the cargo pockets goes
shell = bpy.data.objects["Y2K_Jeans"]
bm = bmesh.new()
bm.from_mesh(shell.data)


def hidden(p):
    q = Vector((abs(p.x), p.y, p.z))
    if not (CZ1 + 0.012 < q.z < CZ0 - 0.034) or q.x < 0.10:
        return False
    S, P = leg_section(int(round(q.z / 0.002)))
    k = int(np.argmin(((P - np.array([q.x, q.y])) ** 2).sum(1)))
    u = abs(S[k])
    return u < CW / 2 - 0.012 and not (u > CW / 2 - 0.03 and q.z < CZ1 + 0.03)


gone = [f for f in bm.faces if all(hidden(v.co) for v in f.verts)]
nl = sum(1 for f in gone if f.calc_center_median().x > 0)
assert len(gone) == 2 * nl, (len(gone), nl)
bmesh.ops.delete(bm, geom=gone, context="FACES")
bm.to_mesh(shell.data)
bm.free()
shell.data.calc_loop_triangles()
tris["Y2K_Jeans"] = len(shell.data.loop_triangles)
made["Y2K_Jeans"] = shell
print("OUT shell faces under the cargo pockets removed:", len(gone))

own, between = ml.crossings({n: ml.world_mesh(o, triangles=True) for n, o in made.items()})
print("OUT own", {k: v for k, v in own.items() if v})
print("OUT between", between)
for (a, b), n in between.items():
    ta, _ = ml.tree_any(*ml.world_mesh(made[a]))
    Va, Fa = ml.world_mesh(made[a])
    tb, _ = ml.tree_any(*ml.world_mesh(made[b]))
    tri, _ = ml.any_tris(Fa)
    for i, _ in ta.overlap(tb)[:6]:
        print("OUT   %s x %s at" % (a, b), [round(x, 4) for x in sum((Va[k] for k in tri[i]), Vector()) / 3])
print("OUT tris", tris, "total", sum(tris.values()))
REPORT.write_text(json.dumps(dict(tris=tris, total=sum(tris.values()), crossings_self={k: v for k, v in own.items() if v},
                                  crossings_between={" x ".join(k): v for k, v in between.items()}), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
