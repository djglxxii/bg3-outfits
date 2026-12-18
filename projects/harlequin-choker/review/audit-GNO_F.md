# Garment review: Harlequin Choker (GNO_F)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-choker --body GNO_F --stamp`.

Build: the gnome fit (GNO_F), 2026-12-17, to ship as a test build above 1.0.0.60. The plan and every measurement:
`projects/harlequin/review/gnome-plan.md` (stages A-E, §8-§12). The workbench is made by one tool,
`python tools/refit_harlequin.py GNO_F` (`reference/game/workbench/harlequin-gno.blend`): Body Type 1's shipped pieces carried
to her body by the body map (`tools/refit_to_body.py`), rigid parts kept rigid and scaled one factor per piece, then
weighted on her body. Design and construction are Body Type 1's (`review/audit.md`, passed in game on every Body Type 1
race); below, what is new or different on her. Renders: `review/renders-gno/` (`tools/render_harlequin_garment_review.py
body=GNO_F`). Export check: `review/export-check-GNO_F.json`; distance versions `review/lods-GNO_F.json`.

## Design

- What it is, in plain words: Body Type 1's choker (`review/audit.md`): a rigid gold band 18 mm tall closed by a box clasp
  at the back, hinged at the sides (painted), with a diamond pendant on a bail, ring and link.
- Its part of the costume: an optional Underwear item, as Body Type 1's.
- Could it be made; what each piece is made of: as Body Type 1's. It is made again at her neck by the same script
  (`tools/create_harlequin_choker.py --body=GNO_F --oval=1`): the band fitted to the largest of her six heads' necks, the band,
  clasp, bail, ring, link and pendant keeping their own sizes (her neck is thicker than Body Type 1's). It takes Body Type
  1's UVs loop for loop (`tools/harlequin_refit/choker_uvs.py`) and is split out of the Motley's export as Body Type 1's
  was (`tools/split_harlequin_choker.py --body=GNO_F`): its UVs in the choker's atlas are the shipped choker's to 0.0000
  texels, so it wears the same maps (`projects/harlequin/review/gnome/stageF-split.json`).
- Would a designer do it this way: as Body Type 1's.
- When she moves, what keeps it in place: the band on her neck's skin (her head B's neck), the pendant 67% on the band's
  front, 21% chest (Body Type 1's PENDANT_CHEST 0.9 rule: `tools/skin_harlequin_motley.py --body=GNO_F`).
- Where each piece ends: as Body Type 1's.

## Fit

- Which pieces hang and which are skin tight: the band rigid; the pendant hangs.
- Where each hanging piece leaves the body: the pendant hangs from its bail, tilted 27.0 degrees where her chest stops it
  (Body Type 1 28.3), z 0.996-1.026.
- What each skin-tight piece shows: none.
- Ease, length and where the edges fall: each edge of the band is an oval by its own numbers (a centre, a width and a
  depth), the smallest that clears the largest of her necks: lower 141.6 x 134.2 mm, upper 113.3 x 129.5, off the traced
  neck median 4.2 / 0.6 mm. Traced as Body Type 1's was, her neck's outline put a corner in the band at each back side
  (the fresh-eyes review, 2026-12-17). Band at 1.053-1.071 m, 443 mm round (Body Type 1 364); least gap off the largest
  of her heads' necks 0.54 mm (Body Type 1 0.51) (plan §11).
- Each joint a piece crosses: the neck, rigid band, as Body Type 1's.
- At rest: 3,936 triangles, no crossings. Distance versions 1,446 / 1,162 / 972 triangles (Body Type 1 1,258 / 1,086 / 916).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Band, clasp box, bail, ring, link, diamond | as Body Type 1's | as Body Type 1's | as Body Type 1's | as Body Type 1's, own sizes | as Body Type 1's | as Body Type 1's |

## Opening

As Body Type 1's: the clasp released, the back quarters swing out on the painted side hinges, closed round the neck.

## Independent review

2026-12-17, the garment-reviewer agent, twice on the gnome fit (`renders-gno/`). First pass: a corner in the band at
each back side (new on her: fixed, each edge an oval, see Fit); the jump ring only touching the diamond's top point (as
Body Type 1's). Second pass, on the oval band: the corners gone. It listed: no ease off the largest neck (0.54 mm; Body
Type 1's 0.51, passed in game); no opening or hinge to be seen (both painted, as Body Type 1's); the ring into the
band's lower edge with no loop seen (as Body Type 1's); the pieces in one colour (one object). Nothing new on her; the
user, 2026-12-17: "leave the rest".

<!-- audited-meshes
GNO_F.glb 97217d3fae3d15ff9acaa3b2cb511cdabd899f3885358aa7d7feac1b2e2ad4c6
-->
