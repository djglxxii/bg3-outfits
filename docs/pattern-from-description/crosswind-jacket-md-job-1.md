# Crosswind jacket: the machinist's job sheet, run 1 (sent 2026-12-17 on the user's word: "okay, send it")

Stage 6 of `process-flow.md`, from build sheet version 1 (approved: "I approve"). To a fresh blind machinist: the
"sample machinist and pattern cutter" role, Marvelous Designer tools only, high effort, as in the Dojo runs. Workshop
notes version 8, unchanged. The pieces are pattern 2's section 2 word for word, with pattern 1's cuff (pattern 2:
"unchanged"); the order of making is pattern 1's with pattern 2's changes. The tailor's "you" is the figure.

My choices in it, from the build sheet's approved open points: soft leather = V2_Leather_Full_Grain (open point 3);
firm leather = the same file with its bending stiffness raised about three times (open point 3, [mine]); the figure
wears the bodysuit and its collar (open point 4); the collar foot sewn as drafted (open point 2); gathers stop and
report if they ridge (5); the report led by the tailor's doubts (6); 6,000-step cap (8).

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the pattern below and put it on the fitting figure.

THE FIGURE
<workroom>/fitting-figure.obj: the figure from the hips up, standing, arms held out to the sides about 34 degrees
below level, in metres, y up, the floor at y = 0, facing +z. It is already dressed in a skin-tight sleeveless
bodysuit with a close stand collar, which is part of the figure: the jacket goes over it. Load it as the avatar.

THE CLOTH
- Soft leather (every piece the pattern calls soft leather): a soft, worn, mid-weight garment leather, about 1.1 mm,
  brown. Use V2_Leather_Full_Grain.zfab and say if you use another.
- Firm leather (collar, hem band, cuffs): a firm leather about 2 mm, brown, that holds its shape as a stand collar
  must. Start from V2_Leather_Full_Grain.zfab with its bending stiffness raised about three times, warp, weft and
  bias, and say exactly what you set.

THE WORKROOM RULE
Make it as drafted. Do not adjust the garment on the figure to make it sit better. If something cannot be made or
sewn as drafted, or does not sit as the pattern says it should, stop and report the fault.

THIS JOB HAS NO FOLDS
Leave section 5B of the workshop notes alone: no fold settings, and never `ImportPatternJSON`.

THE PATTERN
From the tailor, as drafted. All in cm, net outlines (the finished seam lines: add no allowance). Heights are above
the floor on the figure; "you" and "your" in the tailor's text mean the figure. Cut every piece as a mirror pair
except the collar and the hem band, which are one piece each (half given: mirror it about the centre back). Points
are (x, y) with y up unless a piece says otherwise. Edges are smooth curves through the points listed, in order,
unless they say straight.

### A. Front strip (soft leather, cut 2)
- The front-seam edge is the line x = 0. The front edge is on the −x side.
- Draw both edges as smooth curves through the points.

| Height | 127 | 128 | 130 | 132 | 134 | 136 | 138 | 140 | 142 | 144 | 146 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Seam edge (0, y) | 0 | 1.15 | 3.40 | 5.19 | 7.62 | 10.80 | 13.42 | 16.17 | 19.63 | 21.79 | 24.36 |
| Front edge (x, y) | (−4.78, 0) | (−4.78, 1.21) | (−4.88, 3.47) | (−5.21, 5.13) | (−5.74, 6.80) | (−6.36, 11.15) | (−6.84, 14.11) | (−7.21, 17.09) | (−6.87, 20.85) | (−6.38, 24.15) | (−6.58, 26.77) |

- **Edges:**
  - Seam edge: 24.36.
  - Front edge: 27.05. It is free and carries the zip.
  - Top edge (to the yoke): 7.01, sloping.
  - Bottom edge (to the band): 4.78.
- **Marks:** bust point on the front edge at about (−7.0, 16.6); bust line from (0, 13.42) to (−6.84, 14.11).

### B. Side-front (soft leather, cut 2)
**Front-seam edge**, from the bottom up:

| Height | Point |
|---|---|
| 127 | (0, 0) |
| 128 | (0, 1.15) |
| 130 | (0, 3.40) |
| 132 | (0, 5.19) |
| 134 | (−1.07, 7.37) |
| 136 | (−1.88, 10.45) |
| 138 | (−1.24, 12.99) |
| 140 | (0.21, 15.32) |
| 142 | (3.33, 16.82) |
| 142.6 | (3.92, 17.08) |
| 144 | (5.09, 18.04) |
| 146 | (6.59, 20.12) |

Its length is 24.36.

**Side seam**, from the bottom up:

| Height | Point |
|---|---|
| 127 | (5.70, 0) |
| 128 | (6.17, 0.92) |
| 130 | (6.98, 2.81) |
| 132 | (7.86, 4.65) |
| 134 | (9.74, 5.44) |
| 136 | (10.58, 7.30) |
| 138 | (11.53, 9.11) |
| 140 | (12.70, 10.96) |
| 142 | (13.95, 12.63) |
| 142.6 | (14.18, 13.19) |

Its length is 16.15.

**Other edges:**
- Armhole: (14.18, 13.19) → (13.42, 14.88) → (14.62, 17.07), length 4.35.
- Top edge (to the yoke): (14.62, 17.07) → (6.59, 20.12), length 8.59.
- Bottom edge (to the band): (0, 0) → (5.70, 0).
- Bust line: from the height-138 front-seam point to the height-138 side point.

### C. Underarm panel (soft leather, cut 2)
- **Front edge:** x = 0, from (0, 0) to (0, 16.13). Heights at y: 128 at 1.03, 130 at 3.09, 132 at 5.13, 134 at 7.17, 136 at 9.21, 138 at 11.25, 140 at 13.44, 142 at 15.53.
- **Armhole:** (0, 16.13) → (3.2, 15.0) → **armpit** (6.8, 14.6) → (10.3, 15.6) → (13.24, 17.42). The part in front of the armpit is 7.01 and the part behind it is 7.10.
- **Back edge**, from the top down: (13.24, 17.42) → (12.64, 15.40) → (11.74, 13.54) → (10.56, 11.76) → (10.07, 9.48) → (9.41, 7.08) → (8.61, 4.93) → (7.36, 3.09) → (6.69, 1.00) → (6.34, 0). Length 18.9.
- **Bottom edge** (to the band): 6.34.

### D. Back (soft leather, cut 2)
- **Centre back:** x = 0, from (0, 0) to (0, 21.58). Heights at y: 128 at 1.03, 130 at 3.09, 132 at 5.21, 134 at 7.41, 136 at 9.89, 138 at 12.23, 140 at 14.42, 142 at 16.55, 144.1 at 18.67.
- **Top edge** (to the yoke): (0, 21.58) → (13.5, 21.58).
- **Armhole:** (13.5, 21.58) → (14.1, 19.9) → (13.62, 18.21), length 3.54.
- **Side seam**, from the top down: (13.62, 18.21) → (13.57, 16.10) → (13.38, 14.05) → (12.89, 11.97) → (11.89, 9.86) → (11.24, 7.46) → (10.49, 5.29) → (9.80, 3.17) → (9.30, 1.04) → (9.10, 0). Length 18.9.
- **Bottom edge** (to the band): 9.10.

### E. Front yoke (soft leather, cut 2)
- **Bottom edge** (yoke seam): (0, 0) → (15.6, 0). Mark the front seam at (7.01, 0).
- **Armhole:** (15.6, 0) → (14.9, 2.0) → (14.9, 4.4) → (16.1, 6.6) → **shoulder point** (18.24, 7.87). Length 9.54.
- **Shoulder seam:** straight to the **side neck point** (8.30, 13.43). Length 11.4.
- **Neckline:** (8.30, 13.43) → (7.1, 10.4) → (4.5, 9.3) → (0.9, 8.8) → **front neck point** (−3.0, 7.85). Length 13.6.
- **Front edge:** (−3.0, 7.85) → (0, 0). Length 8.40. It is free and carries the zip.

### F. Back yoke (soft leather, cut 2)
- **Centre back:** (0, 0) → (0, 12.0).
- **Neckline:** (0, 12.0) → (3.0, 11.85) → (6.0, 11.4) → (8.8, 11.3) → (10.5, 11.9) → **side neck point** (11.15, 13.07). Length 11.97.
- **Shoulder seam:** straight to the **shoulder point** (19.14, 4.94). Length 11.4.
- **Armhole:** (19.14, 4.94) → (15.8, 3.9) → (14.0, 2.0) → (13.5, 0). Length 8.18.
- **Bottom edge** (yoke seam): back to (0, 0). Length 13.5.

### G. Sleeve (soft leather, cut 2)
The top line of the arm is x = 0, with y measured downwards from the shoulder point. Front is +x.

- **Sleeve head (sewn into the armhole):**
  - Front half: (0, 0) → (5.2, 0.08) → (10.4, 0.35) → (15.6, 0.75) → (20.90, 1.2). Length 20.9.
  - Back half: (0, 0) → (−4.7, 0.09) → (−9.4, 0.36) → (−14.0, 0.80) → (−18.72, 1.43). Length 18.75.
  - Marks: on the front at 9.54 (yoke seam) and 13.89 (side-front/underarm seam); on the back at 8.11 (yoke seam) and 11.62 (back/underarm seam).
- **Underarm seam:**
  - Front: (20.90, 1.2) → (20.5, 8) → (21.0, 18) → (20.0, 30.5).
  - Back: (−18.72, 1.43) → (−20.5, 8) → (−21.0, 18) → (−20.0, 30.5).
  - Both are 29.36 long.
- **Bottom edge** (to the cuff): (−20, 30.5) → (20, 30.5), length 40.0.
- **Elbow mark:** y = 28.4.
- **Gathers:** gather the edge from x −17 to +17 (34 cm) into 21.4 cm of cuff, centred on the snap line. The 6 cm round the underarm seam goes on flat.

### H. Cuff (firm leather, cut 2)
- A rectangle: (0, 0), (30.4, 0), (30.4, 6), (0, 6).
- The sleeve is sewn along the top edge from x = 0 to x = 27.4. The strip from x = 27.4 to 30.4 is the overlap, and it laps over x 0 to 3.
- **Snaps:**
  - Upper parts on the underside of the overlap, at (28.9, 1.5) and (28.9, 4.5).
  - Lower parts on the outside of the underlap, at (1.5, 1.5) and (1.5, 4.5).
- **Placement:** the snap line, x = 1.5, sits on the sleeve's top line, on the outside of the forearm. The sleeve's underarm seam meets the cuff at x = 15.2.
- **Gathers:** gather the 16 cm of sleeve edge centred on the top line into 12.4 cm of cuff centred on the snap line. That takes in 3.6, about 13%.

### I. Collar (firm leather, cut 1, no centre-back seam)
x runs from the centre back, y upwards. Only the right half is given; mirror it for the left.

| Point | Foot | Top |
|---|---|---|
| Centre back | (0, 0) | (0, 6.06) |
| Quarter | (5.97, 0.46) | (5.02, 6.59) |
| Side neck | (11.80, 1.84) | (9.87, 7.88) |
| Three-quarter | (18.04, 4.45) | (15.36, 9.56) |
| Front corner | (23.72, 8.10) | (20.55, 12.21) |

- **Edges:**
  - Foot: an arc of radius 38.8. It is 25.57 per half and 51.1 overall, and it matches the neckline (13.6 + 11.97 per side).
  - Top: 21.6 per half.
  - Front end: 5.2, with its top corner rounded to a radius of 0.8.
- **Mark:** side neck point on the foot at (11.78, 1.83).

### J. Hem band (firm leather, cut 1)
The centre back bottom is at (0, 0) and the arcs are centred on (0, −31.9). Only the right half is given; mirror it for the left.

- **Top edge:** radius 35.95, length 51.84.
  - Points: (0, 4.05), (9.00, 2.90) back/underarm mark, (14.97, 0.79) underarm/side-front mark, (19.94, −1.99) front-seam mark, (23.73, −4.90) front end.
- **Bottom (hem) edge:** radius 31.9, length 46.0.
  - Points: (0, 0), (11.24, −2.04), (21.05, −7.94).
- **Front ends:** (21.05, −7.94) → (23.73, −4.90), length 4.05.

HOW IT GOES TOGETHER (the tailor's order)
1. Join each front strip to its side-front along the princess seam, matching the bust point, the top and the bottom.
2. Join each underarm panel to its side-front, then to its back.
3. Sew the centre-back seam of the backs, then the centre-back seam of the back yokes.
4. Sew the back yoke to the back. Sew each front yoke to its front strip and side-front, matching the princess mark.
5. Sew the shoulder seams.
6. Sew the hem band on, matching the marks.
7. Sew the collar on, matching the centre back and side neck points. Its ends meet at the front neck point.
8. Sleeves:
   1. Sew the underarm seam.
   2. Gather the bottom edge into the cuff.
   3. Set the sleeve in, matching the five marks; nothing needs easing.
9. Zip trim: the teeth sit at the front edge, with the stitching line 1.0 in from it. It runs from the front neck point to the hem, 35.27 long (7.58 on the yoke, 23.64 on the strip, 4.05 on the band). Put the snaps on the cuffs.

Changes to that order in this version of the pattern: the strips join the side-fronts on the "front seam" (it was the
princess seam); the zip trim is not made (it is drawn on later, leave the front edges plain); no snaps (they are
added later; mark nothing). The sleeves are gathered fully into the cuffs: on each sleeve, 34 of its 40.0 bottom
edge (from x -17 to +17) is gathered evenly onto 21.4 of the cuff, centred on the snap line, and the 6 round the
underarm seam goes on flat. Sew the cuff closed with its overlap lapped as drawn.

The collar's foot is 51.1 and the neckline it sews to measures 51.1 by the tailor's figures; sew it edge to edge as
drafted. If the two edges differ when you build them, report by how much and sew them evenly.

Your own decisions where the pattern leaves them open are fine, but list every one in your report.

WHERE IT SITS
The fronts meet at the base of the throat at height 151.8 and hang open from there; the hem band's lower edge at 123
all round; the front yoke seam at 146 and the back yoke seam at 147; the shoulder seams on top of the shoulders; the
armpit point of the underarm panel under the figure's armpit (141.1); the back neck at 157.8; the cuff covering 29 to
35 cm down the arm from the shoulder joint.

HOW IT IS EXPECTED TO SIT (the tailor's words, measured on the figure; the figure's surface here is the bodysuit)
The tailor drafted this pattern assuming the cloth rests about 0.45 cm off the figure's surface wherever it lies on
it, and allowed for that. Measure air as the distance beyond that resting gap.

Front edges, distance from the figure's centre front measured round the body, and stand-off:
  base of the throat 151.8: 0
  bust 137.6: 7.0, just outside the bust point; stand-off 1.46
  under the bust 132: 8.6; stand-off 1.6
  hem 123: 11.0; stand-off 1.3
The hem stands about 1.3 off the figure at the front, sides and back; the band follows the waist and does not flare.
Stand-off through the body: 1.0 at the yoke seams, 1.46 at the bust, 1.62 under the bust, 1.31 at the waist and band.
The shoulders fit closely, so the fronts hang from them.
Neckline: 151.8 at centre front; 155.45 at the side, 9.45 from the centre; 157.8 at centre back, about 1.0 off the
back of the neck.
Collar, its top edge: 163.0 at centre back (leaning 30 degrees inwards), 161.3 at the sides (22 inwards), 156.8 at
the front corners (18 outwards); 1.25 clear of the bodysuit's collar, face to face, from its foot to its top.
Sleeves: about 2 off the upper arm and 3 at the elbow; they blouse over the cuff. The cuff covers 29 to 35 down the
arm from the shoulder joint, 27.4 round on an arm of 23.2 to 23.9.

Save the project as <workroom>/jacket1.zprj and export the draped garment, without the figure, in metres, as
<workroom>/jacket1-draped.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built, and how the gathers were made.
3. How you put it on the figure, in what order, and how long you let it settle.
4. What you see on the figure, measured. First, these: the front edge's stand-off and its distance from centre front
   at 137.6, 134 to 136, 132 and 123 (the tailor's main doubt is the front under the bust, 134 to 136: does it
   stand nearer 2 than 1.6?); the hem's stand-off at front, sides and back; the collar's clearance from the
   bodysuit's collar at centre back, the sides and the front corners, at its foot and its top, and whether it
   stands or folds; any ridge along the front seam over the bust. Then: the heights in "where it sits"; the
   gathers at the cuffs, how they sit and any ridge; anywhere it strains, gapes, sags, buckles, folds or stands
   away; how much the cloth is stretched, and where most.
5. Each line of "how it is expected to sit": whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- Marvelous Designer restarted by the user, empty project; the old dialog watcher stopped and a fresh one started.
- A fresh workroom `%TEMP%/md-room-cwj` with only `fitting-figure.obj` (the jacket drapes' avatar: body from the hips
  up, the membrane bodysuit and suit collar, neck and head stand-ins, raised 0.68 cm so the floor is at 0) and
  `bench_kit.py` (`md-bench-kit.py`).
- The workshop notes, version 8, pasted where marked.
