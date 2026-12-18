# Garment review: Dojo Dress

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit dojo-clothes --stamp`.

Stage 3b (2026-12-16): the dress (DJ_Dress), its collar band (DJ_CollarBand) and the obi (DJ_Obi) in the workbench.
Renders: review/stage3-dress/ (after the fixes; earlier: review/stage3-obi/). Measures: review/stage3-dress.json,
review/stage3-obi.json. Bindings: review/stage3-bindings.json. Still to come on this item: the shoulder rope (stage 3).

## Design

- What it is, in plain words: a sleeveless kimono-style dress with a mock wrap front (one layer of cloth, the right
  front cut only where the left front doesn't cover it and seamed to the left front's edge below the crossing), a
  white collar band round the V and the back neck, a front and a back panel hanging from the waist to above the knee
  with open sides, and a wide stiff black obi round the waist.
- Its part of the costume: camp clothes (top half); it owns the bag. The boots (camp shoes) and bracers (Underwear,
  optional) are their own items.
- Could it be cut and sewn; what each piece is made of: yes, drafted as a flat pattern and sewn in Marvelous Designer
  (projects/dojo/pattern/pattern-sheet.png; every seam's two sides within 2.5 mm, the shoulders and back panel eased
  5 and 7 mm). Dress: cotton-like woven, one layer, 1.5 mm. Collar band: a folded tape (two layers, 2 mm), 22 mm wide,
  stitched on top of the neckline edge, two lengths seamed at the centre back. Obi: outer cloth over a firm
  interlining, 4 mm, 115 mm tall.
- Would a garment designer do it this way; what each piece is for: the mock wrap gives the crossed kimono front
  without two loose layers (the user's choice, after a two-layer wrap bunched at the crossing; a construction used on
  ready-made wrap dresses). The band finishes and stiffens the neckline. The obi is a ready-tied obi (tsuke obi):
  stiffened, it keeps its own shape and bridges the hollows of her waist rather than following them in.
- When she moves, what keeps each resting or lapped piece in place: the mock wrap is sewn, nothing laps loose. The band
  is stitched to the dress. The obi is held by its own tension and the hooks at the centre back; it holds the bodice's
  lower edge and the panels' tops under it.
- Where each piece ends, and whether the source shows that end or it is a guess: dress hem: panels to just above the
  knee (front 67 cm, back 59 cm off the floor) [source, read]; the bodice ends under the obi (seam to the panels at
  121 cm) [construction]. Band: its lower end 1 cm under the obi's top [mine]; the under front's band ends under the
  over band, its end cut on the slant [construction]. Obi: 118.5-130 cm [source, read]; its closure at the centre back
  is a guess (the source's back shows a plain band).

## Fit

- Which pieces hang and which are skin tight: the bodice hangs from the shoulders, taut over the bust, drawn in by the
  obi; the panels hang from the waist; the band follows the cloth it is sewn to; the obi is stiff and stands on what it
  covers.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): the bodice bridges between the
  breasts and under them to the obi (MD's drape: 0 points inside the body). The obi's inner face is 1 mm off the
  dress's hull at each height (sampled every 2 mm), never nearer the skin than 4 mm; stiff, it stands off what it
  covers by up to 22 mm at mid-height (the small of the back, 125 deg, z 1.24) and its edges sit 2-9 mm (bottom) and
  2-11 mm (top) off the dress or skin; the 11 mm at the top are at the centre front (under the crossing) and the
  centre back (the spine's hollow).
- What each skin-tight piece shows of the form under it: none is skin tight.
- Ease, length and where the edges fall: obi girth at mid-height 740 mm on her 614-678 mm waist (1.5 mm dress, ~4 mm
  band end, the panels' tops and the stiff bridge under it). Armholes cut deep so the bust's sides show (source).
  Panels to above the knee, open at the sides to the obi.
- Each joint a piece crosses, and whether it creases there and how: the hips (the panels swing; the open sides leave
  the legs free), the shoulders (the bodice's armholes: the pose checks at stage 4). The obi sits above the hip joint;
  the forearms hang beside it in the rest pose: to check in the loops at stage 4. Creases: painted at stage 6.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Bodice (both fronts, both backs) | hangs | shoulders, obi | left front over right front's edge, sewn below the crossing (mock wrap); under the obi, held by its tension | 1 layer, 1.5 | armholes bound with a flat white tape stitched on top, 1.5 mm (DJ_Binding); neckline under the band | under the obi, seamed to the panels at 121 cm |
| Front and back panels | hang | seamed to the bodice under the obi | under the obi | 1 layer, 1.5 | turned (closed shell); white bias binding down the long sides (DJ_Binding, U over the edge, 0.8 mm tape) | hem above the knee |
| Collar band | follows the cloth | stitched to the dress | on top of the neckline; the under front's end under the over band; lower end under the obi | 2 (folded tape), 2.0 | folded (closed) | 1 cm under the obi's top; centre-back seam |
| Obi | stiff | its own tension, hooks at the centre back | over the bodice, the panels' tops and the band's lower end | 3 (cloth, interlining, lining), 4.0 | half-round, closed | 118.5-130 cm, level all round |

## Opening

The obi opens at the centre back on hidden hooks (drawn in the texture). The dress has no fastening yet: a sleeveless
dress this fitted needs one to pass over the head and shoulders, so a centre-back zip in the bodice (drawn, under the
obi's closure) [mine, to be drawn at stage 6]. No rigid closed ring.

## Independent review

2026-12-16, garment-reviewer on review/stage3-obi/ (all 34 renders) and the torso's measurements. Findings, put to
the user before any change (nothing changed yet):
1. Obi: a closed seamless ring with no visible closure; it can't pass the bust or hips. (Planned: hooks drawn at the
   centre back; the reviewer sees clay only.)
2. Armholes cut to the obi's top (~1245), 125 mm under the underarm: the bodice's sides open, would gape with the arms
   up. (The source shows the bust's sides; agreed at intake.)
3. Armhole edges ragged and standing off as thin strips; no binding.
4. The under front's band ends in a crumpled point at the crossing; a wrap collar's under band runs on to the obi.
5. The band's centre-back seam shows a step (the lap 0.3 mm thinner, 1 mm narrower).
6. The bodice dips into a pocket under each breast at the sides above the obi.
7. The panels' long edges jagged, read as raw (bindings planned, not yet made).
The user agreed to fix 1, 3, 4, 5, 7 (2026-12-16); 2 to the pose check at stage 4; 6 to decide later. Done:
1 the obi's end laps 45 mm past the centre back (DJ_Region 4); 4 and 5 the band's height smoothed along it, its
under end straight, the centre back's path smoothed and the seam's step 0.15 mm; 7 the panels' long sides bound
(DJ_Binding). 3 the armholes bound by a flat tape on top of the cloth, 1 mm past the edge (the collar band's method, the user's pick;
tools/dojo_armhole_bands.py). Crossings now 0: bindings, obi, band, dress, body. Note: the armholes
end at z 1.338, above the obi (130 cm), not at its top as read.
Could not judge: how the bodice opens; whether the panels are sewn to it; the obi's ease; the bust's ease.

2026-12-16, garment-reviewer again on review/stage3-dress/ (42 renders, after the fixes). Faults, put to the user,
nothing changed yet:
1. Armholes ~100 mm too deep (to just above the sash); in the arms-down views the front edge stands off the breast's
   side. Raise to 20-30 mm under the underarm with a short side seam.
2. The armhole's line steps and waves over the top of the bust (follows the body); re-draft as one smooth curve.
3. Sash a rigid straight tube standing clear of the under-bust (753 -> 614 mm); taper it, or a board and padding.
4. Sash closure a flush patch with no visible fastening (a knot or bow, ties, or hooks and bars).
5. Back-neck band's centre-back join shows a jog in the close-up.
Could not judge: the panels' join under the sash, the false wrap, the front hem's edge, raised-arm poses.
