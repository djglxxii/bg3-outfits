# Crosswind Outfit: reference pack audit sheet (step 7, 2026-12-17)

**APPROVED by the user, 2026-12-17** ("approved, move the pouches to the back of the hip"): option (b).

Pictures: `views-sheet.png` (the approved views: `front.png`, `left.png`, `back.png`, `right.png`, `front-nojacket.png`,
`back-nojacket.png`), `../../review/blockout-clay-top.png` (the views over the clay block-out). Numbers: `pieces.json`
v7, `front-readings.md`, `../../review/blockout-loops.json`, `../../review/blockout-pouch-variants/`. Image calls:
`reference/game/crosswind/refpack/calls.jsonl`, $0.66 of the $10 cap. Scripts: `tools/create_crosswind_blockout.py`,
`tools/check_crosswind_blockout.py`. Workbench: `reference/game/workbench/crosswind.blend` (from HUM_F_reference).

## Edge table (cm above the sole, HUM_F; 1.3 px/mm, read off a 5 cm ruler, about +-0.5)

| Edge | Height | From |
|---|---|---|
| Headband | 173.3 - 176.3 | front |
| Suit collar | 152 - 159.5 | front, no jacket |
| Jacket collar top | 162.3 centre back, 158.8 front corners | front, back |
| Chest tabs | 146 - 150.5 | front |
| Jacket hem band | front 121.5 - 126.3, back 125.2 - 129.6 | front, back |
| Hem D-rings, bottom | 119.6 | side |
| Waist cutouts | 116 - 130.5 | front, back without the jacket |
| Belt (one 50 mm band) | front 109.5 - 114.5, back 109 - 114 | side, back |
| Pouches | 105.5 - 115 | sides |
| Thigh strap U, lowest | 89, outside the thigh | sides |
| Thigh strips | 86 - 100 | front, side |
| Calf panel points (inner / outer) | 41.5 / 50, front and back | front, back |
| Knit cuff | 29 - 33.5 | all |
| Boot band / boot top | 25 - 29 / 29 | all |
| Sleeve end, gauntlet, wrist cuff | wrist + 170-200 mm, + 110 mm, + 0-60 mm along the forearm | pieces file (arms hang lower in the paintings) |

## Block-out at rest

- Jacket (hull of the chest, plumb below the bust, 12 mm off): 12-43 mm off the body at 140 cm, 41-81 mm at the hem
  (most at the back and sides, where the waist falls away). The MD drape decides the real figure.
- Leotard, leggings, gloves, cuffs, boots, knit: skin shells, as the views draw them.
- Thigh strap U: 534 mm from the belt front to the belt back, each side.

## Block-out in the game's loops (human and elf idle, walk, run, sprint; 375 frames; throwaway weights)

- **Hands and pouches (the question below):** in the agreed forward spot (40-60 mm forward of the side seam), the
  swinging hand passes into the pouch in the run and sprint: human run 10 of 21 frames, human sprint 11 of 19, elf run
  15 of 23 (36 of 375 in all), up to 40 mm (the most the check measures). Idles and walks: 51 to 90 mm clear. Other
  places tried (`blockout-pouch-variants/`):

  | Pouch centre | Frames inside (of 375) | Where |
  |---|---|---|
  | Agreed: forward of the side seam, 30 mm deep | 36 | human run, sprint; elf run |
  | Same place, 18 mm deep | 32 | human run, sprint; elf run |
  | On the side seam | 41 | human run, sprint; elf run, walk |
  | 20 degrees behind the side seam | 27 | human run, sprint; elf run |
  | Back of the hip (45 degrees behind the side seam) | 5 | human run only |

- **Jacket and hands:** never touch; closest 23 mm (elf run).
- **Thigh straps:** the U's length changes by -4 % to +7 % (sprint most); the thigh stands out past the strap up to
  30 mm in the sprint and 16 mm in the elf run. These weights blend the strap to the pelvis; the pieces file already
  skins the U to the thigh and the tabs to the pelvis, which is what keeps the thigh under it. Measured again on the
  built strap.

## Corrected

- After approval, the third inspector's station check (pieces v9): the heights in the edge table above were re-read on enlarged crops; nine moved by 1 to 5 cm. The design is unchanged.

- Front: none needed. Belt read from the no-jacket view (the two fronts were 2.3 cm apart). Pouches from the side views.
- Side views: the right view's shins drift about 2 cm forward; leg edges read from the front and back.
- pieces.json: two inspector passes (v3, v5): collar zip guard, three-length straps and slider sizes, boot shaft ease,
  glove gauntlet, rear plate and plate holds, wrist cuff chape, sleeve vent, take-off steps; v7 traced stations.

## Changed from the source, with the user

- Our own Crosswind mark on the belt plate, chest and temple badge (the paintings show placeholder X shapes; the mark
  is drawn by code at the texture stage). Suit top made a high-cut leotard under the leggings. Pouches moved forward.
  Crosswind Suit Top added as a split item. Hair is character styling.

## Invented (not in the source)

- The leotard below the belt; the collar's zip guard; the jacket's lining extent and sleeve vents; the strap
  adjusters' construction and keepers; the belt's hook closure and rear plate rivets; the pouch flaps and keepers;
  the headband's closed back.

## Question for the user

The forward pouches meet the swinging hands in the run and sprint. Options: (a) keep them forward and accept the
clipping in those two loops; (b) move them to the back of the hip, where only the human run touches (5 frames);
(c) make them flat pockets painted on the belt instead of boxes (the hand still crosses them, but only by a few mm).
