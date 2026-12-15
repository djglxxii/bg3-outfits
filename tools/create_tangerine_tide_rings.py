"""Tangerine Tide Outfit: the skirt's rings, two stacked at each hip, each held by a brown leather tab sewn into the
skirt (the user, 2026-12-14: "option 1, drop the pouch, brown tabs"; "they need to be on both sides ... make sure they do
not protrude out too. they can be very thin rings"). Replaces the study's pouch (Study_Mount, Bag, Flap, Keeper0-1,
Ring0-1), which this script deletes.

Each assembly is one planar object pair at ANGLE degrees from the front each side [measured: at 60 degrees her hands and
forearms clear the skirt by 44 mm or more in the walk, run and sprint, human and elf; at 75 and beyond they pass into
it], laid on the skirt's outer envelope (the plane over every skirt vertex within the ring's width, so no pleat edge
pokes through):
- the ring: a flat band BAND wide and DEPTH deep (a rounded section), RING across, its top bar inside the tab's fold,
  tilted to rest on the pleats at its bottom;
- the tab: a strip TAB_W wide and LEATHER thick, a closed solid: down flat on the skirt past the bar, round its lower
  edge, up its front, back down onto itself; its upper end is sewn to the skirt (the upper tab at the waistband seam).
Both rigid with the skirt there (the skirt's own weights averaged under the assembly), as the study's rings were.
Every size is mine unless marked.

  blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/create_tangerine_tide_rings.py -- [--angle=60] [--save]
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BODY_OBJ = next((x.split("=", 1)[1] for x in ARGS if x.startswith("--body-obj=")), "HUM_F_NKD_Body_A_Mesh")  # Body Type 3: HUM_FS_NKD_Body_A_Mesh
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
DEBUG = "--debug" in ARGS
MM = 0.001
ANGLE = float(OPT.get("angle", 70.0))   # the user 2026-12-14: "move the rings more to the side"; 70: hands touch a ring in 2 of 30 human walk frames, none elsewhere
RING = float(OPT.get("ring", 90.0)) * MM          # the user: "I would enlarge them 2x if possible"; 90 is the most two fit
BAND, DEPTH = float(OPT.get("band", 14.0)) * MM, float(OPT.get("depth", 2.5)) * MM   # a flat ring: broad face, shallow; the user 2026-12-14: "14mm"
# (the user, 2026-12-14: "make them thicker ... thin I meant the width so they would not protrude out from the hip")                  # outside diameter, wire diameter
TAB_W, LEATHER = 12.0 * MM, 1.0 * MM
TAB_UPS = (22.0 * MM, 14.0 * MM)                  # upper tab up to the waistband seam; the lower one short, under the upper ring
GAP = 0.5 * MM                                    # clearance between layers and to the skirt
DZ = float(OPT.get('dz', 0.0))                   # another body's waistband seam minus 1.124 (Body Type 3: +0.0700)
SEAM_Z = float(OPT.get('seam', 1.124 + DZ))   # the waistband's seam (Body Type 3, levelled: 1.194)
TOPS = (1.1025 + DZ, None)                             # the upper ring's top bar, m: its tab reaches the waistband seam (1.1245);
                                                  # the lower one hangs 4 mm under the upper ring, below its own short tab
OLD = ["Study_Mount", "Study_Bag", "Study_Flap", "Study_Keeper0", "Study_Keeper1", "Study_Ring0", "Study_Ring1"]
COLL = "TT_SkirtItem"

skirt = bpy.data.objects["TT_Skirt"]
rig = bpy.data.objects["Armature"]
SK = np.array([skirt.matrix_world @ v.co for v in skirt.data.vertices])
hem = SK[SK[:, 2] < SK[:, 2].min() + 0.002]
_reg = [0] * len(skirt.data.polygons)
skirt.data.attributes["PP_Region"].data.foreach_get("value", _reg)
OUTER = SK[sorted({v for p_ in skirt.data.polygons if _reg[p_.index] == 71 for v in p_.vertices})]   # the pleats' outside
C = hem[:, :2].mean(0)                            # the skirt's axis
if OPT.get("axis") == "mean":                   # a carried skirt's hem is not level: its lowest points were all at the back
    C = SK[:, :2].mean(0)                         # (Body Type 3: the axis 13 cm behind her); the whole skirt's centre instead
R_MAJ = (RING - BAND) / 2
a_r, b_r = BAND / 2, DEPTH / 2                    # the section's half width (in the ring's plane) and half depth
SAG = R_MAJ - math.sqrt(R_MAJ ** 2 - (TAB_W / 2 + LEATHER) ** 2)   # the ring's top bar curves down across the tab
PLAY = 0.5 * MM
r_loop = b_r + PLAY + LEATHER / 2                 # the fold's turn: round the flat bar's depth
H_BAR = a_r + SAG / 2 + PLAY                      # the fold's straight run: down past the bar's width (and its sag)
d_in = GAP + LEATHER / 2                          # inner layer's centreline off the envelope
d_bar = d_in + r_loop                             # the bar's centre
d_out = d_bar + r_loop                            # outer layer up the bar's front
d_flat = d_in + LEATHER + GAP * 0.1               # outer layer lying back on the inner one
d_ring_low = GAP + b_r                            # the ring's bottom resting on the pleats

for n in OLD:
    o = bpy.data.objects.get(n)
    if o is not None:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
for n in ("TT_Rings", "TT_RingTabs"):
    o = bpy.data.objects.get(n)
    if o is not None:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)


def frame(side, zc, TAB_UP):
    """The plane the assembly rests on: searched over where round the hip it sits (within 8 degrees of ANGLE, so on one
    pleat face) and which way it faces, the support plane over the skirt's points under the ring and tab that leaves the
    smallest mean gap to the cloth. Returns outward normal n, up u (in the plane), lateral l, the plane's point at the
    ring's top height, and the search's numbers. The waistband is left out (the upper tab is sewn under its seam)."""
    z0, z1 = zc - RING - 0.004, min(zc + TAB_UP + 0.002, SEAM_Z - 0.002)
    band = OUTER[(OUTER[:, 2] > z0) & (OUTER[:, 2] < z1)]
    rel = band[:, :2] - C
    ang = np.degrees(np.arctan2(rel[:, 0], rel[:, 1]))
    rad = np.hypot(rel[:, 0], rel[:, 1])
    best = None
    for al in np.arange(ANGLE - 1.5, ANGLE + 1.6, 0.5):     # the same place on both hips
        m = np.abs(ang - side * al) < 1.5
        if not m.any():
            continue
        i = np.argmax(rad[m])
        S = band[m][i]
        for be in np.arange(al - 30, al + 41, 2.0):
            bb = math.radians(be) * side
            n0 = np.array([math.sin(bb), math.cos(bb)])
            lat = np.array([math.cos(bb), -math.sin(bb)])
            q = band[:, :2] - S[:2]
            sel = (np.abs(q @ lat) < RING / 2 + 0.002) & (q @ n0 > -0.04)
            if sel.sum() < 20:
                continue
            d = q[sel] @ n0
            z = band[sel, 2] - zc
            bslope = np.polyfit(z, d, 1)[0]
            off = d - bslope * z
            top = off.max()
            # the gap under the plane, binned by lateral position and height: the cloth the ring would lie on
            lb = np.round((q[sel] @ lat) / 0.004).astype(int) * 1000 + np.round(z / 0.006).astype(int)
            env = {}
            for k_, o_ in zip(lb, off):
                env[k_] = max(env.get(k_, -1), o_)
            gap = top - np.array(list(env.values()))
            score = float(gap.mean())
            if best is None or score < best[0]:
                best = (score, al, be, S, n0, lat, bslope, top, float(gap.max()), q[sel] @ lat, off, sel)
    score, al, be, S, n0, lat, bslope, top, gmax, L, OFF, sel_best = best
    # the hip's curve across the ring: a parabola over the envelope (each 4 mm column's outermost point), lifted over every
    # point, so the ring can be curved to it (decorative hardware shaped to the hip, like a curved buckle)
    cols = {}
    for l_, o_ in zip(np.round(L / 0.004).astype(int), OFF):
        cols[l_] = max(cols.get(l_, -1), o_)
    cl = np.array(sorted(cols)) * 0.004
    co_ = np.array([cols[k] for k in sorted(cols)])
    c3, c2, _ = np.polyfit(cl, co_, 2)
    c3 = min(c3, 0.0)
    top = float((OFF - c2 * L - c3 * L * L).max())
    # --shaped: the hip's outer surface under the ring, point by point: on a 4 mm grid across (l) and down (z), the outermost
    # skirt point within 10 mm, then smoothed over 8 mm and never below the grid's own maximum by more than the play; the
    # ring and tab follow it both ways (decorative, so they may be shaped to the hip like a curved buckle)
    Z = band[sel_best, 2] - zc
    g = 0.004
    li = np.round(L / g).astype(int)
    zi = np.round(Z / g).astype(int)
    l0, z0_ = li.min() - 3, zi.min() - 3
    W, H = li.max() - l0 + 4, zi.max() - z0_ + 4
    raw = np.full((W, H), -1.0)
    for a_, b_, o_ in zip(li - l0, zi - z0_, OFF):
        raw[a_, b_] = max(raw[a_, b_], o_)
    env = np.full((W, H), -1.0)
    rr = int(round(float(OPT.get("reach", 14.0)) * MM / g))
    for i in range(W):
        for j in range(H):
            env[i, j] = raw[max(0, i - rr):i + rr + 1, max(0, j - rr):j + rr + 1].max()
    env[env < -0.5] = top
    for _ in range(int(OPT.get("smooth", 8))):              # passes of a 20 mm box: a clean curve for a metal ring
        e2 = env.copy()
        for i in range(W):
            for j in range(H):
                e2[i, j] = env[max(0, i - 2):i + 3, max(0, j - 2):j + 3].mean()
        env = np.maximum(e2, env - 0.0005)

    def envf(l_, z_):
        i = min(max((l_ / g) - l0, 0), W - 1.001)
        j = min(max((z_ / g) - z0_, 0), H - 1.001)
        i0, j0 = int(i), int(j)
        fi, fj = i - i0, j - j0
        return float(env[i0, j0] * (1 - fi) * (1 - fj) + env[i0 + 1, j0] * fi * (1 - fj)
                     + env[i0, j0 + 1] * (1 - fi) * fj + env[i0 + 1, j0 + 1] * fi * fj)
    n3 = np.array([n0[0], n0[1], 0.0])
    l3 = np.array([lat[0], lat[1], 0.0])
    up = np.array([0.0, 0.0, 1.0]) + n3 * bslope
    up /= np.linalg.norm(up)
    n = np.cross(l3, up)
    n /= np.linalg.norm(n)
    if n @ n3 < 0:
        n = -n
    org = np.array([S[0], S[1], zc]) + n3 * (top + bslope * 0.0)
    org = org + n3 * bslope * 0.0
    return n, up, l3, org, (float(c2), float(c3), envf, top, zc), dict(angle=float(al), facing=float(be), slope=round(float(bslope), 4),
                                curve_per_m=round(float(c3), 2),
                                mean_gap_mm=round(score * 1000, 2), max_gap_mm=round(gmax * 1000, 2))


def tab_path(TAB_UP):
    """The tab's centreline in (h along up, d along n) from the bar's centre: down the inner layer, round the bar, back up."""
    pts = []
    for h in np.linspace(TAB_UP, -H_BAR, 30):
        pts.append((h, d_in))
    for phi in np.linspace(0, math.pi, 17)[1:]:
        pts.append((-H_BAR - r_loop * math.sin(phi), d_bar - r_loop * math.cos(phi)))
    for h in np.linspace(-H_BAR, H_BAR, 12)[1:]:
        pts.append((h, d_out))
    for h in np.linspace(H_BAR, TAB_UP - 0.001, 24)[1:]:
        s = min(1.0, (h - H_BAR) / 0.008)
        s = s * s * (3 - 2 * s)
        pts.append((h, d_out + (d_flat - d_out) * s))
    return np.array(pts)


def sweep(path, half_w, half_t, n, up, lat, org, across=7):
    """A closed strip along path (h, d): its section a rectangle half_w by half_t, with `across` vertices along each broad
    face, so the strip bends with the surface across its width as the ring's bar does."""
    verts, faces = [], []
    P = path
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]                    # the path's normal in (h, d)
    ws = np.linspace(-1, 1, across)
    sec = [(w, -1) for w in ws] + [(w, 1) for w in ws[::-1]]   # one broad face, then the other back: a loop
    m = len(sec)
    for (h, d), (nh, nd) in zip(P, N):
        for sw, st in sec:
            hh, dd = h + st * half_t * nh, d + st * half_t * nd
            verts.append(org + up * hh + n * dd + lat * sw * half_w)
    k = len(P)
    for i in range(k - 1):
        for j in range(m):
            a_, b_ = i * m + j, i * m + (j + 1) % m
            faces.append((a_, b_, b_ + m, a_ + m))
    cap0 = list(range(m))
    cap1 = [(k - 1) * m + j for j in range(m)]
    for cap, rev in ((cap0, True), (cap1, False)):     # each end closed by quads across the strip's thickness
        for j in range(across - 1):
            q = (cap[j], cap[j + 1], cap[m - 2 - j], cap[m - 1 - j])
            faces.append(tuple(reversed(q)) if rev else q)
    return verts, faces


def torus(n, up, lat, centre, tilt, seg=64, sides=12):
    """A ring in the plane spanned by lat and up' (up tilted toward n by tilt)."""
    u2 = up * math.cos(tilt) + n * math.sin(tilt)
    n2 = np.cross(lat, u2)
    n2 /= np.linalg.norm(n2)
    verts, faces = [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        radial = lat * math.cos(t) + u2 * math.sin(t)
        for j in range(sides):
            s = 2 * math.pi * j / sides
            cs, sn = math.cos(s), math.sin(s)               # a rounded flat section: superellipse, broad and shallow
            ex = abs(cs) ** 0.5 * math.copysign(1, cs)
            ey = abs(sn) ** 0.5 * math.copysign(1, sn)
            verts.append(centre + radial * (R_MAJ + a_r * ex) + n2 * b_r * ey)
    for i in range(seg):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = ((i + 1) % seg) * sides + (j + 1) % sides
            d = ((i + 1) % seg) * sides + j
            faces.append((a, d, c, b))
    return verts, faces


ring_v, ring_f, tab_v, tab_f, info = [], [], [], [], {}
anchors = []
normals = []
for side in (1, -1):
    tops = [TOPS[0], TOPS[0] - (2 * R_MAJ + a_r) - 0.004 - TAB_UPS[1]]
    for k, ztop in enumerate(tops):
        zc = ztop - R_MAJ
        TAB_UP = TAB_UPS[k]
        n, up, lat, org, (c2, c3, envf, top_, zf), fi = frame(side, zc + R_MAJ, TAB_UP)  # the surface round the tab and ring

        zb = float((org + n * d_bar)[2] - zf)                  # the bar's height: through the fold the ring's bar and
        band_ = H_BAR + r_loop + LEATHER                         # the tab follow one line of the surface, so they keep their play

        def bend(vs):
            out_ = []
            for v_ in vs:
                l_ = float((np.asarray(v_) - org) @ lat)
                z_ = float(np.asarray(v_)[2] - zf)
                w_ = min(1.0, max(0.0, (abs(z_ - zb) - band_) / 0.004))
                w_ = w_ * w_ * (3 - 2 * w_)
                sh_ = envf(l_, zb + (z_ - zb) * w_) - top_
                if DEBUG and abs(np.asarray(v_)[0] + 0.127) < 0.004 and abs(np.asarray(v_)[2] - 1.001) < 0.003:
                    print("DBG", round(l_ * 1000, 2), round(z_ * 1000, 2), round(zb * 1000, 2), round(w_, 3), round(sh_ * 1000, 3))
                out_.append(np.asarray(v_) + n * sh_)
            return out_
        bar = org + n * d_bar                                   # the bar's centre (h = 0 at the ring's top)
        top = bar + up * (SAG / 2)                              # the bar's section centre: its sag shared above and below
        centre = top - up * R_MAJ
        tilt = -math.asin((d_bar - d_ring_low) / (2 * R_MAJ))   # rest the bottom on the pleats
        centre = centre + n * (d_ring_low - d_bar) * 0.5 + up * 0  # halfway in depth: the tilt swings the rest
        v, f = torus(n, up, lat, top - (up * math.cos(tilt) + n * math.sin(tilt)) * R_MAJ, tilt)
        v = bend(v)
        ring_f += [tuple(i + len(ring_v) for i in q) for q in f]
        ring_v += v
        v, f = sweep(tab_path(TAB_UP), TAB_W / 2, LEATHER / 2, n, up, lat, org)
        v = bend(v)
        tab_f += [tuple(i + len(tab_v) for i in q) for q in f]
        tab_v += v
        anchors.append(org + up * 0.004)
        normals.append(n)
        info[f"{'L' if side > 0 else 'R'}{k}"] = dict(fi, centre_mm=[round(c * 1000, 1) for c in centre],
                                                   tab_top_m=round(float((org + up * TAB_UP)[2]), 4))


def make(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.data.collections[COLL].objects.link(o)
    return o


rings = make("TT_Rings", ring_v, ring_f)
tabs = make("TT_RingTabs", tab_v, tab_f)

# weights: the skirt's own weights where each vertex lies (its 8 nearest skirt vertices), so the rings and tabs move with
# the cloth they are sewn to (lessons.md: everything at one place moves alike). --rigid: each assembly rigid instead,
# the average under it (the study's way; its thighs passed through the rings in the run, sprint and sneak).
pw = sl.PointWeights([Vector(q) for q in SK], sl.vertex_weights(skirt))
per_ring = len(ring_v) // 4
per_tab = len(tab_v) // 4
for o, per in ((rings, per_ring), (tabs, per_tab)):
    ws = []
    for i, v in enumerate(o.data.vertices):
        if "--rigid" in ARGS:
            ws.append(sl.finish(pw.at(Vector(anchors[i // per]), k=24)))
        else:
            ws.append(sl.finish(pw.at(o.matrix_world @ v.co, k=8)))
    sl.bind(o, rig, ws)


# checks: crossings with the skirt, each other, the body; how far each stands off the skirt
def bvh(o):
    me = o.data
    me.calc_loop_triangles()
    P = [o.matrix_world @ v.co for v in me.vertices]
    return BVHTree.FromPolygons(P, [t.vertices[:] for t in me.loop_triangles], all_triangles=True), np.array(P)


body = bpy.data.objects[BODY_OBJ]
tr, pr = bvh(rings)
tt, pt = bvh(tabs)
ts, _ = bvh(skirt)
tb, _ = bvh(body)
tee = bpy.data.objects.get("TT_Tee")
te = bvh(tee)[0] if tee else None
cross = dict(rings_skirt=len(tr.overlap(ts)), tabs_skirt=len(tt.overlap(ts)), rings_tabs=len(tr.overlap(tt)),
             rings_body=len(tr.overlap(tb)), tabs_body=len(tt.overlap(tb)),
             rings_tee=len(tr.overlap(te)) if te else None, tabs_tee=len(tt.overlap(te)) if te else None)


def standoff(P, per):
    """Straight in from each vertex (along its assembly's normal) to the skirt: how far it stands off the cloth under it."""
    out = []
    for i, p in enumerate(P):
        hit = ts.ray_cast(Vector(p), Vector(-normals[i // per]), 0.05)
        if hit[0] is not None:
            out.append(hit[3])
    out = np.array(out)
    return dict(max=round(float(out.max()) * 1000, 1), p90=round(float(np.percentile(out, 90)) * 1000, 1),
                median=round(float(np.median(out)) * 1000, 1), min=round(float(out.min()) * 1000, 2))


rep = dict(angle_deg=ANGLE, ring_mm=RING / MM, band_mm=BAND / MM, depth_mm=DEPTH / MM, tab_w_mm=TAB_W / MM, leather_mm=LEATHER / MM,
           fold_out_mm=round((d_out + LEATHER / 2) / MM, 2), crossings=cross,
           ring_off_skirt_mm=standoff(pr, per_ring), tab_off_skirt_mm=standoff(pt, per_tab),
           triangles=dict(rings=sum(len(p.vertices) - 2 for p in rings.data.polygons),
                          tabs=sum(len(p.vertices) - 2 for p in tabs.data.polygons)), assemblies=info)
print("OUT", json.dumps(rep))
(ROOT / "projects/tangerine-tide-clothes/review" / ("rings.json" if BODY_OBJ.startswith("HUM_F_") else "rings-%s.json" % BODY_OBJ.split("_")[1].lower())).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
