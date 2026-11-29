# Textures from the image model: swatches, painted wear, artwork, frayed edges

Stage 6 with the user's image model as the source of the look. The stage guide is still `texturing.md`: the bake, the
construction lines from the mesh, the encoding and the review are the same. This guide covers what changes when the
materials and the wear are painted from the source picture instead of taken from CC0 scans.

Used on one outfit so far: Mosh Pit (2026-11-29), which passed in game on four races ("this all looks great";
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

## 3. Artwork: badges, buttons, prints

One picture a piece: "the flat artwork of" that button, straight on, a perfect circle touching the frame's four sides,
flat light, plain grey outside. Laid on the piece by position, not by UV: its centre, its plane, up as world up within the
plane, and the picture's right as the workbench's +X (the workbench is mirror-handed, and renders and the game are
flipped). The art sits in a channel whose dye is white, as full colour in the BM.

A face attribute that numbers such parts can come back all 0 after a weld. Find each part by its centre from the build
report instead.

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

## Review

As `texturing.md` §4, plus:
- Show a with-and-without sheet for painted wear beside the source's crop, and let the user judge whether it earns its
  place before painting the rest.
- A highlight on metal seen edge-on can look like a missing texel. Zoom before treating it as a fault.
- A change that only replaces one item's maps installs as a new build quickly; keep the previous maps and pak aside
  (`reference/game/<outfit>/`) so the user can go back.
