# Tee: the blind Marvelous Designer agent's report, run 6 (the plain T-shirt, third draft)

Returned 2026-12-13, 16 minutes after the job (`tee-md-job-6.md`): 71 tool calls, no dialogs, workshop notes
version 5. Complete garment; stopped at the 6,000-step cap. Recorded as given. Drawn beside run 5 in
`tee-drape-6.png`; the project, the draped OBJ, its working files and step log are kept (not in Git) in
`reference/game/pattern-from-description/tee-run6/`.

---

# Tee6 make-up report: V-neck jersey T-shirt on the fitting figure

The garment is complete and on the figure, but it does not sit as drafted. I'm reporting two faults and corrected nothing:

1. **The hem is not level.** It sits at 116.8 at centre front, 120.75 at both side seams and 118.45 at centre back. That is still a 3.9 cm dip at centre front, against "118, level all round".
2. **It did not settle within 6,000 steps.** The hem and waist were still creeping upward when I stopped.

Every piece was made to the tailor's points and every seam was sewn as written. No pop-up dialogs, errors or timeouts occurred.

**Files:**
- Project: `workroom6/tee6.zprj` (saved and verified)
- Draped garment: `workroom6/tee6-draped.obj` (+ `.mtl` and the five fabric texture pictures). It is in metres, without the figure, one object per piece, and matches my last millimetre export to under 1 µm.

## 1. What I built (finished size, no allowances)

| Piece | As built | Lines |
|---|---|---|
| A Front, cut on fold, one piece | 56.0 × 45.73 | 15 |
| B Back, cut on fold, one piece | 36.93 × 42.86 | 14 |
| C Sleeve ×2 | 31.6 × 9.0 | 7 each |
| D Neckband | single layer, 57.3 seam edge / 48.5 folded edge × 2.5 | 6 |
| E Sleeve band ×2 | single layer, 28.5 × 2.5 | 4 each |

The right sleeve is as drafted (front to +x); the left is its mirror. Every line read back within 0.14 mm of the paper pattern. Every length in the tailor's "Joined edges" table checked out on paper first.

**Decisions the pattern didn't make:**
- **Corners:** I put corners at every notch, on both sides of each seam:
  - the armhole notches (21.6, 29.3) and (18.4, 29.2);
  - the sleeve cap notches (4.9, 3.1) and (25.9, 3.5);
  - the side-seam ease notches (19.9, 15.3) and (15.54, 12.7).
  
  Because both sides are split, no match points were needed. Each notch sits on its drafted curve.
- **Fold points:** the centre-front hem A1, centre-back hem B1 and centre-back neck B7 are curve points. So the hems and the back neckline each run as one smooth line across the fold.
- **Centre-back band mark:** this is not a corner. The band's centre-back segment and the whole back neckline are each one line, and sewing them end to end put the mark exactly on B7.
- **Bands:** single layer at the finished 2.5 cm, with the folded edge as the free edge. The neckband has corners at the shoulder marks 19.35 and 37.95.
- **Not modelled:** the 2 cm hem turn-up and coverstitch, the clear-elastic stay on the shoulder, seam allowances, pressing and topstitching.

## 2. Seams sewn (built lengths, cm, first side / second side)

| Seam | Lengths |
|---|---|
| Shoulder ×2 | 8.934 / 8.941 |
| Side, waist to hem ×2 | 5.443 / 5.359 |
| Side, ease notch to waist ×2 | 6.841 / 6.870 |
| Side, underarm to ease notch ×2 | 13.903 / 12.000 |
| Front armhole / cap, underarm to notch ×2 | 7.009 / 6.815 |
| Front armhole / cap, notch to cap top ×2 | 13.729 / 13.537 |
| Back armhole / cap, shoulder to notch ×2 | 10.396 / 10.217 |
| Back armhole / cap, notch to underarm ×2 | 6.042 / 5.864 |
| Sleeve underarm ×2 | 1.044 / 1.044 |
| Sleeve band / sleeve edge ×2 | 28.5 / 31.0 |
| Sleeve band ends ×2 | 2.5 / 2.5 |
| Neckband mitre | 5.061 / 5.061 |
| Neckband / left V edge | 19.35 / 20.364 |
| Neckband / back neck | 18.6 / 21.938 |
| Neckband / right V edge | 19.35 / 20.364 |

Armhole totals are 20.74 on 20.35 at the front and 16.44 on 16.08 at the back (tailor: 20.7 / 20.3 and 16.4 / 16.05). The program's own seam listing confirmed every pair's lines, direction and start points.

## 3. Cloth and mesh

- **Main:** `V2_Cut_Sew_Knit_Jersey_1.zfab`. The file reads as jersey: cotton 55% / elastane 9% / recycled polyester 36%, 200 g/m², 0.5 mm. It's the nearest to the job, but it has more elastane than "a little" and contains polyester. Coloured light ecru (0.86, 0.86, 0.83).
- **Contrast:** a second copy of the same file, coloured navy (0.10, 0.16, 0.36), on all three bands.
- **Grain:** 0° on every piece, so the band lengths run on the crosswise stretch.
- **Mesh:** particle distance 8 mm on all 7 pieces, about 10,300 points. The default heavy cloth is on no piece.

## 4. Putting it on and settling

| Piece | Point | Orientation | X / Y / offset |
|---|---|---|---|
| Front | 60 Body_Front_Center_2 | 180 | 50 / 69 / 85 |
| Back | 43 Body_Back_Center_2 | 180 | 0 / 72 / 85 |
| Sleeves | 19 / 18 Arm_Outside_1 | 180 | 50 / 75 / 85 |
| Sleeve bands | 21 / 20 Arm_Outside_2 | 0 | 50 / 50 / 85 |
| Neckband | 77 Neck_Collar | 180 | 50 / 50 / 70 |

All were set Curved, and the arrangement points matched by name. Before simulating, no point was inside the figure, every piece was on the correct side and right side out, and the sleeve bands had their seam edge toward the body.

**Starting heights:**
- Front: hem 113.6 at centre front and 118.06 at the sides; neck point 159.4.
- Back: hem 117.0 at centre back and 117.6 at the sides; neck point 159.6.

I chose these so the side hems started at 118 and the two neck points matched.

**Settling, all on CPU (read back as (0, 0) before every run):**
- 1,400 steps on the body alone.
- Then I added the neckband. It closed in 400 steps with nothing passing through the body.
- Then 4,200 more steps, for **6,000 in total**.

## 5. What I see on the figure (heights in cm above the floor)

| Point | Tailor | Measured |
|---|---|---|
| Hem | 118, level | **centre front 116.8; front at x = 7 / 11 / 14: 117.5 / 118.5 / 119.4; sides 120.75; back at x = 14 / 10: 120.0 / 119.4; centre back 118.45** |
| Underarm | ~141 | 141.25–141.29 (all four pieces meet) |
| Shoulder seam, neck end | 154.6 | 155.66 / 155.71 |
| Band top edge above the shoulder | 156.1 | 157.0 |
| Shoulder seam, outer end | ~152.0 | 152.8 |
| V point at the seam | 143.3 | 142.92 |
| V point, finished | 147 | 146.84 |
| V seam above the bust points | 5.7 | 5.4 (figure's bust point is at 137.6) |

The waist line isn't level either: the centre-front waist mark is at 121.9, the centre-back mark at 123.0 and the side waist notches at 125.7.

**Bust (cut at 140):**
- The cloth goes 99.0 round, from 86.1 flat, so it is stretched 15% overall.
- The front is stretched 19% and the back 8%. At the bust points the cloth is stretched 22% across.
- The cloth touches the bust points, but between the breasts it stands 18–31 mm off the body.
- The side seam does sit on the armpit plumb line: the split is 65.5% front / 34.5% back, against the body's 65.1% / 34.9%.

**Under the bust (130):** stretched 5.5%, lying close to the body.

**Waist (123):**
- The garment measures 66.8 round against the body's 61.4, about +2.6 of ease once the collision skin is allowed for.
- The back lies on the body. The front hangs straight down from the bust and stands up to 27 mm off near centre front.

**Hem:**
- The front hem is unstretched and stands away from the body: 38 mm at centre front, 23 mm at 3 cm out, 11 mm at 7 cm.
- The back hem clings and is stretched 9% across.
- The hem edge measures 73.7 in 3D against 70.5 flat. It never reaches 118 all round, so no hem girth at 118 exists.

**Shoulders:** they lie on the body. The front and back are stretched 5–7% lengthwise, so the bodice hangs in tension from the shoulders. In 3D the shoulder seam slopes at 18.4°.

**Under the arms:**
- The 1.9 cm of front side-seam ease shows as lengthwise compression of 7.5–8.6% at the front underarm and side seam.
- That area ripples, standing up to 17 mm off the body.
- The back underarm is stretched 9% lengthwise and lies flat.

**Sleeves:**
- They lie on the arm all round and are stretched 2–7% across.
- The ring at the cap base is 31.7 round on an arm measuring 29.3 there (the tailor had 28.3), so there is no visible ease.

**Sleeve bands:** they go from 28.5 to 30.8 at the seam edge, on an arm of 27.5, and sit snug.

**Neckband:**
- The back section is stretched from 18.6 to 22.1 at the seam edge, its top edge stays at 18.7, and it lies on the neck.
- On the V edges the band is stretched about 10% and the bodice edge about 3%.
- The bottom 6 cm of the V band, next to the mitre, stands 5–10 mm off the chest.

## 6. The tailor's predictions

**Held:**
- Side seam on the armpit plumb line.
- Underarm at 141.
- Waist ease of about +2.8.
- Finished V at 147 and V seam at 143.3 (within 0.4).
- Back neckband stretched 21.9 on 18.6.
- Sleeve band snug, with the arm measuring 27.5 against the tailor's 27–28.

**Not held:**
- **Level hem:** the front dip was not taken up by the bust; 3.9 of the 4.4 cm is still there.
- **"Fixes tight front, slack back":** the front is stretched 19–21% against the back's 8–10%.
- **Bust at −5%:** the cloth is stretched about 15–16% overall.
- **Sleeve ease of 3.3:** the sleeve lies on the arm.

**Missed slightly:** the shoulder seam is about 1 cm high at the neck end and 0.8 cm high at the outer end.

**Not checked:** the armhole against the body's 36.5.

## 7. Faults, errors and doubts

**Fault 1 – the hem is not level.**
- The front piece hangs 3.9 cm lower at centre front than at the side seams.
- The hem stands 38 mm off the body at centre front.
- This difference has held at 3.9–4.0 cm since about step 3,000.
- It is outside the ±1 cm centre-front adjustment the tailor allowed for in uncertainty 2.

**Fault 2 – it did not settle within 6,000 steps.**
- In the last 200 steps, 99% of points moved 0.47 mm (the rule is 0.05).
- The centre-front hem, centre-back hem and centre-front waist each moved 0.4 mm up, the side hems 0.2 mm, the bust point 0.2 mm.
- The neck, shoulders and underarm had stopped. Over the whole settle the centre-front hem rose from 113.6 to 116.8 and the sides from 118.1 to 120.75.

**Doubts:**
- How high the hem ends up partly depends on where I started it.
- The fabric's fibre content differs from the job.
- Curves are the program's own smooth curve through the tailor's points.
- The tailor's bust table gives the front as 57.9, but the widest the front piece gets is 56.0. Along the actual 140 cut it is 54.6 flat, so the flat bust is 86.1, not 89.1.
- The mitre cut is 29.6° against a 28.5° V half-angle; this had no visible effect.

## 8. Bench notes

- `utility_api.GetSimulationQuality()` already read (0, 0) on this session before I set it. Set it anyway.
- `pattern_api.GetBoundingBoxOfPattern(i)` returns only `{"Height", "Width"}`. The box centre is `pattern_api.GetPatternPiecePos(i)`, which includes your layout offset. Drafted point = vt × 156.888 + (pos − layout offset). Width and height gave the same scale on every piece.
- `GetLineLength(piece, line)` returns 0.0, with no error, for a line number past the last one.
- Arrangement Y on points 60 and 43: 1 unit = 5.48 mm of height, integers only. The point numbers 60 / 43 / 18–21 / 77 were the same again on this import.
- Neckband placement 77 / 180 / (50, 50, 70) / Curved confirmed: centre back went to the back and the top edge up. Its seams were `AddSeamlinePairGroup(band, k, body, line, True, False)`, with band line 0 on the wearer's **left** V edge.
- Nearest-vertex paths overstate 3D lengths by 10–15%. Map 2D points to 3D through barycentric coordinates in the texture triangles instead (in `tee6_tools.py`).
- For true girth stretch: slice the 3D garment at a height and carry the cut back to 2D through the triangle barycentrics, to get the flat length of the same line.
- Sewn seam points coincide exactly in an export.
- `fabric_api.GetFabricInformation(i)` reads a fabric's content and weight.
- A checkpoint's ID is at the top of its truncated reply.
- On this tight tee, the difference between centre-front and side hems settled long before the 0.05 mm rule could be met. Track that difference.

**Checkpoints, in order:**
- 8b3a911e (pieces)
- dbbef2b7 (sewn)
- 5ff09883 (cloth)
- e5357bd1 (arranged)
- b3133d5f (body at 1,400 steps)
- 4523e743 (6,000 steps)

Everything else is in `workroom6`:
- `tee6_def.py`: the pieces and the seam list
- `tee6_tools.py`, `tee6_run.py`, `tee6_dist.py`: measuring helpers
- `probe/`: the run-by-run exports