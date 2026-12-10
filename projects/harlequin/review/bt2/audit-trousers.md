# Garment review: Harlequin Suit, Body Type 2 — trousers, waistband, belt, buckle (stage 3, build r9)

Workbench `reference/game/workbench/harlequin-m.blend`, built by `tools/create_harlequin_m_trousers.py` (2026-12-08).
This is the stage 3 review of the suit's lower half. It moves into `projects/harlequin-suit/review/audit.md` when
that project is created; the shirt, cravat and waistcoat add their rows there. Renders:
`projects/harlequin/review/bt2/trousers-r7/review` (r8 flips only the prong: `trousers-r8/close-buckle-*.png`; r9 tucks the legs into the boots: `boots-r4/review`, poses `boots-r4/trousers-poses/`) (poses: `trousers-r6/poses`, r7 differs only at the seat and crotch point) (`review/`, `poses/`), measurements in `stage3-trousers.json`,
`trousers-r5/construction-check.json` (r5 differs from r6 only behind the knee and on the inner calf) and `trousers-r7/audit-poses-{HUM_M,ELF_M}.json`; the baseline (Larian's
Pants_D as it ships) in `baseline-pants-d/`.

## Design

- **Which part of the costume:** the lower half of the camp clothes item "Harlequin Suit" (and of "Harlequin Suit
  and Greatcoat"): the costume's main garment with the shirt, cravat and waistcoat. The riding boots (camp shoes)
  go over the hems.
- **Could it exist:** slim wool trousers cut and sewn (Larian's HUM_M_CLT_Pants_D, kept below the belt line), a
  40 mm straight waistband sewn to the waist seam and folded over it, five 10 mm belt loops stitched to the
  waistband top and bottom, a 35 mm leather belt, a cast brass frame buckle with a prong. Every piece has a job:
  the trousers cover, the waistband finishes and closes the waist, the loops carry the belt, the belt holds the
  waist in and carries the buckle, the keeper holds the tip.
- **Reads as:** belted trousers. The diamond motley is painted later (user's pick), so the mesh is plain cloth.
- **Ends:** the hems end at 12 cm, inside the boots (boot top 22 cm) [pack: 10-14, mine]. The belt tip runs 105 mm
  past the buckle's centre line to his left, through the keeper (52 mm) and on under the first loop (38 deg) by about
  30 mm: where a worn belt's tip goes (r3's 70 mm ended at the loop, held by nothing). Seen in the source: the belt and buckle; the tip, keeper and loops are inferred from how belts
  are made (the coat and waistcoat cover the sides in the source).
- **Putting it on:** step in, fasten the fly (zip, painted) and the waistband (its button sits behind the buckle,
  hidden, not modelled), thread the belt through the loops, prong through a hole in the tip, tip through the keeper.
- **Moving:** nothing only rests: the waistband is sewn on, the belt passes through five loops and is buckled. Pose
  check run on the human's and the elf's idle, walk, run and sprint (8 frames each) plus 14 synthetic poses; results
  under Fit.

## Fit

- **Trousers hang** from the hips. The user picked B on 2026-12-08 ("go with B"): ease below the thigh, so the leg falls
  as a column. Since r6 each leg below the thigh is cloth stretched from the thigh to the hem. Round each leg's own straight
  axis, at every angle (48 bins) the radius is the upper envelope of the leg's profile over height, plus ease: 4 mm at the
  knee, 7 mm at the hem [mine]. It only ever moves out from Larian's surface, and it fades back to Larian's between 74 and
  83 cm. That bridges the hollows above and behind the knee and the dip above the ankle, and the calf stops showing: 733
  vertices, mean 9.3 mm, max 35.5 mm (at the ankle). Behind the knee (z 0.40-0.70) the push is cut by 80%, and on the inner
  side by 50% [mine]. At full push the bridged cloth folded into itself when the knee bent, and the inner calves met in the
  run (r5). Above that, the pelvis's walls go out onto its section's hull, up to 5 mm (the fork and the top of the seat
  cleft); 15 mm folded the fork. Since r7 the seat (behind y -0.03, above the fork) may go 14 mm, so it bridges the
  cleft cheek to cheek, and the crotch point is smoothed (11 vertices within 4.5 cm, 6 passes). The construction check's hull reading for the trousers measures both legs against one hull,
  a known false alarm for a piece round two limbs.
- **Tucked into the boots (r9, 2026-12-08):** below the boot top (22 cm) each leg is drawn in to 4 mm [mine] off the
  shin, blended back to the column by 32 cm (154 vertices, up to 35 mm in). The source shows the legs tapering into the
  shafts, which fit close round them; with the full column the shaft had to stand over it and read as a bucket on a
  narrow ankle (boots r3). Inside the boot (blended back over 6 cm above its top) the legs take the boot's weights
  (Larian's Leather_C, 10 nearest points): the pieces file holds them by the shaft, and on their own weights the hem
  came 5.8 mm through the shaft's back in the run. Pose check after r9: trousers' own human 910 (r7 1,416), elf 1,050
  (r7 1,042); everything else as r7. Without the boots the lower legs show this taper.
- **Waistband and belt are pulled round the body:** on the tape-measure line. Construction check: waistband deepest
  -3.2 mm inside the hull (p95 -6.0, i.e. outside), belt -6.3 mm; 0% past 5 mm. The band lies 1.0 mm over the
  trousers. Where Larian's facet ridges reached within 0.5 mm of the band's inner face, 18 trouser vertices under
  the band are drawn in to it (hidden under the band; the band holds the top in).
- **Belt line:** slopes down to the front, 114.4 cm (belt top) at the front, 118.3 at the back [pack, inspector 2].
- **Own smooth shape:** the band and belt are smooth rings (96 sections), not the trousers' facets.
- **Joints:** the hip crook and the knee. The cloth folds behind the bent knee in the mesh itself (poses); at rest the
  knee keeps soft traces of Larian's folds. The motley paint adds soft creases behind the knee and across the hip crook
  at the texture stage. The ankle is
  inside the boot.
- **Pose check** (rest crossings all zero; poses):
  - Trousers' own crossings in poses: in total close to Larian's unmodified Pants_D (human loops and poses 1,416 against
    1,215, elf 1,042 against 1,005; r7); the walks are clean. Worse than Pants_D by more than 5 in some run and sprint frames
    and in sit/kneel: behind the bent knee, where the eased cloth folds. The knee renders (`poses/*Knee_*`) show a fold
    line there and nothing through it.
  - Trousers against the visible body: at most 6 triangles, 0 mm (HUM_M); Pants_D as it ships: 200+ and up to 5.7 mm
    (most at the ankle, which our 12 cm hem cuts away).
  - Trousers x waistband / belt: in sit, crouch, kneel and the sprint's deepest hip flexion, up to 6 mm, at the front
    of the thigh folding up into the belt's lower edge (rest position z 0.92-1.00). Posed renders (`poses/`) show the
    belt sitting in the hip crease, the thigh's cloth meeting its lower edge, nothing through the belt's face. Accepted
    as the hip crease's residue; to check in game.
  - Belt's own: none in any pose since r4 (loop ends snapped radially onto the band, arch 0.7 mm, the front held over
    +-35 deg). Trousers' own: within a few of Pants_D's in each pose, one more case (HUM_M run-1.22: 19 vs 0) from the
    hull push at the fork.
  - Belt x buckle: none after the front of the belt (+-25 deg) was made to move with the rigid buckle (r2: 68 in every
    idle frame).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Trousers (legs, seat, fly) | hangs from the hips | the waistband seam at the top | under the waistband (sewn to it along the waist seam, hidden under the band); under the boot shafts below 22 cm | single wall as Larian's, 3% with a back layer (the turned edges); no inside is ever seen: the waist is closed by the band and body, the hems are inside the boots | waist: turned in 1.5 mm and down 12 mm (a facing) under the band; hems: turned in and up 12 mm inside the boot | hems at 12 cm, inside the boots |
| Waistband | pulled round (tape line) | sewn to the trousers' waist seam | over the trousers (seam); under the belt and loops | closed band, 3 mm (2.7 measured), 100% back layer | folded band, closed | a closed ring; opens at the centre front behind the buckle (button, hidden, not modelled) |
| Belt loops (5) | stitched | stitched to the waistband at top and bottom (each end projected radially onto the band, 0.1 mm off at the foot, under 1.3 mm at the top edge's round) | over the belt, under nothing; the first (38 deg) arches over the tip too | 2 mm slab | closed slab | both ends on the waistband, 0.5 mm inside its edges |
| Belt | pulled round (tape line) | the five loops, the buckle | over the waistband (0.8 mm), under the loops, the keeper, the tip and the buckle | 3.5 mm, 98% back layer | closed | a ring under the buckle (its fixed end is folded round the bar on his left, hidden) |
| Belt tip | lies on the belt | the prong (through it), the keeper, the first loop | over the belt (0.3 mm), under the buckle frame, prong, keeper and first loop | 3.5 mm slab | rounded end, closed | starts under the buckle's near bar; ends under the first loop |
| Keeper | wraps the belt | wrapped round belt and tip (its ends come down to the band past the belt's edges) | over the tip | 1.6 mm slab | closed | both ends on the waistband |
| Buckle frame | rigid | the belt (folded round the bar on his left), the prong | over the tip (0.3 mm) | 3 mm deep, 3.5 mm bars, chamfered | cast, rounded corners 6 mm | closed frame |
| Prong | rigid | hinged on the bar on his left (the fixed end's) | over the tip (through its hole, painted), pointing to his right, resting on the right bar | 2.4 mm round | pointed cap | tip rests on the far bar |

**How it opens and closes:** the fly (zip, painted at the texture stage) and the waistband's front button behind the
buckle; the belt opens at the buckle (prong out of the tip, tip out of the keeper and first loop). The belt is a
closed ring in the mesh: in life it is one strap whose buckle end folds round the near bar, under the frame.

## Opening

The trousers open at the fly (painted zip) and the waistband's hidden button; the belt at its buckle. He steps into
the legs with the fly open; the waist passes his hips with the fly and waistband open.

## Independent review

**Pass 1 (r3), garment-reviewer, 2026-12-08:**
1. Belt tip ended at the first loop, held by nothing: fixed in r4 (tip 105 mm, on under the loop by about 30 mm).
2. Centre-back loop stood off, its ends short of the waistband (measured 3.5-6.8 mm): fixed in r4 (loop ends projected
   radially onto the band; 0.1 mm at the foot).
3. The waistband stays a rigid ring at deep hip flexion and stands off the belly at the hip: not changed; put to the user
   (a belt round the pelvis does stand off the hip crease when the thigh lifts; to see in game).
4. Knee and calf follow the leg: eased in r4 (hull push, 5 mm cap); still Larian's cut. Put to the user.
5. Crotch pouched and pinched: eased in r4 (whole-pelvis hull above 85.5 cm); still partly there. Put to the user.

**Pass 2 (r4), garment-reviewer, 2026-12-08:** the tip, loops, keeper and buckle are sound now. Still raised:
1. Knees and calves read as leggings, not trousers that hang: a maker adds ease below the thigh so the leg falls as a
   near-straight column. Put to the user (ease below the thigh, or Larian's slim cut as it is).
2. Crotch pouched, seat groove into the cleft: eased, not gone. With 1.
3. The waistband has no visible overlap, extension or button at the centre front: answered: its button and extension sit
   under the buckle, to be painted with the fly; nothing of it shows past the frame.
4. The back of the band and belt stands off the small of the back in the elf sprint's deepest frame: with pass 1, item 3.
5. Could not judge: the buckle end round the hinge bar, the prong into the tip, the waist facing, a step at the back of
   the hem, the loops' material. The hinge and the prong's hole are painted later; the facing and hem show in
   `cut-waist-*` and `cut-hem-*`; the loops are the trousers' cloth (to be painted so).

**Pass 3 (r6), garment-reviewer, 2026-12-08:**
1. Crotch point crumpled into facets, a spike inside the waist: smoothed in r7. The cone that still shows from above is
   the crotch's underside seen down through the open waist; the shirt and the body (the Thighs region reaches the
   navel) hide it from every game camera.
2. Seat follows the cleft: r7 lets the seat go 14 mm onto its hull; the groove is shallower, not gone.
3. Backs of the legs (hamstrings, behind the knee) still read as close: the push there is held back on purpose. At full
   push the cloth folded into itself when the knee bent (pose check r5). Put to the user.
4. Prong points the wrong way: the reviewer was right, fixed in r8. The tip ends on his left, so the strap comes
   into the buckle from his right and the fixed end folds round the bar on his left. The prong now hinges on that
   bar and points to his right, resting on the right bar (`trousers-r8/close-buckle-*.png`, rest crossings 0).
5. Loop ends are open boxes, raw cuts: they are 2 mm slabs whose ends sit on the band; the turned-under end and the
   bar-tack are painted at the texture stage. Put to the user.
6. The trouser top runs up inside the waistband with its own facing, where a maker sews it to the band's lower edge:
   hidden under the band either way; left as built.
7. Could not judge: the band's centre-front opening (under the buckle, painted), the buckle's hinge (painted), the loops'
   thickness (2 mm), the slit behind the right knee in one run frame (a fold; Blender normals), the hem in the boot (next
   stage).
