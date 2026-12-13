# Tangerine Tide skirt: construction of the flat pattern

Drafted 2026-12-11 by `tools/tangerine_tide_skirt_pattern.py` (`measure` in Blender, read-only; `draft` in plain
Python). Files here: `measurements.json` (the body), `body-sections.json` (the sections it came from), `skirt.json`
(the pattern, `patternlib.to_json`), `pattern-sheet.png` (the sheet; `.svg` is patternlib's plain version),
`self-check.json`. Not yet sewn, draped or seen in game.

Tags: **[measured]** on the workbench body (HUM_F, rest pose); **[pack]** pieces.json v6 or the approved views;
**[block-out]** the approved block-out's choices (`tools/create_tangerine_tide_blockout.py`, pass 2); **[mine]**
this draft's own choice, unconfirmed. Heights are cm above the sole; lengths in mm. L and R are the rig's `_L`
and `_R` sides (+x on the mirror-handed workbench). Every piece is drawn as seen from the outside.

## How the panels are drafted

The dress form is the body's tape-measure line (the convex hull of each slice, arms dropped), smoothed as the
block-out smoothed it, plus the fit:
- front and back hang straight down from the fullest point above (the running maximum of the hull from the waist
  seam down), plus 3 mm of ease at the waist seam rising to 6 mm from 6 cm below it [block-out];
- the sides follow the hull at 6 mm (3 mm at the waist seam), with no hang and no flare [pack, block-out];
- the two are blended between 25 and 60 degrees from the side line [block-out].

Each panel is a straight-skirt block, its grain on a vertical line. At every height (0.5 cm stations, waist seam to
hem) its width is its arc on the form between its two seam lines. Each line down the panel is laid flat at its own
length on the form, segment by segment (dy = sqrt(L3² − dx²)). The two edges of every seam are therefore the same
length at every station, so the notches meet. Flare is added only to the centre front and back panels, spread
across each one from its seam line (slash-and-spread). The hem is drafted level, not squared to the flared edge:
squaring it by lifting whole lines curved the waist edges too, and in Marvelous Designer (drapes v1, v2) the centre
front then hung as a cone from the waist, came to a prow and lifted the centre back hem 12 mm. Level, it drapes level
(drape v4: 4.1 mm all round). The waist edges are trued after drafting: each panel's interior line tops onto a smooth
curve (a straight line beside each dart's side leg), corners fixed, so no seam changes length (moved at most 0.35 mm
centre front, 0.83 side, 0.09 and 5.5 back; MD's tracer split a line at the old kinks).

## The panels

| Piece | Cut | Block | Grain | Size (w × h) | Waist / hip / hem width |
|---|---|---|---|---|---|
| centre_front | 1 outer + 1 facing (on the fold, or whole) | straight skirt + flare at both edges | centre front | 34.5 × 28.5 cm | 276 / 320 / 345 mm |
| side_L, side_R | 1 + 1 facing each (mirrored) | straight skirt, no flare | the side line | 18.1 × 29.7 cm | 140 / 181 / 176 mm |
| back_L, back_R | 1 + 1 facing each (mirrored) | straight skirt + dart + flare at CB | centre back above the flare | 18.7 × 30.1 cm | 139 (114 + dart) / – / 179 mm |
| waistband | outer + inner, joined along the top edge; interfaced | contour band (annular sector) | along the band | 73.9 × 14.4 cm (37 mm deep) | lower 785.2, upper 741.1 mm |

The side panel narrows from 181 mm at the hip to 176 mm at the hem: it does not flare, and the hem corner behind
each slit stays in.

## Seam lines on the body

| Line | Where | Source |
|---|---|---|
| Front seam | 56.2° from the centre front at the hem (\|x\| 156 mm), at a constant share of the front quarter-arc up the body: 53.9° at the waist seam, 56.5° at the hip | [block-out] |
| Side line | 90°: the grain of the side panel; the rings' centre line is 40 mm in front of it (pieces.json v9) | [pack] |
| Side-back seam | 110° at the hem, at a constant share of the back quarter-arc: 106.9° at the waist seam, 110.7° at the hip. That is about 20° behind the side line, at the back view's silhouette, so the plain back shows no seam | [mine] |
| Centre back | 180°; concealed zip 180 mm from the band's top (143 mm of it on the skirt), seam below | [pack] |

## Seams (edge to edge, lengths in mm)

| # | Seam | Edge A | Edge B | A / B | Mismatch |
|---|---|---|---|---|---|
| 1 | front seam L | centre_front.front_seam_L | side_L.front_seam | 167.4 / 167.4 | 0.0 |
| 2 | front seam R | centre_front.front_seam_R | side_R.front_seam | 167.4 / 167.4 | 0.0 |
| 3 | side-back seam L | side_L.back_seam | back_L.side_seam | 299.2 / 299.2 | 0.0 |
| 4 | side-back seam R | side_R.back_seam | back_R.side_seam | 299.2 / 299.2 | 0.0 |
| 5 | centre back below the zip | back_L.cb | back_R.cb | 158.1 / 158.1 | 0.0 |
| 6 | centre back zip (closed as worn; sew it in MD) | back_L.cb_zip | back_R.cb_zip | 143.0 / 143.0 | 0.0 |
| 7, 8 | back darts L, R | back_x.dart_b | back_x.dart_a | 99.8 / 99.8 | 0.0 |
| 9–15 | waist seam, skirt eased into the band | waistband.w_* (7 segments, in order from the band's left end: back_L cb part, back_L side part, side_L, centre front, side_R, back_R side part, back_R cb part) | the skirt's waist edges | band 69.7, 46.0, 139.3, 275.2, 139.3, 46.0, 69.7 / skirt 70.3, 46.3, 140.4, 277.4, 140.4, 46.3, 70.3 | skirt longer by 0.3–2.2 each, 5.9 in all |

Unsewn edges: each panel's hem, and the slit edges (centre_front.slit_L/_R, side_x.slit; 120.1 mm each [pack v9]; 60 mm until drape v4). These
are joined to the facing.

The waist seam's ease: the skirt's flat waist edges come out 5.9 mm longer than the form's girth at the seam (the
waist curves over the hip and the dart peaks). They are eased into the band evenly, about 0.75%, as a skirt is
usually eased into its waistband [mine].

## Ease per area (cm, whole garment: form arc minus the body's tape arc)

| Height | Centre front | Side panels (both) | Back panels (both) | All round |
|---|---|---|---|---|
| Waist seam z 114.2 | 0.6 | 0.6 | 0.7 | 1.7 (3 mm off the tape: tight), + 0.6 eased into the band |
| Upper ring z 108.8 | 1.7 | 1.0 | 1.3 | 4.0 |
| Seat z 101.0 | 2.3 | 1.1 | 1.4 | 4.8 |
| Hip z 97.0 | 2.2 | 1.1 | 1.7 | 5.0 |
| Slit top z 97.7 | 2.2 | 1.1 | 1.5 | 4.9 |
| Hem z 85.7 | 2.5 + 3.0 flare | 1.1, no flare | 4.7 + 1.0 flare | 8.2 + 4.0 flare: hem 1055.8 against the body's 934.3 |

Where it stands off: about 36 mm at the centre front from the hip down (it hangs from the abdomen, which stands 3 cm
proud of the pubis on this body), 6 mm at the sides, and at the back 12 mm at the hip and 46 mm at the hem, between
the thighs. It does not follow the body in under the seat [measured on the form]. No negative ease anywhere: the
skirt hangs. The only tight part is the waistband, which has 3 mm off the tape at both edges [block-out].

Flare [mine]: 15 mm at each edge of the centre front panel at the hem, from 0 at the hip line (z 97.0). The painted
front's half-width grows from 191 to 206 mm between z 100 and 86 [pack]. Also 15 mm at the centre back edge of each
back panel, from 0 at the zip's end (z 101.5), drafted 15 mm: on the level hem that folded the centre back in under
the seat in MD (drape v3, 28 mm inside the cloth's own hull at the hem), so 5 mm [drape v4]. So the hem has 30 mm more
cloth at the front and 10 mm at the back.

## Darts

Two back darts, 25 mm wide at the waist seam and 100 mm long [pack: length], tip at z 105.7. Each sits 70 mm round
the waist seam from the centre back [mine]. Width: half the back panel's 62.9 mm reduction from seat to waist,
capped at 25 mm, because more puckers at the tip of a 100 mm dart [mine]. The sides taper to the tip with no corner,
curving in a little [mine]. The back view draws the darts about 90 mm from the centre back. On this body the side-back
seam is only 114 mm from the centre back at the waist, so a dart there sat 24 mm from the seam; 70 mm puts it near
the middle of the back panel.

## The slits

The lowest 120 mm of each front seam, z 85.7 to 97.7 [pack v9], is open. It was 60 mm (top z 91.7) until drape v4; the
movement study (projects/tangerine-tide-clothes/review/skirt-movement.json, 2026-12-12) set 120 mm: the closed rows
above it then need at most 1.6 % in the sneak, against 8.6 % with 60 mm. Both edges are faced (bagged with the facing),
topstitched with zigzag, and closed at the top by a bar tack. The centre front panel's slit edge carries all of
its flare (it starts at the hip line, z 97.0, just under the slit's top; 15 mm out at the hem). The side panel's edge is straight, so its corner does not flare.

## Waistband

It is a contour band, not a straight one. The body's tape is 766.4 mm at the band's lower edge (z 114.2) and
690.8 mm at its top (z 117.9) [measured]: 75 mm across a 37 mm band. A straight band cut to the lower edge would
stand 12 mm off the body at its top all round. Cut to the top edge, it would be 75 mm short at the seam. So the band
is an annular sector: lower edge 785.2 (girth + 18.8, 3 mm off the tape), upper edge 741.1 (girth + 50.3, 8 mm off
the tape, room for the tee tucked under it [orchestrator, provisional, 2026-12-11; was 709.7, 3 mm]), 37 mm deep,
inner radius 621 mm, 68.4°. Worn, it still reads as a plain straight band. Its ends meet edge to edge at the centre back, closed by
the zip's top and one hook and eye. It is cut as an outer and an inner band seamed along the top edge, because a
curved band cannot be folded along its top as pieces.json describes; it looks the same and has the same 4 mm
thickness. Depth: 37 mm, the stations' 114.2–117.9 [pack]; pieces.json's `width_mm` says 40.

Note: the band is not at the natural waist. The narrowest girth on this body is at z 123.0 (613.6 mm) [measured];
the band sits 5–9 cm below it, on the high hip.

## Zip

Concealed, in the centre back seam, 180 mm from the band's top [pack]: 37 mm in the band and 143 mm on the skirt
(cb_zip edges). The zip's end is a corner on each back panel's centre back edge. The facing's centre back edges are
turned in and stitched to the zip tape. In MD the zip edge is sewn closed, as worn.

## Facing (the inner layer)

A full facing of the same cloth, cut from the same five pieces (centre front once, the others mirrored as for the
outer). Its darts are sewn like the outer's. It is joined to the outer at the hem and along both edges of each slit
(bagged, turned out, and pressed so the edge sits 1 mm to the inside). The two layers are caught together in the
waist seam, and its centre back edges go to the zip tape. Pieces.json says "hem turned, 20 mm; slit edges turned,
10 mm". With a bagged facing nothing is turned; the 20 mm and 10 mm survive as the topstitch lines. The thickness
(3 mm, two layers) is added in Blender; the pattern here is the outer layer.

## Rings and loops on the side panel (pattern coordinates, mm)

Origin: the side panel's hem on the side line (x 0 = the side line and the grain; +x toward the front on side_L,
toward the back on side_R; y up from the hem).

| What | x | y |
|---|---|---|
| Upper ring, centre (z 108.8) | 40 | 237.0 |
| Lower ring, centre (z 96.9) | 40 | 112.6 |
| Ring size [pack v9] | 50 outside, 28 hole, flat and rigid | |
| Top loop, 12 wide [pack]: over the upper ring's top rim, both ends stitched side by side above it | 34 to 46 | 256.0 to 282.0 |
| Joining strip, 12 wide: round the upper ring's bottom rim and the lower ring's top rim, stitched along its length | 34 to 46 | 131.6 to 218.0 |
| Bottom loop, 12 wide: under the lower ring's bottom rim, both ends stitched side by side below it | 34 to 46 | 67.6 to 93.6 |

The tabs run 20 mm past each ring's rim [mine]. Clearance from a ring's rim to the seams, on the form: 36–48 mm to
the front seam and 64–83 mm to the side-back seam. Rings and loops since pieces.json v9 (2026-12-12, the movement
study: no hand or forearm enters them in any loop); until drape v4 they were 70/48 mm on the side line at z 106.8
and 94.9. On side_R the same numbers hold with x toward the front (the sheet draws them mirrored).
