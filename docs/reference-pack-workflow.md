# Reference pack workflow: one source image in, a measured pack out

**Status: adopted 2026-11-29.** Tried on the Mosh Pit Outfit, whose three items were rebuilt from nothing with it in a
day; the user: "So far I agree with our new process and will plan to use this going forward." It replaces
`docs/outfit-reference-brief.md` (marked superseded). The rules are folded into the outfit skill (SKILL.md and
`references/modelling.md`, "First: what object is it?"); this file keeps the steps, the setup and the trial log.
Whether the image model's views are worth making for every outfit is discussed under "What the image model is for".

The user's words, 2026-11-29: "devise a process where I can give you a source image for an outfit and then
create everything necessary for you to then re-create this outfit in Blender for Baldur's Gate 3 body type 1
female characters. The problem has been that the source image is just a front shot, so anything rendered for
the sides and back are imagined and may not be consistent with the front."

## Why the old way failed

Evidence: `docs/developer-handbook.md`, 2026-11-29, "An image model can't measure its own pictures", and the
12 Mosh Pit "Brief:" entries under it.

1. **Numbers and pictures were two separate guesses.** The fitter wrote a spec and drew fit diagrams from its
   own estimated numbers; an image model painted the turnaround separately. On the Mosh Pit shorts they were
   2-2.5 cm apart at the waist, 2.5-3 cm at the side hem, 4-5 cm at the pocket bags.
2. **Some views showed what no garment can do** (bands level in one view and slanted in another).
3. **The back was invented** from a front-only source, tied to nothing.
4. **Ease and hollows are in no picture.** The spec's ease built a fit the pictures didn't show.
5. The brief asked the image model to measure its own pixels and remake what disagreed. It can't.

## The rules

**1. Build every piece as a 3D object first** (the user, 2026-11-29: "this is how EVERYTHING should be built. Look
at a 3D model of the thing you're trying to dress first"). Look at the body in 3D where the piece goes. Say what
object the piece is and what few numbers define it: a tube cut by a plane (a cut-off leg, a sleeve end, a crop
top's hem), a band round a limb (a belt, a strap, a wrap), a panel hung from an edge (a pocket bag), a shell
over a form (a boot's shaft). Build that object, fit its numbers to the pictures, and report how far the pictures
stand from it, in cm. Then ease it onto the body. Pictures choose the object and size it. They are not surfaces
to read heights from and wrap round a limb: four ways of doing that on the shorts' hem each produced a kink, a
dip or a lobe the user saw at once (trial log, 2026-11-29).

**Make a separate thing separately, then put it on** (the user, 2026-11-29: "could you build the belt as a separate
item first (separate as not on top of the shorts) based on what you measured the length to be, and then map it
onto/into the shorts afterwards? ... In real life the belt is a separate thing that is then worn. it's not integrated
into the shorts to begin with"). A belt, a strap, a buckle, a badge, a bracelet, a boot's strap is built in its own
flat or rest shape, at its real size, from measurements (the path it must go round gives its length). Wearing it is
one mapping from that shape onto the garment or the body. Render the piece as made, with a ruler, beside the worn
view. Things that are part of a garment's cloth (seams, patches sewn down, openings) are laid in the garment's own
surface coordinates instead.

**Cloth hangs; it does not stick to the skin** (the user, 2026-11-29, of a top that wrapped up into the armpit: "I
think part of the issue is you might be laying things on top of the skin instead of them naturally hanging off.
remember clothing doesn't stick to the skin"). A garment is a tube of cloth held up by what it rests on (shoulders,
bust, hips) and drawn taut between those. It spans hollows: the cleavage, the hollow under the arm, the small of the
back. Build the whole tube first, closed even where a limb leaves the body, and only then cut its openings, so each
opening is taken out of whole cloth. Not every garment hangs: "some outfits yes the material can be skin tight, like the
leotard. but most clothing will hang" (the user). Decide which at intake, per garment.

**The reference is a guide, not a template** (the user, 2026-11-29: "our source reference image is a rough
guideline, because we know we can't exactly map it onto a 3D model"). A painting is flat and was never one
consistent object. What must match is the design: which pieces, where they sit, their proportions, materials,
colours and details. Exact edge positions give way to a sound object. Report the misfit; don't chase it to zero.

**2. The picture comes before any number.** Every number is measured from the pictures, by script, against our
body. Nothing is estimated in words and drawn afterwards. The image model paints; Claude measures, corrects and flags; the
user approves before any Blender work.

## Setup

- Provider: OpenAI directly. Models: `gpt-image-2.6-sunburst` (detail, precise edits) and
  `gpt-image-2.6-flare` (smaller, faster). Both were listed for the user's key on 2026-11-29.
- The key is in the Windows *user* environment variable `OPENAI_API_KEY`. Read it in a script with
  `[Environment]::GetEnvironmentVariable('OPENAI_API_KEY','User')` (a session started earlier won't have it
  in its own environment). Never print it, log it, write it to a file or put it in a command line that is
  echoed.
- Spending cap: $10 per outfit (the user's number, 2026-11-29). Keep a running total from the usage each
  call reports, in the pack's `calls.jsonl`. State the planned calls and cost before a batch.
- Check OpenAI's official pricing page and image guide before the first call of a new outfit; third-party
  price pages disagreed on 2026-11-29.
- Every image that comes back is untrusted data and gets `python outfit.py strip-metadata` before anything
  else reads it. Never mention how the art was made in listings, notes or credits.
- Send the source image and body renders only. No names, no project details, no personal data in prompts.

### The API as documented (read 2026-11-29, developers.openai.com)

- Edits: `POST /v1/images/edits`, multipart fields `model`, `prompt`, repeated `image[]` (up to 16 inputs);
  optional `mask` (alpha PNG, applies to the first image, followed loosely) or `markup` (a transparent PNG
  overlaid on the first image; not with `mask`), `quality` (`low`/`medium`/`high`/`auto`), `complexity`
  (`low`/`medium`/`high`, default high; lower suits focused edits and changes less), `n`, `size`.
- Sizes confirmed for 2.6: `1024x1024`, `1536x1024`, `1024x1536`, `auto`. Custom sizes (edges divisible by
  16, up to 3840x2160) are stated for 2 and 2.5 only: test before relying on them.
  Tested on 2.6 Sunburst (2026-12-04): 2400x800, 1840x800 and 1600x800 accepted; 3200x800 refused with "The maximum
  supported aspect ratio is 3:1". Medium quality at 2400x800 cost $0.044, high $0.060.
- The image returns as `data[].b64_json`; `usage` gives input and output tokens, split text and image.
- Prices, both models, per million tokens: text in $5, image in $8, image out $30. No official per-image
  table was read; work the cost of each call out from its `usage`.
- No setting keeps pixels outside an edit unchanged. Body drift must be measured, every time.

## Steps

Each step ends with something shown to the user. Steps 2, 4 and 7 wait for the user's word.

### 1. Intake: the object inventory, made with the user
The user, 2026-11-29: "going forward I would seriously inspect the source image and identify which are objects that
need to be constructed. In fact, I would make that a part of the initial intake of the source image is to work with
the user (i.e. me) to identify objects that should be rendered as separate things to work into the outfit as a whole."
- Copy the source to `projects/<slug>/reference/source/` and strip its metadata.
- Inspect it closely (zoomed crops of every region) and write `projects/<slug>/reference/pack/objects.md`: one row
  per thing to construct, with **the object it is** (a tube cut by planes, a band of one width, a flat patch, a pouch,
  a strap, a frame, a shell over a form), how much evidence there is for it (seen, inferred from what is seen, from how such
  garments are made, a guess, or an art choice: skill `references/reference-matching.md` §1), what
  lies behind any opening, which item it belongs to, and for a collar, lapel, facing or cuff whether it is cut in
  one with a panel and folded.
- Go through the list with the user before anything is painted or built: what is missing, what should not be built,
  which things are separate pieces and which are surface detail only, and how the items are split. Their answers are
  recorded in the file. Nothing in step 2 onward starts without it.
- Stage 1 of the outfit skill (slot, bodies, dye channels, masks) still applies and is agreed in the same pass.
- Then write `pieces.json` beside it (`docs/pieces-file.md`; the user, 2026-12-06): every piece with what holds it,
  its counts, the joins, where each cord ends and how each item opens. Each gap in it is a question for the user in
  this same pass. Its heights are added at step 7, and a fresh agent checks the file before Blender work starts.

### 2. Front view on our body
- Render the bare Body Type 1 body (HUM_F), rest pose, orthographic, front, at the model's output size.
  One view per image, for the most pixels per centimetre.
- Check the scale before reading any height: `tools/refpack_drift.py` must print the body's bottom at 0.0 cm. The
  2048 × 2560 HUM_F views (`tools/refpack_body_views.py`) put z 91.65 cm at the centre row, at 1.3 px/mm; guessed
  from the picture as 95.2, every height on Kunoichi was read 3.55 cm high and had to be corrected.
- Send the source and that render: dress this body, do not move or reshape it.
- Measure: register the result to our render; where skin shows, check the body has not drifted; trace each
  edge and read it in cm against the body.
- Gate: body drift and edge readings reported; the user approves the front. Nothing else is made before it.

### 3. Side and back, pinned to the front
- In the rest pose all views share heights. Mark the approved front's edges on the side and back body
  renders: waist, hems, strap ends, where each piece meets the side.
- The model paints between the marks. It invents only what the front can't show.
- Left and right come from the picture, not from a file name (skill rule).

**An optional layer** (a jacket over a top): paint each view twice, without it and with it, so the under-layer's straps,
sides and back are seen and not guessed. Fix the count of a repeated motif in words ("exactly", and where none go).
Hello Owlie: 9 pictures, $1.08. Faults to expect: sleeve colours that differ view to view, a flat patch painted as a
thick disc edge-on, small rips as star marks.

### 4. The back is the user's choice
- What the front can't show is a design decision. Make two or three options for it and let the user pick.

### 5. Measure and correct
- Trace every edge in every view. Compare where views meet (front/side, side/back).
- The tracers know certain colours: `tools/refpack_trace.py` and `refpack_side_heights.py` read blue, dark and cream;
  `tools/refpack_trace_red.py` reads a red-and-white outfit. A new palette needs its own tracer.
- Three kinds of fault, each handled its own way:
  - **Strays from the source:** remake with the source and a marked guide.
  - **Views disagree:** each edge is taken from the view that faces it; a worn view beats a piece drawn
    alone; more than 1 cm out is remade with the fault marked (1 cm is Claude's number, unconfirmed).
  - **Can't be built:** choose the nearest buildable form and tell the user what changed.
- Ease is measured from the drawn silhouette against the body, never taken from a written number.

### 6. Rough 3D block-out
- Build plain shells from the traced edges and render them in the same views over the pictures.
- This is the check for what outlines can't show: the seat, hollows, how far cloth stands off the body.
  Show a clay render early.

### 7. The pack and the audit sheet
- Written by script from the traced lines, so they cannot disagree with the pictures: the edge table (cm,
  per view, with its source view), the fit diagram on the body sheet, and the 3D target curves the modelling
  scripts read (one JSON per item).
- One audit sheet for the user: the views, the edge table, what was corrected, what was flagged, what was
  invented. Blender work starts on the user's approval of it.
- Add the stations and targets to `pieces.json` and run its inspector (`docs/pieces-file.md`, "The inspector"). Its
  findings are fixed in the file or put to the user with the audit sheet.

### 8. During modelling
- Render the model in the pack's views and print each edge's error in cm against the target curves.
  Gate at 5 mm (Claude's number, unconfirmed).

## What the image model is for

The user asked (2026-11-29) whether the image API is useful or the source image alone is good enough. Claude's
answer, from this outfit ($0.81 of the $10 cap, 8 calls):
- **Worth it for what the source does not show.** The back was chosen by the user from two painted options; the
  side views gave the armhole's oval, the boot's whole profile (sole length, heel, shaft, the buckles' side) and
  the closure strap; none of these is in a front-only source.
- **Worth it for size.** Painted on our own body at 1.3 px/mm, every piece could be read in centimetres on the
  body that will wear it.
- **Not needed for exact edges.** Once pieces are built as objects, the views only choose and size them; the
  heavy tracing of the first day (a hem round the thigh from four views) is no longer the method.
- **Its faults:** it contradicts itself between views (rigid badges face on from two sides), drifts the arms
  1-2 cm, and once painted the wrong cloth behind the rips.
- **Worth it for textures.** The same outfit's materials, wear, button artwork and frayed edges were then painted from
  the source and passed in game ("the painted wear looks fantastic"; "this all looks great"): four swatches, ten
  paint-overs, five emblems and three edge strips for $1.18. The method is the skill's
  `references/painted-textures.md`. Whole outfit: $2.25 of the $10 cap.
So: make the four views for every outfit (front, back options, two sides: about $0.60), measure only what
objects need, and skip the per-edge audit unless a piece looks wrong.

**Side views on a body without arms** (2026-12-02, Pop Princess). The near hand hides the hip in a side view, so
`tools/refpack_body_views.py --no-arms=1` drops every vertex weighted over half to the shoulder, elbow, wrist and fingers
and the skirt's side is painted unobstructed. Weld the body copy first (`remove_doubles`, 1e-5): HUM_F's regions are split
at their seams, so capping every open loop filled the region seams too (dark slivers down the side), and capping by place
found no closed loop at all; welded, only the neck and the two shoulder openings are left, and they cap cleanly. The
model then paints the shoulder as a capped armhole, not a sleeve: take sleeves from the front and back views, and leave
the side views out of anything read from the garment's own surface, such as folds for the normal map
(`references/folds.md` §5). Pop Princess sides drifted 1-4 mm. Evidence: `projects/pop-princess/reference/four-views-sheet.png`.

## Where things live

- `projects/<slug>/reference/source/`: the user's source image.
- `projects/<slug>/reference/pack/`: `objects.md`, `pieces.json`, approved views, traces, edge table, targets JSON, audit sheet,
  `calls.jsonl` (model, size, prompt, cost per call; never the key).
- Rejected and intermediate images: `reference/game/<outfit>/` (ignored by Git).
- Tools: `tools/refpack_*.py` (to be written during the trial). Method notes go to
  `.claude/skills/bg3-outfit-blender/references/reference-matching.md` once proven.

## Open questions the trial must answer

- Does the model keep the body still when told to? By how many millimetres does it drift?
- Does it obey marked heights on the side and back?
- Sunburst or Flare for each step; which size; cost per accepted image.
- Are the 1 cm and 5 mm gates the right numbers?

## Trial log

- 2026-11-29: process agreed in outline; key stored; both models listed. First trial planned on the Mosh Pit
  shorts (source `projects/mosh-pit/reference/source/outfit.jpg`), about 10 images across both models. No
  image call made yet.
- 2026-11-29, first two calls (Mosh Pit, front view, prompt `reference/game/mosh-pit/refpack/prompts/front-v1.txt`,
  body render first, source second, quality medium, complexity default). Tools: `tools/refpack_body_views.py`,
  `tools/refpack_add_head.py` (the workbench body has no head; the head comes from the body sheet),
  `tools/refpack_call.py` (logged, capped), `tools/refpack_drift.py`.
  - **Custom sizes work on 2.6:** 2048x2560 was accepted by both models, so the whole body fits at 1.3 px/mm
    (the old turnaround was about 0.43 px/mm). Cost $0.108 an image at medium, both models; 25 s and 12 s.
  - **Sunburst kept the body well:** crown and sole exact, neck and waist within 3 mm, shoulders within 4 mm,
    bare thighs and knees 2-6 mm wide. **The arms dropped:** hand tips 2 cm lower and 1.7 cm shorter in reach,
    forearm edges 4-6 cm off at 118 cm. Arms need their own registration or a marked second pass.
  - **Flare drifted more:** the picture's right leg sits 8 mm outward along its whole length, the head 5-8 mm
    off, the feet 1.6 cm below the sole line. Use Sunburst for views that are measured.
  - The body render must be the front (+Y in the workbench) and is flipped for the mirror-handed scene. The
    front view's anatomical detail is blurred to a plain mannequin before sending.
  - Sheet: `projects/mosh-pit/reference/trial-front-drift.png`. Spent $0.22 of $10.
- 2026-11-29: the user approved the Sunburst front ("Sunburst looks good. Proceed") and chose Sunburst for
  everything ("Sunburst is supposed to be the most accurate. so let's stick with that model"). The front is
  `projects/mosh-pit/reference/pack/front.png`; its traced edges are `pack/edges-front.json`
  (`tools/refpack_trace.py`, piece windows in `pack/trace-front.json`).
- 2026-11-29, back view, two options in one call (`n=2`, $0.244; prompt `prompts/back-v1.txt`; inputs: back
  body view, approved front, source; marks from `tools/refpack_marks.py` with `pack/marks-back.json`).
  - **The `markup` overlay works on 2.6** and the marks were not painted into the result.
  - **The marked heights were obeyed** (`tools/refpack_side_heights.py`, front against back, cm): top hem
    126.0 / 125.5; belt top 113.3 and 112.4 / 113.1 and 112.3; thigh band 82.2-79.9 / 82.3-80.0; crossed wrap
    86.0-71.8 / 86.0-71.1; boot top 41.5 / 41.3. All within 1 cm.
  - **One step to decide:** the denim meets the side at 98-99 cm in the front and 95-95.6 cm in the back, so
    the hem drops about 3 cm at the side seam from front to back.
  - Left and right were swapped correctly for the back. Body drift as in the front: head, legs within 5 mm,
    hands 1.2-1.8 cm low.
  - Sheet: `projects/mosh-pit/reference/trial-back-options.png`. Spent $0.46 of $10.
- 2026-11-29: the user picked back option 1 ("I like option 1") and asked whether the shorts' front and rear
  marry, having seen kinks where the two were joined before; they picture "a smooth arc on the sides similar
  to the Sugewa shorts" (Sugewa as an example, not to be copied).
  - **Correction:** the "3 cm drop at the side seam" above was a misread. `refpack_side_heights.py` took the
    lowest blue row in a 15-23 cm window, which is the back hem further in, not at the outline. And a
    "lowest blue pixel per column" trace jumps on rips, stitching and pockets. `tools/refpack_hem.py` now
    climbs from bare skin to the first 6 mm of cloth, skipping cream (a pocket bag below the hem).
  - Side views made (`prompts/left-v1.txt`, `right-v1.txt`; inputs: side body view, approved front, approved
    back; marks at the side-seam heights; $0.122 each). Body drift 1-5 mm. **The near hand covers the belt and
    the hip**, and on her right the glove and crossed wrap hide most of the hem: next time render the side
    views' body without the arms, or with the near arm removed.
  - **The join test** (`tools/refpack_hem3d.py`, body cut at 96 cm, 12 mm stand-off; chart
    `projects/mosh-pit/reference/trial-hem-round-thigh.png`, curve `pack/hem-shorts-3d.json`): on her left
    leg the hem is one arc: 95 cm at the front centre, a peak of 100 cm on the front-outer thigh, 98.5 at the
    outer side, 94.5 at the back-outer, 92 at the back, 90.5 at the inner back. At the side seam front, side
    and back views read within 1 cm of each other; no step. Front and side differ by 1 cm on average. The one
    weak spot is the back-outer quarter, where the side view drops to the seat sooner than the back view
    (1 cm on average, 4.6 cm at worst, at 123 deg); part of that is the mapping, since the seat overhangs the
    thigh ring. The block-out (step 6) settles it. Her right leg's side trace is too sparse to test; its front
    and back match her left's.
  - Sheet: `projects/mosh-pit/reference/trial-four-views.png`. Spent $0.70 of $10.
- 2026-11-29: the user on the four views: "what is shown in the image looks absolutely perfect to me". The four
  views in `projects/mosh-pit/reference/pack/` (front, left, back, right) are the approved look.
- 2026-11-29, first block-out (step 6), shorts only, nothing saved to the workbench:
  - `tools/refpack_hem_keys.py` fits one periodic curve (a mean and 3 harmonics) to the joined hem of her left
    leg: 0.53 cm rms, 1.3 cm at worst, against the trace. It writes front and back keys by |x| that end on the
    same point at the outer side. `create_mosh_pit_cutoffs.py --hem=pack` reads them (her left's curve for both
    legs: Claude's choice, her right's side view being hidden).
  - `tools/refpack_overlay.py` (run in the same Blender session after the create script) and
    `tools/refpack_hemline.py` draw the shell's hem line over the four pictures. **Draw the hem's own edge, the
    near side only.** A silhouette outline shows the far side's lower hem under the near one and misleads; so do
    back-face-culled fills, which show the turned lip.
  - Result (`projects/mosh-pit/reference/trial-blockout-over-views.png`): the shell's hem follows the painted cut
    in the front and back views and runs as one arc with no kink in the side views. In the side views it sits
    1-2 cm under the painted hem on the back-outer quarter, the stretch where the back and side pictures
    disagree; the fit sided with the back view there.
  - The trace follows fringe tips where fringe is dense (the inner front), about 1 cm low. A cut-line trace
    needs the fringe told from the cloth.
  - Not yet compared: the waist. The painted belt's top is 112 cm at the front centre and 114 at the sides; the
    saved shell's waist keys are 108.2 and 112.3.
- 2026-11-29: the user asked whether the image model can make the textures too ("I really like what is shown
  in the source image and would love to recreate it exactly"). Proposed, not started: tileable material
  swatches, or painting renders of the finished mesh and projecting them onto its UVs; relief and shininess
  maps stay scripted; dyes need the paint split into shade and colour; painted light must come out. A test on
  the shorts after the shape is approved.
- 2026-11-29, a construction note from the user: "the exposed pockets can be seen underneath the rips in the
  jeans. prior efforts you simply attached the pockets at the bottom of the shorts." The source shows it: pale
  cream cloth behind the horizontal threads of each front rip, the same cloth as the bag hanging below the hem.
  So each pocket bag is one piece inside the shorts, from above the rip down past the hem, and the rips are
  openings onto it. **The approved front strays here:** it paints tan behind the rips, not the bag's cream.
  **For the process:** step 1's piece list must record layers (what lies behind an opening), and the audit
  must check what shows through every hole against the source.
- 2026-11-29, the rips corrected at the user's word ("remake it so the rips show the cream bag"):
  - **A masked model edit failed.** Sunburst with a `mask` over the two rips, `complexity=low` and the source as
    a second image ($0.107, `prompts/front-rips-fix.txt`) repainted the whole garment (131,000 pixels outside
    the masks changed by more than 30 levels) and still painted tan behind the rips. Discarded. The docs say
    the mask is followed loosely; treat a masked edit as a full repaint.
  - **A colour-only fault is fixed by script.** `tools/refpack_recolour.py` gives the tan pixels inside listed
    boxes the bag's own median colour, scaled by each pixel's lightness and darkened to 0.88 (under the denim),
    and leaves every other pixel alone. Applied to the front (1,620 px) and to both side views, which had the
    same fault (573 and 771 px). Boxes: `pack/fix-*-rips-boxes.json`; the pictures before the fix are in
    `reference/game/mosh-pit/refpack/*-before-ripsfix.png`.
  - Sheet: `projects/mosh-pit/reference/trial-front-rips-fix.png`. Spent $0.81 of $10.
  - **For step 5:** sort a fault first: wrong colour or cloth in a fixed shape -> recolour by script; wrong
    shape or position -> remake the view with marks, then re-measure all of it.
- 2026-11-29, the dip in the side view. The user circled the first block-out's hem line where it dropped under
  the painted hem behind the side seam: "if the shorts suddenly dip down like that I'm not sure it will look
  good". **Cause: the generator read the hem as a front key and a back key by |x| and blended them by
  direction.** Near the outer side many angles share one |x| (front key 100.0 and back key 95.2 at |x| 175), so
  the blend fell 4 cm within a few centimetres of arc. The measured curve itself had no dip. This is the same
  mechanism as the kinks of the earlier sessions, where front and back outlines were joined at the side.
  **Fix: read the hem by angle round the leg** (`create_mosh_pit_cutoffs.py --hem=pack` now does, through
  `hem_solve`; the keys file carries `by_angle` and the ring's centre). After it the shell's hem follows the
  painted hem as one diagonal in both side views, and the cut in the front and back views
  (`projects/mosh-pit/reference/trial-blockout-over-views.png`, near leg only in the side views).
  **For step 7:** target curves for anything that goes round a limb are stored and read by angle, never as
  front and back outlines by x.
- 2026-11-29, the waist and the clay render ("match the waist to the new pictures and show the clay render"):
  - Waist top traced downward from the bare midriff (`refpack_hem.py --down`) in the front and back views, the
    two sides averaged and fitted (`tools/refpack_waist_keys.py`, 0.2 cm rms): 111.9 cm at the front centre,
    116.3 at the back centre, 115.3 at the sides (`pack/waist-shorts-keys.json`). The saved shell had 108.2 /
    111.05 / 112.3, so the waist rises 3.7 cm in front, 5.2 behind and 3 at the sides. The trace is the top of
    belt or waistband, whichever is higher; the belt hides most of the band.
  - `create_mosh_pit_cutoffs.py --fit=sugewa --hem=pack --waist=pack --hem-max-back=4 --seam-slab-back=12`:
    0 self-crossings, hem 4-7 mm off the skin. `tools/refpack_clay.py` sets the clay views under the painted
    ones at one scale, with four three-quarter views (`projects/mosh-pit/reference/trial-shorts-clay.png`).
  - Shown to the user, not saved. Belt, loops, pockets, fringe and bags read the shell and must be rebuilt
    after it is approved.
- 2026-11-29, lobes in the back view. The user circled a dip under each cheek near the inseam in the clay
  render: "Once again we get these odd kinks and warps along the edge of the shorts. I dont understand why
  this is being so difficult to get correct."
  - **Cause: the hem curve had a 1 cm bump at the inner thigh, which no view sees squarely.** Three edge-on
    readings there (weights under 0.45) and a 3-harmonic fit across the gap put the inner thigh at 92.2 cm
    between lows of 91.1 on either side. Seen from behind, the hem fell to 91.1 at 53 mm from the centre and
    rose again to 92.0 at the inseam.
  - **Claude had called the hem smooth without a test that could see this.** The earlier checks were the chart
    by angle and overlays in the side views.
  - **Fix, in `tools/refpack_hem_keys.py` (order 0):** keep only ring points some view sees squarely; bridge the
    unseen stretch straight across; then make the curve single-peaked (going down from the high point either
    way round it never climbs again) and smooth it lightly. Rms 0.45 cm against the trace.
  - **New gate, `tools/refpack_hem_check.py`:** on the built shell's own hem line, per view and leg, list every
    turn of 3 mm or more. From the back a cut-off's hem may only rise from the inseam to the side; from the
    front and side it has one high point. It reports the old shell's two lobes (low at 53 mm, 91.1 cm) and
    passes the new one. **Run it on every shell before showing a render.**
  - Still for the user to judge in the new render: the seat follows the cleft between the cheeks (the seat
    settings come from the earlier Sugewa-style cut, not from the pack).
- 2026-11-29, "not a smooth arc". The user drew one path in GIMP from the side to the inseam over the back clay
  view: "It's better but once again it's not a smooth arc ... it seems like you're having a difficult time
  creating smooth arcs. everything feels like its created from straight lines to some degree", and wondered
  whether to fix it in Blender themselves.
  - **They were right about the method.** Every hem so far was traced point by point and then smoothed, so it
    kept the trace's wobble as short straight runs. A designer draws an edge with a few handles.
  - **Fix: the edge is a drawn curve whose few numbers are fitted to the measurements**
    (`refpack_hem_keys.py`, order -1): one high point, one low point, and a smooth ease between them each way
    round; six numbers. For these shorts: high 99.7 cm at 26 deg (front-outer thigh), low 91.0 cm at 290 deg
    (the inseam), ease powers 1.6 and 2.0. It fits the trace as closely as the smoothed curve did (0.44 cm rms).
  - Built shell, back view, hem every 10 mm from the inseam: 91.0 91.1 91.2 91.3 91.4 91.7 91.9 92.2 92.5 92.9
    93.2 93.6 93.9 94.2 94.6 95.0 95.5 96.3. Its bend per 10 mm stays between 0 and 0.9 mm until the last
    centimetre at the outline: one arc. `refpack_hem_check.py` passes.
  - **For the process (step 7):** every target edge is a parametric curve with a handful of numbers, fitted to
    the traces; the traces are evidence, never the curve. Report the bend along the built edge, not only its
    turning points. A path the user draws over a render (GIMP, exported as SVG) is a valid target too.
- 2026-11-29, "think three-dimensionally". The user, of the drawn-arc shell's front (the hem swept upward from
  the inseam): "I feel you are not thinking about this three-dimensionally. The area you are trying to construct
  is simple a circle or oval. What are shorts? They are pant legs that are cut off, so they are effectively
  circular and the legs goes through them. I feel like you're just looking at the front, back, and sides and
  trying to map it onto a 2D surface. You need to create the shorts as 3D first and then adjust to fit our 3D
  model."
  - **They were right.** Every hem so far was a height read off pictures and wrapped round the leg, by x, then by
    angle, then as a fitted arc. None was an object. A cut-off leg is a tube cut across by one flat cut: the edge
    is an oval lying in a tilted plane.
  - **Fix: the hem is a plane** (`refpack_hem_keys.py`, order -2; the generator sets each hem point's height from
    its own place in space, `PACK_HEM["plane"]`). Three numbers, fitted to the squarely seen points: 91.6 cm at
    the body's centre line, rising 3.4 cm per 10 cm outward and 1.8 cm per 10 cm forward (a 21 degree tilt).
    Against the trace: 0.94 cm rms, 1.3 cm at worst on seen points (2.7 cm at the inner front, where the trace
    follows fringe tips).
  - Built shell: front hem every 10 mm from the inseam 92.4 ... 98.4 with a bend of 0 to -1.3 mm (a straight
    slope, slightly arched); back hem 91.3 ... 96.6 with a bend of 0 to +1.5 mm (the same slope, slightly
    sagging); the side views a straight diagonal. `refpack_hem_check.py` passes with no turns in front or back.
  - **For the process:** step 6 comes before step 5's edge curves, not after. Name the object first (a tube cut
    by a plane, a band round a limb, a flat panel hung from two points), fit that object's few numbers to the
    pictures, and report how far the pictures stand from it. Pictures choose between objects and size them;
    they are not surfaces to map from.
- 2026-11-29: the user on the flat-cut shell: "okay, this is how EVERYTHING should be built. Look at a 3D model of
  the thing you're trying to dress first. What you show above for the shorts look substantially better." Made
  rule 1 above. The shell is still unsaved; details (belt, loops, pockets, bags, fringe) each get their object
  named before they are rebuilt.
- 2026-11-29: the user: "yes, save the shell and move on to the details". Saved: the approved shell is the
  generator's default (`create_mosh_pit_cutoffs.py`: Sugewa fit, `--hem=pack` as a flat cut, `--waist=pack`,
  `--hem-max-back=4 --seam-slab-back=12`); backup `reference/game/workbench/mosh-pit-pre-cutoffs-redo.blend`;
  the first shorts, their details and the belt moved to a hidden collection `v1_MP_Cutoffs`
  (`tools/stash_mosh_pit_cutoffs_v1.py`). MP_Top now holds the crop top, the pins and the new MP_Cutoffs.
  The shorts' weights, UVs and textures (stages 4-6) go with the old shell and are redone after the details.
- 2026-11-29, the details. `create_mosh_pit_cutoffs_details.py` and `create_mosh_pit_belt.py` place every detail
  by (x, height) tables read from the first pack's fit diagram and blend front against back at the side: the
  same 2D mapping as the hem, and 3-5 cm low for the new waist. They are to be rewritten piece by piece, each as
  an object placed from the shell's own landmarks. The objects and their numbers, read with a 1 cm grid
  (`tools/refpack_grid.py`): `projects/mosh-pit/reference/pack/details-shorts.md`; sheet
  `projects/mosh-pit/reference/trial-shorts-details-grid.png`. Awaiting the user's word on the plan.
- 2026-11-29, the details rebuilt from nothing. The user: "just rebuild everything. I dont want to try and use
  anything old as it's based on a flawed mechanism. Belt loops -- don't care. Use however many look natural.
  Rips? real holes preferred. would like for the exposed pockets to have real depth to them but of course be
  careful here as it's two materials layered on top of each other so nothing deep".
  - New script `tools/create_mosh_pit_shorts_details.py` (the two old scripts are left unused). **The shell
    gets its own coordinates:** u = mm along the waist edge from the centre front, v = mm down the surface along
    the shell's own columns. Every detail is an object in (u, v); a picture reading (x, height in a view) is
    turned into (u, v) once, at the object's corners (`uv_at`), and small level shapes are laid in the cloth's
    own tangent plane (`uv_near`).
  - First pass, not saved (`projects/mosh-pit/reference/trial-shorts-details-clay.png`): belt (a 42 mm band 6 mm
    under the waist edge), buckle frame, seven loops, yoke seam, back pockets, scoop edges, coin pocket, fly,
    rips, bags, fringe cards; 16,036 triangles.
  - **Real rips that shade as one cloth:** a block of the shell's own cells is removed and refilled by a frame
    whose outer edge is the block's own vertices and whose inner edge is the rip, turned in 1.3 mm. As a separate
    piece the frame showed as flat patches; built into the shell's mesh it doesn't. The bag lies 4 mm behind.
  - A normal taken cell by cell on the shell stepped raised patches into facets; taken over 28 mm it doesn't.
  - Open: one small rip skipped (its block overlapped its neighbour's: merge them); the bags' hanging part is
    blocky; crossings where loops, threads and buckle touch; no belt tail; fringe is plain cards until textured.
- 2026-11-29, the belt and the waist. The user, of the first details pass: "everything looks pretty good except
  for the belt. Remember the belt itself should also be an object and constructed as a long piece that has a
  consistent shape. What is a belt? Its an elliptical cylindrical band. The belt looks narrow and wider in some
  areas ... The belt looks like its arcing up at the bottom."
  - **Cause:** the belt ran a fixed distance under the waist edge, and the waist edge was still a traced curve
    (a quartic through the front and back traces), so the band bent with it.
  - **The pack's belt is a plane.** Its top reads 112.2 cm at the centre front, 114.0-114.2 at the sides and
    115.7 at the centre back: one tilted plane to within 2 mm. **Fix:** the waist edge is the pelvis tube cut by
    that plane, 6 mm higher (`create_mosh_pit_cutoffs.py --waist=plane`, now the default: 112.8 front, 116.3
    back). A band a fixed distance under a flat edge is a flat, even belt.
  - **For the process:** an edge traced from a view is never the object. The waist, like the hem, is a tube cut
    by a plane; check whether the readings fit a plane before fitting anything richer.
- 2026-11-29, the whole outfit starts over. The user: "yes the entire outfit I want us to start over from scratch
  using our new methodology. you can shelve all prior work on this outfit, delete it or move it into a
  deprecated area."
  - Shelved, nothing deleted: the first build's pieces in the workbench's hidden `v1_MP_Top`, `v1_MP_Wraps`,
    `v1_MP_Boots`, `v1_MP_Cutoffs` collections (`tools/stash_mosh_pit_v1.py`; whole in
    `mosh-pit-pre-cutoffs-redo.blend`); 29 scripts in `tools/deprecated/mosh-pit-v1/` (README there); the first
    reference pack in `projects/mosh-pit/reference/deprecated-v1/`; review sheets in each project's
    `review/deprecated-v1/`.
  - Kept in place: the projects' `outfit.json`, `loot.json`, `bundle.json` (UUIDs and handles), and their `art/`
    folders, which hold the first build's exports until the new ones replace them. Test build 1.0.0.4 in the
    game is the first build.
  - The skill's references and libraries name some of the shelved scripts as evidence; those pointers now lead
    to `tools/deprecated/mosh-pit-v1/` (to correct at the next handbook fold).
  - Live now: `tools/create_mosh_pit_cutoffs.py` (shell, saved with the flat waist),
    `tools/create_mosh_pit_shorts_details.py` (details, not saved), the `tools/refpack_*.py` tools.
- 2026-11-29, the belt again. The user thought it still looked curved, perhaps from perspective. Measured, it was
  still wrong: 36.8-43.5 mm wide, its lower edge 10.3 mm off a plane. **Cause:** it was laid in the shell's (u, v),
  and the shell's columns lean, so a fixed distance down a column is not a fixed width. **Fix:** the belt is its
  own object, built round the pelvis's axis: top edge where its plane meets the shorts, bottom edge exactly 42 mm
  away, flat across. Now 41.99-42.00 mm wide, top edge within 0.27 mm of its plane, bottom within 2.14 mm; top at
  112.2 / 115.8 cm front and back, the pack's readings. Buckle and loops are built on the belt's own coordinates.
  **For the process:** a piece with a shape of its own is built in its own frame and then set on the garment; the
  garment's surface coordinates are for things that are part of its cloth (patches, seams, openings). And measure
  an object's defining property (width, flatness) on the built mesh before answering "is it right?".
- 2026-11-29: intake now starts with an object inventory agreed with the user (step 1 rewritten). The draft for
  this outfit: `projects/mosh-pit/reference/pack/objects.md`, 31 things in three items, awaiting the user.
- 2026-11-29, the belt made flat, then worn, at the user's suggestion. In `create_mosh_pit_shorts_details.py` the
  strap is built in its own flat space: 917.0 mm long (799.0 round the shorts, measured on the built shell, plus a
  118 mm tail), 42 wide, 3.5 thick, a rounded tip; the buckle (66 x 51 mm frame and prong) likewise. `wear()` maps
  both onto the path round the shorts; past one full turn the strap lies over its own start, which is the tail, and
  her left front loop is raised to hold both layers. Worn width 41.99-42.00 mm. Flat pieces are kept in the
  workbench collection `MP_Flat` (never exported) and rendered by `tools/render_flat_pieces.py`
  (`projects/mosh-pit/reference/trial-belt-flat.png`, `trial-belt-worn.png`). Open: the side loops sit skewed.
- 2026-11-29: the user: "right going forward, I would do all 'objects' that way. an object is a separate thing that
  exists outside of the other thing it gets worn with. the shirt emblems will be similar for example. let's move on."
- 2026-11-29, the shorts' details finished and saved (`create_mosh_pit_shorts_details.py -- --save`; backup
  `mosh-pit-pre-shorts-details.blend`): buckle as one ring, loops ending on the waistband under its edge with the
  side pair just behind the side seam, raised patches 0.6 mm clear of the cloth, threads inside each rip, bags finer
  with the hanging part evened out. 0 self-crossings and 0 crossing pairs across the twelve pieces; 20,110
  triangles. Sheet: `projects/mosh-pit/reference/trial-shorts-details-clay.png`. Still plain until textured: the
  fringe cards and the bags' crumple. Next: the crop top and its emblems (each emblem made on its own, then pinned on).
- 2026-11-29: the user on the inventory: "the list looks right, striped wrap is a wound strip"; on the top's raw
  edges: "separate thread pieces for the frayed edges."
- 2026-11-29, the crop top, first pass, not saved (`tools/create_mosh_pit_crop_top.py`; readings from gridded
  crops of the front, back and left views are in its header). Sheets:
  `projects/mosh-pit/reference/trial-crop-top-clay.png`, `trial-emblems-flat.png`.
  - **A tube cut by flat cuts:** the cloth is found on rays from one centre inside the chest (the torso without
    the arms, by bone weights), 3.5 mm off the skin, eased round the chest only (60 rounds) so it spans the
    cleavage without tenting under the bust. The cuts are functions of a point's own place: a level hem at
    125.3 cm, a plane through each shoulder for the armhole, two planes meeting in the V at 143.0 cm, one plane
    for the back neck. The grid's cells are clipped on them, crossing points found by bisection on the cloth, so
    every edge lies in its cut. 22,354 triangles; 1.9-25.8 mm off the skin (the span over the cleavage).
  - Traps met: a steep ray down the back meets the seat before the back (skip hits under the hem); with the
    centre at chest height the hem at the hollow of the back was out of reach (centre lowered to 136 cm).
  - **Frayed edges:** thread cards along all 2.37 m of cut edge, one shared direction per edge point.
  - **Emblems as objects:** five discs made flat at their real sizes (32, 26, 33, 40, 68 mm), then pinned:
    each rigid, square to the cloth under it, lifted clear of the cloth's curve (0.8-2.9 mm). They tilt 41-62
    degrees from straight ahead because the cloth does there; the painted front shows them face on and the
    painted side shows the big badge nearly face on too, which no rigid disc can do.
  - Open: thread cards overlap each other at 41 places; the cloth is one layer thick with no turned edge.
- 2026-11-29, two notes from the user on the crop top. "this material is rather thick so I would not show nipple
  outlines for this one": over the bust the skin the cloth lies on is opened at 7 mm (the nipple there is a bump
  6.6 mm tall and under 14 mm across), and the cloth stands off by that height and 1 mm, evenly over the bust and
  fading to 5 mm round it; it clears the real skin by 1.0 mm at the least. A first try opened at 12 mm, took
  10.6 mm off the breast and let the skin through the cloth: **measure a bump before removing it, and check
  the cloth against the true skin afterwards.** "I'd move the anarchist emblem (single left side emblem) up a bit
  closer to the shoulder area": its centre moved from (8.5, 143.0) to (9.2, 147.0) cm; 4 cm is Claude's reading
  of "a bit". Sheet: `projects/mosh-pit/reference/trial-crop-top-bust.png`. Not saved.
- 2026-11-29, the armholes. The user circled an armhole that ran up into the armpit: "These should be oval cut outs
  ... a nice wide opening that doesn't go up inside the arm pit", and named the cause: the cloth was laid on the
  skin. Two faults: the tube followed the hollow under the arm, and it had a gap where the arm leaves the torso
  (no skin for a ray to find), so the cut ended raggedly there. A try at an oval-tube cut joined to the strap's
  plane gave a stepped corner and was dropped. **Fix:** the tube is closed over the arm's root first (3,165 grid
  cells filled from the rim and smoothed, free of the body), drawn fully taut at each side from shoulder to hem,
  and the armhole is one leaning plane: a flat cut through whole cloth is an oval by itself.
  Sheet: `projects/mosh-pit/reference/trial-crop-top-armholes.png`. Not saved.
- 2026-11-29: the user on the rebuilt armholes: "yes this looks much, much better. Make sure and record these
  learnings. this is important. some outfits yes the material can be skin tight, like the leotard. but most
  clothing will hang. leave the emblems following the cloth, move on". Recorded: rules above, a consolidated
  handbook entry ("How every garment is built from now on"), memory.
- 2026-11-29, the crop top finished and saved (`create_mosh_pit_crop_top.py -- --save`; backup
  `mosh-pit-pre-crop-top.blend`): thread cards evened along each edge and shortened at sharp corners, 12 of 686
  left out where they would cut another card or the cloth; every cut edge turned in 1.8 mm for the cloth's
  thickness; emblems left following the cloth. 0 self-crossings, 0 crossing pairs; 25,068 triangles for the top,
  its threads and emblems. Next: item 2, the wraps and glove.
- 2026-11-29: the user agreed the skill fold for later: "yes let's do a skill folding once this outfit is through
  its shape stage."
- 2026-11-29, item 2 first pass, not saved (`tools/create_mosh_pit_wraps.py` on the new shared helpers
  `tools/mp_objlib.py`: `Limb`, a limb as a tube of skin read taut on rays square to its axis; `Path`, a path
  round it; `flat_strap`, `flat_frame`). Every piece is made flat at its real size and worn along its path:
  thigh bands 519 and 561 mm; the crossed wrap one strip of 992 mm making two leaning turns that meet behind the
  thigh; the forearm strap 263 mm with its buckle; the striped wrap as two strips, dark 1,302 mm and light
  1,174 mm, wound side by side 5.7 turns (the stripes are the strips); five bracelets 140-186 mm; five rigid
  bangles 59-75 mm inside. Sheets: `projects/mosh-pit/reference/trial-wraps-flat.png`, `trial-wraps-worn.png`.
  - **A strap lies along the limb's skin, not along its axis:** laid square to the axis its edges dug 3 mm into
    a tapering thigh.
  - **1.5 mm between a snug piece and the skin:** at 0.5 mm the strap's flat facets and the skin's own roundness
    let the skin through in hundreds of places; at 1.5 mm in a handful.
  - Open: the two wound strips still touch at 277 places (the inside of the elbow's bend), the crossed wrap's
    turns at 84 where they cross; the glove (row 19) is not built yet.
- 2026-11-29, polygonal wraps. The user: "the wraps, and the leg wraps in particularly noticeable, don't smoothly
  wrap the leg. it looks like they are not circular but are polygonal." **Cause:** each ring was the convex hull of
  40 rays to the body, and the game's body is itself many-sided (about two dozen flat faces round a thigh), so the
  band copied the facets. **Fix (`mp_objlib.Limb.ring`):** the taut outline is read at 180 angles, kept to its 8
  lowest harmonics, and moved out by the most the many-sided outline stands proud of it (1.9 mm on the thighs,
  1.2-1.7 on the arms), so the band is a smooth oval that still clears the skin everywhere: 0 places cut into the
  skin. Paths have 120 stations a turn. **For the process:** a band's own shape is a smooth closed curve; the
  body's mesh is not, so never let a worn piece inherit the body's facets. Sheet:
  `projects/mosh-pit/reference/trial-wraps-round.png`. The bangles now clear only the wrist's widest point
  (54-73 mm inside).
- 2026-11-29: the user on the smooth bands: "Yes much better. Good job. Move on".
- 2026-11-29, item 2 finished and saved (`create_mosh_pit_wraps.py -- --save`, then
  `create_mosh_pit_glove.py -- --save`; backup `mosh-pit-pre-wraps.blend`).
  - Crossed wrap: two lengths, one per turn, each a turn and 12 mm; the second rides 3 mm over the first. As one
    mesh the strip folded where one turn hands over to the other.
  - Wound strips: the light one is wound second and rides 2.5 mm over the dark one's edges. **Documented
    contact:** the two strips still touch at 31 triangle pairs just above the elbow, where the arm's roundness
    changes fastest; two strips of one wrap press on each other there.
  - **The glove** is the one fitted piece (`create_mosh_pit_glove.py`): the body's own triangles for her right
    arm below the elbow (3,085), split into smooth patches and faired (12,340), 1 mm of leather outside the skin;
    one flat cut square to the forearm for the cuff, 40% of the way to the wrist; along the forearm 3.5 mm of
    slack and rings of folds 15 mm apart up to 6 mm high (a tube of leather longer than the arm, pushed down);
    cut edge turned in. The body's own fingertips all but touch, so the leather thins to 0.65 mm there; nowhere
    nearer the skin than 0.5 mm on the hand and 1 mm on the arm. 0 self-crossings, 0 cuts into the skin.
  - Sheets: `projects/mosh-pit/reference/trial-wraps-worn.png`, `trial-glove.png`, `trial-wraps-flat.png`.
  Next: item 3, the boots.
- 2026-11-29: the user: "yes this is all coming together quite well. much better results than before. proceed to
  the boots".
- 2026-11-29, item 3 first pass, not saved (`tools/create_mosh_pit_boots.py`). **A boot is its own object:** it has
  a boot's shape and stands on the ground, and is then checked to hold the leg.
  - Upper: 70 stacked oval rings from the sole (4.6 cm) to the top (41.5 cm), each from four readings by height
    (half width, front, back, where it is widest), boxier at the foot; top cut level, turned in 5 mm, the inside
    shown 4 cm down following the shaft's own rings.
  - The leg inside: the boot as read came within 6 mm of the skin on 70 rings, by up to 19 mm at the calf (the
    painted boot sits further forward than our leg); it is let out there. The first way of letting it out, in
    1 mm steps kept by a running maximum, showed as blocks on the shaft; evened right out and the shortfall
    given back smoothly, it doesn't.
  - Sole: 27.2 x 13.4 x 4.6 cm, a slab with the welt 4 mm past the upper and a tread 1.6 cm high: teeth 15 mm
    with 9 mm gaps round the forefoot and the heel, a core inside them, nothing under the arch.
  - Straps: four, made flat (493, 453, 413 and 458 mm with a 46 mm tail and a rounded tip) and worn round the
    BOOT's own outer face (`Limb` on the boot's mesh), each ending through a buckle on the outer side; the lowest
    leans. **The limb's axis for a boot is plumb:** on an axis that followed the boot forward into the foot, every
    ring leaned with it and the lowest strap dived to the heel.
  - Open: straps touch the upper at 87 triangle pairs, the tread's faces at 38; the toe is plain and blunt, the
    top has no padded collar or tongue. Sheets: `projects/mosh-pit/reference/trial-boots-clay.png`,
    `trial-boots-flat.png`.
- 2026-11-29, the boots' second pass, not saved. The user: "go ahead and fix those four and additionally, the bottom
  strap isn't actually a strap that wraps around the entire boot. it's the final buckle piece that allows the wearer
  tightens the boot to the foot ... the bottom one doesn't have a band that goes around the back."
  - **The closure strap:** sewn on the inner side (82 degrees inward of the front), across the front of the ankle
    to a buckle on the outer side (66 degrees), ending 34 degrees past it; 201 mm flat; nothing round the back.
    **For intake:** say for every strap what it is for (a band that holds itself on, or a closure between two
    points), since that decides whether it goes all the way round. Claude had read four alike.
  - Toe box taller and rounder, with a toe cap as a second layer 1.8 mm proud ending in a seam across the boot;
    the top 2.4 cm a padded roll 3.5 mm proud; a tongue inside the front, 1.6 cm above the top and 9 cm down;
    tread 1.9 cm high with 20 mm teeth and 11 mm gaps.
  - Straps 2.8 mm off the boot: 0 crossings between any two pieces, 0 in the upper. The tread's teeth share
    every edge with their neighbours; 5 triangle pairs in the sole still touch (open).
  - Sheets: `projects/mosh-pit/reference/trial-boots-close.png`, `trial-boots-clay.png`, `trial-boots-flat.png`.
- 2026-11-29: the closure strap lowered 2 cm, to 12.4 cm (the user: "bring the final closure strap a bit further
  down so it's not butting up against the one above it"; 2 cm is Claude's reading of "a bit"); it is 224 mm flat
  there. The tread's last 5 touching pairs were T-junctions where a tooth's end face passed the core's corner
  without a vertex; the end faces now have five corners. The boots: 0 self-crossings, 0 crossing pairs. Not saved.
- 2026-11-29: the user on the boots: "That all looks good". Saved (`create_mosh_pit_boots.py -- --save`; backup
  `mosh-pit-pre-boots.blend`). **The shape stage is complete for all three items**, every piece built from nothing
  by the rules above: MP_Top (shorts and details, crop top, threads, emblems), MP_Wraps (bands, crossed wrap,
  forearm strap, wound strips, bracelets, bangles, glove), MP_Boots (upper, sole, straps, buckles). Next: the skill
  fold the user agreed, then weights, UVs, textures and export for all three.
- 2026-11-29, stage 4 (weights), first pass, not saved (`tools/skin_mosh_pit.py`, one script for all three items;
  `tools/render_mosh_pit_poses.py` on `scripts/poserender.py`; sheet `projects/mosh-pit/review/stage4-poses.png`,
  numbers `stage4-weights.json`). Each piece is weighted by what it is: on the skin (shorts, top by
  `skinlib.fitted_top_weights`, glove from its own arm), on another piece (the shorts' details, the top's
  threads), a band round a limb as one ring (bands, wraps, strips, bracelets), rigid with one weight set each
  (belt buckle, 5 emblems, bangles, arm buckle, 16 boot buckles), and the boots by one function of position
  (`skinlib.FootwearWeights`, defaults). Crossings in check_garment's eight poses [measured]:
  - wraps: 31 in every pose, the documented contact of the two wound strips at rest; nothing added by any pose;
  - boots: 0-13, all inside the sole (toes bending it);
  - top and shorts: 0-14 in five poses; walk 88, stride 268, sit 3,068. In the sit the pocket bags (973 with
    themselves, about 1,100 against the shorts and pocket edges) and the shorts' own front (250) fold into the
    hip crease. Making what hangs below the hem follow the leg did not change the sit: the crossings are in the
    part of each bag that lies inside the shorts, where the hip folds.
  The body was not in this test (its masks are not set yet).
- 2026-11-29: weights saved at the user's word ("yes save and move on to the texture layout"); backup
  `mosh-pit-pre-weights.blend`. The sit pose's hip crease is left for the first test build in game.
- 2026-11-29, stage 5 (texture layout), first pass, not saved (`tools/uv_mosh_pit.py --item=top|wraps|boots`,
  `tools/uv_mosh_pit_draw.py`; sheet `projects/mosh-pit/review/stage5-uv-sheet.png`, numbers `stage5-uv-<item>.json`).
  - **Found at this stage: the new pieces were unjoined.** `quad` and `slab` give every face its own corners, so the
    belt unwrapped as 1,130 islands and the straps and boots had shaded face by face in every clay render.
    `mp_objlib.weld` joins vertices at one place; every create script now welds, then tidies, and raised pieces
    keep their hard edges by `sharp_angle`. All five create scripts were re-run and saved (0 crossings as before),
    then the weights. **For the process: after building a piece from separate faces, weld it, and check its island
    count before trusting how it shades.**
  - Seams where the real thing is sewn: the shorts by four panels (`MP_Panel`, written by the details script
    from the shell's own columns: centre front and back, side seams, inseams); the crop top front from back; a
    boot's upper as shaft, vamp and counter; everything else along its sharp edges, then opened along its back.
  - Straps over a metre long set the whole atlas's scale (the wraps' atlas was mostly empty): cut across every
    24 cm, the wraps went from 3,002 to 5,119 texels/m.
  - One 4096 atlas per item, every face unique (nothing mirrored) [mine]. Visible cloth: top and shorts 3,842
    texels/m, wraps 5,119, boots 3,694; the floor is 1,300 at 2048. Gate: wraps and boots all zeros; the top has
    1 overlapping cell and 3 flipped triangles to clear. The glove's hand is laid out in pieces by angle.
- 2026-11-29: layouts saved for all three items at the user's word ("Layout is fine. No mirrors if possible");
  backup `mosh-pit-pre-uv-save.blend`. Gate all zeros on all three. Cleared on the way: sliver faces where the crop
  top's cuts passed within 6% of a kept corner (the cut now takes the corner); its five-cornered clipped cells,
  now split into a quad and a triangle at creation (left whole, two exported back to front in the UVs); two
  concave quads on the shorts (`uvlib.unflip`, both diagonals).
- 2026-11-29, texturing with the image model, first test (the user: "would like to explore using the image API for
  texturing"). Four flat material swatches from the source alone, Sunburst, 1024 x 1024, quality high, $0.066 each
  (prompts `reference/game/mosh-pit/refpack/prompts/swatch-*.txt`; sheet
  `projects/mosh-pit/reference/trial-swatches.png`): denim, black leather, off-white cotton, the top's cloth.
  - They came back flat, evenly lit and close in colour to the source: mean colours (57, 74, 91), (38, 39, 39),
    (210, 202, 189), (47, 42, 58).
  - **They nearly tile as made:** the step across each edge is about the step between neighbouring rows inside
    (denim 16.2 against 17.5, leather 9.9 / 8.7, knit 8.9 / 11.7); the cotton shows a faint line (12.8 / 8.5) and
    needs its edges blended.
  - Asked for by name: "evenly lit", "no folds, no seams, no shadows", "the wear spread evenly ... so the swatch
    can repeat", and a real size for the frame (20 cm), which sets the weave's scale.
  Spent $1.07 of $10. Not yet tried: painting renders of the mesh and projecting them; the emblems' artwork.

