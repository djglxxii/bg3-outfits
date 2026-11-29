"""Mosh Pit stage 3, item 2: the glove on her right hand and forearm (rebuilt from nothing, 2026-11-29).

What it is: fitted leather. Unlike the top and the shorts it does not hang (the user, 2026-11-29: "some outfits yes
the material can be skin tight ... but most clothing will hang"; a glove is one of the tight ones). So it is the
hand's own shape, smoothed, a leather's thickness outside the skin; cut off square across the forearm by one flat cut
(the cuff); and along the forearm it is a tube of leather longer than the arm, pushed down, so it gathers into rings
of folds. Its cut edge is turned in for the leather's thickness.

- the hand and forearm: the body's own triangles for her right arm below the elbow, split as smooth patches and
  faired, so the glove does not carry the body's facets;
- the cuff: a plane square to the forearm, 40% of the way from elbow to wrist [pack, front view: the cuff's middle
  at (-44.3, 126.7) cm];
- the folds: rings round the forearm about 15 mm apart, up to 6 mm high over 3.5 mm of slack, strongest in the middle
  of the forearm and gone at the wrist [pack: the painted forearm is about 1 cm fuller than the arm, deeply
  gathered; the sizes are mine].

Object (collection MP_Wraps, material MP_Wraps, MP_Region): MP_Glove 68, its turned edge 69.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_glove.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import toplib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM = 0.001
REVIEW = ROOT / "projects/mosh-pit-wraps/review"
report = {}

LEATHER, CUFF_T, FOLD_GAP, FOLD_H = 1.0, 0.40, 15.0, 6.0        # mm off the skin; cuff along the forearm; folds mm apart, mm high
SLACK = 3.5                                                     # mm the gathered leather stands off the forearm between folds

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
P = np.array([tuple(v) for v in BV])
T = np.array(BF)
J = lambda n: np.array(rig.matrix_world @ rig.data.bones[n].head_local)
E, W = J("Elbow_R"), J("Wrist_R")
fore = float(np.linalg.norm(W - E))
ax = (W - E) / fore

arm = {g.index for g in body.vertex_groups if g.name.endswith("_R") or "_R_" in g.name}
arm &= {g.index for g in body.vertex_groups if any(k in g.name for k in ("Elbow", "Wrist", "Finger"))}
wr = np.array([sum(g.weight for g in v.groups if g.group in arm) for v in body.data.vertices])
t_along = (P - E) @ ax / fore
sel = T[(wr[T] >= 0.5).all(1) & (t_along[T] >= CUFF_T - 0.08).all(1)]
Tw = tl.weld(P, sel)
Ps, Ts = tl.pn_subdivide(P, Tw, 2)                               # smooth patches: the body's facets are not the glove's
edges = tl.edges_of(Ts)
zone = (~tl.border_of(Ps, Ts)).astype(float)
Pf = tl.fair(Ps, edges, 3, zone)
N = tl.vnormals(Pf, Ts)
report["hand_triangles"] = dict(body=int(len(Tw)), glove_before_the_cut=int(len(Ts)))

# the folds: rings round the forearm, as a tube of leather pushed down gathers
rel = Pf - E
s_mm = rel @ ax / MM
t = s_mm * MM / fore
rad = rel - np.outer(rel @ ax, ax)
e1 = np.cross(ax, [0.0, 0.0, 1.0])
e1 /= np.linalg.norm(e1)
e2 = np.cross(ax, e1)
phi = np.arctan2(rad @ e2, rad @ e1)
phase = 2 * math.pi * s_mm / FOLD_GAP + 0.9 * np.sin(2 * phi + 1.3) + 0.6 * np.sin(5 * phi + 0.4)
ridge = np.clip(np.sin(phase), 0, 1) ** 1.5
rise = np.clip((t - CUFF_T) / 0.10, 0, 1)                        # from the cuff
fall = np.clip((0.97 - t) / 0.22, 0, 1)                          # to the wrist
env = rise * fall * (0.55 + 0.45 * np.sin(3 * phi + 2.0) ** 2)   # unevenly round the arm
finger = np.clip((t - 1.22) / 0.10, 0, 1)                         # the body's own fingertips all but touch: the leather is thin there
off = (LEATHER * (1 - 0.35 * finger) + SLACK * rise * fall + FOLD_H * ridge * env) * MM
G = Pf + N * off[:, None]
# between the fingers there is no room for two full thicknesses: where a point looks straight at more glove within
# 3 mm, the leather lies thinner there
_bvh = BVHTree.FromPolygons([tuple(v) for v in G], [tuple(int(k) for k in f) for f in Ts], all_triangles=True)
thin = 0
for i in np.where(t > 0.95)[0]:
    hit = _bvh.ray_cast(Vector(G[i] + N[i] * 2e-4), Vector(N[i]), 3.0 * MM)
    if hit[0] is not None:
        G[i] = Pf[i] + N[i] * (0.45 * MM)
        thin += 1
report["points_thinned_between_fingers"] = thin
pushed = 0
for i in range(len(G)):                                          # fairing rounds knuckles off: nowhere nearer the skin than 0.7 mm
    q = Vector(G[i])
    hit = SKIN.find_nearest(q)
    d = (q - hit[0]).dot(hit[1])
    floor = 0.5 if t[i] > 0.95 else 1.0
    if d < floor * MM:
        G[i] = np.array(q + hit[1] * (floor * MM - d))
        pushed += 1
report["points_pushed_clear_of_the_skin"] = pushed

# the cuff: one flat cut square to the forearm
keep_v = (G - (E + ax * CUFF_T * fore)) @ ax
glove = ml.Part()
vid, eid = {}, {}


def corner(i):
    if i not in vid:
        vid[i] = len(glove.verts)
        glove.verts.append(Vector(G[i]))
    return vid[i]


def crossing(a, b):
    k = (min(a, b), max(a, b))
    if k not in eid:
        f = keep_v[a] / (keep_v[a] - keep_v[b])
        eid[k] = len(glove.verts)
        glove.verts.append(Vector(G[a] + (G[b] - G[a]) * f))
    return eid[k]


for tri in Ts:
    vals = keep_v[tri]
    if vals.max() < 0:
        continue
    poly = []
    for k in range(3):
        a, b = int(tri[k]), int(tri[(k + 1) % 3])
        if keep_v[a] >= 0:
            poly.append(corner(a))
        if (keep_v[a] >= 0) != (keep_v[b] >= 0):
            poly.append(crossing(a, b))
    poly = [v for n, v in enumerate(poly) if v != poly[n - 1]]
    if len(poly) >= 3:
        glove.faces.append(tuple(poly))
        glove.tags.append(68)

# its cut edge, turned in for the leather's thickness
count = {}
for f in glove.faces:
    for a, b in zip(f, f[1:] + f[:1]):
        count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
rim = [(a, b) for f in glove.faces for a, b in zip(f, f[1:] + f[:1]) if count[(min(a, b), max(a, b))] == 1]
axis_v = Vector(ax)
centre = Vector(E + ax * CUFF_T * fore)
inner = {}
for a, b in rim:
    for v in (a, b):
        if v not in inner:
            p = glove.verts[v]
            r = (p - centre) - axis_v * (p - centre).dot(axis_v)
            inner[v] = len(glove.verts)
            glove.verts.append(p - r.normalized() * (LEATHER * MM * 0.9))
for a, b in rim:
    face = (a, b, inner[b], inner[a])
    pa, pb, pc = (glove.verts[k] for k in face[:3])
    glove.faces.append(face if (pb - pa).cross(pc - pa).dot(-axis_v) >= 0 else face[::-1])
    glove.tags.append(69)

ml.tidy(glove)
obj, tris = ml.make_object("MP_Glove", glove, "MP_Wraps", "MP_Wraps", tag_attr="MP_Region")

# ---- checks ---------------------------------------------------------------------------------------------------
gap = []
for v in glove.verts:
    hit = SKIN.find_nearest(v)
    gap.append((v - hit[0]).dot(hit[1]) / MM)
gap = np.array(gap)
report["off_skin_mm"] = dict(min=round(float(gap.min()), 2), median=round(float(np.median(gap)), 2), max=round(float(gap.max()), 2))
V_, F_ = ml.world_mesh(obj, True)
own, _pairs = ml.crossings({"MP_Glove": (V_, F_)})
report["self_crossings"] = own["MP_Glove"]
report["cut_into_the_skin"] = len(BVHTree.FromPolygons(V_, F_, all_triangles=True).overlap(SKIN))
ends = [v for v in glove.verts if abs((v - centre).dot(axis_v)) < 1e-5]
if ends:
    r_ = [((v - centre) - axis_v * (v - centre).dot(axis_v)).length / MM for v in ends]
    report["cuff_mm"] = dict(points=len(ends), across=[round(2 * min(r_), 1), round(2 * max(r_), 1)])
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-glove.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
