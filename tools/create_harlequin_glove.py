"""Harlequin Outfit, stage 3: the glove (HUM_F, projects/harlequin-glove; Underwear slot).

One long fingerless glove on her right arm (workbench -x), black satin with a thin gold band at its top (the user,
2026-12-01: "one glove"; the source picture: the glove from the middle of the upper arm to the knuckles, the fingers and
the thumb bare). It lies over the drawn arm: no mask.

A fork of tools/create_mosh_pit_glove.py, the glove that passed in game: the arm's own shape, split as smooth patches and
faired (so it does not carry the body's facets), a cloth's thickness outside the skin. What differs:
- it runs up past the elbow: cut square to the upper arm, TOP_T of the way from the shoulder joint to the elbow
  [source: the top at about half the upper arm];
- fingerless: one flat cut across the four fingers just past the knuckles and one across the thumb past its middle
  joint, so each finger and the thumb come out of their own opening;
- no gathered folds (satin, drawn smooth in the source but for creases at the elbow, which the arm's own bend gives);
- the top GOLD_W is the gold band, standing GOLD_OUT prouder;
- every cut edge is turned in toward the skin.

Object (collection HQ_GloveItem, material HQ_Glove, HQ_Region): HQ_Glove 70, its gold band 71, the turned edges 72.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/create_harlequin_glove.py -- [--save]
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
REVIEW = ROOT / "projects/harlequin-glove/review"
report = {}

CLOTH, TOP_T, GOLD_W, GOLD_OUT = 1.0, 0.47, 8.0, 0.0             # mm off the skin; the top along the upper arm; the band mm wide, mm prouder [mine]
# GOLD_OUT is 0 since 1.0.0.9: raised 0.5 mm in the mesh, whose triangles there are 4 to 13 mm, the band's rounded top caught
# the light in facets and its highlight ended on a slant (the user's close-up, 2026-12-01: "is this a defect?"). The band's
# relief is in the normal map now (tools/texture_harlequin_glove.py), even all the way round.
KNUCKLE_PAST, THUMB_PAST = 9.0, 5.0                              # mm past the knuckles' line and the thumb's middle joint [mine]

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
P = np.array([tuple(v) for v in BV])
T = np.array(BF)
J = lambda n: np.array(rig.matrix_world @ rig.data.bones[n].head_local)
SH, E, W = J("Shoulder_R"), J("Elbow_R"), J("Wrist_R")
upper, fore = float(np.linalg.norm(E - SH)), float(np.linalg.norm(W - E))
axu, ax = (E - SH) / upper, (W - E) / fore
TOP_C = SH + axu * TOP_T * upper

names = {g.index: g.name for g in body.vertex_groups}
arm = {i for i, n in names.items() if (n.endswith("_R") or "_R_" in n) and any(k in n for k in ("Shoulder", "Elbow", "Wrist", "Finger"))}
thumb = {i for i, n in names.items() if n.startswith("ThumbFinger") and n.endswith("_R")}
wr = np.array([sum(g.weight for g in v.groups if g.group in arm) for v in body.data.vertices])
wt = np.array([sum(g.weight for g in v.groups if g.group in thumb) for v in body.data.vertices])
u_along = (P - SH) @ axu / upper
sel = T[(wr[T] >= 0.5).all(1) & (u_along[T] >= TOP_T - 0.10).all(1)]
Tw = tl.weld(P, sel)
Ps, Ts = tl.pn_subdivide(P, Tw, 2)                               # smooth patches: the body's facets are not the glove's
edges = tl.edges_of(Ts)
zone = (~tl.border_of(Ps, Ts)).astype(float)
Pf = tl.fair(Ps, edges, 3, zone)
N = tl.vnormals(Pf, Ts)
report["arm_triangles"] = dict(body=int(len(Tw)), glove_before_the_cuts=int(len(Ts)))

t = (Pf - E) @ ax / fore                                          # along the forearm: 1 at the wrist
top_mm = (Pf - TOP_C) @ axu / MM                                  # mm below the top cut
band = np.clip(1 - np.abs(top_mm - GOLD_W / 2) / (GOLD_W / 2 + 1.0), 0, 1) ** 0.5 * (top_mm < GOLD_W + 1.0)
off = (CLOTH + GOLD_OUT * band) * MM
G = Pf + N * off[:, None]
# between the fingers there is no room for two full thicknesses: where a point looks straight at more glove within
# 3 mm, the cloth lies thinner there
_bvh = BVHTree.FromPolygons([tuple(v) for v in G], [tuple(int(k) for k in f) for f in Ts], all_triangles=True)
thin = 0
for i in np.where(t > 0.95)[0]:
    hit = _bvh.ray_cast(Vector(G[i] + N[i] * 2e-4), Vector(N[i]), 3.0 * MM)
    if hit[0] is not None:
        G[i] = Pf[i] + N[i] * (0.45 * MM)
        thin += 1
report["points_thinned_between_fingers"] = thin
pushed = 0
for i in range(len(G)):                                          # fairing rounds the elbow and knuckles off: nowhere nearer the skin than this
    q = Vector(G[i])
    hit = SKIN.find_nearest(q)
    d = (q - hit[0]).dot(hit[1])
    floor = 0.5 if t[i] > 0.95 else 1.0
    if d < floor * MM:
        G[i] = np.array(q + hit[1] * (floor * MM - d))
        pushed += 1
report["points_pushed_clear_of_the_skin"] = pushed

# the cuts, as one field (> 0 kept): the top, square to the upper arm; across the fingers, a plane through the index and
# little fingers' knuckles, square to the hand, KNUCKLE_PAST beyond them; across the thumb past its middle joint
k_i, k_p = J("IndexFinger1_R"), J("PinkyFinger1_R")
k_line = (k_i - k_p) / np.linalg.norm(k_i - k_p)
hand = (k_i + k_p) / 2 - W
n_f = hand - (hand @ k_line) * k_line
n_f /= np.linalg.norm(n_f)
t2, t3 = J("ThumbFinger2_R"), J("ThumbFinger3_R")
n_t = (t3 - t2) / np.linalg.norm(t3 - t2)
# each glove point's thumb share, from the nearest body vertex
from mathutils.kdtree import KDTree  # noqa: E402
kd = KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p, i)
kd.balance()
near = np.array([kd.find(p)[1] for p in Pf])
is_thumb = wt[near] >= 0.5
f_top = (G - TOP_C) @ axu
f_fing = np.where(is_thumb, 1.0, -((G - (k_i + n_f * KNUCKLE_PAST * MM)) @ n_f))
f_thumb = np.where(is_thumb, -((G - (t2 + n_t * THUMB_PAST * MM)) @ n_t), 1.0)
keep_v = np.minimum(np.minimum(f_top, f_fing), f_thumb)
band_v = top_mm < GOLD_W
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
        glove.tags.append(71 if band_v[tri].all() else 70)

# the cut edges, turned in toward the skin
count, owner = {}, {}
for fi, f in enumerate(glove.faces):
    for a, b in zip(f, f[1:] + f[:1]):
        k = (min(a, b), max(a, b))
        count[k] = count.get(k, 0) + 1
        owner[k] = fi
rim = [(a, b) for f in glove.faces for a, b in zip(f, f[1:] + f[:1]) if count[(min(a, b), max(a, b))] == 1]
inner = {}
for a, b in rim:
    for v in (a, b):
        if v not in inner:
            p = glove.verts[v]
            hit = SKIN.find_nearest(p)
            d = (p - hit[0]).dot(hit[1])
            inner[v] = len(glove.verts)
            glove.verts.append(p - hit[1] * max(d - 0.15 * MM, 0.0))
n_rim = 0
for a, b in rim:
    fo = glove.faces[owner[(min(a, b), max(a, b))]]
    c_own = sum((glove.verts[k] for k in fo), Vector()) / len(fo)
    face = (a, b, inner[b], inner[a])
    pa, pb, pc = (glove.verts[k] for k in face[:3])
    away = (pa + pb) / 2 - c_own                                 # the open side: away from the face the edge belongs to
    glove.faces.append(face if (pb - pa).cross(pc - pa).dot(away) >= 0 else face[::-1])
    glove.tags.append(72)
    n_rim += 1
report["rim_edges"] = n_rim

ml.tidy(glove)
# in the thumb's web two turned edges meet at a sharp angle and their faces cross: those few turned faces are left out
_tr, _own = ml.tree_any(glove.verts, glove.faces)
_k = ml.keyed(glove.verts, [tuple(f) for f in glove.faces])
_bad = set()
for p_, q_ in _tr.overlap(_tr):
    a_, b_ = _own[p_], _own[q_]
    if a_ < b_ and not (_k[a_] & _k[b_]):
        _bad |= {f for f in (a_, b_) if glove.tags[f] == 72}
glove.faces = [f for i, f in enumerate(glove.faces) if i not in _bad]
glove.tags = [t_ for i, t_ in enumerate(glove.tags) if i not in _bad]
report["turned_faces_left_out"] = len(_bad)
ml.tidy(glove)
obj, tris = ml.make_object("HQ_Glove", glove, "HQ_GloveItem", "HQ_Glove", tag_attr="HQ_Region")

# ---- checks ---------------------------------------------------------------------------------------------------
gap = []
for v in glove.verts:
    hit = SKIN.find_nearest(v)
    gap.append((v - hit[0]).dot(hit[1]) / MM)
gap = np.array(gap)
report["off_skin_mm"] = dict(min=round(float(gap.min()), 2), median=round(float(np.median(gap)), 2), max=round(float(gap.max()), 2))
V_, F_ = ml.world_mesh(obj, True)
own, _pairs = ml.crossings({"HQ_Glove": (V_, F_)})
report["self_crossings"] = own["HQ_Glove"]
report["cut_into_the_skin"] = len(BVHTree.FromPolygons(V_, F_, all_triangles=True).overlap(SKIN))
ends = [v for v in glove.verts if abs((v - Vector(TOP_C)).dot(Vector(axu))) < 1e-5]
if ends:
    r_ = [((v - Vector(TOP_C)) - Vector(axu) * (v - Vector(TOP_C)).dot(Vector(axu))).length / MM for v in ends]
    report["top_mm"] = dict(points=len(ends), across=[round(2 * min(r_), 1), round(2 * max(r_), 1)], z=round(float(TOP_C[2]), 3))
report["length_mm"] = round((upper * (1 - TOP_T) + fore + float(np.linalg.norm((k_i + k_p) / 2 - W))) / MM + KNUCKLE_PAST)
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-glove.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
