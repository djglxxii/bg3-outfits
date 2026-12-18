# Garment review: Baggy Cargo Jeans and Sneakers (HUM_FS)

The questions and rules: docs/garment-review.md.

## Design

- What it is: low-rise baggy cargo jeans with a waistband, belt loops, fly with a button tab, back patch pockets with
  rivets, side cargo pockets with flaps and a back leather patch, stacked over chunky sneakers. Body Type 1's item
  carried onto Body Type 3 (tools/refit_y2k.py).
- Its part of the costume: camp shoes (the bottom half: the jeans with the sneakers), worn with the tee.
- Could it be cut and sewn: yes; denim fronts, backs, waistband, fly, patch and cargo pockets, the pieces of Body Type
  1 graded (edge stretch median 1.16). The sneakers are scaled as a shoe size (x 1.19 wide, 1.16 long, heights 1.17).
- Would a designer do it this way: yes, a stock Y2K cargo jean.
- What keeps each piece in place: the waistband on the hips; the stacked hems rest on the shoes and now move with them
  (the shoe's transform below the ankle).
- Where each piece ends: waistband top 1208 mm front, 1269 back (a low rise at the front, the back over the seat); hems stack on the
  sneakers above the floor.

## Fit

- Hanging: the legs hang from the seat and thighs to the floor; the seat and hips are close.
- Bridges: between the buttocks the seat sinks a little into the cleft, as on Body Type 1.
- Close parts show the seat and hips.
- Ease and length: hems stack 1-2 folds on the shoe; the waist edge drops 61 mm from back to front.
- Joints crossed: hip, knee, ankle. Creases behind the knee and at the hip in the loops; pose check worst pocket and fly
  crossings 7-13 mm (Body Type 1 5-14); sneaker into shin 1.2 mm (Body Type 1 16).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Legs (Y2K_Jeans) | hang from the seat | waistband | under the waistband, pockets, fly, loops | outer and inner layer | stacked hem | on the shoe |
| Waistband | close | the hips | over the jeans top, 0.23 mm gap kept (keep_layer_clear) | turned band | closed edges | front 1208 / back 1269 mm |
| Belt loops, tab, button | rigid-ish trims | sewn to band and jeans | over the band | solid | - | - |
| Back pockets, rivets, patch | on the shell | stitched | over the seat | solid | - | - |
| Cargo pockets and flaps | on the leg | stitched | over the leg panel | solid | - | - |
| Sneakers (upper, sole, laces) | rigid shoe | the foot | under the hems | solid | - | the floor |

1.0.0.28 (2026-12-15): the rise is cut 25 mm taller (tools/regrade_y2k_fs.py: each height scaled to the torso's
width and depth at its new height). The jeans hide the body's Thighs region, whose top on this body sat level with the
waistband (up to 7 mm above it at the back), so a ring of hidden body showed between the crop tee and the jeans on
Karlach. Now the waistband clears that line by 18-33 mm (strong tiefling 15-26; Body Type 1 19-30). Crossings at rest
0; pose check as before (legs overlap 22.7 mm, chain least gap 0.2 mm, none buried). `shins` is no longer masked (as
1.0.0.24). The material keeps dirt off (`Dirt_AO_Sharpness` 0, since 1.0.0.27: Karlach's built-in dirt drew bands).

1.0.0.25 (2026-12-15) tried a black COLOR_0, as Larian's trousers carry, against marks seen above the knees on
Karlach only: no change in game. 1.0.0.26 is 1.0.0.24's mesh again (no COLOR_0); the item now also masks `shins`,
as vanilla footwear does. No shape changed.

## Opening

Front fly with a button tab; she steps in with the fly open. Sneakers laced.

## Independent review

2026-12-15, garment-reviewer, pictures: projects/y2k/review/body-type-3/fs-jeans-*.png and raking-jeans (current build), Body Type 3 measurements.
Findings: the seat sinks into the cleft at the centre back; the cargo flaps show no snap; a small step in the outline
at the top of the cargo pocket; the hems read as a single layer in close-ups. All are on Body Type 1's released jeans.
Put to the user, who said on 2026-12-15: "leave them". Nothing changed. Could not judge: girths at waist and seat, the
fly length, loop ends, crotch depth in a sit (posed renders since: projects/y2k/review/body-type-3/stageB-poses.png).

2026-12-15 (1.0.0.28), garment-reviewer, pictures: projects/y2k/review/body-type-3/fs-jeans-*.png (current build), Body Type 3 measurements.
Findings: the waist sound, the back rise covers the seat; fault: the cargo flaps have no snap (as on Body Type 1).
Could not judge from clay: crotch depth, pocket joins, a front loop edge-on, hem and loop thickness in close-up, lace
ends, band girth. Put to the user, who said on 2026-12-15: "leave both". Nothing changed.

<!-- audited-meshes
HUM_FS.glb f660fd7fa75ce533307c32db707e5200cf64736590a1410d0d9546911b3b1060
-->
