# Kimono-style dress: the machinist's job sheet, run 5 (sent 2026-12-16 on the user's word: sash A, the real obi's size)

Stage 6 of `process-flow.md`, 2026-12-16, from build sheet version 6 (approved: "approved, go ahead with the
machinist job sheet"). To a fresh blind machinist: the "sample machinist and pattern cutter" role, Marvelous Designer
tools only, high effort, as in runs 1 to 4. Workshop notes version 8, unchanged. No earlier report is given.

**What changes from job sheet 4:** pattern 8 throughout: the Side Front below the bust point and its armhole, the
Side Front's waist gathered (open point 19), the Back's darts halved and its lower armhole, both panels flared as
ring segments, the hem expected at 61.0 all round; a sash stand-in put on after the dress has hung (open point 18);
the expected fit table from pattern 8; the report led by the tailor's three measurements (open point 20). Files
renamed `dress5`.

**For you to decide before it goes: the stand-in sash's size** (open point 18).
- What the tailor was told (answers 2): the sash's top edge "about 85 round", standing off the dress, holding
  nothing. Pattern 8 counts on that: at 130 the bodice is 86.3 round, "about 1.3 more than the sash's top edge".
- What our obi is: its inner face measures 74.3 round at 119 and 76.1 at 129.5 (`DJ_Obi`, sliced today). The 85 I
  gave the tailor was too big; I can't now find what it was read from.
- **A, the real obi's size (my proposal; drafted below):** bottom 74.3, top 76.1. It draws the bodice in by about
  10 at the top edge, as a real sash would, so the cloth above it blouses more than the tailor's 0.5. That is what
  the game's obi will do to it too, since the obi is rebuilt round whatever the dress becomes and the bigger it gets
  the further it stands off her under-bust (the fresh-eyes reviewer's fault 3 on Route A).
- **B, the tailor's size:** bottom 67.7 + 3 (the figure at 118.5 plus the layer), top 85. The dress then sits as the
  tailor expects, and the game's obi comes out about 9 bigger at its top than today's.

My other choices: the stand-in's cloth is V2_Woven_Memory_1, the firmest woven file used so far; it goes on after
1,000 steps, wrapped with its ends apart and then sewn shut at the centre back, so it draws in as it closes, which
is how a sash is put on, rather than dropped on as a closed ring.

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
- The fitting sash (see below): black, stiff. Use V2_Woven_Memory_1.zfab, or a firmer file if you find one, and say
  which.

THE WORKROOM RULE
Make it as drafted. Do not adjust the garment on the figure to make it sit better. If something cannot be made or
sewn as drafted, or does not sit as the pattern says it should, stop and report the fault.

THIS JOB HAS NO FOLDS
Leave section 5B of the workshop notes alone, apart from its dart lines: no fold settings, and never
`ImportPatternJSON`.

THE PATTERN
All in cm, finished seam lines, no allowances. Each piece is given for the wearer's LEFT side and seen from the
outside; cut its mirror for the right side. Bodice pieces: x across, y up, y = 0 on the waist seam, which sits at
height 123 on the figure. Edges are smooth curves through the points listed, in order, unless they say straight.

1. Inner Front (cut a mirror pair)
   - Waist edge: (-6.23, 0) to (0, 0).
   - Princess edge: (0, 0) straight up to J (0, 23.37). Length 23.37. Height marks (y): 125 at 2.03, 127 at 4.06,
     130 at 7.10, 131 at 8.10, 132 at 8.93, 133 at 9.94, 134 at 11.45, 135 at 12.85, 136 at 13.86, bust point at
     15.74, 140 at 18.60, 142 at 21.71.
   - V edge: J, (-0.58, 21.71), (-1.52, 18.60), (-2.36, 15.74), (-3.04, 12.85), (-3.58, 9.94), (-4.37, 7.10),
     crossing mark (-4.51, 6.59), (-5.21, 4.06), (-6.23, 0). Length 24.21.

2. Side Front (cut a mirror pair)
   - Waist edge: straight from (-20.51, -2.23) to (0.46, 0). Length 21.08. It is gathered to 13.40 (see SEAMS),
     the gathers spread evenly between two marks 1.0 in from each end.
   - Side seam: (0.46, 0), (0.59, 2.03), (0.69, 4.06), (0.67, 7.10), (0.64, 9.14), (1.16, 11.02), armhole base
     SB (1.08, 12.13). Length 12.20.
   - Armhole edge: it leaves SB square to the side seam: SB, (0.25, 12.13), (-0.55, 12.30), (-1.30, 12.70),
     (-2.15, 13.35), (-2.97, 14.24), (-3.75, 15.40), (-4.38, 16.68), (-4.52, 17.75), (-4.85, 18.80),
     (-5.50, 19.70), (-6.25, 20.55), (-6.70, 21.60), (-6.85, 23.00), (-6.75, 24.50), (-6.65, 26.50),
     (-6.30, 28.60), (-5.85, 30.60), (-5.45, 32.00), shoulder end S2 (-5.18, 33.16). Length 24.91.
   - Shoulder edge: S2 to S1 (-8.08, 37.59). Length 5.29.
   - V edge: S1, (-12.02, 32.83), (-13.40, 29.63), (-14.42, 27.09), (-15.32, 24.42), (-16.02, 21.63),
     J (-16.22, 20.07). Length 19.67.
   - Princess edge, joined with STRAIGHT lines through every point; height marks are the points named:
     J (-16.22, 20.07), (-16.17, 19.68), (-16.09, 19.30), (-16.08, 18.90), 142 (-16.23, 18.45), (-16.66, 17.95),
     (-17.28, 17.41), (-17.91, 16.83), 140 (-18.38, 16.22), (-18.79, 14.79), bust point (-18.86, 13.42), then one
     straight line to the waist end (-20.51, -2.23), with marks on it at 136 (-19.06, 11.55), 135 (-19.16, 10.55),
     134 (-19.31, 9.15), 133 (-19.47, 7.65), 132 (-19.57, 6.65), 131 (-19.66, 5.82), 130 (-19.76, 4.83),
     127 (-20.08, 1.80), 125 (-20.29, -0.21). Length 23.37: 7.63 above the bust point, 15.74 below it. Each height
     mark lies the same length from the waist as its mark on the Inner Front.

3. Back (cut a mirror pair)
   - Waist edge: (0, 0) to (5.25, 0); the dart's mouth; (6.75, 0) to (15.43, 0). Sewn length 13.93.
   - Waist dart, part of the outline: apex (6.0, 14.3), centred on x 6.0; the distance between its legs is 1.5 at
     y 0, 1.4 at 1.95, 1.3 at 3.89, 0.95 at 6.92, 0.8 at 7.93, 0.65 at 8.99, 0.5 at 10.05, 0.35 at 11.11, 0.2 at
     12.17, 0.1 at 13.25, 0 at 14.3.
   - Side seam: (15.43, 0), (15.33, 2.02), (16.09, 3.94), (17.00, 6.85), (17.42, 7.78), (17.89, 8.68),
     (18.35, 9.57), (18.82, 10.47), SB (19.36, 11.32). Length 12.20.
   - Armhole edge: it leaves SB square to the side seam: SB, (18.62, 11.80), (18.20, 12.40), (17.98, 13.30),
     (17.82, 14.50), (17.55, 15.90), (17.10, 17.40), (16.53, 18.79), (15.41, 21.44), (14.50, 23.52),
     (14.16, 25.50), (13.86, 27.51), (13.49, 29.73), (12.72, 32.47), S2 (12.03, 34.94). Length 25.10.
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

6. Front panel (cut 1, on the fold at centre front; half given, y = 0 at centre front on the waist seam). It is part
   of a ring centred at (0, 147.42).
   - Top edge, an arc of radius 147.42 about that centre: (0, 0), (9.99, 0.34), (19.93, 1.35). Length 19.99. Marks
     on it at 0.36 (0.36, 0.00) and 6.59 (6.59, 0.15) from centre front, so it splits into: centre 0.36, then 6.23,
     then 13.40 to the side.
   - Side edge: straight from (19.93, 1.35) to (28.65, -62.55). Length 64.50.
   - Hem: (0, -62.20), (7.11, -62.22), (14.24, -62.30), (21.41, -62.40), (28.65, -62.55), square to centre front.
     The hem is the final line: nothing is trimmed.

7. Back panel (cut a mirror pair; half given, y = 0 at centre back on the waist seam). It is part of a ring centred
   at (0, 60.62).
   - Top edge, an arc of radius 60.62 about that centre: (0, 0), (6.95, 0.40), (13.81, 1.59). Length 13.93. A mark
     on it at 5.25 from centre back (5.24, 0.23).
   - Centre back: straight from (0, 0) to (0, -65.30).
   - Side edge: straight from (13.81, 1.59) to (28.64, -61.79). Length 65.10.
   - Hem: (0, -65.30), (14.43, -64.37), (28.64, -61.79), square to centre back. The hem is the final line.

8. Fitting sash (cut 1, stiff black cloth, single layer). Not part of the garment: it stands in for the wide stiff
   sash the costume is worn with, so the bench can see how the dress sits under it. A straight-sided band 11.5 tall:
   its lower edge 74.3 long, its upper edge 76.1 long, its two ends straight and 11.5 long, drawn as a flat
   trapezoid (lower edge from (0, 0) to (74.3, 0), upper edge from (-0.9, 11.5) to (75.2, 11.5)).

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
- Panels to the waist seam, through the dress only: the front panel's top to the fronts' waist edges, each side from
  centre front: the centre 0.36 to the lower band's waist end, 6.23 to the Inner Front's waist edge, 13.40 to the
  Side Front's waist edge, which is 21.08 long and is gathered onto it evenly between its marks 1.0 in from each end.
  Each back panel half's top to its Back's waist edge: from centre back to the mark (5.25) to the Back's 5.25, the
  rest (8.68) to the Back's 8.68 beyond the dart; the dart's mouth is closed. Back panel halves to each other along
  the whole centre back, 65.30.
- The panels are not joined to each other at the sides: they hang free below the waist.
- The fitting sash: after the dress has hung on the figure for 1,000 steps, wrap the sash round it with its lower
  edge at height 118.5 and its upper edge at 130, its ends apart at centre back; then sew its two ends to each
  other, so it draws in round the dress as it closes, as a sash is put on. It is not sewn to the dress.

Your own decisions where the pattern leaves them open are fine, but list every one in your report.

WHERE IT SITS
Waist seam at 123 all round; the bands crossing at centre front at 129.5, just under the sash's upper edge; the
shoulder seam 9 to 14 out from the centre on top of the shoulder; the armhole's lowest point at 134.65; the back
neck at the base of the neck, 158; the hem at 61.0 at centre front, centre back and each panel's two corners.

HOW IT IS EXPECTED TO SIT
The tailor drafted this pattern assuming the cloth rests about 0.45 cm off the figure's surface wherever it lies on
it, and allowed for that. Measure air as the distance beyond that resting gap.

Over the bust: across the bust points the fronts lie on the figure (each front 18.27 against 17.25 of figure at the
bust point, 137.6). From each bust point the cloth drops almost straight down to the sash, bridging the hollow under
the bust: at 133 about 2.5 to 3 off the crease, with no cloth in the hollow. Soft gathered fullness rises from the
sash towards each bust point on the Side Fronts; the Inner Fronts and bands stay flat beside it. The armhole edges
lie on the figure's sides.

  height   figure   dress   over the figure
  135      85.0     91.8    6.8
  133      75.8     89.2    13.4 (bridging)
  130      69.6     86.3    16.7

At the sash: the bodice blouses slightly over the sash's upper edge, fullest over the gathers; under the sash the
waist room and the gathers are drawn in out of sight.

The panels, standing, off the figure: front about 6 at the hip (97), 9 at mid-thigh (80), 15 at the hem; back about
2 at the hip, 9 at mid-thigh, 15 at the hem, the back panel resting on the most prominent point of the seat (101)
over a strip about 8 wide, its flare's folds standing 2 to 5 off on either side. The front clears the tummy by about
2 at 113. The side gap between the panels: about 4 at 116, 8 at 110, 17 at 101, 20 at 97.

Save the project as <workroom>/dress5.zprj and export the draped garment, without the figure and without the
fitting sash, in metres, as <workroom>/dress5-draped.obj; and the fitting sash alone as <workroom>/sash5.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built, and how the gathers were made.
3. How you put it on the figure, how and when the sash went on, and how long you let it settle.
4. What you see on the figure, measured. First, these three: the panels' distance off the figure at the hem and at
   the seat, front and back; the hem's height at centre front, centre back and each panel's two corners; how far the
   bodice blouses over the sash's upper edge, front, sides and back. Then: the cloth below the bust points at 133,
   bridging the hollow or lying in it, and how far off; the front armhole from 133 to 140, how far off the figure
   beyond the resting gap, and any ridge, fold or gape; the gathers, how they sit and any point or ridge; the
   heights in "where it sits"; the bands: do they lie flat along the V; anywhere it strains, gapes, sags, buckles,
   folds or stands away; how much the cloth is stretched, and where most.
5. Each line of "how it is expected to sit": whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- Marvelous Designer restarted by the user, empty project; a fresh dialog watcher started by me.
- A fresh workroom with only the fitting figure (`fitting-figure.obj`, Body Type 1, arms 34 degrees) and
  `bench_kit.py` (`md-bench-kit.py`).
- The workshop notes, version 8, pasted where marked.
- Pattern 8's hem tables are taken as written; every edge length above recomputed from its points matches within 0.02.
