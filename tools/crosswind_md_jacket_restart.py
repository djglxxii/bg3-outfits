"""Place the jacket's pieces where an earlier drape left them, so a new drape starts from that shape.

Used to open a front that was draped closed (the MD tutorial's "sew the front shut to settle it round the body, then
delete that seam"; the user, 2026-12-17: "yes, open the front and settle it"). This MD build's API can add a seam but
not delete one, so the open pattern (prep without closed=1) is placed on the closed drape's result instead: each
vertex of each piece's obj found on the earlier drape's start frame (the same piece, nearest point), and moved to the
same point of the same triangle in its last frame. The two front edges, which met at the closed seam, are set apart
GAP so MD does not weld them.

Run in Blender: tools/bin/blender.cmd --background --python tools/crosswind_md_jacket_restart.py -- from=m [frame=600] [gap=2]
"""
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdlib  # noqa: E402

D = ROOT / "reference/game/crosswind/md-jacket"
OPT = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
SRC, FRAME, GAP = OPT["from"], OPT.get("frame", "600"), float(OPT.get("gap", 2)) / 1000

V0, P0 = mdlib.read_obj(D / f"drape-{SRC}-start.obj")
V1, P1 = mdlib.read_obj(D / f"drape-{SRC}-{FRAME}.obj")
assert len(V0) == len(V1) and [n for n, _ in P0] == [n for n, _ in P1]


def tris(fs):
    return [(f[0], f[i], f[i + 1]) for f in fs for i in range(1, len(f) - 1)]


report = {}
for path in sorted(D.glob("*.obj")):
    name = path.stem
    if name.startswith(("drape", "facing")) or "cuffs" in name:
        continue
    title = name.replace("_", " ").title()
    fs = next((f for n, f in P0 if n == title), None)
    if fs is None:
        continue
    T = tris(fs)
    bvh = BVHTree.FromPolygons([Vector(v) for v in V0], T, all_triangles=True)
    lines = path.read_text().splitlines()
    out, moved, far = [], [], 0.0
    for ln in lines:
        if ln.startswith("v "):
            x, z, y = (float(t) for t in ln.split()[1:4])          # our obj: metres, (x, z, y)
            p = Vector((x, y, z))
            loc, _, fi, dist = bvh.find_nearest(p)
            far = max(far, dist)
            a, b, c = T[fi]
            q = barycentric_transform(loc, Vector(V0[a]), Vector(V0[b]), Vector(V0[c]),
                                      Vector(V1[a]), Vector(V1[b]), Vector(V1[c]))
            if name in ("front_l", "front_r") and GAP > 0:      # the closed seam's two sides set apart
                sg = 1.0 if name.endswith("l") else -1.0
                q.x += sg * GAP / 2 * max(0.0, 1 - abs(q.x) / 0.04)
            moved.append((q - p).length)
            out.append(f"v {q.x:.6f} {q.z:.6f} {q.y:.6f}")
        else:
            out.append(ln)
    path.write_text("\n".join(out) + "\n")
    report[name] = dict(start_off_mm=round(1000 * far, 1), moved_p50_mm=round(1000 * float(np.median(moved)), 1))
    print("RESTART", name, report[name], flush=True)
