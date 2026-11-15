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

These names/IDs were checked in this installation's Shared.pak Armor.txt and
RootTemplates. The generic `ARM_Camp_Shoes` root differs from the Linux guide's
example. Gloves/head/cloak now use real item entries, rather than unverified
underscored stats parents. Inheritance includes the parent's effects and costs;
check those before choosing a different `using`/`parent_template` pair.

`value`, `rarity`, `weight`, `description` and `name` are editable. Combat body
items can override `armor_class`; leave it `null` to inherit. Camp items reject AC
overrides. `version` is `[major, minor, revision, build]` and becomes BG3 Version64.
`treasure_table` defaults to `TUT_Chest_Potions`.

An optional project-root `loot.json` controls delivery. Without it, the item is
added directly to the configured treasure table. `delivery: "none"` suppresses
that addition. `delivery: "container"` adds a named backpack with its own stable
template UUID, localization handles and `items` list of stats names. Each listed
item receives a separate guaranteed subtable so the bag contains all of them.
Companion dependencies use `Folder`, `Name`, `UUID` and `Version64`; deployment
checks that they are enabled at the required version. See the two Neon projects'
`loot.json` files for a complete pair: deploy NeonLeggings before NeonLeotard.

For a single mod containing multiple items, use a project-root `bundle.json`
with `module`, `name`, `author`, `description`, `uuid`, `version` and a `projects`
list of sibling authored project slugs. `python outfit.py build neon-campwear`
merges the Neon pair into one public module, one localization bank and one metadata
record. Source resource/item UUIDs are retained, internal companion dependencies
are removed, and asset paths are rewritten to the combined module. Deploying this
bundle backs up and retires its members' separate paks and companion enablements.
Use this bundle for the Neon pair; the split deployment above is historical.

Module metadata includes the standard empty level fields, MD5, FileSize,
NumPlayers and PublishHandle fields. PublishVersion is a child of ModuleInfo;
dependency UUIDs are typed `guid`. A local mod uses PublishHandle 0 and is not a
published mod.io catalogue entry. Its metadata follows the installed vanilla and
Tutorial Chest modules and the
[BG3ModManager author's template](https://github.com/LaughingLeader/BG3ModdingTools/blob/master/.vscode/BaldursGate3.code-snippets).

The generator starts with vanilla icon `Item_ARM_Leather_3`. A PNG under `art/icon/`
is source artwork only: a custom inventory icon needs an atlas/metadata pipeline,
which is not implemented here yet.

## Fit and skin original art

Reference extracts and ready-to-open `.blend` scenes live in `reference/game/bodies/`.
Each prepared scene contains its vanilla body mesh, its skeleton, and hidden lower
LOD meshes. Original GR2 and intermediate glTF/bin files remain alongside it.
The addon preserves LSLib bone order metadata when importing glTF.

```powershell
python outfit.py reference --bodies HUM_F HUM_M HUM_FS HUM_MS --blend
python outfit.py blender reference/game/bodies/HUM_F/HUM_F_reference.blend
```

Save your own work under the project's `art/source/`, and keep vanilla geometry
as a local fitting reference. Model the garment on the matching body; transfer
weights from the high-detail body and use its armature. Preserve bone names,
ordering and bind pose. Test deformations at shoulders, elbows, hips and knees.
Keep reference meshes out of the export selection and out of committed `.blend`
source files; a local working blend containing Larian geometry belongs under
`reference/game/` until that geometry is removed.

Export one skinned mesh and one material per body. Use the object name
`{PREFIX}_ARM_{Module}_Body`, for example `HUM_F_ARM_AshCourtCoat_Body`. Put the
export in `art/mesh/HUM_F.glb` or `HUM_F.gr2`. `.gltf` with its `.bin` buffers and
`.dae` are also accepted by the builder. For GLB, use Blender's glTF exporter with
the BG3 addon enabled; for GR2, use **File > Export > DOS2/BG3 via glTF**. Include
the garment and matching armature in the selection. Game is BG3, X-flip is off,
and GR2 Y-up conversion is on. Save a GLB if you want the builder to run Divine's
conversion, or export a GR2 directly with the addon. Do not keep both formats for
the same prefix in `art/mesh/`.

Default `bodies` requires HUM_F and HUM_M once any custom mesh is present. Available
body prefixes are HUM_F/M/FS/MS, GTY_F/M, DWR_F/M, HFL_F/M, GNO_F/M and DGB_F/M.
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
the local extract `reference/game/RootTemplates.lsx`, which this command creates
from Shared.pak's `Public/Shared/RootTemplates/_merged.lsf`:

```powershell
python outfit.py reference --root-templates
```

- **Visuals.** Starting at `parent_template`, the builder walks up `ParentTemplateId`
  to the nearest template with a non-empty Visuals map. It copies that map in the
  parent's order. Each fitted body's entry becomes the outfit's own visual, and
  every other race keeps the parent's vanilla visuals (often 2–4 per race). A fitted
  race the parent doesn't list is appended.
- **ParentRace.** This is a per-template race fallback, where the zero GUID means
  "no fallback". The entries come from the nearest template that has any, copied
  unchanged, with one exception. When a fitted race has a non-zero redirect to another
  race, the redirect is dropped. Of the 511 vanilla templates with ParentRace, none
  gives a race its own visual and a redirect at the same time.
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

No later module redefines these parents or their ancestors: SharedDev, Gustav,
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
| BM.png | Base color, sRGB | BC3_UNORM_SRGB |
| NM.png | Linear normal; BG3 uses DirectX-style green (invert Blender's) | BC5_UNORM, or BC3 with `bg3-ag` |
| PM.png | R metallic, G roughness, B white (vanilla about 1.0; purpose unverified) | BC1_UNORM |
| MSK.png | Optional dye mask | BC1_UNORM |

Use a prefix such as `HUM_F_BM.png` for body-specific UV textures. Shared `BM.png`,
`NM.png`, `PM.png` and `MSK.png` fill in missing prefix-specific maps. Custom meshes
require BM/NM/PM; the build refuses partial art rather than producing an item with
missing texture references. Materials use vanilla `CHAR_BASE.lsf` and bind the
parameters `basecolor`, `normalmap`, `physicalmap` and optional `MSKColor`.
The shader and parameter names were confirmed from `Materials.pak`.

An optional `art/material.json` configures `shader`, `normal_encoding`, `colors` and
`mask_slots`. `shader` is `CHAR_BASE` (default), `CHAR_BASE_AlphaTest` or
`CHAR_BASE_AlphaTest_2S` (two-sided cut-out, for fur and fringe). The build checks that a
cut-out shader's BM alpha has both see-through and solid areas, with colour filled in
beneath the see-through parts; see
[see-through materials](outfit-art-workflow.md#see-through-materials-fur-fringe-feathers). `bg3-ag` uses BC3_UNORM with normal X in alpha and Y in green;
`rg` keeps the original BC5 path. With `bg3-ag`, blue holds the normal's Z, not 0. Colours are linear RGB values named by actual
shader parameters (for example `Cloth_Secondary`). With colours present, the
builder emits a default MaterialPresetBank and assigns the item's `02 Colour`
group without forcing it, so dyes can replace the group. Dye-ready BM textures
should be neutral rather than permanently pink/teal. Mask slots use exact strings
from game data. The [Neon campwear source](../projects/neon-leotard/README.md)
provides a complete example and records its current validation limits.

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

For other vanilla references, search a package without unpacking all its contents:

```powershell
python outfit.py reference --package Shared --search EquipmentRaces
python outfit.py reference --package Models --search HUM_F_ARM_Leather --limit 20
```

`reference` reads base package contents, not a merged hotfix view. Check relevant
patches if a later update changes an asset; rerun `reference --root-templates` so
generated race maps follow the installed game. Extract helpers restrict game data to
`reference/game/`; full vanilla extracts and other authors' mods must stay out of Git.
