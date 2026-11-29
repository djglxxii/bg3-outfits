"""Shoes as a solid sampled in rings: the method of tools/create_aerobics_sneakers.py (and Dorothy's boots before it),
with its constants turned into settings. The Aerobics script cuts and raises its overlay panel with these and keeps its
own copy of the rest, as shipped; a new shoe imports all of it.

The upper is a signed field: a shaft from the bare leg's convex sections, and a foot box (a rounded box in each upright
section), in a smooth union. It is sampled in rings perpendicular to a spine (upright shaft, an arc through the ankle,
the foot line, a toe fan) and cut at the sole's top line z_i(y). The sole is a profile swept round the upper's
footprint, closed by a footbed and an underside. Overlay panels are cut out of the upper along a scalar field's zero
line and raised with a wall of their own: one panel (split_field, raise_panel), or several at different heights with
rounded edges (terrace). Chart gives a place on the upper as (length along its top centre line from the toe, girth from
that line), which panels are drawn in. Flat laces settle on the surface (lace_path, lace_stations, flat_tube).
A heel (the Sock Hop Mary Janes, tools/create_sock_hop_shoes.py) is built in the frame its profile was drawn in (tilt),
its opening cut along a field (clip_field, rim_loop) and bound with a rolled edge and a facing (rolled_edge), on a
platform sole (platform_profile for build_sole) and a block heel seated under it (build_heel).
A boot whose shaft is drawn (the Mosh Pit Buckle Boots, tools/create_mosh_pit_boots.py) passes its own convex sections
(Solid(hulls=...)); a lugged tread (from Dorothy's boots) is lug_pattern for build_sole(lugs=...), its profile called
with g=1 in a groove.

  import shoelib as sl
  sl.configure(REGIONS=..., ZI_CTRL=..., ...)      # every name in SETTINGS; those with a default may be left out
  solid = sl.Solid(leg_tree)                       # a BVH of one bare leg (x > 0); hulls=[polygon per SHAFT_Z] instead
  uv, uf, ut, rows, spine, info = sl.build_upper(solid)
  sole, outline, info, landmarks = sl.build_sole(solid, uv, uf, profile, bands, edge_out)
  # lugged: build_sole(..., lugs=(sl.lug_pattern(pitch, land, wall), (y0, y1) left flat, depth))

Only the left shoe is built; meshlib.pair mirrors it. Faces +y, x > 0 is the body's left, metres.
"""
import math

import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

import meshlib as ml

MM = ml.MM
# name: default (None = must be given). What each means is commented in tools/create_aerobics_sneakers.py.
SETTINGS = dict(
    REGIONS=None, ZI_CTRL=None, ZB_CTRL=None, XC_CTRL=None, A_CTRL=None, ZT_CTRL=None,
    Y_FOOT_BACK=None, Y_HC=None, Y_TC=None, Y_TIP=None, PT=0.62, PT_H=0.40, HW=4 * MM, HB=8 * MM, NT=2.0, NB=4.0,
    K_FILLET=0.020, DROP=0.012, SHAFT_OFF=None, Z_TUBE=0.150, K_TUBE=0.006, TUBE_LOW=0.0, BULGE_BACK=8 * MM, BULGE_SIDE=2 * MM,
    FRONT_FULL=6 * MM, SPINE_FRONT_GAP=0.028, COLS=64, NR=256, RING_STEP_SHAFT=0.012, RING_STEP_FOOT=0.010,
    RING_STEP_ARC_OUT=0.010, TOE_AXIS_DROP=0.015, TOE_STEP=0.008, COLLAR_BACK=None, COLLAR_FRONT=None, TONGUE=0.0,
    TONGUE_W=0.42, TONGUE_P=4.0, TONGUE_LEAN=0.0, COLLAR_FACING=0.008, COLLAR_T=4 * MM, COLLAR_PAD=3 * MM,
    ROLL=((0.4 * MM, 1.8 * MM), (-2.0 * MM, 3.0 * MM), (-4.0 * MM, 1.8 * MM)), N_COLLAR_MID=2, Z_SPINE_TOP=None,
    FILLET_FADE=0.0, Z_ARC=None, LACE_Y0=0.052, LACE_RING_AHEAD=1.5 * MM, OVER_T=1.5 * MM, SOLE_GAP=0.3 * MM, SOLE_STEP=5 * MM,
    ARC_STEP=3.5 * MM, TOE_ARC=0.030, HEEL_ARC=0.030, ACROSS=8, SHAFT_Z0=0.100, SHAFT_N=24, FOOT_TOE_Y=0.146,
    FOOT_HEEL_Y=-0.103, LACE_W=2.2 * MM, LACE_T=0.7 * MM, LACE_END_W=0.6, LACE_CLEAR=0.3 * MM,
    SECTION=((1.0, 0.0), (1.0, 0.55), (0.55, 1.0), (-0.55, 1.0), (-1.0, 0.55), (-1.0, 0.0), (-1.0, -0.55),
             (-0.55, -1.0), (0.55, -1.0), (1.0, -0.55)))


def configure(**given):
    """Set every SETTINGS name as a module global and build the derived curves."""
    unknown = set(given) - set(SETTINGS)
    assert not unknown, f"unknown settings {sorted(unknown)}"
    vals = {**SETTINGS, **given}
    missing = [k for k, v in vals.items() if v is None]
    assert not missing, f"settings without a value: {missing}"
    g = globals()
    g.update(vals)
    g["z_i"], g["z_b"] = ml.pchip(vals["ZI_CTRL"]), ml.pchip(vals["ZB_CTRL"])
    g["XC"], g["AW"], g["ZT"] = (ml.pchip(vals[k]) for k in ("XC_CTRL", "A_CTRL", "ZT_CTRL"))
    g["FOOT_TOP"] = max(z for _, z in vals["ZT_CTRL"])
    g["SHAFT_Z"] = [round(vals["SHAFT_Z0"] + 0.005 * i, 3) for i in range(vals["SHAFT_N"])]
    g["shaft_off"] = vals["SHAFT_OFF"]
    g["LACE_SIDES"] = len(vals["SECTION"])


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k / 4


# =============================================================================== the solid
ANG = 360


class Solid:
    """The upper as a signed field: the shaft from the bare leg's convex sections, the foot box, their smooth
    union, open below the cupsole line."""

    def __init__(self, leg_tree, hulls=None):
        """The shaft's section at each SHAFT_Z is the bare leg's convex section (rays from inside it), or, with `hulls`,
        the given convex polygons [(x, y), ...], one per SHAFT_Z: a shaft drawn larger than the leg in some directions
        than others (the Mosh Pit boots stand 2 cm off the shin and 0.7 cm off its sides; SHAFT_OFF then adds to it)."""
        LEG = leg_tree
        self.c, self.r = [], []
        if hulls is not None:
            assert len(hulls) == len(SHAFT_Z), f"{len(hulls)} hulls for {len(SHAFT_Z)} shaft heights"
        for i, z in enumerate(SHAFT_Z):
            if hulls is not None:
                hull = ml.hull2d([tuple(p) for p in hulls[i]])
                o = ml.poly_centroid(hull)
            else:
                o = (0.096, -0.056)
                for _ in range(2):
                    pts = []
                    for k in range(ANG):
                        a = math.tau * k / ANG
                        hit, _, _, _ = LEG.ray_cast(Vector((o[0], o[1], z)), Vector((math.cos(a), math.sin(a), 0.0)), 0.2)
                        if hit is not None:
                            pts.append((round(hit.x, 6), round(hit.y, 6)))
                    hull = ml.hull2d(pts)
                    o = ml.poly_centroid(hull)
            self.c.append(o)
            self.r.append([ml.ray_poly(o, (math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG)), hull,
                                       far=False) for k in range(ANG)])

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

    def f_leg(self, x, y, z):
        r, th, dy, R = self.section(x, y, z)
        R += shaft_off(z)
        cb = max(0.0, -dy / r) if r > 1e-9 else 0.0          # cos of the angle from straight back
        R += (1 - ml.smoothstep(0.07, 0.11, z)) * (BULGE_BACK * cb ** 3 + BULGE_SIDE * cb)
        cf = max(0.0, dy / r) if r > 1e-9 else 0.0           # cos of the angle from straight ahead
        R += FRONT_FULL * cf ** 3 * ml.smoothstep(COLLAR_FRONT - 0.005, COLLAR_FRONT - 0.050, z)
        pad = COLLAR_PAD * ml.smoothstep(COLLAR_BACK - 0.024, COLLAR_BACK - 0.010, z)
        lean = TONGUE_LEAN * ml.smoothstep(COLLAR_FRONT - 0.010, COLLAR_FRONT + TONGUE, z)
        if pad > 0 or lean != 0:
            front = math.exp(-(((th - math.pi / 2 + math.pi) % math.tau - math.pi) / 0.6) ** 4)
            R += pad * (1 - front) - lean * front     # no padding on the tongue (front, +y); it leans
        return r - R

    def f_shaft(self, x, y, z):
        f = self.f_leg(x, y, z)
        if z < Z_TUBE:
            r, _, _, R = self.section(x, y, Z_TUBE)
            t = r - R - shaft_off(Z_TUBE)
            k = K_TUBE * ml.smoothstep(Z_TUBE, Z_TUBE - 0.015, z)
            h = max(k - abs(f - t), 0.0) / k if k > 0 else 0.0
            f = min(f, t) - h * h * k / 4
        if TUBE_LOW:
            # The shaft ends at TUBE_LOW instead of running down to the sole. A heel's ankle stands over the arch: its
            # column ran down the waist 1.5 mm inside the box's wall, and the fillet blew the two up by 5 mm into a bump
            # the sole could not sweep round (Sock Hop shoes, 2026-11-26).
            f = max(f, TUBE_LOW - z)
        return f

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
        k = K_FILLET                                     # fading out where the foot box ends, or it bumps the heel's corners
        if FILLET_FADE:
            k *= ml.smoothstep(Y_FOOT_BACK + 0.002, Y_FOOT_BACK + FILLET_FADE, y)
        u = min(a, b)
        if k > 1e-6:
            h = max(k - abs(a - b), 0.0) / k
            u -= h * h * k / 4
        return max(u, z_i(y) - DROP - z)

    def march(self, S, d, tmax=0.30, step=0.002):
        assert self.f(S) < 0, f"spine point {tuple(round(c, 4) for c in S)} lies outside the shoe"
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
        raise RuntimeError(f"ray from {tuple(S)} along {tuple(d)} never left the shoe")


# =============================================================================== upper
def frame(T):
    T = T.normalized()
    return T, Vector((0.0, T.z, -T.y)).normalized(), Vector((1.0, 0.0, 0.0))


def resample_ring(S, Bk, Xs, hits):
    """COLS points spaced evenly by length on each half (outer 0..pi, inner pi..2pi), and their angles."""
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


def collar_h(phi):
    """The collar line by ring angle (0 back, pi front), and the tongue standing above it at the front."""
    dphi = (phi % math.tau) - math.pi
    return (COLLAR_BACK + (COLLAR_FRONT - COLLAR_BACK) * (1 - math.cos(phi)) / 2
            + TONGUE * math.exp(-abs(dphi / TONGUE_W) ** TONGUE_P))


def clip_upper(vs, fs, tags, snap=0.4 * MM):
    """Keep the shell above the cupsole line (z >= z_i(y)), cut exactly on it; tags follow their faces."""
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
    out, out_t = [], []
    for f, tg in zip(fs, tags):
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
            out_t.append(tg)
    used = sorted({i for f in out for i in f})
    remap = {old: new for new, old in enumerate(used)}
    return [vs[i] for i in used], [tuple(remap[i] for i in f) for f in out], out_t


def build_upper(solid):
    c = solid.c[SHAFT_Z.index(Z_ARC)]
    front = solid.march(Vector((c[0], c[1], Z_ARC)), Vector((0, 1, 0)))
    xs, ys = c[0], front.y - SPINE_FRONT_GAP
    rings = []
    down = Vector((0, 0, -1))
    n_sh = max(1, math.ceil((Z_SPINE_TOP - Z_ARC) / RING_STEP_SHAFT))
    for k in range(n_sh):
        rings.append(ring_at(solid, Vector((xs, ys, Z_SPINE_TOP - (Z_SPINE_TOP - Z_ARC) * k / n_sh)), down))
    # the foot line through the sections' mid-heights; an arc tangent to the spine and to it
    ya, yb = 0.03, 0.115
    za, zb = (z_i(ya) + ZT(ya)) / 2, (z_i(yb) + ZT(yb)) / 2
    k = (zb - za) / (yb - ya)
    z0 = za - k * ya
    A = Vector((xs, ys, Z_ARC))
    r = (A.z - z0 - k * A.y) / (math.sqrt(1 + k * k) + k)
    assert r > SPINE_FRONT_GAP * 1.5, f"ankle arc radius {r:.4f} too small: raise Z_ARC"
    cy, cz = A.y + r, A.z
    th_end = math.acos(-k / math.sqrt(1 + k * k))
    B_y = cy - r * math.cos(th_end)
    # Past Y_TC the foot rings run backwards from the arc's end to the toe: the Sock Hop heel at Z_ARC 0.170 had 5,080
    # self-crossings and a dotted line across the toe (footwear.md §3)
    assert B_y < Y_TC, (f"the ankle arc ends at y {B_y:.4f}, past Y_TC {Y_TC:.4f}, so the foot rings would run backwards: "
                        f"lower Z_ARC (now {Z_ARC})")
    n_arc = max(8, math.ceil((r + 0.10) * th_end / RING_STEP_ARC_OUT))
    for i in range(n_arc + 1):
        th = th_end * i / n_arc
        y = cy - r * math.cos(th)
        S = Vector((xs + (XC(y) - xs) * i / n_arc, y, cz - r * math.sin(th)))
        rings.append(ring_at(solid, S, Vector((0, math.sin(th), -math.cos(th)))))
    T_foot = Vector((0, 1, k)).normalized()
    foot_ring = lambda y: ring_at(solid, Vector((XC(y), y, z0 + k * y)), T_foot)
    # one foot ring crosses the vamp at the lacing's lower end, the rest evenly either side of it
    y_al = LACE_Y0 + LACE_RING_AHEAD
    for _ in range(6):
        y_al += LACE_Y0 + LACE_RING_AHEAD - foot_ring(y_al)["pts"][COLS // 2].y
    n1 = round((y_al - B_y) / RING_STEP_FOOT)
    if n1 >= 1 and Y_TC - y_al > RING_STEP_FOOT / 2:
        n2 = max(1, round((Y_TC - y_al) / RING_STEP_FOOT))
        ys_foot = ([B_y + (y_al - B_y) * i / n1 for i in range(1, n1 + 1)]
                   + [y_al + (Y_TC - y_al) * i / n2 for i in range(1, n2 + 1)])
    else:
        n_foot = max(2, round((Y_TC - B_y) / RING_STEP_FOOT))
        ys_foot = [B_y + (Y_TC - B_y) * i / n_foot for i in range(1, n_foot + 1)]
    for y in ys_foot:
        rings.append(foot_ring(y))
    # toe: ring planes fan forward about a lateral axis under the toe, until one lies wholly under the line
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

    # collar: rows from the top shaft ring to the collar line, a rolled padded top, a turned-in facing
    top = rings[0]
    top_pts, inner = [], []
    rims = [[] for _ in ROLL]
    mids = [[] for _ in range(N_COLLAR_MID)]
    up = Vector((0, 0, 1))
    for p, a in zip(top["pts"], top["angs"]):
        zc = collar_h(a)
        d = Vector((p.x - xs, p.y - ys, 0.0)).normalized()
        q = solid.march(Vector((xs, ys, zc)), d)
        top_pts.append(q)
        for m in range(N_COLLAR_MID):
            t = (m + 1) / (N_COLLAR_MID + 1)
            mids[m].append(solid.march(Vector((xs, ys, Z_SPINE_TOP + (zc - Z_SPINE_TOP) * t)), d))
        for m, (o, h) in enumerate(ROLL):
            rims[m].append(q + d * o + up * h)
        inner.append(solid.march(Vector((xs, ys, zc - COLLAR_FACING)), d) - d * COLLAR_T)

    rows = ([inner] + list(reversed(rims)) + [top_pts] + list(reversed(mids))
            + [rg["pts"] for rg in rings] + caps)
    n_head = 1 + len(ROLL) + 1 + N_COLLAR_MID
    vs = [v for row in rows for v in row] + [apex]
    fs, tags = [], []
    for a in range(len(rows) - 1):
        for j in range(COLS):
            j1 = (j + 1) % COLS
            fs.append((a * COLS + j, a * COLS + j1, (a + 1) * COLS + j1, (a + 1) * COLS + j))
            tags.append(REGIONS["collar"] if a < 1 + len(ROLL) else REGIONS["upper"])
    ap = len(vs) - 1
    base = (len(rows) - 1) * COLS
    for j in range(COLS):
        fs.append((base + j, base + (j + 1) % COLS, ap))
        tags.append(REGIONS["upper"])
    probe = fs[n_head * COLS + COLS // 4]
    cen = sum((vs[i] for i in probe), Vector()) / 4
    if ml.newell(vs, list(probe)).dot(Vector((cen.x - xs, cen.y - ys, 0))) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    vs, fs, tags = clip_upper(vs, fs, tags)
    info = dict(spine=(round(xs, 4), round(ys, 4)), arc_r=round(r, 4), arc_deg=round(math.degrees(th_end), 1),
                arc_rings=n_arc + 1, foot_rings=len(ys_foot), toe_rings=len(toe), rings=len(rows) + 1,
                arc_end_y=round(B_y, 4))
    return vs, fs, tags, rows, (xs, ys), info


# =============================================================================== overlay panels
def split_field(vs, fs, tags, gfun):
    """Cut the faces along gfun = 0. A crossing within 12% of an edge's end moves to that end (no slivers).
    Returns vertices, faces, tags and per face whether it lies inside (g <= 0)."""
    vs = [v.copy() for v in vs]
    g = [gfun(v) for v in vs]
    for f in fs:                                  # snap near-crossings onto the nearer vertex
        for a, b in zip(f, f[1:] + f[:1]):
            if g[a] * g[b] < 0:
                t = g[a] / (g[a] - g[b])
                if t < 0.12:
                    g[a] = 0.0
                elif t > 0.88:
                    g[b] = 0.0
    cut = {}

    def on_edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in cut:
            pa, pb, ga = vs[a], vs[b], g[a]
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if (gfun(pa.lerp(pb, mid)) > 0) == (ga > 0):
                    lo = mid
                else:
                    hi = mid
            cut[key] = len(vs)
            vs.append(pa.lerp(pb, (lo + hi) / 2))
            g.append(0.0)
        return cut[key]

    def split(f):
        pin, pout = [], []
        n = len(f)
        for k in range(n):
            a, b = f[k], f[(k + 1) % n]
            if g[a] <= 0:
                pin.append(a)
            if g[a] >= 0:
                pout.append(a)
            if g[a] * g[b] < 0:
                c = on_edge(a, b)
                pin.append(c)
                pout.append(c)
        return [(p, ins) for p, ins in ((pin, True), (pout, False)) if len(set(p)) >= 3]
    out_f, out_t, inside = [], [], []
    for f, tg in zip(fs, tags):
        gs = [g[i] for i in f]
        if all(x >= 0 for x in gs) or all(x <= 0 for x in gs):
            out_f.append(tuple(f))
            out_t.append(tg)
            inside.append(all(x <= 0 for x in gs) and any(x < 0 for x in gs))
            continue
        changes = sum(1 for k in range(len(f)) if gs[k] * gs[(k + 1) % len(f)] < 0
                      or (gs[k] == 0 and gs[k - 1] * gs[(k + 1) % len(f)] < 0))
        pieces = [f] if changes <= 2 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
        for piece in pieces:
            gp = [g[i] for i in piece]
            if all(x >= 0 for x in gp) or all(x <= 0 for x in gp):
                out_f.append(tuple(piece))
                out_t.append(tg)
                inside.append(all(x <= 0 for x in gp) and any(x < 0 for x in gp))
                continue
            for poly, ins in split(piece):
                out_f.append(tuple(poly))
                out_t.append(tg)
                inside.append(ins)
    return vs, out_f, out_t, inside


def raise_panel(vs, fs, tags, inside):
    """Offset the inside faces OVER_T along the vertex normals, with a wall of its own vertices (hard edges)
    along the panel's edge. Vertices on the open bottom edge stay on the cupsole line."""
    nrm = [Vector() for _ in vs]
    for f in fs:
        n = ml.newell(vs, f)
        for i in f:
            nrm[i] += n
    nrm = [n.normalized() for n in nrm]
    on_line = [abs(v.z - z_i(v.y)) < 1e-5 for v in vs]

    def lifted(i):
        p = vs[i] + nrm[i] * OVER_T
        if on_line[i] or p.z < z_i(p.y):          # a normal tilted down near the toe must not take it under
            p.z = z_i(p.y)
        return p
    in_v = {i for f, ins in zip(fs, inside) if ins for i in f}
    out_v = {i for f, ins in zip(fs, inside) if not ins for i in f}
    V = [v.copy() for v in vs]
    up = {}
    for i in in_v:
        if i in out_v:
            up[i] = len(V)
            V.append(lifted(i))
        else:
            V[i] = lifted(i)
            up[i] = i
    F, T = [], []
    for f, tg, ins in zip(fs, tags, inside):
        if ins:
            F.append(tuple(up[i] for i in f))
            T.append(REGIONS["overlay"])
        else:
            F.append(tuple(f))
            T.append(tg)
    edges = {}
    for fi, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append(fi)
    walls = 0
    for (a, b), fl in edges.items():
        if len(fl) != 2 or inside[fl[0]] == inside[fl[1]]:
            continue
        fo = fl[0] if not inside[fl[0]] else fl[1]
        base = len(V)
        V += [vs[a].copy(), vs[b].copy(), V[up[b]].copy(), V[up[a]].copy()]
        cen = sum((vs[i] for i in fs[fo]), Vector()) / len(fs[fo])
        F.append(ml.orient(V, (base, base + 1, base + 2, base + 3), cen - (vs[a] + vs[b]) / 2))
        T.append(REGIONS["step"])
        walls += 1
    return V, F, T, walls


def spline(pts, step):
    """A Catmull-Rom curve through 2D points, resampled about every `step`."""
    P = np.array(pts, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        n = max(1, int(round(np.linalg.norm(c - b) / step)))
        for k in range(n):
            u = k / n
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out + [P[-1]])


class Line2:
    """A drawn line in two coordinates; at(x, y) gives (signed distance, + on its left; length along it; inside its ends)."""

    def __init__(self, pts, step=1.5):
        self.P = spline(pts, step)
        self.d = self.P[1:] - self.P[:-1]
        self.l = np.linalg.norm(self.d, axis=1)
        self.cum = np.concatenate([[0], np.cumsum(self.l)])
        self.L = self.cum[-1]

    def at(self, x, y):
        w = np.array([x, y]) - self.P[:-1]
        u_raw = (w * self.d).sum(1) / self.l ** 2
        u = np.clip(u_raw, 0, 1)
        off = w - self.d * u[:, None]
        dd = (off ** 2).sum(1)
        k = int(dd.argmin())
        s = self.d[k, 0] * w[k, 1] - self.d[k, 1] * w[k, 0]
        inside = not ((k == 0 and u_raw[0] < 0) or (k == len(u) - 1 and u_raw[-1] > 1))
        return math.copysign(math.sqrt(dd[k]), s), self.cum[k] + u[k] * self.l[k], inside


def mesh_strip(cols, rows, height, lines, clear=1.6, step=2.4, col_gap=2.2):
    """Triangulate a closed strip (a sole's wall, unrolled) so that drawn lines are edges of the mesh and stay crisp, whatever
    the grid: a constrained Delaunay triangulation of the grid's points and the lines'. cols: the columns' places round the
    strip in mm (the last one is the first again); rows: how many; height: the strip's height in mm, for the triangulation
    only; lines: polylines [(u, w)], w in 0..height. Grid points nearer than `clear` to a line give way to it, and columns
    nearer than `col_gap` to the last one keep only their ends.
    Returns the points (u, w) and, where a point is a grid point on the strip's edge or its seam, its (column, row); and the
    triangles."""
    n, L = len(cols), cols[-1]
    ws = [height * k / (rows - 1) for k in range(rows)]
    segs, P, ref, E = [], [], [], []
    for ln in lines:
        pts = np.array(ln, float)
        cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        m = max(2, int(round(cum[-1] / step)))
        s = np.linspace(0, cum[-1], m + 1)
        q = np.stack([np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1])], 1)
        segs.append(q)
    A = np.concatenate([q[:-1] for q in segs]) if segs else np.zeros((0, 2))
    D = np.concatenate([q[1:] - q[:-1] for q in segs]) if segs else np.zeros((0, 2))
    DD = np.maximum((D ** 2).sum(1), 1e-12)

    def near(x, y):
        if not len(A):
            return 1e9
        w = np.array([x, y]) - A
        k = np.clip((w * D).sum(1) / DD, 0, 1)
        return math.sqrt((((w - D * k[:, None]) ** 2).sum(1)).min())
    idx, last = {}, -1e9
    for j, u in enumerate(cols):
        full = u - last >= col_gap
        if full:
            last = u
        for k, w in enumerate(ws):
            edge = k in (0, rows - 1) or j in (0, n - 1)
            if edge or (full and near(u, w) > clear):
                idx[(j, k)] = len(P)
                P.append((u, w))
                ref.append((j % (n - 1), k) if edge else None)
    for k in (0, rows - 1):
        E += [(idx[(j, k)], idx[(j + 1, k)]) for j in range(n - 1)]
    for j in (0, n - 1):
        E += [(idx[(j, k)], idx[(j, k + 1)]) for k in range(rows - 1)]
    for q in segs:
        base = len(P)
        for u, w in q:
            P.append((float(u), float(w)))
            ref.append(None)
        E += [(base + k, base + k + 1) for k in range(len(q) - 1)]
    vo, _, fo, ov, _, _ = geometry.delaunay_2d_cdt([Vector(x) for x in P], E, [], 0, 1e-4, True)
    r_o = [next((ref[i_] for i_ in o if ref[i_] is not None), None) for o in ov]
    return [(v.x, v.y) for v in vo], r_o, [tuple(f) for f in fo]


def surface_normal(solid, p, e=0.0015):
    """The outward normal of the solid's field at p."""
    g = Vector([solid.f(p + Vector([e if k == c else 0.0 for k in range(3)])) - solid.f(p - Vector([e if k == c else 0.0 for k in range(3)]))
                for c in range(3)])
    return g.normalized()


class Chart:
    """Places on the upper as (l, c) in metres: l along the top centre line from the toe's sole line, c the girth from
    that line (+ on the body's outer side). Built on the full rings, before anything is clipped."""

    def __init__(self, rows):
        R = rows[1 + len(ROLL) + N_COLLAR_MID:]
        self.rows, h = R, COLS // 2
        cen = [r[h] for r in R]
        ln = [0.0]
        for p, q in zip(reversed(cen[1:]), reversed(cen[:-1])):
            ln.append(ln[-1] + (p - q).length)
        ln.reverse()
        k = max(i for i, p in enumerate(cen) if p.z > z_i(p.y))
        ga, gb = cen[k].z - z_i(cen[k].y), cen[k + 1].z - z_i(cen[k + 1].y)
        l0 = ln[k] + (ln[k + 1] - ln[k]) * ga / (ga - gb)
        self.l = [x - l0 for x in ln]
        self.c = []
        outer = 1 if R[len(R) // 2][h - 8].x > cen[len(R) // 2].x else -1          # columns under h lie on this side
        for r in R:
            c = [0.0] * (COLS + 1)
            for j in range(h + 1, COLS + 1):
                c[j] = c[j - 1] - outer * (r[j % COLS] - r[j - 1]).length
            for j in range(h - 1, -1, -1):
                c[j] = c[j + 1] + outer * (r[j] - r[j + 1]).length
            self.c.append(c)
        V, F, uv = [], [], []
        for i, r in enumerate(R):
            for j in range(COLS + 1):
                V.append(r[j % COLS])
                uv.append(Vector((self.l[i], self.c[i][j], 0.0)))
        for i in range(len(R) - 1):
            for j in range(COLS):
                a, b = i * (COLS + 1) + j, (i + 1) * (COLS + 1) + j
                F += [(a, a + 1, b + 1), (a, b + 1, b)]
        self.V, self.F, self.uv = V, F, uv
        self.tree = BVHTree.FromPolygons(V, F, all_triangles=True)

    def at(self, p):
        q, _, f, _ = self.tree.find_nearest(p)
        a, b, c = self.F[f]
        w = geometry.barycentric_transform(q, self.V[a], self.V[b], self.V[c], self.uv[a], self.uv[b], self.uv[c])
        return w.x, w.y

    def point(self, l, c):
        i = next((k for k in range(len(self.l) - 1) if self.l[k] >= l >= self.l[k + 1]), None)
        assert i is not None, f"l {l} is off the upper"
        w = (self.l[i] - l) / max(self.l[i] - self.l[i + 1], 1e-9)
        out = []
        for k in (i, i + 1):
            cs, r = self.c[k], self.rows[k]
            xs = cs if cs[-1] > cs[0] else cs[::-1]
            pts = [r[j % COLS] for j in range(COLS + 1)]
            pts = pts if cs[-1] > cs[0] else pts[::-1]
            j = max(0, min(COLS - 1, int(np.searchsorted(xs, c, side="right")) - 1))
            out.append(pts[j].lerp(pts[j + 1], (c - xs[j]) / max(xs[j + 1] - xs[j], 1e-9)))
        return out[0].lerp(out[1], w)


def sd_polygon(u, v, poly):
    """Signed distance to a closed polygon, negative inside."""
    d, s, n = 1e9, 1.0, len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ex, ey, wx, wy = x1 - x0, y1 - y0, u - x0, v - y0
        k = max(0.0, min(1.0, (wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-18)))
        d = min(d, (wx - ex * k) ** 2 + (wy - ey * k) ** 2)
        if (y0 > v) != (y1 > v) and u < x0 + (x1 - x0) * (v - y0) / (y1 - y0):
            s = -s
    return s * math.sqrt(d)


def rounded(poly, passes=3):
    """A closed polygon with its corners cut (Chaikin). For densely keyed outlines: each pass cuts a quarter of every
    edge off its corners, so on a coarse polygon (a pocket's five corners) it eats whole centimetres; use filleted."""
    for _ in range(passes):
        out = []
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        poly = out
    return poly


def filleted(poly, r, steps=4):
    """A closed polygon with each corner rounded to radius r (the polygon's units), its outline otherwise kept: the
    arc meets both edges, and the radius shrinks where an edge is too short to hold it (half of each edge at most).
    A float r rounds every corner; a list gives one radius per corner."""
    n, out = len(poly), []
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    for i in range(n):
        (px, py), (ax, ay), (bx, by) = poly[i], poly[i - 1], poly[(i + 1) % n]
        la, lb = math.hypot(ax - px, ay - py), math.hypot(bx - px, by - py)
        ux, uy, vx, vy = (ax - px) / la, (ay - py) / la, (bx - px) / lb, (by - py) / lb
        half = math.acos(max(-1.0, min(1.0, ux * vx + uy * vy))) / 2
        if rs[i] <= 0 or half > math.radians(89.5):
            out.append((px, py))
            continue
        t = min(rs[i] / math.tan(half), la / 2, lb / 2)
        rr = t * math.tan(half)
        bxs, bys = ux + vx, uy + vy
        bl = math.hypot(bxs, bys)
        cx, cy = px + bxs / bl * rr / math.sin(half), py + bys / bl * rr / math.sin(half)
        a0 = math.atan2(py + uy * t - cy, px + ux * t - cx)
        a1 = math.atan2(py + vy * t - cy, px + vx * t - cx)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(cx + rr * math.cos(a0 + da * k / steps), cy + rr * math.sin(a0 + da * k / steps)) for k in range(steps + 1)]
    return out


def pull_to_line(vs, fs, g, normal, locked, near=0.2):
    """Move the vertices close to g = 0 (within `near` of an edge's length) onto it along the surface, so the cut that
    follows has neither slivers nor a jagged line. Vertices in `locked` (on earlier lines) stay; the moved ones join."""
    gv = [g(v) for v in vs]
    todo = set()
    for f in fs:
        for a, b in zip(f, f[1:] + f[:1]):
            if gv[a] * gv[b] < 0:
                k = gv[a] / (gv[a] - gv[b])
                i = a if k < near else b if k > 1 - near else None
                if i is not None and i not in locked:
                    todo.add(i)
    e = 0.2 * MM
    for i in todo:
        n = normal(vs[i])
        u = n.orthogonal().normalized()
        w = n.cross(u)
        p = vs[i].copy()
        for _ in range(3):
            g0 = g(p)
            gu, gw = (g(p + u * e) - g0) / e, (g(p + w * e) - g0) / e
            m = gu * gu + gw * gw
            if m < 1e-3:
                break
            p -= (u * gu + w * gw) * (g0 / m)
        if (p - vs[i]).length < 2.5 * MM and abs(g(p)) < 0.05 * MM:
            if abs(vs[i].z - z_i(vs[i].y)) < 1e-5:                 # on the sole line: stay on it
                p.z = z_i(p.y)
            vs[i] = p
            locked.add(i)


def terrace(vs, fs, tags, fields, normal, base_tag, step_tag, bevel=0.9 * MM, drop=0.35 * MM):
    """Raise several panels off the upper at their own heights. fields: [(tag, height, g)], the first one wins where they
    overlap; g is negative inside, in metres. Each panel's edge is cut exactly, with a strip `bevel` wide that falls by
    `drop` to the edge, and a wall down to what lies beside it; the wall shares its upper vertices with the strip, so the
    edge shades round. base_tag(face centre) names the rest. Vertices on the sole line stay on it.
    Returns V, F, T, the face's height, and {(vertex, height): new vertex}."""
    vs, locked = [v.copy() for v in vs], set()
    for _, _, g in fields:
        for off in (0.0, bevel):
            pull_to_line(vs, fs, lambda p: g(p) + off, normal, locked)
            k = len(vs)
            vs, fs, tags, _ = split_field(vs, fs, tags, lambda p: g(p) + off)
            locked |= set(range(k, len(vs)))
    n = len(fs)
    H, T = [], []
    for f in fs:
        c = sum((vs[i] for i in f), Vector()) / len(f)
        r = next(((tg, h) for tg, h, g in fields if g(c) < 0), None)
        T.append(r[0] if r else base_tag(c))
        H.append(r[1] if r else 0.0)
    touch = {}
    for fi, f in enumerate(fs):
        for i in f:
            touch.setdefault(i, set()).add((H[fi]))
    nrm = {}
    V, at = [], {}

    def vert(i, h):
        key = (i, h)
        if key not in at:
            p = vs[i]
            if h > 0:
                lower = min(touch[i]) < h
                if i not in nrm:
                    nrm[i] = normal(p)
                q = p + nrm[i] * (h - (min(drop, h * 0.4) if lower else 0.0))
                if abs(p.z - z_i(p.y)) < 1e-5 or q.z < z_i(q.y):
                    q.z = z_i(q.y)
                p = q
            at[key] = len(V)
            V.append(p.copy())
        return at[key]
    F = [tuple(vert(i, H[fi]) for i in f) for fi, f in enumerate(fs)]
    edges = {}
    for fi, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append((fi, a, b))
    foot = {}
    for fl in edges.values():
        if len(fl) != 2 or H[fl[0][0]] == H[fl[1][0]]:
            continue
        hi, lo = (fl[0], fl[1]) if H[fl[0][0]] > H[fl[1][0]] else (fl[1], fl[0])
        fi, a, b = hi
        h1, h0 = H[fi], H[lo[0]]
        for i in (a, b):
            if (i, h0) not in foot:                              # the wall's foot has its own vertices: a crisp line there
                foot[(i, h0)] = len(V)
                V.append(V[at[(i, h0)]].copy())
        # the panel's face runs a -> b, so its neighbour, the wall, runs b -> a along that edge
        F.append((at[(b, h1)], at[(a, h1)], foot[(a, h0)], foot[(b, h0)]))
        T.append(step_tag)
        H.append(h1)
    return V, F, T, H, at


# =============================================================================== sole
def footprint(solid, grow, n=360):
    """The upper's outline just above the cupsole line, counter-clockwise in plan, grown by `grow` (the panel
    raised on it)."""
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
        pts.append((cx + dx * (t + grow), cy + dy * (t + grow)))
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


def edge_sag(V, F):
    """How far the upper's open bottom edge, as meshed, dips under the cupsole line between its vertices."""
    count = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            count[k] = count.get(k, 0) + 1
    on = lambda p: abs(p.z - z_i(p.y)) < 1e-5
    sag = 0.0
    for (a, b), n in count.items():
        p, q = V[a], V[b]
        if n == 1 and on(p) and on(q):
            for t in (0.25, 0.5, 0.75):
                r = p.lerp(q, t)
                sag = max(sag, z_i(r.y) - r.z)
    return sag


def lug_pattern(pitch, land, wall):
    """Stations for a lugged sole (build_sole's `lugs`): from u0 to u1, both on a land, whole lug pitches, each a land
    (three samples), a wall, a groove floor (two samples, flag 1) and a wall; a pitch is stretched to fit. Dorothy's
    combat boots (21 mm pitch, 16 land, 1.5 wall; tools/create_dorothy_boots.py, which keeps its own copy)."""
    def pattern(u0, u1):
        n = max(1, round((u1 - u0) / pitch))
        p = (u1 - u0) / n
        k = p / pitch
        ld, wl = land * k, wall * k
        out = []
        for i in range(n):
            b = u0 + p * i
            out += [(b, 0), (b + ld / 2, 0), (b + ld, 0), (b + ld + wl, 1), (b + p - wl, 1)]
        out.append((u1, 0))
        return out
    return pattern


def build_sole(solid, upper_v, upper_f, sole_profile, bands, EDGE_OUT, extra_y=(), ref_span=4, lugs=None):
    """Sweep sole_profile(px, py, nx, ny, top, s, L) -> points, round the upper's footprint; `bands` names the region of
    each span, EDGE_OUT is the index of the profile's outermost point. extra_y adds stations along the straight sides (for
    notches), ref_span is a span of the sidewall, whose outward side sets the winding.

    lugs=(pattern, flat, depth) makes a lugged sole, as Dorothy's boots: pattern(u0, u1) -> [(u, flag)] (lug_pattern)
    places the stations along the sides (u = y) and round the toe and heel (u = arc length), flag 1 on a groove's floor;
    no lugs between flat=(y0, y1) (an arch notch; a station every mm); the underside's grooves are `depth` deep, so lug
    bars run straight across it. The profile is then called with g=flag, and extra_y is not used."""
    ol = Outline(smooth_closed(footprint(solid, OVER_T), 2))
    sag = edge_sag(upper_v, upper_f)
    top = lambda y: z_i(y) - SOLE_GAP - sag
    ys = [p[1] for p in ol.p]
    y_h, y_t = min(ys) + HEEL_ARC, max(ys) - TOE_ARC
    if lugs:
        pattern, flat, depth = lugs
        stg = (pattern(y_h, flat[0])[:-1] + [(float(y), 0) for y in np.arange(flat[0], flat[1] - 1e-9, 0.001)]
               + pattern(flat[1], y_t))
        st, gs = [y for y, _ in stg], [g for _, g in stg]
        n = len(st)
    else:
        depth = 0.0
        n = max(2, round((y_t - y_h) / SOLE_STEP)) + 1
        st = [y_h + (y_t - y_h) * i / (n - 1) for i in range(n)]
        if extra_y:
            ex = sorted(y for y in extra_y if y_h < y < y_t)
            st = sorted([y for i, y in enumerate(st) if i in (0, n - 1) or min(abs(y - e) for e in ex) > 0.35 * (st[1] - st[0])] + ex)
            n = len(st)
        gs = [0] * n
    sA = [ol.cross(y, 1) for y in st]
    sB = [ol.cross(y, -1) for y in st]

    def arc(s0, s1):
        D = (s1 - s0) % ol.L
        if lugs:
            return [((s0 + u) % ol.L, g) for u, g in pattern(0.0, D)[1:-1]]
        m = max(2, round(D / ARC_STEP))
        return [((s0 + D * i / m) % ol.L, 0) for i in range(1, m)]
    toe, heel = arc(sA[-1], sB[-1]), arc(sB[0], sA[0])
    ring = ([(s, g) for s, g in zip(sA, gs)] + toe + [(s, g) for s, g in zip(reversed(sB), reversed(gs))] + heel)
    iA = list(range(n))
    iB = [n + len(toe) + (n - 1 - i) for i in range(n)]
    i_toe = list(range(n, n + len(toe)))
    i_heel = list(range(2 * n + len(toe), len(ring)))
    V = []
    for s, g in ring:
        (px, py), (nx, ny) = ol.at(s)
        V += sole_profile(px, py, nx, ny, top, s, ol.L, g=g) if lugs else sole_profile(px, py, nx, ny, top, s, ol.L)
    ring = [s for s, _ in ring]
    K = len(V) // len(ring)
    R = len(ring)
    assert K - 1 == len(bands), "bands does not match sole_profile"
    side = [(j * K + k, j * K + k + 1, ((j + 1) % R) * K + k + 1, ((j + 1) % R) * K + k)
            for j in range(R) for k in range(K - 1)]
    j_ref = iA[n // 2]
    f_ref = side[j_ref * (K - 1) + ref_span]                 # the sidewall on the outer side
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
                if down and gs[i]:                       # a lug groove's floor runs across the underside
                    p.z += depth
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
        faces = quads + tris
        ref = Vector((0, 0, -1 if down else 1))
        return [ml.orient(V, f, ref) for f in faces]
    tags = [REGIONS[bands[k]] for j in range(R) for k in range(K - 1)]
    footbed = cap(0, top, False)
    under = cap(K - 1, z_b, True)
    F = side + footbed + under
    tags += [REGIONS["footbed"]] * len(footbed) + [REGIONS["outsole"]] * len(under)
    sole = ml.Part()
    sole.add(V, F, tags)
    ys_v = [v.y for v in V]
    ball = 0.0
    for y in np.arange(0.045, 0.106, 0.005):
        xs_b = [v.x for v in V if abs(v.y - y) < 0.004]
        if xs_b:
            ball = max(ball, max(xs_b) - min(xs_b))
    outline = [(V[j * K + EDGE_OUT].x, V[j * K + EDGE_OUT].y) for j in range(R)]
    info = dict(edge_sag_mm=round(sag / MM, 2), stations=n, ring=R,
                toe_past_cm=round((max(ys_v) - FOOT_TOE_Y) * 100, 2),
                heel_past_cm=round((FOOT_HEEL_Y - min(ys_v)) * 100, 2), length_cm=round((max(ys_v) - min(ys_v)) * 100, 2),
                ball_cm=round(ball * 100, 2),
                height_mm={f"y {y:+.2f}": round((z_i(y) - z_b(y)) / MM, 1) for y in (-0.08, 0.0, 0.08, 0.14)})
    lip = [V[j * K + EDGE_OUT] for j in range(R)]
    lm = {"toe lip": max(lip, key=lambda v: v.y), "heel lip": min(lip, key=lambda v: v.y)}
    return sole, outline, info, lm


# =============================================================================== heels
def tilt(vs, ang, about):
    """The points (Vectors) turned by `ang` radians about the x axis through `about` = (y, z); +ang lifts the toe.
    Build a heel in the frame its profile was drawn in: turn the leg piece by -ang, build every part against it, and turn
    the parts back by +ang at the end. The Sock Hop shoe is drawn with the foot 3 degrees toe-up from the rest pose,
    about the ankle joint (-0.056, 0.073) (footwear.md §2)."""
    c, s = math.cos(ang), math.sin(ang)
    out = []
    for v in vs:
        y, z = v.y - about[0], v.z - about[1]
        out.append(Vector((v.x, about[0] + y * c - z * s, about[1] + y * s + z * c)))
    return out


def clip_field(vs, fs, tags, g_of, snap=0.5 * MM):
    """Keep the shell where g_of >= 0, cut exactly on g_of = 0 (vertices within `snap` move onto it along z, by a Newton
    step on a numeric z-derivative, so any field will do); tags follow their faces. Returns vertices, faces, tags and the
    set of vertices on the cut. The Sock Hop Mary Jane's opening (z over its top line) and its sock's hidden edge (12 mm
    under the shoe's)."""
    vs = [v.copy() for v in vs]
    g = [g_of(v) for v in vs]
    for i, v in enumerate(vs):
        if abs(g[i]) < snap:
            for _ in range(3):
                dg = (g_of(v + Vector((0.0, 0.0, 1e-5))) - g_of(v)) / 1e-5
                v.z -= g_of(v) / dg
            g[i] = 0.0
    cut = {}

    def on_edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in cut:
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if (g_of(vs[a].lerp(vs[b], mid)) > 0) == (g[a] > 0):
                    lo = mid
                else:
                    hi = mid
            cut[key] = len(vs)
            vs.append(vs[a].lerp(vs[b], (lo + hi) / 2))
            g.append(0.0)
        return cut[key]
    out, out_t = [], []
    for f, tg in zip(fs, tags):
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
            out_t.append(tg)
    used = sorted({i for f in out for i in f})
    remap = {o: n for n, o in enumerate(used)}
    return ([vs[i] for i in used], [tuple(remap[i] for i in f) for f in out], out_t,
            {remap[i] for i in used if g[i] == 0.0})


def rim_loop(V, F, on_rim):
    """The boundary loop through the vertices on clip_field's cut, in the order the shell's faces run along it."""
    edge = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            edge[(a, b)] = True
    nxt = {b: a for (a, b) in edge if (b, a) not in edge and a in on_rim and b in on_rim}
    start = next(iter(nxt))
    loop = [start]
    while nxt[loop[-1]] != start:
        loop.append(nxt[loop[-1]])
    assert len(loop) > 24 and len(loop) == len(nxt), f"rim loop of {len(loop)} of {len(nxt)} vertices"
    loop.reverse()
    return loop


def rolled_edge(V, F, T, loop, g_of, profile, tags, short_of, at_least):
    """A bound edge over a cut: rows along the rim loop at `profile` [(off along the outward normal, off away from the
    shell along the surface)], each joined to the last, the frames smoothed along the loop; `tags` per row. The last row
    (a facing's lower edge, turned in under the surface) runs straight down; where the shell turns in under it (a Mary
    Jane's waist, near the sole) it came out through the shell (19 crossings), so a ray along its line stops it
    `short_of` the shell, never under `at_least` long, the lengths smoothed along the loop without growing (the Sock
    Hop shoes: 1.5 and 2.0 mm). Returns the part's vertices, faces, tags, and info: how many points were shortened, of
    how many, and the shortest (mm)."""
    nrm = [Vector() for _ in V]
    for f in F:
        n = ml.newell(V, f)
        for i in f:
            nrm[i] += n
    pts = [V[i] for i in loop]
    n_l = len(pts)
    ns, bs = [], []
    for k, i in enumerate(loop):
        t = (pts[(k + 1) % n_l] - pts[k - 1]).normalized()
        n = nrm[i].normalized()
        n = (n - t * n.dot(t)).normalized()
        b = n.cross(t).normalized()
        if g_of(pts[k] + b * 0.5 * MM) > g_of(pts[k]):
            b = -b
        ns.append(n)
        bs.append(b)
    for _ in range(4):
        ns = [(ns[k - 1] + ns[k] * 2 + ns[(k + 1) % n_l]).normalized() for k in range(n_l)]
        bs = [(bs[k - 1] + bs[k] * 2 + bs[(k + 1) % n_l]).normalized() for k in range(n_l)]
    shell, _ = ml.tree_any(V, F)
    o_l, h_l = profile[-1]
    lim = []
    for k in range(n_l):
        start = pts[k] + ns[k] * o_l
        d = (bs[k] if h_l > 0 else -bs[k])
        hit = shell.ray_cast(start + d * 0.2 * MM, d, abs(h_l))
        lim.append(abs(h_l) if hit[0] is None else max(at_least, (hit[0] - start).length - short_of))
    for _ in range(6):
        lim = [min(lim[k], (lim[k - 1] + lim[k] + lim[(k + 1) % n_l]) / 3) for k in range(n_l)]
    short = sum(1 for v in lim if v < abs(h_l) - 1e-6)
    info = dict(shortened=short, points=n_l, least_mm=min(lim) / MM)
    V, F, T = list(V), list(F), list(T)
    prev = list(loop)
    first = len(F)
    for r, ((o, h), tg) in enumerate(zip(profile, tags)):
        cur = []
        for k in range(n_l):
            cur.append(len(V))
            hh = math.copysign(lim[k], h) if r == len(profile) - 1 else h
            V.append(pts[k] + ns[k] * o + bs[k] * hh)
        for k in range(n_l):
            k1 = (k + 1) % n_l
            F.append((prev[k], prev[k1], cur[k1], cur[k]))
            T.append(tg)
        prev = cur
    probe = F[first]                                  # the first row continues the shell outward
    if ml.newell(V, list(probe)).dot(ns[0]) < 0:
        F[first:] = [tuple(reversed(f)) for f in F[first:]]
    return V, F, T, info


def platform_profile(out, inner):
    """A platform sole's profile for build_sole: 10 points, so 9 bands (Sock Hop: 3 welt, 6 sidewall), point 4 the
    outermost. From the footbed's edge `inner` under the upper out over a ledge `out` past it, a rounded top edge, down a
    wall that bulges a little, a groove at 38% of the height and a rounded bottom edge. Radii (1.5 and 3 mm), groove
    (1.2 mm) and bulge (0.6 mm) shrink with the height, so the same profile runs round a 6 mm sole under a heel seat. The
    ledge's inner point takes the top line's height at its own y, not its station's (the arch's line falls 0.8 per unit).
    Change the profile's points by index, not by a test of side: a rule meant for the ledge's inner point also caught
    the last point of the wider bottom round and lifted the underside's edge to the top (1,600-1,900 crossings). The
    Sock Hop shoes' (out 2.5 mm, inner 2.0 mm; the groove is shoe8.png's line round the platform)."""
    c45 = math.cos(math.radians(45))

    def profile(px, py, nx, ny, top, s, L):
        zt, zb = top(py), z_b(py)
        h = zt - zb
        r1, r2 = min(1.5 * MM, 0.25 * h), min(3.0 * MM, 0.2 * h)
        zg, g = zb + 0.38 * h, min(1.2 * MM, 0.15 * h)
        bul = 0.6 * MM * min(1.0, h / 0.02)
        prof = ((-inner, zt), (out - r1, zt), (out - r1 * (1 - c45), zt - r1 * (1 - c45)), (out, zt - r1),
                (out + bul, zg + g), (out - 0.5 * MM, zg), (out + 0.8 * bul, zg - g),
                (out, zb + r2), (out - r2 * (1 - c45), zb + r2 * (1 - c45)), (out - r2, zb))
        pts = []
        for i, (d, z) in enumerate(prof):
            y = py + ny * d
            pts.append(Vector((px + nx * d, y, top(y) if i == 0 else z)))
        return pts
    return profile


def clip_half(poly, y_max):
    """The part of a closed 2D polygon with y <= y_max (Sutherland-Hodgman)."""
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
    """count points at equal arc length round a closed 2D polygon, from the point nearest `start`."""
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


def build_heel(solid, sole, breast, grow, taper_x, gap, toplift_h, bevel, sides, levels, cap, centre_drop):
    """A block heel under a built sole (the Part build_sole returned), tagged REGIONS["heel"] and ["toplift"].

    Its top is the sole's outline behind `breast` (a y): the upper's footprint, as build_sole takes it, grown by `grow`,
    corners rounded, `sides` points round. Each point's top is `gap` under the sole's underside, found by a ray to the
    sole's mesh straight above it, not from z_b: the sole's bottom edge rounds up, and over a sloping seat a point off the
    outline's normal is lower than its station's z_b (keyed on the curve, the heel crossed the sole 158 times at its back
    corners). Keep its edge inside the sole's bottom round by more than a chord between two of its points sags (Sock Hop:
    0.3 mm in from a 3 mm round still crossed 68 times, 1.5 mm in 20). Breast and back plumb, the width tapered by
    `taper_x` to the ground; rings at `levels` (fractions of the height over the top-lift), a top-lift `toplift_h` high
    with a `bevel` round its foot. The hidden top is capped by rings `cap` [(fraction of the way in, drop)] and a centre
    `centre_drop` down, close enough to follow a curved seat (0 crossings left). Returns the heel Part and info (length,
    widths and the back's and breast's heights in cm). The Sock Hop shoes' block heel (10 cm at the back)."""
    assert "heel" in REGIONS and "toplift" in REGIONS, "REGIONS needs 'heel' and 'toplift'"
    ol = Outline(smooth_closed(footprint(solid, OVER_T), 2))
    poly = clip_half([(p[0] + n[0] * grow, p[1] + n[1] * grow) for p, n in zip(ol.p, ol.nrm)], breast)
    fine = smooth_closed(resample_closed(poly, 400, (XC(-0.2), -1.0)), 6)
    top = resample_closed(fine, sides, (XC(-0.2), -1.0))
    cx = sum(p[0] for p in top) / len(top)
    cy = sum(p[1] for p in top) / len(top)
    bottom = [(cx + (x - cx) * taper_x, y) for x, y in top]
    sole_tree, _ = ml.tree_any(sole.verts, sole.faces)

    def under_sole(x, y):
        """The sole's underside over (x, y), from below."""
        hit = sole_tree.ray_cast(Vector((x, y, z_b(y) - 0.02)), Vector((0, 0, 1)), 0.04)
        return min(hit[0].z, z_b(y)) if hit[0] is not None else z_b(y)
    ztop = [under_sole(x, y) - gap for x, y in top]
    z_mid = min(ztop) / 2                                 # between the ground and the top: which caps face up

    def ring(z_of, shrink=0.0):
        pts = []
        for (x0, y0), (x1, y1), zt in zip(top, bottom, ztop):
            z = z_of(zt)
            t = (zt - z) / zt
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if shrink:
                d = math.hypot(x - cx, y - cy)
                x, y = x - (x - cx) / d * shrink, y - (y - cy) / d * shrink
            pts.append(Vector((x, y, z)))
        return pts
    rows = [ring(lambda zt, f=f: toplift_h + f * (zt - toplift_h)) for f in levels]
    row_tags = [REGIONS["heel"]] * len(levels) + [REGIONS["toplift"]] * 2
    rows += [ring(lambda zt: toplift_h), ring(lambda zt: bevel), ring(lambda zt: 0.0, shrink=bevel)]
    V = [v for row in rows for v in row]
    F, T = [], []
    m = sides
    for a in range(len(rows) - 1):
        for j in range(m):
            j1 = (j + 1) % m
            F.append((a * m + j, (a + 1) * m + j, (a + 1) * m + j1, a * m + j1))
            T.append(row_tags[a])
    rings = [list(range(m))]
    for f, drop in cap:
        base = len(V)
        for j in range(m):
            x, y = cx + (V[j].x - cx) * f, cy + (V[j].y - cy) * f
            V.append(Vector((x, y, under_sole(x, y) - gap - drop)))
        rings.append(list(range(base, base + m)))
    for a, b in zip(rings, rings[1:]):
        for j in range(m):
            F.append((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
            T.append(REGIONS["heel"])
    c = len(V)
    V.append(Vector((cx, cy, under_sole(cx, cy) - gap - centre_drop)))
    for j in range(m):
        F.append((c, rings[-1][j], rings[-1][(j + 1) % m]))
        T.append(REGIONS["heel"])
    row_i = len(rows) - 1
    c = len(V)
    V.append(sum((V[row_i * m + j] for j in range(m)), Vector()) / m)
    for j in range(m):
        F.append((c, row_i * m + j, row_i * m + (j + 1) % m))
        T.append(REGIONS["toplift"])
    out = []
    for f in F:
        cen = sum((V[i] for i in f), Vector()) / len(f)
        top_cap = T[len(out)] == REGIONS["heel"] and all(i >= len(rows) * m or i < m for i in f) and cen.z > z_mid
        ref = Vector((0, 0, 1 if cen.z > z_mid else -1)) if len(f) == 3 or top_cap else Vector((cen.x - cx, cen.y - cy, 0))
        out.append(ml.orient(V, f, ref))
    heel = ml.Part()
    heel.add(V, out, T)
    ys_t, xs_t, xs_b = [p[1] for p in top], [p[0] for p in top], [p[0] for p in bottom]
    return heel, dict(len_cm=round((max(ys_t) - min(ys_t)) * 100, 2), top_w_cm=round((max(xs_t) - min(xs_t)) * 100, 2),
                      bottom_w_cm=round((max(xs_b) - min(xs_b)) * 100, 2), back_h_cm=round(max(ztop) * 100, 2),
                      breast_h_cm=round(min(ztop) * 100, 2))


# =============================================================================== laces
def lace_path(trees, up_tree, pts, w, n_dense=24):
    """A dense path along the polyline pts: per sample the surface point and normal under it, the direction,
    the side, and the highest surface across the lace's width (5 samples)."""
    dense = []
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + (b - a).length)
    for i in range(n_dense + 1):
        s = total * i / n_dense
        k = max(0, min(len(pts) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
        f = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
        dense.append(pts[k].lerp(pts[k + 1], f))
    out = []
    for i, p in enumerate(dense):
        q, n, _, _ = up_tree.find_nearest(p)
        a = dense[min(i + 1, n_dense)] - dense[max(i - 1, 0)]
        side = a.cross(n).normalized()
        h = max(ml.top_of(trees, q + side * s, n) for s in (-w, -w / 2, 0.0, w / 2, w))
        out.append((q, n, a.normalized(), side, h, total * i / n_dense))
    return out, total


def lace_stations(path, total, idx, extra, taper):
    sts = []
    for j, i in enumerate(idx):
        lo = idx[j - 1] if j > 0 else i
        hi = idx[j + 1] if j + 1 < len(idx) else i
        h = max(p[4] for p in path[lo:hi + 1]) + extra[j]
        q, n, along, side, _, s = path[i]
        end = min(s, total - s)
        w = LACE_W * (LACE_END_W + (1 - LACE_END_W) * ml.smoothstep(0.0, 0.006, end)) if taper else LACE_W
        sts.append(dict(c=q + n * (h + LACE_CLEAR + LACE_T), out=n, side=side, along=along, w=w))
    return sts


def flat_tube(sts):
    """A flat lace along stations: SECTION scaled by LACE_T (out) and the station's half-width (side), ends
    capped. Faces: (len - 1) * LACE_SIDES quads, then 2 * LACE_SIDES cap triangles."""
    V, F = [], []
    n = len(sts)
    for st in sts:
        V += [st["c"] + st["out"] * (o * LACE_T) + st["side"] * (s * st["w"]) for o, s in SECTION]
    for s in range(n - 1):
        mid = (sts[s]["c"] + sts[s + 1]["c"]) / 2
        for k in range(LACE_SIDES):
            k1 = (k + 1) % LACE_SIDES
            q = [s * LACE_SIDES + k, s * LACE_SIDES + k1, (s + 1) * LACE_SIDES + k1, (s + 1) * LACE_SIDES + k]
            cen = sum((V[i] for i in q), Vector()) / 4
            F.append(ml.orient(V, q, cen - mid))
    for s, sign in ((0, -1), (n - 1, 1)):
        apex = len(V)
        V.append(sts[s]["c"] + sts[s]["along"] * (sign * LACE_T * 0.8))
        for k in range(LACE_SIDES):
            F.append(ml.orient(V, (s * LACE_SIDES + k, s * LACE_SIDES + (k + 1) % LACE_SIDES, apex),
                               sts[s]["along"] * sign))
    return V, F


# ------------------------------------------------------------------------------------- panels laid on a garment shell
# Moved from tools/create_y2k_trims.py (2026-11-27), where they made the Y2K jeans' fly and patch pockets, for the Mosh
# Pit cutoffs' pocket edges, fly, yoke and patch pockets (references/modelling.md, "Panels cut from the shell").

def dist_polyline(u, v, pts):
    """Distance from (u, v) to an open polyline [(u, v), ...]."""
    d = 1e18
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        ex, ey, wx, wy = x1 - x0, y1 - y0, u - x0, v - y0
        k = max(0.0, min(1.0, (wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-18)))
        d = min(d, (wx - ex * k) ** 2 + (wy - ey * k) ** 2)
    return math.sqrt(d)


def subdivide_faces(vs, fs):
    """Every face split into quads round its centre and its edges' midpoints (positions linear)."""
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


def ngon_quads(f, P):
    """An n-gon cut into quads and triangles at its flattest corners, so that a mirrored copy splits the same way."""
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
        n = len(f)
        out.append((f[(k - 1) % n], f[k], f[(k + 1) % n], f[(k + 2) % n]))
        f = [f[i] for i in range(n) if i not in (k, (k + 1) % n)]
    return out + [tuple(f)]


class ShellPanels:
    """Panels cut from copies of a garment shell's own faces (patch pockets, a fly, flaps, raised seam edges), laid
    `lift` plus their height over it, with walls of their own vertices so every edge renders hard.

    V, F: the shell in world space (only the faces panels may be cut from: leave turned-in facings out). VN: its smooth
    vertex normals, computed from F when None. centre_x: vertices on x = 0 keep normals in that plane (a shell built in
    halves)."""

    def __init__(self, V, F, VN=None, centre_x=True):
        self.V = [Vector(v) for v in V]
        self.F = [tuple(f) for f in F]
        if VN is None:
            # Summed per position: a shell built in parts has its seams' vertices doubled, and each copy's one-sided
            # normal would move smooth_point's points apart there.
            key = [(round(v.x, 6), round(v.y, 6), round(v.z, 6)) for v in self.V]
            acc = {}
            for f in self.F:
                n = ml.newell(self.V, list(f))
                for i in f:
                    acc[key[i]] = acc.get(key[i], Vector()) + n
            VN = [acc.get(k, Vector((0.0, 0.0, 1.0))).copy() for k in key]
            if centre_x:
                for i, v in enumerate(self.V):
                    if abs(v.x) < 1e-6:
                        VN[i].x = 0.0
            VN = [n.normalized() for n in VN]
        self.VN = [Vector(n) for n in VN]
        self.centre_x = centre_x
        self.tree, self.owner = ml.tree_any(self.V, self.F)
        self.tris, _ = ml.any_tris(self.F)

    def smooth_point(self, p, alpha=0.75):
        """p, a point on the shell's flat faces, moved onto the smooth surface its normals describe (Phong tessellation,
        the corners' tangent planes blended with the face's own bilinear or barycentric weights). Whole faces copied
        from a 1 cm shell are flat, and a panel cut finer than them shows each one as a facet once lit (a diamond
        pattern on the Mosh Pit back pockets, 2026-11-27). Every point of a face moves by the same smooth field, and
        points on an edge depend only on its two corners, so neighbours agree."""
        loc, _, k, _ = self.tree.find_nearest(p)
        f = self.F[self.owner[k]]
        C = [self.V[i] for i in f]
        if len(f) == 4:
            u = v = 0.5
            for _ in range(6):                                  # inverse bilinear by Gauss-Newton
                B = C[0] * ((1 - u) * (1 - v)) + C[1] * (u * (1 - v)) + C[2] * (u * v) + C[3] * ((1 - u) * v)
                du = (C[1] - C[0]) * (1 - v) + (C[2] - C[3]) * v
                dv = (C[3] - C[0]) * (1 - u) + (C[2] - C[1]) * u
                r = loc - B
                a11, a12, a22 = du.dot(du), du.dot(dv), dv.dot(dv)
                det = a11 * a22 - a12 * a12
                if abs(det) < 1e-24:
                    break
                b1, b2 = du.dot(r), dv.dot(r)
                u += (a22 * b1 - a12 * b2) / det
                v += (a11 * b2 - a12 * b1) / det
            u, v = min(1.0, max(0.0, u)), min(1.0, max(0.0, v))
            w = [(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v]
        elif len(f) == 3:
            v0, v1, v2 = C[1] - C[0], C[2] - C[0], loc - C[0]
            d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
            den = d00 * d11 - d01 * d01
            if abs(den) < 1e-24:
                return p
            w1, w2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            w = [1 - w1 - w2, w1, w2]
        else:
            return p
        N = [self.VN[i] for i in f]
        proj = sum(((p - n * (p - c).dot(n)) * wi for c, n, wi in zip(C, N, w)), Vector())
        q = p * (1 - alpha) + proj * alpha
        if self.centre_x and abs(p.x) < 1e-6:
            q.x = 0.0
        return q

    def normal_at(self, p):
        """The shell's interpolated smooth normal at its point nearest p."""
        loc, _, k, _ = self.tree.find_nearest(p)
        a, b, c = self.tris[k]
        A, B, C = self.V[a], self.V[b], self.V[c]
        v0, v1, v2 = B - A, C - A, loc - A
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-18:
            return self.VN[a]
        w1, w2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        n = self.VN[a] * (1 - w1 - w2) + self.VN[b] * w1 + self.VN[c] * w2
        if self.centre_x and abs(p.x) < 1e-6:
            n.x = 0.0
        return n.normalized()

    def onto(self, p, g):
        """p moved along the shell onto the field's zero line."""
        for _ in range(2):
            n = self.normal_at(p)
            a = n.orthogonal().normalized()
            b = n.cross(a)
            e = 0.4 * MM
            grad = a * ((g(p + a * e) - g(p - a * e)) / (2 * e)) + b * ((g(p + b * e) - g(p - b * e)) / (2 * e))
            if grad.length < 0.2:
                return p
            p = p - grad * (g(p) / grad.length_squared)
        return p

    def panel(self, gs, near, height, tag, tag_wall, subdiv=1, lift=ml.LIFT, phong=0.75, min_edge=0.2 * MM):
        """The part of the shell inside every field of gs (<= 0), laid `lift` + height(p) over it, with walls down to
        lift. near(p) picks the shell faces to copy (any vertex near). Cutting one field after another keeps the corners
        where two of them meet sharp. phong: how far the cut panel's points then move onto the smooth surface
        (smooth_point); 0 leaves them on the flat faces, as Y2K's trims were built. min_edge: outline edges shorter
        than this are closed up first; where two cuts cross a face close to each other they leave a sliver whose two
        walls, stood on different normals, cross (the Mosh Pit scoop edges' ends, 2026-11-27). Returns a meshlib Part."""
        fs = [f for f in self.F if any(near(self.V[i]) for i in f)]
        used = sorted({i for f in fs for i in f})
        re = {i: k for k, i in enumerate(used)}
        vs, fs = [self.V[i].copy() for i in used], [tuple(re[i] for i in f) for f in fs]
        for _ in range(subdiv):
            vs, fs = subdivide_faces(vs, fs)
        for g in gs:
            vs, fs, _, ins = split_field(vs, fs, [0] * len(fs), g)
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
                            p = self.onto(p, g)
                P[re[i]] = p
        if phong:
            P = [self.smooth_point(p, phong) for p in P]
        keep = [tuple(re[i] for i in f) for f in keep]
        if min_edge:
            root = list(range(len(P)))

            def find(i):
                while root[i] != i:
                    root[i] = root[root[i]]
                    i = root[i]
                return i
            for (a, b), n in count.items():
                ra, rb = find(re[a]), find(re[b])
                if n == 1 and ra != rb and (P[ra] - P[rb]).length < min_edge:
                    P[ra] = (P[ra] + P[rb]) / 2
                    root[rb] = ra
            out = []
            for f in keep:
                g = []
                for i in f:
                    i = find(i)
                    if not g or g[-1] != i:
                        g.append(i)
                if len(g) > 1 and g[0] == g[-1]:
                    g.pop()
                if len(set(g)) >= 3:
                    out.append(tuple(g))
            keep = out
        N = [self.normal_at(p) for p in P]
        top = [p + n * (lift + height(p)) for p, n in zip(P, N)]
        low = [p + n * lift for p, n in zip(P, N)]
        keep = [q for f in keep for q in ngon_quads(f, top)]
        part = ml.Part()
        part.add(top, keep, [tag] * len(keep))
        edges = {}
        for fi, f in enumerate(keep):
            for a, b in zip(f, f[1:] + f[:1]):
                edges.setdefault((min(a, b), max(a, b)), []).append((fi, a, b))
        for (_, _), lst in edges.items():
            if len(lst) == 1:
                fi, a, b = lst[0]
                cen = sum((top[i] for i in keep[fi]), Vector()) / len(keep[fi])
                base = part.add([low[a], low[b], top[b], top[a]], [], [])
                part.faces.append(ml.orient(part.verts, (base, base + 1, base + 2, base + 3), (top[a] + top[b]) / 2 - cen))
                part.tags.append(tag_wall)
        return part
