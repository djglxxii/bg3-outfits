"""Sock Hop Outfit, stage 7: export the shoes and socks (projects/sock-hop-shoes) as one skinned GLB (HUM_F).

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py; first copied from tools/export_sock_hop.py,
the dress, without its cloth). Each mesh's pieces are copied, joined with one material and exported from a scene holding
only the item's meshes and the Armature (references/blender-recipes.md section 4). The workbench is never saved. Then tools/make_lods.py gives the item its distance versions (art/lods.json).

- **Two meshes**, as the rough test's heels shipped them (1.0.0.1-1.0.0.19, tools/create_sock_hop_test.py):
  - Body: the upper, the sole and heel, the strap, the buckle and the sock (tools/create_sock_hop_shoes.py; skinned by
    tools/skin_sock_hop_shoes.py, UVs tools/uv_sock_hop_shoes.py, maps tools/texture_sock_hop_shoes.py);
  - Skin: the reshaped lower leg (SH_Leg_Skin), drawn with the character's skin (art/material.json skin_suffix). It is the
    body's own triangles, Phong-tessellated and reshaped, so it carries the body's UVs and its own custom normals; its
    COLOR_0 is black (no region code, so no mask slot hides it), as the rough test's leg had.
- The piece lists together must match the item's collection, SH_ShoesItem, or the export refuses.
- Every Body piece is laid out whole (stage 5), so no exported triangle may be folded in its UV island or wound against its
  side. The leg keeps the body's layout: Larian's, not gated.
- check_garment must report no FAIL on either mesh, and the meshes must not cross at rest.
- Larian geometry: the leg piece is the local body's triangles, so the GLB is not committed (projects/sock-hop-shoes/.gitignore).

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1 --python tools/export_sock_hop_shoes.py
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=sock-hop-shoes write=1
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

MESHES = [("Body", ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]), ("Skin", ["SH_Leg_Skin"])]
xl.export_item(ROOT / "projects/sock-hop-shoes", ("SH_ShoesItem",), MESHES, body="HUM_F", material="SH_Export")
