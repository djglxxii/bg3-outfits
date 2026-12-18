I've built the jacket, put it on the figure and saved it, but it does not sit as the pattern says. I'm reporting the faults below without adjusting anything. Nothing on the figure was moved by hand; every measurement is from the saved drape.

The worst faults:
- **Fronts do not meet at the throat.** They are 23.7 cm apart at 159.8 instead of meeting at 151.8.
- **The cuffs did not gather.** The firm cuff stretched 34–40% to the full sleeve edge, and both cuffs slid down to 31–43 cm along the arm.
- **The back yokes are stretched about 25%** across the shoulders.
- **It never fully stopped moving.** After the 6,000-step limit the cuffs were still jittering a few mm.

Lengths are in cm. "Gap" means the distance from the bodysuit's surface to the cloth. "Air" means gap minus the tailor's 0.45. Cloth at a gap of about 0.45 is lying on the figure (the figure has a 0.3 cm collision skin).

## 1. What I built (lengths as read back from the program)

| Piece | Cloth | Edges as built | Notes |
|---|---|---|---|
| A front strip ×2 | soft | front edge 27.07 (27.05), top 7.01, seam 13.42 + 10.94 = 24.36, bottom 4.78 | drafted piece is the wearer's left; right is the mirror |
| B side-front ×2 | soft | front seam 13.49 + 10.98 = 24.47 (24.36), top 8.59, armhole 4.43 (4.35), side 16.22 (16.15), bottom 5.70 | |
| C underarm ×2 | soft | front 16.13, armhole 7.02 + 7.11, back 18.93, bottom 6.34 | |
| D back ×2 | soft | centre back 21.58, top 13.50, armhole 3.57, side 18.91, bottom 9.10 | |
| E front yoke ×2 | soft | front edge 8.40, neckline 13.82 (13.6), shoulder 11.39, armhole 9.58, bottom 8.59 + 7.01 | |
| F back yoke ×2 | soft | centre back 12.00, neckline 12.03 (11.97), shoulder 11.40, armhole 8.24 (8.18), bottom 13.50 | |
| G sleeve ×2 | soft | head front 9.54 + 4.35 + 7.05, head back 8.11 + 3.51 + 7.17, underarm 29.38 / 29.39, bottom 3.0 + 17.0 + 2.38 + 14.62 + 3.0 = 40.0 | |
| H cuff ×2 | firm | 30.4 × 6; top edge split at x = 1.5, 12.2, 15.2, 18.2, 27.4 | |
| I collar ×1 | firm | foot 13.55 + 11.97 per half = 51.04; top 41.97 between the roundings plus 2 × 1.10; ends 4.53 | |
| J hem band ×1 | firm | top 4.78 + 5.70 + 6.34 + 9.10 per half = 51.84; bottom 45.99; ends 4.05 | |

Numbers in brackets are the tailor's figures. My paper walk of the drafted points gives the same small differences.

**Cloth**
- **Soft leather:** V2_Leather_Full_Grain.zfab as supplied. Colour (0.40, 0.24, 0.13).
- **Firm leather:** a copy saved as `Firm_Leather_Full_Grain_bend3x.zfab`, colour (0.30, 0.17, 0.09). There is no API setter for bending, so I edited the file and confirmed the values by exporting it back out of the program. In both the top level and `mapCustomPP`:
  - fBuK, fBvK, fBhK and fBLeftShearK: 900,000 → 2,700,000.
  - fBuK_v2, fBvK_v2, fBRightShearK_v2 and fBLeftShearK_v2: 2,827,434 → 8,482,302.
- **Thickness:** both cloths stay at the file's 0.5 mm and 300 g/m². No API setter for thickness was found, so the tailor's 1.1 mm and 2 mm are not modelled.
- Mesh fineness is 8 mm on every piece.

**My decisions where the pattern left them open**
- **Which side is drafted.** A, B, C and E as drafted are the wearer's left; D, F and G as drafted are the wearer's right. The other side of each is the mirror.
- **Front seam match.** The bust point is on the free front edge, so the front seam is matched at the bust line instead. I put a corner on both sides at height 138: (0, 13.42) on the strip and (−1.24, 12.99) on the side-front.
- **Sleeve head.** Corners at the four drafted marks plus the shoulder point.
- **Cuff gathers.** Your cuff paragraph says 16 → 12.4; the "changes" paragraph says 34 → 21.4. I used the changes paragraph.
  - The cuff gets 21.4 centred on the snap line: x 1.5 → 12.2 at the front, and x 0 → 1.5 plus 18.2 → 27.4 at the back.
  - The sleeve is split at x = +17, 0, −2.383 and −17, so every gathered section runs at the same ratio, 1.589.
  - Flat at 3.0 each side of the underarm seam, which meets the cuff at x = 15.2.
- **Cuff lap.** The two edges are sewn to inner lines: the cuff's x = 0 end onto a line at x = 27.4, and its x = 30.4 end onto a line at x = 3. This gives a 3 cm double layer.
- **Not built:** the elbow mark and the bust-point mark; no seam needs them.
- **Collar.** Front top corner rounded at radius 0.8. The foot is split at both side neck points and the centre back.
- **Hem band and collar.** Arcs drawn as smooth curves through closely spaced points. The band is a single layer at its finished width.

## 2. Seams (58 in all; lengths as built, mm, per side)

**Body**

| Seam | Side A | Side B |
|---|---|---|
| Front seam, lower | 134.2 | 134.9 |
| Front seam, upper | 109.4 | 109.8 |
| Underarm / side-front | 161.3 | 162.2 |
| Underarm / back | 189.3 | 189.1 |
| Centre back | 215.8 | 215.8 |
| Centre back yoke | 120.0 | 120.0 |
| Back yoke / back | 135.0 | 135.0 |
| Front yoke / strip | 70.1 | 70.1 |
| Front yoke / side-front | 85.9 | 85.9 |
| Shoulder | 113.9 | 114.0 |
| Band / strip | 47.8 | 47.8 |
| Band / side-front | 57.0 | 57.0 |
| Band / underarm | 63.4 | 63.4 |
| Band / back | 91.0 | 91.0 |

**Sleeves and cuffs**

| Seam | Sleeve | Body / cuff |
|---|---|---|
| Sleeve underarm | 293.8 | 293.9 |
| Armhole: front yoke | 95.4 | 95.8 |
| Armhole: side-front | 43.5 | 44.3 |
| Armhole: underarm, front | 70.5 | 70.2 |
| Armhole: back yoke | 81.1 | 82.4 |
| Armhole: back | 35.1 | 35.7 |
| Armhole: underarm, back | 71.7 | 71.1 |
| Cuff, flat | 30 | 30 |
| Cuff, gathered front | 170 | 107 |
| Cuff, gathered top | 23.8 | 15 |
| Cuff, gathered back | 146.2 | 92 |
| Cuff laps | 60 | 60 |

**Collar to neckline**

| Seam | Collar | Neckline |
|---|---|---|
| Front yoke | 135.5 | 138.2 |
| Back yoke | 119.7 | 120.3 |

- As built the collar foot is 0.66 cm (1.3%) shorter than the neckline: 51.04 against 51.70. It is sewn evenly along each section.
- The "gathers" are just unequal-length seams; the program spreads the difference evenly along each one. All seams were checked in the seam listing for pieces, lines and direction.

## 3. Putting it on, and settling

- **Arrangement points.** The figure stops at the thighs, so on import it gets no arrangement points at all.
  - I made a helper copy with two cylinder legs; that gets 109 points.
  - I built and arranged every piece with only the helper loaded, put the real figure back, and deleted the helper. No piece moved in the swap (0.0 mm).
- **Starting positions (mm).**
  - Strips at 1,266 at the bottom; side-fronts at 1,271; backs at 1,269.
  - Underarm panels at 1,228 at the bottom, starting 4 cm low, so that nothing started inside the arm.
  - Yokes at 1,463; band centre-back top at 1,268.
  - Sleeves and cuffs on the arm points, the cuffs turned 180°.
  - Nothing started inside the figure.
- **Order.** I settled the body, sleeves, cuffs and band for 1,100 steps; shoulders and neck had stopped moving by then. Then I added the collar: Neck_Collar, orientation 180, position 50 / 50 / 90. Then 4,900 more steps: 6,000 in all, on CPU, with figure friction 0.6.
- **Stop rule not met.** In the final 300 steps, 99 in 100 points moved under 3.3 mm (median 0.22). Most of the movement is cuff jitter (cuff p99 about 4.8 mm, sleeves about 1.8). The body moved under 1.1 mm. Every tracked point held within 1–2 mm over the last 2,000 steps, so nothing was drifting.

## 4. What it does on the figure

**Front edge** (left / right side similar; the "3D" gap is the shortest distance to the figure, the other is horizontal)

| Height | Gap, horizontal | Gap, 3D | From centre front, round the body | Tailor |
|---|---|---|---|---|
| 151.8 | 7.7–7.8 | 6.6–6.8 | 8.9–9.3 | 0 (fronts meet) |
| 137.6 | 0.75 | 0.47 | 11.05 | 7.0, stand-off 1.46 |
| 136 | 0.95–0.99 | 0.61 | 10.5–10.7 | |
| 135 | 0.84–0.89 | 0.77–0.81 | 9.6 | |
| 134 | 1.44–1.47 | 1.10–1.13 | 9.4–9.5 | |
| 132 | 2.78–2.82 | 2.11–2.13 | 8.51 | 8.6, stand-off 1.6 |
| 123 | 2.54–2.64 | 2.52–2.61 | 9.15 | 11.0, stand-off 1.3 |

- **Your question about 134–136:** it stands nearer 1 than 2. The gap is 0.8–1.5 cm, so the air is 0.4–1.0 cm. It lies close to the bust, not away from it.
- **Hem:** 0.44–0.47 at the sides and back, so it lies on the body with no air. At the front ends it is 2.1, where the fronts hang open.
- **Collar:**

| | Foot gap | Top gap | Top height (tailor) | Lean (tailor) |
|---|---|---|---|---|
| Centre back | 0.67 | 0.43 (lies on the bodysuit collar) | 160.7 (163.0) | 14° in (30° in) |
| Sides | 1.24–1.28 | 3.55–3.89 | 160.9–161.0 (161.3) | 26° in (22° in) |
| Front corners | 8.0–8.8 | 6.2–6.9 | 163.6 (156.8) | 27° in (18° out) |

  It stands; I found no fold where I checked: at the centre back, the quarter, the side neck, the three-quarter point and the front corner.
- **Front seam over the bust:** it stands 2.0–3.7 off the figure between 130 and 144. It sits 0.4–2.9 mm proud of the cloth 1.5 cm either side, worst between 138 and 144. That is a slight ridge, not a fold.

**Heights against "where it sits"**
- **Fronts at the throat (151.8):** they do not meet. The front neck points are at 159.8, 23.7 cm apart, 8.1–8.7 off the figure. Before the collar went on they were already 10 cm apart at 156.4; the collar pulled them up and open.
- **Hem:** 121.3 at the front ends, 122.5 at centre back, 123.3 at the sides.
- **Front yoke seam (146):** it slopes, 151.9 at the front edge, 147.5 at the front-seam mark, 144.4 at the armhole.
- **Back yoke seam (147):** 146.0 at centre back, 144.6 at the armhole.
- **Shoulder seams:** at crest height but 1–2 cm behind the crest, lying on the shoulder (gap 0.5–0.7).
- **Armpit point:** 137.2 / 136.6 against 141.1, so about 4 cm low and 3.1–3.3 off the figure.
- **Back neck:** 155.3 against 157.8, gap 0.67 against about 1.0.
- **Side neck:** 155.3–155.5 against 155.45. But it is 11.9–12.3 out from the centre (13.4 round the neck) against 9.45.
- **Cuffs:** the top edge is 31–39 cm down the arm and the bottom edge 37–43, against 29–35. The shoulder joint is my estimate, at (±17.5, 144.5, −4.5).

**Cuffs and gathers: no gathers formed**
- The sleeve's bottom row measures 37.5–39.3 against 39.0 drafted, so it was not taken in.
- Instead the firm cuff's top edge stretched to 36.6–38.3 against 27.4.
- The cuff bottom edge measures 23.7–26.7, so the cuff flares like a cone, 2.4–8.4 off the arm. The arm there is only 18.3–20.7 round, against the tailor's 23.2–23.9.
- There is no ridge, and the sleeve does not blouse over the cuff.
- The overlap lies outside the underlap by 1–3 mm.
- Five vertices of the right cuff, two of the left, and one of each sleeve are within the figure's collision skin.

**Sleeves:** gap about 1.4–2.6 on the upper arm and 2.3–2.9 at 20–28 cm. But the top line is stretched from 30.5 to 37.9, because the cuff slid down the sloping arm and pulled it.

**Stretch** (median of the larger stretch per piece)
- Back yokes about 25% (29–31% along the yoke seam); upper third of the back pieces about 22–24%.
- Sleeves 10–12.5% overall: 24–32% along the top line and back, 5% at the front.
- Cuff top corners at the snap line badly distorted.
- Front yokes 5%, band 4.5%, collar 4%, strips and side-fronts about 3%, underarm panels 0.4%.
- Most of all: the back yoke and the top and back of the sleeves. The across-back is drafted at 27 cm, but the cloth there spans about 35 cm.

## 5. Did each line of "how it is expected to sit" hold?
- **Front edges at 151.8, 137.6, 132 and 123:** no; only the 8.6 at 132 holds.
- **Hem 1.3 off all round:** no. It lies on the body (air 0); it does not flare.
- **Stand-off through the body:**

| Zone | Tailor | Measured (median gap) | Held? |
|---|---|---|---|
| Yoke seams | 1.0 | back 0.8, sides 0.7–0.9, front 4.3–6.5 | No |
| Bust | 1.46 | front 0.94, sides 1.8–3.6, back 1.7 | No |
| Under the bust | 1.62 | front 2.7, side 0.6, back 1.4 | No |
| Waist and band | 1.31 | 0.5–0.9, except the front 1.25–2.7 | No |

- **Shoulders close, fronts hanging from them:** yes.
- **Neckline:** no, except the side-neck height.
- **Collar heights, lean and 1.25 clearance:** no.
- **Sleeves about 2 off the upper arm, 3 at the elbow:** roughly yes. Bloused over the cuff: no.
- **Cuff at 29–35, 27.4 round:** no.

## 6. Faults, errors and doubts
- **Faults:** everything that failed in section 5. In particular:
  - The neck opening is set by the yokes and collar, and the collar pulls it up and open.
  - The across-back is too narrow for this figure in this cloth.
  - Gathering by sewing unequal lengths does not work with this cloth, and the cuffs slid down.
- **Stop rule:** not met at 6,000 steps.
- **Thickness:** the 0.5 mm cloth file does not match the tailor's 1.1 mm and 2 mm.
- **Workarounds used:** the helper figure with legs.
- **No dialogs.** The only errors were scripting errors of my own, and none of them changed the scene.
- **Unsure:** the shoulder-joint estimate and so the cuff distances; the arm angle measures 32°, not 34°. Also whether your "stand-off" means gap or air, so I gave both.

## 7. Bench notes (only what the notes lack or get wrong)
- **No arrangement points on a short figure.** A figure cut off above the knees gets none on import: `GetArrangementList()` comes back empty.
  - **Fix:** a helper OBJ with cylinder legs down to the floor. Import it with `import_api.ImportOBJ`, using the options in section 2, and only the helper loaded.
  - Create the pieces after the points exist; pieces made earlier cannot be arranged, and it fails silently.
  - Arrange, then load the real figure and call `utility_api.DeleteAvatar([index])`; it takes a list. Nothing moves in the swap.
- **Back points 43 / 42.** X of about 4–7 puts a piece on the wearer's left; the wearer's right needs about 94–96.
- **Cuffs** on Arm_Inside_3 need orientation 180, not 0.
- **Yokes** need Body_Front_Center_1 / Body_Back_Center_1 at Y = 100.
- **Neck_Collar offset.** Above about 100 the whole position silently resets to 50 / 50 / 70. 50 / 50 / 90 at orientation 180 left nothing inside and closed within 200 steps.
- **Bending stiffness.** Edit the .zfab's binary `mapPhysical` values (top level and `mapCustomPP`), load it, and check with `fabric_api.ExportZFab(path, index)`.
- **Gathers.** Sewing a long line to a short one does not gather when both cloths have the same stretch: the short side stretches about 35–40% instead.
- **V2_Leather_Full_Grain** stretches 20–30% under a sleeve's own weight.
- **Checkpoint id.** `create_checkpoint`'s reply is too long to show; the new id is also in the project path of the next call's reply.
- **Strain tool.** The fourth field of `tri_strain` is always about 17 and is not a useful angle.

Settling stopped at the 6,000-step limit. The project is saved and the export checked: 18 pieces, in metres, 1.158–1.640 m high. There is also a checkpoint of the settled state: `39ac01edb2d846178e57f00c559c5d05`.

Files are in `C:/Users/djgLXXII/AppData/Local/Temp/md-room-cwj`:
- jacket1.zprj
- jacket1-draped.obj
- measurements_final.json (all my measurements)
- Firm_Leather_Full_Grain_bend3x.zfab