"""Harlequin Outfit, Body Type 2 (HUM_M): export the monocle (tools/create_harlequin_m_monocle.py) as a skinned GLB: the
Body Type 2 visual of the Harlequin Finery (projects/harlequin-glove, whose HUM_F.glb is Body Type 1's glove), so it goes
to art/mesh/HUM_M.glb and its checks to review/export-check-HUM_M.json. A sibling of tools/export_harlequin_m_coat.py on
exportlib (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses). The workbench is
never saved. Then tools/make_lods.py gives it its distance versions.

Larian's HUM_M_CLT_Headwear_Monocle, seated once for every masculine head, keeps Larian's UVs (the cord's cards moved to
their own tile), weights and normals. Two meshes: "Body" (rim, cord, knot, free end: one material) and "Lens" (the glass,
on the builder's glass route: art/material.json bodies.HUM_M.glass_suffix "_Lens"). Only the HQM_Monocle collection is
read: the ref_Larian_Monocle* copies stay out. The suit under it already hides the body, so the Finery's HUM_M visual
has no mask slots of its own (bodies.HUM_M.mask_slots []).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/export_harlequin_m_monocle.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

BODY = "HUM_M"
# joints by design at rest, all Larian's own: the same counts on the untouched ref_Larian_Monocle* copies (2026-12-10).
# Body 792: rim 108 (gallery wires through the ring), cord 62 (the twisted strands' cards), knot 167 (the whipping's
# three wraps), the rest between them (loop through the lug, whipping round the strands, tuft out of the whipping).
# Body x Lens 96: the lens's edge seated in the rim's groove.
JOINTS = ({"Body": 792}, {("Body", "Lens"): 96})
# Larian's UV layout: no triangle wound against its side (first run: 0)
AGAINST = {}
MESHES = [("Body", ["HQM_Monocle", "HQM_MonocleCord", "HQM_MonocleKnot", "HQM_MonocleEnd"]), ("Lens", ["HQM_Monocle_Lens"])]
print("OUT monocle", xl.export_item(ROOT / "projects/harlequin-glove", ("HQM_Monocle",), MESHES, body=BODY,
                                    material="HQM_Export", joints=JOINTS, against=AGAINST, larian_uv=True))
