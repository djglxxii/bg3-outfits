# Garment review: Harlequin Suit (test), Body Type 2

**Test item, build 1.0.0.51 (2026-12-11).** This item carries 1.0.0.47's Body Type 2 suit (shirt, stock, jabot,
waistcoat, buttons, trousers, waistband, belt, buckle) so the user can compare it in game with the Whitburn coat. The
mesh is 1.0.0.47's exported GLB unchanged (`projects/harlequin/retired/suit-1.0.0.47/HUM_M.glb`), only its module name
in the node and mesh names changed (`HarlequinMotley_` to `HarlequinSuitTest_`, the binary chunk untouched); that
mesh passed in game. **Only the maps changed:** image-model textures (swatches and painted wear, read back by
`tools/texture_harlequin_m_painted.py --set=suit1051`, paintings in `projects/harlequin/reference/bt2/wear-1051/`).
No vertex, weight or UV moved, so the review below, written for that mesh, still holds row for row. Renders of the
new maps: `projects/harlequin/review/bt2/suit-test-1051/`.


**Merged 2026-12-10 (build 1.0.0.33):** this was `projects/harlequin-suit/review/audit.md`, the review of a separate item. The item is now the Harlequin Costume's Body Type 2 version: its mesh is `projects/harlequin-motley/art/mesh/HUM_M.glb`, its maps `art/textures/HUM_M_*.png`, and this file reviews that mesh (`outfit.py audit harlequin-motley --body HUM_M`). Paths below that name `projects/harlequin-suit/` now mean `projects/harlequin-motley/`; its export checks are `review/export-check*-HUM_M.json` and its LOD report `review/lods-HUM_M.json`.

The questions and rules: docs/garment-review.md.

Build 1.0.0.1, 2026-12-08: the first look in game, without the greatcoat (the user: "Can we hold off on that so I
can see what you have now in a somewhat completed form?", then "Go ahead"). Placeholder maps
(`tools/texture_harlequin_m.py`: one tone a material, a flat normal map, the trousers' diamonds in the dye mask only);
the painted textures come later. Changes to the mesh since the stage 3 reviews below, none of them to its shape:
the buttons take the waistcoat's weights (they had the shirt's and crossed the waistcoat in the sprint, top-r2); six
quads of Larian's cuff with three corners in a line are split from their middle corner (they exported zero-area
triangles); every weight of the top renormalised to sum to 1 (blending left 0.9987-0.999); the UVs laid out anew,
nothing mirrored (`tools/uv_harlequin_m.py`). Export: crossings at rest 0 in each mesh and between them, every garment
check passed (`tools/export_harlequin_m.py`); distance versions `review/lods.json`.

Stage 3, shirt, collar, cravat, waistcoat, buttons: Workbench `reference/game/workbench/harlequin-m.blend`, built by `tools/create_harlequin_m_shirt.py` (shirt, collar,
waistcoat, buttons) then `tools/create_harlequin_m_cravat.py` (2026-12-08), over the trousers
(`tools/create_harlequin_m_trousers.py`). It moves into the suit's project `review/audit.md` when that project is
created. Renders: `projects/harlequin/review/bt2/top-r5/review` (clay, pieces, close-ups, cut-aways, alone) and
`top-r5/poses` (human idle, elf idle, human sprint). Measurements: `stage3-shirt.json`, `stage3-cravat.json`,
`top-r5/audit-poses-{HUM_M,ELF_M}.json` (the whole suit item: top and trousers together), `top-r5/log-check.txt`; earlier builds in `top-r2/`, `top-r4/`.

Stage 3, trousers, waistband, belt, buckle: Workbench `reference/game/workbench/harlequin-m.blend`, built by `tools/create_harlequin_m_trousers.py` (2026-12-08).
This is the stage 3 review of the suit's lower half. It moves into `projects/harlequin-suit/review/audit.md` when
that project is created; the shirt, cravat and waistcoat add their rows there. Renders:
`projects/harlequin/review/bt2/trousers-r7/review` (r8 flips only the prong: `trousers-r8/close-buckle-*.png`; r9 tucks the legs into the boots: `boots-r4/review`, poses `boots-r4/trousers-poses/`) (poses: `trousers-r6/poses`, r7 differs only at the seat and crotch point) (`review/`, `poses/`), measurements in `stage3-trousers.json`,
`trousers-r5/construction-check.json` (r5 differs from r6 only behind the knee and on the inner calf) and `trousers-r7/audit-poses-{HUM_M,ELF_M}.json`; the baseline (Larian's
Pants_D as it ships) in `baseline-pants-d/`.

## Design

### shirt, collar, cravat, waistcoat, buttons

- **Which part of the costume:** the top half of the camp clothes item "Harlequin Suit" (and of "Harlequin Suit and
  Greatcoat"): the costume's main garments with the trousers. The greatcoat comes later.
- **Could it exist:** a Regency gentleman's top: a shirt with a standing collar, a neckcloth wrapped round the collar
  and knotted at the throat, its tails hanging into the waistcoat's V; a single-breasted V-neck waistcoat, five
  buttons, two welt pockets, pointed fronts. Every piece has a job: the shirt and collar carry the cravat, the cravat
  closes the neck, the waistcoat holds the shirt flat over the torso and covers the trousers' top, the buttons close it.
- **Changed from the source (the user, 2026-12-08: "just do whatever you feel is easier"):** the source shows a high
  cravat under a turned collar. Larian's `Shirt_B` open spread collar left no room for a band under its fall (see the
  handbook, 2026-12-08), so its collar is replaced by a plain standing collar (`HQM_Collar`) and the cravat wraps over
  it: a period-correct way to wear a neckcloth.
- **Started from** Larian's `HUM_M_CLT_Shirt_B` (sleeves, cuffs, placket, with their weights); the torso laid in under
  the waistcoat, the tail tucked into the trousers. The waistcoat, collar and cravat are built here (no Body Type 2
  game waistcoat has a V neck and a pointed hem).
- **Reads as:** shirt, cravat and waistcoat (clay front and three-quarter).
- **Putting it on:** shirt on and buttoned (placket), tucked in; the cravat wrapped round the collar and knotted;
  the waistcoat on over it and buttoned.
- **Moving:** the cravat's tails hang from the knot; everything else is held by the body. Pose check on the human's and
  the elf's idle, walk, run and sprint, under Fit.

### trousers, waistband, belt, buckle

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

### shirt, collar, cravat, waistcoat, buttons

- **Hangs or tight:** the shirt is fitted under the waistcoat (tape line + 3 mm) and hangs in the sleeves as Larian's;
  the waistcoat is fitted, on the tape line over the shirt (inner face 7.4 mm min, p10 9.7, median 17.5 mm off the
  tape line over the body), spanning the hollows; the collar stands 2 mm off the largest of 32 male necks; the cravat
  band wraps the collar 2 mm off it; the tails hang as taut spans from the knot over what stands out (placket,
  waistcoat edges), 1.5 mm off it.
- **Joints:** shoulders and elbows are Larian's sleeves (their creases kept). The waistcoat's armhole is a U 7 cm
  under the armpit (top-r4; was 5.5), under the shirt's underarm.
- **Rest:** no crossings in any piece or pair, trousers included. Cravat to the largest neck 3.2 mm min.
- **Poses** (`top-r5/audit-poses-*.json`, 33 per rig, the suit item; same as r4), most in one pose:
  - Shirt x waistcoat: 302 (human idle) / 347 (elf idle), 6 mm: the sleeve's inner side against the waistcoat's side as
    the arm comes down (arm against body). top-r2 had 621 / 665, with the shirt out through the armhole's edge in the
    sprint; none shows there now (`top-r4/poses`). Re-check in game.
  - Collar x cravat: 50-51 in one sprint frame, none in idle and walk.
  - Waistcoat x buttons: 55-74 in sprint, 3.4 mm: the buttons take the shirt's weights; give them the waistcoat's at
    the skinning stage.
  - Shirt x trousers, x waistband: the tucked tail, up to 5.9 mm in the run and sprint, under the waistcoat.
  - Own: shirt 385 (Larian's sleeve folds), waistcoat 21-31, cravat 45-127, collar 38-39, in sprint.
  - Body's own self-crossings in the same poses: up to 601 (human) / 221 (elf).

### trousers, waistband, belt, buckle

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

### shirt, collar, cravat, waistcoat, buttons

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Shirt | fitted torso, hanging sleeves | shoulders; tucked into the trousers | under the waistcoat (pressed 1 mm under its inner face); inside the trousers' facing (the belt's grip) | Larian's two-sided shirt | hem tucked 85 mm under the belt line; cuffs and placket Larian's | neckline 159 front (a V), 165 side, 166 back |
| Standing collar | stands round the neck | sewn to the neckline | its base 1 mm above the shirt's edge, its outer face 2 mm inside it (the seam covered by the cravat); under the cravat | 3 mm, closed (stadium section) | rounded top and ends | its two ends at the front, 24° each side of centre, under the knot; 22 mm tall at the front, 34 mm at the back |
| Cravat band | wraps the collar | its own wrap and the knot | over the collar (2 mm), its lower edge over the collar's seam on the shirt | 6 mm folded roll, 20 mm tall all round | closed | both ends gathered into the knot |
| Cravat knot | tight round the band's ends | the band's ends tied | in front of the collar's ends and the shirt (2 mm); over the tails' tops | closed tube (superellipse) | rounded, pinched round the band | at the throat, centre 160.6 cm |
| Cravat tails (2) | hang | the knot | from under the knot over the shirt front, inside the waistcoat's V; his right over his left (2 mm) | 2 mm (two layers), cupped 1.5 mm | rolled hem (rounded lip) | cut on a slant (tops 2.2 mm under the knot): inner corners at 148.7 (his right) and 148.3 cm, the outer 8 mm lower (lowest 147.8), 5 cm above the V point |
| Waistcoat | fitted, spans hollows | shoulders; buttoned | over the shirt (1.2 mm); over the waistband, belt and buckle at the hem (1.5 mm); his left front laps 18 mm over his right | 2 mm, two layers | piped (rounded lip) on every edge | V point 142.3; pointed fronts 110.7, back 117.5 |
| Welts (2) | flat | stitched to the fronts | on the waistcoat | 1.5 mm | closed | 75 mm long, at 123.5 cm |
| Buttons (5) | rigid | sewn to his right front | on the right front, through the left front's buttonholes (painted) | 16 mm across, 4 mm domed | rounded | 119.2-139.8 cm |

**Garment check** (`top-r4/log-check.txt`): fail 5, all for later stages: LOD distance (the exporter), UV area and 2
folded UV triangles (no UVs yet), 9 weights not summing to 1 within the check's tolerance on the joined item (normalise at skinning), 6 zero-area
triangles in Larian's shirt cuff as it ships (dissolve at export). The shirt's weights were capped at 4 bones (154
vertices had 5-6, from the tuck's blend).

### trousers, waistband, belt, buckle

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

### shirt, collar, cravat, waistcoat, buttons

Shirt: the placket (buttons painted); the collar is open at the front between its ends, closed by the cravat.
Cravat: untie the knot. Waistcoat: unbutton the five buttons; the fronts part down the V and the lap.

### trousers, waistband, belt, buckle

The trousers open at the fly (painted zip) and the waistband's hidden button; the belt at its buckle. He steps into
the legs with the fly open; the waist passes his hips with the fly and waistband open.

## Independent review

### shirt, collar, cravat, waistcoat, buttons

**Pass 1 (top-r2), garment-reviewer, 2026-12-08** (renders `top-r2/`, the source; no table or opinion). Found:
1. Cravat knot: a hollow barrel bead with the band through it like a cord toggle, not a tied knot.
2. Cravat tails: separate stiff flat strips cut square at the top, a small gap under the knot, joined to nothing; ends
   read as card. They should be the band's own ends coming out of the knot.
3. Cravat band: a round cord about a finger wide in front, a wide flat band at the back; should be one folded width.
4. Band's upper edge jagged at his right side.
5. Waistcoat: a square step notched into the neck edge at his left shoulder seam (also in the elf idle).
6. Shirt sleeve: a ring line round the upper arm and a line across the forearm near the elbow (Larian's sleeve).
7. Waistcoat armholes: the shirt pokes through in the sprint and from above in idle.
Could not judge: the shirt placket under the tails, buttonholes (painted), whether the band holds the collar's ends,
the cuff (framing), lining thickness. Reference differences: higher, fuller cravat; six buttons, deeper points.
Sound: the waistcoat's fit and the full sleeves; the tails hang; lengths and ease.

Status after showing the user (2026-12-08): the user picked option C for the cravat ("we can texture paint it to make
it look more realistic"): keep its shape, fix what the paint can't. Done in top-r3/r4:
- 1, 2 (knot, tails): kept as modelled; the tails now start 2.2 mm under the knot (was 3 mm, a visible gap); the
  knot's folds and the tails' softness are to be painted.
- 3 (band width): one folded width, 20 mm, all round (was 16 mm in front, 26 at the back).
- 4 (jagged edge): gone with the even width (band_fit no longer falls back to shorter sections).
- 5 (shoulder step): rounding the armhole's top corner (a smooth min, kept), raising the panel's top and redrawing the
  back neckline (reverted in r5: it cut a square notch out of the upper back, pass 2) didn't remove the 1 cm step. Three tries: shown to the user, who picked "A": leave it, hide it in the
  texture (the greatcoat item covers it).
- 6 (sleeve lines): Larian's sleeve as it ships; judge on the textured build.
- 7 (armholes): cut deeper (ARMHOLE_DROP 55 to 70 mm) and the strap narrowed (ARM_X_TOP 165 to 150 mm). Shirt x
  waistcoat over all poses: human 16,859 to 6,196, elf 14,599 to 5,790; idle worst 621 to 302 (human), 665 to 347
  (elf). What is left is the sleeve's inner side against the waistcoat's side as the arm comes down (rest positions
  x 30-36 cm, on the arm): arm against body, as the body's own skin in the same poses. The sprint's armholes show no
  shirt through them (`top-r4/poses`).
- Also: the band's back edge lowered 3 mm more (ZC) to keep the collar's seam covered at the 20 mm width.

**Pass 2 (top-r4), garment-reviewer, 2026-12-08.** Found:
1. The cravat reads as a stock with a slide: a 2 cm band at the collar's base, a barrel knot. (The user's option C:
   kept, to be painted; the user has seen it.)
2. The waistcoat's shoulder strap by the neck: jagged steps (the step of pass 1; the user's "A": painted over).
3. A square notch in the waistcoat's back neckline, showing the shirt: made by r4's neckline change. Fixed in r5 (the
   original back U restored; `top-r5/review/clay-back.png`).
Could not judge: the shirt's opening (painted), the cuffs (framing), the collar's front under the knot, the tucked hem,
the waistcoat's back at the shoulder blades in the elf idle. Sound: the shirt and waistcoat read as meant, thickness
and closed edges, the button lap, the waistcoat stays put in the sprint, the tails hang, lengths.

### trousers, waistband, belt, buckle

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

### Marvelous Designer waistcoat fitting, 2026-12-09

This fitting record covers the replacement waistcoat's four thin simulation panels. The mesh stamp below
covers the exported suit. The user viewed the second cut in Marvelous Designer on 2026-12-09 and said,
"Looks natural. I see no obvious problems." Use that drape as the visual reference for the finished mesh.

**Design and opening.** A single-breasted, fitted V-neck waistcoat in the camp clothes half of the costume.
Four flat woven panels were cut and sewn in Marvelous Designer, with waist darts shaping the front and back.
The front opens between the left and right panels to let the arms through their openings. The five measured
tacks hold the left over the right in the closed fitting. Buttons and buttonholes will take those places in the
game garment.

**Fit.** The second cut with a padded belt collider is the checkpoint. On the last frame its two V edges,
front points and centre-back hem were within 5 mm of the pack. The waistcoat comes off the shirt as it spans
the hollows. The measured chest area reaches 4.0 mm inside the shirt's tape line and 9.7 mm outside it, with
4.1 mm median clearance to the nearest shirt surface. The shoulder seams measure about 95 and 96 mm. The
armhole curves miss the fitted ovals by 4.84 and 6.15 mm against a 3 mm target. Six left-front cloth triangles
cross the real belt lip in 26 places by the belt tip and front loop. The other collider pieces clear. Check the
armhole against the sleeve and clear the belt contact when fitting the finished mesh, preserving the approved drape.

| Panel | Fit and support | Joins and overlaps read from the drape | Thickness and edge finish |
| --- | --- | --- | --- |
| Left front | Fitted woven cloth hangs from the shoulder. The dart takes in the waist. | Left shoulder and side attach to the left back. Five tacks hold the overlap over the right front. The point extends over the belt and the edge catches at the left loop. | Thin simulation surface. Finish the neckline, armhole, opening and hem before game review. |
| Right front | Fitted woven cloth hangs from the shoulder. The dart takes in the waist. | Right shoulder and side attach to the right back. The same five tacks hold it under the left front. Its point extends over the belt with clearance. | Thin simulation surface. Finish the neckline, armhole, opening and hem before game review. |
| Left back | Fitted woven cloth hangs from the shoulder. The dart takes in the waist. | Joins the left front at the shoulder and side and the right back at centre back. | Thin simulation surface. Finish the neckline, armhole and hem before game review. |
| Right back | Fitted woven cloth hangs from the shoulder. The dart takes in the waist. | Joins the right front at the shoulder and side and the left back at centre back. | Thin simulation surface. Finish the neckline, armhole and hem before game review. |

The four dart seams, shoulders and centre back meet within 0.001 mm in the thin export. The sides meet along
their sewn sections. The registered back edge runs 3.75–3.78 mm past the associated front edge at the underarm
end. At the five closure marks the two panel positions are 0.32–0.52 mm apart.

**Independent fitting review, 2026-12-09.** The reviewer saw the waistcoat in eleven current views including
close-ups and four views off the avatar. It read as a fitted waistcoat with its points framing the buckle and
the profiles bridging the chest hollows. It flagged a dark, slit-like pucker above the belt loop, a shoulder
ridge, a step where the panels meet at the underarm, thin-looking edges, and horizontal shading bands across
the back. The pucker persists off-avatar. The measured dart legs meet, while the same patch has a sharp fold
and measurable contact with the belt. The renderer puts the rig's left on the viewer's left. Measurements
identify the raised closure layer as `front_l` and the pucker as left-front. The fasteners and facing still need
construction. The inside oblique views and the arms-down, reach, twist and sit checks belong to the next review.

[Saved fitting](../../../reference/game/harlequin-bt2/md-waistcoat/run-recut-r2-belt/waistcoat-md-recut-r2-belt.zprj) ·
[Fit measurements](../../../reference/game/harlequin-bt2/md-waistcoat/run-recut-r2-belt/drape-600-fit.json) ·
[Belt contacts](../../../reference/game/harlequin-bt2/md-waistcoat/run-recut-r2-belt/belt-hit-components.json)

### Blender trial from the approved drape, 2026-12-09

The first Blender trial retained the four-panel drape. Its shell is closed and 2 mm thick, with turned lips at
the armholes, V, opening, and hem. Paired seam edges and dart legs are welded. At the five button positions
the facing sits 0.47–0.54 mm above the underlap. Each domed button has a continuous shank that reaches
0.37–0.45 mm into the underlap. The two 75 mm pocket welts seat on the fronts, and all five buttons and both
welts take the waistcoat's weights. A local lift at the left hem cleared the belt at rest. The standing collar,
shirt and trousers also clear at rest.

The trial ran both human and elf idle, walk, run and sprint loops at eight samples each, plus rest and
16 synthetic poses. Armhole contact remains mostly under the sleeves. The domes hold their shape in the
sprints that distorted the old buttons. Three synthetic frames have shallow belt contact up to 0.3 mm.
The original cravat in this trial visibly meets the new waistcoat at the neck and right tail. The cravat fit
needs to clear before final garment review.

[First Blender fit](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-r1/fit-evidence-r1.json) ·
[Thickness and closure sections](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-review/section-gaps-r1.log) ·
[Motion comparison](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-motion/r1/comparison.txt)

#### Fifth Blender trial

The waistcoat retains the approved four-panel outline and the previous Blender trial's skin weights. The cloth
is fitted over the torso and hangs from the shoulders, with arms free through the openings.
At rest it reaches 2.1 mm inside the body's tape line at the deepest point and has no raw edge loops. The front
opens at the five buttons. The wearer puts it on through the armholes, buttons the left overlap over the right,
and closes the cravat independently by tying its two ends around the shirt collar.

| Piece | Fit and support | Fastening and layers | Thickness and edges |
| --- | --- | --- | --- |
| Waistcoat, four sewn panels | Fitted woven cloth hangs from the shoulders. Side, shoulder, darts and centre back share the sewn edges. | Left front over right, with five shanks reaching through to the right front at the fastening points. | 2 mm lined shell. Rounded lips close the armholes, V, lap and hem. |
| Two pocket welts | Each lies flat on its own front. | The backing sits 0.12 mm into the panel at the seam. Both take the cloth's weights. | 1.5 mm thick, with closed ends. |
| Five buttons | The domes stay round under the vest's weights. | Each continuous shank extends through the lap and seats 0.37–0.45 mm into the underlap at the fastening mark. | 16 mm domes with closed backing and shanks. |
| Cravat band | The folded loop sits around the standing collar, with 1.23–7.50 mm measured clearance at rest. | Both capped ends enter the knot sleeve by at least 5.37 mm. The knot and inserted ends share weights. | 6 mm rolled sections. Each section uses one set of skin weights to hold its cross-section in motion. |
| Knot | Gathers the band and holds the two tails. | Its side openings receive the capped band ends. Both tail roots meet its underside and share its weights. | Folded sleeve with the two open ends occupied by the band. |
| Right and left tails | Hang from the knot over the shirt and the edge of the V. | The roots reach 1.1–1.2 mm into the knot. The 54 and 60 triangle pairs at the two joins are present in every sampled pose. The tails lap and stay clear of the waistcoat and collar. | Two closed 2 mm layers, each with a turned lip. |

Rest and all 16 synthetic poses have zero external cravat crossings. In the 64 gameplay pose samples, the
rolled band still meets the waistcoat in three human sprint frames and two elf sprint frames. It touches the
collar in three human sprint frames and one elf sprint frame. The worst human sample, sprint at 0.46 s, registers
2.4 mm at the collar and 1.4 mm at the waistcoat. The worst elf waistcoat reading is 0.7 mm. The checked
close-ups show a continuous band at the nape and both tail roots seated in the knot. The motion gate remains open.

**Independent review.** The reviewer saw a fitted five-button waistcoat and a turned edge in the armhole and
lap sections. It flagged a step at the underarm panel joins, the existing left hem pucker, one visible button
shank, and the mock welts. The step comes from the registered back seam ends. The closest measured fitting
section at the left belt still gives 0.95 mm clearance. The shank is part of the closure as shown by the section.
The pocket openings and buttonholes are texture details. The reviewer saw the tails meeting under the knot.
The section and common skin weights confirm the two joins. The waistcoat's shape and pointed hems match the
reference. The standing collar, exposed wrap and flat-ended tails reflect the simplified neck treatment already
used for the suit. The sprint views show the band running continuously over a narrow strip of exposed shirt.
Follow-up sections place the human collar and elf waistcoat contacts under the roll. The human waistcoat
section shows the roll dipping across the outer face at the right shoulder, with a small edge crossover in
the exterior close-up. That leaves the motion review open.

[Fifth Blender fit](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-r1/fit-evidence-r5.json) ·
[Construction check](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-review/r5/construction-r5.log) ·
[Motion comparison](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-r1/motion-r5/against-r4.txt) ·
[Posed sections](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-motion/cravat-independent/r5-sections)

#### Sixth Blender trial

The user chose to narrow the cravat to preserve the approved waistcoat outline. The folded band still wraps
the standing collar, with its closed ends seated 5.37–6.58 mm inside the knot sleeve. The 6 mm thickness and the
rounded edges carry through all three local tapers. At the marked right shoulder section the width drops from
16.71 to 10.46 mm. Local relief at the upper edge also clears the two measured collar contacts. The waistcoat,
shirt, collar and closure meshes retain their positions, topology, skin weights and UVs.

All 81 Blender pose samples cleared the cravat from the visible body and the other suit layers. This covers
32 human and 32 elf idle, walk, run and sprint samples, 16 synthetic poses and rest. The 54 and 60 triangle
pairs at the two tucked tail roots stayed exact in every pose. They were the only cravat self-pairs. The former
human sprint crossings now have 0.23 mm clearance to the waistcoat and 0.35 mm to the collar in section. The
corresponding elf sprint section gives 0.73 mm at the waistcoat.

[Sixth Blender fitting](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-r1/harlequin-m-md-waistcoat-r6.blend) ·
[Construction check](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-review/r6/construction-r6.log) ·
[Posed sections and measurements](../../../reference/game/harlequin-bt2/md-waistcoat/fit-game-motion/cravat-independent/verify-narrow/r6/strain-clearance.txt)

### Build 1.0.0.25: the MD waistcoat in the workbench, 2026-12-09

The sixth Blender trial's waistcoat, buttons and cravat replace the code-made ones in
`reference/game/workbench/harlequin-m.blend` (backup `harlequin-m-pre-md-waistcoat.blend`; the old three kept hidden
as `v1_`). Every other mesh was checked identical by coordinate hash. The user's call on the drape, 2026-12-09:
armholes need not be ovals; small natural asymmetry is fine and is judged in game. Measured: flat armholes identical
left and right; draped holes differ by median 2.1 mm, worst 6.8 mm at the upper front, over a spot where the shirt is
7.2 mm off its own mirror (Larian's Shirt_B is up to 12.8 mm).

Only zero-distance cleanup after the approved fit: five exactly coincident vertex pairs in the button shanks merged
(the export's zero-area triangles); UV overlaps re-cut as their own islands (`tools/uv_harlequin_m.py`,
`fix_island_overlaps`). The 1,344 crossing pairs at rest are the designed joins in the table above (waistcoat welts
388, waistcoat × shanks 842, cravat tail roots 114) and pass the export by exact count (`tools/export_harlequin_m.py`).

Cost: Body mesh 45,125 vertices / 78,835 triangles (1.0.0.24: 26,925 / 43,271); distance versions 23,156 / 16,939 /
13,001 (were 20,735 / 14,412 / 10,785). Pose checks, human and elf loops plus synthetic poses
(`projects/harlequin/review/bt2/top-r6/poses/`): the cravat clears every other piece; layer contacts in motion are at
the 1.0.0.24 level (shirt × waistcoat and waistcoat × trousers up to 6 mm, as before); buttons × trousers in the elf
sprint is deeper (5.3 mm, was 3.2).

**Independent review** (renders `projects/harlequin/review/bt2/top-r6/`, 54 views). Sound: the waistcoat reads as a
fitted single-breasted waistcoat; finished rolled edges at the fronts and armholes; welts finished; left over right
with the buttons on the overlap; hem points over the belt; the back bridges the small of the back; the collar's
turned edge. Flagged and answered:
- Cravat: thin round band, boxy knot sleeve, flat square tails lying loose over the V. The same construction shipped
  in 1.0.0.24 (renders `top-r5`), only narrowed here. Open: a fuller folded band, tied knot and softer tails tucked
  under the waistcoat would read better. Offered to the user after the in-game look; not changed in this build.
- Back hem: 7-9 mm of shirt shows above the belt at the back (hem 118.9-119.1 cm, belt top 118.3; design 117.5-118.7).
  Judged in game.
- Horizontal light bands across the back: real geometry, not shading (face and shading normals agree within 3°). The
  back is in near-flat strips with soft turns at 144, 150 and 156 cm, copied from the shirt's back under it. Judged in
  game; the fix, if needed, is a smoothed shirt back and a re-drape.
- Line round each upper arm: the shirt sleeve's own seam, present in 1.0.0.24's renders.
- Buttonholes, pocket openings and the darts are neither modelled nor painted yet (the maps are flat tones,
  `tools/texture_harlequin_m.py`); painted textures are a later stage. The reference back's princess seams are left
  out of this cut (the four-panel MD pattern the user approved).

### Build 1.0.0.26: the cravat, 2026-12-09

**Status: r2 in the workbench, not stamped, not exported.** The user accepted r1's look: "This looks fine. just work
with this, ignore the source. its a similar style." The differences from the source picture (knotted neckerchief,
tails, height of the wrap) are the user's call and are no longer findings. Then, on the band (2026-12-09, "Yes go
ahead"): the collar is the band.

**Route.**
- **Stock:** the shirt's own stand collar, `HQM_Collar`, exactly as in 1.0.0.25 (geometry and weights unchanged, checked
  vertex by vertex against r1's file). It is given the cravat's black satin: in `tools/texture_harlequin_m.py`,
  `("HQM_Collar", None)` is now `Cloth_Tertiary`, tone 0.80, roughness 0.50, as `("HQM_Cravat", None)`; it was
  `Cloth_Secondary`, roughness 0.80. It shows in a build only after the texture script is run again. The suit's UV pack
  (`tools/uv_harlequin_m.py --item=suit`) moved the collar's islands (up to 0.11 in UV) along with the new jabot's.
- **Jabot:** Magpie Davys's, island 0 of `HUM_M_CLT_MiddleClass_Body_A_1_Mesh`, fitted by
  `tools/fit_harlequin_m_vanilla_cravat.py` (`HQM_Cravat` in `HQM_Neck`; the old code-made cravat stays hidden in
  `v1_HQM_Cravat_code`).
- **Dropped:** Lady Whitburn's band (r1 and the r2 tries). It crossed the collar and the waistcoat in the loops, and
  every way of laying it over the collar failed: three tries in r1; smoothing the collar's weight step (option A, best
  0.93 mm in 29 of 65 frames, and a new 4.4 mm shirt crossing); and removing the collar under it (pieces of collar left
  between the band's layers crossed it by up to 4.9 mm, and rays saw into them in 56 frames). The code stays in the
  script behind `band=1`; the handbook has the details (2026-12-09 entries).

**Design.**
- **Which part of the costume:** the neckwear of the top half (camp clothes).
- **How it goes on:** the shirt's collar opens at the front, about ±30 mm; the jabot is hooked to the collar's two front
  ends and covers the opening. The hooks are small hardware: to be painted.
- **Every piece has a job:** the stock is the neck's black wrap; the jabot covers the collar's opening and fills the V.

**Jabot changes from r1, all [mine] unless measured.**
- Raised 4 mm whole (`lift=4`), so its top covers the collar's opening from 30° above too.
- The frills the squeeze sharpened, softened: 20 rounds of Taubin smoothing (λ 0.5, μ −0.53), weighted by how far the
  squeeze pressed each vertex, the lower tip (full below 146 cm) and the top's side wings (past 35 mm off centre, above
  160 cm). Edge vertices are smoothed along the edge only. 280 vertices; p95 10.5 mm moved.
- The tucked tip below 143.2 cm cut off: its narrowed last frills drew to a needle under the fronts. About 1 cm stays
  tucked. 942 of Larian's 1,024 faces are kept.
- Weights: Larian's; the collar's within 3 mm of it, fading to Larian's by 12 mm (27 vertices); the waistcoat's under the
  fronts (66 vertices).

**Fit** (`reference/game/harlequin-bt2/vanilla-cravat/measure-r2/measure.json`).

| Measure | Target | Result |
| --- | --- | --- |
| Collar's front opening covered (406 points between its front ends, 159.2-161.9 cm) | ≥ 0.9 per view | Front 1.0; 45° his left 0.995, his right 0.983; 30° below 1.0; 30° above 0.958 (the jabot alone). |
| Jaw, all 32 male heads | clear | 31.3 mm minimum (`HUM_M_NKD_Head_E`); no head crossed. |
| Jabot centred | within 5 mm | −4.7 mm over the top 25 mm; within 3.2 mm below. |
| Visible jabot spans hollows | hull depth ≤ 5 mm | Below 156 cm: max 4.51 mm, p95 0.47, none over 5. |
| Hidden jabot clear of the shirt and waistcoat | ≥ 1 mm | 5.24 mm to the waistcoat, 2.40 mm to the shirt (24 vertices, 142.9-144.1 cm, above the top button at 139.8). |

**Construction.**

| Piece | Held by | On top at each overlap | Thickness | Edges | Ends |
| --- | --- | --- | --- | --- | --- |
| Stock (the shirt's collar, black satin) | The shirt's neckline, as in 1.0.0.25 | Over the shirt; under the waistcoat's neck edge; under the jabot at the front | As 1.0.0.25: two faces, about 2.5 mm, rolled base | Rolled top and base | Two front ends, about ±30 mm apart, under the jabot; hooks to be painted |
| Jabot | Hooked to the stock's front ends; takes the collar's weights within 3-12 mm | Over the stock's front ends and the shirt; under the waistcoat's fronts at its tucked tip | 0.8 mm, two faces; tapered to 0 at folds pressed flat (33 vertices: one face, drawn two-sided) | Bound edge (1-step lip) | Top: across the collar's opening; lower end tucked under the fronts, 2.4-5.2 mm clear |

**Opening.** The stock opens at the front under the jabot (hooks, to be painted); the jabot unhooks from it.

**Triangles:** 2,084 for the cravat (the jabot alone). r1 had 2,831 (band 800, jabot 2,031); the old cravat 11,288. The
collar is unchanged.

**UVs (`tools/uv_harlequin_m.py --item=suit`):** 0 overlap cells, 0 flipped, 0 zero-area faces; fill 58.6%.

**Crossings at rest,** joined as the exporter joins them: 1,283 (r1 1,293; the script's number, 1,344, is not edited).
- Waistcoat's own: 388; waistcoat × buttons: 842 (both as before).
- Cravat's own: 53, all jabot frill on frill.
- No cravat crossing with any other piece; shirt, collar and buttons have none of their own.

**Poses** (`tools/check_harlequin_m_poses.py item=top synthetic=1`, folder
`reference/game/harlequin-bt2/vanilla-cravat/poses-r2/`, against `md-cravat/fit-r1/poses-baseline/`, the 1.0.0.25
state; 49 human and 33 elf poses):
- **Unchanged:** every pair that does not involve the cravat matches the baseline exactly, the collar's included
  (collar × waistcoat 88 pairs, 1.0 mm human; 104 pairs, 1.7 mm elf; shirt × collar 4 pairs, 0 mm elf; collar self
  228 / 205).
- **Jabot × shirt, waistcoat, buttons, body:** none in any pose.
- **Jabot × collar:** 12 pairs, 0.0 mm deep, in one pose (HUM_M walk 0.25 s), at x −4 cm, z 162 cm: a graze where the
  jabot's top meets the collar's front end on his right.
- **Jabot self:** 3,629 pairs over the human poses and 2,325 over the elf poses (the baseline cravat had 5,586 and 3,762).

**Independent review** (renders `projects/harlequin/review/bt2/cravat-vanilla-r2/`, 79 views; the reviewer saw only the
renders, the source picture and one line: "a frilled black satin jabot at the throat over a black stand-collar stock,
worn with a shirt and a waistcoat"). Two passes; between them the top's side wings were softened.
- **Pass 1: flat double slivers at the top's side wings.** True. Softened (above); cutting them off instead left
  ragged ends, so that was dropped.
- **Pass 1: the tip ends in a thin spike.** True. Cut below 143.2 cm and softened.
- **Both passes: the stock has no closure, and nothing joins the jabot to it.** True in the mesh: the hooks are small
  hardware, to be painted. The jabot moves on the collar's weights at its top. Open until the painted textures.
- **Pass 2: the jabot's top is a straight cut with sharp corners, not gathered into a band or knot.** True; Magpie's
  piece has no gather. A gather or knot would be a new design. The user accepted r1's look, which had the same top.
  Left as it is unless the user asks.
- **Both passes: the frills read as crumpled foil, not tiers of ruffle with rolled hems.** Partly. They are Larian's
  frills, with 0.8 mm cloth and bound edges. The user accepted the look ("This looks fine"). Left as it is.
- **Pass 2: the tail curls back into a hook toward the waistcoat.** True in `alone-side`. It is the tucked tip under the
  fronts, 5.2 mm clear of the waistcoat and hidden in every worn view. Not changed.
- **Could not judge, both passes:** the stock against the neck (the renders leave out the neck; the collar is as in
  1.0.0.25, which passed in game), and movement (the pose numbers above).
- **Differences from the source:** the user's call (quoted above); not findings.

### Build 1.0.0.27: painted textures, 2026-12-09

**Status: maps written to `art/textures` and `material.json`; not exported, built or deployed. No mesh, UV or weight
change; the workbench `.blend` was not saved.** Script `tools/texture_harlequin_m_painted.py -- --item=suit` (the
placeholder `tools/texture_harlequin_m.py` is left as it was); wrinkle paintings from `tools/render_harlequin_m_paint.py`
in `projects/harlequin/reference/bt2/wrinkles/`; look-dev `tools/render_harlequin_m_textured.py` into
`projects/harlequin/review/bt2/tex-r1/`; report `tex-r1/texture-suit.json`.

**Plan per piece.** Dye channels follow Body Type 1's plan for every shared channel (the items will be merged).
Numbers are [mine] unless marked.

| Piece | Material | Dye | Roughness / metal | Painted details |
| --- | --- | --- | --- | --- |
| Shirt | black satin, no weave | Cloth_Secondary | 0.85 / 0 (painted-textures §6) | painted wrinkles (sleeves and torso), turned edges, cuff topstitch at 4 mm |
| Stock (`HQM_Collar`) | black satin | Cloth_Secondary (was Cloth_Tertiary) | 0.85 / 0 | slit at the centre back, two black japanned hooks across it (10 x 3.4 mm, at 32% and 70% of its height, gloss and metal in the maps, no dye) |
| Jabot (`HQM_Cravat`) | black satin | Cloth_Secondary (was Cloth_Tertiary) | 0.85, hem 0.62 | rolled hem along every free edge |
| Waistcoat fronts and back | crinkled gold foil | Leather_Primary | 0.34 / 0.85 | painted crinkle (depth p95 0.45 mm); side and shoulder seams; one dart per front through the pocket; five bound buttonholes on his left front (22 x 4.4 mm); welt openings with bar tacks; piping 18% darker; edge stitching 3 mm in |
| Waistcoat lining (MD layer 1) | black satin | Cloth_Secondary | 0.85 | none |
| Buttons | gold metal | Metal_Primary | 0.28 / 1 | as modelled |
| Trousers | purple and black diamond motley, gold lines | Cloth_Primary, Cloth_Secondary, lines Accent_Color | 0.85; lines 0.36 / 0.85 | lattice per leg (below); seam grooves at CF, CB, outseam, inseam; J-shaped fly topstitch 32 mm wide; knee creases painted |
| Waistband, loops, belt, keeper, tip | black leather | Leather_Secondary [0.025, 0.025, 0.027] (new) | 0.42 | five punched holes on the tip from the prong's, 22 mm apart |
| Buckle and prong | gold metal | Metal_Primary | 0.28 / 1 | as modelled |

**Diamonds.** Per leg, round its own axis (a parabola through the ankle, knee and hip bones): 8 diamonds round, each
10:6 tall to wide [pack], so they narrow with the leg: 7.1 cm wide at the thigh, 5.9 at the knee, 5.7 at the calf,
3.3 at the ankle. The legs are mirrored, so the lattice meets itself at the centre front and back seams; it runs on
unbroken across the outseam (`outseam`, `his_left`, `his_right`) and the inseam. Gold lines 3 mm wide.

**Checks.**
- **Across the seams:** continuous over the outseam, CF and CB (`crotch_front`, `seat`; the back is chevron-matched).
  At the inseam the lines jog by 1-2 texels at the UV seam; the larger kinks in `inseam` (two-thirds down) sit on a
  fold of the mesh (the same place in the clay render) and are the printed line following the fold.
- **Texel density:** the suit's islands are about 1,716 texels a metre at 4096 (858 at 2048, the brief's "855"); the
  stock and belt about 1,370. It shows only in close-ups: the hooks and the strap holes are 3-5 texels across, the
  diamond lines step slightly at 45° (`fly`). At the game's size (`game_front`, `game_q`) none of it shows.
- **Creases at the joints:** the painted wrinkles put horizontal creases behind both knees and folds over the sleeves
  (clay renders, `reference/game/workbench/build-harlequin-m-clay/`). In colour they are faint: satin at 0.85 on black
  and dark purple. r2 darkened the trouser creases (to 60% at the deepest, from 72%).
- **Game distance:** the gold waistcoat, the black shirt and the purple and black diamonds read; the jabot reads as a
  dark mass at the throat.

**Garment review, where the textures change how a piece reads.**
1. *Could it exist:* yes. The waistcoat now shows how it is made (seams, darts, piped edges, welts, buttonholes); the
   stock shows how it closes (hooks at the back), which answers the cravat review's open finding; the fly shows its
   J; the belt shows its holes.
2. *Fit:* unchanged. The painted creases sit at the elbow (folds), behind the knee and at the waist.
3. *Construction:* the stock's closure is now hooks at the back, not the front hooks under the jabot written above in
   1.0.0.26 (the brief, 2026-12-09); the jabot is still sewn to the stock's front ends. Everything else as above.

**Fresh eyes** (garment-reviewer; tex-r1 renders, the source picture and one line: "a Victorian harlequin suit: black
satin shirt and frilled jabot, gold waistcoat, purple and black diamond motley trousers, black riding boots").
Findings and what was done (r2, then all renders made again):
- **Shirt reads matte charcoal, not black satin.** True in look; it is the brief's rule (satin at roughness 0.85, no
  weave). Body Type 1 used 0.52 and the source is glossy: for the user.
- **A seam right round the mid-forearm.** Partly: r1 painted a groove there. Removed in r2. A fine line is still
  there: Larian's sleeve is two shells meeting at that ring (155 free edges in the band), so the normals split
  there. A mesh matter, not changed here.
- **Cuff has no band, button or placket.** The cuff is Larian's shirt's, as in 1.0.0.25; it has a 4 mm topstitch row.
  A painted button and placket would be new design: for the user.
- **No creases at the elbow.** The clay shows folds there; in colour, black satin at 0.85 hides them (above).
- **Jabot matte, no hemmed edge.** The hem was there but too faint; r2 makes it lighter and glossier (roughness 0.62).
- **Stock closure: gold blocks with stepped outlines.** True. r2 paints them as black japanned hooks with rounded ends
  and a bill (`stock_back`): they read as hardware, not stickers.
- **Waistcoat back is gold, no lining back and no buckle strap.** True as designed: the MD waistcoat has a gold back.
  A lining-fabric back with a strap is a design change: for the user (the texture can make the back black satin; a
  strap would be new mesh).
- **Buttonholes read as pins.** r2: 22 mm, darker slit and rim (`buttonholes`). They read as bound slits in close-up;
  at game size they are too small to see, as on Larian's waistcoats.
- **No edge stitching on the waistcoat.** r2 adds a stitch row 3 mm in and darkens the piping.
- **No waistband or loops at the front; the diamonds run under the belt.** Not true: the waistband and five loops are
  mesh pieces in black leather; the diamond seen above the belt in `fly` is the trousers between the buckle's bars.
- **Fly only a faint line.** r2 sinks the J deeper and lightens its thread; it shows in `fly`.
- **Inseam kinks.** r2 fits the leg's axis as a parabola (r1's straight lines turned at the knee). The kink left sits on
  a mesh fold (above).
- **No creases at the knee.** Darkened in r2; still faint on black at 0.85.
- **Could not judge:** the glare on the waistcoat's chest is the sun on the foil (one light); white specks on the
  sleeves are render noise (no denoiser); the faceted sleeve outline is the mesh.

**For the user's eye in game:** satin at 0.85 against Body Type 1's 0.52; the waistcoat's gold (Body Type 1's
Leather_Primary, more orange than the source's pale foil); the dye channels (Leather_Secondary new for the belt;
the stock and jabot moved to Cloth_Secondary; Custom_1 and Cloth_Tertiary no longer used); the forearm line; the back
of the waistcoat.

### Build 1.0.0.28: the left wrist's slit and skin at the throat, 2026-12-09

**Status: in the workbench `reference/game/workbench/harlequin-m.blend` (backup before the change:
`harlequin-m-pre-1.0.0.28.blend`); not exported, built or deployed; not stamped.** Two faults the user saw in game on
1.0.0.27. No texture change. Evidence in `reference/game/harlequin-bt2/fix-r1/`; renders, before beside after, in
`projects/harlequin/review/bt2/fix-r1/` (`before/`, `after/` and 138 `before-after-*.png`).

**Fault 1: an open slit at the left wrist, 2-4 cm above the cuff, back and outer side.**
- *Cause.* The shirt is Larian's Shirt_B. Its GR2 splits vertices along its UV seams: the cuff's two layers, the cuff's
  slit, the sleeve-to-cuff join and two seams up the forearm. Larian's copies sit on top of each other, so its shirt
  has no gap. `create_harlequin_m_shirt.py` moved each copy on its own (`order_layers`, untangle, smoothing), and the
  seams opened. At rest the left sleeve-to-cuff join stood open up to 4.35 mm on the back and outer side, and the cuff's
  layers 8.78 mm. The right arm had the same fault in other places: the join 7.95 mm on the inner side and the slit
  4.14 mm. This is not a mirror image of the left. Larian's shirt is itself asymmetric: the sleeves' L-to-R mirror
  distances are the same before and after the fix (forearm median 3.85 mm, cuff 2.95 mm).
- *Fix* (`tools/fix_harlequin_m_cuffs.py`, `fix-r1/cuffs.json`). The seam chains are found in Shirt_B, 15 of 15. Each
  split seam is sewn: the copies are welded at their midpoint, and the welded vertex takes the mean of their weights. In
  Larian's shirt the two copies already carry the same weights (weight step 0.0). 239 groups were welded; the shirt went
  from 5,027 to 4,774 vertices. No face was added or removed, and every face keeps its UVs.
- *After* (`fix-r1/cuff-poses-after.json`, every human and elf idle, walk, run and sprint frame, plus a synthetic forearm
  twist of ±60°):
  - Sleeve-to-cuff gap: 0.0 mm on both arms in every frame. Before, it was 4.35 mm on the left and 7.95 mm on the right
    in every frame. The worst twists were 58.5° (ELF run) and −60.6° (ELF sprint).
  - Open edges over the forearms and cuffs: 0 at rest (before: L 236, R 234).
  - Wrist against the body, left: 0.0 mm deep in every loop frame (before 0.9-2.5 mm).
  - Wrist against the body, right: 0.0 mm, except ELF sprint at 1.2 mm with 131 pairs, as before.
  - The synthetic wrist extension, left: 3.7 mm (before 2.2). That is a test pose, not the game's animation.
- *Left as found:* 58 open edges at the armholes and shoulders. They follow no Shirt_B seam chain, so they are not split
  seams. Left and right match. This is noted only.

**Fault 2: skin at the base of the neck on his right, between the jabot and the stock, in a three-quarter front view.**
- *Cause.* The stock (`HQM_Collar`, the shirt's stand collar) was built open at the front. Its two ends stood ±24° either
  side of the centre, so a 48° slot of neck stood open behind the jabot's top. r2 raised the jabot 4 mm to cover the
  slot. From 45° on his right it covered 0.983 of it, and the neck showed through the rest. The stock was also
  asymmetric: its end on his right stood 5.0 mm higher and 2.5 mm further back than the left. It inherited this from
  Larian's neckline, and it widened the gap on that side.
- *Fix, stock* (`tools/close_harlequin_m_collar.py`, `fix-r1/collar-close.json`, `collar-close-weld.json`). A stand
  collar is one band round the neck, so the stock is now closed at the front:
  - The last 8 columns at each end were spread again from 77° to 0.5° off the centre: a turn about the neck's axis,
    with each point keeping its distance off the neck.
  - The heights were resampled from the built collar at each column's new place.
  - The moved columns were drawn to mirror images, fully at the ends and fading out by the 8th column (moved up to
    3.1 mm).
  - The weights were read along each row at the new place. In front of the old ends they blend to half and half at the
    centre.
  - The two ends were then welded into one band: the 32 end-cap faces were removed and 16 points welded. There are 0
    open edges and 0 edges with more than two faces. The collar has 752 vertices (before 770).
  - The stock closes at the centre back with the hooks painted in 1.0.0.27.
  - Moved: up to 35.8 mm, median 23.3 mm. The satin stretches 1.04-1.46× along the 8 moved columns, and the UVs are
    kept.
- *Fix, jabot* (`tools/lower_harlequin_m_jabot.py`). The user asked for it to sit lower, on the shirt:
  - It was lowered 3 mm whole, taking back most of r2's 4 mm lift. 4 mm left the stock 0.18 mm clear and crossed it
    in poses (up to 194 pairs, 1.5 mm).
  - Its top was then held to the stock again (`jabot-hold.json`): the stock's weights within 3 mm, fading out by 12 mm,
    as the fit script holds it. 71 vertices; largest change 0.378. Without this, the stock's new front weights pulled
    the stock through the jabot in the human walk and run (138 pairs, 1.5 mm).
  - Lowered, four front-frill points sat 5.3-6.0 mm inside the tape line, over the hollow between the pecs. The visible
    jabot below 156 cm was brought out to 4.5 mm [mine], fading over 10 mm [mine] (`jabot-hollow.json`).

**Fit** (`reference/game/harlequin-bt2/vanilla-cravat/measure-fix28-after/`, against r2's numbers above).

| Measure | Target | 1.0.0.27 | 1.0.0.28 |
| --- | --- | --- | --- |
| Neck covered below the stock's front top (where the old opening was, 159.2-161.6 cm), any worn piece | ≥ 0.9 per view, near r2 | front 1.0, his left 45° 1.0, his right 45° 0.986, from above 30° 0.994, from below 30° 1.0 | front 1.0, 1.0, **1.0**, 0.994, 1.0 |
| The same, jabot alone, his right 45° | | 0.98 | 0.994 |
| Over r2's full window up to 161.9 cm, from above 30° | | 0.958 (jabot alone, r2) | 0.916 (any worn piece). That window now reaches above the closed stock's front top (161.7 cm), so it counts the neck above the stock. |
| Jaw, all 32 male heads | ≥ 25 mm [coordinator] | 31.3 mm | 34.3 mm (`HUM_M_NKD_Head_E`); no head crossed |
| Visible jabot spans hollows | hull depth ≤ 5 mm | max 4.51 | max 4.50, 0 points over 5 |
| Jabot clear of the shirt, stock, waistcoat at rest | > 0 | 1.83 / 3.47 / 3.34 mm | 1.02 / 0.90 / 2.44 mm; no crossing pair |
| Hidden jabot tip clear of the waistcoat and shirt | ≥ 1 mm | 5.24 / 2.40 mm | 2.76 / 1.57 mm |

**Construction, the rows this build changes.**

| Piece | Held by | On top at each overlap | Thickness | Edges | Ends |
| --- | --- | --- | --- | --- | --- |
| Cuff join (each sleeve) | The cuff sewn to the sleeve's lower edge: one welded seam, with equal weights across it (the mean of Larian's two copies, which were already equal) | The cuff's outer layer over its inner, joined at the hem | As Larian's shirt: two layers | The cuff's hem turned, as Larian's | No open edge on the forearm or cuff; no placket (as Larian's Shirt_B) |
| Stock (`HQM_Collar`) | The shirt's neckline, as in 1.0.0.25 | Over the shirt; under the waistcoat's neck edge; under the jabot's top at the front | Two faces, about 2.5 mm, rolled base, as 1.0.0.25 | Rolled top and base | None at the front: one band, welded at the centre front. It closes at the centre back with two painted hooks (1.0.0.27's textures) |
| Jabot (`HQM_Cravat`) seat | Tacked to the stock's front at its top (0.9 mm off it), with the stock's weights within 3-12 mm; it lies on the shirt front below that (1.0 mm off it) | Over the stock's front base and the shirt; under the waistcoat's fronts at its tucked tip | 0.8 mm, two faces, as r2 | Bound edge, as r2 | Top: across the stock's front; tip tucked under the fronts, 2.76 mm clear of the waistcoat |

**Opening.** The shirt opens down the front as before. The stock unhooks at the back. The jabot is tacked to the stock
and comes off with it.

**Crossings at rest,** joined as the exporter joins them (`tools/count_harlequin_m_rest.py`,
`fix-r1/rest-after.json`): Body 1,283, as before. Waistcoat's own 388, waistcoat × buttons 842, jabot frill on frill
53. Pants 0.

**Poses** (`tools/check_harlequin_m_poses.py item=top synthetic=1`, `fix-r1/poses/`, against
`vanilla-cravat/poses-r2/`; 49 human and 33 elf frames):
- **Jabot × shirt, waistcoat, buttons, body:** none in any frame, as in r2.
- **Jabot × stock:** 4 pairs at 0.0 mm in two frames (HUM sprint 0.46 s and 0.62 s). r2 had 12 pairs at 0.0 mm in HUM
  walk 0.25 s.
- **Jabot's own:** 3,634 pairs over the human frames (r2 3,629) and 2,121 over the elf frames (r2 2,325), all 0.0 mm
  deep. The most in one frame is 225 (HUM walk 0.25 s; r2 186).
- **Stock × waistcoat:** human unchanged (88 pairs, 1.0 mm). Elf 110 pairs over 4 frames (r2 104). In ELF sprint
  0.15 s the depth went from 0.3 to 1.0 mm; in sprint 0.77 s, 60 → 66 pairs at the same 1.7 mm.
- **Stock's own:** fewer (human 38 → 26 most in a frame, elf 39 → 35).
- **Shirt × body:** up to +11 pairs a frame, at the same depths. These are 0-depth touches at the welded wrists.
- Every other pair matches r2.

**UVs.** No face's UVs changed on the shirt, stock or jabot. This was checked face by face against the backup: 0 changed
on any of the three. The only change is the 32 stock end-cap faces, which were removed. The welded points keep each
side's UVs, so the centre front is now a UV seam. `tools/uv_harlequin_m.py` has no check-only mode, so it was not run
(no repack). Texel stretch: up to 1.46× along the stock's 8 moved columns each side.

**Independent review** (garment-reviewer on `fix-r1/after/`, 138 renders, the source picture and one line: "the shirt's
cuff sewn to its sleeve; a frilled jabot lying on the shirt front under a black stock collar"). Two passes: the first on
the stock closed with its two ends butted at the front, the second after they were welded into one band and the jabot
was brought out of the hollow. Findings and responses:
- **Cuff has no opening: no placket, button or vent** (both passes). True. Larian's Shirt_B has none. A placket is new
  design, already raised in 1.0.0.27 as one for the user. Not part of this fix.
- **The cuff flares like a bell; a firm cuff is a straight band** (both passes). Larian's cuff shape, unchanged by the
  weld. For the user.
- **No gathers at the sleeve-to-cuff join** (pass 1); could not judge without textures (pass 2). As Larian's. Gathers
  could be painted.
- **Hard V notch at the join in ELF sprint/run** (pass 1). It is the wrist's own bend at 58-61° of twist. Neither the
  sewn seam nor the body crossing changed there (gap 0.0; body 0.0 mm left, 1.2 mm right as before).
- **The jabot's top is a straight cut with square corners, lying in front of the stock, not under it; nothing visible
  holds it** (both passes). True. It is Magpie's jabot as accepted in r1 ("This looks fine"), and it was already
  recorded in 1.0.0.26. Gathering it into a band or putting it under the stock would be a new design: raise with the
  user. It is tacked and weighted to the stock (construction above).
- **Stock ends butted at the front with nothing fastening them; a stock fastens at the back** (pass 1). Right. Fixed:
  the ends are welded into one band, which closes at the back with 1.0.0.27's painted hooks.
- **The stock drops at the front to the base of the neck, leaving a U of throat above the jabot; with the body hidden,
  it is a wide oval standing clear of the neck; it reads as a turned shirt collar, not a stand stock** (pass 2). The
  shape is 1.0.0.25's collar, which passed in game. It is sized to the largest of the 32 male necks (`NeckField`), so
  it stands clear of smaller necks. The front dip follows the shirt's neckline. A taller, closer stock would be a new
  design: raise with the user, as one of the source differences below.
- **Waistcoat edge seen through the stock at the back in HUM sprint 0.46; a faceted fold** (pass 1). It matches r2's
  stock × waistcoat crossing, unchanged by this fix (human 88 pairs, 1.0 mm).
- **A square patch on the jabot's upper left** (pass 2, neck-front HUM walk 0.25). It is in the 1.0.0.27 render too
  (`before-after-neck-front-HUM_M-walk-0.25-pieces.png`): a flat fold of Larian's frill. Not changed.
- **The jabot's frills read as shards in the cut-aways** (pass 1). They are Larian's frills, as in r2, and were
  accepted.
- **Sound** (pass 2): the jabot's frills hang and bridge the shirt front rather than following it into the hollow.
  There are no loose ribbons or tails.
- **Could not judge:** the back of the neck (the stock's fastening); the cuff's edge thickness end-on; the textured cuff
  seam; two wrist frames hidden by the belt or the arm (HUM sprint 0.46 right from behind, ELF sprint 0.31 left 45°);
  the stock's upper edge thickness. The stock's back and the cuff seam are as built in 1.0.0.25, apart from the weld.
- **Differences from the source** (black knotted cravat to the jaw, black shirt, cuff hidden by the coat sleeve): the
  user's call in 1.0.0.26; not findings.

**For the coordinator:**
- The neck faults that are left are of design, not of this fix: a gathered jabot top tucked under the stock, a stock
  that stands up the throat, and a cuff placket and straight cuff.
- Fault 2 took two tries: closing the stock, then lowering the jabot. Each had variants (butted ends, then welded; a
  4 mm then a 3 mm drop; one weight hold) and one hollow correction.

**Textures (build 1.0.0.28, 2026-12-09).** The two faults above changed no UVs, but the textures were re-baked
(`tools/texture_harlequin_m_painted.py --item=suit`) with three changes:
- Satin roughness 0.52 (was 0.85), at the user's request for more shine. This is Body Type 1's value.
- The waistcoat's back MD pieces (pieces 2 and 3, found by the outer texels' mean y < 0) are black satin on
  Cloth_Secondary.
- The stock and jabot are a new material, "cravat", on dye channel Custom_1, defaulting to the shirt's black.
  Renders: `projects/harlequin/review/bt2/tex-r2/`. The boots use no satin and were not re-textured.

**Build 1.0.0.29 (textures only, 2026-12-10).** No mesh change. At the user's request ("looking like foil ... hard creases") the
waistcoat's crinkled-foil relief was removed (gold leather has no swatch relief, roughness 0.42) and its painted folds
were softened (smoothed 4.0 mm, strength halved). The jabot is now a matte material (roughness 0.90, still Custom_1)
for contrast with the glossy satin. Renders: `projects/harlequin/review/bt2/tex-r3/`.

### Build 1.0.0.30: the stock seated on the shirt's neckline, 2026-12-10

**Status: in the workbench `reference/game/workbench/harlequin-m.blend` (backup before the change:
`harlequin-m-pre-1.0.0.30.blend`). Not exported, built or deployed, and not stamped.**

The user's report on 1.0.0.29: "There is still a visible gap between the jabot and neck, most noticeable on the
character's right side". The screenshot shows an elf near his right profile, with the camera about level with the
collarbone. Second attempt at this fault. No texture change.
- Evidence: `reference/game/harlequin-bt2/fix-r2/`.
- Renders: `projects/harlequin/review/bt2/fix-r2/` (`before/`, `after/`, `before-after-*.png`). The ELF idle profile
  sheet puts the user's crop beside them.

**Cause.** The sliver is the neck skin, seen through a slot between the stock's base and the shirt's neckline.
- *The slot.* The stock was laid over the shirt but never seated on it. Its base stood 3.8-8.7 mm off the shirt at
  29-77° on his right, and 4.5-10.2 mm on his left (`seat-before.json`).
- *The view.* The slot shows only near profile (70-90°). From the front, 45° and ±30°, where 1.0.0.28 measured, the
  stock's own face hides it.
- *The pose.* At rest the neck stands behind the slot. In the idles it moves into the line of sight.
- *Classified pixels* (`tools/render_harlequin_m_fix30.py`, 0.5 mm rays; skin seen under the stock's base is the
  fault): HUM idle 0.00 from 90° on his right, 111 px (about 28 mm², 2.9 mm wide). My render reproduces the
  screenshot (`before-after-his-right-90-ELF_M-idle-0.00.png`).
- *Why his right.* Larian's shirt neckline is asymmetric. On his left an inner layer rises to 70-73 mm off the neck axis
  and blocks the line of sight. On his right its top stays at 82-85 mm.

**Fix** (`tools/seat_harlequin_m_stock.py`, `fix-r2/seat.json`). The stock's base is sewn down to the shirt's neckline,
column by column, at 29-90° either side of the front (|az| 25-92° [mine]). The front, where the jabot covers, and the
back, which no side view sees, are left as built.
- *How each column moves.* Its base goes down the shirt's surface to 2 mm [mine] below the nearest neckline point,
  1 mm [mine] off it. The move fades to nothing at the stock's top, so the top line and the jabot's tack are unchanged.
- *Weights.* They blend toward the shirt's weights at the seat, in the same proportion.
- *Draw-back.* Each column is drawn back by 15% [mine] while it crosses any other piece at rest or comes within 0.5 mm
  [mine] of the shirt. Under 25% [mine] of its seat, it is left as built.
- *Why the draw-back.* The full seat put 26 shirt × stock pairs at rest, at 42-61° and 74-112° on his right. Larian's
  neckline edge rises into the band's path there. The column at -83.8° was left as built: a 0.3 mm seat did nothing,
  and its blended weights made the stock touch the shirt in 39 posed frames.

Applied (mm moved, share of the full seat):

| Side | 29° | 39° | 48° | 58° | 68° | 77° | 84° | 90° |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| His right | 5.5 (1.0) | 4.9 (0.85) | 4.6 (0.61) | 6.4 (0.61) | 10.0 (1.0) | 5.5 (0.85) | 0 (0) | 0 (not in range) |
| His left | 6.2 | 6.7 | 8.3 | 10.3 | 11.0 | 10.0 | 8.1 | 3.2 |

Results:
- Base-to-shirt at rest, his right 29-77°: before 3.8-8.7 mm, after 0.5-3.9 mm. His left: before 4.5-10.2 mm, after
  0.5-1.6 mm (`seat-after.json`).
- 194 vertices moved, none more than 11.0 mm. 0 open edges, 752 vertices, the same faces.
- *Mirror check* of the base: within 4 mm everywhere but ±77° (6.7 mm) and ±84° (7.0 mm). The difference is Larian's
  asymmetric neckline: on his right its edge stands in the band's path, so those columns could not seat as far without
  crossing it. The back columns (2.7-3.7 mm apart) are unchanged from 1.0.0.28.

**Coverage, before → after.**

*Classified pixels.* 22 frames per view: rest, every 8th of the human and elf idles, HUM and ELF walk 0.00 and
run 0.00, HUM sprint 0.46 (`classify-before/`, `classify-after/`, `classify-after.json`). Each figure is the area of
skin seen under the stock's base, summed over the frames.

| View | Before | After |
| --- | --- | --- |
| His right 90° | 437 mm², 17 frames | 64 mm², 1 frame (HUM run 0.00, 2.8 mm wide, before 94 mm²) |
| His right 90°, 10° above | 165 mm², 17 frames | 0 |
| His right 70° | 273 mm², 18 frames | 0 |
| His right 45° | 58 mm², 9 frames | 0 |
| Front | 0 | 0 |
| His left 70° | 22 mm², 5 frames | 17 mm², 5 frames |
| His left 90° | 194 mm², 14 frames | 91 mm², 14 frames |

Notes on the table:
- *HUM run.* The run's residue is at the front of the throat, where the run's lean opens the jabot away from the
  waistcoat edge. The jabot covers this region, so it is not seated.
- *His left.* The residue is a hairline: in HUM idle 1.44, the one frame inspected, it runs along Larian's shirt
  shoulder seam (the open edges left as found in 1.0.0.28). The elf-idle frames are unchanged by the fix and were not
  inspected one by one.
- *ELF sprint 0.46* (after only; the before run was stopped before the sprint): the classifier marks 334-687 mm² from
  his right, 45° and the front. The render (`r8b`, scratch) shows the stock unbroken. It is the throat above the
  stock's front top with the head pitched down, which the neck-frame test misreads. The point measure gives the same
  elf-sprint counts before and after (front 53 → 57 points).

*Point cover* (`tools/measure_harlequin_m_stock_seat.py`, rest and 8 frames of every human and elf loop, 65 frames):
slot points summed over the frames.

| View | Before | After |
| --- | --- | --- |
| His right 90° | 93 points over 22 frames | 74 over 11 |
| His right 70° | 111 over 20 | 98 over 10 |
| His left 90° | 34 over 16 | 14 over 7 |
| From below 30° | 112 over 31 | 80 over 7 |

The elf sprint makes up nearly all that is left (his right 90°: 57 of 74), and so does the artifact above. Every view
is 1.0 at rest (from below 30° was 0.967 before).

**Fit** (`vanilla-cravat/measure-fix30-try8/`, the same mesh as saved): jaw 34.3 mm (target ≥ 25 [coordinator]);
visible jabot hull depth max 4.5 mm, 0 points over 5; old opening window 1.0 from the front and ±45°. All unchanged:
the jabot was not moved.

**Construction, the rows this build changes.**

| Piece | Held by | On top at each overlap | Thickness | Edges | Ends |
| --- | --- | --- | --- | --- | --- |
| Stock (`HQM_Collar`) | Sewn to the shirt's neckline at its base, 29-90° either side of the front: base 0.5-3.9 mm off the shirt, with the shirt's weights there. At the front it stands on the jabot's top; at the back, on the shirt as in 1.0.0.25 | Over the shirt's neckline; under the waistcoat's neck edge; under the jabot's top at the front | Two faces, about 2.5 mm, rolled base | Rolled top and base | One band, welded at the centre front; hooks at the back (painted) |
| Jabot top seat on the stock | Tacked to the stock's front at its top (0.9 mm off it), with the stock's weights within 3-12 mm. Unchanged; the seat leaves the stock's top where it was | The jabot's top wing over the stock's front base. The seated base now closes the slot under the wing to the shirt | 0.8 mm, two faces | Bound | Top across the stock's front; tip tucked under the waistcoat's fronts |

**Opening.** As 1.0.0.28: the shirt opens down the front, the stock unhooks at the back, the jabot comes off with the
stock.

**Crossings at rest,** joined as the exporter joins them (`fix-r2/rest-after.json`): Body 1,283, as before (waistcoat
own 388, waistcoat × buttons 842, jabot frill on frill 53). Pants 0. No new pairs.

**Poses** (`check_harlequin_m_poses.py item=top synthetic=1`, `fix-r2/poses/` against `fix-r1/poses/`, 81 frames):
- *Jabot × stock:* 0 frames (was 2 frames, 8 pairs at 0.0 mm).
- *Stock × waistcoat:* 164 pairs over 5 frames (was 198), deepest 1.7 mm as before.
- *Stock × shirt:* 1 frame, 4 pairs at 0.0 mm, as before.
- *Stock's own:* 421 pairs over 34 frames (was 417), all 0.0 mm deep.
- *Jabot × shirt, waistcoat and body, shirt × body, and every other pair:* unchanged.

**UVs.** No face added or removed. Every loop's UV is identical to the backup (checked loop by loop). The seat stretches
the satin along the 238 faces it touched: edge length ×0.81-1.34, median 1.02, 95th percentile 1.26. No repack.

**Independent review** (garment-reviewer on `fix-r2/after/`, 36 renders, with the source picture and the line "a frilled
jabot whose top is sewn under a black stock collar, inside a gold waistcoat's V"). Findings and responses:
- **The stock's lower edge joins the shirt and waistcoat cleanly in the side views, at rest and in the elf idle; no
  skin between them** (sound). This is the join the fix was for.
- **Jagged teal slivers past the waistcoat's back neck edge, his left 90°, HUM idle.** The same pixels are in the
  `before/` render. These back columns were not moved. They are near-coplanar stock and waistcoat at the back neck.
  The pose check shows no stock × waistcoat crossing in the idles. Not changed by this fix. Noted for the coordinator.
- **The stock drops to the base of the throat at the front and leaves the throat bare; it should wrap at one height
  up under the jaw.** Design, raised in 1.0.0.28: the stock follows the shirt's neckline and sits low at the front. A
  taller stock is a new design, for the user.
- **Nothing closes the stock's front ends.** The stock is one welded band since 1.0.0.28. The jabot's top hides the
  weld, so the reviewer could not see it closed.
- **The jabot's top lies over the stock, not under it as the line says; its top edge is a straight cut, its corners raw
  points.** True. It is Magpie's jabot as accepted in r1 and recorded in 1.0.0.26 and 1.0.0.28. Gathering it into a
  neckband under the stock is a new design, for the user. The line in the brief describes the intended construction,
  not the built one.
- **A needle-like spike on the jabot in front, ELF idle (pieces render, about x 820-880, y 690).** Not part of this
  change; the jabot was not touched. To check.
- **Could not judge:** the back fastening, the stock's lower-edge finish, and a dark slot where the stock end, the
  waistcoat and the jabot meet (his right 90°, rest). The classification counts no skin there at rest from 45°, 70° or
  90°, so it is shadow, not a gap.
- **Differences from the source** (soft black neckcloth to the jaw, black shirt, no frilled jabot): the user's call in
  1.0.0.26; not findings.


**Textures (build 1.0.0.30):** the shirt and stock at roughness 0.70 [mine] (the user, 2026-12-10: the 0.52 shirt looked 'like plastic ... needs to be rougher'); the trousers stay at 0.52. Renders: projects/harlequin/review/bt2/tex-r4/.


**Textures (build 1.0.0.32):** the waistcoat's gold is gold lame, metal 0.35 and roughness 0.60, the user's pick from the in-game A/B of 1.0.0.31 (2026-12-10: 'go with the gold lame'). The three test items are removed. Renders: projects/harlequin/review/bt2/gold-options/, tex-r5/.


**Textures (build 1.0.0.35):** the waistcoat's back and lining on their own dye channel, Custom_2, default the shirt's black (the user, 2026-12-10: 'I don't like it strictly matching the shirt. keep it black as the default'). No mesh change. Render: projects/harlequin/review/bt2/tex-r6/.


## 1.0.0.37: the waistcoat's back neckline tucked under the stock; no centre-back seam

**Why:** the user, 2026-12-10, from behind in game: "a very visible gap between the jabot and waistcoat ... revealing
the shirt underneath ... annoyingly visible when using different dyes"; and "remove this vertical seam running up the
back of the waistcoat" (1.0.0.36, paint only: the back is cut on the fold).

**What changed (mesh):** `HQM_Waistcoat` only (`tools/raise_harlequin_m_waistcoat_neck.py`). Its back neckline slides
up along the shirt and under the stock's lower edge: 15.7 mm at the back centre, 19.3 mm at most, nothing beyond 120°
from the front where it already lapped the stock; the slide fades over 186-200 mm of the back. Both walls and the bound
edge move together (thickness kept); UVs, weights and vertex order unchanged. The stock and the shirt did not move.

| Piece | Hangs or tight | Held by | Over / under at the overlap, and what holds the two there | Thickness | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Waistcoat back neck | hangs from the shoulders | shoulder seams | under the stock's lower edge, over the shirt; the stock's band rests on it as a neckcloth does on a waistcoat's back neck | two walls, 3.6-5.7 mm | bound edge, as before | 3-4 mm up behind the stock's lower edge at the back; unchanged at the sides |

**Measured** (`projects/harlequin/review/bt2/fix-r4/back-neck.json`, before in `back-neck-before.json`): the largest
strip of shirt seen from behind, level / 30° above, mm: rest 10.5/14.0 -> 1.5/3.5; human idle 11.0/14.5 -> 1.5/2.5;
walk 9.5/15.0 -> 3.5/7.0; run 9.0/13.5 -> 2.5/4.0; sprint 4.0/10.5 -> 0.5/5.5; elf idle 11.5/14.0 -> 2.0/4.0; walk
11.0/14.0 -> 2.5/4.5; run 9.0/14.0 -> 1.0/3.5; sprint (one column 47 mm off centre reads 93.5 before and after: the
shirt's shoulder in the forward lean, not the neck; unconfirmed) -/5.0 -> -/0.5. Crossings at rest waistcoat x shirt
0 -> 0, waistcoat x stock 0 -> 0.

**Known and left:** slivers of 3.5-7 mm at the sides (57-66 mm off centre) from 30° above. The space between shirt and
stock there is 2.5-4.7 mm, thinner than the waistcoat's 3.6-5.7 mm, so a deeper tuck means thinning the waistcoat.
For the user to judge in game.

**Independent review** (garment-reviewer, 2026-12-10, the fix-r4 renders not named `before-`): from dead level behind
no shirt shows in any view (sound). Faults: shirt still shows from 30° above left and right of centre (the slivers
above; left, for the in-game look); the neck edge is lumpy with a small spike at each shoulder point (the spikes are at
110°, outside the moved zone, and were there before; the wobble is in the moved edge, 0.5-1 mm, not visible in the
textured render `fix-r4-tex/torso_back.png`; to revisit if it shows in game); a white piece of the cravat below the
band at centre back from above (the jabot's own tie end, unchanged). Could not judge: stock vs shirt collar by colour,
and whether dark slivers in the level views are gap or shadow (the measure counts them: the 1.5 mm at rest).


## 1.0.0.43: a dimple above his left front hem smoothed; the back panels' edge binding on the back's colour

**Why:** the user, 2026-12-10, in game: "a slight wrinkle or dimple on the waistcoat on the character's bottom left
... Can we smoothen this out?"; and of the back (1.0.0.38): gold edge lines "should match the back panel". The same
day, of 1.0.0.38/39: "the waistcoat looks really good now. I don't see any further faults."

**What changed (mesh):** `HQM_Waistcoat` only (`tools/smooth_harlequin_m_waistcoat_dimple.py`). At the foot of his
left dart, 4 cm above the hem, two vertices (outer and inner wall) sat 5.5 mm off the mean of their neighbours (the
other front's worst: 3.1-3.5 mm; the fronts' median 0.9): a pucker from the drape. Within 35 mm [mine] of it, 245
vertices moved along their normals toward their neighbours' mean, fading to nothing at the edge: worst deviation
5.51 -> 2.36 mm, largest move 4.3 mm, 92 vertices over 0.5 mm. Both walls move alike (thickness kept); UVs, weights and
vertex order unchanged. Crossings at rest unchanged (Body 1,283 declared joints, Pants 0). No construction row changes.
**Paint:** the bound edge of the back panels takes the back's material and dye channel (Custom_2).

**Independent review:** not run for this 4 mm local smoothing; the fresh-eyes reviews above stand. Render:
`projects/harlequin/review/bt2/fix-r6/torso.png` (no dimple at either hem).


## 1.0.0.46: the maker's badge on the belt (texture and UVs only)

**Why:** the user, 2026-12-10: "for the badge, I would make it discretely on the belt, on the character's right side for
BT2"; Body Type 1 carries none ("I don't want to take away from the costume").
**What changed:** no vertex moved. 26 outer faces of `HQM_Belt`, 116 degrees round from the front on his right (just
behind the side loop; the waistcoat's hem is 10 mm above the belt there), took their own room in the map at 8 texels a mm
(`tools/uv_harlequin_m_badge.py`; every other UV unchanged, checked by hash). The badge is pressed into the leather at
0.85 of full size, black on black in the belt's own dye (`tools/texture_harlequin_m_painted.py`). Crossings at rest
unchanged. Reads the right way round in `projects/harlequin/review/bt2/badge-r1/badge.png` (flipped as in game).
**Independent review:** not run; nothing of the garment's shape or construction changed.


**1.0.0.47:** the badge moved to 139 degrees round, midway between the side loop and the centre-back loop (the user: "scoot the badge over further to the left (looking at the back) ... evenly spaced between the two belt loops"). UVs and texture only; no vertex moved. `projects/harlequin/review/bt2/badge-r2/belt_back.png`.

<!-- audited-meshes
HUM_M.glb cd37474a69bba849288c17aeccb0c5e4b54d41123b0eb9fde58b2019f94f9e17
-->
