# Santa's Enchantress Outfit: reference pack audit sheet (step 7, 2026-12-14)

**APPROVED by the user, 2026-12-14** ("approved, keep the skirt sides close").

Pictures: `four-views-sheet.png` (the four approved views: `front.png`, `left.png`, `back.png`, `right.png`),
`../blockout-clay-top.png` and `../blockout-clay-legs.png` (the views over the clay block-out). Numbers:
`pieces.json` v6, `front-readings.md`, `../../review/blockout-loops.json`. Image calls: `calls.jsonl`, $0.56 of the $10
cap. Scripts: `tools/create_santa_enchantress_blockout.py`, `tools/check_santa_enchantress_blockout.py`.

## Edge table (cm above the sole; front view, 1.3 px/mm, read off a 5 cm ruler, about +-0.5)

| Edge | Height | Note |
|---|---|---|
| Choker band | 156.5-158.7 | 20 mm band; bell below |
| Bustier fur | 137.1 (V at centre front) to 146.7 (sides) | 30 mm fur, sweetheart dip |
| Frogs (centres) | 133.7, 128.0, 122.1 | 68 mm wide |
| Bustier hem | 120.2 sides, 117.5 centre point | bows at each side |
| Belt | back 106.5-110.5, front 104.5-109.5 | 50 mm (the user) |
| Skirt waist | 108-111 | under the belt |
| Slit top, bow and bell | 99.4 | her right, front of the hip |
| Skirt fur hem | 86.3-93.6 | 70 mm |
| Stocking fur band | 73.5-78.0 | 45 mm, bow and bell on the outer front |
| Boot fur cuff | 42.3-50.6 | 80 mm; boot top 49 |
| Boot strap | 37.1-40.8 | 25 mm, 36 mm buckle |
| Glove fur cuff | about 130-142 on the arm | 80 mm |

## Block-out at rest

- Bustier: bridges the cleavage 33-35 mm off the skin at the centre front, 3-9 mm at the sides, 5-8 mm at the waist.
- Skirt: 6 mm off the hips at the sides [mine]; at the hem 31-35 mm front, 32 mm sides, 55 mm back. Hem 1.19 m round.
- Stocking bands, boot cuffs, straps, gloves and choker: as the views draw them.

## Block-out in the game's loops (human and elf idle, walk, run, sprint; 375 frames; throwaway weights)

- The slit's bow and bell (a 45 mm ball): never touched. Closest 3.8 mm (elf run), 15 mm (human run).
- Hands and the skirt's sides: in both idles the hanging hand sits inside the skirt's flared side by 15-21 mm while
  23 mm off the bare thigh: the 32 mm side flare at the hem is too wide for the hands. In the walk the hand touches the
  bare hip (0.2-6 mm), so a skinned skirt there is crossed in any case (5 frames, up to 30 mm); judged against that
  baseline at modelling.
- Thighs and the hem: 13-50 mm outside the hem (idle least, sprint most). These weights come from the nearest skin,
  smoothed; the real skirt is cut from Larian's Flaming Fist skirt with its own weights, made for these loops, so this
  number is not carried forward: it is measured again on the cut skirt.

## Corrected

- Front: legs refitted to the body (one call). Side and back: pinned to the front's heights; the back is the plain
  one the user chose.
- pieces.json: two inspector passes (v2, v5): boot hold chain, fur split at the zip, bells per item and their sizes,
  buckle and strap sizes, frog sizes and heights, belt slope and tongue, the slit's pom-pom (missed at first), joins.

## Changed from the source, with the user

- Hat and earrings dropped. Bows after the K5 Maid bow, static. Belt 50 mm. Boots: the Harlequin recipe shaped after
  the Checkmate Reimagined boot (study only). Skirt skinned, no cloth.

## Invented (not in the source)

- The whole back (plain, centre-back zip); the skirt's left side zip; the boots' inner zips; the briefs; the jump
  rings; the modesty panel behind the bustier's front gap.

## Proposed

- Skirt sides close to the hip all the way down (about 10-15 mm at the hem instead of 32), the flare kept at the
  front and back, so the idle hands clear it. The views' side outline is kept within about 1 cm [mine].

## Needs the user's decision

The skirt-sides proposal, and approval of this pack so modelling can start.
