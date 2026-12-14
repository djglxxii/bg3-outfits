# Tee: the blind Marvelous Designer agent's report, run 2

Returned 2026-12-13, 17 minutes after the job (`tee-md-job-2.md`): 84 tool calls, no dialogs. Recorded as given.
Drawn beside run 1 in `tee-drape-2.png`; the project, the draped OBJ, its working files and step log are kept (not
in Git) in `reference/game/pattern-from-description/tee-run2/`.

---

I made up the whole garment as drafted, put it on the figure and settled it. Nothing stopped the build, but the garment does not sit as the tailor said in four places, and those go back to him:

- **Back still stands off at CB.** At height 134–136 the back is 3.1–3.5 cm off the spine and 1.3–1.7 cm beyond the shoulder-blade line. He expected this to go.
- **The sides still ride up about 1 cm.** Side hems are at 113.5–113.9 (he expected ≈112.6) and the waist notch at 123.9 (expected 123). The underarm itself is exactly at 140.
- **The V point is high:** 143.8 against ≈142.4.
- **The neckband sits low and leans back at CB:** its top edge is at 156.1 against 158.

One thing limits every reading: the cloth is the program's default fabric, not jersey. I found no way to set stretch or weight, so the stretch figures are for a stiffer cloth than he cut for.

Both files are in `workroom2`: `tee2.zprj` (saved and checked) and `tee2-draped.obj` (garment only, metres, one object per piece). The export matches the last measured state to 0.001 mm.

## 1. What I built

All pieces are in finished size, entered to the tailor's points. The second sheet's sleeve replaces the first sheet's. Every line length read back matches the draft; the program's curves run 0.0–0.8% longer than the straight runs between points.

| Piece | As built |
|---|---|
| A Front | Cut on the fold as one piece, 49.6 wide at the underarm, 52.5 tall; 19 lines |
| B Back | Cut on the fold as one piece, 41.0 wide at the hem, 48.6 tall; 15 lines |
| C Sleeves | Second-sheet fan, 34.0 × 14.2. The drafted sleeve (front to +x) is the right sleeve; the left is its mirror |
| D Neckband | Single layer at its finished width, 63.7 × 2.5; the fold line is the free edge |
| E Sleeve bands ×2 | Single layer, 27.8 × 2.5 |
| Darts | Bust darts in the outline; front fisheye darts at x = ±7.0 and back at x = ±8.5 as internal shapes |

Decisions the pattern didn't make:
- **Match point:** the back side seam was unsplit where the front is split by the bust dart. I added a corner on the drafted curve at (18.78, 23.86) on both sides, 12.40 above the waist notch, so the back is split in the same proportion as the front.
- **Corners:** every notch, the waist notches, the underarms, the V point, CB neck and the neckband notches are corners. The hem points on the fold (A1, B1) are smooth curve points.
- **Neckband end:** D2 is at 63.7 as drafted, so its last section is 21.25 against 21.26 in the check.
- **Sleeve band:** sewn as one whole line, with the join at the underseam. Quarter-marking can't be done as separate seams; sewing the whole line spreads the band evenly instead.
- **Not modelled:**
  - the 2 cm hem turn
  - dart pressing directions
  - the truing of the bust dart, whose peak lies only in the allowance
- **Stay tape:** applied with the program's seam taping on the front V edges and front shoulders. The program gives no way to read it back.
- **Grain:** reads 0.0 on every piece, which I take to be lengthwise along y as drafted. I did not verify that.
- **Cloth:**
  - Both fabrics are default physics (300 g/m², 0.5 mm), loaded from a fabric file and coloured blue-grey (main) and red (contrast).
  - The stiffness values are stored in the fabric file, but I had no calibration to a 25%-stretch jersey, so I did not edit them.

## 2. Seams (37 groups, lengths in mm as built, piece A / piece B)

Every pair was checked for direction and starting corner.

| Seam | Lengths (mm) |
|---|---|
| Shoulders L and R | 71.6 / 71.6 |
| Side seam, hem to waist | 112.1 / 112.3 |
| Side seam, waist to dart / waist to match point | 124.3 / 124.0 |
| Side seam, dart to underarm / match point to underarm | 52.6 / 52.5 |
| Bust darts L and R | 141.6 / 141.6 |
| Cap / armhole, front underarm to notch | 93.6 / 93.1 |
| Cap / armhole, front notch to cap top | 141.9 / 141.4 |
| Cap / armhole, cap top to back notch | 109.5 / 109.6 |
| Cap / armhole, back notch to underarm | 78.8 / 79.0 |
| Underseams | 42.2 / 42.3 |
| Sleeve band / sleeve lower edge | 278.0 / 310.0 (89.7%) |
| Sleeve band ring join | 25.0 / 25.0 |
| Front fisheye darts ×2 | lower 98.1 / 98.1, upper 129.5 / 129.5 |
| Back fisheye darts ×2 | lower 70.7 / 70.7, upper 130.4 / 130.4 |
| Neckband / V edge, left and right | 212.6 and 212.5 / 219.2 (97%) |
| Neckband / back neck halves | 105.9 and 106.0 / 115.3 (92%) |
| Neckband mitre | 52.35 / 52.35 |

The whole neckline is 637 of band on 669 of body (95%). The armhole-and-cap seams are the same on both sleeves.

## 3. Putting it on and settling

- **Arrangement:**
  - front on Body_Front_Center_2, back on Body_Back_Center_2
  - sleeves on Arm_Outside_1 and sleeve bands on Arm_Outside_2, both sides
  - every piece at an 85 mm offset, all curved
- **Bands:** the sleeve bands arrived upside down; turning them to orientation 0 put them right.
- **Before settling:** no vertex inside the figure, every piece on its correct side, all facing outward.
- **Order:** I settled the body without the neckband for 6,800 steps. I then added and sewed the neckband on Neck_Collar and settled another 7,000 steps, all on CPU.
- **Stopping point:** the notes' "nothing moves more than 0.02 mm" was never reached. It levelled off with the median at 0.00 mm and the top 1% under 0.07 mm per 200 steps. A few single vertices at the dart-fold tips and on the neckband kept flicking 0.1–1.5 mm.

## 4. What I see on the figure

Heights in cm; "x" is distance from centre.

**Where things sit**
- **Hem:** 112.6 at CF and 112.3 at CB, rising to 113.5–113.9 at the sides.
- **Underarm:** 139.9 and 140.1. The front, back and both sleeve underarm points meet at one spot.
- **Shoulder seam:**
  - Sleeve end: x 16.9, height 152.5.
  - Neck end: x 10.0, height 154.9.
  - It lies straight (7.29 of seam over a 7.27 span), on the shoulder for most of its length and about 1 cm off at the neck end.
- **V point:** 143.8, with the band's notches all closed exactly onto their marks.

**How the cloth lies**
- **Bust:** stretched 5.4% around the body. The cloth spans the hollow between the breasts at 135–139 (1.8–2.9 cm off the breastbone), which is inherent in a front cut on the fold.
- **Underbust (132):** CF stands 1.25 cm off the body (about 0.8 once the figure's collision skin is allowed for).
- **Waist (123):** in contact all round except where the fisheye folds stand out, by up to about 2 cm. The front is stretched 7.0% around, the back 4.8%. The back is shortened 2.3% vertically at the waist, consistent with it buckling out higher up.
- **Back at CB, 134–136:** stands off 3.3–3.5 cm from the spine (see the faults above).
- **Under the arms:**
  - There is a hollow in front of the armpit: the lower front armhole is 3.1–3.2 cm off the body.
  - The sides at 139–140 are up to 1.5–3 cm off.
  - The back armhole lies on the body.
- **Bands:**
  - Sleeve bands sit square to the arm, snug on it, stretched 11.8%.
  - The neckband is stretched about 13% at the back neck seam and 6–7% along the V edges. The back neck edge itself is stretched 4–4.7%.
- **V edges:** stretched 2.8–3.4% despite the tape, so the tape is not holding.

**Caution on stretch figures:** the figure's 3 mm collision skin plus cloth thickness keeps the cloth about 4.5 mm off the surface. That adds roughly 2.8 cm to every girth, so stretch on small rings such as the bands reads high.

## 5. The tailor's predictions

I ignored the first sheet's sleeve and its sleeve rows, including "sleeve end ≈ 4.7 below the armpit" and the bicep and sleeve-band girth rows.

| Prediction | Result |
|---|---|
| Neck end of shoulder seam: 10.5 from centre, ≈154.3 | 10.0, 154.9. Close, slightly in and up |
| Sleeve end of shoulder seam / cap top: 17.3, ≈152, not pushed in | 16.9, 152.5. Pushed in 0.4 |
| Underarm at 140 | Held: 139.9–140.1 |
| Waist notch at 123 | 123.9. About 1 high |
| V point ≈142.4 | 143.8. High |
| Neckband top at CB, 158 | 156.1. Low and leaning back |
| Hem 112, sides ≈112.6 | CF 112.6, CB 112.3; sides 113.5–113.9. Sides high |
| Sides no longer dragged up | Partly held: the rise is now about 1, not 2.7–3.0 |
| Band square round the arm, ≈9.5 from the shoulder seam along the top | Held: within about 7° of square, 9.4 out |
| Soft hollow in front of the armpit | Held: 3.1–3.2 cm |
| Arm ≈29.5 at the band seam, ≈27.8 at the band's lower edge | Held: 29.2–29.3 and 28.0 |
| Back stand-off at 136–139 goes | Did not hold: CB is 3.3–3.5 off at 134–135 |

## 6. Faults, errors and what I'm unsure of

- **Faults for the tailor:** the four in the opening list.
- **The second sheet doesn't match its own coordinates in two places:**
  - It says the sleeve's lower corners are square, but they measure 102.6° at C4 and 108.0° at C5.
  - It says the back bodice underarm corner is about 115°, but it measures 109.9°, so the four underarm corners total about 354°, not 360°.
- **Unsure:**
  - the default cloth physics
  - whether the stay tape was applied at all
  - the grain direction
- **Not jersey behaviour:** the fisheye darts stand outward as folds rather than lying flat inside.
- **Dialogs and errors:** none.

## 7. Bench notes for the next machinist

- **CPU:** `GetSimulationQuality()` already read (0, 0) on this fresh start. 200 steps take about 0.5 s, not 2 s.
- **Offsets:** an offset only takes effect if `SetArrangementShapeStyle(p, "Curved")` is called *after* `SetArrangementPosition(p, X, Y, 85)`. Calling `SetArrangement` again resets the offsets to their defaults.
- **Sleeve bands on Arm_Outside_2:** they come out upside down at the default orientation of 180. `SetArrangementOrientation(p, 0)`, then position, then style, puts them right.
- **Neckband on Neck_Collar after the body has settled:** it works. Its ends overlap by about 6 cm at first but slide apart cleanly.
- **Fabric files:**
  - `fabric_api.ExportZFab(path, index)` writes a fabric file, and `fabric_api.AddFabric(path)` loads one and returns its index.
  - The physics are stored by name in the `.fab` inside the file (fSuK and fSvK 100000, fHK 5000, fBuK 100, fBvK 600, fDensity 0.0003, fThickness 0.5).
  - No setter exists in this version.
- **Darts:** `CreateInternalShapeWithPoints` returns the dart's child index, and `GetLineLength(piece, child, line)` reads its lines.
- **Taping:** `SetPatternPieceSeamtaping(piece, line, True)` cannot be read back. The V edges still stretched about 3%.
- **Settling floor:** 0.02 mm cannot be reached here. The floor is about 0.05 mm for the top 1%, with single vertices flicking at the dart tips.
- **Contact distance:** the figure's skin offset is 3 mm (avatar property SkinOffsetMM). About 4.5 mm from the surface means touching, and every girth reads about 2.8 cm large.
- **Long replies:** checkpoint replies and `get_pattern_topology` on a full piece are too long to display. Read the checkpoint ID from the saved reply file with `execute_python`.