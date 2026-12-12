# What six well-made outfit mods do

Studied on 2026-11-15. The user supplied six third-party outfit paks in `temp/`.
They were extracted, converted to LSX and glTF, and measured locally under
`reference/game/mods*/`, which Git ignores. None of their files, textures or meshes
are in this repository; this page records only observations and numbers.

These are facts about shipped files, not in-game tests by this repo. Where a mod
differs from this builder, the difference is noted below. None of those differences
has been tried here yet.

| Mod | Author | Items | Bodies with fitted meshes |
| --- | --- | --- | --- |
| Cursed Apron | Char | body (with and without pants), shoes | HUM_F |
| Maid Dress | Char | dress, skirt, gloves, shoes, choker | HUM_F |
| Ribbon Requiem | Char | body, plus a dyeable variant | HUM_F |
| Witching Hour | Char | body, hat, shoes | HUM_F |
| Eternal Queen Set (`qmdrss`) | Skirbie | dress, boots, gloves, headwear, hammer, in armour and camp versions | HUM_F/M/FS/MS, GTY_F/M, TIF_F/M/FS/MS, ELF_M/MS |
| Tifa Bunny Bustier | Ninu | bustier, boots, gloves, head | HUM_F |

All six were made with the Larian Toolkit:
- one resource per LSX file, named by UUID
- banks under `Public/<Module>/Content/[PAK]_<Module>/`, the placement this repo adopted after the invisible-Neon fix
- an `.xml` sidecar beside each GR2

## Body coverage

- **Root templates copy the parent's whole race map.** Each mod template's
  `Equipment > Visuals` repeats the parent template's map and replaces only the
  races it fitted. Its `ParentRace` entries are copied too.
  - Example: the Cursed Apron body's map equals vanilla `ARM_Bard_A`
    (`da345d08-2186-4e4a-857c-3fd6a104cec6`) for all 16 races listed. The one
    exception is Human Female, which points at the mod's own visual.
- **Vanilla does the same.** `ARM_Bard_A` carries its own full 16-race map rather
  than relying on its parent `ARM_Leather`, which lists 14 races.
- **What isn't listed.** Neither lists elves, half-elves or tieflings, which reach
  human visuals through `DefaultParent` in EquipmentRaces. Half-orcs point at the
  strong-human visuals.
- **This builder lists only the fitted bodies.** `generate.py:root_template` writes
  no entries for the others. Whether the game then falls back to the parent's map
  for those races is still unverified (see `validation.md`).
- **One topology for every body.** qmdrss gives each piece the same vertex and
  triangle counts on HUM_F, HUM_M, HUM_MS and GTY_F/M. One garment was refitted to
  each body with its UVs intact, so every body shares one texture set.

## Visual structure

- **Several meshes per visual.** One GR2 holds several meshes, each its own
  `Objects` entry with its own material:
  - Apron "with pants": body and pants
  - Witching Hour body: body and pants
  - every shoe: the shoe and a skin piece
  - qmdrss: 5–9 pieces per body
- **Single LOD.** The Char mods and qmdrss ship LOD0 only, with LOD distance 0. Tifa
  adds LOD1 and LOD2 visuals that are identical copies of LOD0.
- **One UV channel** on every mesh.
- **Skin pieces.**
  - Footwear masks `feet`, `shins` and `knees`, then draws its own trimmed lower
    legs (`HUM_F_NKD_Body_A_Dummy_Legs_Mesh`, 1,922 vertices). That piece uses the
    vanilla HUM_F skin material `5e46e917-0c94-44ae-a41e-96428aa5ea32`.
  - The trim means no skin exists under the boot to poke through.
  - Larian does the same: `HUM_F_ARM_BarbarianMagical_B_Gloves` has a
    `_Wrists_Mesh` piece with that material.
  - qmdrss draws body pieces with the matching vanilla skin material for each body.
  - Skin pieces have black `COLOR_0`.
  - These pieces are cut from Larian's body mesh. In this repo such a piece could
    only be generated at build time from the local extract, never committed.
- **Mask slots seen.**
  - body: `Pants`, `Sleeves`, `Dragonborn Attachments`, `Underwear_Bra`,
    `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf`,
    `Nipple Covers`
  - footwear: `feet`, `shins`, `knees`
  - gloves: `hands`, `wrists`, `lowerarm`, `Sleeves`
  - Tifa: `upperarm`
- **Torso masking differs.** The Char body garments do not mask `Torso` or
  `Thighs`, so the body stays under the cloth. qmdrss masks `Torso`, `Thighs`,
  `decolletage_01/02` and `Shoulders`, and draws its own body piece instead.
- **`SupportsVertexColorMask`.** Visuals that list masks set it to `True`. This
  builder writes `False` unless `art/material.json` sets `vertex_color_mask`.
  Vanilla HUM_F footwear is split (19 True, 22 False, all listing masks), so the
  flag seems to concern the visual's own COLOR_0 codes, not its masks. Untested
  in game.

## Mesh size

Triangle counts are from glTF read back from each GR2. Triangles, unlike vertices,
don't change when the GR2 splits vertices at UV seams.

| Piece | Triangles |
| --- | --- |
| Cursed Apron body / pants | 5,492 / 978 |
| Cursed Apron boots / skin piece | 6,614 / 3,390 |
| Witching Hour body / pants / hat / shoes | 7,638 / 7,317 / 8,588 / 3,234 |
| Queen dress, all HUM_F pieces | about 43,600, of which the belt alone is 18,046 |
| Queen heels | 10,968 |
| Tifa bustier pieces | 192–3,588 each |
| Ribbon Requiem body | 131,766 (an outlier) |
| Phantom of Ruins camp-body item (body 38,124 + belt 30,556 + panties 288) | 68,968 |
| Phantom of Ruins boots | 61,544 |
| Vanilla HUM_F naked body, for scale | 16,068 (its LOD1: 8,032) |
| This repo: Dorothy boots | 40,801 |
| This repo: Neon leotard | 21,918 |
| This repo: Neon leggings and sneakers | 41,414 |
| This repo: Primal Furs top and skirt | 46,194 |

The Char pieces use 3,000–9,000 triangles each and get their detail from the
normal map. qmdrss spends its triangles on silhouette and trim, such as the
belt.

**Phantom's camp item** (`OBSC_Phantom_of_Ruins_Camp`, `ARM_Camp_Body`,
`VanityBody`, read 2026-11-18). Its root template lists three HUM_F visuals: the
body, the belt and the panties. Each visual splits into meshes of at most 16,560
triangles (Phantom's body and belt have five each).

**Vertices in one mesh.** Ribbon Requiem's body is a single mesh with 79,574
vertices on 32-bit indices, read back from its GR2. So the game accepts one
skinned mesh above 65,535 vertices. This repo's builder exports each item as one
mesh. Dorothy's boots have 32,374 vertices after UV splits for 40,801 triangles
(0.79 a triangle), on 16-bit indices. Divine writes 32-bit indices from a glTF
above 65,535 vertices: a 110,664-vertex, 166,326-triangle test mesh came back from
its GR2 unchanged (index type 5125, 0.0 mm difference; tested 2026-11-24). No item
of ours above 65,535 vertices has been in game yet.

## Skin weights

- **Body pieces** use up to 4 influences per vertex.
- **Rigid pieces** use one influence per vertex:
  - shoes: two bones
  - hats and circlets: one bone

  So heels, brims and circlets move without bending.

## Materials and shaders

- **Shaders.**
  - All Char materials use `CHAR_BASE_AlphaTest_2S_Dither` (MaterialType 13), even
    for opaque cloth.
  - qmdrss uses `CHAR_BASE_AlphaTest`, with MaterialType 4 on the circlet. Its
    hammer uses `CHAR_BASE_GM_SSS` with a glow map and `GlowMultiplier` 30.
  - Tifa uses `CHAR_BASE_AlphaTest_2S_VertCut_VT` with virtual textures.
  - **MaterialType is not tied to the shader.** In vanilla `HumanArmor` and
    `Materials` banks it varies (4, 13, 22, 30–48) on the same shader. The builder
    writes 4, which vanilla also uses and which rendered on Neon.
  - None uses plain `CHAR_BASE`. The two-sided variants presumably avoid holes
    where the camera sees inside a skirt, sleeve or collar. That is unconfirmed;
    see the art workflow's see-through materials section.
- **Parameters.** The Toolkit writes every shader parameter. Colour parameters
  (`Cloth_*`, `Leather_*`, `Metal_*`, `Accent_Color`, group "02 Colour") are
  `Enabled=False` in the material, because the template supplies them. Scalars:
  `DitherOffset` 1.1618, `Reflectance` 0.5, `Dirt` 0, `Blood` 0.
- **Shared texture sets.** Maid Dress's choker shares the dress's BM/NM/PM, and
  each of its six materials has its own MSK. One texture atlas can serve several
  pieces with different dye layouts.

## Dye presets

- **What the templates do.** Each template's `MaterialOverrides` has a
  `MaterialPresets` entry, `02 Colour`, with `ForcePresetValues=True`. It points at
  either a vanilla preset (Char) or the mod's own `MaterialPresetBank` (qmdrss,
  Tifa). Per-parameter overrides with `Custom=True` follow: `Color_01..03`, or
  `Cloth_*`/`Leather_*`/`Metal_*`/`Custom_*`.
- **This builder** writes its own preset with `ForcePresetValues=False`. Neon's
  default colours still showed in game.

## Textures

Measured on mip 0, decoded with texconv without colour-space conversion.

| Map | Format | Findings |
| --- | --- | --- |
| BM | BC1 (DXT1); the bank declares sRGB | **Greyscale**: mean saturation 0.01–0.02. Char cloth's median stored value is 186–189 (about 0.73); the Queen dress's is about 90. Cut-outs use BC1's 1-bit alpha, which stores clear texels as black. |
| NM | BC3 (DXT5), full resolution | R = 0, G = Y, A = X, B = Z. Z rebuilt from A and G correlates with blue at 0.97–0.98. That is this repo's `bg3-ag` layout with DirectX green. |
| PM | BC1, often half the BM's size (1024 beside a 2048 BM) | R (metal) is 0 on cloth and 255 on metal parts: about 10% of Maid Dress, about half of the Queen dress. G (roughness) means 0.49–0.51 on Char cloth with a spread of 0.01–0.06 (0.15 on Maid Dress, which includes metal parts), and 0.31 on the Queen dress. B is about 1.0. Ribbon Requiem is an outlier: R is about 0.69 everywhere. |
| MSK | BC1, full resolution | **Every texel is in a dye region**; none is black. The regions use 2–4 colours from (1, 0, 0), (1, 0.5, 0), (0.5, 0, 1) and (0, 1, 0.5). Tifa also uses (1, 0.73, 0) and (0, 0.73, 1). Which parameter each colour selects is in the art workflow's [dye mask table](outfit-art-workflow.md#dye-masks), read from the vanilla shader. Tifa's two values lie between cones. |

- **Sizes.** Body textures are 2048. Accessories are 1024 or 512.
- **Bank sizes.** Toolkit texture banks declare `Width`/`Height` as one eighth of
  the real size, so the engine evidently doesn't rely on those values.

## Cloth physics (qmdrss)

- **Flag.** The simulated meshes and the body piece carry the `Cloth` flag.
- **Paint.** `COLOR_0` red is the cloth weight: 0 is pinned, 255 hangs free, and
  it is graded in between. The dress's two cloth meshes (`Body.Dress.Inner` and
  `Body.Dress.Outer`, 3,103 and 3,478 vertices) each have 636 vertices between 0
  and 255, in 90 distinct values. The weight ramps down the skirt from 0 at about
  1.0 m to 255 at about 0.6 m (HUM_F and GTY_F files, read from Divine's glTF on
  2026-11-19). Non-cloth meshes are white.
- **Proxies.** The GR2 appends a proxy copy of each simulated mesh, named
  `<mesh>_1` and carrying no metadata.
- **Mapping.** `ClothProxyMapping` entries read `<gr2>.<mesh>.<index>`, where the
  index points at those proxies. The universal-modder field note's `..N` form
  disagrees with this.

## Icons and items

- **Icons.** Every mod ships custom icons:
  - `Mods/<Mod>/GUI/Assets/Tooltips/ItemIcons` and
    `ControllerUIIcons/items_png`, with `AssetsLowRes` variants
  - a 512 BC3 atlas at `Public/<Mod>/Assets/Textures/Icons/`
  - its `Public/<Mod>/GUI/<atlas>.lsx` (`IconUVList`, `TextureAtlasInfo`)
  - `Mods/<Mod>/GUI/metadata.lsf`

  This builder reuses the parent's icon.
- **Char items** use combat-armour stats parents and Legendary or VeryRare rarity:
  - `ARM_Bard`
  - `ARM_Robe_Body_Sorcerer`
  - `ARM_Leather_Body_Druid`
  - `ARM_Boots_Leather`
  - `ARM_Hat_Wizard_D`
  - `ARM_Cloak`, used for a choker
  - `ARM_Gloves_Leather`
- **qmdrss** ships armour and camp (`_Vanity_Body_Generic_Rich`) versions of the
  same look. It also sets its own dropped-item `VisualTemplate` and
  `PhysicsTemplate`, and equip and unequip sounds.

## A heeled shoe: Luminiari Alee Serenity

Studied on 2026-11-15 from a pak the user supplied, extracted under
`reference/game/mods/Luminiari_Alee_Serenity/`. The meshes were converted with Divine
to Collada. glTF export refuses them with "UVs 3, Color maps 1", because they carry
three UV channels.

- **Items.** A dress, shoes and a bolero, plus "Full" set items that list every
  piece. Bodies: HUM_F, HUM_FS and two tiefling races. The tieflings get their own
  legs pieces.
- **Several visuals per race.** For HUM_F, the shoes' root template lists four
  visual resources in `Equipment > Visuals`. Each is its own GR2 holding one mesh
  with one material. Together with several `Objects` in one visual (above), that
  makes two ways to ship a multi-piece item.
- **The HUM_F shoe pieces:**

  | Piece | Triangles | Material | Notes |
  | --- | --- | --- | --- |
  | Shoes | 18,010 | shoe | Platform wedge, sole at z −0.004. The underside stays on the ground (−0.3 to +0.6 cm) from the toe to the heel's front, with no open arch |
  | Feet | 824 | shoe | An ankle-sock layer over the foot |
  | Legs (`HUM_F_Heels_Platform`) | 3,390 | vanilla skin `5e46e917-…` | Masks `feet`, `shins` and `knees`. Spans z 0.06–0.543, where the knee region tops out at 0.542. `COLOR_0` black |
  | Stockings | 5,936 | stockings | z 0.216–0.818, ending inside the shoe |

- **Heel pose.**
  - The skeleton is the vanilla rest skeleton; the ankle doesn't move.
  - The foot is rotated down about the ankle, so the heel sits about 12 cm up
    (lowest point 0.119 at the back) and the ball at 1.3 cm.
  - The lower calf and Achilles are slimmer than vanilla. Near the knee the shape
    matches vanilla, so the seam doesn't show.
- **Weights.**
  - The legs, feet and shoes are bound to `Knee_L` and `Knee_R` only, with one
    influence per vertex. The foot can't flex at the ankle or toes.
  - The stockings use the hip, hip-twist and knee bones.
- **Item split.** The stockings and the legs ship with the shoes. The dress alone
  shows bare vanilla legs.
- **Masks.** Every visual sets `SupportsVertexColorMask` False. Their meshes have
  white `COLOR_0`, except the black skin piece.
- **Why a skin piece.** The shoe is open, so the posed foot shows. A closed boot
  hides the foot, so it needs no posed foot. It can hide the flat foot with masks
  instead: the body with `feet`, a garment with `Pants` (see the art workflow's hide
  regions).

## Heels on a reshaped leg: Queen's Garments

Studied on 2026-11-25 and 2026-11-26 from Skirbie's "Queen's Garments" (`EQLngerie`, installed), extracted to the ignored
`reference/game/mods/eqlngerie` and `reference/game/mods-dae/eqlngerie`.

- **One leg for many heels.** `HUM_F_NKD_Feet_Heels` (3,392 triangles, vanilla skin material `5e46e917`, every vertex on
  `Knee_L` or `Knee_R` alone) is listed beside the Cyber Bunny, Seductress, Crimson Wings and Bifrost footwear. Pillar,
  Scarlet, Primrose and Loveless carry their own. All mask `feet`, `shins` and `knees`. Tieflings get a copy on their
  own skin material (`b3b205a0`).
- **The leg** [measured]: the heel's skin 8.0–8.6 cm over the ball; the slimmest point moves up from z 0.13 to 0.22–0.24
  (Loveless 0.17); the calf above it slims (z 0.28: vanilla 91 × 105 mm, the shared piece 66 × 84, Scarlet 63 × 81,
  Loveless 87 × 101); from about z 0.40 up it is the vanilla leg.
- **The foot** [measured, in the Sock Hop shoe's drawn frame]: the shin's front runs on almost plumb into the top of the
  foot (within 1 cm from z 0.29 down to 0.06), with no step at the ankle; the toes turn forward at the ground and end
  5 cm behind the vanilla foot's. Primrose's pump runs about 7 cm of toe box past them, so the vamp covers a toe box, not
  the toes' shape, and ends at +109 mm, 37 mm short of the bare flat foot.
- Sugewa's `HUM_F_CLT_SUGEWA_Heel` (`reference/game/mods/AYU_BDO_Sugewa`) is another posed foot to compare.
- Evidence: ignored `temp/poodle/heels.py`, `heel_refs.py`, `foot_profile.py`; developer handbook 2026-11-25 and 2026-11-26.

## A lace-up boot: Phantom of Ruins

Studied on 2026-11-17 from a pak the user supplied (`obsc_phantom_of_ruins`, by
Obscen1ty). It was extracted under `reference/game/mods/obsc_phantom_of_ruins/` and its
meshes converted under `reference/game/mods-gltf/`. Divine's glTF export refuses the
boots and the body (an accessor out of bounds), so those went to Collada. The banks
are in `[PAK]_Armor`, and the GR2s are in `Generated/Public/<Module>/Assets/`.

- **Items.**
  - The boots item (`ARM_Shoes`) lists two visuals for HUM_F:
    - the boots (`Footwear` slot)
    - footless pantyhose (`Body` slot)

    TIF_F gets its own pantyhose with the same boots.
  - A `_v2` boots item lists the boots alone.
  - A "Fishnets" item in the hat slot (`ARM_Hat`) lists only the pantyhose.
  - Camp copies of the boots set `Slot` `VanityBoots`.
- **The pantyhose has no foot.** It runs from z 1.116 down to 0.197 and ends inside
  the boot shaft, which reaches 0.271: a 7 cm overlap. Nothing worn sits under the
  boot below that, so no garment has to be hidden.
- **The boots** are one visual with five meshes and five materials:
  - `CHAR_BASE_AlphaTest_2S` or `_2S_Dither`, `SupportsVertexColorMask` True, mask
    `feet` only.
  - None of the meshes carries `COLOR_0`. There is one UV channel.
  - Triangles: 3,040 + 15,584 + 10,272 + 16,560 + 16,088 = 61,544.
  - A chunky lug-sole platform. The underside is 1–9 mm off the ground from heel to
    toe, with no open arch.
  - A closed footbed shows inside the shaft. No skin piece.
  - **Textures** (DDS headers, read 2026-11-18): each of the five materials has its
    own BM, NM, PM and MSK, all 2048 × 2048. That is five full 2048 sets for one pair
    of boots. NM is DXT5. BM, PM and MSK are mostly DXT1, with DXT5 on material 3.
    The mod's body, belt and pantyhose materials also use 2048 throughout.
  - **Roughness** (PM G on non-metal texels, read 2026-11-20): the black leather
    materials 2 and 4 average 0.35 (p10–p90 0.27–0.41), material 1 0.49, and
    materials 3 and 5 0.76–0.77. Its belt materials are 0.49–0.59. Vanilla
    leather is far rougher (0.885 on a Drow torn-leather PM), so Phantom's boots
    are deliberately glossy.
- **Weights.** Every boot vertex has one influence, `Knee_L` or `Knee_R`, as in
  Serenity, so the boot doesn't flex at the ankle or toes. The pantyhose uses the
  root, hip, hip-twist and knee bones, with up to 4 influences.
- **Why it works without hiding garments.** The body's flat foot is masked
  (`feet`), and the legwear stops above the feet region. Under the boot there is
  nothing for a `Pants` mask to hide.

## Soft cloth folds: Skirbie's Dolphin Shorts

Studied on 2026-11-19 from a pak the user supplied (`slgerie`, "Skirbie's Comfy
Clothie / Underwear", by Skirbie, who also made `qmdrss`). The user picked its
"Camisole + Dolphin Shorts" as the model for how creases and texturing should look,
after Dorothy 1.0.0.6's shorts looked odd in game. It was extracted under
`reference/game/mods/slgerie/`, and the HUM_F mesh was converted under
`reference/game/mods-gltf/slgerie/`. The comparison renders are there too: neutral
grey, same lights and cameras.

- **Item.** `CAMP_SLG_Dolphin_No_BT1` lists one HUM_F visual,
  `HUM_F_Lingerie_Pack_No_BT1_SLG_Dolphin`, with two meshes and two materials:
  `dolphin` (the shorts) and `camisole`. The other variants are "Custom BT1" and a
  "Premium" one for a modded body.
- **Material.** `CHAR_BASE_AlphaTest`, which is one-sided. It has BM, NM, PM and MSK,
  `SupportsVertexColorMask` False, and a dye default set on `Cloth_Primary`.
- **Mesh.** A plain shell with no folds modelled:
  - shorts 2,766 triangles and 1,845 vertices, camisole 4,314
  - edges 19 mm median (Dorothy's shorts: 6.8 mm, 12,904 triangles)
  - offset 7.1 mm median, p95 26 mm at the loose leg openings
- **Maps.** Small, with every crease in the NM:
  - BM, PM and MSK 1024×512 DXT1; NM 1024×1024 DXT5
  - 1,378 NM texels per metre (Dorothy: 4,561)
  - The BM is almost flat white for the dye. It carries only faint fold shading and
    a grey line round each panel.
- **What the folds are.** The NM reads like a sculpt or cloth-sim bake:
  - A few long, broad, soft drag folds sweep from the crotch up and out toward
    the hips, front and back.
  - Faint, long, uneven wrinkles cross the rest of every panel.
  - No evenly spaced lines and no sharp valleys.
- **Measured from the NM** with the skill's `scripts/nm_bands.py`. Heights are
  integrated from the normals, with the fabric weave (features under 3 mm) split off
  and shapes over 40 mm detrended.

  | | Front | Back | Waistband |
  |---|---|---|---|
  | Fold heights p5 to p95 | −2.4 to 2.1 mm | −0.7 to 0.8 mm | −1.0 to 0.5 mm |
  | Fold tilt (mean / p90) | 8.3° / 15.9° | 3.2° / 6.5° | 3.5° / 6.9° |
  | Share of folds over 8° | 44% | 5% | 6% |
  | Weave tilt | 5.8° | 5.7° | 6.0° |
  | Median fold wavelength | 48 mm | 31 mm | 35 mm |

  The same measure on Dorothy's shorts (`nm_bands.py`, masks of the left front
  and back from the texture bake, 4,561 texels/m):

  | Dorothy shorts | Front fold tilt (mean / p90 / over 8°) | Front heights | Back fold tilt | Back heights | Wavelength (front) |
  |---|---|---|---|---|---|
  | 1.0.0.5, no folds | 0.1° / 0.1° / 0% | ±0.05 mm | 0.2° | ±0.1 mm | — |
  | 1.0.0.6, 12 mm creases | 2.0° / 6.2° / 5% | −0.3 to 0.6 mm | 1.1° | −0.1 to 0.2 mm | 17 mm |
  | v4 (1.0.0.7) | 8.6° / 15.2° / 51% | −2.3 to 2.6 mm | 2.9° | −0.8 to 0.9 mm | 52 mm |

  1.0.0.6's 5.7° "weave" on the front was its sharp crease valleys; the denim
  twill alone is 2.8° (1.0.0.5), and v4's is 3.0°. The Dolphin's 5.8° is its
  knit.
- **Encoding offset.** Every region of the NM has the same mean offset, x +0.17 and
  y −0.11 (about 11°). It is likely a bake or tangent-space offset; don't copy it.

## Cloth ribbons: Deathstalker (Tasha's Cauldron Outfits)

Studied on 2026-11-19 from a pak the user supplied
(`tashascauldronoutfits_3102fb42-e7bp.pak`). The user named its "Deathstalker"
outfit as a model for ribbons that float free of the body and whip around, when
Dorothy's bow tails lay flat on the leg and arm. It was extracted under
`reference/game/mods/tashascauldron/`. The GR2 was converted to Collada under
`reference/game/mods-dae/tashascauldron/`; the glTF export failed, as it did for
Phantom. The renders are in `reference/game/mods-gltf/tashascauldron/`.

- **Item.** "Deathstalker" is root template `TW_B_Bhaalist` (V2 is
  `TW_B_Bhaalist2`). Its parent is `f369f4fa…` (`ARM_Camp_Body`), the same parent
  as Dorothy's clothes. It sets no `PhysicsTemplate` of its own, so it inherits the
  parent's `d419bed1-2abe-1577-887c-7efea449df0d`.
- **Visual.** One GR2 with 10 meshes, kitbashed from vanilla meshes (Bhaal armour,
  Orin's jewellery, a Mummy's laces, a plate belt), each with its own material.
  `SupportsVertexColorMask` is False, and the underwear set is masked.
- **Cloth flag.** Three meshes carry `DivModelType` `Cloth`: the waist cloth, the
  jewellery and the laces. The succubus underwear is `Rigid`, and the rest have no
  type. The DAE has no `LODDistance` on any mesh, so the cloth works at distance 0.
- **Mapping.** `ClothProxyMapping` has two `Object` entries, for the waist cloth and
  the laces. Each has only a `MapKey`, the mesh's own ObjectID
  (`Body_Bhaalist.MMY_HUM_F_ARM_Laces_D_Mesh.7`), with no value and no separate
  proxy mesh in the GR2. The jewellery is flagged but not mapped; its paint is all
  pinned anyway. qmdrss instead appends `<mesh>_1` proxies (above).
- **Paint.** `COLOR_0` red is 0 (pinned) or 1 (free), with nothing between, unlike
  qmdrss's graded skirt. On every other mesh it is 0, not white as on qmdrss.
- **The ribbons.** The laces mesh has 30 parts:
  - **Two long streamers**, 922 and 945 mm long and 55 and 49 mm wide. They are
    single-sided cards, 3 vertices across and 49 rows (about 19 mm apart), with 192
    and 176 triangles. In the rest pose they run straight out behind the body,
    level, from a wrap on the left upper arm and one at the right elbow. They are
    weighted to one bone each (`Shoulder_L_Twist_02`, `Elbow_R`). Only the root row
    is pinned; 92% of each streamer is free.
  - **Wraps** round the left upper arm, right elbow, right thigh and left knee: bands
    3–13 mm off the skin (median), all pinned.
  - **Short knot ends** at the elbow: rigid (all pinned, `Elbow_Twist_R`), and
    standing up to 57 mm off the arm.
- **The waist cloth** is a loincloth with a ragged hem: pinned at the waist, free
  over its lower 38%.

## Worn denim: Ayuro's Sugewa

Studied on 2026-11-20 from a pak the user supplied
(`AYU_BDO_Sugewa_47a3b95e-dcd5-49c8-a612-5e5f6d57107f.pak`, by Ayuro). The user
picked its jean shorts as the model for Dorothy's denim. It was extracted under
`reference/game/mods/AYU_BDO_Sugewa/`. The pants GR2s were converted to glb and
the content banks to LSX under `reference/game/mods/AYU_BDO_Sugewa-gltf/`, and the
maps to PNG under `reference/game/mods/study-png/`.
- **Provenance.** The outfit is ported from Black Desert Online: the shorts' BM
  has a "BLACK DESERT 2014" leather patch baked in, and the meshes are named
  `PVW_10_LB_0095`. Study it; don't ship any of it.
- **Mesh.** `HUM_F_CLT_SUGEWA_Pants`: the shorts `PVW_10_LB_0095` (1,877
  triangles, 0.213 m², z 0.915–1.134 m) on the `lb` maps, and `PVW_10_LB_0095_01`
  (711 triangles) on `lb_01`. `lb_01` is a separate set of frayed-thread cards for
  the cut-off hems: white threads on black alpha.
- **Maps.**
  - `lb` BM 3072², NM 1024², PM and MSK 1024².
  - The shorts have 4,818 BM texels per metre (3072 × √(UV area ÷ 3D area)) but
    only 1,606 in the NM. Dorothy's denim has 4,544 in both.
  - The BM is greyscale and bright (mean 0.92) for the dye. The NM is packed
    bg3-ag.
- **What the look is.** Quiet, bright cloth. The character is in the
  construction:
  - chunky pale topstitching, often doubled;
  - raised welts and puckered seam edges;
  - panels that puff between the seams;
  - roped hems, and frayed white edges at the cut-offs and pockets.
- **Measured** (`scripts/bm_bands.py` and `scripts/nm_bands.py`, mask from the
  shorts' UVs):
  - BM luminance spread relative to the mean, robust: weave (under 0.5 mm)
    2.0%, grain (0.5–2.5 mm) 0.8%, mottle (2.5–12 mm) 1.1%, wash (12–50 mm)
    1.2%. Mean 0.923, p5 0.842.
  - NM: mean tilt 17.4°; folds over 3 mm 9.4° mean (p90 19.3°, 47% over 8°);
    finer than 3 mm 10.7° (seam edges at its low NM density); heights −3.3 to
    2.7 mm (p5–p95); fold wavelength 37 mm.
  - Dorothy 1.0.0.13 for comparison: BM grain 2.1% (shorts) and 3.2% (vest), which
    read as felt; NM tilt 5.9° and 5.1°, folds 4.3° and 3.0°.
- **The seat and leg openings** (measured 2026-11-28 on the GR2 the game loads, `Generated/.../HUM_F_CLT_SUGEWA_Pants.GR2`,
  converted to `reference/game/mods/AYU_BDO_Sugewa-gltf/game/`, against our HUM_F body; renders in
  `reference/game/mods/AYU_BDO_Sugewa-gltf/renders/`). The user named it as the model for the Mosh Pit cutoffs' seat.
  - The shell hugs each cheek: 4-5 mm off at the crests at z 0.975-0.99, median 7.4 mm over the seat (p10 2.1,
    p90 15.2); the hip median is 8.9 mm. It dips about 10-12 mm into the cleft between the cheeks.
  - The back hem is one rising arc from the crotch to the hip, a cheeky cut that leaves the lower outer cheek bare:
    93.5 cm (h over the sole) at the centre, 94.6 at |x| 35 mm, 96.5 at 65-75, about 99 at 115, 100.7 at 175; the
    lowest point at the side is 99.6. Its edge turns in to the skin, and short dense white thread cards (`lb_01`) hang
    off it.
- **Used for** Dorothy 1.0.0.14's worn denim, rebuilt in our own maps
  (`docs/validation.md`; the skill's `references/texturing.md`, "Denim that reads
  as worn"). Fraying was left out: Dorothy's hems are finished with lace, and the
  vest's edges are bound.

## Skin-tight, shiny cloth: Shadowheart's camp clothes (vanilla)

The user named them on 2026-11-22 as the material model for the Aerobics leotard. For Body Type 1 they are
two visuals [measured]:
- **Top:** `HUM_F_CLT_Camp_Shar_Body`, 2,846 triangles, `CHAR_BASE_VT`. It masks only `Underwear_Bra` and
  `Nipple Covers`.
- **Leggings:** `HUM_F_ARM_Robe_Shar_Pants_A`, 1,616 triangles, `CHAR_BASE_VertCut_VT`. They mask `Thighs`,
  `knees`, `shins` and the underwear set.

Both are leather-look cloth on the leather dye channels, each with a 1024 virtual-texture set (875 texels/m
on the leggings, about 1,490 on the top).
- **Gloss.** The leggings' main region (`Leather_Secondary`, 69% of texels) has roughness 0.57 ± 0.02. The
  top's main leather (`Leather_Primary`) is 0.46 ± 0.07, on a near-black default dye, and a dark colour
  shows highlights more.
- **Folds** (`nm_bands.py`, 3 mm band): leggings front 3.9° mean, 6.9° at p90, heights ±1.5 mm, 72 mm apart;
  back 4.0° / 9.0°, −2.3 to +2.1 mm, 88 mm apart. That's about half the Dolphin Shorts' front (8.3° /
  15.9°). The weave band holds a 4.8° leather grain. The top reads 8.7° mean, but its NM carries panel seams
  and welts, so it isn't a clean fold number.
- **Fit.** The leggings sit 2.9 mm off the skin (median) at the hips and seat and 5 mm on the thighs and
  shins, with the body masked under them. The top bridges the spine groove about 13 mm.
- Evidence: renders in `reference/game/vanilla/shadowheart-camp/review/` (local); the extraction is in
  `docs/outfit-art-workflow.md` §4, "A vanilla garment's virtual textures". Her leg folds are a target for
  legs, not for a torso (the skill's `references/folds.md` §1).

## Torso wrinkles

Measured on 2026-11-22, after the Aerobics leotard's abdomen showed lumps in game. The skill's
`scripts/nm_region.py` picks the faces in a HUM_F body region on each mod's own mesh, rasterises their UVs
into a mask at the NM's size and runs `nm_bands.py` on it (folds are features wider than 3 mm). The regions are
fixed HUM_F heights [mine]: upper abdomen 1.225–1.31 m, lower abdomen 1.06–1.18, back 1.225–1.36, bust 1.33–1.42.
Meshes were converted from each pak's GR2s. Maid Dress, Phantom of Ruins' body and Serenity's dress failed to
convert to glTF (unsupported vertex formats), so they're missing.

| Item | Region | Fold tilt mean / p90 | Heights p5–p95 | Wavelength |
|---|---|---|---|---|
| SLGerie camisole (satin, hangs 9–21 mm off) | upper abdomen, lower abdomen, back | 1.4–2.1° / 3.3–3.9° | ±0.15–0.3 mm | 22–27 mm |
| Witching Hour body | bust / back | 1.7° / 3.6° | −0.4..+0.2 / −0.7..+0.3 mm | 25 / 33 mm |
| Shadowheart camp top (vanilla) | upper abdomen / back / bust | 4.3° / 6.6° / 5.9° | up to ±1.7 mm | 31 mm |
| Tifa Bunny Bustier | upper abdomen / back | 13.6° / 8.6° | −1.7..+1.4 mm | 31–40 mm |
| Aerobics 1.0.0.1 (lumps in game) | upper abdomen / lower abdomen | 2.0° / 5.0° (p90 8.1°) | −0.4..+0.8 / −1.8..+0.9 mm | 55 / 59 mm |
| Aerobics 1.0.0.2 | upper abdomen / lower abdomen | 0.5° / 1.3° | ±0.15 / −0.7..+0.2 mm | 45 / 42 mm |

- **What the numbers hold.** Shadowheart's top and Tifa's bustier carry seams, stitch rows, trims and
  boning in these regions, so their tilts are construction, not wrinkles (the previews show it). Where a
  mod's torso cloth is open and plain (the camisole, Witching Hour's bust) it is nearly flat: under ±0.3 mm,
  with any texture in the weave band (the camisole's satin weave is 26°).
- **What made 1.0.0.1 lumpy** wasn't its tilt alone (the upper abdomen's 2.0° is near the camisole's). It was
  the shape: broad horizontal bands 55–60 mm apart, a spacing like the body's own contours. Under roughness
  0.45 they read as abs or rolls. The lower abdomen added the drag fan (−1.8 mm).
- Evidence: `projects/aerobics/review/torso-wrinkles-mods.png` (2 px/mm previews); per-region JSON in
  `reference/game/workbench/build-wrinkle-study/` (local)

## Close-fitting cloth over the belly: mesh density

Measured on 2026-11-22, after Aerobics 1.0.0.3 showed soft blobs below the belt in game. Each mesh's own vertex
normals were rasterised front-on over HUM_F's lower abdomen, with no maps. The box is |x| < 60 mm, 1.06–1.18 m,
the wrinkle study's heights [mine]. "Ripple" is the angle between the shading normal smoothed at 3 mm and at 15 mm.
That band covers shading changes from fingertip to palm size, the size of the blobs [mine].

| Mesh | Vertices in the box | Edge (median) | Off the skin | Ripple median / p95 |
|---|---|---|---|---|
| HUM_F body, smooth normals | 25 | 28 mm | — | 0.89° / 1.8° |
| HUM_F body, flat facets | 25 | 28 mm | — | 2.13° / 5.8° |
| Cursed Apron body | 40 | 27 mm | 8.3 mm | 0.75° / 2.6° |
| Dolphin Shorts (waistband; covers 36% of the box) | 29 | 15 mm | 3.2 mm | 1.09° / 2.1° |
| Vanilla Adventurer body (p95 includes its crotch seam) | 36 | 24 mm | 4.8 mm | 1.13° / 4.2° |
| Vanilla Shar pants (waist; covers 51%) | 19 | 27 mm | 1.5 mm | 1.44° / 3.0° |
| Aerobics 1.0.0.3 | 262 | 8 mm | 3.0 mm | 1.70° / 4.0° |
| Aerobics belly-envelope trial (unsaved) | 258 | 8 mm | 4.2 mm | 0.62° / 1.9° |

- **Others get smoothness from density.** Close-fitting cloth in the mods and in vanilla has about the body's own
  density over the belly: 19–40 vertices in the box, with edges of 15–27 mm. A triangle that size can't follow
  anything smaller than itself. It shades as a smooth surface whatever the faceted body under it does.
- **None copies the body's mesh.** Their vertices sit about 9 mm (along the skin) from the nearest body vertex.
  Their vertex normals are their own geometric normals (median ≤ 1.2° apart), not transferred ones.
- **The leotard is ten times denser** in the same box, and it held a fixed 3 mm off the faceted body. So it traced
  the facets: twice the bare body's ripple, near the flat-faceted body. Resting it on a smooth envelope
  (`belly_fit`) takes it below the bare body. It keeps the density that the crotch, nipples and armholes need.
- **Left out:** the qmdrss belt (26 mm off, part of a dress), Witching Hour (21 mm off), Tifa (boning), the
  Primrose garter (straps and edges in the box) and Ribbon Requiem (bandage strips). Their ripple is construction.
- Evidence: `projects/aerobics/review/belly-vs-mods.png`. The top row is mesh normals only, under one light. The
  bottom row is the wireframe.

## A loincloth that swings: Pillar (Queen's Garments)

The user named the Pillar Bikini as the nearest example for the Mulhorandi Priestess wrap skirt: note how it moves, do
not copy it. `HUM_F_Queen_Lingerie_Pillar_Body_Queen` [measured with `tools/dump_gr2.ps1`, 2026-11-30]:
- Two hanging panels, front and back, each 15 cm wide (x ±0.075), from y 1.10 to 0.48. Both hips are open, so the legs
  pass either side of the cloth and never push it.
- The cloth (`Body.Skirt.Fabric`, 4,220 triangles) is its own proxy: the proxy mesh is the same mesh.
- Paint: held (0) above y 1.00, graded 0 to 1 over about 25 cm, free below; 882 of 2,286 vertices lie between.
- The belt is a separate rigid mesh; a brief is worn under the cloth.
- Cloth values: `AnimDriveSpringForce` 25, damping force 0, `Damping` 0.02, stretch limit 1.2, compression 0.8, no wind,
  no self collision, no collider set of its own. Material `CHAR_BASE_AlphaTest`.
- What it gave us: the paint and the drive carried over to a skirt that wraps a thigh, and passed in game. What did
  not carry over: Pillar's strip is too narrow to show the thigh passing it in a crouch; a wrap does show it.
- Evidence: `reference/game/mods-lsx/eqlngerie/` and the GR2 in `reference/game/mods/eqlngerie` (ignored).

## A fuller body with its outfit: Pillar Queen (Queen's Garments)

Read on 2026-12-10 for Might Maiden from the ignored LSX extract.
- `CAMP_EQL_Pillar_Queen` equips a Queen garment and the `HUM_F_Queen_Lingerie_Queen_v2_Body` visual
  (`0764d34a-783d-4872-8a15-894a16b099d5`). That visual draws two skin meshes of its own and masks the vanilla torso,
  thighs, décolletage and shoulders. `CAMP_EQL_Pillar` is a separate item with the base garment visual.
- Modokawa Queen's body slices [measured] show a fuller bust, seat and thighs, near-vanilla at the knee and neck.
- Evidence: `reference/game/mods-lsx/eqlngerie/Public/EQLngerie_7b25c953-f727-cab3-38eb-edad099baf4b/RootTemplates/`,
  templates `80d5b818-1f97-45ca-ae69-df0fb7520204.lsx` and `9926804a-26d5-448e-a110-756a2f9123bd.lsx`;
  `projects/might-maiden/reference/pack/objects.md` (handbook 2026-12-10, "EQLngerie equips the fuller Pillar shape").

## Simulated drapes in four Queen's Garments outfits, and a kitbashed Larian dress

Read on 2026-12-10 for the Gladiatrix drapes (rest-pose renders and files, not seen in game).
- The Nightsong Dress's meshes are named `OLD_HUM_F_ARM_Nightsong_A_*`. The base game ships that garment as
  `HUM_F_ARM_Nightsong_A_Body_OLD.GR2` (Models, `Shared/.../Humans/Resources`), one 55,826-triangle mesh on the
  vanilla HUM_F body. `_OLD` and `SharedDev` names do not show in a search for the item's name, so read a mod's mesh
  names when looking for the Larian garment it was cut from.
- Each of the four outfits' simulated pieces is a drawn mesh plus a coarser proxy, or a duplicate at 0 mm.
  AnimDrive springs are 25-30, apart from Chic's fitted skirt at 225 with damping 75. None turns area wind on.
- Evidence: `projects/gladiatrix/reference/pack/objects.md`; renders in
  `reference/game/mods-gltf/eqlngerie-1207/review/` (ignored) (handbook 2026-12-10, "A mod's mesh names can lead to
  the Larian garment it was cut from").

## The parts catalogue

Since 2026-12-11 `reference/game/catalog/` (ignored) names the parts of nine studied mods (177 Body Type 1 visuals,
1,954 parts; Queen's Garments is 1,558 of them) and of Larian's garments (vanilla chunk 1, 413 parts), one
`construction.md` per visual. Search with `python tools/catalog/find.py "<word>"` (`--mod vanilla` for Larian's). The
patterns it shows are in `.claude/skills/bg3-outfit-blender/references/mod-patterns.md`. Rest-pose renders only.

## What this means for the builder

Already the same as these mods:
- `[PAK]_` bank placement
- a single LOD at distance 0
- one UV channel
- `bg3-ag` normals
- a BC1 MSK
- PM blue at 1.0
- a neutral BM under dyes

Differences, none tested here:
1. Only fitted bodies are written to the race map; the mods copy the parent's map.
2. One mesh and one material per visual. Multi-piece visuals and skin pieces need
   builder support.
3. `ForcePresetValues=False`, and `SupportsVertexColorMask=False`.
4. No custom icons, cloth or dropped-item visual. The Deathstalker shows the
   smallest cloth setup: a second mesh flagged `Cloth`, red paint, and a
   `ClothProxyMapping` entry naming that mesh. The physics template comes from
   `ARM_Camp_Body`.
5. BM is written as BC3 sRGB. That is larger than the mods' BC1, but it keeps
   colour under clear alpha.

## Thickness, bust and neck: five Queen's Garments dresses

Studied on 2026-12-04 for the Kunoichi top, from Skirbie's "Queen's Garments" (`EQLngerie`), extracted to the ignored
`reference/game/mods/eqlngerie` (glTF in `reference/game/mods-gltf/eqlngerie`, review sheets in its `review/`): Crimson
Wings (`HUM_F_Crimson_Wings_Body_Queen_02`), Crimson Monarch (`HUM_F_Modokawa_Dress_v6_Princess`), Eternal
(`HUM_F_Queen_Dress_BaseBody`), Secret Therapy (`HUM_F_Secret_Therapy_Body_Base`) and Tactical
(`HUM_F_Queen_Lingerie_Femme_22`, which ships its own body).

- **Thickness** [measured from the bust to the neck, z 1.30-1.60: the share of vertices with a back-facing vertex
  behind them]: Eternal 96% (an `Inner` mesh under 1 mm behind `Outer`), Crimson Monarch 69% (half of it under 1 mm),
  Tactical 58% (1-4 mm), Crimson Wings 35% (lined cups, median 3.0 mm; its straps are one sheet whose edges turn over
  about 1 mm), Secret Therapy 13% (its shader's two sides and its texture carry it); the Kunoichi 1.0.0.2 top 0%. Count
  over the region, not the whole mesh: skirts and edges inflate it (a first whole-mesh count gave 74%, 86%, 44%).
- **Bound edges are drawn too:** Crimson Wings' colour map runs a light rim along every edge, read as a rounded lip.
- **Bust** [slice at x 75 mm]: on the base-body dresses (Eternal, Secret Therapy, Tactical) the cloth lies 3-7 mm off
  the upper slope, passes over the apex and drops straight from it to the band under the bust; nothing tucks back
  under the breast. Crimson Wings and Crimson Monarch are cut for a larger bust (30-35 mm off the vanilla apex): read
  them for structure only.
- **Neck:** none takes a wide panel round the back of the neck. The panels narrow to a thin strap or cord (Eternal,
  Crimson Wings) or end in a separate collar that covers the join (Tactical's crossing straps into a high collar,
  Crimson Monarch's choker with rings, Secret Therapy's collar with a ribbon tie at the back).

## How Queen's Garments was made: a pattern tool, finished in Blender

Studied on 2026-12-04 at the user's question (did Skirbie use Marvelous Designer?), from the same extract.

- **Exporter** [read from each GR2's ArtToolInfo through LSLib]: 274 of the mod's GR2 records name the BG3 Blender
  addon's Collada exporter, 18 name no tool, and the one with FBX 7.5 is Larian's own Succubus underwear. So every
  garment left Blender; the file says nothing about what made the cloth before that.
- **Mesh signature** [`tools/mesh_signature.py`: the share of triangle corners within 5 deg of 90, within 10 deg of
  60, and the edge lengths' spread]: our own MD drape (triangle mesh) 0.05-0.07 right, 0.38-0.44 near 60, edge cv
  0.20; Larian's garments 0.06-0.18 right, 0.17-0.29 near 60; the Queen dresses and skirts 0.12-0.25 right, 0.12-0.30
  near 60. The angles alone tell quads from MD's default triangles, not one tool from another.
- **UVs** [`reference/game/mods-gltf/eqlngerie/review/uv-pattern-vs-md.png`]: the Eternal dress's outer layer and the
  Chic skirt are laid out as flat sewing-pattern pieces (front and back panels, a waistband as a long strip) covered by
  an even grid that runs with the grain. Larian's Bandit skirt is an unwrap: irregular islands of uneven triangles. A
  grid that follows a pattern piece's grain is what a pattern tool's quad output gives: MD's (or CLO's) quad mesh, or a
  Blender pattern add-on that sews and simulates flat grid panels. Which one is not readable from the files.
- **Kitbashing:** some meshes are Larian's (`HUM_F_ARM_Robe_Umberlee_*`, `OLD_HUM_F_ARM_Nightsong_*`, a dining knife
  as an accessory); others are named in a scheme of its own (`Body.Skirt.Front.CL`, `.BD`, `Cloak.Fur.LG`).
- **For us** [mine, untried]: MD can export a quad mesh instead of its triangles; a grain-aligned quad grid would give
  cleaner UVs and cleaner thickening than the triangle drape the Kunoichi top uses.
