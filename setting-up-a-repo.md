# Setting up a repo for Baldur's Gate 3 outfits and armour

This is the list of tools, files, and game-data rules for a Linux repo that builds original Baldur's Gate 3 clothes and armour. It matches the workshop in this directory. Versions below are the ones that already run here.

The official Toolkit is a Windows application. This setup does not use it. Divine, from LSLib, packs the mod.

## What the game is for

Baldur's Gate 3 does not have to be installed to model, to export a mesh, to convert textures, or to pack a `.pak`. Blender, Divine, and texconv are enough for that.

The game install is the source of the vanilla body meshes and their skeletons. Weight transfer needs those. Without them you can block out a shape, and you cannot skin it to a race body. Playing the result also needs the game, a Mods folder, and `modsettings.lsx`. Close the game before you copy a pak in. A running game locks the file.

A clothes or armour mod is a data mod. It does not need the Script Extender.

## Machine

- Python 3. The commands in this repo are `python3 outfit.py` and `python3 -m unittest`.
- Proton, from Steam. This repo uses Proton Experimental at `~/.local/share/Steam/steamapps/common/Proton - Experimental/proton`. Its `files/bin/wine` runs the Windows tools. A system Wine package is unnecessary.
- A few hundred megabytes for portable Blender, the Windows .NET 8 runtime, and a Proton prefix. The prefix for this repo is `tools/external/proton-prefix/pfx`. The first wine launch creates it.
- Optional: a Baldur's Gate 3 install, recorded as `game_dir`.
- Optional, for installing into a profile: the Larian player folder. On this machine that is `~/.local/share/Larian Studios/Baldur's Gate 3/`, with mods in `Mods/` and the profile at `PlayerProfiles/Public/modsettings.lsx`.

Host .NET is not a substitute for the Windows runtime. Divine's `runtimeconfig` asks for `Microsoft.NETCore.App` 8.0. Calling `Divine.dll` with Linux `dotnet` also dies in path checking, described below.

ImageMagick on this machine writes DXT1 and DXT5 only. Normal maps need BC5, so texconv stays in the toolchain even if ImageMagick is installed.

## Tools to vendor

Put downloads in `tools/external/` and do not commit that directory. Re-download on a new machine. `tools/bin/` holds small wrappers that are part of the repo.

| Tool | Used here | Job |
| --- | --- | --- |
| Blender 4.5 LTS (4.5.14) | `tools/external/blender-4.5.14-linux-x64/` | Modeling. Launch `tools/bin/blender` so config stays inside the repo. |
| Norbyte `dos2de_collada_exporter` | cloned under `tools/external/` | Exports glTF and asks Divine to write GR2. |
| LSLib ExportTool v1.20.4 | `tools/external/lslib/Packed/` | `Divine.dll`: pak, LSX to LSF, XML to loca, model conversion. The zip includes `granny2.dll`. |
| .NET runtime 8.0.31, Windows x64, portable | `tools/external/dotnet-win/dotnet.exe` | Runs Divine under wine. |
| DirectXTex `texconv.exe`, May 2026 | `tools/external/texconv.exe` | DDS. BC3 base color, BC5 normals, BC1 physical map and dye mask. |

Stay on Blender 4.5. The exporter's Collada path is gone in Blender 5, and the GR2 path this repo uses is glTF.

`granny2.dll` has to sit beside `Divine.dll` (`Packed/Tools/granny2.dll`). The zip ships it one directory up, at `Packed/granny2.dll`. Symlink it. GR2 conversion loads that DLL. A mesh with no skin is rejected inside LSLib's glTF importer, which at least shows the DLL loaded.

### Blender addon on Linux

The addon's Divine preference is one command string, run without a shell. A path with spaces, or a wrapper script plus arguments, will not split. Patch that call to `shlex.split` before you point `lslib_path` at `tools/bin/divine`.

`python3 outfit.py install` does that patch, symlinks the addon into `tools/external/blender-scripts/addons/`, sets `lslib_path`, and turns GR2 export on. User config is `BLENDER_USER_CONFIG`, `BLENDER_USER_SCRIPTS`, and `BLENDER_USER_DATAFILES` under `tools/external/`, so a system Blender install is untouched.

Export settings that match this build:

- Game: Baldur's Gate 3.
- Flip meshes on the X axis: off.
- Y-up conversion: on. The pack step passes Divine `-e apply-basis-transforms`.

### Divine on Linux

Do not start Divine with `proton run`. That helper writes stdout and stderr to its own log, and it launches `steam.exe` in front of your program. Call `files/bin/wine` yourself with `WINEPREFIX` set to the prefix above.

Do not pass Linux absolute paths such as `/tmp/foo` straight into Divine 1.20.4. `TryToValidatePath` treats them as relative URIs and throws `InvalidOperationException: This operation is not supported for a relative URI`. The wrapper turns absolute arguments into `Z:\...` paths. `dotnet.exe` can be the Linux path, because wine executes it. `Divine.dll` and every file argument must be a `Z:\` path.

`ntsync: up and running.` on stderr is Proton. It is not a Divine failure.

Useful actions, all with `-g bg3`:

- `create-package -s <stage> -d <pak>`
- `list-package -s <pak>` (one `path<TAB>size<TAB>0` line per file; wine may emit UTF-16)
- `convert-resource` with `-o lsf` or `-o lsx`
- `convert-loca`
- `convert-model` with `-i glb|gltf|dae -o gr2 -e apply-basis-transforms`
- `extract-single-file -s <pak> -d <outfile> -f "<path inside the pak>"`

Log levels Divine accepts include `off`, `fatal`, `error`, `warn`, `info`, `debug`, `trace`, and `all`. The value `warning` is rejected.

## Repository layout

```
outfit.py                 CLI
bg3outfits/               generator, pack, deploy
tests/                    unit tests, no Divine
dirs.example.json         committed path template
dirs.json                 local paths, gitignored
docs/
projects/<slug>/
  outfit.json             source of truth
  art/mesh/               HUM_F.glb and the other bodies
  art/textures/           PNG or TGA
  art/icon/
  src/                    generated, deleted and rewritten every build
  dist/<Module>.pak
tools/bin/                divine, texconv, blender wrappers
tools/external/           downloads and the Proton prefix, gitignored
reference/game/           extracted vanilla bodies, gitignored
```

One outfit is one mod. The folder name is a slug (`ash-court-coat`). The module name is PascalCase (`AshCourtCoat`) and must start with a letter. `write_generated` deletes `src/` and writes it from `outfit.json`. Hand-edits under `src/` do not survive a build.

`dirs.json` fields:

| Field | Meaning |
| --- | --- |
| `author` | Written into `meta.lsx`. This repo defaults to `djgLXXII`. |
| `game_dir` | Baldur's Gate 3 install. Empty until you have one. |
| `mod_dir` | Where deploy copies the pak. |
| `profile_dir` | Folder that contains `modsettings.lsx`. |
| `proton` | Path to the Proton script whose `files/bin/wine` you will call. |

## Keep out of git

Ignore `tools/external/`, `dirs.json`, `*.pak`, `reference/game/`, and the Proton prefix. Also ignore Python caches.

Do not commit Larian meshes, textures, or templates. Do not commit `granny2.dll` on its own, and do not commit files unpacked from someone else's mod. Study extracts belong in `/tmp`. Those paks are useful for checking ids. They are not source.

## What an outfit pak contains

Authored LSX uses `major="4" minor="8" revision="0" build="500"`. Leave `bswap_guids` and `lslib_meta` off the source. Divine swaps GUIDs when it compiles LSX to LSF.

Public `.lsx` is compiled to `.lsf` and the `.lsx` is removed from the stage. The same for `Localization/English/<Module>.xml` to `.loca`. `Mods/<Module>/meta.lsx` stays LSX. Skip anything under a `GUI` path if you add interface files later.

A data-only pak that this repo has packed contains:

- `Mods/<Module>/meta.lsx`
- `Mods/<Module>/Localization/English/english.xml`
- `Localization/English/<Module>.loca`
- `Public/<Module>/RootTemplates/<template-uuid>.lsf`
- `Public/<Module>/Stats/Generated/Data/Armor.txt`
- `Public/<Module>/Stats/Generated/TreasureTable.txt`

With a mesh and textures, the stage also gets `Public/<Module>/Assets/*.GR2`, `*.DDS`, and compiled `Content/Visuals.lsf`, `Materials.lsf`, and `Textures.lsf`.

Ship one root-template file per item, named `<uuid>.lsf`. A shipped camp-clothes mod does it that way. The Toolkit name `_merged.lsf` is not what this generator writes.

### meta.lsx

`ModuleInfo` needs `Author`, `Name`, `Folder` (the module name), `UUID`, `Description`, and `Version64`. PublishVersion repeats `Version64`. Target mode is `Story`.

`Version64` packs four integers:

```
major << 55 | minor << 47 | revision << 31 | build
```

`1.0.0.0` is `36028797018963968`. `1.0.0.2` is `36028797018963970`.

Depend on GustavX as it appears in the local profile, not on a higher version copied from another mod. On this machine that is folder `GustavX`, UUID `cb555efe-2d9e-131f-8195-a89329d218ea`, `Version64` `36028797018963968`.

### Names

Write the display name and description twice, with the same text and the same handles:

- `Localization/English/<Module>.xml` (compiled to `.loca`)
- `Mods/<Module>/Localization/English/english.xml`

A handle is `h` plus a UUID whose `-` characters are `g`. Example: `ha86b2ccag9495g083fgad32g4bc47d3bc676`. Version on the `<content>` element can be `1`.

### Stats, clothes, and armour

`Armor.txt` entries are `type "Armor"`. `data "RootTemplate"` is the template UUID, not a name.

Clothes in this repo inherit a vanilla entry and only override the template, price, rarity, and weight:

```
new entry "ARM_<Module>"
type "Armor"
using "ARM_Camp_Body"
data "RootTemplate" "<template-uuid>"
data "ValueOverride" "1"
data "Rarity" "Uncommon"
data "Weight" "1"
```

Do not also set `Slot`, `ArmorType`, or `ArmorClass` when the parent already defines them. Camp clothes have no armour class. They use the clothing slot.

| Slot | Stats parent | Root `ParentTemplateId` | Checked against a local mod |
| --- | --- | --- | --- |
| `body`, `camp` | `ARM_Camp_Body` | `f369f4fa-2da7-4693-a147-16cfaf02bca5` | Yes |
| `boots` | `ARM_Camp_Shoes` | `969bab00-b269-46a5-a7e9-dd4887814719` | Yes |
| `gloves` | `_Gloves` | unset | No |
| `head` | `_Helmet` | unset | No |
| `cloak` | `_Cloak` | unset | No |

`build` refuses gloves, head, and cloak until `parent_template` in `outfit.json` is a vanilla root of that slot. Those three parents were not in the sample pak. Confirm them from an unpacked `Shared` stats file or from a root template you extracted yourself before you treat them as done.

Combat armour is a different parent. Pick a real armour entry of the class you want (leather, chain, a robe, and so on), set `using` to that entry, and set `ArmorClass` only when you mean to override the parent. This generator does not write combat stats. Edit `Armor.txt` after you know the parent, or teach the generator a parent you have actually extracted.

The first drop merges into the vanilla table `TUT_Chest_Potions`:

```
new treasuretable "TUT_Chest_Potions"
CanMerge 1
new subtable "1,1"
object category "I_ARM_<Module>",1,0,0,0,0,0,0,0
```

The item name in the treasure line is `I_` plus the stats entry. In game, look in the tutorial chest.

The icon field starts as the vanilla name `Item_ARM_Leather_3`. A custom icon needs an atlas. A loose PNG in `art/icon/` is not an icon the game will show.

### Root template

Region `Templates`, node `GameObjects`, `Type` `item`. `MapKey` is the template UUID. `Stats` is the `Armor.txt` entry. `DisplayName` and `Description` are the localization handles. `ParentTemplateId` is the vanilla item you inherit (physics, drop mesh, equip flags).

With no mesh, omit `VisualTemplate` and leave `Equipment` empty so the parent visuals show through.

With meshes, set `VisualTemplate` to one of your visual UUIDs, and add `Equipment` / `Visuals`. Each race is an `Object` node with `key="MapKey"`. `MapKey` is the race UUID (editor form, not byte-swapped). The child `MapValue` / `Object` is your visual UUID. Do not add a `Slot` child under `Equipment`. Shipped camp-clothes templates do not have one.

### Meshes

One skinned mesh per body. File name is the body prefix: `art/mesh/HUM_F.glb` (also `.gltf`, `.dae`, `.gr2`). The object inside the file is `{PREFIX}_ARM_{Module}_Body`, for example `HUM_F_ARM_AshCourtCoat_Body`.

Default bodies are human female and human male. Other prefixes are picked up when the file exists.

| Prefix | Body | If you ship no mesh |
| --- | --- | --- |
| `HUM_F`, `HUM_M` | Human female, human male | Required if the outfit is for humanoid player bodies |
| `HUM_FS`, `HUM_MS` | Strong female, strong male | Half-orcs and dragonborn inherit these |
| `GTY_F`, `GTY_M` | Githyanki | No inheritance. They need their own mesh |
| `DWR_F`, `DWR_M` | Dwarf | No inheritance |
| `HFL_F`, `HFL_M` | Halfling | No inheritance |
| `GNO_F`, `GNO_M` | Gnome | No inheritance |
| `DGB_F`, `DGB_M` | Dragonborn | Inherits strong if you authored `HUM_FS` / `HUM_MS` |

Elves, half-elves, drow, and tieflings inherit the human body. Race UUIDs are the Guid column on the bg3.wiki page Modding:Race_UUID.

Model on the matching vanilla body and transfer weights. One material. The material bank points that material at `Public/Shared/Assets/Materials/Characters/CHAR_BASE.lsf` with `MaterialType` 4. Texture parameters are `basecolor`, `normalmap`, `physicalmap`, and `MSKColor`. Vertex-colour masking is left off.

Asset paths in the banks are `Public/<Module>/Assets/<file>`.

### Textures

PNG or TGA in `art/textures/`:

| File | Map | texconv format |
| --- | --- | --- |
| `HUM_F_BM.png`, or a shared `BM.png` | Base color, sRGB | `BC3_UNORM_SRGB` |
| `*_NM.png` | OpenGL normal, linear | `BC5_UNORM` |
| `*_PM.png` | R metallic, G roughness, B ambient occlusion | `BC1_UNORM` |
| `*_MSK.png` | Dye mask, optional | `BC1_UNORM` |

A shared `BM.png` (and the same for `NM`, `PM`, `MSK`) fills every body that has no prefix-specific file.

## Deploy

Copy the pak into `mod_dir` and insert a `ModuleShortDesc` under the Mods node in `modsettings.lsx`. UUID type is `guid`. If that UUID is already listed, replace the node. The first write copies the profile to `modsettings.lsx.pre-outfits` and does not overwrite that backup.

Do this only for a pak whose listing contains `meta.lsx`, the English `.loca`, `Armor.txt`, and `RootTemplates/<uuid>.lsf`.

## Done when

1. `python3 outfit.py doctor --run` shows Divine answering `--help`. The game-install row may still be missing.
2. `python3 -m unittest tests.test_outfits -v` passes. Those tests never launch Divine.
3. A temp-directory `build` of an outfit with no mesh produces a pak, and `list-package` shows the six paths above.
4. Blender's BG3 exporter is enabled and its LSLib path is `tools/bin/divine`.
5. `game_dir` is set before anyone tries to transfer weights.

Still open, and worth saying in the repo so nobody treats them as finished:

- No skinned mesh has been converted to GR2 and packed. Granny loads. That is the whole of the mesh test so far.
- Visual-bank XML follows the usual toolkit shape. The camp-clothes pak used as a reference has no `Content/` files, so those banks are untested in game.
- Gloves, head, cloak, and combat-armour parents are not extracted yet.
