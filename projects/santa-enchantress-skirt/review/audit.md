# Garment review: Santa's Enchantress Skirt

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-skirt --stamp`.

2026-12-15: the skirt, its fur, pom-pom, bow and bell, the belt loops, belt and buckle, and the briefs (SE_Skirt ... SE_Briefs): the camp clothes item on its own, worn with or without the bustier (the pieces file's variants; the user's answer at intake, 14 December: the bustier alone and the
skirt alone also as camp clothes items). Its mesh is cut from the Clothes' pieces unchanged at export
(tools/export_santa_enchantress.py); nothing is modelled for it. Every answer is in
`projects/santa-enchantress-clothes/review/audit.md`; only what differs is written here.

## Design

See the Clothes' record. Its part of the costume: the same garment, offered alone as its own camp clothes item.

## Fit

See the Clothes' record: the same pieces at the same places. Nothing of the other half rests on it or holds it.

## Construction

See the Clothes' record: the same pieces and rows.

## Opening

See the Clothes' record: the skirt steps in through its waist and the belt buckles at the front, as in the Clothes.

## Independent review

The same pieces and mesh as in the Clothes, reviewed there; see its record.


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.


2026-12-15, 1.0.0.3: the user on 1.0.0.2 (in-game back view): the back sat low, the top of the cleft showing above the
belt; "go with option 1, raise the back". The waistband became a high-back contour band in the pattern
(tools/santa_enchantress_skirt_pattern.py BAND_RISE 30 mm at the centre back, none by the sides; waist seam and panels
unchanged), carried onto the approved drape (tools/santa_enchantress_raise_band.py -> drape v4: the band is MD's frozen
piece; its lower half kept as draped, its upper half run to the new top). Import: 0 self crossings, 0 with the body,
outer face at most 1.3 mm inside the hull. The belt's back +10 mm (106.5-111.5) with it; the band's top stays 7.5-25 mm
above the belt's all round. Fur, cards and pom-pom rebuilt on the new hem; skinned again. Loops, human and elf, against
the v3 run on the loops it covered: counts within noise (skirt x body 1462 -> 1541 pairs, depth 30.0 both).
Fresh eyes (garment-reviewer, tex2 renders): one fault, no opening could be seen below the belt (the skirt's concealed
centre-back zip was not drawn there). The user: "draw the zip". Drawn: seam, lap, stitching, a bar tack at the stop
(z 93 cm) and a gold pull at the band's top. Its other notes were "could not judge" (belt tail, pom-pom in a stride, fur
outline in close-up). UV gate: 6 overlapping cells, under the belt and inside the slit fur, not visible.

2026-12-15, after 1.0.0.3: the raised back band REVERTED (the user: "modifying the clothing to match the body"); the
skirt is the 1.0.0.2 drape again, with the drawn centre-back zip. A thong will replace the plain briefs.

<!-- audited-meshes
HUM_F.glb 7faa1fbc38cf9bb07e2c18270a529da0e23189d3de20678e6f1ad99b1323a7c4
-->
