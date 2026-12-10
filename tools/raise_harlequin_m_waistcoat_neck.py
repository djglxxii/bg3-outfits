"""Harlequin Body Type 2 (HUM_M): the waistcoat's back neckline brought up under the stock.

From behind the user saw a strip of shirt between the stock (HQM_Collar) and the waistcoat's back neckline
(2026-12-10), worst when the pieces are dyed apart. At rest, back centre: the stock's lower edge at z 1.663, the
waistcoat's top edge at z 1.6545, 9 mm lower and about 10 mm further out (the waistcoat 86-90 mm from the neck's axis,
the stock's rolled base 75-79 mm); the shirt's rounded neckline shows between them. Round toward the shoulders
(about 60 degrees from the back centre) the waistcoat's edge already stands above the stock's base and outside it.

What moves: only HQM_Waistcoat's back, near its neckline (a Marvelous Designer piece: its UVs, weights, HQM_MD* and
HQM_Region attributes, faces and vertex order are kept; only vertex positions change). The stock and the shirt are
never moved. Method, per azimuth round the neck's axis (half-planes through the axis, every BIN degrees):
- a profile in that half-plane: rays fanned from a point inside the neck's base (OC: 75 mm out, z 1.60) at polar
  angles -80..140 degrees; on each, the shirt's outside (its last face, smoothed over 1.5 degrees) and the stock's
  first face beyond it (the slot between them);
- every waistcoat vertex is read as (s, off): s the arc length along the shirt's outside, off its distance off it;
- the band slides along the shirt (s + ds w), where w fades from 1 at the neckline to 0 FADE mm of cloth below it
  (smoothstep), until its bound edge stands TUCK mm above the stock's lowest point in that half-plane; its offset is
  lowered to sit centred in the slot where the slot is narrower than the band's own offset, never under CLEAR. Both
  walls and the bound edge move by the same ds and offset change, so the cloth's thickness is kept, and the tangential
  place round the neck is kept;
- ds is smoothed round the neck (1-2-1 twice), faded round the neck from full at AZ_FULL degrees from the front to
  nothing at AZ_NONE (where the waistcoat already laps the stock), and taken as the smaller of each bin and its mirror;
- then back-off (as tools/seat_harlequin_m_stock.py): any bin next to a crossing with the stock, or a moved vertex
  within GAP of it, gives up BACK of its slide, and neighbouring bins may differ by at most STEP_BIN; repeated until
  there are none. The slot under the stock's roll is narrower on his right back (least 2.5-4.7 mm at 200-220 degrees,
  against 5-6 mm at the back centre) than the band (3.6-5.7 mm), so the slide there stops short;
- last, where the back-off cut them, the slides are eroded (least over +-2 bins) and smoothed (1-2-1 twice), so the
  neckline has no saw edge, and checked again.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/raise_harlequin_m_waistcoat_neck.py -- [--save | copy=<blend>] [--dry] [--diag] [json=<file>]
      [fade=200] [tuck=3.5] [clear=1.0] [gap=0.6] [aznone=110] [azfull=132.5] [stepbin=1.5]

Where the numbers come from:
- TUCK 3.5 mm: the coordinator's 3-4 mm [mine, theirs] up behind the stock's lower edge.
- CLEAR 1.0 mm [mine]: the inner wall's least distance off the shirt (the suit's layers sit 0.25-2 mm apart:
  skinning.md, "Sub-millimetre layers").
- GAP 0.6 mm [mine]: the least distance of a moved vertex from the stock.
- FADE 200 mm [mine] (or as far down as the profile reaches, 186-200 mm at the back): the band slides about 16-20 mm
  at the neckline; 150 mm was tried first. The stretch measured on the result is p1 0.83, p99 1.21.
- BIN 2.5 degrees, AZ_NONE 110, AZ_FULL 132.5 degrees [mine]: measured at rest, the waistcoat's edge is above the
  stock's base from 120 degrees round (z 1.667 against 1.664) and 3 mm below it at 135. 115/145 was tried first and
  left a 3.5 mm strip at 66 mm off the centre, seen from 30 degrees above.
- BACK 0.85, STEP_BIN 1.5 mm [mine]: 1.0 mm drew the whole back down with one narrow bin; a bin drawn back alone
  (no limit) left a 7 mm step in the neckline and stretched the cloth under it by 1.9.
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
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
MM = 0.001
CY = -0.006                                  # the neck's axis (x 0, y CY), as tools/seat_harlequin_m_stock.py
TUCK = float(OPT.get("tuck", 3.5)) * MM
CLEAR = float(OPT.get("clear", 1.0)) * MM
GAP = float(OPT.get("gap", 0.6)) * MM
FADE = float(OPT.get("fade", 200)) * MM
SMOOTH = float(OPT.get("smooth", 2.0)) * MM
BIN = 2.5
AZ_NONE, AZ_FULL = float(OPT.get("aznone", 110)), float(OPT.get("azfull", 132.5))
OUT = Path(OPT.get("json", ROOT / "projects/harlequin/review/bt2/fix-r4/waistcoat-neck.json"))
STEP = 0.5 * MM
OC_R, OC_Z = 0.075, 1.60      # the polar centre inside the neck's base [mine]

wc, stock, shirt = (bpy.data.objects[n] for n in ("HQM_Waistcoat", "HQM_Collar", "HQM_Shirt"))
for o in (wc, stock, shirt):
    assert all(abs(o.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4)), o.name


def tris(o):
    o.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in o.data.loop_triangles]


def bvh(o, P=None):
    P = np.array([tuple(v.co) for v in o.data.vertices]) if P is None else P
    return BVHTree.FromPolygons([Vector(p) for p in P], tris(o), all_triangles=True)


T_SH, T_ST = bvh(shirt), bvh(stock)
W0 = np.array([tuple(v.co) for v in wc.data.vertices])
AZ = np.degrees(np.arctan2(W0[:, 0], W0[:, 1] - CY)) % 360          # 0 front, 90 his left, 180 back, 270 his right
UP = np.array([0, 0, 1.0])


def er(a):
    return np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0])


def back_share(a):
    """1 at the back (|180 - a| <= 180 - AZ_FULL), 0 from AZ_NONE round toward the front."""
    off = 180 - abs(180 - a)
    x = np.clip((off - AZ_NONE) / (AZ_FULL - AZ_NONE), 0, 1)
    return x * x * (3 - 2 * x)


def to_rz(P, a):
    e = er(a)
    return np.stack([(P - [0, CY, 0]) @ e, P[:, 2]], 1)


def from_rz(rz, a, t):
    """(r, z) in the half-plane at azimuth a, with t the tangential offset kept."""
    e = er(a)
    tang = np.array([e[1], -e[0], 0.0])
    return np.array([0, CY, 0]) + e * rz[0] + UP * (rz[1] - 0) * 1 + tang * t + np.array([0, 0, 0])


def stock_bottom(a):
    """The stock's lowest point in the half-plane at a: from rays straight up from below, swept across r."""
    best = None
    for r in np.arange(0.055, 0.110, 0.0005):
        p = np.array([0, CY, 0]) + er(a) * r + UP * 1.60
        h = T_ST.ray_cast(Vector(p), Vector(UP), 0.15)
        if h[0] is not None and (best is None or h[0].z < best[1]):
            best = (r, h[0].z)
    return best


TH = np.arange(-80.0, 140.01, 0.5)                 # polar angle in the half-plane, from the centre OC: 0 out, 90 up


def oc(a):
    return np.array([0, CY, 0]) + er(a) * OC_R + UP * OC_Z


def ray_dir(a, th):
    return er(a) * math.cos(math.radians(th)) + UP * math.sin(math.radians(th))


def profile(a):
    """Along each polar ray from OC (inside the neck's base): r_s, the shirt's outside (its last face within 120 mm),
    smoothed over 1.5 degrees; r_k, the stock's first face beyond it (inf where none within 60 mm); s, the arc length
    along the shirt's outside."""
    o = oc(a)
    rs, rk = np.full(len(TH), np.nan), np.full(len(TH), np.inf)
    for k, th in enumerate(TH):
        d = Vector(ray_dir(a, th))
        org, gone = Vector(o), 0.0
        while gone < 0.12:
            h = T_SH.ray_cast(org, d, 0.12 - gone)
            if h[0] is None:
                break
            gone += h[3]
            rs[k] = gone
            org = h[0] + d * 1e-5
    ok = ~np.isnan(rs)
    rs = np.interp(TH, TH[ok], rs[ok])
    n = 3
    ker = np.exp(-(np.arange(-n, n + 1) * 0.5 / 1.5) ** 2)
    ker /= ker.sum()
    rs = np.convolve(np.pad(rs, n, mode="edge"), ker, "valid")
    for k, th in enumerate(TH):
        d = Vector(ray_dir(a, th))
        h = T_ST.ray_cast(Vector(o) + d * (rs[k] + 1e-4), d, 0.06)
        if h[0] is not None:
            rk[k] = rs[k] + 1e-4 + h[3]
    P = np.stack([rs * np.cos(np.radians(TH)), rs * np.sin(np.radians(TH))], 1)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return rs, rk, s


def polar(P, a):
    q = P - oc(a)
    e = er(a)
    x, z = q @ e, q[:, 2]
    tang = q @ np.array([e[1], -e[0], 0.0])
    return np.degrees(np.arctan2(z, x)), np.hypot(x, z), tang


def unpolar(a, th, rho, tang):
    e = er(a)
    return oc(a) + np.outer(rho * np.cos(np.radians(th)), e) + np.outer(rho * np.sin(np.radians(th)), UP) + \
        np.outer(tang, [e[1], -e[0], 0.0])


def off_slot(rs, rk, thick, off_in):
    """Where the inner wall may lie off the shirt along each ray: its own offset (off_in), lowered to sit centred in the
    slot between the shirt and the stock where the slot is narrower than that, never under CLEAR."""
    slot = rk - rs
    cen = (slot - thick) / 2
    return np.where(np.isfinite(slot), np.clip(np.minimum(cen, off_in), CLEAR, None), off_in)


# ---- per bin: the profile, the neckline, how far it slides -----------------------------------------------------------
scope = (W0[:, 2] > 1.35) & (np.abs(AZ - 180) <= 180 - AZ_NONE + BIN)
bins = np.arange(AZ_NONE - BIN, 360 - AZ_NONE + BIN + 1e-6, BIN)
rows, BINS = [], {}
for a in bins:
    sel = scope & (np.abs(AZ - a) <= BIN)
    if sel.sum() < 10:
        continue
    rs, rk, s = profile(a)
    th, rho, _ = polar(W0[sel], a)
    off = rho - np.interp(th, TH, rs)
    sv = np.interp(th, TH, s)
    keep = off < 0.02                                  # the waistcoat's own walls, not a far fold
    se = float(sv[keep].max())
    edge = keep & (sv > se - 0.008)
    off_in = float(off[edge].min())
    band = keep & (sv > se - 0.025)                    # the stack that passes under the stock: the band's top 25 mm
    thick = float(off[band].max() - off[band].min())
    sb = stock_bottom(a)
    z_t = sb[1] + TUCK
    oc_ = off_slot(rs, rk, thick, off_in)
    # the neckline's top (its bound edge, between the walls) at each place along the profile
    top = np.array([unpolar(a, np.array([t]), np.array([r + o + thick / 2]), np.array([0.0]))[0][2]
                    for t, r, o in zip(TH, rs, oc_)])
    beyond = np.nonzero((s > se) & (top >= z_t))[0]
    if len(beyond):
        st, short = float(s[beyond[0]]), 0.0
    else:
        k = int(np.argmax(np.where(s > se, top, -1)))
        st, short = float(s[k]), float(z_t - top[k])
    fade = min(FADE, se - s[0] - 0.005)                # the profile reaches this far down the back
    BINS[float(a)] = dict(rs=rs, rk=rk, s=s, oc=oc_, se=se, ds=st - se, off_in=off_in, fade=fade)
    rows.append(dict(az=round(float(a), 1), edge_z=round(float(W0[sel][keep][sv[keep].argmax()][2]), 4),
                     stock_bottom_z=round(sb[1], 4), target_z=round(z_t, 4), slide_mm=round((st - se) / MM, 1),
                     short_of_target_mm=round(short / MM, 2), inner_wall_off_mm=round(off_in / MM, 2),
                     thickness_mm=round(thick / MM, 2), least_slot_mm=round(float(np.min(rk - rs)) / MM, 2),
                     share=round(float(back_share(a)), 3), fade_mm=round(fade / MM, 1)))
for r in rows:
    print("BIN", r)
KA = np.array(sorted(BINS))
DS = np.array([BINS[a]["ds"] for a in KA])
for _ in range(2):                                   # 1-2-1 round the neck, so the new neckline has no kinks
    DS[1:-1] = (DS[:-2] + 2 * DS[1:-1] + DS[2:]) / 4
SHARE = np.array([back_share(a) for a in KA])
DS *= SHARE
DS = np.minimum(DS, DS[::-1])                        # the same slide at each bin and its mirror (KA is symmetric)
assert np.allclose(KA + KA[::-1], 360)

# ---- move -----------------------------------------------------------------------------------------------------------
def move(DS):
    W1 = W0.copy()
    for i in np.nonzero(scope)[0]:
        a = AZ[i]
        j = int(np.clip(np.searchsorted(KA, a) - 1, 0, len(KA) - 2))
        f = float(np.clip((a - KA[j]) / (KA[j + 1] - KA[j]), 0, 1))
        outs = []
        for jj in (j, j + 1):
            B = BINS[float(KA[jj])]
            th, rho, tang = polar(W0[i][None], KA[jj])
            off = rho - np.interp(th, TH, B["rs"])
            sv = np.interp(th, TH, B["s"])
            w = np.clip(1 - (B["se"] - sv) / B["fade"], 0, 1)
            w = w * w * (3 - 2 * w)
            if w[0] <= 0 or th[0] < TH[0] + 1:          # below the profile: untouched
                outs.append(W0[i])
                continue
            th2 = np.interp(sv + DS[jj] * w, B["s"], TH)
            off2 = off + w * SHARE[jj] * (np.interp(th2, TH, B["oc"]) - B["off_in"])
            rho2 = np.interp(th2, TH, B["rs"]) + off2
            # the move is taken in KA[jj]'s half-plane and carried to the vertex's own
            outs.append(W0[i] + (unpolar(KA[jj], th2, rho2, tang)[0] - unpolar(KA[jj], th, rho, tang)[0]))
        W1[i] = (1 - f) * outs[0] + f * outs[1]
    return W1


# each bin slides only as far as it goes without crossing the stock or coming within GAP of it at rest: a bin next to
# a crossing (or a near point) is drawn back by BACK [mine] of its slide and the check runs again (as
# tools/seat_harlequin_m_stock.py draws back its columns). The slot under the stock's roll narrows to 1-4 mm round
# toward the shoulders (least_slot_mm), less than the waistcoat's 2-5 mm, so there the neckline cannot pass under it.
BACK = 0.85
STEP_BIN = float(OPT.get("stepbin", 1.5)) * MM
T_ = tris(wc)
DS_full = DS.copy()
DS_ramp = DS.copy()
for it in range(40):
    W1 = move(DS)
    tw = bvh(wc, W1)
    hit_az = [AZ[T_[x][0]] for x, _ in tw.overlap(T_ST)]
    near = [AZ[i] for i in np.nonzero(np.linalg.norm(W1 - W0, axis=1) > 0.1 * MM)[0]
            if T_ST.find_nearest(Vector(W1[i]), GAP)[0] is not None]
    bad = set()
    for a in hit_az + near:
        j = int(np.clip(np.searchsorted(KA, a) - 1, 0, len(KA) - 2))
        bad.update((j, j + 1))
    print(f"BACKOFF {it}: crossings {len(hit_az)}, near {len(near)}, bins drawn back {len(bad)}")
    if "--diag" in ARGS and it == 0:
        pr = tw.overlap(T_ST)
        sto = np.array([tuple(v.co) for v in stock.data.vertices])
        for x, y in pr[:400]:
            i0 = T_[x][0]
            if abs(AZ[i0] - 180) < 30:
                c = W1[list(T_[x])].mean(0)
                print("DIAG0", round(float(AZ[i0]), 1), "wc tri z", round(float(c[2]), 4), "r", round(float(np.hypot(c[0], c[1] - CY)) * 1000, 1),
                      "moved", round(float(np.linalg.norm(W1[i0] - W0[i0])) * 1000, 1), "orig z", round(float(W0[i0, 2]), 4))
    if not bad:
        break
    for j in bad:
        DS[j] *= BACK
    # never more than STEP_BIN between neighbouring bins [mine]: a bin drawn back alone left a 7 mm step in the
    # neckline and stretched the cloth below it by 1.9 (first back-off run)
    DS = np.array([min(DS[k] + STEP_BIN * abs(j - k) for k in range(len(DS))) for j in range(len(DS))])
# the backed-off slides step bin to bin (up to STEP_BIN): the neckline showed a saw edge with small gaps under the stock
# (fix-r4 first renders). Erode (least over +-2 bins) then smooth 1-2-1 twice (reach +-2 bins): the result is smooth
# and never more than the backed-off slide at any bin, so it is checked once more and backed off again if needed.
# Only where the back-off cut the slide (and 2 bins round it): elsewhere the eroded ramp drew the sides down 1-3 mm
# and left a 3.5-7 mm strip at 57-66 mm off the centre from 30 degrees above (second fix-r4 measure).
ER = np.array([DS[max(0, j - 2):j + 3].min() for j in range(len(DS))])
for _ in range(2):
    ER[1:-1] = (ER[:-2] + 2 * ER[1:-1] + ER[2:]) / 4
cut = DS < DS_ramp - 0.05 * MM
near_cut = np.array([cut[max(0, j - 2):j + 3].any() for j in range(len(DS))])
DS = np.where(near_cut, np.minimum(ER, DS), DS)
for it in range(20):
    W1 = move(DS)
    hit_az = [AZ[T_[x][0]] for x, _ in bvh(wc, W1).overlap(T_ST)]
    print(f"SMOOTHED {it}: crossings {len(hit_az)}")
    if not hit_az:
        break
    for a_ in hit_az:
        j = int(np.clip(np.searchsorted(KA, a_) - 1, 0, len(KA) - 2))
        DS[max(0, j - 2):j + 4] *= 0.95
moved = int((np.linalg.norm(W1 - W0, axis=1) > 1e-6).sum())
for r in rows:
    k = np.nonzero(np.isclose(KA, r["az"]))[0]
    if len(k):
        r["slide_applied_mm"] = round(float(DS[k[0]]) / MM, 1)
        r["slide_share_kept"] = round(float(DS[k[0]] / DS_full[k[0]]), 3) if DS_full[k[0]] > 0 else None

# ---- checks ---------------------------------------------------------------------------------------------------------
def pairs(PA, oa, ob_tree):
    return len(bvh(oa, PA).overlap(ob_tree))


rep = dict(bins=rows, tuck_mm=TUCK / MM, clear_mm=CLEAR / MM, gap_mm=GAP / MM, fade_mm=FADE / MM,
           az_none=AZ_NONE, az_full=AZ_FULL, vertices_moved=moved)
D = np.linalg.norm(W1 - W0, axis=1)
rep["largest_move_mm"] = round(float(D.max()) / MM, 1)
rep["largest_at"] = [round(float(x), 3) for x in W0[D.argmax()]]
for name, tree in (("shirt", T_SH), ("stock", T_ST)):
    rep[f"waistcoat_x_{name}_pairs"] = dict(before=pairs(W0, wc, tree), after=pairs(W1, wc, tree))
# least distance of moved vertices to the shirt and the stock
mv = np.nonzero(D > 0.1 * MM)[0]
rep["moved_least_mm"] = dict(
    shirt=round(min(T_SH.find_nearest(Vector(W1[i]))[3] for i in mv) / MM, 2) if len(mv) else None,
    stock=round(min(T_ST.find_nearest(Vector(W1[i]))[3] for i in mv) / MM, 2) if len(mv) else None)
# stretch: edge length change of moved edges
E = np.array([tuple(e.vertices) for e in wc.data.edges])
L0 = np.linalg.norm(W0[E[:, 0]] - W0[E[:, 1]], axis=1)
L1 = np.linalg.norm(W1[E[:, 0]] - W1[E[:, 1]], axis=1)
mE = (D[E[:, 0]] > 0.1 * MM) | (D[E[:, 1]] > 0.1 * MM)
ratio = L1[mE] / np.maximum(L0[mE], 1e-7)
rep["edge_length_ratio"] = dict(min=round(float(ratio.min()), 3), p1=round(float(np.percentile(ratio, 1)), 3),
                                p99=round(float(np.percentile(ratio, 99)), 3), max=round(float(ratio.max()), 3))
# the neckline and its mirror, before and after: per bin the top point; its distance from the mirror of the other
# side's (mm) and the difference in height (mm)
def neckline(WX):
    out = []
    for a in KA:
        sel = scope & (np.abs(AZ - a) <= BIN / 2)
        if sel.any():
            k = np.nonzero(sel)[0][WX[sel, 2].argmax()]
            out.append((a, WX[k]))
    return out


def mirror(neck):
    d, dz = [], []
    for a, p in neck:
        if a < 180:
            b = min(neck, key=lambda q: abs(q[0] - (360 - a)))
            d.append(float(np.linalg.norm(p * [-1, 1, 1] - b[1])) / MM)
            dz.append(abs(float(p[2] - b[1][2])) / MM)
    return dict(max=round(max(d), 2), median=round(float(np.median(d)), 2), height_max=round(max(dz), 2),
                height_median=round(float(np.median(dz)), 2))


neck = neckline(W1)
rep["neckline"] = [dict(az=round(float(a), 1), xyz=[round(float(x), 4) for x in p]) for a, p in neck]
rep["mirror_diff_mm"] = mirror(neck)
rep["mirror_diff_before_mm"] = mirror(neckline(W0))
if "--diag" in ARGS:
    tw = bvh(wc, W1)
    T_ = tris(wc)
    for na, tr in (("stock", T_ST), ("shirt", T_SH)):
        pr = tw.overlap(tr)
        locs = [(round(float(AZ[T_[x][0]]), 0), round(float(W1[T_[x][0], 2]), 4), round(float(D[T_[x][0]] / MM), 1)) for x, _ in pr]
        print("DIAG cross", na, len(pr), sorted(set(locs))[:40])
    bad = np.argsort(np.abs(np.log(np.maximum(L1, 1e-9) / np.maximum(L0, 1e-9))) * mE)[::-1][:15]
    for k in bad:
        a_, b_ = E[k]
        print("DIAG edge", round(float(L1[k] / max(L0[k], 1e-9)), 3), "L0 mm", round(float(L0[k] / MM), 2), "az", round(float(AZ[a_]), 1),
              "z", round(float(W0[a_, 2]), 4), "moves", round(float(D[a_] / MM), 1), round(float(D[b_] / MM), 1))
print("OUT", json.dumps({k: v for k, v in rep.items() if k not in ("bins", "neckline")}, indent=1))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
if "--dry" not in ARGS:
    wc.data.vertices.foreach_set("co", W1.ravel())
    wc.data.update()
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
    elif "copy" in OPT:
        bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
        print("COPY", OPT["copy"])
