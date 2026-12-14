# Skirt: the machinist's report (run 8)

Returned 2026-12-13 by the blind machinist (high effort, workshop notes version 7) after 26 minutes and 59 tool
calls. It stopped on a fault. Recorded as given.

---

# Pleated leather mini skirt, rev. 2 — fault report

**I stopped on a fault: the pleats do not stay folded.** Every pleat was built, sewn and started on the figure folded the right way. Once the seams had closed, all 18 fold lines opened out flat (the angle at each fold went to 141–177°), and the skirt now stands out from the figure instead of hanging. Before I stopped, the garment was complete, so I let it settle to the 6,000-step limit and measured it as it stands.

The likely cause is the program, not the draft. Every seam this bench makes carries a "fold" setting of 180° (lie flat) at strength 5, which I could read in the seam listing. That pushes every fold-seam open, and no call on this version can change it. Step-by-step runs fit this: at 25 steps every return still faced the right way, and the pleats then opened steadily after the seams had closed. I could not change the setting to prove it. I did not freeze, solidify or reposition anything to hold the pleats shut, since that would be adjusting the garment on the figure.

Saved: `workroom8/skirt1.zprj`. Exported: `workroom8/skirt1-draped.obj` (in metres, no figure, 54 pieces, plus its `.mtl`).

## 1. What I built

**Cloth:** V2_Leather_Full_Grain.zfab, the nearest file to firm smooth leather, coloured dark brown (0.10, 0.07, 0.05). Its own information says 0.5 mm and 300 g/m², thinner than the 1 mm you asked for. The bench has no setter for thickness or weight.

**Mesh:** 6 mm on the faces, 5 mm on all other pieces.

**Checks before sewing:**
- The figure matched the tailor's body measurements: girth 80.2 at 112, 84.6 at 109.5, 97.6 at 101 and 99.6 at 97.
- Every drafted length agreed with his checks within 0.01 cm. Stitched lines are 8.52–9.26 and free lines 11.02–11.23.
- Every line of every piece read back from the program at the drafted length.

| Pieces (54 in all) | Size as built (cm) |
|---|---|
| Faces: C, LP1–8, RP1–8 (17) | 5.04 wide at the top, 6.24 at the release, 6.94 at the hem; 19.5–20.4 long. Corners at the release notch on both edges. |
| Returns: two on C, LR1–8, RR1–8 (18) | Below the release only: 2.5 deep at the release, 3.0 at the hem, 11.0–11.2 long. |
| Underlays: LU1–8, RU1–8 (16) | Same outline as the matching return. |
| D (centre back) | Below the release only: 5.0 wide at the top, 6.0 at the hem, 11.0 long. |
| A1 (front band) | 45.50 × 2.50, with a corner at every 5.056 notch. |
| A2 (back band) | Curve of radius 20.60 / 23.10; lower edge 40.45, top 36.07, ends 2.50; a corner at every notch. |

**Liberties I took:**
- **1 (cut each fold into a seam):** taken.
- **2 (leave out the 1 cm strips above the release):** taken. Each face edge above 101 is sewn straight to the next face. D's 2 cm upper strip also goes, so D starts at the release.
- **3 (band in one layer):** taken. A1 and A2 only, no facings.
- **4 (no zip, hook and bar, stitching lines or allowances):** taken. The zip pleat is made like the others, and A1's 1 cm lap is left off as an allowance.

**Decisions the pattern did not cover:**
- **Returns cut as mirror images.** This is the drafted return turned over, so it can lie behind its face.
- **New top edge on returns and underlays.** With the strips gone, the top runs from the fold at the release out along the step to the seam corner. The 3 mm rounded corner and the hand-tack at the step are not modelled.
- **A2's 2.5 cm underlap left off.** It only exists for the hook and bar. I closed the band by sewing A1's left end to A2's left end at the left P4 fold.

## 2. Seams (88), both sides as built (cm)

Every seam matched my written list on piece, line and direction. The two sides agree within 0.03 cm, except the D seams (0.03) and the band seams (0.01–0.02).

| Seam | Number | Lengths |
|---|---|---|
| Above the release, face to next face (L0–L8 both sides, L8 at centre back) | 17 | 8.52, 8.56, 8.68, 8.87, 9.06, 9.19, 9.24, 9.26, 9.26 / same |
| Fold: face to return (L0–L8 × 2) | 18 | 11.02, 11.06, 11.12, 11.20, 11.23, 11.19, 11.13, 11.08, 11.06 / same |
| Inner fold: return to next underlay (L0–L7 × 2) | 16 | 11.03, 11.07, 11.13, 11.21, 11.24, 11.20, 11.14, 11.09 / same |
| Inner fold: LR8 and RR8 to D | 2 | 11.07 / 11.04 |
| Placement: underlay to face (L0–L7 × 2) | 16 | 11.02 … 11.08 / same |
| Band lower edge to face tops, notch to notch | 17 | A1 5.06 and A2 5.05–5.06 / faces 5.04 |
| Band ends at the left and right P4 folds | 2 | 2.50 / 2.50 |

## 3. How I put it on and settled it

- **Skirt pieces** went on the Leg_Skirt cylinder (point 98), placed round the figure by position.
  - Faces started at offset 50 (C) stepping down to 42 (P8), so each fold edge started outside the next face.
  - Returns sat 4 mm inside their face, underlays 8 mm inside, D at offset 38.
  - Face tops started at 109.5–110.1 cm and hems at 89.2–90.5 cm.
- **Band:** A1 went on point 62 at (50, 24, 42) and A2 on point 45 at (0, 31, 42).
  - A1's bottom edge started at 110.6 cm.
  - A2's middle started at 110.8 cm, with its ends 8 cm higher because of its drafted curve.
- **Check before settling:** no vertex inside the figure, every piece front side out, and every pleat layered face, then return, then underlay, folding toward centre back.
- **Settling:** CPU, figure friction 0.6. After restoring the arranged checkpoint I ran 6,000 steps. The garment did not meet the stop rule: the last run still moved 4.8 mm at the 99th percentile. At the end the front hem was still creeping forward about 4 mm per 400 steps; the band moved less than 1 mm.

## 4. What it measures on the figure

**Band (top / bottom edge, cm):**
- Centre front: 109.1 / 106.6
- Right side: 111.5 / 109.1
- Left side: 111.4 / 109.0
- Centre back: 111.6 / 109.3

The band is stretched 2.5% (A1) and 3.1% (A2) along its length, up to 5.6% in places.

**Hem (cm):** front 114.7 (turned up above the band), left side 104.1, right side 101.8, back 91.3. The hem is not level anywhere: face centres range from 92.8 to 114.7, and D's hem is at 88.7.

**Girth, taped level:** 171.4 cm at 101 (drafted 106.0). There is no hem girth at 90, because almost all the hem now hangs above 90.

**Air between skirt and body (cm):**

| Height | Front | Sides | Back |
|---|---|---|---|
| 109.5 | 3.7 | 0.3 | 0.5 |
| 108 | 0.6 | 0.0–0.1 | 0.3 |
| 106 | 1.1 | touching | 0.0 |
| 104 | 2.5 | 0.6–0.9 | 0.1 |
| 101 | no cloth (turned up) | 3.0 (right) | 0.3 |
| 90 | no cloth | no cloth | 5.6 |

**Where it strains, gapes, sags or stands away:**
- **Front band:** tipped down about 2.5 cm below the drafted line.
- **Upper skirt at the sides and back:** sits on the body.
- **Below about 104:** the opened pleats turn the skirt into a wide stiff flare. The sides stand out to 32 cm from the centre, and the front panels have flipped up and outward.
- **Front faces:** distorted by ±7–13% where they twist.

## 5. The pleats

**All 18 fold lines are open, none pressed.**

How I checked: I located points on the draped cloth at 20%, 50% and 80% down each fold line, using the drafted coordinates (each snapped within 3 mm). At each I measured:
- the gap from the fold edge to the next panel's placement line: 23–70 mm, where a closed pleat would be near 0;
- the angle at the fold between the face and the return: 141–177°, where folded would be near 0°;
- which way the return runs from the fold: toward centre back (unfolded) at 53 of the 54 sample points, instead of toward centre front behind the face.

Before settling, the same kind of test passed on every pleat: face outside, return and underlay behind it, fold edge toward centre back.

## 6. The tailor's predictions in "How it sits"

| Prediction | Result |
|---|---|
| Band top at 112, under 1 mm off the body | **Failed.** 109.1–111.6, tipped down at the front |
| Band bottom at 109.5 rests on the body | **Failed.** 106.6 at the front, 109.0–109.3 elsewhere |
| Side and back air 0.15–0.65 from 108 down to 104 | **Roughly held:** 0–0.9 |
| Front air 0.5 / 1.3 / 2.1 at 108 / 106 / 104 | **Roughly held:** 0.6 / 1.1 / 2.5 |
| Girth 106.0 at the release, 118.0 at the hem; level hem at 90 | **Failed** (the pleats opened) |

The figure's 3 mm collision skin adds about 1.9 cm to its girth. That alone makes the single-layer band (81.6 cm round its top edge) tight at 112.

## 7. Errors and unsure points

- **Restore reported FAILED.** It had in fact loaded correctly (the geometry was identical). Afterwards the quality setting was back on GPU and the leather had become fabric 0; I set CPU again.
- **One of my analysis scripts failed** after a simulation run, on my own indexing bug. I did not re-run the simulation; I worked from the file it had exported.
- **No pop-up dialogs appeared.**
- **Unsure:** that the fold setting is the cause (strongly suggested by the step-by-step runs, not proven), and the settled shape, since the garment had not met the stop rule.

## 8. Bench notes for the next machinist

- **Arranging:** the 2D layout position (`SetPatternPiecePos`) is ignored. X is a whole-number percentage of the way round a body-wide cylinder: 50 is the front, 25 the wearer's left, 0 and 100 the back. An X outside 0–100 or a Y above 100 is silently reset to the default (X 50, Y 80).
- **Points 95–100 (Leg_Skirt_\*):** all one cylinder. Its centre is at z = +17.5 mm, half-widths 126 + 2·offset (sideways) and 84.5 + 2·offset (front to back) in mm. The piece's box centre lands at about 105 + 9.45·Y mm, so the highest it reaches is about 1,050 mm.
- **Points 45 and 62 (waist):** one shared cylinder, narrow at the sides (±89 mm at offset 0). Box centre height is about 984 + 5.48·Y mm.
- **2D y points up.** Enter a tailor's downward y as −10·y mm.
- **V2_Leather_Full_Grain** exports its texture coordinates in plain millimetres (scale 1.000), not scaled as note 5A says.
- **Every seam from `AddSeamlinePairGroup`** gets FoldData angle 180, strength 5 (visible in `list_sewings`). There is no setter, so a fold made as a seam opens out flat. Pleats cannot be held on this bench.
- **Deleting a piece** is `pattern_api.DeletePatternPiece(i)`.
- **Long replies:** `list_sewings` and `create_checkpoint` replies are too long to display. Read the saved reply file with `json.load` inside `execute_python`.