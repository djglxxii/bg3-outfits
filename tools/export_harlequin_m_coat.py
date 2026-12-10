"""Harlequin Outfit, Body Type 2 (HUM_M): export the coat (HQM_Coat) as a skinned GLB: the Body Type 2 visual of the
Harlequin Finery (projects/harlequin-glove, whose HUM_F.glb is Body Type 1's glove), so it goes to art/mesh/HUM_M.glb and
its checks to review/export-check-HUM_M.json. A sibling of tools/export_harlequin_m.py on exportlib
(.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses). The workbench is never saved.
Then tools/make_lods.py gives it its distance versions.

The coat is Larian's HUM_M_CLT_Jacket_C refitted (the workbench's ref_Larian_Jacket_C and the ref_HQM_Coat_* fit copies
stay out of the export: only the HQM_Coat collection is read) and keeps Larian's UVs, weights and normals. One mesh, one
material. The suit under it already hides the body, so the Finery's HUM_M visual has no mask slots of its own
(art/material.json "bodies" "HUM_M" "mask_slots": []).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/export_harlequin_m_coat.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

BODY = "HUM_M"
# joints by design at rest, in the Body mesh: 432 crossing triangle pairs, as the first run counted them in the refitted
# Larian coat (buttons seated in the cloth and its own layered parts; not yet traced piece by piece [mine])
# 2026-12-10 coat-r4 (smooth sleeves, one offset across each turned-back cuff): 471, by place 174 skirt front, 107
# body front, 84 + 65 cuffs (Larian's own coat: 78 + 78), 29 collar, 12 sleeves (projects/harlequin/review/bt2/coat-r4/
# coat-front.json "rest_after_front")
JOINTS = ({"Body": 471}, {})
# Larian's UV layout, kept as it is: its triangles wound against their side (first run: 140)
AGAINST = {"Body": 140}
print("OUT coat", xl.export_item(ROOT / "projects/harlequin-glove", ("HQM_Coat",), [("Body", ["HQM_Coat"])],
                                 body=BODY, material="HQM_Export", joints=JOINTS, against=AGAINST, larian_uv=True))
