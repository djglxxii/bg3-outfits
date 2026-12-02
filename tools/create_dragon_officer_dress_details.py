"""Dragon Officer stage 3b: the dress's free-edge piping, and the shell's checks (2026-12-02).

Run after create_dragon_officer_dress.py in the same Blender session (it rebuilds DO_Dress).

Piping: a gold cord bound over every free edge of the cloth: the hem with both slits (one loop), each sleeve end, and
the collar's top edge with its front opening. Each is one tube swept along the edge loop, lying wholly beyond the
edge and touching the cloth only along the edge line, so cloth and cord never cross. At a corner (a slit's apex, the
foot of a slit) the section lies in the corner's bisector and is stretched as a mitre. Piping that lies in the cloth
(princess seams, the sleeve seam) is painted at stage 6, not built.

Faces are added to DO_Dress with DO_Region 4; their points take the weights of the edge point they sit on.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/create_dragon_officer_dress.py --python tools/create_dragon_officer_dress_details.py -- [--save]
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
MM = 0.001
CORD = float(OPT.get("cord", 2.2)) * MM        # the cord's radius: 4.4 mm across [mine; the painted border is wider and flat]
SIDES = 8
OFF = float(OPT.get("off", 0.4)) * MM          # the cord stands this far beyond the edge, so the two only neighbour [mine]


def out(*a):
    print("OUT", *a, flush=True)


dress = bpy.data.objects["DO_Dress"]
me = dress.data
V0, F0 = ml.world_mesh(dress, True)
BASE = ml.crossings({"shell": (V0, F0)})[0]["shell"]
bm = bmesh.new()
bm.from_mesh(me)
reg = bm.faces.layers.int["DO_Region"]
dl = bm.verts.layers.deform.verify()
old = [f for f in bm.faces if f[reg] == 4]
if old:
    bmesh.ops.delete(bm, geom=old, context="FACES")
bm.verts.ensure_lookup_table()
bm.normal_update()

loops, used = [], set()
for e in bm.edges:
    if e.is_boundary and e.index not in used:
        lp, cur, v = [], e, e.verts[0]
        while cur is not None and cur.index not in used:
            used.add(cur.index)
            lp.append((v, cur))
            v = cur.other_vert(v)
            cur = next((x for x in v.link_edges if x.is_boundary and x.index not in used), None)
        loops.append(lp)
out("free edges:", sorted(len(l) for l in loops))


def edge_out(e):
    """Unit vector in the face's plane, square to the edge, pointing out of the cloth."""
    f = e.link_faces[0]
    t = (e.verts[1].co - e.verts[0].co).normalized()
    o = t.cross(f.normal).normalized()
    mid = (e.verts[0].co + e.verts[1].co) / 2
    return -o if o.dot(f.calc_center_median() - mid) > 0 else o


total, names = 0, []
for lp in loops:
    n = len(lp)
    if n < 20:
        continue
    zs = [v.co.z for v, _ in lp]
    name = "collar" if min(zs) > 1.45 else "hem and slits" if min(zs) < 1.0 else "sleeve"
    rings, worst = [], 1.0
    for i, (v, e_next) in enumerate(lp):
        e_prev = lp[i - 1][1]
        o1, o2 = edge_out(e_prev), edge_out(e_next)
        nrm = (e_prev.link_faces[0].normal + e_next.link_faces[0].normal).normalized()
        o = o1 + o2
        if o.length < 1e-6:
            o = o1
        o.normalize()
        o = (o - nrm * o.dot(nrm)).normalized()
        c = max(0.40, o.dot(o1))                       # the mitre: stretch the section along the bisector
        worst = min(worst, c)
        ring = []
        for j in range(SIDES):
            ph = 2 * math.pi * j / SIDES
            nv = bm.verts.new(v.co + o * ((OFF + CORD * (1 + math.cos(ph))) / c) + nrm * (CORD * math.sin(ph)))
            for g, w in v[dl].items():
                nv[dl][g] = w
            ring.append(nv)
        rings.append(ring)
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(SIDES):
            f = bm.faces.new((a[j], b[j], b[(j + 1) % SIDES], a[(j + 1) % SIDES]))
            f[reg] = 4
            f.smooth = True
            total += 1
    names.append(f"{name} {n} points (sharpest mitre x{1 / worst:.2f})")
bm.normal_update()
pip = [f for f in bm.faces if f[reg] == 4]
bmesh.ops.recalc_face_normals(bm, faces=pip)
bm.to_mesh(me)
bm.free()
me.update()
out("piping:", "; ".join(names), f"; {total} faces, cord {2000 * CORD:.1f} mm across")

# ---- checks on the exporter's triangles
V, F = ml.world_mesh(dress, True)
own, pairs = ml.crossings({"DO_Dress": (V, F)})
from mathutils.bvhtree import BVHTree  # noqa: E402
me.calc_loop_triangles()
tri_reg = [me.polygons[t_.polygon_index] for t_ in me.loop_triangles]
ra = me.attributes["DO_Region"].data
tr = np.array([ra[p.index].value for p in tri_reg])
Vl = [tuple(dress.matrix_world @ v.co) for v in me.vertices]
Tl = [tuple(t_.vertices) for t_ in me.loop_triangles]
bt = BVHTree.FromPolygons(Vl, Tl, all_triangles=True)
kinds = {}
where = []
for p, q in bt.overlap(bt):
    if p < q and not (set(Tl[p]) & set(Tl[q])):
        k = tuple(sorted((int(tr[p]), int(tr[q]))))
        kinds[k] = kinds.get(k, 0) + 1
        if 4 in k:
            c = np.mean([Vl[i] for i in Tl[p]], 0)
            where.append(c)
out("crossing pairs by region (1 body, 2 sleeves, 3 skirt, 4 piping):", kinds, "; the shell before piping:", BASE)
if where:
    w = np.array(where)
    out("piping crossing places (x, y, z mm):", sorted({(int(round(c[0] * 100)) * 10, int(round(c[1] * 100)) * 10, int(round(c[2] * 100)) * 10) for c in where}))
    out("piping crossings: z", w[:, 2].min().round(3), w[:, 2].max().round(3), "|x|", abs(w[:, 0]).min().round(3), abs(w[:, 0]).max().round(3), "by height", {f"{z:.1f}": int(((w[:, 2] >= z) & (w[:, 2] < z + 0.1)).sum()) for z in np.arange(0.8, 1.6, 0.1)})
me.calc_loop_triangles()
out(f"DO_Dress {len(me.vertices)} points, {len(me.loop_triangles)} triangles; self crossings {own['DO_Dress']}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
