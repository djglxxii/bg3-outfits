# Neon campwear: HUM_F prototype

The installable release is now the single [Neon Campwear bundle](../neon-campwear/README.md).
This directory holds authored leotard assets and the pair's fit review. Build and
deploy `neon-campwear` for one mod containing both pieces and the bag.

Two camp items based on the supplied `leotard.zip` reference:

- **Neon Leotard**: pink ribbed leotard in VanityBody.
- **Neon Leggings and Sneakers**: teal leggings and white sneakers together in
  VanityBoots; source is in the neighboring `neon-leggings` project.

Only HUM_F is authored. Yellow leg warmers, wristbands, headband and hair are
excluded. These are original fitted meshes and procedural fabric/shoe textures,
not automatic 3D conversions of the cutout images.

![Three-quarter fit preview](review/three-quarter.png)

[Front](review/front.png) · [Back](review/back.png) ·
[Skin/fit report](review/validation.json)

The previews are Blender renders on a local neutral body reference. They are not
screenshots of the game. Pose checks use synthetic rest/walking/seated rotations,
not captured BG3 animations. Source `.blend` files contain the original garment
and its required skin binding, with the vanilla reference body excluded. The full
local fitting scene is ignored at `reference/game/workbench/neon-campwear.blend`.

## Dyes

Base-color textures are neutral. `art/material.json` supplies linear default
colours and an item colour preset that can be replaced by a dye:

| Part | Mask ID / dye channel | Default |
| --- | --- | --- |
| Leotard fabric | RGB 1,0,0 / Cloth_Secondary | Hot pink |
| Leotard sewn binding | RGB 1,0.5,0 / Cloth_Primary | Pink |
| Leggings | RGB 1,0,0 / Cloth_Secondary | Teal |
| Sneaker uppers | RGB 0,0,1 / Leather_Secondary | White |
| Sneaker laces | RGB 1,0.5,0 / Cloth_Primary | White |
| Rubber soles | Unmasked | Neutral pale rubber |

Both parent stats entries inherit `ComboCategory=DyableArmor`. BM, NM, PM and MSK
are shipped for each item. Production normals use BG3 AG packing (X in alpha,
Y in green) with BC3_UNORM; this differs from the starter's legacy BC5 setting.
Exact mask-tag spellings were read from the local HUM_F VisualBank.

## Build and review

```powershell
python outfit.py build neon-leggings
python outfit.py build neon-leotard
python outfit.py blender reference/game/workbench/neon-campwear.blend
```

The pair ships as `../neon-campwear/dist/NeonCampwear.pak`. Separate item projects
are retained as editable asset sources; their individual paks are superseded.
The tutorial chest receives a **Neon Campwear Bag**, a named vanilla-style backpack
containing exactly one of each item. `loot.json` defines the bag and the dependency
on NeonLeggings; the companion disables its loose chest entry. The items retain
inherited vanilla inventory icons and folded/shoe world-drop visuals; the custom
models are equipment visuals.

To recreate the original prototype art from the local body reference:

```powershell
.\tools\bin\blender.cmd --background --python-exit-code 1 --python tools/create_neon_campwear.py
.\tools\bin\blender.cmd --background --python-exit-code 1 --python tools/finalize_neon_sources.py
.\tools\bin\blender.cmd --background --python-exit-code 1 --python tools/check_neon_campwear.py
```

These commands run from the repository root and replace the prototype's generated
art/source exports and preview renders. Preserve manual edits separately before
regenerating. Existing item/module identities in `outfit.json` are retained.

## Test status

Both files convert to skinned GR2, compile their visual/material/texture/preset
banks and pack successfully. All vertices have normalized weights with at most
four influences; both meshes have one material and no degenerate triangles.
The unit suite has 32 passing tests, and real-tool smoke checks include the dye
preset, exact body mask tags and BC3 normal compression.

The leotard has no measured penetration deeper than 1.5 mm in the three synthetic
pose checks. The leggings have zero such penetrations above the sneaker region at
rest; the synthetic seated pose reports 42 vertices up to 5.03 mm below the body
surface, in regions covered by the leg mask tags. Some sneaker geometry also
intersects the reference foot. The item defines the game's `feet`, `Thighs`, `knees`
and `shins` hiding tags, but those must be confirmed in game before relying on them.

The original version 1.0.0.1 split deployment was replaced on 2026-10-11 by the
single version 1.0.0.2 Neon Campwear mod. Installed hashes match the verified build outputs; the bag's compiled
root template, inventory table and guaranteed contents were read back from the pak.
Runtime dye response, body hiding, equipped-item inheritance and actual animation
clipping remain to be checked in game.
This is the first reviewable prototype, not a validated release.

To rebuild and redeploy an updated pair, close BG3, then:

```powershell
python outfit.py build neon-campwear
python outfit.py deploy neon-campwear
```

Open **Neon Campwear Bag** in a freshly created/summoned Tutorial Chest to obtain
the pair. An existing chest's saved inventory may need to be regenerated. Equip
the items in the two camp slots and try a dye on each. The deployment preserved
58 unrelated paks and 15 existing enabled mod entries. The original profile is
backed up at `%LOCALAPPDATA%\Larian Studios\Baldur's Gate 3\PlayerProfiles\Public\modsettings.lsx.pre-outfits`.

Mesh preparation and equipment setup follow Larian's
[Creating Armour](https://docs.baldursgate3.game/Creating_Armour) and
[Adding Armour](https://docs.baldursgate3.game/Adding_Armour) guidance; concrete
parents, shader parameters and body mask strings were checked in local game data.
