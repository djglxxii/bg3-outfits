# Garment review: Harlequin Choker

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-choker --stamp`.

Build 1.0.0.57, 2026-12-11: a new item. The user approved moving the choker out of the Harlequin Motley into Underwear
items (this one alone, and the Choker and Glove). The mesh is the Motley's choker as it shipped in 1.0.0.53-1.0.0.56 and
passed in game on every Body Type 1 race, cut out of the Motley's GLB at every level (`tools/split_harlequin_choker.py`):
the same 4,162 vertices and 3,936 triangles at LOD 0, the same positions, normals, tangents and weights byte for byte, and
the Motley's distance versions of it (1,258 / 1,086 / 916 triangles from 6 / 12 / 25 m). Only its UVs moved, by whole
texels, into its own 1024 atlas (below). Every vertex lies on the workbench `HQ_Choker` (0.0004 mm at most,
`projects/harlequin/review/bt1-1057/split-checks.json`). So the design, fit and construction answers are the Motley's
review of the choker (`projects/harlequin-motley/review/audit.md`, rows "Choker band" and "Pendant", faults 4 and 8, and
the 1.0.0.53 normals fix), read again here for the choker worn on its own.

Evidence: `export-check.json` (check_garment on the workbench choker, prepared as the export does: 0 fail; warnings
answered below), `renders-1057/` (26 views, `tools/render_harlequin_garment_review.py item=choker`), textured renders as
built in `projects/harlequin/review/bt1-1057/choker_*.png`, `projects/harlequin/review/bt1-1057/split.json` and
`split-checks.json`.

The maps: the choker took 131 UV islands spread over the Motley's 4096 atlas. They are moved whole, without resampling or
rotation, into a 1024 atlas: islands whose boxes overlapped move together (22 boxes), each box carries 8 px of the Motley's
own texels round it, packed by a skyline (60% of the atlas used). The rest is the choker's median gold tone, a flat normal
and Metal_Primary, with a 64 px clear block for the cut-out shader's check. Every close-up triangle's centre reads the same
texel in all four maps as before (checked by the script). The dye: Metal_Primary only, the Motley's default.

## Design

- What it is, in plain words: a stiff gold choker, a band 18 mm tall worn close round the neck, closed at the back by a
  box clasp, with a small diamond pendant hanging at the front from a bail, a ring and an oval link. The d20 maker's badge
  is engraved on the pendant's face.
- Its part of the costume, and why the costume makes sense without it: an optional Underwear item. Nothing in the Motley or
  the Heels and Stockings ends at it, rests on it or is covered by it: the Motley's straps run over the shoulders to the
  cups and the back, never to the neck (renders `projects/harlequin-motley/review/renders-1057/close-neck-v-front.png`,
  `projects/harlequin/review/bt1-1057/motley_neck_front.png`). It rests on the neck itself, so it does not float when worn
  alone.
- Could it be cut and sewn; what each piece is made of: a band of sheet gold rolled to a cone and edged with a 0.5 mm
  chamfer, a box clasp at the back; wire bail, ring and link; the diamond a cast solid with a bevelled rim.
- Would a garment designer do it this way; what each piece is for: the band carries the pendant and is the decoration;
  the clasp closes it; the bail, ring and link let the pendant swing. Each part has a job.
- When she moves, what keeps each resting or lapped piece in place: the band is rigid and follows the neck's skin
  (`tools/skin_harlequin_motley.py`); the pendant is rigid on the band's own weights.
- Where each piece ends, and whether the source shows that end or it is a guess: the band closes on itself at the clasp
  (the source shows the front only: the back clasp is ours, agreed at stage 3); the pendant ends at the diamond. The
  source's pendant is smaller and closer under the band; the longer drop and the diamond were agreed at stage 3.

## Fit

- Which pieces hang and which are skin tight: the band is a rigid ring fitted to the largest of the 31 heads' necks; the
  pendant hangs.
- Where each hanging piece leaves the body and what it bridges: the pendant hangs from the bail to where the chest stops
  it, tilted 28 degrees, the diamond 0.51 mm off the neck at the least (Motley audit, Fit; measured on the heads' necks,
  which the workbench body does not have above z 1.515: the renders show air there).
- What each skin-tight piece shows of the form under it: none; the band is rigid, its inner face leaning with the neck
  1.5 mm off it (`references/accessories.md` §10).
- Ease, length and where the edges fall: band 18 mm tall at the base of the neck, as the Motley's choker.
- Each joint a piece crosses, and whether it creases there and how: none; a rigid metal band.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Choker band | rigid, in three parts: the front arc and two back quarters, hinged at the sides (painted, 1.0.0.58) | its box clasp at the back | round the neck, on nothing else | closed solid, 1.6 mm | 0.5 mm chamfers, rims split as sharp edges (1.0.0.53) | the clasp: the box is the plate on the band; the split and push tab are painted (Motley fault 8); a hinge at each side (painted) |
| Clasp box | rigid | soldered to the band at the back | over the band | closed solid | closed | - |
| Bail | rigid | soldered under the band's lower edge at the front | under the band | closed wire | round | - |
| Ring | hangs | through the bail | - | closed wire | round | - |
| Oval link | hangs | through the ring | - | closed wire, 13 mm long | round | - |
| Diamond (with its own bail) | hangs | its bail through the link | in front of the throat and chest | closed solid, bevelled rim | closed | its tip, in its bail |

check_garment (`export-check.json`), 3 warnings, each answered: the object name (the workbench copy's name, not the
shipped mesh's); edge length (a rigid band, nothing bends inside it); 536 faces near the skin face into it (the band's
inner face, the inside of a closed solid). At rest: no crossings in the close-up mesh; the distance versions keep the
Motley's own levels (32 / 63 / 114 crossing pairs inside the choker, as they were inside the Motley's levels).

## Opening

The band opens at the box clasp at the back of the neck: the band's end goes into the box at its split side (painted).
Since 1.0.0.58 the band is hinged at both sides (painted, below), so it is put on as a hinged collar is: the clasp
released, the two back quarters swing out on their side hinges, the front arc with its bail and pendant goes to the
throat, and the quarters close round the back of the neck into the box.

2026-12-11, 1.0.0.58 (maps only; no vertex, UV or weight changed, MSK byte for byte): the Independent review's fault 2
answered on the user's word ("do a painted hinge and let's leave it at that"). Two hinges painted, one at each side at
the band's widest point (x +-60.6 mm, 8 mm behind its middle, 90 degrees round from the clasp): a jeweller makes a rigid
collar with a back clasp and a front pendant as a front arc and two back quarters hinged at the sides, so the pendant
and its bail never move; one hinge at the front would sit under the bail or lopsided beside it. Each hinge, in the
clasp's scale and style: a barrel 2.2 mm wide standing 0.25 mm proud across the outer face and chamfers, three knuckles
with fine seams between them, a split either side where each band end meets the barrel (through the whole band, inner
face and rims too, 0.18 mm deep), and the pin's end on the top and bottom rims. It multiplies the maps' own tone, so
the aged-gold grime runs on across it. Painted per texel from 3D positions in the choker's own atlas, gutters included
(`tools/paint_harlequin_choker_hinges.py`, called by `tools/split_harlequin_choker.py` too; `hinges.json`). At game size
it reads as a fine line at most. Renders before and after: `projects/harlequin/review/bt1-1058/` (side, front, back, q,
hinge_left, hinge_right, game). The mesh is unchanged, so the stamp below stands.

## Independent review

2026-12-11, the garment-reviewer agent on 1.0.0.57 (`renders-1057/`, `projects/harlequin/review/bt1-1057/`), with the
source picture.
1. Pendant not plumb, its lower tip forward in the air in front of the sternum. Measured again a second way: the workbench
   body has no neck above z 1.515, and the diamond rests 0.51 mm off the heads' necks at the least, tilted 28 degrees
   where the chest stops it (Motley audit, Fit, fault 4). The air in the renders is the missing neck. Unchanged since it
   passed in game; not changed.
2. A stiff closed band with one opening and no hinge could not spread to go round a neck. New: the earlier reviews did not
   raise it. A real rigid collar has a hinge at the side or is springy. Proposed to the user, not built: paint a hinge on
   the band (as Mulhorandi's links), or call the band springy as it is.
Could not judge: the band against the neck (the body has no neck; passed in game on every Body Type 1 race); whether the
clasp box stands proud (it does: a plate on the band, `renders-1057/close-choker-back-clasp.png`); the gold's patchy tone (the `tl.aged_metal` grime the user
asked for, "too perfect").
Differences from the source it listed (narrower band higher on the neck, a small pendant close under the band, no d20):
agreed with the user at stage 3 and passed in game.

<!-- audited-meshes
HUM_F.glb 2f945fe3a339d55e7c29c9e5cb66aa22912db3ad2c4340493d0dbdd777afa8ec
-->
