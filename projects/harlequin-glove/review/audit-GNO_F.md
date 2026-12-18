# Garment review: Harlequin Glove (GNO_F)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-glove --body GNO_F --stamp`.

Build: the gnome fit (GNO_F), 2026-12-17, to ship as a test build above 1.0.0.60. The plan and every measurement:
`projects/harlequin/review/gnome-plan.md` (stages A-E, §8-§12). The workbench is made by one tool,
`python tools/refit_harlequin.py GNO_F` (`reference/game/workbench/harlequin-gno.blend`): Body Type 1's shipped pieces carried
to her body by the body map (`tools/refit_to_body.py`), rigid parts kept rigid and scaled one factor per piece, then
weighted on her body. Design and construction are Body Type 1's (`review/audit.md`, passed in game on every Body Type 1
race); below, what is new or different on her. Renders: `review/renders-gno/` (`tools/render_harlequin_garment_review.py
body=GNO_F`). Export check: `review/export-check-GNO_F.json`; distance versions `review/lods-GNO_F.json`.

## Design

- What it is, in plain words: Body Type 1's long fingerless glove for the right arm, upper arm to knuckles, with a thumb
  opening (`review/audit.md`).
- Its part of the costume: as Body Type 1's.
- Could it be cut and sewn; what each piece is made of: as Body Type 1's, one stretch tube shaped to the arm.
- Would a garment designer do it this way: as Body Type 1's.
- When she moves, what keeps it in place: its own grip; it takes her right arm's bone weights from the nearest skin
  (`tools/skin_harlequin_glove.py --body=GNO_F`).
- Where each piece ends: the openings are flat cuts, as on Body Type 1. Carried to her arm they strayed off their planes
  (top 2.25 mm, knuckles 2.59) and were cut again as planes (0.38, 0.52 mm; Body Type 1 0.27, 0.60), the cut's points
  held off her skin by 0.25 mm at least (plan §11). Three quads whose UV corners lay three in a line are split on their
  other diagonal for the export (`tools/harlequin_refit/split_flat_uv_quads.py`).

## Fit

- Which pieces hang and which are skin tight: skin tight.
- Where each hanging piece leaves the body: none.
- What each skin-tight piece shows of the form under it: her arm; gap to it least 0.25 mm, median 1.40 (Body Type 1 0.23,
  1.10). Top opening 267 mm round, knuckles 222 mm (Body Type 1 253, 181): her arm is thicker for its length.
- Ease, length and where the edges fall: from her upper arm to her knuckles, as Body Type 1's carried.
- Each joint a piece crosses: elbow and wrist. Her idle bends the elbow as Body Type 1's run does, and the inner elbow
  folds to the same depth (2.0 mm; Body Type 1's run 2.5, sprint 2.0, passed in game). Run 2.5, sprint 2.8.
- At rest: no crossings, nothing inside her arm. Export check: 0 fail; 807 faces near the skin face into it (Body Type 1
  790: the turned edges' undersides).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Glove | tight | its own grip | over the skin | as Body Type 1's | as Body Type 1's, the openings flat cuts | the top band on the upper arm; the knuckles; the thumb opening |

## Opening

As Body Type 1's: pulled on over the hand, the thumb through its opening.

## Independent review

2026-12-17, the garment-reviewer agent on the gnome fit (`renders-gno/`). It listed: nothing visible holds the top
up (a stretch glove grips by its negative ease; as Body Type 1's, answered in its review); the knuckle edge pinched and
crumpled, the thumb opening kinked and standing off the thumb's base (each about 1 mm, as Body Type 1's second pass).
Could not judge: the ease at each girth, getting it on, the seam (painted), the top edge's thickness, the bent arm (the
pose checks above). All in Body Type 1's shipped glove; the user, 2026-12-17: "leave the rest".

<!-- audited-meshes
GNO_F.glb f47fd4940bc3fd5652f9456a7089706111896491ff31683491d930aab11f9390
-->
