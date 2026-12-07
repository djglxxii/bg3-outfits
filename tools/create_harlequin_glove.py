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
- every opening is a turned hem of one even thickness, rolled over a round lip and run back under the cloth, and the
  cloth before the hand's two openings is drawn taut across the hollows there (garment review, 2026-12-06).

Object (collection HQ_GloveItem, material HQ_Glove, HQ_Region): HQ_Glove 70, its gold band 71, the hems 72.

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
KNUCKLE_PAST, THUMB_PAST = 4.0, 11.0                             # mm past the knuckles' line and the thumb's middle joint [mine]: 9 and 5 through
# 1.0.0.15 put both cuts in a web (the fingers' start about 6 past the knuckles; the thumb's cut is a clean 62 mm ring
# from 11, 8.8-10.9 mm off its axis, and took in the web at 5 and 8)
# the openings (garment review, 2026-12-06) [mine]: the cloth runs straight across the hollows of the section in the last
# BRIDGE_ZONE / THUMB_ZONE mm before the knuckle and thumb cuts (the thumb's within THUMB_TUBE of its axis); the thumb's
# cut reaches THUMB_R round its axis; the cloth lifts LIFT_MAX at most (the palm's hollow by the
# thumb is 11 mm deep, and a glove bridges it only in part); every
# opening is a turned hem HEM_T thick that runs HEM_BACK back under the cloth and stays HEM_SKIN off the skin; a cut point
# under SLIVER mm from a vertex is welded to it
BRIDGE_ZONE, THUMB_ZONE, THUMB_R, THUMB_TUBE, LIFT_MAX = 10.0, 6.0, 16.0, 16.0, 3.0
HEM_T, HEM_BACK, HEM_SKIN, SLIVER = 0.8, 1.5, 0.25, 0.35
SNAP_MAX = 1.0                  # the most an edge point moves onto the taut line (mm) [mine: the waver the review saw]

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

# the cuts, as one field (> 0 kept): the top, square to the upper arm; across the hand, a plane square to it through the
# knuckles; across the thumb, a plane square to it past its middle joint, only within THUMB_R of the thumb's axis
k_i, k_p = J("IndexFinger1_R"), J("PinkyFinger1_R")
k_line = (k_i - k_p) / np.linalg.norm(k_i - k_p)
hand = (k_i + k_p) / 2 - W
n_f = hand - (hand @ k_line) * k_line
n_f /= np.linalg.norm(n_f)
t2, t3 = J("ThumbFinger2_R"), J("ThumbFinger3_R")
n_t = (t3 - t2) / np.linalg.norm(t3 - t2)
from mathutils.kdtree import KDTree  # noqa: E402
from mathutils.geometry import convex_hull_2d  # noqa: E402
kd = KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p, i)
kd.balance()
near = np.array([kd.find(p)[1] for p in Pf])
w_thumb = wt[near]


LINES = {}


def taut(origin, normal, e1, zone, use, what, harmonics=10):
    """Cloth round an opening is taut round it, as a hem is: the opening is one smooth line, the convex hull of the
    section at the cut (the cloth within 1 mm of it) as a radius round its middle, smoothed to `harmonics` waves round
    the opening. In the last `zone` mm before the cut each point moves straight out from that middle to the line (never
    in, LIFT_MAX at most), fully at the cut and past it, so the hem crosses the hollows between the knuckles straight.
    Garment review, 2026-12-06: through 1.0.0.15 the edge followed the skin down into each finger web; a hull taken slab
    by slab left it wavering in and out (the fresh-eyes review of 1.0.0.16: "a lettuce edge")."""
    global G
    e1 = e1 - (e1 @ normal) * normal
    e1 = e1 / np.linalg.norm(e1)
    e2 = np.cross(normal, e1)
    d = G - origin
    sv, xy = d @ normal / MM, np.stack([d @ e1, d @ e2], 1)
    w = ml.smoothstep_array(-zone, 0.0, sv) * use * (sv <= 3.0)            # what lies further past the cut is cut away
    ring = np.where(use & (np.abs(sv) <= 1.0))[0]
    H = xy[[ring[k] for k in convex_hull_2d([tuple(q) for q in xy[ring]])]]
    A, B = H, np.roll(H, -1, 0)
    cr = A[:, 0] * B[:, 1] - B[:, 0] * A[:, 1]
    c = ((A + B) * cr[:, None]).sum(0) / (3 * cr.sum())
    th = np.linspace(0, math.tau, 720, endpoint=False)
    r_h = np.zeros(len(th))
    E = B - A
    AC = A - c
    for k, t0 in enumerate(th):
        u = np.array([math.cos(t0), math.sin(t0)])
        den = u[0] * E[:, 1] - u[1] * E[:, 0]
        ok = np.abs(den) > 1e-12
        t_ = np.where(ok, (AC[:, 0] * E[:, 1] - AC[:, 1] * E[:, 0]) / np.where(ok, den, 1), -1)
        s_ = np.where(ok, (AC[:, 0] * u[1] - AC[:, 1] * u[0]) / np.where(ok, den, 1), -1)
        r_h[k] = t_[(t_ > 0) & (s_ >= -1e-9) & (s_ <= 1 + 1e-9)].max()
    def lowpass(v):
        F = np.fft.rfft(v)
        F[harmonics + 1:] = 0
        return np.fft.irfft(F, len(th))
    # A smoothed line undershoots the knuckles' tops, and there the edge kept the skin's own wobble between stretches of
    # the smooth line (the fresh-eyes review of 1.0.0.16's second run: "kinks and slack ripples"). Smooth the line's
    # envelope instead: lift it to the hull wherever it dips under, smooth again, until it clears the hull everywhere
    r_s = lowpass(r_h)
    for _ in range(60):
        r_s = lowpass(np.maximum(r_s, r_h))
    r_s = r_s + max(float((r_h - r_s).max()), 0.0)
    q = xy - c
    r = np.hypot(q[:, 0], q[:, 1])
    ang = np.mod(np.arctan2(q[:, 1], q[:, 0]), math.tau)
    target = np.interp(ang, np.append(th, math.tau), np.append(r_s, r_s[0]))
    lift = np.minimum(np.maximum(target - r, 0.0), LIFT_MAX * MM) * w
    u = q / np.maximum(r, 1e-12)[:, None]
    D = (u[:, :1] * e1 + u[:, 1:] * e2) * lift[:, None]
    G = G + D
    LINES[what] = (origin, normal, c, e1, e2, th, r_s)
    moved = lift / MM
    loop = np.stack([np.cos(th) * r_s, np.sin(th) * r_s], 1)
    line = float(np.linalg.norm(loop - np.roll(loop, 1, 0), axis=1).sum())
    report[f"taut_{what}"] = dict(points=int((moved > 0.05).sum()), most_mm=round(float(moved.max()), 2), line_mm=round(line / MM),
                                  line_over_hull_mm=[round(float((r_s - r_h).min()) / MM, 2), round(float((r_s - r_h).max()) / MM, 2)],
                                  capped=int(((target - r) * w > LIFT_MAX * MM).sum()), capped_kept=int((((target - r) * w > LIFT_MAX * MM) & (sv <= -0.5)).sum()))


K_C = k_i + n_f * KNUCKLE_PAST * MM
T_C = t2 + n_t * THUMB_PAST * MM
_dt = G - t2
r_thumb = np.linalg.norm(_dt - np.outer(_dt @ n_t, n_t), axis=1)
taut(K_C, n_f, k_line, BRIDGE_ZONE, w_thumb < 0.2, "knuckles")
taut(T_C, n_t, k_line, THUMB_ZONE, r_thumb < THUMB_TUBE * MM, "thumb")
_dt = G - t2
r_thumb = np.linalg.norm(_dt - np.outer(_dt @ n_t, n_t), axis=1)
f_top = (G - TOP_C) @ axu
f_fing = np.where(w_thumb >= 0.5, 1.0, -((G - K_C) @ n_f))
f_thumb = np.maximum(-((G - T_C) @ n_t), r_thumb - THUMB_R * MM)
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
# a cut through a point a hair from a vertex leaves a sliver: the puckers in the top rim through 1.0.0.15 (garment review,
# 2026-12-06: 323 edges under 0.4 mm). Weld them first
report["cut_slivers_welded"] = ml.tidy(glove, weld=SLIVER * MM)

# every opening a turned hem of one even thickness (garment review, 2026-12-06: through 1.0.0.15 each edge was turned
# straight to the skin, so its thickness followed the gap and pinched where the glove came close): the cloth rolls over
# a round lip at the cut and runs back HEM_BACK under itself, HEM_T in from the outside
count, owner = {}, {}
for fi, f in enumerate(glove.faces):
    for a, b in zip(f, f[1:] + f[:1]):
        k = (min(a, b), max(a, b))
        count[k] = count.get(k, 0) + 1
        owner[k] = fi
rim = [(a, b) for f in glove.faces for a, b in zip(f, f[1:] + f[:1]) if count[(min(a, b), max(a, b))] == 1]
# Each cut point is averaged between a point on the taut line and one behind it that kept the skin's bumps, so the edge
# still wavered by about a millimetre (the fresh-eyes review of 1.0.0.16's second run). Put the edge's points on the
# line itself: in the cut's plane, at the line's radius for their angle
snapped = {}
for what, (o_, n_, c_, e1_, e2_, th_, r_s_) in LINES.items():
    for v in {k for e in rim for k in e}:
        p = np.array(glove.verts[v])
        if abs(float((p - o_) @ n_)) > 0.3 * MM:
            continue
        q = np.array([(p - o_) @ e1_, (p - o_) @ e2_]) - c_
        a_ = math.atan2(q[1], q[0]) % math.tau
        r_new = float(np.interp(a_, np.append(th_, math.tau), np.append(r_s_, r_s_[0])))
        r_old = float(np.hypot(*q))
        if what == "thumb" and r_new < r_old:              # the thumb's opening is also cut round, past the plane
            continue
        # no more than the waver: where the line bridges a deep hollow (the palm side's finger bases, up to 6.7 mm) the
        # cloth keeps the capped lift; moved further, the edge crossed the cloth behind it (120 crossings)
        r_new = min(r_new, r_old + SNAP_MAX * MM)
        glove.verts[v] = glove.verts[v] + Vector(tuple((e1_ * q[0] + e2_ * q[1]) / max(r_old, 1e-12) * (r_new - r_old)))
        snapped.setdefault(what, []).append((r_new - r_old) / MM)
report["edge_on_the_line_mm"] = {k: dict(points=len(x), most_in=round(min(x), 2), most_out=round(max(x), 2)) for k, x in snapped.items()}


def fnorm(f):
    """A face's normal by Newell's sum: a cut face can start with three points nearly in a line."""
    n_ = Vector()
    for a, b in zip(f, f[1:] + f[:1]):
        n_ += glove.verts[a].cross(glove.verts[b])
    return n_.normalized()


nrm, out = {}, {}
for a, b in rim:
    fo = glove.faces[owner[(min(a, b), max(a, b))]]
    n_ = fnorm(fo)
    c_own = sum((glove.verts[k] for k in fo), Vector()) / len(fo)
    e_ = (glove.verts[b] - glove.verts[a]).normalized()
    u_ = e_.cross(n_)
    if u_.dot((glove.verts[a] + glove.verts[b]) / 2 - c_own) < 0:
        u_ = -u_
    for v in (a, b):
        nrm[v] = nrm.get(v, Vector()) + n_
        out[v] = out.get(v, Vector()) + u_
for v in nrm:
    n_ = nrm[v].normalized()
    u_ = out[v] - n_ * out[v].dot(n_)
    nrm[v], out[v] = n_, u_.normalized()
# the hem's section, from the outer face at the cut round the lip to the inner face under it: (along the outward edge,
# along the normal), in units of the hem's thickness; then back under the cloth, following it, HEM_BACK mm
PROFILE = [(0.30, -0.10), (0.50, -0.50), (0.30, -0.90), (0.0, -1.0)]
BACK = (HEM_BACK,)
_outer = [f for f, tg in zip(glove.faces, glove.tags) if tg != 72]
CLOTH_T = BVHTree.FromPolygons([tuple(v) for v in glove.verts], [tuple(f) for f in _outer])


def room(p, n):
    """Space under the cloth at p along -n, less HEM_SKIN: the nearest skin, or the skin straight under it if further."""
    hit = SKIN.find_nearest(p)
    d = (p - hit[0]).dot(hit[1])
    ray = SKIN.ray_cast(p, -n, 0.01)
    if ray[0] is not None:
        d = max(d, min((p - ray[0]).length, 2 * d + HEM_T * MM))
    return d - HEM_SKIN * MM


rings = {}
thin_hem = 0
hem_t = {}
for v in nrm:
    p = glove.verts[v]
    t_ = min(HEM_T * MM, max(room(p, nrm[v]), 0.1 * MM))
    under = []
    for back in BACK:
        q, n_q = CLOTH_T.find_nearest(p - out[v] * back * MM)[:2]
        n_q = n_q if n_q.dot(nrm[v]) > 0 else -n_q
        under.append((q, n_q))
        t_ = min(t_, max(room(q, n_q), 0.1 * MM))
    thin_hem += t_ < HEM_T * MM - 1e-6
    which = "top" if abs(float((np.array(p) - TOP_C) @ axu)) < 2 * MM else ("thumb" if abs(float((np.array(p) - T_C) @ n_t)) < 2 * MM else "knuckles")
    hem_t.setdefault(which, []).append(t_ / MM)
    rows = []
    for du, dn in PROFILE:
        rows.append(len(glove.verts))
        glove.verts.append(p + out[v] * du * t_ + nrm[v] * dn * t_)
    for q, n_q in under:
        rows.append(len(glove.verts))
        glove.verts.append(q - n_q * t_)
    rings[v] = rows
report["hem_points_thinner_than_HEM_T"] = int(thin_hem)
report["hem_mm"] = {k: dict(points=len(x), min=round(min(x), 2), median=round(float(np.median(x)), 2)) for k, x in hem_t.items()}
n_rim = 0
for a, b in rim:
    ra, rb = [a] + rings[a], [b] + rings[b]
    for k in range(len(ra) - 1):
        glove.faces.append((rb[k], ra[k], ra[k + 1], rb[k + 1]))       # the owner face runs a -> b: the hem continues it
        glove.tags.append(72)
        n_rim += 1
report["hem_faces"] = n_rim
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
