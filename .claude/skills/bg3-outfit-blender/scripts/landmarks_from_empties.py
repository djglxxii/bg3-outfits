"""Write model landmarks for photo_match.py solve from empties named "LM <name>" (place one on each feature
you marked in the photo: an eyelet, a rivet, a seam corner, the toe's lowest point...). Read-only.

tools\\bin\\blender.cmd --background <file.blend> --python-exit-code 1 --python landmarks_from_empties.py -- <out.json>
"""
import json
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
lm = {o.name[3:]: list(o.matrix_world.translation) for o in bpy.data.objects if o.name.startswith("LM ")}
with open(out, "w", encoding="utf-8") as fh:
    json.dump(lm, fh, indent=1)
print("OUT landmarks", out, len(lm))
