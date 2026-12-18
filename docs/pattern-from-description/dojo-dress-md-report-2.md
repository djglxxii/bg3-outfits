# Kimono-style dress: the machinist's report, run 2

Returned 2026-12-16 by a fresh blind machinist after `dojo-dress-md-job-2.md`: 29.5 minutes, 83 tool calls. Recorded as given. Files kept in the session scratchpad workroom2 (dress2.zprj, dress2-draped.obj).

---

I've made up the dress as drafted and settled it on the figure; nothing on the garment was changed to make it sit better. It does not sit as the pattern says. The crossing is 1.95 cm high, the waist seam is not level, the hem is off at CF and at all four panel corners, the V is about twice as wide as drafted, the cloth stands off the under-bust crease, and the band edges stand away from the body.

**Files** (all in C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom2/):
- dress2.zprj, saved and checked.
- dress2-draped.obj with dress2-draped.mtl: garment only, no figure, in metres. It has 14 objects and 21,173 vertices, spanning 0.609 to 1.576 m in height.

Measurements are in cm and heights are from the floor. The figure carries a 3 mm skin offset, so cloth resting on it reads about 0.45 cm off the surface. Where I give "net" values, that 0.45 has been taken off.

---

## 1. What was built

**Cloth**
- Dress and panels: **V2_Woven_Satin_1.zfab**, the nearest woven satin (polyester, 140 g/m², 0.5 mm).
- Collar bands and neckband: **V2_Woven_Memory_1.zfab**, set to white (104 g/m²).

**Pieces** (14; flat size as built, width × height)

| Piece | Size | Lines as built |
|---|---|---|
| Inner Front L/R | 6.23 × 22.86 | waist 1.34 + 4.89, princess 22.86, V 23.72 |
| Side Front L/R | 18.98 × 36.84 | waist 12.69, side 12.12, armhole 25.97, shoulder 5.29, V 19.70, princess 22.96 |
| Back L/R | 21.60 × 36.83 | waist 4.50 + 7.22, darts 14.39 ×2, side 12.21, armhole 24.78, shoulder 5.90, neck 10.03, CB 33.70 |
| Upper Band L/R | 12.66 × 17.93 | 2.09, finished edge 21.23, 2.02, seam 19.70 |
| Lower Band L/R | 8.29 × 23.32 | 2.01, finished edge 16.83 + 4.31 + 3.05, waist end 1.34 + 0.72, seam 23.72 |
| Front Panel (one piece, on fold) | 38.56 × 61.69 | top 12.69 / 4.89 / 1.34 / 0.72 / 1.34 / 4.89 / 12.69, sides 61.70, hem 36.01 |
| Back Panel L/R | 19.15 × 64.20 | 7.22, 4.50, CB 18.04 + 45.60 + 0.60 left open, hem 19.16, side 64.50 |
| Neckband | 17.70 × 5.34 | seam 10.03 + 10.03, ends 2.00, top 16.63 |

**Decisions the pattern did not specify**
1. **Back and Back Panel halves:** I took the drafted halves as the wearer's right and mirrored them for the left. The fronts were mirrored the same way.
2. **Front Panel hem:** a cubic curve through the stated CF and corner heights, square at both ends.
3. **Back Panel hem:** a smooth S-shaped curve from CB −64.2 to the side −63.64.
4. **Back Panel CB curve:** x = ((y+18)/18)².
5. **Back Panel side corner:** placed at (19.15, −23.6) so the side keeps its stated 64.50.
6. **Back Panel CB opening:** a corner at (0, −63.6), so the CB is sewn only down to −63.6 as the seam list says. That leaves 0.6 open at the hem.
7. **Neckband:** the arcs were resampled to exact radii.
8. **Match points added as corners:**
   - Inner Front waist at 1.34;
   - band waist ends at 0.72;
   - Front Panel at ±1.70;
   - the crossing point X and point P on the lower bands, with P on the curve.
9. **Crossover topstitch:** sewn on two internal lines, on the right lower band and the right inner front. Each is the left band's edge reflected about CF, through the crossing point and waist CF at −6.59. One end was snapped 0.7 mm to land on the waist point.
10. **Waist seams:** where the Front Panel meets both a bodice piece and a band, the seam was sewn as a three-layer seam.
11. **Bands:** a single layer. Mesh is 5 mm on the bands and neckband, 8 mm elsewhere.

**Pattern discrepancy:** the Side Front side seam walks 12.10 through its listed points (12.12 as built), not the stated 12.19. Its partner, the back, is 12.21 and was eased onto it.

## 2. Seams as built (side A / side B)

All 37 seams sewed with no error, and the sewing list matched my plan. The two internal-line seams are flagged "turned".

| Seam | Lengths |
|---|---|
| Princess (both sides) | 22.86 / 22.96 (0.1 ease) |
| Side seams | 12.12 / 12.21 |
| Shoulder | 5.29 / 5.90 |
| Darts | 14.39 / 14.39 |
| Back CB | 33.70 / 33.70 |
| Upper band to Side Front V | 19.70 / 19.70 |
| Lower band to Inner Front V | 23.72 / 23.72 |
| Band ends at J | 2.02 / 2.01 |
| Crossover topstitch | 4.31 / 4.31 and 3.05 / 2.98 |
| Front Panel to Side Front | 12.69 / 12.69 |
| Front Panel to Inner Front | 4.89 / 4.89 and 1.34 / 1.34 |
| Front Panel to other band | 1.34 / 1.34 |
| Front Panel centre to each band | 0.72 / 0.72 |
| Back Panel to Back | 7.22 / 7.22 and 4.50 / 4.50 |
| Back Panel CB | 18.04 / 18.04 and 45.60 / 45.60 |
| Neckband to back neck | 10.03 / 10.03 ×2 |
| Neckband end to upper band shoulder end | 2.00 / 2.09 ×2 |

## 3. How it was put on and how long it settled

**Setup**
- The figure was imported from fitting-figure.obj in mm. Its girths match your figure column exactly.
- Simulation was on CPU, normal quality (it started on GPU).
- I raised the figure's kinetic friction from 0.05 to 0.6. That is a figure setting, not a change to the garment, but you should know about it.

**Arrangement** (arrangement point, X, Y, offset; every piece Curved, orientation 180)

| Pieces | Settings |
|---|---|
| Side Front L/R | 60, X 37/63, Y 78, offset 45 |
| Upper Band L/R | 60, X 41/59, Y 98, offset 47 |
| Right Inner Front | 60, X 54, Y 65, offset 50 |
| Right Lower Band | 60, X 53, Y 65, offset 55 |
| Left Inner Front | 60, X 46, Y 65, offset 60 |
| Left Lower Band | 60, X 47, Y 65, offset 65 (left laid over right) |
| Back R/L | 43, X 90/10, Y 78, offset 60 |
| Front Panel | 98, X 50, Y 86, offset 50 |
| Back Panel R/L | 95, X 92/8, Y 85, offset 50 |
| Neckband | 77, X 50, Y 0, offset 70 |

No vertex started inside the figure, and every piece started right side out.

**Settling**
- The body pieces ran 1,400 steps first, then the neckband was added and closed within 400 steps. The total was **6,000 steps**.
- **It never fully settled.** The last 400-step runs still moved: median about 0.2 mm, 99th percentile 0.7 to 1.0 mm.
- It is still creeping slowly upward:

| Point | Rate per 400 steps |
|---|---|
| Waist CB | about +0.5 mm |
| Waist CF | about +0.1 to 0.2 mm |
| Hems | about +0.2 to 0.3 mm |
| Crossing | about +0.2 mm |

## 4. What is seen, measured

**Where it sits**

| Target | Measured | Held? |
|---|---|---|
| Waist seam 123 all round | CF 124.27, princess 124.1, sides 122.66 / 122.59, back 122.86 to 123.03 | No: the front is 1.3 high and the seam is not level (spread 1.7) |
| Crossing at CF 129.5 | 131.45 | No: 1.95 high |
| Shoulder seam 9 to 14 out, on top of the shoulder | neck end 8.58 / 8.65, armhole end 13.48 / 13.51; lies on the shoulder ridge | Nearly: the neck end is 0.4 inside the 9 |
| Armhole lowest point 135 | 134.72 L / 134.60 R | Yes, within 0.4 |
| Back neck 158 | seam at CB 155.75; neckband top 157.54 at CB, 157.3 at the ends | No, if 158 means the neck seam (2.25 low) |

The front rides up 0.5 to 1.2. The princess marks for 127, 130 and 133 sit at 128.0, 131.2 and 133.8.

**Girth and air**

The "Dress" girth is a raw hull girth minus 2.83, which is my estimate of the skin effect. The difference column is that girth against your Dress column. Air is net, as front / sides / back.

| Height | Figure | Your Dress | Dress measured | Difference | Your air | Air measured |
|---|---|---|---|---|---|---|
| 135 | 85.0 | 86.2 | 87.1 | +0.9 | 0.2 | 0.32 / 0.76 / 0.38 |
| 134 | 81.2 | 82.3 | 82.6 | +0.3 | 0.2 | 0.56 / 0.27 / 0.38 |
| 133 | 75.8 | 76.8 | 77.9 | +1.1 | 0.05 crease | 0.95 / 0.10 / 0.38 |
| 132 | 72.9 | 73.8 | 74.4 | +0.6 | 0.05 | 0.55 / 0.04 / 0.33 |
| 131 | 71.3 | 72.1 | 71.8 | −0.3 | 0.05 | 0.22 / 0.02 / 0.28 |
| 130 | 69.6 | 70.4 | 69.7 | −0.7 | 0.1 | 0.07 / 0.02 / 0.26 |
| 127 | 64.9 | 66.4 | 64.9 | −1.5 | 0.25 | 0.03 / 0.01 / 0.20 |
| 125 | 61.9 | 63.5 | 62.1 | −1.4 | 0.25 | 0.03 / 0.04 / 0.17 |
| 123 | 61.4 | 62.0 | 61.5 | −0.5 | 0.1 | 0.11 / 0.02 / 0.11 |

- Between 123 and 130 the dress is skin-tight, with less ease than your table.
- The most air at the back is about 1.05 at CB at 123, in the spine hollow, and about 0.7 at 135 near the shoulder blade. These come from a nearest-vertex check, so they are upper bounds.

**Bands** (net distance off the figure, worst point)

They do **not** lie flat along the V. They have no roll and no fold, but the finished edge stands away more than the seam edge, so each band tilts out from its seam.

| Band | Seam edge, worst | Finished edge, worst |
|---|---|---|
| Upper bands | 1.12 at 145 | 1.76 at 145.9 (left), 1.46 (right) |
| Lower bands | 1.04 at J (143.9) | 1.64 / 1.71 at 133.7, under the bust; about 1.5 from 141 to 144 |
| Neckband | 0.07 to 0.5 across the back | top edge on the neck across the back, 0.94 off at the ends |

- Elsewhere the seam edges are 0.0 to 0.7 off.
- In the crossover, the left lower band lies over the right: 0 to 0.2 mm in front of the under-layer, and at most 3.2 mm from it, at 129.2.

**Hem**

| Point | Measured | Target | Held? |
|---|---|---|---|
| CF | 62.61 | 61.0 to 61.2 | No: 1.4 high |
| CB | 61.01 | 61.0 to 61.4 | Yes |
| Front Panel corners | 62.38 L / 62.30 R | about 61.3 to 61.7 | No: 0.6 to 0.7 high |
| Back Panel corners | 60.93 R / 60.98 L | about 61.3 to 61.7 | No: 0.3 to 0.4 low |

**Under the bust, 130 to 135**
- No fold, roll or buckle.
- The cloth bridges straight down from the lower curve of the bust and stands off the crease. The gap is 1.3 to 1.5 at 132 to 132.5, at the princess and Side Front, and up to 1.8 to 2.2 at 133 to 134, at the bands and Inner Front.
- **Strain:**
  - Side Front: about 1.5 to 1.8% under the bust, 3.0% warp over the bust, 3.4% weft at the waist.
  - Lower Inner Front: 4.9% weft.
  - Back: 0.9 / 1.7%.
  - Panels: about 0.1 to 0.2%.
- No sag. The panels hang free.
- I did **not** measure armhole gape.

## 5. Table and description lines

- **Girth table:**
  - held within 0.3 at 134 and 131;
  - looser than the table at 135, 133 and 132, by 0.6 to 1.1;
  - tighter at 130, 127, 125 and 123, by 0.5 to 1.5.
- **Air:**
  - front air at 133 and 132 does not hold (0.95 / 0.55 against 0.05), because of the bridge;
  - at 127 and 125 the dress is tighter than the table's 0.25;
  - the back roughly holds;
  - the sides hold, apart from 0.76 at 135.
- **Fronts reach 0.3 to 0.5 further than the figure from the V to the armhole:** not confirmed.
  - I measured +1.2 at 137.6, +1.5 to 1.7 at 140 and +2.7 at 142.
  - My figure arcs (16.8 / 11.7 / 8.5) do not match yours (17.25 / 14.6 / 11.25), so my method differs from yours. Treat this line as uncertain.
- **Back halves 0.4 bigger than the figure:** uncertain. I got −0.2 to +1.4, depending on where each end is placed on the figure.
- **V 5.5 between the bands' outer edges at 140:** does not hold. It is 10.55 straight across, 13.6 along the figure.
- **Side gap between panels:** holds.
  - 5.04 / 5.09 at 116;
  - 8.22 / 8.33 at 110;
  - 13.94 / 14.33 at 101;
  - 15.45 / 15.54 at 97.
- **Close and smooth from bust to waist, no fold or roll:** partly. It is smooth with no fold, but it bridges the crease at 132 to 134.
- **Bands flat along the V:** does not hold. The finished edges stand away by up to about 1.7.
- **Panels hanging straight and free:** holds for the hang, but the hem heights fail as listed in section 4.

## 6. Faults, dialogs, errors, uncertainties

**Faults (nothing was adjusted to correct them)**
- crossing 1.95 high;
- waist seam not level, front up to 1.3 high;
- V about twice the drafted width;
- cloth bridging under the bust;
- band edges standing away;
- hem off at CF and at all four panel corners;
- back neck seam 2.25 below 158;
- less ease than the table at 125 and 127;
- the Side Front side seam stated 12.19 but walking 12.10;
- about 0.1 ease on the princess;
- the not-quite-settled creep.

**Dialogs, errors, timeouts**
- No dialogs and no timeouts.
- My first export attempt was rejected before anything was written: `bThick` is not an export option field. It worked without it.
- Two of my measuring scripts errored; I fixed them and ran them again. Neither changed the scene.

**Uncertainties**
- The 2.83 skin correction is an estimate (2π × 0.45).
- The width lines depend on how each end is placed on the figure.
- Armhole gape was not measured.

**Workroom rule:** section 5B was left alone apart from its dart lines. No fold settings were used and `ImportPatternJSON` was never called.

## 7. Bench notes

- **Simulation quality:** `utility_api.SetSimulationQuality(0,0)` sets CPU. The scene started on GPU (0,1).
- **Arrangement, points 60 and 43:**
  - X is a percentage of a full turn: angle = (50 − X) × 3.6°, with X below 50 toward the wearer's left and 0 or 100 at the back.
  - Radius = 90 + 2 × offset mm.
  - Centre height = 1261 + 5.5 × (Y − 50) mm.
- **Arrangement, points 98 and 95:** centre height = 105 + 9.45 × Y mm.
- **Arrangement, point 77 (neck collar):** X = 0 is the front and X = 50 the back. Y barely moves it: Y = 0 put the CB corner at 157.7, Y = 60 at 159.4.
- **Seams on internal lines:**
  - `CreateInternalShapeWithPoints(piece, pts, False)` makes an open internal line as child 0.
  - The overload `AddSeamlinePairGroup(pA, lineA, pB, childB, lineB, dirA, dirB)` sews an outline to it. These seams come back "turned".
  - A line can carry two seams. The notes say darts come back turned; mine did not.
- **Measuring and checking:**
  - `GetLineLength(piece, child, line)` reads internal lines in mm.
  - `pattern_api.GetBoundingBoxOfPattern(i)` returns `{'Height': str, 'Width': str}`.
  - Texture coordinates are scaled differently along and across. Satin is 52.49 mm per unit across and 34.54 along; Memory is 55.46 across and 50.12 along.
- **`create_checkpoint`:** its reply is too long to read directly. Read the saved reply file in Python to get the checkpoint id.
- **bench_kit.py:** its `locate` overwrites a function of the same name if the kit is loaded second, so load the kit first.