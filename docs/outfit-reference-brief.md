# Reference brief for the image model

> **Superseded 2026-11-29.** New outfits start from `docs/reference-pack-workflow.md`: the outfit is painted on our own
> body from the source image, measured by script, and built object-first. This brief asked an image model to write
> its own measurements, which it cannot do reliably (handbook, 2026-11-29). It is kept for the outfits made with it.

Give the image model this brief together with a front picture of a dressed model. It asks for a
written spec of the outfit and a set of images made to be measured, fitted to the game's own Body
Type 1, so the outfit can be rebuilt from them
(`.claude/skills/bg3-outfit-blender/references/reference-matching.md`). Copy everything inside the box,
or hand the model `reference/game/brief/outfit-reference-brief.md`, which holds the same text.

Before you send it, attach, in this order:
1. The outfit picture, at its original size. A screenshot of it, or a copy pasted into a chat, can
   arrive smaller.
2. The body sheet, `reference/game/brief/HUM_F-rest-pose-sheet.png`: Body Type 1 in the game's rest
   pose, front, left, back and right at 1 px = 1 mm, with the landmark heights.
3. The detail sheet, `reference/game/brief/HUM_F-details-sheet.png`: the head, the left hand and the
   left foot at 3 px = 1 mm.
4. Any other pictures of the same outfit (the back, a side, a product photo of the shoes), saying
   which is which. Whatever they show stops being a guess.

The two sheets are drawn from the game's own meshes, so they stay out of Git (AGENTS.md); "The body's
numbers" below says how to remake them. Bring the results here as the original files, not pasted copies.

```text
You are preparing reference material so that a 3D artist can rebuild the outfit in the attached
picture as a game model for Baldur's Gate 3, on the game's Human Body Type 1 (standard female). The
artist measures your images: positions, outlines, proportions, counts and colours are read straight
off the pixels and laid over the game's 3D body. Accuracy and consistency matter far more than looks.
A plain, consistent image is worth more than a beautiful one.

THE ATTACHMENTS
1. The outfit picture is the authority on the outfit. Copy the outfit exactly: every colour, length,
   width, proportion, pattern, trim and detail as shown. Don't redesign, simplify, add or "improve"
   anything. Where the picture doesn't show a part (usually the back and the sides), choose the
   plainest construction that fits the front and mark it as inferred in the spec. Never decorate a
   part you can't see.
2. The body sheet is the authority on the body and the pose: Body Type 1 in the game's rest pose,
   FRONT, LEFT, BACK and RIGHT, drawn orthographically at one scale (1 pixel = 1 mm), with dashed
   lines at the landmark heights. In FRONT the wearer's left is on the picture's right.
3. The detail sheet shows the same body's head (with its ears), left hand and left foot at
   3 pixels = 1 mm, for anything worn on them.
4. Any further attachments are more views of the outfit; I will say which is which.

THE TARGET BODY
This is the game's body mesh HUM_F_NKD_Body_A with a standard head, as in Larian's fitting file
(https://baldursgate3.game/mods/guides/HUM_F_NKD_Mesh_Limits.fbx; guide:
https://docs.baldursgate3.game/Creating_Armour#Model). You don't need that file: both sheets are
drawn from the same meshes. The head is bald, because hair is a separate piece in the game.

The figure is 183.3 cm from the bare sole to the crown and about 7.9 heads tall: slimmer, longer-legged
and smaller-headed than most photo models. All measurements are in cm, taken from the game's mesh.
Height is above the bare sole. Width is side to side and depth front to back, as the front and side
views show them. Tape is the circumference as a tape measure goes round, bridging the hollows between
the breasts and between the buttocks. Leg and arm rows are for one limb.

Heights and girths
| Landmark | Height | Width | Depth | Tape |
| --- | ---: | ---: | ---: | ---: |
| Crown | 183.3 | | | |
| Head at its largest (the hat line, above the ears) | 174.5 | 15.1 | 19.1 | 54.9 |
| Eyes (centres 3.2 out from the centre line) | 172.6 | | | |
| Ears (outer edges 9.3 out from the centre line) | 167.4 to 173.4 | | | |
| Chin | about 160 | | | |
| Neck | 158.5 | 10.5 | 9.5 | 31.8 |
| Base of the neck, at the front | about 151.5 | | | |
| Shoulder point, where the shoulder turns into the arm (18.5 out from the centre line) | about 150.5 | | | |
| Armpit | 141.5 | | | |
| Bust, at the nipples (17.8 apart) | 139.7 | 27.8 | 25.9 | 94.5 |
| Breasts' most forward point | 137.6 | 26.2 | 25.2 | 91.3 |
| Under-bust | 133.0 | 24.4 | 20.0 | 75.8 |
| Waist, at its smallest | 122.7 | 21.4 | 16.5 | 61.3 |
| Navel (painted on the skin, not modelled) | about 115 | | | |
| Seat, at the fullest point of the buttocks | 100.9 | 35.6 | 21.5 | 97.7 |
| Hips at their widest, at the top of the thighs | 96.2 | 37.1 | 20.6 | 99.5 |
| Crotch | 96.0 | | | |
| Mid-thigh | 77.0 | 13.5 | 15.6 | 46.1 |
| Knee | 57.0 | 9.5 | 11.6 | 32.9 |
| Calf, at its fullest | 41.0 | 11.6 | 12.7 | 37.7 |
| Ankle, at its narrowest | 13.8 | 5.3 | 7.7 | 20.3 |

Top of the shoulder, seen from the front: the body's outline from the side of the neck out to the
shoulder point. It runs a little behind the middle of the shoulder's depth and climbs steeply into the
neck, so beside the neck it is far higher than the base of the neck at the front.
| Out from the centre line | Height |
| ---: | ---: |
| 5.8 (beside the neck) | 157.0 |
| 7.0 | 156.1 |
| 9.0 | 155.0 |
| 11.0 | 154.1 |
| 13.0 | 153.5 |
| 15.0 | 153.1 |
| 17.0 | 152.4 |

Arms, hands, feet and head
- Arm: shoulder joint to elbow 27.3, elbow to wrist 23.6, wrist to fingertip 19.3. Around the upper
  arm at its fullest 27.8, the elbow 22.7, the forearm at its fullest 23.9, the wrist 14.2.
- Hand: 8.3 wide across the knuckles, 19.1 around them.
- Foot: 24.8 long from heel to toe tip; 8.9 wide at the ball, which is 4.5 to 6.5 behind the toe tip;
  the heel about 5.5 wide; the top of the foot 6.5 high halfway along. The ankle joint is 8.0 above the
  sole.
- Head: 23.3 from chin to crown; 15.3 wide without the ears and 18.6 across them; 19.3 deep.

The rest pose (as on the body sheet): arms straight out to the sides and about 34 degrees below
horizontal, the forearms turned a little forward, the hands open and continuing the line of the arm
with the thumbs forward, the fingertips 110 above the sole and 72 out from the centre line. Legs
straight down from the hips, feet parallel and pointing forward, the ankles 19.8 apart centre to
centre.

Shoes never make the character taller in the game: the body stays at this size and the shoe is built
around the foot and leg. Draw shoes as the outfit picture shows them, with their real heel; a heel may
lift the figure in your images, but keep the body at the sheet's size and proportions.

MAPPING THE OUTFIT ONTO THE TARGET BODY
The model in the outfit picture has her own build. Move each part of the outfit onto the target body
by the body's landmarks, not by centimetres:
- Heights: an edge keeps its place between the two landmarks nearest to it. A hem 40% of the way down
  from the crotch to the knee in the picture sits 40% of the way down on the target body:
  96.0 - 0.4 x (96.0 - 57.0) = 80.4 cm. Do the same for necklines, straps, waistbands, cuffs, hems,
  sock and boot tops.
- Skin-tight parts take the target body's own outline exactly. (The artist adds the cloth's
  thickness.)
- Anything that goes over the shoulder (straps, a yoke, the back of a neckline) lies on the body's
  outline in the front and back views, never inside the grey. Beside the neck that outline is the top
  of the shoulder from the table above, not the base of the neck at the front.
- Loose parts keep their ease: how far they stand off the body, as a share of the body's width at that
  height in the picture. A skirt or a flare keeps its hem width as a multiple of the hip width.
- Things that hang (straps, chains, fringe, tails, skirt length) keep their length in proportion to the
  body.
- Small hardware (buttons, buckles, eyelets, studs, rivets) keeps its size against the band or panel
  it sits on.
- Patterns keep their count: the number of repeats across a panel stays the same.
- If the picture's pose bunches or hides a garment (hands in pockets, a turned hip, wind), draw it as
  it would hang on the target body in the rest pose.

STEP 1: WRITE THE SPEC FIRST
Before any image, write a text spec of the outfit, naming BG3 Human Body Type 1 as the fitting
target. Every image must then agree with it.

1. Source check: what is cropped, hidden or blurred in the outfit picture (feet out of frame, an arm
   across the waist, a bag over the hip).
2. Pieces: every separate piece, where it is worn, and the layer order from the skin out
   (1 = against the skin). Say what is tucked in, what goes over what, and how each piece fastens
   (buttons, zip, laces, buckle, hooks, ties, pull-on).
3. For each piece:
   - Fit: skin-tight, fitted, loose or flared.
   - Material: what it is (cotton jersey, denim, leather, patent leather, satin, knit, lace, fur,
     metal, plastic), its thickness, stretch and stiffness, and its sheen (matte, soft sheen, satin,
     glossy, patent, metallic). Say if any part is sheer or has cut-outs that show skin.
   - Construction: every seam, panel, dart, topstitch line (with its thread colour), pocket,
     opening, hem finish (raw, rolled, lettuce, ribbed, lace-edged), and any lining or facing that
     shows.
   - Wear: every rip, hole, frayed edge, loose thread, stain or faded patch, where it is and how big.
     If the picture shows none, say so.
   - Trims and hardware, with exact counts: buttons, eyelets, rivets, studs, buckles, rings, zips,
     laces, bows, piping, ruffles, lace edging. Give each one's size against something next to it
     ("the buckle is a little taller than the belt"), and in cm on the target body. For each single
     piece (a badge, buckle, button, ring, keeper), also give its centre on the target body: how far
     out from the centre line, to the wearer's left or right, and its height, in cm.
   - Prints and patterns: the motif, its size, its spacing, and how many repeats run across a named
     width ("about 9 dots across the front of the skirt at the hem"). For a single motif (appliqué,
     emblem, embroidery): its centre, given as for hardware, and its size against the garment.
   - Shoes: the heel's height, the platform's height under the toes, and the shoe's length and
     shaft height, in cm on the target body.
   - What hangs free and would swing when walking (skirt hems, tails, straps, chains, tassels), and
     what stays put.
4. Edges on the target body: a table with one row per edge (each neckline, strap, armhole, sleeve end,
   waistband, hem, leg opening, sock or boot top, belt edge). Columns: the edge; where it sits in the
   picture, against which landmarks; its height on the target body in cm (front, side and back if they
   differ); its width there; and its ease (how far it stands off the body, in cm).
5. Colours: each distinct colour once, with a name, an approximate hex value and every part that
   uses it. Mark the main colour, the second colour and the accents.
6. Left and right: everything that differs between the wearer's left and right side. Always say left
   and right as the WEARER's, never the picture's.
7. Hard parts: anything sheer or see-through, fluffy (fur, feathers, tulle, fringe), very thin
   (chains, cords, laces, straps under 5 mm), long and free-swinging (long skirts, capes, sashes,
   tassels), or held up by the hair.
8. Seen or inferred: mark every item [seen] or [inferred].

STEP 2: MAKE THE IMAGES
Make them in this order, each as a separate image, at the largest size you can. If you can make only
one image per reply, make the next one each time I say "next".

Rules for every image except the fit diagrams:
- Realistic, like a studio product photo. Not an illustration, not stylised.
- Lighting: soft, even, white light from the front and a little above, the same in every image. No
  coloured light, rim light, strong shadows, vignette, depth of field, film grain or colour grading.
  The colours must match the outfit picture.
- Background: one flat, solid colour that appears nowhere in the outfit (mid grey suits most
  outfits; pale blue if the outfit is grey). No floor, scenery, reflections or gradient. Opaque, no
  transparency.
- No text on or over anything shown. Only a short label under each view (FRONT, LEFT, BACK, RIGHT,
  or the part's name). No titles, frames, logos, rulers, grids, landmark lines or measurement marks.
- No brand names or real logos. If the outfit picture has one, replace it with a plain shape of the
  same size and colours, and say so in the spec.
- The outfit is identical in every image: the same pieces, colours, counts, positions and sides. A
  close-up shows exactly what the full views show, only larger. It never adds or changes a detail.
  That includes wear: rips, fraying, loose threads, stains and fading appear only where the spec puts
  them, at the size it gives.

The figure: wherever the wearer appears, it is the target body, with the body sheet's proportions and
outline: not a taller, longer-legged or curvier figure. Tie the hair up, clear of the neck and
shoulders, unless the hair holds part of the outfit. A neutral expression, empty hands, no props.

Image 1. Fit diagram on the body sheet. Take the body sheet itself and draw the outfit on it as lines:
keep the sheet's size, the grey body, the landmark lines and the labels exactly as they are, and change
nothing else. In each of the four views draw every piece's outline and edges where they sit on the
target body: a solid line 3 pixels wide, one colour per piece, with seams and topstitching dashed in
the same colour. Skin-tight parts follow the body's outline; loose parts show where the cloth hangs.
- Draw only outlines, edges and seams, each as one continuous line. No fringe strokes, threads,
  fraying, wear, texture or shading on or across them. Show fringe as one dashed line at its length.
- Draw every small piece (each badge, pin, buckle, keeper, button, ring) as its own outline, at the
  size and centre the spec gives it.
- Straps and anything else over the shoulder follow the body's outline there, never the inside of
  the grey.
Add a small key below the figures naming each colour's piece and its hex value.

Image 2. Fit diagram on the detail sheet, only if the outfit has shoes, socks, gloves, wrist or hand
pieces, glasses, earrings, hats or anything else on the head: the same, drawn on the detail sheet.

Image 3. Turnaround: four full-body views side by side, in this order:
FRONT; LEFT (the wearer's left side faces the camera, so the nose points to the picture's left);
BACK; RIGHT (the wearer's right side faces the camera, so the nose points to the picture's right).
- Pose: the rest pose, exactly as on the body sheet, the same in all four views, each turned exactly
  90 degrees from the last.
- Camera: orthographic, with no perspective, as on the body sheet. If you can't do orthographic, use
  a long telephoto lens from far away, with the camera level at waist height, not looking down.
- All four views at the same scale: the soles on one horizontal line and the top of the head on
  another. The figures fill about 90% of the image's height, with a little space between them.
- Every edge sits where Image 1 puts it, and the clothing hangs naturally under gravity for this pose.

Image 4. Three-quarter views: FRONT-LEFT, FRONT-RIGHT, BACK-LEFT and BACK-RIGHT, each turned exactly
45 degrees from the nearest main view, with the pose, camera and scale of Image 3.

Image 5. Technical flats: each garment laid flat, front and back, as a clean black line drawing on
white, like a fashion tech pack. Show every seam, panel line, dart, topstitch line (dashed), pocket,
closure, hem and visible lining edge. Draw all the pieces at the same scale.

Images 6 onward. Close-ups, one image per area, up to four tiles in each. Make one for every trim,
fastening and piece of hardware, every edge finish, anything smaller than a hand, and every place
where pieces meet (neckline, waistband, cuffs, hems). In each tile:
- The camera looks straight at the surface, level, with no tilt or roll.
- Enough of the surroundings shows to tell where it is (the whole height of a belt, and a little
  above and below it).
- The label names the part and the side (the wearer's left or right).

Footwear, if any: one shoe in six views in one image, at the same scale: outer side, inner side,
front, back, top and sole. For the side, front and back views the camera is at the shoe's own height,
not looking down, and orthographic if you can. Then the pair as worn, from the front and from the
side, with the camera at ankle height.

Accessories, if any (bags, glasses, jewellery, hats, belts, gloves): each one on its own, in front,
side and top views at the same scale, with the camera level.

Prints and appliqués, if any: each print, motif, appliqué, badge or embroidery drawn flat and
straight-on, on a plain white background, as artwork to paint from: its true colours, no perspective,
no folds, no shading.

Fabric swatches: for each distinct fabric, a flat, unwrinkled, straight-on square patch about 10 cm
across, evenly lit, showing the weave, knit, grain, pile or print at its true scale. All of them in one
image, each labelled with its name from the spec.

Only if the outfit has a wide skirt, a big collar, shoulder pieces or a hat: a view straight down from
above and one straight up from below, at the scale of Image 3.

Don't make face close-ups, head turnarounds, hair studies, expression sheets or action poses.

STEP 3: CHECK
Before you finish, compare every image with the spec, with the two sheets and with the other images.
- Image 1 still matches the body sheet pixel for pixel wherever you didn't draw, and its edges sit at
  the heights in the spec's edge table.
- Measure Image 1 in pixels (1 pixel = 1 mm). Every strap, band and belt width, and every badge,
  buckle and pin's size and centre, matches the spec within 2 mm. Every piece and every piece of
  hardware in the spec is drawn there, and nothing that isn't in the spec. No line that goes over the
  shoulder lies inside the grey body.
- Images 3 and 4 use the target body's proportions, pose and scale: lay their landmark heights (crown,
  chin, bust, waist, seat, crotch, knee) against the body sheet's, and their edges against Image 1's.
- The counts, sides and colours agree everywhere; each close-up detail is present in the full views.
  Wear in a close-up (rips, fraying, loose threads) matches the spec and the full views.
Remake any image that disagrees. Then list what still disagrees, any check you could not make, and
every image you made with what it shows.
```

## The body's numbers

Measured on 2026-11-26 from the game's meshes: the body `reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf`
(LOD0), and head B with its eyes and ears from `reference/game/workbench/build-aerobics-sweatbands/heads/`
(all eleven heads there reach the same crown, 183.2–183.3 cm). Heights are above the bare sole, which
sits 0.68 cm below the model's origin.
- Torso and leg rows are horizontal sections; width and depth are the section's extent, tape its convex
  outline (a tape measure). Arm girths are sections square to the bone, at the joints and a third of
  the way down the upper arm. The neck is measured on the body and head together.
- Landmarks found by eye on profiles, so good to about a centimetre: the base of the neck (where the
  centre-line profile turns from neck to chest), the shoulder point (where the top of the shoulder turns
  into the arm's 34° slope), the chin (where the front profile steps out from the neck). The armpit is
  where the arm's section joins the torso's. The eyes and ears are their own meshes.
- The navel isn't modelled. "About 115" comes from the game's hip skin region, which ends at 114 cm, at
  "the belly below the navel" (`docs/outfit-art-workflow.md`, "Body hide regions (HUM_F)").
- The top of the shoulder (measured 2026-11-28, body and head B) is the front view's outline: the
  highest point of the body at each distance out from the centre line. Its ridge lies 3.4–3.9 cm behind
  the model's origin. In mm: 1574.3 at 55 out, 1570.4 at 58, 1560.6 at 70, 1550.3 at 89, 1540.9 at 109,
  1534.9 at 129, 1530.7 at 150, 1523.5 at 170, 1512.6 at 185. The brief's table reads these at its own
  steps, to the nearest millimetre. The neck is 58.5 mm from the centre line at 157.0 and 53.7 at 158.0.
- The rest pose is read from the skin's bind matrices: upper arm 33.8° and forearm 33.6° below
  horizontal, the forearm 19° forward; the hip, knee and ankle joints share one x, 9.9 cm out, so the legs
  hang plumb and the feet point forward. The nipples are at ±8.9 cm (`reference-matching.md` §5).
- The sheets are depth-shaded orthographic renders of the same meshes, sides as the wearer's. To remake
  them, render those meshes the same way: the body sheet from the front, the wearer's left, the back and
  the wearer's right at 1 px = 1 mm with the landmark lines; the detail sheet at 3 px = 1 mm.

A section's cut outline runs into the hollows, so it overstates a girth: 94.6 against a tape's 91.3 at
the breasts' most forward point, and 101.2 against 97.7 at the seat. Sizes here are tape measures.

### Reading the body sheet and a fit diagram drawn on it

The body sheet is 4306 × 2072 px, and a fit diagram drawn on it keeps that layout. For a point x mm out
to the wearer's left, y mm forward and h mm above the bare sole (h = model z + 6.8 mm):

| View | Column | Row |
| --- | --- | --- |
| FRONT | 980.0 + x | 1924 − h |
| LEFT | 2028.8 − y | 1924 − h |
| BACK | 3047.8 − x | 1924 − h |
| RIGHT | 4066.5 + y | 1924 − h |

Measured 2026-11-28: the body's outline on the Mosh Pit diagram fits these within 1–2 px, and the sheet's
own FRONT and BACK centre lines sit at columns 980.0 and 3048.0 at the neck, waist and seat, with the
waist 215 px wide (21.4 cm in the table). The detail sheet's layout hasn't been measured yet.

## Why the brief asks for these

Each rule answers something that cost a round on an earlier outfit. Numbers marked [mine] are choices,
not measurements.

| The brief asks for | Because | Evidence |
| --- | --- | --- |
| A written spec first, with counts, layers and [seen]/[inferred] | Modelling starts from an inventory of every feature, and the user picks which to build. A front picture only guesses the back, and the user should see which parts are guesses. | `reference-matching.md` §1 |
| The game's own body, as sheets drawn from its mesh | A drawn figure isn't the game's body, and its parts disagree with each other: the Aerobics sheet's legs were longer, the Y2K hips 1.13–1.19 times the body's, the Sock Hop torso and skirt at 5.83 and 5.02 mm a pixel. An image model can't open the FBX, so it gets the body as pictures. | `reference-matching.md` §3; `developer-handbook.md` 2026-11-25 ("A drawn sheet has no single scale") |
| The mapping rules: heights between landmarks, skin-tight on the outline, ease kept for loose parts | This is how we scale a sheet now, region by region: by the body under the garment, at each height. Done by the model, the edges arrive on our body; the Y2K jeans' seat read as "super baggy" when the step was skipped. | `reference-matching.md` ("Scale each region by two landmarks of its own", "Scale widths by the body's at each height", §3) |
| The fit diagrams, drawn on our own sheets | Lines drawn on a sheet whose scale and body we know read straight off as millimetres on the body, with no camera to solve and no figure to rescale. They replace the earlier request for the body under a grey bodysuit. | — [mine] |
| The edge table and the hard parts | The edges set the generator's constants; the hard parts (sheer, fluffy, thin, swinging) each need their own technique, chosen at the plan. | `reference-matching.md` §1–2; `references/folds.md`; Sock Hop's fur and cloth (`developer-handbook.md`) |
| Proportions against body landmarks | An image has no scale. The body gives the size and the image the proportions. | `reference-matching.md` §2–3 |
| Each set of views in its own image, figures filling the height | On the combined sheets each figure was 360–420 px tall, about 5 mm a pixel: a 5 mm offset is one pixel. | Sock Hop 5.02–5.83 mm a pixel, Aerobics about 5 mm (`developer-handbook.md`, 2026-11-25 and 2026-11-22) |
| The game's rest pose instead of a T-pose | The body's arms rest about 34° below horizontal [measured], so sleeves and shoulders come out hanging as the model's do, and the turnaround lays over our renders without re-posing. Four such figures also fit a 16:9 image at nearly full height, about 1.4 times the pixels per metre of four T-pose figures [mine, estimated from the arm span]. In the side views the arm hides the side seam; the three-quarter views and the flats show it. | "The body's numbers" above |
| Feet pointing forward, ankles 19.8 cm apart | The legs hang plumb from the hip joints [measured]. The Derethee sheet's legs stood 1.7 cm wider than the body's. | `references/trousers.md`; `reference-matching.md` ("A drawn turnaround sheet") |
| The detail sheet: the head with its ears, the hand, the foot | Glasses are fitted to the heads' faces and ears, and a heeled shoe to the foot it implies. | `references/accessories.md` §2; `references/footwear.md` §1 |
| Shoes drawn as designed, heights in the spec | A heel can't raise the character: the skeleton's ankle joint stays 8.0 cm above the sole, and the shoe is built round the leg. | `references/footwear.md` §1 |
| An orthographic, level camera; the shoes from their own height | The sheets' views were drawn from about chest height and looked down about 18° at the feet: a sneaker's vamp read 2 cm too low. | `reference-matching.md` ("Compare footwear from the sheet's own elevation") |
| The wearer's left and right | Sheets have mixed the two: the Sock Hop sheet's note says "front right" for a poodle on the wearer's left, and Y2K's `right.png` faces left. Our workbench renders are mirror-handed too. | `screenshot-turnaround-workflow.md` §1; `reference-matching.md` §5 |
| Close-ups straight-on, level, located | Each tile has its own camera. With that camera guessed, a sneaker's toe looked 10 mm too tall. | `reference-matching.md` ("Solve a detail tile's own camera") |
| Even white light, no grading | Colour targets are sampled from the sheet's patches, and the Y2K tee's folds were read from its shading. | `reference-matching.md` (`photo_match.py sample`); `developer-handbook.md` 2026-11-24 ("Read a garment's folds off the reference sheet's own pictures") |
| A solid, opaque background in a colour the outfit doesn't use | Cut lines are read from pixel colours against the background. A transparent sheet held junk colour under its clear pixels (the Y2K sheet). | `reference-matching.md` ("Read cut lines from pixel colours", §1) |
| Flat art of each print, pattern counts, swatches | The Sock Hop poodle had to be drawn flat before it could be painted, and a pattern's scale is set from its repeats. | `developer-handbook.md` 2026-11-25 ("A motif on a flared skirt") |
| No face or head views | We rebuild the outfit, not the character; those panels took about a fifth of each sheet. | the Sock Hop and Y2K sheets |
| The top of the shoulder, and over-the-shoulder parts on the body's outline | The table gave only the base of the neck at the front (151.5) and the shoulder point (150.5). The Mosh Pit diagram drew the crop top's straps flat at 154.0 beside the neck, inside her trapezius, which reaches 157.0 there [measured]; the straps had to be run up to 157.3. | `developer-handbook.md` 2026-11-28 ("A fit diagram can draw a strap inside the body") |
| Image 1 measured against the spec; every small piece drawn as its own outline | The Mosh Pit diagram drew the straps 6.05 cm wide against the spec's 6.6 and left out the belt keeper the spec describes, and nothing caught either. The 2 mm tolerance is [mine]. | `developer-handbook.md` 2026-11-28 ("Brief: what the Mosh Pit reference pack gave"); `tools/create_mosh_pit_belt.py` (the keeper) |
| Continuous edge lines; fringe as one dashed line; hex values in the key | Fringe strokes hanging off the cutoffs' hems, and pocket and bag lines crossing them, made the hems hard to trace. One misread key put a kink in the back hem, and the user spotted it. The line colours had to be sampled from the pixels. | `developer-handbook.md` 2026-11-27 ("Check hand-read outline keys against a pixel trace", "Reading a line off a fit diagram") |
| Wear in the spec, and only there in the images | The Mosh Pit crop-top close-up (06) showed rips and heavy fraying that neither the spec nor the turnaround had. | `developer-handbook.md` 2026-11-28 ("Brief: what the Mosh Pit reference pack gave") |
| A centre for each badge, buckle and button | The Mosh Pit spec gave its five pins' centres unasked, as distance out and height in cm. They went straight into the build, and the diagram's pins matched them. | `developer-handbook.md` 2026-11-28 ("Brief: what the Mosh Pit reference pack gave") |