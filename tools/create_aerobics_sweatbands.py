"""Aerobics Instructor Outfit, stage 3: the Headband and Wristbands item (stage1-plan.md §13, §14).

The crude test bands passed in game (1.0.0.13, plan §13.6): the slot draws with the leotard on, the underwear stays,
and the user liked the look. This builds the real pieces on the same line and sizes, with what the test lacked:
- **Every head that wears the fit.** HUM_F's fit is worn by human, elf, half-elf and tiefling females, 31 heads in
  all (reference/game/workbench/build-aerobics-sweatbands/heads/, from the game's GR2s). Their skulls are identical
  from the sides back and differ only over the brow and forehead, by up to about 6 mm. Larian's own circlet and
  headband sink into every one of them (tools/measure_aerobics_heads.py); what must not happen is skin coming out
  through the outer face. So the inner surface sits GAP off the median head, and further out wherever the largest
  head would come within MARGIN of the outer face.
- **Smooth surfaces.** The radius fields are smoothed with their floor re-applied each pass, so the smoothing can't
  pull the band into a bulge (the test band came within 0.08 mm of Head_B that way).
- **Seams where they don't show**: the headband's at the back of the head, the wristbands' on the inside of the
  wrist; round the cross-section, on the inner face against the skin.
- The real UVs come with the grid (stage 5 reviews them): u round the band, v round the cross-section, at TEXELS
  per metre of a 2048 map, the headband in one strip, the wristbands mirrored onto one block (meshlib.pair order:
  the left band's faces, then the same faces mirrored).

Both pieces are plain shells (stadium cross-section, rounded edges). The rib, the wristbands' soft fold and the
terry pile go in the maps at stage 6. Weights are stage 4. The workbench is saved only with --save.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/create_aerobics_sweatbands.py -- [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
REVIEW = ROOT / "projects/aerobics-sweatbands/review"
COLLECTION, MATERIAL = "AER_Sweatbands", "AER_Sweatbands"
MM = 0.001

# Headband: the test's line, width and thickness [mine, passed in game]: centre line z(theta) = A + B cos + C cos 2
# with front 1.768, sides 1.755, back 1.722 (from the vanilla leather circlet's line, raised at the sides for ears).
FRONT, SIDES, BACK = 1.768, 1.755, 1.722
HEAD_W, HEAD_T = 40 * MM, 5 * MM
GAP, MARGIN = 1.5 * MM, 1.5 * MM          # off the median head; skin at least this far under the outer face [mine]
# Wristbands: 75 mm up the forearm from 3 mm past the wrist joint, 5.5 mm thick, 1.5 mm off the body [test, mine]
WRIST_LEN, WRIST_T, WRIST_GAP, WRIST_PAST = 75 * MM, 5.5 * MM, 1.5 * MM, 3 * MM
N_HEAD, N_WRIST = 96, 48                  # segments round each band
TEXELS = 3300                             # per metre at 2048: the warmers' 3,623 would not fit the headband's strip
RAY = 0.2                                 # m: rays start this far out from a band's axis

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]


# ---------------------------------------------------------------------------------------------- shared helpers
def gltf_mesh(path, suffixes):
    """Bind-pose vertices and triangles of the named meshes in a glTF, in this workbench's frame (x, -z, y)."""
    g = json.loads(path.read_text(encoding="utf-8"))
    blobs = {}

    def read(index, width):
        a = g["accessors"][index]
        bv = g["bufferViews"][a["bufferView"]]
        uri = g["buffers"][bv["buffer"]]["uri"]
        blob = blobs.setdefault(uri, (path.parent / uri).read_bytes())
        dtype = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
        item = np.dtype(dtype).itemsize * width
        stride = bv.get("byteStride") or item
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = np.frombuffer(blob, np.uint8, count=stride * (a["count"] - 1) + item, offset=off)
        rows = np.lib.stride_tricks.as_strided(raw, shape=(a["count"], item), strides=(stride, 1))
        return rows.copy().view(dtype).reshape(a["count"], width)

    verts, tris = [], []
    for m in g["meshes"]:
        if not any(m["name"] == path.stem + s for s in suffixes):
            continue
        for prim in m["primitives"]:
            P = read(prim["attributes"]["POSITION"], 3).astype(float)
            base = sum(len(v) for v in verts)
            verts.append(np.c_[P[:, 0], -P[:, 2], P[:, 1]])
            tris.append(read(prim["indices"], 1).reshape(-1, 3).astype(int) + base)
    return np.vstack(verts), np.vstack(tris)


def gltf_points(path, suffixes):
    return gltf_mesh(path, suffixes)[0]


def fill_periodic(field):
    """Fill NaNs along axis 0 (round the band) by periodic interpolation, column by column."""
    n = field.shape[0]
    for j in range(field.shape[1]):
        col = field[:, j]
        good = ~np.isnan(col)
        field[:, j] = np.interp(np.arange(n), np.flatnonzero(good), col[good], period=n)
    return field


def smooth2d(f, k_round=2, k_across=1):
    """Box smoothing, periodic round the band (axis 0), clamped across it (axis 1)."""
    g = f.copy()
    for _ in range(k_round):
        g = (np.roll(g, 1, 0) + g + np.roll(g, -1, 0)) / 3
    for _ in range(k_across):
        h = g.copy()
        h[1:-1] = g[1:-1]
        h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
        g = h
    return g


def fit_above(floor, passes=12):
    """A smooth field that stays on or above `floor`: smooth, lift back to the floor, repeat; end on the floor."""
    f = floor.copy()
    for _ in range(passes):
        f = np.maximum(smooth2d(f), floor)
    return f


def profile(width, thick, rows, arc=4):
    """A stadium cross-section, (d off the inner surface, h across the band), starting at the middle of the inner
    face (the v seam, against the skin) and going down it, round the bottom, up the outer face, over the top."""
    half, rr = width / 2 - thick / 2, thick / 2
    pts = [(0.0, h) for h in np.linspace(0, -half, rows // 2 + 1)]
    pts += [(rr - rr * math.cos(a), -half - rr * math.sin(a)) for a in np.linspace(0, math.pi, arc + 2)[1:-1]]
    pts += [(thick, h) for h in np.linspace(-half, half, rows + 1)]
    pts += [(rr + rr * math.cos(a), half + rr * math.sin(a)) for a in np.linspace(0, math.pi, arc + 2)[1:-1]]
    pts += [(0.0, h) for h in np.linspace(half, 0, rows // 2 + 1)[:-1]]
    return pts


def lengths(pts):
    """Cumulative arc length round a closed polyline (with the closing segment)."""
    P = np.array(pts)
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    return np.r_[0, np.cumsum(seg)]


def ring_part(grid):
    """A closed torus-like Part from grid[i][j] (i round the band, j round the cross-section), faces i-major."""
    ni, nj = len(grid), len(grid[0])
    part = ml.Part()
    verts = [Vector(p) for row in grid for p in row]
    faces = [(i * nj + j, ((i + 1) % ni) * nj + j, ((i + 1) % ni) * nj + (j + 1) % nj, i * nj + (j + 1) % nj)
             for i in range(ni) for j in range(nj)]
    part.add(verts, faces, [0] * len(faces))
    return part


def outward(part):
    """Flip the part's faces if its closed surface faces in (signed volume)."""
    mid = sum(part.verts, Vector()) / len(part.verts)
    vol = sum((part.verts[f[0]] - mid).dot((part.verts[f[1]] - mid).cross(part.verts[f[2]] - mid))
              + (part.verts[f[0]] - mid).dot((part.verts[f[2]] - mid).cross(part.verts[f[3]] - mid)) for f in part.faces)
    if vol < 0:
        part.faces = [tuple(reversed(f)) for f in part.faces]
    return part


# ---------------------------------------------------------------------------------------------- headband
A = (SIDES + (FRONT + BACK) / 2) / 2
B = (FRONT - BACK) / 2
C = (FRONT + BACK) / 2 - A
heads = sorted(HEADS.glob("*_F_NKD_Head_*.gltf"))
ears = [gltf_points(p, ("_Ears_Mesh",)) for p in heads]
circ = gltf_points(ROOT / "reference/game/workbench/build-aerobics-sweatbands/vanilla/"
                          "HUM_F_CLT_Headwear_Circlet_Leather_A.gltf", ("_Mesh",))
centre = np.array([(circ[:, 0].min() + circ[:, 0].max()) / 2, (circ[:, 1].min() + circ[:, 1].max()) / 2])
eye = gltf_points(heads[0], ("_Eyes_Mesh",))
FACE = np.sign(eye[:, 1].mean() - centre[1])                 # the face's side along y
thetas = math.pi + np.arange(N_HEAD) * 2 * math.pi / N_HEAD    # i = 0 at the back: the u seam
H = np.linspace(-HEAD_W / 2, HEAD_W / 2, 21)                   # the fine field across the band


def zc(t):
    return A + B * math.cos(t) + C * math.cos(2 * t)


def skull_field(path):
    """The head's outermost surface (head and scalp) along horizontal rays toward the band's axis, at every
    (theta, height) of the band: exact, where the largest vertex in a window was noisy."""
    V, T = gltf_mesh(path, ("_Mesh", "_Scalp_Mesh"))
    tree = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(t) for t in T], all_triangles=True)
    f = np.full((N_HEAD, len(H)), np.nan)
    for i, t in enumerate(thetas):
        d = Vector((math.sin(t), FACE * math.cos(t), 0.0))
        for j, h in enumerate(H):
            origin = Vector((centre[0], centre[1], zc(t) + h)) + d * RAY
            hit = tree.ray_cast(origin, -d, RAY)
            if hit[0] is not None:
                f[i, j] = RAY - hit[3]
    return fill_periodic(f)


fields = np.array([skull_field(p) for p in heads])              # (heads, round, across)
E_max, E_med = fields.max(0), np.median(fields, 0)
floor = np.maximum(E_med + GAP, E_max - (HEAD_T - MARGIN))
R_in = fit_above(floor)
head_prof = profile(HEAD_W, HEAD_T, rows=8)


def r_at(i, h):
    return np.interp(h, H, R_in[i])


grid = []
for i, t in enumerate(thetas):
    direction = np.array([math.sin(t), FACE * math.cos(t)])
    row = []
    for d, h in head_prof:
        r = r_at(i, h) + d
        xy = centre + direction * r
        row.append((xy[0], xy[1], zc(t) + h))
    grid.append(row)
headband = outward(ring_part(grid))
# u: length round the outer face's middle row; v: round the cross-section
outer_mid = [grid[i][next(k for k, (d, h) in enumerate(head_prof) if d == HEAD_T and abs(h) < 1e-9)]
             for i in range(N_HEAD)]
u_head = lengths(outer_mid)
v_head = lengths([(d, h) for d, h in head_prof])
head_uv = (u_head, v_head, (0.02, 0.97 - v_head[-1] * TEXELS / 2048))
per_head = []
for p, F in zip(heads, fields):
    sink = (F - R_in).max() / MM                                 # deepest the skull reaches into the band
    float_front = (R_in - F)[np.r_[0:N_HEAD // 6, -N_HEAD // 6:0] + N_HEAD // 2].max() / MM   # within 60 deg of the front
    per_head.append({"head": p.stem, "sink_mm": round(float(sink), 2), "under_outer_face_mm": round(HEAD_T / MM - sink, 2),
                     "front_float_mm": round(float(float_front), 2)})


if "--diag" in ARGS:
    # the gap between the band's inner face and each forehead, across the band (rows bottom to top), at the front
    # centre and 30 degrees off it: the median and largest over the heads, and which race sets the outer limit
    names = [p.stem[:3] for p in heads]
    for label, i in (("front", N_HEAD // 2), ("30 deg", N_HEAD // 2 + N_HEAD // 12)):
        print(f"OUT diag {label}: h(mm) median-gap max-gap  limit-set-by")
        for j, h in enumerate(H):
            gaps = (R_in[i, j] - fields[:, i, j]) / MM
            who = names[int(np.argmax(fields[:, i, j]))]
            print(f"OUT diag   {h / MM:+6.1f}  {np.median(gaps):5.1f}  {gaps.max():5.1f}   {who}")


# ---------------------------------------------------------------------------------------------- wristbands
BODY_TREE = ml.tree(*ml.world_mesh(body, triangles=True))


def wristband_grid():
    """The left band, in world space. phi = 0 on the inside of the wrist (the palm side, the seam)."""
    wrist = rig.matrix_world @ rig.data.bones["Wrist_L"].head_local
    elbow = rig.matrix_world @ rig.data.bones["Elbow_L"].head_local
    axis = (wrist - elbow).normalized()
    up = (Vector((0, 0, 1)) - axis * axis.z).normalized()       # the back of the wrist, palm down
    side = axis.cross(up)
    phis = np.arange(N_WRIST) * 2 * math.pi / N_WRIST
    T = np.linspace(WRIST_PAST - WRIST_LEN, WRIST_PAST, 31)
    f = np.full((N_WRIST, len(T)), np.nan)
    for i, p in enumerate(phis):
        d = -up * math.cos(p) + side * math.sin(p)
        for j, tt in enumerate(T):
            hit = BODY_TREE.ray_cast(wrist + axis * tt, d, 0.08)
            if hit[0] is not None:
                f[i, j] = hit[3]
    f = fill_periodic(f)
    Rw = fit_above(f + WRIST_GAP)
    prof = profile(WRIST_LEN, WRIST_T, rows=12)
    tc = WRIST_PAST - WRIST_LEN / 2
    g = []
    for i, p in enumerate(phis):
        direction = -up * math.cos(p) + side * math.sin(p)
        g.append([tuple(wrist + axis * (tc + h) + direction * (float(np.interp(tc + h, T, Rw[i])) + d))
                  for d, h in prof])
    under = (Rw - f).min() / MM
    return g, prof, under


wgrid, wprof, w_gap = wristband_grid()
left = outward(ring_part(wgrid))
wristbands = ml.pair(left)
outer_rows = [k for k, (d, h) in enumerate(wprof) if d == WRIST_T]
u_wrist = lengths([wgrid[i][outer_rows[len(outer_rows) // 2]] for i in range(N_WRIST)])
v_wrist = lengths([(d, h) for d, h in wprof])
wrist_uv = (u_wrist, v_wrist, (0.02, 0.02))


# ---------------------------------------------------------------------------------------------- objects, UVs, gates
def assign_uvs(obj, part, uv_spec, mirrored):
    """UVs per corner, matched by vertex: each face's corners in the grid's (i, j) order, whatever its winding."""
    me = obj.data
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    u_len, v_len, (u0, v0) = uv_spec
    ni, nj = len(u_len) - 1, len(v_len) - 1
    k = TEXELS / 2048
    count = ni * nj
    for poly in me.polygons:
        f = poly.index % count
        i, j = divmod(f, nj)
        side = poly.index // count                               # 0 left (or the only band), 1 the mirrored right
        offset = side * ni * nj
        key = {offset + i * nj + j: (i, j), offset + ((i + 1) % ni) * nj + j: (i + 1, j),
               offset + ((i + 1) % ni) * nj + (j + 1) % nj: (i + 1, j + 1), offset + i * nj + (j + 1) % nj: (i, j + 1)}
        for loop in poly.loop_indices:
            a, b = key[me.loops[loop].vertex_index]
            layer.data[loop].uv = (u0 + u_len[a] * k, v0 + v_len[b] * k)


objs = {}
for name, part, spec in (("AER_Headband", headband, head_uv), ("AER_Wristband", wristbands, wrist_uv)):
    obj, tris = ml.make_object(name, part, COLLECTION, MATERIAL, provisional_uv=False)
    assign_uvs(obj, part, spec, name == "AER_Wristband")
    objs[name] = (obj, tris)

# gates: crossings within and between the pieces, the head's crossings with the ears, clearances
meshes = {n: ml.world_mesh(o, triangles=True) for n, (o, _) in objs.items()}
own, pairs = ml.crossings(meshes)
ear_hits = {}
hb_tree = ml.tree(*meshes["AER_Headband"])
for p, E in zip(heads, ears):
    hits = 0
    # an ear point inside the band's solid: nearest band face, behind it
    for v in E:
        q, n, _, dist = hb_tree.find_nearest(Vector(v))
        if q is not None and dist < 0.01 and (Vector(v) - q).dot(n) < 0:
            hits += 1
    ear_hits[p.stem] = hits
body_tree = ml.tree(*ml.world_mesh(body))
w_clear, _ = ml.clearance(meshes["AER_Wristband"][0], body_tree)
report = {
    "stage": "3 (model)",
    "headband": {"line_z": {"front": FRONT, "sides": SIDES, "back": BACK}, "width_mm": HEAD_W / MM,
                 "thick_mm": HEAD_T / MM, "gap_mm": GAP / MM, "margin_mm": MARGIN / MM, "segments": N_HEAD,
                 "triangles": objs["AER_Headband"][1], "heads": per_head,
                 "worst_sink_mm": max(h["sink_mm"] for h in per_head),
                 "largest_front_float_mm": max(h["front_float_mm"] for h in per_head),
                 "ear_points_inside": {k: v for k, v in ear_hits.items() if v}},
    "wristbands": {"length_mm": WRIST_LEN / MM, "thick_mm": WRIST_T / MM, "gap_mm": WRIST_GAP / MM,
                   "smallest_field_gap_mm": round(w_gap, 2), "clearance_to_body_mm": round(w_clear, 2),
                   "segments": N_WRIST, "triangles": objs["AER_Wristband"][1]},
    "crossings": {"self": own, "between": {f"{a}|{b}": n for (a, b), n in pairs.items()}},
    "texels_per_metre_2048": TEXELS,
    "uv_blocks": {"headband": [head_uv[2][0], head_uv[2][1], head_uv[2][0] + u_head[-1] * TEXELS / 2048,
                               head_uv[2][1] + v_head[-1] * TEXELS / 2048],
                  "wristbands": [0.02, 0.02, 0.02 + u_wrist[-1] * TEXELS / 2048, 0.02 + v_wrist[-1] * TEXELS / 2048]},
}
print("OUT", json.dumps({k: v for k, v in report.items() if k != "headband"}))
print("OUT headband", json.dumps({k: v for k, v in report["headband"].items() if k != "heads"}))
for h in per_head:
    print("OUT  ", h)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-bands.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved the workbench")
