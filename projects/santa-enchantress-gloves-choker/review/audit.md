# Garment review: Santa's Enchantress Gloves and Choker

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-gloves-choker --stamp`.

2026-12-15: the two optional pieces together in one Underwear item, as the Harlequin Choker and Glove (two pieces in one
slot can only be worn together as one item). Its mesh is to be the Gloves' (SE_Gloves, SE_GloveFur, SE_GloveFurCards)
and the Choker's (SE_Choker) unchanged, joined at export; nothing is modelled for it. Every answer is in
`projects/santa-enchantress-gloves/review/audit.md` and `projects/santa-enchantress-choker/review/audit.md`; only what
differs is written here.

Evidence: the loops with all four pieces, `stage4-poses.json` (human and elf idle, walk, run, sprint, sneak walk):
the gloves and the choker never meet (no glove x choker pair in any frame); every other count is the two items' own.
Renders: `reference/game/workbench/build-santa-enchantress-gloves-choker/v1`.

## Design

See the two records. Its part of the costume: an optional Underwear item, the gloves and the choker together; the
costume makes sense without either.

## Fit

See the two records. The gloves (both arms, to the upper arm) and the choker (neck) are nowhere near each other.

## Construction

See the two records: the same pieces and rows.

## Opening

See the two records: the gloves are pulled on over the hands; the choker opens at the hook at the back.

## Independent review

The same pieces and meshes as the two items, each reviewed (gloves pass 1; choker passes 1 to 3); see their records.


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.

<!-- audited-meshes
HUM_F.glb d32cf460505b8eb563580c9bed7abbc71b09f594b884661b4567f0045aceae0d
-->
