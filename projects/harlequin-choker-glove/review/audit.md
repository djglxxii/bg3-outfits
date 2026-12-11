# Garment review: Harlequin Choker and Glove

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-choker-glove --stamp`.

Build 1.0.0.57, 2026-12-11: a new item, the two optional pieces together in one Underwear item (two pieces in one slot can
only be worn together as one item, as Mulhorandi's Crown and Jewels). Its mesh is the Glove's GLB unchanged (every level,
`_Body`) and the Choker's (every level, `_Choker`, on the item's second material: `layer_suffix` "_Choker", maps
`Choker_*.png`, the Harlequin Choker's own), built by `tools/split_harlequin_choker.py`. Every answer is in
`projects/harlequin-glove/review/audit.md` and `projects/harlequin-choker/review/audit.md`; only what differs is written here.

Evidence: `export-check.json` (the glove's, copied), `export-check-choker.json` (the choker's), crossings at rest in
`projects/harlequin/review/bt1-1057/split-checks.json`, renders `projects/harlequin/review/bt1-1057/combo_front.png` and
`combo_close.png`.

## Design

See `projects/harlequin-glove/review/audit.md` and `projects/harlequin-choker/review/audit.md`. Its part of the costume:
an optional Underwear item, the glove and the choker together; the costume makes sense without either.

## Fit

See the two records. The glove (right arm) and the choker (neck) are nowhere near each other.

## Construction

See `projects/harlequin-glove/review/audit.md` and `projects/harlequin-choker/review/audit.md`: the same pieces and rows.
At rest: no crossings within either mesh or between them at LOD 0 (glove x choker 0); the distance versions are each
item's own.

## Opening

See the two records: the glove is pulled on over the hand; the choker opens at its clasp.

2026-12-11, 1.0.0.58 (maps only, `Choker_BM/NM/PM.png`; `Choker_MSK.png` and the mesh unchanged): the choker's band is
hinged at both sides (painted), the same maps as the Harlequin Choker's; see its Opening. The glove's maps are untouched.

## Independent review

2026-12-11: see the Independent review in `projects/harlequin-choker/review/audit.md` (1.0.0.57; the reviewer also saw
`combo_front.png` and `combo_close.png`) and in `projects/harlequin-glove/review/audit.md`; the same pieces and meshes.

<!-- audited-meshes
HUM_F.glb 4603e938891eba5c7cf00ca603375cdbd0b6f5ee9705ee2f1ce48486fb8db992
-->
