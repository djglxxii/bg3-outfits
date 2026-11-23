"""Aerobics Instructor Outfit, sweatbands test build (stage1-plan.md §13.3, "Test first"): crude bands.

Not the item's art. A plain headband and two plain wristbands, only to learn in game whether the Underwear slot draws
with the leotard on, whether the vanilla underwear stays (keep_parent_visuals), and what helmets and gloves do in
adventure mode. The real pieces are modelled at stage 3.

- Headband: rigid to Head_M, as Larian's HUM_F circlets and headbands are [measured, HUM_F_CLT_Headwear_*]. Its line
  follows HUM_F_CLT_Headwear_Circlet_Leather_A's: low at the back, higher at the sides, over the brows at the front,
  raised at the sides here to clear the ears. 40 mm wide, 5 mm thick, 2 mm off HUM_F_NKD_Head_B and its scalp
  (the line, width, thickness and clearance are mine for the test).
- Wristbands: 75 mm up the forearm from the wrist joint (Wrist_L/R), 5.5 mm thick, 1.5 mm off the body, weights
  copied from the body under them (mine for the test).
- Rounded edges (a stadium cross-section), smooth shading, each piece unwrapped on its own block of one atlas.

The vanilla head and circlet are read from reference/game/workbench/build-aerobics-sweatbands/vanilla/ (glTF
conversions of the game's GR2s), imported for measuring and deleted again. The result goes to its own file,
reference/game/workbench/aerobics-sweatbands-test.blend, with --save; the workbench is never saved.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/create_aerobics_sweatbands_test.py -- [--save]
  then: blender.cmd --background reference/game/workbench/aerobics-sweatbands-test.blend --python-exit-code 1
      --python tools/export_aerobics.py -- --item sweatbands
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
VANILLA = ROOT / "reference/game/workbench/build-aerobics-sweatbands/vanilla"
OUT_BLEND = ROOT / "reference/game/workbench/aerobics-sweatbands-test.blend"
REVIEW = ROOT / "projects/aerobics-sweatbands/review"
COLLECTION = "AER_Sweatbands"

HEAD_W, HEAD_T, HEAD_GAP = 0.040, 0.005, 0.002            # band width, thickness, clearance (m) [mine]
# centre line z(theta) = A + B cos(theta) + C cos(2 theta): front 1.768, sides 1.755, back 1.722 [mine, from the
# circlet's line: front 1.741-1.776, sides 1.726-1.740, back 1.700-1.711, raised at the sides for the ears]
FRONT, SIDES, BACK = 1.768, 1.755, 1.722
WRIST_LEN, WRIST_T, WRIST_GAP, WRIST_PAST = 0.075, 0.0055, 0.0015, 0.003
N_HEAD, N_WRIST = 96, 48

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
scene = bpy.context.scene


def world_vertices(obj):
    m = obj.matrix_world
    return np.array([tuple(m @ v.co) for v in obj.data.vertices])


def import_gltf(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(VANILLA / name))
    return [o for o in bpy.data.objects if o not in before]


def remove(objs):
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)


# --- the vanilla head and circlet, in this scene's coordinates -------------------------------------------------
head_objs = import_gltf("HUM_F_NKD_Head_B.gltf")
head_rig = next(o for o in head_objs if o.type == "ARMATURE")
offset = (rig.matrix_world @ rig.data.bones["Head_M"].head_local) - (head_rig.matrix_world @ head_rig.data.bones["Head_M"].head_local)
print(f"OUT Head_M: the imported head's bone sits {offset.length * 1000:.2f} mm from the workbench's")
assert offset.length < 1e-3, "the vanilla head doesn't line up with the workbench armature"
skull = np.vstack([world_vertices(o) for o in head_objs if o.type == "MESH" and o.name.split(".")[0] in
                   ("HUM_F_NKD_Head_B_Mesh", "HUM_F_NKD_Head_B_Scalp_Mesh")])
eyes = np.vstack([world_vertices(o) for o in head_objs if o.type == "MESH" and o.name.startswith("HUM_F_NKD_Head_B_Eyes_Mesh")])
ears = np.vstack([world_vertices(o) for o in head_objs if o.type == "MESH" and o.name.startswith("HUM_F_NKD_Head_B_Ears_Mesh")])
remove(head_objs)
circ_objs = import_gltf("HUM_F_CLT_Headwear_Circlet_Leather_A.gltf")
circlet = world_vertices(next(o for o in circ_objs if o.type == "MESH" and o.name.endswith("_A_Mesh")))
remove(circ_objs)
centre = np.array([(circlet[:, 0].min() + circlet[:, 0].max()) / 2, (circlet[:, 1].min() + circlet[:, 1].max()) / 2])
front = np.sign(eyes[:, 1].mean() - centre[1])               # the face's side along y
print(f"OUT ring centre (x, y) {np.round(centre, 4)}, face toward {'+' if front > 0 else '-'}y; "
      f"ears top z {ears[:, 2].max():.4f}")


def head_radius(theta, z):
    """The skull's (head and scalp) largest radius near (theta, z) about the ring's vertical axis."""
    d = skull[:, :2] - centre
    ang = np.arctan2(d[:, 0], d[:, 1] * front)
    r = np.hypot(d[:, 0], d[:, 1])
    da = np.abs((ang - theta + math.pi) % (2 * math.pi) - math.pi)
    for wa, wz in ((0.06, 0.004), (0.10, 0.006), (0.16, 0.010)):
        near = (da < wa) & (np.abs(skull[:, 2] - z) < wz)
        if near.any():
            return r[near].max()
    return np.nan


def profile(width, thick, rows=8, arc=4):
    """A stadium cross-section, (d off the surface, h across the band), going round: outer face, top, inner, bottom."""
    half, rr = width / 2 - thick / 2, thick / 2
    pts = [(thick, h) for h in np.linspace(-half, half, rows)]
    pts += [(rr + rr * math.cos(a), half + rr * math.sin(a)) for a in np.linspace(0, math.pi, arc + 2)[1:-1]]
    pts += [(0.0, h) for h in np.linspace(half, -half, rows)]
    pts += [(rr - rr * math.cos(a), -half - rr * math.sin(a)) for a in np.linspace(0, math.pi, arc + 2)[1:-1]]
    return pts


def ring_mesh(name, grid, closed_u=True):
    """A torus-like mesh from grid[i][j] (i round the band, j round the cross-section), with UVs per corner."""
    ni, nj = len(grid), len(grid[0])
    verts = [tuple(p) for row in grid for p in row]
    faces = [(i * nj + j, i * nj + (j + 1) % nj, ((i + 1) % ni) * nj + (j + 1) % nj, ((i + 1) % ni) * nj + j)
             for i in range(ni) for j in range(nj)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    mid = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    # a closed surface faces out when its faces' normals sum positive against their offset from the middle
    if sum((p.center - mid).dot(p.normal) * p.area for p in me.polygons) < 0:
        me.flip_normals()
    for p in me.polygons:
        p.use_smooth = True
    return me, ni, nj


def set_uvs(me, ni, nj, block):
    """u round the band, v round the cross-section, in block (u0, v0, u1, v1); seams at i = 0 and j = 0."""
    u0, v0, u1, v1 = block
    uv = me.uv_layers.new(name="UVMap")
    for f, p in enumerate(me.polygons):
        i, j = divmod(f, nj)
        corners = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
        for loop, (a, b) in zip(p.loop_indices, corners):
            uv.data[loop].uv = (u0 + (u1 - u0) * a / ni, v0 + (v1 - v0) * b / nj)


def bind(obj, weights):
    for g in sorted({g for w in weights for g in w}):
        obj.vertex_groups.new(name=g)
    for v, w in enumerate(weights):
        for g, x in w.items():
            obj.vertex_groups[g].add([v], x, "REPLACE")
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted()
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = rig


# --- headband -------------------------------------------------------------------------------------------------
A = (SIDES + (FRONT + BACK) / 2) / 2
B = (FRONT - BACK) / 2
C = (FRONT + BACK) / 2 - A
prof = profile(HEAD_W, HEAD_T)
thetas = np.linspace(0, 2 * math.pi, N_HEAD, endpoint=False)
radii = np.array([[head_radius(t, A + B * math.cos(t) + C * math.cos(2 * t) + h) for _, h in prof] for t in thetas])
for j in range(radii.shape[1]):                               # fill and smooth round the band
    col = radii[:, j]
    good = ~np.isnan(col)
    col = np.interp(np.arange(N_HEAD), np.flatnonzero(good), col[good], period=N_HEAD)
    radii[:, j] = np.convolve(np.r_[col[-3:], col, col[:3]], np.ones(7) / 7, mode="valid")
inner = np.zeros(N_HEAD)
grid = []
for i, t in enumerate(thetas):
    zc = A + B * math.cos(t) + C * math.cos(2 * t)
    row = []
    for j, (d, h) in enumerate(prof):
        r = radii[i, j] + HEAD_GAP + d
        row.append((centre[0] + r * math.sin(t), centre[1] + front * r * math.cos(t), zc + h))
    grid.append(row)
me, ni, nj = ring_mesh("AER_Headband", grid)
set_uvs(me, ni, nj, (0.02, 0.52, 0.98, 0.98))
headband = bpy.data.objects.new("AER_Headband", me)
bind(headband, [{"Head_M": 1.0}] * len(me.vertices))

# --- wristbands -----------------------------------------------------------------------------------------------
B_VERTS = world_vertices(body)
B_GROUPS = [{body.vertex_groups[g.group].name: g.weight for g in v.groups if g.weight > 0} for v in body.data.vertices]
tree = KDTree(len(B_VERTS))
for k, co in enumerate(B_VERTS):
    tree.insert(co, k)
tree.balance()


def wristband(side):
    wrist = rig.matrix_world @ rig.data.bones[f"Wrist_{side}"].head_local
    elbow = rig.matrix_world @ rig.data.bones[f"Elbow_{side}"].head_local
    axis = (wrist - elbow).normalized()
    up = (Vector((0, 0, 1)) - axis * axis.z).normalized()       # phi = 0 on the top of the forearm
    side_v = axis.cross(up)
    rel = B_VERTS - np.array(wrist)
    t = rel @ np.array(axis)
    radial = rel - np.outer(t, axis)
    phi = np.arctan2(radial @ np.array(side_v), radial @ np.array(up))
    r = np.linalg.norm(radial, axis=1)
    near_arm = (t > -WRIST_LEN - 0.02) & (t < 0.02) & (r < 0.06)
    prof = profile(WRIST_LEN, WRIST_T)
    phis = np.linspace(0, 2 * math.pi, N_WRIST, endpoint=False)
    # the band's own axis coordinate runs from the wrist (t = +WRIST_PAST) toward the elbow
    tc = WRIST_PAST - WRIST_LEN / 2
    radii = np.full((N_WRIST, len(prof)), np.nan)
    for i, p in enumerate(phis):
        da = np.abs((phi - p + math.pi) % (2 * math.pi) - math.pi)
        for j, (_, h) in enumerate(prof):
            for wa, wt in ((0.15, 0.006), (0.25, 0.010), (0.40, 0.016)):
                m = near_arm & (da < wa) & (np.abs(t - (tc + h)) < wt)
                if m.any():
                    radii[i, j] = r[m].max()
                    break
    for j in range(radii.shape[1]):
        col = radii[:, j]
        good = ~np.isnan(col)
        col = np.interp(np.arange(N_WRIST), np.flatnonzero(good), col[good], period=N_WRIST)
        radii[:, j] = np.convolve(np.r_[col[-2:], col, col[:2]], np.ones(5) / 5, mode="valid")
    grid = []
    for i, p in enumerate(phis):
        direction = up * math.cos(p) + side_v * math.sin(p)
        grid.append([tuple(wrist + axis * (tc + h) + direction * (radii[i, j] + WRIST_GAP + d))
                     for j, (d, h) in enumerate(prof)])
    return grid, float(np.nanmin(radii)), float(np.nanmax(radii))


grids = {}
for side in ("L", "R"):
    grids[side], rmin, rmax = wristband(side)
    print(f"OUT wrist {side}: body radius {rmin * 1000:.1f}-{rmax * 1000:.1f} mm under the band")
# one object, left first then right (meshlib.pair's order); each side unwrapped on its own block
meL, ni, nj = ring_mesh("AER_Wristband_L", grids["L"])
meR, _, _ = ring_mesh("AER_Wristband_R", grids["R"])
set_uvs(meL, ni, nj, (0.02, 0.02, 0.98, 0.24))
set_uvs(meR, ni, nj, (0.02, 0.26, 0.98, 0.48))
objs = [bpy.data.objects.new(me.name, me) for me in (meL, meR)]
coll = bpy.data.collections.new(COLLECTION)
scene.collection.children.link(coll)
for o in objs + [headband]:
    coll.objects.link(o)
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.join()
wristbands = bpy.context.view_layer.objects.active
wristbands.name = wristbands.data.name = "AER_Wristband"
weights = []
for v in wristbands.data.vertices:
    found = tree.find_n(v.co, 4)
    acc = {}
    total = 0.0
    for co, k, dist in found:
        w = 1.0 / max(dist, 1e-4)
        total += w
        for g, x in B_GROUPS[k].items():
            acc[g] = acc.get(g, 0.0) + w * x
    top = dict(sorted(acc.items(), key=lambda kv: -kv[1])[:4])
    s = sum(top.values())
    weights.append({g: x / s for g, x in top.items()})
bind(wristbands, weights)

tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (headband, wristbands)}
front_z = [A + B + C - HEAD_W / 2, A + B + C + HEAD_W / 2]
report = {"note": "crude test bands, not the item's art (stage1-plan.md §13.3)",
          "headband": {"line_z": {"front": FRONT, "sides": SIDES, "back": BACK}, "front_edges_z": front_z,
                       "width_m": HEAD_W, "thick_m": HEAD_T, "gap_m": HEAD_GAP, "bone": "Head_M"},
          "wristbands": {"length_m": WRIST_LEN, "thick_m": WRIST_T, "gap_m": WRIST_GAP,
                         "groups": sorted({g for w in weights for g in w})},
          "triangles": tris}
print("OUT", json.dumps(report))
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "test-bands.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), copy=True)
    print(f"OUT saved {OUT_BLEND} (the workbench itself is unchanged)")
