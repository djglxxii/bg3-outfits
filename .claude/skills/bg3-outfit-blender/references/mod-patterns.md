# Patterns from well-made outfit mods

The evidence is in `docs/third-party-mod-study.md`: six Toolkit-built paks the user rates highly,
measured on 2026-11-15. This file turns those findings into practice. Part 1 works with today's
builder. Part 2 needs builder work first: don't promise it, but use it when planning.

Parts of it have since been tested in game here, and those lines say so. Treat the rest as the
starting choice, and record the in-game result in `docs/validation.md`.

## Contents

1. Within the current pipeline
2. Needs builder work
3. Don't copy

## 1. Within the current pipeline

### Plan

- **Dyes cover the whole garment.** In every mod studied, each MSK texel belongs to a dye region,
  and none is left black (undyed). Plan a channel for every part, including trims and stitching,
  unless the user wants a part to keep a fixed colour.
- **Two garments in one item.** A top offered alone and with its jacket is two items; the combined one carries both
  meshes, each on its own maps, with `layer_suffix` (`docs/windows-workflow.md`). One item has one default per dye
  channel, so the second garment is drawn in the first's colours. The shared maps are packed once per item (68 MB to
  108 MB on Hello Owlie); sharing a texture across a bundle's projects isn't supported yet.
- **Shader choice.** The best mods use a two-sided alpha-test shader even for opaque cloth. A skirt,
  sleeve, collar or hood whose inside the camera can see should use `CHAR_BASE_AlphaTest_2S` in
  `art/material.json`, which the builder already supports. Then keep BM alpha solid wherever
  the cloth is opaque. Single-sided `CHAR_BASE` suits only closed, skin-tight garments. A mesh that holds
  its own lining a few millimetres inside is the exception: it stays one-sided (`cloth.md` §5).
- **Bodies.** A garment for several bodies works best as one topology, refitted to each body with
  its UVs intact. That is how qmdrss fits 12 bodies. One shared `art/textures/BM.png` (and NM, PM,
  MSK) then serves every body. This repo's method for it is `other-bodies.md` (Derethee, Body Type 1
  to 2).
- **A hanging panel between the legs never meets them.** Queen's Garments' Pillar loincloth is two 15 cm panels, front
  and back, with both hips open, simulated as its own proxy: held above y 1.00, graded to free over 25 cm, spring 25,
  no colliders of its own. A wrap that covers a thigh can use the same paint and drive, but the thigh will pass it in
  a crouch (`docs/third-party-mod-study.md`, "A loincloth that swings: Pillar"; `cloth.md` §1).
- **Cloth has two faces.** Four of five Queen's Garments dresses give the bodice a layer behind it (an inner mesh under
  1 mm behind, lined cups, edges turned over about 1 mm); the fifth leaves it to a two-sided shader and the texture.
  Over the bust the cloth runs close on the upper slope and drops straight from the apex; at the neck the panels narrow
  to a strap or end in a collar (`docs/third-party-mod-study.md`, "Thickness, bust and neck"; `modelling.md`, "Cloth
  has two faces").

- **What Larian does at the bust, armhole and neck, measured across 291 garments:** the torso hidden and a flatter,
  bridged chest; cloth clear of the armpit with a dropped sleeve seam; the body's weights; coats as one layer
  (`close-fitting.md` §2 and §4, `skinning.md`, "Sleeved tops", `modelling.md`, "One garment over another").
- **A catalogue of the game's own garments by wearer:** FearTaylor's Camp Clothes ships templates for vanilla NPC
  outfits under the NPCs' names. Search it for an example or a garment to cut from
  (`modelling.md`, "Finding a game garment by the item's name").
- **One camp outfit can equip a different body shape with its garment:** EQLngerie's `CAMP_EQL_Pillar_Queen` equips a
  body visual that draws its own skin meshes and masks the vanilla torso, thighs and shoulders (handbook 2026-12-10,
  Game data; still open there with the Might Maiden work).
- **Look the part up before building it.** `reference/game/catalog/` (ignored) names the parts of nine studied mods
  and of Larian's own garments, one `construction.md` per visual; `python tools/catalog/find.py "<word>"` makes a
  contact sheet (`--mod vanilla` for Larian's), and `python tools/catalog/pull.py "<visual>#<n>"` lifts a part into
  a `.blend` to study or, for Larian's own, to cut from. Rest-pose renders and measured mesh data only, nothing seen in game.
  What they show, as starting points (handbook 2026-12-11, "The parts catalogue covers all nine studied mods"):

  | Part | Search | How it is built |
  |---|---|---|
  | Knot, bow | `"knot"`, `"bow"` | A knot block with the loops pushed into it, creases in the normal map. The one modelled woven knot is a frog closure's button (Crimson Wings, about 1,550 triangles a half) |
  | Tailoring | `"waistcoat"`, `"collar"` | Under-collar, collar fall and lapels as separate folded layers (Scarlet) |
  | Pleats | `"pleat"` | Modelled units, not a texture (Duskraven: 12 knife pleats of about 1,200 triangles each; Maid Skirt) |
  | Fur | `"fur"` | About ten layered alpha-cut sheets (Regal, 6,400 triangles) or hair cards (Artoria, 50,300) |
  | Draped, ruched skirt | `"cowl"`, `"ruch"`, `"gown"` | One sheet, simulated with a same-size or reduced proxy; firm setting AnimDrive spring 225, soft 25 (Skirbie) |
  | Chain | `"chain"` | Flat alpha strips in most; modelled links in Scarlet and Modokawa |

  Known gaps: the search matches parts of words and stops at 24 hits; there are no per-height off-skin figures; visuals
  fitted to a fuller bust measure wrongly near the bust.
- **How Larian builds clothes** (vanilla chunk 1: 50 jackets, shirts, dresses, trousers; handbook 2026-12-12, "Larian's
  own clothes in the parts catalogue"; rest-pose renders and measured data, not seen in game):
  - A shirt is 2,800 to 9,400 triangles, a long coat about 10,000.
  - Body panels are single sheets, doubled only at collars, plackets, cuff facings and ruffles.
  - Folds are in the normal map; only silhouette, gathers and puffs are modelled.
  - Most clothes are skinned with no simulation. A simulated skirt runs on a 400 to 800 triangle proxy, AnimDrive
    spring 25 to 125, StretchLimit 1.2.
  - Lacing is separate cord tubes with a tied bow, or only in the maps. No trouser fly is modelled.
  - Under a corset the shirt's midriff is deleted; small fill plates close the neck hole over the hidden torso.

### Model

- **Triangles.** Char's pieces use 3,000–9,000 triangles each: Apron body 5.5k, Witching
  Hour body 7.6k, hat 8.6k, shoes 3.2k. The qmdrss dress uses about 44k in total, including an
  18k belt. Phantom's camp-body item uses 68,968 (body, belt and panties), and its boots 61,544.
  Ribbon Requiem's body is one mesh of 79,574 vertices. These are what the mods do, not caps
  (SKILL.md stage 1). More triangles don't make plain cloth read better.
  The normal map does. Spend geometry on the silhouette, hems, folds that change the outline and
  hard trim. Bake fine wrinkles, seams and weave into NM. `check_garment.py` reports `vertices`
  and `triangles` among its metrics.
- **Big folds in the mesh, fine ones in the normal map.** Every studied maker models the large folds of skinned cloth,
  which gets none from simulation (ruffle tiers, a circle skirt's waves, bow loops, puffed sleeves, crumpled strings),
  and puts everything fine in the normal map (creases on bows and knots, ruching, rib knit, seams, stitching, boning,
  pockets). Their relief follows the form under it, as a bake from a sculpt or a drape would [mine, inferred from
  rest-pose renders, not seen in game]. Ours painted over a render passed on a hanging jacket and read as melted wax on
  skin-tight pieces in game; for a tight piece the route to try is a finer MD drape baked to the game mesh's normal
  map, with the image model kept for grain and wear [mine, not tested] (handbook 2026-12-11, "Where other makers put
  folds and creases").
- **What Larian's own garments show** (100 garments read at rest, vanilla catalogue chunk 2): no trousers are
  simulated; a skirt's cloth proxy is 560 to 1,080 triangles, a third to a half of the drawn mesh; corset eyelets,
  boning and often the lower lacing are painted, and each modelled crossing is its own short tube with its ends buried
  in the edge; bows are round cord tubes with a modelled knot wrap, or doubled flat tape; ruffles are cascade strips
  with modelled flutes; Dammon's pouch hangs on separate loops. Pleats to study in the mods: CHAR Maid's broad box
  pleats, Duskraven's knife folds with under-folds (both study only). Search by part:
  `python tools/catalog/find.py "<word>" --mod vanilla`.
- **Body under the cloth.** The Char body garments don't mask `Torso` or `Thighs`, so the body
  stays drawn under them. That works only when the cloth clears the skin in every pose, so keep
  the 4–7 mm offset. Mask a region only when the garment fully covers it and its pose tests show
  skin coming through.

### Skin

- **Rigid parts get one influence.** Studied shoes use one influence per vertex across two bones,
  and hats and circlets one bone. Body-transferred weights blend several bones, which bends
  things that should stay stiff: a heel, a sole, a hat brim, a circlet, a buckle, a breastplate
  plate. Bind them rigidly: recipe in `blender-recipes.md` §2a. One influence is per vertex: a whole mesh
  on one bone hangs at the rest pose (`skinning.md`, "Rigid items"). Typical bones:

  | Part | Bone |
  |---|---|
  | Hat, circlet, hood brim | `Head_M` |
  | Heel and sole | `Ankle_*` |
  | Toe cap | `Toes_*` |
  | Buckle or plate on the chest | `Chest_M` |
  | Buckle or plate on the belly | `Spine1_M` |

  A heel on a reshaped lower leg is the exception: Serenity and Queen's Garments bind shoe and leg to
  `Knee_*` alone, and the Sock Hop Mary Janes take their leg piece's 80% shin and 20% foot (`footwear.md` §4).

  Cloth around a rigid part still blends, so the seam between the two needs smoothing.

### Textures

- **BM is greyscale where dyes apply.** All the studied BMs are essentially grey, with saturation
  0.01–0.02, and the dyes supply every colour. Char's cloth sits around 0.73 stored (sRGB); the
  darker Queen dress around 0.35. Those are the DDS's values. Ours are written from a PNG the
  builder takes as linear, so a PNG value isn't the stored one: compare built DDS with DDS
  (`texturing.md` §3). Put shading, AO, wear and material detail in the grey values. Keep hue out.
- **NM and PM.** The NM layout matches this repo's `bg3-ag`: R 0, G = Y in DirectX convention,
  A = X, B = Z. PM blue stays at 1.0, and metal (R) is 0 on cloth and 1 on metal parts. Char's
  cloth roughness (G) averages about 0.5, with a spread of only 0.01–0.06. The repo's in-game
  finding that 0.44 looked wet on Neon spandex still stands. Use the art workflow's
  per-material values and vary them with the texture.
- **Sizes.** Body pieces are 2048. Hats, shoes and gloves are 1024, small trims 512. The mods
  often ship PM at half the BM's size. The builder converts each PNG at its own size, so
  smaller maps for accessories work.
- **Several pieces share one atlas.** Maid Dress packs the choker into the dress's texture
  set, giving each piece its own MSK. This repo joins parts into one mesh with one material
  anyway, so one atlas per item is the norm here.

## 2. Needs builder work

Each of these would change `bg3outfits/` (`generate.py`, `assets.py` or `material.py`) and needs a
unit test and an in-game check. Raise them with the user as options. Don't hand-edit `src/`: the
builder regenerates it.

| Pattern | What the mods do | What the builder would need |
|---|---|---|
| Race map for bodies you didn't fit | Copy the parent template's whole `Equipment > Visuals` map (and `ParentRace`), replacing only the fitted races | Built: the builder reads the parent's map from `reference/game/RootTemplates.lsx` and writes it with the fitted entries swapped (merged 2026-11-20). Working in game since Derethee 1.0.0.26: elf, tiefling and half-elf females wear the HUM_F mesh through `DefaultParent`, other bodies the vanilla camp clothes |
| Several meshes per item | One GR2, several meshes, each with its own material and texture set (body + pants, shoe + skin piece). Serenity instead lists several visual resources per race in the root template, each one GR2 with one mesh | Built 2026-11-19 for meshes sharing one material: one `Objects` entry each, `<gr2>.<mesh>.<index>`. Built 2026-11-24 for one second material, see-through glass, on the meshes named by `glass_suffix` (Y2K's lenses, working in game since 1.0.0.6). Built 2026-11-25 for bare skin on the body's own material (`skin_suffix`). Still needed: any other material and texture set per mesh, or one visual per piece listed per race |
| Distance versions (LODs) | Nearly all vanilla clothes: 1–4 further levels, most halving from 6–15 m. The studied mods ship none, or copies (§3) | Built 2026-11-25: the builder takes a mesh file with LOD meshes in the vanilla form, and `tools/make_lods.py` makes them (`docs/windows-workflow.md`, "Distance versions (LODs)"). Right in game on Y2K 1.0.0.20; whether the game switches levels on a mod's visual isn't proven |
| Hiding another garment under boots | Vanilla trousers paint `COLOR_0` G = 20 under the boot line and set `SupportsVertexColorMask` True; footwear masks `Pants` (art workflow, garment hide regions) | Built on 2026-11-16: `"vertex_color_mask": true` in `art/material.json`, plus an export with `COLOR_0` (`tools/export_dorothy.py`). The in-game result is in `docs/validation.md` (Dorothy mask test) |
| Skin pieces under footwear and gloves | Mask `feet`/`shins`/`knees` (or `hands`/`wrists`) and draw a trimmed copy of the vanilla limb with the vanilla skin material (HUM_F `5e46e917-0c94-44ae-a41e-96428aa5ea32`; Larian's `BarbarianMagical_B_Gloves` does the same) | Built 2026-11-25: meshes named by `skin_suffix` draw on the body's own skin material, cut at build time from the local extract (`docs/windows-workflow.md`, "skin_suffix"); a tiefling skin twin since 2026-11-27. Working in game: Sock Hop's lower legs (1.0.0.1), thigh (1.0.0.13) and tieflings' legs (1.0.0.34). Gloves untested |
| Forced dye preset | `MaterialPresets "02 Colour"` with `ForcePresetValues=True`, plus `Custom=True` overrides | A switch in `material.py:assign_preset`. Neon's colours show with `False` today |
| Custom inventory icons | Tooltip and controller icon DDS, a 512 BC3 atlas, `GUI/<atlas>.lsx`, `GUI/metadata.lsf` | Built 2026-11-20 from one PNG in `art/icon/`, in Bagception's layout with a 64 px sheet per item (a second cell for its container's icon, from `art/container-icon/`) and the `metadata.lsf` above (`docs/windows-workflow.md`, "Custom inventory icons"). Working in game since Derethee 1.0.0.26 |
| Cloth physics | `Cloth` flag, `COLOR_0` red as cloth weight (0 pinned, 255 free; qmdrss grades it down the skirt, the Deathstalker paints 0 or 255 only), `<mesh>_1` proxies and `ClothProxyMapping` `<gr2>.<mesh>.<index>` (qmdrss); or no proxy, the mapping naming the cloth mesh itself, the physics template inherited from `ARM_Camp_Body` (Deathstalker) | Built 2026-11-19 in the Deathstalker's form, swinging in game (Dorothy 1.0.0.8, `docs/validation.md`); `ClothParams` (`art/cloth.json`) and proxies with their `ClosestVertices` tables since 2026-11-25 (Sock Hop 1.0.0.1, 1.0.0.15; `cloth.md`). Own cloth colliders (`art/cloth_collider.json`) since Dorothy 1.0.0.10: the arm capsules work in game. The HUM_F body's leg capsules act on a mod's cloth too (1.0.0.11), so thigh-hugging parts ship skinned (1.0.0.12). None of the studied mods ships any colliders. The universal-modder note's mapping form disagrees with what qmdrss ships |
| Dropped-item look | Its own `VisualTemplate` and `PhysicsTemplate` (qmdrss) | The builder keeps the parent's folded-clothes visual on purpose (`generate.py:96`) |

## 3. Don't copy

- **LOD copies.** One mod ships LOD1/LOD2 identical to LOD0. That only costs memory. The others ship
  a single LOD at distance 0. Make real ones instead, as Larian does (§2).
- **Assets.** These mods' meshes, textures, icons and UUIDs belong to their authors. Learn the
  structure from `reference/game/mods*/` locally, and never copy their files, UUIDs or texture
  content into a project.
- **Combat stats on camp clothes.** The Char items are Legendary combat armour. That is their
  choice. `AGENTS.md` still rules here: no AC on camp clothes, and armour inherits a verified
  combat parent.
