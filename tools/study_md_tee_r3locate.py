"""STUDY round 3 (2026-12-12, not production): where a drape's self-crossing face pairs are. Reads
drape-<tag>-<frame>.obj (Front, Back, Sleeve L/R groups; the hold strips left out), welds as the tee's measure does
(2e-5 m), and lists every pair of faces that cross without sharing a vertex: the pieces, the height (cm above the sole),
x, y (mm) and the angle round the torso (0 = centre front, 90 = her left).

  tools\\bin\\blender.cmd --background --python-exit-code 1 --python tools/study_md_tee_r3locate.py -- <folder> <tag> [frame]
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy  # noqa: F401
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from study_md_tee_run import read_obj, SOLE  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
d, tag = Path(args[0]), args[1]
frame = args[2] if len(args) > 2 else "1200"
V, G = read_obj(d / f"drape-{tag}-{frame}.obj")
bm = bmesh.new()
vmap = {}
owner = []
for g, F in G.items():
    if g.lower().startswith("hold"):
        continue
    for f in F:
        vs = []
        for i in f:
            if i not in vmap:
                vmap[i] = bm.verts.new(V[i])
            vs.append(vmap[i])
        try:
            bm.faces.new(vs)
            owner.append(g)
        except ValueError:
            pass
lay = bm.faces.layers.int.new("piece")
pieces = sorted(set(owner))
for f, g in zip(bm.faces, owner):
    f[lay] = pieces.index(g)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
bm.faces.ensure_lookup_table()
tri = bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
bm.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm)
fv = [set(v.index for v in f.verts) for f in bm.faces]
pairs = sorted({tuple(sorted(p)) for p in bvh.overlap(bvh) if p[0] != p[1] and not (fv[p[0]] & fv[p[1]])})
out = []
for a, b in pairs:
    c = (bm.faces[a].calc_center_median() + bm.faces[b].calc_center_median()) / 2
    seam = [e.is_boundary for f in (bm.faces[a], bm.faces[b]) for e in f.edges]
    out.append(dict(faces=[a, b], pieces=[pieces[bm.faces[a][lay]], pieces[bm.faces[b][lay]]], z_cm=round((c.z - SOLE) * 100, 2), x_mm=round(c.x * 1000, 1), y_mm=round(c.y * 1000, 1),
                    angle_deg=round(math.degrees(math.atan2(c.x, c.y + 0.010)) % 360, 1),
                    on_free_edge=any(seam),
                    normals_dot=round(bm.faces[a].normal.dot(bm.faces[b].normal), 3)))
TB, TF = [], []                                              # the true body (true-body.obj, MD frame, metres)
for line in open(d / "true-body.obj"):
    if line.startswith("v "):
        x, z, y = (float(t) for t in line.split()[1:4])
        TB.append((x, y, z))
    elif line.startswith("f "):
        TF.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
tb = BVHTree.FromPolygons(TB, TF)
tx = bvh.overlap(tb)
res = dict(drape=f"drape-{tag}-{frame}.obj", self_crossing_face_pairs=len(pairs), where=out,
           true_body_crossing_face_pairs=len(tx), true_body_crossing_pieces=sorted({pieces[bm.faces[a][lay]] for a, _ in tx}))
(d / f"selfx-{tag}.json").write_text(json.dumps(res, indent=1))
print("SELFX", json.dumps(res))
