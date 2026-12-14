# Tee: the blind Marvelous Designer agent's report, run 4 (the plain T-shirt)

Returned 2026-12-13, 15 minutes after the job (`tee-md-job-4.md`): 54 tool calls, no dialogs. It stopped on a fault,
as the workroom rule says, before making the neckband. Recorded as given. Drawn beside the darted tee in
`tee-drape-4.png`; the project, the draped OBJ, its working files and step log are kept (not in Git) in
`reference/game/pattern-from-description/tee-run4/`.

---

# Tee4 make-up report: stopped on a fault (the body rides up off the hip and never settles)

I built and sewed every piece except the neckband, put the garment on the figure and let it settle on CPU for 17,900 steps. It never came to rest. The hem kept climbing, and at the end it sat at 117.5–118.2 instead of 114 and was still rising. Under the workroom rule I stopped there. I did not make or sew the neckband, and I altered nothing. The project is saved as `tee4.zprj` and the garment as it stands (no neckband, no figure, metres, 6 objects) is exported as `tee4-draped.obj`, both in workroom4.

## 1. What I built
I walked every line of the paper pattern in code before building. All the tailor's check lengths hold. The one exception is the neckband chevron leg, which measures 4.22, not the tailor's "band 4.25". Every built line matched the paper to within 0.02.

| Piece | As built | Corners |
|---|---|---|
| A Front, cut on fold, made as one full piece | 45.0 × 46.75 | V point, neck points, shoulder tips, single notches, underarms, waist notches, hem/side corners, (±15, 0) |
| B Back, cut on fold, full piece | 45.0 × 43.3 | Centre-back neck, neck points, shoulder tips, double notches, underarms, waist notches, hem corners, (±15, 0) |
| C Sleeve, left (as drafted, front at −x) and right (mirrored, point order reversed) | 36.05 × 7.7 | Band-edge ends, band notch, underarm points, double notch, shoulder notch, single notch |
| E Sleeve band ×2 | 26.4 × 2.5 | Notch at 13.2 |
| D Neckband | **Not made.** The outline is written and checked (raw edge 54.1, fold 47.3, legs 4.22) but it was held back for after the body settled, per the notes, and the body never settled. | |

Built line lengths:
- **Front:** V edge 18.83, shoulder 9.03, armhole 11.78 + 7.61, side 18.45 + 9.79, half hem 4.39 + 15.0.
- **Back:** neck 10.35, shoulder 8.61, armhole 10.11 + 7.56.
- **Sleeve:** band edge 14.50 + 14.51, underarm seams 4.76, back cap 7.70 + 10.32, front cap 11.99 + 7.71.

Things I decided that the pattern does not say:
- **Corners at every notch.** Sewing joins whole lines only, so each armhole and cap seam is two seams, joined notch to notch.
- **Match points I added:**
  - Centre-back neck (0, 42.1) is a corner, to take the neckband's centre-back notch. It is on the drafted curve, and unused in the end.
  - Sleeve band-edge notch (−0.88, 0) is a corner.
  - Hem (±15, 0) is a corner, where the curve meets the straight; no seam there.
- **V edge kept as one line.** It runs through the tailor's points only, with no corner at (7.9, 42.0). The program draws it at 18.83 against 18.83 drafted, so the straight run does not bow.
- **Sleeve bands made single layer** at the finished 2.5, as the notes allow.
- **Not modelled:**
  - The shoulder stay tape.
  - The hem turn-up.
  - Where the shoulder ease goes: the 0.42 spreads along the whole seam, not "neck end to 2 cm from the tip".

## 2. Seams sewn
22 seams, all checked afterwards against the written list (`seam_list.json`): lines, piece order, and direction (every one paired opposite-running).

| Seam | Side 1 | Side 2 |
|---|---|---|
| Shoulder ×2 | front 9.03 | back 8.61 |
| Side, underarm to waist ×2 | 18.45 | 18.45 |
| Side, waist to hem ×2 | 9.79 | 9.79 |
| Front armhole, underarm to notch / cap ×2 | 7.61 | 7.71 |
| Front armhole, notch to tip / cap ×2 | 11.78 | 11.99 |
| Back armhole, tip to double notch / cap ×2 | 10.11 | 10.32 |
| Back armhole, double notch to underarm / cap ×2 | 7.56 | 7.70 |
| Sleeve underarm ×2 | 4.76 | 4.76 |
| Sleeve edge to band, each half ×4 | 14.50 / 14.51 | 13.2 |
| Sleeve band join ×2 | 2.5 | 2.5 |

The five neckband seams (18.83 to 18.25 ×2, 10.35 to 8.8 ×2, and the mitre 4.22 to 4.22) were written into the list but never sewn.

## 3. Cloth and mesh
- **Cloth:** `V2_Cut_Sew_Knit_Jersey_1.zfab`, loaded twice. Its own data says 0.5 mm and 200 g/m².
  - Main body: ecru (0.93, 0.91, 0.86).
  - Bands: second copy, navy (0.10, 0.16, 0.36).
  - Both colours read back.
- **Stretch:** I cannot read or set the cloth's stretch, so I cannot confirm it reaches the tailor's "at least 60%".
- **Mesh:** 8.0 mm on every piece, read back; 10,300 points.

## 4. Putting it on and settling
- **Arrangement:**

  | Piece | Point | Orientation |
  |---|---|---|
  | Front | 60 Body_Front_Center_2 | 180 |
  | Back | 43 Body_Back_Center_2 | 180 |
  | Sleeves | 18 / 19 Arm_Outside_1 | 180 |
  | Sleeve bands | 20 / 21 Arm_Outside_2 | 0 |

  Each point's default X/Y was kept, the offset was 85 mm, and the style "Curved" was set last. Every value read back.
- **Check before simulating:**
  - No garment point inside the figure.
  - Every piece on its correct side and facing outward.
  - Sleeve fronts face forward, with the caps toward the body.
  - Band raw edges are toward the body, with the joins under the arm.
- **Settling:** CPU, quality read (0, 0) before every run; 17,900 steps in runs of 300–400 (about 5–6 s per 400 steps).
- **Last 2,000 steps:** p99 movement 4.1 mm, median 0.82 mm. The stop rule (p99 under 0.05 mm per run) was never reached.

## 5. On the figure (the last state, not a settled one)

| Tailor's point | Expected | Measured |
|---|---|---|
| Hem | 114, level | centre front **118.2**, sides **117.6**, centre back **117.5**; level within 0.7 but 3.5–4.2 high, still rising |
| Underarm | 140 | 139.6 L / 140.15 R (drifting down) |
| Shoulder seam, neck end | 154.5 at 10 | 154.3 / 154.4 at 9.7 / 9.6 |
| Shoulder seam, outer end | 152.0 at 17.5 | 151.8 / 151.9 at 18.1 / 18.0 |
| V point at the band seam | 142.7 | **146.2**, rising |
| Centre-back neck seam | about 153.9 (156.4 less the band) | 153.5, falling |
| Waist notch | 123.65 (with the hem at 114) | 126.7 |
| Sleeve band edge, top | about 145.2 at 25 | 144.9 at 25.8 |
| Sleeve band edge, underneath | about 139.1 | 138.7 / 138.8 |
| V at the band edge 145.6; visible neck edge 155.8; back neck 156.4 | | not measurable (no neckband) |

How the cloth lies:
- **Bust:**
  - The front is stretched 17–21% across the grain (p95 about 30%); the back only 1–4%.
  - The front bridges the cleavage by up to 3.0 cm.
  - At the sides near the armpit (138–140) it stands off by up to 2.3–2.8 cm.
- **Under the bust (132):** it skims. Gap at the front about 12 mm (median, including the collision skin), back about 7 mm.
- **Waist:** the garment's narrow part sits at 126.7, not 123.
  - Between 125 and 130 the back is stretched 10–14% across and squashed 4–6% lengthwise, so it is bunching across the back waist.
  - At 123 the cloth stands off by 9 mm median, up to 21 mm at the front.
- **Over the shoulder:** the front above the bust (148–156) is stretched 10% lengthwise, the back 5%. The shoulder seam has slid 0.5–0.6 cm out along the arm.
- **Hem:** the front from 117.5 to 122.5 carries no strain and stands about 13 mm off the stomach.
- **Sleeves and bands:**
  - Sleeves stretched 6% across, 9–10% at the cap.
  - Bands stretched 15–16% along their length and narrowed about 4.5%.
- **Girths on the cloth:** about 2.8 cm too large to read, because of the collision skin. Because the garment has ridden up about 3.5 cm, these are not the drafted levels.

  | Height | 123 | 128 | 132 | 136 | 138 |
  |---|---|---|---|---|---|
  | Cloth | 66.2 | 69.4 | 77.5 | 91.0 | 96.3 |
  | Figure | 61.4 | 66.6 | 72.9 | 88.0 | 92.0 |

  The 140 slice now crosses the armholes and the 118 slice is at the hem edge, so neither is a closed ring.

## 6. The tailor's predictions

| Prediction | Result |
|---|---|
| "Hem at 114 with no ease won't ride up the hip or flare" | **Failed.** It rides up and keeps climbing, and the front hem stands off. |
| V point 142.7 at the band seam | **Failed:** 146.2. |
| Underarm 140 | Held. |
| Shoulder seam heights | Held. |
| Sleeve band edge heights | Held. |
| Skims under the bust | Held. |
| Faint ripples in the side seam (question 5) | Consistent but not seen: in 3D the waist-to-underarm seam is 17.97 against 18.45 drafted, with local lengthwise squashing (p5 −6.5%). |

Not checked:
- Everything about the neckband.
- Pull-on over the bust: the garment was arranged round the figure, not pulled on.
- Whether the cloth has the 60% stretch.

## 7. The fault
**Piece:** A Front and B Back, as a sewn body.
**Edge:** the hem (and the V point).
**What I measured:**
- **It never settled:** after 17,900 steps the hem was still rising by about 0.4–0.5 mm every 1,000 steps.
- **Hem rose 3.5–4.2:** it went from 117.1 to 118.2 at centre front, to 117.5 at centre back, and to 117.6 at the sides, against 114 drafted.
- **V seam point rose:** from 145.3 to 146.2.
- **Centre-back neck seam fell:** from 154.0 to 153.5.

**Possible contributors, which I cannot separate without changing something:**
- The bench's 3 mm collision skin turns the hem's +0.7% ease (77.6 against 77.0) into about −2.8%.
- The front's length is being used up over the bust: 17–21% across and 10% lengthwise above it.

**No dialogs or timeouts.** The one error was mine and is fixed: my first front outline had the hem points out of order, crossed itself, and `CreatePatternWithPoints` returned −1 without any message.

**Unsure:**
- The texture scale of 156.89 mm per unit.
- The sleeve's 34° arm angle, which I did not verify.

**Checkpoints:** `5129ac5a` (pieces built, with the neckband), `2457dc2e` (sewn, cloth on), `ea616cbf` (arranged), `c73497e5` (after settling).

## 8. Bench notes
- `utility_api.GetSimulationQuality()` read (0, 0) on a fresh start this time. Set it anyway.
- `CreatePatternWithPoints` returns −1 silently on a self-crossing outline. Check the return, and run a crossing test first.
- The program's curve through the tailor's points reproduces the drafted lengths within 0.02 mm. A straight run followed by curve points in the same line does not bow.
- Texture scale for V2 Jersey_1 is 156.89 mm per unit. Measure it from a piece's height: the mesh misses sharp corners, so the body's width gives 156.77. The scaled loader is `helpers.py` → `load_scaled`.
- Fabric weight can be read from the .zfab's bytes (it is a zip): search for "Weight".
- Every seam between outlines drawn counter-clockwise was `AddSeamlinePairGroup(a, la, b, lb, True, False)`.
- Each point's default X/Y from `GetArrangementList()` with offset 85: no points inside.
  - Sleeves on 18/19 at 180 came out correct.
  - Bands on 20/21 at 0 came out correct.
- `ExportOBJ` also writes five texture PNGs beside the OBJ.
- A body on this figure may never meet the 0.05 mm stop rule. Track named points (hem, neck) to see whether it is drifting rather than settling.

Everything is in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/809082162461/scratchpad/workroom4`:
- `tee4.zprj`
- `tee4-draped.obj`
- `outlines.py`
- `seam_list.json`
- `helpers.py`