# Shadowheart face revision — v2

Superseded: the user rejected the Shadowheart renderings and selected the
[current screenshot-based sheet](Y2K-Street-360-Tpose-prompt.md).

2026-11-25. User requested revising the turnaround face using the supplied
[Shadowheart close-up](../../review/shadowheart-head.png).

Method: built-in image generation **edit**, with the original native Blender
sheet as image 1 and the supplied close-up as image 2. `transparent_background`
was false. This version combines the original render with a generative likeness
revision; it must not be described as an unedited native-mesh render. The
original master and 1080p copy remain available at their original filenames.

The correction replaces the straight bangs with the reference's swept fringe,
exposes the forehead, and revises the face and profiles toward the supplied
likeness. The four views retain the outfit's design, T-pose, sunglasses, braid,
labels, framing and charcoal presentation. Visual appearance outside the head
areas is retained closely; a whole-sheet image edit does not promise pixel identity.

| Output | Actual dimensions | Treatment |
| --- | --- | --- |
| [Revised master](Y2K-Shadowheart-360-Tpose-v2.png) | 1983 × 793 | Native generated resolution, sRGB RGB PNG |
| [Revised 1080p copy](Y2K-Shadowheart-360-Tpose-v2-1920x1080.png) | 1920 × 1080 | Whole sheet uniformly fitted to 1920 × 768, centred with 156 px black bars |

The requested 3840 × 1536 generation target returned 1983 × 793. The master
preserves those actual pixels instead of upscaling. The revision was inspected
against both inputs for fringe, face/profile consistency, complete framing,
view order, clothing construction and preserved pose. Both final images have
an sRGB profile and no image metadata requiring stripping. User likeness review
remains pending.

The generated original remains outside the repository at
`C:/Users/djgLXXII/.codex/generated_images/01a210f0-f7c8-7403-9f75-300d66a1da2b/exec-b00f9c12-fd31-4ac5-a6eb-fb76e149e7a5.png`.

## Exact edit prompt

```text
Use case: identity-preserve / precise-object-edit. Image 1 is the EDIT TARGET: a completed 3840 x 1536 wide four-view Shadowheart Y2K outfit T-pose sheet. Image 2 is the AUTHORITATIVE FACE AND FRINGE REFERENCE supplied by the user, an in-game Shadowheart close-up. Revise ONLY the head/face likeness and front fringe of Shadowheart in the target sheet to match image 2, consistently across FRONT, LEFT and RIGHT, with corresponding swept scalp hair in BACK. Keep the target's original overall head sizes, head positions, four angles and neck alignment. Faithfully match the reference's recognizable facial anatomy: cheekbones, nose profile, dark brows, almond green eyes and eye makeup, lip shape and soft natural slightly parted mouth. The hair correction matters: dark black hair swept diagonally to the sides from a slightly off-centre part, exposed central forehead and long face-framing sections like image 2. REMOVE the target's short straight blunt-cut bangs. Preserve the high tied long braid and silver hair ornament already in the sheet, matching the screenshot's visible ornament and side strands; do not invent a new hairstyle beyond this reference correction. Keep the existing brown oval sunglasses on the FRONT face and the same glasses fitted correctly in profiles; do not remove or enlarge them to show the eyes. The reference has dramatic warm/cool environment light: do NOT copy its cave background or orange/blue lighting. Integrate her reference likeness naturally into the sheet's existing neutral studio illumination, with a convincing face-to-neck transition and body-consistent complexion. ABSOLUTE INVARIANTS: preserve all pixels/appearance outside the head areas as closely as possible. Keep the exact white cropped lettuce-hem tee, plain sleeve hems, grey cargo denim construction/pockets/knee seams/folds, chunky white and taupe sneakers, thin gold waist chain, body proportions, visible skin/midriff, hands/fingers, straight T-pose, foot positions and soles. Keep the complete full-body silhouettes, identical scale, clear gutters, existing dark charcoal background, and exact FRONT LEFT BACK RIGHT order and small labels. Front/back arms must stay horizontal and side-view arms correctly foreshortened. No outfit redesign, no different person per view, no zoom, crop, layout change, title, added text, props or watermark. Return ONE complete revised wide landscape sheet at the same 2.5:1 aspect ratio, preferably exactly 3840 x 1536 PNG. This is a targeted likeness revision to the existing sheet, not a new composition.
```
