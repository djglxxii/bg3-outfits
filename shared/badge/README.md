# The maker's badge

A badge for every outfit that has room for it (the user, 2026-11-24). Design "5 natural 20", the user's pick of six: a d20, "djgLXXII",
"LIMITED EDITION", "NATURAL 20 FIT".

| File | What | Size |
|---|---|---|
| `badge-natural20.png` | the whole badge's lettering | 57 x 23.5 mm, 40 px per mm; the letters reach 47 x 14.8 mm |
| `badge-d20.png` | the die alone, for places too small for the words | 18 x 18 mm, 40 px per mm; the die is 12.8 x 14.8 mm |

White is burned, stamped or printed; black stays as it is. Drawn as it is read, by `tools/draw_badge.py` (change the script, not the PNGs).
Lettered in Inter Black (SIL Open Font License 1.1, the copy in the portable Blender); only drawn letters ship, no font file.
No metadata: check with `python outfit.py strip-metadata --check shared`.

## Putting it on a part

1. **Where.** A flat or gently curved part of its own with unshared UVs, or the letters repeat or print mirrored on the other half: a
   waistband patch, a belt's end, a boot's tongue, a hem label. Leave 3.5 to 4 mm round it for a stitch row and a groove.
2. **Texels.** About 10 per mm for the badge at its full size. The jeans' badge has 11 (651 x 274 px of a 4096 map); at the denim's 3.3
   the small line would be 6 texels tall. Give its face a density group of its own in the UV script (`move_badge` in
   `tools/uv_y2k_jeans.py` does it after the packing, with every other island left alone).
3. **Coordinates.** Bake two numbers per texel that grow along the reading direction and upwards (a grid's column and row). Then
   `texlib.arc_frame` gives mm along and off the part's middle line, whichever way the island is turned, bowed or mirrored.
   The workbench is mirror-handed, so the letters look mirrored in the texture file and read correctly in a flipped render.
4. **Finish.** `texlib.decal` gives the letters crisp (tone), soft-edged (relief) and wide (scorch). Burned into leather, as on the jeans
   (`hardware` in `tools/texture_y2k_jeans.py`): 0.155 of the leather's tone as the game reads the map (0.13 on 0.85; BM.png's values are
   linear in game: the outfit skill's `references/texturing.md` §3), a warm cast, pressed 0.17 mm, roughness +0.14, a faint scorch; the dye
   channel stays the part's own, so it is darker than the part in any dye.
5. **Check** the close-up flipped as in game (`render_y2k_poses.py`, view `badge`), that only the badge's texels changed, and the reading
   direction in game.

## Where it is used

| Outfit | Part | Version | In game |
|---|---|---|---|
| Y2K Street Outfit | rear leather patch of the jeans | 1.0.0.3 | passed in 1.0.0.4, its reading direction on the list (`docs/validation.md`) |
| Mosh Pit Outfit | the belt's back, beside the centre loop, pressed black on black | 1.0.0.9 | passed in 1.0.0.12 ("I checked the badge -- looks good", 2026-11-29) |
| Mulhorandi Priestess Outfit | a bronze clasp plaque (69 x 30 mm) in place of the two discs at the centre of the belt's back, pressed | 1.0.0.11 | not seen yet |
| Dragon Officer Outfit | the belt's back at its middle, pressed into brown leather under the studs (8 texels a mm; darker 0.30 [mine]) | 1.0.0.11 | passed ("badge is fine", 2026-12-02) |
| Pop Princess Outfit | a woven label stitched on the skirt's waistband, 45 mm left of the centre back, embroidered tone on tone on the skirt's channel (3.8 texels a mm) | 1.0.0.11 | not seen yet |
| Harlequin Outfit | Body Type 2 only: the belt on his right, midway between the side loop and the centre-back loop (moved there in 1.0.0.47 on the user's word), pressed black on black at 0.85 size (8 texels a mm); Body Type 1 carries no badge (the user: it would take away from the costume); its choker pendant keeps the d20 engraved on 2026-12-01 | 1.0.0.47 | passed in game 2026-12-10 |
| Tangerine Tide Outfit | the braided belt's back on her right, midway between the side and centre-back loops (the user's placement), pressed into a small smooth plate in the braid, tone on tone at 0.62 size (3.7 texels a mm) | 2026-12-14 | not seen yet |
