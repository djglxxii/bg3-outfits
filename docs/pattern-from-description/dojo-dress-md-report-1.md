# Kimono-style dress: the machinist's report, run 1

Returned 2026-12-16 by a fresh blind machinist after `dojo-dress-md-job-1.md`: 32.0 minutes, 72 tool calls. Recorded as given. Files kept in the session scratchpad workroom (dress1.zprj, dress1-draped.obj).

---

The dress is made up as drafted, sewn completely, put on the figure without any adjustment, and settled for 6,000 steps. It did **not** settle fully by then, and that is the first fault. It also misses several lines of your table: the front waist, crossing, V and hem sit high or wide, the bands stand off the figure, and the cloth bridges the crease just under the bust. The settled state is saved and exported.

- Project: `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom/dress1.zprj` (3,129,897 bytes, checked after saving).
- Draped garment: `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom/dress1-draped.obj`, with its `.mtl` beside it. It holds 12 garment objects and no figure, in metres (height 0.616–1.583 m, 26,529 vertices).

---

## 1. Pieces as built, cloth, and decisions

**Cloth**
- **Dress and panels:** `V2_Woven_Satin_1`, 140 g/m², red (0.72, 0.04, 0.07).
- **Collar bands:** `V2_Woven_Memory_1`, white. I read the stiffness values from the fabric files.
  - It is the firmest smooth woven: bending 9523 weft / 5634 warp, stretch about 172k/182k, shear 109k.
  - Rejected:
    - TRS: it has spandex and shear of only 26k.
    - Poplin: 2261/19560, uneven.
    - Satin: 4429/4856.
    - Taffeta: 2571/4359.
    - Denim, twill, canvas, brocade, muslin and chambray: not smooth dress cloths.
  - **Uncertainty:** Memory weighs 104 g/m², lighter than the satin.

**Pieces as built (cm, finished seam lines)**

| Piece | Edges |
|---|---|
| Inner Front ×2 | V 10.442 below 133 + 13.276 above = 23.72; princess 22.86; waist 4.95 + 1.28 |
| Side Front ×2 | princess 22.964 (straight-line total 22.859); V 19.695; shoulder 5.291; armhole 25.966 (straight-line 25.76); side 12.119; waist 12.69 |
| Back ×2 | CB 33.703; neck 10.034; shoulder 5.901; armhole 24.776; side 12.214; dart legs 14.389 each; waist 7.22 + 4.5 with a 3.0 dart, point at (6, 14.3) |
| Back neck band | arcs of 9.73 and 11.73; ends 2.006; top 16.639; seam 2 × 10.022 |
| Front panel | sides 62.703; top 12.69 / 4.95 / 1.28 / 0.72 / 1.28 / 4.95 / 12.69; hem 36.058 |
| Back panel ×2 | CB 45.6 + 18.037; top 4.5 + 7.22; side 24.46 + 39.84 = 64.30; hem 19.151 |
| Front band ×2 | 42.60 × 2.0; seam edge 19.67 + 12.488 + 10.442; outer edge 36.363 + 3.686 + 2.551; lower end 0.72 + 1.28 |

**Decisions the pattern left open**
1. **Back halves:** I drafted the back as the wearer's right back (side at +x) and cut the mirror for the left.
2. **Back panel:**
   - The hip point (19.15, −23.6) is a corner. A smooth curve gave 64.37 and bowed outward; the corner gives 64.30.
   - CB runs straight to (0, −18), then a quadratic curve to (1, 0).
3. **Front panel hem:** a parabola through (±9, −62.02), square at CF.
4. **Back neck band:** both arcs are built with extra points lying on the drafted radii.
5. **Bands:** single layer at finished width.
6. **Inner Front V:** a corner at 133. The band's seam-edge point at 133 is u = 32.158.
7. **Crossing marks:**
   - I read 35.79 and the Inner Front mark (−4.51, 6.59) as height marks on the seam edge.
   - The tack goes where the outer edges cross in a flat model: u = 36.363 on both bands.
   - The left band's outer edge is split at u = 40.049, so both crossover seams take about 8% ease.
   - The square band end against the 14° V leaves a 0.48 cm shortfall. Without the split, the outer corner would sit 0.49 above the waist.
8. **Crossover lines:** sewn to internal lines on the right Inner Front (2.741) and the right band (3.975), inset 0.2 mm from the edge.
9. **Match points:**
   - Panel top at ±1.64.
   - Inner Front waist at 1.28 from the V end.
   - Band lower ends split 0.72 / 1.28.
10. **Mesh:** bodice 6 mm, panels 8 mm, bands 4 mm.
11. **Friction:** kinetic friction 0.6.
12. **Layering:** no layer settings. Left over right comes from the starting offsets.

Section 5B is untouched apart from its dart lines: no fold settings, and `ImportPatternJSON` was never used.

## 2. Seams (37, all accepted and checked back), side A / side B in cm

| Seam | A / B |
|---|---|
| Princess ×2 | 22.86 / 22.964 |
| Side ×2 | 12.119 / 12.214 |
| Shoulder ×2 (back eased evenly) | 5.291 / 5.901 |
| Back darts ×2 | 14.389 / 14.389 |
| Bodice CB | 33.703 / 33.703 |
| Band to Side Front V ×2 | 19.67 / 19.695 |
| Band to Inner Front V, 133 to J ×2 (all the ease) | 12.488 / 13.276 |
| Band to Inner Front V, below 133 ×2 | 10.442 / 10.442 |
| Back neck band to back necks ×2 | 10.022 / 10.034 |
| Back neck band ends to band tops ×2 | 2.006 / 2.0 |
| Crossover, upper | 3.686 / 3.975 |
| Crossover, lower | 2.551 / 2.741 |
| Front waist | 12.69/12.69, 4.95/4.95, 1.28/1.28 (×6, layered), 0.72/0.72 ×2 |
| Back waist | 4.5/4.5 and 7.22/7.22, ×2 |
| Panel CB | 45.6/45.6 and 18.037/18.037 |

## 3. Arrangement and settling

- **Starting positions:** all pieces were placed at once; the positions are in `dress1_arrangement.json`.
  - Nothing started inside the figure, and every piece was on its correct side.
  - Starting heights: bodice waist 122.9–123.0; back neck band 157.7–161.7.
  - At CF the right band started behind the Inner Fronts and the left band in front.
- **Settling:** CPU, quality checked as (0, 0) before every run.
  - Largest movement per block (p99, mm): 229 at 200 steps, 14.3 at 600, 5.3 at 2,200, 2.6 at 3,000, 0.92 at 5,000, 0.77 over the last 200 steps.
- **Fault: the stop rule was not met at 6,000 steps**, so I stopped simulating. Points still moving over steps 5,400–6,000:
  - Side Front bust point: 1.52 mm, outward and down.
  - Left Inner Front J: 1.28 mm.
  - Side Front armhole bottom: about 1.0 mm.
  - Everything else: 0.3 mm or less.
  - The movement is concentrated at the bust. The panels moved less than 0.25 mm.

## 4–5. Measurements on the figure, line by line

**Heights**

| Line | Drafted | As built | Held? |
|---|---|---|---|
| Waist, back and sides | 123 | 123.1–123.5 | ✓ |
| Waist, front | 123 | 124.5–124.7 | ✗ 1.5–1.7 high |
| Crossing at CF | 129.5 | 131.2 | ✗ 1.7 high |
| Shoulder seam, distance from centre | 9–14 cm | 8.3 to 13.1 cm | ✗ neck end 0.7 too close to centre |
| Armhole lowest point | 135 | 135.0–135.1 | ✓ |
| Back neck | 158 | top edge 158.3 (seam 156.7) | ✓ if 158 means the top edge |
| Hem | 61 | front 62.3, back 62.1 | ✗ about 1.2 high |

The shoulder seam sits on top of the shoulder, 0.9–1.7 cm in front of the crest.

**Girth and air (cm)**
- Dress girths are corrected by −2.83 for the cloth's own offset (2π × 4.5 mm).
- In the dress and air columns, measured comes first and your figure second.

| Height | Dress | Air overall | Air front / side / back | Held? |
|---|---|---|---|---|
| 135 | 86.11 / 86.2 | 0.26 / 0.2 | 0.41 / 0.18 / 0.32 | ✓ |
| 134 | 81.97 / 82.3 | 0.31 / 0.2 | 0.67 / 0.17 / 0.32 | ≈ |
| 133 | 77.69 / 76.8 | 0.38 / 0.05 | **1.10** / 0.12 / 0.33 | ✗ |
| 132 | 74.36 / 73.8 | 0.25 / 0.05 | 0.61 / 0.06 / 0.32 | ✗ |
| 131 | 71.74 / 72.1 | 0.15 / 0.05 | 0.23 / 0.03 / 0.31 | ≈ |
| 130 | 69.75 / 70.4 | 0.10 / 0.1 | 0.08 / 0.02 / 0.26 | ✓ |
| 127 | 64.92 / 66.4 | 0.07 / 0.25 | 0.05 / 0.01 / 0.21 | ✗ too close |
| 125 | 62.12 / 63.5 | 0.09 / 0.25 | 0.08 / 0.04 / 0.19 | ✗ too close |
| 123 | 61.60 / 62.0 | 0.10 / 0.1 | 0.16 / 0.03 / 0.17 | ✓ |

**Fronts, V seam to armhole (measured on cloth vs on figure)**
- Left: at 137.6, 18.25 vs 17.07 (+1.18); at 140, 13.71 vs 11.55 (+2.16); at 142, 11.30 vs 8.57 (+2.72). The right is within 0.2 of the left.
- Measured from the band's outer edge instead: +1.4 to +3.5.
- Your drafted excess is 0.3–0.5. **✗** The V sits further out than drafted, so these spans start in a different place from yours.

**Backs**
- Both halves together are 0.5–0.7 per half bigger than the figure between the same seam ends. This figure still includes the cloth's own offset; allowing for that gives roughly 0 to +0.4, against your 0.4.
- Back air is 0.17–0.33. **About held, but uncertain:** the split between the left and right halves is unreliable because the CB end lands ambiguously on the figure.

**V and sides**
- V at 140: **9.85** straight across between the outer edges (13.0 along the figure), against 5.5. **✗**
- Side gaps (left / right): 116: 5.16 / 5.03; 110: 8.39 / 8.19; 101: 14.29 / 13.85; 97: 15.63 / 15.43. Your figures are 3.3 / 6.7 / 11.2 / 11.9. **✗** about 2–4 cm wider.

**Description lines**
- **Close and smooth:**
  - Smooth is held: no ripples or folds (0–1 changes of curvature per slice).
  - Close is not held at 132–134: the cloth bridges the crease under the bust, 11–15 mm off at 133 on the Inner Front and bands, with pockets of 6–10 mm at 132. It is close again from 130 down.
- **Strain:** the Inner Front is stretched about 4% across the weft (p95 up to 8.9%). Side Front and back are 1–2%, panels about 0.
- **Bands flat: ✗**
  - The seam edge sits 7 mm off the figure.
  - The outer edge lifts as much as 24 mm on the left band and 26 mm on the right, near J and the top of the bust (heights 142.8–146.5).
  - Lift between the edges reaches 14.5 mm on the right band at u 24.5.
  - Below the tack the bands are flat (lift about 5 mm).
- **Panels free: ✓** Free at the sides, almost no strain.

## 6. Faults, dialogs, errors, uncertainties

**Faults**
- Not settled after 6,000 steps (section 3).
- Front waist and crossing 1.5–1.7 high.
- V too wide.
- Bridging under the bust.
- Bands stand off up to 2.6 cm.
- Side gaps too large; fronts too wide over the bust.
- Hem about 1.2 high.
- Shoulder seam's neck end 0.7 cm too close to centre.
- The pattern points don't reproduce your lengths:
  - Side Front side seam: 12.10 from the points, 12.19 in the draft.
  - Side Front princess and armholes: MD's curves come out longer than the straight-line lengths (22.96 vs 22.86).
  - Square band end against the 14° V: the 0.48 cm shortfall (decision 7).

**Probable cause, not confirmed:** the firm band is 0.8 shorter than the Inner Front V and hardly stretches. It acts as a stay that pulls the V straight over the bust. That would lift the front waist and the crossing, open the V, and pull the front across the crease.

**Dialogs and errors**
- No dialogs appeared.
- My first OBJ export used the wrong option name. It was rejected before writing; I checked that no file existed, then ran it again correctly.
- One arrangement call with offset 110 was silently ignored (see bench notes).
- No timeouts.

**Housekeeping**
- Checkpoints were written by the tool to its own cache, `C:/Users/djgLXXII/AppData/Local/marvelous-designer-mcp/checkpoints`, which is outside the workroom. The settled checkpoint is `9fe6a162d864415c98dc12708c05ab14`.
- The active project is now `dress1.zprj`.

## 7. Bench notes (only what the workshop notes lack or get wrong)

1. **OBJ export field names:** in this version (MD 2025.2.143) the axis flips are `bInvertX/Y/Z`; `bAxisInvertX` is rejected. Working call:
   `export_obj(path, {"bExportGarment":true,"bExportAvatar":false,"bSingleObject":false,"bThin":true,"scale":0.001,"axisX":0,"axisY":1,"axisZ":2,"bInvertX":false,"bInvertY":false,"bInvertZ":false})`.
   To list the valid fields: `dir(ApiTypes.ImportExportOption())`.
2. **CPU check:** `utility_api.GetSimulationQuality()` returns `(0, 0)` and is the read-back for `SetSimulationQuality(0, 0)`.
3. **Arrangement:**
   - An offset above the point's limit (110 on point 60) makes MD silently ignore the whole Position call.
   - On points 43 and 95, a higher X moves the piece toward the wearer's left; X = a and 100 − a mirror.
   - Y on point 76 (Neck_Back) barely moves the piece: 50 → 0 moved it about 11 mm.
4. **Seams:**
   - Outline to internal line: `AddSeamlinePairGroup(pA, lineA, pB, childB, lineB, dirA, dirB)`. The internal line comes from `CreateInternalShapeWithPoints(piece, pts, False)` as child 0.
   - Such seams list with pattern index `None` and `bIsTurned True`; check them from the raw entries.
   - Two seams on one outline edge are accepted.
5. **Export texture coordinates:** they are scaled differently across and along the piece — satin 52.49 / 34.54 mm per unit, Memory 55.46 / 50.12. Drafted point = (u·su + cx, v·sv + cy) with (cx, cy) from `GetPatternPiecePos`.
6. **Fabric stiffness:** readable from the `.fab` inside the `.zfab` zip. Each value is a 4-byte float straight after its key name (`fBuK_v2`, `fBvK_v2`, `fSuK`, `fSvK`, `fLeftShearK_v2`).
7. **Long tool replies:** `create_checkpoint` and `list_sewings` replies can be too long to display. Read the saved reply file inside `execute_python` instead.

The scripts and measurement files are in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom`.