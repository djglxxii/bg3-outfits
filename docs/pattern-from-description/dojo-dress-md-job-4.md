# Kimono-style dress: the machinist's job sheet, run 4 (sent 2026-12-16 on the user's word)

Stage 6 of `process-flow.md`, 2026-12-16, from build sheet version 4 (approved). To a fresh blind machinist: the
"sample machinist and pattern cutter" role, Marvelous Designer tools only, high effort, as in runs 1 to 3. Workshop
notes version 8, unchanged; runs 1 to 3's bench notes are in the bench book, not folded. No earlier report is given.

**What changes from job sheet 3:** pattern 7 throughout the bodice (Inner Front, Side Front as a row of straight
lines, Back side seam and armhole), the lower band, both panels (wider tops, new hems, the back's centre-back seam
sewn to the hem), the seam lengths, where it sits and how it is expected to sit (the tailor's 0.45 allowance named as
its assumption only, build sheet open point 11), and the report led by the tailor's three measurements. Files
renamed `dress4`. My translation: the Side Front's princess "join with straight lines" is passed on as it is.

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
   - Princess edge: (0, 0) straight up to J (0, 23.37). Length 23.37. Height marks (y): 125 at 2.03, 127 at 4.06,
     130 at 7.10, 131 at 8.10, 132 at 8.93, 133 at 9.94, 134 at 11.45, 135 at 12.85, 136 at 13.86, bust point at
     15.74, 140 at 18.60, 142 at 21.71.
   - V edge: J, (-0.58, 21.71), (-1.52, 18.60), (-2.36, 15.74), (-3.04, 12.85), (-3.58, 9.94), (-4.37, 7.10),
     crossing mark (-4.51, 6.59), (-5.21, 4.06), (-6.23, 0). Length 24.21.

2. Side Front (cut a mirror pair)
   - Waist edge: (-12.94, 0) to (0.46, 0). Length 13.40.
   - Side seam: (0.46, 0), (0.59, 2.03), (0.69, 4.06), (0.67, 7.10), (0.64, 9.14), (1.16, 11.02), armhole base
     SB (1.08, 12.13). Length 12.20.
   - Armhole edge: SB, (-0.05, 12.31), (-1.21, 12.80), (-2.97, 14.24), (-4.38, 16.68), (-4.57, 18.70),
     (-5.23, 19.49), (-6.13, 20.03), (-6.44, 21.93), (-6.03, 24.12), (-6.51, 26.94), (-5.77, 30.18),
     shoulder end S2 (-5.18, 33.16). Length 24.99.
   - Shoulder edge: S2 to S1 (-8.08, 37.59). Length 5.29.
   - V edge: S1, (-12.02, 32.83), (-13.40, 29.63), (-14.42, 27.09), (-15.32, 24.42), (-16.02, 21.63),
     J (-16.22, 20.07). Length 19.67.
   - Princess edge, joined with STRAIGHT lines through every point (the points are close enough to make it smooth;
     its length is the length to sew). Height marks are the points named:
     (-12.94, 0), (-13.19, 0.98), 125 (-13.42, 1.97), (-13.61, 2.91), 127 (-13.80, 3.97), (-14.05, 5.53),
     130 (-14.28, 6.97), (-14.39, 7.60), 131 (-14.45, 7.95), (-14.45, 8.38), 132 (-14.52, 8.78), (-14.81, 9.13),
     133 (-15.27, 9.45), (-15.94, 9.73), 134 (-16.67, 10.01), (-17.33, 10.35), 135 (-17.87, 10.73),
     (-18.11, 11.12), 136 (-18.28, 11.64), (-18.62, 12.41), bust point (-18.86, 13.42), (-18.79, 14.79),
     140 (-18.38, 16.22), (-17.91, 16.83), (-17.28, 17.41), (-16.66, 17.95), 142 (-16.23, 18.45), (-16.08, 18.90),
     (-16.09, 19.30), (-16.17, 19.68), J (-16.22, 20.07). Length 23.37. Each height mark lies the same length from
     the waist as its mark on the Inner Front.

3. Back (cut a mirror pair)
   - Waist edge: (0, 0) to (4.50, 0); the dart's mouth; (7.50, 0) to (15.43, 0).
   - Waist dart, part of the outline: apex (6.0, 14.3); the legs curve outward, and the distance between them is
     3.0 at y 0, 2.8 at 1.95, 2.6 at 3.89, 1.9 at 6.92, 1.6 at 7.93, 1.3 at 8.99, 1.0 at 10.05, 0.7 at 11.11,
     0.4 at 12.17, 0.2 at 13.25, 0 at 14.3, centred on x 6.0.
   - Side seam: (15.43, 0), (15.33, 2.02), (16.09, 3.94), (17.00, 6.85), (17.42, 7.78), (17.89, 8.68),
     (18.35, 9.57), (18.82, 10.47), SB (19.36, 11.32). Length 12.20.
   - Armhole edge: SB, (18.81, 11.90), (18.73, 12.90), (17.82, 15.76), (16.53, 18.79), (15.41, 21.44),
     (14.50, 23.52), (14.16, 25.50), (13.86, 27.51), (13.49, 29.73), (12.72, 32.47), S2 (12.03, 34.94).
     Length 24.95.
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
   - Seam edge: exactly the Inner Front's V edge, J (0, 23.37) to (-6.23, 0), through the same points. Length 24.21.
   - Finished edge: (-1.96, 23.83), (-2.48, 22.35), (-3.43, 19.21), (-4.28, 16.30), (-4.99, 13.28), (-5.53, 10.37),
     (-6.30, 7.62), crossing point (-6.44, 7.12), (-7.14, 4.57), (-8.29, 0). Length 24.68.
   - J end: J to (-1.96, 23.83), length 2.01. Waist end: (-6.23, 0) to (-8.29, 0), along the waist seam, 2.06.
   - The crossing point is where the bands' finished edges meet at centre front, at height 129.5.

5. Back neck band (cut 1, firm white cloth): a single-layer curved strip, centre of curvature (0, 0). Finished top
   edge on radius 9.73: (-7.34, -6.38), (-4.03, -8.85), (0, -9.73), (4.03, -8.85), (7.34, -6.38); length 16.64.
   Seam edge on radius 11.73: (-8.85, -7.70), (-4.86, -10.67), (0, -11.73), (4.86, -10.67), (8.85, -7.70);
   length 20.06, with a corner at (0, -11.73), centre back. Straight ends join them.

6. Front panel (cut 1, on the fold at centre front; half given, y = 0 on the waist seam): top (0, 0) to
   (19.99, 0), with corners at 0.36 and 6.59 from centre front (each side), so the top splits into: centre 0.72,
   then 6.23 and 13.40 each side; side (19.99, 0), (19.62, -3), (19.33, -6), (19.14, -9), (19.03, -12), a smooth
   curve through these, then straight to (18.00, -63.19), length 63.25; hem a smooth curve from (18.00, -63.19) to
   (0, -61.75), square to centre front. The hem is the final line: nothing is trimmed.

7. Back panel (cut a mirror pair; half given): top (1.0, 0) to (13.43, 0), with a corner at (5.50, 0); side
   (13.43, 0), (13.94, -3), (14.53, -6), (15.22, -9), (15.99, -12), a smooth curve through these, then straight
   to (19.15, -23.6), then straight to (19.15, -63.64), length 64.34; hem a smooth curve from (19.15, -63.64) to
   (0, -64.35), square to centre back; centre-back seam (0, -64.35) up to (0, -18.0), then curving to (1.0, 0).
   The hem is the final line.

SEAMS
- Princess: each Inner Front's princess edge to its Side Front's princess edge (23.37 to 23.37), each height mark to its partner.
- Side seams: each Side Front's side seam to the Back's side seam (12.20 to 12.20).
- Shoulders: each Side Front's shoulder edge to the Back's (5.29 to 5.90: ease the back in evenly).
- Back darts: each dart's two legs to each other.
- Centre back: the two Back halves' centre-back seams to each other (33.7).
- Front bands: each upper band's seam edge to its Side Front's V edge (19.67 to 19.67), each lower band's seam edge
  to its Inner Front's V edge (24.21 to 24.21), point for point, nothing eased in. Each upper band's J end to its
  lower band's J end (2.02 to 2.01).
- Back neck band: its seam edge to the two Backs' neck edges (10.03 each), its centre-back corner on the centre-back
  seam; each end to its side's upper band's shoulder end (2.0 to 2.09).
- The crossover, the tailor's way: lay the wearer's left front over the right, so the bands' outer edges cross at
  centre front at height 129.5 (the crossing points). Tack the crossing. From the crossing down to the waist, the
  left lower band's finished edge is sewn to the right side where it lies. Both lower bands' waist ends go into the
  waist seam with the panel.
- Panels to the waist seam, through the dress only: the front panel's top to the fronts' waist edges, side seam to
  side seam (13.40 Side Front, 6.23 Inner Front, each side; the centre 0.72 lies under the bands' lower ends and is
  sewn to them); each back panel half's top to its Back's waist edge (its 4.50 from the corner to the centre back
  end, its 7.93 to the side end; the dart's mouth is closed). Back panel halves to each other along the whole
  centre-back seam, (0, -64.35) to (1.0, 0).
- The panels are not joined to each other at the sides: they hang free below the waist.

Your own decisions where the pattern leaves them open are fine, but list every one in your report.

WHERE IT SITS
Waist seam at 123 all round; the bands crossing at centre front at 129.5; the shoulder seam 9 to 14 out from the
centre on top of the shoulder; the armhole's lowest point at 135; the back neck at the base of the neck, 158; the
hem at about 61.05 at centre front and centre back, 61.0 to 61.1 at the front panel's corners, 61.0 to 61.3 at
the back panel's corners.

HOW IT IS EXPECTED TO SIT
The tailor drafted this pattern assuming the cloth rests about 0.45 cm off the figure's surface wherever it lies on
it, and allowed for that. Measure air as the distance beyond that resting gap. Girth of the figure, girth of the
dress (closed part of the bodice), and the expected air beyond the resting gap:

  height   figure   dress   air
  135      85.0     89.0    0.2   lies on the lower curve of the bust
  134      81.2     85.1    0.2
  133      75.8     79.6    0.15  lies into the hollow under the bust (the crease)
  132      72.9     76.6    0.15
  131      71.3     74.9    0.1
  130      69.6     73.2    0.1
  127      64.9     69.2    0.25
  125      61.9     66.3    0.25
  123      61.4     64.8    0.1

Nothing is stretched; the Inner Fronts do not pull across. Over the bust, from the V to the armhole, each front
reaches across the figure: 18.27 against 17.25 at the bust point (137.6), 15.53 against 14.6 at 140, 12.24 against
11.25 at 142, 9.75 against 8.8 at 144, the difference being the resting gap and up to 0.2 spare. The front armhole
edge lies on the figure from 133 to 140, no further off than the resting gap; the side at 135 likewise. At height
140 the V shows 5.5 of the figure between the bands' outer edges, possibly up to 0.3 more; J sits about 6.6 out
from centre front. The side gap between the panels: about 5.0 at 116, 8.2 at 110, 14.0 at 101, 15.4 at 97.

Close and smooth from the bust to the waist with no fold or roll of spare cloth under the bust, the bands lying flat
along the V, the panels hanging straight and free.

Save the project as <workroom>/dress4.zprj and export the draped garment, without the figure, in metres, as
<workroom>/dress4-draped.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. How you put it on the figure and how long you let it settle.
4. What you see on the figure, measured. First, these three: the waist seam's height at centre front, at each
   side and at centre back; the V's width at 140 between the bands' outer edges, and how far J sits out from centre
   front; the front armhole from 133 to 140, how far off the figure beyond the resting gap, and any ridge, fold or
   gape. Then: the heights in "where it sits"; the dress's girth and the air at each
   height in the table above, front, sides and back; the bands: do they lie flat on the dress along the V, and how
   far off it at the worst point, at the seam edge and the finished edge; the hem at centre front, centre back
   and each panel's two corners; anywhere it strains, gapes, sags, buckles, folds or stands away, above all under
   the bust between 130 and 135; the princess seam, any point or pucker and where; how much the cloth is stretched,
   and where most.
5. Each line of the table and of the description under it: whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- Marvelous Designer restarted by the user, empty project; a fresh dialog watcher started by me.
- A fresh workroom with only the fitting figure (`fitting-figure.obj`, Body Type 1, arms 34 degrees) and
  `bench_kit.py` (`md-bench-kit.py`).
- The workshop notes, version 8, pasted where marked.
