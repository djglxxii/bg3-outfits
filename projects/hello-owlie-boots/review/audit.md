# Garment review: Hello Owlie Boots

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit hello-owlie-boots --stamp`.

Live build 1.0.0.25 (mod.io, 2026-11-30; this item 1.0.0.8), reviewed after the fact on 2026-12-06 at the user's
request: the boots passed in game on half-elves, elves, drow, humans and tieflings (1.0.0.21, "Everything looks
good") before the garment review existed. Nothing was changed for this review. Not stamped: the faults below marked
OPEN wait for the user's word.

Evidence: `construction-check.json` (`--pieces HO_BootUpper,HO_BootSole,HO_BootCord,HO_BootMascot,HO_BootFur,HO_PomPoms
--cords HO_BootCord`), `renders-1025/` (42 views, `tools/render_hello_owlie_garment_review.py item=boots`),
`audit-poses-HUM_F.json` and `audit-poses-ELF_F.json` (`tools/check_hello_owlie_poses.py item=boots`, the feet masked
as the item masks them), and measurements on the workbench (2026-12-06). The boots draw two-sided in game
(`CHAR_BASE_AlphaTest_2S`): where the culled renders show a void inside the shaft, the game draws the shaft's inner
face. The renders hid the shins and knees as well as the feet (the item masks only the feet); the shins are inside the
shaft, so only the knees above the cuff are missing from the clay.

## Design

- What it is, in plain words: chunky padded pull-on snow boots: a quilted shaft to mid-calf with a round toe box on a
  thick cup sole, a fur roll cuff round the top, a thin cord tied in a bow at the outer side under the cuff with two
  fur pom-poms on its tails, and an owlbear-cub head patch on the front.
- Its part of the costume: the bottom half, the camp shoes.
- Could it be cut and sewn; what each piece is made of: a padded nylon upper on a moulded rubber cup sole, a sheepskin
  or faux-fur cuff, a cord, fur pom-poms, an appliqué patch. All could be made; the cuff as built is not joined to the
  shaft (fault 1).
- Would a garment designer do it this way; what each piece is for: the upper and sole are the boot; the cuff finishes
  and warms the top; the cord and pom-poms decorate (the cord is tied round the outside of the shaft, 2 mm off it, and
  draws nothing in: a decorative tie, as on many snow boots); the patch decorates. A raised strip down the shaft's
  front starts under the cuff and stops short of the patch: no job (fault 3).
- When she moves, what keeps each resting or lapped piece in place: all pieces on the leg's weights. In the game's
  loops, human and elf: idle 0 apart from the cuff's back touching the calf by 1.3 mm (52 pairs, at rest too); walk:
  one boot's cuff and upper pass through the other's (human 106 pairs, elf 639, up to 6 mm), and the elf's cuff goes
  20.5 mm into her other leg (fault 2); run: the same, human 164 and elf 300 pairs; sprint: the cuff's back goes 33.8 mm
  into the folded leg as the heel kicks up (human; body self-crossings 1121 in the same frames: the pose's).

## Fit

- Which pieces hang and which are skin tight: the upper is a stiff shell standing on its sole, well off the leg; the
  cuff is a rigid roll; the cord is taut round the shaft; the tails and pom-poms hang.
- Where each hanging piece leaves the body and what it bridges: the tails hang plumb from the knot to the pom-poms
  (the tails' feet at z 0.229 inside the pom-poms, 0.177-0.243).
- What each skin-tight piece shows of the form under it: none is skin tight.
- Ease, length and where the edges fall: the shaft's top at z 0.363 inside the cuff (0.299-0.411); the boots are so
  wide that the two cuffs come within 8 mm of each other between the knees at rest (each cuff's inner side at x 4 mm
  from the centre line), the source of fault 2. Chunky was the user's choice (2026-11-29).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Upper (HO_BootUpper) | rigid shell | the sole (its edge on it, 1479 mm) | over the sole's rim; under the cuff, the cord, the patch | 16% with a back layer, 4.8 mm; one surface elsewhere, its inside drawn two-sided | top edge raw at z 0.363, inside the cuff and not joined to it (fault 1); the front strip's two open loops, 240 mm, end at z 0.234 in the air (fault 3) | - |
| Sole | rigid | the upper sits in it | under the upper | a closed cup, 40 mm (the check's 0% is its depth beyond reach) | closed | - |
| Fur cuff (HO_BootFur) | rigid roll | nothing: the upper's top edge lies 5.4 mm (median, 8.2 at most) inside it, no seam (fault 1) | over the shaft's top | a closed roll (core) with see-through fibre shells 3 and 6 mm out; the shells' 12 open loops are the fibre cards' edges | closed core | - |
| Drawcord ring | taut | its knot; tension round the shaft | over the upper, 2.0 mm off it (0.3-9.1) | closed, 2.8 mm (99%) | round | the knot at the outer side |
| Bow and knot | rigid | the ring | over the cord ring | closed | round | the bow's loops end in the knot (modelled in one piece) |
| Tails (2) | hang | their tops 1.9-2.0 mm below the knot, not out of it (fault 4) | - | closed, 2.8 mm | round | inside the pom-poms |
| Pom-poms (2) | hang | the tails | - | a core with fibre shells (the shells' open loops are the cards' edges) | closed core | - |
| Toe patch | tight | sewn on (its edge on the upper, 554 mm) | over the upper at the instep | an appliqué plate, 0.7 mm, its edge closed on the upper | closed | - |

Construction check (`construction-check.json`), 8 warnings, each answered: the upper's open loops (faults 1 and 3);
the sole's and pom-poms' "0%" (closed solids deeper than the check's reach; the pom-pom and cuff shells are fibre
cards by design); the cuff's open loops (the fibre shells' edges); the patch's thickness (an appliqué on the upper,
right as it is); 8 cord ends: the bow's loops ending in its own knot (right) and the tails' tops 2 mm short of it
(fault 4).

Faults (OPEN: none fixed, the boots passed in game as they are; most visible first):
1. The fur cuff is not joined to the boot: the shaft's top edge is raw and stands 5-8 mm inside the roll with nothing
   between. A maker sews the cuff to the shaft's top. From above (the game's camera) the gap can show.
2. The boots are wide enough that the two cuffs nearly touch at rest (8 mm) and pass through each other when she walks
   or runs: human 106-164 pairs, elf 639, and the elf's cuff into her other leg by 20.5 mm. A question for the user
   rather than a fix: the width was the user's choice, and it passed in game on elves.
3. A raised strip down the shaft's front starts under the cuff and stops in the air above the patch (open ends at z
   0.234): a seam with no start or finish. Run it to the sole or take it out.
4. The cord's tails start 2 mm below the knot instead of coming out of it. Minor.

## Opening

Pull-on: the shaft's opening (474 mm round at the top) passes the foot; no fastening. The drawcord is decorative.

## Independent review

2026-12-06, the garment-reviewer agent, the 42 renders of 1.0.0.25 (`renders-1025/`) and the source picture. Its faults,
and what was done (nothing is changed yet; each waits for the user):
1. The tails start below the knot with nothing joining them. Confirmed: fault 4 (1.9-2.0 mm).
2. Looking down the shaft you see the ground: no inside or lining. A culling artefact: the boots draw two-sided in
   game, so the shaft's inside shows. There is still no lining or thickness at the top edge (fault 1).
3. The cord ring is much wider than the leg and draws nothing in. Measured: it lies on the shaft (2 mm off it), which
   stands well off the leg; decorative. Put to the user as a question, not a fault.
4. The raised strip down the shaft front ends in the air at both ends. Confirmed: fault 3.
Could not judge: how the cuff attaches (it does not: fault 1), the fur's fibre layers (alpha in game), the boots'
height on the leg and the knees (hidden in these renders), the sole-to-upper join (closed, measured), and the inner
side (the view labelled inner side looked at the outer side: a camera direction error in the render script).
Differences from the source it listed: the cuff a round roll wider than the shaft where the source's is a shaggy band;
the patch on the instep where the source's sits lower on the toe; the pom-poms at mid-shaft where the source's hang to
the ankle; the knot at the outer side, the source's toward the front; even quilting where the source's is puffier; the
second mascot left out (the user's choice, 2026-11-29).
