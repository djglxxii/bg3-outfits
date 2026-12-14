# Tee: the blind Marvelous Designer agent's report, run 5 (the corrected plain T-shirt)

Returned 2026-12-13, 14 minutes after the job (`tee-md-job-5.md`): 56 tool calls, no dialogs, workshop notes
version 4. Complete garment, settled in 3,000 steps. Recorded as given. Drawn beside run 4 in `tee-drape-5.png`;
the project, the draped OBJ, its working files and step log are kept (not in Git) in
`reference/game/pattern-from-description/tee-run5/`.

---

# Tee 5: bench report

**The shirt does not sit where the tailor says it should, so this goes back to the tailor.** I built every piece and sewed every seam as drafted, and all of them closed. The garment went on, settled completely in 3,000 steps, and then rides high. The waist notch is 4.4 cm above where it should be, and the hem is 2.2 cm high at the centre and 4.6 cm high at the sides, so it is not level. The front is also stretched 20–24% across the bust while the back is stretched 0–4%, against about 3% each predicted. I altered nothing.

- **Project:** saved as `workroom5/tee5.zprj`.
- **Draped garment:** exported without the figure, in metres, as `workroom5/tee5-draped.obj`. It has 7 objects and 10,704 vertices, spanning y = 1.162–1.573 m. The jersey's five texture pictures were written beside it.

## 1. What I built

| Piece | Built as | Size as built (cm) |
|---|---|---|
| Front | Sheet 2, cut on the fold as one piece | 47.3 wide × 47.35 tall |
| Back | Sheet 2, cut on the fold as one piece | 45.0 × 42.8 |
| Sleeve, left and right | Sheet 1. As drafted (front at −x) it is the left sleeve; the right is its mirror | 36.05 × 7.7 each |
| Neckband | Single layer at its finished width (the half up to the fold): (0,0)–(54.1,0)–(50.7,2.5)–(3.4,2.5) | 54.1 × 2.5; fold edge 47.3 |
| Sleeve bands ×2 | Single layer at finished width | 26.4 × 2.5 |

Every edge reads back within 0.05 cm of the tailor's lengths. The V edge is 18.83, so the straight part of the V does not bow.

Things the pattern did not say, which I decided:
- **Shoulder ease:** I put a match point 2.0 cm from the shoulder tip on both the front and the back. The 0.42 of ease then sits between the neck end and that point (7.03 onto 6.61), and the last 2 cm are sewn flat.
- **Notches:** I put corners at the armhole and sleeve-cap notches and at both waist notches. Each segment is sewn to its matching segment.
- **No match point needed:** the neckband's CB notch and the sleeve's midpoint notch fall at the midpoint of a whole edge sewn to a whole edge, so they line up without extra points.
- **Side-seam ease not placed:** the 0.44 of front ease spreads evenly from the underarm to the waist notch. I could not concentrate it 3–12 cm below the underarm, because this version cannot sew part of an edge.
- **Not modelled:** shoulder stay tape, the 2.0 hem turn-up, topstitching and clipping.
- **Mitre:** the chevron edges measure 4.22, not the tailor's 4.25. The "body 4.34" has no matching edge to check.

## 2. Seams, 26 in all (as built, cm)

| Seam | Side 1 | Side 2 |
|---|---|---|
| Shoulder, neck end to 2 cm point (×2) | front 7.03 | back 6.61 |
| Shoulder, last 2 cm (×2) | 2.00 | 2.00 |
| Side, underarm to waist notch (×2) | front 17.95 | back 17.51 |
| Side, waist notch to hem (×2) | 9.68 | 9.66 |
| Front cap / armhole, above notch (×2) | 11.99 | 11.78 |
| Front cap / armhole, below notch (×2) | 7.71 | 7.61 |
| Back cap / armhole, above notch (×2) | 10.32 | 10.11 |
| Back cap / armhole, below notch (×2) | 7.70 | 7.56 |
| Sleeve underarm (×2) | 4.76 | 4.76 |
| Sleeve band ends (×2) | 2.50 | 2.50 |
| Sleeve band to sleeve (×2) | 26.40 | 29.01 |
| Neckband mitre | 4.22 | 4.22 |
| Neckband to V edge (×2) | 18.25 | 18.83 |
| Neckband to back neck | 17.60 | 20.70 |

All were sewn from a written list (`seams.json`) and checked in the seam listing. After settling, every set of matched corners coincides to 0.0 mm.

## 3. Cloth

- **Fabric:** V2_Cut_Sew_Knit_Jersey_1.zfab, loaded twice. The body copy is ecru (0.85, 0.83, 0.78) and the band copy is navy (0.10, 0.16, 0.35); both colours read back.
- **Mesh:** fineness 8.0 on all seven pieces.
- **Unchecked:** I could not confirm that this file matches the 60% stretch the tailor specifies.

## 4. Putting it on and settling

- **Placement:** front on 60, back on 43, sleeves on 18 / 19, sleeve bands on 20 / 21 at orientation 0. All at offset 85, style Curved.
- **Pre-checks:** before any simulation, nothing was inside the figure, every piece was on the correct side, every piece faced outward, and no band was upside down.
- **Settling:** CPU, quality (0, 0). The body alone settled in 1,400 steps (99.89% of points moving less than 0.05 mm).
- **Neckband:** added after that, on 77 Neck_Collar at offset 70, then 1,600 more steps. The stop rule was met at 800; the final run's largest movement was 0.03 mm. Every tracked point was still.

## 5. What I see on the figure (heights in cm above the floor)

| Point | Tailor | Measured |
|---|---|---|
| Hem | 114, level | 116.2 at CF, 116.4 at CB, 118.6–118.7 at the sides; rises steadily toward the sides |
| Waist notch | 123.0 | 127.4–127.5 |
| Underarm | 140 | 139.5–139.7 |
| V point at band seam | 142.7 | 145.2 |
| V at band edge (mitre top) | 145.6 (sheet 1) | 148.6 |
| Centre-back neck seam | 153.9 | 154.6 |
| Band edge at centre back | 156.4 (sheet 1) | 157.0 |
| Shoulder seam, neck end | 154.5 at 10 from centre | 155.5 / 155.7 at 8.5 / 8.1 |
| Visible neck edge at shoulder | 155.8 at 7.5 from centre | 156.7 / 157.0 at 6.4 / 6.1 |
| Shoulder seam, outer end | 152.0 at 17.5 | 152.9 / 153.1 at 16.6 / 16.3 |
| Sleeve band lower edge, top | about 145.2 at 25 | 146.1 / 146.3 at 24.4 |
| Sleeve band lower edge, underneath | about 139.1 | 139.1 / 139.4 |

Cloth girth against the figure (cm; the cloth reads about 2.8 large because of the collision skin):

| Height | 120 | 123 | 125 | 127.5 | 130 | 132 | 136 | 138 |
|---|---|---|---|---|---|---|---|---|
| Cloth | 78.0 | 70.7 | 66.9 | 68.8 | 72.5 | 77.1 | 91.0 | 96.5 |
| Figure | 64.8 | 61.4 | 61.9 | 65.7 | 69.6 | 72.9 | 88.0 | 92.0 |

How the cloth lies, region by region:
- **Bust (134–142):** the front is stretched 20–24% across and the back −1 to +4%. The front bridges between the breasts, up to 3.0 cm off at the centre front.
- **Shoulder to bust:** the cloth is stretched lengthwise about 10.6% on the front and 8–9.5% on the back, so it is under tension from the shoulders.
- **Under the bust (132):** it skims; the centre front stands 1.6 cm off.
- **Waist:** the garment's own waist sits at 127.5, stretched about 9–13% across (front) and 13–14% (back). At the figure's waist (123) the cloth is loose.
- **Below the waist, front:** the front hangs straight down from the bust and is not stretched. It stands 1.4–1.7 cm off the stomach (median) and 2.9 cm off at the centre-front hem.
- **Below the waist, back:** the back lies on the figure but is stretched 5–11.5% across.
- **Fold across the back:** from 124 to 130 there is a fold across the full back width. The cloth stands up to 2.1 cm off with a wavy profile and is shortened lengthwise 3–5% on average (patches down to −13%).
- **Under the arms:** the top 3.4 cm of each side seam (the drafted outward curve) lies nearly level at 139–140 along the armpit. The sleeve underarm bunches there, standing up to 2.3 cm off.
- **Front armhole:** the area around the front armhole notch, at heights 144–149, stands up to 1.9 cm off the figure.
- **Neckband:** stretched +17.5% along each V edge and +13.6% across the back at the seam edge. Across the back it stands up to 2.1 cm off the neck at the centre back. The mitre closed.
- **Sleeves:** the sleeve bands are stretched +19.5% at the seam and +16% at the fold, and the sleeve edge itself +9%. The caps are stretched 12.5–13% across.

## 6. The tailor's predictions

- **Hem 114, level:** did not hold.
- **Waist notch 123.0:** did not hold (+4.4).
- **V point 142.7:** did not hold (+2.5).
- **Underarm 140:** held.
- **Centre-back neck 153.9:** close (+0.7).
- **Sleeve bands:** close, within 1 cm of the sheet 1 figures.
- **Front and back stretch about 3% each at the bust:** did not hold (front 20–24%, back about 0–4%).
- **No squeeze below the waist / nothing drives the hem up:** half held. The front is slack, but the back is stretched 5–11.5% across.
- **Fold at 125–130 gone:** did not hold; it is still there.
- **Side seam leans back about 1 cm:** not what I see. Just below the underarm the seam is 5 cm behind the torso's mid-depth and comes forward 4.5 cm within 5 cm. It is on the mid-line from 132 down and 1.6 cm forward at the hem.
- **Faint ripples between waist and underarm (sheet 1):** the front side stands 9–10 mm off from 136 to 142.
- **No longer moves after settling:** held.

## 7. Faults, errors, uncertainties

- **The fault:** the shirt does not sit as drafted (section 5 and 6).
- **Dialogs and errors:** none. Quality already read (0, 0) at the start.
- **Uncertain: the hem height depends on placement.** The arrangement put the front hem at 116.1 and it never moved below that, while the shoulders came down from about 163 to 155.5. Because the upper body is under lengthwise tension, the shirt is being held down, not hanging free. I did not test a lower placement; that would have been adjusting the fitting.

## 8. Bench notes

- **Simulate and compare in one call:** `utility_api.Simulate(400)` runs inside `execute_python`, so simulating, exporting and comparing can go in one call. Quality stays at (0, 0).
- **Texture-coordinate scale:** 156.89 mm per unit for V2_Cut_Sew_Knit_Jersey_1, the same across and along. Texture coordinates are centred on the piece's 2D bounding box, so drafted point = vt × 156.89 + bounding-box centre. `pattern_api.GetBoundingBoxOfPattern(i)` gives the width and height in mm.
- **Colour read-back:** `fabric_api.GetFabricPBRMaterialBaseColor(i, 0)` reads the colour back. `AddFabric` returns the new fabric's index.
- **Arrangement point numbers:** they were the same on this import.
- **Arrangement values:** X and Y read back as percent-like numbers ("50", "75"). The back's default X is "0", yet the piece lands centred.
- **Neckband placement that worked:** on 77 Neck_Collar, orientation 180, (50, 50, 70), Curved, after the body has settled. The centre back went behind, the ends to the front, the fold up, nothing passed through, and it closed in 400 steps.
- **Settling time:** a close-fitting body settled in about 1,000 steps, not 2,000.
- **Placement sets the hem:** a close fit does not drop during settling, so the arrangement height effectively decides where the hem ends up.
- **Helper scripts left in the workroom:** `pieces.py`, `analyze.py`, `track.py`, and `clearance.py` (distance from cloth to the figure's surface; 4.5 mm means touching).