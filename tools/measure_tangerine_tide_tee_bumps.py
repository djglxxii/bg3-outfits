"""Bumps on the Tangerine Tide tee's outer surface: how far each vertex stands off the mean of its ring of neighbours
(rings= rings out, default 2; 8 for broad swellings), along the surface normal, in mm. Reads the workbench, never saves.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/measure_tangerine_tide_tee_bumps.py -- [obj=TT_Tee] [rings=2] [json=<path>]

Prints the largest bumps (outward +, inward -) on the front above the bust (z 1.38-1.50), where the user circled
"bubbles above those areas" (2026-12-14), and in the whole front and back for comparison.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
ob = bpy.data.objects[args.get("obj", "TT_Tee")]
me = ob.data
V = np.array([ob.matrix_world @ v.co for v in me.vertices])
N = len(V)
nbr = [[] for _ in range(N)]
for e in me.edges:
    a, b = e.vertices
    nbr[a].append(b)
    nbr[b].append(a)
me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
NRM = np.array([(ob.matrix_world.to_3x3() @ v.normal).normalized() for v in me.vertices])
tags = np.array([d.value for d in me.attributes["TT_Region"].data]) if "TT_Region" in me.attributes else None
# the outer layer: normals facing away from the body's axis (x, y about y = 0.034)
radial = np.c_[V[:, 0], V[:, 1] - 0.034, np.zeros(N)]
radial /= np.linalg.norm(radial, axis=1)[:, None] + 1e-9
outer = (NRM * radial).sum(1) > 0.3


RINGS = int(args.get("rings", 2))


def ring2(i):
    s, front = {i}, {i}
    for _ in range(RINGS):
        front = {k for j in front for k in nbr[j]} - s
        s |= front
    s.discard(i)
    return list(s)


bump = np.zeros(N)
for i in np.where(outer)[0]:
    r = ring2(i)
    if len(r) < 6:
        continue
    bump[i] = float((V[i] - V[r].mean(0)) @ NRM[i]) * 1000


def top(sel, k=8):
    idx = np.where(sel)[0]
    rows = []
    for sign in (1, -1):
        o = idx[np.argsort(-sign * bump[idx])][:k]
        rows.append([(round(float(bump[i]), 3), [round(float(c), 4) for c in V[i]]) for i in o])
    return rows


above_bust = outer & (V[:, 2] > 1.38) & (V[:, 2] < 1.50) & (V[:, 1] > 0.06) & (np.abs(V[:, 0]) > 0.03)
front = outer & (V[:, 1] > 0.06) & (V[:, 2] > 1.20) & (V[:, 2] < 1.50)
back = outer & (V[:, 1] < -0.02) & (V[:, 2] > 1.20) & (V[:, 2] < 1.50)
rep = {}
for name, sel in (("above_bust", above_bust), ("front", front), ("back", back)):
    out_, in_ = top(sel)
    b = np.abs(bump[sel])
    rep[name] = dict(n=int(sel.sum()), p95=round(float(np.percentile(b, 95)), 3), p99=round(float(np.percentile(b, 99)), 3),
                     max=round(float(b.max()), 3), outward=out_[:5], inward=in_[:5])
    print("OUT", name, json.dumps(rep[name]))
if "json" in args:
    Path(args["json"]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
