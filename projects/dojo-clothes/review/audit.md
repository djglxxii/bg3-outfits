# Garment review: Dojo Dress

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit dojo-clothes --stamp`.

Test build (2026-12-16), build sheet version 5: the blind tailor's dress (drape bench-ctl, accepted by the user),
brought in thick (DJ_Dress), the panels cut off at the waist seam as game cloth (DJ_Panels, DJ_Panels_Proxy), the
obi (DJ_Obi). Renders: review/blind-v5t/. Measures: review/stage8-dress.json, stage8-panels.json, stage8-skin.json,
stage9-v5-poses.json. The review of the earlier route (Route A, stage 3b): review/route-a-stage3-review.md. Still to
come on this item: the shoulder rope.

## Design

- What it is, in plain words: a sleeveless kimono-style dress: a fitted bodice with a crossed V front (left over
  right, sewn closed below the crossing), white collar bands round the V and the back neck, a front panel and a back
  panel hanging from the waist seam to above the knee with open sides, and a wide stiff black obi round the waist.
- Its part of the costume: camp clothes (top half); it owns the bag. The boots (camp shoes) and bracers are their own
  items, not built yet.
- Could it be cut and sewn; what each piece is made of: yes: a tailor's pattern (docs/pattern-from-description/
  dojo-dress-build-sheet.md), sewn and draped in Marvelous Designer: inner and side fronts joined by princess seams,
  two back halves with darts and a centre-back seam, the shaped collar bands sewn point for point to the V and the
  neck, the panels sewn to the waist seam. One woven layer, 1.5 mm, closed rims; the bands one firm layer. Obi: outer
  cloth over a firm interlining, 4 mm.
- Would a garment designer do it this way; what each piece is for: the tailor's own construction: the princess seams
  shape the bust, the sewn crossover keeps the V from gaping, the bands hold the V's edge as a kimono collar does. The
  panels hang free at the sides so the legs can stride. The obi is a ready-tied obi, stiff, holding the waist.
- When she moves, what keeps each resting or lapped piece in place: the crossover is sewn; the bands are sewn; the
  panels are sewn to the waist seam under the obi and swing below it as cloth (held to 0.93 m above the sole, graded
  free over 25 cm); the obi by its tension and its hooks at the centre back.
- Where each piece ends, and whether the source shows that end or it is a guess: panels' hem just above the knee
  (61 cm from the waist seam) [source, read]; bodice at the waist seam under the obi [construction]; bands end where
  the V meets the crossing, just under the obi's top [tailor]; obi 118.5-130 cm [source, read]; its closure at the
  centre back [mine].

## Fit

- Which pieces hang and which are skin tight: the bodice is fitted (0.8-1.2 cm over the body under the bust, 2.83 cm
  of ease in each girth above, the tailor's), hanging from the shoulders; the panels hang from the waist; the obi is
  stiff and stands on what it covers.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): MD's drape has 0 points inside the
  body. The bodice bridges between the breasts to the crossing. The panels leave the body at the seat and the front of
  the thighs and hang straight; the held rows lie on the body's cloth colliders by up to 24 mm (the colliders stand
  off the skin; stage8-panels.json), the free rows by up to 22 mm.
- What each skin-tight piece shows of the form under it: none is skin tight; the bodice shows the bust's shape
  through its princess seams, as a fitted bodice does.
- Ease, length and where the edges fall: see above; armholes to 135 cm, strap 9-14 cm out from the centre; the back
  neck at the base of the neck (158); panels to just above the knee, the side gaps open from about 116 down.
- Each joint a piece crosses, and whether it creases there and how: the shoulders: the armhole bunches a little under
  the arm (MD's drape and the arms-down pose); the pose check puts the arm 18-24 mm through the back of the armhole in
  idle (open point 17, left to the in-game look, the user's call). The hips: the panels are cloth and swing; skinned
  alone they cross the thighs by up to 29 mm in run and sprint (stage9-v5-poses), which the simulation is to take
  over in game: the test this build is for. Creases: none painted yet (painted wear is a later pass, on the user's
  word).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Bodice (inner and side fronts, back halves) | fitted, hangs from the shoulders | shoulders, obi | left front over right, sewn down below the crossing; under the obi, held by its tension | 1, 1.5 | armholes: closed rim, white binding painted 10 mm on the edge | waist seam under the obi |
| Collar bands | follow the edge | sewn to the V and neck edges | on the neckline; the lower ends meet at the crossing just under the obi's top | 1 firm, 1.5 | closed rim | the crossing; centre-back seam |
| Front and back panels | hang (game cloth) | sewn to the waist seam | under the obi | 1, drawn on both sides | rolled hem (1 mm tube) below 1.16 m; white band painted 15 mm on every edge, both faces | hem above the knee |
| Obi | stiff | tension, hooks at the centre back | over the bodice's waist and the panels' tops; its end laps 45 mm past the centre back | 3, 4.0 | half-round, closed | 118.5-130 cm, level all round |

## Opening

The obi opens at the centre back on hidden hooks (to be drawn in the texture). The dress has no drawn fastening: the
tailor's centre-back zip was dropped from the game build (build sheet, "Drop"); it lies under the obi's closure and
in the back seam, where it would show only as a line [mine: draw it at the painted pass]. No rigid closed ring.

## Independent review

2026-12-16, garment-reviewer on review/blind-v5t/ (all renders) and the torso and thigh measurements. Findings below.
Faults, put to the user; nothing changed, not stamped, not deployed:
1. Bodice front moulded round each breast with no ease over the bust; creases sucked in under it (wants 4-6 cm ease,
   a dart or gathered under-bust seam, cloth bridging from the bust points to the sash).
2. Front strips between shoulder and armhole: crushed vertical tucks, a jagged armhole edge ending in a folded-under
   point above the sash (trim to width, face or bind as one line).
3. Plunging front held only by the shoulder and the sash; armhole drops almost to the sash, would gape with arms up
   or bending (raise the armhole to 2-3 cm under the armpit with a side seam, or a hidden stay).
4. Sash closure at the centre back shows no fastener (hooks and bars or ties, drawn).
5. Back panel drops into the small of the back in a V drag fold under the sash (should bridge to the seat).
6. A small nick in the back hem's edge at the centre (close-up only).
Could not judge: how it goes on, whether the panels are sewn to the bodice, the sash's girth at its edges, the slits in
motion, the sash overlap's thickness.
