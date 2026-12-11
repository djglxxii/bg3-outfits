"""Harlequin Motley: a tiefling's own fit (art/mesh/TIF_F.glb), eased over her back ridge (1.0.0.54).

The user, 2026-12-11, in game on a tiefling (Body Type 1), back view: the gold binding at the top of the bodysuit's back
looked broken at the spine, skin showed in a strip below it, and pale points came through the back panels to either
side. Tieflings wear Body Type 1's meshes (they have no fit and no locomotion of their own: they move with HUM_F_Rig's
loops) but draw TIF_F_NKD_Body_A, which is HUM_F with a hole for the tail and a ridge up the lower spine: 19 mm outside
the human back just above the tail, 9 mm at the bodysuit's top edge (z 1.21), and bumps either side of the tail root
(9-10 mm at x +-0.02-0.04, 3-4 mm at +-0.05 and +-0.12) [measured]. The Motley, fitted to HUM_F, sat inside it there
(piping at centre back 4 mm, the back panel up to 15 mm above the tail root).

Fix: a fit of her own (the builder's skin-twin mesh, docs/windows-workflow.md: Tiefling Female draws art/mesh/TIF_F.glb
in place of the human fit, same maps), so Body Type 1's humans, elves, half-elves and drow keep the HUM_F GLB byte for
byte. Every vertex of the item's pieces keeps over the tiefling body the gap it has over HUM_F (4 mm at most), by one
smooth push field over all the pieces together (tools/clear_second_body.py's method: the deficit along her normal,
Gaussian-smoothed, sigma 20 mm, so the stretch satin spans the ridge rather than printing it). Vertices whose nearest
vertex lies inside her tail (TIF_F_Tail_A at rest, where it leaves the body) are left free: the tail comes out there and
covers them (the user: "the tail will always clip through"). Everything round the tail, its root's flare included, is
cleared like the rest (a first pass that freed all cloth near the hole's rim left a chevron of skin either side of it). The field, worked out on the workbench pieces, is carried to every vertex of HUM_F.glb,
its distance versions included (inverse-distance mean of the 8 nearest workbench vertices), and each normal and tangent
is turned by how its faces turned. UVs, weights and triangles stay as they are.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/fit_harlequin_motley_tiefling.py -- [--write] [--floor=0.004] [--sigma=0.02]

--write writes art/mesh/TIF_F.glb into harlequin-motley (from its own HUM_F.glb; the test item it also wrote is retired) and the
field to reference/game/harlequin/tif-field.npz (for the pose check, tools/check_harlequin_motley_tiefling.py). The
workbench is never saved.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import lodlib as ll  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
FLOOR, SIGMA = float(opts.get("floor", 0.004)), float(opts.get("sigma", 0.02))
PIECES = ["HQ_Motley", "HQ_Piping", "HQ_Straps", "HQ_Hardware", "HQ_Garter", "HQ_Choker"]   # tools/export_harlequin.py
PROJECTS = ["harlequin-motley"]          # harlequin-motley-test retired in 1.0.0.55 (projects/harlequin/retired/bt1-wear-tests-1.0.0.54/)
TIF = ROOT / "reference/game/bodies/TIF_F/TIF_F_NKD_Body_A.gltf"
TAIL = ROOT / "reference/game/bodies/TIF_F/TIF_F_Tail_A.gltf"
TAIL_REACH = float(opts.get("tail-reach", -0.008))              # free: deeper than 8 mm inside the tail [mine]; at 0 a chevron of
# her root's flare stayed inside the cloth right up to the tail's edge, so a swaying tail could show it
FIELD = ROOT / "reference/game/harlequin/tif-field.npz"
# the tail's hole: her body's open rim in this box (Blender world, m); measured: no spine vertices from z 1.041 to 1.174
HOLE_BOX = dict(x=0.09, y=(-0.15, -0.02), z=(1.0, 1.2))


def out(*a):
    print("OUT", *a, flush=True)


def import_tif(path=TIF, name="TIF_F_NKD_Body_A_Mesh"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    added = [o for o in bpy.data.objects if o not in before]
    return next(o for o in added if o.type == "MESH" and o.name == name), added


def in_tail(P):
    """Which points lie inside her tail at rest (or within TAIL_REACH of it): those the tail covers where it comes out."""
    tail, added = import_tif(TAIL, "TIF_F_NKD_Tail_A_Mesh")
    t = tree(tail)[0]
    free = np.zeros(len(P), bool)
    for i, p in enumerate(P):
        q, nn, f, d = t.find_nearest(Vector(p), 0.05)
        if q is not None:
            free[i] = (Vector(p) - q).dot(nn) < TAIL_REACH
    for o in added:
        bpy.data.objects.remove(o, do_unlink=True)
    return free


def hole_rim(o):
    """Her body's vertex indices on the tail hole's rim: welded by position, an edge with one face, in HOLE_BOX."""
    P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    key = {}
    weld = np.array([key.setdefault(tuple(np.round(p * 1e5).astype(int)), i) for i, p in enumerate(P)])
    count = {}
    for poly in o.data.polygons:
        vs = [weld[v] for v in poly.vertices]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            k = (min(a, b), max(a, b))
            count[k] = count.get(k, 0) + 1
    rim_w = {v for k, c in count.items() if c == 1 for v in k}
    inbox = (np.abs(P[:, 0]) < HOLE_BOX["x"]) & (P[:, 1] > HOLE_BOX["y"][0]) & (P[:, 1] < HOLE_BOX["y"][1]) \
        & (P[:, 2] > HOLE_BOX["z"][0]) & (P[:, 2] < HOLE_BOX["z"][1])
    rim = np.array([weld[i] in rim_w for i in range(len(P))]) & inbox
    return rim, P


def tree(o, rim=None):
    o.data.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in o.data.loop_triangles]
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], tris)
    mask = np.zeros(len(tris), bool) if rim is None else np.array([rim[list(tr)].any() for tr in tris])
    return t, mask


FREE = None                                                      # per cloth vertex: inside the tail (set in __main__)


def gaps(tm, P):
    t, mask = tm
    g, n = np.empty(len(P)), np.empty((len(P), 3))
    for i, p in enumerate(P):
        q, nn, f, d = t.find_nearest(Vector(p))
        g[i], n[i] = d * (1.0 if (Vector(p) - q).dot(nn) > 0 else -1.0), nn
    free = FREE if (FREE is not None and len(FREE) == len(P)) else np.zeros(len(P), bool)
    return g, n, free


def solve(P0, T_own, T_tif):
    """Per vertex displacement (Blender world) that gives every vertex over her body its own-body gap, FLOOR at most."""
    P = P0.copy()
    own0 = gaps(T_own, P0)[0]
    want = np.minimum(own0, FLOOR)
    kd = KDTree(len(P0))
    for i, p in enumerate(P0):
        kd.insert(Vector(p), i)
    kd.balance()
    near = [np.array([(j, d) for _, j, d in kd.find_range(Vector(p), 3 * SIGMA)]) for p in P0]
    g0, _, free0 = gaps(T_tif, P0)
    out(f"before: gap over TIF_F min {g0[~free0].min() * 1000:.2f} mm, {int(((g0 < 0) & ~free0).sum())} vertices inside, "
        f"{int(((g0 < want - 1e-5) & ~free0).sum())} short; {int(free0.sum())} inside the tail (free)")
    for rounds in range(1, 81):
        g, n, free = gaps(T_tif, P)
        short = np.where(free, 0.0, np.maximum(want - g, 0.0))
        go_, no_, _ = gaps(T_own, P)
        short_own = np.maximum(want - go_, 0.0)
        if max(short.max(), short_own.max()) < 1e-4:
            break
        push = n * short[:, None] + no_ * short_own[:, None]
        short = np.maximum(short, short_own)
        field = np.zeros_like(P)
        for i, nb in enumerate(near):
            w = np.exp(-0.5 * (nb[:, 1] / SIGMA) ** 2)
            field[i] = (push[nb[:, 0].astype(int)] * w[:, None]).sum(0) / w.sum()
        k = min(2.0, short.max() / max(1e-9, np.linalg.norm(field, axis=1)[short.argmax()]))
        P += field * k
    g1, _, free1 = gaps(T_tif, P)
    go = gaps(T_own, P)[0]
    moved = np.linalg.norm(P - P0, axis=1)
    out(f"after {rounds} rounds: gap over TIF_F min {g1[~free1].min() * 1000:.2f} mm, {int(((g1 < 0) & ~free1).sum())} inside, "
        f"{int(((g1 < want - 1e-4) & ~free1).sum())} short by >0.1 mm; moved {int((moved > 1e-4).sum())} vertices, up to "
        f"{moved.max() * 1000:.2f} mm at {np.round(P0[moved.argmax()], 3).tolist()}; gap over HUM_F min {go.min() * 1000:.2f} mm")
    sh = np.where(free1, 0.0, want - g1)
    for i in np.argsort(-sh)[:5]:
        if sh[i] > 1e-4:
            out(f"  short {sh[i] * 1000:.2f} mm at {np.round(P[i], 3).tolist()} (wanted {want[i] * 1000:.2f})")
    return P - P0, want


def to_gltf(a):
    return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)


def vertex_normals(P, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N = np.zeros_like(P)
    for c in range(3):
        np.add.at(N, T[:, c], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)


def rotate(v, a, b):
    """Turn vectors v (n,3) by the smallest rotation taking unit a onto unit b (row by row)."""
    c = np.einsum("ij,ij->i", a, b)[:, None]
    k = np.cross(a, b)
    s = np.linalg.norm(k, axis=1, keepdims=True)
    k = k / np.maximum(s, 1e-20)
    return v * c + np.cross(k, v) * s + k * np.einsum("ij,ij->i", k, v)[:, None] * (1 - c)


def write_glb(slug, P0g, Dg):
    src = ROOT / "projects" / slug / "art/mesh/HUM_F.glb"
    gltf, binary = ll.read_glb(src)
    blob = bytearray(binary)
    kd = KDTree(len(P0g))
    for i, p in enumerate(P0g):
        kd.insert(Vector(p), i)
    kd.balance()
    report = []
    for mi, m in enumerate(gltf["meshes"]):
        pr = m["primitives"][0]
        a = ll.mesh_arrays(gltf, binary, m)
        P = a["POSITION"].astype(np.float64)
        D = np.zeros_like(P)
        nearest = 0.0
        for i, p in enumerate(P):
            hits = kd.find_n(Vector(p), 8)
            d = np.array([h[2] for h in hits])
            nearest = max(nearest, d[0])
            w = 1.0 / np.maximum(d, 1e-5) ** 2
            D[i] = (Dg[[h[1] for h in hits]] * w[:, None]).sum(0) / w.sum()
        moved = np.linalg.norm(D, axis=1) > 1e-7
        D[~moved] = 0.0
        P1 = P + D
        N0, N1 = vertex_normals(P, a["T"]), vertex_normals(P1, a["T"])
        N = a["NORMAL"].astype(np.float64).copy()
        Tg = a["TANGENT"].astype(np.float64).copy()
        N[moved] = rotate(N[moved], N0[moved], N1[moved])
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        Tg[moved, :3] = rotate(Tg[moved, :3], N0[moved], N1[moved])
        Tg[:, :3] -= N * np.einsum("ij,ij->i", Tg[:, :3], N)[:, None]
        Tg[:, :3] /= np.maximum(np.linalg.norm(Tg[:, :3], axis=1, keepdims=True), 1e-20)
        Tg[~moved] = a["TANGENT"][~moved]
        N[~moved] = a["NORMAL"][~moved]
        for key, arr in (("POSITION", P1), ("NORMAL", N), ("TANGENT", Tg)):
            acc = gltf["accessors"][pr["attributes"][key]]
            view = gltf["bufferViews"][acc["bufferView"]]
            width = {"VEC3": 3, "VEC4": 4}[acc["type"]]
            assert acc["componentType"] == 5126 and view.get("byteStride", 4 * width) == 4 * width, (key, view)
            start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
            data = arr.astype(np.float32).tobytes()
            blob[start:start + len(data)] = data
            if key == "POSITION":
                acc["min"], acc["max"] = P1.min(0).tolist(), P1.max(0).tolist()
        report.append(f"{m['name']}: {len(P)} vertices, {int(moved.sum())} moved, up to "
                      f"{np.linalg.norm(D, axis=1).max() * 1000:.2f} mm; farthest from a workbench vertex {nearest * 1000:.2f} mm")
    dest = src.with_name("TIF_F.glb")
    ll.write_glb(dest, gltf, bytes(blob))
    out(f"wrote {dest.relative_to(ROOT)}")
    for r in report:
        out("  " + r)


if __name__ == "__main__":
    own = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    tif, added = import_tif()
    T_own, T_tif = tree(own), tree(tif)
    objs = [bpy.data.objects[n] for n in PIECES]
    P0 = np.array([tuple(o.matrix_world @ v.co) for o in objs for v in o.data.vertices])
    FREE = in_tail(P0)
    out(f"cloth vertices inside her tail (free): {int(FREE.sum())}")
    D, want = solve(P0, T_own, T_tif)
    i = 0
    for o in objs:
        n = len(o.data.vertices)
        d = np.linalg.norm(D[i:i + n], axis=1)
        out(f"  {o.name}: moved {int((d > 1e-4).sum())} of {n}, up to {d.max() * 1000:.2f} mm")
        i += n
    if "--write" in ARGS:
        FIELD.parent.mkdir(parents=True, exist_ok=True)
        np.savez(FIELD, P0=P0, D=D, free=FREE, counts=np.array([len(o.data.vertices) for o in objs]), pieces=np.array(PIECES))
        out(f"wrote {FIELD.relative_to(ROOT)}")
        for slug in PROJECTS:
            write_glb(slug, to_gltf(P0), to_gltf(D))
    for o in added:
        bpy.data.objects.remove(o, do_unlink=True)
