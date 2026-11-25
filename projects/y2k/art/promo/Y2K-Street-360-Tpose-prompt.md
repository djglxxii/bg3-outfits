# Y2K Street Outfit screenshot turnaround — generation record

2026-11-25. Built-in image generation, `transparent_background: false`, one
new image generated from the four supplied screenshot files. The rejected
Shadowheart sheets and head reference were not supplied to this call.

## Inputs in the exact order supplied

1. [`front.png`](../../reference/front.png): front, primary face and body reference.
2. [`right.png`](../../reference/right.png): left-facing profile; neck tattoo visible.
3. [`back.png`](../../reference/back.png): rear construction, hairstyle and pockets.
4. [`left.png`](../../reference/left.png): right-facing profile, opposite side.

This follows [the screenshot turnaround workflow](../../../../docs/screenshot-turnaround-workflow.md).
The side references are ordered by the direction the nose faces, not by filename.
The screenshots identify the visual character; no save-game identity is asserted.

## Outputs and review

| File | Actual dimensions | Treatment |
| --- | --- | --- |
| [Master](Y2K-Street-360-Tpose.png) | 1983 × 793 | Native generated resolution, RGB sRGB PNG |
| [1080p copy](Y2K-Street-360-Tpose-1920x1080.png) | 1920 × 1080 | Whole sheet uniformly resized to 1920 × 768, centred with 156 px black bars |

The requested generation target was 3840 × 1536. The returned native master
measures 1983 × 793 and was retained at that resolution. Input and output metadata
were stripped using `python outfit.py strip-metadata`; the final repository check
reported zero images carrying metadata. Dimensions, RGB mode and embedded sRGB
profiles were checked for both deliveries.

Compared the generated sheet with all four screenshots [reviewed]: the bun,
wisps, pointed ears, sunglasses and earrings are present; the neck tattoo remains
on the front viewer's right and in the left-facing profile. The grey cargo denim,
rear patch pockets, knee seams, stacked hems, chunky sneakers, fine waist chain
and plain white crop tee with scalloped bottom remain recognizable. The front
and back arms form a T, profile arms are foreshortened, and all four complete
figures and labels fit in the frame. The UI and magical effects were removed.
This is a generated promotional reconstruction; raised-arm anatomy, folds and
studio lighting are interpreted. The screenshots remain the authority for
in-game appearance. User acceptance remains pending.

The [reference mapping and invariant notes](../../review/reference-turnaround.md)
record what the screenshots show. These two files are the replacement Y2K
turnaround deliverables. Earlier Shadowheart files are retained as superseded
history and are not the selected character for this sheet.

Generated original and inspection/save helper remain outside the repository:
`C:/Users/djgLXXII/.codex/generated_images/01a210f0-f7c8-7403-9f75-300d66a1da2b/exec-0540be5a-a4e6-4695-ac11-21275f33da5e.png`.

## Exact generation prompt

```text
Use case: identity-preserve / compositing. Create ONE high-resolution WIDE LANDSCAPE four-view T-pose turnaround sheet from the FOUR supplied in-game screenshots of the SAME adult feminine elf wearing the Y2K Street Outfit. These screenshots are the sole visual authority. Image 1 = FRONT and primary face/body identity. Image 2 = LEFT-FACING PROFILE, nose facing left in picture (its filename is right.png; trust visible direction). Image 3 = BACK. Image 4 = RIGHT-FACING PROFILE, nose facing right in picture (filename left.png). Use all four views. Preserve this exact screenshot character's recognizable face, mature adult features, pointed elf ears, warm fair/tan skin, actual body proportions, and muted brown/dark-blonde hair swept UP INTO A HIGH LOOSE BUN with fine face-framing strands and loose wisps trailing down the nape. Small metallic hoop/drop earrings with blue accents and the visible upper-ear hoop as in the screenshots. Preserve the muted lavender-purple branching/floral neck tattoo on the SAME anatomical side: visible on viewer's RIGHT in the FRONT screenshot and visible in the LEFT-FACING profile screenshot (image 2), substantially hidden in opposite profile. Do not mirror the tattoo or duplicate it. This is the screenshot elf character, with a bun, not a familiar companion redesign. Primary request: convert the relaxed arms-down stance into a true symmetrical T-pose: both upper arms horizontal at shoulder height, elbows straight, palms down, legs straight, feet naturally slightly separated. Show the SAME character from FRONT, LEFT PROFILE (nose left), BACK, RIGHT PROFILE (nose right), ordered left-to-right. Correct side-view arm foreshortening toward/away from camera, not arms extended sideways across a profile; no extra arms/fingers. Matching head heights, body scale, hairstyle, proportions and sole baseline in all four. Full bodies from top of bun to shoe soles, no crop, no overlap, ample gutters, front/back columns wide enough for full T-pose arm spans, profiles narrower.
Outfit invariants from matching screenshots: plain soft WHITE/OFF-WHITE fitted cropped cotton T-shirt with round crew neck and narrow neckband, short fitted cap sleeves with PLAIN stitched sleeve hems, only the LOWER EDGE has a small wavy lettuce hem ending above waist. Preserve subtle cloth texture, seams and folds; no print, no pocket, no shiny plastic. Bare midriff and fine polished GOLD waist chain following the waist as shown, not a thick belt. Very baggy WASHED MID-GREY cargo jeans with a faint cool cast, faded thighs, darker fold shadows, tan topstitching, fitted hips then very wide straight legs, exactly ONE boxy flapped outer cargo pocket per thigh, two curved front pockets, two rear patch pockets, belt loops, one dull silver waist button, small rivets, curved knee seams, loose thick hems stacked over shoes. Keep the small light rear-waistband patch visible in the back screenshot; do not add readable branding. Chunky WHITE/OFF-WHITE and TAUPE dad sneakers, pale flat laces, matching panel layout, thick sculpted soles, no brand marks. Narrow dark BROWN OVAL sunglasses with thin metal rims in their exact position on her face. Retain side/back garment construction, lengths, pocket placements and all supported asymmetry. No invented clothing, jewellery or tattoos. No redesign and no alternative face or hairstyle.
Retain realistic in-game rendered appearance and natural skin texture, crisp material detail, with balanced soft neutral studio lighting that preserves the screenshots' actual mid-grey denim and warm skin colours. Gently lift shadows enough to read back seams without bleaching denim to near-white. Straight-on orthographic-style cameras at one height, no dramatic perspective or upward tilt. Quiet consistent dark CHARCOAL-GREY studio background with a very subtle gradient and minimal floor contact shadow. Remove ALL screenshot UI/buttons/text, blue-white swirling magical VFX, scenery and background objects. Minimal small labels beneath figures reading EXACTLY FRONT, LEFT, BACK, RIGHT. No title, other text, logos, frame, watermark or glow. Target wide 2.5:1 composition ideally 3840 x 1536 PNG. Faithful screenshot reconstruction in T-pose, not a painterly concept redesign or doll-like replacement face.
```

