# Pocket skirt: the machinist's report, run 2

Returned 2026-12-15 by a fresh blind machinist after `pouch-skirt-md-job-2.md`. 16.8 minutes, 58 tool calls. Recorded as given.

**Accepted at gate 7 by the user, 2026-12-15, fault and all:** "Let's do 3, I'd like to move on and see it in game. It
might actually be desirable" (the band riding up at the back, the front standing off). Our reading of the cause:
the bench's 3 mm collision skin makes the tailor's close band too tight, so it climbs (not tested). Its files are kept in `reference/game/pattern-from-description/pocketskirt-run2/` (ignored).

---

I made up the skirt as drafted and settled it on the figure, but it does not sit as the pattern says, so I'm reporting a fault. The band is level only at the front: it rides 2.5 cm higher at the sides and back. The hem tilts the same way, and the front stands well away from the figure. I made no adjustment.

The project is saved as `pocketskirt2.zprj` and the draped garment is exported in metres as `pocketskirt2-draped.obj` (26 pieces, no figure, plus a `.mtl`), both in the workroom.

## 1. What I built

**Cloth:** V2_Leather_Full_Grain.zfab, coloured orange (1.0, 0.45, 0.05) and read back, on all 26 pieces. By its own information the file is **0.5 mm and 300 g/m², not the 1.1 mm you asked for**. There is no call to change that, so the leather is thinner than drafted.

**Mesh:** 6 mm rather than the bench's 8 mm, because the strips are only 3 to 5 cm wide.

**Pieces as built (cm):**

| Piece | Left edge | Right edge | Top | Hem |
|---|---|---|---|---|
| S01–S03, S20–S23 | 24.52 | 24.52 | 3.20 | 5.04 |
| S04 | 24.43 | 24.41 | 3.36 | 5.04 |
| S05, S18 | **24.47** | 24.41 | 3.68 | 5.04 |
| S06 | 24.42 | 24.41 | 3.52 | 5.04 |
| S07 | 24.40 | 24.30 | 2.82 + 0.47 | 5.04 |
| S08 | 24.34 | 24.31 | 3.21 | 5.04 |
| S09 / S10 / S11 | 24.22 / 24.12 / 24.02 | same as left | 3.12 | 5.04 |
| S12, S13 | 24.03 | 24.02 | 2.88 | 5.04 |
| S14 | 24.18 | 24.18 | 9.30 | 13.32 |
| S15 | 24.39 | 24.30 | 2.98 | 5.04 |
| S16 | 24.54 | 24.40 | 3.05 | 5.04 |
| S17 | 24.41 | 24.41 | 0.86 + 2.72 | 5.04 |
| S19 | 24.43 | 24.42 | 3.28 | 5.04 |

| Band piece | Top | Bottom | Side end | Centre |
|---|---|---|---|---|
| Front | 35.27 | 39.10, in 11 parts | 4.21 | 4.00 |
| Each back half | 18.64 | 20.54, in 7 parts | 4.21 | 4.43 |

Differences from the tailor's figures:
- **Hems:** 5.04, not 5.03 (±2.52 gives 5.04).
- **S05 and S18 left edges:** 24.47, not 24.45. The curve snakes through −1.92, −1.77, −2.32.
- **Band edges:** 0.01 to 0.03 short.
- **Strip tops:** a few are 0.01 off (S14 and S16 are 0.01 long).

**Decisions the pattern did not spell out:**
- **Match points on the strips:**
  - S07 has a corner on its top 0.47 from the left end, at (−0.43, 24.30).
  - S17 has one 2.72 from the left end, at (0.93, 24.40).
  
  The band's side seams land there. This program sews whole lines only, so these corners were needed.
- **Match points on the band:** the band's lower edges have a corner at every strip join, placed on the drafted curve. The ease is spread evenly within each band piece: about 0.10 cm on the right back half, 0.10 on the front and 0.08 on the left back half.
- **Band:** single layer, cut as drafted.

## 2. Seams (51, all checked against the written list: pieces, lines, direction, full length)

- **Strip to strip (23 seams; right edge listed first, then the next strip's left edge):**
  - S01–S02 and S02–S03: 24.52 / 24.52
  - S03–S04: 24.52 / 24.43
  - S04–S05: 24.41 / 24.47
  - S05–S06: 24.41 / 24.42
  - S06–S07: 24.41 / 24.40
  - S07–S08: 24.30 / 24.34
  - S08–S09: 24.31 / 24.22
  - S09–S10: 24.22 / 24.12
  - S10–S11: 24.12 / 24.02
  - S11–S12 and S12–S13: 24.02 / 24.03
  - S13–S14: 24.02 / 24.18
  - S14–S15: 24.18 / 24.39
  - S15–S16: 24.30 / 24.54, the largest difference at 0.24, inside your 0.25 limit
  - S16–S17: 24.40 / 24.41
  - S17–S18: 24.41 / 24.47
  - S18–S19: 24.41 / 24.43
  - S19–S20: 24.42 / 24.52
  - S20–S21, S21–S22 and S22–S23: 24.52 / 24.52
  - S23–S01 (centre back): 24.52 / 24.52
- **Band:** side seams 4.21 / 4.21 (both sides); centre back 4.43 / 4.43.
- **Skirt to band (25 seams; band part / strip part):**
  - Right back half: S07's first 0.47 0.47 / 0.47, S06 3.50 / 3.52, S05 3.66 / 3.68, S04 3.35 / 3.36, S01–S03 3.19 / 3.20 each.
  - Front: S07's rest 2.81 / 2.82, S08 3.20 / 3.21, S09–S11 3.11 / 3.12, S12–S13 2.87 / 2.88, S14 9.28 / 9.30, S15 2.97 / 2.98, S16 3.04 / 3.05, S17's first 2.72 2.71 / 2.72.
  - Left back half: S17's rest 0.86 / 0.86, S18 3.67 / 3.68, S19 3.27 / 3.28, S20–S23 3.19 / 3.20 each.

  The band's centre back meets the S23/S01 seam.

## 3. Putting it on and settling

- **Strips:** each on point 98 at its own X (S13 at 50 under centre front, S01 at 99, S07 at 74, S14 at 43, S17 at 27, S23 at 3). Y 97, offset 50, orientation 180, Curved. Hems started at 89.9–90.2 and tops at 114.2–114.4.
- **Band:** front on point 62 at (50, 34, 30); back halves on point 45 at (88, 34, 30) wearer's right and (12, 34, 30) left; orientation 180, Curved.
  - It started with centre-front top at 117.3 and bottom 113.3, centre-back top 117.5 and bottom 113.1, and side ends at 121.5.
- **Before simulating:** no point inside the figure; every piece in order round the figure, right side out and right way up.
- **Settling:** CPU (0, 0) before every run, figure friction 0.6.
  - Ran 6,000 steps.
  - It did not quite meet the stop rule: the last 200-step run had 99 in 100 points moving 0.07 mm.
  - All tracked points were still to within 0.1 mm over the last 600 steps.
  - The centre-back band and hem rose steadily until about 5,000 steps, then stopped.

## 4. What it does on the figure

**Edge heights (cm):**

| | Centre front | Wearer's right side | Wearer's left side | Centre back |
|---|---|---|---|---|
| Band top | 117.1 | 119.1 | 119.4 | 119.6 |
| Band bottom | 113.2 | 115.3 | 115.5 | 115.5 |
| Hem | 89.7 | 91.7 | 91.9 | 93.05 |

**Hem:** 41.0 cm wide by 37.5 cm deep (oval). It measures 124.1 cm round, so it is not stretched.

**Girth and air.** Air is in cm, measured from the cloth to the figure's outline at the same height. In this program cloth touching the figure reads about 0.45 cm of air and about 2.8 cm of extra girth.

| Height | Figure | Skirt (tailor's) | Front (S14) | Sides R / L | Back centre (behind hips) |
|---|---|---|---|---|---|
| 117 | 71.1 | 77.4 (72.4) | 0.5 | 0.54 / 0.59 | 3.8 (2.7) |
| 113 | 78.6 | 84.7 (80.5) | 1.0 (1.1) | 0.6 / 0.6 | 3.1 (2.0) |
| 110 | 83.8 | 90.4 (86.3) | 2.2 (2.2) | 0.8 / 0.7 | 2.1 (1.2) |
| 106 | 90.6 | 98.5 (94.7) | 4.2 (4.0) | 0.9 / 0.65 | 1.45 (0.8) |
| 100 | 98.5 | 110.5 (105.5) | 6.1 (5.7) | 0.9 / 1.0 | 3.3 (2.6) |
| 97 | 99.6 | 116.3 (112.4) | 6.7 (6.0) | 1.25 / 1.6 | 5.4 (4.45) |
| 94 | 98.3 | 121.2 (117.4) | 7.5 (6.2) | 1.6 / 2.1 | 8.5 (6.8) |
| 90 | 95.9 | not measurable | — | — | — |

At 90 only the front reaches that height; the hem is above 90 everywhere else.

**Where it strains or stands away:**
- **Strains:** the band front is stretched 3.2% across (5.6% at its worst). Its top measures 73.26 against 72.55 drafted.
- **Gapes:** the back band stands 3 to 4 cm off the back.
- **Stands away:** the skirt front stands 4 to 7.5 cm off the figure from 106 down, hanging from the front of the band.
- **Rides up:** the hem rises 3.3 cm at the back.
- **Not straining:** the strips stretch under 2.5% everywhere, and all seams are closed (0.0 mm gaps).

## 5. Did each line hold?

**The table:**
- **Figure girths:** hold at every height.
- **Skirt girths:** 3.8 to 5 cm over at every height, even after allowing 2.8 cm for the program's skin.
- **117 and 113:** front and sides about right (touching); back fails at 3 to 3.8 cm.
- **110 and below:** front fails, at 2.2 to 7.5 cm against 0.4 to 2.8.
- **Back from 100 down:** fails, at 2.6 to 8.5 cm against 1.05 to 3.2.
- **Sides:** near the table to 106, then tighter than drafted below 100 (0.9 to 2.1 against 1.2 to 3.2).
- **90:** fails; the hem doesn't reach 90 all round.

**The description:**
- *Band level at 117 / 113, hem at 90:* **fails.** All three tilt up 2 to 3.4 cm towards the back.
- *Close from the band to about 102:* only at the sides.
- *Room at the sides of the hips, not resting on them:* partly. There is some room, but less than drafted.
- *Touching the seat at about 1:* **fails.** There is 2.6 to 3.3 cm at 100. I read "1" as 100 cm; it may be cut off.
- *Leaving the figure evenly from about 98:* **fails.** The front leaves from 110 and the back from the band.
- *Oval hem at 90 all round:* oval yes, at 90 no.

## 6. Faults, errors, and what I'm unsure of

- **Fault: it does not sit as drafted.** This is the one I'm reporting.
  - The tailor's 0.2 cm of air at 117 is less than the program's contact distance of about 0.45 cm. If so, the band can only sit at 117 by stretching. The front did stretch (3%), and the back halves climbed to where the figure is about 66 cm round.
  - That is my reading of the cause, not something I proved.
- **Not settled by the bench's rule:** it missed the stop rule within 6,000 steps, though nothing tracked was still moving.
- **Cloth thickness:** 0.5 mm, not 1.1 mm.
- **My script error:** after one 400-step run had already simulated, my analysis crashed (`read_objects` returns two values, not three). I counted those steps and carried on.
- **No dialogs or timeouts.**
- **Unsure:**
  - The tailor's band curves measure 0.01 to 0.03 longer than this program's curve.
  - My region boundaries for air: front within 35° of centre, sides 60–120°, back centre beyond 165°, behind the hips 135–160°.
  - The "about 1" reading above.

## 7. Bench notes

- **Point order:** pieces entered counter-clockwise also keep their order (line i starts at point i), not only clockwise ones.
- **Curve points (type 2):** they make a natural cubic spline through the points, spaced by chord length. My own spline matched the program's line lengths to 0.01 mm, so you can compute match points on a curve yourself. Build the edge with corners there and curve points every 1 cm or less; each segment then follows the drafted curve to 0.001 cm.
- **Skirt cylinder:** point 98 with any X from 0 to 100 places pieces all the way round, right side out and not mirrored; you don't need point 95 for the back. On point 98, Y = 97 puts a strip's centre at about 1,021 mm.
- **Checkpoint reply:** read the id from the saved reply file with `re.findall(r'"checkpoint_id"\s*:\s*"([^"]+)"', text)` and check `"valid": true`.
- **Bench kit:** `read_objects` returns `(V, objs)`, two values not three. Exported objects are named exactly as the pieces.
- **Leather texture scale:** for V2_Leather_Full_Grain I measured 1.000 on all 26 pieces.
- **Friction:** `SetAvatarProperties(0, p)` returns None but works; read it back.
- **Speed:** about 15,500 points at 6 mm take about 7.9 s per 400 steps on CPU.
- **Sewn seams:** after settling, the two sides of a seam export at identical positions (0.0 mm apart).
- **Tight drafts:** a drafted air under about 0.45 cm can't be reproduced here, because of the collision skin.

All files are in the workroom (`workroom2`); my scripts, the seam list and the probe exports are there too:
- `pocketskirt2.zprj`
- `pocketskirt2-draped.obj`
- `pocketskirt2-draped.mtl`