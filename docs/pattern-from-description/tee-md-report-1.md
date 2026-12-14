# Tee: the blind Marvelous Designer agent's report, run 1

Returned 2026-12-13, 25 minutes after the job (`tee-md-job.md`): 137 tool calls, no dialogs. Recorded as given.
The draped result is drawn in `tee-drape-1.png`; the project, the draped OBJ, its working scripts and its step log
are kept (not in Git) in `reference/game/pattern-from-description/tee-run1/`.

---

I made up and settled the tee exactly as drafted, but it does not sit where the tailor says it should, so it goes back to the tailor. The sleeve seam ends about 3.5 cm inside the shoulder tip, and the whole garment sits about 1.5–2.5 cm high. I corrected nothing.

The project is saved as `workroom/tee.zprj` (1.59 MB). The draped garment, without the figure, is exported as `workroom/tee-draped.obj` with its `.mtl` file. It holds 7 pieces in **metres**, Y up, so it lines up with the fitting figure. Simulation was on CPU before every run and before saving.

## 1. What I built

| Piece | As built |
|---|---|
| A Front | Full piece, drafted half plus its mirror across CF. 39.2 wide at the side hem, 51.9 tall at the neck point. Side bust darts and two fisheye darts inside the piece. |
| B Back | Full piece mirrored across CB. 41.0 wide at the side hem, 48.8 tall at the neck point. Two fisheye darts inside the piece. |
| C Sleeves | The drafted sleeve (front to +x) is the wearer's right; its mirror image is the left. 28.6 at the bicep, cap height 14.4. |
| D Neckband | **Single layer at finished width** (y 0–2.5): seam edge 61.9, fold edge 52.5, two slanted mitre ends of 5.32. |
| E Sleeve bands | **Single layer at finished width**, 25.5 × 2.5, two of them. |

Every point is at the tailor's coordinates. Curves pass through the listed points, and corners sit at every seam end, notch, underarm and dart point.

Decisions the pattern did not cover:
- **Back side seam match point.** The front side seam is split at the bust dart, so I put a corner on the back side seam 12.26 cm above the waist notch, so the two sides could be sewn in two matching parts. It lies on the drafted curve; the outline did not move.
- **Fisheye darts** are closed by sewing their legs together and are not cut out.
- **Net pattern.** I added no seam or hem allowance and did not turn up the hem; the hem line is the finished edge. Stay tape is not modelled.
- **Cloth.** I used MD's default cloth physics for both fabrics, because there is no knit preset and I could not set stretch through the tools. It is not tuned to a 25%-stretch jersey with elastane, and this is my biggest doubt (see 6). The contrast fabric uses the same physics, coloured navy, on all bands. Grain is 0° on every piece.

## 2. Seams sewn (37, all checked untwisted; lengths in mm)

| Seam | Side 1 | Side 2 |
|---|---|---|
| Bust darts ×2 | 127.5 | 127.7 |
| Front fisheyes ×2, lower / upper legs | 98.1 / 125.3 | 98.1 / 125.3 |
| Back fisheyes ×2, lower / upper legs | 70.7 / 130.4 | 70.7 / 130.4 |
| Shoulders ×2 | 76.8 | 76.8 |
| Side, hem→waist ×2 | front 112.1 | back 112.3 |
| Side, waist→dart ×2 | 123.0 | 122.6 |
| Side, dart→underarm ×2 | 53.3 | 53.1 |
| Armhole front, underarm→notch ×2 | 83.9 | cap 83.2 |
| Armhole front, notch→shoulder ×2 | 141.4 | cap 142.6 |
| Armhole back, underarm→double notch ×2 | 88.7 | cap 88.7 |
| Armhole back, double notch→shoulder ×2 | 109.6 | cap 109.1 |
| Sleeve underseams ×2 | 20.4 | 20.4 |
| Neckband to V edges ×2 | band 212.0 | body 218.3 |
| Neckband to back neck halves ×2 | band 97.5 | body 110.8 |
| Mitre | 53.2 | 53.2 |
| Sleeve band rings ×2 | 25 | 25 |
| Sleeve bands to sleeve ×2 | band 255 | sleeve 278 |

## 3. Putting it on

- **Figure:** imported as an avatar at scale 1000, axes 0/1/2, with arrangement points.
- **Placing the pieces:**
  - Front piece at the front-centre point; back piece at the back-centre point, offset 8 cm.
  - Sleeves on the outer arms, offset 9 cm; sleeve bands lower on the arms, offset 9 cm.
  - Before simulating, nothing touched the figure and every piece was right side out.
- **Two-stage settle:**
  - Laid flat on the neck point, the neckband passed through the bodice. So I settled the body first: **1,330 steps**.
  - Then I added the neckband, sewed its 5 seams again, re-checked them, and settled **800 steps**.
  - **Total 2,130 steps.** At the end nothing moved more than 0.02 mm per 200 steps.

## 4. On the figure (heights above the floor, cm)

**Where things sit:**
- **Hem:** CF 114.6, CB 113.4, sides 114.7–115.0.
- **Underarm:** 140.0 (left) / 140.2 (right).
- **Waist notch:** 125.3.
- **Shoulder seam:**
  - The neck end is at 156.0.
  - The sleeve end is at **154.4, x ±13.8–14.1**. The figure's shoulder tip is at x ±17.5, height about 152.
  - The shoulder cloth is not compressed (stretch about 0), so the seam really ends there.
- **V point:** 144.4, and the mitre's top point is at 148.2.
- **Neckband top edge at CB:** 156.6 (nape 158).
- **Sleeves:** the band's top edge is at 143.9 on the outer arm, about 12.1 cm from the shoulder tip. At the underseam it is at 138.0.

**How the cloth lies:**
- **Bust (about 139):**
  - The worn girth is 100.6 cm on a 90.3 cut, so the cloth is stretched 11%.
  - The **front takes nearly all of it: +18% across, against +4% across the back.**
  - The back **stands about 3.5 cm off the figure at CB** over heights 136–139, bridging the hollow of the back.
- **Under the bust (132–134):** the cloth bridges about 2 cm away at CF. The front fisheye darts end here too, so some of the gaps I measured nearby may be the dart fins rather than bridging.
- **Waist:**
  - The darts close (legs within 0.6 mm), but the closed dart folds **stand out on the right side**: about 1.0–1.5 cm at the front and 0.8 cm at the back.
  - In real cloth they would be pressed inside. This is the simulation, not the pattern, but it does show in the export.
  - Leaving the folds aside, the waist sits near the body without much strain.
- **Under the arms:** the underarms sit at 140 and the underseams close fully. The bicep is stretched about 10% (up to 20% in places), which suggests the sleeve is sitting on a thicker part of the arm than the tailor's measuring point.
- **Hem:** loose, about 1–2 cm clear of the figure at the front. It does not ride up.
- **Sleeve bands:** stretched about 18%.
- **Neckband:** stretched only about 2%. So the back neck edge (110.8 per half against the band's 97.5) is probably eased into the band rather than the band being stretched. I did not verify this.

## 5. The tailor's predictions

| Prediction | Result |
|---|---|
| All edge pairs in section 5 | **Held.** The paper and the built pieces match within 1 mm. |
| Band ratios 94 / 97 / 88 / 92% | **Held** as cut: 619/658, 212/218, 195/222, 255/278. |
| Flat girths: bust 90.0, waist 59.6, hem 80.2 / 80.8 | **Held** as cut. |
| Bust −4% hugs without pulling | **Partly held.** It hugs at the front (+18% stretch) but stands about 3.5 cm away at CB. |
| Underarm at 140 | **Held:** 140.0 / 140.2. |
| Hem at 112, rising about 0.6 at the sides | **Did not hold.** CF 114.6 and CB 113.4; the sides are 0.2 above CF and 1.4 above CB. |
| Waist line at 123 | **Did not hold:** the notch is at 125.3. |
| Sleeve seam on the shoulder tip | **Did not hold:** about 3.5 cm inside the tip and 2.4 cm above it. |
| Neck point at about 155.5 (doubt 1) | It sits at 156.0. |
| V at about 142.4 | **Did not hold:** 144.4. |
| Band's folded edge at the nape | **Did not hold:** 156.6 against 158. |
| Sleeve ends about 4.5 below the armpit, about 12 down the outer arm | **Held:** 4.6 along the underseam and 12.1 down the outer arm. |

## 6. Faults, errors, doubts

**Faults for the tailor (not corrected):**
1. **Piece A at A8, piece B at B5, and the top of the sleeve cap (C2).** The shoulder seam's sleeve end sits at x ±13.8–14.1, height 154.4, against the tip at x 17.5, height 152.
   - On the figure the 7.68 cm shoulder line measures only 6.3 cm straight across, because it curves up over the top of the shoulder.
   - My guess is that the drafted 17.3 cm was taken flat from centre, while the figure's 17.5 is a straight-line distance.
2. **The garment sits high.** It hangs from that shoulder line, so the hem (CF +2.6, CB +1.4), waist notch (+2.3), V (+2.0) and neckband at CB (−1.4 below the nape) are all out by 1.4–2.6 cm.
3. **The back stands about 3.5 cm away at CB** around bust height.

**Tools and errors:**
- No dialogs and no timeouts.
- The avatar-import and fabric-colour tools refused this MD version, so I did both through the program's own scripting calls instead.
- Partial-edge sewing is not available, which is why I added the back match point.
- One checkpoint's output was too large to display.

**Doubts:**
- The cloth is default physics, not a stretch jersey, so everything to do with stretch, standing away and riding up is uncertain.
- The dart folds face outward.
- The neckband went on in a separate second stage.
- Stay tape and hem allowance are not modelled.
- I did not check the back neck easing.