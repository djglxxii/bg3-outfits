# Garment review: Kunoichi Fan and Headband B

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-accessories-b --stamp`.

Build 1.0.0.14 (2026-12-05). B is the collider test variant of A: tools/export_kunoichi.py exports one mesh and writes
it to both items; only B's cloth colliders differ (no upper-back capsules). Its meshes are A's, byte for byte, so this
review is A's: `projects/kunoichi-accessories/review/audit.md`, renders `projects/kunoichi-accessories/review/renders-1014/`.

## Design

As A: a closed folding war fan upright at the centre of her back, held by a cord round her hips, and a headband tied at
the back with two hanging tails. Open faults as A's (the headband's knot, the hip cord's missing knot, the fan's hold).

## Fit

As A. The tails, the only cloth, collide without the upper-back capsules (the A/B test, docs/validation.md Kunoichi;
the user picked A, 2026-12-04).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Fan, hip cord, headband, knot, tails | as A | as A | as A | as A | as A | as A |

## Opening

As A: the headband ties at the back; the hip cord shows no knot (open).

## Independent review

The same meshes as A, so A's review stands: see its "Independent review" (2026-12-05), whose five faults are put to
the user as questions.

<!-- audited-meshes
HUM_F.glb 0d915863f017afc902ac3ce299177ac0c430ca486fe2dc09520ebae658ec3e5f
-->
