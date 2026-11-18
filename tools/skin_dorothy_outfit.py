"""Dorothy clothes: skin weights for the fourteen DOR_Garment pieces (stage 4 of dorothy-outfit).

Run after the create_dorothy_* scripts, which rebuild their pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- [--save]

Two kinds of piece (recipes §1, docs/outfit-art-workflow.md "Skin weights and export"):
- BODY pieces lie on the skin and take the body's weights at the nearest skin point, interpolated
  over the triangle (the Data Transfer recipe, done by hand so the source can be limited). Leg pieces
  read only their own leg, and nothing below the neck reads the arms, hands or fingers, so a thigh
  never picks up a hand and a side seam never picks up the inner arm.
- FOLLOW pieces sit on another piece: lace, bows, belt, belt loops, buckle, buttons and studs. They
  copy that piece's weights at the nearest point, so they bend with it and keep their small gaps
  (0.25-1.5 mm). The boots showed why: eyelets bound rigidly, one weight set each, cut into their
  bending facings at a 20-degree ankle bend.
Each vertex keeps at most four influences, weights under 0.01 dropped, normalized.

Pose residue follows the vanilla body, which crosses itself in the same places: behind the knee (it
pivots at z 0.563, so the stocking creases there in walk and stride), at the front hip crease in sit,
crouch and kneel, and arm into chest from about 90 degrees forward (the vest stands 4-7 mm off the
chest). Weight changes there traded one clip for another; docs/outfit-art-workflow.md has the numbers.
"""
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS

BODY, RIG = "HUM_F_NKD_Body_A_Mesh", "Armature"
MIN_W, MAX_INF = 0.01, 4
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
FOREARM_BONES = ("Elbow", "Wrist", "Finger")
FRILL_BLEND = (0.002, 0.012)     # frill, garters: the shorts' weights within 2 mm of them, the thigh's from 12 mm
# Laplacian smoothing of body weights where a joint folds the garment (Primal Furs lesson):
# piece: (vertex test on rest position, iterations, factor)
# Smoothing the shorts (all below the waistband, or only the front hip creases) traded their own folds
# in sitting for more skin coming through, and let the seat lag in walking: they keep the body's own.
SMOOTH = {
    "DOR_Stockings": (lambda p: 0.40 < p.z < 0.56, 12, 0.5),     # over the masked knee region only
}

# name: ("body", source) or ("follow", parent) or ("frill", parent)
PIECES = {
    "DOR_Stockings": ("body", "leg"),
    "DOR_Shorts": ("body", "lower"),
    "DOR_Garters": ("frill", "DOR_Shorts"),
    "DOR_Corset": ("body", "upper"),
    "DOR_Vest": ("body", "upper"),
    "DOR_StockingBows": ("follow", "DOR_Stockings"),
    "DOR_ShortsLace": ("frill", "DOR_Shorts"),
    "DOR_Belt": ("follow", "DOR_Shorts"),
    "DOR_BeltLoops": ("follow", "DOR_Shorts"),
    "DOR_Buckle": ("follow", "DOR_Shorts"),
    "DOR_Buttons": ("follow", "DOR_Shorts"),
    "DOR_CorsetLace": ("follow", "DOR_Corset"),
    "DOR_VestBows": ("follow", "DOR_Vest"),
    "DOR_Studs": ("follow", "DOR_Vest"),
}

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]


def add(acc, w, k=1.0):
    for b, x in w.items():
        acc[b] = acc.get(b, 0.0) + x * k
    return acc


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def finish(w):
    items = sorted(((b, x) for b, x in w.items() if x >= MIN_W), key=lambda bx: -bx[1])[:MAX_INF]
    total = sum(x for _, x in items)
    if not total:
        raise RuntimeError("a vertex got no weight")
    return {b: x / total for b, x in items}


def interp(point, tri, verts, weights):
    a, b, c = (verts[i] for i in tri)
    bary = barycentric_transform(point, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    lam = [max(0.0, x) for x in bary]
    total = sum(lam) or 1.0
    w = {}
    for i, l in zip(tri, lam):
        add(w, weights[i], l / total)
    return w


def world_verts(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def triangles(obj):
    obj.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in obj.data.loop_triangles]


# ------------------------------------------------------------------ body sources
groups = {g.index: g.name for g in body.vertex_groups}
bverts = world_verts(body)
bweights = [{groups[g.group]: g.weight for g in v.groups if g.weight > 0} for v in body.data.vertices]
btris = triangles(body)


def arm_share(i):
    return sum(x for b, x in bweights[i].items() if b.startswith(ARM_BONES))


def source(pred):
    tris = [t for t in btris if pred(t)]
    return BVHTree.FromPolygons(bverts, tris, all_triangles=True), tris


def forearm_share(i):
    return sum(x for b, x in bweights[i].items() if b.startswith(FOREARM_BONES))


centre = lambda t: sum((bverts[i] for i in t), Vector()) / 3
no_arm = lambda t: max(arm_share(i) for i in t) < 0.5
no_forearm = lambda t: max(forearm_share(i) for i in t) < 0.5
SOURCES = {
    "upper": source(no_forearm),      # vest and corset: the shoulder skin under the armholes counts
    "lower": source(no_arm),          # shorts: never an arm or hand
    "L": source(lambda t: no_arm(t) and centre(t).x > 0 and centre(t).z < 1.0),
    "R": source(lambda t: no_arm(t) and centre(t).x < 0 and centre(t).z < 1.0),
}


def body_weights(p, src):
    tree, tris = SOURCES[("L" if p.x > 0 else "R") if src == "leg" else src]
    q, _, k, _ = tree.find_nearest(p)
    return finish(interp(q, tris[k], bverts, bweights))


# ------------------------------------------------------------------ weights per piece
def smooth_weights(obj, weights, test, iters, alpha):
    V = world_verts(obj)
    nb = [[] for _ in V]
    for e in obj.data.edges:
        a, b = e.vertices
        nb[a].append(b)
        nb[b].append(a)
    sel = [i for i, p in enumerate(V) if test(p) and nb[i]]
    w = list(weights)
    for _ in range(iters):
        new = {}
        for i in sel:
            avg = {}
            for j in nb[i]:
                add(avg, w[j], 1.0 / len(nb[i]))
            new[i] = add(add({}, w[i], 1.0 - alpha), avg, alpha)
        for i, x in new.items():
            w[i] = x
    return [finish(x) for x in w]


results = {}
for name, (mode, arg) in PIECES.items():
    obj = bpy.data.objects[name]
    V = world_verts(obj)
    if mode == "body":
        results[name] = [body_weights(p, arg) for p in V]
        if name in SMOOTH:
            results[name] = smooth_weights(obj, results[name], *SMOOTH[name])
    else:
        PV = world_verts(bpy.data.objects[arg])
        PT = triangles(bpy.data.objects[arg])
        tree = BVHTree.FromPolygons(PV, PT, all_triangles=True)
        out = []
        for p in V:
            q, _, k, d = tree.find_nearest(p)
            w = interp(q, PT[k], PV, results[arg])
            if mode == "frill":
                t = smooth((d - FRILL_BLEND[0]) / (FRILL_BLEND[1] - FRILL_BLEND[0]))
                w = add(add({}, w, 1.0 - t), body_weights(p, "leg"), t) if t > 0 else w
            out.append(finish(w))
        results[name] = out


def bind(obj, weights):
    for vg in list(obj.vertex_groups):
        obj.vertex_groups.remove(vg)
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    vg = {b: obj.vertex_groups.new(name=b) for b in sorted({b for w in weights for b in w})}
    for i, w in enumerate(weights):
        for b, x in w.items():
            vg[b].add([i], x, "REPLACE")
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    world = obj.matrix_world.copy()
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted() @ world @ obj.matrix_basis.inverted()
    lp = getattr(obj.data, "ls_properties", None)
    if lp is None:
        raise RuntimeError("io_scene_dos2de is not enabled; launch through tools/bin/blender.cmd")
    lp.rigid, lp.cloth, lp.lod, lp.lod_distance, lp.export_order = False, False, 0, 0.0, 0


if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for name, weights in results.items():
    obj = bpy.data.objects[name]
    bind(obj, weights)
    ninf, share = {}, {}
    for w in weights:
        ninf[len(w)] = ninf.get(len(w), 0) + 1
        add(share, w)
    total = sum(share.values())
    top = sorted(share.items(), key=lambda bx: -bx[1])[:6]
    print(f"OUT {name}: {len(weights)} verts, influences {dict(sorted(ninf.items()))}, "
          + ", ".join(f"{b} {x / total:.2f}" for b, x in top))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
