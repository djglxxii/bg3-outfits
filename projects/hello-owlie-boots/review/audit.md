# Garment review: Hello Owlie Boots

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit hello-owlie-boots --stamp`.

Build 1.0.0.26 (this item 1.0.0.9), 2026-12-06. The live build 1.0.0.25 (item 1.0.0.8) passed in game on half-elves,
elves, drow, humans and tieflings before the garment review existed. Its after-the-fact review (below, "Before the
fixes") found four faults; the user asked for them to be fixed before the Body Type 2 refit ("proceed with 1-4",
2026-12-06). Faults 1, 3 and 4 are fixed in this build. Fault 2 is a question for the user, not a fix.

Evidence: `construction-check.json` (`--pieces HO_BootUpper,HO_BootSole,HO_BootCord,HO_BootMascot,HO_BootFur,HO_PomPoms
--cords HO_BootCord`), `renders-1026/` (50 views, `tools/render_hello_owlie_garment_review.py item=boots`, with two
cut-away sections through the cuff, the leg hidden), `audit-poses-HUM_F.json` and `audit-poses-ELF_F.json`
(`tools/check_hello_owlie_poses.py item=boots`, the feet masked as the item masks them), `stage3-boots.json`, and
measurements on the workbench (2026-12-06). The boots draw two-sided in game (`CHAR_BASE_AlphaTest_2S`): where the
culled renders show a void inside the shaft, the game draws the shaft's inner face. The renders hide the feet and the
shins inside the shaft, so only the knees above the cuff are missing from the clay.

## Design

- What it is, in plain words: chunky padded pull-on snow boots: a quilted shaft to mid-calf with a round toe box on a
  thick cup sole, a fur roll cuff sewn over the shaft's top, a raised seam strip up the shaft's front from the patch
  to the cuff, a thin cord tied in a bow at the outer side under the cuff with two fur pom-poms on its tails, and an
  owlbear-cub head patch on the front.
- Its part of the costume: the bottom half, the camp shoes.
- Could it be cut and sewn; what each piece is made of: a padded nylon upper on a moulded rubber cup sole, a sheepskin
  or faux-fur cuff on a backing, a cord, fur pom-poms, an appliqué patch, a bound seam strip. Each could be made.
- Would a garment designer do it this way; what each piece is for: the upper and sole are the boot; the cuff finishes
  and warms the top; the strip covers the front seam from the patch to the cuff; the cord and pom-poms decorate (tied
  round the outside of the shaft, 2 mm off it, drawing nothing in: a decorative tie, as on many snow boots); the patch
  decorates.
- When she moves, what keeps each resting or lapped piece in place: all pieces are on the leg's weights. In the
  game's loops, human and elf: idle, the cuff's back touches the calf by 1.3 mm (50 pairs, at rest too), nothing
  else. Walk: one boot's cuff and upper pass through the other's (human 104 pairs, elf 768, up to 6 mm), and the elf's
  cuff goes 20.5 mm into her other leg (fault 2). Run: the same, human 237 pairs and elf 433. Sprint: the cuff's back
  goes 33.8 mm into the folded leg as the heel kicks up (human; the body crosses itself 1121 times in the same
  frames: the pose's own).

## Fit

- Which pieces hang and which are skin tight: the upper is a stiff shell standing on its sole, well off the leg; the
  cuff is a rigid roll; the cord is taut round the shaft; the tails and pom-poms hang.
- Where each hanging piece leaves the body and what it bridges: the tails hang plumb from the knot to the pom-poms
  (the tails' feet at z 0.229 inside the pom-poms, 0.177-0.243).
- What each skin-tight piece shows of the form under it: none is skin tight.
- Ease, length and where the edges fall: the shaft's turned top at z 0.370 inside the cuff (0.299-0.411); the opening
  is 145 x 178 mm. The boots are so wide that the two cuffs come within 8 mm of each other between the knees at rest,
  the source of fault 2. Chunky was the user's choice (2026-11-29).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Upper (HO_BootUpper) | rigid shell | the sole (its edge on it, 1479 mm) | over the sole's rim; under the cuff, the cord, the patch and the strip | the top 40 mm turned in to a lining (19% with a back layer, 4.8 mm); one surface lower down, its inside drawn two-sided | top turned in over a 5 mm lip; the lining's foot (474 mm, z 0.329) is inside the shaft, under the cuff's backing | - |
| Seam strip | tight | sewn down the centre front | over the upper, from the patch's top edge (18.4 cm) to under the cuff (31.3 cm) | a closed bar, 16 mm wide, 1.4 mm proud over a 0.2 mm gap | closed; its foot under the patch's top edge, its top under the cuff | - |
| Sole | rigid | the upper sits in it | under the upper | a closed cup, 40 mm deep (the check's 0% is its depth beyond reach) | closed | - |
| Fur cuff (HO_BootFur) | rigid roll | sewn over the shaft's top: its backing (tag 97) lies 0.6 mm off the shaft, up the outside from 32.6 cm, over the turned top and down the inside to 36.4 cm; the fur roll is closed onto the backing at both feet (outside 31.6, inside 35.5) | over the shaft's top, the strip's top end and the cord's top | a closed tube (fur and backing) with see-through fibre shells 3 and 6 mm out; the shells' 8 open loops are the fibre cards' edges | closed | - |
| Drawcord ring | taut | its knot; tension round the shaft | over the upper, 2.0 mm off it (0.3-9.1), lifted over the strip | closed, 2.8 mm (99%) | round | the knot at the outer side |
| Bow and knot | rigid | the ring | over the cord ring | closed | round | the bow's loops end in the knot (modelled in one piece) |
| Tails (2) | hang | they come out of the knot: each starts 2 mm inside it (136 crossing pairs by design, `JOINTS`) | - | closed, 2.8 mm | round | inside the pom-poms |
| Pom-poms (2) | hang | the tails | - | a core with fibre shells (the shells' open loops are the cards' edges) | closed core | - |
| Toe patch | tight | sewn on (its edge on the upper, 554 mm) | over the upper at the instep and over the strip's foot | an appliqué plate, 0.7 mm, its edge closed on the upper | closed | - |

Construction check (`construction-check.json`), 8 warnings, each answered: the upper's 2 open loops (the lining's
foot inside the shaft, under the cuff); the sole's and pom-poms' "0%" (closed solids deeper than the check's reach;
the pom-pom and cuff shells are fibre cards by design); the cuff's "5%" and its 8 open loops (the fibre shells; its core
is closed); the patch's thickness (an appliqué on the upper, right as it is); one cord end at the knot (x +172, z 300:
a tail's start, inside the knot by design).

## Opening

Pull-on: the shaft's opening (145 x 178 mm at the top) passes the foot; no fastening. The drawcord is decorative.

## Faults

Fixed in 1.0.0.26 (2026-12-06, the user's "proceed with 1-4"):
1. The fur cuff was not joined to the boot. Now the shaft's top is turned in over a 5 mm lip, and the cuff is sewn
   over it: its backing lies on the shaft outside and inside, and the fur roll closes onto the backing at both feet
   (`renders-1026/close-section-cuff-*`).
3. The raised strip down the shaft's front ended in the air at both ends. Now it is a closed bar from under the patch's
   top edge to under the cuff, and the cord ring lifts over it.
4. The cord's tails started 2 mm below the knot. Now they come out of it.

OPEN, a question for the user rather than a fix:
2. The boots are wide enough that the two cuffs nearly touch at rest (8 mm) and pass through each other when she walks
   or runs (human 104-237 pairs, elf 433-768), and the elf's cuff goes 20.5 mm into her other leg. The width was the
   user's choice, and it passed in game on elves.

## Independent review

2026-12-06, the garment-reviewer agent, the 50 renders of 1.0.0.26 (`renders-1026/`) and the source picture, then the
cut-away sections coloured by region. Its findings, and what was done:
1. The cuff's join to the shaft: in the one-colour sections it read a slot into the roll and no seam. With the layers
   coloured apart it withdrew that: "the cuff bound over the top edge of the shaft, which is how a maker would attach a
   padded fur roll"; the shaft's top closed with real thickness; the hollow is the roll's inside. Sound (fault 1).
2. The strip down the shaft's front is part of the upper, like a welted front seam: sound (fault 3).
3. The cuff's surface shows stepped, torn facets in the clay views where the fibre shells (3 and 6 mm out) cross the
   roll. They are alpha-tested fur cards in game, where the cuff passed; a clay artefact, not a fix.
4. The pom-poms' tops sliced flat, notched where the two overlap, an open socket for the cord. They are a core with fibre
   cards, as above; passed in game. Not changed.
5. The cord ring has nothing but the cuff's overhang to keep it at its height; a maker would thread it through loops
   or a channel. The cord is decorative and passed in game: a question for the user, not a fix.
6. The bow's loops pass up under the cuff's overhang: behind it, not through it (0 crossings at rest).
7. The patch's outline is ragged and its top edge sinks into the quilting: a texture and fit point from 1.0.0.25, not
   changed.
Could not judge: the inner face from above (the boots draw two-sided in game), the sole-to-upper join (closed,
measured), tread, fur pile and the patch's edge (texture), the knee and the heel inside the shaft (hidden), and
whether the cuff's inside flap is stitched (texture).
Differences from the source it listed: the source's cord laces through eyelets with the pom-poms near the ankle; the
cuff a smooth ring where the source's is tall shaggy fur (the fibre cards carry the pile in game); the owl on the
instep, the source's on the toe; a longer, lower toe on a thinner sole; no seam strip in the source; smooth balls
where the source's pom-poms are fluffy (fibre cards in game).

## Before the fixes

2026-12-06, the garment-reviewer agent, the 42 renders of 1.0.0.25 (`renders-1025/`) and the source picture:
1. The tails start below the knot with nothing joining them: fault 4, fixed.
2. Looking down the shaft you see the ground: no inside or lining. A culling artefact: the boots draw two-sided in
   game. The shaft's top now has a turned lining and the cuff's backing.
3. The cord ring is much wider than the leg and draws nothing in. It lies on the shaft (2 mm off it), which stands
   well off the leg: decorative, a question for the user, not a fault.
4. The raised strip ends in the air at both ends: fault 3, fixed.
Could not judge then: how the cuff attaches (fault 1, fixed; now shown in the sections), the fur's fibre layers (alpha
in game), the boots' height on the leg and the knees, the sole-to-upper join (closed, measured), and the inner side (a
camera direction error in the render script).
Differences from the source it listed: the cuff a round roll wider than the shaft where the source's is a shaggy band;
the patch on the instep where the source's sits lower on the toe; the pom-poms at mid-shaft where the source's hang to
the ankle; the knot at the outer side, the source's toward the front; even quilting where the source's is puffier; the
second mascot left out (the user's choice, 2026-11-29).


## Body Type 2 (HUM_M), stage B, 2026-12-07

The same boots carried to Body Type 2 (`projects/hello-owlie/review/body-type-m-plan.md`; the user: "Proceed"). Built on
`reference/game/workbench/hello-owlie-m.blend` by `tools/refit_to_body.py` (options and numbers:
`body-type-m-refit.json`), weighted by `tools/skin_hello_owlie.py --items=boots` on that workbench. Evidence:
`body-type-m-B1/` (52 views, `render_hello_owlie_garment_review.py item=boots with=0`), `body-type-m-B1-compare.png`
(Body Type 1 above, 2 below), `body-type-m/construction-check.json`, `body-type-m/audit-poses-HUM_M.json` and
`audit-poses-ELF_M.json`, and measurements on the workbench.

**How it was carried.** A boot is a stiff object standing on its sole, so it moves as one larger size, not by the body's
field: across (x, y), the foot's straight-line fit all the way up (x1.08 wide, x1.21 long, `--foot-blend=0.55,0.65`);
in height, the foot's own growth (x1.13 over the sole's rim) handing over between 0.10 and 0.17 m to the leg's own
height map smoothed over 50 mm (`--foot-shaft=0.10,0.17 --shaft-heights=leg:0.05`), because Body Type 2's shin is
Body Type 1's length (knee 568 against 563 mm): the cuff stays at mid-calf instead of climbing from 72% to 81% of
knee height. The sole keeps its heights (33.2 mm rim, flat on the ground); the patch is rigid on the upper. Every
piece is a function of the same transform, so none crosses another: 0 pairs between pieces at rest, the cord's knot
136 as built. Two dead ends: carrying fur, cord and pom-poms on the upper (464 crossing pairs once lifted) and letting
the shaft out round the leg (the fur roll crossed itself, 65-86 pairs). A tool fix on the way: the sole's rim read
33.2 and -6.8 mm in turn along a slab sole with few rings, bending the upper 5 mm a slice (`sole_rim`, gaps filled).

### Design (Body Type 2)
- What it is and its part of the costume: unchanged, the bottom half, the camp shoes.
- Could it be made, what each piece is for: unchanged; every piece kept its shape, size ratio and count (two
  pom-poms, one bow, one patch per boot). Sizes: the pair is a larger size, 8% wider and 21% longer; pom-poms and cord
  grow with it (x1.08-1.13), the patch keeps its size.
- When he moves: all pieces on the leg's weights, the boot as one (skinlib.FootwearWeights). In the game's loops,
  human and elf: idle and walk clean but for the cuff's inner fold at the calf (below); the elf's walk 32 boot pairs,
  run 281, sprint 57; the human's walk 70, sprint 74. The human run's frame 0.00, legs passing, puts one cuff 16.6 mm
  into the other leg and the boots through each other (721 pairs, up to 5.9 mm), the other seven frames 0-42 pairs
  under 2 mm. Body Type 1 has the same in its elf walk (20.5 mm, 993 pairs): fault 2, with the user.

### Fit (Body Type 2)
- What hangs and what is tight: unchanged; the upper stands off the leg (smallest gap 3.0 mm, at the back of the
  shaft's top), the pom-poms hang on their tails.
- At rest the fur roll's inner fold sits up to 2.4 mm into the back of the calf at 0.39 m (4 vertices, 30 crossing
  faces); on Body Type 1 the same fold touches the calf by 1.3 mm (50 pairs) and passed in game. It is inside the
  boot's opening, under the roll: not changed [mine], to be seen in game.
- The two cuffs are 4.1 mm apart at rest between the legs (Body Type 1: 8.0).
- Joints: the ankle crease is the upper's own quilting, unchanged; the knee is above the cuff.

### Construction (Body Type 2)
The rows of the Body Type 1 table hold unchanged: the same pieces, joins and finishes carried by one transform.
`body-type-m/construction-check.json`: 0 fail, 8 warn, 5 ok, the same as Body Type 1's, each warning answered there
(the sole a solid slab, the patch's back on the upper, the fur and pom-poms cores with fibre cards, the cord's end in
its knot).

### Opening (Body Type 2)
Unchanged: pulled on over the foot through the shaft's top.
### Independent review (Body Type 2)
2026-12-07, the garment-reviewer agent, the 52 renders of `body-type-m-B1/` beside Body Type 1's `renders-1026/` and the
source picture, without this record. It found the boots sound as snow boots and nothing the refit caused: "The Body
Type 1 renders show the same faults below, so they were not caused by the refit." Its findings, and what was done:
1. The bow's loops pass up under the cuff's overhang: Body Type 1's finding 6 (behind it, not through it; 0 crossings at
   rest here too). Not changed.
2. The patch's top edge is nicked: Body Type 1's finding 7, a texture and fit point from 1.0.0.25. Not changed.
3. The front strip kinks at each quilting channel and its end is ragged at the patch: on Body Type 1 too (it follows
   the quilting it is sewn over), passed in game. Not changed [mine]; for the user.
4. Could not judge: the cuff's and pom-poms' stepped shells (the fibre cards, passed in game), the tread and the patch's
   face (texture), and whether the larger heel passes the shaft (the game needs no dressing). Its "inner side" view
   shows the bow because the camera there looks through to the other boot's outer side.
5. Sound: the cuff a closed lined roll over the shaft's finished top, the cord's tails ending in the pom-poms, the shaft
   standing off the leg, and on the larger foot the toe box, heel and sole edge "in proportion with the Body Type 1
   boots that passed".
Differences from the source: as Body Type 1's (cord through eyelets in the source, shaggy cuff, the owl on the toe,
a slight taper, a paler sole band).

Not stamped yet: the Body Type 2 mesh file (`art/mesh/HUM_M.glb`) is written at export, stage E.

<!-- audited-meshes
HUM_F.glb 4a15158ec00307534e8cc211fc621143ee21a88032683f3a2205ae360ecc98da
HUM_M.glb 222c11f8b840548e1344546d2feaf8129936134bf838f6106315b5b527766ebf
-->
