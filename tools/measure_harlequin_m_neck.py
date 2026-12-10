"""Harlequin Body Type 2 cravat: the neck it is tied round, on HUM_M's body and the 32 male heads that wear HUM_M's fit
(human, elf, half-elf and tiefling A-K, and Astarion's, Wyll's and Gale's). A copy of tools/measure_sock_hop_neck.py
(the Sock Hop scarf's, HUM_F), with the male body, heads and heights.

The scarf's band goes round the neck where the body's top edge meets the head, so its fit is read off the body joined
with each head in turn: from a centre inside the neck, a ray goes out at each azimuth and height, and the first skin it
meets is that head's neck there. The scarf is fitted to the largest radius over all 31 at each place. Also each head's
front profile at the middle (where the chin starts) and the body's top edge (where the head takes over).

Reads the vanilla heads' glTF conversions in reference/game/workbench/build-harlequin-m-cravat/heads (ignored) and the
body from the open workbench; caches reference/game/workbench/build-harlequin-m-cravat/neck.npz. World metres, the
workbench's axes (x left, y forward, z up); azimuth 0 = front, 90 = her left.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/measure_harlequin_m_neck.py

Arrays: names; Z, AZ; r[h, iz, ia] (NaN: no hit), cy[iz] (the centre's y); prof[h, iz] (front y at x = 0);
seam_az, seam_z (the body's top edge).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
HEADS = ROOT / "reference/game/workbench/build-harlequin-m-cravat/heads"
OUT = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
REPORT = ROOT / "projects/harlequin/review/bt2/stage3-neck.json"
# measure_y2k_heads runs its measurement on import; take only its glTF loader
src = (ROOT / "tools/measure_y2k_heads.py").read_text(encoding="utf-8")
ns = {"__file__": str(ROOT / "tools/measure_y2k_heads.py")}
exec(src[:src.index("def tree(")], ns)
load = ns["load"]

Z = np.round(np.arange(1.540, 1.7201, .002), 4)
AZ = np.arange(0, 360, 5)
PROF_Z = np.round(np.arange(1.540, 1.7501, .001), 4)


def body_mesh():
    o = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
    bm = bmesh.new()
    bm.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh())
    bm.transform(o.matrix_world)
    bm.verts.ensure_lookup_table()
    P = np.array([v.co for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces if len(f.verts) == 3])
    Q = [[v.index for v in f.verts] for f in bm.faces if len(f.verts) == 4]
    if Q:
        Q = np.array(Q)
        F = np.vstack([F.reshape(-1, 3)] + [Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    seam = np.array([v.co for v in bm.verts if v.is_boundary and v.co.z > 1.55 and abs(v.co.x) < .08
                     and -.11 < v.co.y < .08])
    return (P, F), seam


def tree(*meshes):
    V, F, n = [], [], 0
    for P, I in meshes:
        V += [tuple(p) for p in P]
        F += [tuple(int(i) + n for i in t) for t in I]
        n += len(P)
    return BVHTree.FromPolygons(V, F, all_triangles=True)


body, seam = body_mesh()
tb = tree(body)
# the neck's centre at each height: halfway between the body's front and back at x = 0, from a point inside the neck
# (the seam's middle), held where the body's front is gone (above the seam's front, 1.518) at the last value
cy = np.zeros(len(Z))
c0 = float((seam[:, 1].max() + seam[:, 1].min()) / 2)
last = c0
for i, z in enumerate(Z):
    f = tb.ray_cast(Vector((0, c0, z)), Vector((0, 1, 0)), .2)[0]
    b = tb.ray_cast(Vector((0, c0, z)), Vector((0, -1, 0)), .2)[0]
    if f is not None and b is not None and z < seam[:, 2].min():
        last = (f.y + b.y) / 2
    cy[i] = last

names, R, PROF = [], [], []
for f in sorted(HEADS.glob("*_M_NKD_Head_*.gltf")):
    M = load(f)
    head = M["Mesh"] if "Mesh" in M else M[""]
    t = tree(body, head)
    r = np.full((len(Z), len(AZ)), np.nan)
    for i, z in enumerate(Z):
        o = Vector((0, cy[i], z))
        for j, a in enumerate(AZ):
            d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            h = t.ray_cast(o, d, .2)[0]
            if h is not None:
                r[i, j] = (h - o).length
    th = tree(head)
    prof = np.full(len(PROF_Z), np.nan)
    for i, z in enumerate(PROF_Z):
        h = th.ray_cast(Vector((0, .3, z)), Vector((0, -1, 0)), .4)[0]
        if h is not None:
            prof[i] = h.y
    names.append(f.stem.replace("_NKD_Head_", "_"))
    R.append(r)
    PROF.append(prof)
    print("OUT", names[-1])
R, PROF = np.array(R), np.array(PROF)
seam_az = np.degrees(np.arctan2(seam[:, 0], seam[:, 1] - c0))
OUT.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(OUT, names=np.array(names), Z=Z, AZ=AZ, r=R, cy=cy, prof=PROF, prof_z=PROF_Z,
                    seam_az=seam_az, seam_z=seam[:, 2], seam_y=seam[:, 1], seam_x=seam[:, 0])

# report: the chin (the front profile's step forward, 15 mm past the throat) and the spread of the neck per place
chin = []
for p in PROF:
    ok = ~np.isnan(p)
    zs, ys = PROF_Z[ok], p[ok]
    throat = ys[zs < 1.60].max() if (zs < 1.60).any() else np.nan
    k = np.where((zs > 1.60) & (ys > throat + .015))[0]
    chin.append(float(zs[k[0]]) if len(k) else None)
rep = {"heads": len(names), "names": names, "centre_y": {f"{z:.3f}": round(float(c), 4) for z, c in zip(Z[::5], cy[::5])},
       "chin_z": dict(zip(names, chin)),
       "seam_z_front_side_back": [round(float(seam[np.argmin(abs(seam_az - a)), 2]), 4) for a in (0, 90, 180)]}
sp = {}
for z in (1.56, 1.58, 1.60, 1.62, 1.64, 1.66, 1.68, 1.70):
    i = int(np.argmin(abs(Z - z)))
    row = {}
    for a in (0, 30, 60, 90, 120, 150, 180):
        j = int(np.argmin(abs(AZ - a)))
        v = R[:, i, j]
        row[str(a)] = [round(float(np.nanmin(v)) * 1000, 1), round(float(np.nanmax(v)) * 1000, 1)]
    sp[f"{z:.2f}"] = row
rep["radius_mm_min_max_over_heads"] = sp
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
print("OUT", len(names), "heads to", OUT, "and", REPORT)
