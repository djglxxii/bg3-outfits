# Crosswind jacket: the machinist's job sheet, run 2 (sent 2026-12-17 on the user's word: "okay MD re-started")

Stage 6 of `process-flow.md`, from build sheet version 2 (draft, shown with this sheet). To a fresh blind machinist,
as run 1: "sample machinist and pattern cutter" role, Marvelous Designer tools only, high effort, workshop notes
version 8 unchanged; run 1's report is not given. Pieces: pattern 3's C to I word for word, with pattern 2's A, B
and J (pattern 3: "unchanged").

What changes from job sheet 1: pattern 3's pieces; the whole figure (legs added, so it gets arrangement points);
both leathers' stretch raised about five times with a 5 per cent check (open point 9); the PROGRAM SETTINGS
paragraph (the user, 2026-12-17); pleats instead of gathers, with 5B allowed for them only (12); the throat tack (11);
the expected fit and the report list from pattern 3.

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the pattern below and put it on the fitting figure.

THE FIGURE
<workroom>/fitting-figure.obj: the whole figure, standing, arms held out to the sides about 34 degrees
below level, in metres, y up, the floor at y = 0, facing +z. It is already dressed in a skin-tight sleeveless
bodysuit with a close stand collar, which is part of the figure: the jacket goes over it. Load it as the avatar.

THE CLOTH
- Soft leather (every piece the pattern calls soft leather): a soft, worn, mid-weight garment leather, about 1.1 mm,
  brown. Start from V2_Leather_Full_Grain.zfab.
- Firm leather (collar, hem band, cuffs): a firm leather about 2 mm, brown, that holds its shape as a stand collar
  must. Start from V2_Leather_Full_Grain.zfab with its bending stiffness raised about three times, warp, weft and
  bias.
- Leather barely stretches. On an earlier sample V2_Leather_Full_Grain.zfab stretched 20 to 30 per cent under a
  sleeve's own weight, which leather does not do. Raise the stretch stiffness of both leathers, warp, weft and bias,
  about five times, and check after settling that no piece stretches more than about 5 per cent; if it still does,
  raise it further and say so. Say exactly what you set.
- Leave thickness at the file's value.

PROGRAM SETTINGS
If a setting the job needs can only be changed in the program's window and not by scripting, stop and say which
setting, where it is and the value: someone will set it for you. Keep it to simple settings.

THE WORKROOM RULE
Make it as drafted. Do not adjust the garment on the figure to make it sit better. If something cannot be made or
sewn as drafted, or does not sit as the pattern says it should, stop and report the fault.

FOLDS
Only the sleeve pleats (see below) may use section 5B of the workshop notes. Never `ImportPatternJSON`.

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
- **Armhole:** (0, 16.13) → (2.3, 15.0) → **armpit** (4.9, 14.6) → (7.6, 15.2) → (9.95, 17.11). The part in front of the armpit is 5.19 and the part behind it is 5.80.
- **Back edge**, from the top down: (9.95, 17.11) → (9.82, 16.09) → (9.52, 14.05) → (8.84, 12.02) → (8.96, 9.70) → (8.86, 7.21) → (8.61, 4.93) → (7.36, 3.09) → (6.69, 1.00) → (6.34, 0). Length 17.82.
- **Bottom edge** (to the band): 6.34.

### D. Back (soft leather, cut 2)
- **Centre back:** x = 0, from (0, 0) to (0, 21.58). Heights at y: 128 at 1.03, 130 at 3.09, 132 at 5.21, 134 at 7.41, 136 at 9.89, 138 at 12.23, 140 at 14.42, 142 at 16.55, 143 at 17.56.
- **Top edge** (to the yoke): (0, 21.58) → (18.0, 21.58).
- **Armhole:** (18.0, 21.58) → (17.1, 18.7) → (16.81, 15.79), length 5.94.
- **Side seam**, from the top down: (16.81, 15.79) → (16.49, 14.81) → (15.52, 12.99) → (14.55, 11.09) → (12.98, 9.36) → (11.79, 7.18) → (10.49, 5.29) → (9.80, 3.17) → (9.30, 1.04) → (9.10, 0). Length 17.82.
- **Bottom edge** (to the band): 9.10.
- The levels slope down towards the side on the flat piece; they are level on you.

### E. Front yoke (soft leather, cut 2)
- **Bottom edge** (yoke seam): (0, 0) → (15.6, 0). Mark the front seam at (7.01, 0).
- **Armhole:** (15.6, 0) → (14.8, 2.3) → (15.3, 4.8) → **shoulder point** (17.71, 6.99). Length 8.25.
- **Shoulder seam:** straight to the **side neck point** (8.30, 13.43). Length 11.40.
- **Neckline:** (8.30, 13.43) → (6.9, 10.9) → (4.3, 9.7) → (0.8, 9.0) → **front neck point** (−3.0, 7.85). Length 13.3.
- **Front edge:** (−3.0, 7.85) → (0, 0). Length 8.40. It is free and carries the zip.
- **Mark:** hook (right front) or eye (left front) on the inside at the front neck point, set so the two edges just meet.

### F. Back yoke (soft leather, cut 2)
- **Centre back:** (0, 0) → (0, 11.5).
- **Neckline:** (0, 11.5) → (3.2, 11.2) → (6.4, 10.8) → (9.3, 11.1) → (10.9, 11.9) → **side neck point** (11.50, 13.00). Length 12.39.
- **Shoulder seam:** straight to the **shoulder point** (21.21, 7.03). Length 11.40.
- **Armhole:** (21.21, 7.03) → (18.7, 3.8) → (18.0, 0). Length 7.95.
- **Bottom edge** (yoke seam): back to (0, 0). Length 18.0.

### G. Sleeve (soft leather, cut 2)
The top line of the arm is x = 0, with y measured downwards from the shoulder point. Front is +x.

- **Sleeve head (sewn into the armhole):**
  - Front half: (0, 0) → (4.5, 0.08) → (9.0, 0.35) → (13.5, 0.75) → (17.79, 1.2). Length 17.8.
  - Back half: (0, 0) → (−5.0, 0.05) → (−9.9, 0.2) → (−14.8, 0.45) → (−19.69, 0.78). Length 19.7.
  - Marks: on the front at 8.25 (yoke seam) and 12.6 (side-front/underarm seam); on the back at 7.95 (yoke seam) and 13.89 (back/underarm seam).
- **Underarm seam:**
  - Front: (17.79, 1.2) → (20.5, 8) → (21.0, 18) → (20.0, 30.5).
  - Back: (−19.69, 0.78) → (−20.5, 8) → (−21.0, 18) → (−20.0, 30.5).
  - Both are 29.8 long.
- **Bottom edge:** 40.0, from (−20, 30.5) to (20, 30.5).
- **Pleats at the bottom edge:** 6 pleats, each taking in 2.13, which brings the edge to 27.2.
  - Centres at x = ±2.7, ±8.1 and ±13.5.
  - Each pleat runs between the lines at its centre ±1.07.
  - Fold the outer line onto the inner line, each pleat facing away from the top line, and stitch across within the seam allowance.
  - The 6 cm around the underarm seam is left flat.
  - Mark the pleat lines 8 cm up from the edge so the folds hang straight.

### H. Cuff (firm leather, cut 2): a curved band
The arcs are centred on (0, −50.28).

- **Top edge:** radius 56.28.
  - Points: (0, 6.0) underlap end, (26.15, −0.44) end of sewing line, (28.77, −1.91) overlap end.
- **Bottom edge:** radius 50.28.
  - Points: (0, 0), (23.37, −5.76), (25.70, −7.07).
- **Ends:** straight radial lines, each 6.0.
- **Sewing line:** the sleeve is sewn to the top edge from (0, 6.0) to (26.15, −0.44), 27.2 long.
- **Overlap:** the last 3.0 laps over the underlap end and is stitched down (the snaps are trim only).
- **Snaps:**
  - On the overlap: (26.74, −2.47) and (25.28, −5.09).
  - On the underlap: (1.46, 4.48) and (1.38, 1.48).
- **Placement:** the sleeve's top line meets the cuff at the underlap snaps.
- **Size closed:** 27.2 at the top and 24.3 at the bottom.

### I. Collar (firm leather, cut 1, no centre-back seam)
x runs from the centre back. Only the right half is given; mirror it for the left.

| Point | Foot | Top |
|---|---|---|
| Centre back | (0, 0) | (0, 6.03) |
| 135° round from the front | (6.55, 0.38) | (5.21, 6.58) |
| Side neck | (12.24, 1.70) | (10.25, 8.58) |
| 60° | (15.85, 3.82) | (13.53, 9.54) |
| 30° | (19.73, 6.18) | (16.98, 10.80) |
| Front | (23.87, 8.21) | (20.55, 12.29) |

- **Edges:**
  - Foot: a smooth curve, 25.8 per half (12.4 centre back to side neck, 13.4 side neck to front). It matches the neckline.
  - Top: 21.6 per half.
  - Front end: 5.26, with its top corner rounded to a radius of 0.8.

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
added later; mark nothing). The sleeve's bottom edge is pleated, not gathered: fold and stitch the six pleats at the
edge as drawn before setting the cuff on, so the sleeve's 27.2 sews edge to edge onto the cuff's 27.2; you may use
section 5B of the workshop notes for the pleat lines, for these pleats only. Close each cuff's overlap (stitched
down, 3.0) before setting the sleeve in. The hook and eye: join the two fronts' neck points with a short tack, so the
edges just meet there; it is the only fastening.

The collar's foot is 12.4 + 13.4 a half and the neckline it sews to is 12.39 + 13.3; sew them edge to edge as
drafted, evenly.

Your own decisions where the pattern leaves them open are fine, but list every one in your report.

WHERE IT SITS
The fronts meet at the base of the throat at height 151.8, held by the tack, and hang open from there; the hem
band's lower edge at 123 all round; the front yoke seam level at 146 and the back yoke seam at 147; the shoulder seams
on top of the shoulders; the armpit point of the underarm panel at about 141; the back neck at 157.8; the cuff
covering 29 to 35 cm down the arm from the shoulder joint.

HOW IT IS EXPECTED TO SIT (the tailor's words, measured on the figure; the figure's surface here is the bodysuit)
The tailor drafted this pattern assuming the cloth rests about 0.45 cm off the figure's surface wherever it lies on
it, and allowed for that. Measure air as the distance beyond that resting gap.

Back and shoulders: across the back yokes about 0.5 off; shoulder seams on top of the shoulder; back neck at 157.8,
about 2 off the back of the neck, held out by the collar.
Fronts: they meet at 151.8, held by the tack; the front yoke seam level at 146. Front edges, distance from the
figure's centre front measured round the body, and stand-off:
  bust 137.6: 7.0; about 1.5
  under the bust 132: 8.6; about 1
  hem 123: 11.0; about 1.3
Underarm: the armpit point at about 141, about 1.4 off.
Hem: at 123 all round, about 1.3 off at the front, sides and back.
Collar: everywhere 1.25 clear of the bodysuit's collar, face to face, from its foot to its top; its top edge at 163.0
at centre back (leaning 30 degrees inwards), 161.3 at the sides (22 inwards), 156.8 at the front corners (18
outwards).
Sleeves: 2 off the upper arm and 2.5 to 3 lower down, falling in pleated folds over the cuff. The cuff covers 29 to
35 down the arm, about 0.5 off at its top and resting close on the forearm (0.1 off) at 33 to 35, so it does not
slide.

Save the project as <workroom>/jacket2.zprj and export the draped garment, without the figure, in metres, as
<workroom>/jacket2-draped.obj.

[the workshop notes, version 8]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you decided that the pattern did not say.
2. Every seam you sewed, with the length of each side as built, and how the gathers were made.
3. How you put it on the figure, in what order, and how long you let it settle.
4. What you see on the figure, measured. First, these: whether the fronts meet at 151.8; the back neck's height and
   its distance off the neck; the strain across the back yokes and upper backs; the armpit point's height and
   stand-off; the collar's top heights, lean, and clearance from the bodysuit's collar at centre back, the sides and
   the front corners, at its foot and its top; the front edge's distance from centre front and stand-off at 137.6,
   132 and 123; the hem's height and stand-off at front, sides and back; where the cuffs sit down the arm. Then: the
   pleats, how they hang; the heights in "where it sits"; anywhere it strains, gapes, sags, buckles, folds or stands
   away; how much the cloth is stretched, and where most.
5. Each line of "how it is expected to sit": whether it held.
6. Any fault you stopped on, any dialog or error, anything you are unsure of.
7. Your bench notes, as the workshop notes ask.
```

## Before sending (for us)

- Marvelous Designer emptied (new project) or restarted by the user; the dialog watcher (`md-dialogs-machinist`)
  still running, or a fresh one.
- A fresh workroom `%TEMP%/md-room-cwj2` with only `fitting-figure.obj` (run 1's figure with the body's legs added
  below 0.90 m, so it gets arrangement points) and `bench_kit.py`.
- The workshop notes, version 8, pasted where marked.
