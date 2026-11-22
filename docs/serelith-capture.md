# Serelith Moonspire promotional reference

The user selected Serelith Moonspire from their party for Derethee promotional
artwork on 2026-11-20. Her appearance should come from the save rather than the
earlier generic female model.

Read-only inspection of **Campsite - 7h 14m**, saved 2026-11-20 at 16:45:05 local
time, confirmed the following:

| Feature | Saved selection / installed resource |
| --- | --- |
| Race and body | High Elf, female, standard body |
| Head | `Seria_elf`, from Elven Head Pack |
| Hair | `EF_GithCurlyPigTails`, from Tav's Hair Salon |
| Hair colour | `HAIR_Color_BrownAuburn_4` |
| Eyes | `Elf Green A`, both eyes |
| Skin | `HUM_Pallid_-2` |

The save contains her actual 300 × 300 WebP portrait. The recovered portrait,
PNG copy, original head/hair GR2 meshes, converted glTF meshes, and an appearance
record are under ignored `reference/game/serelith/`. `capture.json` records the
save, identity checks, appearance selections, material settings, package resource
paths, and extracted mesh hashes. `Serelith-saved-portrait.png` is the visual
identity reference.

Identity was cross-checked between the active-party position in SaveInfo.json,
the character and creator in Globals.lsf, and the character-creation name and
appearance owner in its NewAge component data. Her runtime entity is
`ea16f301-49e6-f443-02b7-da38b67e3fdc`; the creation-name row is 3 and the
appearance row is 4. They share owner 129. Appearance arrays include a separate
Guardian entry, so their row numbers must not be assumed identical.

The user approved a plain, full-body studio reference wearing the Derethee Corset
Ensemble and red boots, at **1920 × 1080**, with fairly accurate in-game outfit
appearance as the priority.

`reference/game/serelith/build_studio.py` assembles that reference with the current
authored HUM_F garment/boot GLBs, their dye-mixed albedo and normal previews, and
their authored physical maps. It uses the HUM_F reference body, removes the
same knee/shin/foot regions hidden by the two items, and poses the arms clear of
the garment. The head's actual piercing locator bones place the saved jewelry.
The saved makeup selection is Makeup 03, at intensity 0.9. Its universal atlas
uses the head's first UV map; the second map does not align the eyeliner.
The eyelash texture's green channel contains its opacity mask.

The local scene and intermediate renders stay in
`reference/game/serelith/studio/`; `provenance.json` records source hashes and
render limitations. The selected image is
`projects/dorothy/art/promo/Derethee-Serelith-studio-1920x1080.png`.

This is a Blender studio reconstruction, not a capture of the running game.
Layered skin, eye refraction, hair lighting, and jewelry materials are
approximations. The static pose does not reproduce the game's cloth simulation.
The saved portrait was used for the likeness check; comparison against Serelith
in the running game remains outstanding. Keep all extracted game and third-party
assets in the ignored reference folder. No save, mod package, or game profile was
changed.
