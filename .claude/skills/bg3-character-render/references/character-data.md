# Game character data for renders

Facts found while rendering Derethee's promo images (2026-11-20). The evidence is in the ignored
`reference/game/companion-promo/` and `reference/game/serelith/` folders and their `provenance.json`
files, and in `docs/developer-handbook.md`. Check a fact against the installed game before relying
on it after a patch.

## 1. Where a character's parts are

Read package indexes and extract with the repo's helpers (`bg3outfits.reference.index`, `extract`) and
convert with Divine (`bg3outfits.tools.divine`).

- **Banks** (Shared.pak), converted with `-a convert-resource -o lsx`. For Shadowheart and Karlach:
  `Origin Presets/[PAK]_<Name>`, the head bank (`Elves/Heads/[PAK]_ELF_F_Head_Shadowheart/`,
  `Tieflings/Heads/[PAK]_TIF_FS_Head_Karlach/`), `Characters/[PAK]_Hair/`, and the body bank
  (`HalfElves/[PAK]_Female_Body/`, `Tieflings/[PAK]_FemaleStrong_Body/`). The origin presets hold the
  material settings: skin, hair and eye colours, tattoo and makeup choices.
- **A companion who is not an origin** has no origin preset. Her colours are in her character visual in
  `Public/Shared/Content/[PAK]_CharacterVisuals` (`Elves_Female_Drow_Minthara_...`): three `MaterialPresetResource` ids
  (skin, hair, eyes), found in the `Character Editor Presets` banks, and the visual's own enabled parameters on top.
  Her head's `VisualBank` resource gives each mesh's material id. A hair material can bind another character's strand
  atlas (Minthara's binds `HAIR_Shadowheart_Evil_MSKA`) (`reference/game/minthara-promo/prep_minthara.py`).
- **Meshes** (Models.pak), converted with `-a convert-model -i gr2 -o gltf -e flip-uvs`:
  `HEL_F_NKD_Head_Shadowheart`, `HAIR_HUM_F_Shadowheart_Spring` (the copy under `/_Models/Humans/`),
  `TIF_FS_NKD_Head_Karlach`, `TIF_FS_NKD_Horns_Karlach`, `TIF_FS_NKD_Hair_Karlach`,
  `TIF_FS_NKD_Body_A`, `TIF_FS_NKD_Tail_A`, `TIF_FS_NKD_Body_Karlach_A_MetalParts`.
- **Animations** (Models.pak, under SharedDev), converted with `-o dae`:
  `HEL_F_Rig_Shadowheart_DFLT_IDLE_Still_Peace_01`, `TIF_FS_Rig_Karlach_DFLT_IDLE_Still_Peace_01`, and
  the heads' `<PREFIX>_Head_<Name>_Rig_DFLT_EMOT_Pose_Neutral_A` / `_B`.
- **The DAE holds only bone tracks**: sampled local matrices relative to the parent, row-major, with
  an empty visual scene. Take the joint hierarchy and bind pose from the matching glTF (the body's or
  the head's), and pose parents first.

## 2. Virtual textures

Skin, mouth and hair-accessory maps can be virtual textures. Their resource gives `GTexFileName`, a
hash. The hash's first hexadecimal character selects `Albedo_Normal_Physical_<character>.gts`.

LSLib.dll exposes what's needed, and PowerShell can call it directly (`read_vt.ps1`):
- `VirtualTileSet(gts, folder).FourCCMetadata.ExtractTextureMetadata()` lists the textures in a tile
  set, by hash, with their position and size.
- `GetTileInfo(level, layer, x, y, ref tile)` says which GTP page files a texture's tiles are in.
  Each companion texture used just one.
- `ExtractTexture(level, layer, metadata).SaveDDS(path)` writes it.
- At level 0 a tile's interior is 128 pixels (144 with its 8-pixel border).
- Layers: albedo, normal and physical for accessories; CLEA, normal and HMVY for skin.
- `VTexTool.exe` builds tile sets; it doesn't extract them.

## 3. A character from a save

Copy the save; never open the original in place. `reference/game/save-inspection/<save>/` holds what
was read for Serelith: `SaveInfo.json`, `Globals.lsf` (and `.lsx`), `NewAge.lsmf`, `meta.lsf` / `.lsx`.

- **Identify the character in three places that agree:** the active-party position in
  `SaveInfo.json`, the character and creator in `Globals.lsf`, and the character-creation name and the
  appearance owner in the NewAge component data. Serelith's creation-name row was 3 and her appearance
  row 4, sharing owner 129: the appearance arrays hold a separate Guardian entry, so row numbers can't be
  assumed to match.
- **A companion in the party may not be the origin companion.** In the newest save of 2026-11-25 the active
  Shadowheart is More Hirelings' echo of her (named Echo Shadowheart, owner 133; creation, appearance and portrait
  rows 7, 8 and 7), with her own saved colours: HUM Pallid -1 skin, Black Neutral hair, Elf Green A eyes. Reuse the
  native head and hair meshes, and bake their materials again with the saved selections. Read the save before
  reusing older companion art or the origin's presets (`projects/y2k/review/Shadowheart-capture.md`).
- **Record the appearance**: race and body type, head, hair, hair and eye colours, skin, makeup,
  tattoos and piercings, as visual and material IDs. Resolve each against the vanilla banks and the
  installed mods' paks; a player's head or hair often comes from a mod (extract its listing and files to
  the character's `mods/` folder, and note the mod for credit).
- **The likeness reference** is the save's own 300 × 300 WebP portrait.
- Jewelry attaches to the head's own piercing locator bones (`piercing_helix_b_l`, `piercing_lobe_a_l`...).

## 3a. A game NPC

An NPC is not a root template you can search by name. The chain that worked for Nym Orlith (2026-12-03):
- `bg3_loca` on her name gives the handles.
- The level characters that use a handle (`Mods/GustavDev/Levels/<level>/Characters/_merged.lsf`, in Gustav.pak) give
  her `CharacterVisualResourceID`. Nym was in BGO_Main_A, not the CTY levels: search every level.
- `CharacterVisuals_GustavDev` holds that visual: head, hair, piercings by locator, material presets and her own values.
- The head's own bank (`Characters/Elves/Heads/[PAK]_ELF_F_Head_E`) gives its materials.
- Her template chain gives the body (a Seldarine drow on `Elves_Female`: Body Type 1).
- A preset with `ForcePresetValues` True is applied after the visual's own values, the others before.
Then the companion prep and bake take her with only the ids changed (`reference/game/nym-promo/prep_nym.py`,
`render_nym.py`, local).

## 4. Skin, face and eye colour from the game's shaders

The game computes skin, face and eye colour in deferred pixel shaders from several masks and the
material presets. A flat tint by eye didn't pass the user's review. What worked:
- The shaders in question: `CHAR_Skin_Head_v3` (faces), `CHAR_Skin_Body` (bodies) and
  `CHAR_Eye_Parallax` / `CHAR_Eye_Parallax_FX` (eyes). Their `.bshd`, LSF/LSX metadata and stage
  disassembly (`<shader>_0.asm`, `<shader>_1.asm`) are in `companion-promo/shaders/`. How the
  disassembly was produced isn't recorded yet: record it in the handbook next time.
- `prepare_shader_assets.py` resolves each texture slot and parameter: the shader's defaults, then the
  character's material overrides, then the origin preset.
- `bake_face_shader.py` runs the pixel shader's straight-line instructions over the maps, per texel, into
  albedo and physical maps (2048). It recovers the HMVY colour calculation, freckles, lips, makeup and
  roughness. Eyes are baked from a front view.
- The companion head shader binds the shared (SHR) makeup atlas; the first renders used the universal
  one and showed the wrong makeup. Check which atlas a head's material binds rather than assuming.
- Karlach's eye material binds cat-eye region, parts and iris-normal maps; a generic round pupil was
  wrong for her.

## 5. Atlases and channels

- `Skin_Atlas_Body_UNI_Tattoo_A_MSK1` is 4096 × 5120: 4 columns and 5 rows. The head makeup atlas is 4 by
  4. Reusing the head's 0.25 V scale on the body atlas selects the wrong markings. Karlach: tattoo index 4,
  intensity 0.8.
- Makeup reads the head's first UV map; the second doesn't line up the eyeliner. Serelith: Makeup 03
  (tile 2 of the universal 4 × 4 atlas), intensity 0.9.
- The eyelash texture's green channel is its opacity.
- `bg3-ag` normal maps: X in alpha, Y in green (DirectX), Z in blue, decoded by the game as `2B − 1`.
  In Blender: alpha to R, 1 − green to G, blue unchanged.
