# Tangerine Tide Outfit: reference pack audit sheet (step 7, 2026-12-11)

**APPROVED by the user, 2026-12-11** ("pack is approved, proceed with the skirt and tee").

Pictures: `../four-views-sheet.png` (the four approved views, in this folder as `front.png`, `back.png`, `left.png`,
`right.png`), `../blockout-clay.png` (views over the clay block-out), `../blockout-loops.png` (the worst frames in the
game's loops). Numbers: `pieces.json` v6, `../../review/blockout.json`. Calls: `calls.jsonl`, $1.11 of the $10 cap.

## Edge table (cm above the sole; read from the front view at 1.3 px/mm)

| Edge | Height | How read |
|---|---|---|
| V-neck point (band's lower edge) | 143.5 | script |
| Stripes (centres), top to bottom | 133.3, 130.1, 126.8, 123.5 | script |
| Tee hem band | 118.0 to 120.0 | script |
| Skirt waistband | 114.2 to 117.9 | script |
| Upper ring centre | 106.8 | by eye, to about 1 cm |
| Lower ring centre | 94.9 | by eye, to about 1 cm |
| Slit top | 91.7 | by eye, to about 1 cm |
| Skirt hem | 85.7 | script |
| Boot top | 29.5 | script |

Skirt half-width, block-out against the painted front (mm): z 100: 183 / 191; z 95: 193 / 190; z 90: 196 / 202;
z 86: 198 / 206. The painted hem is lopsided (211 one side, 193 to 200 the other).

## Block-out, at rest (measured, `tools/check_tangerine_tide_blockout.py`)

Skirt stand-off from the skin, mm (front / side / back): waist 4.7 / 1.1 / 4.8; widest hip 55 / 6.6 / 34; fullest
seat 45 / 4.6 / 28; hem 88 / 20 / 85 (front and back are measured between the thighs). Boot shaft 6 to 10 mm off the
leg at its top. Choices in the block-out are the builder's and unconfirmed: 6 mm ease from the hips down, 20 mm side
stand-off at the hem.

## Block-out, in the game's loops (human and elf idle, walk, run, sprint; 375 frames)

- Hands and rings: contact in the human walk (3 frames inside a ring, 3.5 mm at worst) and the elf walk (4 frames,
  3.1 mm). Clear in both idles (26 mm), the run (4.7 mm) and the sprints.
- Hands and the skirt's side: through it in the human walk (4 frames, 21.7 mm at worst, left hand), the elf walk
  (2 frames, 0.4 mm) and the elf idle (1 frame, 2.1 mm).
- Thighs and the hem: nothing in idle, walk or run with throwaway weights; 5 to 8 mm in the sprints. The legs'
  outline at hem height is 0.98 of the hem's length in the walk, 1.08 in the run and 1.47 in the sprint, so in the
  run and sprint the skirt must stretch with the thighs, as every skinned mini does.
- Boots never touch each other or the other leg (21 mm at closest).

## Corrected

- Front: boots lowered from about 40 cm to mid calf; then the skirt repainted to the user's photo (A-line, slits at
  the front of the thighs, rings flat on the side panels, zigzag topstitch).
- Back: option 2 kept; option 1 drew the skirt in between the buttocks.
- pieces.json: an inner zip on each boot, harness ring 36 mm for its 25 mm strap, the skirt's five panels and
  facing, keepers, hook and darts (inspector, v2); the corrected skirt (v4).

## Flagged (views disagree, or wrong; the construction file is kept)

- Ring size: about 9 cm in the front and back views, about 5 cm in the sides. Built at about 7 cm, judged on the
  object (the user: "approximately the size whatever looks right").
- No view shows the inner ankle: the harness ring and the zip strip come from the source image.
- The 55 mm heel builds round the fixed ankle, but its top is 18 mm under the ankle joint, so the foot may read short;
  to judge on the boot's own clay.

## Invented (not in the source)

- The whole back; the skirt's centre back zip, hook and darts; the boots' inner zip; the cloth loops' shape.

## Second block-out pass (2026-12-11), after the user's decisions

The user: "go with your proposal" (sides close, looseness front and back, rings moved to where the hands clear), then
"I wouldn't think the rings would stick out that far? They should basically be close to the side not much off the
skirt". So the rings are flat (70 mm across, an 11 mm rim, 2.5 mm thick, at most 3 mm off the cloth) [sizes mine].

- Skirt sides at 6 mm off the hip (8 and 10 mm did worse). Hands: clear in every loop but the human walk, where a
  hand is in the hem corner just behind the slit by 12.5 mm for 2 frames and in the side by 3.4 mm; closest elsewhere
  0.3 mm (elf walk), 10 mm (elf idle), 22 mm (human idle and run).
- Flat rings on the side line: a hand is inside a ring by 1.0 mm for 3 frames of the walk, human and elf. Moved
  30 mm forward: 0.8 mm for 1 frame. No position clears, because the hand reaches the cloth itself there. Kept on
  the side line [my choice]: the gain from moving is 0.2 mm.
- Thighs and the hem, new shape: at most 5.4 mm front, 7.3 back, 5.6 side, all in the elf sprint.
- A fault in the first pass's body slices (the side 30 mm too narrow near z 90) was fixed; the first pass's hand
  numbers above were affected. Both passes are in `../../review/blockout.json`.
- Carried to the modelling stage: keep the hem corner behind each slit from flaring; judge the hands in the walk
  against the bare hip as the baseline.

## Pieces file re-inspected (v6)

A fresh agent on v5: "fix first". Fixed: the boot zip ran under the buckled ankle strap (it now ends at the strap's
top edge, 160 mm long); the top strap's ends; the tee hem band laps the waistband 15 mm (it lapped 0); slit share
0.21 (60 mm, as drawn); ring 2 mm with 1 mm loops, 3 mm in all; the loops run above, between and below the rings as
the approved side views draw them; heel block 35 mm on the 20 mm sole; strap heights; hook and eye; keepers 8 mm.

## Needs the user's decision

Approval of this pack, so Blender and Marvelous Designer work can start.
