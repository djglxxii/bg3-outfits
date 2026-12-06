# Garment review: Mulhorandi Priestess Regalia (Test: hinged links)

Record only: the user chose painted hinges instead (2026-12-06, "these details are so tiny they aren't worth the
triangles. I would paint them on instead"); the test item left the mod in 1.0.0.27 and its build files were removed.

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit mulhorandi-regalia-b --stamp`.

Test B, built with 1.0.0.25 (2026-12-06; the user: "build the hinge test"): Mulhorandi Priestess Regalia with one change,
a hinge in every join between the bandeau's links (65 on the back band, the clasp's two ends included, 4 on the bar).
Each hinge is three knuckles 2.2 mm across in the 1.2 mm gap, 0.3 mm apart, sharing the links' 9 mm height: the top and
bottom ones rolled from one link and the middle one from the next, each set 0.5 mm toward its own link so it laps that
link's end by 1.0 mm and touches the other's; a pin 1.3 mm across runs through all three, its riveted ends 0.35 mm past
the outer knuckles (knuckle wall 0.45 mm). Built in four rounds with the reviewer (below).
Everything else is the Regalia's, and so is the rest of this record; the bandeau's weights are the Regalia's (the hinges
are left out of the averaged weights). Built from `reference/game/workbench/mulhorandi-priestess-hinges.blend`
(`MP_HINGES=1` for `tools/create_mulhorandi_cloth.py` and `tools/export_mulhorandi.py`). Body 60,468 triangles against the
Regalia's 52,740 (+7,728, 112 a hinge). Construction check of the bandeau: `review/construction-check.json` (78% back layer, 1.9 mm median,
no raw edges). The hinges lie inside the links' footprint: the bandeau's nearest point to the skin is 0.5 mm, as in the
Regalia, so the pose checks are the Regalia's. Renders: `review/renders-1025b/`.

The Regalia's record follows.

Build 1.0.0.24 (2026-12-06), audited after the fact at the user's request: the outfit was finished before the garment
review existed (2026-12-05). The faults it found are listed under "1.0.0.24 faults" below, with what 1.0.0.25 did about
each.

Build 1.0.0.25 (2026-12-06): the fixes (the user: "I'll go with your recommendations"). The girdle's discs and plaque
are closed and riveted to a bronze band that holds the skirt's top and opens under the plaque; the bandeau's back band
closes with a box clasp; the brief's top is turned and its cords' ends closed; the skirt has a rolled hem round all four
edges, and its top under the band (and the cords there) move with the band. Unchanged: the plates, the skirt's shape and
see-through, everything the user passed in game.

This item holds the cloth group (belt, skirt, brief, bandeau; workbench `reference/game/workbench/mulhorandi-priestess.blend`,
`tools/create_mulhorandi_cloth.py`, `tools/mulhorandi_lib.py`) and the jewels and crown, whose rows are in
`projects/mulhorandi-jewels/review/audit.md` and `projects/mulhorandi-crown/review/audit.md`. Measurements:
`review/construction-check.json` (check_garment.py `--construction --hanging MP_Skirt,MP_Belt`); the pose check over
every loop of both animation sets that wear HUM_F (human and elf idle 4, walk 8, run 24, sprint 16 samples;
`tools/mulhorandi_cloth_poses.py` driven through `anim_poses.loop_files`, the hem tube left out because it faces every
way); the skirt's top against the girdle's band in the same loops (12 samples each). Renders: `review/renders-1025/`.

## Design

- What it is, in plain words: a priestess costume after ancient Egypt: a sheer linen wrap skirt with rolled hems, its
  top held under a girdle of bronze spiral discs riveted to a bronze band with a clasp plaque at the back; a small thong
  brief under it; a bandeau of two rigid metal plates joined by a linked bar in front and a linked metal band with a box
  clasp round the back; with the broad collar, arm rings, cuffs and crown.
- Its part of the costume: the top half (camp clothes), the version with all the jewellery. Mulhorandi Priestess Wrap
  is the same top half without jewels and crown, which are also sold as Underwear items for the Wrap. Open question for
  the user: under the 2026-12-05 rule optional extras live in Underwear items, and Regalia bakes them into the top half
  (the combination items were the user's design, 2026-11-30); Regalia worn with the Jewels or Crown item draws them
  twice.
- Could it be cut and sewn; what each piece is made of: skirt, one rectangle of open-weave linen with a rolled hem;
  brief, stretch cloth (the Aerobics leotard's shell cut low, its top turned) with round cords sewn into its corners;
  bandeau plates hammered metal, the bar and back band metal links; girdle, cast bronze discs and plaque riveted to a
  bronze band.
- Would a garment designer do it this way; what each piece is for: the girdle's band grips the skirt's top to the hips
  and carries the discs; the skirt covers the hips and legs to below the knee, open at her left hip (Back A); the brief
  is modesty under the sheer skirt; the bandeau covers the breasts.
- When she moves, what keeps each resting or lapped piece in place: the band grips the skirt's top; the skirt's top
  under the band and the brief's cords there take the band's weights (z above 1.085, blended over 12 mm), so they move
  together: skirt top outside the band 0 vertices in every human and elf loop (before that: 0.8-1.1 mm in idle, walk
  and run). The skirt below is skinned to z 0.97 and simulated below. Pose check, held part of the skirt against body
  and brief: human and elf idle, walk and run 0 (human run: one brief vertex, 0.1 mm); sprint, human 13 v and elf 16 v
  of the thigh 30 mm or more out, brief 119-134 v: the known sprint case, not looked at in game.

## Fit

- Which pieces hang and which are skin tight: skirt hangs from the girdle; girdle taut round the hips; brief skin
  tight; bandeau plates rigid over the breasts, back band tight on the ribs (the user, 2026-11-30: "it would be tight
  otherwise the entire thing would fall off. You can make it follow the contours of the body").
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): skirt -0.5 deepest, p95 -4.6, 0% past
  5 mm, on or outside the tape line everywhere; it leaves the body at the hips and falls plumb. Girdle -0.2 deepest
  (outside the line all round). Bandeau back band 7.3 deepest at the side under her right arm (x .136, z 1.392), p95
  3.6, 2% past 5 mm: the band follows the ribs by the user's word; there the arm's root is in the body section. Brief:
  skin tight between the legs, so the hull figure (102 mm) does not apply.
- What each skin-tight piece shows of the form under it: the brief is the leotard's fitted shell; the back band follows
  the rib cage.
- Ease, length and where the edges fall: skirt 8 mm off the plumb hull, 17 mm over the hip crease in front, 6 mm under
  the band; hem below the knee; girdle z 1.085-1.12; its band 30 mm tall, covering the skirt's rolled top (to z 1.1165);
  brief top at z 1.042.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Skirt | hangs | the girdle's band, pressing its top edge to the hips | under the band, 0.7 mm under its inside: gripped by it, and moving on its weights | one layer of sheer linen (4% back layer: the hem): kept single, as a second layer would hide the see-through the user picked | rolled hem, a 3 mm tube round all four edges (the check still counts the sheet's edge, which runs inside the roll) | both vertical edges at her left hip, hemmed, free |
| Girdle band | taut | itself, closed by the tongue under the plaque | under the discs and plaque (riveted: the discs' bosses), over the skirt's top | 1.8 mm bronze, closed | closed | its two ends under the plaque, 3 mm apart, joined by the tongue |
| Girdle discs (24 x 34.7 mm) | rigid | rivets through their bosses into the band | on the band; each laps its neighbour 0.7 mm | 3 mm dome, closed back on the band | rim raised, closed | - |
| Clasp plaque (67.6 x 30 mm) | rigid | riveted to one end of the band | on the band, over its opening | 3 mm, closed back | raised border | the tongue on its back end slides into the other end of the band |
| Brief | tight | the cords round the hips | under the skirt and girdle | 64% two layers, 1.4 mm | leg edges and top turned in (the check counts the turn's inner edge, hidden inside) | - |
| Brief cords (2 mm) | tight on the skin | sewn into the brief's corners | under the girdle at the hips, on its weights there | round, closed | - | each end closed, inside a corner |
| Bandeau plates (2) | rigid | the bar and back band | over the skin, 1 mm off the nipple | 3 mm, two faces | closed | - |
| Bandeau bar (5 links, hinged) | rigid | the plates' inner edges | ends 7 mm in behind each plate (the user, 1.0.0.6) | closed links | closed | the plates |
| Bandeau back band (67 links) | tight | the plates' outer edges and the clasp | leaves each plate along its curve; each link hinged to the next | 9 mm links, closed | closed | the plates; the box clasp at the back centre |
| Hinges (69, test B) | rigid | three knuckles, two rolled from one link and one from the next, on a pin through all three | each knuckle laps its own link's end 1.0 mm and touches the other link's end | knuckles 2.2 mm, pin 1.3 mm, all closed | closed: the pin's ends riveted 0.35 mm past the outer knuckles | - |
| Bandeau box clasp | rigid | the band's two halves | two 10 mm halves, 12 mm tall, meeting at the back centre | 4 mm, closed | closed | - |

## Opening

The skirt is wrapped from her left hip round her right and its top laid under the girdle's band. The girdle opens under
the plaque: the plaque is riveted to one end of the band and its tongue slides into the other end, so it comes off over
the hips when open. The bandeau opens at the back centre box clasp; the plates come off forward. The brief steps on.

## Independent review

1.0.0.24 (2026-12-06), garment-reviewer agent, from the 1.0.0.24 clay renders in `review/renders-1024/` of the regalia,
jewels, crown and sandals projects (no off-body views), the source front and Back A pictures:
- Skirt opens on her right, not her left (cloth_front, cloth_left). Not a fault: the workbench is mirror-handed, so its
  renders show her left as her right; in game the opening is at her left hip (the user's 1.0.0.15 report). The
  1.0.0.25 brief says so.
- Belt discs touch edge to edge with nothing joining them: fixed in 1.0.0.25 (riveted to a band).
- Bandeau plates curved one way, touching the breast only near the point; they stop at mid-breast. The lower curve
  showing is the user's design ("the bottom of the breast slightly exposed"); the plates' shape and lean were set with
  the user in game (1.0.0.5-1.0.0.7). **Question for the user**, open.
- Could not judge: where the brief's cords end (sewn into the corners, measured), what joins skirt and girdle (fixed:
  the band), whether the plaque opens (fixed: the tongue), whether the bandeau's side joins open (fixed: the back
  clasp), the skirt's hem thickness (fixed: the rolled hem).
- Differences from the source: the bandeau's panels are smaller and its back a thin band (the user's redirect, 2026-11-30);
  the skirt's back covers the whole seat (Back A, the user's pick).

1.0.0.24 faults found by the audit itself and what 1.0.0.25 did: skirt one sheet with raw edges (rolled hem; kept one
layer, see the table); girdle discs and plaque open-backed and unjoined (closed, riveted to a band); nothing held the
skirt (the band grips it); no opening on the girdle or bandeau (tongue under the plaque, box clasp); brief top a raw
cut and cord ends open (turned, closed).

1.0.0.25 (2026-12-06), garment-reviewer agent, a fresh one, from the 1.0.0.25 clay renders in `review/renders-1025/` of the regalia, jewels, crown and sandals projects (told the renders are mirror-handed), the source front and Back A pictures. No new construction fault in what 1.0.0.25 changed; it confirmed the skirt's rolled hem and finished opening edges.
- Brief: the side strings stop at the girdle's lower edge. Not a fault: each string runs from the front corner up over
  the hip bone under the girdle's band (peak z 1.105) and down to the back corner, sewn in at both ends; the band hides
  the top of the arc.
- Bandeau back band: loose flat tiles with gaps and no links joining them; the box clasp has no visible catch. The
  links are boxes 1.2 mm apart, as the bar between the plates, which the user asked for and passed in game ("the same
  notched metal look", 1.0.0.5-1.0.0.6); the hinge pins between them are small hardware, neither built nor painted.
  **Question for the user**, open: pins between the links (tiny geometry, or painted on the link texture).
- Bandeau plates bent one way only, top edge off the skin, would tip forward when she bends: the same question as
  1.0.0.24, open for the user.
- Could not judge: where the girdle opens (under the plaque by design, out of sight: the band's two ends 3 mm apart
  with the tongue across, measured on the mesh); what holds the skirt's top (the band, 0.7 mm over it, and the same
  weights, measured); the brief's top edge looked wavy: it was, from the turned edge's shading, and was fixed in this
  build (the turn flat-shaded, `renders-1025/cloth_noskirt_front.png` re-rendered smooth).
- Differences from the source as in 1.0.0.24, plus: the reference's discs are flat spirals (the spirals are in the
  texture); the opening at her left hip is wider than the reference's (Back A, the user's pick).

The user's decision, 2026-12-06: "I think the set of changes complete the outfit. I approve. I dont see any need to make more changes." The open questions above are closed as they stand: the plates' shape and lean, no pins between the bandeau's links, and Regalia keeping the jewels and crown in the top half.

Test B (2026-12-06), garment-reviewer agent, a fresh one, from the test's own clay renders in `review/renders-1025b/` and
the source front picture (told the renders are mirror-handed), the bandeau only. Four rounds on the link joints:
- B1, one rod 1.6 mm across in each gap: "a pin stands in each gap, but nothing holds it". Fixed: knuckles.
- B2, three six-sided knuckles alternating between the links, no pin showing: read as square tongues with nothing
  through them. Fixed: eight-sided knuckles, pin heads.
- B3, heads on the axis, nothing between the knuckles: with a level view (`bandeau_joint_out`) it found the knuckles
  alternating, each flush on its own link, clear of the other, and free to turn; but the gaps between knuckles were
  empty, so the heads held nothing. Fixed: the pin one rod through all three.
- B4: the pin shows in the gaps and the hinge is sound. Its fault: the pin looks nearly as wide as the knuckles
  ("roughly nine-tenths"), leaving the knuckle wall too thin; a jeweller's pin would be a third to half the knuckle,
  its ends peened into a dome. Measured: pin 1.3 mm in a 2.2 mm knuckle (0.59), wall 0.45 mm. **Question for the
  user**: a thinner pin with domed heads would add about 2,000 triangles more [mine], for detail under a pixel in game.
- Could not judge: the inner corners of the links meeting as the band bends. The bandeau is rigid on one set of
  weights, so the band never bends in game; the links' inner corners are 1.2 mm apart, as in the Regalia.
- Its other findings apply to the Regalia as much (unchanged pieces), and go to the user: the plates curved one way and
  standing off the breast (closed by the user as they stand, 2026-12-06); nothing showing how the bar and the band are
  fixed to the plates (new: the bar runs 7 mm in behind each plate, the user's 1.0.0.6; the band's end link starts 4 mm
  inside the plate's edge); the box clasp's two blocks show no catch (small hardware, not built); nothing stops the top
  riding up or down (the back band is tight on the ribs, the user's 2026-11-30 design); the links' square edges.

<!-- audited-meshes
HUM_F.glb a175b946fab5c08ddd62a0e5938999f3a5492ed91b8fba5e5da206bd1ac55c4f
-->
