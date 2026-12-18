# Kimono-style dress: the machinist's report, run 4

Returned 2026-12-16 by a fresh blind machinist after `dojo-dress-md-job-4.md`: 27.7 minutes, 69 tool calls. Recorded as given (its final report; the working notes before it are in the session scratchpad). Files kept in the session scratchpad workroom4 (dress4.zprj, dress4-draped.obj).

---

**The three you asked for first:**
- **Waist seam:** 124.41 at centre front, 122.59 left side, 122.48 right side, 123.04 centre back. The pattern says 123 all round.
- **V and J:** the V at 140 is 12.98 wide between the bands' outer edges, against 5.5 (up to 5.8). J sits 9.49 out from centre front on the left and 9.61 on the right, against about 6.6.
- **Front armhole, 133 to 140:** its lowest point is 134.1–134.3, so nothing lies below 134. From there to 140 it stands 1.40–2.47 off the figure on the left and 1.67–2.66 on the right, beyond the resting gap, worst at about 136.5. That is a gape, not a ridge or fold. The pattern says it lies within the resting gap.

## 1. What I built
**Cloth.**
- **Dress and panels:** V2_Woven_Satin_1.zfab, coloured red. By its own file information it is 100% polyester satin, 140 g/m², 0.5 mm, not silk. It is the only woven satin file there is.
- **All bands:** V2_Woven_Memory_1.zfab (104 g/m², 0.5 mm), white, as you specified.

| Piece | As built (cm) |
|---|---|
| Inner Front L/R | waist 6.23 (1.34 + 4.89), princess 23.369, V 24.206 |
| Side Front L/R | waist 13.40, side 12.226, armhole 25.166, shoulder 5.295, V 19.695, princess 23.363 |
| Back L/R | waist 4.50 + 7.93, dart legs 14.389 each, side 12.214, armhole 24.996, shoulder 5.901, neck 10.034, centre back 33.703 |
| Upper band L/R | seam edge 19.695, finished edge 21.228, J end 2.017, shoulder end 2.091 |
| Lower band L/R | seam edge 24.206, finished edge 24.677, J end 2.013, waist end 0.72 + 1.34 |
| Back neck band | seam edge 10.024 + 10.024, top edge 16.640, ends 2.006 |
| Front panel (whole) | top 39.98 (13.40 / 4.89 / 1.34 / 0.72 / 1.34 / 4.89 / 13.40), sides 63.245, hem 36.15 |
| Back panel L/R | top 4.50 + 7.93, side 64.339, hem 19.168, centre back 18.037 + 46.350 |

The Side Front armhole runs 0.18 long because the drafted points wiggle; it is not sewn.

**My decisions where the pattern was open:**
- **Back and back panel orientation:** as drafted (side seam to +x, seen from outside) they are the wearer's *right* halves. I cut the left halves as their mirrors. The finished set is the same either way.
- **Princess seam:** the Side Front's princess is 30 straight segments, so it has a corner at every point. I put 29 matching points on the Inner Front's straight princess at the same lengths from the waist, and sewed 30 short seams. Every height mark meets its partner exactly.
- **Added corners at the waist:**
  - Each Inner Front's waist, 1.34 in from the V end.
  - Each lower band's waist end, 0.72 in from the V end.
  - The front panel top, 1.70 out from centre front each side.
- **Crossover, "sewn where it lies":** I found where the left lower band's finished edge lies on the right side by mirroring it across the centre-front line, at the same heights. That line runs from (-6.59, 0) to the crossing point. It shows the left band's edge passing over the right V seam 2.94 above the waist. I added:
  - A corner on the left band at that point, (-7.558, 2.937).
  - Two open internal lines on the right side: 4.29 on the right lower band and 3.00 on the right Inner Front. They are sewn to the left band's edge (4.33 and 3.03), about 1% ease.

  The seam starting at the crossing point is the tack.
- **Waist overlap:** both bands' 0.72 sections are sewn to the panel's centre 0.72. Each band's 1.34 overhang is sewn to the panel's 1.34 section on the other side, together with that side's Inner Front. These are three-layer seams.
- **Smooth edges:** I resampled the lower band's finished edge near the new corners from the drafted curve. The back neck band edges are true circular arcs.
- **Front panel:** a corner at (19.03, -12) so the side stays straight below it. The hem is a parabola, square at centre front. It is one piece, with no point at the fold.
- **Back panel:** corners at (15.99, -12) and (19.15, -23.6). The hem is a parabola, square at centre back. The centre-back curve from (0, -18) to (1.0, 0) is a parabola, with a corner at (0, -18).
- **Mesh:** 6 mm on the bodice, 8 mm on the panels, 5 mm on the bands.
- **Layering:** the left Inner Front and left lower band are set one layer up, so the left front lies over the right.
- **Bands:** single layer at finished width, grain along each piece's own drafted y axis.

## 2. Seams (95 in total, both sides' lengths as built)
| Seam | Lengths |
|---|---|
| Princess, 30 per side | 23.369 / 23.363; each pair within 0.001 |
| Side seams ×2 | 12.226 / 12.214 |
| Shoulders ×2 | 5.295 / 5.901 (back eased in) |
| Back darts ×2 | 14.389 / 14.389 |
| Centre back | 33.703 / 33.703 |
| Upper band to Side Front V ×2 | 19.695 / 19.695 |
| Lower band to Inner Front V ×2 | 24.207 / 24.207 |
| Band J ends ×2 | 2.017 / 2.013 |
| Back neck band to backs ×2 | 10.024 / 10.034 |
| Back neck band ends to upper bands ×2 | 2.006 / 2.091 |
| Waist, front panel to Side Fronts ×2 | 13.40 / 13.40 |
| Waist, front panel to Inner Fronts ×2 | 4.89 / 4.89 and 1.34 / 1.34 |
| Waist, panel centre to each band | 0.72 / 0.72 (×2) |
| Waist, band overhangs ×2 | 1.34 / 1.34 |
| Back panels to backs ×2 | 4.50 / 4.50 and 7.93 / 7.93 |
| Back panels' centre back | 18.037 / 18.037 and 46.350 / 46.350 |
| Crossover | 4.330 / 4.288 and 3.027 / 2.999 |

All matched the written seam list in line and direction. On the figure every seam closed: princess marks within 0.04–0.08 of their partners, crossover within 0.04.

## 3. Putting it on and settling
- **Figure:** imported with `import_api.ImportOBJ` and not moved (checked against the file). Friction set to 0.6. Simulation on CPU (0, 0) throughout.
- **Placement:**
  - Fronts on point 60, backs on point 43, front panel on 98, back panels on 95, all Curved, offsets 80–96 mm.
  - The left front was placed outside the right. The upper bands were turned 171° / 189° so they lay beside their V edges.
- **Start heights:** bodice waist lines at 122.4–122.7, panel tops at 122.1–122.4. Hems at 59.2–60.7 (front panel) and 57.7–58.4 (back panels). Nothing was inside the figure.
- **Back neck band:** held back, then added after 1,400 steps on point 77 (orientation 180, position 50/50/70). It closed within 400 steps.
- **Settling:** 6,000 steps in all. The stop rule (99% of points under 0.05 mm per run) was not met: the last run gave p99 0.59 mm.

## 4. What I see, measured
**Where it sits:**

| Point | As made | Pattern | Held? |
|---|---|---|---|
| Crossing | 131.59 | 129.5 | No |
| Shoulder seam | 8.6–14.0 from centre, on the shoulder ridge | 9–14 | Yes |
| Armhole lowest point | 134.33 / 134.11 | 135 | No (0.7–0.9 low) |
| Back neck seam at centre back | 155.78 | 158 | No (band top is 157.55) |
| Hem, centre front | 62.42 | about 61.05 | No |
| Hem, centre back | 60.58 | about 61.05 | No (0.47 low) |
| Front panel corners | 60.78 / 60.64 | 61.0–61.1 | Just under |
| Back panel corners | 60.82 / 60.78 | 61.0–61.3 | Just under |

**Girth and air.** I measured girth as a tape round the outside, the way the figure's own figures match the table to 0.05. Air is the distance beyond the 0.45 resting gap. Front, side and back air are medians, keeping clear of the centre lines.

| Height | Figure | Dress (table) | Air from girth (table) | Front | Side | Back |
|---|---|---|---|---|---|---|
| 135 | 85.05 | 91.92 (89.0) | 0.65 (0.2) | 0.40 | 1.65 | 0.38 |
| 134 | 81.20 | 87.68 (85.1) | 0.58 (0.2) | 0.31 | 0.98 | 0.33 |
| 133 | 75.78 | 83.18 (79.6) | 0.73 (0.15) | 0.27 | 0.22 | 0.38 |
| 132 | 72.87 | 79.01 (76.6) | 0.53 (0.15) | 0.54 | 0.01 | 0.37 |
| 131 | 71.28 | 76.28 (74.9) | 0.35 (0.1) | 0.24 | 0.00 | 0.39 |
| 130 | 69.63 | 74.24 (73.2) | 0.29 (0.1) | 0.06 | 0.00 | 0.32 |
| 127 | 64.89 | 69.33 (69.2) | 0.26 (0.25) | 0.00 | 0.05 | 0.05 |
| 125 | 61.92 | 66.25 (66.3) | 0.24 (0.25) | 0.05 | 0.07 | 0.09 |
| 123 | 61.36 | 65.58 (64.8) | 0.22 (0.1) | 0.33 | 0.01 | 0.00 |

At 123 the centre-front slice passes through the panel and the overlapping bands, because the front waist seam sits at 124.4.

**Under the bust, 130 to 135:**
- The side stands 1.4–1.9 off the figure at 135 and 1.0–1.4 at 134, just below the armhole.
- At 132 there is 0.6–0.8 of spare cloth either side of the princess seam.
- The Inner Front is under strain at the princess seam at about 132.8, 7.5 out from centre front, on both sides. A few triangles there are stretched up to 33% and others compressed by 20%, so a pucker point is likely.

**Bands:**
- **Lie flat:** the lower bands from about 137 to 142, and the upper bands from about 147 to 155. There they are 0.0–0.4 off the figure and within about 3–10° of the bodice.
- **Seam edges overall:** median 0.17–0.28 off the figure.
- **Finished edges overall:** median 0.47–0.60 off, worst 2.08.
- **Worst places:**
  - At 133, just above the crossing, the bands bridge between the breasts: finished edges up to 2.08 off, seam edges up to 1.2.
  - At J the bands turn 40–70° away from the bodice: finished edges 1.5–1.8 off.
- **Below the crossing:** the left band lies on the right side as sewn, 0.27–0.4 off the figure.

**Princess seam:** the marks sit 1.1–1.4 above their names at the bottom, falling to 0.2 below at the top (142 at 141.82). The seam crosses the bust 1.7 out from the bust point (8.2 against 6.5 from centre front).

**Stretch:**
- **Inner Fronts:** 2.2% across on average.
- **Side Fronts:** 2.5% lengthwise.
- **Backs:** 0.4% across, 1.2% lengthwise.
- **Upper bands:** under 1%.
- **Lower bands:** 1.1–1.4%.
- **Back neck band:** 2.4%.
- **Panels:** under 0.3%.
- **Peaks:** most at the shoulder corner (S2) and the crossing tack. Those are single triangles at seam corners.

**Panels:** they hang free. The side gaps are 5.34–5.36 at 116, 8.76–8.93 at 110, 14.33–14.82 at 101 and 15.66–15.91 at 97, against 5.0 / 8.2 / 14.0 / 15.4.

## 5. Whether each line held
- **Table, 135 to 130:** did not hold. The dress is 1.0 to 3.6 larger round than drafted. It sits on the lower curve of the bust but stands off at the side, and does not close into the crease at 133.
- **Table, 127 and 125:** held.
- **Table, 123:** about 0.8 large (see the note under the girth table).
- **"Nothing is stretched; the Inner Fronts do not pull across":** did not hold (2.2% across).
- **Reach from V to armhole:**

| Height | Cloth | Figure | Difference | Tailor's difference | Held? |
|---|---|---|---|---|---|
| 137.6 | 17.92 | 16.91 | 1.01 | 1.02 | Yes |
| 140 | 16.60 | 15.52 | 1.08 | about 0.93 | Roughly |
| 142 | 11.69 | 9.56 | 2.13 | about 0.99 | No |
| 144 | 9.82 | 7.17 | 2.65 | about 0.95 | No |

- **Front armhole lying on the figure from 133 to 140:** did not hold (gape).
- **Side at 135 lying on the figure:** did not hold (1.4–1.9 off).
- **V at 140 and J position:** did not hold.
- **Side gaps between the panels:** roughly held, 0.3–0.8 wider.
- **Close and smooth from bust to waist:** smooth from 125 to 131. Above that, see the side stand-off and the spare cloth at 132.
- **Bands lying flat along the V:** only in the middle sections.
- **Panels hanging straight and free:** held.

## 6. Faults and things I'm unsure of
**Faults:**
1. **Never stopped moving.** After 6,000 steps it was still creeping upward, about 0.2–0.3 mm per 400 steps. Fastest were the centre-back waist and back neck (+0.3 per 400 steps), then the side waists, S1 and the hems (+0.1–0.2).
2. **Front rides up.** The waist is 1.4 high at centre front, the crossing 2.1 high, and the hem 1.4 high at centre front.
3. **Front falls open.** The V is too wide and J too far out. The princess seam crosses outside the bust point.
4. **Armhole and side gape.** The front armhole and the side at 135 stand well off the figure.
5. **Too much girth at 130–135.**
6. **Inner Fronts pull across.**
7. **Back neck and armhole low.** The back neck seam is 2.2 below 158. The armhole bottom is 0.7–0.9 below 135.

**Unsure:**
- I can't tell how much of this comes from the draft and how much from the simulator, without adjusting it — which your rule forbids.
- My mirror model for where the left band lies on the right side is an approximation.
- I read "back neck 158" as the neck seam; the band's top edge is at 157.55.
- My angle estimate for the bands against the bodice is rough.

There were no dialogs or timeouts. Two errors in my own code were corrected and re-run.

## 7. Bench notes
- **Line order:** counter-clockwise entry also keeps order: line i starts at point i.
- **Compact piece readout:** `json.loads(pattern_api.GetPatternInputInformation(i))` gives corner positions and line lengths. `get_pattern_topology` is far too long to use.
- **Bounding box:** `GetBoundingBoxOfPattern(i)` returns `{'Height': '…', 'Width': '…'}` as strings, not a tuple.
- **Turning a piece on the figure:** `SetArrangementOrientation(i, 171)` accepts any angle and turns the piece in its plane. That is how I lined up a band drawn on its own axes.
- **Placement scale:**
  - On points 60 and 43, Y 75 puts a piece's centre at 1398 mm, about 5.5 mm per unit; one X unit is about 3.46° round.
  - On point 43, X 7/93 placed the back halves either side of centre back, where X 10/90 left a 10 cm gap.
  - The skirt-point formula 105 + 9.45·Y is confirmed.
  - Point numbers were the same as the notes on this import.
- **Texture scale is different across and along the cloth.** The single height-based scale in the notes is wrong for these two fabrics:
  - V2_Woven_Satin_1: 52.4934 mm/unit across, 34.5441 along.
  - V2_Woven_Memory_1: 55.4568 across, 50.1228 along.

  Calibrate each direction (box width or height ÷ texture range; centre = `GetPatternPiecePos` minus layout offset) and drafted corners land within 0.08 mm.
- **Sewing to an internal line works:**
  - `CreateInternalShapeWithPoints(piece, pts, False)` makes an open line.
  - `AddSeamlinePairGroup(pA, lineA, pB, childB, 0, dirA, dirB)` sews an outline line to it. The line runs from its first entered point.
  - `list_sewings` cannot name its line index and marks the seam turned; it still closed to 0.04.
- **Three-layer seams:** one line can take two `AddSeamlinePairGroup` seams; both return True and close.
- **Long replies:** read checkpoint IDs from the saved reply with `json.loads(...)["result"]["checkpoint_id"]`. Keep `execute_python` results small, because each reply repeats the result.
- **CPU setting:** taking a checkpoint did not reset the CPU setting.

**Files in C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom4:**
- pattern4.py, build4.py, registry4.json, seams4.json, seams4_sewn.json
- meas4.py, meas4b.py, settle4.py, settle_state.json
- probe/ (the exports)

Checkpoints: pieces built `246b1ae1…`, sewn `c6d1cd6d…`, arranged `5d86ada1…`, settled `1cf5537f…`.