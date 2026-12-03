"""Pop Princess slim high-tops for HUM_F (camp shoes item, projects/pop-princess-shoes). Stage 3: the model.

The user (2026-12-02): the Aerobics high-tops were a "boxy, boot-like shape" (vamp 9.7 cm tall, collar 18 cm, a slab
cupsole); build these slim. The approved side view (projects/pop-princess/reference/pack/left.png, 1.3 px/mm, heights
above the sole [measured, pixel scans]) paints a classic vulcanised high-top:
- length 28.5 cm (left view; 29.5 right), widest 11.2 cm across the sole (front view), the upper 9.7-10.1 cm at 5.5-6.5 cm
- a straight foxing wall 35 mm tall, a line at 21 mm and the outsole's edge at 11 mm; the toe 12 mm off the floor at the
  tip; a smooth rubber toe cap rising to 48 mm at the front, back to about 55 mm from the tip; the cross-hatched
  bumper (painted at stage 6) from the tip back 80 mm
- the toe box low: its top 51 mm 15 mm behind the tip, 55 at 31, 59 at 46, 63 at 62; then the throat climbs steeply,
  74 at 77, 83 at 92, 96 at 108 mm (laces and eyestays included), under the warmer from about 120 mm up
- the first eyelet 75 mm behind the tip; 8 a side [mine; the inventory read 7-8], metal rims, criss-crossed laces
The collar, heel and tongue are under the warmer: a plain high-top collar at 13.8 cm [mine]. The feet and shins are
masked (objects.md, "Masks and dyes"), so the leg inside is hidden; the shoe stands round a foot raised on its sole.

The method is shoelib's (sl.Solid, sl.build_upper with its own collar, sl.build_sole); the lacing is the Aerobics
sneakers' build_lacing (eyestays laid as straps, domed eyelets, flat laces settled until nothing crosses), with the knot
at the top under the warmer. Only the left shoe is built; meshlib.pair mirrors it.

Objects (collection PP_ShoesItem, material PP_Shoes, face attribute PP_Region), both shoes each:
  PP_ShoeUpper    upper 80, collar 81, eyestays 86
  PP_ShoeSole     foxing 82, outsole 83, footbed 84, inside 85 (the wall's hidden inner face)
  PP_ShoeEyelets  eyelets 87
  PP_ShoeLaces    laces 88

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_hightops.py -- [--save]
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
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage3-hightops.json"))
MM = ml.MM
ss = ml.smoothstep
COLL, MAT, ATTR = "PP_ShoesItem", "PP_Shoes", "PP_Region"
REGIONS = dict(none=0, upper=80, collar=81, midsole=82, outsole=83, footbed=84, inside=85, eyestay=86, eyelet=87, lace=88,
               overlay=86, step=86, heel=82, toplift=83)
TIP = 0.166                                  # the upper's toe tip (y); the sole's wall stands about 2 mm past it

sl.configure(
    REGIONS=REGIONS,
    # the sole's top line (where the upper goes into the foxing) and the underside: 35 mm, the toe 12 mm up at its tip
    ZI_CTRL=((-0.120, 0.0335), (-0.100, 0.0325), (0.000, 0.0320), (0.100, 0.0320), (0.130, 0.0330), (0.150, 0.0350),
             (0.170, 0.0385)),
    ZB_CTRL=((-0.120, 0.0070), (-0.112, 0.0020), (-0.100, 0.0), (0.095, 0.0), (0.120, 0.0020), (0.140, 0.0050),
             (0.155, 0.0085), (0.170, 0.0130)),
    XC_CTRL=((-0.10, 0.0955), (-0.04, 0.0985), (0.02, 0.1030), (0.08, 0.1055), (0.12, 0.1020), (0.160, 0.0930)),
    A_CTRL=((-0.10, 0.0325), (-0.06, 0.0360), (-0.02, 0.0390), (0.02, 0.0430), (0.06, 0.0485), (0.09, 0.0505),
            (0.12, 0.0490), (0.14, 0.0460), (0.16, 0.0420)),
    # the foot box's top: the painted profile less the laces and eyestays (about 3 mm) over the throat
    ZT_CTRL=((-0.10, 0.068), (-0.06, 0.075), (-0.03, 0.095), (0.00, 0.118), (0.02, 0.117), (0.04, 0.106), (0.06, 0.0915), (0.075, 0.0795),
             (0.09, 0.0715), (0.105, 0.0640), (0.12, 0.0600), (0.135, 0.0575), (0.150, 0.0550), (0.165, 0.0530)),
    Y_FOOT_BACK=-0.116, Y_HC=-0.068, Y_TC=0.118, Y_TIP=TIP, PT=0.60, PT_H=0.42, NT=2.2, K_FILLET=0.022, FILLET_FADE=0.040,
    SHAFT_OFF=lambda z: 5.0 * MM + 2.0 * MM * ml.smoothstep(0.10, 0.14, z),
    COLLAR_BACK=0.138, COLLAR_FRONT=0.142, Z_SPINE_TOP=0.134, Z_ARC=0.120, COLLAR_PAD=2.5 * MM, TONGUE=0.010,
    FRONT_FULL=6 * MM, SHAFT_Z0=0.100, SHAFT_N=12, COLS=96, RING_STEP_FOOT=0.0050, RING_STEP_ARC_OUT=0.0065,
    TOE_STEP=0.0045, SOLE_STEP=3.2 * MM, ARC_STEP=3.0 * MM, ACROSS=8, LACE_Y0=0.100,
    LACE_W=1.9 * MM, LACE_T=0.6 * MM, LACE_CLEAR=0.2 * MM, LACE_END_W=0.7)

# ------------------------------------------------------------------------------- the vulcanised sole [measured; offsets mine]
WALL_OUT = 2.6 * MM          # the foxing stands this far outside the upper at the sole line
FLARE = 1.4 * MM             # and this much more at the floor
LIP_MIN = 2.5 * MM           # the tape laps this far up the upper: its top at the painted 35 mm
TAPE_T = 1.2 * MM            # the tape's thickness where it laps up the upper (the toe cap)
LINE_Z, LINE_H, LINE_D = 21.0 * MM, 1.2 * MM, 0.5 * MM     # the groove round the wall
OUT_Z, OUT_STEP = 11.0 * MM, 0.35 * MM                     # the outsole's edge: a small step in
BEV = 1.6 * MM
CAP_TOP, CAP_BACK = 0.048, 0.055     # the toe cap's top at the front [measured 48 mm], fading into the foxing this far back


def lip_up(y):
    return max(CAP_TOP - sl.z_i(TIP), 0.0) * ss(TIP - CAP_BACK, TIP - 0.004, y)


# ------------------------------------------------------------------------------- lacing [mine, from the view]
FACING_W, FACING_T = 11 * MM, 1.1 * MM      # eyestays
FACING_STATIONS = 30
FACING_TOP_GAP = 4.0 * MM
GAP0, GAP1 = 4.0 * MM, 9.0 * MM             # half gap between the eyestays at the bottom and the top
N_EYELETS = 8
ROWS_SPAN = (0.06, 0.93)
EYELET = dict(r=2.2 * MM, sides=12, profile=((0.85, 0.45), (0.62, 0.45), (0.52, 0.12), (0.0, 0.12)))
EYELET_IN = 4.8 * MM
LACE_SLACK = 0.8 * MM
KNOT_BELOW = 2.0 * MM

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_T = ml.world_mesh(body, triangles=True)
LEG = BVHTree.FromPolygons(BODY_V, [t for t in BODY_T if all(BODY_V[i].x > 0.02 and BODY_V[i].z < 0.40 for i in t)],
                           all_triangles=True)
_g = np.zeros(len(BODY_V))
for loop_ in body.data.loops:
    _g[loop_.vertex_index] = body.data.color_attributes[0].data[loop_.index].color[1] * 255
BODY_FEET = np.abs(_g - 150.5) < 2.5


def any_tree(part):
    return ml.tree_any(part.verts, part.faces)[0]


# ================================================================================ upper
solid = sl.Solid(LEG)
uv, uf, ut, rows, spine, info_u = sl.build_upper(solid)
upper = ml.Part()
upper.add(uv, uf, ut)

# ================================================================================ sole


def upper_off(px, py, nx, ny, z, d0=-0.034, d1=0.016):
    """Offset along the outline's normal, at (px, py), of the upper's surface at height z."""
    lo, hi = d1, d1
    while solid.f(Vector((px + nx * lo, py + ny * lo, z))) > 0 and lo > d0:
        hi, lo = lo, lo - 0.0015
    for _ in range(22):
        mid = (lo + hi) / 2
        if solid.f(Vector((px + nx * mid, py + ny * mid, z))) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def local_top(px, py, nx, ny, inset=8 * MM):
    """The upper's height 8 mm in from the outline: the toe cap stays under it where the toe rounds down to its tip."""
    q = (px - nx * inset, py - ny * inset)
    lo, hi = sl.z_i(py) + 0.5 * MM, sl.FOOT_TOP + 0.04
    if solid.f(Vector((q[0], q[1], lo))) > 0:
        return lo
    for _ in range(24):
        mid = (lo + hi) / 2
        if solid.f(Vector((q[0], q[1], mid))) > 0:
            hi = mid
        else:
            lo = mid
    return lo


def sole_profile(px, py, nx, ny, top, s, L):
    """Footbed edge, the tape's inner face up the upper, its rounded top, the wall laid on the upper over the toe cap and
    then straight down with its groove and the outsole's step, the bevel onto the underside."""
    out = []

    def P(d, z):
        x, y = px + nx * d, py + ny * d
        out.append(Vector((x, y, z(y) if callable(z) else z)))
    z0 = sl.z_i(py)
    z_lip = z0 + max(min(lip_up(py), local_top(px, py, nx, ny) - 2.5 * MM - z0), LIP_MIN)
    surf = lambda z: upper_off(px, py, nx, ny, z)                       # noqa: E731
    P(-2.5 * MM, top)
    P(0.35 * MM, top)
    zs = [z0 + 0.4 * MM] + [z0 + (z_lip - 0.7 * MM - z0) * k / 3 for k in (1, 2, 3)]
    inner = [surf(z) + 0.5 * MM for z in zs]
    for d, z in zip(inner, zs):
        P(d, z)
    d_top = max(surf(z_lip - 1.0 * MM) + 0.5 * MM + TAPE_T, inner[-1] + 1.2 * MM)
    zb0 = sl.z_b(py + ny * (WALL_OUT + FLARE))           # the underside where the wall stands (it rises at heel and toe)

    def wall(z):
        """Out from the outline: straight below the sole line, flaring to the floor; above it laid on the upper."""
        t = (z0 - z) / max(z0 - zb0, 1e-6)
        low = WALL_OUT + FLARE * min(max(t, 0.0), 1.0)
        if z < z0 - 2 * MM:
            return low
        up = surf(min(z, z_lip - 1.0 * MM)) + 0.5 * MM + TAPE_T
        return max(low + (up - low) * ss(z0 - 2 * MM, z0 + 3 * MM, z), low if z < z0 + 1 * MM else -1.0)
    P(inner[-1] + 0.35 * MM, z_lip - 0.15 * MM)
    P((inner[-1] + d_top) / 2, z_lip)
    P(d_top - 0.3 * MM, z_lip - 0.4 * MM)
    n_up = 5
    for k in range(1, n_up + 1):                                       # over the toe cap down to the sole line
        z = z_lip - 0.4 * MM + (z0 + 1.0 * MM - z_lip + 0.4 * MM) * k / n_up
        P(wall(z), z)
    z_g = zb0 + LINE_Z + LINE_H / 2
    for z in (z0, z0 - 3.0 * MM, z_g + (z0 - 3.0 * MM - z_g) * 0.45):              # the wall below the sole line
        P(wall(z), z)
    for dz, inset in ((LINE_Z + LINE_H / 2, 0.0), (LINE_Z, LINE_D), (LINE_Z - LINE_H / 2, 0.0),
                      (OUT_Z + 0.3 * MM, 0.0), (OUT_Z, OUT_STEP), (OUT_Z - 2.0 * MM, OUT_STEP)):
        P(wall(zb0 + dz) - inset, zb0 + dz)
    e0 = wall(zb0 + BEV) - OUT_STEP
    P(e0, lambda y: sl.z_b(y) + BEV)
    P(e0 - 0.3 * BEV, lambda y: sl.z_b(y) + 0.3 * BEV)
    P(e0 - BEV, sl.z_b)
    return out


BANDS = ["footbed"] + ["inside"] * 4 + ["midsole"] * 15 + ["outsole"] * 5     # foxing down to the outsole's step at 11 mm
EDGE_OUT = 20                                                              # the wall just above the step: its widest
sole, sole_outline, info_s, lm_s = sl.build_sole(solid, uv, uf, sole_profile, BANDS, EDGE_OUT, ref_span=14)


# ================================================================================ lacing (the Aerobics sneakers')
def build_lacing(upper, rows):
    up_tree = any_tree(upper)
    centre = list(reversed([row[sl.COLS // 2] for row in rows[1 + len(sl.ROLL):]]))
    i0 = next(i for i, p in enumerate(centre) if p.y <= sl.LACE_Y0 + 1e-9 and p.z > 0.05)
    line = centre[max(0, i0 - 1):]
    at, length = ml.polyline(line)
    s0 = next(s for s in np.linspace(0, length, 2000) if at(s)[0].y <= sl.LACE_Y0)
    s1 = next(s for s in np.linspace(length, 0, 2000) if at(s)[0].z <= sl.COLLAR_FRONT - FACING_TOP_GAP)
    facings, metal = ml.Part(), ml.Part()
    settled = {}
    ns = FACING_STATIONS
    offs = (0.0, FACING_W / 2, FACING_W)
    tops = {}
    for sign in (1, -1):
        secs = []
        for i in range(ns + 1):
            s = s0 + (s1 - s0) * i / ns
            c, t = at(s)
            q, n, _, _ = up_tree.find_nearest(c)
            lat = t.cross(n).normalized()
            if lat.x * sign < 0:
                lat = -lat
            g = GAP0 + (GAP1 - GAP0) * i / ns
            sec = []
            for o in offs:
                p, nrm, _, _ = up_tree.find_nearest(q + lat * (g + o))
                sec.append((p, nrm))
            secs.append(sec)
        for _ in range(3):
            secs = [secs[0]] + [[up_tree.find_nearest((secs[s - 1][k][0] + secs[s][k][0] * 2 + secs[s + 1][k][0])
                                                      / 4)[:2] for k in range(len(offs))]
                                for s in range(1, ns)] + [secs[-1]]
        V, F, settled[f"eyestay {sign:+d}"], tops[sign] = ml.lay_strap(secs, [up_tree], FACING_T)
        facings.add(V, F, [REGIONS["eyestay"]] * len(F))
    f_tree = any_tree(facings)
    anchor, marks = {}, {}
    a_in = EYELET_IN / (FACING_W / 2)
    for sign in (1, -1):
        for e in range(N_EYELETS):
            f = (ROWS_SPAN[0] + (ROWS_SPAN[1] - ROWS_SPAN[0]) * e / (N_EYELETS - 1)) * ns
            i, w = min(int(f), ns - 1), f - min(int(f), ns - 1)
            sec0, sec1 = tops[sign][i], tops[sign][i + 1]
            corners = [sec0[0], sec0[1], sec1[0], sec1[1]]
            wts = [(1 - w) * (1 - a_in), (1 - w) * a_in, w * (1 - a_in), w * a_in]
            c = sum((p * k for (p, _), k in zip(corners, wts)), Vector())
            nrm = sum((nn * k for (_, nn), k in zip(corners, wts)), Vector()).normalized()
            V, F, hb, axis = ml.dome([f_tree], c, nrm, EYELET["r"], EYELET["sides"], EYELET["profile"])
            metal.add(V, F, [REGIONS["eyelet"]] * len(F))
            anchor[sign, e] = c + axis * (hb + EYELET["profile"][-1][1] * MM)
            marks[sign, e] = c
    m_tree = any_tree(metal)
    laces = ml.Part()

    def add_lace(pts, n_st=tuple(range(0, 25, 3)), name=None, slack=0.0, taper=True):
        laid = [any_tree(laces)] if laces.faces else []
        trees_now = [up_tree, f_tree, m_tree] + laid
        path, total = sl.lace_path(trees_now, up_tree, pts, sl.LACE_W)
        n = len(n_st)
        arch = [slack * math.sin(math.pi * j / (n - 1)) for j in range(n)]
        extra = [0.0] * n
        for _ in range(16):
            V, F = sl.flat_tube(sl.lace_stations(path, total, list(n_st), [a + x for a, x in zip(arch, extra)], taper))
            t, owner = ml.tree_any(V, F)
            bad = {owner[i] for tr in trees_now for i, _ in t.overlap(tr)}
            if not bad:
                break
            for fi in bad:
                seg = (fi // sl.LACE_SIDES if fi < sl.LACE_SIDES * (n - 1)
                       else (0 if fi < sl.LACE_SIDES * n else n - 2))
                extra[seg] += 0.2 * MM
                extra[seg + 1] += 0.2 * MM
        settled[name or f"lace {len(settled)}"] = round(max(extra) / MM, 2)
        laces.add(V, F, [REGIONS["lace"]] * len(F))

    L = lambda e: anchor[-1, e]                                         # noqa: E731
    Rr = lambda e: anchor[1, e]                                         # noqa: E731
    cross = dict(slack=LACE_SLACK)
    add_lace([L(0), Rr(0)], name="bottom bar", **cross)
    for e in range(N_EYELETS - 1):
        first, second = (([L(e), Rr(e + 1)], [Rr(e), L(e + 1)]) if e % 2 == 0
                         else ([Rr(e), L(e + 1)], [L(e), Rr(e + 1)]))
        add_lace(first, **cross)
        add_lace(second, **cross)
    kc, kt = at(s1 - KNOT_BELOW)                                        # the knot, under the warmer
    kq, kn, _, _ = up_tree.find_nearest(kc)
    e_u = (kt - kn * kt.dot(kn)).normalized()
    e_l = e_u.cross(kn).normalized()
    if e_l.x < 0:
        e_l = -e_l
    on = lambda u, v: kq + e_l * (u * MM) + e_u * (v * MM)              # noqa: E731
    top_e = N_EYELETS - 1
    add_lace([L(top_e), on(-3.0, 0.0)], name="knot in L")
    add_lace([Rr(top_e), on(3.0, 0.0)], name="knot in R")
    add_lace([on(-5.5, 1.0), on(5.5, 1.0)], name="knot", taper=False)
    info = dict(lacing_mm=round((s1 - s0) * 1000), rows_z=[round(marks[1, e].z, 4) for e in range(N_EYELETS)],
                rows_y=[round(marks[1, e].y, 4) for e in range(N_EYELETS)],
                settle_mm={k: v for k, v in settled.items() if v > 0.3})
    return facings, metal, laces, info


facings, metal, laces, info_l = build_lacing(upper, rows)
upper.add(facings.verts, facings.faces, facings.tags)

# ================================================================================ objects and checks
PIECES = {"PP_ShoeUpper": (upper, None), "PP_ShoeSole": (sole, 70), "PP_ShoeEyelets": (metal, 50), "PP_ShoeLaces": (laces, None)}
tris = {}
for name, (part, sharp) in PIECES.items():
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}
own, pairs = ml.crossings(meshes)
print("OUT tris", tris, sum(tris.values()), "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
for (a, b) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b))
    Va, Fa = meshes[a]
    cen = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in ta.overlap(tb)})
    print(f"OUT   {a} x {b} at", [c for c in cen if c[0] > 0][:30])
for nm in own:
    if own[nm]:
        Va, Fa = meshes[nm]
        _t = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
        _k = ml.keyed(Va, Fa)
        _x = [tuple(round(c, 3) for c in sum((Va[k] for k in Fa[p]), Vector()) / 3) for p, q in _t.overlap(_t)
              if p < q and not (_k[p] & _k[q])]
        print(f"OUT   {nm} self crossings at", sorted({x for x in _x if x[0] > 0})[:16])
allz = [v.z for V_, _ in meshes.values() for v in V_]
foot = [BODY_V[i] for i in range(len(BODY_V)) if BODY_FEET[i] and BODY_V[i].x > 0.02]
outside = [p for p in foot if p.z >= sl.z_b(p.y) and solid.f(p) > 0 and p.z > sl.z_i(p.y)]
ankle = [BODY_V[i] for i in range(len(BODY_V)) if not BODY_FEET[i] and BODY_V[i].x > 0.02 and BODY_V[i].z < 0.128]
ankle_f = np.array([solid.f(p) for p in ankle]) / MM          # < 0 inside the upper's outer surface
print(f"OUT ankle skin below 12.8 cm: {len(ankle)} vertices, {(ankle_f > -1.5).sum()} closer than 1.5 mm to the outside "
      f"(worst {ankle_f.max():+.1f} mm); room median {-np.median(ankle_f):.1f} mm")
# the side profile against the painted one: the top of everything (rays cast down across the shoe), by mm behind the tip
allv = [v for V_, _ in meshes.values() for v in V_ if v.x > 0]
ys_all = [v.y for v in allv]
tip, back = max(ys_all), min(ys_all)
LV, LF = [], []
for V_, F_ in meshes.values():
    o = len(LV)
    LV += V_
    LF += [tuple(i + o for i in f) for f in F_]
ALL_T = BVHTree.FromPolygons(LV, LF, all_triangles=True)


def top_at(y):
    best = None
    for dx in np.arange(-0.030, 0.0305, 0.001):
        hit = ALL_T.ray_cast(Vector((sl.XC(min(max(y, -0.10), 0.16)) + dx, y, 0.5)), Vector((0, 0, -1)), 1.0)[0]
        if hit is not None and hit.x > 0 and (best is None or hit.z > best):
            best = hit.z
    return best


prof = {}
for dmm in (5, 15, 31, 46, 62, 77, 92, 108):
    zt_ = top_at(tip - dmm * MM)
    prof[dmm] = round(zt_ / MM, 1) if zt_ else None
PAINTED = {5: None, 15: 51, 31: 55, 46: 59, 62: 63, 77: 74, 92: 83, 108: 96}
print(f"OUT length {(tip - back) * 100:.1f} cm (painted 28.5-29.5), toe {(tip - sl.FOOT_TOE_Y) * 1000:.0f} mm past the bare "
      f"toes, heel {(sl.FOOT_HEEL_Y - back) * 1000:.0f} mm behind the bare heel; ground {min(allz):.5f}, top {max(allz):.4f}")
print("OUT top of the shoe by mm behind the tip, built / painted:", {k: (v, PAINTED[k]) for k, v in prof.items()})
xs_w = [v.x for v in allv if 0.06 < v.y < 0.11]
print(f"OUT widest {(max(xs_w) - min(xs_w)) * 1000:.0f} mm at the ball (painted 112 across the sole); "
      f"bare foot {len(foot)} vertices, {len(outside)} outside the shoe")
UPV = [v for v in meshes["PP_ShoeUpper"][0] if v.x > 0]
widths = {}
for zmm, painted in ((55, 101), (65, 97), (100, 88)):
    xs_ = [v.x for v in UPV if abs(v.z - zmm * MM) < 2 * MM]
    widths[zmm] = (round((max(xs_) - min(xs_)) * 1000), painted) if xs_ else None
print("OUT upper's width across, mm at height mm, built / painted (front view):", widths)
print("OUT upper", info_u)
print("OUT sole", info_s)
print("OUT lacing", info_l)
report = dict(tris=tris, crossings_self=own, crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()},
              sole=info_s, lacing=info_l, length_cm=round((tip - back) * 100, 2), profile_mm=prof, painted_mm=PAINTED,
              lowest_z=round(min(allz), 5), widths_mm=widths, bare_foot=dict(vertices=len(foot), outside=len(outside)),
              ankle=dict(vertices=len(ankle), within_1_5mm=int((ankle_f > -1.5).sum()), worst_mm=round(float(ankle_f.max()), 1)))
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
