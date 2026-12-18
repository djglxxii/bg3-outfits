I've stopped before putting the jacket on the figure. The job needs the leathers' stretch and bending stiffness raised, and that can only be done in the program's window. The pattern is fully cut, sewn and on its cloth, but nothing has been arranged or simulated yet, so there are no drape measurements (your items 4 and 5).

## The settings I need someone to set

**Where:** Object Browser → Fabric tab → select the fabric → Property Editor → Physical Property → Detail.

Two copies of V2_Leather_Full_Grain.zfab are in the scene, already named:
- **"Soft leather 1.1mm (V2_Leather_Full_Grain)"**: on all the body pieces and both sleeves.
- **"Firm leather 2mm (V2_Leather_Full_Grain)"**: on the collar, hem band and both cuffs.

Multiply what each field shows by the factor below. I read the file's own values from inside the .zfab so you can check you're on the right field. The program stores shear and bending in two forms, so I've given both; the window will show one of them.

| Field | File value | Soft leather | Firm leather |
|---|---|---|---|
| Stretch‑Weft | 64,835 | ×5 → 324,173 | ×5 → 324,173 |
| Stretch‑Warp | 78,001 | ×5 → 390,006 | ×5 → 390,006 |
| Shear‑Right (bias) | 108,517 (or 54,258) | ×5 → 542,583 (271,292) | ×5 → 542,583 (271,292) |
| Shear‑Left (bias) | 117,076 (or 58,538) | ×5 → 585,379 (292,689) | ×5 → 585,379 (292,689) |
| Bending‑Weft | 23,702 (or 7,545) | unchanged | ×3 → 71,106 (22,634) |
| Bending‑Warp | 96,244 (or 30,636) | unchanged | ×3 → 288,733 (91,907) |
| Bending‑Bias Right and Left | 21,064 (or 6,705) | unchanged | ×3 → 63,192 (20,115) |

- **Leave alone:** thickness (0.5 mm in the file), weight, buckling and friction.
- **If the window shows 0–99 slider numbers** instead of these values, don't multiply the slider number. Tell me what it shows and I'll work out the right positions.
- **Why not by script:** there is no setter for these values. I could only have reached them by patching the fabric file's binary block, and I couldn't read the result back to confirm it took, so I didn't.

After settling I'll check that no piece stretches more than about 5 % and raise the stiffness further if one does.

## What is built so far

**Saved:** working copy at `C:/Users/djgLXXII/AppData/Local/Temp/md-room-cwj2/jacket2-work-awaiting-leather-settings.zprj`, plus checkpoint `9c9f843bfa7e4f29b8e4e56125285cf1` taken before the cloth was assigned. The program is still open on this scene.

- **Figure:** loaded through `import_api.ImportOBJ` with the notes' options, as metres and Y up. Its arrangement points have the same numbers as in the notes. Figure surface friction is set to 0.6 and read back. Simulation is set to CPU and reads (0, 0).
- **Pieces:** 18 in all: 8 mirror pairs plus the collar and hem band as one piece each. They are drafted to the tailor's points. MD draws curves as a smooth spline through the points, and I matched it to 0.04 mm, so every match point lies on the drawn curve. Every line length agrees with my calculation to within 0.07 mm.
- **Seams:** 73 sewn, and all checked in the program's own listing for piece, line and direction.
- **Length differences across seams:** the largest is 1.2 mm. The tailor's lengths are measured point to point in straight lines, so the curves come out slightly longer:
  - front seam: strip 24.36, side‑front 24.48
  - side seam: 16.22 against 16.13
  - armhole parts against the sleeve head: front yoke 8.33 to 8.25, side‑front 4.43 to 4.35, underarm front 5.21 to 5.24; back 8.00 to 7.95, 5.95 to 5.94, 5.82 to 5.82
  - collar foot against neckline: 12.41 to 12.44 at the back, 13.34 to 13.35 at the front
  - shoulder: 11.40 both sides
  - hem band to body: 9.10, 6.34, 5.70 and 4.78, all exact
- **Cloth:** brown on both leathers, colour read back. Mesh fineness is 8 mm on the body and 5 mm on the sleeves, cuffs, collar and band.

## Decisions the pattern left open (so far)

1. **Which half is drafted:** I treated the drafted front strip, side‑front, underarm panel and front yoke as the wearer's left. The drafted back, back yoke, sleeve and cuff are the wearer's right. The right‑hand halves of the collar and hem band are the wearer's right.
2. **Match points added as corners on the drawn curve:**
   - on the sleeve head at the five marks (8.25 and 12.6 front, 7.95 and 13.89 back)
   - on the collar foot at centre back (the back yokes have a centre‑back seam, the collar doesn't)
   - on the hem band top at centre back
   - on the cuff top edge at each place where a pleat closes
3. **Pleats:** each is an edge tuck. Corners sit at each pleat's centre and at its centre ±1.07. The two halves are sewn to each other at the edge, so the outer line meets the inner line. There is an 8 cm fold line at each of the three lines, 18 per sleeve. The sleeve edge comes to 27.16. I spread it evenly onto the cuff's 27.19 sewing line in seven matched lengths. Without the fold‑angle import that section 5B relies on, I can't set which way each pleat lies, so I'm not asking for that setting; I'll report how they actually fall.
4. **Where the sleeve meets the cuff:** I put the cuff's closure at the inner line of the pleat at −2.7. That puts the sleeve's top line 1.63 from the underlap end instead of 1.50 at the snaps, 1.3 mm off. Matching it exactly would leave a 1.3 mm seam segment, finer than the mesh can sew. Along the cuff, the arc runs from the top line, round the front, under the arm and up the back, with the overlap on top.
5. **Cuff closure:** two internal lines on each cuff, both 6.0 long. The underlap end is sewn under the overlap at the end of the sewing line, and the overlap end is stitched down 2.98 in from the underlap end, a 3.0 lap.
6. **The tack:** a 0.5 cm seam joining the two front yokes' front edges just below the front neck points.
7. **Collar's rounded top corners:** radius 0.8, tangent 0.60 back from the corner. The straight front end becomes 4.66 plus the curve.
8. **Leaving the default cloth:** the program's own default fabric is still in the scene but has no pieces on it.

## Remarks on the draft

The sleeve's flat run beside each underarm seam is 5.43, so the unpleated stretch round the seam is 10.9 cm, more than the 6 stated. I cut the pleats where they're drawn.

## Bench notes so far

- **Spline:** `CreatePatternWithPoints` curve points follow a natural cubic spline spaced by the straight distance between points, one per line. Seam lengths come out longer than the tailor's straight‑line sums.
- **Internal lines:** `CreateInternalShapeWithPoints(piece, [(x,y,0),(x,y,0)], False)` makes a single line, which can end on the outline. Sew it with `AddSeamlinePairGroup(pA, lineA, pB, child, 0, dirA, dirB)`. In `list_sewings` the internal side shows no piece or line number.
- **Fabric stiffness:** no fabric stiffness API exists in 2025.2. The values sit in the .zfab file's `mapPhysical` block (`fSuK`, `fSvK`, `fRightShearK_v2`, `fLeftShearK_v2`, `fBuK_v2`, `fBvK_v2`, `fB*ShearK_v2`). Each is a 4‑byte float straight after its name, and readable with `zipfile` plus `struct`.
- **Figure friction:** `SetAvatarProperties` returns None; read the value back to confirm.

Once the stiffness is set, tell me and I'll arrange the pieces, settle the jacket on CPU, measure everything you listed, and save and export `jacket2.zprj` and `jacket2-draped.obj`.