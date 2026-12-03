"""Cut an item's skin pieces again from a refitted body, keeping the source piece's reshaping (Dragon Officer, Body
Type 3, 2026-12-03).

A skin piece (meshlib.skin_piece) is the body's own triangles, UVs and weights, drawn on the wearer's skin. Carried
through a body map like cloth it no longer meets the new body's next region: on Body Type 3 the carried lower leg left
a crack at the back of the knee. So each piece is cut again from the new body (its own triangles, UVs, region codes and
weights), and where the source piece was reshaped (a calf pumped for a heel), the new piece takes the place the refit
gave that point of the carried source piece:
- a point Q of the new piece maps to the source body through the body map (its nearest map triangle on the new body,
  the same barycentric place on the source body), then onto the source piece as cut before reshaping, and reads the
  carried piece's place C there (same topology, same triangle);
- it moves to Q + s (C - Q), s 1 below --keep-below and 0 above --free-above (source body heights, m), so the join
  with the body above stays the body's own;
- --cut=<z> keeps only faces whose corners map below that height on the source body (the thighs under a skirt);
- --rigid=<z0>,<z1>: weights rigid on the knee bones up to z0 blending into the body's own by z1, source heights
  (meshlib.rigid_blend), as the source piece was weighted.

  blender.cmd --background reference/game/workbench/dragon-officer-fs.blend --python-exit-code 1
      --python tools/skin_pieces_on_body.py -- --source=reference/game/workbench/dragon-officer.blend
      --map=reference/game/bodies/map_HUM_F_HUM_FS.npz --piece=DO_Leg_Skin --collection=DO_BootsItem --regions=36,15
      [--keep-below=0.46 --free-above=0.53] [--rigid=0.40,0.48] [--cut=0.95] [--save]
"""
import shutil
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshlib as ml  # noqa: E402
import refit_to_body as rb  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
NAME, COLL = opts["piece"], opts["collection"]
REGIONS = tuple(int(c) for c in opts["regions"].split(","))
KEEP, FREE = float(opts.get("keep-below", "0")), float(opts.get("free-above", "0"))
CUT = float(opts["cut"]) if "cut" in opts else None
RIGID = tuple(map(float, opts["rigid"].split(","))) if "rigid" in opts else None
src_path = Path(opts["source"])
src_path = src_path if src_path.is_absolute() else ROOT / src_path

body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
rig = bpy.data.objects["Armature"]
GROUPS = [g.name for g in body.vertex_groups]
GI = {n: i for i, n in enumerate(GROUPS)}
data = np.load(opts["map"] if Path(opts["map"]).is_absolute() else ROOT / opts["map"])
MA, MB, MT = rb.to_blender(data["pos_a"]), rb.to_blender(data["pos_b"]), data["tris"]
map_b = BVHTree.FromPolygons([Vector(p) for p in MB], [tuple(map(int, t)) for t in MT], all_triangles=True)


def to_source(P):
    """Places on this body -> the same places on the source body, through the map's triangles."""
    out = np.empty_like(P)
    for i, p in enumerate(P):
        loc, _n, f, _d = map_b.find_nearest(Vector(p))
        t = MT[f]
        b = rb.barycentric(np.array([tuple(loc)]), MB[t[0]][None], MB[t[1]][None], MB[t[2]][None])[0]
        out[i] = b @ MA[t]
    return out


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bind(o, W):
    W = np.array(W)
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W[W < .004] = 0
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(GROUPS):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig


# ---- the carried source piece and the source piece as cut before reshaping (same topology)
reshape = None
if FREE > 0:
    carried = bpy.data.objects[NAME]
    C = np.array([tuple(carried.matrix_world @ v.co) for v in carried.data.vertices])
    with bpy.data.libraries.load(str(src_path), link=False) as (_lib, into):
        into.objects = ["HUM_F_NKD_Body_A_Mesh", NAME]
    src_body, src_piece = into.objects
    bpy.context.scene.collection.objects.link(src_body)
    _o, P0F, _P1, _i = ml.skin_piece(src_body, "tmp_source_cut", REGIONS, lambda o, W: None, codes=ml.body_region_codes(src_body))
    F_T = np.array([tuple(t.vertices) for t in (_o.data.calc_loop_triangles() or _o.data.loop_triangles)])
    if len(P0F) != len(C):
        raise SystemExit(f"{NAME}: the source cut has {len(P0F)} vertices, the carried piece {len(C)}")
    src_built = np.array([tuple(src_piece.matrix_world @ v.co) for v in src_piece.data.vertices])
    print(f"OUT source cut vs the built source piece above the reshaping (z > {FREE}): largest gap "
          f"{np.linalg.norm(src_built - P0F, axis=1)[P0F[:, 2] > FREE].max() * 1000:.3f} mm")
    tree_f = BVHTree.FromPolygons([Vector(p) for p in P0F], [tuple(map(int, t)) for t in F_T], all_triangles=True)

    def reshape(P):
        R = to_source(P)
        Cq = np.empty_like(P)
        for i, r in enumerate(R):
            loc, _n, f, _d = tree_f.find_nearest(Vector(r))
            t = F_T[f]
            b = rb.barycentric(np.array([tuple(loc)]), P0F[t[0]][None], P0F[t[1]][None], P0F[t[2]][None])[0]
            Cq[i] = b @ C[t]
        s = 1 - smoothstep(KEEP, FREE, R[:, 2])
        print(f"OUT reshaping read from the carried piece: {int((s > 0).sum())} of {len(P)} points, "
              f"moved up to {np.linalg.norm(Cq - P, axis=1)[s > 0.999].max() * 1000:.1f} mm where fully kept")
        return P + s[:, None] * (Cq - P)

    for o in (_o, src_body, src_piece):
        bpy.data.objects.remove(o, do_unlink=True)

codes = ml.body_region_codes(body, REGIONS[0]).copy()
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
if CUT is not None:
    codes[to_source(BV)[:, 2] >= CUT] = 0


def row(**w):
    out = np.zeros(len(GROUPS))
    for n, x in w.items():
        out[GI[n]] = x
    return out


weights = None
if RIGID:
    weights = lambda P0, W: ml.rigid_blend(to_source(P0) * [1, 1, 1], W, row(Knee_L=1.0), row(Knee_R=1.0), *RIGID)  # noqa: E731
obj, P0, P1, info = ml.skin_piece(body, NAME, REGIONS, bind, reshape=reshape, weights=weights, collection=COLL, codes=codes)
print(f"OUT {NAME} cut from {body.name}: {info['vertices']} vertices, {info['triangles']} triangles, "
      f"z {P1[:, 2].min():.3f}..{P1[:, 2].max():.3f}")
for j in info["join"]:
    print("OUT join", {k: v for k, v in j.items() if k != "places"} if isinstance(j, dict) else j)
if "--save" in ARGS:
    path = Path(bpy.data.filepath)
    backup = path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}")
    shutil.copy2(path, backup)
    bpy.ops.wm.save_mainfile()
    print("OUT backed up", backup.name, "and saved", path.name)
