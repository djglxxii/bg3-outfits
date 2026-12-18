# Garment review: Harlequin Motley (GNO_F)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-motley --body GNO_F --stamp`.

Build: the gnome fit (GNO_F), 2026-12-17, to ship as a test build above 1.0.0.60. The plan and every measurement:
`projects/harlequin/review/gnome-plan.md` (stages A-E, §8-§12). The workbench is made by one tool,
`python tools/refit_harlequin.py GNO_F` (`reference/game/workbench/harlequin-gno.blend`): Body Type 1's shipped pieces carried
to her body by the body map (`tools/refit_to_body.py`), rigid parts kept rigid and scaled one factor per piece, then
weighted on her body. Design and construction are Body Type 1's (`review/audit.md`, passed in game on every Body Type 1
race); below, what is new or different on her. Renders: `review/renders-gno/` (`tools/render_harlequin_garment_review.py
body=GNO_F`). Export check: `review/export-check-GNO_F.json`; distance versions `review/lods-GNO_F.json`.

## Design

- What it is, in plain words: Body Type 1's bodysuit (`review/audit.md`, Design): a high-cut satin bodysuit, piped in
  gold, with crossed shoulder straps, side straps and a garter harness; on her the choker is its own item, as since
  1.0.0.57. The same pieces, the same pattern painted in the same atlas.
- Its part of the costume: the top half, the camp clothes, with the Heels and Stockings, whose stockings its garter holds.
- Could it be cut and sewn; what each piece is made of: as Body Type 1's. On her the straps are 7.5 mm wide (x0.936), the
  garter rings 20 mm across (x0.929), the drop straps x0.909, their slides and clips x0.891: one factor per piece, by how
  much her body shrinks round it (plan §7, decision 1; §10).
- Would a garment designer do it this way; what each piece is for: as Body Type 1's.
- When she moves, what keeps each resting or lapped piece in place: as Body Type 1's, weighted on her body
  (`tools/skin_harlequin_motley.py --body=GNO_F`), Body Type 1's heights carried to her by the body map (plan §12).
- Where each piece ends: as Body Type 1's, except the suspender, fitted to her shorter thigh as a tailor would (the user,
  2026-12-17): carried as it was, the ring sat 24 mm under her hip joint (Body Type 1: 70) and folded into the hip crease
  in walk, run and sprint. The stockings are cut 20 mm shorter, the clip moves down with their welt, the ring 21 mm down
  (45 mm under her hip joint), the drop strap runs between them and the front and hip straps to the ring are cut longer,
  still straight (`tools/harlequin_refit/lower_suspender.py`; plan §12.1). Each fold of the drop strap round a bar or ring moves
  with it over 3 mm (10 mm, the first try, put Z-shaped jogs in her 52 mm strap: the fresh-eyes review, 2026-12-17).
- Left to judge in game (the user, 2026-12-17): the gusset, as narrow as Body Type 1's (about 18 mm), hangs under her
  narrower crotch ridge and shows from behind as a small tongue; the tab from each cup's piping to its connector ring is
  Body Type 1's tab and its end stands a little off her lower, rounder cup top (plan §13: two tries at each, not kept).

## Fit

- Which pieces hang and which are skin tight: as Body Type 1's: the bodysuit and piping tight, the straps taut.
- Where each hanging piece leaves the body and what it bridges: the straps keep Body Type 1's paths carried, taut; the
  lengthened front and hip straps rest on her skin at their old clearance where the longer span would pass nearer
  (lifted across their whole width, plan §12.1).
- What each skin-tight piece shows of the form under it: the bodysuit sits 4.3 mm off her skin at the median, 7.5 at the
  95th percentile (Body Type 1: 3.3), its field smoothed over 16 mm so her belly reads smooth (local roughness 0.22-0.25
  mm rms; Body Type 1 0.36) (plan §10).
- Ease, length and where the edges fall: the edges are Body Type 1's carried to her by the map; the neck's V, the leg
  line and the low back sit where they sit on Body Type 1 relative to her body.
- Each joint a piece crosses: as Body Type 1's. In her own loops (plan §12, §12.1), deepest inside her body, mm, Body
  Type 1 / her: garter walk 1.0 / 1.0, run 2.6 / 3.9, sprint 5.5 / 10.8; rings run 0.6 / 8.2, sprint 3.4 / 11.8; bodysuit
  sprint 5.0 / 8.0. In her run and sprint the raised thigh comes up nearly level and the ring on that leg tucks into the
  fold under her belly (`projects/harlequin/review/gnome/stageE-garter-lowered.png`). Weighting the ring to the thigh made
  it deeper (17.6 / 28 mm) and was not kept. Left for the game to judge (stage G). In her idle the crotch folds between
  her thighs (80 pairs; Body Type 1 4), seen only from below.
- At rest, all four items together: only the piping's own end overlap (102 pairs; Body Type 1's shipped mesh 121);
  nothing crosses her body. Export check: 0 fail; one warning, 7,930 faces near the skin face into it (Body Type 1 7,572:
  the turned hem's and straps' undersides).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Bodysuit, piping, shoulder, back and side straps | as Body Type 1's | as Body Type 1's | as Body Type 1's | as Body Type 1's, carried (the strap widths x0.936) | as Body Type 1's | as Body Type 1's |
| Front and hip garter straps (4) | taut | grown from the piping; looped round the ring and stitched back | over bare skin | as Body Type 1's, 7.5 mm wide | as Body Type 1's | the ring, now 21 mm lower: each strap cut longer, its loop moved whole with the ring |
| Drop straps (2) | taut | looped round the ring; through the connector ring; looped round the clip's bar | over bare skin, then over the stocking's band | as Body Type 1's, x0.909 | as Body Type 1's; each fold round a bar or ring moves with it (FOLD 3 mm) | the clip on the stocking's band |
| Garter rings, connector rings, clips | rigid | as Body Type 1's | the clip 2.0 mm off the stocking at the median, as before the move (Body Type 1's carried: 2.1) | rings x0.929, clips x0.891 | round | - |

## Opening

As Body Type 1's (`review/audit.md`, Opening): she steps in through the leg openings and pulls it up, the straps over her
shoulders; the drop straps clip to the stockings once both are on. The rings are closed rings the straps loop round.

## Independent review

2026-12-17, the garment-reviewer agent, twice on the gnome fit (`renders-gno/`). First pass, new on her: the drop
strap's Z-shaped jogs (fixed, FOLD 3 mm), the gusset ending in a tongue under the seat and pinched in the crease, the
cup tab's end off her piping with a corner past it (both left to judge in game, the user, 2026-12-17; plan §13). As Body
Type 1's (passed in game): the piping stopping short of the crotch, the seat and under-bust shaping, the stepped V point
from above, the back edge's join, the clip over the welt. Second pass: the jogs gone; the rest as above, and no opening
seen (stretch satin, stepped into as Body Type 1's). The user, 2026-12-17: "leave the rest".

<!-- audited-meshes
GNO_F.glb cae7b8754a5ee85f30f54cc1118ef7642b2a3819bfbd816a166c2e4009badc8d
-->
