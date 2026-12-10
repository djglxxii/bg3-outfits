"""Harlequin Body Type 2: the suit's crossing pairs at rest, counted as tools/export_harlequin_m.py's gate counts them
(exportlib.prepare and join on the same pieces, then meshlib.crossings), with the own pairs broken down by the
HQM_Region pair of the two faces and the place. Read-only: the workbench is not saved, nothing is exported.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/count_harlequin_m_rest.py -- [json=<file>]
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402
import meshlib as ml  # noqa: E402

OPTS = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
MESHES = [("Body", ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]),
          ("Pants", ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"])]
rig = bpy.data.objects["Armature"]
mat = bpy.data.materials.get("HQM_Export") or bpy.data.materials.new("HQM_Export")
out = {}
joined = {}
for suffix, pieces in MESHES:
    copies = [xl.prepare(n, mat) for n in pieces]
    j = xl.join(copies, "count_" + suffix, rig)
    joined[suffix] = j
meshes = {s: ml.world_mesh(m, True) for s, m in joined.items()}
own, pairs = ml.crossings(meshes)
out["own"], out["between"] = own, {" x ".join(k): v for k, v in pairs.items()}
# the breakdown of the Body's own pairs
V, F = meshes["Body"]
me = joined["Body"].data
reg = me.attributes.get("HQM_Region")
tri_reg = [reg.data[t.polygon_index].value if reg else 0 for t in me.loop_triangles]
sets = ml.keyed(V, F)
tree = BVHTree.FromPolygons(V, F, all_triangles=True)
by = {}
for p, q in tree.overlap(tree):
    if p < q and not (sets[p] & sets[q]):
        k = "-".join(str(x) for x in sorted((tri_reg[p], tri_reg[q])))
        c = sum((V[i] for i in F[p]), V[0] * 0) / 3
        e = by.setdefault(k, {"pairs": 0, "x": [9, -9], "z": [9, -9]})
        e["pairs"] += 1
        e["x"] = [round(min(e["x"][0], c.x), 3), round(max(e["x"][1], c.x), 3)]
        e["z"] = [round(min(e["z"][0], c.z), 3), round(max(e["z"][1], c.z), 3)]
out["body_by_region_pair"] = by
print("OUT", json.dumps(out, indent=1))
if "json" in OPTS:
    Path(OPTS["json"]).parent.mkdir(parents=True, exist_ok=True)
    Path(OPTS["json"]).write_text(json.dumps(out, indent=1), encoding="utf-8")
