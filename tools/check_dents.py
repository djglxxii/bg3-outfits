"""Local dents and bumps on dense cloth, per object (the rule is in .claude/skills/bg3-outfit-blender/scripts/dentlib.py).

  tools\\bin\\blender.cmd --background <blend> --python tools/check_dents.py -- objects=A,B [json=<path>]

Reads the workbench; saves nothing. Prints one block per object and, with json=, writes the results."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import bpy  # noqa: E402
import dentlib  # noqa: E402
import meshlib as ml  # noqa: E402

args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
names = args["objects"].split(",") if "objects" in args else [o.name for o in bpy.data.objects if o.type == "MESH"]
results = {}
for name in names:
    r = ml.dents(bpy.data.objects[name])
    results[name] = r
    print(f"DENTS {name}: {r['judged']} judged, {r['dense']} dense, |s| p50 {r['p50_mm']:.2f} mm p99 {r['p99_mm']:.2f} mm, "
          f"{len(r['clusters'])} clusters")
    for line in dentlib.format_clusters(r):
        print("DENTS   " + line)
if "json" in args:
    Path(args["json"]).parent.mkdir(parents=True, exist_ok=True)
    Path(args["json"]).write_text(json.dumps(results, indent=2), encoding="utf-8")
