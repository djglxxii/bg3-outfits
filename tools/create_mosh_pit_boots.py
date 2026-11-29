"""Mosh Pit stage 3, item 3 (rebuilt from nothing, 2026-11-29): the buckle boots.

A boot is its own object: it has the shape of a boot, not of the foot inside it, and it stands on the ground. So it
is built as a boot, at its own measurements, and then checked to hold the leg (objects.md rows 27-31):
- the sole: a thick slab on the ground with a lugged tread, its own outline in plan;
- the upper: stacked oval rings from the sole to the top of the shaft (a toe box, an instep, a tube up the calf),
  each ring given by four readings: half width, front, back, and where it is widest; the top is cut level and
  turned in;
- three straps round the shaft: each made flat with a rounded tip, worn round the BOOT (not the leg) in a plane, its
  end through a buckle on the outer side and on over its own start;
- the closure strap at the ankle: sewn on the inner side, across the front to a buckle on the outer side; it does
  not go round the back;
- four buckles: cast frames of one rounded bar, a little dented, with a tapered prong.
The leg is inside: wherever the boot as read would come within CLEAR of the skin it is let out, smoothly.

Readings (front and left views with a 1 cm grid; cm; heights above the ground): sole 27.2 long (toe 16.8 in front of
the body's mid line, heel 10.4 behind), 13.1 wide, 4.6 high, lugs about 1.5; toe box top 7.8; shaft front 2.0-2.5 in
front of the mid line, back 9.4 behind at 20 cm and 12.4 behind at 40; shaft 10 wide at 20 cm, 12.4 at 40; top 41.5;
straps 4.2, 3.8, 3.6 and 3.6 wide at 36.5, 28.5, 21.0 and 13.5 (the lowest 15.8 in front, 12.5 behind); buckle
frames 3.8 along the strap.

Objects (collection MP_Boots, material MP_Boots, tags in MP_Region): MP_BootUpper 80 (its turned top 81, inside 82, tongue 87),
MP_BootSole 83 (tread 84), MP_BootStraps 85, MP_BootBuckles 86. Left first, then the same mirrored. Flat pieces to
look at: MP_BootsFlat in MP_Flat.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_boots.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path as FsPath

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = FsPath(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/mosh-pit-boots/review"
report = {}
Z = lambda h_cm: h_cm * CM - H0
ss = ml.smoothstep

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

# ---- the upper: rings by height [pack], cm ------------------------------------------------------------------------
KEYS = dict(
    z=[4.6, 6.0, 7.0, 7.8, 8.5, 9.0, 10.0, 12.0, 14.0, 16.0, 20.0, 25.0, 30.0, 35.0, 40.0, 41.5],
    half=[6.3, 6.25, 6.05, 5.85, 5.7, 5.55, 5.3, 5.1, 5.0, 5.0, 5.0, 5.2, 5.5, 5.8, 6.2, 6.4],
    front=[16.2, 16.3, 16.1, 15.4, 14.4, 13.2, 10.6, 6.6, 4.2, 2.9, 2.0, 2.0, 2.2, 2.3, 2.4, 2.5],
    back=[-10.2, -10.1, -10.0, -9.95, -9.9, -9.8, -9.6, -9.4, -9.3, -9.3, -9.4, -9.9, -10.6, -11.5, -12.4, -12.7],
    cx=[11.2, 11.15, 11.1, 11.05, 11.0, 11.0, 10.95, 10.9, 10.85, 10.8, 10.8, 10.75, 10.7, 10.6, 10.5, 10.5],
    wide=[6.0, 5.5, 4.5, 3.5, 2.8, 2.2, 1.0, -1.0, -2.3, -3.2, -3.7, -3.95, -4.2, -4.6, -5.0, -5.1],
)
F = {k: ml.pchip(tuple(zip(KEYS["z"], v))) for k, v in KEYS.items() if k != "z"}
SOLE_H, TOP_H = 4.6, 41.5
NR = 96
ZS = list(np.linspace(SOLE_H, 10.0, 26)) + list(np.linspace(10.5, TOP_H, 44))
CLEAR = 6.0                                                     # mm between the boot and the leg inside it [mine]


def ring_point(h, th):
    """A point of the upper's ring at height h (cm): th 0 is the front, a quarter turn the outer side."""
    n = 2.5 if h < 12 else 2.2                                  # a boxier oval at the foot
    u, v = math.sin(th), math.cos(th)
    x = F["cx"](h) + F["half"](h) * math.copysign(abs(u) ** (2 / n), u)
    yc = F["wide"](h)
    y = yc + ((F["front"](h) - yc) if v >= 0 else (yc - F["back"](h))) * math.copysign(abs(v) ** (2 / n), v)
    return Vector((x * CM, y * CM, Z(h)))


TH = [math.tau * j / NR for j in range(NR)]
rings = [[ring_point(h, th) for th in TH] for h in ZS]
cent = [Vector((F["cx"](h) * CM, F["wide"](h) * CM, Z(h))) for h in ZS]
# the leg is inside: let the boot out wherever it would come within CLEAR of the skin, then even that out so the
# boot keeps its own smooth shape (it must not inherit the body's facets)
push = np.zeros((len(ZS), NR))
for i, h in enumerate(ZS):
    for j in range(NR):
        p, d = rings[i][j], (rings[i][j] - cent[i]).normalized()
        for _ in range(40):
            hit = SKIN.find_nearest(p + d * push[i, j])
            if (p + d * push[i, j] - hit[0]).dot(hit[1]) >= CLEAR * MM:
                break
            push[i, j] += 1.0 * MM
need = push.copy()
sm = push.copy()
for _ in range(40):                                             # evened right out: the 1 mm steps of the search showed as blocks
    sm = (sm + np.roll(sm, 1, 1) + np.roll(sm, -1, 1) + np.vstack([sm[:1], sm[:-1]]) + np.vstack([sm[1:], sm[-1:]])) / 5
short = float(np.max(need - sm))                                # what the evening took away at the worst place
reach = sm / max(float(sm.max()), 1e-9)
push = sm + short * np.clip(reach * 3.0, 0, 1)                  # given back smoothly, only where the boot was let out at all
for i in range(len(ZS)):
    for j in range(NR):
        rings[i][j] = rings[i][j] + (rings[i][j] - cent[i]).normalized() * push[i, j]
report["let_out_for_the_leg_mm"] = dict(most=round(float(need.max() / MM), 1), rings=int((need.max(1) > 0).sum()))

# the toe cap: a second layer of leather over the toe, its edge a seam across the boot [pack]
# the collar: the top 2.4 cm padded, a soft roll standing 3.5 mm proud [pack]
CAP_Y, CAP_T, COLLAR, COLLAR_T = 9.8 * CM, 1.8 * MM, 2.4, 3.5 * MM
for i, h in enumerate(ZS):
    roll = COLLAR_T * math.sin(math.pi * min(1.0, max(0.0, (h - (TOP_H - COLLAR)) / COLLAR))) if h > TOP_H - COLLAR else 0.0
    for j in range(NR):
        p = rings[i][j]
        d = ((p - cent[i]) * Vector((1, 1, 0))).normalized()
        cap = CAP_T * ss(CAP_Y - 2 * MM, CAP_Y + 2 * MM, p.y) * (1 - ss(Z(12.0), Z(14.0), p.z))
        rings[i][j] = p + d * (roll + cap)

upper = ml.Part()
for i in range(len(ZS) - 1):
    for j in range(NR):
        k = (j + 1) % NR
        ob.quad(upper, [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], rings[i][j] - cent[i], 80)
# the top: cut level, turned in for the leather's thickness, and the inside seen down to 4 cm
LIP, INSIDE = 5.0, 40.0
top, ctop = rings[-1], cent[-1]
rows_in = [i for i in range(len(ZS) - 1, -1, -1) if ZS[i] >= TOP_H - INSIDE / 10]       # from the top down
inner = [[p - ((p - cent[i]) * Vector((1, 1, 0))).normalized() * (LIP * MM) for p in rings[i]] for i in rows_in]
for j in range(NR):
    k = (j + 1) % NR
    ob.quad(upper, [top[j], top[k], inner[0][k], inner[0][j]], Vector((0, 0, 1)), 81)
    for r in range(len(inner) - 1):                             # the inside, following the shaft's own rings
        ob.quad(upper, [inner[r][j], inner[r][k], inner[r + 1][k], inner[r + 1][j]], ctop - inner[r][j], 82)

# the tongue: a padded leaf inside the front of the shaft, its rounded top above the collar [pack]
TONGUE_UP, TONGUE_DOWN, TONGUE_HALF, TONGUE_T = 1.6, 9.0, math.radians(52.0), 4.0 * MM
rows_t = np.linspace(TOP_H + TONGUE_UP, TOP_H - TONGUE_DOWN, 16)
cols_t = np.linspace(-1.0, 1.0, 17)
t_out, t_in = [], []
for h in rows_t:
    row_o, row_i = [], []
    for c in cols_t:
        r_ = (rows_t[0] - h) / (rows_t[0] - rows_t[-1])           # 0 at its top edge, 1 at its foot
        top_edge = TOP_H + TONGUE_UP - (TONGUE_UP + 0.6) * (abs(c) ** 2.2)        # its top is rounded
        hh = top_edge + (rows_t[-1] - top_edge) * r_
        i_ = int(np.argmin([abs(z_ - min(hh, TOP_H)) for z_ in ZS]))               # the boot's own ring there, as built
        x_ = (c * TONGUE_HALF % math.tau) / math.tau * NR
        j_, f_ = int(x_) % NR, x_ - int(x_)
        base = rings[i_][j_].lerp(rings[i_][(j_ + 1) % NR], f_)
        d = ((base - cent[i_]) * Vector((1, 1, 0))).normalized()
        q = Vector((base.x, base.y, Z(hh))) - d * (LIP * MM + 4.0 * MM)                # inside the collar's inner face
        row_o.append(q)
        row_i.append(q - d * TONGUE_T)
    t_out.append(row_o)
    t_in.append(row_i)
tongue = ob.slab(t_out, t_in, 87, 87)
tongue.extend(ob.slab(t_in, t_out, 87, 87, walls=""))            # its inner face, toward the leg
upper.extend(tongue)

# ---- the sole: a slab on the ground with a lugged tread ------------------------------------------------------------
WELT, SLAB_Z = 4.0, 1.9                                         # mm past the upper; cm where the tread starts [pack: lugs about 1.5]
out_dir = [((p - cent[0]) * Vector((1, 1, 0))).normalized() for p in rings[0]]
edge = [p + d * (WELT * MM) for p, d in zip(rings[0], out_dir)]
low = [Vector((p.x, p.y, Z(SLAB_Z))) + d * (1.5 * MM) for p, d in zip(edge, out_dir)]
sole = ml.Part()
ARCH = (-4.5 * CM, 0.5 * CM)                                    # y range with no tread: the arch
arc = np.concatenate([[0.0], np.cumsum([(low[(j + 1) % NR] - low[j]).length for j in range(NR)])]) / MM
TOOTH, GAP_T, CORE_Z = 20.0, 11.0, 0.5
zone_of = lambda p: "fore" if p.y > ARCH[1] else "heel" if p.y < ARCH[0] else None
zc = {}
for name in ("fore", "heel"):
    pts = [p for p in low if zone_of(p) == name]
    zc[name] = sum(pts, Vector()) / len(pts)
c_low = Vector((cent[0].x, (ARCH[0] + ARCH[1]) / 2, Z(SLAB_Z) + 0.006))      # the arch rises a little to its middle
inset = lambda p, c, f: p.lerp(Vector((c.x, c.y, p.z)), f)
for j in range(NR):
    k = (j + 1) % NR
    ob.quad(sole, [rings[0][j], rings[0][k], edge[k], edge[j]], Vector((0, 0, 1)), 83)             # the welt
    ob.quad(sole, [edge[j], edge[k], low[k], low[j]], edge[j] - cent[0], 83)                        # the slab's side
    za, zb = zone_of(low[j]), zone_of(low[k])
    if za is None or zb is None or za != zb:                    # under the arch: the slab's own underside
        ob.quad(sole, [low[j], low[k], c_low], Vector((0, 0, -1)), 83)
        continue
    c = zc[za]
    cj, ck = inset(low[j], c, 0.40), inset(low[k], c, 0.40)     # the core's edge, inside the teeth
    g = lambda p, h: Vector((p.x, p.y, Z(h)))
    ob.quad(sole, [g(cj, CORE_Z), g(ck, CORE_Z), g(c, CORE_Z)], Vector((0, 0, -1)), 84)             # the core's underside
    if (arc[j] % (TOOTH + GAP_T)) > TOOTH:                      # a gap between teeth: the slab's underside, then the core's side
        ob.quad(sole, [low[j], low[k], ck, cj], Vector((0, 0, -1)), 83)
        ob.quad(sole, [cj, ck, g(ck, CORE_Z), g(cj, CORE_Z)], cj - c, 84)
        continue
    # a tooth: down to the ground, in as far as the core, every edge shared with its neighbours point for point
    ob.quad(sole, [low[j], low[k], g(low[k], 0), g(low[j], 0)], low[j] - c, 84)
    ob.quad(sole, [g(low[j], 0), g(low[k], 0), g(ck, 0), g(cj, 0)], Vector((0, 0, -1)), 84)
    ob.quad(sole, [g(cj, 0), g(ck, 0), g(ck, CORE_Z), g(cj, CORE_Z)], c - cj, 84)
    prev_tooth = zone_of(low[j - 1]) == za and (arc[j - 1] % (TOOTH + GAP_T)) <= TOOTH
    next_tooth = zone_of(low[(k + 1) % NR]) == za and (arc[k] % (TOOTH + GAP_T)) <= TOOTH
    # A tooth's end wall has five corners, one of them (the core's corner) on the straight edge between two others.
    # As one five-sided face its split is left to whoever triangulates it, and the exporter's split made 59 zero-area
    # triangles and 4 crossings (stage 7, 2026-11-29). So it is three triangles fanned from that corner.
    def end_wall(lo_, c_, want):
        t_ = g(c_, CORE_Z)
        for tri in ([t_, g(c_, 0), g(lo_, 0)], [t_, g(lo_, 0), lo_], [t_, lo_, c_]):
            ob.quad(sole, tri, want, 84)
    if not prev_tooth:
        end_wall(low[j], cj, low[j] - low[k])
    if not next_tooth:
        end_wall(low[k], ck, low[k] - low[j])
report["sole_cm"] = dict(length=round((max(p.y for p in edge) - min(p.y for p in edge)) / CM, 1),
                         width=round((max(p.x for p in edge) - min(p.x for p in edge)) / CM, 1), height=SOLE_H)

# ---- straps and buckles: made flat, then worn round the boot --------------------------------------------------------
UV_ = [tuple(v) for v in upper.verts]
BOOT = BVHTree.FromPolygons(UV_, [f for f, t in zip(upper.faces, upper.tags) if t == 80])   # its outer face only
# the shaft's axis is plumb: on a leaning axis every "ring" leans with it, and the lowest strap dived to the heel
_c = Vector((F["cx"](25.0) * CM, (F["front"](25.0) + F["back"](25.0)) / 2 * CM, 0.0))
axis = [Vector((_c.x, _c.y, Z(h))) for h in (41.0, 9.5)]
SHAFT = ob.Limb(BOOT, axis)
GAP_S, STRAP_T, TAIL = 2.8, 2.6, 46.0                           # mm off the boot; thick; past the buckle
PHI_B = math.radians(66.0)                                      # the buckle: on the outer side, a little forward [pack]
STRAPS = ((36.5, 42.0, 0.0), (28.5, 38.0, 0.0), (21.0, 36.0, 0.0), (12.4, 36.0, 0.22))   # height cm, width mm, lean cm per cm of y


def plane_ring(h0, ky):
    memo = {}

    def s_of(phi):
        k = round(phi, 5)
        if k not in memo:
            s = SHAFT.s_at_z(Z(h0))
            for _ in range(6):
                p, _d = SHAFT.point(s, phi)
                s = SHAFT.s_at_z(Z(h0 + ky * (p.y / CM - _c.y / CM)))
            memo[k] = s
        return memo[k]
    return s_of


def buckle_part(width, layers):
    """A cast buckle with a prong (mp_objlib.cast_buckle): the first were frames of flat bars, "too perfect" (the user)."""
    return ob.cast_buckle(38.0, width + 9.0, 4.5, 4.0, layers * STRAP_T + 0.8, 86, 86, seed=int(width * 10) + layers)


straps, buckles, flats = ml.Part(), ml.Part(), []
strap_len = []
for h0, width, ky in STRAPS[:3]:                                # three straps round the shaft
    path = ob.Path(SHAFT, plane_ring(h0, ky), phi0=PHI_B)
    L = path.length / MM
    flat = ob.flat_strap(L + TAIL, width, STRAP_T, 85, 85, tip_mm=14.0, ease_mm=0.6)
    flats.append((flat, L + TAIL))
    strap_len.append(round(L + TAIL, 1))
    lift = lambda q, L=L: (STRAP_T + 0.4) * MM * ss(L - 34.0, L - 8.0, q.x / MM)        # its end rides over its start
    straps.extend(ob.worn(flat, lambda q, path=path, lift=lift: path.wear(q, gap=GAP_S * MM, lift=lift(q))))
    frame = buckle_part(width, 2)
    flats.append((frame, 38.0))
    buckles.extend(ob.worn(frame, lambda q, path=path: path.wear(q, gap=GAP_S * MM)))
# 2 cm lower than read (12.4, not 14.4 cm): the user, 2026-11-29, "bring the final closure strap a bit further down so
# it's not butting up against the one above it" [2 cm is mine].
# The lowest is not a band round the boot. It is the closure strap: sewn to the boot on the inner side, it crosses
# the front of the ankle to a buckle on the outer side and ends just past it; nothing goes round the back (the
# user, 2026-11-29: "the bottom strap isn't actually a strap that wraps around the entire boot. it's the final buckle
# piece that allows the wearer tightens the boot to the foot").
h0, width, ky = STRAPS[3]
PHI_SEWN, PHI_END = math.radians(-82.0), PHI_B + math.radians(34.0)
path = ob.Path(SHAFT, plane_ring(h0, ky), turns=(PHI_END - PHI_SEWN) / math.tau, phi0=PHI_SEWN)
L = path.length / MM
x_buckle = L * (PHI_B - PHI_SEWN) / (PHI_END - PHI_SEWN)
flat = ob.flat_strap(L, width, STRAP_T, 85, 85, tip_mm=14.0, ease_mm=0.6)
flats.append((flat, L))
strap_len.append(round(L, 1))
straps.extend(ob.worn(flat, lambda q: path.wear(q, gap=GAP_S * MM)))
frame = buckle_part(width, 1)
flats.append((frame, 38.0))
buckles.extend(ob.worn(frame, lambda q: path.wear(q, gap=GAP_S * MM, x0=x_buckle * MM)))
report["closure_strap"] = dict(sewn_at_deg=round(math.degrees(PHI_SEWN)), buckle_at_deg=round(math.degrees(PHI_B)),
                               ends_at_deg=round(math.degrees(PHI_END)), length_mm=round(L, 1))
report["strap_flat_mm"] = strap_len

made, tris = {}, {}
for name, part, sharp in (("MP_BootUpper", upper, 60), ("MP_BootSole", sole, 40), ("MP_BootStraps", straps, 50), ("MP_BootBuckles", buckles, 40)):
    both = ml.Part()
    both.extend(part)
    both.extend(part.mirrored())                                # her right boot: the same boot, mirrored
    ob.weld(both)
    ml.tidy(both)
    obj, n = ml.make_object(name, both, "MP_Boots", "MP_Boots", tag_attr="MP_Region", sharp_angle=sharp)
    made[name], tris[name] = both, n
laid = ml.Part()
for row, (part, length) in enumerate(flats):
    laid.extend(ob.moved(part, -length * MM / 2, 1.65 + 0.07 * row))
ob.weld(laid)
ml.tidy(laid)
ml.make_object("MP_BootsFlat", laid, "MP_Flat", "MP_Boots", tag_attr="MP_Region", sharp_angle=50)

# ---- checks ---------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
leg = 0
UVm, UFm = meshes["MP_BootUpper"]
tU = BVHTree.FromPolygons(UVm, UFm, all_triangles=True)
shin = [f for f in BF if min(BV[i].z for i in f) > Z(9.0) and max(BV[i].z for i in f) < Z(TOP_H + 5)]
report["upper_cut_by_the_leg"] = len(tU.overlap(BVHTree.FromPolygons([tuple(v) for v in BV], shin, all_triangles=True)))
report["top_opening_cm"] = dict(across=round((max(p.x for p in top) - min(p.x for p in top)) / CM, 1),
                                front_to_back=round((max(p.y for p in top) - min(p.y for p in top)) / CM, 1))
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-boots.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
