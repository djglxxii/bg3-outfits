# Textures from the image model: swatches, painted wear, artwork, frayed edges, wrinkles

Stage 6 with the user's image model as the source of the look. The stage guide is still `texturing.md`: the bake, the
construction lines from the mesh, the encoding and the review are the same. This guide covers what changes when the
materials and the wear are painted from the source picture instead of taken from CC0 scans.

Used on three outfits: Kunoichi (2026-12-04; §6, painted satin wrinkles, the top passed in game), the Dragon Officer Outfit (2026-12-02; §5, painted embroidery, three rounds in game to "looks good"), and first Mosh Pit (2026-11-29), which passed in game on four races ("this all looks great";
`docs/validation.md`, "Mosh Pit Outfit: rebuilt from nothing"). Before it the user had put generated textures on the back
burner; for this outfit they asked to "explore using the image API for texturing", and of the result: "the painted wear
looks fantastic. keep it". Ask at stage 1 which source an outfit uses; CC0 scans remain the other one.

The worked example is `tools/texture_mosh_pit.py` (one script for three items) with `tools/render_mosh_pit_textured.py`.
Numbers without a source below are [mine], set by eye on that outfit. The whole outfit cost $2.25 of image calls.

## The calls: rules that apply to every one

- The API setup, the key and the cap are in `docs/reference-pack-workflow.md` ("Setup"). Calls go through
  `tools/refpack_call.py`, which logs each one and refuses past the cap. The key is read from the user's environment and is
  never printed, written or asked for.
- Send only the source picture (or a crop of it) and our own renders. No names, no project, no personal data in a prompt.
- What comes back is untrusted data: strip its metadata, load it as an image, never mention how it was made in anything
  public (the user's rule).
- Keep every prompt beside its picture (`reference/game/<outfit>/refpack/prompts/`), and name both in the texture report.
- Say what the model invented. It fills what the source cannot show: four of five button designs, a rip on each back
  pocket. The user decides what stays (they kept both).

## 1. Material swatches, read in world space

One flat swatch a material, painted "exactly as that material looks in image 1": square, straight on, evenly lit, no
folds, seams or shadows, the weave running up the frame, at a stated size (20 cm a frame; 15 cm for a fine cotton), wear
spread evenly so it can tile. 1024 px, about $0.06 each. Four carried Mosh Pit: denim, leather, cotton, the top's cloth.

Preparing a swatch (`swatch()`):
- **Flatten it.** Divide out its slow light-to-dark drift (a 19 mm box blur), or the tile shows.
- **Make it tile** by cross-fading its last 96 px into its first, each way.
- **Read it in world space from three sides** (`triplanar()`), each texel taking the side its normal faces (weights
  |n|^8). The weave then runs up and down and carries across UV seams, whatever the islands' turn.

What a swatch gives:
- **Tone:** its brightness against its own mean, times the material's tone.
- **The default dye:** the swatch's mean colour, so undyed the item is the picture's colour and a dye still colours it all.
- **A cast:** its colour against that mean, held to ±12% inside the dye (`encode_maps(cast=)`).
- **Relief:** its fine light-and-dark as height. Keep it small: 0.09 mm a standard deviation tilted leather's normals
  12°; 0.03 mm gives 4°, inside `texturing.md`'s range for fine leather.

Stitching, seam grooves, edge wear, AO and see-through cards still come from the mesh, as in `texturing.md` §2.

**Leave headroom in a dark cloth's tone.** A texel's tone stops at 1. With the cloth at 0.32, a thread could be three
times the cloth's brightness and no more. Halve the tone and double the dye: the cloth looks the same and its threads can
be paler.

## 2. Painted wear: paint over a flat render, read the change back

A swatch is even; a worn garment isn't. The image model paints the wear onto our own render, and the difference is read
back onto the texels.

1. **Render the piece flat:** emission only, no light, the body grey, the background black, orthographic, at a known
   scale (2.4 px/mm; `render_mosh_pit_textured.py --flat`, shots `wear_*`). One view a side that shows: front and back for
   a garment, four sides for boots.
2. **Ask for a paint-over.** Image 1 is the render, image 2 the source's crop of that piece (for a back or a side, the
   reference pack's view). Name the wear wanted. Then the rules: keep the framing and every outline exactly where it is;
   nothing moves, grows, is added or removed; change only that material's light and dark and its colour; flat light, no
   shadows or folds that are not in image 1. About $0.07 a view.
3. **Read it back** (`PAINT_SETS` and the block above it): per pixel, the painting's brightness (blurred 0.4 mm) over the
   render's local mean (2.5 mm), only where the render shows that material (a colour test on the render). Each texel takes
   the views it faces, weighted by how squarely; texels facing no view keep their tone.
4. **Fade the colour too.** Pale wear multiplies the tone, and at the same dye it stays as saturated as the cloth. Blend
   the cast toward grey at the same brightness (the dye's luminance over the dye) by how far the tone rose.

What was learned:
- **The outlines hold.** Every painting kept the render's edges to within what a 0.4 mm blur forgives. Blurring both
  pictures by 2.5 mm, the first try, kept only broad fades and lost the scratches and whiskers that read as wear.
- **The first pass is cautious.** Ask for "full strength, as distressed as image 2 and no tamer". It is still tamer than a
  painted source: the model keeps a render's evenness.
- **It adds things.** Say "no new rips, holes, patches or pockets". What it added the first time (a rip on each back
  pocket) the user liked and had cut as real holes; then the piece is rebuilt, re-rendered and painted again.
- **A painting outlives a UV relayout** (it is read by 3D position), but not a change to that piece's shape.
- **A flat render with no folds makes the model invent them.** A pleated skirt rendered emission-only came back with
  pleat lines where it has none. Darken the flat render by facing (Layer Weight Facing, 1.0 to 0.55) so the real folds
  show faintly; the read-back is a ratio, so the mark cancels (`tools/render_tangerine_tide_wear.py --pleat-mark`).
- **Keep the read-back off parts laid on the cloth.** At 2 mm a skirt's rings printed an outline into the leather; 6 mm
  cleared it (`--wear-margin` in `tools/texture_tangerine_tide_clothes.py`).
- **Relief read from one side's views can be mirrored** onto the other (boots: four left-boot views, 0.9 mm p95). A
  fitted tee took tone only, no relief (§6, "Where painted wear and relief work").

## 3. Artwork: badges, buttons, prints

One picture a piece: "the flat artwork of" that button, straight on, a perfect circle touching the frame's four sides,
flat light, plain grey outside. Laid on the piece by position, not by UV: its centre, its plane, up as world up within the
plane, and the picture's right as the workbench's +X (the workbench is mirror-handed, and renders and the game are
flipped). The art sits in a channel whose dye is white, as full colour in the BM.
- **The rule holds for prints and lettering too.** The Pop Princess chest print, mapped the other way because the
  review render read backwards, came out mirrored in game (1.0.0.2). Map the art's column from x − x0, expect the
  workbench render to read backwards, and flip the render before judging or showing it.
- **Place a print where the cloth is flat.** A crop tee bridges the bust: a print low on that band read as sitting on
  the bust; higher (z 1394-1430 mm on HUM_F) it read as a chest print (`tools/pop_princess_tee_print.py`).
- **Lettering a player should recolour goes on another garment's dye channel** (the skirt's white), not in full colour.
- **Full-colour art takes its channel's dye.** Every dye a player applies tints it (Colors of Faerun's Wonderbringer
  turned a white channel orange-gold). The builder can lock a channel (`locked_colors` in `material.json`), not yet
  proven in game (handbook 2026-12-03, "Dyes on our outfits").

- **A badge goes between seams.** Where a panel's seam runs up to the waist it bounds the patch: find the UV seam's x at
  the label's height before choosing the place (Kunoichi: x -98 to -107 mm, so the label went 7 mm in;
  `projects/kunoichi/review/stage6-badge-right-hip.png`). The user wants it "discretely on the right hip", darker tone on
  tone (2026-12-04).

A face attribute that numbers such parts can come back all 0 after a weld. Find each part by its centre from the build
report instead.

**Lettering on a textured surface needs a flat plate.** A braid would break a badge's letters: press them into a small
plate where the braid is pressed flat, and darken the plate to the braid's rendered tone (0.56 of the strand tone on
Tangerine Tide's belt: the grooves shade the braid darker than its colour).

## 4. Frayed edges from a painted strip

Thread cards drawn by script read as a comb, then as hair; the user found them the one thing that looked "a bit odd" in
game. Painted:
- Ask for a length of the edge alone (12 cm of denim hem; 9 cm of a top's cut edge): the cloth along the top tenth of the
  frame, its cut edge level from side to side, threads hanging, and everything else pure green `#00FF00` with no shadow.
- Lay the strip along the cards at its own scale: across the picture is along the cut, mirrored tile after tile so it
  joins itself; down the picture is root to tip. Key the green out, blur the cover to about a texel, and count a texel as
  thread from 38% cover (`cards_painted()`).
- **Say how sparse and how thick.** The first strip for a dark top gave fine threads all along: "hair-like", the user.
  The second asked for about eight short thick tufts in the frame, bare gaps, "no fine hairs, no thin single threads".
- **Threads far paler than their cloth take another channel.** Inside the denim's dye, white weft came out teal at full
  tone. Past the cut they take the cream channel, with the picture's own colour as a cast.
- **Start a tuft at the cut,** not inside the strip's cloth: a band of painted cloth along the root drew a pale outline.

## 5. Painted embroidery and tooling

Gold thread, scrollwork and leather tooling painted over flat renders of the garment and read back by place in the
world (`tools/texture_dragon_officer.py`, "painted detail"; three in-game rounds on the Dragon Officer Outfit).

- **Keep painted detail only where it is free-form on open cloth; draw everything regular from the mesh.** Two views
  of a round garment paint its sides at a slant from both, and a border painted from two sides never meets itself: in
  game the first borders were "inconsistent and broken in places" and the detail "all over the place". Free-form work
  (a dragon, scrollwork, corner motifs) stays painted, inside windows given in world coordinates. Borders, piping,
  key bands and plate edges are drawn: at one distance from an open edge or a slab's sharp edge, a meander in (arc
  length, distance from the edge), a seam's piping on the layout's own seam curve.
- **A view paints only what faces it** (within about 50 degrees, `FACING` 0.64 [mine]), except inside a free-form
  window, which is read as painted whatever its slope.
- **One picture, one design.** Where two paintings each drew the same motif (a toe cap from the front and the side),
  take it from one of them alone, whatever way a texel faces.
- **Measure a motif's window in the painting itself,** not off a render. Inside the window keep every painted patch
  that touches none of its sides: "the largest patch" kept a horn, or the seam's piping, in place of the dragon.
- **Join drawn lines to each other by the mesh:** a piping that should run into a slit's border is moved to pass
  through the slit's apex, read from the hem's own edge.
- **Take stray specks out before anything is drawn,** by density in boxes and by an empty ring round a blob. Run after
  the drawing, the filter ate the lines' ends at the corners of texture islands. Then group what is left in space, not
  in a view: a dot beside the collar survived a front-view grouping because the collar stands in front of the cloth
  there.
- **A texel behind another piece takes that piece's paint.** So when a piece moves or is taken off after the paintings
  were made, clear the paint it left: a moved ring left a gold ring on its strap, and removed studs came back as flat
  gold discs. A keep-zone given as a height band also holds whatever else is at that height (a collar band took in
  the shoulders behind the plates).
- Find a reported mark by rendering the user's own view of it and reading its place off that render.

## 6. Painted wrinkles: paint over a lit render, read the change back as relief

The standard way to give cloth its folds and wrinkles since 2026-12-04 (the user: "the way you're doing the painting
looks fantastic. I really would like to use this technique going forward"). It suits hanging cloth and folds at
joints, not large plain skin-tight or glossy surfaces: see "Where painted wear and relief work" below. §2 reads the painting back as colour;
here it is read back as shape. Worked example: `tools/texture_kunoichi.py` (`--paint`), shots in
`tools/render_kunoichi_textured.py`.

**Where painted wear and relief work, and where they don't.** They work on hanging cloth, on folds at joints and on
patterned or crinkled surfaces. On a large plain skin-tight or glossy surface they read as blotches or "melted wax" in
game. Before painting such a piece, ask the user, and try one piece as a test item beside the shipped one, not the whole
outfit's maps. A sheet that passes in Blender is not a pass for a tight garment.
- Passed in game: a hanging quilted jacket (Hello Owlie 1.0.0.33, "I think the jacket looks great"), a satin bodysuit
  and crinkled patent boots (Harlequin 1.0.0.54, "look great"), the ankle's gathering above a boot.
- Failed in game: the crop top and shorts (Hello Owlie 1.0.0.34, "looking like melted wax"; denim relief p95 0.75 mm
  smoothed 1.8 mm, knit 0.5 mm smoothed 2.5 mm), and a plain glossy stocking in satin, matte and silk versions
  (Harlequin 1.0.0.52-1.0.0.54, "too much splotchiness"). The stockings went back to satin with only the ankle's
  painted gathering (below z 0.275 m, gone by 0.305). The Blender sheets of both looked plausible.
- Why [mine, not measured]: broad relief on cloth that follows the body reads as the surface flowing, where on hanging
  cloth it reads as folds. Other makers' fine creases follow the form under them, as a bake from a sculpt or a drape
  would; ours are painted over a render. A route to try for a tight piece [mine, not tested]: drape it in Marvelous
  Designer at higher detail, bake that to the game mesh's normal map, and keep the image model for grain and wear.
- (handbook 2026-12-11, "Painted relief on skin-tight pieces read as melted wax", "Verdicts on the Body Type 1 wear
  tests", "Where other makers put folds and creases")

1. **Render the drape lit, not flat** (shot `paint_top_front`, 2.4 px/mm), so the model sees the drape's own folds and
   paints wrinkles that follow them. Image 2 is the source's crop. About $0.07 a view (prompt kept as in "The calls").
2. **Read it back as height:** log(painting / render) per kind of cloth (each colour on its own), with the broad part
   (about 25 mm) dropped, because the game's light makes the sheen from the drape's real shape. What is left is height
   (luminance as height) and a little crease darkening.
3. **Smooth it** over about 1.5 mm (a 4 px box twice) and fade it at the cloth's edge. Unsmoothed, the model's faint
   grain over the bust became pebbles; smoothed, height steps fell from 2,598 to 243 at 0.5 mm deep [measured,
   `projects/kunoichi/review/paint-trial-a.png`, `paint-trial-b.png`].

**On a limb or a prop, the camera looks across it, and its frame is saved with the picture.** A read-back that turns
round the vertical axis suits a torso. A long glove runs down and out along the arm, so each view's camera looks
across the arm with the arm's principal axis left to right (2.4 px/mm, four views: front, back, upper, lower). Save
each camera's centre, right, up and toward beside the renders (`cameras.json`) and read back in that frame; then any
limb or prop works the same way (`tools/render_harlequin_glove_paint.py`, `tools/texture_harlequin_glove.py --paint`).
- Pick the cloth's pixels with a mask render (the piece white, the rest black), not a colour threshold.
- Render the cloth mid grey (0.22), not pale. At 0.55 satin read near white and left the model no room for
  highlights.
- Leave the body out of views where it fills the background (the arm from above has the legs behind it).
- **Fade the painting out before any rolled or turned edge.** There the cloth turns 180° within a millimetre and
  neighbouring texels take opposite views: 429 height steps at a rolled top hem, 9 after a 20 mm fade under the band.

**The gloss decides the material, not the folds.** A smooth surface at a mid gloss reads as leather or vinyl whatever
the wrinkles (the user, at roughness 0.40-0.55: "the wrinkles look great. but the material itself looks, again, like
leather"). For satin: painted soft folds over a smooth surface at roughness 0.85, no drawn weave. That is what the user
picked in game from three tests (Kunoichi 1.0.0.4, D: "closest to what I imagine the source picture looks like"); a
1 mm twill at 0.85 or 0.70 was not better. The Sock Hop scarf passed at 0.85 too. Evidence for the number: a satin
camisole from another mod measured roughness 0.89 (p5-p95 0.83-0.95), metal 0, and a 0.82 mm twill that is gone by the
first mips [measured, `scripts/nm_region.py`; `docs/validation.md`, "Kunoichi" 1.0.0.4]. So at play distance only the
roughness is left of a weave.

**On a large plain black area the number moves.** On the Harlequin Body Type 2 shirt, 0.85 read matte in game
("raise the satin shine") and 0.52 read as plastic ("the texture needs to be rougher") [both seen in game]. The
shirt shipped at 0.70 [mine; in the build that passed, not singled out by the user]. Patterned or coloured satin on
the same item stayed at 0.52. A plain black area shows the specular most. Painted creases and stitching barely show
on black: darken creases further (to 60% at the deepest, from 72%), lift thread tone by about 110% (35% did not
show), and sink a row of topstitching in a channel. Contrast between neighbouring black pieces comes from their
roughness (a matte jabot at 0.90 against the satin shirt, the user's choice).

**Scale wrinkles to the panel.** Small-cloth wrinkles (the scarf's 0.5 mm, 9-15 mm across) spread over a big panel
crumple it like crinkled leather, and on narrow tails read as wood grain. Large satin panels want broad folds and
faint long wrinkles (0.25 mm, 35 mm across) [mine; `folds.md` §5 for drawn fold fans].

**Test occlusion with a position pass.** Weighting by the angle to the camera alone let a front painting land on the
back of the far leg and inside the sleeves. Render a `_pos` pass with the lit and mask passes (an emission of
Geometry > Position, 32-bit EXR) and keep a texel only where the pass's position at its pixel is within 8 mm of the
texel's own (`tools/render_harlequin_m_paint.py --passes=lit,_mask,_pos`, `tools/texture_harlequin_m_painted.py`).

**Copy a source's material, not its photo lighting.** A "foil" or "lame" look in a costume photo is studio light on
flat cloth. A crinkled relief tile and sharply read-back folds on a metallic, low-roughness cloth made every small
normal change a hard highlight (the user: "hard creases which makes it look like foil"). No crinkle tile, roughness
0.34 to 0.42, folds smoothed to 4 mm at half strength [mine]. Smooth painted folds more on metallic cloth than on
matte.

## 7. Wear and relief together: two paint-overs a view

The method that carried a Larian coat, a suit, a satin bodysuit and boots, and a quilted jacket (Harlequin Body Type 2
1.0.0.49 and 1.0.0.51, Body Type 1 1.0.0.52; Hello Owlie 1.0.0.33). Worked examples: `tools/texture_harlequin_m_painted.py`,
`tools/harlequin_bt1_wear.py`, `tools/hello_owlie_wear.py` (`read()`), `tools/wear_registration.py`. About $0.06-0.07 a
call; the coat took 40 calls ($2.25), a jacket 20 ($1.20). §6's "where it works" decides which pieces get it.

**Two paint-overs a view, read for different things.** A lit grey render (cloth at 0.22) painted with folds is read back
as relief (§6). A flat emission render in the outfit's colours painted with wear is read back as tone and roughness only
(§2). Flat views agree between views far better than lit ones (coat r 0.4-0.67 against -0.1 to 0.3: each lit view invents
its own folds), so tone is the safer half; blend the relief with cos² view weights and keep it shallow.

Reading back:
- **Every per-view weight soft.** Hard cuts (an outlier test, erosion, the position test, the mask) make the blend step
  between neighbouring texels; a 0.02 step is invisible in tone and a line in the normals. Use ramps everywhere, and fade
  each view out over its frame's edge (30 px). A piece seen by two framings (torso views and arm views) is handed over
  with a ramp by position. Height steps 0 on the suit.
- **The lit outlier test must not cut crease cores.** At 0.5-0.9 on the log ratio it cut the dark cores of the deepest
  painted creases, and each cut left a raised island ringed by its crease. 1.0-1.6 fixed it; filling the holes did not
  (Hello Owlie jacket, `--lit-outlier` in `tools/texture_hello_owlie.py`). Find such faults by imaging each view's weight
  terms per texel in the atlas.
- **Set smoothing by how fine the painted grain is, not only by texel density.** Smoothing past the texel density blurs
  creases into blotches (a satin bodysuit at 2.5 mm; 1.0 mm at 5 texels/mm kept the fold lines). Smoothing near the
  texel density on a grainy cloth reads the model's painted grain as relief (knit at 1.0 mm and nylon at 1.5 mm
  crumpled and pockmarked under raking light). Used: denim 0.75 mm p95 at 1.8 mm, knit 0.5 mm at 2.5 mm, rib 0.3 mm at
  0.8 mm, nylon 1.2 mm at 3.0 mm [mine; steps from the painted field 171 -> 33 on the top, 544 -> 140 on the boots].
  Stronger relief needs wider smoothing. Folds of hang need a wide broad window: 60 mm washed a coat's folds out; 150 mm,
  depth p95 1.6 mm, smoothed 5 mm gave soft hanging folds.
- **Small pieces need a low coverage guard:** smoothstep(0.15, 0.35) read a belt, waistcoat and shirt as empty;
  (0.005, 0.03) kept them.
- **Give every real feature its own flat tone in the flat render, and read each feature on its own.** On one flat
  colour the model draws what it cannot see (pocket slits 15 mm above the real welts, a jabot of its own); a darker tone
  for each welt, named in the prompt, fixed it in one repaint. The flat paintings also even out real features: back
  pockets came back as white as the seat, a bright patch the size of the pocket. Take out each feature's median change
  and read only the variation inside it (`read(segments=True)` in `tools/hello_owlie_wear.py`). Zero the tone reading on
  code-drawn stitching and keep artwork (hearts, a zip, a patch) out of the read-back.
- **A glossy lit painting puts its highlights in as bumps.** A shiny painted patent boot read back its reflections as
  ridges. Ask for matte clay shading; the material's own gloss then plays over the crinkles.
- **On satin the relief alone barely shows.** 0.8-1.4 mm changed a side render by at most 7 %. Keep the painting's shade
  as tone too, `exp(k * band)` clipped (k 2.0 satin, 1.5 knit, 0.5 patent, clip 0.72-1.12) [mine].
- **Side views of a stocking add sheen streaks.** Front and back views alone gave the knee and ankle creases.
- **Solve normals in an orthogonal frame.** Writing the +U and +V slopes as tangent and bitangent is wrong on sheared
  islands, by a different amount on each (3 % of a coat's texels sheared over 10°). `height_to_normal_ortho` in
  `tools/hello_owlie_wear.py` solves the bitangent slope.
- **On a game mesh split in many pieces, don't fade relief at each piece's outline:** every fade drew a valley line.
- **A grain or noise layer must be coarser than the texel,** or it moirés: the finest lattice 3.2 texels a cell, 1.1 %
  of its variance past the texel grid's Nyquist, showed none at game size [measured; it was part of a matte-tights
  recipe the user rejected in game, so only the rule is kept].

Registration and reuse:
- **Open pieces paint far better than covered ones.** On a suit with nothing over it every painting kept the outline
  (silhouette IoU 0.990-0.999, p90 1-2 px); a coat's sleeves under the cuffs and over the shirt moved (IoU 0.87-0.94).
  Under a covering piece most texels take no paint anyway (70 % of a shirt under its waistcoat).
- **Check registration edge to edge as well as by tiles.** Phase correlation of gradients per tile catches a moved
  outline, but on lit paintings it locks onto the new folds and reads them as shift (5 of 10 views, p90 up to 23.6 px).
  For each strong render edge, the distance to the nearest strong painted edge (p90 1-2 px on every view) shows that no
  outline moved. Blur 3x3 first, or the render's grain counts as edges (`tools/wear_registration.py --edges`;
  `--min-edge` for the tile number on structured tiles).
- **A mesh shared by two versions is painted once.** Check vertex equality; then one set of lit paintings gives both
  versions their relief.
- **Check a regenerated map set against the shipped mesh before applying it.** A map set older than its mesh's last fit
  should be re-baked when the fit lands (every vertex within 0.003 mm and identical UVs showed the regenerated islands
  were the right ones).
- **Find a splotch by turning one layer off per run,** measured as band-passed luminance (3-30 mm) taken as a log ratio
  against the same render with every layer off, so the limb's own shading drops out; a plain std is all shading
  (`tools/mottle_index.py`). On a stocking it named the painted wear tone, not the knit grain.

**Prompt wording that worked** (wear and wrinkle paint-overs):
- "Stay exactly where they are, pixel for pixel", with `complexity=low`, for lit views of sleeves and cuffs (tile p90 from
  16-26 px to 10-14 px).
- "Add nothing that is not in the picture; no hands or props" (a side view came back with a hand at the hip).
- "Soft satin folds, not leather" for satin (legs came back with sharp, glossy creases).
- "Matte clay shading, no shiny reflections, no bright highlights" for any glossy material.
- Name each real feature by its flat tone: "the pocket welts are only the two darker gold strips".
- On a quilted or seamed piece, leave the source crop (image 2) out of the lit prompts and say "keep each stitched line
  where it is, curve for curve"; on faint side views add that the faint lines are the only lines. With the crop, the
  model redrew curved quilting as the crop's straight grid. Render code-drawn quilting stronger in the guide (normal
  strength 4, 6 on a side view) so the model sees it.
- "Keep every wave of the top seams and the sleeve's outline" (a sleeve from behind came back puffier and straightened).
- "The channels are puffed, not stitched" (stitched dashes appeared on puffed channels).
- For a revealing garment, ask for side views last and plan a mirror of the other side; the service refused one at
  moderation.
- Evidence: handbook 2026-12-09 "Brief: wrinkle paintings of side views and legs"; 2026-12-11 "Painted wear on a Larian
  coat from several views", "Painted wear on fully visible pieces", "Painted creases on a satin bodysuit, patent heels
  and stockings", "Painted wear trial on a quilted Marvelous Designer jacket", "Painted wear trial on the shorts, crop
  top, belt and boot shell", "Silk-smooth stockings", "Matte opaque tights".

## Review

As `texturing.md` §4, plus:
- Show a with-and-without sheet for painted wear beside the source's crop, and let the user judge whether it earns its
  place before painting the rest.
- A highlight on metal seen edge-on can look like a missing texel. Zoom before treating it as a fault.
- A change that only replaces one item's maps installs as a new build quickly; keep the previous maps and pak aside
  (`reference/game/<outfit>/`) so the user can go back.
