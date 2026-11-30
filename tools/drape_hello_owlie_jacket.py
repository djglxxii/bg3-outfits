"""Hello Owlie jacket, TRIAL (2026-11-30): cut as a sewing pattern, sewn and draped on the body by Blender's cloth.

Why: the object-first jacket (tools/create_hello_owlie_jacket.py) builds the worn shape directly and fakes the hang
with hand numbers (a hull plus 7 mm of puff), and its collar is an edge carried up. The user, 2026-11-30: "you are
looking at the collar as this attachment to the jacket where in reality it's simply part of the structure / cut of
the jacket and it's folded open." So here the jacket is what a maker cuts: flat panels whose sizes come from the
body and the source, the funnel collar cut in one with the fronts and the back, sewn at the side, shoulder, collar
side, armhole and underarm seams, with ribbed bands gathering the hem and the cuffs. Blender's cloth then sews it
and lets it hang from the shoulders in the rest pose; nothing is fitted to the skin by hand.

The garment's three states (skill Lessons, "The picture shows the garment worn"): the pattern (shape key "Flat", the
cloth's rest shape), the made state (the draped result, object HO_JacketDrape), and the source picture, which only
supplied design facts: a cropped padded bomber, open, a stand/funnel collar whose fronts roll open with the pink
lining showing beside the zip, drop shoulders, ribbed hem and cuffs.

Every size below is the body's (measured) or mine [mine] until the user confirms it.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/drape_hello_owlie_jacket.py -- [--frames=90] [--edge=1.4] [--roll=0] [--out-blend=<path>]

Saves the workbench never. --out-blend writes a copy with the result (default: none).
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
FRAMES = int(OPT.get("frames", 90))
EDGE = float(OPT.get("edge", 1.4))                       # cm, the cloth's triangle size [mine]
ROLL = float(OPT.get("roll", 0.0))                       # degrees the collar fronts are pressed open [mine]
OUT_BLEND = OPT.get("out-blend", "")
REVIEW = ROOT / "projects/hello-owlie-jacket/review"
T0 = time.time()
CM, H0 = 0.01, 0.0068
Z = lambda h: h * CM - H0                                # cm over the sole -> world z

# ---- the pattern (cm; u across, v = the height over the sole where the panel hangs) ------------------------------
Q = 27.5            # a quarter of the jacket's chest with the fronts meeting at the zip: 110 cm round. The bust's tape is
#                     93.7 cm [measured, section at 140]; +16 cm for a padded bomber [mine]
HEMV, BAND = 122.3, 3.8   # the body panels end where the rib band starts; band 3.8 deep to 118.5 [pack reading]
UAV = 135.0         # the armhole's lowest point, 6 cm under the body's armpit (~141) [mine]: drop shoulder, roomy
SP = (21.0, 151.5)  # shoulder point, about 4 cm past the body's shoulder [mine]
SNP = (9.0, 155.5)  # side neck point: the neck is 14.2 cm wide at 156 [measured]; 1.9 cm ease a side [mine]
COLTOP = (10.0, 161.5)   # top of the collar at the side: a 6 cm funnel collar, its top 160-161 in the pack [pack]
CFTOP = 158.5       # the front edge's top: the collar's front corner, 3 cm lower than at the side [mine]
SLEEVE = 43.0       # cap top to the cuff seam [mine]: shoulder point to wrist is about 46 cm on the body, the cuff 7
CAPH = 5.0          # a drop shoulder's low cap [mine]
SLEEVE_END = 26.0   # the sleeve's width at the cuff seam, gathered into the cuff [mine]
CUFF_W, CUFF_H = 18.0, 7.0   # cuff 7 long [pack], 18 round [mine]
BAND_RATIO = 0.82   # the rib band is 82% of the hem it gathers [mine]
BREAK = 146.0       # the collar fronts roll open from the collar top down to here [mine, from the source crop]
LAPW = 4.5          # the rolled strip's width at the collar top [mine, from the source crop]


def line(a, b):
    a, b = np.array(a, float), np.array(b, float)
    return lambda t: a + (b - a) * t


def bez(a, c, b):
    a, c, b = np.array(a, float), np.array(c, float), np.array(b, float)
    return lambda t: (1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b


def polyline(pts):
    P = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return lambda t: np.array([np.interp(t * d[-1], d, P[:, k]) for k in range(P.shape[1])])


def resample(f, n):
    T = np.linspace(0, 1, 600)
    P = np.array([f(t) for t in T])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.interp(np.linspace(0, d[-1], n + 1), d, T)
    return np.array([f(x) for x in t]), float(d[-1])


def length(f):
    return resample(f, 4)[1]


def seg(f, key, fwd=True):
    return {"f": f, "key": key, "fwd": fwd}


ARMF = bez((Q, UAV), (SP[0] + 0.5, UAV + 3.5), SP)
ARMB = bez((Q, UAV), (SP[0] + 0.5, UAV + 4.5), SP)
ARM_LEN = (length(ARMF) + length(ARMB)) / 2


def cap_len(w):
    return length(bez((w / 2, -CAPH), (0.45 * w / 2, 0), (0, 0)))


lo, hi = 10.0, 60.0                                      # the sleeve's width: its cap is the armhole's length + 0.5 cm
for _ in range(40):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if cap_len(mid) < ARM_LEN + 0.5 else (lo, mid)
SW = (lo + hi) / 2
LB, LF = 2 * Q * BAND_RATIO, Q * BAND_RATIO

PANELS_L = {   # the wearer's left side, and the back whole; the right side is the left mirrored
    "FrontL": {"place": "cyl", "segs": [
        seg(line((0, HEMV), (Q, HEMV)), "hemF_L"),
        seg(line((Q, HEMV), (Q, UAV)), "side_L"),
        seg(ARMF, "armF_L"),
        seg(line(SP, SNP), "sh_L"),
        seg(line(SNP, COLTOP), "col_L"),
        seg(bez(COLTOP, (4.0, CFTOP + 2.2), (0, CFTOP)), "coltopF_L"),
        seg(line((0, CFTOP), (0, HEMV)), "cf_L")]},
    "Back": {"place": "cyl", "segs": [
        seg(line((-Q, HEMV), (Q, HEMV)), "hemB"),
        seg(line((Q, HEMV), (Q, UAV)), "side_L"),
        seg(ARMB, "armB_L"),
        seg(line(SP, SNP), "sh_L"),
        seg(line(SNP, COLTOP), "col_L"),
        seg(line(COLTOP, (-COLTOP[0], COLTOP[1])), "coltopB"),
        seg(line((-COLTOP[0], COLTOP[1]), (-SNP[0], SNP[1])), "col_R", False),
        seg(line((-SNP[0], SNP[1]), (-SP[0], SP[1])), "sh_R", False),
        seg(lambda t: ARMB(1 - t) * np.array([-1, 1]), "armB_R", False),
        seg(line((-Q, UAV), (-Q, HEMV)), "side_R", False)]},
    "SleeveL": {"place": "sleeve", "segs": [
        seg(bez((0, 0), (-0.45 * SW / 2, 0), (-SW / 2, -CAPH)), "armB_L", False),
        seg(line((-SW / 2, -CAPH), (-SLEEVE_END / 2, -SLEEVE)), "under_L"),
        seg(line((-SLEEVE_END / 2, -SLEEVE), (SLEEVE_END / 2, -SLEEVE)), "cuffseam_L"),
        seg(line((SLEEVE_END / 2, -SLEEVE), (SW / 2, -CAPH)), "under_L", False),
        seg(bez((SW / 2, -CAPH), (0.45 * SW / 2, 0), (0, 0)), "armF_L")]},
    "CuffL": {"place": "cuff", "segs": [
        seg(line((0, CUFF_H), (CUFF_W, CUFF_H)), "cuffseam_L"),
        seg(line((CUFF_W, CUFF_H), (CUFF_W, 0)), "cuffside_L", False),
        seg(line((CUFF_W, 0), (0, 0)), "cuffend_L", False),
        seg(line((0, 0), (0, CUFF_H)), "cuffside_L")]},
    "BandB": {"place": "cyl", "segs": [
        seg(line((-LB / 2, 0), (LB / 2, 0)), "bandbotB"),
        seg(line((LB / 2, 0), (LB / 2, BAND)), "bandside_L"),
        seg(line((LB / 2, BAND), (-LB / 2, BAND)), "hemB", False),
        seg(line((-LB / 2, BAND), (-LB / 2, 0)), "bandside_R", False)]},
    "BandFL": {"place": "cyl", "segs": [
        seg(line((0, BAND), (0, 0)), "bandcf_L"),
        seg(line((0, 0), (LF, 0)), "bandbotF_L"),
        seg(line((LF, 0), (LF, BAND)), "bandside_L"),
        seg(line((LF, BAND), (0, BAND)), "hemF_L", False)]},
}
MIRRORED = {"FrontL": "FrontR", "SleeveL": "SleeveR", "CuffL": "CuffR", "BandFL": "BandFR"}

# ---- the body ---------------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
dg = bpy.context.evaluated_depsgraph_get()
bme = body.evaluated_get(dg).to_mesh()
BV = [body.matrix_world @ v.co for v in bme.vertices]
BF = [tuple(p.vertices) for p in bme.polygons]
BODY = BVHTree.FromPolygons(BV, BF)
body.evaluated_get(dg).to_mesh_clear()
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
NECK_C = (0.0, -0.054)                                   # the neck's centre at 156 [measured: x +-7.1, y -7.4..-3.4]

# A stand-in for the head and neck above the body mesh's top (157.3), for collisions only: an elliptic tube.
nk = bmesh.new()
rings = []
for zc in (Z(150.0), Z(157.0), Z(175.0)):
    rings.append([nk.verts.new((0.062 * math.sin(a), NECK_C[1] + 0.026 * math.cos(a), zc))
                  for a in np.linspace(0, math.tau, 33)[:-1]])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(32):
        nk.faces.new((r0[j], r0[(j + 1) % 32], r1[(j + 1) % 32], r1[j]))
nk.faces.new(rings[-1])
neck_me = bpy.data.meshes.new("DRAPE_Neck")
nk.to_mesh(neck_me)
NECK = BVHTree.FromBMesh(nk)
nk.free()
neck_ob = bpy.data.objects.new("DRAPE_Neck", neck_me)
bpy.context.scene.collection.objects.link(neck_ob)
neck_ob.hide_render = True


def c_y(z):                                              # the torso's centre line leans back to the neck [measured]
    return float(np.interp(z, [Z(140), Z(148), Z(152), Z(155)], [0.026, -0.019, -0.03, -0.054]))


def torso_pt(theta_deg, z, off):
    """The torso's outline at height z, in direction theta (0 = front, 90 = the wearer's left), moved out by off."""
    th = math.radians(theta_deg)
    d = Vector((math.sin(th), math.cos(th), 0.0))
    o = Vector((0.0, c_y(z), z))
    last, start = None, o
    while 0.30 - (start - o).length > 1e-4:
        hit = BODY.ray_cast(start, d, 0.30 - (start - o).length)
        if hit[0] is None:
            break
        last = hit[0]
        start = hit[0] + d * 1e-4
    return (last if last is not None else o + d * 0.12) + d * off


def front_y(x, z):
    hit = BODY.ray_cast(Vector((x, 0.5, z)), Vector((0, -1, 0)), 1.0)
    return hit[0].y if hit[0] else 0.1


TH0 = 0.0                                                # the open fronts' edges at the hem: 9.5 cm out [pack 9.5-10.3]
for th in np.linspace(10, 80, 141):
    if torso_pt(th, Z(HEMV), 0.025).x >= 0.095:
        TH0 = float(th)
        break

# the armhole: a loop round the arm's root, from the body's vertices near the plane x = 19 cm, moved out 2 cm [mine]
near = [v for v in BV if abs(v.x - 0.19) < 0.012 and v.z > Z(130)]
ymin, ymax, ztop = min(v.y for v in near), max(v.y for v in near), max(v.z for v in near)
UA = torso_pt(90, Z(UAV), 0.03)
UA = Vector((max(UA.x, 0.165), (ymin + ymax) / 2, Z(UAV)))
SP3 = Vector((0.205, (ymin + ymax) / 2 - 0.005, ztop + 0.02))
AY = (ymax - ymin) / 2 + 0.02
SNP3 = Vector((0.086, NECK_C[1], Z(SNP[1])))
COL3 = Vector((0.095, NECK_C[1], Z(COLTOP[1])))
CF3 = Vector((0.045, NECK_C[1] + 0.075 * math.cos(math.radians(35)), Z(CFTOP)))


def armhole(front):
    def f(t):                                            # t 0 = underarm, 1 = shoulder point
        a = -math.pi / 2 + math.pi * t
        zm, bz = (UA.z + SP3.z) / 2, (SP3.z - UA.z) / 2
        x = UA.x + (SP3.x - UA.x) * (math.sin(a) + 1) / 2
        ym = UA.y + (SP3.y - UA.y) * (math.sin(a) + 1) / 2
        return np.array([x, ym + (1 if front else -1) * AY * math.cos(a), zm + bz * math.sin(a)])
    return f


# the arm: the sleeve's end is a ring 7 cm up the forearm from the wrist, the cuff's end a ring at the wrist
JW, JE, JS = J("Wrist_L"), J("Elbow_L"), J("Shoulder_L")
FA = (JE - JW).normalized()
CS3 = JW + FA * (CUFF_H * CM)
e_up = (Vector((0, 0, 1)) - FA * FA.z).normalized()
e_fr = FA.cross(e_up).normalized()
if e_fr.y < 0:
    e_fr = -e_fr


def ring(c, r):
    def f(t):                                            # t 0 -> 1: underneath, round the back, the top, the front
        p = -math.pi + math.tau * t
        return np.array(c + r * (math.cos(p) * e_up + math.sin(p) * e_fr))
    return f


CUFFSEAM = ring(CS3, 0.041)
CUFFEND = ring(JW, 0.03)
BAND_OFF = 0.012

CURVES_L = {
    "hemF_L": lambda t: np.array(torso_pt(TH0 + (90 - TH0) * t, Z(HEMV), 0.025)),
    "hemB": lambda t: np.array(torso_pt(270 - 180 * t, Z(HEMV), 0.025)),
    "side_L": line(torso_pt(90, Z(HEMV), 0.025), UA),
    "armF_L": armhole(True),
    "armB_L": armhole(False),
    "sh_L": line(SP3, SNP3),
    "col_L": line(SNP3, COL3),
    "coltopB": lambda t: np.array([COL3.x * math.sin(math.radians(270 - 180 * t)),
                                   NECK_C[1] + 0.05 * math.cos(math.radians(270 - 180 * t)), COL3.z]),
    "coltopF_L": lambda t: np.array([COL3.x * math.sin(math.radians(90 - 55 * t)),
                                     NECK_C[1] + 0.075 * math.cos(math.radians(90 - 55 * t)),
                                     COL3.z + (CF3.z - COL3.z) * t]),
    "cf_L": polyline([CF3, (0.07, front_y(0.07, Z(150)) + 0.025, Z(150)), (0.095, front_y(0.095, Z(140)) + 0.03, Z(140)),
                      torso_pt(TH0, Z(HEMV), 0.025)]),
    "under_L": line(UA, CUFFSEAM(0.0)),
    "cuffseam_L": CUFFSEAM,
    "cuffside_L": line(CUFFEND(0.0), CUFFSEAM(0.0)),
    "cuffend_L": CUFFEND,
    "bandbotB": lambda t: np.array(torso_pt(270 - 180 * t, Z(HEMV - BAND), BAND_OFF)),
    "bandbotF_L": lambda t: np.array(torso_pt(TH0 + (90 - TH0) * t, Z(HEMV - BAND), BAND_OFF)),
    "bandside_L": line(torso_pt(90, Z(HEMV - BAND), BAND_OFF), torso_pt(90, Z(HEMV), 0.025)),
    "bandcf_L": line(torso_pt(TH0, Z(HEMV), 0.025), torso_pt(TH0, Z(HEMV - BAND), BAND_OFF)),
}
MX = np.array([-1.0, 1.0, 1.0])
CURVES = dict(CURVES_L)
for k, f in CURVES_L.items():
    if k.endswith("_L"):
        CURVES[k[:-2] + "_R"] = (lambda g: (lambda t: g(t) * MX))(f)


def mirror_panel(p):
    segs = [seg((lambda g: (lambda t: g(t) * np.array([-1, 1])))(s["f"]), s["key"][:-2] + "_R" if s["key"].endswith("_L")
                else s["key"], s["fwd"]) for s in p["segs"]]
    return {"place": p["place"], "segs": segs, "mirror": True}


PANELS = dict(PANELS_L)
for a, b in MIRRORED.items():
    PANELS[b] = mirror_panel(PANELS_L[a])

# seam counts: each 3D curve gets one count, from the longest panel edge on it
COUNT = {}
for p in PANELS.values():
    for s in p["segs"]:
        COUNT[s["key"]] = max(COUNT.get(s["key"], 2), int(round(length(s["f"]) / EDGE)))


# ---- mesh each flat panel ----------------------------------------------------------------------------------------
def inside(P, poly):
    x, y = P[:, 0], P[:, 1]
    res = np.zeros(len(P), bool)
    for (x1, y1), (x2, y2) in zip(poly, np.roll(poly, -1, 0)):
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
        res ^= c
    return res


def seg_dist(P, A, B):
    AB = B - A
    t = np.clip(((P[:, None, :] - A[None]) * AB[None]).sum(-1) / np.maximum((AB * AB).sum(-1), 1e-12)[None], 0, 1)
    D = P[:, None, :] - (A[None] + t[..., None] * AB[None])
    return np.sqrt((D * D).sum(-1)).min(1)


def mesh_panel(name, p):
    bnd, tags = [], []                                   # tags: (key, index on the 3D curve) for each boundary point
    for s in p["segs"]:
        n = COUNT[s["key"]]
        pts, _ = resample(s["f"], n)
        for i in range(n):                               # each segment's last point is the next one's first
            bnd.append(pts[i])
            tags.append((s["key"], i if s["fwd"] else n - i))
    bnd = np.array(bnd)
    extra = []                                           # the collar's roll line, as a constraint, on the fronts
    if name.startswith("Front"):
        sg = -1 if p.get("mirror") else 1
        a, b = np.array([0.0, BREAK]), np.array([sg * LAPW, CFTOP + 1.2])
        k = max(2, int(round(np.linalg.norm(b - a) / EDGE)))
        extra = [a + (b - a) * t for t in np.linspace(0, 1, k + 1)[1:-1]]
    h = EDGE
    xs = np.arange(bnd[:, 0].min(), bnd[:, 0].max() + h, h)
    ys = np.arange(bnd[:, 1].min(), bnd[:, 1].max() + h, h * math.sqrt(3) / 2)
    G = np.array([(x + (0.5 * h if j % 2 else 0), y) for j, y in enumerate(ys) for x in xs])
    G = G[inside(G, bnd)]
    G = G[seg_dist(G, bnd, np.roll(bnd, -1, 0)) > 0.55 * h]
    if extra:
        E = np.array(extra)
        G = G[np.min(np.linalg.norm(G[:, None] - E[None], axis=2), 1) > 0.55 * h]
    pts = list(bnd) + list(extra) + list(G)
    nb, ne = len(bnd), len(extra)
    cons = [(i, (i + 1) % nb) for i in range(nb)]
    if extra:                                            # the roll line from the break on the front edge to the top
        ia = int(np.argmin(np.linalg.norm(bnd - np.array([0.0, BREAK]), axis=1)))
        sg = -1 if p.get("mirror") else 1
        ib = int(np.argmin(np.linalg.norm(bnd - np.array([sg * LAPW, CFTOP + 1.2]), axis=1)))
        chain = [ia] + list(range(nb, nb + ne)) + [ib]
        cons += list(zip(chain, chain[1:]))
    out = delaunay_2d_cdt([Vector((float(q[0]), float(q[1]))) for q in pts], cons, [], 1, 1e-6)
    ov, oe, of, orig_v = out[0], out[1], out[2], out[3]
    remap = [ov_i[0] if ov_i else -1 for ov_i in orig_v]
    if any(r < 0 for r in remap) or len(ov) != len(pts):
        raise RuntimeError(f"{name}: the triangulation added or lost points ({len(ov)} of {len(pts)})")
    faces = [tuple(f) for f in of]                       # output order; remap[i] is output i's input point
    return np.array([[q[0], q[1]] for q in (pts[r] for r in remap)]), faces, tags, nb, ne, remap


# ---- place each panel in 3D, near the body, seams closed ------------------------------------------------------------
def to_cyl(P):
    th = np.degrees(np.arctan2(P[:, 0], P[:, 1] - np.array([c_y(z) for z in P[:, 2]]))) % 360
    r = np.hypot(P[:, 0], P[:, 1] - np.array([c_y(z) for z in P[:, 2]]))
    return np.c_[th, P[:, 2], r]


def from_cyl(C):
    th = np.radians(C[:, 0])
    return np.c_[C[:, 2] * np.sin(th), np.array([c_y(z) for z in C[:, 1]]) + C[:, 2] * np.cos(th), C[:, 1]]


def harmonic(vals, fixed, faces, n, iters=4000):
    E = set()
    for f in faces:
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            E.add((min(a, b), max(a, b)))
    E = np.array(sorted(E))
    deg = np.zeros(n)
    np.add.at(deg, E[:, 0], 1)
    np.add.at(deg, E[:, 1], 1)
    X = vals.copy()
    free = ~fixed
    X[free] = vals[fixed].mean(0)
    for _ in range(iters):
        S = np.zeros_like(X)
        np.add.at(S, E[:, 0], X[E[:, 1]])
        np.add.at(S, E[:, 1], X[E[:, 0]])
        X[free] = S[free] / deg[free, None]
    return X


def push_out(P, off=0.012):
    out = P.copy()
    for i, q in enumerate(P):
        v = Vector(q)
        for tree in (BODY, NECK):
            hit = tree.find_nearest(v)
            if hit[0] is None:
                continue
            d = (v - hit[0]).dot(hit[1])
            if d < off:
                v = v + hit[1] * (off - d)
        out[i] = v
    return out


report = {"pattern_cm": {"chest": 4 * Q, "sleeve_cap_width": round(SW, 2), "armhole_each": round(ARM_LEN, 2)}}
allV, allF, flatV, seam_ids, panel_of, lap, panel_off = [], [], [], [], [], [], {}
offset_x = 0.0
for name, p in PANELS.items():
    uv, faces, tags, nb, ne, remap = mesh_panel(name, p)
    n = len(uv)
    is_b = np.array([r < nb for r in remap])
    tag_of = [tags[r] if r < nb else None for r in remap]
    P3 = np.zeros((n, 3))
    for i, t in enumerate(tag_of):
        if t:
            key, j = t
            P3[i] = CURVES[key](j / COUNT[key])
    if p["place"] == "cyl":
        C = to_cyl(P3)
        if name in ("FrontR", "BandFR"):
            C[is_b, 0] = (360 - C[is_b, 0]) % 360       # unwrap: mirrored panels use the left's angles
            C = harmonic(C, is_b, faces, n)
            C[:, 0] = (360 - C[:, 0]) % 360
        else:
            C = harmonic(C, is_b, faces, n)
        P3[~is_b] = from_cyl(C)[~is_b]
    elif p["place"] in ("sleeve", "cuff"):
        sg = -1.0 if p.get("mirror") else 1.0
        for i in np.where(~is_b)[0]:
            u, v = uv[i]
            u *= sg
            if p["place"] == "sleeve":
                vcap = -CAPH * (abs(u) / (SW / 2)) ** 1.6
                t = (vcap - v) / (vcap + SLEEVE)
                w = SW / 2 + (SLEEVE_END / 2 - SW / 2) * t
                phi = max(-1.0, min(1.0, u / w))         # -1 back underarm, 0 top, +1 front underarm
                top = armhole(phi >= 0)(1 - abs(phi))
                q = (1 - t) * top + t * CUFFSEAM((phi + 1) / 2)
            else:
                q = (1 - v / CUFF_H) * CUFFEND(u / CUFF_W) + (v / CUFF_H) * CUFFSEAM(u / CUFF_W)
            P3[i] = q * (MX if p.get("mirror") else 1)
    P3 = push_out(P3)
    base = len(allV)
    allV += [tuple(q) for q in P3]
    allF += [tuple(base + i for i in f) for f in faces]
    flatV += [(offset_x + uv[i, 0] * CM, 0.0, uv[i, 1] * CM) for i in range(n)]
    panel_off[name] = offset_x
    offset_x += (uv[:, 0].max() - uv[:, 0].min()) * CM + 0.1
    seam_ids += [(t[0], t[1]) if t else None for t in tag_of]
    panel_of += [name] * n
    if name.startswith("Front"):                       # the rolled strip: in front of the roll line, above the break
        sg = -1 if p.get("mirror") else 1
        a, b = np.array([0.0, BREAK]), np.array([sg * LAPW, CFTOP + 1.2])
        for i in range(n):
            d = np.cross(b - a, uv[i] - a) * sg
            lap.append(base + i if (d > 1e-6 and uv[i, 1] > BREAK) else None)
    report.setdefault("panels", {})[name] = {"verts": n, "tris": len(faces)}
lap = [i for i in lap if i is not None]

# ---- one cloth object: panels, sewing springs between seam twins, the pattern as its rest shape ----------------------
me = bpy.data.meshes.new("HO_JacketDrape")
twins = {}
for i, s in enumerate(seam_ids):
    if s is not None:
        twins.setdefault(s, []).append(i)
sew = []
for ids in twins.values():
    for a, b in zip(ids, ids[1:]):
        sew.append((a, b))
me.from_pydata(allV, sew, allF)
me.update()
ob = bpy.data.objects.new("HO_JacketDrape", me)
bpy.context.scene.collection.objects.link(ob)
# faces outward: each panel's flat winding is the same, but mirrored panels and the back read inward or outward
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
flip = []
for f in bm.faces:
    c = f.calc_center_median()
    radial = Vector((c.x, c.y - c_y(c.z), 0))
    pn = panel_of[f.verts[0].index]
    if pn.startswith(("Sleeve", "Cuff")):
        a0 = JS if c.x > 0 else Vector((-JS.x, JS.y, JS.z))
        radial = c - a0
    flip.append((f, f.normal.dot(radial) < 0))
by_panel = {}
for f, fl in flip:
    by_panel.setdefault(panel_of[f.verts[0].index], []).append((f, fl))
for pn, lst in by_panel.items():
    if sum(fl for _, fl in lst) > len(lst) / 2:
        for f, _ in lst:
            f.normal_flip()
bm.to_mesh(me)
bm.free()
me.update()

ob.shape_key_add(name="Basis")
flat = ob.shape_key_add(name="Flat")
for i, q in enumerate(flatV):
    flat.data[i].co = q
if ROLL and lap:                                         # press the collar fronts open: fold the strip about the roll line
    for pn in ("FrontL", "FrontR"):
        idx = [i for i in lap if panel_of[i] == pn]
        sg = -1 if PANELS[pn].get("mirror") else 1
        off = panel_off[pn]
        pa = Vector((off, 0, BREAK * CM))
        pb = Vector((off + sg * LAPW * CM, 0, (CFTOP + 1.2) * CM))
        axis = (pb - pa).normalized()
        f0 = next(f for f in me.polygons if panel_of[f.vertices[0]] == pn)
        q0, q1, q2 = (Vector(flat.data[k].co) for k in f0.vertices[:3])
        nrm = (q1 - q0).cross(q2 - q0).normalized()      # the cloth's outside, in the flat layout
        R = Matrix.Rotation(math.radians(ROLL), 3, axis)
        probe = Vector(flat.data[idx[len(idx) // 2]].co) - pa
        if (Matrix.Rotation(math.radians(10), 3, axis) @ probe).dot(nrm) < 0:
            R = Matrix.Rotation(math.radians(-ROLL), 3, axis)
        for i in idx:
            flat.data[i].co = pa + R @ (Vector(flat.data[i].co) - pa)
    report["roll_deg"] = ROLL

vg = ob.vertex_groups.new(name="seams")                  # seam twins are left out of self collisions
vg.add([i for i, s in enumerate(seam_ids) if s is not None and len(twins[s]) > 1], 1.0, "REPLACE")

for o_, th_ in ((body, 0.002), (neck_ob, 0.002)):
    col = o_.modifiers.new("DrapeCollision", "COLLISION")
    o_.collision.thickness_outer = th_
    o_.collision.cloth_friction = 5.0
cl = ob.modifiers.new("Cloth", "CLOTH")
s = cl.settings
s.quality = 10
s.mass = 0.25
s.air_damping = 2.0
s.tension_stiffness = s.compression_stiffness = 40.0
s.shear_stiffness = 20.0
s.bending_stiffness = 6.0                                # padded cloth: stiff, bridges hollows [mine]
s.tension_damping = s.compression_damping = s.shear_damping = 5.0
s.use_sewing_springs = True
s.sewing_force_max = 0.0
s.rest_shape_key = flat
c = cl.collision_settings
c.use_collision = True
c.distance_min = 0.009                                   # the padded cloth's half thickness and room [mine]
c.collision_quality = 3
c.use_self_collision = True
c.self_distance_min = 0.004
c.vertex_group_self_collisions = "seams"
cl.point_cache.frame_start, cl.point_cache.frame_end = 1, FRAMES
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, FRAMES
print(f"OUT built {len(allV)} verts {len(allF)} tris {len(sew)} sewing springs in {time.time() - T0:.0f}s", flush=True)
for f in range(1, FRAMES + 1):
    scene.frame_set(f)
    if f % 10 == 0:
        print(f"OUT frame {f} {time.time() - T0:.0f}s", flush=True)

# ---- the result: a plain mesh, seams welded --------------------------------------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()
res = ob.evaluated_get(dg).to_mesh()
R3 = np.array([v.co[:] for v in res.vertices]) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
ob.evaluated_get(dg).to_mesh_clear()
for o_ in (body, neck_ob):
    o_.modifiers.remove(o_.modifiers["DrapeCollision"])
ob.modifiers.remove(cl)
ob.shape_key_clear()
for i, q in enumerate(R3):
    me.vertices[i].co = q
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
for e in [e for e in bm.edges if not e.link_faces]:
    bm.edges.remove(e)
gap_mm = []
target = {}
for ids in twins.values():
    keep = bm.verts[ids[0]]
    for j in ids[1:]:
        gap_mm.append((bm.verts[j].co - keep.co).length * 1000)
        target[bm.verts[j]] = keep
    keep.co = sum((bm.verts[j].co for j in ids), Vector()) / len(ids)
bmesh.ops.weld_verts(bm, targetmap=target)
bm.to_mesh(me)
bm.free()
me.update()

# ---- measure ------------------------------------------------------------------------------------------------------
fl = np.array(flatV)
strain = []
for f in allF:
    for k in range(3):
        a, b = f[k], f[(k + 1) % 3]
        L0 = np.linalg.norm(fl[a] - fl[b])
        strain.append(np.linalg.norm(R3[a] - R3[b]) / max(L0, 1e-9) - 1)
strain = np.array(strain)
clear = []
for q in R3:
    hit = BODY.find_nearest(Vector(q))
    if hit[0] is not None:
        clear.append((Vector(q) - hit[0]).dot(hit[1]) * 1000)
clear = np.array(clear)
cf = [i for i, s in enumerate(seam_ids) if s and s[0] == "cf_L"]
coltop = [i for i, s in enumerate(seam_ids) if s and s[0] in ("coltopB", "coltopF_L")]
report.update({
    "frames": FRAMES, "edge_cm": EDGE, "verts": len(me.vertices), "tris": len(me.polygons),
    "seam_gap_mm": {"p50": round(float(np.median(gap_mm)), 2), "max": round(float(np.max(gap_mm)), 2)},
    "strain_pct": {"p50": round(float(np.median(strain)) * 100, 2), "p99": round(float(np.percentile(strain, 99)) * 100, 2),
                   "min": round(float(strain.min()) * 100, 2), "max": round(float(strain.max()) * 100, 2)},
    "clearance_mm": {"min": round(float(clear.min()), 1), "p5": round(float(np.percentile(clear, 5)), 1),
                     "under_3mm": int((clear < 3).sum())},
    "front_edge_x_cm": {f"{h}": round(float(np.interp(Z(h), *zip(*sorted((R3[i, 2], R3[i, 0]) for i in cf)))) * 100, 1)
                        for h in (124, 132, 140, 148, 154) for _ in [0] if cf},
    "collar_top_cm": {"min": round(float(R3[coltop, 2].min() + H0) * 100, 1), "max": round(float(R3[coltop, 2].max() + H0) * 100, 1)},
    "hem_cm": round(float(R3[:, 2].min() + H0) * 100, 1),
    "seconds": round(time.time() - T0),
})
REVIEW.mkdir(parents=True, exist_ok=True)
tag = OPT.get("tag", f"roll{int(ROLL)}")
(REVIEW / f"drape-trial-{tag}.json").write_text(json.dumps(report, indent=1))
print("OUT report", json.dumps(report), flush=True)
pat = {name: [] for name in PANELS}
for name, p in PANELS.items():
    for sgm in p["segs"]:
        pts, _ = resample(sgm["f"], 24)
        pat[name].append({"key": sgm["key"], "pts": [[round(float(a), 2), round(float(b), 2)] for a, b in pts]})
(REVIEW / "drape-trial-pattern.json").write_text(json.dumps(pat))
bpy.data.objects.remove(neck_ob)
if OUT_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / OUT_BLEND), copy=True)
    print("OUT saved", OUT_BLEND)
