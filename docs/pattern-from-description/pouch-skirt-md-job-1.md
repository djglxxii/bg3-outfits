# Pocket skirt: the machinist's job sheet, run 1 (sent)

Sent 2026-12-15 on the user's word at gate 6. Stage 6 of `process-flow.md`, 2026-12-15, from build sheet version 2 (approved). To a fresh blind machinist:
"sample machinist and pattern cutter" role, Marvelous Designer tools only, high effort, as in
`docs/pattern-from-description.md`. Workshop notes version 8 go after the job, unchanged; the job tells it to
leave their folds section alone.

**What the machinist gets is not the tailor's pattern word for word.** It is the unpleated skirt the build sheet
calls for, worked out by me from `pouch-skirt-pattern-2.md`: the tailor's inside girths (80.5 at the band seam,
124.0 at the hem), its lengths by position (23.7 at centre front to 24.6 at centre back, from its pleat-length
table), and its band facing pieces as the band, single layer. The skirt is cut as two cone panels, front and
back, sewn at the sides; the split at the sides follows the tailor's band (front 38.1, back 42.2 along the band
seam). No pleat, fold, pocket or ring is in it. Panel numbers checked by script: hem 58.49 + 65.51 = 124.0; tops
38.10 and 42.20 match the band's lower edges; side seams 24.33 on both panels.

```text
Here is a job for the bench: make up the pattern below and put it on the fitting figure.

THE CLOTH
Supple, smooth garment leather, about 1.1 mm thick, orange. It should stand a little away from the body below
the hip, not cling.

THE WORKROOM RULE
Make it as drafted. Do not adjust the garment on the figure to make it sit better. If something cannot be made or
sewn as drafted, or does not sit as the pattern says it should, stop and report the fault.

THIS JOB HAS NO FOLDS
Leave section 5B of the workshop notes alone: no fold settings, and never `ImportPatternJSON`.

THE PATTERN
All in cm, finished lines, no allowances. x runs across, y runs up, each piece seen from the outside. Heights are
above the floor on the fitting figure.

Skirt front (cut 1) and skirt back (cut 1). Each is a part of a cone laid flat: the hem and the top are smooth
curves through the points given, the sides are straight lines from the end of the hem to the end of the top.
Listed left to right, nine points per edge.

Skirt front: span 48.72 deg; hem 58.49; top 38.10; side seams 24.33; centre 23.70
  hem: (-28.37, 6.12)  (-21.56, 3.47)  (-14.51, 1.55)  (-7.30, 0.39)  (0.00, 0.00)  (7.30, 0.39)  (14.51, 1.55)  (21.56, 3.47)  (28.37, 6.12)
  top: (-18.34, 28.29)  (-13.98, 26.45)  (-9.46, 24.98)  (-4.77, 24.09)  (0.00, 23.70)  (4.77, 24.09)  (9.46, 24.98)  (13.98, 26.45)  (18.34, 28.29)
Skirt back: span 54.57 deg; hem 65.51; top 42.20; side seams 24.33; centre 24.60
  hem: (-31.53, 7.65)  (-24.05, 4.34)  (-16.22, 1.94)  (-8.17, 0.49)  (0.00, 0.00)  (8.17, 0.49)  (16.22, 1.94)  (24.05, 4.34)  (31.53, 7.65)
  top: (-20.38, 29.28)  (-15.51, 27.22)  (-10.45, 25.73)  (-5.25, 24.86)  (0.00, 24.60)  (5.25, 24.86)  (10.45, 25.73)  (15.51, 27.22)  (20.38, 29.28)

Band (single layer, 4.2 cm deep). Each piece is a curved strip; coordinates from the centre of its top edge,
y up; each edge listed as end, middle, end; the edges are arcs round a common centre.

| Piece | Top edge points | Bottom edge points | Radius / angle |
|---|---|---|---|
| Band front (cut 1) | (±17.97, 2.04), (±9.04, 0.51), (0, 0) | (±18.91, −2.05), (±9.52, −3.66), (0, −4.2) | 80.13 / 25.9° |
| Band back half (cut 1 pair) | centre back (0, 0), (8.94, 1.53), side (16.86, 5.95) | (0, −4.2), (10.34, −2.43), (19.50, 2.68) | 26.86 / 38.9° |

Seams:
- Band: front to each back half at the sides; the two back halves to each other at centre back.
- Skirt: front to back at both sides.
- Skirt to band: the skirt front's top to the band front's bottom edge (38.1 both); the skirt back's top to the
  two back halves' bottom edges (42.2 against 21.1 + 21.1).

Where it sits: the band's top edge level at 117 and its lower edge level at 113, all round. The hem should come out
level at 90.

How it is expected to sit (girth of the figure, girth of the skirt, and the average air between them, cm):

  height        figure  skirt   air
  117 band top   71.1    72.4   0.21
  113 band seam  78.6    80.5   0.30
  110            83.8    86.2   0.38
  106            90.6    93.7   0.50
  102            96.6   101.3   0.75
  100            98.5   105.1   1.05
   97            99.6   110.8   1.78
   94            98.3   116.4   2.89
   90 hem        95.9   124.0   4.47

It should touch the front of the stomach and the top of the seat, hang clear from about 100 down, and at the hem
stand about 4 to 6 cm off at the front and back and 3 to 4 cm at the sides.

Save the project as <workroom>/pocketskirt1.zprj and export the draped garment, without the figure, in metres, as
<workroom>/pocketskirt1-draped.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. How you put it on the figure and how long you let it settle.
4. What you see on the figure, measured: the height of the band's top and bottom edge and of the hem at centre
   front, the sides and centre back; the skirt's girth at each height in the table above; the air between skirt
   and figure at the front, side and back at 113, 100 and 90; and anywhere it strains, gapes, sags, buckles or
   stands away.
5. Each line of the table above and of "how it is expected to sit": whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- Marvelous Designer restarted by the user (it was left frozen after run 9); I start the dialog watcher first.
- A fresh workroom with the fitting figure (neutral name) and `bench_kit.py`; nothing else in it.
- The workshop notes are pasted where marked.
