"""Pop Princess Outfit, stage 7: export each item as one skinned GLB (HUM_F). A fork of tools/export_dragon_officer.py.

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py). The workbench is never saved. Then
tools/make_lods.py gives each item its distance versions.
- The clothes (projects/pop-princess-clothes): the tee (Top_2S) and the briefs (Briefs_2S) on the item material's two-sided
  twin (art/material.json two_sided_suffix "_2S"), the skirt (Skirt) one-sided, as test 1.0.0.5 B. The briefs are the
  elves' thong (HUM_F_CLT_Elves_Underwear_A) trimmed, so this GLB holds an edited Larian mesh and is not in Git
  (.gitignore; AGENTS.md); tools/create_pop_princess_briefs.py rebuilds it. Since 1.0.0.29 (2026-12-03, the user picked
  test A: "A is just right. B is too overt") the skirt is PP_SkirtHike960, its hem rising from z 0.88 in front to 0.96 at
  the back, and the briefs PP_BriefsHike, the thong's back strip kept up the cleft
  (tools/create_pop_princess_skirt_hike.py). The level PP_Skirt and PP_Briefs stay in the workbench (the covered set's
  copies are level).
- The covered set (projects/pop-princess-covered, 2026-12-03): the Y2K-length tee (PP_TeeCovered) with copies of the
  skirt and briefs on its own atlas (tools/uv_pop_princess_clothes.py --tee=PP_TeeCovered); meshes as the clothes'. Its
  GLB holds the elf thong too, so it is not in Git either.
- The shoes (projects/pop-princess-shoes), since 2026-12-03 the Sock Hop Mary Janes under the leg warmers
  (tools/pop_princess_mary_janes.py): Body the Mary Janes and their sock on the item's maps (Sock Hop's), Skin Sock Hop's
  reshaped lower leg on the character's skin (skin_suffix "_Skin"; the local body's triangles, so the GLB is not in Git),
  Warmer the warmers on their own maps (layer_suffix "_Warmer", Warmer_BM...), all on CHAR_BASE_AlphaTest_2S. (Until
  then: the high-tops' upper and sole with the warmers as one mesh.)
- The Mary Janes alone (projects/pop-princess-maryjanes, 2026-12-03): Sock Hop's shoes item copied, the same pieces
  without the warmers and with Sock Hop's ruffled sock (PP_MJ_Sock; tools/pop_princess_maryjanes_item.py), on Sock Hop's maps.
- The choker and navel bar (projects/pop-princess-choker, 2026-12-03): the lace band (Choker_2S, one sheet, so on the
  two-sided twin: its inside shows through the lace) and the bar (NavelBar, closed, one-sided) on one atlas
  (tools/create_pop_princess_choker.py, skin_, uv_, texture_pop_princess_choker.py). All its own geometry: in Git. The
  bar's 96 own crossings are its four shells meeting by design (bar end in the lower ball, stub in the upper; none in
  one shell, 2026-12-03).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/export_pop_princess.py -- [--item clothes|covered|shoes|maryjanes|choker|hike960|hike990]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
ITEMS = {
    "clothes": ("pop-princess-clothes", ("PP_TopItem", "PP_SkirtHike960Item", "PP_BriefsHikeItem"),
                [("Top_2S", ["PP_Top"]), ("Skirt", ["PP_SkirtHike960"]), ("Briefs_2S", ["PP_BriefsHike"])], ({}, {})),
    "covered": ("pop-princess-covered", ("PP_TeeCoveredItem",),
                [("Top_2S", ["PP_TeeCovered"]), ("Skirt", ["PP_SkirtCovered"]), ("Briefs_2S", ["PP_BriefsCovered"])], ({}, {})),
    "shoes": ("pop-princess-shoes", ("PP_ShoesItem",),
              [("Body", ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]),
               ("Skin", ["SH_Leg_Skin", "PP_KneeLip"]), ("Warmer", ["PP_Warmer"])], ({}, {})),
    "maryjanes": ("pop-princess-maryjanes", ("PP_MaryJanesItem",),
                  [("Body", ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "PP_MJ_Sock"]),
                   ("Skin", ["SH_Leg_Skin", "PP_KneeLip"])], ({}, {})),
    "hike960": ("pop-princess-test-hike960", ("PP_TopItem", "PP_SkirtHike960Item", "PP_BriefsHikeItem"),
                [("Top_2S", ["PP_Top"]), ("Skirt", ["PP_SkirtHike960"]), ("Briefs_2S", ["PP_BriefsHike"])], ({}, {})),
    "hike990": ("pop-princess-test-hike990", ("PP_TopItem", "PP_SkirtHike990Item", "PP_BriefsHikeItem"),
                [("Top_2S", ["PP_Top"]), ("Skirt", ["PP_SkirtHike990"]), ("Briefs_2S", ["PP_BriefsHike"])], ({}, {})),
    "choker": ("pop-princess-choker", ("PP_ChokerItem",), [("Choker_2S", ["PP_Choker"]), ("NavelBar", ["PP_NavelBar"])],
               ({"NavelBar": 96}, {})),                       # the bar's end in the lower ball, the stub in the upper
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")
for key, (slug, collections, meshes, joints) in ITEMS.items():
    if ONLY in (None, key):
        xl.export_item(ROOT / "projects" / slug, collections, meshes, body="HUM_F", material="PP_Export", joints=joints)
