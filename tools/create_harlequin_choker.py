"""Harlequin Outfit, stage 3d: the Motley's gold choker with its ring and diamond pendant (HUM_F).

The body mesh stops at the base of the neck; the neck above belongs to the head. So the band is fitted to the largest
of the 31 heads' necks joined with the body, read from the field the Sock Hop scarf uses
(reference/game/workbench/build-sock-hop-scarf/neck.npz, tools/measure_sock_hop_neck.py; that scarf's band passed in
game at the same GAP). A separate rigid thing: a flat band of one width, level, closed round the neck.

Sizes [measured on the painted front, 1.3 px/mm, unless marked]: band 14 mm tall, its middle at z 1.575; a 4 mm ring
under its front; a diamond 13 x 18 mm hanging from the ring. Thickness 1.8 mm, the clasp and the pendant's depth: mine.

Object: HQ_Choker (collection HQ_Motley, material HQ_Motley, HQ_Region 12 band, 13 ring, pendant and clasp).

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/create_harlequin_choker.py -- [--save]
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = 0.001
BAND_Z = float(OPT.get("band-z", 1.574))
BAND_H, BAND_T, GAP = 18.0 * MM, 1.8 * MM, 1.5 * MM
BEVEL = 0.5 * MM
RING_R, RING_WIRE = 5.0 * MM, 1.0 * MM
LINK = 14.0 * MM                # from the ring down to the diamond's tip [source: about 23 mm from band to diamond]
GEM_OFF = 2.0 * MM              # the diamond's back off the largest neck and the chest [mine]
GEM_W, GEM_H, GEM_T = 27.0 * MM, 30.0 * MM, 5.0 * MM
CLASP_W, CLASP_H, CLASP_T = 9.0 * MM, 11.0 * MM, 1.2 * MM

nk = np.load(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
Z, AZ, CY = nk["Z"], nk["AZ"].astype(float), nk["cy"]
print("OUT neck field z", round(float(Z[0]), 3), round(float(Z[-1]), 3), "azimuth step", float(AZ[1] - AZ[0]), nk["r"].shape)
assert Z[0] <= BAND_Z - BAND_H and Z[-1] >= BAND_Z + BAND_H, f"the neck field covers z {Z[0]:.3f}-{Z[-1]:.3f}"


def neck_field():
    """Largest neck radius over the heads, along each height's convex hull, smoothed above itself: [ia, iz]."""
    env = np.nanmax(nk["r"], axis=0).T.copy()
    for j in range(env.shape[1]):
        col = env[:, j]
        good = ~np.isnan(col)
        env[:, j] = np.interp(np.arange(len(col)), np.flatnonzero(good), col[good], period=len(col))
    rad = np.radians(AZ)
    hull = np.zeros_like(env)
    for j in range(env.shape[1]):
        pts = [(r * math.sin(a), r * math.cos(a)) for r, a in zip(env[:, j], rad)]
        poly = ml.hull2d(pts)
        hull[:, j] = [ml.ray_poly((0.0, 0.0), (math.sin(a), math.cos(a)), poly) for a in rad]
    f = hull.copy()
    for _ in range(16):
        g = f.copy()
        for _ in range(2):
            g = (np.roll(g, 1, 0) + g + np.roll(g, -1, 0)) / 3
        h = g.copy()
        h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
        f = np.maximum(h, hull)
    return f


RF = neck_field()
STEP = float(AZ[1] - AZ[0])


def rad_at(z, a_deg):
    fa = (a_deg % 360.0) / STEP
    ia = int(math.floor(fa))
    ta = fa - ia
    fz = min(max((z - Z[0]) / (Z[1] - Z[0]), 0.0), len(Z) - 1.001)
    iz = int(math.floor(fz))
    tz = fz - iz
    a0, a1 = ia % len(AZ), (ia + 1) % len(AZ)
    return float((RF[a0, iz] * (1 - ta) + RF[a1, iz] * ta) * (1 - tz) + (RF[a0, iz + 1] * (1 - ta) + RF[a1, iz + 1] * ta) * tz)


def cy_at(z):
    return float(np.interp(z, Z, CY))


CY0 = cy_at(BAND_Z)


def at_az(z, a_deg, rho):
    a = math.radians(a_deg)
    return Vector((rho * math.sin(a), CY0 + rho * math.cos(a), z))


def band_line(a):
    """The band's inner face at azimuth a: a straight line from its lower edge to its upper edge that leans with the
    neck, GAP off the largest neck at every height between (a level, upright band stood 12 mm off the throat of a
    smaller neck: the neck leans forward as it rises). Returns (radius at the lower edge, at the upper edge), about
    the neck's own centre at each height."""
    z0, z1 = BAND_Z - BAND_H / 2, BAND_Z + BAND_H / 2
    r0, r1 = rad_at(z0, a) + GAP, rad_at(z1, a) + GAP
    short = max(rad_at(z, a) + GAP - (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) for z in np.linspace(z0, z1, 9))
    return r0 + max(short, 0.0), r1 + max(short, 0.0)


N = 144
lines = np.array([band_line(360.0 * i / N) for i in range(N)])
for _ in range(3):                                         # round the outline a little, never inside the neck
    lines = np.maximum(lines, (np.roll(lines, 1, 0) + lines + np.roll(lines, -1, 0)) / 3)
rhos = lines.mean(axis=1)
h2, t = BAND_H / 2, BAND_T


def at_band(i, d, dz):
    """A point of the band's section: d out from its inner face, dz above its middle."""
    f = (dz + h2) / BAND_H
    a = math.radians(360.0 * i / N)
    rho = lines[i][0] * (1 - f) + lines[i][1] * f + d
    return Vector((rho * math.sin(a), cy_at(BAND_Z + dz) + rho * math.cos(a), BAND_Z + dz))


sec = [(0.0, -h2 + BEVEL), (BEVEL, -h2), (t - BEVEL, -h2), (t, -h2 + BEVEL), (t, h2 - BEVEL), (t - BEVEL, h2),
       (BEVEL, h2), (0.0, h2 - BEVEL)]
grid = [[tuple(at_band(i, d, dz)) for d, dz in sec] for i in range(N)]
part = ml.outward(ml.ring_part(grid, 12))


def solid(vs, fs, o, r, u, n, tag):
    """A small closed solid from local (right, up, out) points, its faces turned outward from its middle."""
    p = ml.Part()
    pts = [o + r * v[0] + u * v[1] + n * v[2] for v in vs]
    cen = sum(pts, Vector()) / len(pts)
    faces = []
    for f in fs:
        q = list(f)
        c_ = sum((pts[i] for i in q), Vector()) / len(q)
        if ml.newell(pts, q).dot(c_ - cen) < 0:
            q.reverse()
        faces.append(tuple(q))
    p.add(pts, faces, [tag] * len(faces))
    return p


R, U, Nn = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))
front_o = at_band(0, BAND_T, -h2)
# the ring under the band's lower edge, hanging in the frontal plane just in front of the band
ring_c = front_o + U * (-RING_R - RING_WIRE - 0.2 * MM) + Nn * (-BAND_T / 2)       # hangs under the band's lower edge
part.extend(ml.torus(ring_c, Nn, R, RING_R, RING_WIRE, n=24, m=8, tag=13))
# the diamond: a flat double pyramid with a table front and back, on a link under the ring, resting GEM_OFF off the
# front of the largest neck (and the chest below it) over its whole height
def front_y(z):
    return max(cy_at(z) + rad_at(z, a) * math.cos(math.radians(a)) for a in (-14.0, -7.0, 0.0, 7.0, 14.0))


# It hangs plumb from the ring unless the chest pushes it out: its top stays under the ring where the neck allows, its
# lower tip rests on the chest, and its middle is checked against what is between.
z_top = ring_c.z - RING_R - LINK
z_bot = z_top - GEM_H
need = GEM_OFF + GEM_T / 2
y_top = max(ring_c.y, front_y(z_top) + need)
y_bot = max(ring_c.y, front_y(z_bot) + need)
short = max(front_y(z) + need - (y_bot + (y_top - y_bot) * (z - z_bot) / GEM_H) for z in np.linspace(z_bot, z_top, 9))
y_top, y_bot = y_top + max(short, 0.0), y_bot + max(short, 0.0)
g_top, g_bot = Vector((0.0, y_top, z_top)), Vector((0.0, y_bot, z_bot))
gem_c = (g_top + g_bot) / 2
G_UP = (g_top - g_bot).normalized()
G_OUT = Vector((1, 0, 0)).cross(G_UP).normalized()
G_OUT = G_OUT if G_OUT.y > 0 else -G_OUT
a_ = ring_c - U * (RING_R + RING_WIRE + 0.15 * MM)
b_l = g_top + G_UP * (0.2 * MM)
axis_l = (b_l - a_).normalized()
side_l = Vector((1, 0, 0))
out_l = side_l.cross(axis_l).normalized()
lv, lf = ml.tube([dict(c=a_.lerp(b_l, k / 6), out=out_l, side=side_l, along=axis_l) for k in range(7)], 0.8 * MM, 8, tip=0.1)
link = ml.Part()
link.add(lv, lf, [13] * len(lf))
part.extend(link)
w2, hh, t2 = GEM_W / 2, GEM_H / 2, GEM_T / 2
gv = [(0, hh, 0), (w2, 0, 0), (0, -hh, 0), (-w2, 0, 0)]
TABLE = 0.75                    # the flat front's share of the diamond: room for the maker's d20 (the user, 2026-12-01) [mine; 0.5 before]
gv += [(0, hh * TABLE, t2), (w2 * TABLE, 0, t2), (0, -hh * TABLE, t2), (-w2 * TABLE, 0, t2)]
gv += [(0, hh * TABLE, -t2), (w2 * TABLE, 0, -t2), (0, -hh * TABLE, -t2), (-w2 * TABLE, 0, -t2)]
gf = [(4, 5, 6, 7), (8, 9, 10, 11)]
for k in range(4):
    b = (k + 1) % 4
    gf += [(k, b, 4 + b, 4 + k), (k, b, 8 + b, 8 + k)]
part.extend(solid(gv, gf, gem_c, R, G_UP, G_OUT, 13))
# the clasp at the back: a small plate on the band
back_o = at_band(N // 2, BAND_T + 0.5 * MM, 0.0)
cw, ch, b_ = CLASP_W / 2, CLASP_H / 2, 0.5 * MM
cv = [(-cw, -ch, 0), (cw, -ch, 0), (cw, ch, 0), (-cw, ch, 0),
      (-cw + b_, -ch + b_, CLASP_T), (cw - b_, -ch + b_, CLASP_T), (cw - b_, ch - b_, CLASP_T), (-cw + b_, ch - b_, CLASP_T)]
cf = [(4, 5, 6, 7), (0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
up_b = (at_band(N // 2, BAND_T, h2) - at_band(N // 2, BAND_T, -h2)).normalized()      # the plate leans with the band
right_b = Vector((-1, 0, 0))
part.extend(solid(cv, cf, back_o, right_b, up_b, right_b.cross(up_b).normalized() * (1 if right_b.cross(up_b).y < 0 else -1), 13))
obj, tris = ml.make_object("HQ_Choker", part, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=40)

# checks: against the body in the scene and against the neck field
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
V, F = ml.world_mesh(obj, triangles=True)
own, _ = ml.crossings({"HQ_Choker": (V, F)})
tr = BVHTree.FromPolygons(V, F, all_triangles=True)
worst = 1.0
for v in V:
    if Z[0] <= v.z <= Z[-1]:
        a = math.degrees(math.atan2(v.x, v.y - cy_at(v.z)))
        worst = min(worst, math.hypot(v.x, v.y - cy_at(v.z)) - rad_at(v.z, a))
ring_len = sum((Vector(grid[i][3]) - Vector(grid[i - 1][3])).length for i in range(N))
info = {"triangles": tris, "band_z": [round(BAND_Z - h2, 4), round(BAND_Z + h2, 4)],
        "band_radius_mm": [round(float(rhos.min()) / MM, 1), round(float(rhos.max()) / MM, 1)],
        "length_round_mm": round(ring_len / MM),
        "pendant_y_mm": round(gem_c.y / MM, 1), "pendant_z": [round(z_bot, 4), round(z_top, 4)], "pendant_tilt_deg": round(math.degrees(math.atan2(y_bot - y_top, GEM_H)), 1),
        "least_offset_off_largest_neck_mm": round(worst / MM, 2), "self_crossings": own,
        "crossings_with_body": len(tr.overlap(SKIN))}
(ROOT / "projects/harlequin/review/stage3d-choker.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print("OUT choker", info)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
