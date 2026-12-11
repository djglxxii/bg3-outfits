# Garment review: Gladiatrix Costume

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit gladiatrix-costume --stamp`.

## Design

- What it is, in plain words: so far only the mini skirt (GX_Mini, build mini-md7, 2026-12-10, drape l (5 mm particles, collapsed to 12,500 faces, seams and edges held), drafted, sewn and draped in Marvelous Designer: tools/gladiatrix_md_mini.py drape i, crepe de chine; the top 30 mm of the gathers smoothed and painted (tag gathertop 85, user 2026-12-10), tools/import_gladiatrix_md_mini.py): a short ivory skirt gathered into a 25 mm waistband under the sash belt, hem level at the sides and back with a shallow V at the centre front. The drapes: CUT FROM LARIAN'S NIGHTSONG since 2026-12-10 (user: "go with Nightsong, widen them as far as it allows"): GX_DrapesNS, build drapes-ns2, tools/cut_gladiatrix_ns_drapes.py: Larian's two side drapes (each a face and a back layer, one-sided, skinned to Hip/Knee/Root), shortened to the point at 26.5 cm, spread 1.6x round her side, set out below the knee to the pack's flare (outer 20.2-24.7/26.6/29.7/30.5 cm at 100/80/60/50), eased 4-45 mm out over the mini skirt. The MD cascades (GX_Drapes, build drapes-md1, 2026-12-10, drape c: tools/gladiatrix_md_drapes.py, satin, 8 mm particles; tools/import_gladiatrix_md_drapes.py): two long cascades, one per side, each hung by a casing sewn into the belt from the knot at the front of the hip round to just behind the side, falling in flutes to a handkerchief point at mid-calf (26.3 cm), open at the front and over the seat; her right drape is her left one mirrored. The rest of the costume (bra, band, pauldrons, sleeves, belt, brief) is not built yet.
- Its part of the costume (camp clothes, camp shoes, or an optional Underwear item), and for an optional item why
  the costume makes sense without it: camp clothes, the top half: the skirt is one of the costume's main garments.
- Could it be cut and sewn; what each piece is made of: yes: two rectangles of ivory crepe de chine (front and back), each cut 1.5x its half of the band and gathered into it by the seam, side seams at both sides, a lining inside, the hem bound by a 22 mm band (gold edge, blue band, gold trim; painted at stage 6). The code-built version (cut from our Pop Princess fit tables) failed three fresh-eyes rounds; the user chose MD (2026-12-10).
- Drapes: each a ring sector of satin (inner arc 19 cm sewn to its casing, the outer arc 7 times that at the point), so it falls in flutes; cut longest at the side (the point), shorter at the front (40 cm) and back (45 cm) edges; bound all round with the gold border (painted); the reverse is the same cloth (seen where the front edge turns). Larian's Nightsong drapes were too narrow to cut from (4-7 cm at the top), so made in MD (user 2026-12-10).
- Would a garment designer do it this way; what each piece is for: the drapes give the long blue line and the swing the source shows while leaving the legs free at the front and back; the mini skirt covers the hips and the brief under the drapes; the gathers give the fullness the source shows; the waistband seam sits under the belt, which hides it.
- When she moves, what keeps each resting or lapped piece in place: skinned to the hips and legs (weights at stage 4); the placket's two edges meet edge to edge, held by hooks and eyes, the underlap behind.
- Where each piece ends, and whether the source shows that end or it is a guess: top at the belt's middle (108.2 front to 113 back, under the belt: seen); hem 92.5 sides and back, 88.5 centre front (seen, pack/edges.json).

## Fit

- Which pieces hang and which are skin tight: SINCE drapes-ns4 (the user, 2026-12-10: "just take it verbatim ... use the existing one as it stands for now"): Larian's side drapes exactly where Nightsong hangs them, full length, skinned with Larian's weights (the top 3 cm below the mini's hem takes the mini's), their top sewn under the mini (the 984 faces inside it cut away); pose numbers equal Larian's own (idle hands 364 pairs, 9.5 mm; review/poses-drapes-ns4.json). EARLIER, the drapes (drapes-ns3, Larian's Nightsong cut) hang from the belt, skinned (no game cloth yet); turned 30 deg toward the back at hand height (user 2026-12-10: "slowly moving them towards the rear so that the hands don't make contact"; decorative, need not match the painting), coming forward to a third of that by 50 cm; outer edge 22.8/25.1/29.6/29.8 cm at 100/80/60/50 cm; eased 4 mm clear over the mini; idle hands clear in every frame of the human and elf idles below 98 cm (the forearm meets the drape top at the hip, 102-104 cm, under the hip plates; Larian's own drapes do the same); run/sprint body contacts 40-66 pairs (Larian's shipped: 23-358) (review/poses-drapes-ns3.json); the mini hangs from the hips (close fit, the Pop Princess table, the user's pick over the painted 4-6 cm flare).
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): the skirt falls from the band over the hips and the seat and bridges the cleft (draped on a collider with the cleft filled to the tape line: on the bare body drape a sank 17-25 mm into it); deepest 3.9 mm inside the hull, p95 -3.7 mm; the back band seated on the body's own slice hull (a tape at the band: 0.7-2.8 cm off the centre back) (check_garment construction).
- What each skin-tight piece shows of the form under it: no skin-tight piece in this item yet (the bra and band come later).
- Ease, length and where the edges fall: band 4 mm off the hip line; gathers 1.5x; hem level at the back (about 92 cm), coming down from each side seam in one smooth arc to 85.9 at the centre front (user 2026-12-10: no tongue), soft flare.
- Each joint a piece crosses (knee, ankle, elbow, wrist, hand, hip), and whether it creases there and how: the hip: a hanging skirt folds by its drape and its weights (Pop Princess's follow the legs); no painted creases.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Waistband (GX_Mini, pieces 0 and 2) | tight | sits on the hips' tape line; seamed at her right side (ends stitched), opens at her left (hook and eye) | under the sash belt (not built) | 2 layers, 3 mm | top bound (rounded lip); ends bound | - |
| Skirt panels (GX_Mini, pieces 1 and 3) | hangs | gathered into the band's lower edge (welded seam); side seams | under the hip plates and drapes (not built) | 2 layers, 1.5 mm (thinned to 0.5-0.9 mm at a few tight folds) | hem bound (lip, 3 mm), hem band painted 22 mm; placket edges bound | - |
| Underlap (GX_Mini, behind the placket) | tight | one strip behind the skirt's opening, sewn to the front edge | under both placket edges, 2 mm inside their inner faces; the band's ends butt with hooks and eyes, no underlap | 0.9 mm | lips | - |
| Drapes (GX_DrapesNS, drapes-ns3: Larian's Nightsong side drapes, reshaped, turned back) | hangs (skinned: the mini's weights over it, eased to Larian's Hip/Knee/Root below its hem; no game cloth) | their tops under the belt and hip plates (not built), as on Nightsong's belt | over the mini skirt, 4 mm clear of it; no crossings at rest | 2 layers (face and back, one-sided, edges coincide) | Larian's edges (fluted handkerchief hem); gold border painted later | the point at 26.5 cm |
| (retired) Drape casings (GX_Drapes, pieces Casing left/right) | tight | sewn into the belt along its lower edge (belt not built) | over the mini's band, 3 mm off it; under the belt and hip plates | 2 layers, 3 mm | top bound under the belt | - |
| (retired) Drapes (GX_Drapes, pieces Drape left/right) | hangs (game cloth) | sewn to its casing (welded seam) | over the mini skirt, 4-9 mm clear of it; the front corner under the knot ornament (not built) | 2 layers, 1.5 mm | bound all round (rounded lip), gold border painted | the point at 26.3 cm, front edge 40, back 45 |
| Not built yet: bra, band, pauldrons, sleeves, belt, brief (rows added as each is built) | | | | | | |

## Opening

Mini skirt: opens at her left side, the waistband and a 10 cm placket below it, edge to edge, its foot a bar tack, both edges bound, an underlap behind, fastened with hooks and eyes (painted at stage 6), under the left hip plate. Open, the skirt passes over the hips; she steps into it. The drapes: fixed to the belt (not yet built), they come off with it. The rest of the costume: added as each piece is built.

## Independent review

Mini skirt, garment-reviewer, 2026-12-10, five rounds on the MD build (clay sheet, off-body views, vertical and
horizontal sections, raking close-ups of each side, the placket, the right seam and the V point):
- md1 (satin, drape f): stiff bell, back hem pointed, gather-line pits, sawtooth hem; sides confused by my close-up
  labels. Done: crepe de chine (drape h), seat fill between the thighs, a deeper V, close-ups named by her side.
- md2: band slit at her right seam, band leaning off the centre back, placket edges 5 mm apart, gather pits and slits.
  Done: right band ends stitched, placket edges butt, the top 30 mm of the gathers smoothed for painting (user's choice).
- md3: back band 3.8 cm off, slits, nubs, Z tuck. Done: the back band seated on the body's own slice hull, Taubin
  smoothing of the panels, band ends smoothed.
- md4: underlap loose (two strips), fold-head pits, crumpled back top, sawtooth valleys, V a rounded tongue.
  Done: one underlap sewn to the back edge, band moved before smoothing, gather top 45 mm, a straighter V (drape j).
- md5 OPEN: underlap kinks into a V at 102-104 cm; spikes at the band's top front corners; a pinch at her right seam;
  crinkles under the back band; faceted fold valleys; pits at fold heads at the front; inside face not seen.
  Stopped here under the three-tries rule and reported to the user (2026-12-10). The user chose a finer drape
  then reduce, and asked whether these were visible at all: mostly not at game distance.
- md6 (5 mm drape, reduced): the front a rounded tongue (the user saw it too). Done: the hem one smooth arc (drape l).
- md7, judged at game distance: sound in shape and fit. Close-up only: a dent at the right seam under the band, a lump
  at the placket's back edge, band facets, the underlap's back arm 1 cm. May read in game: the ragged gather seam at the
  front as a dark line; it sits under the sash belt and the painted gathers, so it is checked again with them on.

Drapes, garment-reviewer, 2026-12-10, round 1 (drapes-md1: clay sheet, off-body views, raking close-ups):
- In game: a wide bell with 3-4 broad flutes (the flare matches the pack's measured 30-31 cm at 50 cm, which the user
  kept as painted; the reviewer reads the reference as narrower); the point sits forward of her side and the hem has
  two lobes rather than one point; the front edge hangs plain where the reference falls in a cascade showing the
  reverse.
- Close-up only: the drape juts past the casing's front end (under the knot); lumpy gathers under the casing (under
  the belt and hip plates); small spikes and pinched fold ends.
- Not judged: edge thickness (hairline in the close-up), sections unlabelled, how the casing is held on the belt.
- Status: OPEN, reported to the user with options.

Drapes round 2 (2026-12-10, user: "go ahead, keep the flare as painted"), not yet shown:
- Done in MD: drape started at x 15 cm (inner front edge 18.4/17.5/14.0 cm at 100/88/70, pack 17.5/15); flare 8.5;
  point 5 deg back; a 6 cm facing sewn to the front edge, turned out (drape g). A 20 cm free wing (drape d) hung as a
  panel over the thigh: dropped.
- STOPPED (three-tries rule) on the facing: welded to the drape it breaks the thickness (2,591 crossings); unwelded,
  then set off the drape's face, still 1,700. Measured: MD left it floating, 3-55 mm off the drape (median 16), 23% of
  it under the drape: an untacked facing flaps. Reported to the user with options.
- 2026-12-10, user: "go with option 1, paint the turn-back": drape h (no facing; the front edge's 6 cm band tagged 88,
  measured along the cloth, for the painted reverse). Shape matches the pack (outer 21.7/25.8/29.9/31.8 cm at
  100/80/60/50, inner front edge 18.6/18.7 at 100/88, point 26.2 cm). STOPPED again (three-tries rule): 36 thickness
  crossings at the casing's front ends (z 110) and near z 101, and 8 into the mini at z 99 on her right. Tried: no
  smoothing in the thinning loop, equal casing thickness, no Taubin (58), a finer reduce (334). Reported to the user.

### Reviewer, drapes-ns2 (2026-12-10, fresh eyes, renders only)

- Read "the two layers part at the hem" (will show in game). Measured: each side's face and back layer edges coincide
  everywhere below 80 cm (0.0 mm, `ns_layers` check); what shows is Larian's fluted handkerchief hem, one drape folded
  over itself. Not a fault.
- Hem edge coarse, faceted (close-ups only): Larian's own edge, compressed 0.86x in height. Left as Larian's.
- Front coverage less than the reference (the reference's drapes wrap forward to the knots): the limit of a strip
  spread 1.6x; told to the user.
- Not judged: the top edge under the belt (belt not built), swing.

### Poses, drapes-ns2 + mini (tools/check_gladiatrix_poses.py, elf and human loops; review/poses-drapes-ns2.json)

- Hands in the drape in idle: 2,317 pairs, up to 19.5 mm (human), 20.2 mm (elf). Larian's own drapes as shipped:
  364 pairs, 9.5 mm. The widening put the drape under the hanging hand. OPEN: the user's choice (swing, or pulled in).
- Drape self-crossings in motion: sneak 7,105 (Larian's shipped: 5,056); one-sided layers, read in game.
- Mini x body: walk up to 29 mm, sprint 1,597 pairs: to read in the test build.

### Reviewer, drapes-ns3 (2026-12-10, fresh eyes, renders only)

- Top of each drape twisted into a spike above the mini's waist: Larian's top, turned back 30 deg over 11 cm; it is
  where the belt and hip plates (not built) go. Shows in the test build until they are built; told to the user.
- "Face and back layers come apart at the hem": measured again, edges coincide everywhere below 80 cm (0.0 mm); the
  loose strips are Larian's fluted folds. Not a fault.
- Hem points stand out sideways in stiff ledges: Larian's flutes, spread 1.6x. Read in game; swing (game cloth) would
  let them drop.
- Not judged: hands (renders show hands on hips; checked in the idle loops instead: clear), belt join, texture.


### Reviewer, drapes-ns4 (2026-12-10, fresh eyes, renders only)

- Layers apart along the long edges: Larian's own geometry, kept verbatim on the user's word (edges coincide, 0 mm).
- Ragged top edge where the faces inside the mini were cut away: hidden under the mini at rest.
- A small spike just below the mini's hem on her left, and a dark slit between drape and mini at the side: to read in
  game (1.0.0.2); the belt and hip plates come over this place.
- Not judged: motion (skinned as Larian's), the texture.

<!-- audited-meshes
HUM_F.glb 5aec7e9cc514f6fd613626b6e9f40f73ed82230c6e92cd95b27478faabaa5761
-->
