# Replicating an outfit from a reference image

Use this when the user gives an image (a T-pose sheet, a turnaround or a product photo) and wants the
outfit reproduced as closely as possible. In this repo the reference image is the spec: the user judges
the result against it, and a garment built to loosely described numbers has failed in game before. The
Dorothy boots were "clown shoes" on a thin sole, then rebuilt to a product photo. This file records the
method that worked there.

**Since 2026-11-29 a new outfit starts from `docs/reference-pack-workflow.md`**: an object inventory agreed with
the user, the outfit painted on our own body by an image model (front first; the back as options for the user to
pick; then the sides), the views measured against the body, and every piece built object-first
(`modelling.md`, "First: what object is it?"). The reference is a guide, not a template: the design must match,
exact edge positions give way to a sound object. What follows here is the older method for a photo or a drawn
sheet; its tools for scale, cameras and comparison still hold, its habit of reading an edge's height from a view
and wrapping it round the body does not.

Two traps met with an image model: it cannot measure its own pictures, so every number is measured from them by
script (`tools/refpack_*.py`); and a masked edit repaints the whole picture, so a fault that is only a colour is
fixed by script (`tools/refpack_recolour.py`) and a fault of shape by remaking the view.

It slots into stages 1 and 3 of SKILL.md. The body still decides the size and the image decides the
proportions; see "Scale" below.

## Tools

All are in `scripts/`. `photo_match.py` runs in the system `python` and needs numpy, Pillow and
opencv-python (`python -m pip install numpy pillow opencv-python` if `import cv2` fails). The other two
run in Blender through `tools\bin\blender.cmd`.

| Script | Does |
|---|---|
| `photo_match.py grid` | The image or a crop with a labelled pixel grid, for reading positions |
| `photo_match.py solve` | Solves the photo's camera from model/photo landmark pairs; prints the RMS and each landmark's residual |
| `render_from_camera.py` | Renders chosen meshes from that camera, flat colours, transparent background |
| `photo_match.py overlay` / `side` | The render's silhouette over the photo; photo and render side by side |
| `photo_match.py sample` | Median sRGB and linear colour of patches at named pixels: palette swatches, lit patches of a part (stage 6 colour targets) |
| `compare_sheet.py` | A labelled sheet of reference crops beside review-render crops, row by row, from a JSON layout (any review gate) |
| `landmarks_from_empties.py` | Model landmarks from empties named `LM <name>`, for hand-modelled meshes |

Generated garments write their own landmarks instead: `create_dorothy_boots.py -- --landmarks=<json>`.

A drawn turnaround sheet has no camera to solve: its views disagree with each other, and its
proportions aren't a real body's. Scale its front view by two body landmarks instead (crotch and knee
for the legs), and compare with an orthographic front render. `tools/compare_dorothy_turnaround.py`
does this. It shows the sheet, the model's outline over the sheet, and front renders of the new and old
pieces, with the sheet's landmark heights drawn across all of them. Compare positions against each leg's
own centre, not the image's: the Dorothy sheet stands with its legs 1.7 cm wider apart than HUM_F.
Read sizes and angles from the photo too, where it shows the same part. On Dorothy the photo settled
what the sheet's views disagreed on (the bows' angle and loops, 2026-11-18).

**Reading a drawn sheet.** These came from the Aerobics turnaround
(`projects/aerobics/review/stage1-plan.md`, "Measured from the sheet"):
- **Read cut lines from pixel colours, not by eye.** Per-row runs of each garment colour, and of
  foreground against the white, gave the cut lines to about 1 px (5 mm); eye-read 25 px grids gave
  1–3 cm errors. Check shapes as well as positions: the measured seat coverage was much narrower than
  the eye-read plan said.
- **Scale each region by two landmarks of its own**, then check against a third (natural waist and crotch
  for a torso; the strap tops then landed on HUM_F's shoulder top within 1 cm). A drawn sheet can't be
  scaled as a whole: that one's legs are longer than HUM_F's.
- **Each part, and each close-up, has its own scale.** The Sock Hop sheet's torso is 5.83 mm a pixel by its belt
  and bust, its skirt 5.02 by its waist down, its head views about 2.1 and its scarf close-up 0.97 [measured]. Read
  each from two landmarks on the body under that part (the close-up: the chin and the fur collar's top), check it
  with a third (the band's outer edges land on the neck's width), and write it beside the part's constants (`PX`
  in `tools/create_sock_hop_top.py`, `create_sock_hop_skirt.py`, `create_sock_hop_scarf.py`). Compare each part
  at its own scale (`tools/compare_sock_hop_turnaround.py --scale=skirt`): at the torso's scale the sheet's hem
  looked 7 cm lower than the model's, at the skirt's the outlines match. Don't refit an approved part to another
  part's scale.
- **Where two landmarks disagree, build both and let the user pick.** The sheet's other garments aren't ours: its
  collar rises toward the shoulders far less than the dress's, so ends drawn reaching 20 mm into the fur covered
  the whole roll at their sides. The scarf went to the user as A, A2 and B (stage 3); A2 passed in game. Check
  that a plan's numbers can all hold before building: "about 10 cm long, stopping above the fur collar" couldn't,
  since the collar's top is 44 mm under the knot.
- **Scale widths by the body's at each height.** The drawn figure isn't the body: on the torso's scale it
  was 16–21% wider at the top of the torso and 7% at the waist. Multiply each width by k(z) = the body's
  half-width ÷ the sheet's silhouette half-width there (front and back apart), and keep heights on the
  region's scale (`k_of` in `tools/create_aerobics_leotard.py`).
- **Read cut lines at 5 mm steps, then fit one curve** (`close-fitting.md`, "Outlines").
- **Compare footwear from the sheet's own elevation.** A turnaround's body views are drawn from about
  chest height, so at the feet they look down about 18°: the top of the shoe shows, and its outline
  stands higher than in a true side view. In an ortho side view a sneaker's vamp looked 2 cm too low; from
  18° above it matched, and a toe raised to match the ortho view read as a box. Take lengths from the
  side views, heights on top of a shoe from the same elevation, and proportions within one shoe from a
  detail panel (`render_aerobics_review.py --panels=sneakers-sheet`).
- **The comparison outline must let the body hide the garment.** A mask rendered with the body hidden
  counted the inside of a leotard's front, seen through its open back, as outline. Render the body black
  and the garment white, flat lit, and threshold (`tools/compare_aerobics_turnaround.py`).
- **Blender's ortho scale spans the longer side of the frame:** the width of a landscape panel, the height
  of a portrait one. Use scale ÷ max(width, height) when compositing. A portrait panel scaled by its
  width put the floor 8 cm off.

- **A head for the male body views.** The HUM_M reference body stops at the neck. The game ships a faceless head, the
  character-creation mannequin (`HUM_M_NKD_Head_Mannequin.GR2` in Models, under
  `_Anims/_SharedAssets/SHARED_CC_Mannequin/_Male/Resources/`); converted to
  `reference/game/bodies/HUM_M/HUM_M_NKD_Head_Mannequin.glb` it sits on the body with no moving.
  `tools/refpack_body_views.py --head=<glb>` adds it. At 2048 x 2560 use 1.2 px/mm with the middle at 94 cm: the
  fingers were cut at 1.25 [measured].

## 1. Inventory the image

**Work from the original file, composited on white.** An image pasted into a chat can arrive downscaled
(1125 × 633 for an original of 1672 × 941), so ask for the original before measuring. A transparent PNG
can hold junk colour under its clear pixels, which reads as noise until it is composited onto white.
Strip its metadata as it enters the repo (`AGENTS.md`).

Read the image at full resolution in grid crops (`photo_match.py grid --box=... --scale=2`, then 4× for
detail) and list every feature before modelling:
- each part and its material
- every trim, strap, buckle, rivet, eyelet and hook, with counts
- edge treatments: welts, beads, rolled collars, piping
- seams and stitch lines
- what is behind or inside: tongues, facings, linings

**Sort every line in the picture before using it.** A line is one of: a silhouette (the outline from this view,
not a panel's edge), a seam (stitching, a change of material, a zip tape: the garment's construction), a fold the
garment is made with (a pleat, a lapel's roll line, a turned cuff: keep it), a fold the pose or gravity makes (an
elbow's zigzag, compression at the hip, drag lines fanning from a pull, a plumb pipe fold, a twist round a limb, a
dropped hem: leave it out of the made piece; the body's motion and the NM make those), or shading. Only seams and
built-in folds are construction. A fold shows where forces act, not what shape the panel is.

**Rate each feature by its evidence** in `objects.md`: seen, inferred from what is seen (a side seam where the front
panel ends), from how such garments are made (a centre-back seam), a guess (unseen, or painted only in the pack's
views: the image model's side and back views are guesses pinned to the front, never extra photographs), or an art
choice. Where a seen feature and a guess disagree, the seen one wins; where two guesses disagree, the picture can't
settle it, so ask the user.

**Read the camera before the widths.** A wrong focal length or distance reads as a wider chest or a narrower
sleeve. Solve it (§5), or measure ratios between features at the same depth only (§2).

Put the list in the plan (stage 1) and ask which features the user wants. On Dorothy, the user first
chose "lug outsole + welt band", then asked for the photo "as close as possible", which brought in the
hooks, straps, rivets and pull tab. Note which items can only be texture: grain, stitching, a rope
bead's twist and gloss go in the normal map and BM at stage 6, not the mesh.

**A garment-only render shows parts through the empty body.** Front garter drops showed through the thighs in a
back render, and the first generated sheet painted them on the back. Check the construction or a dressed render
before sending a body-less reference.

**Read the pack's notes and the agreed inventory before modelling a detail a picture shows.** Bright dots at a
pair of shorts' pocket corners looked like rivets in two close views; the pack's own notes said those views draw
corner stitches as rivet-like dots, and the spec had no rivets. They were bar tacks, for the texture. A close
view can add things the design doesn't have; the inventory agreed with the user decides
(`docs/reference-pack-workflow.md`, step 1).

**Read heights on enlarged crops with 1 cm ticks.** A 5 cm ruler over each half-size view put nine edges 1 to 5 cm
off; the pieces-file inspector caught them by arithmetic, and the crops confirmed it. Zoomed crops also corrected what
a piece is: a cord that hangs from a fan, not the hip; boots that reach 28 cm, not the ankle.

**Where a generated image's views disagree, the front view decides** (the user, 2026-12-16: the back "probably has
imagined details"). Build the overall size and shape and write the difference in the pieces file's `not_built`. Use a
third view to settle a detail two views draw differently (a belt as one band or two tiers).

## 2. Measure proportions, not sizes

A photo has no scale and has perspective, so measure ratios between features at about the same depth:
- the platform's height against the shaft above it, at the heel
- the toe box's height against the platform at the toe, the platform's top read at its welt line along
  several columns (`footwear.md` §2)
- band heights within the sole (welt, bead, stripe, outsole)
- the spacing of lug slots and eyelets against the platform

Write each ratio in a comment next to the constant it sets, with the pixels it came from
(`create_dorothy_boots.py` does this). Correct ratios between features at different depths by the
perspective, or leave them until the camera solve.

- **Read a photo in the frame of the body part it shows.** The body can't move. Scale by two lengths that agree and place
  by a body edge: read against the leg, the Sock Hop shoe photo's cuff top landed 0.5 mm from ours, and the hump the user
  saw was a heel cup 5.3 cm behind the leg against the photo's 2.4 (`footwear.md` §2).
- **The photo's proportions are evidence, not the target.** Show a change beside the approved version before adopting
  it: the photo's taller platform lost to the approved one ("I think I like r14 a bit more").

## 3. Scale to the body

- **Hard limits come from the body and the game, not the image.** For HUM_F feet: the hidden feet
  region ends at about z 0.095. Anything visible above it must clear the stocking or skin, and a heel
  platform was capped at 0.066 so the foot stays inside the boot. Garments sit 4–7 mm off the body.
- **Anchor one or two sizes to an example mod of the same kind**, measured from its mesh
  (`docs/third-party-mod-study.md`). Dorothy used Phantom of Ruins' boots: length past the toe, shaft
  top, ball width. Check the mod's size against the bare body as well: a liked mod can be off. Queen's Garments'
  Primrose pump ends 37 mm short of HUM_F's bare toe (`footwear.md` §5).
- **Scale a drawn sheet by the body under it, per region,** before choosing offsets or reading a garment as
  baggy. Measure the drawn body at a landmark both show (the waistband on bare skin) and divide the garment's
  outline by it. The Y2K sheet's hips are 1.13–1.19 times HUM_F's: its jeans looked 25–40 mm off her hips when
  laid over at true height, and are 2–10 mm off once scaled. The block-out skipped the step, and the user read
  its seat as "super baggy".
- **Place a piece along a limb with the limb straightened, not by height.** A drawn figure's arms rarely hang as
  the body's do, so heights don't carry over. Read by height off the wrist, a forearm strap seemed 1.7–2.7 cm
  below the elbow and was built at 2.7. With each forearm turned to run straight up, scaled by hand length and set
  fingertip to fingertip, the drawing put it 0.2 cm below the joint. The check that the alignment holds: the two
  arms' outlines line up (the narrowing above the elbow, the forearm's widest point). Mark the body's joints
  scaled by the view's foreshortening (0.961 for that forearm from the front) [measured; first Mosh Pit build,
  `tools/deprecated/mosh-pit-v1/compare_mosh_pit_arm.py`]. A view painted on our own body render
  (`docs/reference-pack-workflow.md`, step 2) doesn't need this.
- **Briefing an image model.** When the user makes the reference with an image model, give it
  `docs/outfit-reference-brief.md` and the HUM_F rest-pose sheet (`reference/game/brief/`, ignored). Its "The
  body's numbers" section holds HUM_F's heights, girths and rest pose, measured on the mesh and its bind matrices.
  Size a girth by tape, the section's convex outline: the cut outline runs into the hollows (94.6 against 91.3 cm
  at the breasts' most forward point, 101.2 against 97.7 at the seat) [measured].
- **Fill in the rest from the ratios.**
- **Label every number as yours until the user confirms it**, and say where it came from.

## 4. Model parametrically

A generator script with named constants (an SDF solid, rings or profiles swept along outlines) makes the
loop below cheap. Each mismatch becomes a change to a constant and a rebuild. Hand modelling works too:
place `LM` empties on the features and use `landmarks_from_empties.py`.

When the drawing shows a body part turned from the rest pose (a foot 3° toe-up), turn the body part to the drawn pose
about its joint, build there, and turn everything back (`footwear.md` §2).

Spend triangles on the silhouette, modelled forms and hard trims, as many as the reference needs. There
is no cap (SKILL.md stage 1). For scale: Phantom's boots are 61,544 triangles, Dorothy's 38,217, the Y2K
jeans without textures 122,204.

After every rebuild, check:
- self and mutual crossings with a triangle overlap test
- the minimum clearance to the visible body or legwear, and where it is
- the ground (lowest z = 0)

Raising resolution can expose sampling faults that the coarse mesh stepped over (failure-modes.md: the
phantom SDF wall).

## 5. Solve the photo's camera

1. **Mark the photo's landmarks.** Choose 12–20 features that are crisp in the photo and exist on the
   model: eyelets or hooks row by row, rivets, a tab's top, the tongue's top, sole band corners.
   Spread them in depth and height. Clustered or nearly coplanar points give a degenerate solve: with
   only the lacing and rivets, Dorothy's focal length ran to the search floor and the sole projected
   wildly. Adding four sole points fixed it. Store the pixels in the project, e.g.
   `projects/dorothy-boots/art/source/reference/photo-landmarks.json`.
2. **Write the model's landmarks** under the same names: generator output or `LM` empties.
3. **Solve:** `python photo_match.py solve model.json photo.json camera.json --marks=marks.png`.
4. **Read the residuals as a diagnosis.** RMS within about 1.5 % of the image width (12 px on 800 px)
   is as good as a photo allows, since silhouette points are only approximate. Look for consistent
   patterns, which mean the model differs:
   - every lacing row low with the tongue and straps also low → the collar is too low (Dorothy raised
     it from 0.176 to 0.186)
   - the rows spread wider than the photo's → the lacing is too long or starts too high
   - one point far off alone → probably a misclicked landmark or an ambiguous feature

   Exclude an ambiguous point with `--exclude` and see whether the rest agree.

Dorothy's RMS went 23.5 → 17.9 → 11.5 px as the collar, welt, vamp and straps were corrected.

**Solve a detail tile's own camera, roll included, before judging its form.** A close-up tile on a sheet has a
camera of its own. With yaw and pitch guessed (62°, 11°), a sneaker's toe looked 10 mm too tall and nearly got
cut down; a search over yaw, pitch, roll, field of view and shift, scored on outline landmarks, gave 65.7°, 9.0°
and 4.3° of roll, and the outlines agreed. Then trace the tile's lines by casting rays onto the model and
reading them in an unrolled space (wall: length round the shoe and height; upper: girth and length). The
generator draws them as curves in millimetres (`LINES`, `MUD`, `EYE` in `tools/create_y2k_sneakers.py`).

**The workbench body is mirror-handed.** HUM_F's toes point to +y and its `_L` bones sit at +x, so a
front camera shows `_L` on the image left, where a photo shows the wearer's left on the image right. No
real camera can produce a mirror image. Without a fix, the Dorothy corset's solve put the camera behind
the body. Name the photo's points by the wearer's side (`_R` on the image left) and pass `--mirror-x`.
The solve then runs on the model mirrored in x, and `render_from_camera.py` flips its picture to match.
A boot seen from one side doesn't need this; a front view of anything paired does. In-game the `_L`
side is the character's left. The review sheets' front views are the mirror of what the game shows, so
`compare_dorothy_turnaround.py` flips its renders.

**Torso fronts are nearly flat landmark sets.** Points on the front of a torso lie close to one plane.
A free solve turns the body or runs the focal length to its limit to fake proportions the model doesn't
have: the corset's free solve gave a 52° yaw at the focal ceiling. Fix the direction with
`--view=0,1,0` and a narrow `--fmin/--fmax`. The residuals then show the proportion differences
directly: every point outward means the model is wider, the top low and the bottom high means it is
shorter.

**The photo's body is not HUM_F.** Map the photo's features onto the body's own landmarks, a region at a
time. Don't use one scale for the whole garment. The Dorothy corset needed two:
- below the underbust, 0.556 mm per px, to put the photo's seam in HUM_F's fold and keep the turnaround's
  hem point
- on the cups, 0.71 mm per px, the solve's body-width scale

With the first scale throughout, the neckline peaked under HUM_F's nipple. Check coverage against the
body itself. HUM_F's nipple is a 2.7 mm bump at (±0.089, 0.157, 1.390). The breast's most forward
point, (±0.065, 0.159, 1.369), is not the nipple. Have the generator assert that the garment covers it.

**Widths hidden by another layer.** The Dorothy photo's vest covers the corset's sides, so the photo's
visible corset is only about 0.75–0.8 of the torso's half-width. Fractions of that visible width mapped
onto HUM_F's full hull put the cup features in about the right place, because HUM_F's bust is wider set
than the photo model's. Check every such mapping against a body landmark: the cup centre falls on the
nipple. Don't assume the visible width is the body's width.

## 6. Render from the solved camera and compare

```powershell
tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python-exit-code 1 --python .claude\skills\bg3-outfit-blender\scripts\render_from_camera.py -- --cam=<camera.json> --out=<render.png> --pieces=<A,B,...> [--half=neg] --colours="<A:r,g,b;...>" [--region-attr=<attr> --region-colours="1:r,g,b;..."]
python .claude\skills\bg3-outfit-blender\scripts\photo_match.py overlay <photo> <render.png> <overlay.png>
python .claude\skills\bg3-outfit-blender\scripts\photo_match.py side <photo> <render.png> <side.png>
```

Use photo-like flat colours: black leather near 0.034, grey bands lighter. Tag faces with an INT face
attribute (Dorothy's `DOR_Region`: rope, stripe, outsole, welt) so bands render in their own colours.
Then:
- **Overlay outline:** the silhouette difference: toe length, shaft width, sole flare, heel shape.
- **Side by side:** proportions and features the outline can't show: strap angles, rivet positions,
  band heights.
- **Same-box grids:** run `grid` with the same `--box` and `--scale=4` on the photo and on the render
  (composited on a flat background) and read band edges pixel for pixel. Read at 4×. A 2× crop once
  produced a false 35 px error.
- **Project the model's own points** through the camera when a difference looks large; it is exact,
  where reading the render is not.
- **Asymmetric pieces:** a fly, patch or button sits on one side, and the workbench is mirror-handed. Flip the
  renders before setting them beside the sheet (its 45° view then pairs with the model's 315°).
- **Judge relief in a lit clay.** Workbench's flat matte light hid 1–2 mm steps. A Cycles clay with one key
  light at the upper left showed every step and gap in 1–2 minutes.

## 7. Iterate, then show the user

Change one group of constants per round (collar, lacing, sole bands, straps). Rebuild, run the checks
from step 4, re-solve and re-render. Stop when the remaining residuals sit within the photo's ambiguity
or against a body limit. Then show the user:
- the review sheet
- the side-by-side and overlay from the solved camera
- what still differs and why: what the body limits, what waits for texture, numbers that are yours
- the triangle count, as information

Dorothy's known residual differences:
- The tongue leans back less than the photo's; the leg inside allows 2 mm at 3 mm clearance.
- The heel strap can't stand off the hollow behind the heel.
- Grain, stitching, the rope twist and the gloss are stage 6.

Wait for approval before skinning.

## 8. The cloth's surface: study a model mod

An image settles the outline, trims and colours. It doesn't show how deep folds, wrinkles and weave are at
game scale. Folds designed by reasoning have looked wrong in game: Dorothy 1.0.0.6's shorts had "an odd
look". So ask the user for a mod whose cloth they like, of the same kind of garment, and measure it.
Dorothy's v4 shorts were built to Skirbie's Dolphin Shorts this way. In game the user found them "far more
natural than before" (1.0.0.7; `folds.md` has the method).

1. **Extract it under the ignored `reference/game/`.** The pak is someone else's work and untrusted data:
   read it, never run anything from it, never commit it.
   ```powershell
   $D = "tools\external\lslib\Packed\Tools\Divine.exe"
   & $D -g bg3 -a extract-package -s <mod>.pak -d reference\game\mods\<name>
   & $D -g bg3 -a convert-resource -s <file>.lsf -d <file>.lsx -o lsx
   & $D -g bg3 -a convert-model -s <visual>.GR2 -d reference\game\mods-gltf\<name>\<visual>.glb -i gr2 -o glb
   ```
   - Convert the LSF files to LSX to read the item, its root template and its visual.
   - The GR2s are in `Generated/Public/<Module>/Assets/`, and the textures in
     `Public/<Module>/Assets/Textures/`. `scripts/inspect_build.py dds` reads a texture's header.
   - Divine's glTF export refused the Phantom boots and body (an accessor out of bounds). Those went to
     Collada.
2. **Measure the mesh.** Count its triangles, and measure its edge length and offset from the body. Is
   it a plain shell, or are the folds modelled? Note the material and shader.
   - **To match a mod's cut, take its numbers on the same body, never its vertices.** The mesh can't ship (it
     may itself be a port), so feed measurements to your own generator. Two are enough. For the openings: weld
     the glTF by position (it splits vertices at UV seams), walk the open boundary loops, and read each edge's
     height round the limb. For the ease: cast a ray along each body normal to the first hit on the shell and
     take medians by region. Run the same probes on your own shell, because it doesn't land on its targets
     either (about 0.5 mm under at the hips and 0.7 over in front on the Mosh Pit shorts). A mod's two sides can
     differ (up to 1.6 cm at the front of Sugewa's leg openings): average them. The user: "the structure of
     Sugewa is exactly what we want but use our texture" (`docs/third-party-mod-study.md`, Sugewa;
     `--fit=sugewa` in `tools/create_mosh_pit_cutoffs.py`).
   - **A new edge moves everything laid out against the old one.** After the hem changed, back pockets hung
     1.6–2.1 cm below it and a yoke's end folded over itself. Check the details against an edge after every
     change to it.
3. **Measure the NM** with `scripts/nm_bands.py`, per panel, front and back apart: fold tilt, share over
   8°, heights, fold wavelength and weave tilt. Run it on your own NM too, with panel masks from the
   texture bake.
   - **Its density first.** For a third-party mesh, texels per metre = map size × √(UV area ÷ 3D area),
     summed over the garment's triangles (Blender, on the converted glb). A mod's NM can be smaller
     than its BM: Sugewa's shorts have a 3072 BM but a 1024 NM, so measure each at its own density.
     Rasterise the mesh's UV triangles into a mask (v flipped: row = (1 − v) × size).
   - **Measure the BM too** with `scripts/bm_bands.py`: the luminance spread, relative to the mean, in
     weave, grain, mottle and wash bands. The "robust" figure is the cloth; the std and p99 add the
     seams and stitching. This is what showed Dorothy's denim grain at 2–3× the model's (felt-like),
     and that the model's look came from construction, not from the cloth's texture. **Read both from the
     built DDS.** Our PNG's values are linear in game and a mod's DDS holds sRGB values, so the same cloth
     read from our PNG shows about 2.2 times the relative spread [derived from the sRGB curve, not remeasured].
   - **Per body region** with `scripts/nm_region.py`, which picks a HUM_F body region's faces on the
     mod's own mesh, masks their UVs and runs `nm_bands.py` on them. Compare like with like: cloth that
     hangs takes other folds than cloth that clings, and a region crossed by seams, boning or trims
     measures construction, not wrinkles (`folds.md` §1).
   - **A vanilla garment** keeps its maps in virtual textures. The extraction is in
     `docs/outfit-art-workflow.md` §4, "A vanilla garment's virtual textures".
4. **Render both in neutral grey** on the same body, with the same lights and cameras, NM only. Also
   compare the heights as grey: a single light hides folds that run parallel to it.
5. **Record the facts** in `docs/third-party-mod-study.md`: the counts, the numbers, and what the user
   chose the mod for. Keep the extract and the renders in `reference/game/`.

**Copy the look, not the maps.** When a user asks to reuse another mod's texture, say no to the files and
offer to rebuild the look in your own maps. The maps belong to their author; a mod's maps may themselves be
ported from another game (Sugewa's shorts carry a "BLACK DESERT 2014" patch in the BM); and they are painted
for that mod's UV layout, so on yours they would be scrambled anyway. Dorothy 1.0.0.14's worn denim was
rebuilt this way from Sugewa's measurements (`texturing.md`, "Denim that reads as worn").
