# Aerobics inventory icon delivery — 2026-11-23

Four final icons made with the built-in image generator, using the [icon brief](../icon-brief.md).
Only final PNGs were added; drafts and the review contact sheet remain outside the repository.

## Prompt set and references

Used the brief's **Shared prompt (every icon)** plus the matching **Subject line** for each item and
the turquoise **Aerobics Instructor Bag**. Each call requested one 1024 × 1024, 8-bit RGBA sRGB PNG,
a complete silhouette filling 90–95% of the square, even margins, no cropping and real transparent alpha.
Each item call attached its own `review/icon-reference.png`, preserving design, proportions, arrangement,
camera and colours. The original turnaround sheet and Larian icons were not attached.
The bag call attached the three final item icons and used turquoise #1E9C9C.

The first leotard had background haze. A background-only edit requested removal of haze, aura,
coloured glow, mist and background pixels, including garment openings, preserving the garment,
white belt, buckle, colours, camera, lighting and silhouette. The later prompts added explicit
clean-cutout wording: alpha 0 outside the subject and in holes and gaps, no haze or ambient glow,
with cool rim light confined to the object's surface. The bag prompt said to ignore RGB beneath
transparent pixels in its input references. No branding, text, body, floor or cast shadow was requested.

## Validation

- PNG headers: all 1024 × 1024, bit depth 8, colour type 6 (RGBA), embedded sRGB profile.
- All four corner pixels in every icon have alpha 0.
- Outputs arrived at 1254 × 1254 despite the requested dimensions. Used the existing icon loader's
  alpha-below-16 cleanup and premultiplied-alpha resizing. The three items use `bg3outfits.icons.scaled`,
  including its colour bleed under clear pixels. The bag's occupied bounds were fitted to 952 pixels
  and centred, also resizing on premultiplied alpha.
- Visually reviewed all four at actual 64 × 64, side by side on dark and light backgrounds.
  The leotard reads as a pink one-piece with a white belt; footwear is white below pink rolled warmers;
  bands read as an oval ring and two short tubes. The bag remains a turquoise barrel duffel with black
  handles and shoulder strap, pink and white contents covering less than half of its front.
- No logos, lettering, slot frames, mannequin, skin or cast shadows visible.
- Ran `python outfit.py strip-metadata` on final icon directories as saved: 0 files needed stripping.
- `python outfit.py strip-metadata --check projects docs`: **0 file(s) carry metadata**.
- `python outfit.py doctor --run`: passed. No Python/build code or package formats changed.

Occupied longer-side measurements below use nonzero alpha. The terry band's solid silhouette
(alpha >= 16) occupies 89.6%, approximately the brief's 90% lower target.

| File | Occupied longer side | SHA-256 |
| --- | --- | --- |
| `projects/aerobics-leotard/art/icon/AerobicsLeotard.png` | 92.6% | `4c6028a16ef5e04055fa22b0b66bdce37f57d916d0cbeb96197eccc3f13ac3b6` |
| `projects/aerobics-footwear/art/icon/HighTopsAndLegWarmers.png` | 93.9% | `de5ebfb8eddcbbedff1b17aa7d8918b1983ae01197629d54e814ce7fae4e8d26` |
| `projects/aerobics-sweatbands/art/icon/HeadbandAndWristbands.png` | 90.1% | `3e3369cff63d1808620574b6248f27a91500bcbaa88f41fa51fb7552e96b8781` |
| `projects/aerobics-leotard/art/container-icon/AerobicsInstructorBag.png` | 93.0% | `982fdc41d67f9016aca36b472d1f8dbecf3bfe17e9eb3ed5fa11779d80a73dda` |

Source art delivery only: no package build, deployment or in-game icon verification performed.

## Terry Headband and Terry Wristbands

2026-11-29. Generated the two separate icons in one session with built-in ImageGen. Image 1 was
each item's [headband](../../aerobics-headband/review/icon-reference.png) or
[wristbands](../../aerobics-wristbands/review/icon-reference.png) render. Image 2 was the finished
[combined set icon](../../aerobics-sweatbands/art/icon/HeadbandAndWristbands.png).

### Prompts

Both calls requested a transparent background and used this shared prompt followed by one subject.

```text
Use case: style-transfer. Create an original semi-realistic painted 3D fantasy game inventory icon.
Deliver one square 1024 × 1024, 8-bit RGBA, sRGB PNG with genuine transparent alpha. Image 1 is the
isolated in-game model render, the reference for silhouette, proportions, arrangement, and camera.
Image 2 is the finished headband-and-wristbands set icon, the reference for pink terry, soft rounded
edges, lighting, and icon style. Make the new icon look as if its subject was taken from the finished
set. Ignore any RGB values under transparent pixels in the references. Match the soft upper-left key,
with faint cool rim light confined to the fabric. Gentle three-quarter view from slightly above and
in front. Tactile, fuzzy, matte looped terry in pale dusty pink (#CE99A7 midtone) with broad readable
forms at 64 × 64. Center the complete subject in the square with its longer dimension at 90–95% of
the canvas, with even opposite margins and no cropping. True alpha 0 in the four corners and throughout
empty areas, including open holes and gaps. Preserve visible cloth on the inner walls. Clean cutout,
no haze, glow, floor, gradient, background pattern, or cast shadow. No text, logos, stripes, frame,
border, watermark, mannequin, body, or skin.
```

```text
Subject: Terry Headband. One single soft padded headband about 4 cm wide, lying level like the
matching band in the set icon. Preserve the oblique oval ring and large clear central opening from
Image 1. Give the front fabric wall the same width and soft rolled edges as the set. Only the
headband. No wristbands.
```

```text
Subject: Terry Wristbands. Exactly two short, thick, hollow padded tubes, about as tall as they are
wide, with the gentle outward flare and subtle fabric folds of Image 1. Stand them upright side by
side, the right one slightly behind, with clear space between the silhouettes and both oval top
openings visible. Both bands use the same terry as the set icon. Only the two wristbands. No headband.
```

### Delivery checks

- Both generations arrived at 1254 × 1254. Applied the builder's alpha cutoff of 16, fitted the
  silhouettes to a centered square, resized on premultiplied alpha and embedded the set's sRGB profile.
- Both final PNGs are 1024 × 1024, 8-bit RGBA with alpha 0 at all four corners. The headband occupies
  93.2% of the canvas along its longer side. The wristbands occupy 93.0%.
- Compared the three icons at 64 × 64 on light and dark backgrounds. The headband reads as one open
  oval, the wristbands as two upright tubes, and the set as both shapes together.
- Verified the metadata strip and the 64 px atlas and four loose DDS icons for each item through
  `build_icon` in temporary staging. In-game verification is pending.
