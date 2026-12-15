# Pocket skirt: the machinist's job sheet, run 2 (sent)

Sent 2026-12-15 on the user's word at gate 6. Stage 6 of `process-flow.md`, 2026-12-15, from build sheet version 3 (approved). To a fresh blind machinist, same
role, tools and effort as run 1. Workshop notes version 8, unchanged (open point 4).

**What the machinist gets:** the unpleated skirt of build sheet version 3, worked out by `tools/pouch_skirt_strips.py`
from `pouch-skirt-pattern-3.md`: 23 strips, one per pleat face (S14 is the pocket back's face), each from its
stitch-down line L' (left edge) to its fold edge C (right edge), scaled across to the tailor's inside girth. Checked
by the script: strip tops add up to 80.50 (the tailor's 80.5), hems to 124.02 (124.0). Neighbouring edges differ by
at most 0.23 cm (the tailor: steps up to 0.16 at the top go into the band). The band is pattern 3's facings, single
layer (80.21 round its lower edge against the skirt's 80.50). The side seams' notches are the tailor's, scaled the
same way. Placements from run 1 are given as a starting point (job text, not a workshop-notes change).

```text
Here is a job for the bench: make up the pattern below and put it on the fitting figure.

THE CLOTH
Supple, smooth garment leather, about 1.1 mm thick, orange. Use the same leather file as the machinist before you
(V2_Leather_Full_Grain.zfab), and say if you use another.

THE WORKROOM RULE
Make it as drafted. Do not adjust the garment on the figure to make it sit better. If something cannot be made or
sewn as drafted, or does not sit as the pattern says it should, stop and report the fault.

THIS JOB HAS NO FOLDS
Leave section 5B of the workshop notes alone: no fold settings, and never `ImportPatternJSON`.

THE PATTERN
All in cm, finished lines, no allowances. x across, y up, each piece seen from the outside, its hem centre at (0, 0).

The skirt is 23 strips, S01 to S23, sewn side by side into a ring. Going round from centre back by the wearer's
right side: S01 to S13, S14 at the front on the wearer's left, then S15 to S23 back to centre back. Each strip:
- its left edge is a smooth curve through the points given, top to hem; where only two points are given it is
  straight;
- its right edge is straight;
- its top and its hem are straight lines between the ends of the two edges.

S01
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52
S02
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52
S03
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52
S04
  left edge, top to hem: (-1.68, 24.40), (-1.81, 16.10), (-1.94, 10.40), (-2.24, 7.90), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.68, 24.40)
  top 3.37, hem 5.03, left edge 24.43, right edge 24.41
S05
  left edge, top to hem: (-1.84, 24.40), (-1.92, 16.10), (-1.77, 10.40), (-2.32, 7.10), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.84, 24.40)
  top 3.69, hem 5.03, left edge 24.45, right edge 24.41
S06
  left edge, top to hem: (-1.63, 24.40), (-2.08, 17.10), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.89, 24.40)
  top 3.52, hem 5.03, left edge 24.42, right edge 24.41
S07
  left edge, top to hem: (-0.90, 24.30), (-1.96, 17.00), (-2.46, 10.60), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (2.39, 24.30)
  top 3.29, hem 5.03, left edge 24.40, right edge 24.30
S08
  left edge, top to hem: (-1.26, 24.30), (-1.91, 17.00), (-2.26, 10.80), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.95, 24.30)
  top 3.21, hem 5.03, left edge 24.34, right edge 24.31
S09
  left edge, top to hem: (-1.56, 24.20), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.56, 24.20)
  top 3.13, hem 5.03, left edge 24.22, right edge 24.22
S10
  left edge, top to hem: (-1.56, 24.10), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.56, 24.10)
  top 3.13, hem 5.03, left edge 24.12, right edge 24.12
S11
  left edge, top to hem: (-1.56, 24.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.56, 24.00)
  top 3.13, hem 5.03, left edge 24.02, right edge 24.02
S12
  left edge, top to hem: (-1.32, 24.00), (-1.85, 16.80), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.56, 24.00)
  top 2.89, hem 5.03, left edge 24.03, right edge 24.02
S13
  left edge, top to hem: (-1.32, 24.00), (-1.85, 16.80), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.56, 24.00)
  top 2.89, hem 5.03, left edge 24.03, right edge 24.02
S14 (pocket)
  left edge, top to hem: (-4.65, 24.10), (-6.66, 0.00)
  right edge, hem to top: (6.66, 0.00), (4.65, 24.10)
  top 9.29, hem 13.32, left edge 24.18, right edge 24.18
S15
  left edge, top to hem: (-0.91, 24.30), (-1.97, 17.00), (-2.32, 10.70), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (2.07, 24.30)
  top 2.98, hem 5.03, left edge 24.39, right edge 24.30
S16
  left edge, top to hem: (-0.66, 24.40), (-1.96, 17.10), (-2.46, 10.70), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (2.39, 24.40)
  top 3.04, hem 5.03, left edge 24.54, right edge 24.40
S17
  left edge, top to hem: (-1.79, 24.40), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.79, 24.40)
  top 3.59, hem 5.03, left edge 24.41, right edge 24.41
S18
  left edge, top to hem: (-1.84, 24.40), (-1.92, 16.10), (-1.77, 10.40), (-2.32, 7.10), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.84, 24.40)
  top 3.69, hem 5.03, left edge 24.45, right edge 24.41
S19
  left edge, top to hem: (-1.64, 24.40), (-1.77, 16.10), (-1.98, 10.40), (-2.23, 7.90), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.64, 24.40)
  top 3.28, hem 5.03, left edge 24.42, right edge 24.42
S20
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52
S21
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52
S22
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52
S23
  left edge, top to hem: (-1.60, 24.50), (-1.74, 16.20), (-2.03, 10.50), (-2.21, 8.00), (-2.52, 0.00)
  right edge, hem to top: (2.52, 0.00), (1.60, 24.50)
  top 3.20, hem 5.03, left edge 24.52, right edge 24.52

Seams:
- Skirt: each strip's right edge to the next strip's left edge: S01 to S02, S02 to S03, ... S22 to S23, and S23's
  right edge to S01's left edge (centre back). Where two edges differ by up to 0.25, ease the longer in evenly.
- Band: the front to each back half at the sides; the two back halves to each other at centre back.
- Skirt to band, along the lower edge of the band (the skirt's tops add up to 0.29 more than the band; ease it in
  evenly):
  - back half on the wearer's right: S01 to S06, and the first 0.47 of S07's top (from its left end);
  - front: the rest of S07's top, S08 to S16, and the first 2.72 of S17's top;
  - back half on the wearer's left: the rest of S17's top, S18 to S23.
  The band's centre back meets the seam between S23 and S01.

Band (single layer). Coordinates from the centre of each piece's top edge, y up; each edge listed as centre,
middle, end; the edges are smooth curves through them.

| Piece | Top edge | Bottom edge |
|---|---|---|
| Band front (cut 1) | (0, 0), (±8.74, 1.02), (±17.02, 4.02) | (0, −4.00), (±9.69, −2.98), (±18.91, 0.26) |
| Band back half (cut a pair) | centre back (0, 0), (9.25, 1.02), side (18.06, 4.04) | (0, −4.43), (10.19, −3.19), (19.85, 0.23) |

Edge lengths: front 35.30 top, 39.11 bottom; each back half 18.65 top, 20.55 bottom. The side ends are 4.21 long,
the centre back 4.43, the centre front 4.00.

Where it sits: the band's top edge level at 117 and its lower edge level at 113, all round; the hem level at 90.

How it is expected to sit (girth of the figure, girth of the skirt, average air, and air by region, cm):

  height   figure   skirt   air    front                       sides   back
  117      71.1     72.4    0.21   0.2                         0.2     0.2
  113      78.6     80.5    0.30   0.3                         0.3     0.3
  110      83.8     86.3    0.40   0.4                         0.4     0.4
  106      90.6     94.7    0.65   0.65 (1.6 at S14)           0.5     0.5
  100      98.5    105.5    1.11   0.8 (1.4 at S14)            1.2     1.05
   97      99.6    112.4    2.05   1.55                        1.9     2.1 centre, 2.5 behind the hips
   94      98.3    117.4    3.04   2.8                         3.2     2.9 to 3.2
   90      95.9    124.0    4.47   4.5                         4.5     4.5

Close to the figure from the band down to about 102, room at the sides of the hips rather than resting on them,
touching the seat at about 1, then leaving the figure evenly from about 98, with an oval hem at 90 all round.

A STARTING POINT FOR PLACING IT
A machinist before you put a two-piece skirt and this band on this figure. What worked for them: the skirt front on
point 98 at (50, 99, 50) and the back on point 95 at (0, 99, 50); the band front on point 62 at (50, 32, 30); the
back halves on point 45 at (88, 35, 30) for the wearer's right and (12, 35, 30) for the left; all Curved,
orientation 180. A piece's side ends start higher than its centre by its curve's rise. Strips are narrow: place
each round the cylinder at its own X.

Save the project as <workroom>/pocketskirt2.zprj and export the draped garment, without the figure, in metres, as
<workroom>/pocketskirt2-draped.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. How you put it on the figure and how long you let it settle.
4. What you see on the figure, measured: the height of the band's top and bottom edge and of the hem at centre
   front, the sides and centre back; the skirt's girth at each height in the table above; the air at the front,
   sides and back at each of those heights; the hem's width and depth; and anywhere it strains, gapes, sags, buckles
   or stands away.
5. Each line of the table above and of the description under it: whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- MD clear of run 1's project (a new project), dialog watcher running (still running from run 1), a fresh
  workroom with only the fitting figure and `bench_kit.py`.
- The workshop notes are pasted where marked.
