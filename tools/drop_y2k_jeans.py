"""Drops the Y2K jeans' lower leg onto the sneaker with Blender's cloth (stage 3b), for tools/create_y2k_jeans.py.

The left leg below LEG_Z is cut LEN long, about 10 cm too long at the back and 18 cm at the front. It starts raised by
RAISE with a level hem round the ankle, above the sneaker. Then its top comes down to its place while the hem is led to
its designed place on the sneaker (hem_line), and the cloth between folds against the sneaker, the shin and a wall on
x = WALL that keeps it off the other leg.

Writes projects/y2k-jeans/art/source/leg-drop.npz (rows: rest rows x ring x 3), which the create script reads.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/drop_y2k_jeans.py -- [--out=...] [--bend=..] [--frames=..] [--smooth=..]
"""
import math
import runpy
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
sys.argv = ["blender", "--", "--no-drop", "--report=" + str(ROOT / "temp/y2k/drop-create.json")] + ["--len=" + OPT["len"] for _ in range("len" in OPT)]
G = runpy.run_path(str(ROOT / "tools/create_y2k_jeans.py"))
S_ROWS, N_RING, LEG_Z, LEN, rest_ring = G["S_ROWS"], G["N_RING"], G["LEG_Z"], G["LEN"], G["rest_ring"]
MM = ml.MM


def num(name, default):
    return type(default)(OPT.get(name, default))


OUT = Path(OPT.get("out", G["DROP"]))
RAISE, WALL = num("raise", 0.22), num("wall", 0.010)
MOVE, FRAMES = num("move", 100), num("frames", 150)
MASS, BEND, TENS, SHEAR = num("mass", 0.3), num("bend", 22.0), num("tens", 40.0), num("shear", 20.0)
GAP, SELF = num("gap", 3.0) * MM, num("self", 3.0) * MM
PIN0, PIN1 = num("pin0", 0.13), num("pin1", 0.30)                # s: pinned above PIN0, free below PIN1

scene = bpy.context.scene
for o in scene.objects:
    o.hide_viewport = False


def remeshed(name, V, F, voxel):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    md = ob.modifiers.new("r", "REMESH")
    md.mode, md.voxel_size = "VOXEL", voxel
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = out
    return ob


# ---- colliders: the left sneaker (a solid under its height field, its collar closed), the left leg, the floor, the wall
def filt(A, r, f):
    """Max or min filter of a 2D array over a disc of r cells."""
    out = A.copy()
    pad = np.pad(A, r, "edge")
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            if i * i + j * j <= r * r:
                out = f(out, pad[r + i:r + i + A.shape[0], r + j:r + j + A.shape[1]])
    return out


def blur(A, it):
    for _ in range(it):
        P_ = np.pad(A, 1, "edge")
        A = (P_[1:-1, 1:-1] * 4 + P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:]) / 8
    return A


V, F = [], []
for n in ("Y2K_SneakerUpper", "Y2K_SneakerSole"):
    v, f = ml.world_mesh(bpy.data.objects[n])
    k = len(V)
    V += v
    F += [tuple(i + k for i in q) for q in f if all(v[i].x > 0 for i in q)]
SHOE = BVHTree.FromPolygons(V, F)
bv, bf = G["BODY_V"], G["TRUNK_F"]
LEGT = BVHTree.FromPolygons(bv, [q for q in bf if all(bv[i].x > 0 and bv[i].z < 0.62 for i in q)])
STEP = 0.003
gx, gy = np.arange(0.020, 0.185, STEP), np.arange(-0.145, 0.190, STEP)
hgt = np.zeros((len(gx), len(gy)))
for i, x in enumerate(gx):
    for j, y in enumerate(gy):
        h = SHOE.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)))[0]
        l = LEGT.ray_cast(Vector((x, y, 0.175)), Vector((0, 0, -1)))[0]
        hgt[i, j] = max(h.z if h is not None else 0.0, l.z if l is not None and l.z > 0.12 else 0.0)
core = filt(filt(hgt, 8, np.maximum), 8, np.minimum)             # closes the collar's opening
hgt = np.where(hgt > 0.0, np.maximum(hgt, core), hgt)
LACE = num("lace", 3.0) * MM                                      # room for the laces and overlays to come
hgt += np.where(hgt > 0.075, LACE, 0.0)
hgt = np.where(hgt > 0, np.maximum(blur(hgt, 2), hgt - 0.004), hgt)
nx, ny = len(gx), len(gy)
TV = [(x, y, hgt[i, j]) for i, x in enumerate(gx) for j, y in enumerate(gy)]
TV += [(x, y, -0.02) for x in gx for y in gy]
TF = []
for i in range(nx - 1):
    for j in range(ny - 1):
        q = (i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1)
        TF.append(q)
        TF.append(tuple(k + nx * ny for k in reversed(q)))
rim = [i * ny for i in range(nx)] + [(nx - 1) * ny + j for j in range(1, ny)] + [i * ny + ny - 1 for i in range(nx - 2, -1, -1)] \
    + [j for j in range(ny - 2, 0, -1)]
for q in range(len(rim)):
    a_, b_ = rim[q], rim[(q + 1) % len(rim)]
    TF.append((a_, a_ + nx * ny, b_ + nx * ny, b_))
solid = remeshed("drop_solid", TV, TF, 0.004)
SV, SF = ml.world_mesh(solid)
up = max(range(len(SF)), key=lambda q: sum(SV[i].z for i in SF[q]))
if ml.newell(SV, list(SF[up])).z < 0:
    SF = [tuple(reversed(f)) for f in SF]
    solid.data.flip_normals()
# the leg above the ankle, a closed tube of its own
zs = np.arange(0.11, 0.6001, 0.01)
LV, LF, NL = [], [], 40
for z in zs:
    c = Vector((0.095 + 0.01 * (z - 0.1), -0.03, z))
    pts = []
    for k in range(NL):
        d = Vector((math.cos(math.tau * k / NL), math.sin(math.tau * k / NL), 0))
        hit = LEGT.ray_cast(c + d * 0.16, -d, 0.16)[0]
        pts.append((hit - c).length if hit is not None else 0.02)
    for k in range(NL):
        d = Vector((math.cos(math.tau * k / NL), math.sin(math.tau * k / NL), 0))
        LV.append(c + d * (pts[k] + 0.001))
for r in range(len(zs) - 1):
    for k in range(NL):
        LF.append((r * NL + k, r * NL + (k + 1) % NL, (r + 1) * NL + (k + 1) % NL, (r + 1) * NL + k))
LF += [tuple(range(NL - 1, -1, -1)), tuple((len(zs) - 1) * NL + k for k in range(NL))]
lm = bpy.data.meshes.new("drop_shin")
lm.from_pydata([tuple(v) for v in LV], [], LF)
shin = bpy.data.objects.new("drop_shin", lm)
scene.collection.objects.link(shin)
print("OUT collider", len(SV), "verts; shoe top %.3f; shin radius %.3f..%.3f" % (
    hgt.max(), min((v - Vector((0.095 + 0.01 * (v.z - 0.1), -0.03, v.z))).length for v in LV),
    max((v - Vector((0.095 + 0.01 * (v.z - 0.1), -0.03, v.z))).length for v in LV)))
ST = BVHTree.FromPolygons(SV, SF)
floor = bpy.data.meshes.new("drop_floor")
floor.from_pydata([(-.6, -.6, 0), (.6, -.6, 0), (.6, .6, 0), (-.6, .6, 0)], [], [(0, 1, 2, 3)])
wall = bpy.data.meshes.new("drop_wall")
wall.from_pydata([(WALL, -.5, -.1), (WALL, .5, -.1), (WALL, .5, .95), (WALL, -.5, .95)], [], [(0, 1, 2, 3)])
walls = []
for me in (floor, wall):
    ob = bpy.data.objects.new(me.name, me)
    scene.collection.objects.link(ob)
    walls.append(ob)
assert wall.polygons[0].normal.x > 0.9, tuple(wall.polygons[0].normal)
for ob in [solid, shin] + walls:
    ob.modifiers.new("c", "COLLISION")
    ob.collision.thickness_outer = 0.0015
    ob.collision.thickness_inner = 0.02
    ob.collision.cloth_friction = num("friction", 8.0)
    ob.collision.damping = 0.6


# ---- the hem's place: level behind the ankle, up over the instep, off the sneaker
def off(p):
    loc, nor, _, _ = ST.find_nearest(p)
    return (p - loc).dot(nor), nor


def top_at(x, y):
    hit = ST.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)))[0]
    return hit.z if hit is not None else 0.0


def hem_line():
    """Level at z HEM_LOW behind the ankle; in front it lies over the instep, rising smoothly at the sides."""
    Q = rest_ring(LEN)
    want = GAP + 1.0 * MM
    need = np.array([top_at(x, y) for x, y in Q])
    need = np.where(need > 0.072, need + want, 0.0)              # only over the upper; beside it the hem hangs free
    z = np.array([HEM_LOW + 0.030 * ml.smoothstep(-0.03, 0.06, y) for _, y in Q])
    z = np.maximum(z, need)
    for _ in range(120):
        z = np.maximum(0.5 * z + 0.25 * (np.roll(z, 1) + np.roll(z, -1)), np.maximum(need, HEM_LOW))
    P = [Vector((q[0], q[1], zz)) for q, zz in zip(Q, z)]
    for _ in range(40):
        bad = 0
        for i, p in enumerate(P):
            d, nor = off(p)
            if d < want:
                P[i] = p + Vector((nor.x, nor.y, max(nor.z, 0))) * (want - d)
                bad += 1
        if not bad:
            break
    return np.array([tuple(p) for p in P])


HEM_LOW = num("hem", 0.064)
H = hem_line()
R0 = rest_ring(LEN)
print("OUT hem length %.3f m, its cut %.3f; z %.3f..%.3f, x %.3f..%.3f, y %.3f..%.3f, off the shoe min %.1f mm" % (
    float(np.linalg.norm(np.roll(H, -1, 0) - H, axis=1).sum()),
    float(np.linalg.norm(np.roll(R0, -1, 0) - R0, axis=1).sum()), H[:, 2].min(), H[:, 2].max(), H[:, 0].min(),
    H[:, 0].max(), H[:, 1].min(), H[:, 1].max(), min(off(Vector(p))[0] for p in H) * 1000))

# ---- the cloth
rows = np.array([np.column_stack([rest_ring(s), np.full(N_RING, LEG_Z + RAISE - s)]) for s in S_ROWS])
nr = len(S_ROWS)
verts = rows.reshape(-1, 3)
faces = [(r * N_RING + j, (r + 1) * N_RING + j, (r + 1) * N_RING + (j + 1) % N_RING, r * N_RING + (j + 1) % N_RING)
         for r in range(nr - 1) for j in range(N_RING)]
me = bpy.data.meshes.new("drop_leg")
me.from_pydata(verts.tolist(), [], faces)
ob = bpy.data.objects.new("drop_leg", me)
scene.collection.objects.link(ob)
pin = ob.vertex_groups.new(name="pin")
for r, s in enumerate(S_ROWS):
    w = 1.0 - ml.smoothstep(PIN0, PIN1, s)
    if r == nr - 1:
        w = 1.0
    if w > 0:
        pin.add(list(range(r * N_RING, (r + 1) * N_RING)), w, "REPLACE")
stiff = ob.vertex_groups.new(name="stiff")                        # the turned hem is stiffer
for r, s in enumerate(S_ROWS):
    w = ml.smoothstep(LEN - 0.034, LEN - 0.016, s)
    if w > 0:
        stiff.add(list(range(r * N_RING, (r + 1) * N_RING)), w, "REPLACE")
ob.shape_key_add(name="Basis")
key = ob.shape_key_add(name="end")
endpos = verts.copy()
endpos[:, 2] -= RAISE
endpos[-N_RING:] = H
key.data.foreach_set("co", endpos.ravel())
key.value = 0.0
key.keyframe_insert("value", frame=1)
key.value = 1.0
key.keyframe_insert("value", frame=MOVE)
for fc in me.shape_keys.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
md = ob.modifiers.new("cloth", "CLOTH")
st, co = md.settings, md.collision_settings
st.quality = num("quality", 20)
st.mass = MASS
st.tension_stiffness = st.compression_stiffness = TENS
st.shear_stiffness = SHEAR
st.bending_model = "ANGULAR"
st.bending_stiffness = BEND
st.vertex_group_bending = "stiff"
st.bending_stiffness_max = BEND * num("hemx", 8.0)
st.tension_damping = st.compression_damping = st.shear_damping = 10
st.bending_damping = num("bdamp", 1.0)
st.air_damping = 1.0
st.vertex_group_mass = "pin"
st.pin_stiffness = 5.0
co.use_collision = True
co.collision_quality = num("cq", 5)
co.distance_min = GAP - 1.5 * MM
co.use_self_collision = True
co.self_distance_min = SELF
co.self_friction = 5.0
md.point_cache.frame_start, md.point_cache.frame_end = 1, FRAMES
scene.frame_start, scene.frame_end = 1, FRAMES
scene.gravity = (0, 0, -num("gravity", 4.0))
t0 = time.time()
prev = P = None
for f in range(1, FRAMES + 1):
    scene.frame_set(f)
    if f % 10 == 0 or f == FRAMES:
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        P = np.zeros(len(verts) * 3)
        ev.data.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        print("OUT frame", f, "%.0f s" % (time.time() - t0), "step mm",
              None if prev is None else round(float(np.abs(P - prev).max() * 1000), 1),
              "x %.3f..%.3f y %.3f..%.3f zmin %.3f" % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(),
                                                       P[:, 2].min()), flush=True)
        prev = P
# the creases' saw-tooth edges: volume-keeping (Taubin) smoothing below the pins, off the sneaker and the shin again
P = P.copy()
idx = np.arange(len(P)).reshape(nr, N_RING)
free = np.array([ml.smoothstep(PIN0, PIN1, s) for s in S_ROWS])
free[-1] = 0.0
W = np.repeat(free, N_RING)[:, None]
LTREE = BVHTree.FromPolygons(LV, LF)
for it in range(num("smooth", 6)):
    for lam in (0.5, -0.53):
        A = P.reshape(nr, N_RING, 3)
        up, dn = np.vstack([A[:1], A[:-1]]), np.vstack([A[1:], A[-1:]])
        m = (up + dn + np.roll(A, 1, 1) + np.roll(A, -1, 1)) / 4
        P = P + W * lam * (m - A).reshape(-1, 3)
    for i in np.where(W[:, 0] > 0)[0]:
        for tree, want in ((ST, GAP - 1 * MM), (LTREE, 2 * MM)):
            loc, nor, _, dist = tree.find_nearest(Vector(P[i]))
            if dist < 0.03:
                d_ = (Vector(P[i]) - loc).dot(nor)
                if d_ < want:
                    P[i] += np.array(nor) * (want - d_)
        P[i, 0] = max(P[i, 0], WALL)
# the hem's back and sides settle onto the sole's edge (top at z 0.053 [measured]); over the instep it stays
sink = num("sink", 8.0) * MM * np.array([ml.smoothstep(LEN - 0.075, LEN - 0.005, s) for s in S_ROWS])[:, None]     * np.array([1 - ml.smoothstep(0.070, 0.100, z) for z in H[:, 2]])[None, :]
P = P.reshape(nr, N_RING, 3)
P[:, :, 2] -= sink
P = P.reshape(-1, 3)
R = P.reshape(nr, N_RING, 3)
OUT.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(OUT, rows=R.astype(np.float32))
tri = [t for q in faces for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
own, _ = ml.crossings({"leg": ([Vector(p) for p in P], tri)})
inside = sum(1 for p in P if p[2] < 0.6 and off(Vector(p))[0] < 0)
e = np.linalg.norm(R[1:] - R[:-1], axis=2) / np.linalg.norm(rows[1:] - rows[:-1], axis=2)
g = np.linalg.norm(np.roll(R, -1, 1) - R, axis=2) / np.linalg.norm(np.roll(rows, -1, 1) - rows, axis=2)
print("OUT self crossings", own, "inside the solid", inside, "stretch along %.2f..%.2f round %.2f..%.2f" % (
    *np.percentile(e, (1, 99)), *np.percentile(g, (1, 99))))
print("OUT wrote", OUT)
