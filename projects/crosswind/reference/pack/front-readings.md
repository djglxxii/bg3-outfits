# Crosswind front views: drift and readings (pack step 2)

Painted on the bare HUM_F body (`reference/game/santa-enchantress/refpack/in/body-front.png`, 2048 x 2560, 1.3 px/mm,
z 91.65 cm at the centre row) with gpt-image-2.6-sunburst, medium: `front.png` (with jacket) and `front-nojacket.png`.
Cost $0.20 (calls.jsonl in reference/game/crosswind/refpack). Read on 2026-12-17 with tools/refpack_drift.py and a
5 cm ruler overlay; heights cm above the sole.

## Body drift

| Check | front | front-nojacket |
| --- | --- | --- |
| Crown / sole | 183.3 / -0.2 (body 183.2 / 0.0) | 183.3 / 0.0 |
| Head width at 165 / 170 | 1-4 mm | 1-3 mm |
| Waist in the cutouts (120) | not read (jacket) | 4-5 mm narrower |
| Legs at 80 / 50 | 3-13 mm (leggings and stand-off) | 1-9 mm |
| Hand tips | 3.7 cm lower (arms dropped) | 1.2 cm lower |

Within 1 cm where skin shows, except the arms' hang in the jacket view: arm stations are read along the forearm, not
by height, so it changes no reading.

## Edges read

| Edge | Reading | From | Pieces file v4 (provisional) |
| --- | --- | --- | --- |
| Headband | 173 - 176.5 | both | 172 - 175 |
| Suit collar | 152 - 159.5 | both (jacket view 158 top) | 152 - 156.5 |
| Jacket collar top | 161 at the sides | front | (none) |
| Chest tabs | 148.5 - 153 | front | from the yoke seam, 70 mm |
| Jacket hem band | 123 - 126.5, D-rings to 120 | front | hem 125 - 128 |
| Waist cutouts | 116 - 130.5 | nojacket | 112 - 127 |
| Belt band | 110 - 114 at the sides | nojacket 109.6-116.1 at the plate; front 106.6-113.9 | 107 - 111.5 |
| Round plate | about 7 cm | both | 70 mm |
| Pouches | 108.5 - 117 | both | 100 - 111 |
| Thigh strap sliders | 102 - 105 | both differ by 3 cm | (none) |
| Thigh strips | 91 - 101.5 | both | 85 - 99 |
| Panel points (inner / outer) | 43 / 53 | both | 44 - 50 |
| Knit cuff | 28.5 - 34 | both | 27 - 38 |
| Shaft band / boot top | 26.5 - 29.5 / 29.5 | both | 28.5 - 31 / 31 |
| Eyelet pairs | 7 to 8 visible | both | 7 |

## Flags

- The two views put the belt 2.3 cm apart (over the 1 cm rule). Suggest the no-jacket view for the belt, pouches
  and straps (nothing covers them there), and the jacket view only for the jacket.
- The pouches read higher than the inspector's guess (level with the belt, their tops above it), as in the source.
- The marks (chest, plate, temple badge) are the model's placeholder X shapes: our own mark is drawn by code at the
  texture stage, so they are not read.
- Side and back views not made yet (step 3, after the user approves the front).

# Side and back views (pack step 3), 2026-12-17

Painted on the bare HUM_F back and armless side views with height marks from the front readings (`marks.json` in
reference/game/crosswind/refpack/in), the approved front and the source's own side or back crop. `left.png`,
`back.png`, `right.png` (with the jacket) and `back-nojacket.png`. Cost $0.45; outfit total $0.66.

## Drift

Crown and sole within 3 mm in all four; head at 170 within 5 mm; no red marks left in. The waist in the back
cutouts is 5 to 10 mm narrower than the body. Legs: the side views stand 18 to 27 mm in front of the shin at 50 and 80 cm, the right view the most.
The leggings are skin-tight, so on the right view this is drift (about 2 cm). Read leg edges from the front and back.

## Edges read (cm above the sole)

| Edge | Reading | From | Front |
| --- | --- | --- | --- |
| Jacket hem band, back | 125.5 - 129, D-rings to 121 | back, sides | 123 - 126.5 |
| Belt, back | 108.5 - 113.5 | back | 110 - 114 |
| Pouches | 105.5 - 115 | sides (they face the pouch) | 108.5 - 117 |
| Thigh strap, lowest point of the U | 88 to 90.5, outside the thigh | sides | - |
| Rear belt plate | about 109 - 113, at centre back | back | - |
| Panel points, back (inner / outer) | 41 / 50 | back | 43 / 53 |
| Knit cuff | 29.5 - 33.5 | all | 28.5 - 34 |
| Shaft band | 25.5 - 29.5, buckle on the outer side | all | 26.5 - 29.5 |

## Flags

- The pouches read 2 to 3 cm apart between the front and the sides: took the sides (each edge from the view that faces it).
- The jacket hem rises 2 to 3 cm from front to back, as a cropped jacket does on a bust; kept.
- The side views have no arms, so the jacket shows a round cap where the sleeve would be: an artefact of the armless
  render, not a design. Sleeves are read from the front and back.
- The back is the source's own back (the source has a back view), so step 4's choice between back designs is not needed.
