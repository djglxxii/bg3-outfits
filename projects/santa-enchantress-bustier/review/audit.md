# Garment review: Santa's Enchantress Bustier

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-bustier --stamp`.

2026-12-15: the bustier pieces only (SE_Bustier, SE_Frogs, SE_BustierBows, SE_BustierFur, SE_BustierFurCards): the camp clothes item on its own, worn with or without the skirt (the pieces file's variants; the user's answer at intake, 14 December: the bustier alone and the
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

See the Clothes' record: its pieces are pulled on and zipped at the centre back as in the Clothes.

## Independent review

The same pieces and mesh as in the Clothes, reviewed there; see its record.


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.

<!-- audited-meshes
HUM_F.glb fef4aee01cd410f78d0fa893ad56b202608bbfbf2881d3a490d02dd120ac6ff8
-->
