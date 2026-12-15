# Garment review: Santa's Enchantress Bustier and Skirt

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-clothes --stamp`.

Covers so far (2026-12-14): the skirt and what is on it (SE_Skirt, SE_SkirtFur, SE_SkirtFurCards, SE_SkirtPom,
SE_SkirtBow, SE_SkirtBell, SE_BeltLoops), skinned. The bustier, belt with buckle and briefs are not built yet; their
rows are added as each is built. Renders: `review/renders-skirt/` (stage 4, 2026-12-14). Measurements:
`review/construction-check.json`, `review/stage4-skirt-poses.json`, `review/stage4-bandit-baseline.json`.

## Design

- What it is, in plain words: a short A-line mini skirt in red velvet, waist band at the high hip (111 cm), hem at the
  upper thigh (86.5 cm), a 70 mm white fur band round the hem and 15 mm fur up both edges of an upside-down V slit at
  the front on her right; a red bow with a small gold bell at the slit's top, a fur pom-pom at its hem corner, six belt
  loops for a 50 mm belt.
- Its part of the costume: camp clothes, the lower half of the top-half item (bustier, skirt, belt, briefs). It also
  ships as its own camp clothes item (the user, 2026-12-14).
- Could it be cut and sewn; what each piece is made of: velvet panels cut flat and sewn (five panels: centre front,
  two sides, two backs, with two back darts), drafted and draped in Marvelous Designer; a faced hem (each panel cut
  twice, outside and facing, joined at the hem and slit edges); a curved waistband; a concealed zip at the centre back
  (painted). Fur: a strip of faux fur sewn round the hem and up the slit edges, wrapping the hem edge. Bow: velvet
  ribbon tied, the knot wrapped. Bell: a cast brass bell on a jump ring through a thread loop under the knot.
  Pom-pom: faux fur ball stitched to the fur band's corner. Belt loops: velvet strips stitched at both ends.
- Would a garment designer do it this way; what each piece is for: panels shape the hips; darts take in the back
  waist; the zip opens it; the fur finishes the hem and slit; the slit lets her stride; the bow sits where the slit
  needs a bar tack and hides it; bell and pom-pom are decoration; loops hold the belt.
- When she moves, what keeps each resting or lapped piece in place: nothing rests loose. The bow, bell and pom-pom are
  stitched or ringed on and move rigidly with the skirt at their place; all layers share one weight field by angle and
  height so they move together (tools/skin_santa_enchantress_skirt.py).
- Where each piece ends, and whether the source shows that end or it is a guess: the hem and slit show in the source.
  The back, the zip and the waistband's back are a guess (the source shows the front only), ended as a plain back skirt
  closes (centre-back zip, the user picked a plain back, 2026-12-14).

## Fit

- Which pieces hang and which are skin tight: the skirt hangs from the high hip; the waistband is close (held).
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): it leaves the body at the seat and the
  hips; it bridges the seat cleft and the gap between the thighs on the tape line: deepest 2.8 mm inside the hull
  (construction-check.json), 0% past 5 mm. Sides 3-8 mm off the hip, 12-14 mm off at the hem; front 15 mm and back
  46-48 mm off at the hem.
- What each skin-tight piece shows of the form under it: the waistband follows the hip line with no hollow to bridge.
- Ease, length and where the edges fall: about 23 cm long (111 to 86.5), hem 1,050 mm round against 995 mm hips; ease
  as Tangerine Tide's draft. Level hem.
- Each joint a piece crosses (knee, ankle, elbow, wrist, hand, hip), and whether it creases there and how: the hip.
  It hangs, so it folds by its drape; no painted joint creases. In motion (the game's loops, human and elf): the thigh
  comes through the hem in the walk, run and sprint as it does through Larian's own bandit skirt (22-30 mm, every loop,
  stage4-bandit-baseline.json); the layers' crossings sit hidden inside the fur in idle, walk and run (close-ups
  stage4-skirt-hem-closeups.png). In the sprint the back of her right thigh shows through the fur band; accepted for
  an in-game check (the user, 2026-12-14, option A).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| SE_Skirt (velvet panels) | hangs | the waistband round the high hip; the centre-back zip closes it | under the fur band at the hem and slit edges (the fur sewn through both) | 2 layers, 1.9 mm (100% back layer) | hem and slit edges rolled (faced); band top rolled | the hem, the slit's apex (bar tack) |
| Waistband | close | sewn to the panels' top | under the belt loops (stitched at both ends) | 2 layers, 3 mm | rolled top; its two ends butt at the zip (2 open loops of 5 mm there: the zip's edges, closed in reality by the zip) | the zip at centre back, bottom stop bar tack |
| SE_SkirtFur (fur band) | hangs with the skirt | sewn along the hem and slit edges | over the velvet, wrapping 8 mm under its hem | 12 mm at the hem, 7 mm on the slit edges | rolled, closed | wraps round above the slit's bar tack |
| SE_SkirtFurCards | on the fur | rooted in the fur band | over the fur | fibre cards (see-through shader in game): single sheets by design, as the Sock Hop collar fur | open by design | their roots |
| SE_SkirtPom | rigid | stitched to the fur band's front corner of the slit | under the band corner, hangs below and out | solid core ball 45 mm; two see-through fibre shells (single by design, Hello Owlie's) | closed core (poles closed 2026-12-14) | the stitch at its top |
| SE_SkirtBow | rigid knot, tails over the skirt | stitched over the slit's bar tack | over the skirt and fur at the slit top | loops and wrap 1.5 mm, tails 1 mm (70% back layer) | closed | tails cut at an angle, ends closed |
| SE_SkirtBell | rigid | a jump ring through a thread loop under the knot | hangs in front of the slit | cast metal, 1 mm wall (the check's 10% is a lathe shell) | rim rolled | its top loop on the ring |
| SE_BeltLoops (6) | rigid on the band | stitched at both ends just past the belt's edges | over the waistband; the belt will pass under them | 2 layers, 1.9 mm | closed | both ends stitched |

The construction check (construction-check.json) WARNs: SE_Skirt's two 5 mm loops are the zip's butted edges;
SE_SkirtFurCards and SE_SkirtPom's shells are fibre cards, single by design; SE_SkirtBell's thin wall is a cast shell.

## Opening

The skirt opens at the centre back with a concealed zip down the waistband and 180 mm into the back panels; she steps
in and zips it. With the zip open the band passes over the hips (99.5 cm tape against a band opening plus zip). The
belt then goes through the loops. No rigid closed ring.

## Independent review

2026-12-14, garment-reviewer, on `review/renders-skirt/` (62 renders, stage 4) and the body's measurements. Faults it
reported, waiting for the user's word on each (nothing changed yet):
1. The bell leans about 30 degrees, mouth out (close-bell-ring-side-on, close-bow-and-bell-side-on, clay-her-right): a
   bell on a jump ring hangs plumb against the cloth.
2. The jump ring only touches the knot's lower edge (close-bell-ring-close): thread it through the knot or a loop under it.
3. An open slot about 3 cm deep at the top of the centre-back zip, skin showing (close-waistband-back-zip, clay-back):
   close the band over the zip, with a hook and eye.
4. The front and side panels' joins look lapped, one proud of the next with a wavy lip (clay-front, alone-front,
   clay-her-left): velvet panels meet in flush seams.
Could not judge: the zip's length; the band's girth at 111; a dent at centre back at the seat; the loops without the
belt; a "cord" from the bell to the pom-pom (the slit's fur edge in its own colour); the pom-pom's facets (fibre shells
in game); how the bow is tacked over the slit.
The user, 2026-12-14: "Only fix findings that are actually visible and reasonably easy to fix". Done (stage 4 v2):
- 1 (bell): fixed in part. The chain now hangs plumb from the thread loop and the bell tips only as far as the slit's
  fur edge behind it pushes it: 20 degrees from plumb (was about 30). Plumb would need the thread loop 21 mm out
  from the knot, in the air (tools/create_santa_enchantress_skirt_bow.py, `na_max`).
- 2 (jump ring): not done, close-up only.
- 3 (zip slot): fixed. The band's two ends now butt with a 0.1-0.3 mm hairline from 108.5 to 111 cm (was about 1 mm,
  `PULL` in tools/import_santa_enchantress_md_skirt.py).
- 4 (panel seams): fixed. The panel seams were held out of the smoothing and built 1 mm thicker than the panels: a
  ridge and a crease. Now smoothed with the panels at the panels' thickness; the radius runs smoothly across the
  seam at every height measured (1.08-0.90 m).

2026-12-14, garment-reviewer, second pass on `review/renders-skirt/` (stage 4 v2). Faults, waiting for the user's word:
1. The two centre-back belt loops lean in a V and bend where the waistband meets the panel (clay-back,
   close-section-waistband-back): loops are sewn upright and run straight over that join.
2. The side belt loops read as wire hooks with an S-bend from behind (clay-back, pieces-back, clay-three-quarter).
3. The bow tails spread stiffly about 30 degrees either side of vertical and lie flat (close-bow-and-bell-front,
   close-slit-front): ribbon tails fall nearly straight, or are tacked where they lie.
4. A small triangle of skin at the zip where the waistband meets the panels (close-waistband-back-zip): close-up only.
Could not judge: the skirt's own girths; the zip's length; what holds the bow; the pom-pom "cord" (the slit's fur
edge); the pom-pom's facets; the pom-pom against the thigh in the walk; a sliver of side panel beside the slit binding.
The user, 2026-12-14: "fix 1, 2 and the pom-pom, leave the bow tails". Done (stage 4 v3):
- 1 and 2 (belt loops): each loop stands plumb (its rays level along one direction from one vertical line) and runs
  straight over the waistband's join (its base the chord between its sewn ends, pushed out only where the skirt
  bulges). Empty, the side loops still read thin edge-on; the belt fills them.
- Pom-pom: moved from 28 mm below the slit's hem corner to the corner's height, 34.5 mm out, in front of the fur, and
  made rigid (one set of weights, the field where it is stitched). In the idle, walk, run, sprint and sneak walk,
  human and elf: no crossing with the body (was 28 mm and more in 10 of 20 walk frames); a fingertip brushes it by
  3.9 mm in one walk frame.
- 3 (bow tails): left as the K5 bow has them (the user). 4 (skin at the zip's foot): close-up only, not done.

2026-12-14, garment-reviewer, third pass (stage 4 v3): side and outer back loops still read as hooks and stood off;
back loops still leaned; a dent at the back of the hip above the fur; the zip top (close-up). The user: "Fix these and
move on. We're grinding again". Done (stage 4 v4), and no further review pass on the user's word:
- Loops: each cast along the skirt's own horizontal normal at its middle (plumb seen square-on), on one straight line
  fitted to the cloth over its height and moved out until clear (0.3-3.6 mm off at the ends), offset square to that
  line. 0 crossings. Empty, they still show their 8 mm stand-off in profile: that is the belt's room.
- Seat: below the seat's fullest point the cloth is pushed out to the straight fall to the hem, smoothed over the
  cloth (at most 0.6 mm after smoothing); the lump is gone, a soft fold remains on the hip.
- Zip top: not done (close-up only).

2026-12-14, belt and buckle (stage 4 v5; tools/create_santa_enchantress_belt.py, after the Sock Hop belt):
- Band: 50 mm overall (rounded edges inside it), 3 mm leather, front 104.5-109.5 / back 105.5-110.5 cm, laid on the
  skirt's own outer face by rays (+1.1 mm), lightly smoothed round the ring, symmetric. 0.55 mm off the skirt at the
  least, 1-1.3 mm typically. 12,136 triangles with the tongue.
- Tongue: 95 mm past the frame toward her left, under the left front loop. Holes to be painted.
- Buckle: 72 x 60 mm, 5 mm bars, centre bar and prong; straight up and down (metal), lifted 4.7 mm to clear the band.
  1,840 triangles.
- Loops refitted over the built belt (they read its outer face across their width): 0.2 mm clear. 0 crossings among
  belt, buckle, loops, skirt, bow and body at rest.
- Weights: the skirt's field, point by point (the buckle too: held rigid it crossed the belt in every idle frame).
  Loops: idle and walk clean for the belt; sprint and sneak walk: the thigh comes through the belt's front edge and
  the buckle (up to 28 mm), as it does through the skirt there.

2026-12-14, garment-reviewer on the belt (stage 4 v5): the buckle floated in front of the belt, its centre bar bare,
the prong in the air; the side and back loops lean out; no zip modelled. The user: "fix the buckle, then go on to the
briefs" (loops and zip left: the loops after four rounds, the zip painted). Done (stage 4 v6-v7):
- Buckle: the band runs straight up and down under it (within 19 degrees of the front, faded over 12), so the straight
  frame sits on it with no lift (was 4.7 mm); the belt's fixed end is a leather fold round the centre bar; the free end
  comes up through the opening on her left; the prong dips through it (hole painted) onto the outer bar. 0 crossings;
  idle and walk clean between belt and buckle.
- Briefs (tools/create_santa_enchantress_briefs.py): Larian's HUM_F_CLT_Humans_Underwear_A, lower half, cut at z 1.02
  (at 1.09 its sides crossed the skirt, which hugs the hips: 814 pairs); 1.9 mm inside the skirt's lining at the least;
  Larian's weights. At rest Larian's own geometry lies up to 2.4 mm inside the body (50 pairs, its baseline); in the
  loops the body crosses it 10 pairs in idle to 107 in the sneak walk, the skirt in the sprint and sneak walk only.

### Fresh eyes, pass v7 (buckle fix and briefs), 2026-12-14

Faults: the two side-seam belt loops lean off the belt (game distance); the briefs dip into the seat cleft (close-up
from below). Could not judge: the prong, free end and fixed end paths (a cut-away along the prong); the briefs' leg
edges (texture); the briefs staying up (they are skinned to the hips); the skirt's zip (painted, agreed). Sound: the
buckle's form, the tongue end, the briefs' cut. The user: "yes, leave them and go on with the bustier": no change.

## Bustier (SE_Bustier, SE_BustierFur, SE_BustierFurCards, SE_Frogs, SE_BustierBows), stage 3-4, 2026-12-14

Scripts: tools/create_santa_enchantress_bustier.py (from our Derethee corset), _bustier_fur.py, _bustier_fur_cards.py,
_frogs.py (cut from Larian's Quinara frogs), _bustier_bows.py (the skirt's K5-look bow at 55 mm), skin_santa_enchantress_bustier.py.
Renders: review/renders-bustier/ (38, "bustier, stage 4 v1").

1. Could it exist? A strapless boned overbust bustier in red velvet: moulded cups, a sweetheart top, a pointed front
   hem; it opens by a centre-back zip (painted) and is held up by its own tension over the ribs and bust (the cups'
   underbust seam held in the fold). The 10 mm centre-front gap has a red panel behind it (the busk's strip); three
   gold frogs are sewn across it as decoration over hidden hooks. A white fur roll is sewn over the top edge, half on
   the velvet, half standing above it, split at the zip. Two small satin bows, each with a bead, are stitched at the
   hem's sides, their tails hanging free past it. Yes.
2. Does it fit as this garment would? 4-5 mm off the skin (min 3.8), bridging the cleavage on the busk strip; top
   edge 138.6 at the V, 145.2 over the cups, 137.6 under the arms (lowered from 139.8: the crouch folded the armpit
   onto the fur, 112 pairs to 12), 138.2 at the back; hem 117.5 point, 120.2 sides. The idle arm comes through its
   side 15-25 mm, as bare skin pushed out 5 and 13 mm does (base5/base13 in the same frames, within 2 mm).
3. Is each piece constructed? Shell: two layers with piped top and hem (bead + facing), 0 crossings. Fur: a closed
   roll 10 mm thick (5 under the arms), ends capped at the zip 1 mm apart, 3 mm off the skin above the edge. Frogs:
   Larian's knot meshes at 72 %, their own relief, a 4 mm cord bar across the gap resting on them. Bows: loops,
   wrap with thickness, two 1 mm tails with bound edges, a bead. Rest: 0 crossings among all pieces, the body, skirt, belt.
   Weights: shell the body's (no forearm); fur and cards the shell's; frogs per vertex on the shell (rigid, the bent
   spine came through them: run 93, sprint 130, sneak 504 pairs); bows on the shell, tails handing over to the body
   5-25 mm below the wrap (on the knot's alone they went into the belly in the run and sprint, 13-14 mm).
   Loops (human and elf idle, walk, run, sprint, sneak): left over, bows' tails against their loops in the crouch
   (sneak 54 pairs), the fur 11-13 small self pairs in the crouch and sprint, the fur at the armpit 12 pairs in 11 sneak frames.

### Fresh eyes, bustier pass 1, 2026-12-14

Faults: (1) no working opening shows (frogs a fixed bar; no zip at the back); (2) the fur bunches into tabs at the
square step from the cup to the side; (3) the bow tails splay in a stiff inverted V. Could not judge: underbust grip
(the front stands 1-2.5 cm off below the bust over the busk strip), how the bows are held (stitched at the hem edge),
a line inside from above (the piped top's facing), the fur's pile (texture), raised arms (the loops). The user: "fix 2
and 3, leave 1, then the boots" (the zip is painted, the frogs decorate hidden hooks, as agreed).
Fixed (2026-12-14): the neckline now scoops smoothly from the cup (0.55 of the half-width, 145.2 cm; 0.70, 144.0) through
140.2 to the side (137.6); the fur above the edge leans out at most 17 degrees from plumb (it carried on along the
bust's flank and stood off as a tab); the bow tails hang 9 and 11 degrees from plumb (were 27 and 31). Rest: 0
crossings among all pieces and the body. Not changed: the opening (painted zip, decorative frogs), as the user chose.


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.


2026-12-15, 1.0.0.3: the user on 1.0.0.2 (in-game back view): the back sat low, the top of the cleft showing above the
belt; "go with option 1, raise the back". The waistband became a high-back contour band in the pattern
(tools/santa_enchantress_skirt_pattern.py BAND_RISE 30 mm at the centre back, none by the sides; waist seam and panels
unchanged), carried onto the approved drape (tools/santa_enchantress_raise_band.py -> drape v4: the band is MD's frozen
piece; its lower half kept as draped, its upper half run to the new top). Import: 0 self crossings, 0 with the body,
outer face at most 1.3 mm inside the hull. The belt's back +10 mm (106.5-111.5) with it; the band's top stays 7.5-25 mm
above the belt's all round. Fur, cards and pom-pom rebuilt on the new hem; skinned again. Loops, human and elf, against
the v3 run on the loops it covered: counts within noise (skirt x body 1462 -> 1541 pairs, depth 30.0 both).
Fresh eyes (garment-reviewer, tex2 renders): one fault, no opening could be seen below the belt (the skirt's concealed
centre-back zip was not drawn there). The user: "draw the zip". Drawn: seam, lap, stitching, a bar tack at the stop
(z 93 cm) and a gold pull at the band's top. Its other notes were "could not judge" (belt tail, pom-pom in a stride, fur
outline in close-up). UV gate: 6 overlapping cells, under the belt and inside the slit fur, not visible.

2026-12-15, after 1.0.0.3: REVERTED. The user: "the back looks ridiculous now because its just pulled up ... you went
the direction of modifying the clothing to match the body"; the raised band's centre-back spike was a corner no tailor
would cut. Pattern, drape (v3), belt, fur and UVs are back to 1.0.0.2; the drawn zip stays. Rule: AGENTS.md, "What
would a real tailor do?".

2026-12-15, a thong cut from the Aerobics leotard was tried (three waist heights shown); the user: "none of these look
good. let's discard this idea." Never in the item; script and renders deleted.

<!-- audited-meshes
HUM_F.glb 4c465c8ef2d4695a794abfe8901985b15a2a85bf90300217f676790b524e6151
-->
