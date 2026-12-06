"""Mulhorandi Priestess Outfit, stage 3: the sandals and ankle bands on HUM_F (objects.md rows 16-18).

Built the way the game builds its own sandals (the user, 2026-11-30: "There exist sandals in the game so don't guess at
the structure"). `HUM_F_ARM_Camp_Footwear_Sandals_A_1`, `B_1` and `C_1` [measured, extracted to
reference/game/vanilla/sandals]: each holds the sandal and a second mesh, the body's own feet, lifted so the lowest skin
is 5 mm over the floor (the bare foot's is 7 mm under it: 12 mm up) and unmoved at the feet region's top edge (z .099);
the sole runs from the floor (or 4 mm under it) to 8-10 mm up, 102-110 mm wide and 267-282 long against the foot's 89 x
249. So: the item masks `feet`, draws the feet again as a skin piece lifted LIFT onto a real sole, and the straps lie on
that lifted foot. My first sandal left the foot on the floor and hid the sole in it.

Pieces, each foot one piece: sole with a beaded rim; a toe post up through the gap between the big toe and the second; a
beaded T-strap up the instep; a beaded strap round the ankle; one wide rigid gold band above each ankle (the user's pick).
Built on her left foot (+x) and mirrored.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/create_mulhorandi_sandals.py -- [--render <absolute folder>] [--save]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from mulhorandi_lib import *  # noqa: E402,F401,F403

OUT = ROOT / "reference/game/workbench/mulhorandi-priestess-sandals.blend"
LIFT, SOLE_T = .012, .009                                         # the foot's lift and the sole's thickness [the game's sandals: 12 mm, 8-10 mm]
import meshlib as ml  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

CODE = ml.body_region_codes(body)
_store = {}


def lift(P):
    """The feet up onto the sole, fading out to nothing at the feet region's top edge (z .099), as the game's are."""
    P = P.copy()
    P[:, 2] += LIFT * (1 - ss(.060, .095, P[:, 2]))
    return P


FOOT, P0, P1, FOOT_INFO = ml.skin_piece(body, "MP_Foot", (150,), weight, reshape=lift, codes=CODE, weights=lambda P0_, W: _store.setdefault("W", W))
FOOT["part"] = "skin"
FT = BVHTree.FromPolygons([tuple(q) for q in P1], [tuple(f.vertices) for f in FOOT.data.polygons])
print(f"OUT foot piece: {FOOT_INFO['vertices']} v, {FOOT_INFO['triangles']} t, z {P1[:, 2].min():.4f}..{P1[:, 2].max():.4f} (the bare feet from {P0[:, 2].min():.4f}); join {FOOT_INFO['join']}")
WEB = (.090, .116)                                                # the gap between the big toe and the second, where the post comes up [measured from the foot's height map]
SOLE_OUT = .008                                                   # the sole wider than the foot all round [the game's: 7-10 mm a side, 9-16 at the ends]
SINK, JOIN_R = .0010, .0036                                       # a strap's middle off the skin (it presses 1 mm in: at a bead's radius and more it floated in game), and the bead where straps meet [mine]
BEAD_R, BEAD_AMP, BEAD_PITCH = .0022, .0007, .0050                # a beaded cord: mean radius, swell, and bead spacing [source: small gold beads; mine]
STRAP_Z = .097                                                    # the ankle strap's height: the top of the instep where the leg starts [measured]
BAND_UP, BAND_H, BAND_T = .065, .038, .002
BAND_OPEN = .016                                                  # the ankle band is open at the back by this, so it springs over the ankle; closed it could not pass the heel (the garment review, 2026-12-06) [mine]
BUCKLE = (.010, .012, .0012)                                      # the ankle strap's buckle: along the strap, across it, the frame's bar [mine]                        # the ankle band's middle above the ankle joint, its height and thickness [source: a wide band on the lower shin; mine]


def joint(name):
    return np.array(rig.matrix_world @ rig.data.bones[name].head_local)


def top(x, y):
    h = FT.ray_cast(Vector((x, y, .25)), Vector((0, 0, -1)), .3)[0]     # the lifted foot
    return h.z if h else 0.0


def cord(path, closed=False, sides=8, beads=True):
    """A cord along `path` (resampled every millimetre), swelling into beads."""
    path = np.array(path, float)
    if closed:
        path = np.r_[path, path[:1]]
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(seg)]
    count = max(int(round(arc[-1] / BEAD_PITCH)), 1) * 5
    s = np.linspace(0, arc[-1], count + 1)[:None if not closed else -1]
    pts = np.array([[np.interp(v, arc, path[:, k]) for k in range(3)] for v in s])
    n = len(pts)
    V, F = [], []
    for i, q in enumerate(pts):
        a, b = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)], pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        tan = (a - b) / np.linalg.norm(a - b)
        ref = np.array((0, 0, 1.0)) if abs(tan[2]) < .9 else np.array((0, 1.0, 0))
        e1 = np.cross(tan, ref)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(tan, e1)
        r = BEAD_R + (BEAD_AMP * math.cos(2 * math.pi * s[i] / BEAD_PITCH) if beads else 0)
        V += [q + r * (math.cos(2 * math.pi * k / sides) * e1 + math.sin(2 * math.pi * k / sides) * e2) for k in range(sides)]
    rings = n if closed else n - 1
    F = [(i * sides + k, ((i + 1) % n) * sides + k, ((i + 1) % n) * sides + (k + 1) % sides, i * sides + (k + 1) % sides) for i in range(rings) for k in range(sides)]
    if not closed:
        F += [tuple(range(sides))[::-1], tuple((n - 1) * sides + k for k in range(sides))]
    return V, F, [("cord", abs(2 * (i / max(n - 1, 1)) - 1) if closed else i / max(n - 1, 1), abs(2 * k / sides - 1)) for i in range(n) for k in range(sides)]


def sandal_left():
    foot = P1[(P1[:, 2] < .035 + LIFT) & (P1[:, 0] > 0)]
    cx, cy = foot[:, 0].mean(), foot[:, 1].mean()
    a = np.arctan2(foot[:, 1] - cy, foot[:, 0] - cx)
    r = np.hypot(foot[:, 0] - cx, foot[:, 1] - cy)
    rmax = np.zeros(NA)
    np.maximum.at(rmax, np.round((a % (2 * math.pi)) / (2 * math.pi) * NA).astype(int) % NA, r)
    hull = hull_radii(rmax) + SOLE_OUT
    for _ in range(10):                                           # a cut sole has no corners
        hull = np.maximum(hull_radii(rmax) + SOLE_OUT * .5, (np.roll(hull, 1) + 2 * hull + np.roll(hull, -1)) / 4)
    ring = np.array([(cx + h * math.cos(t), cy + h * math.sin(t)) for h, t in zip(hull, ANG)])
    parts = []
    # the sole: a plate on the floor, a fan top and bottom
    V = [(x, y, SOLE_T) for x, y in ring] + [(x, y, 0.0) for x, y in ring] + [(cx, cy, SOLE_T), (cx, cy, 0.0)]
    F = [(i, (i + 1) % NA, 2 * NA) for i in range(NA)] + [(NA + (i + 1) % NA, NA + i, 2 * NA + 1) for i in range(NA)]
    F += [(i, NA + i, NA + (i + 1) % NA, (i + 1) % NA) for i in range(NA)]
    x0, y0, w_, l_ = ring[:, 0].min(), ring[:, 1].min(), np.ptp(ring[:, 0]), np.ptp(ring[:, 1])
    parts.append((V, F, [("sole", (q[0] - x0) / w_, (q[1] - y0) / l_) for q in V]))
    parts.append(cord([(x, y, SOLE_T) for x, y in ring], closed=True))                              # the beaded rim, round the sole's top edge
    # the post, the T-strap up the instep, the ankle strap
    web_z = top(*WEB)
    start = np.array((WEB[0], WEB[1], web_z + SINK))
    parts.append(cord([(WEB[0], WEB[1] + .004, SOLE_T - .002), (WEB[0], WEB[1] + .002, SOLE_T + (web_z - SOLE_T) * .6), tuple(start)], beads=False))
    ankle, knee = joint("Ankle_L"), joint("Knee_L")
    axis = (ankle - knee) / np.linalg.norm(ankle - knee)
    centre = ankle + axis * ((STRAP_Z - ankle[2]) / axis[2])       # the leg's axis at the strap's height
    e1 = np.cross(axis, (0, 1, 0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    rr = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = math.cos(t) * e1 + math.sin(t) * e2
        h = BT.ray_cast(Vector(centre), Vector(d), .12)[0]
        rr[i] = np.linalg.norm(np.array(h) - centre) if h else 0
    rr = hull_radii(rr) + SINK
    strap = np.array([centre + r_ * (math.cos(t) * e1 + math.sin(t) * e2) for r_, t in zip(rr, ANG)])
    parts.append(cord(strap, closed=True))
    front = strap[np.argmax(strap[:, 1])]                         # where the T-strap meets it, at the front of the ankle
    tee = []
    for f in np.linspace(0, 1, 40):
        x, y = start[0] + (front[0] - start[0]) * f, start[1] + (front[1] - start[1]) * f
        tee.append((x, y, top(x, y) + SINK))                         # on the instep all the way
    tee[-1] = tuple(front)
    parts.append(cord(tee))
    # The straps are one sandal, tied to the sole (the user, 1.0.0.6 in game: the pieces "aren't connected and look like
    # they are sitting on top of the foot"): a side strap from the sole's rim up to the ankle strap on each side of the heel,
    # and a bead at every place two straps meet.
    joins = [start, front]
    for pick in (np.argmax, np.argmin):
        s_pt = strap[pick(strap[:, 0])]
        r_xy = ring[np.argmin(np.hypot(ring[:, 0] - s_pt[0], ring[:, 1] - (s_pt[1] - .012)))]
        r_pt = np.array((r_xy[0], r_xy[1], SOLE_T))
        side = []
        for f in np.linspace(0, 1, 14):
            q = r_pt + (s_pt - r_pt) * f
            c_, n_, *_ = FT.find_nearest(Vector(q))
            if (Vector(q) - c_).dot(n_) < SINK:
                q = np.array(c_) + np.array(n_) * SINK
            side.append(q)
        side[0], side[-1] = r_pt, s_pt
        parts.append(cord(side))
        joins += [r_pt, s_pt]
    for j_ in joins:                                              # a bead where straps meet
        lat, lon = 5, 8
        bv = [j_ + JOIN_R * np.array((math.sin(math.pi * a / lat) * math.cos(2 * math.pi * b / lon), math.sin(math.pi * a / lat) * math.sin(2 * math.pi * b / lon), math.cos(math.pi * a / lat)))
              for a in range(lat + 1) for b in range(lon)]
        bf = [(a * lon + b, (a + 1) * lon + b, (a + 1) * lon + (b + 1) % lon, a * lon + (b + 1) % lon) for a in range(lat) for b in range(lon)]
        parts.append((bv, bf, [("gold", (b + .5) / lon, a / lat) for a in range(lat + 1) for b in range(lon)]))
    # The ankle strap closes with a buckle on the outside of the ankle, halfway between the T-strap and the side strap (the
    # garment review, 2026-12-06: a closed strap with nothing to open it): a gold frame standing on the strap, its bars
    # BUCKLE[2] thick, and the prong across it.
    k_out = int(np.argmax(strap[:, 0] + strap[:, 1]))            # front and outside: x is her outside on the left foot (mirrored for the right)
    bq = strap[k_out]
    bt = strap[(k_out + 1) % NA] - strap[k_out - 1]
    bt /= np.linalg.norm(bt)
    bn = bq - centre
    bn -= axis * (bn @ axis)
    bn /= np.linalg.norm(bn)
    bu = np.cross(bt, bn)
    lift = bq + bn * (BEAD_R + BEAD_AMP + BUCKLE[2])              # standing on the strap's beads
    hl, hw, bar = BUCKLE[0] / 2, BUCKLE[1] / 2, BUCKLE[2]

    def gbox(c0, a0, a1, a2):
        bv = [c0 + sx_ * a0 + sy_ * a1 + sz_ * a2 for sx_ in (-1, 1) for sy_ in (-1, 1) for sz_ in (-1, 1)]
        bf = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return (bv, bf, [("gold", .5 + .5 * sx_, .5 + .5 * sy_) for sx_ in (-1, 1) for sy_ in (-1, 1) for sz_ in (-1, 1)])
    for sgn in (-1, 1):
        parts.append(gbox(lift + bt * sgn * (hl - bar / 2), bt * bar / 2, bu * hw, bn * bar / 2))                 # the frame's two bars across the strap
        parts.append(gbox(lift + bu * sgn * (hw - bar / 2), bt * (hl - bar), bu * bar / 2, bn * bar / 2))       # and its two along it
    parts.append(gbox(lift + bn * bar * .6, bt * (hl - bar / 2), bu * bar * .35, bn * bar * .35))              # the prong
    # the ankle band: one rigid outline for its whole height
    c = ankle - axis * BAND_UP
    secs = []
    for t_ in (-BAND_H / 2, 0, BAND_H / 2):
        r_ = np.zeros(NA)
        for i, t in enumerate(ANG):
            d = math.cos(t) * e1 + math.sin(t) * e2
            h = BT.ray_cast(Vector(c + axis * t_), Vector(d), .12)[0]
            r_[i] = np.linalg.norm(np.array(h) - (c + axis * t_)) if h else 0
        secs.append(hull_radii(r_))
    rb = hull_radii(np.max(secs, axis=0))
    back = math.pi / 2                                            # e2 runs to the back of the leg (e1 x, e2 -y) [the axis points down]
    half_open = BAND_OPEN / 2 / rb.mean()
    cols_ = [i for i in range(0, NA, 2) if abs((ANG[i] - back + math.pi) % (2 * math.pi) - math.pi) > half_open]
    k0 = next(j for j in range(len(cols_)) if (cols_[j] - cols_[j - 1]) % NA > 2)
    cols_ = cols_[k0:] + cols_[:k0]                               # from one side of the opening round to the other
    hs = np.linspace(-BAND_H / 2, BAND_H / 2, 5)
    V = [c + axis * h + (math.cos(ANG[i]) * e1 + math.sin(ANG[i]) * e2) * (rb[i] + off) for off in (BAND_T + .0005, .0005) for h in hs for i in cols_]
    n, m = len(cols_), len(hs)
    b = n * m
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]
    F += [(b + j * n + i, b + (j + 1) * n + i, b + (j + 1) * n + i + 1, b + j * n + i + 1) for j in range(m - 1) for i in range(n - 1)]
    F += [(e * n + i, b + e * n + i, b + e * n + i + 1, e * n + i + 1) for e in (0, m - 1) for i in range(n - 1)]
    F += [(j * n + i, (j + 1) * n + i, b + (j + 1) * n + i, b + j * n + i) for j in range(m - 1) for i in (0, n - 1)]     # its ends at the opening, closed
    band = (V, F, [("sband", i / NA, j / (m - 1)) for off in (0, 1) for j in range(m) for i in cols_])
    print(f"OUT sandal: sole {1000 * np.ptp(ring[:, 0]):.0f} x {1000 * np.ptp(ring[:, 1]):.0f} mm (the foot {1000 * np.ptp(foot[:, 0]):.0f} x {1000 * np.ptp(foot[:, 1]):.0f}); the post at {WEB}, web height {1000 * web_z:.0f} mm; "
          f"ankle strap at z {STRAP_Z}, {2000 * rr.mean():.0f} mm across; ankle band z {(c - axis * BAND_H / 2)[2]:.3f}..{(c + axis * BAND_H / 2)[2]:.3f}, {2000 * rb.mean():.0f} mm across")
    return parts, band, c


def build(name, side):
    parts, band, band_c = SANDAL
    sx = 1 if side == "L" else -1
    V, F, T = [], [], []
    for pv, pf, pt_ in parts + [band]:
        T += pt_
        b = len(V)
        V += [np.array((sx * q[0], q[1], q[2])) for q in pv]
        F += [tuple(b + i for i in (f if sx > 0 else f[::-1])) for f in pf]
    soft = sum(len(pv) for pv, _, _ in parts)
    o = mesh(name, V, F)
    set_uv(o, T, SISL)
    for p_ in o.data.polygons:
        p_.use_smooth = len(p_.vertices) == 4
    P = co(o)
    sel = P1[:, 0] * sx > 0                                       # the lifted foot's own places and weights
    Q, Wq = P1[sel], np.asarray(_store["W"])[sel]
    W = np.zeros((len(P), len(GROUPS)))
    for i, q in enumerate(P[:soft]):
        d = np.linalg.norm(Q - q, axis=1)
        g = np.exp(-((d - d.min()) / .012) ** 2 / 2)
        W[i] = g @ Wq / g.sum()
    bc = np.array((sx * band_c[0], band_c[1], band_c[2]))
    near_ = np.linalg.norm(BV - bc, axis=1) < .05
    wb = BW[near_].mean(0)
    wb[wb < .05] = 0
    wb[[j for j, g in enumerate(GROUPS) if g.startswith(("Ankle", "Toes"))]] = 0       # the band rides the shin, not the foot (the cuffs' lesson: a share of the hand's bone cut them into the wrist)
    W[soft:] = wb / wb.sum()
    weight(o, W)
    o["part"] = "sandal"
    def to_foot(q):
        if q[2] > .10:
            return to_skin(q)
        c_, n_, *_ = FT.find_nearest(Vector(q))
        return (Vector(q) - c_).dot(n_)
    up = P[P[:, 2] > SOLE_T + .004]
    deep = np.array([to_foot(q) for q in up])
    worst = up[deep.argmin()]
    used = sorted({GROUPS[j] for j in np.flatnonzero(W.max(0) > .05)})
    print(f"OUT {name}: {len(P)} v, {len(F)} faces; above the sole, to the lifted foot {1000 * deep.min():.1f} mm at the nearest, under 0: {int((deep < 0).sum())} (deepest at {np.round(worst, 3)}); bones {used}")
    return o


SANDAL = sandal_left()
SANDALS = [build("MP_Sandal_" + s_, s_) for s_ in "LR"]
if "--save" in ARGS:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
    print("OUT saved", OUT)

if RENDER:
    RENDER.mkdir(parents=True, exist_ok=True)
    for ob, c in ((body, (.72, .5, .4)), (FOOT, (.72, .5, .4)), *((s_, (.80, .63, .25)) for s_ in SANDALS)):
        ob.data.materials.clear()
        m = bpy.data.materials.new(ob.name)
        m.diffuse_color = (*c, 1)
        ob.data.materials.append(m)
        for p in ob.data.polygons:
            p.material_index = 0
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling = "STUDIO", "MATERIAL", True, False
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    scene.render.resolution_x, scene.render.resolution_y = 620, 520
    for o in scene.objects:
        o.hide_render = o not in (body, FOOT, *SANDALS)
    for v, (d, target, scale) in dict(front=((0, 1, .25), (0, 0, .10), .42), q=((.8, .7, .5), (.10, .02, .08), .36), outer=((1, 0, .15), (.10, .02, .09), .36),
                                      inner=((-1, .2, .2), (.10, .02, .09), .36), back=((0, -1, .2), (0, 0, .10), .42), above=((.1, .2, 1), (.10, .03, .05), .34)).items():
        cam.data.ortho_scale = scale
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDER / f"sandal_{v}.png")
        bpy.ops.render.render(write_still=True)
