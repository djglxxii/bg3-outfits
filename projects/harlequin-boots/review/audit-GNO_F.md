# Garment review: Harlequin Heels and Stockings (GNO_F)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-boots --body GNO_F --stamp`.

Build: the gnome fit (GNO_F), 2026-12-17, to ship as a test build above 1.0.0.60. The plan and every measurement:
`projects/harlequin/review/gnome-plan.md` (stages A-E, §8-§12). The workbench is made by one tool,
`python tools/refit_harlequin.py GNO_F` (`reference/game/workbench/harlequin-gno.blend`): Body Type 1's shipped pieces carried
to her body by the body map (`tools/refit_to_body.py`), rigid parts kept rigid and scaled one factor per piece, then
weighted on her body. Design and construction are Body Type 1's (`review/audit.md`, passed in game on every Body Type 1
race); below, what is new or different on her. Renders: `review/renders-gno/` (`tools/render_harlequin_garment_review.py
body=GNO_F`). Export check: `review/export-check-GNO_F.json`; distance versions `review/lods-GNO_F.json`.

## Design

- What it is, in plain words: Body Type 1's ankle boots on a heel with an ankle strap, buckle and inside zip, over
  thigh-high stockings with a gold top band and a folded welt (`review/audit.md`).
- Its part of the costume: the camp shoes, with the Motley, whose garter clips hold the stockings up.
- Could it be cut and sewn; what each piece is made of: as Body Type 1's. On her the heel is Larian's own gnome ratio, x0.6
  (the user picked it from x0.6, x0.68 and x0.75, plan §9), the whole boot scaled with her foot, one factor per piece.
- Would a garment designer do it this way: as Body Type 1's.
- When she moves, what keeps each piece in place: weighted on her body (`tools/skin_harlequin_boots.py --body=GNO_F`),
  Body Type 1's heights carried by the map (0.1406 / 0.2067 / 0.5676); at the boot's rim the stocking's weights equal the
  boot's (difference 0.0000).
- Where each piece ends: the boot as Body Type 1's. The stocking is cut 20 mm shorter for her shorter thigh, its top at
  0.4775 m (0.37 of her thigh from the hip, Body Type 1's share), so the suspender hangs below her hip crease (the user,
  2026-12-17; plan §12.1). The shortening is taken from the plain leg between 0.32 m (13 mm over her knee joint) and the
  band, which keeps its height; the stocking stays a shell of her leg, each point at its old offset off the skin.

## Fit

- Which pieces hang and which are skin tight: the stocking is skin tight; the boot is a stiff shoe.
- Where each hanging piece leaves the body: none hang.
- What each skin-tight piece shows of the form under it: her knee and calf, as a stocking does; its top band grips the
  thigh at 0.457-0.4775 m.
- Ease, length and where the edges fall: the boot's rim at 0.14 m (Body Type 1's 0.25 carried); the stocking's top edge
  a level cut, 1.5 mm off its own plane at most (Body Type 1's 1.6), tilted 6 degrees as on Body Type 1.
- Each joint a piece crosses: ankle (the boot's own collar, as Body Type 1's), knee (the stocking): behind the knee the
  stocking crosses itself and her body in walk, run and sprint as Body Type 1's does (self 8/12/10 frames against 13/13/13;
  into the body 278/707/585 pairs against 316/569/721), measured at stage B before the shortening, which leaves the knee
  as it was (the shortening starts 13 mm above her knee joint).
- At rest: no crossings; the stocking inside the boot (hidden by the boot's mask) as on Body Type 1. Export check: 0 fail;
  warnings 3,085 vertices more than 1.5 mm inside the body (Body Type 1 4,268: the stocking's foot under the boot's masked
  region) and 3,637 faces facing the skin (Body Type 1 3,453: the boot's lining).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Boot upper, sole, heel, strap, buckle, zip | as Body Type 1's | as Body Type 1's | as Body Type 1's | as Body Type 1's, scaled with her foot; heel x0.6 | as Body Type 1's | as Body Type 1's |
| Stocking | tight | its band's grip; the Motley's garter clips on its welt | under the boot from the rim down; the clip's button under the welt | as Body Type 1's | the gold band and folded welt, as Body Type 1's | its top at 0.4775 m, a level cut, 20 mm shorter than carried |

## Opening

As Body Type 1's: the stocking is rolled on from the toe; the boot opens at its inside zip, the ankle strap buckles.

## Independent review

2026-12-17, the garment-reviewer agent on the gnome fit (`renders-gno/`). It listed: the welt standing off the thigh, a
corner in the welt at the inner thigh and the inner layer showing above the fold at the back; the ankle strap off the
shaft; the rear clip's loop outside the welt; a sliver off the boot's outer quarter and a lumpy toe box. The first five
are Body Type 1's (its reviews below, passed in game); the toe box comes from the boot scaled to her foot (stage B).
The user, 2026-12-17: "leave the rest"; the toe box is judged in game.

<!-- audited-meshes
GNO_F.glb 3f90088ba623b55b7bd8b024c60cc6821a117f780a16ad7b35a1f2ba7a7063e1
-->
