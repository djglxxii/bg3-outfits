# Workspace validation

Validated on 2026-10-11 on this Windows machine. The game installation is Steam
app 1086940, build 25605617. This record describes workspace/toolchain checks,
not a finished outfit's appearance or gameplay.

## Passed

- `python outfit.py doctor --run`: Python 3.12.10; native Divine --help; texconv
  --help; portable Blender 4.5.14 with `io_scene_dos2de` enabled, native Divine
  path, BG3 game setting, X-flip off and GR2 enabled; game/profile discovery;
  local GustavX dependency read successfully.
- `python -m unittest tests.test_outfits -v`: 19 tests. Version packing, manifest
  validation, localization/escaping, camp/combat inheritance, root-template
  equipment shape, generated-directory ownership, profile preservation/idempotence,
  required pak files, source hashes, mesh requirements and texture fallback.
- `python tools/smoke_test.py`: disposable six-file data paks for all nine presets;
  original synthetic meshes exported as GLB and addon-driven GR2; skinned GR2
  conversion/readback; BM/NM/PM/MSK DDS conversion; all three banks compiled to LSF
  and read back successfully; complete 19-file mesh pak listing verified.
- `workshop-camp` and `workshop-armour`: generated, compiled, packed and listed.
  Each has the six required data files. These examples use vanilla parent visuals.
- HUM_F/HUM_M/HUM_FS/HUM_MS vanilla bodies extracted with size checks, converted
  to glTF and opened in Blender with skeleton metadata. Reference `.blend` scenes
  contain 82/82/80/82 bones respectively; lower LOD meshes are hidden.
- All nine preset parent template UUIDs exist in the local Shared root templates.
  Corresponding stats parents were confirmed in Shared's Armor.txt. Native
  `CHAR_BASE.lsf` and its texture parameter names were confirmed in Materials.pak.
- Blender archive checksum matches the official SHA256 manifest. Portable tool
  versions/commit and download hashes are pinned for recreation.

No starter pak was deployed, no game was launched or restarted, and the existing
Mods directory and modsettings.lsx were not modified.

## Remaining validation for authored outfits

- In-game appearance, equipment inheritance and runtime loading of generated
  banks have not been tested. Successful compilation is not an in-game test.
- The synthetic skin has two test bones; it proves conversion and packing, not
  correct binding to a BG3 body. Original fitted garments need actual transferred
  vanilla weights and in-game animation tests.
- Unfitted races now get the parent's full race map (see the 2026-11-15 record
  below), but that their vanilla look actually shows is untested in game.
  Camp-body race overrides can disable expected fallback for some races.
- Dye-mask channel behavior, cloth physics, vertex-color cutting, multiple
  materials, LOD authoring and custom inventory icon atlases are not implemented
  or validated by the simple one-mesh/one-material pipeline.
- Live deployment has been exercised for Neon campwear; see the record below.
- The reference extractor reads named base packages. It does not automatically
  overlay hotfix packages; recheck parents and references after relevant game updates.

The earlier Linux guide's open questions about unknown glove/head/cloak/combat
parents were resolved for the specific presets documented here. Other parents
still need individual verification.

## Neon campwear prototype, 2026-10-11

Original HUM_F leotard and leggings/sneakers meshes, UVs, transferred weights,
neutral texture sets and dye defaults are authored. Both item paks build and have
verified contents. Source Blender scenes exclude the vanilla body; previews and
the local workbench use it only as an ignored fitting reference. The expanded
unit suite passes 21 tests; the integration smoke check verifies dye presets,
exact body-mask strings, and AG-packed BC3 normal compression.

Synthetic pose results and remaining intersections are recorded in
`projects/neon-leotard/review/validation.json` and the project's README. The generic
"synthetic skin only" limitation above is now supplemented with actual HUM_F
weights and pose checks for these two originals. Runtime dye response, body
hiding and real BG3 animations have not been tested, and no paks were deployed.

## Neon campwear container and deployment, 2026-10-11

- Both mods retain their identities and are version 1.0.0.1. NeonLeotard declares
  NeonLeggings as a dependency; the companion is enabled before the bag owner.
- `TUT_Chest_Potions` merges one Neon Campwear Bag. Its backpack parent
  `0238abf9-d0c5-44c8-87fa-7a72f0826065` and `OBJ_Backpack` stats were verified
  against vanilla data. Its InventoryList references a custom treasure table
  with separate guaranteed subtables for the two items. The companion's loose
  chest delivery is disabled.
- 27 unit tests pass, including container generation/localization, dependency
  metadata, delivery suppression, source-hash invalidation and input validation.
  The real-tool smoke suite also passes.
- Both paks were rebuilt. NeonLeotard has 16 verified paths and NeonLeggings has
  14. The packed bag root was converted back to LSX, and its inventory pointer,
  Object stats and both guaranteed treasure entries were checked.
- Both paks were deployed to the configured Mods directory and enabled exactly
  once in Public's modsettings.lsx. Installed SHA256 hashes match the build outputs.
  All 58 unrelated paks and 15 existing enabled mod entries were preserved.
  `modsettings.lsx.pre-outfits` contains the pre-deployment profile.
- BG3 was closed during deployment. No game was launched or save loaded; runtime
  bag delivery, appearance, body masking and dye behavior still need a game check.

## Neon campwear invisible when worn, 2026-10-11

- In game, both items equipped but neither garment was drawn. Root templates,
  stats and the bag all loaded, so the pak itself was read.
- The GR2s, visual banks, materials and textures matched vanilla patterns.
  Inverse bind matrices matched `HUM_F_NKD_Body_A` within 7e-6, every vertex was
  fully weighted, and ObjectID/Template names matched the LSLib read-back.
  `CHAR_BASE.lsf` has the same compiled shader passes as `CHAR_BASE_VertCut_VT.lsf`.
- The one structural outlier was bank placement: `Content/<Item>_Visuals.lsf`
  rather than `Content/[PAK]_*/`. The generator now writes banks to
  `Content/[PAK]_<Module>/`, and the bundle merges member banks there too.
- 33 unit tests and the real-tool smoke suite pass. Bundle version 1.0.0.3 was
  rebuilt with unchanged module, template, visual, material and texture IDs.
  It still needs an in-game check that the garments now render.

## Neon campwear appearance pass, 2026-10-11 (paused)

After the `[PAK]_` fix, both garments appeared in game but looked like flat
colour, not fabric. The work below is unfinished; nothing from it has been
rebuilt or deployed. The installed pak is still 1.0.0.3, built from the original art.

### Causes found

- **Placeholder maps.** The original 1024 maps from `create_neon_campwear.py`
  carry almost no detail:
  - BM is near-uniform grey: leotard 214–235, leggings mostly 236.
  - The leggings NM is completely flat. The leotard's ribs are about 7 px apart
    with ±5% relief, so they disappear at game distance.
  - PM roughness is nearly constant.
- **Wrong normal-map conventions.** NM blue was written as 0 instead of the
  normal's Z. The pipeline also assumed Blender's OpenGL green, but BG3 uses
  DirectX green. The evidence for both:
  - Vanilla blue matches the Z rebuilt from X and Y with correlation 0.85 and a
    mean difference of 0.03.
  - A curl test on the vanilla map gives −0.66. Correlating against the shading
    baked into vanilla BM gives +0.28 for X and −0.30 for Y.
  - Vanilla and Neon GR2s read back with the same tangent-to-UV relationship:
    the glTF tangent runs along −V and the bitangent along +U.
- **UV defects.** Many parts shared single texels or 2-texel slivers, and the
  leotard's side strips overlapped the back panel. See
  [the art workflow](outfit-art-workflow.md#3-uv-unwrap).
- **Geometry defects.**

  | Garment | Inward-facing faces | Self-intersecting faces | Where |
  |---|---|---|---|
  | Leotard | 94 | 217 | Bust and underarm sides (the dark chest marks), gusset, seat cleft |
  | Leggings | 21 | 63 | Seat cleft |

  No vertex lies inside the body.
- **Sneaker geometry, not yet addressed:**
  - pointed loft toe and slab sole
  - collar ring and laces floating above the shoe
  - bare ankle between the hem and the shoe

### Done so far

[`tools/texture_neon_campwear.py`](../tools/texture_neon_campwear.py) was
written and run several times. It:

- relaxes folds, with garment edges sliding and the binding carried along
- bridges the cleavage, bust-to-collarbone and seat cleft against convex spans of
  the body
- re-unwraps without overlaps
- bakes position, normal, part, hem distance and AO at 2048
- writes rib knit, seams, binding stitches, twin-needle hems, folds and sneaker
  details in BG3 map conventions

The last complete run (12:53) gave these results:

- **Leggings:** zero fold defects; a matte jersey look with irregular creases;
  the seat cleft bridged.
- **Leotard:** the cleft is bridged and the chest is clean. However, the
  bust-to-collarbone span grabbed side-facing cloth and tore the waist sides open.
  The script now limits front spans to forward-facing cloth and the centre 5 cm,
  but no complete run has used that change.

### Current file state

- **Deployed pak** (`projects/neon-campwear/dist`, version 1.0.0.3): original art.
  Unaffected.
- **`neon-leggings/art/source/HUM_F.blend`:** restored original, with the original
  UVs and geometry.
- **`neon-leggings/art/mesh/HUM_F.glb` and `art/textures/*.png`:** from the 12:53
  run, with relaxed geometry, new UVs and 2048 maps. They are consistent with
  each other but not with the source blend.
- **`neon-leotard/art/source/HUM_F.blend` and `art/mesh/HUM_F.glb`:** from the
  interrupted 12:55 run: tagged, relaxed with the facing limit, and re-unwrapped.
- **`neon-leotard/art/textures/*.png`:** from the 12:53 run, made with a
  *different* unwrap. **The leotard's textures do not match its mesh.** Do not
  build until this is resolved.
- **`neon-leotard/review/*.png`:** renders from the 12:53 run, showing the torn
  leotard sides.
- **Pristine pre-pass copies** of both `art/` folders and the old review renders
  are in this session's scratchpad (`backup-art-before-texture`). That location is
  temporary.

### To resume

1. Restore both `art/` folders from the pristine copies. `tag_parts` needs the
   original Neon UVs on its first run; the leotard blend has already lost them.
2. Run `tools/bin/blender.cmd --background --python-exit-code 1 --python tools/texture_neon_campwear.py`.
3. Confirm zero fold defects on both garments, intact leotard sides, and clean
   review renders.
4. Re-check skinning against the vanilla bind pose.
5. Bump the bundle version, rebuild and deploy.

The sneakers still need remodelling, and dye swaps and MSK channels other than
`Cloth_Secondary` remain untested in game.

## Parent race map in generated root templates, 2026-11-15

Generated root templates for outfits with custom meshes now copy the parent's
complete `Equipment > Visuals` race map and its `ParentRace` entries. Before, they
listed only the fitted bodies. Toolkit mods and vanilla templates carry the full map,
so the old builder relied on an unverified per-race fallback to the parent. See
[the workflow](windows-workflow.md#race-map-in-the-generated-root-template).

- `python outfit.py reference --root-templates` is new. Its output was byte-identical
  to the existing `reference/game/RootTemplates.lsx`: 15,188 templates from
  Shared.pak's `_merged.lsf`.
- All nine preset parents resolve to their own map: 10–16 races, with HUM_F
  replaced and every other entry copied. SharedDev, Gustav, GustavDev, Honour and
  GustavX redefine none of them, and HotFix9/10 contain no root templates.
- 39 unit tests pass. A synthetic RootTemplates fixture covers four things:
  - order and multi-visual entries are kept, and only fitted entries change
  - the walk up `ParentTemplateId` finds the nearest map
  - appended races, and a fitted race's ParentRace redirect being dropped
  - a missing extract, missing parent, cycle, duplicate, malformed GUID or chain
    without a map each fails clearly, and `src/` is left untouched
- `python tools/smoke_test.py` passes. It now reads the packed root template back
  from compiled LSF: 14 races from `ARM_Camp_Body`, HUM_F/HUM_M replaced and four
  ParentRace entries kept.
- A source-only build of the Primal Furs bundle in a scratch worktree matches its
  previous output in every file except the outfit's root template. That template
  gained the 13 unfitted camp-body races and four ParentRace entries, and lost
  nothing: 157 lines added, none removed. Module, template, visual, material and
  texture UUIDs and localization handles are unchanged. Boots have no mesh yet and
  still inherit the parent whole.

Nothing was deployed and the game profile was not touched. Still to check in game:
an unfitted race wearing a HUM_F-only outfit should show the parent's vanilla look,
not nothing. Try a dwarf, a human male (HUM_M), and a githyanki in camp clothes,
whose ParentRace disables the human fallback.
