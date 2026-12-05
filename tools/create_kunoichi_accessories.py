"""Kunoichi Outfit, stage 3: the Fan and Headband item (Underwear slot): the war fan, the cord that holds it, and the
headband with its knot and tails (HUM_F).

The objects (projects/kunoichi/reference/pack/objects.md, #13-#15):
- The fan is a closed folding fan: a solid tapering from its pivot to its top edge, its guards rounded. It stands
  upright at the back's centre (the only place the hands leave clear, objects.md "Fan placement"), its front face on a
  straight line that touches, from behind, whatever lies behind it there (the skirt, its channel and sash, the bare back).
  Ribs, leaves, rivet and binding are painted.
- The hip cord holds it: a white cord round the hips just over the skirt's channels' top, following it (since 1.0.0.14
  it rises with the back channel to the centre back) and straight across the open hips (since the skirt was redone,
  2026-12-05; over the first skirt it ran above its belt cord and rose over the belt's bow at the front). Pulled taut, it is the convex hull of what it lies on, so it runs straight across
  the fan's back.
- The headband is the Aerobics headband's method (passed in game on 31 heads): its inner face off the median head and
  out of the way of the largest. At the back, a knot, and two ribbon tails that hang from it: plumb where nothing is
  behind them, lying on the neck, the top's strap and bow and the back below that; they spread apart and end in a
  slanting point.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_accessories.py -- [--save]

Numbers: [pack] the painted views (pack cm above the sole; W() gives world metres), [example] a piece that passed in
game, [mine] my choice. Blender axes: +x her left, +y front, z up.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import kunoichi_lib as kl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
COLL, MAT = "KN_Accessories", "KN_Accessories"


def W(z_cm):
    return z_cm / 100 - kl.SOLE


# --- numbers ------------------------------------------------------------------------------------------------------------
FAN_BOT, FAN_TOP = W(98.0), W(120.0)            # [pack: 98.5-122.5; top lowered under the top's back tassels]
FAN_W, FAN_T = (.032, .060), .020               # width at the pivot and the top edge, thickness [pack: 3.3 and 6 cm; side view]
FAN_OFF = .002                                  # the fan's front face off what it rests on [mine]
CORD_R = .0025                                  # hip cord [mine; pack: the skirt's belt cords look alike, a little thinner]
CORD_CLEAR = .0025                              # the hip cord off the hull of what it lies on [mine]: at .0008 it met her right open
                                                # hip in the landing, pick-up and inspect (114/152/176 pairs) once the channels' ends lay closer
CORD_ABOVE = .0015                              # the hip cord's underside over the skirt's channels [mine]; .012 over the first skirt's belt line, .028 over its bow
BELT_FRONT, BELT_BACK, BELT_SIDE, SIDE_X = 1.073 - kl.SOLE, 1.092 - kl.SOLE, 1.115 - kl.SOLE, .185   # as tools/create_kunoichi_skirt.py
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
CIRC = ROOT / "reference/game/workbench/build-aerobics-sweatbands/vanilla/HUM_F_CLT_Headwear_Circlet_Leather_A.gltf"
FRONT, SIDES, BACK = 1.768, 1.755, 1.722        # the headband's middle line [example: Aerobics headband, passed in game]
HB_W, HB_T = .030, .003                         # [pack: about 3 cm; mine: folded cloth]
GAP, MARGIN = .0015, .0012                      # off the median head; the largest head this far under the outer face [example, mine]
N_HEAD = 96
KNOT_R = .018                                   # the knot's half width [pack: back view, about 3.5-4 cm across]
TAIL_W, TAIL_T = (.026, .046), .0012            # tail width at the knot and the end, thickness [pack: back view]
TAIL_SPREAD = (.0135, .036, .055)                # the tails' middle off the centre: at the knot, at the nape, at the end [pack]
TAIL_END, TAIL_CUT = W(142.0), .035             # the lower point, and how far up the slanting edge starts [pack: 141-143]
TAIL_GAP = .0015                                # off what it lies on [mine]

# --- the scene ----------------------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()


def tree_of(names, extra=()):
    V, F = [], []
    for n in names:
        if n in bpy.data.objects:
            v, f = ml.world_mesh(bpy.data.objects[n], True)
            base = len(V)
            V += [Vector(q) for q in v]
            F += [tuple(i + base for i in t) for t in f]
    for v, f in extra:
        base = len(V)
        V += [Vector(q) for q in v]
        F += [(int(t[0]) + base, int(t[k]) + base, int(t[k + 1]) + base) for t in f for k in range(1, len(t) - 1)]
    return BVHTree.FromPolygons(V, F, all_triangles=True)


BT = tree_of([body.name])


def belt_z(x, y):
    t = min(abs(x) / SIDE_X, 1.0)
    return (BELT_FRONT if y >= 0 else BELT_BACK) * (1 - t) + BELT_SIDE * t


def backmost(tree, x, z, reach=.5):
    """The y of the backmost surface at (x, z), from a ray coming in from behind; None where nothing is there."""
    h = tree.ray_cast(Vector((x, -reach, z)), Vector((0, 1, 0)), reach * 2)
    return h[0].y if h[0] is not None else None


# --- the fan ------------------------------------------------------------------------------------------------------------
BEHIND = tree_of([body.name, "KN_Skirt", "KN_Sash"])
zz = np.linspace(FAN_BOT, FAN_TOP, 45)


def fan_w(z):
    return FAN_W[0] + (FAN_W[1] - FAN_W[0]) * (z - FAN_BOT) / (FAN_TOP - FAN_BOT)


prof = np.array([min(backmost(BEHIND, x, z) for x in np.linspace(-fan_w(z) / 2, fan_w(z) / 2, 9)) - FAN_OFF for z in zz])
best = None
for i in range(len(zz)):
    for j in range(i + 1, len(zz)):
        slope = (prof[j] - prof[i]) / (zz[j] - zz[i])
        line = prof[i] + slope * (zz - zz[i])
        if np.all(line <= prof + 1e-7):
            gap = float(np.mean(prof - line))
            if best is None or gap < best[0]:
                best = (gap, slope, prof[i] - slope * zz[i])
gap, slope, y0 = best


def fan_y(z):
    return y0 + slope * z


def fan():
    """A loft of stadium sections (meshlib.stadium: width across, thickness back from the front face), the pivot end
    rounded in the width and the top edge flat."""
    rows = []
    R = FAN_W[0] / 2
    for z in np.r_[FAN_BOT + R * (1 - np.cos(np.linspace(.25, math.pi / 2, 8)))[:-1], np.linspace(FAN_BOT + R, FAN_TOP, 36)]:
        w = fan_w(z)
        if z < FAN_BOT + R:
            w *= math.sqrt(max(1 - ((FAN_BOT + R - z) / R) ** 2, 0))
        t = min(FAN_T, w * .98)
        rows.append([Vector((h, fan_y(z) - d * (FAN_T / t if t < FAN_T else 1) * (t / FAN_T), z)) for d, h in ml.stadium(w, t, 8, 4)])
    return ml.outward(ml.strip_part(rows, tag=7))


FAN = fan()
print(f"OUT fan: pack {100 * (FAN_BOT + kl.SOLE):.1f}-{100 * (FAN_TOP + kl.SOLE):.1f}, leaning {math.degrees(math.atan(-slope)):.1f} deg "
      f"from upright (top {'back' if slope < 0 else 'in'}); front face off what it rests on: mean {1000 * (gap + FAN_OFF):.0f} mm, "
      f"most {1000 * float(np.max(prof - fan_y(zz)) + FAN_OFF):.0f} mm")

# --- the hip cord -------------------------------------------------------------------------------------------------------
sec = ml.BodySections(body).section(1.10, xlim=.12)
CYH = float((sec[:, 1].min() + sec[:, 1].max()) / 2)
fan_ob_part = FAN
ON = tree_of([body.name, "KN_Skirt", "KN_Sash"], extra=[([tuple(v) for v in FAN.verts], [f for f in FAN.faces])])
NA = 360
ANG = 2 * np.pi * np.arange(NA) / NA
# Since the skirt was redone (2026-12-05): level, just above the channels' top fold (the first skirt's belt rose to its
# sides and had a bow at the front, which the cord rose over). The channels' top: the highest point of KN_Skirt's
# channel faces.
_sk = bpy.data.objects["KN_Skirt"]
_rg = [0] * len(_sk.data.polygons)
_sk.data.attributes["KN_Region"].data.foreach_get("value", _rg)
_chv = np.array(sorted({i for p_, t_ in zip(_sk.data.polygons, _rg) if t_ == 2 for i in p_.vertices}))
_CH = np.array([tuple(_sk.matrix_world @ _sk.data.vertices[i].co) for i in _chv])
CH_TOP = float(_CH[:, 2].max())
# Since 1.0.0.14 the back channel rises 30 mm to the centre back (tools/kunoichi_md_skirt.py BACK_RISE): the cord follows
# the channels' top at each angle, and runs straight (in height) across the open hips between them.
_a = np.arctan2(_CH[:, 1] - CYH, _CH[:, 0]) % (2 * np.pi)
_bin = np.floor(_a / (2 * np.pi) * NA).astype(int) % NA
_top = np.full(NA, np.nan)
for k in range(NA):
    if (_bin == k).any():
        _top[k] = _CH[_bin == k, 2].max()
_top = np.array([np.nanmax(np.take(_top, range(k - 3, k + 4), mode="wrap")) if not np.isnan(_top[k]) else np.nan
                 for k in range(NA)])        # 1-degree bins catch only the lower rows here and there: the top over +-3
_have = np.flatnonzero(~np.isnan(_top))
_top = np.interp(np.arange(NA), np.concatenate([_have - NA, _have, _have + NA]), np.tile(_top[_have], 3))
_k = np.exp(-.5 * (np.arange(-6, 7) / 3) ** 2)
_top = np.convolve(np.concatenate([_top[-6:], _top, _top[:6]]), _k / _k.sum(), mode="valid")
ZC = _top + CORD_R + CORD_ABOVE
print(f"OUT hip cord: the channels' top at pack {100 * (_top.min() + kl.SOLE):.1f}-{100 * (CH_TOP + kl.SOLE):.1f} cm")
floor = np.zeros(NA)
for k, a in enumerate(ANG):
    d = Vector((math.cos(a), math.sin(a), 0))
    best_r = 0.0
    for dz in (-CORD_R, 0, CORD_R):                      # clear of what is under its whole height
        c = Vector((0, CYH, ZC[k] + dz))
        h = ON.ray_cast(c + d * .26, -d, .26)
        if h[0] is not None:
            best_r = max(best_r, .26 - h[3])
    floor[k] = best_r + CORD_R + CORD_CLEAR
R_CORD = ml.hull_radii(floor, ANG)
path = [Vector((r * math.cos(a), CYH + r * math.sin(a), z)) for r, a, z in zip(R_CORD, ANG, ZC)]
CORD = kl.ring_cord(path, CORD_R, sides=8, tag=8)
print(f"OUT hip cord: z {100 * (ZC.min() + kl.SOLE):.1f}-{100 * (ZC.max() + kl.SOLE):.1f} pack, {sum((path[i] - path[i - 1]).length for i in range(NA)):.2f} m round")

# --- the headband ---------------------------------------------------------------------------------------------------------
A = (SIDES + (FRONT + BACK) / 2) / 2
B = (FRONT - BACK) / 2
C = (FRONT + BACK) / 2 - A
heads = sorted(HEADS.glob("*_F_NKD_Head_*.gltf"))
circ = ml.gltf_mesh(CIRC, ("_Mesh",))[0]
centre = np.array([(circ[:, 0].min() + circ[:, 0].max()) / 2, (circ[:, 1].min() + circ[:, 1].max()) / 2])
eye = ml.gltf_mesh(heads[0], ("_Eyes_Mesh",))[0]
FACE = np.sign(eye[:, 1].mean() - centre[1])
thetas = math.pi + np.arange(N_HEAD) * 2 * math.pi / N_HEAD    # i = 0 at the back
H = np.linspace(-HB_W / 2, HB_W / 2, 15)


def zc(t):
    return A + B * math.cos(t) + C * math.cos(2 * t)


head_meshes = [ml.gltf_mesh(p, ("_Mesh", "_Scalp_Mesh")) for p in heads]


def skull_field(V, T):
    tree = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in t) for t in T], all_triangles=True)
    f = np.full((N_HEAD, len(H)), np.nan)
    for i, t in enumerate(thetas):
        d = Vector((math.sin(t), FACE * math.cos(t), 0.0))
        for j, h in enumerate(H):
            hit = tree.ray_cast(Vector((centre[0], centre[1], zc(t) + h)) + d * .2, -d, .2)
            if hit[0] is not None:
                f[i, j] = .2 - hit[3]
    return ml.fill_periodic(f)


fields = np.array([skull_field(V, T) for V, T in head_meshes])
E_max, E_med = fields.max(0), np.median(fields, 0)
R_in = ml.fit_above(np.maximum(E_med + GAP, E_max - (HB_T - MARGIN)))
hb_prof = ml.stadium(HB_W, HB_T, 6, 3)
grid = []
for i, t in enumerate(thetas):
    dr = np.array([math.sin(t), FACE * math.cos(t)])
    row = []
    for d, h in hb_prof:
        xy = centre + dr * (np.interp(h, H, R_in[i]) + d)
        row.append((xy[0], xy[1], zc(t) + h))
    grid.append(row)
HEADBAND = ml.outward(ml.ring_part(grid, tag=9))
under = (R_in + HB_T - fields).min(axis=(1, 2))
print(f"OUT headband: inner face {1000 * float((R_in - E_med).min()):.1f}-{1000 * float((R_in - E_med).max()):.1f} mm off the median head; "
      f"the largest head {1000 * float(under.min()):.1f} mm under the outer face at the least ({len(heads)} heads)")

# the knot: a flattened ball on the band's outer face at the back
back_dir = Vector((math.sin(math.pi), FACE * math.cos(math.pi), 0)).normalized()
r_back = float(np.interp(0, H, R_in[0])) + HB_T
KNOT_C = Vector((centre[0], centre[1], zc(math.pi))) + back_dir * (r_back + KNOT_R * .55)
kn = ml.sphere(Vector((0, 0, 0)), 1.0, n=18, m=12, tag=9)
for v in kn.verts:
    v[:] = (KNOT_C.x + v.x * KNOT_R, KNOT_C.y + v.y * KNOT_R * .62, KNOT_C.z + v.z * KNOT_R * .8)
HEADBAND.extend(kn)

# the tails: hang from the knot, lying on whatever is behind them
NECK = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
nz = [z for z in NECK.Z]
NAZ = 72
NV = [NECK.point(z, 360 * k / NAZ, NECK.rad_at(z, 360 * k / NAZ)) for z in nz for k in range(NAZ)]
NF = [(i * NAZ + k, i * NAZ + (k + 1) % NAZ, (i + 1) * NAZ + (k + 1) % NAZ) for i in range(len(nz) - 1) for k in range(NAZ)]
NF += [(i * NAZ + k, (i + 1) * NAZ + (k + 1) % NAZ, (i + 1) * NAZ + k) for i in range(len(nz) - 1) for k in range(NAZ)]
LIE = tree_of([body.name, "KN_TopBands", "KN_TopBow", "KN_TopCords", "KN_Top"],
              extra=[(V, T) for V, T in head_meshes] + [([tuple(v) for v in NV], NF)])


def tail(s):
    zs = np.linspace(KNOT_C.z - KNOT_R * .3, TAIL_END, 110)
    t = (KNOT_C.z - zs) / (KNOT_C.z - zs[-1])
    z_nape = W(157.0)
    tn = (KNOT_C.z - z_nape) / (KNOT_C.z - zs[-1])
    xs = s * np.interp(t, [0, tn, 1], TAIL_SPREAD)
    ws = TAIL_W[0] + (TAIL_W[1] - TAIL_W[0]) * ml.smoothstep_array(0, .5, t)
    plumb = KNOT_C.y - KNOT_R * .2
    floor = []
    for x, z, w in zip(xs, zs, ws):
        ys = [backmost(LIE, xx, z) for xx in np.linspace(x - w / 2, x + w / 2, 7)]
        ys = [y for y in ys if y is not None]
        floor.append((min(ys) if ys else plumb) - TAIL_GAP - TAIL_T)
    floor = np.array(floor)
    y = np.minimum(plumb, floor)
    for _ in range(40):                                   # a ribbon doesn't kink: smooth, never inside what it lies on
        y = np.minimum(np.convolve(np.r_[y[0], y, y[-1]], [.25, .5, .25], "valid"), np.minimum(plumb, floor))
    y = np.minimum(y, floor)
    pts = [Vector((x, yy, z)) for x, yy, z in zip(xs, y, zs)]
    pts = [KNOT_C + Vector((s * .002, 0, 0))] + pts
    rows = []
    for i, c in enumerate(pts):
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = Vector((0, -1, 0))
        out = (out - tg * out.dot(tg)).normalized()
        side = tg.cross(out).normalized()
        w = ws[max(i - 1, 0)]
        # the slanting point: over the last TAIL_CUT the ribbon narrows from its inner edge, so its outer edge runs on
        # to the lowest point (each section stays a whole section: no cut ends to fold)
        f = min(max((TAIL_END + TAIL_CUT - c.z) / TAIL_CUT, 0.0), 1.0)
        we = max(w * (1 - .93 * f), TAIL_T * 1.5)
        shift = (w - we) / 2 * (1 if side.x * s > 0 else -1)
        rows.append([c + out * (d - TAIL_T) + side * (h + shift) for d, h in ml.stadium(we, TAIL_T, 6, 2)])
    out_rows = rows
    return ml.outward(ml.strip_part(out_rows, tag=10)), floor, y


TAILS = ml.Part()
for s in (1, -1):
    p, fl, yy = tail(s)
    TAILS.extend(p)
    print(f"OUT tail {'left' if s > 0 else 'right'}: hangs free of what is behind it by up to {1000 * float((fl - yy).max()):.0f} mm, "
          f"lies on it (within 1 mm) over {100 * float(np.mean((fl - yy) < .001)):.0f}% of its length")

# --- objects and checks -----------------------------------------------------------------------------------------------------
objs = {}
for name, part in (("KN_Fan", FAN), ("KN_FanCord", CORD), ("KN_Headband", HEADBAND), ("KN_HeadbandTails", TAILS)):
    ml.tidy(part)
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    objs[name] = o
    print(f"OUT {name}: {len(part.verts)} v, {tris} tris")
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
others = [n for n in ("KN_Skirt", "KN_Sash", "KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords") if n in bpy.data.objects]
for n in others:
    meshes[n] = ml.world_mesh(bpy.data.objects[n], True)
own, pairs = ml.crossings(meshes, against=None)
print(f"OUT crossings: self { {k: v for k, v in own.items() if k in objs} }; between "
      f"{ {k: v for k, v in pairs.items() if k[0] in objs or k[1] in objs} }")
for n in ("KN_Fan", "KN_FanCord"):
    off = ml.skin_offsets([objs[n].matrix_world @ v.co for v in objs[n].data.vertices], BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, under {int((off < 0).sum())}")
HT = [BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in t) for t in T], all_triangles=True) for V, T in head_meshes]
for n in ("KN_Headband", "KN_HeadbandTails"):
    V = [objs[n].matrix_world @ v.co for v in objs[n].data.vertices]
    worst = []
    for t in HT:
        inside = 0
        for v in V[::3]:
            q, nrm, *_ = t.find_nearest(v)
            if q is not None and (v - q).dot(nrm) < 0 and (v - q).length < .02:
                inside += 1
        worst.append(inside)
    print(f"OUT {n}: vertices inside a head (every 3rd checked): most {max(worst)} ({heads[int(np.argmax(worst))].stem})")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
