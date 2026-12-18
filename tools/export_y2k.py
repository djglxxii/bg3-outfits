"""Y2K Street Outfit, stage 7: export each item as one skinned GLB (HUM_F).

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses).
Each mesh's pieces are copied, joined with one material and exported from a scene holding only the item's meshes and the
Armature (references/blender-recipes.md section 4). The workbench is never saved.

- **Two meshes for the jeans item** (plan §5.6, §18): the jeans, and the sneakers with the button and rivets. Both take the
  item's one material and 4096 set. Each stays under 65,536 exported vertices, so both keep the 16-bit indices every
  mesh of this repository has had in game; the whole item as one mesh would have 109,290, the jeans with their hardware
  66,044. Derethee ships two meshes in one GR2. The export refuses a mesh over the limit.
- The piece lists together must match the item's collections, or the export refuses.
- The pieces keep their real UVs (tools/uv_y2k_jeans.py; maps from tools/texture_y2k_jeans.py, not touched here). N-gons
  are split in UV space. The export refuses UV triangles folded within their island. Triangles wound against their side
  must be exactly the one-off parts' (fly, tab, patch, back loop, button) at x <= 0: everything else is a mirrored pair.
- check_garment must report no FAIL on either mesh, and the two must not cross at rest.
- **The tee** is one mesh, one piece, and is laid out whole (tools/uv_y2k_tee.py), so nothing is mirrored and no triangle may be wound against its side.
- **The accessories** are two meshes: the glasses' frame with the chain, and the lenses, whose name ends in _Lens, so the builder draws them as glass. A mesh on one
  bone loses its weights in Divine (plan §32), which is why the frame travels with the chain. The frame's wires are joined by running into each other, and the lenses sit in the rims: those crossings are allowed, and no others, at exactly the number the model script
  counted (projects/y2k-accessories/review/stage3-model.json).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/export_y2k.py
      -- [--item jeans|tee|accessories] [--black: a black COLOR_0 on every mesh, as Larian's garments (exportlib)]
  Body Type 3 (2026-12-15): the same on reference/game/workbench/y2k-fs.blend (tools/refit_y2k.py, then the three skin
      scripts with --body=HUM_FS --save) with --body HUM_FS, then tools/make_lods.py ... body=HUM_FS. The glasses there are
      the same pair made wider (tools/fit_y2k_glasses_body.py), so their wires and rims cross as Body Type 1's do: the
      counts come from Body Type 1's model report (measured equal on both workbenches, 668 and 926).
"""
import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = ARGS[ARGS.index("--body") + 1] if "--body" in ARGS else "HUM_F"

# item: (project slug, its collections, [(mesh name's ending, pieces in export order), ...])
ITEMS = {
    "jeans": ("y2k-jeans", ("Y2K_JeansItem", "Y2K_Sneakers"), [
        ("Body", ["Y2K_Jeans", "Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets",
                                   "Y2K_CargoPockets", "Y2K_CargoFlaps", "Y2K_FrontLoops", "Y2K_SideLoops",
                                   "Y2K_BackLoop", "Y2K_Patch"]),
        ("Parts", ["Y2K_SneakerUpper", "Y2K_SneakerSole", "Y2K_SneakerLaces", "Y2K_Button", "Y2K_Rivets"]),
    ]),
    "tee": ("y2k-tee", ("Y2K_TeeItem",), [("Body", ["Y2K_Tee"])]),
    "accessories": ("y2k-accessories", ("Y2K_AccessoriesItem",), [("Body", ["Y2K_GlassesFrame", "Y2K_WaistChain"]), ("Lens", ["Y2K_GlassesLenses"])]),
}
# crossings that are there by design, per item: (within a mesh, between two), as its model script counted them
JOINTS = {}
made = ROOT / "projects/y2k-accessories/review/stage3-model.json"
if made.exists():
    c_ = json.loads(made.read_text(encoding="utf-8"))["crossings"]
    JOINTS["accessories"] = ({"Body": c_["own"]["Y2K_GlassesFrame"]}, {("Body", "Lens"): c_["between"]["Y2K_GlassesFrame-Y2K_GlassesLenses"]})
APART = {"Y2K_WaistChain"}      # laid out whole like a rope, not mirrored: winding by side is judged piece by piece in its mesh
UNIQUE = {"Y2K_WaistTab", "Y2K_Fly", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button"}     # laid out whole (tools/uv_y2k_jeans.py)

for key, (slug, collections, meshes) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body=BODY, material="Y2K_Export",
                       unique=UNIQUE, apart=APART, joints=JOINTS.get(key, ({}, {})), black="--black" in ARGS)
