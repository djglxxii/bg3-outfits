# Kimono-style dress: the machinist's report, run 3

Returned 2026-12-16 by a fresh blind machinist after `dojo-dress-md-job-3.md`: 24.2 minutes, 64 tool calls. Recorded as given. Files kept in the session scratchpad workroom3 (dress3.zprj, dress3-draped.obj).

---

Saved and exported: 14 pieces, 21,061 vertices, height range 0.606 to 1.575 m. One last check on the final drape: any cloth inside the figure.

I made up the dress as drafted and draped it on the figure, but it does not sit as the pattern says, and the draft contradicts itself in two places. I changed nothing on the figure to make it sit better. It is saved as `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom3/dress3.zprj`. The draped garment, without the figure and in metres, is `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom3/dress3-draped.obj` (14 pieces, 0.606 to 1.575 m high, no cloth inside the figure).

The faults, in short:
- **Princess seam:** no curve through the Side Front's points can be 22.85 long; the program makes it 23.04.
- **Hem at centre front:** 61.0 to 61.2 is impossible with a 61.40 panel hung from 123.
- **It never settled:** still creeping upward after 6,000 steps.
- **It sits differently from the description:** the V is twice as wide as drafted, the front armholes stand off the figure, the cloth bridges the hollow under the bust instead of lying in it, and the front waist rose to 124.

## 1. What I built
Cloth: **V2_Woven_Satin_1** in red on the dress and panels. Its own information says polyester, 140 g/m², 0.5 mm; there is no silk file, so it is the nearest woven satin. **V2_Woven_Memory_1** (104 g/m², as asked) in white on all bands.

All pieces are single layer, with curves passing through every listed point. Sizes as built, compared with the draft:

| Piece | As built | Draft |
|---|---|---|
| Inner Front ×2 | V edge 23.72, princess 22.86, waist 6.23 (split 4.89 + 1.34) | as drafted |
| Side Front ×2 | **princess 23.04**, V 19.69, shoulder 5.29, **armhole 25.22**, **side 12.12**, waist 12.69 | princess 22.85, armhole 25.00, side 12.19 |
| Back ×2 | CB 33.70, neck 10.03, shoulder 5.90, armhole 24.78, side 12.21, dart legs 14.39 each, waist 4.50 + 7.22 | as drafted |
| Upper band ×2 | seam 19.70, finished 21.23, J end 2.02, shoulder end 2.09 | as drafted |
| Lower band ×2 | seam 23.72, finished 24.19, J end 2.01, waist end 0.72 + 1.34 | as drafted |
| Back neck band | finished 16.61, seam 9.99 + 9.99, ends 2.01 | 16.64; seam 10.03 each |
| Front panel | sides 61.70, hem 36.01, top 38.56 | as drafted |
| Back panel ×2 | side 24.46 + 40.04 = 64.50, hem 19.16, CB 63.64 + 0.6 open | as drafted |

My decisions where the pattern was open:
- **Back panel flare point (19.15, -23.6) is a corner.** Only a corner gives the stated 64.50; as a curve point it would be 64.63.
- **Hem shapes:** parabolas, square to the centre lines. Front: y = -61.40 - 0.000895x². Back: y = -64.20 + 0.001527x².
- **Back panel CB curve** from (0, -18) to (1, 0): x = ((y+18)/18)².
- **Back panel CB seam is sewn only from (0, -63.6),** as the seam list says, so 0.6 is left open at the hem. The outline says the CB runs to -64.20, so this may be a typo for the hem.
- **Back dart:** curve points at the listed heights, half the listed width either side of x = 6.0.
- **Match corners added** (lines are only sewn whole), each on the drafted line:
  - Inner Front waist at 1.34 from the V end.
  - Front panel top at ±1.70 from CF.
  - Lower band waist end at 0.72 from the V end.
  - The crossing point (-6.44, 7.12) on both lower bands.
  - q (-7.557, 2.961) on the left lower band, where its edge crosses the right V seam.
- **"Sewn to the right side where it lies":** internal lines on the right Inner Front (3.02 long) and right lower band (4.26 long). I placed them by mirroring the left band's edge across CF with a small shear so the two crossing points coincide. The tack at the crossing is their shared end point.
- **Left and right:** in this program a back laid face up as drafted lands on the wearer's right, so Back_R and BackPanel_R are the drafted outline and the left ones are mirrors. The fronts as drafted are the left.
- **Mesh:** 8 mm on body and panels, 5 mm on the narrow bands.

## 2. Seams (side A / side B, cm)
| Seam | Side A | Side B |
|---|---|---|
| Princess (each side) | 22.86 | 23.04 (0.18 eased) |
| Side seams | 12.12 | 12.21 |
| Shoulders | 5.29 | 5.90 (back eased) |
| Darts | 14.39 | 14.39 |
| Centre back | 33.70 | 33.70 |
| Upper band to Side Front V | 19.70 | 19.69 |
| Lower band to Inner Front V | 23.72 | 23.72 |
| J ends | 2.02 | 2.01 |
| Crossover: left band edge to right Inner Front | 3.05 | 3.02 |
| Crossover: left band edge to right band | 4.31 | 4.26 |
| Waist: front panel to Side Fronts | 12.69 | 12.69 |
| Waist: front panel to Inner Fronts | 4.89 | 4.89 |
| Waist: front panel 1.34 segments (three layers) | 1.34 | Inner Front 1.34 + other band 1.34 |
| Waist: front panel centre (three layers) | 0.72 | both bands 0.72 |
| Back panels to Backs | 4.50 / 7.22 | 4.50 / 7.22 |
| Back panel CB | 63.64 | 63.64 |
| Neck band to Back necks | 9.99 | 10.03 |
| Neck band ends to upper bands | 2.01 | 2.09 |

That is 36 seams in all. Every pair and direction was checked against the program's sewing listing.

## 3. Putting it on and settling
- **Placement:** the front pieces went on Body_Front_Center_2. The left band and left Inner Front started outside the right ones (offsets 92 and 88 against 82 and 85), so the left front laps over as drafted. The backs went on Body_Back_Center_2, the front panel on Leg_Skirt_Front and the back panels on Leg_Skirt_Back.
- **Start heights:** every bodice waist started at 122.7 to 123.0. Front hem started at 61.2, back hem at CB at 58.7. Nothing started inside the figure, and every piece faced right side out.
- **Settling:** on CPU with friction 0.6. The neck band was added at 1,400 steps and closed within 400.
- **It did not meet the stop rule in 6,000 steps.** In the last 200 steps the median movement was 0.21 mm and only 0.9% of points moved less than 0.05 mm. Over the last 1,000 steps it was still creeping upward: CF waist +0.5 mm, CB waist +0.9 mm, CB hem +0.8 mm, crossing +0.7 mm. All measurements below are at 6,000 steps.

## 4–5. What it shows, and whether each expectation held
In the simulation, cloth touching the figure reads 0.44 to 0.50 cm of air, because of the figure's 3 mm skin. "Over contact" below means air beyond that.

**Where it sits**
| Point | Expected | Measured | Held? |
|---|---|---|---|
| Waist seam | 123 all round | 124.0 CF, 123.9 princess, 122.3–122.6 sides, 122.85 CB | No (front 1.0 high) |
| Bands' crossing | 129.5 | 131.2 | No |
| Shoulder seam | 9–14 out, on top | 8.9–13.9 out, touching | Yes |
| Armhole low point | 135 | 134.1 left, 134.7 right | Nearly |
| Back neck | 158 | neck seam 155.6, band top 157.4 | No |
| Hem at CF | 61.0–61.2 | 62.4 | No |
| Hem at CB | 61.0–61.4 | 60.8 | No (slightly low) |
| Front panel corners | about 61.3–61.7 | 62.1 / 62.2 | No |
| Back panel corners | about 61.3–61.7 | 60.9 (R) / 60.6 (L) | No |

**The girth table.** "Tape" is the convex girth of the cloth. Air is the mean radial air in each sector, with the strips at CF and CB left out.

| Height | Figure | Dress (tailor) | Tape | Air front / left / right / back | Held? |
|---|---|---|---|---|---|
| 135 | 85.0 | 86.2 | 89.96 | 1.10 / 0.93 / 1.04 / 0.81 | No |
| 134 | 81.2 | 82.3 | 85.80 | 1.40 / 0.81 / 0.75 / 0.84 | No |
| 133 | 75.8 | 76.8 | 81.20 | 1.57 / 0.65 / 0.59 / 0.84 | No |
| 132 | 72.9 | 73.8 | 77.46 | 1.01 / 0.54 / 0.55 / 0.79 | No |
| 131 | 71.3 | 72.1 | 74.75 | 0.69 / 0.50 / 0.50 / 0.74 | No (front) |
| 130 | 69.6 | 70.4 | 72.63 | 0.51 / 0.47 / 0.47 / 0.66 | Yes (on contact) |
| 127 | 64.9 | 66.4 | 67.78 | 0.48 / 0.48 / 0.47 / 0.55 | Yes |
| 125 | 61.9 | 63.5 | 64.97 | 0.50 / 0.52 / 0.52 / 0.53 | Yes |
| 123 (waist seam) | 61.4 | 62.0 | seam 64.86 long, 4.6% stretched | 0.49 / 0.47 / 0.47 / 0.54 (cut at 124) | Yes |

At 135 the tape also bridges the open V and the armholes.

**Under the bust, 130 to 135.** The front does not lie into the crease. It bridges it: 1.2 to 2.35 cm raw air (0.8 to 1.9 over contact) at about ±30° and beside the V at 132 to 134. The bumps are broad and smooth, and the cloth length round the slice is within 0.5 cm of the tape girth, so there is no fold or roll of spare cloth. Instead it strains: the Inner Fronts are stretched 5.2 to 5.9% across under the bust (the most-stretched 5% at about 10%), the left lower band up to 14%, and the Side Fronts up to about 10% along the princess.

**Over the bust (one front, V to armhole, cloth against figure surface between the same ends).**
- 137.6: 17.06 / 17.11 against 16.0 / 15.35.
- 140: 15.39 / 15.62 against 14.33 / 14.11.
- 142: 10.38 / 10.37 against 8.72 / 9.06.

The excess is 1.1 to 1.8, not 0.2 to 0.3. The V edges also sit further out than drafted, so the end points are not the tailor's. **Did not hold.**

**Front armhole, 133 to 140.** The edge stands off the figure: 1.3 to 2.2 cm over contact on the left, 1.0 to 2.9 on the right, worst at about 137.5. It falls back to contact about 3 cm in from the edge, smoothly, so it gapes rather than forming a ridge. At 135 the side is 0.7 to 1.1 over contact against the tailor's 0.1. There is no fold running back to the side seam: the side seam is on contact below 132. **Did not hold.**

**Princess seam, 140 to 142.** On the figure: 0.45 to 0.68 raw air on the seam and 1 cm either side. There is no measurable point or pucker; the 0.18 of ease is spread along the whole seam. The marks land at 127.8, 131.0, 133.7, 135.6, bust point 138.0, 140.0 and 141.4 (drafted 127, 130, 133, 135, 137.6, 140, 142).

**Bands.** They lie flat in themselves: 2.0 cm wide in 3D as drafted, no roll, and the left laps over the right. The seam edge is on contact except 1.1 cm raw at 134.5 on the right. The finished edges lift at J (143 to 146, up to 2.01 raw, the worst point) and just above the crossing (132, 1.64 / 1.83).

**The V at 140.** It shows 10.5 cm straight between the finished edges (12.5 cm over the figure surface) against 5.5. J sits 9.9 cm out from the centre where the draft puts it at 6.6. **Did not hold.**

**Backs.** Air at 130 to 135 is 0.2 to 0.4 over contact, and they are on contact lower down. I did not measure the back's girth on its own, so "0.4 bigger than the figure" is untested.

**Panels.** They hang straight and free. The side gap is 4.9 / 5.1 at 116, 8.2 / 8.3 at 110, 14.1 / 14.2 at 101 and 15.3 / 15.4 at 97. **Held.**

## 6. Faults and uncertainties
1. **Side Front princess, drafting fault.** Straight lines between the drafted points add to 22.865, so no curve through them can be 22.85. The program's curve is 23.04. I kept the drafted shape (as instructed, not straightened) and eased 0.18 into the Inner Front. Notches on the curve fall at 1.59 / 4.77 / 7.35 from J (drafted 1.62 / 4.62 / 7.19); after the ease they miss by at most 1.1 mm.
2. **Hem at CF, drafting fault.** A 61.40 panel hung from a waist at 123 can come no lower than 61.6, so 61.0 to 61.2 is impossible.
3. **Not settled** after 6,000 steps (section 3).
4. **Smaller mismatches:** Side Front side seam 12.12 against the stated 12.19; armhole 25.22 against 25.00; neck band seam 9.99 against 10.03.
5. **Back panel CB seam** stops 0.6 above the hem, a literal reading of "(0, -63.6)".
6. **No dialogs and no timeouts.** One script error was mine (a missing path) and nothing changed in the scene.
7. **Unsure:**
   - Girths and air are radial slices.
   - The crossover sewing lines were placed from a flat mirror, which may be off by about 0.3 cm.
   - The program marks the two crossover seams as "turned"; their effect on the band is unknown.

## 7. Bench notes for the next machinist
- **Texture scale differs between u and v with these fabric files.** Satin is 52.49 mm per unit across and 34.544 along; memory is 55.46 across and 50.12 along. Use su = Width / u-range and sv = Height / v-range from `pattern_api.GetBoundingBoxOfPattern(i)`. Then drafted point = (vt − vt-box centre) × (su, sv) + `GetPatternPiecePos(i)`. Snaps came out 0.0 mm. A single scale snapped 10 to 66 mm off.
- **Open sewing lines inside a piece:** `pattern_api.CreateInternalShapeWithPoints(piece, [(x,y,0),...], False)` returns child 0. Sew an outline line to it with `AddSeamlinePairGroup(pieceA, lineA, pieceB, child, 0, dirA, dirB)`. The listing then shows the seam as turned.
- **Three-layer seams work:** calling `AddSeamlinePairGroup` twice on the same line is accepted.
- **Spline curves (type 2) are never shorter than straight lines between the same points.** Compare a tailor's stated lengths with straight-line sums first; it finds drafting faults before any sewing.
- **Y on points 60 and 43:** a piece's 2D box centre lands at about 987 + 5.47 × Y mm. The skirt formula (105 + 9.45 × Y on point 98) is confirmed.
- **X spacing:** about 16 mm per X unit on point 60 and about 14 mm on point 43, at offset 85. On point 43, raising X toward 100 moves a back toward CB. Because the CB edge slopes, X 94/6 already crossed the two backs at the top; 93/7 cleared.
- **`create_checkpoint`** always overflows the display. Read the saved reply file and pull the id with the regex `"checkpoint_id":\s*"([^"]+)"`.
- **Friction 0.6 did not stop the creep** on this close-fitting dress. It was still rising about 0.1 mm per 100 steps at 6,000 steps.

Other working files (seam list, piece definitions, measuring scripts) are in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom3`.