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
- Partial body coverage and parent fallback behavior require in-game checks.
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

## Dorothy shorts v4, 1.0.0.7, deployed 2026-11-19

On 1.0.0.6 the user said the shorts "still have an odd look" and pointed to
Skirbie's Dolphin Shorts as the model. They approved the v4 shorts on a preview copy
and asked for the vest and stockings to be fixed too, then a build. The method is in
outfit-art-workflow.md ("The shorts again (v4...)") and the skill's
`references/folds.md` §5. The boots are unchanged from 1.0.0.4.
- **Mesh:** the shorts are the 1.0.0.5 shell again (`MESH_FOLDS = False`), 8,168
  triangles, with 1.0.0.5's skin smoothing. The other pieces keep 1.0.0.6's mesh
  folds (vest armholes, gathered frill and corset lace, the welt's pull at the
  garter clip). 15 pieces, 54,388 triangles; 1.0.0.6 had 59,124, the 4,736 more
  being the shorts' fold mesh.
- **Textures:**
  - Shorts: soft compression folds 48 mm apart, drag folds fanning from the crotch,
    and wrinkles everywhere. Against the Dolphin's NM (`nm_bands.py`): front fold
    tilt 8.6° mean, 15.2° p90, 51% over 8°, heights −2.3 to +2.6 mm (Dolphin
    8.3°, 15.9°, 44%, −2.4 to +2.1); back 2.9° mean, 5.9° p90, −0.8 to +0.9 mm
    (Dolphin 3.2°, 6.5°, −0.65 to +0.76).
  - Stockings and vest: v3's creases with the same spacing, depth, bias and tone,
    now drawn from the two nearest curves. Fold-only tilt on the same texels:
    stockings 12.6° → 12.7°, vest 12.0° → 11.6°.
  - Height steps (`texlib.height_steps`) in the fold regions: one stray texel
    each. On the shorts it comes from the drag fan or the wrinkles, and on the
    stockings from a crease (1.0.0.6: 148). On the vest it's a seam's, there
    with every fold layer off (1.0.0.6: 788).
  - No undyed texels, no dye default clipped.
- **Export:** the GLB has 29,980 vertices. 0 folded UV triangles, and
  `check_garment` in the export scene reports no FAIL. The WARNs are the same
  kinds as 1.0.0.5 and 1.0.0.6: UV overlap (mirrored halves), 2,028 triangles
  wound against their side, edge length, 2,637 faces facing the body.
- **Build:** `outfit.py build projects/dorothy` succeeds.
  - BM, NM, PM and MSK are 4096×4096 with 13 mips: BM is BC3 sRGB, NM DXT5, PM and
    MSK DXT1.
  - The three root-template UUIDs are unchanged.
  - `Version64` decodes to 1.0.0.7.
  - The `outfit.json` files are unchanged.
  - 37 unit tests pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.7; the other 37 entries are
  kept (one more than at 1.0.0.6, added outside the deploy).
- **In game, 2026-11-19:** the user said "the shorts look good now" and found them
  "far more natural than before". The plain shell with Dolphin-style NM folds is
  proven on HUM_F. The stockings, the vest and motion weren't commented on.
- **Known from the pose checks:** the shorts' clipping is identical to 1.0.0.5's in
  every pose (the 1.0.0.6 fold mesh's extra crossings at the hip crease are gone).
- **Questions for the in-game test,** HUM_F:
  1. Do the shorts now read like soft cloth: broad folds from the crotch toward
     the hips, nothing like contour lines at the hip crease?
  2. Are the back's folds faint enough, and does the seat still look smooth?
  3. Any thin hard lines anywhere on the shorts, stockings or vest?
  4. Do the stocking knee creases and vest armhole creases look as they did in
     1.0.0.6, or fainter?
  5. Do the folds hold up in motion: no swimming or shimmer walking and running?

## Dorothy fold pass, 1.0.0.6, deployed 2026-11-19

On 1.0.0.5 the user said "the design is far too smooth" and asked for creases where
the body bends. They chose folds in both the geometry and the textures. The clothes
were rebuilt through stages 3–7, with the user approving each stage. The method is
in outfit-art-workflow.md ("Folds where the body bends", and "The fold pass" under
skinning), and in the skill's `references/folds.md`. The boots are unchanged from
1.0.0.4.
- **Mesh:**
  - shorts folds at the hip crease and under the seat
  - vest armhole folds
  - the frill and corset lace gathered in flutes
  - the stocking welt pulled up 10 mm at the garter clip, with the garter riding it

  15 pieces, 59,124 triangles, up from 54,388.
- **Textures:** NM creases on the shorts, stocking knit and vest. The fold zones'
  mean tilt is 14.5°, 13.5° and 14.4°, against about 15° on the vanilla pants and 3°
  before. The garter clip's pull shows as ridges in the knit and as stretched holes
  in the welt. The texture report is clean: no undyed texels and no dye default
  clipped. The default colours moved by less than 1%.
- **Export:** the GLB has 37,958 vertices with 16-bit indices. 0 folded UV
  triangles, and `check_garment` in the export scene reports no FAIL. The WARNs are
  the same kinds as 1.0.0.5:
  - UV overlap: the mirrored halves share UVs
  - 2,028 one-off triangles wound against their side
  - edge length
  - 2,637 faces facing the body
- **Build:** `outfit.py build projects/dorothy` succeeds.
  - BM, NM, PM and MSK are 4096×4096 with 13 mips: BM is BC3 sRGB, NM DXT5, PM and
    MSK DXT1.
  - The three root-template UUIDs are unchanged.
  - `Version64` decodes to 1.0.0.6.
  - The `outfit.json` files are unchanged.
  - 37 unit tests pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.6; the other 36 entries are kept.
- **Known from the pose checks, accepted by the user:**
  - Sit, crouch and kneel cross more at the front hip crease than 1.0.0.5: sit
    260 → 442 self-crossings, 3.7 → 4.6 mm deep.
  - In sit and crouch the garter straps come within 0.4 mm of the body more often.
  - The fly placket crosses 5 times in leg-back and leg-side.
- **Questions for the in-game test,** HUM_F:
  1. Do the creases read at normal camera distance: the hip crease, under the seat,
     behind the knees and round the vest's armholes? Are they still too faint, or
     now too strong?
  2. Do they hold up in motion, with no swimming, stretching or shimmer when
     walking and running?
  3. Sitting and crouching: does the body or the garter strap show through the
     shorts' front hip crease more than in 1.0.0.5?
  4. Do the frill and corset lace read as gathered, and does the welt peak at the
     garter clip with pull lines below it?
  5. In close-ups, do the denim weave, stitching and embroidery still read over
     the folds?

## Dorothy clothes v2 textured (stages 6–9), 1.0.0.5, deployed 2026-11-18

The clothes were remodelled, skinned, unwrapped and textured to the references
(`projects/dorothy-outfit/review/stage1-redo-plan.md`; outfit-art-workflow.md,
"Dorothy clothes UVs" and "Dorothy clothes textures"). The boots are unchanged from
1.0.0.4.
- **Export:** 15 pieces, 54,388 triangles. The GLB has 35,738 vertices with 16-bit
  indices. 0 folded UV triangles, and `check_garment` in the export scene reports no
  FAIL. The WARNs are expected:
  - UV overlap: the mirrored halves share UVs
  - 2,032 one-off triangles wound against their side
  - edge length
  - 2,633 faces facing the body, as in the stage-3 piece checks
- **Build:** `outfit.py build projects/dorothy` succeeds. The clothes' BM, NM, PM and
  MSK are 4096×4096 with 13 mips: BM is BC3 sRGB with alpha, NM is DXT5, PM and MSK
  are DXT1. The material is `CHAR_BASE_AlphaTest_2S`, binds `MSKColor`, and holds
  five dye defaults: `Cloth_Primary` (denim), `Cloth_Secondary` (whites),
  `Accent_Color` (ribbons and embroidery), `Leather_Primary` (belt) and
  `Metal_Primary` (hardware). The three root-template UUIDs are unchanged.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.5; the other 36 entries are kept.
- **Questions for the in-game test,** HUM_F:
  1. Are the clothes visible when worn, with no black, stretched or smeared patches,
     and the two halves matching at the centre seams?
  2. Do the lace eyelets, the scalloped edges and the stocking welt show as real
     holes? Is anything cut out that shouldn't be, or does anything that should be
     clear show as a solid sheet?
  3. Are the default colours blue denim, warm white, a brown belt, silver hardware
     and blue ribbons with darker blue embroidery?
  4. Does each of the five channels change on its own when dyed? Does the embroidery
     follow Accent_Color?
  5. Fit while walking, running, sitting and in combat, and the knees and shins
     hidden under the stockings.
  6. Is the detail (denim weave, stitching, embroidery, lace) still visible at
     normal camera distance?
- **In-game result (2026-11-18):** the user checked 1.0.0.5 in game and reported
  "everything looks pretty good", naming no problems. The six questions were not
  answered one by one. So this confirms, at the user's level of inspection:
  - the 4096 clothes set renders on HUM_F
  - the cut-out material, with alpha from this repo's BM
  - the default colours
  - the overall fit

  Not confirmed one by one: each dye channel changing on its own (above all
  `Accent_Color` on the embroidery), the cut-off threshold on soft alpha edges, and
  close-ups in a dialogue camera.

## Dorothy boots textured (stage 6), 1.0.0.4, deployed 2026-11-18

The boots now have real UVs (stage 5) and one 4096 texture set (stage 6), as
described in outfit-art-workflow.md ("Dorothy boots textures").
- **Export:** 40,801 triangles, unchanged. There are 0 UV triangles wound against
  their boot, and `check_garment` in the export scene reports no FAIL. The WARNs
  are expected:
  - UV overlap: the right boot shares the left boot's UVs
  - edge length
  - vertices inside the masked feet
  - the turned-in collar facing the body
- **Build:** `outfit.py build dorothy` succeeds. The boots' BM, NM, PM and MSK are
  4096×4096 with 13 mips:
  - BM: BC3 sRGB
  - NM: DXT5
  - PM and MSK: DXT1

  The material binds `MSKColor`, and its preset bank holds four dye defaults:
  `Leather_Primary` (upper, facings, lining), `Leather_Secondary` (sole, laces),
  `Leather_Tertiary` (sole stripe) and `Metal_Primary` (hardware).
- **Deploy:** the bundle was bumped to 1.0.0.4, rebuilt and deployed with BG3 closed.
  The installed pak's hash matches the build, and `modsettings.lsx` has one Dorothy
  entry at 1.0.0.4. The clothes are unchanged.
- **Questions for the in-game test,** HUM_F:
  1. Do the boots show the leather grain, stitching, rope bead, stripe and lug
     texture, with no black, stretched or smeared patches on either boot?
  2. Is the default colour brown leather, a darker sole and laces, a grey stripe and
     brass hardware?
  3. Does each of the four channels change on its own when dyed?
  4. Does the leather look polished or wet?
  5. Is the detail still visible at normal camera distance, not just close up?
- **Builder fix:** the cut-out check sampled the colour under clear alpha at a fixed
  stride. At 4096 that stride lands on the same 16 columns in every row, so it missed
  the boots' 160 px clear block and crashed. It now hops between clear texels; there
  is a unit test.
- **Not yet seen in game:**
  - 4096 textures from this repo
  - any MSK channel other than `Cloth_Secondary`
  - whether the dye defaults reproduce the review colours
  - how the glossy leather (mean roughness 0.33) reads under the game's lighting
  - dye swaps on the leather and metal channels
- **In-game result (2026-11-18):** the user said "the boots look great" and named no
  problems. That shows the 4096 set rendering, and the default colours and leather
  read acceptably to the user. The questions weren't answered one by one, and dye
  swaps per channel remain unchecked.

## Dorothy photo-matched boots, 1.0.0.3, deployed 2026-11-17

The boots were rebuilt to a combat-boot photo
(`projects/dorothy-boots/art/source/reference/combat-boot-style.webp`):
- a lugged platform sole with a welt band
- hooks on the top two rows
- side and heel straps, rivets and a pull tab

They were skinned and exported as one mesh with placeholder art: one flat colour per
piece, with no UVs or textures yet. The clothes are unchanged from 1.0.0.2.
- **Mesh:** 40,801 triangles. `check_garment` in the export scene reports no FAIL.
  The WARNs are placeholder UVs, edge length, vertices inside the masked feet, and the
  turned-in collar facing the body.
- **Blender pose tests,** 17 poses: no boot point is inside, or crosses, the visible
  leg or the stocking. The upper and the lace facings or heel strap cross at the
  instep crease and behind the ankle in deep ankle bends (outfit-art-workflow.md,
  "A platform boot shifts every height").
- **Build:** the pak has both items' visual, material and texture banks. Module
  version 1.0.0.3.
- **Questions for the in-game test,** HUM_F:
  1. Is the boot visible, at the right height, with the foot fully hidden?
  2. Does the stocking cuff stay inside the shaft, with no skin gap between the
     stocking and the collar when walking, running, sitting and in combat?
  3. Are the facings and heel strap clean in walk and run? The pose tests flag them
     only in deep bends.
  4. Does the open arch under the platform show anything it shouldn't?
- **User report, 2026-11-18:** "those boots look fantastic in game". No problems
  reported. The four questions above weren't answered one by one.

## Dorothy mask test, 2026-11-16

**Result:** the stocking foot shows under the Dorothy boots, so `Pants` did not
hide the G = 20 vertices. The likely cause is the shader:
- Vanilla trousers that boots hide use VertCut shaders. `HUM_F_ARM_Barbarian_A_Pants`
  uses `CHAR_BASE_AlphaTest_2S_VertCut_VT`.
- 88 of the 95 HUM_F Body visuals with `SupportsVertexColorMask` True (counting
  those whose material is in the armour bank) use a VertCut shader.
- Dorothy's clothes use `CHAR_BASE_AlphaTest_2S`, which isn't one.
- The only VertCut shaders without virtual textures are `CHAR_BASE_VertCut` and
  `CHAR_BASE_SSS_VertCut`, both one-sided and without cut-out alpha.

Questions 2–4 below have no report yet.

**Fix, built as 1.0.0.2 on 2026-11-17 (not yet deployed or seen in game):** the
stockings are footless, and the boots keep their block heel and open arch. This
follows the Phantom of Ruins boots (third-party-mod-study.md): legwear ends inside
the boot's shaft, so nothing worn is under the boot and nothing needs hiding.
- The stocking's tube ends at z 0.088 with a 12 mm ankle cuff and a rolled lower
  edge. That is 7 mm below the lowest shins vertex, inside the boots' shaft.
- The clothes mask the underwear set, `knees` and `shins`. The feet show without
  boots. The boots mask `feet` only. No mesh carries COLOR_0, and the clothes no
  longer set `SupportsVertexColorMask`.
- Pose tests, boots on: no boot point is inside the bare leg or the stocking, and
  nothing crosses either, in 18 poses. Clothes alone: the cuff's fold stays at
  least 2.4 mm below the hidden shins' edge along the shin in every pose, so no gap
  opens. In ankle bends of 20° or more, the foot touches the roll's underside and
  the turned-in lip, never the outer wall.
- Superseded on the way, neither deployed: a wedge sole like Serenity's built from
  ground to insole line, and before that a fill closing the arch under the block
  heel. Both enclosed the stocking foot. The user didn't want the separate heel to
  look filled, then chose the footless stocking and the block heel instead.

Deployed the `Dorothy` bundle 1.0.0.1 to test hiding garments with vertex
colours before UVs and textures. The art is a placeholder. `tools/export_dorothy.py`
squeezes each piece's UVs into its own flat-coloured tile and writes flat BM/NM/PM
maps. Both items use `CHAR_BASE_AlphaTest_2S`.

- **Clothes (`DorothyOutfit`):**
  - `SupportsVertexColorMask` True, through the new `vertex_color_mask` field in
    `art/material.json`.
  - COLOR_0 is black, except on the stocking vertices below z 0.117, which carry
    G = 20, the code vanilla trousers use under boots.
  - Masks the underwear set, `knees`, `shins` and `feet`.
- **Boots (`DorothyBoots`):** mask `feet` and `Pants`.
- **Checked before deploying:**
  - The built visual banks carry these flags and slots.
  - Divine's read-back of the clothes GR2 has COLOR_0 with 2,002 vertices at
    G = 20, the rest black and alpha 1.
- **Questions for the in-game test:**
  1. Does `Pants` hide G = 20 vertices with this non-VertCut, two-sided cut-out
     shader? With the Dorothy boots on, the stocking foot below the collar should
     vanish, so nothing pokes through the open shank or the heel.
  2. Does the same happen under vanilla boots, which also mask `Pants`?
  3. Without boots, does the whole stocking foot show?
  4. Are the body's knees, shins and feet and the underwear hidden under the
     clothes, with the bare thigh band and midriff still showing?
