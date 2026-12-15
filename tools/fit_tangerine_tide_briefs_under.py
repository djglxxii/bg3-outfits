"""Tangerine Tide: lay the briefs (Study_Briefs) back under the 16-pleat skirt (TT_Skirt).

The briefs were fitted to the study skirt (band top 118 cm); the Pop Princess skirt sits lower and closer to the hip,
and the briefs crossed it in 1,063 triangle pairs at z 0.99-1.125 (found when the textures showed orange patches at
the hips, review/tex2/close-hip-left.png). Each briefs vertex is moved along the body's normal so it lies at least
GAP inside the skirt's innermost surface over it, and never nearer the body than SKIN. Weights and UVs are kept.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools\\fit_tangerine_tide_briefs_under.py -- [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

SAVE = "--save" in sys.argv
GAP, SKIN = float(dict(a[2:].split("=") for a in sys.argv if a.startswith("--gap=")).get("gap", 2.5)) / 1000, float(dict(a[2:].split("=") for a in sys.argv if a.startswith("--skin=")).get("skin", 1.2)) / 1000   # m: inside the skirt, off the skin [mine]


def tree(o, skip=None):
    """skip: a TT_Region value whose faces are left out (the skirt's lining, 72: it hugs the hip within 0.5 mm and is
    hidden under the leather, so the briefs may pass it; only the leather they may not)."""
    me = o.data
    me.calc_loop_triangles()
    P = [o.matrix_world @ v.co for v in me.vertices]
    tris = me.loop_triangles
    if skip is not None:
        reg = np.zeros(len(me.polygons), int)
        me.attributes["TT_Region"].data.foreach_get("value", reg)
        tris = [t for t in tris if reg[t.polygon_index] != skip]
    T = [t.vertices[:] for t in tris]
    return BVHTree.FromPolygons(P, T, all_triangles=True), P, T


def crossings(a, b, skip=None):
    return len(tree(a)[0].overlap(tree(b, skip)[0]))


BODY_OBJ = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--body-obj=")), "HUM_F_NKD_Body_A_Mesh")   # Body Type 3: HUM_FS_NKD_Body_A_Mesh
br, sk, body = (bpy.data.objects[n] for n in ("Study_Briefs", "TT_Skirt", BODY_OBJ))
print("OUT before: briefs x skirt leather", crossings(br, sk, 72), "briefs x body", crossings(br, body))
bt, _, _ = tree(body)
st, _, _ = tree(sk, 72)
M, Mi = br.matrix_world, br.matrix_world.inverted()
moved = []
for rnd in range(4):
    n_ = 0
    for v in br.data.vertices:
        w = M @ v.co
        b, nb, _, _ = bt.find_nearest(w)
        if b is None:
            continue
        nb = (w - b).normalized() if (w - b).length > 1e-5 and (w - b).dot(nb) > 0 else nb
        hit, _, _, ds = st.ray_cast(b + nb * 1e-4, nb, 0.06)
        if hit is None:
            continue
        ds += 1e-4
        out = (w - b).dot(nb)
        want = max(SKIN, ds - GAP)
        if out > want:
            v.co = Mi @ (b + nb * want)
            moved.append((out - want) * 1000)
            n_ += 1
    br.data.update()
    if "--smooth" in sys.argv:
        ml.smooth_crossings(br.data, rounds=4, ring=1, factor=0.3)
    c = crossings(br, sk, 72)
    print(f"OUT round {rnd}: moved {n_}, briefs x skirt leather {c}")
    if c == 0:
        break
mv = np.array(moved) if moved else np.zeros(1)
print(f"OUT after: briefs x skirt leather {crossings(br, sk, 72)}, x lining {crossings(br, sk) - crossings(br, sk, 72)}, briefs x body {crossings(br, body)}, moved mm max {mv.max():.2f} p95 {np.percentile(mv, 95):.2f}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
if "--where" in sys.argv:
    from collections import Counter
    a, P, T = tree(br)
    s_, Q, U = tree(sk)
    reg = np.zeros(len(sk.data.polygons), int)
    sk.data.attributes["TT_Region"].data.foreach_get("value", reg)
    tp = [t.polygon_index for t in sk.data.loop_triangles]
    pr = a.overlap(s_)
    C = np.array([np.mean([P[i] for i in T[x]], 0) for x, _ in pr])
    print("OUT where: skirt regions", Counter(int(reg[tp[y]]) for _, y in pr), "z", np.round(np.percentile(C[:, 2], [0, 50, 100]), 3))
    bd = [((bt.find_nearest(Vector(c))[0] - Vector(c)).length * 1000) for c in C[::10]]
    sd = [((s_.find_nearest(Vector(c))[0] - bt.find_nearest(Vector(c))[0]).length * 1000) for c in C[::10]]
    print("OUT skirt's distance off the body there (mm): median", round(float(np.median(sd)), 2), "max", round(float(np.max(sd)), 2))
