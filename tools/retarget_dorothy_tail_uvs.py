"""Re-space the bow tails' UVs along their own islands after the tails were re-shaped (stage 5 touch-up).

The 2026-11-19 ribbon revision (create_dorothy_stocking_bows.py / create_dorothy_vest.py HANG) moved only the
tails and kept their topology, so the 1.0.0.7 atlas is kept (reapplied face for face). The tails' 3D row
spacing changed, though: the old surface-following tail was squashed to 0.6 mm per 4 mm step just outside the
shoulder knot, and the V-notched tips moved. This moves each tail row along its column's existing UV
polyline, so UV spacing follows the new 3D arc length while each island keeps its length and its place in the
pack (nothing else in the atlas moves, so no new overlaps). Mirrored tails get the same result face for face.

Each tail (DOR_Region 4) is a grid built row by row, `across` vertices a row (the generators' TAIL).

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/retarget_dorothy_tail_uvs.py -- [--save]
"""
import sys

import bpy
import numpy as np

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
PIECES = {"DOR_StockingBows": 5, "DOR_VestBows": 5}       # tail vertices across (TAIL["across"])
TAIL_REGION = 4


def components(faces):
    """Connected groups of faces (shared vertices)."""
    par = {}

    def f(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for fv in faces.values():
        for v in fv[1:]:
            par[f(fv[0])] = f(v)
    groups = {}
    for fi, fv in faces.items():
        groups.setdefault(f(fv[0]), []).append(fi)
    return list(groups.values())


def polyline_at(P, s):
    """Point at arc length s along polyline P (n x 2)."""
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    s = min(max(s, 0.0), cum[-1])
    k = min(int(np.searchsorted(cum, s, side="right")) - 1, len(P) - 2)
    w = (s - cum[k]) / max(seg[k], 1e-12)
    return P[k] + (P[k + 1] - P[k]) * w


report = []
for name, across in PIECES.items():
    obj = bpy.data.objects[name]
    me = obj.data
    reg = me.attributes["DOR_Region"].data
    uvl = me.uv_layers["UVMap"].data
    co = np.array([tuple(v.co) for v in me.vertices])
    tail_faces = {p.index: tuple(p.vertices) for p in me.polygons if reg[p.index].value == TAIL_REGION}
    vert_uv, vert_loops = {}, {}
    for p in me.polygons:
        if p.index not in tail_faces:
            continue
        for li in p.loop_indices:
            v = me.loops[li].vertex_index
            uv = tuple(uvl[li].uv)
            assert v not in vert_uv or np.allclose(vert_uv[v], uv, atol=1e-7), f"{name}: a seam splits a tail"
            vert_uv[v] = uv
            vert_loops.setdefault(v, []).append(li)
    for comp in components(tail_faces):
        vs = sorted({v for f in comp for v in tail_faces[f]})
        rows = len(vs) // across
        assert rows * across == len(vs) and vs == list(range(vs[0], vs[0] + len(vs))), f"{name}: not a grid"
        grid = np.array(vs).reshape(rows, across)
        before, after = [], []
        for c in range(across):
            col = grid[:, c]
            P = np.array([vert_uv[v] for v in col])
            L_uv = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            L_3d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(co[col], axis=0), axis=1))])
            k = L_uv[-1] / L_3d[-1]
            before.append(np.diff(L_uv) / np.diff(L_3d))
            for r, v in enumerate(col):
                new = polyline_at(P, L_3d[r] * k)
                for li in vert_loops[v]:
                    uvl[li].uv = new
            after.append(np.full(rows - 1, k))
        b = np.concatenate(before)
        report.append((name, comp[0], b.min() / np.median(b), b.max() / np.median(b), rows))
for name, f0, lo, hi, rows in report:
    print(f"OUT {name} tail at face {f0}: {rows} rows; UV per 3D length along the tail was {lo:.2f}-{hi:.2f}x its "
          f"median, now even")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
