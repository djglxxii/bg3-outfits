"""Harlequin 1.0.0.57: the export checks of the choker split (tools/split_harlequin_choker.py), in Blender.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/check_harlequin_choker_split.py

- check_garment (poses off, as the export runs it) on the workbench's HQ_Choker, joined and prepared as
  tools/export_harlequin.py's export does, after checking that it is the shipped choker: every vertex of the choker GLB
  lies on a workbench vertex (max distance printed);
- crossings at rest (meshlib.crossings, the exporter's triangles, vertices welded on import) within and between the meshes
  of the new GLBs: the Motley (HUM_F and TIF_F), the Choker, the Choker and Glove (glove against choker), LOD 0 and each
  distance version;
- writes projects/harlequin-choker/review/export-check.json and projects/harlequin-choker-glove/review/export-check.json
  (the glove's own check copied from projects/harlequin-glove/review/export-check.json, the choker's beside it), and
  projects/harlequin/review/bt1-1057/split-checks.json. The workbench is never saved.
"""
import json
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402
import meshlib as ml  # noqa: E402

out = {}
ns = xl.checks()


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), merge_vertices=True)
    new = [o for o in bpy.data.objects if o not in before]
    return {o.name: o for o in new if o.type == "MESH" and o.name.startswith("HUM_F_ARM_")}   # not the bone shapes


# the shipped choker against the workbench's
ch = load(ROOT / "projects/harlequin-choker/art/mesh/HUM_F.glb")
wb = bpy.data.objects["HQ_Choker"]
W = [wb.matrix_world @ v.co for v in wb.data.vertices]
kd = KDTree(len(W))
for i, v in enumerate(W):
    kd.insert(v, i)
kd.balance()
close = ch["HUM_F_ARM_HarlequinChoker_Body"]
d = max(kd.find(close.matrix_world @ v.co)[2] for v in close.data.vertices)
out["glb_to_workbench_max_mm"] = round(d * 1000, 4)

# check_garment on the workbench choker, prepared as the export does
mat = bpy.data.materials.get("HQ_Export") or bpy.data.materials.new("HQ_Export")
copy = xl.prepare("HQ_Choker", mat)
copy.name = "HUM_F_ARM_HarlequinChoker_Body_wb"
data = ns["check"](copy.name, poses=False)
print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
fails = [c for c in data["checks"] if c["status"] == "fail"]
out["check_garment_fails"] = fails
for slug in ("harlequin-choker", "harlequin-choker-glove"):
    review = ROOT / "projects" / slug / "review"
    review.mkdir(parents=True, exist_ok=True)
    (review / ("export-check.json" if slug == "harlequin-choker" else "export-check-choker.json")).write_text(
        json.dumps(data, indent=2), encoding="utf-8")
shutil.copyfile(ROOT / "projects/harlequin-glove/review/export-check.json",
                ROOT / "projects/harlequin-choker-glove/review/export-check.json")


def cross(objs):
    own, pairs = ml.crossings({n: ml.world_mesh(o, True) for n, o in objs.items()})
    return {k: v for k, v in own.items()}, {" x ".join(sorted(k)): v for k, v in pairs.items()}


def by_level(objs):
    levels = {}
    for n, o in objs.items():
        lvl = n.rsplit("_LOD", 1)[1] if "_LOD" in n else "0"
        levels.setdefault(lvl, {})[n] = o
    return {f"LOD{k}": cross(v) for k, v in sorted(levels.items())}


out["crossings_at_rest"] = {"choker": by_level(ch)}
for o in ch.values():
    bpy.data.objects.remove(o)
combo = load(ROOT / "projects/harlequin-choker-glove/art/mesh/HUM_F.glb")
out["crossings_at_rest"]["choker_and_glove"] = by_level(combo)
for o in combo.values():
    bpy.data.objects.remove(o)
for body in ("HUM_F", "TIF_F"):
    m = load(ROOT / f"projects/harlequin-motley/art/mesh/{body}.glb")
    out["crossings_at_rest"][f"motley_{body}"] = by_level(m)
    for o in m.values():
        bpy.data.objects.remove(o)
dst = ROOT / "projects/harlequin/review/bt1-1057/split-checks.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print("OUT", json.dumps(out, indent=1))
if fails:
    raise SystemExit("check_garment FAIL")
