# Replicating an outfit from a reference image

Use this when the user gives an image (a T-pose sheet, a turnaround or a product photo) and wants the
outfit reproduced as closely as possible. In this repo the reference image is the spec: the user judges
the result against it, and a garment built to loosely described numbers has failed in game before. The
Dorothy boots were "clown shoes" on a thin sole, then rebuilt to a product photo. This file records the
method that worked there.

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
| `landmarks_from_empties.py` | Model landmarks from empties named `LM <name>`, for hand-modelled meshes |

Generated garments write their own landmarks instead: `create_dorothy_boots.py -- --landmarks=<json>`.

## 1. Inventory the image

Read the image at full resolution in grid crops (`photo_match.py grid --box=... --scale=2`, then 4× for
detail) and list every feature before modelling:
- each part and its material
- every trim, strap, buckle, rivet, eyelet and hook, with counts
- edge treatments: welts, beads, rolled collars, piping
- seams and stitch lines
- what is behind or inside: tongues, facings, linings

Put the list in the plan (stage 1) and ask which features the user wants. On Dorothy, the user first
chose "lug outsole + welt band", then asked for the photo "as close as possible", which brought in the
hooks, straps, rivets and pull tab. Note which items can only be texture: grain, stitching, a rope
bead's twist and gloss go in the normal map and BM at stage 6, not the mesh.

## 2. Measure proportions, not sizes

A photo has no scale and has perspective, so measure ratios between features at about the same depth:
- the platform's height against the shaft above it, at the heel
- the toe box's height against the platform at the toe
- band heights within the sole (welt, bead, stripe, outsole)
- the spacing of lug slots and eyelets against the platform

Write each ratio in a comment next to the constant it sets, with the pixels it came from
(`create_dorothy_boots.py` does this). Correct ratios between features at different depths by the
perspective, or leave them until the camera solve.

## 3. Scale to the body

- **Hard limits come from the body and the game, not the image.** For HUM_F feet: the hidden feet
  region ends at about z 0.095. Anything visible above it must clear the stocking or skin, and a heel
  platform was capped at 0.066 so the foot stays inside the boot. Garments sit 4–7 mm off the body.
- **Anchor one or two sizes to an example mod of the same kind**, measured from its mesh
  (`docs/third-party-mod-study.md`). Dorothy used Phantom of Ruins' boots: length past the toe, shaft
  top, ball width.
- **Fill in the rest from the ratios.**
- **Label every number as yours until the user confirms it**, and say where it came from.

## 4. Model parametrically

A generator script with named constants (an SDF solid, rings or profiles swept along outlines) makes the
loop below cheap. Each mismatch becomes a change to a constant and a rebuild. Hand modelling works too:
place `LM` empties on the features and use `landmarks_from_empties.py`.

Spend triangles on the silhouette and hard trims. The user's rule is no self-imposed limit, but cap
at the example mods: Phantom's boots are 61,544 triangles, Dorothy's 38,217.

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

## 7. Iterate, then show the user

Change one group of constants per round (collar, lacing, sole bands, straps). Rebuild, run the checks
from step 4, re-solve and re-render. Stop when the remaining residuals sit within the photo's ambiguity
or against a body limit. Then show the user:
- the review sheet
- the side-by-side and overlay from the solved camera
- what still differs and why: what the body limits, what waits for texture, numbers that are yours
- the triangle count against the example mod

Dorothy's known residual differences:
- The tongue leans back less than the photo's; the leg inside allows 2 mm at 3 mm clearance.
- The heel strap can't stand off the hollow behind the heel.
- Grain, stitching, the rope twist and the gloss are stage 6.

Wait for approval before skinning.
