# Dress 5: report from the bench (Marvelous Designer 2025.2)

The dress is made up as drafted, put on the figure and sashed, and is saved and exported:
- `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom5/dress5.zprj`
- `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom5/dress5-draped.obj`: 14 pieces, no figure, no sash, in metres.
- `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom5/sash5.obj`: the sash alone, in metres.

Both exports were read back. Their point counts (27,720 and 2,543) and bounding boxes match the final scene exactly.

**There are faults, below in section 6:**
- **Not settled:** the dress did not meet the stop rule by 6,000 steps.
- **Sash put on differently:** the sash could not be put on as written without cutting through the dress, so I put it on another way.
- **It doesn't sit as the pattern says** on several lines. I adjusted nothing on the figure.

## 1. What I built
All sizes are in cm, read back from the program. Every length in the tailor's check matched my paper walk within 0.01–0.03, apart from two:
- the neck band curves, which needed extra points on the circle;
- the sash ends, which are 11.535 as the coordinates draw them, not 11.5.

**Cloth:**
- Dress and panels: V2_Woven_Satin_1.zfab, red (its own information says 100% polyester, 140 g/m², 0.5 mm).
- Bands and neck band: V2_Woven_Memory_1.zfab, white.
- Sash: a second copy of V2_Woven_Memory_1, black (polyester, 104 g/m²). I found no firmer file I could confirm.
- Mesh fineness: 8 mm on most pieces, 6 on the Side Fronts, 5 on the bands and neck band, 8 on the sash.

**Pieces as built:**

| Piece | Sizes as built |
|---|---|
| Inner Front L/R | V edge 24.21; princess 23.37; waist 1.34 + 4.89 = 6.23 |
| Side Front L/R | princess 23.37; armhole 24.94; side 12.23; shoulder 5.29; V edge 19.70; waist 1.00 + 19.09 + 1.00 = 21.08 |
| Back L/R | CB 33.70; neck 10.03; shoulder 5.90; armhole 25.11; side 12.21; dart legs 14.32 each; waist 5.25 + 8.68 either side of the dart |
| Upper band L/R | seam edge 19.69; finished edge 21.23; J end 2.02 |
| Lower band L/R | seam edge 24.21; finished edge 24.68; J end 2.01; waist end 0.36 + 0.36 + 1.34 |
| Neck band | top 16.64; seam 10.02 / 10.03; ends 2.01 |
| Front panel (one piece, cut on the fold) | top 2 × 19.99; sides 64.49; hem 57.31 |
| Back panel L/R | CB 65.30; side 65.09; hem 28.92; top 5.25 + 8.68 |
| Sash | 74.3 / 76.1, ends 11.535 |

**My decisions:**
- **Back and back panel are built as the wearer's right halves, with mirrored copies for the left.** As drafted (side at +x, seen from outside) they are the wearer's right. Your labelling looked inconsistent to me.
- **Side Front princess:** every height mark is a corner. I added match points a–g on the Inner Front's straight princess edge, placed by the Side Front segment lengths.
- **Gathers:** corners G1 and G2 on the Side Front waist, 1.0 from each end. Front panel corners at 0.36, 1.70, 6.59, 7.59, 18.99 and 19.99 from CF.
- **Crossover by overlap:**
  - Each lower band's waist end is split at CF and 0.36 past it, giving 0.36 + 0.36 + 1.34.
  - The band's own 0.36 goes to its own side of the panel centre; the other 0.36 to the other side, layered.
  - The 1.34 goes to the opposite Inner Front's waist (a new corner Wm 1.34 from the V end), layered with the panel. Panel corner at 1.70.
- **Left band's finished edge:**
  - It has corners at the crossing (CR) and at X (-7.553, 2.954).
  - It is sewn to internal lines on the right lower band (CR to Xp, 4.31 to 4.31) and on the right Inner Front (Xp to Wm, 3.04 onto 2.97).
  - Those lines are placed at the mirror of the left edge across the CF line.
  - The crossing tack is the start of these seams.
- **Back panel hem:** a smooth curve through your three points, square at CB.
- **Layers:**
  - Bands are single layer at finished width.
  - Left lower band on layer 1; sash on layer 2.
  - Layer-based collision is on and left on in the saved file.

## 2. Seams (81 sewing groups, all checked for corner pairing and direction)

| Seam | Side A | Side B |
|---|---|---|
| Princess (each segment) | matched within 0.01 | |
| Side seams | 12.23 | 12.21 |
| Shoulders (back eased) | 5.29 | 5.90 |
| Darts | 14.32 | 14.32 |
| CB bodice | 33.70 | 33.70 |
| Upper band / Side Front V | 19.70 | 19.69 |
| Lower band / Inner Front V | 24.21 | 24.21 |
| J ends | 2.02 | 2.01 |
| Neck band to Backs | 10.02 / 10.03 | 10.03 |
| Neck band ends | 2.01 | 2.09 |
| Panel to Inner Front waist | 1.34 + 4.89 | 1.34 + 4.89 |
| Back panel to Back | 5.25 + 8.68 | 5.25 + 8.68 |
| CB panels | 65.30 | 65.30 |
| Sash ends | 11.535 | 11.535 |

- **Gathers:** the 19.09 between the marks is one line, sewn to the panel's 11.40 line, so the program spreads it evenly along the seam. The 1.00 flat ends go to the panel's 1.00 segments.
- **As worn,** the gathered edge runs 13.4 along an 11.4–11.6 chord.

## 3. Putting it on and settling
- **Arrangement:** all orientation 180, Curved. Hems started at 59.8 (front panel corner) and 57.4–60.9 (back panels). No point was inside the figure.

  | Piece | Point | X | Y | Offset |
  |---|---|---|---|---|
  | Inner Fronts | 60 | 47 / 53 | 65 | 60 / 50 |
  | Lower bands | 60 | 48 / 52 | 65 | 65 / 50 |
  | Side Fronts | 60 | 37 / 63 | 78 | 55 / 50 |
  | Upper bands | 60 | 40 / 60 | 98 | 60 / 50 |
  | Backs | 43 | 8 / 92 | 77 | 50 |
  | Front panel | 98 | 50 | 86 | 50 |
  | Back panels | 95 | 11 / 89 | 85 | 50 |
  | Neck band | 77 | 50 | 50 | 70 |

- **Simulation:** figure friction 0.6, CPU (0,0) throughout.
- **Neck band:** added at step 600, once the shoulders had stopped.
- **Sash:** put on at step 1,000.
  - Placed on point 62 at Y 47, which gives edges at 118.5–130, with the ends apart at CB (X 50, offset 38). Ends sewn together.
  - **I froze all 14 dress pieces for the 40 steps the sash took to close, then unfroze them** (see fault F2).
  - Then settled to 6,000 steps in total.

## 4. Measured on the figure
"Air" means distance beyond the 0.45 resting gap.

**Panels off the figure:**
- First number: how far the panel's centre line stands in front of (or behind) the figure's most forward (or rearmost) point at that height.
- Second number, in brackets: straight-line distance to the nearest surface.

| Height | Front | Back |
|---|---|---|
| 113 | 1.0 (1.0) | 0.5 |
| 101 | 4.2 (5.0) | 0.2 (2.5) |
| 97 | 4.2 (8.0) | 0.5 (3.0) |
| 80 | 5.2 (9.2) | 3.4 (7.2) |
| Hem | 8.5 (11.0) | 4.7 (7.6) |

**Seat at 101:** the back panels lie on each buttock from about 4 to 15 cm out from CB, two touching strips about 11 wide. They bridge the cleft 2.4 off at CB. The folds at the outer edges stand 1.0–1.4 off.

**Hem height** (expected 61.0 everywhere):
- CF 61.42.
- Front panel corners 60.25 (left) and 60.39 (right).
- CB 59.06.
- Back panel corners 59.69 (left) and 59.85 (right).

**Blousing over the sash's upper edge** (cloth outside the edge, measured 10 mm and 20 mm above it):

| Where | 10 mm above | 20 mm above |
|---|---|---|
| Front | -0.04 | +0.15 |
| Sides | -0.04 to -0.2 | -0.05 |
| Back | -0.06 | +0.23 |
| Over the gathers (45° either side of front) | +0.5 to +0.6 | +1.0 to +1.1 |

- Negative means the cloth is still inside the edge.
- No cloth hangs over the edge anywhere: 0 dress points lie outside the sash at any run. The extra over the gathers is fullness rising, not a blouse.

**Where the sash ended up:**
- Lower / upper edge: front 115.1 / 126.5; sides 116.7 / 127.9; CB 117.7 / 128.4.
- So it slid down, most at the front (3.4 cm).
- Edges as worn: top 78.2 (drafted 76.1), bottom 77.5 (drafted 74.3). The sash is stretched round the dress.

**Below the bust at 133:** the cloth bridges the hollow. No cloth touches between ±2 and ±8 cm from CF; it stands 2.0–2.7 in front of the figure (air 1.6–2.2). Before the sash, at step 1,000, it stood 2.5–2.8. At CF there is no cloth at 133, because the V opens above the crossing.

**Over the bust at 137.6:** the fronts lie on the figure from ±6 to ±12 cm (air 0.0–0.1), and are 0.26 off at the band edge.

**Front armhole, 133–140:**
- Lowest point 134.38 (left) and 134.6 (right).
- From there to 140 the edge stands out from the side of the body, with 1.6–2.5 cm of air on the left and 2.0–2.8 on the right. It is least at about 136 and most at the underarm and at 140.
- It is a smooth stand-off (a gape), with no ridge or fold: the sharpest bend in that area is 14° for 99 in 100 points and 35° at most.
- The back armhole is the same up to 138 and lies on the figure from about 145.

**Gathers:**
- Under the sash at 125 the Side Front carries 21.4 cm of cloth across about 15 cm, in 7–12 tight folds about 0.6 deep. They are pressed knife-sharp just above the seam: 107–127° bends at 123.9–125.0. They are covered by the sash.
- Above the sash the fullness softens towards the bust: 6–7 folds at 129, 4–6 at 131, 3–5 at 133, 2 at 135.

**Where it sits:**

| Line | Measured | Pattern says |
|---|---|---|
| Waist seam, back and side | 123.0–123.3 | 123 |
| Waist seam, front | 123.2–124.2 (CF 123.76) | 123 |
| Crossing | 130.85 (130.68 before the sash) | 129.5 |
| Shoulder seam, from centre | 7.7 to 12.8, lying on top of the shoulder | 9 to 14 |
| Armhole lowest point | 134.38 / 134.6 | 134.65 |
| Back neck seam at CB | 156.72 (neck band top edge 158.5) | 158 |

**Bands:**
- Upper bands lie flat. Their only creases are 32–42° at the shoulder end. The finished edge has a median air of 0.5–0.6 cm, at most 1.7 near the neck.
- Lower bands lie flat along the V, except for a 50° crease at the crossing tack and a 51° crease where the left band folds into the waist seam. Above the crossing the finished edges stand 0.7–0.9 off (up to 2.0), bridging between the breasts.
- The neck band has a small buckle near CB and at its shoulder ends (up to 49°). The back bodice ripples just below the neck seam (55–59°).

**Other strain, folds and stand-off:**
- The Inner Fronts crease at 50–67° at 124.5–125, under the sash where the waist room is drawn in. Above the sash they are flat.

**Stretch:**
- On average 1.2% or less everywhere.
- Most stretched: the Inner Fronts lengthwise (3.7% / 3.1% at the 95th percentile) and the lower bands (3.5%), then Side Fronts 2.4–2.7%, Back 2.5%, sash 3.0% across. Panels 1.1% or less.
- Single-triangle peaks of 10–24% sit only at seam corners: the panel top at 7.59, the Back's shoulder/armhole corner, the back panel's top side corner, and the sash's sewn ends.

## 5. How it is expected to sit: did it hold?

| Expectation | Result |
|---|---|
| Fronts lie on the figure across the bust | **Held** |
| Cloth bridges the hollow at 133 with none in it | **Held**, but 2.0–2.7 off rather than 2.5–3 |
| Table, dress girth 135 / 133 / 130 (expected 91.8 / 89.2 / 86.3) | 93.2 / 88.6 / **81.1** (before the sash: 92.8 / 88.7 / 82.8). Over the figure 8.2 / 12.8 / 11.5, against 6.8 / 13.4 / 16.7. **Not held at 130.** |
| Soft gathered fullness rising from the sash to the bust; Inner Fronts and bands flat | **Held** |
| Armhole edges lie on the figure's sides | **Not held:** 1.6–2.8 cm of air |
| Blouses slightly over the sash, fullest over the gathers | **Not held:** fullest over the gathers, but nothing hangs over the edge |
| Waist room and gathers drawn in out of sight under the sash | **Held** |
| Panels front 6 / 9 / 15 at 97 / 80 / hem | **Not held:** 4.2 / 5.2 / 8.5 |
| Panels back 2 / 9 / 15 | **Not held:** 0.5 / 3.4 / 4.7 |
| Back panel rests on the seat over a strip about 8 wide, folds 2–5 off | **Not held:** two strips about 11 wide either side of the cleft; folds 1.0–1.4 off |
| Front clears the tummy by about 2 at 113 | **Not held:** 1.0 |
| Side gaps 4 / 8 / 17 / 20 at 116 / 110 / 101 / 97 | **Not held:** 3.0 / 5.4 / 9.2 / 9.0, the same on both sides |
| Where-it-sits heights | Back waist **held**. Armhole low point **held** to 0.3. Front waist up to 1.2 high. Crossing 1.35 high and **4.3 above the sash's upper edge, not just under it**. Shoulder seam 1.3 towards the neck. Back neck 1.3 low. Hem 0.6–1.9 low (CB worst); only CF is close, at 61.4. |

## 6. Faults, dialogs, uncertainties
- **F1, not settled.** At 6,000 steps the rule was not met.
  - Only 33.6% of points moved less than 0.05 mm per run, against the 99% required. The typical point still moved about 0.07 mm per run.
  - Named points still moving per run: front hem at CF 0.42–0.51 mm, front panel corner 0.3, crossing 0.17, sash top 0.22. Everything else was 0.14 or less; heights were steady to about 0.1 mm.
  - Fastest: the back bodice under the sash, 1.5–2 cm from CB at 125.8–128. It moved 0.9, then 2.1, then 2.7 mm per run, so it was **speeding up**.
  - A checkpoint at this state is `cc4254756ce14aad9d3d11d51e96f09e`.
- **F2, sash not put on as written.** Wrapped at 118.5–130 and sewn, the stiff sash snapped shut in under 10 steps and its ends swung through the back of the dress (2.6–2.8 cm through at CB).
  - I tried 8 ways: different offsets, layer-based collision, 125–136% shrinkage, the stable quality setting, and another point. Each restarted from the same 1,000-step checkpoint.
  - What worked: freezing the whole dress while the sash closed (40 steps), then releasing it. After that, no dress point was outside the sash at any run.
  - So the sash closed round a still dress, and the dress responded only once released. That is not quite "draws in as it closes". Please judge whether it is acceptable.
- **F3, sash slid down.** It ended 3.4 cm low at the front, so the crossing shows above it.
- **F4, sits wrong on the lines marked "Not held"** in section 5. As the rule requires, I adjusted nothing.
- **Dialogs and errors:** I saw no dialogs. Every `restore_checkpoint` reported FAILED but loaded correctly.
- **Uncertain:**
  - The Back's left/right labelling.
  - How "off the figure" for the panels is meant: I gave both readings.
  - Whether Memory is firm enough for the sash.
  - The fold counts and "smooth width" in the gathers are approximate.

## 7. Bench notes (new or corrected)
- **Texture scale is not the same across and down** for these fabric files. Measure width and height separately:
  - V2_Woven_Satin_1: 52.49 mm per unit across (u), 34.54 down (v).
  - V2_Woven_Memory_1: 55.46 across, 50.12 down.
  - Drafted point = (u − u_centre) × su + box centre x; same with v and sv for y.
- **After `restore_checkpoint`,** fabrics not assigned to any piece are dropped entirely, not just renumbered. A spare coloured copy must be loaded again with `fabric_api.AddFabric(path)`. Quality comes back as (0,1).
- **A line can carry two seams:** `AddSeamlinePairGroup(pA, lineA, pB, lineB, dirA, dirB)` returns True for the second one and the layered seam holds.
- **Sewing to a line drawn inside a piece:**
  - `pattern_api.CreateInternalShapeWithPoints(piece, pts, False)` makes an open line; it returned child 0.
  - Then `AddSeamlinePairGroup(pA, lineA, pB, childB, lineB, dirA, dirB)`.
- **A stiff closed band such as a sash** snaps shut within 10 steps on any quality setting and passes through the garment:
  - `SetPatternLayer` with `SetSimulationLayerBasedCollisionDetection(True)` does not stop it.
  - `SetWidthShrinkagePercentage` only scales the piece about its own centre; the arrangement ignores it.
  - What worked: `pattern_api.SetPatternFreeze(i, True)` on every garment piece, `Simulate(40)`, then `SetPatternFreeze(i, False)`.
- **Point 60 is on the same waist cylinder as 45 and 62.** Y 47 puts a piece's centre at 124.2. On 60, about 11.7 mm per X unit near the front at offset 50. On skirt point 98, about 13 mm per X unit.
- **Exporting without one piece:** `pattern_api.SetPatternHide3D(i, True)` with `op.bIncludeHiddenObject = False` in `export_api.ExportOBJ(path, op)`. Unhide afterwards. Checked by object list and point counts.
- **`bench_kit.load_obj` returns (V, F, groups).** The figure file is in metres, so use `load_obj(path, 1000.0)` to compare it with a millimetre export.
- **The stop rule:** with this sash on, the typical point still moved about 0.07 mm per run at 6,000 steps. Expect a sashed garment not to meet the rule.

All measurement scripts and results (`meas.py`, `meas_6000_*.json`, `meas_1000_cmp.json`, `simstate.json`, `probe/`) are in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom5`.