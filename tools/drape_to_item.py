"""A draped garment from the fitting room (a Marvelous Designer OBJ, as the blind machinist exports it) made into a
game item: no reshaping, only what the game needs. Part of docs/pattern-from-description.md.

  tools\\bin\\blender.cmd --background reference/game/workbench/<bench>.blend --python-exit-code 1
      --python tools/drape_to_item.py -- config=projects/<slug>/art/source/drape.json [--save] [--no-export]

The config (JSON): obj (the draped OBJ, metres, y up, facing +z, on the fitting figure), name (the object's name),
pieces {OBJ object name: {"role": "panel" | "sleeve", "colour": 0 | 1, "thick_mm": n}}, pull_in_mm (how much of the
fitting room's stand-off to take out), keep_mm (least gap left to the skin), clean (object name prefixes to delete).

Steps, in order:
1. Read the OBJ into the workbench's frame (x, z, y + the sole's height); weld where the machinist sewed.
2. Turn every piece to face out. Take the fitting room's stand-off out: each vertex moves `pull_in_mm` towards the
   skin, never nearer than `keep_mm`, the move smoothed over the sheet.
3. Thickness outward (meshlib.thick_sheet), a rolled lip on every open edge.
4. UVs from the pattern: each piece's flat place (the OBJ's vt), at one scale for all, shelf-packed; the inner face
   mirrored in its piece's box, each lip a strip out from its edge.
5. Weights from the skin under it (skinlib.fitted_top_weights), bound to the rig.
6. Export (exportlib.export_item) and a UV sheet for the texture script (build-<slug>/uv.npz).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
CFG_PATH = ROOT / OPT["config"]
CFG = json.loads(CFG_PATH.read_text(encoding="utf-8"))
PROJECT = CFG_PATH.parents[2]
NAME, ATTR, COLL = CFG["name"], "PT_Region", CFG["name"] + "_Item"
TAG = dict(panel=60, sleeve=62, lip=66)           # the Y2K tee's numbers, so its pose check reads this item too
MM = 0.001
LIP = 4


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for o in list(bpy.data.objects):
    if o.name.startswith(tuple(CFG.get("clean", []))):
        bpy.data.objects.remove(o, do_unlink=True)
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
SOLE = min(v.z for v in BV)

# --- 1. read and weld ---------------------------------------------------------------------------------------------
V0, VT, pieces, cur = [], [], [], None
for line in open(ROOT / CFG["obj"], encoding="utf-8", errors="replace"):
    if line.startswith("v "):
        X, Y, Z = (float(t) for t in line.split()[1:4])
        V0.append((X, Z, Y + SOLE))
    elif line.startswith("vt "):
        VT.append(tuple(float(t) for t in line.split()[1:3]))
    elif line[:2] in ("o ", "g "):
        cur = (line.split(None, 1)[1].strip(), [])
        pieces.append(cur)
    elif line.startswith("f "):
        c = [t.split("/") for t in line.split()[1:]]
        assert all(t[0] == t[1] for t in c), "one vt per vertex expected"
        cur[1].append([int(t[0]) - 1 for t in c][::-1])
pieces = [p for p in pieces if p[1]]
assert {n for n, _ in pieces} == set(CFG["pieces"]), sorted(n for n, _ in pieces)
V0, VT = np.array(V0), np.array(VT)
key, verts, remap = {}, [], np.empty(len(V0), int)
for i, p in enumerate(V0):
    k = tuple(np.round(p, 5))
    if k not in key:
        key[k] = len(verts)
        verts.append(Vector(p))
    remap[i] = key[k]
faces, orig, piece_of, names = [], [], [], [n for n, _ in pieces]
for pi, (_, F) in enumerate(pieces):
    for f in F:
        g = [int(remap[i]) for i in f]
        if len(set(g)) == len(g):
            faces.append(tuple(g))
            orig.append(tuple(f))
            piece_of.append(pi)
out(f"read {len(V0)} vertices, welded to {len(verts)}; faces {len(faces)}; pieces " + ", ".join(f"{n} {len(F)}" for n, F in pieces))

# --- 2. face out; take the fitting room's stand-off out ----------------------------------------------------------------
score = np.zeros(len(names))
for f, pi in zip(faces, piece_of):
    a, b, c = (verts[i] for i in f[:3])
    ctr = (a + b + c) / 3
    q = BT.find_nearest(ctr)[0]
    score[pi] += (b - a).cross(c - a).dot(ctr - q) / max((ctr - q).length, 1e-9)
flip = score < 0
faces = [tuple(reversed(f)) if flip[pi] else f for f, pi in zip(faces, piece_of)]
orig = [tuple(reversed(f)) if flip[pi] else f for f, pi in zip(orig, piece_of)]
out("turned to face out:", [n for n, x in zip(names, flip) if x])
nb = defaultdict(set)
for f in faces:
    for k in range(len(f)):
        nb[f[k]].add(f[(k + 1) % len(f)])
        nb[f[(k + 1) % len(f)]].add(f[k])
PULL, KEEP = CFG.get("pull_in_mm", 0.0) * MM, CFG.get("keep_mm", 1.5) * MM
gap0, D = [], []
for p in verts:
    q, n, _, d = BT.find_nearest(p)
    inside = (p - q).dot(n) < 0
    d = -d if inside else d
    gap0.append(d)
    u = (p - q).normalized() * (-1 if inside else 1) if abs(d) > 1e-7 else n
    D.append(u * (max(KEEP, d - PULL) - d))
for _ in range(4):
    D = [(D[i] + sum((D[j] for j in nb[i]), Vector())) / (1 + len(nb[i])) for i in range(len(verts))]
verts = [p + d for p, d in zip(verts, D)]
gap1 = []
for p in verts:
    q, n, _, d = BT.find_nearest(p)
    gap1.append(-d if (p - q).dot(n) < 0 else d)
g0, g1 = np.array(gap0) * 1000, np.array(gap1) * 1000
out(f"gap to the skin, mm: as draped min {g0.min():.1f} median {np.median(g0):.1f} max {g0.max():.1f}; "
    f"after taking {PULL*1000:.1f} out: min {g1.min():.1f} median {np.median(g1):.1f} max {g1.max():.1f}")
for it in range(20):                                 # nothing left nearer the skin than KEEP
    low = [i for i, p in enumerate(verts) if g1[i] < KEEP * 1000 - 0.05]
    if not low:
        break
    for i in low:
        q, n, _, d = BT.find_nearest(verts[i])
        verts[i] = q + n * KEEP
        g1[i] = KEEP * 1000

import mdlib  # noqa: E402
_sh = ml.Part()
_sh.verts, _sh.faces = verts, faces
out("the sheet's own crossings, per round of untangling:", mdlib.untangle(_sh))
verts = _sh.verts

# --- 3. thickness -----------------------------------------------------------------------------------------------
sheet = ml.Part()
sheet.verts, sheet.faces = verts, faces
sheet.tags = [TAG[CFG["pieces"][names[pi]]["role"]] for pi in piece_of]
tk = np.zeros(len(verts))
for f, pi in zip(faces, piece_of):
    for i in f:
        tk[i] = max(tk[i], CFG["pieces"][names[pi]].get("thick_mm", 1.2) * MM)
edge_n = defaultdict(int)
for f in faces:
    for k in range(len(f)):
        edge_n[frozenset((f[k], f[(k + 1) % len(f)]))] += 1
rim = {i for e, c in edge_n.items() if c == 1 for i in e}
start = [p.copy() for p in verts]
for rnd in range(12):                                # a fold tighter than the cloth is thick (the armhole seams' ridges)
    N = ml.sheet_normals(verts, faces)               # crosses itself once thickened: ease the fold and thin it there
    for _ in range(3):                               # smoothed normals: no spikes where the cloth crumples a little
        N = [(N[i] + sum((N[j] for j in nb[i]), Vector())).normalized() for i in range(len(verts))]
    sheet.verts = verts
    part, side = ml.thick_sheet(sheet, list(tk), lip=LIP, normals=N)
    tri = [(f[0], f[k], f[k + 1]) for f in part.faces for k in range(1, len(f) - 1)]
    t_ = BVHTree.FromPolygons(part.verts, tri, all_triangles=True)
    prs = [(a, b) for a, b in t_.overlap(t_) if a < b and not set(tri[a]) & set(tri[b])]
    bad = {v % len(verts) for a, b in prs for v in tri[a] + tri[b] if v < 2 * len(verts)}
    out(f"thickness round {rnd}: {len(prs)} crossing pairs at {len(bad)} sheet vertices")
    if not prs:
        break
    zone = set(bad)
    for _ in range(2):
        zone |= {j for i in zone for j in nb[i]}
    for i in bad:
        tk[i] = max(0.6 * MM, tk[i] * 0.8)
    for _ in range(2):
        P = {i: sum((verts[j] for j in nb[i]), Vector()) / len(nb[i]) for i in zone if i not in rim}
        for i, q in P.items():
            verts[i] = verts[i].lerp(q, 0.5)
moved = np.array([(a - b).length for a, b in zip(verts, start)]) * 1000
out(f"eased for thickness: {int((moved > 0.01).sum())} vertices, most {moved.max():.2f} mm; thinnest {tk.min() * 1000:.2f} mm")
assert not prs, "the thickened garment still crosses itself"
n = len(verts)
part.tags = [TAG["lip"] if s == 2 else t for t, s in zip(part.tags, side)]
lips = [k for k, s in enumerate(side) if s == 2]
out(f"thickened: {len(part.verts)} vertices, {len(part.faces)} faces, {len(lips) // LIP} open-edge segments")
for o in list(bpy.data.objects):
    if o.name == NAME:
        bpy.data.objects.remove(o, do_unlink=True)
obj, tris = ml.make_object(NAME, part, COLL, NAME + "_Mat", tag_attr=ATTR, provisional_uv=False)
out(f"{NAME}: {tris} triangles")

me = obj.data
me.calc_loop_triangles()
TV = [v.co.copy() for v in me.vertices]
TT = [tuple(t.vertices) for t in me.loop_triangles]
tt = BVHTree.FromPolygons(TV, TT, all_triangles=True)
prs = [(i, j) for i, j in tt.overlap(tt) if i < j and not set(TT[i]) & set(TT[j])]
cl = defaultdict(int)
for i, j in prs:
    d = []
    for t in (i, j):
        k = me.loop_triangles[t].polygon_index
        d.append(f"{names[piece_of[part.src[k]]]}/{'outer inner lip'.split()[side[k]]}")
    c = sum((TV[v] for v in TT[i]), Vector()) / 3
    cl[(tuple(sorted(d)), round(c.x * 20) / 20, round(c.z * 20) / 20)] += 1
out(f"crossing pairs after thickness: {len(prs)}")
for k, v in sorted(cl.items(), key=lambda kv: -kv[1])[:25]:
    out("  ", v, k)

# --- 4. UVs from the pattern -----------------------------------------------------------------------------------------
L3 = [(verts[f[0]] - verts[f[1]]).length for f in faces]
L2 = [float(np.linalg.norm(VT[o[0]] - VT[o[1]])) for o in orig]
SCALE = float(np.median(np.array(L3) / np.maximum(L2, 1e-12)))          # metres per vt unit
out(f"pattern scale {SCALE * 1000:.2f} mm per texture unit")
P2 = VT * SCALE                                      # each OBJ vertex's flat place in its piece, metres
own = [dict(zip(f, o)) for f, o in zip(faces, orig)]  # per sheet face: welded vertex -> its own OBJ vertex (a piece
piece_v = defaultdict(set)                           # sewn to itself has two at a seam vertex)
for o, pi in zip(orig, piece_of):
    piece_v[pi].update(o)
box, mirror = {}, {}
for pi, ids in piece_v.items():
    ids = sorted(ids)
    box[pi] = (P2[ids].min(0), P2[ids].max(0))
    area = sum(float(np.cross(P2[o[1]] - P2[o[0]], P2[o[2]] - P2[o[0]])) for o, q in zip(orig, piece_of) if q == pi)
    mirror[pi] = area < 0                            # the outer face must not be mirrored in UV
out("pattern mirrored for", [names[pi] for pi in mirror if mirror[pi]])
GUT = CFG.get("gutter_mm", 12.0) * MM
size = {pi: box[pi][1] - box[pi][0] + 2 * GUT for pi in box}
order = sorted(size, key=lambda pi: -size[pi][1])
S = max(max(s[0] for s in size.values()), math.sqrt(sum(s[0] * s[1] for s in size.values())))
while True:
    x = y = row = 0.0
    at = {}
    for pi in order:
        w, h = size[pi]
        if x + w > S:
            x, y, row = 0.0, y + row, 0.0
        at[pi] = (x, y)
        x, row = x + w, max(row, h)
    if y + row <= S:
        break
    S *= 1.03
out(f"UV sheet {S * 1000:.0f} mm square; a 2048 map has {2048 / (S * 1000):.2f} texels per mm")


def place(oi, pi, inner=False):
    lo, hi = box[pi]
    p = P2[oi]
    u = (lo[0] + hi[0] - p[0]) if inner != mirror[pi] else p[0]
    return np.array([(u - lo[0] + GUT + at[pi][0]) / S, (p[1] - lo[1] + GUT + at[pi][1]) / S])


out2 = {}                                            # OBJ vertex -> the way out of its piece in UV, at an open edge
ring_of = {}                                         # (lip face, vertex) -> (OBJ vertex, step)
for g in range(len(lips) // LIP):
    q0 = part.faces[lips[g * LIP]]
    b, a = q0[0] - n, q0[1] - n
    fi = part.src[lips[g * LIP]]
    pi = piece_of[fi]
    oa, ob = own[fi][a], own[fi][b]
    oc = next(o for i, o in own[fi].items() if i not in (a, b))
    pa, pb, pc = place(oa, pi), place(ob, pi), place(oc, pi)
    t = pb - pa
    nr = np.array([t[1], -t[0]])
    nr = nr / max(np.linalg.norm(nr), 1e-12) * (1 if nr.dot(pc - pa) < 0 else -1)
    for o in (oa, ob):
        out2[o] = out2.get(o, 0) + nr
    for k in range(LIP):
        q = part.faces[lips[g * LIP + k]]
        ring_of.update({(lips[g * LIP + k], q[0]): (ob, k), (lips[g * LIP + k], q[1]): (oa, k),
                        (lips[g * LIP + k], q[2]): (oa, k + 1), (lips[g * LIP + k], q[3]): (ob, k + 1)})
LIPW = CFG.get("lip_uv_mm", 2.0) * MM / S
uvl = obj.data.uv_layers.new(name="UVMap")
me = obj.data
grp = []
for poly in me.polygons:
    k = poly.index
    fi = part.src[k]
    pi = piece_of[fi]
    grp.append(CFG["pieces"][names[pi]].get("colour", 0))
    for li in poly.loop_indices:
        v = me.loops[li].vertex_index
        if side[k] == 0:
            p = place(own[fi][v - n], pi)
        elif side[k] == 1:
            p = place(own[fi][v], pi, inner=True)
        else:
            o, step = ring_of[(k, v)]
            d = out2[o]
            p = place(o, pi) + d / max(np.linalg.norm(d), 1e-12) * LIPW * step / LIP
        uvl.data[li].uv = (round(float(p[0]) * (1 << 20)) / (1 << 20), round(float(p[1]) * (1 << 20)) / (1 << 20))
me.calc_loop_triangles()
neg = zero = 0
where = defaultdict(int)
for t in me.loop_triangles:
    a, b, c = (np.array(uvl.data[i].uv) for i in t.loops)
    ar = float(np.cross(b - a, c - a))
    neg += ar < -1e-12
    zero += abs(ar) <= 1e-12
    if ar < -1e-12:
        where[(side[t.polygon_index], names[piece_of[part.src[t.polygon_index]]])] += 1
out("mirrored by (side, piece):", dict(where))
out(f"UV triangles: {len(me.loop_triangles)}, mirrored {neg}, without area {zero}")
cache = ROOT / f"reference/game/workbench/build-{PROJECT.name}"
cache.mkdir(parents=True, exist_ok=True)
np.savez(cache / "uv.npz", uv=np.array([[tuple(uvl.data[i].uv) for i in t.loops] for t in me.loop_triangles]),
         group=np.array([grp[t.polygon_index] for t in me.loop_triangles]), sheet_mm=S * 1000)

# --- 5. weights -----------------------------------------------------------------------------------------------------
weights = sl.fitted_top_weights(obj, body, ATTR, panel_tags=(TAG["panel"],), sleeve_tags=(TAG["sleeve"],))
sl.bind(obj, rig, weights)
out(sl.summary(obj, weights))
bad = sorted({b for w in weights for b in w if b.startswith(("Wrist", "Finger", "Thumb", "Cup", "Hip", "Knee"))})
out("bones that should not be here:", bad)

# --- 6. save, export ------------------------------------------------------------------------------------------------
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
if "--no-export" not in ARGS:
    res = xl.export_item(PROJECT, (COLL,), [("Body", [NAME])], body="HUM_F", material=NAME + "_Export",
                         joints=({"Body": int(OPT["own"])} if "own" in OPT else {}, {}))
    out("exported", res)
