I've made up the jacket and put it on the figure. It saved and exported, but it does not sit as drafted, and it did not stop moving: I stopped at the 6,000-step limit with about a third of the cloth (31 %) still moving and reported that as a fault. The worst problem is the collar. Both leathers are V2_Leather_Full_Grain.zfab exactly as the file comes, with no stiffness changed, and most pieces stretch more than 5 % somewhere (sections 4.3 and 6). All measurements are in cm unless marked. "Air" is the distance to the figure's surface minus your 0.45 cm resting gap.

## 1. What I built

There are 18 pieces: every piece cut as a pair, plus one collar and one hem band. All are sewn edge to edge with nothing on the figure adjusted. The two cloths are the named copies of the file: "Soft leather 1.1mm (V2_Leather_Full_Grain)" in brown (0.42, 0.26, 0.14) and "Firm leather 2mm (V2_Leather_Full_Grain)" in darker brown (0.33, 0.19, 0.10). Thickness is the file's own 0.5 mm and 300 g/m². Mesh fineness is 8 mm on the body pieces and 5 mm on the sleeves, cuffs, band and collar.

| Piece | Lines as built |
|---|---|
| Front strip | front edge 27.08 · seam 24.36 · top 7.01 · bottom 4.78 |
| Side-front | front seam 24.48 · side 16.22 · armhole 4.43 · top 8.59 · bottom 5.70 |
| Underarm | front 16.13 · armhole 5.21 + 5.82 · back 17.86 · bottom 6.34 |
| Back | centre back 21.58 · top 18.00 · armhole 5.95 · side 17.84 · bottom 9.10 |
| Front yoke | front edge 7.90 + 0.50 tack · neckline 13.35 · shoulder 11.40 · armhole 8.33 · bottom 7.01 + 8.59 |
| Back yoke | centre back 11.50 · neckline 12.44 · shoulder 11.40 · armhole 8.00 · bottom 18.00 |
| Sleeve | head 8.25 / 4.35 / 5.24 (front), 7.95 / 5.94 / 5.82 (back) · underarm 29.93 / 29.83 · pleated bottom 27.16 |
| Cuff | top 27.19 to the sewing line + 3.00 overlap · ends 6.00 |
| Collar | foot 12.41 + 13.34 per half · top 44.14 · front ends 4.66 straight + the rounding |
| Hem band | top 4.78 + 5.70 + 6.34 + 9.10 per half · bottom 45.99 · ends 4.05 |

Edges are drawn as smooth curves through your points, so curved seams come out slightly longer than your straight-line totals (by up to 0.12).

**Decisions the pattern left open:**
- **Drafted halves:** the strip, side-front, underarm and front yoke are drafted as the wearer's left; the back, back yoke, sleeve and cuff as the wearer's right; the other side of each pair is the mirror.
- **Extra corners (match points):**
  - at the five sleeve-head marks;
  - at centre back on the collar foot and on the band top;
  - on the cuff top, opposite each pleat edge.
- **Pleats:** made as edge tucks. On each pleat the outer line's last stretch is stitched to the inner line at the edge, and the 8 cm pleat lines are drawn on as marks only. I could not use section 5B: its only method that works is `ImportPatternJSON`, which you forbade. So the pleat folds have no fold setting, and which way each one faces could not be set.
- **Cuff closure:** two short seams, the underlap end sewn to a line under the overlap and the overlap end stitched down 3.0 in. The sleeve's top line meets the cuff 1.63 from the underlap end instead of 1.50, because I placed it at the edge of the nearest pleat.
- **Tack:** a 0.5 cm seam joining the two front yoke edges just below the front neck points.
- **Collar corners:** rounded to radius 0.8.
- **Hem band:** single layer, as drafted.

## 2. Seams (73)

Each line below is sewn on both sides except the centre-back and tack seams. Lengths are given as one side / the other:

| Seam | Lengths |
|---|---|
| Strip to side-front | 24.36 / 24.48 |
| Side-front to underarm | 16.22 / 16.13 |
| Underarm to back | 17.86 / 17.84 |
| Centre back, backs | 21.58 / 21.58 |
| Centre back, back yokes | 11.50 / 11.50 |
| Back yoke to back | 18.00 / 18.00 |
| Front yoke to strip | 7.01 / 7.01 |
| Front yoke to side-front | 8.59 / 8.59 |
| Shoulder | 11.40 / 11.40 |
| Band to strip, side-front, underarm, back | 4.78, 5.70, 6.34, 9.10 (both sides equal) |
| Collar to back neckline | 12.41 / 12.44 |
| Collar to front neckline | 13.34 / 13.35 |
| Tack | 0.50 / 0.50 |
| Sleeve underarm seam | 29.93 / 29.83 |
| Six pleat tucks on each sleeve | 1.07 / 1.07 each |
| Cuff closure (two seams) | 6.00 / 6.00 each |
| Sleeve to cuff, seven stretches | 3.26 ×5 and 5.43 ×2 (27.16 total) to 3.264 ×5 and 5.437 ×2 (27.19 total) |
| Sleeve to back yoke | 7.95 / 8.00 |
| Sleeve to back | 5.94 / 5.95 |
| Sleeve to underarm, back half | 5.82 / 5.82 |
| Sleeve to front yoke | 8.25 / 8.33 |
| Sleeve to side-front | 4.35 / 4.43 |
| Sleeve to underarm, front half | 5.24 / 5.21 |

Every seam was checked against the written list (pieces, lines, direction). There are no gathers: the sleeve bottom is made as the six tucks above.

## 3. Putting it on

Everything ran on CPU (quality read back as 0, 0), with the figure's surface friction set to 0.6.

**Order and starting positions (the arrangement point used is in brackets):**
- **Body:** backs (43) bottom at 126.9; back yokes (42) bottom at 146.5; strips (60) 126.6 to 153.4; side-fronts (60); underarms (60) 123.0 to 140.1; front yokes (59) 146.3 to 159.7; band (43) 114.8 to 126.8.
- **Sleeves:** points 19 / 18, 180, position 50 / 50, offset 62. Each sleeve wraps about 280° round its arm with the opening underneath.
- **Cuffs:** point 21, X 10, Y 5, offset 40; point 20, X 10, Y 5, offset 42.
- **Collar:** held back. It was added after the body had settled for 1,600 steps, on point 77, 180, position 50 / 80, offset 74. The notes' setting of 50 / 50 / 70 put 52 collar points inside the figure.

**Before simulating:** nothing was inside the figure and every piece faced outward.

**Settling:** 1,600 steps on the body, then 4,400 with the collar, 6,000 in all. There were two false starts, each undone by restoring a checkpoint:
- At sleeve offset 90 the sleeves closed into tubes above the arms.
- On the next try the left side started out of mirror with the right, so I re-matched the left placements to the right.

## 4. What I see on the figure

**4.1 The first readings**

| Item | Drafted | Measured |
|---|---|---|
| Fronts meet | 151.8 | 153.2 (the tack holds them together) |
| Back neck | 157.8, about 2 off | 157.2, 1.7 air |
| Armpit point | about 141, 1.4 off | 139.6 / 139.3, 0.9 / 1.15 air |
| Back yokes | about 0.5 off | median 0.2 (most of the yoke 0.0 to 1.0) |
| Strain across back yokes | — | stretched 6 % across on average; 80 to 84 % of their area over 5 % |
| Strain across upper backs | — | top 6 cm: 3 % across on average, up to 7 % in places |
| Front edge at 137.6 | 7.0 from centre front, 1.5 off | 10.2, 0.2 air |
| Front edge at 132 | 8.6, 1 off | 8.0, 1.6 air |
| Front edge at 123 | 11.0, 1.3 off | 9.1 / 9.2, 1.4 air |
| Hem height | 123 all round | 123.1 centre back; 123.5 to 123.8 at the sides; 122.1 / 122.6 at the front seams; 120.7 / 121.1 at the front ends |
| Hem air | about 1.3 | 0.0 at back, sides and front seams; 0.8 / 0.9 at the front ends |
| Cuff top / bottom, measured down the arm | 29 / 35 | 31.4 / 37.0 (range 30.8 to 37.7) |
| Cuff air | 0.5 at top, 0.1 at 33 to 35 | 0.8 at top, 0.23 at 33 to 35 |

I measured the cuff from where the shoulder point lines up on the arm's centre line, at (±17.6, 146.4, −6.6). The figure has no marked shoulder joint, so that position is my estimate.

**Collar.** Clearance is the distance from the collar to the bodysuit's collar; 1.25 was drafted everywhere.

| Place | Top height (drafted) | Lean (drafted) | Clearance foot / mid / top |
|---|---|---|---|
| Centre back | 161.0 (163.0) | 32° in (30° in) | 2.15 / 1.36 / 0.51 |
| Right side | 159.5 (161.3) | 44° in (22° in) | 1.04 / 0.55 / 0.18 |
| Left side | 161.9 (161.3) | 28° in (22° in) | 0.95 / 1.64 / 1.34 |
| Front corners | 157.6 R / 158.2 L (156.8) | 16° / 14° in (18° out) | 0.63 / 0.8 / 0.8 |

The front corners have come together at the centre front, about 1.2 apart, instead of splaying out.

**4.2 The rest**
- **Pleats:** they do not hang as folds. The tucks close only at the stitched edge. Half a centimetre up the pleat lines are 1.0 apart, and at 4 and 8 cm they are 1.8 to 2.3 apart, which is flat (2.14 drafted). There are no pleated folds over the cuff.
- **Sleeves:** air in the middle of the sleeve, by distance down the arm:

  | Down the arm | 5 | 10 | 15 | 20 | 25 | 28 |
  |---|---|---|---|---|---|---|
  | Air | 1.0 | 1.9 | 2.4 to 2.5 | 2.7 to 2.8 | 2.5 to 2.6 | 1.9 to 2.0 |

  Along the top line the air reaches 3 to 4.
- **Yoke seams:** the front yoke seam is not level. It is at 148.0 at the front edge, 147.3 / 147.0 at the princess mark and 145.7 / 145.5 at the armhole. The back yoke seam is 146.8 to 147.8.
- **Shoulder seams:** on top of the shoulders, 0.5 to 1.7 forward of the shoulder's highest line.
- **Gaping and buckling:** the fronts lie on the body at the bust. The band is tight on the body, at 0 air.

**4.3 Stretch by piece** (average across / down, share of area over 5 %, worst spot)

| Piece | Across / down | Area over 5 % | Worst |
|---|---|---|---|
| Back | +0.5 / −0.2 | 8 to 9 % | 11 to 13 %, bottom corner at the side |
| Back yoke | +6.0 / −3.5 | 79 to 84 % | 13 to 17 %, at the side neck |
| Underarm | +0.5 / −2.3 | 24 % | 20 to 22 %, at the armpit |
| Side-front | −3.5 / +2.3 | 25 to 26 % | 14 %, side seam near 132 |
| Strip | −1.3 / +2.3 | 25 to 26 % | 17 to 18 %, top of the front seam |
| Front yoke | +4 to 6 / −0.7 | 47 to 69 % | 59 to 63 %, at the tack corner |
| Sleeve | −1.3 / +0.9 | 14 to 15 % | 44 to 46 %, at the pleat corners at the edge |
| Cuff | +3.7 / −1.3 | 28 % | 45 %, at the closure ends |
| Band | +2.7 / −1.7 | 26 % | 14 %, top edge near centre back |
| Collar | +5.7 / −4.6 | 54 % | up to 325 %, see below |

The collar's extreme readings are confined to about 2.5 % of its area, along the top edge of the wearer's right half. There the cloth is pinched against the bodysuit's collar, with one point inside the figure.

## 5. Whether each "expected to sit" line held

| Line | Held? |
|---|---|
| Back yokes about 0.5 off | no: 0.2, and stretched 6 % |
| Shoulder seams on top | roughly yes |
| Back neck at 157.8, about 2 off | close: 157.2 and 1.7 |
| Fronts meet at 151.8 | no: 153.2 |
| Front yoke seam level at 146 | no: slopes 148.0 to 145.5 |
| Back yoke seam at 147 | yes |
| Front edge at bust 137.6 | no |
| Front edge under the bust, 132 | close |
| Front edge at hem, 123 | distance no, stand-off yes |
| Armpit at about 141, 1.4 off | no: 139.5 and 1.0 |
| Hem at 123 all round, 1.3 off | no: low at the front, lying on the body |
| Collar heights, leans and 1.25 clearance | no; only the lean at centre back held |
| Sleeves 2 off above, 2.5 to 3 lower down | lower down yes; 1.0 at the top 5 cm |
| Sleeves in pleated folds over the cuff | no |
| Cuff at 29 to 35, 0.5 and 0.1 off | no: about 2 lower and a little looser |

## 6. Faults, errors and uncertainties
- **Did not stop moving:** at 6,000 steps 31 % of the cloth still moved at least 0.05 mm per 400 steps. The collar moved most, up to 7.7 mm per run, with the front yokes, right front and back yokes at up to 0.5 mm. All the tracked points held within 1 mm over the last 1,600 steps.
- **Collar does not sit as drafted:** it is low, lopsided, and pinched against the bodysuit's collar on the right, with the front corners turned in and together.
- **Stretch over 5 %:** every piece has areas over 5 %, as in the table. The worst are the back yokes, front yokes, collar and cuffs. I changed nothing, as you asked.
- **Pleats:** they cannot be folded under this job's rules, because the only fold method that works needs `ImportPatternJSON`.
- **No program dialogs appeared.** One script of mine failed on a wrong field name after a run had already completed; nothing in the scene was affected. Unlike the notes' warning, the checkpoint restore reported success.
- **Uncertain:** the shoulder-joint position used for the cuff readings, and that every air value assumes the 0.45 resting gap.

## 7. Bench notes
- **Checkpoint ID:** to get the ID when the `create_checkpoint` reply is too long, read the first 4,000 characters of the saved reply file and use `re.findall(r'"checkpoint_id"\s*:\s*"([^"]+)"', text)`.
- **Sleeves on the arm points:** on points 19 / 18 at 180, X 50, Y 50, an offset of 90 makes the sleeve close into a tube above the arm. An offset of 62 wraps it round the arm with the opening underneath and nothing inside the figure.
- **Cuffs:** these settings worked: point 21 / 20, 180, X 10, Y 5, offset 40 / 42.
- **Left and right are not exact mirrors:** the same settings on the left and right arm points gave placements 25 mm apart. Match them by comparing mirrored pattern points before simulating.
- **Collar over this bodysuit:** on point 77, (50, 50, 70) put 52 points inside the figure; (50, 80, 74) cleared it.
- **Rebuilding a piece:** `CreatePatternWithPoints` returns the new piece's index, which goes on the end of the list. Re-sewing with the same line numbers reproduced the original seams.
- **Export:** `export_api.ExportOBJ(path, op)` with `op.scale = 0.001` returns a list `[obj path, mtl path]`.
- **Distance to the figure:** measure to the nearest point on the figure's triangles, not to the nearest figure vertex.
- **Section 5B:** it can't be used on a job that forbids `ImportPatternJSON`.

Your two output files are in C:/Users/djgLXXII/AppData/Local/Temp/md-room-cwj2:
- jacket2.zprj
- jacket2-draped.obj: all 18 pieces as separate objects, in metres, without the figure, matching the measured state to under 0.001 mm. Its .mtl file sits beside it.

The measurement data are in the `meas_*.json` files in the same folder.