# Windows outfit workflow

This repository implements the workshop described in the original setup notes
using native Windows executables. `python outfit.py --help` lists commands.

## Toolchain

| Tool | Pinned version | Local executable / source | Upstream |
| --- | --- | --- | --- |
| Blender | 4.5.14 LTS, Windows x64 portable | `tools/external/blender-4.5.14-windows-x64/blender.exe` | [Blender 4.5 LTS](https://www.blender.org/releases/4-5/) |
| BG3 glTF/GR2 exporter | commit `f049a5a11b6462350971053cdcb9884b8e852e02` | `tools/external/blender-scripts/addons/io_scene_dos2de/` | [Norbyte exporter](https://github.com/Norbyte/dos2de_collada_exporter) |
| LSLib / Divine | 1.20.4 | `tools/external/lslib/Packed/Tools/Divine.exe` | [LSLib release](https://github.com/Norbyte/lslib/releases/tag/v1.20.4) |
| DirectXTex / texconv | May 2026 | `tools/external/texconv.exe` | [DirectXTex release](https://github.com/microsoft/DirectXTex/releases/tag/may2026) |
| Python | existing 3.12.10 | system/user Python | standard library only |
| .NET | existing Windows 8.0.31 | `C:/Program Files/dotnet/` | required by Divine |

The download URLs and SHA256 hashes are committed in `tools/toolchain.lock.json`.
The Blender hash was checked against the publisher's `blender-4.5.14.sha256` file.
The exporter is pinned to a commit, rather than following its changing branch.
`granny2.dll` is copied beside `Divine.exe`; Windows symlink privileges are unnecessary.
Upstream licenses remain in the local distributions. Downloaded tools are excluded
from this repository.

`install` is repeatable and preserves `dirs.json`. It resets only the repository's
portable Blender preferences/startup. `.NET` is already installed and is not
downloaded or modified by this command. For a new machine, install the x64 .NET 8
runtime before using Divine. A Windows desktop runtime includes the runtime needed
by Divine and the optional LSLib GUI.

### Differences from the Linux notes

- Use `python`, not `python3`, in PowerShell.
- No Proton, Wine prefix, Windows portable .NET copy or `Z:` path translation.
- The exporter preference points to the native `Divine.exe`. Its quoted Windows
  subprocess command handles paths with spaces. No Linux `shlex` patch is applied.
- `tools/bin/*.cmd` wraps native tools; launch Blender through its wrapper or CLI
  to get repository-local `BLENDER_USER_CONFIG`, `BLENDER_USER_SCRIPTS` and
  `BLENDER_USER_DATAFILES`.
- Keep Blender 4.5 for this pinned toolchain; the exporter's README notes that
  Blender 5 removed Collada support. The preferred mesh workflow here is glTF/GR2.
- Divine's standalone `--help` is called without `-g bg3`; that combination is
  rejected by its argument parser. Conversion and package actions use `-g bg3`.
- Divine excludes dot-prefixed ancestor directories from packing. The builder uses
  `build-<random>/stage`, verifies the complete package listing, then removes staging.

### Optional MCP servers for Claude Code

Two servers are registered in Claude Code's **local** scope for this project
(`~/.claude.json`, private to this machine). Nothing is added to the repository,
and `install` does not set them up. Check them with `claude mcp list`.

**`blender`: live control of the portable Blender.**
[MCP for Blender](https://github.com/ahujasid/blender-mcp) 2.1.1 (MIT), run
through uv 0.12.18.

- uv lives in `tools/external/uv/`. Its zip was checked against the release's
  `.sha256`: `cae6a3bc25239f83dffb467a4b180508d9da23986c04639ebfa44e43e6a84bff`.
- The addon is `tools/external/blender-scripts/addons/blender_mcp.py`, enabled in
  the repository's Blender preferences.
- To use it, launch Blender with `tools/bin/blender.cmd`, press N in the
  viewport, open the **MCP for Blender** tab and choose **Start MCP Server**.
- The addon's socket listens on `localhost:9876` without authentication, and
  `execute_blender_code` runs arbitrary Python. Save before use.
- `DISABLE_TELEMETRY=true` is set in the server config. The addon's content
  consent defaults to off.
- Registered with:

  ```powershell
  claude mcp add -s local -e DISABLE_TELEMETRY=true -- blender "C:\src\Outfits\tools\external\uv\uvx.exe" mcp-for-blender==2.1.1
  ```

- `uvx mcp-for-blender install-addon` crashes printing to a cp1252 console, after
  it has already copied the file. Use `--addons-dir` to target the repository's
  scripts folder.
- If you enable addons with `--factory-startup`, re-run
  `tools/configure_blender.py` afterwards: saving factory preferences clears the
  exporter's Divine path.

**`bg3-data`: game data lookup and lint.** This is the local checkout at
`C:\src\bg3-data-mcp`, registered with the same command as the BountyBoard
project.

- It provides layered vanilla and mod data lookup, stats lint, Script Extender
  tools and deploy helpers.
- Its `layers.json` currently lists BountyBoard only. Add an outfit layer before
  linting this repository's mods.
- Its deploy and game-restart tools rewrite `modsettings.lsx` and relaunch BG3.
  Prefer `python outfit.py deploy` here.

## Machine paths

`dirs.json` holds `author`, `game_dir`, `mod_dir` and `profile_dir`. It is local and
ignored. The current game is Steam's `Baldurs Gate 3`, with game data under `Data/`.
The player folder is `%LOCALAPPDATA%/Larian Studios/Baldur's Gate 3/`; profile
`Public` is configured. Other profiles can be selected by changing `profile_dir`.

Every build reads the GustavX UUID and Version64 from installed `GustavX.pak`. It
does not copy the Linux guide's version or a reset profile's placeholder. The game declares
`145241946983300916`, with UUID `cb555efe-2d9e-131f-8195-a89329d218ea`.

## Create a project

```powershell
python outfit.py new ash-court-coat --name "Ash Court Coat" --kind camp
```

Edit `projects/ash-court-coat/outfit.json`. Preserve identity fields across versions.
One project produces one mod with an outfit item and an optional delivery container.
`module` controls the folder and pak name;
`uuid` identifies the mod, and `template_uuid` identifies the item. Localization
handles identify its name and description. Do not reuse another mod's identity.

`new` accepts the following verified parents:

| Kind | Stats parent (`using`) | Root `parent_template` | Slot / inherited behavior |
| --- | --- | --- | --- |
| camp | ARM_Camp_Body | f369f4fa-2da7-4693-a147-16cfaf02bca5 | VanityBody; no AC |
| camp-boots | ARM_Camp_Shoes | 6bb7a595-7646-48a9-9c44-d39f16c1c5cb | VanityBoots |
| leather | ARM_Leather_Body | 02ae5d88-8044-43df-8363-02a2900776db | Breast; light armour, AC 11 + Dexterity |
| chainmail | ARM_ChainMail_Body | b973e3cb-c18d-4514-ba01-ebcabbf26968 | Breast; heavy armour, AC 16, stealth disadvantage |
| plate | ARM_Plate_Body | 95b4e2c4-759a-4d33-a2d1-4e0ee6ed4f29 | Breast; heavy armour, AC 18, stealth disadvantage |
| robe | ARM_Robe_Body | 168b9099-19f5-44e4-b55c-e64ceb60b71f | Breast; clothing |
| gloves | ARM_Gloves_Leather | 8e34fd76-8b6d-48a5-89e3-942289bec31e | Gloves |
| head | ARM_Helmet_Leather | c58a1f91-ec1b-49c8-96ab-d94d4be4b584 | Helmet; inherits leather helmet proficiency and Dexterity save bonus |
| cloak | ARM_Cloak | a1978b4d-3d93-49ec-9a8b-d19171ed35d5 | Cloak |
| underwear | ARM_Underwear | d40b567d-6b66-447e-8923-2bbd0d7aea00 | Underwear; no AC, weight 0.1. For accessories worn with camp clothes |

These names/IDs were checked in this installation's Shared.pak Armor.txt and
RootTemplates (the underwear root, `Underwear_Humans_A`, is in SharedDev). The generic `ARM_Camp_Shoes` root differs from the Linux guide's
example. Gloves/head/cloak now use real item entries, rather than unverified
underscored stats parents. Inheritance includes the parent's effects and costs;
check those before choosing a different `using`/`parent_template` pair.

An accessory worn with camp clothes (a headband, wristbands, jewellery) goes in the Underwear slot: studied
mods (qmdrss, Sugewa) ship camp accessories there. Wearing it takes the character's underwear off, and it
draws only itself. `"keep_parent_visuals": true` would also draw the vanilla underwear on each fitted race
(3,151 vanilla entries list several visuals for one race, so it is allowed), but in game it showed that
underwear with the bands, and a line on the leg. Leave it off unless the user asks (Aerobics 1.0.0.16: "The
line is gone and the bands look good"; `docs/validation.md`).

`value`, `rarity`, `weight`, `description` and `name` are editable. A new item's `rarity` is
Common, so its slot has no coloured frame (Uncommon is green). Combat body
items can override `armor_class`; leave it `null` to inherit. Camp items reject AC
overrides. `version` is `[major, minor, revision, build]` and becomes BG3 Version64.
`treasure_table` defaults to `TUT_Chest_Potions`.

An optional project-root `loot.json` controls delivery. Without it, the item is
added directly to the configured treasure table. `delivery: "none"` suppresses
that addition. `delivery: "container"` adds a named backpack with its own stable
template UUID, localization handles and `items` list of stats names. Each listed
item receives a separate guaranteed subtable so the bag contains all of them.
In a bundle the bag belongs to one member project and the others say
`"delivery": "none"`. A test bundle without the bag's owner builds without error
and writes an empty `TreasureTable.txt`, so nothing reaches the game: read the
built table before deploying, set the tested item's loot to `"direct"` for the
test, and put it back when the bag's item rejoins (Mosh Pit boots-only test,
2026-11-28). The builder doesn't refuse such a bundle yet. It does refuse the
opposite: a member the bag holds whose own project has no `loot.json` would land
in the chest twice, in the bag and loose, as Pop Princess's Modest Tee and Skirt
did in 1.0.0.21 (`chest_twice` in `bg3outfits/bundle.py`).
Companion dependencies use `Folder`, `Name`, `UUID` and `Version64`; deployment
checks that they are enabled at the required version. The split pair this was
built for (Neon) has been discarded, and every outfit since ships as a bundle.

For a single mod containing multiple items, use a project-root `bundle.json`
with `module`, `name`, `author`, `description`, `uuid`, `version` and a `projects`
list of sibling authored project slugs. `python outfit.py build primal-furs`
merges its two items into one public module, one localization bank and one metadata
record. Source resource/item UUIDs are retained, internal companion dependencies
are removed, and asset paths are rewritten to the combined module. Deploying this
bundle backs up and retires its members' separate paks and companion enablements.
Use a bundle for a multi-item outfit. The split deployment above is historical.

A collection mod gathers whole outfits as players have them: a project-root `collection.json` with `module`,
`name`, `author`, `description`, `uuid`, `version`, a `bundles` list of sibling outfit bundle slugs, a
`container` (`name`, `description`, `template_uuid`, `display_handle`, `description_handle`) and a
`released` map. A project has a `bundle.json` or a `collection.json`, never both, and a collection can't list
another collection.

A collection holds released outfits only, each at its current release, and it follows each release (the
user, 2026-12-03). So it builds nothing from the outfits' sources: each `released` record names the outfit's
live build (`"version": "1.0.0.31"`), its pak kept in the collection's `releases/` and that pak's sha256.
`python outfit.py build outfit-pack` extracts each pak, converts its resources to LSX, moves its files under the
collection's own folder (renaming every `Public/<its folder>/` path, its banks into the collection's
`[PAK]_` folder) and merges its stats, bag tables, icons and text. Work on an outfit after its release never
reaches the pack and never blocks its build. The released paks are git-ignored like every pak; keep backups of
them (the copies under each outfit's `dist/deployment-backups/` are the fallback).

The Tutorial Chest gets only the collection's container. It holds what each release put in the chest (its bag,
or a loose item), and each bag still holds its pieces. The items keep their stats names, template UUIDs, bag
templates and localization handles, so an item from the collection is the same item as the one from the
outfit's own mod (user's decision, 2026-11-29). Two releases carrying the same file stop the build. The
container takes the one PNG in the collection's `art/container-icon/` as its icon, framed in
`container.icon_frame` (a `#RRGGBB`); without one it keeps the vanilla backpack's. Its model is always the
backpack's.

`"max_texture": 2048` (optional, a power of two) caps every texture under `Public/` at that size as the pack
is built: a larger one keeps only its mip levels that fit, byte for byte, with no re-encoding
(`bg3outfits/dds.py`; icons under `Mods/` are left alone). The Outfit Pack ships 2K this way and the single
outfit mods keep their full-size textures (the user, 2026-12-04): 407 MB down to 171 MB at 1.0.0.27.
A DDS with a full mip chain already holds every smaller size, so the cap cuts the top levels' bytes and rewrites
width, height, mip count and linear size in the header: no decode, no second compression, the same pixels the game
shows from a distance. `cap_texture` handles DXT1/DXT5 and the DX10 BC formats and refuses uncompressed, cube and
mipless files. PIL can't read DXGI 78 (BC3 sRGB): relabel a copy's header as DXT5 to look at it.
Why: textures were 94% of the 4K pack (407 MB), each outfit adds 25-100 MB, and mod.io's plain upload stops at
500 MB (larger goes multipart, which the Toolkit may not use) [doc, measured 2026-12-04]. Watch the 2K pack's size
as outfits join it.

After an outfit goes live (a new one or an update), run `python outfit.py pack-release outfit-pack <bundle>
<live version>`. It takes the pak installed in the game's Mods folder (or `--pak <file>`), checks it is that
outfit's module at that version, copies it to `releases/` and records it, adding a new outfit to `bundles`.
It then says whether the made-before table covers that build; if not, fill the table in the same step
(`.claude/skills/bg3-outfit-blender/references/made-before.md`, "Filling the table after a release";
`python outfit.py made-before` lists what is owed, and the pack's build warns until it is done).
Then raise the collection's version, build, sync its Toolkit project, Publish Local and audit. A Toolkit sync
never deletes, so after an outfit leaves `bundles`, or a release ships fewer files than the last, move the
`EXTRA` files the sync lists out of the workspace before Publish Local. While the pack is enabled in a test
profile, its copy of an outfit's items overrides that outfit's test builds, so turn the pack off while testing
an outfit it holds.

To rename a mod, change `module` (the pak, `Mods/` and `Public/` folder name) and
`name`, and keep `uuid`. Deploy finds the profile entry with the same UUID under
the old folder name, checks the old pak's own UUID, backs it up to
`dist/deployment-backups/` and removes it, so two paks never carry one UUID
(`renamed_paks` in `bg3outfits/deploy.py`; Dorothy became Derethee in 1.0.0.17).
Member `module` names set the stats IDs (`ARM_<module>`), asset folders and mesh
names, so renaming them breaks items already in saves.

Module metadata includes the standard empty level fields, MD5, FileSize,
NumPlayers and PublishHandle fields. PublishVersion is a child of ModuleInfo;
dependency UUIDs are typed `guid`. When reading a built `meta.lsx`, the mod's version is the `Version64` under
`ModuleInfo`: the first one in the file is GustavX's (it decodes to 4.8.x). A local mod uses PublishHandle 0 and is not a
published mod.io catalogue entry. Its metadata follows the installed vanilla and
Tutorial Chest modules and the
[BG3ModManager author's template](https://github.com/LaughingLeader/BG3ModdingTools/blob/master/.vscode/BaldursGate3.code-snippets).

The generator starts with vanilla icon `Item_ARM_Leather_3`.

### Custom inventory icons

Put one PNG in the project's `art/icon/`. It must be square, at least 512 px (1024 is
best), with real alpha and transparent corners. The build then makes the item's own
icon (`bg3outfits/icons.py`), named `Item_ARM_<Module>`, and the root template's `Icon`
names it. Without a PNG the item keeps the manifest's vanilla `icon`. The layout copies
Bagception's icons, which work in game, and vanilla's files:

| File | What uses it |
| --- | --- |
| `Public/<Module>/Assets/Textures/Icons/<Module>_Icons.dds` | the inventory grid: one 64 px cell per icon in a row (64 × 64, or 128 × 64 with a container icon), DXT5, no mips |
| `Public/<Module>/GUI/<Module>_Icons.lsx` | the sheet's index (`TextureAtlasInfo`, `IconUVList`), UVs inset half a texel; shipped as LSX like vanilla's |
| `Public/<Module>/Content/UI/[PAK]_UI/Icons.lsf` | the sheet's `TextureBank` resource; the index names it by UUID (`uuid5(module, "icon-sheet")`) |
| `Mods/<Module>/GUI/Assets/Tooltips/ItemIcons/Item_ARM_<Module>.DDS` | tooltip, 380 px DXT5; `AssetsLowRes/...` holds the 192 px copy |
| `Mods/<Module>/GUI/Assets/ControllerUIIcons/items_png/Item_ARM_<Module>.DDS` | controller UI, 144 px BC7; `AssetsLowRes/...` holds the 72 px copy |
| `Mods/<Module>/GUI/metadata.lsf` | the size of each high-res loose image, as vanilla's and the Toolkit's |

The build reads the art with Pillow (`doctor` reports it). It does these steps, from
Bagception's lessons:

- clears alpha below 16, the haze that background removal leaves (the threshold is ours)
- resizes on premultiplied alpha
- refills transparent pixels with the object's colour, so edges get no dark fringe
- compresses with texconv, not Pillow's DXT5 writer, which leaves magenta blocks

The loose icons must sit under the module's own `Mods/<Module>/GUI`, where the game and
the Toolkit look. A bundle keeps each member's sheet, index and bank under its member
name and writes one `metadata.lsf` for all of them.

**Container icon.** A project whose `loot.json` delivers a container can give that
container its own icon: one PNG in `art/container-icon/`, with the same rules as
`art/icon/`. It is named `Item_LOOT_<Module>_Bag`. It takes the second cell of the
project's sheet, after the item's icon, and gets its own four loose icons. The
container's root template then names it. Without a PNG the container keeps the
vanilla backpack's icon. A PNG there without a container is an error. Bagception's
icons show that several cells in one sheet work in game (20 cells on a 512 × 256 sheet).
Only the icon changes: on the ground the container is still the vanilla backpack model.

**Container frame.** The inventory frames a slot by its item's rarity (`rarityFrame_*`, Game.pak): Uncommon green, Rare
blue, VeryRare crimson, Legendary gold. A container has no rarity, as vanilla's bags, so it has no frame, and its tooltip
shows the name in the plain title colour. (Until 2026-11-25 the builder made items and containers Uncommon.)
`"icon_frame": "#RRGGBB"` in `loot.json` draws a thin soft frame in any colour into the sheet's cell and the controller
icons, not the tooltip's. Y2K's handbag proved both in game (1.0.0.14).

## Fit and skin original art

Reference extracts and ready-to-open `.blend` scenes live in `reference/game/bodies/`.
Each prepared scene contains its vanilla body mesh, its skeleton, and hidden lower
LOD meshes. Original GR2 and intermediate glTF/bin files remain alongside it.
The addon preserves LSLib bone order metadata when importing glTF.

```powershell
python outfit.py reference --bodies HUM_F HUM_M HUM_FS HUM_MS --blend
python outfit.py blender reference/game/bodies/HUM_F/HUM_F_reference.blend
```

`reference/game/bodies/manifest.json` records each extracted body's pak path and SHA-256.
`--bodies` replaces the records of the bodies named and keeps the others while their GR2 is still
there, so bodies can be extracted one at a time.
Bodies of other races are fitted by refitting a finished outfit (the skill's
`references/other-bodies.md`); their measurements are in `docs/outfit-art-workflow.md` §1,
"Bodies fitted so far".

Save your own work under the project's `art/source/`, and keep vanilla geometry
as a local fitting reference. Model the garment on the matching body; transfer
weights from the high-detail body and use its armature. Preserve bone names,
ordering and bind pose. Test deformations at shoulders, elbows, hips and knees.
Keep reference meshes out of the export selection and out of committed `.blend`
source files; a local working blend containing Larian geometry belongs under
`reference/game/` until that geometry is removed.

Export one skinned mesh and one material per body. Use the object name
`{PREFIX}_ARM_{Module}_Body`, for example `HUM_F_ARM_AshCourtCoat_Body`.
Parts meant to swing under the game's cloth simulation may go in further skinned
meshes in the same file, on the same material (Dorothy's bow tails swing in game
since 1.0.0.8, 2026-11-19). The game hangs a free part from where its pin ends,
stopped only by the cloth colliders (below), so pin what should rest on the body
and end the pin where a drop clears it, with no outward kick there
(`validation.md`, Dorothy 1.0.0.9; `tools/preview_dorothy_cloth.py` previews
it in Blender). Flag such a mesh Cloth
(`ls_properties.cloth`) and paint its `COLOR_0` red 1 where it is free and 0
where it is pinned, with every part pinned somewhere. The Deathstalker and Dorothy
paint only 0 or 1. Graded paint is common elsewhere, but this pipeline hasn't
tried it:
- qmdrss ramps its skirt's weight over about 40 cm (`third-party-mod-study.md`).
- Vanilla's cloth proxies (meshes flagged Cloth and ClothPhysics) ramp too: the
  `Robe_D` body proxy goes from 0 at 1.14 m to nearly 255 by 0.81 m, and the short
  cape's over about 65 cm. Their visible LOD0 meshes are painted 0 or 255 only. The builder then lists each
mesh in the visual's `Objects` as `<GR2>.<mesh>.<index>` and names each cloth
mesh in a `ClothProxyMapping`, as Tasha's Cauldron's Deathstalker does
(`third-party-mod-study.md`; stiffer cloth and coarse meshes are under "Cloth settings and proxies" below). `tools/export_dorothy.py` is the worked example,
and `check_garment.py --cloth` checks the paint. Put the
export in `art/mesh/HUM_F.glb` or `HUM_F.gr2`. `.gltf` with its `.bin` buffers and
`.dae` are also accepted by the builder. For GLB, use Blender's glTF exporter with
the BG3 addon enabled; for GR2, use **File > Export > DOS2/BG3 via glTF**. Include
the garment and matching armature in the selection. Game is BG3, X-flip is off,
and GR2 Y-up conversion is on. Save a GLB if you want the builder to run Divine's
conversion, or export a GR2 directly with the addon. Do not keep both formats for
the same prefix in `art/mesh/`.

**Distance versions (LODs).** The game draws a close-up mesh up to its `LODDistance` (metres from the
camera), then the next level up to its own, and the last level at every distance beyond. Measured on
vanilla (`HumanArmor.lsx`, 478 visuals, and the GR2s they name, 2026-11-25):
- The GR2 holds all LOD 0 meshes first, then all of LOD 1, and so on. A level's mesh is named
  `<LOD 0 mesh>_LODn`, and nearly always every mesh is there at every level.
- The meshes of one level share one `LODDistance` in their per-mesh profile. The last level's is 0.
- The visual lists every mesh in `Objects` as `<GR2>.<mesh>.<place in the GR2>`, with its level in
  `LOD` and the same material as its close-up mesh.
- Clothes switch at 6-15 m and halve at each level. The HUM_F body goes from 16,068 triangles to 8,032 at 6 m.

The builder accepts that form from any mesh file and refuses a set it would not follow (`assets.check_lods`:
names, order, distances, no cloth; a cloth mesh with LODs is untested). No LODs at all is fine too: the
close-up mesh is then drawn at every distance. Divine's GLB to GR2 conversion keeps `LOD`, `LODDistance`
and the mesh order (read back, 2026-11-25).

`tools/make_lods.py` makes them, from `art/lods.json`, as copies of the exported GLB's meshes:

```powershell
tools\bin\blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=<slug> out=temp/lods
tools\bin\blender.cmd --background --python-exit-code 1 --python tools/render_lods.py -- items=<slug>:<previews>:temp/lods/<slug>-HUM_F.glb outdir=temp/lods/r poses=rest,sprint-0.3 views=fl,bl levels=1,2,3 near=1
tools\bin\blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=<slug> write=1
```

The first command measures and writes to a scratch folder, the second shows each level beside the close-up
mesh at the distance where the level starts and at 2.2 m, and the third writes the GLB and
`review/lods.json`. Run it after every export, which writes the close-up meshes only. The method is in
`scripts/lodlib.py`'s docstring, its settings in `make_lods.py`'s. The levels' tolerances are in
millimetres; half a pixel at 4K (2160 lines, 30° lens) is 0.75 mm at 6 m, 1.5 mm at 12 m and 3 mm at 25 m [mine].

`art/lods.json` may list `"keep": ["<mesh suffix>"]`: those meshes are copied whole to every level. Use it for layered
see-through shells (fur, fibres), which simplification folds into each other (Hello Owlie's boots: `"keep": ["Fur"]`,
7,220 triangles at every level). Read `texture_mm` in `review/lods.json`: a 99th percentile in hundreds of mm means
triangles collapsed across UV islands.

**Cloth settings and proxies** (read from the local game's `HumanArmor.lsx`, its GR2s and the studied mods,
2026-11-25). Settings on a directly simulated mesh work in game (Sock Hop tests 1.0.0.1-1.0.0.3, skirt B1). Proxies from
this builder work in game: the Sock Hop dress ships on one, made of the skirt's own outside, so each drawn vertex follows
a single particle (1.0.0.15). Three dense skirts on coarser proxies clipped where B1, simulated as drawn, didn't
(1.0.0.3), and why isn't known; two of them also carried the skin's thigh weights. A cloth mesh needs neither: Dorothy's
tails have none, and the game simulates the drawn mesh with its own defaults. The method is in the outfit skill's
`references/cloth.md`.
- `art/cloth.json` sets a mesh's `ClothParams`: `{"meshes": {"Skirt": {"AnimDriveSpringForce": 225,
  "AnimDriveDampingForce": 75}}}` is for the cloth mesh whose name ends in `_Skirt`. The builder writes all 38
  parameters, Robe_D's values with those changed (`bg3outfits/cloth.py` `DEFAULTS`), and refuses an unknown name,
  a wrong type or an entry that is cloth on no body. The file covers the whole item, so cloth on one body only works:
  each body takes the entries its own cloth meshes match (the Harlequin Costume's coat skirts on Body Type 2, none on
  Body Type 1; 2026-12-10).
- `AnimDriveSpringForce` pulls each particle back to where skinning puts it, which is what keeps a form. Robe_D has
  50. Studied mods use 25-30 for plain skirts and cloaks, 100 for the Maid's skirt, 225 with damping force 75 and
  stiffness frequency 350 for dresses that keep a shape, and 500/200 or 1000/500 for whole simulated bodies. For the
  full Sock Hop skirt the user first picked 100 with stiffness frequency 100, damping 0.015 and linear stiffness 5 on a
  coarse mesh ("Movement looks perfect and natural", 1.0.0.1), and later a stiffer cloth (below), its weights on the pelvis with some thigh at the hem. `AnimDriveDampingForce` is
  0 on most garments and 25-200 on the game's stiff robes and dresses, but 5, 15 and 50 at spring 100 looked the same as 0 in game
  (1.0.0.6, 1.0.0.7). Spring 500 with force 200 is visibly stiffer (1.0.0.8). The rough test's pick (1.0.0.10, "B9 Blue
  is it"): spring 500, damping force 500, `Damping` .10. On the real dress the idle hands then sank into the skirt
  (1.0.0.11), and the user settled on spring 100 (1.0.0.13): the dress ships spring 100, damping force 500, `Damping`
  .10, stiffness frequency 100 and linear stiffness 5 (`projects/sock-hop-dress/art/cloth.json`).
- The game stiffens cloth with the drive: `BendingStiffness`, `LinearStiffness` and `StiffnessMultiplier` are 1 on
  nearly all of its 7,997 visuals with `ClothParams`. All 452 sets in `HumanArmor.lsx` have `EnableCCD` False and
  `SolverFrequency` 30 (four have 40). `EnableCCD` True changed nothing on the Sock Hop hands (test dress C).
- The game simulates the red vertices and two triangle rings round them, and the body's colliders push all of those out to their surface. Whatever lies within two rings of
  a red vertex must be outside the colliders at rest: HUM_F's ball at `Spine1_M` stands 7 cm off the small of the back (the rear shelf of Sock Hop 1.0.0.3 and 1.0.0.4). Measure the
  skirt's rest shape against the body's set and hold it down to where it clears; the held part takes the skin's weights but not the thighs' (handbook, 2026-11-25).
- Paint of the game's skirts (102 proxies read): graded, free from z 1.08, half at 1.0, wholly from 0.87; the drawn mesh is
  0 or 1 and starts where the proxy's red is about a quarter. Blue paint is 0.5 in a third of them; its use isn't known here.
  Those skirts stand 20-50 mm off the skin at z 0.9-1.0 and ship no colliders of their own. The Sock Hop skirt, 760 mm
  across, is far fuller than any (the widest closed one is 560 mm at z 0.8).
- A **proxy** is a coarse mesh that the game simulates and doesn't draw, and that moves a dense one. Put it in the
  same GLB, after every drawn mesh, named `<visible mesh>_Proxy`, skinned and painted like it (graded paint is
  usual on a proxy; the visible mesh is 0 or 1; on the Sock Hop dress a proxy graded over 12 cm under the held edge made the edge
  "less noticeable" in the run than paint at once, 1.0.0.17, and of 12, 20 and 30 cm the user took 30, which reaches 1 only
  near the rear hem, 1.0.0.18; in the sneak the leg then came through the front, where, on the reading that fits, that
  grade held the cloth near its skinned shape, and 12 cm in front with 30 behind (`--graded=<slug>:<front>/<rear>` in
  `tools/export_sock_hop.py`) passed with slight clipping, 1.0.0.23), and set both `ls_properties.cloth` and
  `ls_properties.cloth_physics`.
  Queen's Garments puts its proxy last. The game gives the visual's Objects to the GR2's meshes in turn, and the
  proxy has none: Sock Hop 1.0.0.14's thigh skin, after the proxy, drew with the dress's material. The builder refuses
  a drawn mesh after a proxy.
  A proxy can also move a lining with its outer layer: Queen's Garments' dress lining (0.3 mm inside) and the Sock Hop
  petticoat (3 mm inside, the proxy being the skirt's outside alone) follow the outer layer's particles and can't come
  through it, as two simulated sheets did (handbook, 2026-11-25).
  The visible mesh is flagged Cloth only. `cloth.json` names the visible mesh's ending either way.
- The builder leaves the proxy out of `Objects` (as Toolkit-made mods do; vanilla lists it), keys `ClothProxyMapping` by
  the proxy and lists the visible mesh under it with a `ClosestVertices` table: base64 of zlib of little-endian
  uint16s, three a row, `NbClosestVertices` of them in all.
  - A row for each visible vertex within two triangle rings (neighbours by position) of a red one, N in all. The game
    moves those vertices to the front: row i is for vertex i when it is one of them, and otherwise for the next one
    behind place N (`slots`). Plain vertex order is wrong on a mesh that starts with pinned vertices: Sock Hop
    1.0.0.2's hem was flung out in game. Right on 419 of 420 stored tables (handbook, 2026-11-25).
  - Particles are the proxy's vertices welded by position, over the triangles wholly within two rings of a red
    vertex, numbered as they first appear in its triangle list. Their numbers are 16 bits.
  - Each row is the three nearest particles, nearest first; by inverse squared distance a share under 0.1 is dropped
    and written 65535. The builder repeats 25,106 of 25,114 rows of 29 Toolkit-made tables.
- Not supported: distance versions of a cloth mesh (vanilla has them: Robe_D's `ClothProxyMapping` has a `MapKey` per
  proxy with a `MapValue` for each LOD), or several drawn meshes on one proxy.
- Wind: `"AtmosphericWindEnabled": true` in `art/cloth.json` lets the area's wind move the cloth. It works in game
  (Mulhorandi Priestess 1.0.0.22-1.0.0.24, the user: "very slight and looks natural"); 239 of the game's 7,997 sets
  have it on. The cloth's own wind fields and `OverrideAtmosphericWind` are 0 or off in every vanilla set and their
  effect isn't known.
- A close skirt inside the body's colliders works on a graded proxy at `AnimDriveSpringForce` 25 (Mulhorandi Priestess;
  the skill's `references/cloth.md` §1 and §7 for what it costs).

**Cloth colliders** (read from the local game's character banks on 2026-11-19;
tested in game with Dorothy since 1.0.0.10). A `ClothColliderBank` resource lists `Spheres`, each on a
bone (`AttachedName`) with a bone-local `Position` and a `Radius`. A sphere's
`Links` name other spheres, joining them into capsules. A visual names its
collider in `ClothColliderResourceID`.
- Every HUM_F naked body uses `HUM_F_NKD_Body_ClothCollider`
  (`36550e8b-4302-b290-954d-626f53ee7c91`). It has capsules down each leg (hip,
  thigh twists, knee, ankle) and up the spine (root, spine 1 and 2, chest), and
  none on the arms.
- 207 HUM_F Body-slot visuals with cloth set no collider of their own, so their
  cloth evidently collides with the body's.
- A few garments set their own. The Bandit pants' leg radii are smaller than the
  body's, so a garment's own set seems to replace the body's for that visual
  rather than add to it (an inference; for Dorothy's visual the body's set acted
  as well, 1.0.0.11, below).
- Vanilla does have arm capsules. The mummy HUM_F body's `HUM_F_ClothCollider`
  (`40f01f96-0867-3b5c-153c-ed0698f03b0f`) runs shoulder → elbow → wrist, with
  spheres at the joints and radii 0.04, 0.03 and 0.03. Jergal's (HUM_M) adds the
  hand.
- The body set's leg capsules are 10–13 cm in radius, and they act on a mod's
  cloth whatever the visual's own set holds.
  - They push a thigh tail's free part out of its knot to their surface, 4–5 cm
    off the leg, and it hangs from there: an upside-down L.
  - Dorothy 1.0.0.10 had snug leg capsules of her own and showed that L in game,
    though her arm capsules worked. 1.0.0.11, with no leg capsules of her own,
    kept it.
  - So a visual's own set adds to the body's, and a part that hangs within a few
    centimetres of the thigh can't be cloth: ship it skinned. Dorothy 1.0.0.12
    shapes its thigh tails with a Blender cloth drop and ships them skinned
    (`tools/bake_dorothy_thigh_tails.py`), which looks right in game.
- A collider pushes each particle out of itself the shortest way, and nothing
  pushes back. Once a hand sphere's centre passes the cloth, the cloth jumps to
  its far side and the hand is inside (the Sock Hop dress; `docs/validation.md`,
  "Sock Hop dress: hands on humans and half-elves, test dresses B and C"). A hand
  sphere bigger than the room the body's leg and hip capsules leave pinches the
  cloth between them. On HUM_F, over the idle, walk and run of humans and elves,
  the hand colliders' centres stay at least 56 mm (wrist), 66 (hand) and 15-23
  (fingertips; median 35-38) outside those capsules [measured]. The dress ships
  48, 58 and 36 mm, the fingers past their room
  (`projects/sock-hop-dress/art/cloth_collider.json`).
- The builder writes a garment's own set from `art/cloth_collider.json`:
  `{"bodies": {"HUM_F": {"spheres": [{"name", "bone", "position", "radius",
  "links"}]}}}`, with positions in the bone's frame and sizes in metres. It becomes
  a `ClothColliderBank` region in the visual bank, and the visual names it in
  `ClothColliderResourceID`. `tools/fit_dorothy_colliders.py` fits a snug set to
  the body (`limbs=arms` writes the arms only, as Dorothy ships since 1.0.0.11);
  `tools/preview_dorothy_cloth.py colliders=fitted` previews it. Since
  Dorothy 1.0.0.10 its arm capsules keep the shoulder tails out of the arms in
  game.
- The body set leaves the outer buttock bare in a deep crouch (8 mm in the sneak
  pose, 28 sitting on the ground, measured over 17 animations), and a simulated
  skirt shows that skin (Sock Hop 1.0.0.1). Don't add capsules there: 1.0.0.2's made
  the run and the sneak walk clip more in game (cause not known). Put under the skirt a
  layer that stays inside the body's set, its weights leaning on the thigh (`tools/cloth_cover.py`
  measures it; in game, no clipping over it on the skirt simulated as drawn, 1.0.0.3).

Default `bodies` requires HUM_F and HUM_M once any custom mesh is present. Available
body prefixes are HUM_F/M/FS/MS, GTY_F/M, DWR_F/M, HFL_F/M, GNO_F/M, DGB_F/M and HRC_F.
Additional supported prefixes are picked up when their files exist. Elves, drow,
half-elves and tieflings inherit human equipment mappings. Strong bodies can
provide half-orc/dragonborn fallbacks, but fit still needs checking. Githyanki,
dwarves, gnomes and halflings need fitted art for a finished outfit on those bodies;
inheritance is not evidence of correct proportions. Bodies without a custom mesh
keep the parent's vanilla look (see below). Check every body you intend to support.

The local EquipmentRaces files define the equipment GUIDs used in generated
templates. They also show that the camp-body parent explicitly disables the
githyanki and dragonborn default race fallback. Supply dedicated meshes for those
races when supporting them; without one they show the parent's own vanilla visual
for that race, not your garment.

### Race map in the generated root template

With custom meshes, the generated root template carries the parent's complete
`Equipment > Visuals` race map and its `ParentRace` entries, not just the fitted
bodies. Vanilla templates and Toolkit-built mods do the same
(`docs/third-party-mod-study.md`, "Body coverage"). The builder reads the map from
the local extracts `reference/game/RootTemplates.lsx` and `RootTemplatesDev.lsx`, which
this command creates from Shared.pak's `Public/Shared/RootTemplates/_merged.lsf` and
`Public/SharedDev/RootTemplates/_merged.lsf`. The chain may cross between them (the
underwear parent is in SharedDev, its root `BASE_ARMOR` in Shared); a template in both is
SharedDev's, as the game loads it later (one template, 2026-11-23):

```powershell
python outfit.py reference --root-templates
```

- **Visuals.** Starting at `parent_template`, the builder walks up `ParentTemplateId`
  to the nearest template with a non-empty Visuals map. It copies that map in the
  parent's order. Each fitted body's entry becomes the outfit's own visual, and
  every other race keeps the parent's vanilla visuals (often 2–4 per race). A fitted
  race the parent doesn't list is appended. With `"keep_parent_visuals": true` in
  `outfit.json`, a fitted race lists the outfit's visual and then the parent's.
- **An item with no mesh that wears a vanilla template's Equipment.** `"equipment_from": "<MapKey>"` in
  `outfit.json` (a probe, not a garment): the generated root template keeps our own MapKey, name, description, icon,
  stats and parent, and its `Equipment` node is a verbatim copy of the named vanilla template's (Slot nodes, Visuals,
  per-hairstyle maps, ParentRace, anything else), read from the same two extracts (a SharedDev template wins over a
  Shared one). A MapKey not in them is an error. It cannot be combined with meshes, needs no art, and has no garment
  review (the review only covers items with a mesh). `projects/harlequin-hattest` uses it to put the vanilla
  `ARM_Hat_Circushat` (`545faeb8-78a1-447c-9a75-f1c23683e599`) in the Underwear slot.
  `"equipment_keep_hair": true` with it drops the copied `Hair` body-part entry, so the wearer's own hair stays.
  In game (Harlequin 1.0.0.39-1.0.0.41): the hat drew in the Underwear slot; with the `Hair` entry the character
  was bald (the per-hairstyle HelmetHair maps brought nothing back in that slot), and without it the hair poked
  through the hat. With camp clothes toggled on the game draws only the underwear, camp clothes and camp shoes, so
  a Helmet-slot hat never shows with a camp outfit [the user, 2026-12-10].
- **A body that wears one of the game's own visuals.** `"vanilla_visuals": {"HUM_M": "<visual resource ID>"}` in
  `outfit.json` puts that visual in the template's race map for a body with no mesh of ours. Nothing of Larian's
  is packed and there is nothing to review; a body named both here and in `art/mesh` is an error. The vanilla
  monocle (`HUM_M_CLT_Headwear_Monocle`) looked right in game this way (Harlequin 1.0.0.42).
- **Races on a human body.** Tieflings, elves and half-elves have no body of their own: they wear a human
  body's meshes through `DefaultParent` (`SAME_BODY` in `bg3outfits/model.py`). Where the parent lists one
  of them with its own visual, it takes the fitted human body's visual too. The underwear parent lists the
  four tiefling races, each with its own vanilla underwear. Without the rule, tieflings drew the vanilla
  underwear instead of the Aerobics bands (1.0.0.20, `docs/validation.md`). The camp parents list none of
  them, so their builds are unchanged. Githyanki, dragonborn and half-orcs also fall back to a human body,
  but they have their own bodies, so they keep the parent's visuals.
- **ParentRace.** This is a per-template race fallback, where the zero GUID means
  "no fallback". The entries come from the nearest template that has any, copied
  unchanged, with two exceptions for a fitted race (2026-11-24):
  - a redirect to another race becomes zero, not dropped;
  - a race with a `DefaultParent` that the parent's `ParentRace` doesn't list gets a zero entry
    (`DEFAULT_PARENT_RACES` in `bg3outfits/model.py`: githyanki, dragonborn, half-orcs, and the races on a
    human body above). Without it the game follows `DefaultParent` and never reads the race's own visual:
    Derethee 1.1.0.19's half-orc clothes drew Body Type 3's mesh in game.

  Of the 511 vanilla templates with ParentRace, none gives a race its own visual and a redirect at the same
  time, and all 514 with a race map pair a `DefaultParent` race's own visual with a ParentRace entry. Check a
  new kind of race-map change against vanilla's pattern, not only against a unit test of our own rule, and compare
  the built map with the parent's as the builder reads it (`reference.race_map`), parsing every `Object` under
  each race key of our template. A regex over the LSX gave false differences twice on the dwarf's build.
- **Which races a parent lists.** A race the parent doesn't list reaches the fit through `DefaultParent`, so it
  wears a HUM_F or HUM_FS item as it stands. A race it lists keeps the parent's visual. The camp parents list
  no tiefling, elf or half-elf; the underwear parent lists the four tiefling races. With a new parent, print
  its map with the races' names before deciding who the item reaches.
- **Failures.** A build with custom meshes stops with an error in three cases: the
  extract is missing, the parent or an ancestor isn't in it, or no ancestor has a
  map. Nothing is guessed. Re-extract after a game update. Builds without custom
  meshes don't read the extract and write no Visuals, so they inherit the parent whole.

Every preset's own parent carries its map:

| Preset | Map from | Races | ParentRace entries |
| --- | --- | --- | --- |
| camp | ARM_Camp_Body | 14 | 4 (GTY, DGB → none) |
| camp-boots | ARM_Camp_Shoes | 14 | 4 |
| leather | ARM_Leather | 14 | 4 |
| chainmail | ARM_ChainMail | 16 (adds half-orc) | 6 |
| plate | ARM_Plate | 14 | 4 |
| robe | ARM_Robe | 14 | 4 |
| gloves | ARM_Gloves_Leather | 12 | 2 |
| head | ARM_Helmet_Leather | 15 | 6 (DGB_F → DGB_M) |
| cloak | ARM_Cloak | 10 | 0 |
| underwear | Underwear_Humans_A (SharedDev) | 20 | 10 (all → none) |

No later module redefines the first nine parents or their ancestors: SharedDev, Gustav,
GustavDev, Honour and GustavX were checked, and the Patch8 HotFix9/10 paks contain
no root templates (2026-11-15). Elves, half-elves and tieflings are absent from all
nine maps; they reach human visuals through `DefaultParent` in EquipmentRaces.

## Paint textures

Read [the outfit art workflow](outfit-art-workflow.md) first. It lists the
verified map conventions, UV and geometry requirements, and what makes fabric read
in game.

Save PNG or TGA files under `art/textures/`:

| Name | Meaning | DDS format |
| --- | --- | --- |
| BM.png | Base color; the values are taken as linear (below) | BC3_UNORM_SRGB |
| NM.png | Linear normal; BG3 uses DirectX-style green (invert Blender's) | BC5_UNORM, or BC3 with `bg3-ag` |
| PM.png | R metallic, G roughness, B white (vanilla about 1.0; purpose unverified) | BC1_UNORM |
| MSK.png | Optional dye mask | BC1_UNORM |

Use a prefix such as `HUM_F_BM.png` for body-specific UV textures. Shared `BM.png`,
`NM.png`, `PM.png` and `MSK.png` fill in missing prefix-specific maps. Bodies that
resolve to the same texture file share one DDS and one TextureBank entry, named after
the first body in `RACES` order, so a body refitted with the same UVs costs only its
GR2s (Derethee's two-body pak: 110 MB before this, 59.2 MB after; `bg3outfits/assets.py`
`shared_textures`, 2026-11-20). An item split from another on the same UV layout reads that item's maps
instead of keeping copies: `"textures_from": "<sibling project>"` in its `material.json` (it must then have no textures
of its own). In a bundle, members whose DDS files are byte for byte the same keep one copy and one TextureBank entry,
and the others' materials are pointed at it (`bg3outfits/bundle.py` `share_textures`; the Tangerine Tide Tee and Skirt
split from the Tee and Skirt item: 104 MB to 54 MB, 2026-12-14). Custom meshes
require BM/NM/PM; the build refuses partial art rather than producing an item with
missing texture references. Materials use vanilla `CHAR_BASE.lsf` and bind the
parameters `basecolor`, `normalmap`, `physicalmap` and optional `MSKColor`.
The shader and parameter names were confirmed from `Materials.pak`.

**BM.png's values reach the game as linear, not sRGB.** texconv takes a PNG without an sRGB chunk as
linear, so writing `BC3_UNORM_SRGB` encodes it: the PNG values 60, 100, 130, 150, 180 and 200 are stored
as 133, 168, 189, 203, 220 and 230, and the game decodes them back to PNG / 255 as a linear value
[measured on the built DDS of three outfits, 2026-11-24 and 2026-11-25]. So a BM is lighter in game, with less
contrast, than a preview that decodes the PNG as sRGB. Every approved outfit was made this way. Don't change the
builder: it would darken all of them. The user's comparison of the two previews with the game is still open.

An optional `art/material.json` configures `shader`, `normal_encoding`, `colors`,
`mask_slots`, `vertex_color_mask`, `glass_suffix`, `skin_suffix`, `two_sided_suffix` and `layer_suffix`. `vertex_color_mask: true` writes
`SupportsVertexColorMask` True. Set it when the mesh carries COLOR_0 hide codes for
other items to act on, such as G = 20 under the boot line for footwear's `Pants` slot
([garment hide regions](outfit-art-workflow.md#garment-hide-regions-pants)). The build
refuses it if the converted mesh has no COLOR_0. In game, the codes didn't hide
anything with the builder's shaders. Vanilla uses VertCut shaders for this, and the
builder offers none. `shader` is `CHAR_BASE` (default), `CHAR_BASE_AlphaTest` or
`CHAR_BASE_AlphaTest_2S` (two-sided cut-out, for fur and fringe) or `CHAR_BASE_AlphaTest_2S_Dither`
(sheer cloth: the same four maps, see-through graded by the BM's alpha; vanilla wears it on `HUM_F_CLT_Shirt_F`,
`Shirt_H` and `Apron_A`, and alpha 0.75 is the Mulhorandi skirt's, picked in game). The build checks that a
cut-out shader's BM alpha has both see-through and solid areas, with colour filled in
beneath the see-through parts; see
[see-through materials](outfit-art-workflow.md#see-through-materials-fur-fringe-feathers). `bg3-ag` uses BC3_UNORM with normal X in alpha and Y in green;
`rg` keeps the original BC5 path. With `bg3-ag`, blue holds the normal's Z, not 0. Colours are linear RGB values named by actual
shader parameters (for example `Cloth_Secondary`). With colours present, the
builder emits a default MaterialPresetBank and assigns the item's `02 Colour`
group without forcing it, so dyes can replace the group. Dye-ready BM textures
should be neutral rather than permanently pink/teal. Mask slots use exact strings
from game data. An item that carries garments cut for different bodies sets what one body's visual does differently in
`"bodies": {"HUM_M": {"mask_slots": [...], "colors": {...}}}`: those two fields only, each replacing the item's own for
that body's visual and material (a skin twin takes its base body's). The item still has one dye preset, holding every
body's channels, so the build refuses a channel two bodies give different defaults. The Harlequin Costume is the worked
example: Body Type 1's bodysuit hides the underwear regions, Body Type 2's suit the torso, arms and legs too
(`projects/harlequin-motley/art/material.json`, 2026-12-10). Derethee's [material.json](../projects/dorothy-outfit/art/material.json)
is a complete example from a released outfit.

`"scalars": {"<parameter>": <number>}` sets the shader's float parameters on the item's cloth material
(`bg3outfits/material.py`). `"Dirt_AO_Sharpness": 0` keeps Karlach's built-in dirt off an item (Y2K jeans 1.0.0.27).

A mesh must follow at least two bones. Divine writes a mesh whose vertices all follow one
bone without bone weights, and unless its Rigid property is set the game draws it at the rest
pose: glasses bound to `Head_M` alone hung in the air while the head moved (Y2K 1.0.0.6 and
1.0.0.7). The builder refuses such a mesh. Join it to a mesh that follows other bones, or give
one hidden vertex a little weight (2/255) of a second bone. Larian's one-bone meshes are Rigid;
that route is untested here.

`glass_suffix` gives an item see-through glass, such as a lens in a frame. With
`"glass_suffix": "_Lens"`, every mesh in the GLB whose name ends in `_Lens` draws on a
second material, the one Larian's monocles use
(`Public/Shared/Assets/Materials/Base/Base_Glass_Simple.lsf`, MaterialType 27), and the
other meshes stay on the item's own. The glass has its own textures,
`Glass_BM.png`, `Glass_NM.png` and `Glass_PM.png` (or `HUM_F_Glass_BM.png`...): the BM's
alpha is how solid the glass is (the monocle's is 0.44 on average, 0.20 to 0.75), the
PM's red is metallic and its green roughness (0 and 0.5 there). Glass takes no dye. The build
refuses a glass set without the setting, the setting without the textures or a matching
mesh, an item that is all glass, a lens that is cloth, and a BM whose mean alpha is
under 0.02 or over 0.98. `tests/test_outfits.py` covers it. In game the item loads and
draws see-through (Y2K 1.0.0.6, `docs/validation.md`). The vanilla shader's compiled code
says how the lens draws [read from the `Base_Glass_Simple` DXBC]: it is blended, opacity is
BM alpha plus 2 x (1 - N.V)^GlassFresnel (3), so it thickens toward grazing angles; what
is under 0.5 solid leaves no depth. Back faces are culled, so a lens needs a front and a
back sheet.

`skin_suffix` gives an item a piece of bare skin, such as a reshaped lower leg above a
heeled shoe. With `"skin_suffix": "_Skin"`, every mesh in the GLB whose name ends in `_Skin`
draws on the material of the body it's worn on, so it should take the character's own skin,
as the shared leg piece of Queen's Garments does; mask the region it replaces. A `_Skin` mesh
in an item without the setting is refused at build: on the item's own material it is drawn in
the dye (the Kunoichi feet came out red in game, 1.0.0.17). Make it from
the local body's own triangles with the body's UVs, and cut it where the hide regions end:
on HUM_F every triangle belongs to exactly one region (`feet` 150, `shins` 36, `knees` 15,
`thighs` 185 in COLOR_0's green), so the cut is clean. Compare its UVs with the body's in the
built GR2 before a build goes in game: cut as positions only, a thigh piece got a provisional
projection and drew patches (Sock Hop 1.0.0.11 and 1.0.0.12). Keep the outer edge's vertices, weights
and normals, and don't split its edges: a midpoint there leaves the thigh's edge once the knee
bends. Such a mesh is derived from Larian's, so its GLB stays out of Git. The builder knows
HUM_F's and TIF_F's materials (`SKIN_MATERIALS` in `bg3outfits/material.py`); it refuses another body,
a suffix no mesh ends in, cloth skin and an item that is all skin. In game the Sock Hop test's
lower leg "looks great" (the user, 1.0.0.1, on an elf).

Tiefling Female wears the HUM_F fit but has a skin of her own, so a HUM_F fit with skin pieces
also gets a tiefling visual (`SKIN_TWINS` in `bg3outfits/model.py`): the same GR2, meshes, cloth
and masks, with the skin pieces on the tiefling body's material (`b3b205a0-...`), mapped to her
race with a "no parent" entry. Without it her bare legs drew human skin (Sock Hop, reported by the
user 2026-11-27). Her legs are within 1-5 mm of HUM_F's and carry the same hide regions, so the
pieces aren't refitted. The Queen set (`qmdrss`) does the same; vanilla's tiefling underwear and
its `_Twitch` variant share one GR2 so. Elves and half-elves draw the HUM_F body itself and need
no twin.

A twin can also have a mesh of its own: `art/mesh/TIF_F.glb` (or `TIF_FS.glb`) beside the base body's GLB. The race then
draws that GR2 instead of a copy of the human one, with the same material settings, maps (shared DDS) and, unless
`cloth_collider.json` names the twin, the base body's cloth colliders. Use it for a piece her tail passes through: the
Kunoichi top's fan, centred on the small of the back, is left out of `TIF_F.glb` (2026-12-06). The builder refuses a
twin's mesh without its base body's, and lets a twin leave the item's `layer_suffix` meshes out. Not yet seen in game
(`docs/validation.md`).

`two_sided_suffix` draws some meshes on both sides. With `"two_sided_suffix": "_Skirt"`, every mesh whose name ends in
`_Skirt` draws on a copy of the item's material (its colours and maps) on `CHAR_BASE_AlphaTest_2S`; the item's own shader
must be `CHAR_BASE_AlphaTest`, and the rest keep it. Use it on a single cloth layer whose inside can show (a skirt), when
the item's other meshes stay one-sided. Never on a mesh that holds its own lining a few millimetres inside: the lining then
draws outward too and fights the layer everywhere (the Sock Hop skirt with its petticoat, test dress E, 2026-11-27); drop
the lining and paint what it showed onto the layer. The builder refuses a suffix no mesh ends in and an item whose meshes
all end in it (give the item the two-sided shader instead). Whether the game's dyes reach the copy is checked in game
(`docs/validation.md`, test dresses F and G).

`layer_suffix` gives one item a second garment on its own maps. With `"layer_suffix": "_Jacket"`, every mesh whose name
ends in `_Jacket` draws on a second material: the item's shader and dye colours, and the maps `Jacket_BM`, `Jacket_NM`,
`Jacket_PM` and `Jacket_MSK` (the suffix without its underscore, then `_`), all but the MSK required. Use it when two
garments that each fill an atlas are one item (Hello Owlie's top, shorts and jacket, 2026-11-30). Both sets must be
painted for the item's one set of colours, since a dye channel has one default for the whole item. The builder refuses a
suffix no mesh ends in and an item whose meshes all end in it. Not yet seen in game (`docs/validation.md`).

## Build, inspect and deploy

```powershell
python outfit.py build ash-court-coat
python outfit.py list projects/ash-court-coat/dist/AshCourtCoat.pak
```

`src/` is regenerated only when marked as owned by the generator. It contains LSX,
text localization, stats and converted art for inspection. The pack stage compiles
public LSX to LSF and global localization XML to LOCA, keeps `meta.lsx` and the
module `english.xml`, and omits generation markers. Stage files must exactly match
the pak listing before it replaces the previous successful pak.

Mesh bank templates/object IDs are obtained by reading the converted GR2 back
through LSLib. Resource UUIDs are deterministically derived from mod UUID and body,
so repeated builds retain visual/material/texture identities. Texture dimensions
come from the generated DDS headers.

**Read a GR2 as stored.** Divine's glTF keeps the GR2's vertex and triangle order
(957 of 957 meshes compared, 2026-11-25 [measured]), so an order or a table can be
checked on the glTF. What the glTF fills in, such as the weights of a one-bone mesh,
needs the GR2 itself. `tools/dump_gr2.ps1` reads it through LSLib.dll:

```powershell
pwsh -NoProfile -File tools/dump_gr2.ps1 -Out <folder> <file.GR2 | folder>... [-List <paths.txt>]
```

Folders are searched for `*.GR2`; `-List` is a text file of paths, one a line. For
each mesh it writes `<stem>@<index>@<mesh>.bin`, little-endian: an int32 vertex
count n, n × float32 (x, y, z, `Color0` red), an int32 index count, the int32
triangle indices, then n × float32 (`Color0` green, blue, alpha). For each GR2 it
writes `<stem>.json`: each mesh's index, name, vertex and triangle counts, colour
maps, `HasBoneWeights`, `NumBoneInfluences`, `UserMeshProperties.Flags` and bound
bones. Mesh names repeat within a file: pick a mesh by the index in its `ObjectID`
(`<GR2>.<mesh>.<index>`), which the file name carries. Vanilla cloth uses more than
red: Robe_C_3's skirt carries blue up to 0.62 and FlamingFist_Scalemail green up to
0.04 (2026-11-27 [measured]); a mesh with no colour map reads 0 in all four. To call
LSLib.dll elsewhere, do as the script does, in PowerShell 7: load `LSLibNative.dll`
and `granny2.dll` with `[System.Runtime.InteropServices.NativeLibrary]::Load`, set
the current directory and `APP_CONTEXT_BASE_DIRECTORY` to
`tools/external/lslib/Packed/Tools`, then `Add-Type` C# that calls
`LSLib.Granny.GR2Utils.LoadModel`, referencing `LSLib.dll` and
`OpenTK.Mathematics.dll` and passing `-nowarn:CS1701,CS1702`.

Visual, material and texture banks are written to
`Public/<Module>/Content/[PAK]_<Module>/`. Every vanilla bank listed from the
local game packages (2,543 files) and every bank in 39 installed third-party
outfit/equipment mods sits inside a `[PAK]_*` folder below `Content/`; file
names within it are arbitrary. Loose `Content/*.lsf` files pack and convert
without error, but the item then appears with its name and stats and no
equipped mesh.

The root template inherits its vanilla world-drop visual/physics. Custom garment
resources are assigned through equipment mappings; they do not replace the folded
item that appears when the item is dropped.

`dist/build.json` records source/pak hashes, the local dependency and packed paths.
The deployed item is enabled only after the package's UUID and required files have
been checked. Existing mods are retained; existing ModOrder lists are updated when
present. First-write profile and previous-pak backups are preserved.

Close BG3, then use `python outfit.py deploy <slug>` when ready to test in game.
Test the tutorial chest in a fresh save or an appropriate chest-spawning setup.
A finished item still needs in-game checks of item naming, slot behavior, AC,
body/race fit, animations, normals, transparency, dyes and clipping.

### Publish through the Larian Toolkit

mod.io takes mods only from Larian's Toolkit, so a release goes through a Toolkit
project. The Toolkit packs its workspace in the game's `Data` folder verbatim; this
repository's pak is for local testing only.

1. Create the project in the Toolkit. It names the module folder `<Name>_<UUID>` and
   picks the UUID. Put that folder in `module` and its UUID in `uuid` (in
   `bundle.json` or `outfit.json`), then rebuild. The Toolkit's identity wins because
   the Toolkit publishes under it. Resource banks then go to `Content/[PAK]_<Name>`,
   the folder the Toolkit creates.
   After the identity changes, retire the earlier test pak and its profile entry by hand (game and Toolkit closed,
   with a backup): `outfit.py deploy` retires a renamed folder, not a changed UUID, and both copies would load
   (Harlequin, 2026-12-01). `outfit.py deploy` also fails with WinError 5 while the Toolkit is open, since
   `Glasses.exe` holds the installed pak.
2. Close the game and the Toolkit, then preview and copy:

   ```powershell
   python outfit.py toolkit dorothy            # lists what would change; writes nothing
   python outfit.py toolkit dorothy --apply
   ```

   The command copies exactly what the verified pak ships into `Data/Public/<Folder>`
   and `Data/Mods/<Folder>`. It skips the top-level `Localization/` LOCA: Publish
   Local packs only `Mods/<Folder>/Localization`, which carries the same strings. It
   keeps the Toolkit's `meta.lsx` (publish version, dependency MD5s) and sets only
   the name, author, description and version. It refuses to lower the version: each
   Publish Local adds one to the build number, so raise the version in the manifest
   and rebuild first. It never deletes; it lists workspace files the pak lacks as
   `EXTRA`, because Publish Local would pack them too. Replaced files and the old
   `meta.lsx` are backed up under `projects/<slug>/toolkit-backup/`.
   After any rebuild it reports every LSF as changed: Divine doesn't write LSF
   byte-identically from run to run, though the converted content is the same
   (checked on all 17 of Derethee's, 2026-11-20).
3. In the Toolkit, use Project Settings, then Publish Local. It writes
   `<Folder>.pak` into the game's Mods folder. Compare that pak's listing with this
   repository's pak before uploading. Derethee's first one (2026-11-20) matched it,
   apart from these expected differences:
   - it has no top-level `.loca`
   - `GUI/metadata.lsf` is re-saved with the same entries
   - `meta.lsx` has the next build number, the pak's MD5 and two `Script` entries,
     as every Toolkit mod has

   The Toolkit writes the last two back into its workspace, and the sync keeps its
   `meta.lsx` as it finds it. Since the workspace is now a build ahead, raise the
   manifest's version before the next sync.

The mod's publish logo, the image on its mod.io page, comes from the one PNG in
the project's `art/modio/` folder (the bundle's own folder for a bundle). It must be
16:9, at least 512 × 288 and at most 8 MB; mod.io's API documentation sets those
limits. The build packs it unchanged as `Mods/<Folder>/mod_publish_logo.png`, where
all 11 mods studied under `reference/game/mods` ship theirs. The sync also copies it
to `Projects/<Folder>/thumbnail.png`, where Bagception keeps its copy for the
Toolkit. A bundle's hash covers its `art/modio/` but not the rest of its `art/`, so
promo drafts there don't force a rebuild. `projects/dorothy/thumbnail-brief.md` is a
worked brief for one.

Loose files in `Data` are loaded by the game (Bagception's handbook). Once synced,
the workspace can supply files that a pak lacks, so judge a pak by its listing, not
by how the game looks on this machine. Never test with two paks of one module in the
Mods folder.

The stats need no Toolkit editor copy to ship: Bagception published
`Stats/Generated` files without one. The Toolkit's Stats Editor works on its own copy
under `Data/Editor/Mods/<Folder>`, though (the bg3-data MCP's notes), so don't edit
stats there unless that copy has been generated and checked. The bg3-data MCP's `bg3_toolkit_export` and
`bg3_toolkit_check` make and compare it.

**Audit a Publish Local pak** with `python tools/audit_publish_local.py <slug>`: it extracts the Mods-folder pak and
`dist/`'s, compares every file by SHA-256, flags anything beyond the Toolkit's own three differences, and prints the
Version64, MD5 and PublishHandle for the profile entry.

**The Outfit Pack carries each member outfit's item templates under the same UUIDs.** With both enabled the copy that
loads later wins, so a member's test build shows nothing new until the pack is rebuilt and installed too (Mosh Pit
1.0.0.14: Karlach drew the vanilla camp clothes). Build, install and sync the pack with every member build; the user
publishes both together.

### Release on mod.io

Directions from Bagception's and More Hirelings' releases
(`C:\src\Bagception\docs\developer-handbook.md`,
`C:\src\MoreHirelings\docs\publishing\modio-publishing-2.md`) and Larian's
[publishing guide](https://docs.baldursgate3.game/Getting_Started%3A_Publishing_a_Mod).
The listing copy lives with the project: `projects/dorothy/publishing/modio-listing.md`
is a worked one. A new listing starts from `docs/modio-listing-template.md`: the Sock Hop
page's format and voice, a general description with no caveats unless glaring (the user,
2026-11-27). `projects/sock-hop/publishing/modio-listing.md` is the template filled in. `python tools/build_listing_html.py <listing.md>` writes its full
description as HTML for mod.io's description field (`--check` reports a stale copy).

**Before the Toolkit**

1. Settle the listing. The mod.io summary allows 250 characters. Keep the manifest's
   `description`, which the in-game Mod Manager shows, in step with it.
   - **Thumbnail format, every outfit** (the user, 2026-11-20): an example character
     wearing the outfit, beside each item shown on its own and named with its in-game
     name, under the mod's title. `projects/dorothy/art/modio/` is the model, and
     `docs/modio-thumbnail-template.md` is the brief to fill in for each outfit. A scene
     can still go in the gallery. mod.io takes a JPG or PNG of at most 8 MB and at
     least 512 × 288, preferably 16:9; ship 1920 × 1080 PNG and check it at 320 × 180.
   - **Other body types, every outfit** (the user, 2026-11-25): the full description has a
     short section asking players who want another body type to post a comment in the
     page's Discussion area, and saying it will be considered if enough are interested.
     Fitting every body before the first release is too much work. Promise nothing more.
     `projects/y2k/publishing/modio-listing.md` ("Want another body type?") has the wording;
     change the bodies it names to the outfit's own.
2. Test the exact content in game first: the Toolkit's last Publish Local pak, with
   no second pak of the module in the Mods folder.
3. If the manifest changed, raise its version above the workspace's, rebuild, and
   sync (`python outfit.py toolkit <slug> --apply`) with the game and the Toolkit
   closed.

**Publish from the Toolkit** (the user's step, or the bg3-data MCP's `bg3_toolkit_ui`
publish, only when the user asks)

4. Open the project, go to Project Settings, and sign in to mod.io. The button reads
   Logout once signed in. Check the Name, Author, Description and thumbnail.
5. Click Publish. If it is disabled, run Publish Local first in the same Toolkit
   session; that run stamps one more build number, which is expected (Bagception,
   1.0.0.18 tested, 1.0.0.19 published).
6. The Toolkit uploads the package, creates the mod.io page, and writes the module's
   `PublishHandle` (its mod.io ID) into the workspace's `meta.lsx`. The sync keeps that
   file, so later syncs keep the handle. Close the Toolkit.
7. Audit the uploaded pak, which Publish also leaves in the Mods folder, against this
   repository's build, as for any Publish Local: only the top-level `.loca`, the
   re-saved `GUI/metadata.lsf` and `meta.lsx` may differ. Then raise the profile entry
   to the published version. Publish adds one to the build number as Publish Local
   does, and writes that `Version64` into the workspace's `meta.lsx` beside the handle
   (Derethee 1.0.0.31, `docs/validation.md`). Back up the uploaded pak: the next
   Publish Local replaces it.

**Finish the page on mod.io.** The Toolkit's upload makes a page that is neither live
nor public. Under your mods, edit it:

8. Paste the summary and the description HTML (everything below its comment). Upload
   the logo: the page's image is stored on mod.io, separately from the pak's. Set the
   tags and add the gallery images.
9. Under Files, wait for the upload to pass scanning, paste the release note as its
   changelog, select it as the live file and use Go live.
10. Set visibility to **Public**. More Hirelings 1.x went live as Private: live, but
    visible only to its author.
11. Record the mod.io ID, the URL, the version and the date in the listing's release
    record.

**Afterwards**

- Post the release on Patreon (the user, 2026-12-04): the `bg3-mod-publish` skill's `references/patreon.md`,
  "A post for every mod that goes live", has the template.

12. The Mod Manager card shows the cover and the full description only once the mod
    is on mod.io (More Hirelings 2). To test the mod.io download, move the Toolkit's
    local pak out of the Mods folder first: the download arrives under another file
    name, and two paks of one module must never load together.
13. Commit the listing, its HTML and the release record.

### Release on Nexus Mods

Only the Outfit Pack (`projects/outfit-pack`) goes to Nexus Mods; the single outfits stay on mod.io only (the user,
2026-12-01). Besides the thumbnail, a Nexus page takes a wide header banner: **1300 × 372 px** (the user, 2026-12-01).
Keep the banner's art generic, like the pack's thumbnail and wardrobe icon, so new outfits never make it out of date.
Save it in `projects/outfit-pack/art/nexus/`, strip its metadata, and check it at half size.
The Nexus description links every outfit in its wardrobe list to that outfit's own mod.io page, so players who want
one set can get it on its own (the user, 2026-12-08). Keep the links when an outfit joins or changes
(`bg3-mod-publish` `references/update-checklist.md`, Nexus).

### Vanilla references

For other vanilla references, search a package without unpacking all its contents:

```powershell
python outfit.py reference --package Shared --search EquipmentRaces
python outfit.py reference --package Models --search HUM_F_ARM_Leather --limit 20
```

`reference` reads base package contents, not a merged hotfix view. Check relevant
patches if a later update changes an asset; rerun `reference --root-templates` so
generated race maps follow the installed game. Extract helpers restrict game data to
`reference/game/`; full vanilla extracts and other authors' mods must stay out of Git.

Path quirks (handbook 2026-12-10, "A mod's mesh names can lead to the Larian garment it was cut from"):
- `bg3outfits.reference.extract(package, internal, destination)` takes the destination *file* path, not a folder.
- Divine's `convert-resources` needs absolute paths.
- In a headless Blender script a relative output path resolves against `C:\`, not the repo (a stray
  `C:\reference\game\...` folder already holds older renders). Build output paths from the repo root.

Reading Larian's garment files (handbook 2026-12-12, "Larian's own clothes in the parts catalogue"):
- Larian's colour and normal maps are virtual textures, not DDS beside the GR2. `tools/catalog/read_vt.ps1` (pwsh,
  LSLib) exports their layers. The normal and physical layers start at level 1, not 0.
- A vanilla visual lists LOD1 to 4 as objects of their own: draw LOD0 only.
- The cloth proxy has an object entry in a vanilla visual (Toolkit-made mods leave it out): do not draw it.
- Some skirts are two shells on one surface facing opposite ways. They z-fight in a render unless back faces are
  culled (`tools/catalog/run.py --vanilla` culls them).
