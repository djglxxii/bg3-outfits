# Might Maiden Body Type 1 bodice drape

2026-12-10. This review covers the standard and fuller Body Type 1 upper bodice at a static Marvelous Designer fitting. See the [two-fit comparison](might-maiden-bt1-tapered-comparison.png).

| Fit | Native archive | Solver and frame-450 measurements | Finished workbench and captures |
| --- | --- | --- | --- |
| Standard | [draped.zprj](../../../reference/game/might-maiden/md/standard/run-tapered-stand/draped.zprj) | [Sewing log](../../../reference/game/might-maiden/md/standard/run-tapered-stand/md-run.json) · [Drape inspection](../../../reference/game/might-maiden/md/standard/run-tapered-stand/inspection-450.json) | [review-tapered-finished](../../../reference/game/might-maiden/md/standard/run-tapered-stand/review-tapered-finished/) |
| Fuller | [draped.zprj](../../../reference/game/might-maiden/md/fuller/run-tapered-stand/draped.zprj) | [Sewing log](../../../reference/game/might-maiden/md/fuller/run-tapered-stand/md-run.json) · [Drape inspection](../../../reference/game/might-maiden/md/fuller/run-tapered-stand/inspection-450.json) | [review-tapered-finished](../../../reference/game/might-maiden/md/fuller/run-tapered-stand/review-tapered-finished/) |

## Design

The stretch-knit bodice is the upper portion of the camp-clothes leotard. Flat-cut front and back panels form the fitted torso and its oval opening. Set-in sleeves cover the arms to the planned gauntlet overlap. The tapered mock-neck stand is one continuous curved band, turned at the top and open at the centre-back zipper. The 35 mm flat stand has a nominal upper-to-base ratio of 92.5% [mine]. Temporary waist stays held the natural-waist join at 1,200 mm [measured] during the fitting.

## Fit

The panels, sleeves and collar fit close. The fuller form measures 87.7 mm more around the bust [measured]. The side seams were taken in by 29 mm per panel on standard and 44 mm on fuller at the widest point of the trial's side-seam adjustment [mine]. Both rest drapes show shallow knit folds at the elbows. The joined, skinned leotard will establish how the elbows and wrists move under the gauntlets.

The native archive cross-check independently verified the frame-450 cloth and avatar for each fit. Each has one connected collar and 24 sewing groups. The four neckline pairs have 20, 19, 19 and 20 coincident vertex pairs, and the simulated closed centre back has nine coincident pairs on the stand. The scaled flat draft measures 361.40 mm at the base and 335.55 mm at the upper edge. Worn base lengths are 459.16 mm standard and 473.29 mm fuller, and worn upper edges measure 362.61 and 368.61 mm respectively. The stretch is distributed around the collar and is strongest at the front. Minimum collar clearance is 4.19 mm standard and 3.30 mm fuller [measured].

The 24 groups yield 595 welded seam edges on each imported bodice. Both native sheets and finished shells have zero self or avatar intersections in rest pose. The shells have 117,094 and 117,706 edges respectively. Each edge has two incident faces, and all triangles have positive area. Both have 100% back-layer coverage at 1.4 mm median separation and zero local dent clusters. The zipper also passes construction on both fits, with 97.5% and 97.4% back-layer coverage at 0.74 mm median separation. See `construction.json`, `construction-check.json`, `topology.log` and `dents.json` in each finished review folder.

## Construction

| Piece | Fit | Attachment and overlap | Thickness [measured] | Edge finish |
| --- | --- | --- | --- | --- |
| Left front | Close | Sewn at shoulder, side, armscye, collar and centre front above and below the opening | 1.50–2.50 mm | Rounded binding at the opening, fitted lower seam edge |
| Right front | Close | Sewn at shoulder, side, armscye, collar and centre front above and below the opening | 1.50–2.50 mm | Rounded binding at the opening, fitted lower seam edge |
| Left back | Close | Sewn at shoulder, side, armscye and collar, lying over the left zipper tape at centre back | 1.50–2.50 mm | Turned centre-back lip, fitted lower seam edge |
| Right back | Close | Sewn at shoulder, side, armscye and collar, lying over the right zipper tape at centre back | 1.50–2.50 mm | Turned centre-back lip, fitted lower seam edge |
| Left sleeve front | Close | Set into the front armhole, sewn around to the rear half | 1.50–2.40 mm | Rounded doubled cuff hem |
| Left sleeve back | Close | Set into the rear armhole, sewn around to the front half | 1.50–2.40 mm | Rounded doubled cuff hem |
| Right sleeve front | Close | Set into the front armhole, sewn around to the rear half | 1.50–2.40 mm | Rounded doubled cuff hem |
| Right sleeve back | Close | Set into the rear armhole, sewn around to the front half | 1.50–2.40 mm | Rounded doubled cuff hem |
| Continuous tapered stand | Close | Sewn along four neckline edges as one piece, with a turned lip over each zipper tape at centre back | 2.50 mm | Rounded folded upper edge and two finished zipper lips |
| Zipper tape | Close | Under both centre-back lips along the closed zipper | 0.55 mm | Closed edges, runs from the waist join to the top edge of the collar |
| Zipper coil | Close | Sits centered between the lips, against the tape | 0.85 mm | Closed edges, runs from the waist join to the top stops |
| Zipper slider and pull | Close | Slider rides on the coil. The pull seats on the slider body | 4.80 mm at the slider and 1.60 mm at the pull | Closed edges |
| Zipper stops | Close | One stop seated over each coil end | 1.30 mm | Closed edges |

## Opening

The centre-back zipper opens the stand and bodice down to the waist join in the fitting. Each turned cloth lip covers its backing tape. The coil rows close below the slider and part above it in the illustrative open view. The centre-back opening measures 384.5 mm end to end on standard and 382.1 mm on fuller [measured]. Full zipper travel and entry over the hips will be checked when the lower shell is joined.

## Independent review

The first review of the tapered drape (`review-tapered-450`) found the continuous collar sound, with lift along the upper window binding and slight ripples between the upper zipper and rear armhole. The illustrative fuller zipper lips appeared closed and the armhole needed an inside view.

- Pressed the upper binding and the cloth above it together. Centre clearance measured along a front-to-back ray fell from 6.98 to 2.85 mm on standard and from 7.01 to 3.24 mm on fuller. The rim's forward projection relative to the cloth 8 mm above fell from 5.95 to 3.14 mm and from 5.89 to 3.59 mm respectively.
- Relaxed the upper-back panels with the collar, armhole and zipper joins held in place. The 95th-percentile deviation along the local normal fell from 0.38 to 0.27 mm on standard and from 0.43 to 0.28 mm on fuller.
- Opened the lips from the fitted zipper path at each height, carrying each tape and coil with its cloth edge. The labeled `partly-open-closure.png` shows the split and lowered slider. The closed slider remains visible in `pieces-slider.png`.
- Added both `inside-*-sleeve-to-armhole.png` views through the finished shell, alongside the layer-coloured armhole and cuff sections and the oblique underarm raking tiles. The shell verifies continuous welded joins, a full inner layer and closed cuff and window edges. Exact seam allowances are beyond what the fitting views show.

Fresh eyes cleared both fits for the static comparison. The rounded upper binding still projects slightly and shows no visible gap on the form. The upper-back highlights read as shallow folds and the sleeve-to-armhole joins read as continuous. The reviewer observed that the source has a higher, closer collar and a shallower, rounder oval. Surface seam detail, knit texture, motion and full zipper travel remain for the joined assembly.
