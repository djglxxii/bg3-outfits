# Garment review: Harlequin Choker and Glove (GNO_F)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-choker-glove --body GNO_F --stamp`.

Build: the gnome fit (GNO_F), 2026-12-17, to ship as a test build above 1.0.0.60. The plan and every measurement:
`projects/harlequin/review/gnome-plan.md` (stages A-E, §8-§12). The workbench is made by one tool,
`python tools/refit_harlequin.py GNO_F` (`reference/game/workbench/harlequin-gno.blend`): Body Type 1's shipped pieces carried
to her body by the body map (`tools/refit_to_body.py`), rigid parts kept rigid and scaled one factor per piece, then
weighted on her body. Design and construction are Body Type 1's (`review/audit.md`, passed in game on every Body Type 1
race); below, what is new or different on her. Renders: `review/renders-gno/` (`tools/render_harlequin_garment_review.py
body=GNO_F`). Export check: `review/export-check-GNO_F.json`; distance versions `review/lods-GNO_F.json`.

The item is the glove and the choker together, as Body Type 1's (`review/audit.md`): `art/mesh/GNO_F.glb` holds her
glove (`harlequin-glove`'s GNO_F.glb, every level) and her choker (`harlequin-choker`'s), written by
`tools/split_harlequin_choker.py --body=GNO_F`. Each is reviewed in its own item's `review/audit-GNO_F.md`; nothing here
is new.

## Design

- What it is, in plain words: the glove and the choker as one Underwear item; see `harlequin-glove` and `harlequin-choker`
  `review/audit-GNO_F.md`.
- Its part of the costume: an optional Underwear item, as Body Type 1's.
- Could it be cut and sewn; what each piece is made of: see the two items.
- Would a garment designer do it this way; what each piece is for: see the two items.
- When she moves, what keeps each resting or lapped piece in place: see the two items.
- Where each piece ends: see the two items.

## Fit

- Which pieces hang and which are skin tight: see the two items.
- Where each hanging piece leaves the body: see the two items.
- What each skin-tight piece shows of the form under it: see the two items.
- Ease, length and where the edges fall: see the two items.
- Each joint a piece crosses: see the two items. They do not meet (the glove on the right arm, the choker on the neck).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Glove; choker | see the two items | see the two items | they do not meet | see the two items | see the two items | see the two items |

## Opening

See the two items.

## Independent review

2026-12-17: the glove's and the choker's reviews, in their own items' `review/audit-GNO_F.md`.

<!-- audited-meshes
GNO_F.glb 6c33c35ab7772e14b4e4d63d64998d99ede801347b0aeae739dd38a1fbadbd35
-->
