"""Keep pieces clear of a second body that wears the same mesh (Mosh Pit on Body Type 3, 2026-12-01).

Races with no fit of their own wear a human body's meshes through DefaultParent, but not always its skin: strong
tieflings draw TIF_FS_NKD_Body_A, which is HUM_FS with a tail and a ridge up the lower spine, up to 17 mm outside
the human back at the height of a crop top's hem [measured]. A piece fitted to HUM_FS alone sat up to 8.9 mm inside
that ridge, and in game Karlach's back came through the top's lower back.

For each piece of --pieces, every vertex keeps over the second body the gap it has over the workbench's own body,
--floor at most (default 4 mm): the deficit is marked along the second body's normal at the vertex's nearest point,
smoothed over the pieces with a Gaussian (--sigma, default 20 mm, so the cloth spans the ridge instead of printing
it; a glove needs about 3 mm, less than a finger is thick) and added, pass after pass, until no vertex is short. It only pushes out, so the workbench body's own clearance
can only grow. Pieces listed together move by one field (a top and the thread cards on its hem).

  blender.cmd --background reference/game/workbench/mosh-pit-fs.blend --python-exit-code 1
      --python tools/clear_second_body.py -- --body=reference/game/bodies/TIF_FS/TIF_FS_NKD_Body_A.gltf
      --pieces=MP_CropTop,MP_TopThreads [--floor=0.004] [--sigma=0.02] [--save]

The second body is extracted like any body (bg3outfits.reference.extract, then Divine convert-model to glTF) and
must stand in the workbench body's rest pose. Never saves without --save.

--hidden=<code>,... leaves out the second body's regions the item hides (hide codes, meshlib.body_region_codes, within
2): the Dragon Officer tunic hides Thighs (185), and Karlach's seat at the tail's root stands up to 70 mm outside the
human one; kept, it pushed the skirt's back out by that much (2026-12-03).
--hidden-outside=<m> also leaves out the second body where it stands more than that outside the workbench's body: the
tail's root, which every tiefling's tail comes through (on Body Type 1 the tunic, untouched there, passed in game on
tieflings; on Karlach's body it stands up to 84 mm out at the waist). 0.020 keeps the lower spine's ridge (up to 17 mm).
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
FLOOR, SIGMA = float(opts.get("floor", 0.004)), float(opts.get("sigma", 0.02))
pieces = [bpy.data.objects[n] for n in opts["pieces"].split(",")]
own = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
path = Path(opts["body"])
path = path if path.is_absolute() else ROOT / path
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(path))
added = [o for o in bpy.data.objects if o not in before]
second = next(o for o in added if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))


HIDDEN = [int(c) for c in opts["hidden"].split(",")] if "hidden" in opts else []
OUTSIDE = float(opts["hidden-outside"]) if "hidden-outside" in opts else None


def tree(o, hidden=()):
    """The body's BVH, and per triangle whether it lies in a hidden region (a corner within 2 of a code in `hidden`).
    Hidden triangles stay in the tree, so the surface stays closed and the gaps' signs hold; a vertex whose nearest point
    is on one needs no gap there."""
    o.data.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in o.data.loop_triangles]
    mask = np.zeros(len(tris), bool)
    if hidden and o is not own:
        sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
        import meshlib as ml
        drop = np.zeros(len(o.data.vertices), bool)
        for c in hidden:
            drop |= np.abs(ml.body_region_codes(o, c) - c) <= 2
        mask = np.array([drop[list(t)].any() for t in tris])
        print(f"OUT {o.name}: {int(mask.sum())} of {len(tris)} triangles hidden (regions {hidden})")
    if OUTSIDE is not None and o is not own:
        ot = tree(own)[0]
        far = np.zeros(len(o.data.vertices), bool)
        for i, v in enumerate(o.data.vertices):
            p = o.matrix_world @ v.co
            q, nn, _, d = ot.find_nearest(p)
            far[i] = (p - q).dot(nn) > 0 and d > OUTSIDE
        out_ = np.array([far[list(t)].any() for t in tris])
        print(f"OUT {o.name}: {int((out_ & ~mask).sum())} more triangles hidden, more than {OUTSIDE * 1000:.0f} mm outside {own.name}")
        mask |= out_
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], tris)
    return t, mask


def gaps(tm, P):
    t, mask = tm
    g, n = np.empty(len(P)), np.empty((len(P), 3))
    for i, p in enumerate(P):
        q, nn, f, d = t.find_nearest(Vector(p))
        g[i], n[i] = d * (1.0 if (Vector(p) - q).dot(nn) > 0 else -1.0), nn
        if mask[f]:
            g[i] = 1.0                                           # over a hidden region: nothing to clear
    return g, n


T_own, T_second = tree(own), tree(second, HIDDEN)
P = np.array([tuple(o.matrix_world @ v.co) for o in pieces for v in o.data.vertices])
P0 = P.copy()
own0 = gaps(T_own, P)[0]
want = np.minimum(own0, FLOOR)                                  # the gap each vertex keeps over the second body
kd = KDTree(len(P))
for i, p in enumerate(P0):
    kd.insert(Vector(p), i)
kd.balance()
near = [np.array([(j, d) for _, j, d in kd.find_range(Vector(p), 3 * SIGMA)]) for p in P0]
g0 = gaps(T_second, P)[0]
print(f"OUT before: gap over {second.name} min {g0.min() * 1000:.2f} mm, {int((g0 < 0).sum())} vertices inside, "
      f"{int((g0 < want - 1e-5).sum())} short of their gap")
for rounds in range(1, 41):
    g, n = gaps(T_second, P)
    short = np.maximum(want - g, 0.0)
    # ...and never less over its own body than it had (that much at most): between fingers the second body's normal
    # points at the next finger of the first, and a glove pushed off one hand sank 1 mm into the other
    go_, no_ = gaps(T_own, P)
    short_own = np.maximum(want - go_, 0.0)
    if max(short.max(), short_own.max()) < 1e-4:
        break
    push = n * short[:, None] + no_ * short_own[:, None]
    short = np.maximum(short, short_own)
    field = np.zeros_like(P)
    for i, nb in enumerate(near):
        w = np.exp(-0.5 * (nb[:, 1] / SIGMA) ** 2)
        j = nb[:, 0].astype(int)
        field[i] = (push[j] * w[:, None]).sum(0) / w.sum()
    # a mean undershoots the peak: scale the field so the worst vertex gets what it needs, at most doubling it
    k = min(2.0, short.max() / max(1e-9, np.linalg.norm(field, axis=1)[short.argmax()]))
    P += field * k
# What the smoothed push can't reach (a claw's tip: the mean of its neighbours' pushes points nowhere) is set on the
# second body's surface at its gap, vertex by vertex.
for _ in range(5):
    # only vertices meant to be outside: a mesh may hold vertices inside the body by design (Larian's doublet keeps
    # some 900 inside the shoulders and collar; snapped onto the second body they moved up to 69 mm)
    left = np.flatnonzero((gaps(T_second, P)[0] < 0) & (want >= 0))
    if not len(left):
        break
    for i in left:
        q, nn, _, _ = T_second[0].find_nearest(Vector(P[i]))
        P[i] = np.array(q) + np.array(nn) * max(want[i], 0.0003)
moved = np.linalg.norm(P - P0, axis=1)
g1, go = gaps(T_second, P)[0], gaps(T_own, P)[0]
print(f"OUT after {rounds} rounds: gap over {second.name} min {g1.min() * 1000:.2f} mm, {int((g1 < 0).sum())} inside; "
      f"moved {int((moved > 1e-4).sum())} vertices, up to {moved.max() * 1000:.2f} mm; gap over {own.name} min {go.min() * 1000:.2f} mm, "
      f"largest {go.max() * 1000:.1f} mm")
w_ = int(g1.argmin())
print(f"OUT worst left: {np.round(P[w_], 3).tolist()} (was {np.round(P0[w_], 3).tolist()}), wanted {want[w_] * 1000:.2f} mm; "
      f"furthest moved at {np.round(P0[int(moved.argmax())], 3).tolist()}; furthest off the own body at {np.round(P[int(go.argmax())], 3).tolist()}")
i = 0
for o in pieces:
    inv = o.matrix_world.inverted()
    for v in o.data.vertices:
        v.co = inv @ Vector(P[i])
        i += 1
    o.data.update()
for o in added:                                                # the second body never stays in the workbench
    bpy.data.objects.remove(o, do_unlink=True)
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
