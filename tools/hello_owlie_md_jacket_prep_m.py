"""Hello Owlie MD jacket on Body Type 2 (stage D of projects/hello-owlie/review/body-type-m-plan.md, 2026-12-08): the
avatar and the pieces, from Body Type 1's (tools/hello_owlie_md_jacket_prep.py), graded, not redrawn.

The pattern stays the one Body Type 1 wears (outlines.json, seams.json, the flat pieces): the same pattern, so the
drape's triangles, UVs and maps are the same. What changes is the wearer:
- avatar_m.obj: Body Type 2 from the hips up in its rest pose, with the crop top, yoke and belt as fitted to it (stage
  C, hello-owlie-m.blend), a neck rising from the body's own neck opening and a closed head on it;
- each placed piece (<piece>.obj, lifted clear of Body Type 1 by the prep) is carried onto Body Type 2 by the body map
  (map_HUM_F_HUM_M.npz, refit_to_body.carry: the closest point carried, the offset turned with the normal), so it starts
  as far off Body Type 2 as it did off Body Type 1;
- the grade: per piece, how much longer its carried surface is than its Body Type 1 placement along the pattern's own
  across (u) and up (v) directions (area-weighted, per triangle). A grader lets a pattern out by the wearer's
  measurements; here the measurement is the body map's own stretch under each piece, read 18 mm off the body. MD
  simulates each piece at that size (hello_owlie_md_jacket.py body=m multiplies its shrinkage by it).

Writes reference/game/hello-owlie/md-jacket-m/: avatar.obj, <piece>.obj, grade.json, and copies of outlines.json,
seams.json and the flat_*.npz.

  tools\\bin\\blender.cmd --background reference/game/workbench/hello-owlie-m.blend --python-exit-code 1
      --python tools/hello_owlie_md_jacket_prep_m.py -- --map=reference/game/bodies/map_HUM_F_HUM_M.npz
"""
import json
import math
import shutil
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import refit_to_body as rb  # noqa: E402

SRC = ROOT / "reference/game/hello-owlie/md-jacket"
OUT = ROOT / "reference/game/hello-owlie/md-jacket-m"
OUT.mkdir(parents=True, exist_ok=True)
PIECES = ["back", "front_l", "front_r", "sleeve_l", "sleeve_r", "collar", "hem_band", "cuff_l", "cuff_r"]
HIP_CUT = 0.87          # the avatar's lowest face centre [mine: Body Type 1's 0.85, raised as its hip joint is, 1.043/1.015]
UNDER = ["HO_CropTop", "HO_Yoke", "HO_Belt"]
report = {}


def world_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    V = np.array([oe.matrix_world @ v.co for v in me.vertices])
    F = [list(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    return V, F


def write_obj(path, V, F, UV=None, name="piece"):
    """Blender metres -> MD's frame (x, z, y), faces reversed (the swap mirrors): as hello_owlie_md_jacket_prep.write_obj."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


def read_obj(path):
    """The prep's piece OBJ: vertex i has UV i; back to Blender's frame, faces in Blender's winding."""
    V, UV, F = [], [], []
    for ln in path.read_text().splitlines():
        if ln.startswith("v "):
            x, y, z = map(float, ln.split()[1:4])
            V.append((x, z, y))
        elif ln.startswith("vt "):
            UV.append(tuple(map(float, ln.split()[1:3])))
        elif ln.startswith("f "):
            F.append([int(t.split("/")[0]) - 1 for t in ln.split()[1:]][::-1])
    return np.array(V), np.array(UV), F


# ------------------------------------------------------------------------------------------------ avatar
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
bV, bF = world_mesh(body)
V, F, idx = [], [], {}
for f in bF:
    if bV[f, 2].mean() < HIP_CUT:
        continue
    F.append([idx.setdefault(i, len(idx)) for i in f])
inv = sorted(idx, key=idx.get)
V = [tuple(bV[i]) for i in inv]
# the neck and head: Body Type 1's avatar has the largest female neck (meshlib.NeckField, the 31 heads' necks over the
# body's top edge) and an ellipsoid head. No masculine heads are measured, and Body Type 2's body mesh stops at a
# slanted edge (its front at 1.58, its back at 1.68), so the female neck is carried by the map like the pieces: the
# closest body point and the offset off it, turned [mine]. The head follows the neck's top, 8% larger [mine].
data = np.load(rb.path_opt("map"))
src = rb.Surface(rb.to_blender(data["pos_a"]), data["tris"])
dst = rb.Surface(rb.to_blender(data["pos_b"]), data["tris"])
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
zs = [z for z in NF.Z if 1.50 <= z <= 1.68]
nn = 72
ringsF = np.array([NF.point(z, 360 * k / nn, NF.rad_at(z, 360 * k / nn)) for z in zs for k in range(nn)])
ringsM, _, _ = rb.carry(ringsF, src, dst)
# the carry jitters where the closest point jumps (above the female body's top edge): each ring is smoothed round
ringsM = ringsM.reshape(len(zs), nn, 3)
for _ in range(20):
    ringsM = 0.5 * ringsM + 0.25 * (np.roll(ringsM, 1, 1) + np.roll(ringsM, -1, 1))
for _ in range(10):
    ringsM[1:-1] = 0.5 * ringsM[1:-1] + 0.25 * (ringsM[:-2] + ringsM[2:])


def circ(r):
    return float(np.linalg.norm(r - np.roll(r, 1, 0), axis=1).sum())


rF = ringsF.reshape(len(zs), nn, 3)
mid = len(zs) // 2
report["neck"] = dict(heights=len(zs), round_F_mm=round(circ(rF[mid]) * 1000), round_M_mm=round(circ(ringsM[mid]) * 1000),
                      top_F=round(float(rF[-1][:, 2].mean()), 3), top_M=round(float(ringsM[-1][:, 2].mean()), 3))
base = len(V)
V += [tuple(p) for p in ringsM.reshape(-1, 3)]
for i in range(len(zs) - 1):
    for k in range(nn):
        a, b = base + i * nn + k, base + i * nn + (k + 1) % nn
        F.append([a, a + nn, b + nn, b])
topc = ringsM[-1].mean(0)
z_top = float(ringsM[-1][:, 2].max())
hc = np.array([topc[0], topc[1] + 0.013, z_top + 0.092])
rx, ry, rz, nu, nv = .081, .103, .119, 36, 18
hb = len(V)
for j in range(1, nv):
    t = math.pi * j / nv
    for k in range(nu):
        a = 2 * math.pi * k / nu
        V.append((hc[0] + rx * math.sin(t) * math.sin(a), hc[1] + ry * math.sin(t) * math.cos(a), hc[2] + rz * math.cos(t)))
tp, bt = len(V), len(V) + 1
V += [(hc[0], hc[1], hc[2] + rz), (hc[0], hc[1], hc[2] - rz)]
for j in range(nv - 2):
    for k in range(nu):
        a, b = hb + j * nu + k, hb + j * nu + (k + 1) % nu
        F.append([a, b, b + nu, a + nu])
for k in range(nu):
    F.append([tp, hb + (k + 1) % nu, hb + k])
    F.append([bt, hb + (nv - 2) * nu + k, hb + (nv - 2) * nu + (k + 1) % nu])
for nme in UNDER:
    oV, oF = world_mesh(bpy.data.objects[nme])
    b = len(V)
    V += [tuple(p) for p in oV]
    F += [[i + b for i in f] for f in oF]
write_obj(OUT / "avatar.obj", V, F, name="avatar")
report["avatar"] = dict(vertices=len(V), faces=len(F), neck_top=round(float(z_top), 3))

# ------------------------------------------------------------------------------------------------ pieces
def tri_list(F):
    out = []
    for f in F:
        for k in range(1, len(f) - 1):
            out.append((f[0], f[k], f[k + 1]))
    return np.array(out)


def axis_stretch(P, UV, T):
    """Per triangle, the 3D length of a unit step along u and along v of the flat pattern, and the triangle's area."""
    d1, d2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    e1, e2 = UV[T[:, 1]] - UV[T[:, 0]], UV[T[:, 2]] - UV[T[:, 0]]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = np.abs(det) > 1e-12
    # J = [d1 d2] @ inv([e1 e2]): columns are dP/du and dP/dv
    inv00, inv01 = e2[:, 1] / det, -e2[:, 0] / det
    inv10, inv11 = -e1[:, 1] / det, e1[:, 0] / det
    du = d1 * inv00[:, None] + d2 * inv10[:, None]
    dv = d1 * inv01[:, None] + d2 * inv11[:, None]
    area = np.linalg.norm(np.cross(d1, d2), axis=1) / 2
    return np.linalg.norm(du, axis=1), np.linalg.norm(dv, axis=1), area, ok


grade = {}
for nme in PIECES:
    P, UV, Fp = read_obj(SRC / f"{nme}.obj")
    q, dist, _ = rb.carry(P, src, dst)
    edges = np.array(sorted({tuple(sorted((f[k], f[(k + 1) % len(f)]))) for f in Fp for k in range(len(f))}))
    delta = rb.smooth_far(q - P, dist, edges)
    Q = P + delta
    T = tri_list(Fp)
    su0, sv0, a0, ok0 = axis_stretch(P, UV, T)
    su1, sv1, _, ok1 = axis_stretch(Q, UV, T)
    ok = ok0 & ok1
    gu = float((a0[ok] * su1[ok] / su0[ok]).sum() / a0[ok].sum())
    gv = float((a0[ok] * sv1[ok] / sv0[ok]).sum() / a0[ok].sum())
    grade[nme] = dict(u=round(gu, 4), v=round(gv, 4), off_body_mm=[round(float(np.median(dist)) * 1000, 1), round(float(dist.max()) * 1000, 1)])
    write_obj(OUT / f"{nme}.obj", Q, Fp, UV, name=nme)
    print(f"OUT {nme}: grade across {gu:.3f}, up {gv:.3f}; off Body Type 1 median {np.median(dist) * 1000:.1f} mm")
# a pattern is graded the same on both sides: each pair takes the mean of its two; a rib band's height (the collar's
# stand, the hem band's and cuffs' depth) is a style measure, not the wearer's: kept [mine]
for a_, b_ in (("front_l", "front_r"), ("sleeve_l", "sleeve_r"), ("cuff_l", "cuff_r")):
    for k in "uv":
        grade[a_][k] = grade[b_][k] = round((grade[a_][k] + grade[b_][k]) / 2, 4)
for k in ("collar", "hem_band", "cuff_l", "cuff_r"):
    grade[k]["v"] = 1.0
print("OUT grade " + ", ".join(f"{k} {g['u']:.3f} x {g['v']:.3f}" for k, g in grade.items()))
(OUT / "grade.json").write_text(json.dumps(grade, indent=1))
for f in list(SRC.glob("flat_*.npz")) + [SRC / "outlines.json", SRC / "seams.json"]:
    shutil.copy2(f, OUT / f.name)
print("OUT", json.dumps(report))
