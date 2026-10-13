# Neon Campwear

One mod and one `NeonCampwear.pak`, containing the pink Neon Leotard, teal Neon
Leggings and Sneakers, and Neon Campwear Bag. The bag is added to the Tutorial
Chest and guarantees one of each garment. Both pieces use their respective camp
slots, support dyes, and have original fitted HUM_F models.

The in-game Mod Manager entry is **Neon Campwear**, by **djgLXXII**, version
**1.0.0.3**. Look under **Installed**. This is a locally installed mod; it has not
been published to mod.io's browsing catalogue.

```powershell
python outfit.py build neon-campwear
python outfit.py deploy neon-campwear
```

`bundle.json` selects the two authored item projects. A bundle build converts their
art, merges both items into `Public/NeonCampwear`, rewrites the asset paths, merges
localization, and creates exactly one `Mods/NeonCampwear/meta.lsx`. Item, bag and
resource UUIDs remain stable. The former NeonLeotard module UUID is retained for
the combined mod; there is no NeonLeggings mod dependency in the bundle.

Deployment backs up and retires the old `NeonLeotard.pak` and `NeonLeggings.pak`
when present, removes the separate companion enablement, and preserves unrelated
mods. Migration backups are under `dist/deployment-backups/`; the original profile
backup remains in Public's `modsettings.lsx.pre-outfits`.

The [item preview, dye regions and fit report](../neon-leotard/README.md) still
apply. Standard feminine elves, drow and half-elves inherit HUM_F equipment;
standard feminine tieflings also inherit it but tail clearance needs checking.
Strong feminine bodies need HUM_FS art. Runtime appearance, animation clipping,
body masks and dyes still require in-game verification.
