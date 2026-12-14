# Tee: the blind Marvelous Designer agent's report, run 7 (the level-hem correction)

Returned 2026-12-13, 18 minutes after the job (`tee-md-job-7.md`): 75 tool calls, no dialogs, workshop notes
version 6 (friction 0.6). It fitted the tee twice from two starting heights. Recorded as given. Drawn beside run 6
in `tee-drape-7.png`; the project, the draped OBJ, its working files and step log are kept (not in Git) in
`reference/game/pattern-from-description/tee-run7/`.

---

I made up the tee from both sheets, put it on the figure and let it settle for 6,000 steps (two fittings), but **it does not sit as the tailor says, and it never fully stopped moving.** Measured on the cloth:

- **The hem is not level.** It sits at 117.7 at centre front and 118.0 at centre back, but at 119.6–119.7 at both side seams: 1.9 cm higher at the sides.
- **The side waist notches sit at 124.3–124.4,** 1.3–1.4 cm above 123. The second sheet allows ±0.5.
- **The front hem stands 3.2–3.4 cm off the stomach at centre front.** The back and sides lie on the body. The sheet predicted the hem would lie on the body.
- **The neck points and shoulder tips sit 0.9–1.0 cm high.**
- **It did not meet the stop rule.** After 6,000 steps 99 % of points were still moving up to 0.72 mm per 400 steps (rule: under 0.05 mm). Everything below the bust is still creeping upward, so the hem and waist faults are getting slightly worse, not better.

These go back to the tailor. I corrected nothing.

Both fittings ended within 0.5 cm of each other. In the first I placed the front by its centre-front hem (side hem started at 120.0). In the second every hem point started at or below 118 (front CF 115.0, front sides 117.3, back 117.5). So the side-hem rise comes from the pattern, not from how I put it on. All figures below are from the second fitting.

**Files:**
- Project: `workroom7/tee7.zprj`.
- Draped garment, without the figure, in metres: `workroom7/tee7-draped.obj` (+ `.mtl`). It has 7 objects, 10,367 vertices, and runs from 1.176 to 1.577 m high.

## 1. What I built
I checked every length on paper against the tailor's joined-edge table before building, and they all agree. Then I read every line back from the program; the two agree within 0.2 mm.

| Piece | As built | Lines and corners |
|---|---|---|
| A Front (sheet 2), one piece, cut on fold | 56.0 × 44.13 cm | 15 lines. Corners at A2–A7, the bust notch (24.9, 17.8), the armhole notch (21.6, 27.7) and their mirrors. A1 is a curve point, so the hem is one line A2′–A2 (39.87). |
| B Back (sheet 2), one piece, cut on fold | 36.9 × 43.2 cm | 14 lines. Corners at B2–B6, the bust notch (14.52, 17.07), the armhole notch (18.4, 29.5) and their mirrors. B1 and B7 are curve points, so the back neck (21.94) and the hem (30.70) are each one line. |
| C Sleeve ×2 (sheet 1) | 31.6 × 9.0 cm | Corners at C1, back notch (4.9, 3.1), C2, front notch (25.9, 3.5), C3, C4, C5. The left sleeve is the mirror, with the point order reversed. |
| D Neckband (sheet 1) | 57.3 × 2.5 cm, single layer | Corners at 0 / 19.35 / 37.95 / 57.3 on the seam edge. Slanted ends 5.06 each. Free edge 48.5. |
| E Sleeve band ×2 (sheet 1) | 28.5 × 2.5 cm, single layer | |

Things I decided that the pattern does not say:
- **Bands are single layer at finished width,** as the workshop notes allow. The neckband is the drafted band folded on y = 2.5, so its free edge is the fold.
- **Notches are corners on both sides of every seam,** so no match points were needed.
- **The centre-back mark is not a corner.** The band's whole back segment is sewn to the whole symmetric back neck, and the mark landed on B7 at 0.0 mm.
- **Not modelled:** the shoulder stay elastic, the 2 cm hem turn-up and the topstitching.
- **Ease is spread evenly** along each notch-to-notch run.

**Paper discrepancy for the tailor (not a stop):** the sheet gives the bust as "about 92.0, front about 60.8". Below the underarm the front's half-width never exceeds 28.0, so a horizontal measure across the flat front is at most 56.0. Also, "add about 1.45 per half at bust-point level" measures 2.08 per half on the drawings (23.33 → 25.41).

## 2. Seams as built (side A / side B, mm)
- Shoulders: 89.3 / 89.4.
- Front armhole to front cap: lower 70.1 / 68.1, upper 137.3 / 135.4.
- Back armhole to back cap: lower 60.4 / 58.6, upper 104.0 / 102.2.
- Sleeve underarm: 10.4 / 10.4.
- Sleeve band to sleeve edge: 285.0 / 310.0. Band ends: 25.0 / 25.0.
- Side, underarm to bust notch: 80.15 / 80.03.
- Side, bust notch to waist: 120.48 / 120.49.
- Side, waist to hem: 54.44 / 53.58.
- Neckband mitre: 50.6 / 50.6.
- Neckband to each V edge: 193.5 / 203.6.
- Neckband to back neck: 186.0 / 219.4.

Every seam on each side of the garment was sewn from a written list, then checked for pieces, lines and directions.

## 3. Cloth and mesh
V2_Cut_Sew_Knit_Jersey_1. It is a jersey of 55 % cotton, 9 % elastane and 36 % recycled polyester, 200 g/m², 0.5 mm thick. That is more elastane and polyester than "cotton with a little elastane", but it is the nearest file. The bands use a second copy coloured navy. Mesh fineness is 8 mm on every piece.

## 4. Dressing and settling
- **Placement:**
  - Front on point 60, Back on point 43, both at offset 85.
  - Sleeves on 19 / 18 at offset 85; sleeve bands on 21 / 20, orientation 0, offset 85.
  - Before simulating: nothing inside the figure, every piece facing out, bands the right way up.
- **Settling:**
  - Figure friction set to 0.6; simulation on the CPU throughout.
  - The body ran 1,600 steps first. Then I made the neckband and put it on point 77 (orientation 180, position 50 / 50 / 70). It closed in 400 steps with every mark at 0.0 mm.
  - It then ran on to 6,000 steps in total.

## 5. On the figure
| Point | Tailor | Measured |
|---|---|---|
| Hem | 118, level | CF 117.7, CB 118.0, sides 119.6–119.7, rising steadily toward the sides with no step at the seam |
| Underarm | about 141 | 141.3 ✓ |
| Shoulder seam, neck end | 154.6 | 155.6 |
| Band top at the shoulder | 156.1 | 156.9–157.0 |
| Shoulder seam, outer end | about 152.0 | 152.9 |
| Finished V | 147 | 146.5 |
| V seam | 143.3 | 142.6 |
| Side waist notch | 123 | 124.3–124.4 |

How the cloth lies:
- **Bust (140):**
  - Cloth crossing the line is 89.3 cm (front 58.4, back 30.9) on a 94.1 body.
  - Widthwise stretch: front 16.7 %, back 6.2 %.
  - Across the bust the front averages 15.6 % widthwise, up to 25 %.
- **Under the bust (132):** cloth 74.4 on 72.9. Centre front is 1.8 cm off the body.
- **Waist (123):** cloth 64.8 on 61.4. Centre front is 2.6 cm off; the back and sides lie on.
- **Hem:**
  - Centre front stands 3.2–3.4 cm off; the front panels about 1.4 cm.
  - The back lies on, stretched 7–8 % widthwise.
- **Side seam:** straight from hem to waist. Above the waist it swings about 9 cm backward to the underarm.
- **Shoulders:** lie on the body, stretched 7–8 % along their length.
- **Upper chest:** stands off the hollow above the bust (median 0.8 cm, up to 2.2 cm).
- **Underarms:**
  - The front is pulled across to the underarm (+12 % widthwise, up to +21 %).
  - Behind the armpit the cloth is mixed, from −14 % to +16 % widthwise: that is a bunching zone.
  - The side seam stands 1.1–1.2 cm off at 140–141.
- **Upper back:** some slack between the shoulder blades (widthwise down to −5 %). Centre back is 1.7–1.9 cm off at 136–140.
- **Sleeves:**
  - They lie on the arm.
  - The cap base sits 8.1–8.5 cm down the arm.
  - The bands sit 9.2–11.9 cm down the arm, stretched about 10 % and lying on.
- **Neckband:**
  - Back part stretched from 18.5 to 22.6 cm; V parts from 19.2 to 21.9 cm.
  - It draws the V edges out 7.5 % (20.36 → 21.9). The sheet only asked to ease them lightly.
  - It lies on the neck at the back. Along the V only about half of it touches (up to 1.1 cm off).

## 6. The tailor's predictions
**Did not hold:**
- Hem level at 118.
- Side waist within 0.5 of 123.
- Hem lying on the body.
- Shoulder neck end at 154.6.

**Close:**
- Shoulder tip (+0.9).
- V point (−0.5 finished, −0.7 at the seam).

**Held:**
- Underarm at 141.
- The front bridges from the bust to the waist.
- Hem runs smoothly through the side seam (but rises toward it).
- Cap base 8 cm down the arm.

**Different from predicted:**
- Bust stretch: front 16.7 % (predicted 13 %), back 6.2 % (predicted 8 %).
- Sleeve band about 0.8 cm further down the arm than predicted.

**Not testable:** whether the 47 % stretch needed to pull it over the bust is available. The garment was placed round the figure, not pulled on.

## 7. Faults, errors and doubts
- **Faults:** the hem, waist, front stand-off and shoulder heights in the opening list, plus the garment not settling. The upward creep is about 0.7 mm per 800 steps everywhere below the bust; the shoulders and neck had stopped.
- **My mistake, fixed before simulating:** with arrangement X = 50 on point 43 the back landed in front of the figure. X = 0 put it in its place.
- **Checkpoint restore reported FAILED,** but the scene had loaded correctly. On load the unused default fabric was dropped, so the fabric numbers shifted down by one, and simulation quality came back as GPU (0, 1). I inspected the scene and reset the CPU setting.
- **No dialogs** appeared at any point.
- **Unsure of:**
  - My arm-girth slices read about 1 cm larger than the tailor's.
  - The centre-front stand-off at 136–140 partly includes bridging the cleavage, which is normal.

## 8. Bench notes
- **Back arrangement:** point 43's default X is 0. Use `SetArrangementPosition(back, 0, 73, 85)`; X = 50 puts the back in front of the figure, mirrored. On points 43 and 60, one unit of Y is about 5.5 mm.
- **Checkpoint restore:** `restore_checkpoint` can report FAILED while loading correctly. Afterwards fabric numbers drop by one and quality returns to (0, 1). Run `utility_api.SetSimulationQuality(0,0)`, then re-read the fabric numbers.
- **Clockwise outlines:** pieces entered clockwise keep their entry order. Line i still starts at point i.
- **Texture scale:** with Jersey_1 it is exactly 156.888 mm per unit on every piece. Drafted point = (vt − vt-box centre) × 156.888 + drafted-box centre.
- **Mesh and speed:** at 8 mm this tee is about 10,400 vertices, and 400 steps take about 6 s.
- **Settling:** this close-fitting tee crept upward for the full 6,000 steps even at friction 0.6, and two different starting heights ended within 0.5 cm of each other. Track the hem heights, not just how far points move.
- **Stand-off:** finding centre front with a 6 mm band around x = 0 gave spurious readings. Slice the garment and the figure instead.