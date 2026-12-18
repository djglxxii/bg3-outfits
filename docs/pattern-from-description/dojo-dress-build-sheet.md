# Kimono-style dress: build sheet, version 6 (approved 2026-12-16)

The translation pass (stage 4 of `process-flow.md`) of `dojo-dress-pattern-8.md`, 2026-12-16. Body Type 1 (HUM_F),
the body the tailor was measured on, arms 34 degrees below level. Heights above the floor in cm; "left" is the
wearer's left. No reuse look-up in this experiment, except the obi, which is the Dojo Outfit's own finished piece and
was given to the tailor as the sash.

Versions, each approved by the user at gate 5 on 2026-12-16:
- version 1, from pattern 3 (machinist run 1);
- version 2, from pattern 5 (run 2): the shaped front bands and the panel hems;
- version 3, from pattern 6 (run 3): the Side Front above 135;
- version 4, from pattern 7 (run 4, accepted as the bench control replay): the 0.45 cm layer allowed for;
- version 5: the panels as the game's simulated cloth (build 1.0.0.1, tested in game).

Version 6 (draft), marked **v6**, after the in-game test of build 1.0.0.1 and fitting report 4
(`dojo-dress-fault-4.md`). The user: the bodice "looks just like someone wearing a plastic Halloween costume", the
panels stuck to the legs with a free piece below them, "it really all needs to flow like the eternal dress does". A
re-drape in MD's softest dress crepe at the default friction kept the moulded bust (`projects/dojo-clothes/review/
soft-fabric-test.png`), so it was the cut. Pattern 8 is an easy fit: the cloth falls from the bust points, the sash
gathers the waist, and the panels are flared. Where a **v6** figure differs from an older one, the **v6** figure
rules. My check: every length recomputed from pattern 8's points matches the tailor's within 0.02.

## The numbers that define the look

| Part | Numbers (from the tailor) |
| --- | --- |
| Crossover | unchanged: left over right, sewn closed; the bands' edges cross at centre front at 129.5, just under the obi's top (130); each V edge straight from the neck point (7 out, 156.1) to the crossing; Inner Front, bands, V and J unchanged since v4 |
| Over the bust (**v6**) | across the bust points the fronts still lie on the figure with the 0.45 rest only (each front 18.27 against 17.25 of body); from each bust point the Side Front's princess edge is a straight line, angled 6 degrees out, to the waist, so the cloth drops from the point and bridges the crease; ease over the body 6.8 at 135, 13.4 at 133, 16.7 at 130 (the sash's top edge, 85 round, takes 1.3 of it) |
| Waist (**v6**) | each Side Front's waist edge cut 21.08 and gathered to 13.40 (ratio 1.57) between notches 1.0 in from each end; waist seam 67.84 round (front 39.98, back 27.86), 3.6 over the body plus the layer, for the sash to take in; the front 0.6 longer than a straight drop, so it blouses about 0.5 over the sash's top edge; back darts halved (1.5 at the waist, apex 14.3 up) |
| The strip and armhole (**v6**) | the strip between V and armhole back to pattern 6's width (0.4 to 0.6 narrower at 144 to 150); the front armhole edge one smooth curve (pattern 7's zigzag of up to 1.5 gone); both armhole edges leave the side seam square to it (they met at 235 degrees, the point that folded under); bottom at 134.65; front 24.91, back 25.10, 50.0 round |
| Neck, shoulders, bands | unchanged: back neck at 158; shoulders 5.29 and 5.90 (back eased 0.6); collar band 2.0, armhole edge 1.0, panel edges 1.5 |
| Panels (**v6**) | each a segment of a ring, so it hangs as a shallow cone with even flare; front: one piece on the fold, top arc 19.99 a half (radius 147.42), sides 64.50 along the radius, hem 62.20 at centre front; back: two halves with a straight centre-back seam, top arc 13.93 a half (radius 60.62), sides 65.10, centre back 65.30; hem expected at 61.0 above the floor all round (the tailor read my "61.0 below the waist" as the floor height we have always used, which is what I meant); expected off the body standing: front about 6 at the hip, 9 at mid-thigh, 15 at the hem; back about 2, 9 and 15, resting on the seat at 101 over a strip about 8 wide; side gaps about 4 at 116, 8 at 110, 17 at 101, 20 at 97 |

## The four bins

| Bin | Elements |
| --- | --- |
| **Keep as shape** | all bodice pieces as drafted, with the Side Fronts' gathers (**v6**) and the halved back darts; the crossover as sewn; the collar bands (upper and lower front bands, back neck band) on the V and neck edges; the flared panels (**v6**) |
| **Fake as shape** | nothing |
| **Paint** | the armhole binding (white 1.0 on the edge), the panel bands (white 1.5 on both faces, the mitres), the princess, centre-back and dart seam lines, the bar tack at the crossing, stitching; the satin and its floral pattern at the texture stage |
| **Drop** | the zip (**v6**: the tailor dropped it too; the left side seam is closed on the figure), the bands' facing layer (pattern 8's step 5.2 still sews an outer and a facing: each band stays one firm layer at its finished shape, as since v2), all seam allowances |

## Route for each part

| Part | Route | What it gets or does |
| --- | --- | --- |
| Bodice | **MD machinist** | The six bodice pieces, one layer, sewn as the tailor says (princess seams notch to notch, halved darts, centre back, shoulders with the back's 0.6 ease, both side seams), the left front laid over the right and sewn down from 129.5 to the waist. **v6:** each Side Front's waist edge gathered to 13.40 by sewing its 21.08 onto 13.40 of the front panel's top (open point 19). |
| Collar bands | **MD machinist**, with the bodice | unchanged: single firm layers at their finished shape (V2_Woven_Memory_1), sewn point for point before the drape. |
| Panels | **MD machinist**, with the bodice | **v6:** the flared front panel and the two back halves, one layer, sewn to the waist seam. |
| Sash stand-in (**v6**) | **MD machinist**, in the drape only | The cut now needs the sash to draw the waist in (3.6 of room, the gathers, the blousing over its top edge). A stiff closed band in the drape, 118.5 to 130, at the girths of the Dojo obi's inner face at each height, put on over the dress after it has hung (open point 18). Not brought in: the game's obi is `DJ_Obi`, rebuilt over the new drape at assembly. |
| Panels in movement | **game cloth**, at assembly (stage 8) | As v5 (a drawn mesh, a graded proxy, two-sided, rolled hem), but released as the Eternal Queen long backs are (`references/cloth.md` §1, "A long back that hangs to the calf", the user's example): skinned only to just under the obi, graded to free over about 7 cm by the hip joint, free below; the free part weighted over both legs evenly. The hold height is still set by measuring the last held rows against the body's colliders (§3); with the flare those rows should now clear them. The drive starts from what the in-game A/B picks (open point 13). |
| Obi | the Dojo Outfit's own `DJ_Obi`, rebuilt at assembly | Its recipe stands it off the hull of what it covers, so it follows the new waist. |
| All of it | assembly (stage 8) | thickness and closed edges by the bring-in, the obi rebuilt, skinned to the body; then the garment review with the fresh-eyes reviewer and the human and elf walk, run and sprint pose checks (stage 9). |

## Open points (each needs your answer before approval)

Answered in earlier versions and unchanged: the under-bust stay (dropped; pattern 8 needs none), the band stiffness
(V2_Woven_Memory_1), the settling cap (6,000 steps, stop and report), the 0.45 given to the machinist as the
tailor's assumption only, wind on, and what does not change in assembly.

13. **The in-game A/B of build 1.0.0.1** (close drive A, felt drive B). Not read yet: the panels were held too long
    to tell. Proposed: carry both drives into the next test build, with the new release, and read them there.
17. **The armhole under the arm.** Pattern 8 rebuilds the armhole's lower curve and keeps its depth (your choice at
    intake). Proposed: read the drape's stand-off and the idle pose check again before going back to the tailor.
18. **v6: the sash stand-in in the drape.** Proposed: a closed band of V2_Woven_Memory_1 [mine: the firmest woven
    file we have used], one layer, 11.5 tall, its girth at each height the Dojo obi's inner face (to be measured from
    `DJ_Obi`, about 74 round at mid-height), put on after the dress has hung 1,000 steps, so it draws the waist in as
    the sash would. Without it the 3.6 of room and the gathers would hang loose round the waist, and the obi would
    have to be built bigger round them.
19. **v6: gathers in MD.** Not tried on our bench. Proposed: the machinist sews the 21.08 edge onto the 13.40 of the
    panel's top it meets (MD gathers an edge sewn to a shorter one) and reports how the gathers sit; if MD bunches
    them into a ridge, it stops and reports, and the tailor is asked for darts instead.
20. **v6: what the machinist reports.** Proposed: led by what the tailor asked to have measured: the panels'
    stand-off at the hem and at the seat; the hem height at the four corners and the two centres; the blousing over
    the sash's top edge; then the cloth below the bust points at 133 (bridging, or lying in the crease), the front
    armhole from 133 to 140, and any point or ridge at the gathers.
21. **v6: which machinist.** Proposed: a fresh machinist with job sheet 5 (the whole dress again), as in the earlier
    runs, workshop notes version 8. Before it: Marvelous Designer restarted by you, a fresh dialog watcher.
22. **v6: the fresh-eyes reviewer's faults on 1.0.0.1.** The bust (1), the strip and armhole edge (2) and the back
    panel's drag into the small of the back (5) are what pattern 8 answers; the plunge held by the shoulder and the
    sash (3) stays as agreed at intake; the sash's fastening (4) is drawn in the texture; the nick at the back hem (6)
    is checked at assembly. The reviewer sees the new build before anything is shown.
