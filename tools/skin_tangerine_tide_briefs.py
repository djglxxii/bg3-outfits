"""Tangerine Tide: the briefs (Study_Briefs) take the skirt's weights where they lie under it.

The user, 2026-12-14 (test 1.0.0.3): "the briefs are clipping through the skirt, and noticeably in the back while
sneaking". The briefs moved with Larian's body weights and the skirt with the Pop Princess skirt's, so the two drifted
apart in every loop (tools/check_tangerine_tide_briefs_motion.py: crossings in nearly every frame, idle included, most at
the back). By the lesson that layers at one place move alike, each briefs vertex is blended toward the skirt's weights at
the nearest point of its leather (regions 70, 71) by how close the leather is: fully within NEAR, its own weights beyond
FAR. The body that may then pass through the briefs there is under the underwear mask (material.json mask_slots), so it
does not show. Positions and UVs are kept.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools\\skin_tangerine_tide_briefs.py -- [--near=8] [--far=30] [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
NEAR, FAR = float(OPT.get("near", 8.0)) / 1000, float(OPT.get("far", 30.0)) / 1000      # m [mine]

br, sk = bpy.data.objects["Study_Briefs"], bpy.data.objects["TT_Skirt"]
rig = br.find_armature()
me = sk.data
me.calc_loop_triangles()
reg = np.zeros(len(me.polygons), int)
me.attributes["TT_Region"].data.foreach_get("value", reg)
SV = sl.world_verts(sk)
tris = [t.vertices[:] for t in me.loop_triangles if reg[t.polygon_index] in (70, 71)]
tree = BVHTree.FromPolygons(SV, tris, all_triangles=True)
SW = sl.vertex_weights(sk)
BW = sl.vertex_weights(br)
out, qs = [], []
for v, w in zip(sl.world_verts(br), BW):
    q_, _, k, d = tree.find_nearest(v)
    t_ = (d - NEAR) / (FAR - NEAR)
    q = 1 - sl.smooth(t_)
    qs.append(q)
    out.append(sl.finish(sl.mix(w, sl.interp(q_, tris[k], SV, SW), q)) if q > 0 else w)
qs = np.array(qs)
print(f"OUT briefs vertices {len(qs)}: fully the skirt's {int((qs > 0.999).sum())}, blended {int(((qs > 0) & (qs <= 0.999)).sum())}, "
      f"own {int((qs == 0).sum())}", flush=True)
sl.bind(br, rig, out)
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
