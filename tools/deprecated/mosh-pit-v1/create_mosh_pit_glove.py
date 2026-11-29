"""Mosh Pit Wraps and Glove, stage 3 step 5: the glove on the right hand (HUM_F, underwear slot,
projects/mosh-pit-wraps; plan 4.3, 5.2, 6). Runs after create_mosh_pit_forearm_strap.py (saved).

What the references give, and what this script takes:
- A short gauntlet of soft-gloss black leather on the right hand only: five full fingers, a thumb inset, the wrist and
  fingers fitted, the cuff a little loose, a plain rolled lip larger than the wrist [spec item 6; images 09, 17].
- Where (the turnaround's right arm straightened, fingertip to fingertip, as for the strap): the cuff's top 8.0 cm below
  the elbow joint [turnaround; the spec's "around halfway" would be 11.8 cm].
- How far off the skin: 1.5 mm on the hand and fingers [plan 5.2; spec "wrist and fingers fitted"]. Up the forearm
  the turnaround's glove is wider than the body's arm by 7 mm a side at the wrist, 8-9.5 mid-forearm and 4-5 just under
  the cuff's top (straightened, both at 0.5 mm a pixel; its hand is curled unlike the body's, so its hand isn't
  compared). Taken, smoothed: 1.5 mm to 2 cm past the wrist joint, 7 at 1 cm above it, 9 at 6 cm, 8 at 10, 5 at 14,
  4.5 at the cuff [turnaround; the ramp across the wrist mine].
- The lip a roll 3 mm thick [spec "softly faced cuff ~0.3 cm thick"] curling inward over the edge, its facing 6 mm down
  inside [mine]; the item's shader is two-sided [plan 5.4], so the shell needs no lining.
- The leather's bunching on the forearm, the knuckle and wrist wrinkles and the seams go in the maps [plan 5.8].

Method (ml.distance_grid, ml.surface_nets): the skin's distance on a 1 mm grid, its level set at the offset above, cut
at the cuff's plane, gives a closed shell that joins between the fingers at their webs as a glove's leather does
(fingers come within 1.9-3.4 mm of each other there, so tubes 1.5 mm off each would cross). Blender's QuadriFlow
remeshes it into quads of our own (the body's faces aren't copied: the mesh can be committed); faces with two sides on
its edge are cleared, its vertices relaxed and put back on the level set, the edge laid on the cuff's plane. Then:
- round the fingers, every side whose middle comes within 1.2 mm of the skin is cut in two (QuadriFlow's 7-9 mm faces
  are six or seven round a finger and chord 0.8 mm in), and the faces over any skin vertex still under 1 mm are pushed
  out (447 vertices, at most 0.5 mm);
- across the wrist the shell is relaxed one way only, out of the hollows: the offset of the wrist's crease came out
  pinched where the skin is smooth;
- the edge is split to twice its steps and its outline kept to its first 8 harmonics (the exact offset of the body's
  flat-faced forearm read as a 19-sided tube from inside), and the lip rolled from it.

Shown 2026-11-28 (stage3e-glove.png, stage3e-glove-vs-turnaround.png); the user: "I approve. continue". Saved.

Objects (collection MP_Wraps, material MP_Wraps, face attribute MP_Region):
  MP_Glove  shell 98, lip 99

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_glove.py -- [--faces=3500] [--h=1.0] [--cut=<mm, 1.2>] [--refine=3]
      [--push=<mm, 3>] [--bridge=<rounds, 24>] [--save]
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = ml.MM
COLL, MAT, ATTR = "MP_Wraps", "MP_Wraps", "MP_Region"
REGIONS = dict(shell=98, lip=99)
REPORT = ROOT / "projects/mosh-pit-wraps/review/stage3e-glove.json"
T0 = time.time()

# ------------------------------------------------------------------------------------------------ design
TOP_BELOW_ELBOW = 80 * MM                       # the roll's top [turnaround]
OFF_T = np.array([-20, 10, 60, 100, 140, 160]) * MM     # from the wrist joint, + toward the elbow
OFF_MM = np.array([1.5, 7, 9, 8, 5, 4.5]) * MM          # [plan; turnaround, smoothed]
LIP_R, FACING = 1.5 * MM, 6 * MM                # [spec]; [mine]
H = float(OPT.get("h", 1.0)) * MM               # the distance grid [mine]
FACES = int(OPT.get("faces", 3500))             # QuadriFlow's target [mine]
RELAX = 12                                      # relax-and-project rounds [mine]
RIM_HARMONICS = 8                               # the rim's outline kept to these harmonics round it [mine]

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
W = rig.matrix_world @ rig.data.bones["Wrist_R"].head_local
E = rig.matrix_world @ rig.data.bones["Elbow_R"].head_local
A = (E - W).normalized()
Wn, An = np.array(W), np.array(A)
T_TOP = (E - W).length - TOP_BELOW_ELBOW        # t of the roll's top, from the wrist joint
T_EDGE = T_TOP - LIP_R                          # the shell's edge, where the roll starts


def t_of(P):
    return (np.asarray(P) - Wn) @ An


def off(t):
    return np.interp(t, OFF_T, OFF_MM)


# ------------------------------------------------------------------------------------------------ the field
BV, BF = ml.world_mesh(body, triangles=True)
BV, BF = np.asarray(BV), np.asarray(BF)
tv = t_of(BV)
near = (BV[:, 0] < -0.25) & (tv > -0.25) & (tv < T_EDGE + 30 * MM)     # her right hand and forearm
FK = BF[near[BF].all(axis=1)]
TREE = BVHTree.FromPolygons([Vector(v) for v in BV], FK.tolist(), all_triangles=True)
pts = BV[np.unique(FK)]
lo, hi = pts.min(0) - (OFF_MM.max() + 5 * MM), pts.max(0) + (OFF_MM.max() + 5 * MM)
D, axes = ml.distance_grid(TREE, lo, hi, H, OFF_MM.max() + 2 * H)
G = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
T = t_of(G)
del G
FIELD = np.maximum(D - off(T), T - (T_EDGE + 2 * MM))
del T, D
verts, quads = ml.surface_nets(FIELD, lo, H)
del FIELD
print("OUT nets", len(verts), "vertices", len(quads), "quads", round(time.time() - T0, 1), "s")

# the cap on the plane goes; the outer sheet is the component reaching furthest from the forearm's line
fc = verts[quads].mean(1)
nq = np.cross(verts[quads[:, 1]] - verts[quads[:, 0]], verts[quads[:, 2]] - verts[quads[:, 1]])
nq /= np.linalg.norm(nq, axis=1)[:, None] + 1e-15
quads = quads[~((nq @ An > 0.7) & (t_of(fc) > T_EDGE + 2 * MM - 1.5 * H))]
comp = ml.mesh_components(quads.tolist(), len(verts))
far = int(np.argmax(np.linalg.norm(np.cross(verts - Wn, An), axis=1)))
quads = quads[comp == comp[np.flatnonzero((quads == far).any(1))[0]]]
used = np.unique(quads)
ix = np.full(len(verts), -1)
ix[used] = np.arange(len(used))
verts, quads = verts[used], ix[quads]

# ------------------------------------------------------------------------------------------------ QuadriFlow
me = bpy.data.meshes.new("MP_GloveNets")
me.from_pydata([tuple(v) for v in verts], [], quads.tolist())
me.update()
tmp = bpy.data.objects.new("MP_GloveNets", me)
bpy.context.scene.collection.objects.link(tmp)
me.transform(Matrix.Scale(100.0, 4))           # its check refuses edges under 0.1 mm, which a 1 mm grid makes
with bpy.context.temp_override(active_object=tmp, object=tmp, selected_objects=[tmp]):
    res = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False, use_preserve_sharp=False,
                                           use_preserve_boundary=True, preserve_attributes=False, smooth_normals=False,
                                           mode="FACES", target_faces=FACES, seed=0)
if res != {"FINISHED"}:
    raise SystemExit(f"QuadriFlow: {res}")
tmp.data.transform(Matrix.Scale(0.01, 4))
bm = bmesh.new()
bm.from_mesh(tmp.data)
bm.verts.ensure_lookup_table()
P = np.array([tuple(tmp.matrix_world @ v.co) for v in bm.verts])
FACES_Q = [tuple(v.index for v in f.verts) for f in bm.faces]
NB = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
bm.free()
bpy.data.objects.remove(tmp)
bpy.data.meshes.remove(me)
print("OUT quadriflow", len(FACES_Q), "faces", round(time.time() - T0, 1), "s")

# Faces with two or more sides on the edge: their corners all lie on the cuff's plane once the edge is laid there, and they
# went flat, folded 100-154 degrees against the row below (and tidy's split of such a quad crossed the lip). A vertex
# between two edge sides and in no other face leaves its face (a quad becomes a triangle); a triangle with two edge
# sides goes. Repeated until every face has one side on the edge at most.
def edge_sides(faces):
    n = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            n[k] = n.get(k, 0) + 1
    return {k for k, c in n.items() if c == 1}


taken, dropped = 0, 0
while True:
    BE = edge_sides(FACES_Q)
    n_faces = np.zeros(len(P), int)
    for f in FACES_Q:
        n_faces[list(f)] += 1
    out, changed = [], False
    for f in FACES_Q:
        k = len(f)
        lone = [f[i] for i in range(k) if n_faces[f[i]] == 1
                and (min(f[i - 1], f[i]), max(f[i - 1], f[i])) in BE
                and (min(f[i], f[(i + 1) % k]), max(f[i], f[(i + 1) % k])) in BE]
        if not lone:
            out.append(f)
        elif k > 3:
            out.append(tuple(v for v in f if v != lone[0]))
            taken, changed = taken + 1, True
        else:
            dropped, changed = dropped + 1, True
    FACES_Q = out
    if not changed:
        break
# the edge loop, in order round the arm
nxt = {}
for a, b in edge_sides(FACES_Q):
    nxt.setdefault(a, []).append(b)
    nxt.setdefault(b, []).append(a)
if any(len(v) != 2 for v in nxt.values()):
    raise SystemExit("the cuff's edge touches itself")
start = next(iter(nxt))
loop, prev = [start], None
while True:
    c = [v for v in nxt[loop[-1]] if v != prev]
    if c[0] == loop[0]:
        break
    prev = loop[-1]
    loop.append(c[0])
if len(loop) != len(nxt):
    raise SystemExit(f"the cuff's edge is {len(nxt)} vertices but its loop {len(loop)}: more than one opening")
NB = [set() for _ in P]
for f in FACES_Q:
    for a, b in zip(f, f[1:] + f[:1]):
        NB[a].add(b)
        NB[b].add(a)
NB = [sorted(n) if n else [i] for i, n in enumerate(NB)]
on_edge = np.zeros(len(P), bool)
on_edge[loop] = True
print("OUT edge faces: corners taken out", taken, "triangles dropped", dropped, "; edge", len(loop), "vertices")


# ------------------------------------------------------------------------------------------------ relax and project
def project(P, extra=None):
    """Each vertex to its offset from the skin (plus `extra`), along the line from its nearest skin point."""
    out = P.copy()
    for i, p in enumerate(P):
        loc, nrm, _, d = TREE.find_nearest(Vector(p))
        u = Vector(p) - loc
        u = u / u.length if u.length > 0.2 * MM and u.dot(nrm) > 0 else nrm
        out[i] = np.array(loc + u * (float(off(t_of(p))) + (0.0 if extra is None else float(extra[i]))))
    return out


def even_edge(P):
    """The edge loop on the cuff's plane, its vertices at equal steps round it (QuadriFlow keeps the nets' ragged edge,
    and the lip rolled from uneven steps folded)."""
    Q = P[loop]
    Q = Q + np.outer(T_EDGE - t_of(Q), An)
    closed = np.vstack([Q, Q[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))]
    want = np.linspace(0, s[-1], len(loop) + 1)[:-1]
    P[loop] = np.stack([np.interp(want, s, closed[:, a]) for a in range(3)], 1)
    return P


# Inner vertices are held EDGE_GAP under the edge's plane: QuadriFlow left some 0.3 mm from it, and their faces lay flat
# on the plane, folded 50-70 degrees against the lip.
EDGE_GAP = 2.5 * MM                             # [mine]


def hold_under_edge(P):
    tp = t_of(P)
    hi = ~on_edge & (tp > T_EDGE - EDGE_GAP)
    P[hi] -= np.outer(tp[hi] - (T_EDGE - EDGE_GAP), An)
    return P


for _ in range(RELAX):
    M = np.array([P[n].mean(0) for n in NB])
    k = len(loop)
    M[loop] = (P[[loop[i - 1] for i in range(k)]] + P[[loop[(i + 1) % k] for i in range(k)]]) / 2
    P = P + 0.5 * (M - P)
    P = project(hold_under_edge(P))
    P = even_edge(P)


# ------------------------------------------------------------------------------------------------ the skin's clearance
CLEAR, PUSH_MAX = 1.0 * MM, float(OPT.get("push", 3.0)) * MM     # [mine]
_bn = body.matrix_world.to_3x3()
SKIN_I = np.flatnonzero(near & (tv < T_EDGE - FACING - 5 * MM))          # clear of the lip's facing
SKIN = [(Vector(BV[i]), (_bn @ body.data.vertices[i].normal).normalized()) for i in SKIN_I]


def skin_clearance(P, faces):
    """Per skin vertex: (its clearance under the glove, the glove face over it), along its own normal: a ray from 3 mm
    under the skin outward, to the first glove face it leaves through. The nearest face won't do: between two fingers
    it can be the next finger's, facing away, and read as skin outside (pushed out, it ran away to 29 mm)."""
    tris, owner = ml.any_tris(faces)
    gt = BVHTree.FromPolygons([Vector(p) for p in P], tris, all_triangles=True)
    out = []
    for v, n in SKIN:
        o = v - n * 3 * MM
        for _ in range(4):
            loc, fn, k, d = gt.ray_cast(o, n, 25 * MM)
            if loc is None:
                break
            if fn.dot(n) > 0:
                out.append(((loc - v).dot(n), owner[k]))
                break
            o = loc + n * 0.01 * MM
    return out


# ------------------------------------------------------------------------------------------------ finer round the fingers
# QuadriFlow's faces are one size, 7-9 mm: six or seven round a finger, and each side chords 0.8 mm inside the level set,
# so with every vertex 1.5 mm off the skin, 729 of 1,813 skin vertices were under 1 mm along their normals and the skin
# came 1.4 mm through. Pushing those faces out moved 1,066 vertices up to 3 mm. Instead every edge whose middle comes
# nearer the skin than CUT_D is cut in two, the new vertex put on the level set, for a few rounds: the sides round a
# finger are cut, the ones along it aren't, so a quad becomes two. The push below takes what is left. (Cutting all four
# sides of each face over a short skin vertex made 17k triangles; adding faces whose centre sagged, 28k.)
CUT_D = float(OPT.get("cut", 1.2)) * MM         # clearance 1.0 mm and 0.2 for the faces between [mine]
REFINE = int(OPT.get("refine", 3))              # rounds [mine]


def skin_d(Q):
    return np.array([TREE.find_nearest(Vector(q))[3] for q in Q]) if len(Q) else np.zeros(0)


def split_ngon(f, P):
    """A face with a side cut and no pattern for it (a quad with one side cut is a pentagon): the corner before its
    straightest vertex goes off as a triangle, until a quad is left. A plain fan from its first vertex made flat
    triangles wherever that vertex sat on a cut side."""
    out = []
    while len(f) > 4:
        Q = P[f]
        u, w = np.roll(Q, 1, 0) - Q, np.roll(Q, -1, 0) - Q
        cos = (u * w).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) + 1e-15)
        i = int(np.argmin(cos))                   # the straightest: its sides line up (cos -1)
        f = f[i - 1:] + f[:i - 1] if i >= 1 else f[-1:] + f[:-1]
        out.append((f[0], f[1], f[-1]))
        f = f[1:]
    return out + [tuple(f)]


n_cut = []
for rnd in range(REFINE):
    bm = bmesh.new()
    bv = [bm.verts.new(p) for p in P]
    for f in FACES_Q:
        bm.faces.new([bv[i] for i in f])
    bm.verts.index_update()
    edges = [e for e in bm.edges if not e.is_boundary]
    mids = np.array([tuple((e.verts[0].co + e.verts[1].co) / 2) for e in edges])
    cut = {e for e, d in zip(edges, skin_d(mids)) if d < CUT_D}
    n_cut.append(len(cut))
    if not cut:
        bm.free()
        break
    n0 = len(bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=list(cut), cuts=1, use_grid_fill=True, use_single_edge=False)
    bm.verts.index_update()
    P = np.array([tuple(v.co) for v in bm.verts])
    new = np.arange(n0, len(P))
    P[new] = project(P[new])
    FACES_Q = []
    for f in bm.faces:
        FACES_Q += split_ngon([v.index for v in f.verts], P)
    bm.free()
NB = [set() for _ in P]
for f in FACES_Q:
    for a, b in zip(f, f[1:] + f[:1]):
        NB[a].add(b)
        NB[b].add(a)
NB = [sorted(n) for n in NB]
on_edge = np.zeros(len(P), bool)
on_edge[loop] = True
print("OUT finer round the fingers: edges cut per round", n_cut, "->", len(FACES_Q), "faces")

# ------------------------------------------------------------------------------------------------ faces clear of the skin
# Wherever a skin vertex is still under CLEAR, the face over it moves out by the shortfall, spread half to its neighbours.
extra = np.zeros(len(P))
for rnd in range(8):
    need = np.zeros(len(P))
    for c, f in skin_clearance(P, FACES_Q):
        if c < CLEAR:
            for v in FACES_Q[f]:
                need[v] = max(need[v], CLEAR - c + 0.1 * MM)
    if not need.any():
        break
    spread = need.copy()
    for i in np.flatnonzero(need):
        for j in NB[i]:
            spread[j] = max(spread[j], need[i] / 2)
    extra = np.minimum(extra + spread, PUSH_MAX)
    extra[on_edge] = 0
    P = project(P, extra)
CLEARANCE = min(c for c, _ in skin_clearance(P, FACES_Q))
print("OUT pushed out", int((extra > 0).sum()), "vertices, at most", round(float(extra.max() / MM), 2), "mm; least skin "
      "clearance", round(CLEARANCE / MM, 2), "mm")

# ------------------------------------------------------------------------------------------------ the wrist's crease bridged
# Offsetting a hollow makes it sharper: the wrist's crease on the palm side, between the heel's two pads and the forearm,
# came out as small pinched dimples, with the skin under them smooth. Leather bridges it. Across the wrist the shell is
# relaxed with its vertices free to move out but never nearer the skin than the offset: hollows fill, the rest stays.
BRIDGE_T = np.array([-40, 25]) * MM             # [mine]
BRIDGE_ROUNDS = int(OPT.get("bridge", 24))       # [mine]
tp = t_of(P)
wb = np.clip(np.minimum(tp - BRIDGE_T[0], BRIDGE_T[1] - tp) / (10 * MM), 0, 1)
wb[on_edge] = 0
bridged = np.flatnonzero(wb > 0)
lift = np.zeros(len(P))
for _ in range(BRIDGE_ROUNDS):
    M = np.array([P[NB[i]].mean(0) for i in bridged])
    P[bridged] += (0.5 * wb[bridged])[:, None] * (M - P[bridged])
    for i in bridged:
        loc, nrm, _, d = TREE.find_nearest(Vector(P[i]))
        want = float(off(t_of(P[i]))) + extra[i]
        if d < want:
            u = Vector(P[i]) - loc
            u = u / u.length if u.length > 0.2 * MM and u.dot(nrm) > 0 else nrm
            P[i] = np.array(loc + u * want)
for i in bridged:
    lift[i] = TREE.find_nearest(Vector(P[i]))[3] - float(off(t_of(P[i])))
print("OUT wrist bridged:", len(bridged), "vertices, lifted off the offset at most", round(float(lift.max() / MM), 2), "mm,",
      int((lift > 0.2 * MM).sum()), "over 0.2 mm")

# ------------------------------------------------------------------------------------------------ the edge, twice as fine
# Each edge segment split at its middle, so the lip rolls round in twice the steps (37 looked polygonal from above).
# The face on the segment takes the new vertex: a quad becomes a quad and a triangle, a triangle a quad.
on = {}
for k, f in enumerate(FACES_Q):
    for a, b in zip(f, f[1:] + f[:1]):
        on[a, b] = k
new_loop, P = [], list(P)
for j, a in enumerate(loop):
    b = loop[(j + 1) % len(loop)]
    m = len(P)
    P.append((P[a] + P[b]) / 2)
    new_loop += [a, m]
    k, fwd = (on[a, b], True) if (a, b) in on else (on[b, a], False)
    f = list(FACES_Q[k])
    i = f.index(a if fwd else b)
    f = f[i:] + f[:i]                             # starts at the segment's first vertex
    f = [f[0], m] + f[1:]
    FACES_Q[k] = tuple(f)
P = np.array(P)
P[new_loop[1::2]] = project(P[new_loop[1::2]])
P[new_loop[1::2]] += np.outer(T_EDGE - t_of(P[new_loop[1::2]]), An)
# The body's forearm is about 20 flat faces round, and the exact offset keeps the flats, joined by arcs of the offset's
# radius. The shell's faces are coarser than the flats, but the edge's 74 vertices sample them: it turned 0.4 degrees at
# most vertices and 10-20 at the rest, and read as a 19-sided tube from inside. The edge's outline is kept to its first
# harmonics round the arm, as stiff leather rounds. (Blurring the forearm's field instead pulled the tube up to 1.4 mm
# in and left the turns 2-8 degrees.)
P[new_loop] = ml.smooth_loop(P[new_loop], RIM_HARMONICS)
P[new_loop] += np.outer(T_EDGE - t_of(P[new_loop]), An)
split = []
for f in FACES_Q:
    f = list(f)
    while len(f) > 4:                             # (a, m, b, c, d): the triangle (a, m, d) off, then the quad
        split.append((f[0], f[1], f[-1]))
        f = f[1:]
    split.append(tuple(f))
FACES_Q = split
loop = new_loop

Q_ = P[loop] - np.outer((P[loop] - P[loop].mean(0)) @ An, An)
u_, w_ = np.roll(Q_, -1, 0) - Q_, Q_ - np.roll(Q_, 1, 0)
turn_ = np.degrees(np.arccos(np.clip((u_ * w_).sum(1) / np.linalg.norm(u_, axis=1) / np.linalg.norm(w_, axis=1), -1, 1)))
rim_turn = {"even": round(360 / len(loop), 2), "p10": round(float(np.percentile(turn_, 10)), 2),
            "p90": round(float(np.percentile(turn_, 90)), 2), "max": round(float(turn_.max()), 2)}
print("OUT rim turning", rim_turn)

# ------------------------------------------------------------------------------------------------ the lip
part = ml.Part()
part.add([Vector(p) for p in P], FACES_Q, [REGIONS["shell"]] * len(FACES_Q))
mesh_n = np.zeros_like(P)
for f in FACES_Q:
    n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[1]])
    for v in f:
        mesh_n[v] += n
STEPS = 8
rows = []
AXIS_C = P[loop].mean(0)                        # the cuff's section is a convex oval: roll straight out from its middle
for i in loop:
    n = P[i] - AXIS_C
    n -= An * (n @ An)
    n /= np.linalg.norm(n)
    c = P[i] - n * LIP_R                         # the roll's centre, under the edge's own surface
    prof = [c + LIP_R * (n * math.cos(a) + An * math.sin(a)) for a in np.linspace(0, math.pi, STEPS + 1)]
    prof += [prof[-1] - An * FACING * f for f in (0.5, 1.0)]
    rows.append(prof)
grid = np.array(rows).transpose(1, 0, 2)        # profile rows x round the edge
base = len(part.verts)
nr, nc = grid.shape[:2]
vs = [Vector(p) for p in grid[1:].reshape(-1, 3)]
idx = lambda r, j: loop[j % nc] if r == 0 else base + (r - 1) * nc + (j % nc)      # noqa: E731
lip_faces = [(idx(r, j), idx(r, j + 1), idx(r + 1, j + 1), idx(r + 1, j)) for r in range(nr - 1) for j in range(nc)]
part.verts += vs
# the edge loop runs one way round; wind the lip to face out as the shell does
f0 = lip_faces[0]
pv = [np.array(part.verts[v]) for v in f0]
if np.cross(pv[1] - pv[0], pv[2] - pv[1]) @ (P[loop[0]] - AXIS_C) < 0:
    lip_faces = [tuple(reversed(f)) for f in lip_faces]
part.faces += lip_faces
part.tags += [REGIONS["lip"]] * len(lip_faces)
print("OUT tidy unused vertices, flat triangles:", ml.tidy(part))
_, tris = ml.make_object("MP_Glove", part, COLL, MAT, tag_attr=ATTR)

# ================================================================================================ checks
own, _ = ml.crossings({"glove": (list(part.verts), ml.any_tris(part.faces)[0])})
mesh = {"MP_Glove": ml.world_mesh(bpy.data.objects["MP_Glove"], triangles=True)}
obj_own, _ = ml.crossings(mesh)
others = [o.name for c in ("MP_Top", "MP_Wraps") for o in bpy.data.collections[c].all_objects
          if o.type == "MESH" and o.name != "MP_Glove"]
_, with_others = ml.crossings({**mesh, **{n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in others}},
                              against=others)
with_others = {f"{a}|{b}": v for (a, b), v in with_others.items() if a == "MP_Glove"}
BODY_TREE = ml.tree(*ml.world_mesh(body, triangles=True))
offs = ml.skin_offsets([Vector(v) for v in mesh["MP_Glove"][0]], BODY_TREE)
Pf = np.array([tuple(v) for v in mesh["MP_Glove"][0]])
tf = t_of(Pf)
hand = tf < -20 * MM
err = np.abs(np.array([TREE.find_nearest(Vector(p))[3] - float(off(t_of(p))) for p in P]))
report = {
    "stage": "3e (right glove)",
    "top_below_elbow_mm": TOP_BELOW_ELBOW / MM, "edge_t_from_wrist_mm": round(T_EDGE / MM, 1),
    "offset_mm": {f"{t / MM:+.0f}": round(o / MM, 1) for t, o in zip(OFF_T, OFF_MM)},
    "grid_mm": H / MM, "quadriflow_target": FACES, "shell_faces": len(FACES_Q), "edge_vertices": len(loop),
    "level_set_error_mm": {"max": round(float(err.max() / MM), 2), "p95": round(float(np.percentile(err, 95) / MM), 2)},
    "rim_turning_deg": rim_turn,
    "skin_offset_min_mm": {"all": round(float(offs.min()), 2), "hand": round(float(offs[hand].min()), 2)},
    "vertices_inside_skin": int((offs < 0).sum()),
    "crossings": {"pieces_self": own, "object_self": obj_own, "with_top_and_wraps": with_others},
    "triangles": tris,
    "seconds": round(time.time() - T0, 1),
}
print("OUT", json.dumps(report))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved the workbench")
