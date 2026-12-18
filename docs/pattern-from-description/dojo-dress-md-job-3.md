# Kimono-style dress: the machinist's job sheet, run 3 (sent 2026-12-16 on the user's word)

Stage 6 of `process-flow.md`, 2026-12-16, from build sheet version 3 (approved). To a fresh blind machinist: the
"sample machinist and pattern cutter" role, Marvelous Designer tools only, high effort, as in runs 1 and 2.
Workshop notes version 8, unchanged; runs 1 and 2's bench notes are in the bench book, not folded. No earlier report
is given.

**What changes from job sheet 2:** the Side Front (pattern 6: new armhole, shoulder, V and princess points above
135), the upper band's heading (its own axes now, since the Side Front's V edge is turned), the over-the-bust figures
in the expected sit, and two more things to report (the princess seam at 140 to 142, the front armhole from 133 to
140). The rest is job sheet 2's text. Files renamed `dress3`.

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the pattern below and put it on the fitting figure.

THE CLOTH
- Dress and panels: a mid-weight silk satin, smooth with a soft sheen, red. Use the nearest woven satin file
  (V2_Woven_Satin_1.zfab if there is one) and say which you used.
- Collar bands: white, as firm as an interfaced collar. Use V2_Woven_Memory_1.zfab, and say if you use another.

THE WORKROOM RULE
Make it as drafted. Do not adjust the garment on the figure to make it sit better. If something cannot be made or
sewn as drafted, or does not sit as the pattern says it should, stop and report the fault.

THIS JOB HAS NO FOLDS
Leave section 5B of the workshop notes alone, apart from its dart lines: no fold settings, and never
`ImportPatternJSON`.

THE PATTERN
All in cm, finished seam lines, no allowances. Each piece is given for the wearer's LEFT side and seen from the
outside; cut its mirror for the right side. Bodice pieces: x across, y up, y = 0 on the waist seam, which sits at
height 123 on the figure. Edges are smooth curves through the points listed, in order.

1. Inner Front (cut a mirror pair)
   - Waist edge: (-6.23, 0) to (0, 0).
   - Princess edge: (0, 0) straight up to J (0, 22.86). Length 22.86. Height marks: 4.06 (127), 7.10 (130),
     10.10 (133), 13.07 (135), 15.67 (bust point), 18.24 (140), 21.24 (142).
   - V edge: J, (-0.58, 21.24), (-1.52, 18.24), (-2.36, 15.67), (-3.04, 13.07), (-3.58, 10.10), (-4.37, 7.10),
     crossing mark (-4.51, 6.59), (-5.21, 4.06), (-6.23, 0). Length 23.72.

2. Side Front (cut a mirror pair)
   - Waist edge: (-12.94, 0) to (-0.25, 0). Length 12.69.
   - Side seam: (-0.25, 0), (-0.12, 2.03), (-0.02, 4.06), (-0.04, 7.10), (-0.06, 9.14), (0.48, 11.01), armhole base
     SB (0.44, 12.02). Length 12.19.
   - Armhole edge: SB, (-0.70, 12.33), (-1.85, 12.84), (-3.61, 14.28), (-5.04, 16.71), (-5.27, 18.73),
     (-5.95, 19.50), (-6.81, 20.02), (-7.06, 21.91), (-6.60, 24.11), (-7.04, 26.92), (-6.28, 30.18),
     shoulder end S2 (-5.58, 33.19). Length 25.00.
   - Shoulder edge: S2 to S1 (-8.60, 37.53). Length 5.29.
   - V edge: S1, (-12.40, 32.66), (-13.69, 29.43), (-14.64, 26.86), (-15.47, 24.17), (-16.09, 21.36),
     J (-16.24, 19.79). Length 19.67.
   - Princess edge: J, (-16.21, 18.17), (-18.32, 16.03), bust point (-18.79, 13.50), (-18.23, 12.00),
     (-17.84, 11.08), (-16.65, 10.34), (-15.26, 9.63), (-14.52, 8.95), (-14.45, 7.95), (-14.28, 6.97),
     (-13.80, 3.97), (-13.42, 1.97), (-12.94, 0). Length 22.85. One smooth curve, kept at 22.85: it bulges towards
     centre front at the bust point, swings towards the armhole between 140 and 142, and the swing between 132 and
     135 is the cup under the bust; do not straighten either. Notches by length from J, matching the Inner Front:
     142 at 1.62, 140 at 4.62, bust point at 7.19.

3. Back (cut a mirror pair)
   - Waist edge: (0, 0) to (4.50, 0); the dart's mouth; (7.50, 0) to (14.72, 0).
   - Waist dart, part of the outline: apex (6.0, 14.3); the legs curve outward, and the distance between them is
     3.0 at y 0, 2.8 at 1.95, 2.6 at 3.89, 1.9 at 6.92, 1.6 at 7.93, 1.3 at 8.99, 1.0 at 10.05, 0.7 at 11.11,
     0.4 at 12.17, 0.2 at 13.25, 0 at 14.3, centred on x 6.0.
   - Side seam: (14.72, 0), (14.62, 2.02), (15.38, 3.94), (16.29, 6.85), (16.71, 7.78), (17.18, 8.68),
     (17.64, 9.57), (18.11, 10.47), SB (18.65, 11.32). Length 12.21.
   - Armhole edge: SB, (18.10, 11.90), (18.05, 12.90), (17.32, 15.76), (16.26, 18.79), (15.27, 21.44),
     (14.42, 23.52), (14.12, 25.50), (13.86, 27.51), (13.49, 29.73), (12.72, 32.47), S2 (12.03, 34.94).
     Length 24.73.
   - Shoulder edge: S2 to S1 (6.44, 36.83). Length 5.90.
   - Neck edge: S1, (1.75, 34.70), top of centre back (-2.95, 33.40). Length 10.03.
   - Centre-back seam: (-2.95, 33.40), (-1.79, 29.05), (-1.05, 25.15), (-0.46, 21.31), (0.02, 17.43),
     (0.12, 15.41), (0.12, 13.25), (0.09, 12.17), (0.03, 10.05), (0, 8.46), (0, 0). Length 33.7.

4a. Upper front band (cut a mirror pair, firm white cloth, single layer; drawn on its own axes: its seam edge is the
   Side Front's V edge, the same shape and length, turned)
   - Seam edge: S1 (-7.31, 36.84), (-11.95, 32.75), (-13.82, 29.82), (-15.23, 27.47), (-16.54, 24.98),
     (-17.67, 22.33), J (-18.11, 20.82). Length 19.67: it sews point for point to the Side Front's V edge.
   - Finished edge: (-8.16, 38.75), (-13.48, 34.06), (-15.52, 30.87), (-16.97, 28.45), (-18.35, 25.84),
     (-19.56, 23.00), (-19.97, 21.60). Length 21.20.
   - Shoulder end: S1 to (-8.16, 38.75), length 2.09. J end: J to (-19.97, 21.60), length 2.02.

4b. Lower front band (cut a mirror pair, firm white cloth, single layer; drawn on the Inner Front's axes)
   - Seam edge: exactly the Inner Front's V edge, J (0, 22.86) to (-6.23, 0), through the same points. Length 23.72.
   - Finished edge: (-1.96, 23.32), (-2.48, 21.88), (-3.43, 18.85), (-4.28, 16.23), (-4.99, 13.50), (-5.53, 10.53),
     (-6.30, 7.62), crossing point (-6.44, 7.12), (-7.14, 4.57), (-8.29, 0). Length 24.18.
   - J end: J to (-1.96, 23.32), length 2.01. Waist end: (-6.23, 0) to (-8.29, 0), along the waist seam, 2.06.
   - The crossing point is where the bands' finished edges meet at centre front, at height 129.5.

5. Back neck band (cut 1, firm white cloth): a single-layer curved strip, centre of curvature (0, 0). Finished top
   edge on radius 9.73: (-7.34, -6.38), (-4.03, -8.85), (0, -9.73), (4.03, -8.85), (7.34, -6.38); length 16.64.
   Seam edge on radius 11.73: (-8.85, -7.70), (-4.86, -10.67), (0, -11.73), (4.86, -10.67), (8.85, -7.70);
   length 20.06, with a corner at (0, -11.73), centre back. Straight ends join them.

6. Front panel (cut 1, on the fold at centre front; half given, y = 0 on the waist seam): top (0, 0) to
   (19.28, 0); side (19.28, 0) to (18.00, -61.69), length 61.70; hem a smooth curve from (18.00, -61.69) to
   (0, -61.40), square to centre front. The hem is the final line: nothing is trimmed. Corners on the top at 0.36 and 6.59 from centre front (each side), so the
   top splits into: centre 0.72, then 6.23 and 12.69 each side.

7. Back panel (cut a mirror pair; half given): top (1.0, 0) to (12.72, 0), with a corner at (5.50, 0); side
   (12.72, 0), (19.15, -23.6), (19.15, -63.64), length 64.50; hem a smooth curve from (19.15, -63.64) to
   (0, -64.20), square to centre back; centre-back seam (0, -64.20) up to (0, -18.0), then curving to (1.0, 0).
   The hem is the final line.

SEAMS
- Princess: each Inner Front's princess edge to its Side Front's princess edge (22.86 to 22.85).
- Side seams: each Side Front's side seam to the Back's side seam (12.19 to 12.21).
- Shoulders: each Side Front's shoulder edge to the Back's (5.29 to 5.90: ease the back in evenly).
- Back darts: each dart's two legs to each other.
- Centre back: the two Back halves' centre-back seams to each other (33.7).
- Front bands: each upper band's seam edge to its Side Front's V edge (19.67 to 19.67), each lower band's seam edge
  to its Inner Front's V edge (23.72 to 23.72), point for point, nothing eased in. Each upper band's J end to its
  lower band's J end (2.02 to 2.01).
- Back neck band: its seam edge to the two Backs' neck edges (10.03 each), its centre-back corner on the centre-back
  seam; each end to its side's upper band's shoulder end (2.0 to 2.09).
- The crossover, the tailor's way: lay the wearer's left front over the right, so the bands' outer edges cross at
  centre front at height 129.5 (the crossing points). Tack the crossing. From the crossing down to the waist, the
  left lower band's finished edge is sewn to the right side where it lies. Both lower bands' waist ends go into the
  waist seam with the panel.
- Panels to the waist seam, through the dress only: the front panel's top to the fronts' waist edges, side seam to
  side seam (12.69 Side Front, 6.23 Inner Front, each side; the centre 0.72 lies under the bands' lower ends and is
  sewn to them); each back panel half's top to its Back's waist edge (its 4.50 from the corner to the centre back
  end, its 7.22 to the side end; the dart's mouth is closed). Back panel halves to each other along the centre-back
  seam (0, -63.6) to (1.0, 0).
- The panels are not joined to each other at the sides: they hang free below the waist.

Your own decisions where the pattern leaves them open are fine, but list every one in your report.

WHERE IT SITS
Waist seam at 123 all round; the bands crossing at centre front at 129.5; the shoulder seam 9 to 14 out from the
centre on top of the shoulder; the armhole's lowest point at 135; the back neck at the base of the neck, 158; the
hem at 61.0 to 61.2 at centre front, 61.0 to 61.4 at centre back, about 61.3 to 61.7 at the panels' corners.

HOW IT IS EXPECTED TO SIT
Girth of the figure, girth of the dress (closed part of the bodice), and the average air between them:

  height   figure   dress   air
  135      85.0     86.2    0.2   lies on the lower curve of the bust
  134      81.2     82.3    0.2
  133      75.8     76.8    0.05  lies into the hollow under the bust (the crease)
  132      72.9     73.8    0.05
  131      71.3     72.1    0.05
  130      69.6     70.4    0.1
  127      64.9     66.4    0.25
  125      61.9     63.5    0.25
  123      61.4     62.0    0.1

Over the bust, each front reaches 0.2 to 0.3 further across the figure than the figure's own surface from the V to
the armhole: 17.56 against 17.25 at the bust point (137.6), 14.82 against 14.6 at 140, 11.53 against 11.25 at 142.
The front armhole edge lies on the figure's side from 135 to 140, with no ridge along it and no fold running back to
the side seam; at 135 the side is about 0.1 off the figure.
The back halves are 0.4 bigger than the figure. At height 140 the V shows 5.5 of the figure between the bands'
outer edges. The side gap between the panels: about 5.0 at 116, 8.2 at 110, 14.0 at 101, 15.4 at 97.

Close and smooth from the bust to the waist with no fold or roll of spare cloth under the bust, the bands lying flat
along the V, the panels hanging straight and free.

Save the project as <workroom>/dress3.zprj and export the draped garment, without the figure, in metres, as
<workroom>/dress3-draped.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. How you put it on the figure and how long you let it settle.
4. What you see on the figure, measured: the heights in "where it sits"; the dress's girth and the air at each
   height in the table above, front, sides and back; the bands: do they lie flat on the dress along the V, and how
   far off it at the worst point, at the seam edge and the finished edge; the hem at centre front, centre back
   and each panel's two corners; anywhere it strains, gapes, sags, buckles, folds or stands away, above all under
   the bust between 130 and 135; the front armhole from 133 to 140, how far off the figure and any ridge or fold;
   the princess seam between 140 and 142, any point or pucker and where.
5. Each line of the table and of the description under it: whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- Marvelous Designer restarted by the user, empty project; a fresh dialog watcher started by me.
- A fresh workroom with only the fitting figure (`fitting-figure.obj`, Body Type 1, arms 34 degrees) and
  `bench_kit.py` (`md-bench-kit.py`).
- The workshop notes, version 8, pasted where marked.
