# Garment review: Pattern Test Skirt

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit pattern-skirt --stamp`.

A blind-tailor experiment piece (docs/pattern-from-description/process-flow.md), Body Type 1 only, test item: the
tailor's pattern 3 made up in MD by the blind machinist (run 2), accepted as draped by the user at gate 7
(2026-12-15: "I'd like to move on and see it in game. It might actually be desirable"), with the band riding up at
the back and the front standing off. Assembled by `tools/pouch_skirt_item.py`; renders `review/a2_*`.

## Design

- What it is, in plain words: a pleated leather mini skirt on a 4 cm band, knife pleats all turning one way, with
  a face of another leather over the pleat at the wearer's front left (the pocket face) carrying two set-in rings.
- Its part of the costume: camp clothes (body slot), on its own for this test; a tee goes over it in the real outfit.
- Could it be cut and sewn; what each piece is made of: yes; 23 pleat faces (one per pleat, each with its own
  shaping, drafted by the tailor), the band in three pieces (front and two back halves), the pocket face, two light
  aluminium rings. In the model the pleats are faked: each face steps out to its fold edge (2.5 mm where stitched
  shut, opening to 7.7 mm at the hem); the fold-unders are not modelled (build sheet v3, "fake as shape").
- Would a garment designer do it this way: yes, the tailor drafted it; the pocket face is a decorative panel,
  the rings set into it.
- When she moves, what keeps each resting or lapped piece in place: the band holds the skirt at the waist; the
  pleats are stitched down over the hip; the pocket face is sewn to its pleat; the rings are set into the face.
- Where each piece ends, and whether the source shows that end or it is a guess: band 113–117 at the front, rides to
  115.3–119.6 at the sides and back (as draped, accepted); hem 89.7 front to 93.1 back (as draped); the pocket face
  ends 1 cm above the hem (the tailor).

## Fit

- Which pieces hang and which are skin tight: the band fits the waist (close at the front and sides, 3–4 cm off
  at the back, as draped); the skirt hangs.
- Where each hanging piece leaves the body and what it bridges: close at the sides to about 106; leaves the front
  from about 110 and the seat from the band (MD run 2's table, `docs/pattern-from-description/pouch-skirt-md-report-2.md`);
  gap to the skin at least 2.15 mm everywhere, median 18 mm.
- What each skin-tight piece shows of the form under it: nothing skin tight.
- Ease, length and where the edges fall: about 24 cm band seam to hem; a mini, hem above mid-thigh.
- Each joint a piece crosses, and whether it creases there and how: the hips; the skirt is skinned to the pelvis
  and thighs, smoothed across the cloth, the middle shared between the legs (Dragon Officer's numbers); no creases.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Band | fitted | the waist | over the skirt's top edge, seamed to it | 1 layer, 2.0 | rolled | 113–119.6 |
| Skirt (23 pleat faces) | hangs | the band | each face under the fold of the one before, sewn edge to edge | 1 layer, 1.1, fold steps 2.5–7.7 | rolled hem | 89.7–93.1 |
| Pocket face | hangs with the skirt | sewn on its pleat | over the pocket pleat, 2 mm off it, laid flat over the pleat's step | 1 layer, 1.1 | rolled | 1 cm above the hem |
| Rings (2) | rigid, follow the pocket | set into the pocket face | half sunk in the face (by design: 1,024 crossing pairs with it, declared) | tube 4 mm | — | — |

## Opening

Not modelled: the tailor's centre-back zip was put in the Drop bin at the translation pass (build sheet v2 and v3,
approved). Pulled on over the hips in the story: the band is 72.4 round at its top against 99.6 at the hips, so in
reality it needs that zip.

## Independent review

2026-12-15, garment-reviewer, renders a2_* (off and on the body, close-ups; it found no raking tiles). Faults,
put to the user, nothing changed yet:
1. No way in: the band is a closed ring, 71–79 round, over a 99.6 hip. Would add a centre-back or side zip.
2. Rings lie on the face with no holder, and look slightly afloat side-on. Would add leather tabs or keepers.
3. Hem flare: a stiff cone, hem 12–13 cm off the thighs. Would reduce the flare below the hip.
4. Pleat folds jagged (sawtooth), even at game distance. Would make each fold one straight crisp line.
5. Back hem higher than the front. Would add length at centre back.
The user, 2026-12-15: "Fix 4, install". Finding 4 fixed: each fold is now a step on the machinist's seam line with a
narrow wall to the next face (943 fold-edge vertices, up to 8.0 mm), dent warnings 50 to 5; renders a3_*. Findings
1, 2, 3 and 5 left as they are for the in-game look (3 and 5 are the accepted drape). The fix was not re-reviewed.
Could not judge: where the pocket opens; whether the face holds the pleats shut; the hem finish; the face's thickness.

<!-- audited-meshes
HUM_F.glb d44e1887cb9c4043056a32c1907eef1fc8f856d474a893a0fc354a5a1c146c0d
-->
