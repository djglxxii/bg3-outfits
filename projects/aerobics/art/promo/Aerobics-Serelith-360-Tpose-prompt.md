# Serelith aerobics turnaround: generation record

Created 2026-11-23 with the built-in image generation tool, following
[the screenshot turnaround workflow](../../../../docs/screenshot-turnaround-workflow.md).
The user explicitly selected Serelith's latest saved appearance.

## Inputs, in order

1. `reference/game/aerobics-promo/save-latest/owner-131-portrait.webp` — actual saved portrait; face, colours and identity.
2. `projects/dorothy/art/promo/Derethee-360-Tpose.png` — four-view layout and pose only.
3. `reference/game/aerobics-promo/Aerobics-clothing-references.png` — the three current item reference renders composed into one sheet.
4. `reference/game/aerobics-promo/Serelith-current-hair-shape.png` — extracted Seria head and EF_Pony4 hair geometry, untextured, in four views; shape only.

The clothing sheet uses `projects/aerobics-leotard/review/icon-reference.png`,
`projects/aerobics-footwear/review/icon-reference.png` and
`projects/aerobics-sweatbands/review/icon-reference.png`.
Combining these technical references keeps the image input count below the
tool's five-image limit. No generation was performed by the failed six-input call.

## Save and identity

Save: `Garlorn-2523126191036__Campsite - 8h 53m`, SaveTime `1795473148`.
Serelith: runtime entity `ea16f301-49e6-f443-02b7-da38b67e3fdc`, owner 131,
creation-name row 5, appearance row 6, custom-icon row 5. The current portrait,
appearance and name were joined through their component owner lists.
Her current character location matches the High Elf party entry in `SaveInfo.json`.
The save was copied before extraction and the game/profile were not modified.

Saved head visual selection: `560e5132-b68d-40b7-9bc3-7d7d14eba42c`, Seria from
Elven Head Pack. Saved hair selection: `a92615b1-e2f3-4da5-9e12-01fafa2a9b60`,
resolving to visual `8f5fb442-304f-4d8e-90e3-07e2d7558fcb`, `EF_Pony4` from
Tav's Hair Salon (`DFHairPack`). Credit those appearance mods when publishing.
The portrait sets the current pale ivory hair, bangs, makeup, piercings and neck
marking. The geometry reference supplies the high ponytail silhouette.

Full save data, extracted meshes and intermediate renders stay under ignored
`reference/game/`. This is AI-generated promotional artwork guided by the saved
portrait and actual outfit renders, rather than a game screenshot or a final
Blender render. Unseen skin details and precise likeness remain interpretations.
It does not establish in-game fit or animation quality.

## Output

- `Aerobics-Serelith-360-Tpose.png`: original generated wide sheet, 1983 × 793 RGB.
- `Aerobics-Serelith-360-Tpose-1920x1080.png`: bicubic fit to 1920 × 768, centred on a black 1920 × 1080 canvas, 156 px above and below. No cropping or stretching.
- PNG metadata stripped with `python outfit.py strip-metadata projects/aerobics/art/promo`.

Reviewed: all four view labels and directions, complete figures and arm spans,
T-pose, current pale hairstyle and pointed ears, pink leotard/sweatbands/warmers,
white belt and high-tops, scoop back. User likeness approval remains pending.

## Final generation prompt

```text
Use case: identity-preserve / compositing.
Create ONE wide landscape four-view T-pose character turnaround sheet for the Baldur's Gate 3 mod "Aerobics Instructor Outfit". Target 3840 x 1536, approximately 2.5:1. One adult woman, Serelith Moonspire, depicted from four angles in the same outfit.

INPUT ROLES, IN ORDER:
Image 1, the 300x300 saved game portrait: PRIMARY AND EXCLUSIVE FACE/IDENTITY/COLOUR reference for Serelith's LATEST appearance. Preserve this actual adult female elf's distinctive face: long pointed ears, pale warm skin, subtle freckles/skin texture, straight narrow nose, softly defined lips, dark smoky eye makeup, green-grey eyes with dark brows, small blue gemstone ear stud and silver ear piercings. Her current hair is platinum-white/light ivory, NOT auburn. It is pulled into a high ponytail with thick straight bangs across her forehead, two longer face-framing strands near the jaw, and a short-to-shoulder-length layered ponytail behind. Preserve the delicate dark botanical/vine marking visible on the side of her neck in this portrait; do not invent unrelated markings. Her head is the actual Seria elf head in the portrait. Neutral relaxed closed-mouth expression. Remove the portrait's armour and dress her in the aerobics clothes below.
Image 2, the old four-view denim/red-boot sheet: LAYOUT / POSE / STUDIO PRESENTATION ONLY. Reuse its full-body four-view presentation, matched scale and simple background, but replace the woman with Serelith from image 1 and replace ALL the clothing. Do not copy the auburn hair, human ears, denim, corset, stockings, garters, bows or red boots.
Image 3: actual current 3D clothing reference sheet with three panels. LEFT PANEL = PALE PINK LEOTARD AND WHITE BELT. MIDDLE PANEL = WHITE HIGH-TOP SNEAKERS AND PINK LEG WARMERS. RIGHT PANEL = PINK TERRY HEADBAND AND TWO WRISTBANDS, worn on her head and wrists, not displayed separately. Preserve exact shapes, materials and colours. The technical panel headings are not part of the final artwork.
Image 4: extracted actual Serelith hair/head GEOMETRY reference, front/left/back/right. Use ONLY for the head proportions and high ponytail/bangs silhouette from all directions. This is an untextured technical reference with visible flat hair cards; render natural fine hair strands using the portrait's ivory-white colour, not the crude polygons or grey mannequin surface. Do not include this reference sheet or its text in the final artwork.

COMPOSITION AND POSE:
Four complete views in this exact order left-to-right: FRONT, LEFT (nose faces left), BACK, RIGHT (nose faces right). The same adult high-elf woman and the same clothes, consistent standard/slender adult female BG3 Body Type 1 proportions in all views. Front/back need wider spaces for arms; profiles narrower. No overlapping figures. Symmetrical true T-pose: straight upper arms and forearms horizontally extended at shoulder height, palms down, straight legs, naturally separated feet. In true profiles arms point toward/away from the camera and are correctly foreshortened; do not display extra sideways arms. Keep all hands, hair, toes and soles inside frame. Matching height and floor baseline. Neutral straight-on orthographic-style camera, no dramatic wide angle.

OUTFIT INVARIANTS:
A single-piece PALE BLUSH PINK cotton-spandex jersey aerobics leotard, as image 3 LEFT panel (#EFB3C2 midtone). Fitted, opaque, modest fabric with subtle textile weave and soft satin-like fabric sheen, not wet-look latex. Wide tank shoulder straps, a deep V front neckline ending below the bust, deep armholes; a deep rounded U scoop back ending above the waist. High-cut leg openings rising high over the outer hips to just beneath the belt; ordinary leotard seat coverage consistent with image 3 LEFT panel, not a thong. No sleeves, no shorts, no skirt, no tights or stockings; bare thighs and knees.
A narrow glossy WHITE vinyl belt around the natural waist (~3 cm wide), small off-white rectangular slide buckle at centre front. The rear belt is plain white with a small rectangular keeper/slider. Do not turn belt pink/purple or make a huge decorative buckle.
Both feet wear the image-3 MIDDLE-panel clean WHITE LEATHER HIGH-TOP sneakers, rounded toes, white criss-cross flat laces and silver eyelets, padded white tongues with a small blank off-white rectangular tab, chunky off-white cupsoles and thin light-grey outsole edges. No brand logos or stripes, no heels.
PALE DUSTY PINK rib-knit leg warmers over the lower calves, bulky vertical knit ribs and six uneven scrunched rolls below a flat top cuff, flaring slightly over the sneaker collars to the upper lacing. Keep their height and volume as image 3 MIDDLE panel; do not extend them to the knee or cover the whole sneaker.
A matching PALE DUSTY PINK terry-cloth headband (~4 cm wide) around the head/forehead with her bangs and ponytail retained; one matching short thick terry wristband on each wrist. No extra headbands, jewellery or sporting equipment. Retain only saved small ear piercings.

RENDER AND BACKGROUND:
Realistic BG3-style character render, natural adult anatomy and skin, high facial likeness to portrait. Neutral soft studio lighting, readable light pink/white fabrics, detailed hair and knit, no exaggerated glamour makeover. Plain dark charcoal-grey studio backdrop with subtle gradient and minimal soft contact shadows, matching the mood of image 2. Each view fully lit enough to inspect the outfit, especially the scoop back and sneaker soles. Professional clean promotional reference sheet.

TEXT:
Only four small unobtrusive ivory serif labels below the matching figures, exactly "FRONT", "LEFT", "BACK", "RIGHT". No title, logo, border, watermark, reference images or other text.

Preserve identity from image 1 throughout. Maintain consistent facial structure and ponytail in all views. No doll/plastic replacement face. No reinterpretation of the outfit, neon pink, purple belt, athletic brands, props, gym scenery, repeated detached items, extra characters or limbs. This is an illustrated reconstruction guided by actual game portrait and clothing renders, for showing the outfit clearly.
```
