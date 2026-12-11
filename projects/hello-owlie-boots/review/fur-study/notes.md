# Fur study: Larian fur trim vs the Hello Owlie boot cuff (read-only, 2026-12-11)

Sheets: `compare.png` (Larian colours) and `compare_white.png` (Larian fur tinted white). Top row 0.5 m frame, bottom row
3 m frame (centre 1 m crop), same camera distance and light, Cycles, alpha cut at 0.5. The vanilla look is my
approximation (colour LUT FUR_*_BM on UV1 x tint x (0.4+0.6*B depth), alpha from IDMsk A on UV0); the game's fur
shader was not run. Raw data and scripts: `reference/game/fur-study/` (git-ignored).

## Vanilla fur is cards plus an ordinary-texture material (the virtual-texture blocker does not apply)
Each fur-trimmed item has a separate `..._Fur_Mesh` object with its own material; only the base garment mesh is a VT.
Shaders (Materials.pak, `Public/Shared/Assets/Materials/Characters/`): `CHAR_ARM_Fur_HairShading.lsf` (ShadingModel 5),
`CHAR_Fur_IDmsk.lsf` (ShadingModel 2). Both: two-sided, BlendState 7, DepthState 5, discard on, world-position-offset on
(wind), 2 UV sets, vertex colour on. Textures are plain DDS, 0 VTs: IDMsk `FUR_Armor_A_MSKA.DDS` (1024, DXT5, id
09fa68f0-4124-9d90-be51-e61e3c7936ae) and colour `FUR_B/C/D_BM.DDS` (1024, DXT1; FUR_D_BM id
a2dc6dc8-16a8-c6d0-99e2-0cce34c72c2e) in `Generated/Public/Shared/Assets/Characters/_Models/_SharedAssets/SHARED_Fur/Resources/` (Textures.pak).

| Piece (visual) | Fur material (resource id) | Shader | Body | Notes |
|---|---|---|---|---|
| HUM_F/FS/M/MS_ARM_Barbarian_A Footwear, Gloves, Body (+ dwarf, gnome, halfling, githyanki, dragonborn) | FUR_Armor_B 1d1eeddc-0d0b-1934-4a6b-95c65cb71f2c | HairShading | all | IDMsk FUR_Armor_A_MSKA, colour FUR_D_BM, Color_01 0.54/0.33/0.23, Soupleness 0.05, DitherSoften 0.6-2.5, OpacityFresnelPower 3, Roughness_Base 0.5 (150 uses) |
| HUM_F_ARM_Hide_A_0/1/2 Body (collar, waist band: Fur_Top_Mesh) | FUR_Armor_B | HairShading | HUM | same |
| BarbarianMagical Footwear, Gloves, Headwear | FUR_Armor_C 166784f9-5edc-fe1b-43b6-a582af7fad84 | IDmsk | HUM, dwarf | colour FUR_C_BM, dark brown, UseOcclusion 0.8, Depth_Influence 1.3, Roughness_Base 0.5 |
| Hide_A_Gloves (HUM_F/FS/M/MS, DWR_M, GTY_M, HFL_M) | FUR 1225e722-c449-9057-76ea-c650c42cc97f | HairShading | HUM etc. | **Color_01/02/03 = 1,1,1 (white)**, FUR_C_BM |
| GTY_F/M_ARM_C Body, Gloves; Hide_A_Gloves on DWR_F, GNO_F, HFL_F, GTY_F | FUR_Armor_A 4a434040-5028-11c2-7a1c-31a50c45c90e | IDmsk | GTY, small races | cream Color_01 0.67/0.65/0.55, Roughness_Base 0.85 (GTY C meshes are under SharedDev: may be unused) |
| *_ARM_Cult_Absolute_Collar_C | FUR_Cult_Absolute_Tabard c20c49d8-f9de-714f-0341-b064dd5aa2c5 | HairShading | HUM | IDMsk = HAIR_Unkempt_Long_A_MSKA |
| HUM_F_CLT_Mizora_Cloak_A (fur collar, 30,230 tris) | HUM_F_CLT_Mizora_Cloak_Hair_A 59a20a96-f3ae-93fb-d922-e451914a8b4a | `CHAR_Hair.lsf` | HUM_F | HAIR_Wavy_Medium_A_MSKA (hair-card system, not the fur one) |

Source: bank files extracted from Shared.pak `[PAK]_*_Armor/Clothing/_merged.lsf` plus Materials.lsx / Textures.lsx (catalogue in `reference/game/fur-study/catalog.json`).

## How the fur is built (measured on the glb extracts)
The 2 best vanilla matches for a boot-top cuff: **Barbarian_A Footwear Fur_Mesh** (a ruff on a boot) and **Hide_A_0 Fur_Top_Mesh** (a collar: fur on a roll). Both use FUR_Armor_B.

| | Barbarian boot (both feet) | Hide_A_0 collar+band | Hide_A_Gloves cuff (both) | Ours: HO_BootFur | Ours: HO_PomPoms |
|---|---|---|---|---|---|
| Triangles (LOD0) | 6464 (LODs 3538/1735/772/312) | 7104 | 2208 | 9024 | 1780 |
| Construction | sprite cards, shingled drooping rows | same, collar ring | 12-16 tri cards | closed roll (2304) + backing (3584) + 2 offset shells (1592 + 1544) + fibre cards | core 784 + 2 shells |
| Cards (UV0-welded sprites) | 726 (548 x 4 tri, 178 x 24 tri), ~363 per boot | 559 (8-16 tri) | 164 | none as such: shells | none |
| Card size from UV (mm) | 34 wide x 50 tall (median) | 33 x 58 | 20 x 45 | n/a | n/a |
| Card area, median | 19 cm2 | 17 cm2 | 8.4 cm2 | n/a | n/a |
| Fur area / base area in the band | 13,280 / 3,208 cm2 = 4.1x | 10,385 / 4,376 = 2.4x | 1,358 / 1,243 = 1.1x | 6,246 cm2 total fur mesh, base not measured | |
| Stand-off from base (median, p90, max) | 11.3, 25, 55 mm | 9.9 mm | 5.7 mm | shells 3.8 and 7.5 mm from the roll, nothing beyond | shells 3.5 and 7.0 mm |
| Card tilt off the surface | median 25 deg | 41 deg | n/a | shells are parallel to the roll (0 deg) | |
| Layers a ray from the shaft axis crosses (mean, median, p90, max) | 8.8, 8, 18, 33 | collar ring sample unreliable (axis estimate) | not run | 5.7, 5, 8, 15 (2.3 / 2 / 4 / 9 on the shells alone) | |
| Orientation | strands hang (93% of +v points down), cards droop outward | same | | none: isotropic blobs and vertical streaks | |
| UV sets | UV0 atlas sprite, UV1 unique unwrap for colour (1.76 mm/texel) | UV1 0.17 mm/texel | UV1 0.39 mm/texel | one UV set | |
| Vertex colour | RGB 0, A 0.59-1.0 (106 values, uncorrelated with stand-off); use not determined (wind weight? unverified) | RGB and A vary (A 0.05-0.93) | A constant 1 | none | |
| Atlas | 14 tuft sprites in a 3x5/5/4 grid of 1024 (cells ~205-256 x 341 texels), 22 distinct rects used | 36-43 rects | 3 rects | 4096 BM, one swatch | |
| Alpha (clear / graded / solid), used texels | 63.7 / 15.9 / 20.4 % | n/a | 46.8 / 19.7 / 33.5 % | roll 0 / 0 / 100; shell A 20.5 / 0 / 79.5; shell B 60.3 / 0 / 39.7 | shells 21.2 / 0 / 78.8 and 61.1 / 0 / 38.9 |
| Opaque run (texels, mm) | 4 across (0.67 mm), 14 along (2.35 mm); 0.16 mm per texel | | | 7x7 texels = 2.5 mm (A), 3x3 = 1.1 mm (B); 0.36 mm per texel | |
| Base colour under clear texels | black in the atlas RGB; colour comes from a separate opaque BM on UV1 | | | RGB under clear is the visible colour | |
| Normal / roughness | no normal on HairShading; IDmsk shader has Fur_normalmap; roughness from scalars (0.5; 0.85 on Armor_A) plus the R/G channel influence | | | roll NM rms 0.149, shells 0.0055 (flat), PM roughness 0.96 | core NM rms 0.199 |
| Base surface under the fur | virtual-texture leather (boot) / hide with painted fur at the cuff (glove): no fur in the boot's VT, the cards cover it | | | the roll itself has the fur swatch texture, 100% solid | |

## What the numbers say about the foam
Your guess is partly right and partly wrong.
- Right: ours stand off only 3.8 and 7.5 mm (vanilla median 11-13 mm, up to 55 mm) and have no card layer, so there is nothing sticking out of the roll's silhouette. Vanilla's silhouette is a ragged fringe; ours is the smooth torus of the solid roll plus a hair of fuzz (the in-game photo shows exactly that).
- Wrong in kind: the count is not the issue. We have 9,000+ triangles of fur mesh, more than vanilla's per-boot ~3,200. The shape of the pile is what differs: vanilla alpha is thin anti-aliased strands (graded 16%, 0.67 mm wide, 2.35 mm tall runs at 0.16 mm/texel, hung downward in shingled rows); ours is binary alpha with hard-edged 1.1-2.5 mm blobs at 0.36 mm/texel, with no direction, so it reads as beads or a foam skin (`texture_windows_ours_vs_vanilla.png`).
- Also: ours is lit and shaded as one smooth surface (roll roughness 0.96, nothing hanging), vanilla darkens the roots and brightens the tips through the B depth channel.
- Not tested: a bumpy noise texture is not the cause by itself (the roll's NM is mild, rms 0.15); the visible foam is the coarse isotropic blob alpha.
- Caveat: the in-game photos (2026-12-06 19:25) predate the textures in the project now (21:15); I have not seen the current set in game.

## Feasibility
(a) Cut the vanilla cards and refit them round our cuff: possible for the geometry, with these costs. Our exporter keeps what is needed: a glb -> GR2 -> gltf round trip of the vanilla fur mesh retained TEXCOORD_0, TEXCOORD_1 and COLOR_0 (checked, `reference/game/fur-study/rt/`; `bg3outfits/assets.py` converts with `divine convert-model ... apply-basis-transforms`). The cards would have to be re-skinned to our boot bones (82 groups) and bent round our roll, a hand job. Textures: FUR_Armor_A_MSKA and FUR_*_BM are ordinary DDS with TextureBank resource IDs in Textures.pak (ids above), so they could be referenced by ID; their reuse is not a copy of Larian's pixels into our pak. I could not verify that a mod's material can reference a vanilla TextureBank ID in game: untested.
(b) Keep our mesh, copy their construction numbers (card ~34 x 50 mm, stand-off 10-25 mm, drooping shingled rows, tuft atlas of ~14 sprites with graded alpha and ~0.7 mm strands at ~0.16 mm per texel), draw our own atlas: possible with the existing `CHAR_BASE_AlphaTest_2S` material (BM/NM/PM, BlendState 7, discard on), no vertex colour or UV1 needed. White pile needs no separate colour LUT. Cost: real cards, so more triangles than the shells; the vanilla boot fur is ~3,200 tris per boot.
(c) Reference the vanilla fur MATERIAL by ID on a separate object: the builder already does this for skin: `bg3outfits/material.py` SKIN_MATERIALS and `bg3outfits/assets.py` `skin_objects()`/`add_objects` set `MaterialID` per object, pointing at a vanilla material. The same mechanism could point a "Fur" object at `FUR` (1225e722-c449-9057-76ea-c650c42cc97f, white Color_01/02/03, FUR_C_BM) or FUR_Armor_B. Needs: a per-object material override in outfit.json (a small builder change), a fur mesh with UV0 on the atlas and UV1, vertex colour, in cards (so (a)'s geometry work). Not tested: whether vanilla fur materials resolve from a mod's visual, whether dye parameters would reach it (it is not our material, so our dye channels would not apply: it would stay white, or vanilla-tinted), and how wind/Soupleness behaves on our skinning.

## Not determined
- The meaning of the fur vertex colour alpha (wind sway weight is my guess, not verified).
- The game's fur shader maths and cut-off (shaders compiled; I rendered an approximation).
- Anything in game: no mod material was tried.
- Ray-layer figures for the collar are unreliable; the boot figure is sound.
- GTY C fur items are under SharedDev (may not ship).
