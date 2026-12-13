# Marvelous Designer tee study (2026-12-12)

This was a study, not production work. The question was how to make a fitted knit V-neck tee properly in Marvelous
Designer (MD 2025.2, CPU only) on the HUM_F rest-pose body, and why drapes v1 to v6c of the Tangerine Tide tee kept
their faults. Each drape changes one thing from v6c and is measured and rendered the same way as
`tee-drape-v1.json`. Labels: **[measured]** means read off a drape, the body or MD's files; **[mine]** means my own
judgement or a trade norm I am quoting from memory, not checked against a source.

Working files are in `reference/game/tangerine-tide/md/tee-study/` (git-ignored): one folder per drape with its
pattern, pieces, the MD project, the OBJs, `measure-<tag>.json`, `extra-<tag>.json` and the renders. `table.json` and
`fold-same-metric.json` hold the summary numbers. The scripts are `tools/study_md_tee_pattern.py` (a copy of the
draft with study switches), `tools/study_md_tee_run.py` (form, pieces, drape, measure, table),
`tools/study_md_tee_mdblock.py` and `tools/study_md_tee_sheet.py`. The contact sheet is `md-tee-study.png`.

## 1. What a proven tee looks like

MD ships a women's set-in T-shirt block (`C:\Users\Public\Documents\MarvelousDesigner\New Assets\Modular Library\Style
Presets\Women\Basic Shirts\Set-In_*.zmod`, with Drop Shoulder and Raglan variants). It is a **V-neck** short-sleeve
tee with a rib band. `import_api.ImportFile` loads a .zmod without a dialog. I read its pattern and draped it,
unchanged, on MD's own avatar FV2.1_Mia in her default pose (MD's arrangement, MD's fabric, particle distance 10 mm,
1200 frames, 15 s). Mia's arms hang 53.8° below horizontal. Ours hang 33.7° below horizontal.

| Quantity | Ours (v6c) | MD's block | Should be | Source |
| --- | --- | --- | --- | --- |
| Ease at the bust | -15 % (front locally +27 % stretch, back +4 %) | +4 % (pattern 900 on bust 866) | 0 to -5 % for fitted jersey, more only for compression wear | MD block [measured]; norm [mine] |
| Armhole length, front / back | 214 / 188 (front longer) | 201.5 / 223.2 (back longer) | back 10 to 20 mm longer than front | MD block [measured]; norm [mine] |
| Armhole depth, shoulder point to underarm, flat | 164.9 | front 164.4, back 199.9 | knit underarm 0 to 15 mm below the armpit | MD block [measured]; norm [mine] |
| Sleeve cap height | 83.6 (0.21 x armhole) | 121.3 (0.29 x armhole) | 0.25 to 0.30 x armhole for a fitted knit, 0.15 to 0.22 casual | MD block [measured]; norm [mine] |
| Sleeve width at underarm | 355.4 (+13 % on biceps 314.6) | 300.1 | about the biceps, -3 to +10 % | MD block [measured]; norm [mine] |
| Cap ease (cap minus armhole) | 0 | -12 mm (cap 2.9 % shorter) | 0 or slightly negative in a knit | MD block [measured]; norm [mine] |
| Underarm seam (short sleeve) | 65.4 | 55.8 | as long as the hem needs; at least about 50 [mine] | |
| Side seam, front minus back | 0 (SIDE_TAKE on both) | +6 mm eased into the front | small front ease | MD block [measured] |
| Neck finish | V painted, no band | rib band 514.5 on a 518.8 neckline (0.99) | V band about 1:1 along the V, shorter at the back neck | MD block [measured]; norm [mine] |
| Particle distance | 7 | 10 | see E6: 7 is enough | |

Mia's biceps could not be measured reliably from her mesh (the arm's material runs into the shoulder), so the
block's sleeve ease against her arm is unknown.

## 2. The experiments

Numbers are at frame 1200. "Under the arm" is the original measure (z 128 to 138, max/p95 of the fold depth in mm).
"REF band" is one metric applied to all the drapes and to MD's block: the 130 mm below the garment's own underarm
point, 55 to 125° round from the front. The other columns are as in `tee-drape-v1.json`. Under the arm, the bust dip
and the V are the faults that stayed in v6c. The hem held at 115.91 cm with 1.9 mm spread and there were 0
crossings in every drape, so those columns are left out.

| Drape | Change | Under arm L / R max (p95) | REF band L / R max (p95) | Bust dip at 137 / 139.6 | V bow L / R | V point | Front bust stretch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REF | MD's block on Mia, unchanged | n/a | 1.9 (0.4) / 4.4 (1.2) | n/a | n/a | n/a | n/a |
| v6c | original | 5.11 (2.94) / 5.47 (3.59) | | 2.1 / 2.3 | 6.1 / 6.2 | 145.74 | 27.1 % |
| E1 | v6c re-run | 5.09 (2.94) / 5.43 (3.54) | 5.4 (2.9) / 5.9 (3.5) | 1.8 / 2.8 | 6.1 / 6.1 | 145.73 | 27.1 % |
| E2 | sleeve drafted to the pose: cap 49.5, width 386, underarm 99.5 | 6.62 (4.13) / 7.51 (4.40) | 6.1 (3.6) / 7.1 (3.9) | 1.9 / 2.8 | 5.9 / 5.7 | 145.76 | 26.7 % |
| E2b | high cap 117 (0.29 x armhole), width solved 308 (-2 %) | **4.41 (2.89) / 4.16 (2.81)** | 4.7 (3.1) / 4.4 (2.9) | 2.2 / 2.4 | 6.8 / 6.9 | 145.90 | 29.7 % |
| E4 | bust stretch 15 to 8 % | 7.92 (3.33) / 7.97 (2.54) | 17.8 (6.6) / 15.1 (4.2) | 2.5 / 2.1 | 5.9 / 5.9 | 145.77 | 24.5 % |
| E5 | draping form without the centre bridge | 5.41 (3.05) / 5.39 (2.99) | 4.9 (3.1) / 5.1 (3.0) | **6.2 / 12.5** | 6.1 / 6.2 | 145.82 | 26.8 % |
| E6 | particles 7 to 4 mm from frame 600 (100k triangles) | 5.34 (3.34) / 5.22 (3.41) | 5.4 (2.9) / 7.8 (3.5) | 1.9 / 2.1 | 5.9 / 6.0 | 145.79 | 27.3 % |
| E7 | tug: gravity x3 for frames 600 to 900, then released | 5.22 (3.10) / 5.62 (3.57) | 5.5 (3.1) / 7.0 (3.5) | 2.0 / 2.3 | 6.0 / 6.0 | 145.76 | 27.4 % |
| E8 | E2b + E5 + V edges elastic at 0.95 | 4.50 (2.85) / 4.65 (3.02) | 4.7 (3.0) / 4.5 (3.1) | 9.7 / 17.1 | 7.6 / 7.7 | **148.06** | 31.2 % |

Other columns [measured]:

- L/R difference: p95 0.5 to 1.5 mm in every drape. The max of about 12.7 mm sits at the hem in every drape, which
  points to the hem hold strips rather than the garment.
- Noise (sigma 8 mm, front belly and lower back): rms 0.08 to 0.25 mm everywhere. The finer mesh did not change it.
- Sleeve ends: E2b's sleeve underside rode up to s 84 (target 112). Its underarm seam is only 32 mm long because the
  hem width stayed at 317 while the sleeve narrowed to 308.

E1 reproduces v6c to within 0.1 mm on every measure, so the set-up holds.

E4 is not a clean single change. With less stretch the pattern gets wider, so the armholes grow from 402 to 421 mm,
and the block sleeve's cap rises with them from 83.6 to 101.4 mm. The draft couples the two.

E7 did act on the cloth. During the pulse the cloth dropped up to 6 mm (mean 0.45 mm). By frame 1200 it was back to
within 0.75 mm (p95). The drape is an equilibrium, not leftover history.

## 3. What mattered, ranked

1. **The sleeve cap was too low for the sleeve's width.** E2b's MD-block proportions (cap 0.29 x armhole, sleeve near
   the biceps) cut the under-arm folds by 15 to 23 % (max 5.1/5.4 down to 4.4/4.2). The opposite direction, a lower
   cap and a wider sleeve drafted to the arm's pose (E2, my own hypothesis), made them worse (6.6/7.5). The user's
   suspicion was right. Mine was wrong: a wide, low cap puts more cloth under a lowered arm, and the cloth stacks there.
2. **The bra form's centre bridge made the "bar".** Without it (E5), the cloth dips 12.5 mm between the breasts at
   z 139.6 (2.8 mm with the bridge) and the front reads as two breasts. It had no effect under the arm.
3. **The dartless front over a very large bust is what is left** [mine, from the evidence]. Bust minus underbust is
   207 mm. In every drape the front stretched 24 to 31 % across the bust while the back stretched 4 %. Every drape
   keeps the same diagonal drag lines, running from the side of the bust to the underarm point. Taking negative ease
   out (E4) did not remove them. It added cloth that sagged at the underarm: the garment's underarm point dropped
   9 mm and the REF band max went to 15 to 18 mm. MD's own block on Mia (smaller bust, +4 % ease, back armhole longer
   than front) is three to seven times smoother in the same band (p95 0.4 to 1.2 against 2.4 to 3.9). Our armhole is
   longer in front than at the back, the reverse of the block, because the front was widened over the bust instead of
   shaped for it.

**Did not matter:** mesh size (E6: three times the triangles, the same folds, V and noise), the hem tug (E7), the
amount of negative ease taken on its own (E4), and left/right symmetry (already under 1.5 mm p95, so MD's symmetric
sewing is not needed). The noise in fault (d) measures about 0.1 mm rms: it is not in the geometry at this scale. I
think it was shading on 7 mm triangles [mine].

**Not solved:** the V edge bows out 6 to 7 mm in every drape. Making the V edges elastic at 0.95 (E8) lifted the V
point 23 mm and the bow grew to 7.6 mm. MD's elastic seems to shorten the edge on top of the piece's shrinkage, so
the edge pulled up far more than 5 %. I think the bow comes from the cross-chest stretch in point 3 pulling the
edge's middle sideways [mine]. A stay tape is the wrong tool for it; bust shaping is the likely cure.

## 4. What cannot be fixed in MD for this body, and what was not tested

- **E3, draping arms-down and then posing to the rest pose, was not possible.** MD cannot pose an OBJ avatar through
  this API, and our avatar is a fixed mesh in the game's rest pose. The drape has to be made in the pose the mesh is
  skinned in.
- **MD's block on our avatar was not tested.** A loaded block is placed by the arrangement points of MD's own
  avatars. Our OBJ avatar has none, and the API has no call to place a piece in 3D. The route would be to export the
  block as DXF and convert it to our pattern format.
- **Not tried, for lack of drapes:** Fitting quality (`SetSimulationQuality(2, 0)`); a front with bust shaping (a
  side bust dart, or a knit full-bust adjustment with the extra length gathered into the side seam); a partial
  centre bridge.
- **Limits of the body and pose** [mine]: the arms are 34° below horizontal and the bust differential is very large.
  A dartless jersey front will show drag lines from bust to underarm on this body in MD, and would do so in real
  jersey too. Bust shaping should reduce them; the pose cannot be changed.

## 5. Recipe: a fitted knit tee in MD on a BG3 body

1. **Measure the body** on the rest-pose mesh: bust (on the tape), underbust, waist, hem girth, armpit height,
   shoulder point, armhole round the skin, biceps, and the arm's angle. If bust minus underbust is over about 100 mm
   [mine], plan bust shaping (step 3).
2. **Start from a proven block, not a pattern made up from the body.** Use MD's Set-In tee block's proportions (or
   load it and read it): chest 0 to -5 % on the bust, never -15 %. The back armhole is longer than the front. The
   underarm sits 0 to 15 mm below the armpit.
3. **Shape the front for the bust.** Do not widen the front to cover the bust; the front's stretch across the bust
   should stay near the back's (within about 10 points) [mine]. This step is a hypothesis to test first; it was not
   tested here.
4. **Draft the sleeve from the armhole:** cap height 0.28 to 0.30 x armhole length (E2b, the MD block). Solve the
   width to the armhole; it lands near the biceps (-3 to +5 %). Make the cap 0 to 3 % shorter than the armhole. Then
   narrow the hem so the underarm seam is at least about 50 mm, or the sleeve's underside rides up (E2b: 32 mm, up to
   s 84 against 112).
5. **The draping body:** the true body with the nipples domed, or the cups only. No centre bridge (E5). If a bra
   look is wanted, try a partial bridge set well behind the tape: the depth is untested.
6. **MD settings:** interlock knit (V2_Cut_Sew_Knit_DoubleKnit_Interlock_1), particle distance 7 mm (4 mm buys
   nothing), Normal quality on the CPU. Sew by position from traced pieces, shrink back to the cut size, hold the hem
   with frozen strips, 1200 frames (about 40 s). No tug.
7. **Check, on the built mesh:** REF-band fold p95 near MD's own block (about 1 mm) [my target]; bust dip clearly
   above 0 (two forms, not a bar); V bow within about 2 mm [my target]; L/R p95 under 1 mm; 0 crossings; the sleeve
   ends at their targets; front and back stretch across the bust within about 10 points of each other [mine].

## Round 2 (2026-12-12): bust shaping, ease, the V edge, Fitting quality

Six drapes, each one change from the round's baseline R0 (E2b's high cap and narrow sleeve on E5's form without the
centre bridge). Everything else as in round 1: interlock, particle distance 7 mm, Normal quality, hem held at 115.9,
1200 frames, the same measure and the same REF band. Working files are in
`reference/game/tangerine-tide/md/tee-study/round2/<tag>/` (git-ignored); `table.json` and `fold-same-metric.json`
there. Scripts: the study switches added to `tools/study_md_tee_pattern.py` (SHOULDER_FWD, ACROSS_F_ADD, SPLIT_BLEND,
V_PRECURVE; `TEE_STUDY_ROUND=round2` sends every output to `round2/`), a final-settle quality switch in
`tools/study_md_tee_run.py` (`q2=2 q2_at=900`), `tools/study_md_tee_r2.py` (REF band and front/back stretch table),
`tools/study_md_tee_vedge.py` and `tools/study_md_tee_vstrain.py` (the V edge's length and the cloth's strain beside it),
`tools/study_md_tee_r2cmp.py` (quick side-by-sides), and `round2/run_one.sh` (draft, pieces, drape, measure for one tag).
The contact sheet is `md-tee-study-round2.png`. No dialogs were closed by the watcher in any run (the dialogs folder
stayed empty).

### The drapes and their patterns

| Tag | Change | Pattern numbers [measured on the draft] |
| --- | --- | --- |
| R0 | E2b + E5 | bust stretch 15 %; front half 212.4 / back half 196.4 at the bust (front 16 mm wider); armhole F/B 214.4 / 187.5; cap 117, sleeve 308 |
| R1 | bust shared between front and back, front armhole shorter than back | above 136 cm the front/back split is the form's own (front arc 274.2, back 195.3, each / 1.15): front half 238.7, back 170.2, so both are planned at about 15 %; blended from 132 to 136, unchanged below. Shoulder seam moved 25 mm forward on the flat and the front armhole's half-way width 12 mm wider (less scoop): armhole F/B 189.6 / 197.4. Cap 112 (0.29 x 387), sleeve 298 (-5 % on the biceps). Side seam front 283.7 against back 274.5: 9.2 mm eased in, no dart |
| R2 | R1 at the MD block's ease: bust stretch 15 to 5 % (ease -5 %) | front half 261.5, back 186.4 at the bust; armhole F/B 192.0 / 203.6 (rebalanced, shoulder 25, across +22); cap 115, sleeve 304; side seam 294.6 / 272.7: 22 mm eased |
| R3 | R1 + the V edge pre-curved 6 mm toward the opening at its middle (a parabola on the flat) | V edge 134.0 (straight 133.2) |
| R4 | R3 + Fitting quality (`SetSimulationQuality(2, 0)`) for frames 900-1200 | as R3; the last 300 frames took 35 s instead of 10 |
| R5 | R3 without the armhole balance (no shoulder shift, no across change): the split alone | armhole F/B 237.0 / 173.7; cap 119, sleeve 313 |

### The numbers [all measured, frame 1200]

Hem 115.91 / 1.9 mm spread and L-R max about 12.7 mm (at the hem holders) in every drape, as in round 1. Bust
stretch is the measure's "underbust to underarm" region; "across" is the median stretch across the grain.

| Drape | Under arm L / R max (p95) | REF band L / R max (p95) | Bust stretch across F / B (area F / B) | V bow L / R | V point / band | Bust dip 137 / 139.6 | Self-crossings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REF (round 1) | n/a | 1.9 (0.4) / 4.4 (1.2) | n/a | n/a | n/a | n/a | |
| R0 | 4.30 (2.90) / 4.77 (2.73) | 4.9 (3.3) / 4.3 (2.9) | 24.9 / 2.1 (29.4 / 5.3) | 7.4 / 7.1 | 146.01 / 143.35 | 6.5 / 13.7 | 0 |
| R1 | **3.14 (2.33) / 3.30 (2.01)** | **3.5 (2.0) / 3.1 (1.9)** | 17.6 / 4.3 (25.3 / 5.3) | 5.3 / 4.6 | 145.89 / 143.53 | 7.4 / 14.2 | 1 |
| R2 | 3.96 (1.65) / 3.59 (1.57) | 9.9 (3.6) / 11.8 (3.2) | 10.8 / 2.7 (20.1 / 4.1) | 4.2 / 4.1 | 145.99 / 143.61 | 8.2 / 15.2 | 0 |
| R3 | 3.21 (2.30) / 3.32 (2.03) | 3.4 (2.0) / 3.0 (1.9) | 17.8 / 4.4 (25.3 / 5.4) | **1.9 / 1.6** | 145.94 / 143.54 | 8.0 / 14.7 | 1 |
| R4 | 3.28 (2.43) / 3.32 (2.23) | 3.4 (2.1) / 3.4 (2.0) | 18.8 / 4.4 (23.8 / 6.1) | 2.2 / 2.1 | 145.90 / 143.53 | 6.7 / 13.0 | 0 |
| R5 | 3.91 (2.54) / 3.94 (2.38) | 4.6 (2.1) / 4.7 (2.1) | 19.4 / 3.6 (26.0 / 6.1) | 3.6 / 2.9 | 146.22 / 143.47 | 7.4 / 14.2 | 0 |

The V edge itself [measured, `vedge-<tag>.json`, `vstrain-<tag>.json`]: in every drape the free V edge is 19 to 24 %
longer in 3D than on the flat (R0 185 against 150; R3 161 against 134), and the cloth within 20 mm of it is stretched
17 to 21 % along the edge and drawn in 8 to 10 % square to it (the strain is read from MD's UVs scaled to the draft by
the bounding box, so take it to about +-3 points; the edge lengths need no scaling).

R0 was not re-run. It is a combination round 1 never draped, so there was nothing to reproduce; its numbers sit where
E2b (under the arm 4.4/4.2) and E5 (bust dip 6.2/12.5) put them, within 0.6 mm, and round 1's E1 showed the set-up
repeats to 0.1 mm.

### What mattered, ranked

1. **Sharing the bust between front and back, with the front armhole shorter than the back (R1).** Under the arm max
   4.3/4.8 to 3.1/3.3 (-27 to -31 %), REF band p95 3.3/2.9 to 2.0/1.9, and the diagonal drag lines from bust to
   underarm are mostly gone in the renders (what is left is a short crease at the underarm seam itself). R5 splits
   the two halves of the change: the split alone gives 3.9/3.9, so about half the gain is the split and half the
   armhole balance [measured]. The cap and sleeve were re-solved to 0.29 x armhole in each, so the sleeve rule from
   round 1 held throughout.
2. **The V edge pre-curved by the measured bow (R3).** Bow 5.3/4.6 to 1.9/1.6 with nothing else moving (under the arm,
   stretch, V point all within 0.2 mm or 0.2 points of R1). About 3.2 mm of the 6 mm on the flat shows in 3D.
3. **The bow follows the cross-chest stretch** [measured, correlation over 3 drapes]: front across 25 / 18 / 11 % in
   R0 / R1 / R2 and bow 7.3 / 5.0 / 4.2. So less cross-chest tension straightens the V too, but on its own it does not
   get under 4 mm; the pre-curve does.

### What did not help, or made it worse

- **The MD block's ease on this body (R2, 5 % instead of 15 %)** lowered the p95 under the arm (1.6) but put loose
  cloth at the underarm and puckers along the side seam, which now eases 22 mm: REF band max 9.9/11.8. The same as
  round 1's E4. On this bust a dartless front needs its 15 % [measured]; the MD block's +4 % ease belongs to Mia's
  smaller bust [mine].
- **Fitting quality for the settle (R4):** no change under the arm (3.3/3.3) or the V (within 0.3 mm); front and back
  fold max fell 0.3 to 0.4 mm and L-R p95 to 0.54. Not worth 3.5 times the settle time for this garment [mine].
- **The split did not equalise the measured stretch.** Planned 15 / 15 % (R1), measured across 17.6 / 4.3 %: the gap
  fell from 23 to 13 points and no further, short of the 5 asked for. Moving 26 mm a half from the back to the front
  moved only 7 points of stretch. I think the dome of the bust needs area stretch on the front whatever its width,
  and the side seam settles where the front pulls it [mine; the side seam's position on the body was not measured].

### Not tested, and why

- **A self-fabric neckband (85-90 % of the edge):** MD's API has no tape or bond on an edge (searched the docs:
  "tape", "bond", "fusing"), and a band needs a new 3D placement routine in `tangerine_tide_md_tee.pieces`, which this
  study may not change. The edge measurement also argues against it as the cure: the edge is already 20 % longer in
  3D than its pattern, so a band shorter than the edge would add tension along it, as the 0.95 elastic did in E8 (V
  point up 23 mm, bow worse) [mine]. A band is still how a real tee is finished; if it is built, size it to the
  draped edge, not the flat one.
- **MD's tee block on our avatar:** not cheap. It means converting MD's four pieces to our patternlib format with our
  edge names, scaling them from Mia's 866 mm bust to our 936 with a 207 mm bust-to-underbust difference (scaling
  alone does not make that), and placing them with our moulage placer. R2 is the nearest proxy (MD's ease, back
  armhole longer, cap 0.29) and it says the block's ease does not suit this body. So whether the remaining 2 mm p95 is
  our pattern or the body and pose stays open.

### Still unsolved

- **The crease at the underarm seam:** max about 3.2 mm, p95 2.0 in the REF band, against MD's block on Mia at 0.4 /
  1.2. Partly the pattern (R1 and R5 show the armhole balance still matters), and I think partly the pose: our arms
  are 34° below horizontal against Mia's 54°, and the drape cannot be made arms-down (round 1) [mine].
- **The front still stretches 18 % across the bust against the back's 4 %.** This is the body: a dartless knit front over
  a 207 mm bust difference [mine, from R1/R2/R5]. A dart (or a princess seam) would remove it, but the brief rules out
  a visible dart line.
- **The cloth beside the V edge is stretched about 20 % along it** in every drape. The pre-curve fixes the shape, not
  the strain. It does not show at clay scale, but a painted band along the V would be drawn out by that much [mine].
- R1 and R3 had one self-crossing face pair each (R4: 0); not located. I judge it negligible but it is not 0.

### Revised recipe (replaces round 1's steps 2, 3 and 7 where they differ)

1. **Measure the body** as before, and take the front and back half arcs on the tape line at the bust and underarm, split
   at the side seam you want.
2. **Widths:** the pattern girth = the form's girth / (1 + stretch). For a fitted jersey tee on a full bust keep about
   15 % at the bust (not the MD block's +4 % ease: R2), 1 % at the underbust bridge, 5-6 % at the waist and hip.
3. **Share the bust between front and back:** above the underbust, split each row's pattern width in proportion to the
   form's own front and back arcs (`FB_SPLIT="form"`), so both are planned at the same stretch; keep the round 1 split
   below the underbust and blend over about 4 cm (`SPLIT_BLEND=(132, 136)`). Ease the front's longer side seam into the
   back's (R1: 9 mm). No dart.
4. **Balance the armholes:** move the shoulder seam forward on the flat and widen the front armhole's half-way point
   until the back armhole is 5-15 mm longer than the front (R1: shoulder 25 mm forward, front across +12 mm: 190 / 197).
   This is worth as much as step 3 (R5).
5. **The sleeve:** cap height 0.29 x the total armhole; width solved to the armhole (lands at -5 to 0 % on the biceps);
   cap length equal to the armhole (round 1, unchanged).
6. **The V:** draft it, drape once, measure the bow, then bow the flat edge toward the opening by the bow + about 1 mm
   (R3: 6 mm for a 5 mm bow; 55 % shows in 3D). Expect the bow to scale with the front's cross-chest stretch.
7. **Draping body and settings:** the form without the centre bridge, interlock, particle distance 7, Normal quality,
   hem held, 1200 frames (round 1). Fitting quality is optional (R4: no gain under the arm or at the V).
8. **Checks on the drape:** REF band p95 about 2 mm on this body [measured best, R1/R3; MD's block on Mia: 0.4-1.2];
   V bow within 2 mm; bust dip above 0; 0 crossings; and read front and back stretch across the bust (expect the front
   10-15 points above the back on a full bust even with step 3, so do not chase it with more width).

## Round 3 (2026-12-12): hem at 116.9, the underarm crease, front/back balance, a real neckband

Six drapes, one change each from T0 (R3 with the hem moved to 116.9 cm, the outfit's tuck). Everything else as in
round 2: interlock, particle distance 7 mm, Normal quality, hem held by frozen strips (now at z 116.9), 1200 frames.
Working files are in `reference/game/tangerine-tide/md/tee-study/round3/<tag>/` (git-ignored; `table.json`,
`fold-same-metric.json`, `run_one.sh`, `run_band.sh`). New study scripts: `tools/study_md_tee_r3.py` (round 2's table
pointed at round 3), `study_md_tee_r3locate.py` (where the self-crossings are, and crossings with the true body, band
included), `study_md_tee_band.py` (band placement, drape, band numbers), `study_md_tee_r3vline.py` (how straight the V's
sides are), `study_md_tee_r3hull.py` (hull depth at the cleavage, sternum, small of the back), `study_md_tee_r3render.py`
and `study_md_tee_r3sheet.py`. New switches in `study_md_tee_pattern.py`: `FB_EXTRA`, `BAND_RATIO`, `BAND_GAP`. Sheet:
`md-tee-round3.png`, renders in `md-tee-round3/`. The dialog watcher closed nothing in any run (the folder stayed empty).

### The drapes [all measured, frame 1200]

| Tag | Change | Under arm L / R max (p95) | REF band L / R max/p95 | Across bust F / B % | Back fold max | V | Self-x | Kept? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T0 | R3, hem 116.9 (hold strips at 116.9) | 3.22 (2.14) / 3.39 (2.01) | 3.2/2.0, 3.5/1.9 | 17.6 / 4.4 | 2.39 | point 146.12, band point 143.71, bow 1.9/1.7 | 0 | base |
| T1 | no side take (underarm point 8 mm higher on the flat) | 2.78 (2.02) / 3.31 (1.78) | 3.1/1.9, 3.4/1.8 | 17.8 / 4.8 | 3.29 | as T0 | 1 | no |
| T2 | cap 104 (0.27 x armhole), cap 10 mm short of the armhole, so the sleeve stays narrow (298) | 3.03 (2.19) / 3.42 (2.04) | 3.2/2.0, 3.2/1.9 | 17.8 / 4.3 | 2.65 | as T0 | 0 | no |
| T3 | 15 mm more bust width to each front half (from the back), armholes rebalanced (shoulder 30, across +16, cap 113) | 7.08 (3.59) / 6.53 (0.84) | 8.3/2.7, 4.4/1.1 | 15.2 / 3.3 | 2.12 (front 6.53) | point 146.46 | 0 | no |
| T4 | neckband, seam edge 93 % of the neck seam line | 3.25 (2.16) / 3.03 (2.15) | 3.1/2.0, 3.3/1.9 | 18.0 / 4.5 | 1.35 | opening 146.62, seam (painted band's point) 142.84 | 0 | replaced by T5 |
| T5 | neckband at 95 % | 2.94 (2.20) / 3.13 (1.94) | 3.1/2.0, 3.1/1.9 | 17.7 / 4.7 | 3.16 | opening 146.57, seam 142.85 | 0 | **final** |

Hem 116.92 / spread 1.9 mm in every drape. L-R max 12.2 at the hem holders as before.

### What each change did

- **Hem to 116.9 (T0):** everything above the waist within 0.2 mm of R3. The back got a little busier at the waist
  (back fold max 1.0 in R3, 2.4 in T0; noise 0.14 to 0.31 mm rms). The back fold max then read 1.35 / 2.39 / 2.65 / 3.16
  across T0, T2, T4, T5, which change nothing at the back: it is run-to-run scatter of 1-3 mm, a low, soft fold at the
  small of the back (z 121-127, 225-230 deg) [measured], not a pattern fault [mine].
- **The self-crossing of R1/R3, located:** one face pair inside the left sleeve at the crown of the cap (z 153.0, x 161,
  the shoulder point; R1 the same place). It did not come back in T0, T2-T5 (T1 had one again). It is chaotic, at the
  cap's top, not a pattern feature [mine].
- **The underarm crease (T1, T2): did not move.** Raising the underarm point 8 mm (T1) and a lower cap with the sleeve
  kept narrow (T2) each changed the max under the arm by 0.1-0.4 mm and the pictures not at all; T1 added a crossing and
  a busier back. The crease is in the torso cloth at z 132.5-134.5 at the side seam, a short diagonal fold just below
  where the front's eased side seam turns at its 134 cm corner (the corner between side_lower and side_upper, where 9 mm
  of front length is eased into the back) [measured position; the cause is my hypothesis, not tested]. It is not under
  the sleeve and not at the four-seam point.
- **More width to the front (T3): worse.** The front's stretch fell 2.5 points (17.6 to 15.2) and the back's fell too;
  the drape went lopsided (L-R p95 11.9), with 6.5-7 mm folds at the front side. As round 2 found, moving width does not
  equalise the stretch on this bust: the side seam slides. No second try.
- **The neckband (T4, T5): works, first try.** The neck is cut back to the painted band's inner line (20 mm square to
  the edge on the flat), and a straight 20 mm band (outer layer, its free edge the fold, stretch along its length) is
  sewn to the V, the back neck and the V, its two ends mitred and sewn together on the centre front. Placement: the cut
  pieces and the band are put where they lie on the uncut pieces' placement, the band 6 mm short of its seam (the gap
  carried along the seam near the V so the mitre stays on its own side of the fold), the step between the front's and
  the back's placement shared out over 30 mm at each shoulder seam. The band is the blue band: nothing is painted at the
  neck any more.

### The final drape, T5 [measured unless marked]

- Under the arm: her left max 2.94 / p95 2.20, her right 3.13 / 1.94 (z 134.4 / 132.4). REF band 3.1/2.0 and 3.1/1.9.
- Bust dip between the apexes 7.2 mm (z 137) / 14.1 (z 139.6): two forms, not a bar.
- Stretch across the bust front / back 17.7 / 4.7 % (area 25.1 / 5.2 %); stripe zone 7.0 / 4.3 %.
- The V: the opening's point (the band's fold) at 146.57 cm; the band's seam point, which is where the painted band's
  point was, at 142.85 (target 143.5: 6.5 mm low). The band's free edge between z 147.5 and 153.5 is within 0.29 / 0.35
  mm of a straight line on her left / right (a plain edge in T0: 0.47 / 0.68; R3 0.67 / 0.65), at 34.5 / 35.2 deg from
  vertical seen from the front (brief about 33). Round 2's chord "bow" reads 7.4 / 1.3 mm here, but on her left that is a
  small kink where the band crosses the shoulder seam, not the V's side.
- The band as draped: width 19.0 / 19.9 / 33 mm p5 / p50 / p95 (the p95 is the mitre, where the measure runs along the
  joint); its fold 10.5 % longer than cut and its seam 23.7 % longer (the neck seam line itself is stretched in 3D, as the
  plain edge was 19-24 % in round 2).
- Hem 116.92 cm, spread 1.9 mm; L-R p95 0.80, max 12.2 at the holders; noise 0.09 / 0.29 mm rms front / back.
- Crossings: 0 with itself, 0 with the true body (band included); avatar 0.
- Hull depth (cloth inside its own section's hull): cleavage (|x| < 30, z 135-144) 16.7 max / 15.2 p95; sternum (z 144-150)
  4.7 / 4.0; small of the back 3.7 / 2.1. The tee measure's own cleavage region reads 9.8 / 7.8.
- Stripe zone (z 121-135): front max 0.84 / p95 0.28 mm; back 3.16 / 1.27; sides 3.13 / 1.47.
- Sleeves end at s 117.8-119.1 on top and 77.5-80.4 underneath (target 100 / 112: the underside still rides up).

### Rules from round 3

1. A neckband is placed and sewn like any piece if the body's neck is cut back by the band's width first and the band is
   placed where it lies on the uncut piece (not by the body's own placer, which maps the new edge onto the old V line).
   Cut it 95 % of the neck seam line: at 93 % the fold stretched 20 % against 10.5 % at 95 % with no gain in the V.
2. With a band the V's sides come out straight (under 0.4 mm off a line) without any pre-curve on the band; the body's
   own V edge keeps round 2's pre-curve.
3. The band's mitre: the end cut at the V's angle to the fold on the flat (here 27.9 deg, so the fold edge is
   20 / tan 27.9 = 37.8 mm shorter at each end), the two ends sewn to each other.
4. Notch every corner that sits on a straight run of an outline (the band's shoulder-seam corners): without notches MD
   traced the band's long edge as one line and the band seams went unsewn.
5. Changing the armhole depth or the cap height (with the sleeve kept narrow) does not touch the crease below the
   underarm on this body; do not spend drapes there.

### Recipe changes

- Step 6 (the V) gains: **or sew a real band**, cut to 95 % of the seam line, mitred, the neck cut back by its width
  (rules 1-3). The band's point lands about 6 mm lower than the painted band's did with the same draft: lower the cut a
  little less (raise the cut line's point about 6 mm) when it is redrafted [mine, not draped].
- Step 3 (share the bust): confirmed as the limit. More front width (T3) makes it worse; the front keeps about 13 points
  more stretch than the back on this bust.

### Still unsolved

- **The crease below the underarm** (max about 3 mm, p95 2, at z 132-134.5 on the side seam): untouched by the armhole
  depth, the cap height and the sleeve width. Next to try [mine]: the side seam without its 134 cm corner and without the
  9 mm front ease (one smooth seam, equal lengths), then the stretch keys just under the bust (STRETCH_KEYS at 132-136),
  which change fastest exactly there.
- **The front stretches 18 % across the bust, the back 4-5 %.** Width cannot move it (T3); only shaping (a dart) would,
  and the brief rules that out.
- **The band's point is 6.5 mm low** (142.85 against 143.5), and there is a small pucker where the band crosses each
  shoulder seam and a shallow dent under the band at the centre back neck (visible in the back-neck close-up, not
  measured).
- **The cleavage**: the cloth lies 15-17 mm inside its section's hull between the breasts (the form without a centre
  bridge, chosen in round 1 for "two forms"). A real tee over a bra would bridge more [mine]; the bust points also show
  through as rounded nubs in the clay.
- The sleeve's underside still rides up to s 78-80 (target 112).
