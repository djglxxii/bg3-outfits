# Baldur's Gate 3 outfit workshop

Windows workspace for original armour and camp clothes. Python drives portable
Blender, Norbyte's BG3 exporter, Divine/LSLib and texconv. No Python packages,
Proton, Wine, official Toolkit or Script Extender are required for outfit mods.

The original Linux notes are preserved in [setting-up-a-repo.md](setting-up-a-repo.md).
Use this README and [the Windows workflow](docs/windows-workflow.md) for this machine.

## Start working

Run commands in PowerShell from `C:\src\Outfits`:

```powershell
python outfit.py doctor --run
python outfit.py new ash-court-coat --name "Ash Court Coat" --kind camp
python outfit.py build ash-court-coat
python outfit.py list projects/ash-court-coat/dist/AshCourtCoat.pak
```

Choose `--kind leather`, `chainmail`, `plate` or `robe` for combat body armour.
Other presets are `camp-boots`, `gloves`, `head`, `cloak` and `underwear` (an accessory
in the Underwear slot, such as a headband worn with camp clothes). Every preset inherits
a stats entry and item template checked against this installation's vanilla data.
Camp clothes and underwear inherit their slot and have no armour class. Set
`"keep_parent_visuals": true` in `outfit.json` to draw the parent's own visual beside the
item's mesh on each fitted body (an Underwear accessory keeps the vanilla underwear). Combat armour
inherits its parent's AC, proficiency and effects; `armor_class` optionally overrides
the AC for combat body items.

Strip metadata from every image you add (generated art carries C2PA or its prompt,
Blender renders the `.blend` path); pixels stay identical:

```powershell
python outfit.py strip-metadata projects/ash-court-coat/art
python outfit.py strip-metadata --check projects docs
```

Two starter projects are ready:

- [workshop-camp](projects/workshop-camp/outfit.json): camp clothes using vanilla visuals.
- [workshop-armour](projects/workshop-armour/outfit.json): leather armour using vanilla visuals.

Their paks are local build outputs. They have not been installed into the game.
The starter items use vanilla visuals until you supply original meshes and textures.

The original outfits are [Derethee Outfit](projects/dorothy/README.md) (three
camp items for HUM_F, HUM_FS, GNO_F and HFL_F, published on mod.io) and Primal
Furs (`projects/primal-furs`, a bundle of `primal-furs-outfit` and
`primal-furs-boots`). The first prototype, Neon Campwear, was discarded on
2026-11-22; see [the validation log](docs/validation.md#neon-campwear-discarded-2026-11-22).

Open a prepared body and skeleton in the isolated Blender:

```powershell
python outfit.py blender reference/game/bodies/HUM_F/HUM_F_reference.blend
```

Human female, male, strong female and strong male references are prepared locally.
Extract other bodies as needed:

```powershell
python outfit.py reference --bodies GTY_F GTY_M DWR_F DWR_M --blend
```

## Source and generated files

```text
outfit.py                       command line entry point
bg3outfits/                     generation, assets, packing, deployment
dirs.example.json               portable path template
dirs.json                       this machine's paths (ignored)
docs/                           Windows workflow and validation record
projects/<slug>/outfit.json      item identity, localization, stats and body requirements
projects/<slug>/bundle.json      optional one-mod package of multiple authored item projects
projects/<slug>/loot.json        optional container delivery and companion dependencies
projects/<slug>/art/source/      original .blend files and source artwork
projects/<slug>/art/mesh/        HUM_F.glb, HUM_M.gr2, etc.
projects/<slug>/art/textures/    BM.png, NM.png, PM.png, optional MSK.png
projects/<slug>/art/icon/        the item's icon: one square PNG (512 px or more) with real alpha
projects/<slug>/art/modio/       optional mod.io logo: one 16:9 PNG, at least 512 x 288, at most 8 MB
projects/<slug>/src/             generated source; replaced at every build (ignored)
projects/<slug>/dist/            verified pak and build receipt (ignored)
tools/bin/                      native Windows launch wrappers
tools/external/                 portable downloads and Blender settings (ignored)
reference/game/                 local vanilla data and body rigs (ignored)
```

Keep changes in `outfit.json`, optional `loot.json` and `art/`. UUIDs and localization handles are created
once by `new`; preserve them when updating a mod. Never commit Larian assets or
files unpacked from another author's mod. The two existing images in the repo root
have been left in place.

## Build and install

With custom meshes, the generated root template copies the parent template's full
race→visual map, replacing only the bodies you fitted. Unfitted races should then
show the parent's vanilla look; that is not yet tested in game. The map comes from the local
`reference/game/RootTemplates.lsx` and `RootTemplatesDev.lsx` (Shared's and SharedDev's,
`python outfit.py reference --root-templates`); the build stops if either is missing.

`build` generates LSX/localization/stats, converts supplied meshes and textures,
compiles public LSX to LSF and localization to LOCA, then packs and checks every
path. Without custom art, a pak contains the six required data files. `meta.lsx`
and the module's `english.xml` remain text. Inspect generated source with
`python outfit.py build <slug> --source-only`.

To install a completed item for testing, close BG3 and run:

```powershell
python outfit.py deploy ash-court-coat
```

This copies the verified pak to `mod_dir`, enables it in the configured profile,
and preserves the first `modsettings.lsx.pre-outfits` backup. It refuses deployment
while BG3 runs or when the source/pak has changed since the build. Test items are
added to the tutorial chest through `TUT_Chest_Potions`. Derethee's bag also appeared
in an existing save's chest (2026-11-20); other already-generated chest inventories
may still need a fresh test save.

To publish on mod.io, create a Larian Toolkit project, adopt its folder and UUID,
then copy the verified build into its workspace with `python outfit.py toolkit <slug>`
(add `--apply` after reading the dry run). See
[the workflow](docs/windows-workflow.md#publish-through-the-larian-toolkit). The
[release steps](docs/windows-workflow.md#release-on-modio) cover the listing, the
Toolkit's Publish and finishing the mod.io page; `tools/build_listing_html.py` turns a
project's listing into the HTML for mod.io's description field.

## Recreate the toolchain

Python 3.12+ and the Windows .NET 8 runtime must already be installed. This machine
has both. On another Windows machine:

```powershell
python outfit.py install
python outfit.py reference --root-templates
python outfit.py doctor --run
python -m unittest tests.test_outfits -v
python tools/smoke_test.py
```

`install` downloads tools pinned by version/commit and SHA256 in
[toolchain.lock.json](tools/toolchain.lock.json), configures Blender inside the repo,
and discovers Steam game paths. Existing `dirs.json` is preserved. For GOG or a
nonstandard install, edit `game_dir` there. See the
[upstream tool links](docs/windows-workflow.md#toolchain) and
[validation record](docs/validation.md) for versions and current test limits.
For authoring meshes and textures, follow the
[outfit art workflow](docs/outfit-art-workflow.md).

The unit suite never launches Divine. The integration smoke check uses the actual
tools with disposable projects and original synthetic geometry, and leaves the
game profile untouched. Appearance, animation, clipping and dyes still need
in-game checks for each finished outfit.
