# Garment review: Santa's Enchantress Gloves

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-gloves --stamp`.

## Design

- What it is, in plain words: a pair of red velvet opera gloves with full fingers, from the middle of the upper arm, with
  a white fur cuff round the top of each.
- Its part of the costume: an optional Underwear item (also in Gloves and Choker); the costume makes sense without it
  (bare arms with the bustier).
- Could it be cut and sewn: yes: stretch velvet gloves (fourchettes between the fingers, a thumb set in); the cuff a fur
  strip sewn into a ring and stitched over the glove's top.
- Would a garment designer do it this way: yes: opera gloves with a fur cuff are a common winter costume piece.
- When she moves, what keeps each piece in place: the glove by its stretch round the upper arm; the cuff stitched to
  the glove's top.
- Where each piece ends: the glove's edge at 45% of the upper arm from the shoulder joint [pieces.json: the middle of the
  upper arm; mine within it]; the cuff 80 mm along the arm, its top 20 mm above the glove's edge [pieces.json].

## Fit

- Which pieces hang and which are skin tight: both skin tight.
- Where each hanging piece leaves the body: none hang.
- What each skin-tight piece shows of the form under it: the glove the arm and hand, 1 mm off the skin (0.24 to 2.9);
  the knuckles, wrist and elbow show through.
- Ease, length and where the edges fall: glove top girth about 26 cm on the arm; the cuff stands 18 mm at its fullest
  (outside), 7 mm on the side toward her torso, where the hanging arm meets her side.
- Each joint a piece crosses: the elbow, the wrist, the finger joints: the glove follows the skin's own weights there;
  creases at the elbow and wrist and the velvet's gathers along the forearm go in the normal map (pieces.json).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Glove | tight | its stretch on the upper arm | under the cuff at its top | 1 layer, about 1 mm (thinner between the fingers) | turned hem 0.8 mm at the top | the fingertips; the upper arm |
| Fur cuff | tight ring | stitched over the glove's top | over the glove's edge and hem | roll 7 to 18 mm, backing 1.2 mm off the glove | rolled, closed | 80 mm along the arm |

## Opening

The glove is pulled on (stretch); the cuff is a closed ring stitched to it and stretches over the hand with the glove.

## Loops (stage 4)

Human and elf idle, walk, run, sprint, sneak walk (projects/santa-enchantress-gloves/review/stage4-gloves-poses.json).
The glove takes the skin's own weights (all its bones: with the arm's only, as Harlequin's, the glove left the skin by
20 to 30 mm near the armpit). In the elf idle the hanging arm sinks into her side: a 1 mm shell of her torso crosses the
bare arm by up to 22 mm (the baseline); the glove there 22, the cuff 30 (its 7 mm inner roll). The glove against the
arm's own skin (fingers curled into the palm, the elbow's fold) as the bare hand.

## Independent review

### Fresh eyes, pass 1 (build v1, 36 renders), 2026-12-14

Faults: (1) the cuff's lower edge stands about 1 cm off the glove, unevenly (a crescent on one side): close-up only;
(2) the glove at the hand follows every knuckle and finger crease like skin, and a faint fleck between the middle
fingers may be the body showing through: close-up only.
Could not judge: what holds the top up (the glove's girth at its top), the fabric's stretch, how the cuff is sewn to
the glove, the cuff with the arms down (may press into the side of the breast and ribs: would show at game distance),
creases at the wrist and elbow (texture).
Sound: skin tight glove, stiff roll, top on the upper arm, full fingers, pulls on, the cuff's closed roll and finished
edge, no pieces without a job.
My notes: (1) the "gap" is the roll's rounded underside: the cuff's lowest row is 1.2 mm off the glove; it is lopsided
because the roll is thinner on the side toward her torso. (2) the glove is the hand's own shape 1 mm out by design
(Mosh Pit, passed in game); between the fingers it may meet the skin: check in the loops. Arms down: measured in the
loops (the Loops section). Waiting on the user.
The user (2026-12-14): "Move on to the choker": both findings left as they are.


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.

<!-- audited-meshes
HUM_F.glb e8dd09b2f980d60545c5b21a5c8dccdb49b159880a0d86faed1ecfb18390222d
-->
