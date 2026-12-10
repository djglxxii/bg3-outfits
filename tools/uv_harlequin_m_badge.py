"""Harlequin Outfit, Body Type 2: room in the suit's map for the maker's badge on the belt (shared/badge/README.md).

The user, 2026-12-10: "for the badge, I would make it discretely on the belt, on the character's right side for BT2";
Body Type 1 carries none ("I don't want to take away from the costume"). The belt has 1.4 texels a mm and the lettering
needs about 8: the belt's outer faces between the loop at his right side (96-101 degrees round from the front) and the
back are scaled and moved to free room in the 4096 map, every other UV left alone (as tools/uv_dragon_officer.py does;
1.0.0.47: centre 139 degrees, midway between the side loop (96-101) and the centre-back loop (177-180): the user, of
116, "scoot the badge over further to the left (looking at the back) ... evenly spaced between the two belt loops";
no repack). Centre 116 degrees round on his right [mine: just behind the side loop, where the waistcoat's hem is 10 mm
above the belt's top edge, measured], 56 mm of belt [mine: the badge at 0.85 is 48.5 mm]. The faces go to
projects/harlequin/review/bt2/badge-uv.json for tools/texture_harlequin_m_painted.py.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/uv_harlequin_m_badge.py -- [--save] [--badge-texels=8]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SIZE, CENTRE, WIDTH, TPM = 4096, float(opt.get("centre", -139.0)), 56.0, float(opt.get("badge-texels", 8.0))
objs = [o for c in ("HQM_Top", "HQM_Neck", "HQM_Suit") for o in bpy.data.collections[c].objects if o.type == "MESH"]
belt = bpy.data.objects["HQM_Belt"]
me, uvs = belt.data, belt.data.uv_layers.active.data
reg = np.array([d.value for d in me.attributes["HQM_Region"].data])
C = np.array([belt.matrix_world @ p.center for p in me.polygons])
Nn = np.array([belt.matrix_world.to_3x3() @ p.normal for p in me.polygons])
ang = np.degrees(np.arctan2(C[:, 0], C[:, 1]))                    # 0 the front, negative round his right
outw = (Nn[:, :2] * (C[:, :2] / np.linalg.norm(C[:, :2], axis=1)[:, None])).sum(1)
R = float(np.median(np.hypot(C[(reg == 13) & (np.abs(ang - CENTRE) < 12), 0], C[(reg == 13) & (np.abs(ang - CENTRE) < 12), 1])))
half = math.degrees(WIDTH / 2000 / R)
faces = [int(f) for f in np.flatnonzero((reg == 13) & (outw > 0.7) & (np.abs(ang - CENTRE) < half))]
assert faces, "no belt faces there"
assert not ((reg == 16) & (np.abs(ang - CENTRE) < half + 1)).any(), "a belt loop lies on the badge's place"
loops = [l for f in faces for l in me.polygons[f].loop_indices]
at = {}
for l in loops:
    at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
assert all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "the patch isn't one piece of the belt's island"
a3 = sum(me.polygons[f].area for f in faces)
auv = sum(abs(sum(uvs[a].uv.cross(uvs[b].uv) for a, b in zip(me.polygons[f].loop_indices, list(me.polygons[f].loop_indices)[1:] + [me.polygons[f].loop_indices[0]]))) / 2
          for f in faces)
own = math.sqrt(auv / a3) * SIZE / 1000
k = TPM / own
lo = Vector([min(w[j] for w in at.values()) for j in (0, 1)])
hi = Vector([max(w[j] for w in at.values()) for j in (0, 1)])
c, size = (lo + hi) / 2, (hi - lo) * k * SIZE
before = ul.uv_hash(objs, {"HQM_Belt": faces})
corner = ul.free_room(objs, size.x, size.y, SIZE, {("HQM_Belt", f) for f in faces})
assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
to = (Vector(corner) + size / 2) / SIZE
for l in loops:
    uvs[l].uv = (uvs[l].uv - c) * k + to
assert before == ul.uv_hash(objs, {"HQM_Belt": faces}), "a UV outside the patch changed"
rep = dict(piece="HQM_Belt", faces=faces, centre_deg=CENTRE, radius_mm=round(R * 1000, 1), half_deg=round(half, 2),
           belt_texels_per_mm=round(own, 3), texels_per_mm=TPM, size_px=[round(size.x, 1), round(size.y, 1)],
           corner_px=[round(float(v), 1) for v in corner],
           z_mm=[round(float(C[faces, 2].min() * 1000), 1), round(float(C[faces, 2].max() * 1000), 1)])
print("OUT badge", json.dumps(rep))
if "--save" in ARGS:
    (ROOT / "projects/harlequin/review/bt2/badge-uv.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
