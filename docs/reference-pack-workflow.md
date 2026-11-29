# Reference pack workflow: one source image in, a measured pack out

**Status: on trial since 2026-11-29. Not yet proven on an outfit.** If the trial succeeds, this replaces
`docs/outfit-reference-brief.md` (the brief handed to an outside image model). Until the user says so, the
brief stays as it is. Update this file as each step is tried: put what was learned under "Trial log" at the
end, with numbers, and correct the steps above it.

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
- The image returns as `data[].b64_json`; `usage` gives input and output tokens, split text and image.
- Prices, both models, per million tokens: text in $5, image in $8, image out $30. No official per-image
  table was read; work the cost of each call out from its `usage`.
- No setting keeps pixels outside an edit unchanged. Body drift must be measured, every time.

## Steps

Each step ends with something shown to the user. Steps 2, 4 and 7 wait for the user's word.

### 1. Intake
- Copy the source to `projects/<slug>/reference/source/` and strip its metadata.
- List every piece, and for each: seen in the source, partly seen, or not seen at all (must be invented).
- Agree the piece list and the items with the user (stage 1 of the outfit skill still applies).

### 2. Front view on our body
- Render the bare Body Type 1 body (HUM_F), rest pose, orthographic, front, at the model's output size.
  One view per image, for the most pixels per centimetre.
- Send the source and that render: dress this body, do not move or reshape it.
- Measure: register the result to our render; where skin shows, check the body has not drifted; trace each
  edge and read it in cm against the body.
- Gate: body drift and edge readings reported; the user approves the front. Nothing else is made before it.

### 3. Side and back, pinned to the front
- In the rest pose all views share heights. Mark the approved front's edges on the side and back body
  renders: waist, hems, strap ends, where each piece meets the side.
- The model paints between the marks. It invents only what the front can't show.
- Left and right come from the picture, not from a file name (skill rule).

### 4. The back is the user's choice
- What the front can't show is a design decision. Make two or three options for it and let the user pick.

### 5. Measure and correct
- Trace every edge in every view. Compare where views meet (front/side, side/back).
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

### 8. During modelling
- Render the model in the pack's views and print each edge's error in cm against the target curves.
  Gate at 5 mm (Claude's number, unconfirmed).

## Where things live

- `projects/<slug>/reference/source/`: the user's source image.
- `projects/<slug>/reference/pack/`: approved views, traces, edge table, targets JSON, audit sheet,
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

