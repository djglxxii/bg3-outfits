"""Harlequin Body Type 2 (HUM_M) cravat: the Marvelous Designer drape run-h fitted into the workbench (2026-12-09).

The drape (reference/game/harlequin-bt2/md-cravat/run-h/drape-4500.obj, tools/harlequin_m_md_cravat.py) is the cravat:
the tie (a neckband turning at each end into a blade, his right blade over his left, their lower parts under the
waistcoat's fronts) and the wrap (the knot, a ring sewn round the crossing over a hidden pad form). Three faults of the
drape are fixed here in Blender rather than in a new simulation (approved 2026-12-09):
1. the pad showed under the knot (58-68 % covered): the wrap's own lower edge is carried on, row by row, inward under
   the pad to the blades and tucked up behind it (no separate patch);
2. the band rode up at the front (the collar's base showing 8-17 mm under it): its lower edge is eased down onto the
   collar's base across the front, with a smooth falloff up the band and round it, the back left as it is;
3. the over blade crossed the pad and the shirt at rest: cleared.
Then it is given two layers 1 mm apart with closed rolled edges (meshlib.thick_sheet), as the MD waistcoat, and
replaces the code-made cravat as HQM_Cravat (the old one is kept hidden as v1_HQM_Cravat_code).

  python tools/import_harlequin_m_md_cravat.py shape      (Blender without a file) the fixes on the thin drape; writes
      fit-r1/shape.npz and fit-r1/shape.json (the driver's measures: pad cover, band cover, gap to the collar, jaw)
  python tools/import_harlequin_m_md_cravat.py build      (Blender on the workbench) thickens shape.npz, hides the old
      cravat, makes HQM_Cravat, weights it, saves the workbench

Numbers marked [mine] are my choices, [measured] off the meshes, [brief] from the task.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import harlequin_m_md_cravat as hc  # noqa: E402

RUN = hc.D / "run-h"
FRAME = "4500"
FIT = hc.D / "fit-r1"
MM = 0.001

# band ease [mine]
BAND_MARGIN = 2.0 * MM      # the band's lower edge this far under where the collar starts to show
EASE_FULL = 100.0           # full ease to this |azimuth| (deg) ...
EASE_ZERO = 125.0           # ... fading to none here: the back is left as it is [brief]
EASE_SMOOTH = 6.0           # Gaussian along the band (deg), after a running max over EASE_SPREAD either side
EASE_SPREAD = 7.5
COLLAR_CLEAR = 1.3 * MM     # band (cloth centre) off the collar's outer face at least: half the cloth, 0.8 mm air
KNOT_FADE = (12.0, 25.0)    # the ease rises from none where the band goes into the knot (deg) to full past the collar's ends
TOP_KEEP = 8.0 * MM         # the band's top stays this far above the collar's top (its curl over the collar's edge)
GAP_SOFT = (3.5 * MM, 5.0 * MM)   # the band's stand off the collar, softly capped: from the first number to the second
# clearances, cloth centre to the next surface [mine]: half the 1 mm cloth and some air
AVATAR_CLEAR = 0.9 * MM     # to the shirt, collar, neck, body, the waistcoat's inner face, the buttons
PAD_CLEAR_TIE = 0.9 * MM    # the blades to the pad
WRAP_CLEAR = 1.1 * MM       # the tie to the wrap (two cloths)
LAP_CLEAR = 1.15 * MM       # his left blade behind his right (two cloths)
LAP_MARGIN = 2.0 * MM       # the under blade kept this far in under the over blade's edge
RING_KEEP = 3.0 * MM        # the blades kept this far up into the knot above the closing ring
SEP_SIGMA = 2.5 * MM
SQUEEZE = 2.2 * MM          # hidden blade faces go where the waistcoat lies closer than this on the shirt
SEP_CAP = 3.0 * MM          # no vertex moves further than this in one separation
PAD_FLAT = (-14.0, 0.55)    # the pad below u -14 mm squeezed to 0.55 of its depth: its bottom from -20 to -17.3 mm
# wrap closure [mine]
RING_U = -23.0              # the closing ring, mm down the knot from the pad's centre (its lowest point: -20 [measured])
CLOSE_ROWS = 3              # rows from the wrap's lower edge in under the pad to the ring
CLOSE_GAP = 1.4 * MM        # the ring (cloth centre) off the blades' outline
CLOSE_SPAN = 6.5 * MM       # the ring bridges gaps between the blades' edges up to twice this
PAD_CLEAR = 1.6 * MM        # closure (cloth centre) under the pad's surface
TUCK = 0.0 * MM             # the edge turned up this far (none: no room between the pad and the blades) ...
TUCK_IN = 0.4 * MM          # ... and this far in toward the blades


def tree(V, F):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in f) for f in F], all_triangles=True)


def weld(V, F, tol=0.0005):
    """MD exports each piece unwelded along its own seams: weld boundary vertices within tol (a seam's two sides)."""
    E = hc.boundary_edges(F)
    B = np.unique(np.array(E))
    nb = {}
    for a, b in E:
        nb.setdefault(a, set()).add(b)
        nb.setdefault(b, set()).add(a)
    root = list(range(len(V)))

    def f(i):
        while root[i] != i:
            i = root[i]
        return i
    n = 0
    for i in B:
        d = np.linalg.norm(V[B] - V[i], axis=1)
        for j, dd in zip(B, d):
            if j > i and dd < tol and j not in nb[i]:
                root[f(j)] = f(i)
                n += 1
    F2 = np.array([[f(i) for i in t] for t in F])
    F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2])]
    used = np.unique(F2)
    remap = np.full(len(V), -1)
    remap[used] = np.arange(len(used))
    return V[used], remap[F2], n


def directed_loops(F):
    """The boundary loops of F, each in the direction its own faces run their edges."""
    cnt = {}
    for f in F:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            cnt[(min(a, b), max(a, b))] = cnt.get((min(a, b), max(a, b)), 0) + 1
    nxt = {}
    for f in F:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            if cnt[(min(a, b), max(a, b))] == 1:
                nxt[int(a)] = int(b)
    loops, seen = [], set()
    for s in nxt:
        if s in seen:
            continue
        L, c = [], s
        while c not in seen:
            seen.add(c)
            L.append(c)
            c = nxt[c]
        loops.append(L)
    return loops


def frame():
    p = np.load(RUN / "pad.npz")
    return p["O"], np.stack([p["e_x"], p["e_u"], p["e_n"]])       # local = (P - O) @ E.T: x, u (up the knot), n (out)


def gauss_smooth_az(a, y, sigma):
    out = np.empty_like(y)
    for i, ai in enumerate(a):
        d = (a - ai + 180) % 360 - 180
        w = np.exp(-0.5 * (d / sigma) ** 2)
        out[i] = (w * y).sum() / w.sum()
    return out


def geodesic_from(V, F, seeds, limit):
    """Distance along the mesh edges from the seed vertices (Dijkstra), capped at limit."""
    import heapq
    adj = {}
    for f in F:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            w = float(np.linalg.norm(V[a] - V[b]))
            adj.setdefault(int(a), []).append((int(b), w))
            adj.setdefault(int(b), []).append((int(a), w))
    dist = np.full(len(V), np.inf)
    h = []
    for s in seeds:
        dist[s] = 0.0
        h.append((0.0, int(s)))
    heapq.heapify(h)
    while h:
        d, i = heapq.heappop(h)
        if d > dist[i] or d > limit:
            continue
        for j, w in adj.get(i, ()):
            if d + w < dist[j]:
                dist[j] = d + w
                heapq.heappush(h, (d + w, j))
    return dist


# ============================================================================================================ fix 2: band
def ease_band(V, F, lab, body, AV, AF, AP, parts, report):
    """The band's lower edge down onto the collar's base across the front [brief]. Every band vertex moves straight down
    by an amount set by its azimuth (how far its band's lowest point is above where the collar starts showing, less
    BAND_MARGIN), full to EASE_FULL degrees off the front and none from EASE_ZERO, smoothed round the neck; up the band
    the move eases from that at the lower edge to what the top can spare (it keeps TOP_KEEP above the collar's top).
    It slides on the collar: the radius follows the collar's outer face between its base and top, kept COLLAR_CLEAR
    off it and its stand off it softly capped (GAP_SOFT). Into the knot the move fades to none (KNOT_FADE), so the
    blades stay as draped."""
    cy = body["neck_centre_y"]
    col = {((c["a"] + 180) % 360) - 180: c for c in body["collar"] if "z_base" in c}
    band = lab == 0
    a_v = np.degrees(np.arctan2(V[:, 0], V[:, 1] - cy))
    rows, _, _ = hc.band_cover(V[band], body, AV, AF, AP, parts)     # the band alone: its own edges
    A = np.array([r["a"] for r in rows if "band_lo" in r], float)
    lo = np.array([r["band_lo"] for r in rows if "band_lo" in r])
    hi = np.array([r["band_hi"] for r in rows if "band_lo" in r])
    vis = np.array([max(r["collar_base"], r["waistcoat_edge"] or 0) for r in rows if "band_lo" in r])
    top = np.array([r["collar_top"] for r in rows if "band_lo" in r])
    d_lo = np.maximum(0, lo - (vis - BAND_MARGIN))
    d_hi = np.minimum(d_lo, np.maximum(0, hi - top - TOP_KEEP))
    w = np.clip((EASE_ZERO - np.abs(A)) / (EASE_ZERO - EASE_FULL), 0, 1)
    w = 0.5 - 0.5 * np.cos(math.pi * w)
    def spread(y, f=np.max):              # a running max (min for the top), so the smoothing keeps the peaks (dips)
        return np.array([f(y[np.abs((A - a + 180) % 360 - 180) <= EASE_SPREAD]) for a in A])
    d_lo_s = gauss_smooth_az(A, spread(d_lo * w), EASE_SMOOTH)
    d_hi_s = np.minimum(d_lo_s, gauss_smooth_az(A, spread(d_hi * w, np.min), EASE_SMOOTH))
    lo_s, hi_s = gauss_smooth_az(A, lo, EASE_SMOOTH), gauss_smooth_az(A, hi, EASE_SMOOTH)
    order = np.argsort(A)
    A_o = A[order]

    def at(arr, a):                                              # by azimuth, held flat past the measured ends (the knot)
        return np.interp(np.clip(a, A_o[0], A_o[-1]), A_o, arr[order]) if abs(a) > 25 else \
            np.interp(math.copysign(25, a) if a != 0 else 25, A_o, arr[order])

    from mathutils import Vector
    Tcol = tree(AV, AF[AP == parts.index("collar")])

    def collar_r(a, z):
        """The collar's outer face at azimuth a, height z (held at its base and top beyond them): a ray in from outside."""
        k = min(col, key=lambda c: abs(((c - a) + 180) % 360 - 180))
        c = col[k]
        z = float(np.clip(z, c["z_base"] + 0.001, c["z_top"] - 0.0015))
        a = math.copysign(max(abs(a), 26.0), a)    # its front ends are at about 23-25 degrees [measured]
        d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        mid = (c["z_base"] + c["z_top"]) / 2
        for k in range(40):                       # a miss at its rounded top or base edge: step toward its middle
            zz = z + (mid - z) * k / 39
            h = Tcol.ray_cast(Vector((0, cy, zz)) + d * 0.2, -d, 0.2)
            if h[0] is not None:
                return 0.2 - h[3]
        raise RuntimeError(f"no collar at azimuth {a:.1f}")

    V2 = V.copy()
    move = np.zeros(len(V))
    for i in np.where(band)[0]:
        a = a_v[i]
        l, h = at(lo_s, a), at(hi_s, a)
        t = np.clip((V[i, 2] - l) / max(h - l, 1e-4), 0, 1)
        s = 0.5 - 0.5 * math.cos(math.pi * t)
        k = np.clip((abs(a) - KNOT_FADE[0]) / (KNOT_FADE[1] - KNOT_FADE[0]), 0, 1)    # none inside the knot
        move[i] = (at(d_lo_s, a) * (1 - s) + at(d_hi_s, a) * s) * (0.5 - 0.5 * math.cos(math.pi * k))
    bl = np.where(~band)[0]

    def soft(g):
        a0, a1 = GAP_SOFT
        return g if g <= a0 else a0 + (a1 - a0) * (1 - math.exp(-(g - a0) / (a1 - a0)))
    info = dict(capped=0, pushed_out=0)
    for i in np.where(band)[0]:
        p = V[i]
        a = a_v[i]
        z1 = p[2] - move[i]
        r0 = math.hypot(p[0], p[1] - cy)
        r1 = r0
        if abs(a) >= 22:
            c = col[min(col, key=lambda k: abs(((k - a) + 180) % 360 - 180))]
            if p[2] <= c["z_top"]:                                # on the collar: its offset off it kept as it slides
                r1 = collar_r(a, z1) + (r0 - collar_r(a, p[2]))
            else:                                                 # above it: the collar's change of radius
                r1 = r0 + collar_r(a, z1) - collar_r(a, p[2])
            # clear of the collar, and not standing off it more than GAP_SOFT (on its height, and just above it)
            if z1 <= c["z_top"] + 0.004:
                off = r1 - collar_r(a, z1)
                off2 = max(off, COLLAR_CLEAR)
                if z1 <= c["z_top"] and z1 >= c["z_base"]:
                    off2 = soft(off2)
                info["pushed_out"] += off2 > off + 1e-6
                info["capped"] += off2 < off - 1e-6
                r1 = collar_r(a, z1) + off2
        V2[i] = (p[0] * r1 / r0, cy + (p[1] - cy) * r1 / r0, z1)
    report["band_ease"] = dict(
        by_azimuth=[dict(a=int(a), lo=round(float(l), 4), visible_from=round(float(v), 4), move_lo_mm=round(1000 * float(m), 1),
                         move_top_mm=round(1000 * float(n), 1)) for a, l, v, m, n in zip(A, lo, vis, d_lo_s, d_hi_s)],
        vertices_moved=int((move > 1e-5).sum()), max_move_mm=round(1000 * float(move.max()), 1),
        blade_vertices_moved=int((move[bl] > 1e-5).sum()), **info)
    return V2, move


# ===================================================================================================== fix 1: the wrap
def close_wrap(W, WF, T, TF, lab, pad, report):
    """The wrap's lower edge carried on inward under the pad to the blades, then tucked up behind the pad [brief], as
    a drawstring gathers a bag's mouth round what comes out of it. In the knot's frame (x across, u up the knot, n out):
    a ring RING_U down the knot (under the pad's lowest point), CLOSE_GAP out from the blades' outline there; each
    lower-edge vertex heads for the ring point on its own bearing from the blades' centre (so the rows keep their
    order); CLOSE_ROWS rows, each kept PAD_CLEAR under the pad (straight down the knot); then the edge turned up TUCK
    and TUCK_IN in toward the blades, between the closure and the blades."""
    from mathutils import Vector
    O, E = frame()

    def loc(P):
        return (np.asarray(P) - O) @ E.T * 1000                # mm

    def world(Lp):
        return O + (np.asarray(Lp) / 1000) @ E
    loops = directed_loops(WF)
    L = sorted(loops, key=lambda L: W[L][:, 2].mean())[0]
    WL = loc(W[L])
    Tp = tree(*pad)
    TL = loc(T)
    import meshlib as ml
    BF = TF[np.sum(lab[TF] != 0, axis=1) >= 2]                # the blades' faces

    def section(u0):
        """The blades cut across the knot at u0: the segments (x, n) where their faces cross the plane. The blades are
        gathered into a cupped U there (his right blade's front hollow faces out), so the closure follows the cut
        itself, not its hull: rays from the pad's bottom down that hollow would otherwise pass inside the ring."""
        segs = []
        for f in BF:
            P = TL[f]
            q = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                a, b = P[i], P[j]
                if (a[1] - u0) * (b[1] - u0) < 0:
                    q.append((a + (b - a) * (u0 - a[1]) / (b[1] - a[1]))[[0, 2]])
            if len(q) == 2 and abs(q[0][0]) < 30:
                segs.append((q[0], q[1]))
        return segs
    H = section(RING_U)
    c = np.mean([s_[0] for s_ in H] + [s_[1] for s_ in H], axis=0)

    def radial(H):
        """The radius from c on 720 bearings of the blades' cut closed by a disk of CLOSE_SPAN (so the ring bridges the
        gap between the two blades' edges at the sides, but follows the front blade's shallow hollow) and grown by
        CLOSE_GAP: a raster at 0.2 mm, distances by k-d tree."""
        from mathutils.kdtree import KDTree
        pts = []
        for a_, b_ in H:
            k = max(2, int(np.linalg.norm(b_ - a_) / 0.1))
            pts += [a_ + (b_ - a_) * t for t in np.linspace(0, 1, k)]
        pts = np.array(pts)
        h = 0.2
        xs = np.arange(pts[:, 0].min() - 12, pts[:, 0].max() + 12, h)
        ns = np.arange(pts[:, 1].min() - 12, pts[:, 1].max() + 12, h)
        G = np.array([(x, n) for n in ns for x in xs])

        def dist_to(P):
            kd = KDTree(len(P))
            for i, p in enumerate(P):
                kd.insert((p[0], p[1], 0.0), i)
            kd.balance()
            return np.array([kd.find((g[0], g[1], 0.0))[2] for g in G])
        span = CLOSE_SPAN * 1000
        grown = dist_to(pts) <= span
        Gm = grown.reshape(len(ns), len(xs))
        edge = Gm & ~(np.roll(Gm, 1, 0) & np.roll(Gm, -1, 0) & np.roll(Gm, 1, 1) & np.roll(Gm, -1, 1))
        closed = dist_to(G[edge.ravel()]) >= span - CLOSE_GAP * 1000
        S = (grown & closed).reshape(len(ns), len(xs))
        ths = np.radians(np.arange(720) / 2.0)
        r = np.zeros(len(ths))
        for k, th in enumerate(ths):
            for rr in np.arange(30.0, 0, -0.1):
                x, n = c[0] + rr * math.cos(th), c[1] + rr * math.sin(th)
                i, j = int(round((n - ns[0]) / h)), int(round((x - xs[0]) / h))
                if 0 <= i < len(ns) and 0 <= j < len(xs) and S[i, j]:
                    r[k] = rr
                    break
        return ths, r

    def hull_radius(th, H=H, half=math.radians(3.0), cache={}):
        """The closed, grown blades' radius on bearing th, the most within +-half."""
        key = id(H)
        if key not in cache:
            cache[key] = radial(H)
        ths, r = cache[key]
        near = np.abs((ths - th + math.pi) % (2 * math.pi) - math.pi) <= half
        return float(r[near].max())

    def pad_bottom(x, n):
        """The pad's lowest surface point straight down the knot at (x, n), or None."""
        o = Vector(world((x, 60.0, n)))
        d = Vector(-E[1])
        best = None
        while True:
            h = Tp.ray_cast(o, d, 0.2)
            if h[0] is None:
                break
            best = loc(np.array(h[0]))[1]
            o = h[0] + d * 1e-5
        return best

    ring, bearing = [], []
    for q in WL:
        th = math.atan2(q[2] - c[1], q[0] - c[0])
        r = hull_radius(th)
        ring.append((c[0] + r * math.cos(th), RING_U, c[1] + r * math.sin(th)))
        bearing.append(th)
    ring = np.array(ring)
    info = dict(edge_vertices=len(L), section_segments=len(H), ring_u_mm=RING_U, pad_clear_pushes=0, blade_clear_pushes=0)
    rows = [WL]
    for k in range(1, CLOSE_ROWS + 1):
        t = k / CLOSE_ROWS
        R = []
        Hk = section(float(np.mean(WL[:, 1] + (ring[:, 1] - WL[:, 1]) * t)))   # the blades at this row's level
        for q, rg, th in zip(WL, ring, bearing):
            x, u, n = q + (rg - q) * t
            need = hull_radius(th, Hk)                                # outside the blades there, on its bearing
            have = math.hypot(x - c[0], n - c[1])
            if have < need:
                x, n = c[0] + need * math.cos(th), c[1] + need * math.sin(th)
                info["blade_clear_pushes"] += 1
            pb = pad_bottom(x, n)
            if pb is not None and u > pb - PAD_CLEAR * 1000:
                u = pb - PAD_CLEAR * 1000
                info["pad_clear_pushes"] += 1
            R.append((x, u, n))
        rows.append(np.array(R))
    if TUCK > 0:
        R = []
        for q, th in zip(rows[-1], bearing):
            x, u, n = q
            x, n = x - TUCK_IN * 1000 * math.cos(th), n - TUCK_IN * 1000 * math.sin(th)
            u = u + TUCK * 1000
            pb = pad_bottom(x, n)
            if pb is not None:
                u = min(u, pb - PAD_CLEAR * 1000)
            R.append((x, u, n))
        rows.append(np.array(R))
    W2 = [tuple(p) for p in W]
    idx = [list(L)]
    for Rw in rows[1:]:
        start = len(W2)
        W2 += [tuple(world(p)) for p in Rw]
        idx.append(list(range(start, start + len(Rw))))
    F2 = [tuple(f) for f in WF]
    nL = len(L)
    for r in range(len(idx) - 1):                 # the wrap's faces run L forward: the new faces run it back
        A, B = idx[r], idx[r + 1]
        for i in range(nL):
            j = (i + 1) % nL
            F2 += [(A[j], A[i], B[i]), (A[j], B[i], B[j])]
    W2, F2 = np.array(W2), np.array(F2)
    new = np.zeros(len(W2), bool)
    new[len(W):] = True
    info["rows"] = len(rows) - 1

    def ring_len(P):
        P = np.vstack([P, P[:1]])
        return round(float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()), 1)
    info["edge_round_mm"], info["ring_round_mm"] = ring_len(WL), ring_len(ring)
    report["wrap_closure"] = info
    return W2, F2, new


# ========================================================================================== fix 3: crossings and clearance
def separate(V, F, movable, obstacles, sigma=SEP_SIGMA, rounds=40, log=None, cap=SEP_CAP):
    """Push the movable vertices of (V, F) clear of each obstacle (BVH, clearance, rule), a little a round: a vertex
    nearer than the clearance moves out to it, the corners of a triangle crossing an obstacle move 0.3 mm out, and each
    move spreads to the piece's vertices within 2 sigma (Gaussian), so the cloth bends rather than dents. Rule "solid":
    out along the obstacle's nearest face normal (closed shells and the body, whose faces face out of their solid);
    "sheet": straight away from the nearest point (a piece of cloth the vertex lies behind or beside). An obstacle may
    carry its faces (tree, clearance, rule, faces): a face sharing a corner with one of them is joined to it, not
    crossing it. No vertex moves more than cap from where it started. Returns V; log gets each round's pushes by
    obstacle."""
    from mathutils import Vector
    from mathutils.kdtree import KDTree
    V0 = V
    V = V.copy()
    mv = np.array(sorted(movable))
    if not len(mv):
        return V
    mvs = set(int(i) for i in mv)
    Fm = F[np.any(np.isin(F, mv), axis=1)]
    for rnd in range(rounds):
        push = {}
        counts = []
        for ob in obstacles:
            tree_o, clear, rule = ob[:3]
            Fo = ob[3] if len(ob) > 3 else None
            n0 = len(push)
            for i in mv:
                q, n, _, d = tree_o.find_nearest(Vector(V[i]), clear * 1.5)
                if q is None:
                    continue
                if rule == "solid":
                    sd = (Vector(V[i]) - q).dot(n)
                    need, dvec = clear - sd, np.array(n)
                else:
                    need = clear - d
                    dvec = np.array(Vector(V[i]) - q) / max(d, 1e-9)
                if need > 2e-5:
                    push[i] = push.get(i, 0) + dvec * min(need, 0.0005)
            tm = tree(V, Fm)
            for k, ko in tm.overlap(tree_o):
                if Fo is not None and set(Fm[k]) & set(Fo[ko]):
                    continue
                for i in Fm[k]:
                    if int(i) not in mvs:
                        continue
                    q, n, _, d = tree_o.find_nearest(Vector(V[i]))
                    if q is None:
                        continue
                    dvec = np.array(n) if rule == "solid" else np.array(Vector(V[i]) - q) / max(d, 1e-9)
                    push[i] = push.get(i, 0) + dvec * 0.0003
            counts.append(len(push) - n0)
        if log is not None:
            log.append(counts)
        if not push:
            break
        idx = list(push)
        kd = KDTree(len(idx))
        for k, i in enumerate(idx):
            kd.insert(V[i], k)
        kd.balance()
        disp = {}
        for i in mv:
            acc, wsum = np.zeros(3), 0.0
            for _, k, dist in kd.find_range(V[i], 2 * sigma):
                g = math.exp(-0.5 * (dist / sigma) ** 2)
                acc += g * push[idx[k]]
                wsum += g
            if wsum > 0:
                disp[i] = acc / max(1.0, wsum)
        for i, dv in disp.items():
            p = V[i] + dv
            off = p - V0[i]
            if np.linalg.norm(off) > cap:
                p = V0[i] + off / np.linalg.norm(off) * cap
            V[i] = p
    return V


def cut_hidden(T, TF, lab, W, WF, report):
    """The tie's faces nobody sees go, as a game mesh drops hidden faces (references/marvelous-designer.md §8, laps):
    - inside the knot: a clip-on cravat's band ends and blade tops are stitched to the knot's form inside the wrap, so
      the tie stops there (a face is inside when its centre is inside the wrap's own cut across the knot at its level
      and at least RING_KEEP above the closing ring), and where the blades leave the knot crossed, inside the
      closure, his left blade's faces that cross his right's go too;
    - his left blade under his right, where the right lies on it (0.8 mm, MD's collision distance [measured]): a face
      goes when each corner has the over blade straight out from it within 6 mm and LAP_MARGIN of over blade round it
      in every direction (so the under blade's new edge stays under the over blade, never a slot beside it)."""
    from mathutils import Vector
    O, E = frame()
    TL = (T - O) @ E.T * 1000
    WLc = (W - O) @ E.T * 1000
    import meshlib as ml
    drop = np.zeros(len(TF), bool)
    # the knot: the wrap's cut per 1 mm of u, as a hull in (x, n), shrunk 1 mm toward its centre
    secs = {}
    for f in WF:
        P = WLc[f]
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, b = P[i], P[j]
            lo_, hi_ = sorted((a[1], b[1]))
            for u0 in range(int(math.ceil(lo_)), int(math.floor(hi_)) + 1):
                if b[1] != a[1]:
                    q = a + (b - a) * (u0 - a[1]) / (b[1] - a[1])
                    secs.setdefault(u0, []).append((q[0], q[2]))
    hulls = {}
    for u0, pts in secs.items():
        if len(pts) >= 6:
            hulls[u0] = np.array(ml.hull2d(pts))

    def inside(p):
        u0 = int(round(p[1]))
        if u0 not in hulls or p[1] < RING_U + RING_KEEP * 1000:
            return False
        H = hulls[u0]
        sgn = None
        for k in range(len(H)):
            a, b = H[k], H[(k + 1) % len(H)]
            cr = (b[0] - a[0]) * (p[2] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            if sgn is None:
                sgn = cr > 0
            elif (cr > 0) != sgn:
                return False
        return True
    top_u = WLc[:, 1].max()
    for k, f in enumerate(TF):
        c = TL[f].mean(0)
        if inside(c) and c[1] < top_u - 0.5:
            drop[k] = True
    n_knot = int(drop.sum())
    # inside the closure, where the blades leave the knot crossed: his left blade's faces that cross his right's
    Fr_all = TF[np.sum(lab[TF] == 1, axis=1) >= 2]
    ins = [k for k, f in enumerate(TF) if not drop[k] and np.sum(lab[f] == -1) >= 2 and TL[f].mean(0)[1] > RING_U]
    if ins:
        sub = TF[ins]
        for a, b in tree(T, sub).overlap(tree(T, Fr_all)):
            if not set(sub[a]) & set(Fr_all[b]):
                drop[ins[a]] = True
    n_closure = int(drop.sum()) - n_knot
    # the lap: his left blade under his right
    Fr = TF[np.sum(lab[TF] == 1, axis=1) >= 2]
    tr = tree(T, Fr)
    ok = {}

    def covered(i):
        if i in ok:
            return ok[i]
        p = Vector(T[i])
        h = tr.find_nearest(p, 0.006)
        res = False
        if h[0] is not None:
            nrm = (h[0] - p).normalized() if (h[0] - p).length > 1e-7 else h[1]
            # the over blade round it: rays out from points LAP_MARGIN aside, every 45 degrees, all meet it
            t1 = nrm.orthogonal().normalized()
            t2 = nrm.cross(t1)
            res = True
            for k in range(8):
                ang = k * math.pi / 4
                o = p + (t1 * math.cos(ang) + t2 * math.sin(ang)) * LAP_MARGIN
                if tr.ray_cast(o, nrm, 0.006)[0] is None:
                    res = False
                    break
        ok[i] = res
        return res
    for k, f in enumerate(TF):
        if drop[k] or np.sum(lab[f] == -1) < 2:
            continue
        if all(covered(int(i)) for i in f):
            drop[k] = True
    report["cut"] = dict(tie_faces=len(TF), inside_knot=n_knot, crossed_in_closure=n_closure,
                         under_over_blade=int(drop.sum()) - n_knot - n_closure,
                         kept=int((~drop).sum()))
    return TF[~drop], drop


def cut_squeeze(T, TF, AV, AF, AP, parts, report):
    """Where a hidden part of a blade passes a place the waistcoat lies on the shirt (less than SQUEEZE between them:
    no room for 1 mm of cloth and air either side), its faces there go: hidden under the waistcoat (straight out, +y,
    meets it), they would only cross one or the other. The drape put one over-blade triangle through the shirt there,
    at the waistcoat's front edge on his right (-0.05, 0.14, 1.515) [measured]."""
    from mathutils import Vector
    sh = tree(AV, AF[np.isin(AP, [parts.index("shirt"), parts.index("body")])])
    wc = tree(AV, AF[np.isin(AP, [parts.index("waistcoat"), parts.index("buttons")])])
    bad = set()
    for i in np.unique(TF):
        p = Vector(T[i])
        if wc.ray_cast(p + Vector((0, 0.0003, 0)), Vector((0, 1, 0)), 0.05)[0] is None:
            continue
        q, n, _, d = sh.find_nearest(p, 0.006)
        if q is None:
            continue
        h = wc.ray_cast(q + n * 0.0001, n, 0.02)
        if h[0] is not None and h[3] < SQUEEZE:
            bad.add(int(i))
    keep = np.array([not (set(f.tolist()) & bad) for f in TF])
    report["cut"]["squeezed"] = int((~keep).sum())
    report["cut"]["kept"] = int(keep.sum())
    return TF[keep]


# ============================================================================================================== shape
def shape_in_blender():
    from mathutils import Vector
    FIT.mkdir(parents=True, exist_ok=True)
    d = np.load(RUN / "avatar.npz")
    AV, AF, AP, parts = d["V"], d["F"], d["part"], list(d["parts"])
    body = json.loads((RUN / "body.json").read_text())
    dr = hc.load_drape(RUN / f"drape-{FRAME}.obj")
    T, TF = dr["tie"]
    lab = np.load(FIT / "lab.npy")
    W, WF, nweld = weld(*dr["wrap"])
    pm = AP == parts.index("knot_pad")
    # the pad's bottom flattened: it bulged 1-4 mm below the wrap's lower edge, into the opening the blades leave by
    O, E = frame()
    AV = AV.copy()
    pvi = np.unique(AF[pm])
    PL = (AV[pvi] - O) @ E.T * 1000
    low_ = PL[:, 1] < PAD_FLAT[0]
    PL[low_, 1] = PAD_FLAT[0] + (PL[low_, 1] - PAD_FLAT[0]) * PAD_FLAT[1]
    AV[pvi] = O + (PL / 1000) @ E
    pad = (AV, AF[pm])
    R = dict(drape=str(RUN / f"drape-{FRAME}.obj"), wrap_welded_pairs=nweld,
             pad_bottom_mm=dict(was=-20.0, now=round(float(PL[:, 1].min()), 1)))

    T2, move = ease_band(T, TF, lab, body, AV, AF, AP, parts, R)
    # the avatar the tie keeps clear of: everything but the pad (the tie may cross it inside the knot, where it goes)
    solid = tree(AV, AF[np.isin(AP, [parts.index(p) for p in ("body", "shirt", "collar", "waistcoat", "buttons", "neck")])])
    padt = tree(*pad)
    log = []
    # the over blade out of the pad's bottom first, so the closure can pass under both
    TLu = ((T2 - O) @ E.T * 1000)[:, 1]
    low = [i for i in range(len(T2)) if lab[i] != 0 and TLu[i] < -12]
    T3 = separate(T2, TF, low, [(padt, PAD_CLEAR_TIE, "solid")], log=log)
    W2, WF2, new = close_wrap(W, WF, T3, TF, lab, pad, R)
    TFk, dropped = cut_hidden(T3, TF, lab, W2, WF2, R)
    TFk = cut_squeeze(T3, TFk, AV, AF, AP, parts, R)
    kept = np.unique(TFk)
    log2, log3, log4 = [], [], []
    # the closure (not the wrap's own edge) off the blades as cut, and the pad
    Bf = TFk[np.sum(lab[TFk] != 0, axis=1) >= 2]
    nW0 = int((~new).sum())
    WFo = WF2[np.all(WF2 < nW0, axis=1)]                     # the wrap as draped: the closure keeps off it too
    W2 = separate(W2, WF2, list(range(nW0, len(W2))),
                  [(tree(T3, Bf), WRAP_CLEAR, "sheet"), (padt, PAD_CLEAR, "solid"),
                   (tree(W2, WFo), 0.6 * MM, "sheet", WFo)], log=log4, sigma=1.5 * MM)
    # where the wrap's edge curls under itself (his left side, 1 mm below its own edge [measured]), that curl eases
    # off the closure: the wrap's own vertices within 5 mm of its lower edge, off the closure's faces
    Lw = sorted(directed_loops(WFo), key=lambda L: W2[L][:, 2].mean())[0]
    from mathutils.kdtree import KDTree
    kdl = KDTree(len(Lw))
    for k, i in enumerate(Lw):
        kdl.insert(W2[i], k)
    kdl.balance()
    near_edge = [i for i in range(nW0) if i not in set(Lw) and kdl.find(W2[i])[2] < 0.005]
    WFc = WF2[~np.all(WF2 < nW0, axis=1)]
    W2 = separate(W2, WF2, near_edge, [(tree(W2, WFc), 0.6 * MM, "sheet", WFc)], log=log4, sigma=1.5 * MM)
    wt = tree(W2, WF2)
    T4 = separate(T3, TFk, kept, [(solid, AVATAR_CLEAR, "solid"), (padt, PAD_CLEAR_TIE, "solid"),
                                  (wt, WRAP_CLEAR, "sheet")], log=log2)
    Fr = TFk[np.sum(lab[TFk] == 1, axis=1) >= 2]
    in_r = set(np.unique(Fr).tolist())
    under = [i for i in kept if lab[i] == -1 and i not in in_r]
    T4 = separate(T4, TFk, under, [(tree(T4, Fr), LAP_CLEAR, "sheet", Fr), (solid, AVATAR_CLEAR, "solid"),
                                   (padt, PAD_CLEAR_TIE, "solid"), (wt, WRAP_CLEAR, "sheet")], log=log3)
    R["separate_rounds"] = dict(pad=len(log), closure=len(log4), avatar=len(log2), lap=len(log3),
                                last=[log[-1:], log4[-1:], log2[-1:], log3[-1:]])
    np.savez(FIT / "shape.npz", T=T4, TF=TFk, TF_all=TF, lab=lab, W=W2, WF=WF2, wrap_new=new, T0=T,
             padV=AV[pvi], padF=np.searchsorted(pvi, AF[pm]))
    measure_shape(T4, TFk, lab, W2, WF2, AV, AF, AP, parts, body, R)       # AV: with the flattened pad
    (FIT / "shape.json").write_text(json.dumps(R, indent=1))
    print("OUT", json.dumps({k: R[k] for k in R if k not in ("band_ease", "band_cover")}))


def measure_shape(T, TF, lab, W, WF, AV, AF, AP, parts, body, R):
    from mathutils import Vector
    pm = AP == parts.index("knot_pad")
    pv = AV[np.unique(AF[pm])]
    R["pad_cover_front_l45_r45_below"] = hc.pad_cover(pv, (tree(W, WF), tree(T, TF)))
    cV = np.vstack([T, W])
    R["band_cover"], R["band_cover_worst"], R["band_cover_named"] = hc.band_cover(cV, body, AV, AF, AP, parts)
    fm = np.sum(lab[TF] == 0, axis=1) >= 2
    bV = T[np.unique(TF[fm])]
    coll = AP == parts.index("collar")
    R["band_gap_to_collar_mm"] = hc.band_gap_to_collar(bV, body, tree(AV, AF[coll]))
    # the front (|a| <= 100): where the collar would show under the band
    R["band_cover_front_worst"] = min((r for r in R["band_cover"] if abs(r["a"]) <= 100), key=lambda r: r["below_mm"])
    # crossings: the tie's three parts and the wrap against every avatar part and each other
    pieces = {}
    for r, nm in ((0, "band"), (1, "blade_r"), (-1, "blade_l")):
        pieces[nm] = (T, TF[np.sum(lab[TF] == r, axis=1) >= 2])
    pieces["wrap"] = (W, WF)
    cross = {}
    for nm, (V, F) in pieces.items():
        Tc = tree(V, F)
        for pi, part in enumerate(parts):
            pairs = Tc.overlap(tree(AV, AF[AP == pi]))
            if pairs:
                where = np.array([V[F[i]].mean(0) for i, _ in pairs])
                cross[f"{nm}~{part}"] = dict(pairs=len(pairs), cloth_tris=len({i for i, _ in pairs}),
                                            around=[round(float(c), 4) for c in where.mean(0)])
    names = list(pieces)
    for i, a in enumerate(names):
        for b in names[i:]:
            Va, Fa = pieces[a]
            Vb, Fb = pieces[b]
            real = []
            for p, q in tree(Va, Fa).overlap(tree(Vb, Fb)):
                if (Va is Vb) and set(Fa[p]) & set(Fb[q]):
                    continue
                real.append((p, q))
            if real:
                where = np.array([Va[Fa[p]].mean(0) for p, _ in real])
                cross[f"{a}~{b}"] = dict(pairs=len(real), around=[round(float(c), 4) for c in where.mean(0)])
    R["crossings"] = cross
    # gaps: the tie to the shirt and the waistcoat, the blades' lap
    sh = tree(AV, AF[np.isin(AP, [parts.index("shirt"), parts.index("body")])])
    wc = tree(AV, AF[np.isin(AP, [parts.index("waistcoat"), parts.index("buttons")])])
    col = tree(AV, AF[coll])
    g = {}
    for nm in ("band", "blade_r", "blade_l"):
        V, F = pieces[nm]
        P = V[np.unique(F)]
        for tn, tt in (("shirt", sh), ("waistcoat", wc), ("collar", col)):
            dd = np.array([tt.find_nearest(Vector(p))[3] for p in P]) * 1000
            g[f"{nm}~{tn}"] = dict(min=round(float(dd.min()), 2), p5=round(float(np.percentile(dd, 5)), 2))
    Wn = W
    dd = np.array([tree(AV, AF[pm]).find_nearest(Vector(p))[3] for p in Wn]) * 1000
    g["wrap~pad"] = dict(min=round(float(dd.min()), 2), p5=round(float(np.percentile(dd, 5)), 2))
    for nm in ("blade_r", "blade_l", "band"):
        V, F = pieces[nm]
        P = V[np.unique(F)]
        dd = np.array([tree(W, WF).find_nearest(Vector(p))[3] for p in P]) * 1000
        g[f"wrap~{nm}"] = dict(min=round(float(dd.min()), 2), p5=round(float(np.percentile(dd, 5)), 2))
    R["gaps_mm"] = g


if __name__ == "__main__":
    if "--" in sys.argv:
        inner = sys.argv[sys.argv.index("--") + 1:]
        if inner[0] == "shape":
            shape_in_blender()
        else:
            raise SystemExit("inside Blender: shape | build")
    else:
        cmd = sys.argv[1] if len(sys.argv) > 1 else ""
        if cmd == "shape":
            hc.blender([str(Path(__file__).resolve()), "--", "shape"])
        else:
            raise SystemExit(__doc__)
