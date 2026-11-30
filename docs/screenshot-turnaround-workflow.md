# Create an outfit T-pose sheet from in-game screenshots

Recorded 2026-11-23 from the original Derethee generation record.

This is the process used for
[`Derethee-360-Tpose.png`](../projects/dorothy/art/promo/Derethee-360-Tpose.png):
give an image generation tool four screenshots of the same dressed character and
ask it to reconstruct that character in a T-pose from four directions. The result
is a promotional illustration based on in-game references. The tool synthesizes
the raised arms, lighting and studio background; it does not rotate a recovered
3D model.

The original [saved prompt](../projects/dorothy/art/promo/Derethee-360-Tpose-prompt.txt)
identifies the exact inputs and wording. This sheet is separate from the later
Blender renders of Serelith, Shadowheart and Karlach. A save-game extraction was
not part of this process, and the record does not identify the screenshot
character by a save-game name.

## 1. Capture four references in game

Equip one character with the complete outfit and the desired footwear. Keep the
character, body type, hair, dyes and equipped pieces unchanged between captures.
Photograph the front, left profile, back and right profile. The Derethee source
screenshots show a relaxed standing pose with the arms down; the generator made
the T-pose later.

For a new outfit, use these capture guidelines:

- Show the whole character, from the top of the hair to the soles. Leave space
  around the head and feet and enough detail to see seams and small accessories.
- Use consistent camera distance, height and lighting. Aim for direct front/back
  and true side views, with little perspective distortion.
- Choose lighting that reveals the actual fabric colours and the rear details.
  Avoid a weapon, UI panel or another character covering any clothing.
- Check both sides. Asymmetric straps, tattoos, sleeves and accessories need
  separate references; do not substitute a mirrored side view.
- Capture extra close-ups if important construction is too small to read. Explain
  which view each close-up supplements, keeping the four main references first.

**If the BG3 MCP screenshot is cropped on Windows.** Windowed mode works for
capture. If the MCP screenshot shows only the upper-left part of the game, check
for Windows DPI scaling. At 200% scaling, the DPI-unaware
helper read a 3840 × 2160 game window as 1920 × 1080 and captured that rectangle in
physical pixels. A per-monitor DPI-aware capture of the same window recovered the
full 3840 × 2160 frame [measured]. [Capture notes](../projects/mosh-pit/art/promo/MoshPitOutfit-ShyndraStarchant-360-Tpose-prompt.md#input-order)
and [Microsoft's DPI guidance](https://learn.microsoft.com/en-us/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows#lack-of-documentation-about-virtualization).

Use the game's Photo Mode **Take Photo** control or a native capture that sets
per-monitor DPI awareness before reading the game window's bounds and capturing
its client area. Open the PNG and confirm the full composition is visible before
collecting the remaining views.

**Only one screenshot.** When the user supplies a single view (Sock Hop had one
front screenshot), give the generator the missing sides from the real garment:
orthographic renders of the finished pieces from the workbench, without the body,
from the left, the back and the right, at the default dyes. They carried what the
screenshot couldn't: the rear neckline, the heel's shape and where the appliqué
leaves view. The workbench is mirror-handed, so flip the renders (`render`'s `flip`
in the outfit skill's `scripts/iconref.py`) before naming their direction, or the
appliqué lands in the wrong profile. In the prompt, the screenshot is the authority
on the person and the fit, the renders on the garment's shape and sides, and no
garment floats alone in the sheet. Her profiles and back are then reconstructed;
say so in the saved prompt
(`projects/sock-hop/art/promo/SockHopOutfit-360-Tpose-prompt.txt`; the render
script is the ignored `temp/sock-hop/turnaround/render-references.py`).

The original four files are 3840 × 2160 PNGs. Supply them in this order, which
matches the original prompt rather than their filename order:

| Image | View | Original local file |
| --- | --- | --- |
| 1 | Front; primary face reference | [`20261120123006.png`](../temp/dorothy/screenshots/20261120123006.png) |
| 2 | Left profile; nose faces left in the picture | [`20261120123057.png`](../temp/dorothy/screenshots/20261120123057.png) |
| 3 | Back | [`20261120123039.png`](../temp/dorothy/screenshots/20261120123039.png) |
| 4 | Right profile; nose faces right in the picture | [`20261120123047.png`](../temp/dorothy/screenshots/20261120123047.png) |

For another project, keep its captures in `temp/<slug>/screenshots/` or a local
reference directory. Keep extracted game assets under ignored `reference/game/`.
Use descriptive filenames such as `front.png`, `left.png`, `back.png`, `right.png`
to make the reference order obvious. Then check each picture's visible direction and
order by that: Y2K's `right.png` faces left and `left.png` faces right. Never mirror a
side to match its name, because the character isn't symmetric (a tattoo, a parting).

The newest pictures the user supplies are the authority on who the character is. They
replace a save's portrait, a native render and any earlier sheet, whole: for Y2K a
screenshot's swept fringe replaced the portrait's blunt bangs, and later four
screenshots of a different character replaced Shadowheart. Carry nothing of the old
identity over (`projects/y2k/review/reference-turnaround.md`).

Strip PNG/JPEG metadata whenever images enter this workshop:

```powershell
python outfit.py strip-metadata temp/<slug>/screenshots
```

## 2. Write down what must stay accurate

Inspect all four screenshots before generating. Describe the character's face,
hair and body proportions, then describe the outfit piece by piece. Include what
can only be seen from the side or back. Replace the Derethee details below when
working with another outfit.

The important Derethee constraints were:

- The screenshot face, auburn hair with a central braid and two low tied side
  sections, fair freckled skin, blue-grey eyes and small silver earrings.
- An open cropped denim vest with studded front edges, shoulder bows and a
  **solid denim back** with a central seam.
- An ivory embroidered bustier, high-waisted **shorts**, six front buttons,
  brown belt and lace hems.
- Front garters and stocking bows; plain rear stocking bands without invented
  rear bows or garters.
- Glossy cherry-red pull-on boots with block heels and black soles; no laces,
  zips or buckles.

These concrete constraints help prevent attractive but inaccurate redesigns.
Use counts and construction details only when the references support them.

## 3. Generate one four-view sheet

Use the built-in image generation tool with all four local screenshots as image
references. Attach/reference the actual files; filenames mentioned in a prompt
alone do not supply their pixels. Identify each input's role and order.

Request one wide sheet with the views ordered **FRONT, LEFT, BACK, RIGHT**.
Front and back need wide spaces for the extended arms; the profiles can occupy
narrower spaces. Ask for matching figure scale, head height and sole baseline,
with no overlapping arms or cropped feet. Use one quiet charcoal studio
background, neutral lighting and small labels.

The original requested size was **3840 × 1536**, approximately 2.5:1. The actual
returned master was **1983 × 793, RGB PNG**. Treat requested dimensions as a
target and inspect the delivered file. The surviving record does not specify a
seed, model version, quality setting or every tool parameter. Reusing the inputs
and prompt reproduces the method; it does not guarantee identical pixels.

### Exact original generation prompt

The text below is copied from the saved generation record, including its
outfit-specific details.

```text
Use case: identity-preserve / compositing. Create ONE high-resolution WIDE LANDSCAPE character turnaround presentation sheet, ideally 3840 x 1536, for players to inspect a Baldur's Gate 3 outfit. Four supplied screenshots are the same adult human female player character wearing the same outfit, photographed around 360 degrees in game. Image 1 = FRONT reference and primary face identity. Image 2 = profile facing left. Image 3 = BACK reference. Image 4 = profile facing right. Use ALL of them to preserve the actual model's face, body proportions, fair lightly freckled skin, blue-grey eyes, small silver earrings and auburn hair: the exact screenshot hairstyle with a central braid across the back/top and two LOW tied side sections, NOT big buns or long invented braids. Preserve her identifiable game-character face. Primary request: convert her relaxed arms-down pose into a true straight symmetrical T-pose, with upper arms horizontally extended at shoulder height, elbows straight, palms down, legs straight and feet naturally separated, and show FOUR views of this exact SAME character: FRONT, LEFT PROFILE (nose facing left), BACK, RIGHT PROFILE (nose facing right), ordered from left to right. All four figures must share one body shape, one hairstyle and one outfit, identical scale and same head and sole baseline. This is one person viewed from four angles, not four different people. Correct profile foreshortening: in exact side views the arms point toward/away from camera, not sideways in the image; avoid inventing extra arms. Accurate full-body views from hair to boot soles with no clipping. Give front and back views enough width for the entire T-pose arm span; profiles need narrower space. No overlap between figures, keep clear gutters. Neutral straight-on orthographic-style camera at matching height, no dramatic wide-angle or upward tilt. Retain the in-game rendered realistic appearance and natural skin texture from the screenshots, clear material detail, crisp professional presentation.
Outfit invariants: open cropped BLUE denim vest, small silver studs along both curved front edges, a SOLID BLUE DENIM BACK PANEL with central vertical seam (back is not open), white satin bows tied on the SHOULDER seams with thin hanging tails; ivory/white sweetheart bustier corset with small navy-blue floral vine embroidery seen on the front, visible white corset at the sides under the open vest armholes. High-waisted fitted BLUE DENIM SHORTS (not a skirt), a straight row of six silver fly buttons down the front, thin dark-brown belt with small silver buckle and belt loops; white lace ruffle beneath both short hems. White front garter straps with small silver clips attach to the lace tops of white thigh-high stockings. Pale blue ribbon bands and bows at the fronts of the stocking tops, with hanging ribbon tails; rear stocking tops have a plain pale blue band without rear bows or garter straps. Glossy deep cherry-red smooth mid-calf pull-on boots, rounded almond toes, approximately 6 cm red block heels, thin black soles/heel tips; no laces, zips or buckles. Retain all front/back/side construction and lengths exactly as supported by the matching screenshots; do not redesign or add decorations. Character and costume colours should look like the game screenshots under balanced soft neutral studio illumination, slightly lifted shadows so rear seams and deep red boot shape remain legible. Background: simple consistent dark charcoal-grey studio backdrop, very subtle gradient, no fantasy scenery, no props. Minimal unobtrusive floor contact shadow only. Composition prioritizes the full four-view character display. Small clean labels beneath each figure reading exactly 'FRONT', 'LEFT', 'BACK', 'RIGHT'. No large title, no logos, no watermark, no other text, no frame, no glow. This is a faithful reconstructed T-pose turnaround from the screenshot references; no painterly concept redesign, no doll-like replacement face, no new hair styling.
```

### Reusable prompt for another outfit

Replace every bracketed field. Attach that outfit's screenshots, retaining the
same four-view order.

```text
Create ONE wide landscape four-view character turnaround sheet from the four
attached in-game screenshots of the SAME adult character wearing [OUTFIT NAME].
Image 1 = FRONT and primary face identity. Image 2 = LEFT PROFILE, nose facing
left. Image 3 = BACK. Image 4 = RIGHT PROFILE, nose facing right.

Preserve the screenshot character's face, body proportions, skin, eyes, hair,
markings and accessories: [CHARACTER DETAILS VISIBLE IN THE REFERENCES].

Convert the relaxed standing pose into a symmetrical T-pose: upper arms extended
horizontally at shoulder height, elbows straight, palms down, legs straight and
feet naturally separated. Show FRONT, LEFT, BACK and RIGHT in that order. All
views show the same person, outfit and proportions at identical scale, with
matching head height and sole baseline. Side-view arms must be correctly
foreshortened toward/away from the camera. No extra arms or fingers.

Preserve these outfit details exactly:
[UPPER GARMENT: CUT, COLOUR, MATERIAL, FRONT/SIDE/BACK CONSTRUCTION]
[LOWER GARMENT: CUT, COLOUR, MATERIAL, FASTENINGS, HEMS]
[FOOTWEAR: HEIGHT, TOE, HEEL, COLOUR, MATERIAL, SOLES, FASTENINGS]
[ACCESSORIES, ASYMMETRY, COUNTS AND DETAILS THAT MUST NOT CHANGE]
[COMMON MISREADINGS TO AVOID, SUPPORTED BY THE REFERENCES]

Retain a realistic in-game rendered appearance and natural skin texture. Use
balanced soft neutral studio lighting and a consistent dark charcoal-grey
background with a subtle gradient and minimal floor contact shadows. Lift the
shadows enough to read rear seams and dark footwear. Use a straight-on,
orthographic-style presentation with no dramatic perspective.

Show each complete figure from hair to soles. Give front/back views enough width
for the entire arm span, with narrower spaces for profiles and clear gutters.
No overlap or clipping. Small labels beneath the figures must read exactly
FRONT, LEFT, BACK, RIGHT. No other text, props, scenery, logos, frames or watermark.
Target a wide sheet approximately 2.5:1, ideally 3840 x 1536. Do not redesign the
outfit or substitute another face or hairstyle.
```

## 4. Review against the screenshots

Compare the output at full size with each matching source view before accepting
it. Check face and hair identity, body proportions, silhouette, material colours,
seams, fastenings and every accessory. Confirm that:

- All four figures show one consistent character and outfit.
- Front/back arms form a T; side arms are foreshortened correctly.
- Fingers, shoulders, elbows, feet and profile anatomy look plausible.
- The back construction and left/right asymmetry match the captures.
- No small detail was added, removed, duplicated or moved to the wrong side.
- Hair, hands, soles and labels fit inside the frame with readable spacing.

For a correction, provide the current sheet and the relevant original screenshot,
name the specific mismatch, and ask to preserve the rest. For example:
“The back view must have a solid denim panel with a central seam, as in the back
screenshot. Correct that panel while preserving the character, other views,
layout and lighting.” Repeat the comparison after editing.

The original record preserves a final prompt and result, not a complete revision
history. These review and correction steps are the recommended way to reuse the
method; they are not evidence of particular undocumented generation attempts.

## 5. Save the master and optional 1080p copy

Keep the selected master in `projects/<slug>/art/promo/`, for example
`OutfitName-360-Tpose.png`. Save the input list and final prompt beside it so a
future session can recover the method without inferring it from the picture.
Keep drafts in a temporary/local work directory.

The existing Derethee exports are:

| File | Dimensions | Treatment |
| --- | --- | --- |
| [`Derethee-360-Tpose.png`](../projects/dorothy/art/promo/Derethee-360-Tpose.png) | 1983 × 793 | Original generated master |
| [`Derethee-360-Tpose-1920x1080.png`](../projects/dorothy/art/promo/Derethee-360-Tpose-1920x1080.png) | 1920 × 1080 | Sheet resized to 1920 × 768, centred on black with 156 px above and below |

The original 1080p export used PowerShell/System.Drawing with bicubic resizing.
The following **equivalent layout recipe** uses Pillow, already present in this
workshop. It preserves the whole sheet and its proportions; it is not a promise
of byte-identical resampling to System.Drawing. Run from `C:\src\Outfits`, changing
the two paths for another outfit. The output must be a new filename.

```powershell
@'
from pathlib import Path
from PIL import Image

source = Path("projects/dorothy/art/promo/Derethee-360-Tpose.png")
output = Path("projects/dorothy/art/promo/Derethee-360-Tpose-1080p-copy.png")
if output.exists():
    raise FileExistsError(output)

with Image.open(source) as original:
    profile = original.info.get("icc_profile")
    image = original.convert("RGB")

width, height = 1920, 1080
scale = min(width / image.width, height / image.height)
size = (round(image.width * scale), round(image.height * scale))
resized = image.resize(size, Image.Resampling.BICUBIC)
canvas = Image.new("RGB", (width, height), "black")
canvas.paste(resized, ((width - size[0]) // 2, (height - size[1]) // 2))
output.parent.mkdir(parents=True, exist_ok=True)
options = {"icc_profile": profile} if profile else {}
canvas.save(output, **options)
print(output, canvas.size, "sheet size:", size)
'@ | python -
python outfit.py strip-metadata projects/dorothy/art/promo/Derethee-360-Tpose-1080p-copy.png
```

For every newly saved image, run `python outfit.py strip-metadata <path>` and
inspect the result. Before a commit, run
`python outfit.py strip-metadata --check projects docs`; it must report zero
files requiring stripping.

Do not stretch the wide sheet to fill 16:9. If it must fill the whole frame,
generate a separately composed 16:9 version and review all the views again.

## Limits of this method

This gives players a clear illustrated overview of an outfit. The T-pose and
new camera views are generated interpretations, so screenshots remain the
authority for actual appearance. A four-view sheet is not a continuous 3D
turntable or proof of fit, animation, materials or body coverage in game.
For a requirement that every visible feature follows the actual mesh, use a
game capture or a documented render of the real assets instead; the
[companion render notes](companion-promotional-renders.md) describe that separate
approach.
