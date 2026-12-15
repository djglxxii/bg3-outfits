"""Tangerine Tide pleated mini for HUM_F (camp clothes, projects/tangerine-tide-clothes). Stage 3: the model.

A re-run of the Pop Princess Modest skirt's recipe (tools/create_pop_princess_skirt.py, copied 2026-12-14) with one
change, the user's: "no just widen the pleats and move on" (after "we're using pop princess skirt with just wider
pleats"). 16 knife pleats round the hem instead of 32; everything else as that script (flare, depth, band, lining,
hem). The Pop Princess notes follow.

Pop Princess pleated mini for HUM_F (part of the camp body item, projects/pop-princess-clothes). Stage 3: the model.

The skirt the user picked in game (rough test 1.0.0.5, B: "the thicker blue skirt one is my selection"; docs/validation.md,
"Pop Princess rough test 1.0.0.5"): the close shape (pl.fit_tables: the drape on the skin, 1 cm of A-line flare at the
hem), the hem at z 0.88, 32 knife pleats all turned one way, 12 mm deep at the hem, 3 mm thick (a smooth lining tube
inside the pleats' roots, the top and the hem closed), drawn one-sided. Built here with the same tables and numbers as
tools/create_pop_princess_test.py.

One change, the waistband (objects.md row 5, in the approved views): a smooth band, no pleats in it, 31 mm deep
[measured on pack/front.png: 40-42 px at 1.3 px/mm, at x 900, 1024 and 1150], standing 1 mm proud of the cloth under
it [mine], its lower seam eased over 4 mm [mine]. The pleats are sewn into that seam: flat there, opening to the test's
2 mm within 12 mm [mine], then exactly as tested (2 mm down to z 1.10, 12 mm at the hem). On the test skirt they ran to
the top edge at 2 mm. The band's shirring is painted at stage 6. Its top stays where the test had it (z 1.155), which
the user passed in game; the approved front view paints it about 2 cm lower (world z 1.137 at the centre front).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_skirt.py -- [--save] [--hem-back=<z> --name=<object> --coll=<collection>]

--hem-back (2026-12-03, the user: angle the hem "from the front to the back, a smooth angle upwards", so the back is
"hiked up just enough so that the bottom of the buttocks are visible"; a test for the Peekaboo set): the hem becomes one
flat cut, a plane tilted about x, at pl.HEM (0.88) at the front and <z> at the back, the sides between, set by each
column's y on the level hem. Below the band's seam every column's rows are stretched to its hem; the pleats keep their
depth by their share of the length (12 mm at every hem point), the radius is the table's at the row's new height.
Without it the skirt is built exactly as before. The plane and the stretch are meshlib.tilted_hem and
meshlib.stretch_to_hem. Build a test under its own --name and --coll so PP_Skirt is untouched.

Coordinates are Blender's (x her left, y front, z up, metres). Faces tagged in PP_Region: band 70, pleats 71, lining 72,
edges 73 (the closed top and hem).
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
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import os  # noqa: E402
_BODY = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--body=")), "HUM_F")
os.environ["PP_BODY"] = _BODY        # pop_princess_lib drapes on this body's skin
import pop_princess_lib as pl  # noqa: E402

pl.HEM = 0.88                        # the user, 2026-12-02: 8 cm below the crotch (z 0.96)
# another body (2026-12-15, Body Type 3): the pattern graded to her, as a maker would, not Body Type 1's skirt carried and
# bent by her contours (the carry's pleat lines wandered: review/fs-skirt2/compare-bt1-bt3.png). The same 16 x 6 pleats
# and 24 pleat rows, so the UVs and the shared texture still fit; her heights where the carried skirt sat (band top 1.225,
# seam 1.194, hem 0.909); heights in Body Type 1's numbers below map by zb()
GRADE = {"HUM_F": (0.0, 0.880, 1.124, 0.880, 1.124), "HUM_FS": (0.070, 0.880, 1.124, 0.909, 1.194)}[_BODY]
def zb(z):
    """A height on Body Type 1's skirt -> the same place on this body's: the band shifted, the pleats scaled seam to hem."""
    dz, h1, s1, h2, s2 = GRADE
    return z + dz if z >= s1 else h2 + (z - h1) * (s2 - h2) / (s1 - h1)
pl.TOPZ = pl.TOPZ + GRADE[0]
pl.HEM = zb(pl.HEM)
pl.FIT_FLARE_FROM = zb(pl.FIT_FLARE_FROM)
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
HEM_BACK = float(OPT["hem-back"]) if "hem-back" in OPT else None          # the hiked test's hem at the back (m)
NAME = OPT.get("name", "TT_Skirt")
REPORT = Path(OPT.get("report", ROOT / ("projects/tangerine-tide-clothes/review/" + ("stage3-skirt.json" if _BODY == "HUM_F" else f"stage3-skirt-{_BODY.split('_')[1].lower()}.json") if HEM_BACK is None
                                        else f"projects/tangerine-tide-clothes/review/stage3-{NAME}.json")))
COLL, MAT, ATTR = OPT.get("coll", "TT_SkirtItem"), "TT_Skirt", "PP_Region"
TAGS = dict(band=70, pleats=71, lining=72, edge=73)

# as tested (tools/create_pop_princess_test.py, 1.0.0.5 B)
N_PLEATS, STEPS = 16, 6              # the user, 2026-12-14: wider pleats (Pop Princess had 32 x 3); 6 segments keep its column spacing
PLEAT_DEPTH = 0.012                  # m at the hem [mine]
FLARE = 0.010                        # m at the hem over the drape [mine]
THICK = 0.003                        # the cloth's thickness: the lining this far inside the roots [mine]
DZ = 0.010 if _BODY == "HUM_F" else (GRADE[4] - GRADE[3]) / 24    # row spacing below the band, as the test's (24 rows)
# the waistband
BAND_W = float(OPT.get("band", 31)) / 1000      # [measured, pack/front.png]
BAND_OUT = float(OPT.get("band-out", 1.0)) / 1000   # proud of the cloth under it [mine]
EASE = 0.004                         # the band's lower seam eased over this [mine]
OPEN = 0.012                         # the pleats open from the seam to 2 mm over this [mine]

angles, cols = pl.pleat_columns(N_PLEATS, STEPS, start=math.pi / 2)    # a root at the centre front, as tested
zs, T, info = pl.fit_tables(angles, flare=FLARE)
R = T["close"] + float(OPT.get("ease", 0.0)) / 1000   # --ease=<mm>: room added all round for the brief under it (Body Type 3)
m, n = len(angles), len(cols)
SEAM = pl.TOPZ - BAND_W
crease = [t >= 1.0 for _, t in cols]


def depth(z):
    """The pleats' depth at height z: 0 at the band's seam, 2 mm within OPEN of it, then the test's ramp."""
    return float(0.002 * pl.ss(SEAM, SEAM - OPEN, z) + (PLEAT_DEPTH - 0.002) * pl.ss(zb(1.10), pl.HEM, z))


def test_depth(z):
    return float(0.002 + (PLEAT_DEPTH - 0.002) * pl.ss(zb(1.10), pl.HEM, z))


def radius(z, ai):
    return float(np.interp(z, zs[::-1], R[::-1, ai]))


def point(z, ai, out):
    r = radius(z, ai) + out
    a = angles[ai]
    return (r * math.cos(a), pl.AXIS_Y + r * math.sin(a), z)


# the hem: level at pl.HEM, or one plane from pl.HEM at the front to HEM_BACK at the back (--hem-back)
hem_y = np.array([pl.AXIS_Y + radius(pl.HEM, ai) * math.sin(angles[ai]) for ai in range(m)])
hemz = np.full(m, pl.HEM) if HEM_BACK is None else ml.tilted_hem(hem_y, pl.HEM, HEM_BACK)


def zrow(z, ai):
    """A row's height in column ai: the level skirt's rows below the seam, stretched to that column's hem."""
    return z if HEM_BACK is None else ml.stretch_to_hem(z, SEAM, pl.HEM, hemz[ai])


# --- rows --------------------------------------------------------------------------------------------------------------
bz = np.r_[np.linspace(pl.TOPZ, SEAM + EASE, 5), SEAM]                    # the band, its seam last
pz = np.linspace(SEAM, pl.HEM, int(round((SEAM - pl.HEM) / DZ)) + 1)       # the pleats, from the seam down
V, F, tags = [], [], []
band = []
for z in bz:
    out = BAND_OUT * float(pl.ss(SEAM, SEAM + EASE, z))
    band.append([len(V) + ai for ai in range(m)])
    V += [point(z, ai, out) for ai in range(m)]
pv = [[band[-1][ai] for ai, _ in cols]]                                    # the seam row: pleats flat, welded per angle
for z in pz[1:]:
    pv.append([len(V) + k for k in range(n)])
    V += [point(zrow(z, ai), ai, depth(z) * t) for ai, t in cols]
N_OUT = len(V)

# --- the outside: band quads, then pleats (a wall's top at the seam is a triangle) ------------------------------------
for i in range(len(bz) - 1):
    for ai in range(m):
        a2 = (ai + 1) % m
        F.append((band[i][ai], band[i][a2], band[i + 1][a2], band[i + 1][ai]))
        tags.append(TAGS["band"])
for i in range(len(pv) - 1):
    for k in range(n):
        k2 = (k + 1) % n
        a, b, c, d = pv[i][k], pv[i][k2], pv[i + 1][k2], pv[i + 1][k]
        F.append((a, c, d) if a == b else (a, b, c, d))
        tags.append(TAGS["pleats"])
P = np.array(V)
q = P[list(F[0][:3])]
if np.cross(q[1] - q[0], q[2] - q[0]) @ np.r_[q[0][:2] - [0, pl.AXIS_Y], 0] < 0:
    F = [f[::-1] for f in F]

# --- the lining: a smooth tube THICK inside the roots, the edges bevelled -------------------------------------------
allz = list(bz) + list(pz[1:])
lin = []
for i, z in enumerate(allz):
    lin.append([len(V) + ai for ai in range(m)])
    for ai in range(m):
        zr = zrow(z, ai)
        zl = zr - THICK if i == 0 else (zr + THICK if i == len(allz) - 1 else zr)
        V.append(point(zl, ai, -THICK)[:2] + (zl,))
P = np.array(V)
LF = []
for i in range(len(lin) - 1):
    for ai in range(m):
        a2 = (ai + 1) % m
        LF.append((lin[i][ai], lin[i][a2], lin[i + 1][a2], lin[i + 1][ai]))
q = P[list(LF[0][:3])]
if np.cross(q[1] - q[0], q[2] - q[0]) @ np.r_[q[0][:2] - [0, pl.AXIS_Y], 0] > 0:     # the lining faces in
    LF = [f[::-1] for f in LF]
F += LF
tags += [TAGS["lining"]] * len(LF)


def add(f, up):
    pts = P[list(f)]
    nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0]) if len(f) == 3 else np.cross(pts[2] - pts[0], pts[3] - pts[1])
    F.append(tuple(f) if (nrm[2] > 0) == up else tuple(f[::-1]))
    tags.append(TAGS["edge"])


for ai in range(m):                                                        # the top: band to lining, facing up
    a2 = (ai + 1) % m
    add((band[0][ai], band[0][a2], lin[0][a2], lin[0][ai]), True)
o = lambda k: pv[-1][k % n]                                                # noqa: E731
lg = lambda k: lin[-1][cols[k % n][0]]                                     # noqa: E731
for k in range(n):                                                         # the hem, as pl.thicken closes it
    if crease[k]:
        continue
    if crease[(k + 1) % n]:
        add((o(k), o(k + 1), o(k + 2)), False)
        add((o(k), o(k + 2), lg(k + 2), lg(k)), False)
    else:
        add((o(k), o(k + 1), lg(k + 1), lg(k)), False)

# --- the object ----------------------------------------------------------------------------------------------------------
part = ml.Part()
part.add([Vector(v) for v in V], F, tags)
obj, tris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
print(f"OUT skirt: {len(V)} vertices ({N_OUT} outside), {len(F)} faces, {tris} triangles (test B 12,992); band {BAND_W * 1000:.0f} mm "
      f"from z {pl.TOPZ:.3f} to the seam at {SEAM:.4f}, {BAND_OUT * 1000:.1f} mm proud; {len(pz) - 1} pleat rows, hem {pl.HEM}")

# --- checks --------------------------------------------------------------------------------------------------------------
me = {NAME: ml.world_mesh(obj, triangles=True)}
own, _ = ml.crossings(me, against=[NAME])
body = bpy.data.objects[f"{_BODY}_NKD_Body_A_Mesh"]
BVw = [body.matrix_world @ v.co for v in body.data.vertices]
SKIN = BVHTree.FromPolygons(BVw, [tuple(p.vertices) for p in body.data.polygons])
TS = BVHTree.FromPolygons(me[NAME][0], me[NAME][1], all_triangles=True)
hits = TS.overlap(SKIN)
# which of the skirt's triangles cross the body, by part: the lining sits 3 mm inside the roots and may meet the skin at
# the waist, where the outside and the skin both hide it (test B: 0 fails, passed in game)
tri_tag = []
for poly in obj.data.polygons:
    tri_tag += [int(obj.data.attributes[ATTR].data[poly.index].value)] * (len(poly.vertices) - 2)
by = {}
for a, _b in hits:
    by[tri_tag[a]] = by.get(tri_tag[a], 0) + 1
names = {v: k for k, v in TAGS.items()}
print("OUT self crossings", own[NAME])
print("OUT crossing the body:", {names[k]: v for k, v in sorted(by.items())} or 0)
so = ml.skin_offsets([Vector(v) for v in P[:N_OUT]], SKIN)
zo = P[:N_OUT, 2]
rep = {}
for label, sel in (("band", zo >= SEAM - 1e-6), ("pleats above 1.00", (zo < SEAM - 1e-6) & (zo >= 1.00)),
                   ("pleats below 1.00", zo < 1.00)):
    d = so[sel]
    rep[label] = dict(min=round(float(d.min()), 2), median=round(float(np.median(d)), 2), max=round(float(d.max()), 2))
    w = P[:N_OUT][sel][int(np.argmin(d))]
    print(f"OUT outside off the skin mm, {label:18s} min {d.min():5.2f} at ({w[0]:.3f}, {w[1]:.3f}, {w[2]:.3f}) "
          f"median {np.median(d):5.2f} max {d.max():6.2f}")
li = np.array([k for row in lin for k in row])
sl = ml.skin_offsets([Vector(v) for v in P[li]], SKIN)
print(f"OUT lining off the skin mm: min {sl.min():.2f}, {int((sl < 0).sum())} of {len(sl)} points inside "
      f"(z {P[li][sl < 0, 2].min() if (sl < 0).any() else 0:.3f}..{P[li][sl < 0, 2].max() if (sl < 0).any() else 0:.3f})")
# against the tested skirt: the same tables, so only the pleats' depth near the band differs
zz = np.linspace(pl.HEM, pl.TOPZ, 300)
dd = np.array([depth(z) - test_depth(z) for z in zz])
low = zz[np.abs(dd) > 1e-5]
print(f"OUT against test B: the pleats differ only above z {low.min():.4f} (up to {np.abs(dd).max() * 1000:.1f} mm shallower); "
      f"the band {BAND_OUT * 1000:.1f} mm proud above the seam")
# the band and the hem against the body
for z in (pl.TOPZ, SEAM + EASE, SEAM, 1.10, 1.00, 0.95, 0.90, pl.HEM):
    k = int(np.argmin(np.abs(zs - z)))
    side = int(np.argmin(np.abs((angles + np.pi) % (2 * np.pi) - np.pi)))        # her left side, angle 0
    front, back = int(np.argmin(np.abs(angles - math.pi / 2))), int(np.argmin(np.abs(angles - 3 * math.pi / 2)))
    off = [(R[k, a] - info["skin"][k, a]) * 1000 for a in (side, front, back)]
    print(f"OUT z {z:.3f}: roots off the skin side {off[0]:.1f}, front {off[1]:.1f}, back {off[2]:.1f} mm; "
          f"pleats {depth(z) * 1000:.1f} mm deep")
if HEM_BACK is not None:
    side = int(np.argmin(np.abs((angles + np.pi) % (2 * np.pi) - np.pi)))
    print(f"OUT hem: front {hemz.min():.4f}, her left side {hemz[side]:.4f}, back {hemz.max():.4f}; "
          f"the plane rises {(hemz.max() - hemz.min()) * 1000:.0f} mm over {(hem_y.max() - hem_y.min()) * 1000:.0f} mm front to back "
          f"({math.degrees(math.atan2(hemz.max() - hemz.min(), hem_y.max() - hem_y.min())):.1f} deg)")
REPORT.write_text(json.dumps(dict(tris=tris, vertices=len(V), crossings_self=own[NAME],
                                  crossings_body={names[k]: v for k, v in by.items()}, off_skin_mm=rep,
                                  lining_inside=int((sl < 0).sum()), band_mm=BAND_W * 1000, band_out_mm=BAND_OUT * 1000,
                                  seam_z=SEAM, top_z=pl.TOPZ, hem_z=pl.HEM,
                                  **({} if HEM_BACK is None else dict(hem_front=round(float(hemz.min()), 4),
                                                                      hem_back=round(float(hemz.max()), 4)))),
                              indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
