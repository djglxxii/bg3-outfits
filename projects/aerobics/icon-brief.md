# Aerobics Instructor Outfit inventory icons: brief for the image model

Three item icons, for the **Aerobics Leotard** (camp body), the **High-Tops and Leg Warmers**
(camp shoes) and the **Headband and Wristbands** (Underwear slot). A fourth icon, for the
**Aerobics Instructor Bag** that holds them, is a gym bag and has its own section below. The
method and the delivery rules are Derethee's (`projects/dorothy/icon-brief.md`), which worked in
game.

## What to deliver

- **Image:** one PNG per item, **1024 × 1024**, 8-bit RGBA, sRGB.
- **Background:** real transparent alpha, with every corner pixel at alpha 0. If the model can't
  make real alpha, use a flat `#00FF00` background, with no shadow and no gradient. None of the
  three items is green.
- **Framing:** the item is centred and fills about 90–95% of the square along its longer side,
  with a thin even margin.
- **Consistency:** all three use the same camera and the same lighting. Make them in one session
  with the shared prompt below.
- **Not wanted:** text, logos, brand stripes, a frame, a slot square, a rarity border, a floor, a
  cast shadow, a watermark, a mannequin, a stand, or any body, skin, legs or feet. The game draws
  its own slot and rarity frame.
- **Readability:** shrink each icon to 64 × 64 before accepting it. All three items are pale pink
  and white, so they must read as different things by **silhouette** first:
  - the leotard: a one-piece body shape, mostly pink, with a white belt across it;
  - the high-tops: a pair of white shoes under pink tubes, white below and pink above;
  - the bands: a pink ring and two short pink tubes, all pink.
- **Where to save them** (the build turns each into the game's icon files; see
  `docs/windows-workflow.md`, "Custom inventory icons"):
  - `projects/aerobics-leotard/art/icon/AerobicsLeotard.png`
  - `projects/aerobics-footwear/art/icon/HighTopsAndLegWarmers.png`
  - `projects/aerobics-sweatbands/art/icon/HeadbandAndWristbands.png`

## Reference images to attach

Renders of the in-game models are each project's `review/icon-reference.png`, with a 64 px copy
beside it (`icon-reference-64.png`). They show the item alone on transparency, in the requested
camera and lighting, with the textures and default colours the game uses
(`tools/render_aerobics_icon_refs.py`). Give the model the matching render with each prompt, and
ask it to keep that item's design, proportions and colours while painting it in the icon style.

The headband and wristbands sit far apart on the body, so their render shows them as a set: the
headband lying level and the two wristbands standing in front of it. They are the game's own
meshes, moved and turned whole; nothing is reshaped.

Don't attach the original turnaround sheet. Its colours aren't the game's: the sheet has a hot-pink
leotard and a purple belt, while the game's defaults are the pale Heartwarder pink and a white
belt.

## Shared prompt (every icon)

> Original semi-realistic painted 3D fantasy game item icon. One isolated clothing item, centred
> in a square, in a gentle three-quarter view from slightly above and in front. Faithful to the
> attached reference render's design, proportions and colours. Tactile, believable materials.
> Strong silhouette and broad shapes that remain readable at 64 x 64. Soft upper-left key light,
> faint cool rim light, the item's own colours. Genuine transparent alpha with no floor or
> background. No text, logo, brand stripes, frame, slot square, shadow, watermark, mannequin,
> body, skin, or copied BG3 icon.

## Subject lines (add one to the shared prompt)

The colours are the in-game mid-tones: the texture's tone times the default dye, measured from
each item's texture report. All the pinks are one dye, the Faerun Colors mod's Heartwarder; they
differ only by how much each fabric's texture shades it. Highlights will paint lighter.

**Aerobics Leotard** (attach `projects/aerobics-leotard/review/icon-reference.png`):

> Subject: a 1980s aerobics leotard shown as if worn by an invisible figure (hollow inside, no
> body), seen from the shoulders to the top of the thighs:
>
> - **Leotard:** pale pink cotton-spandex jersey (`#EFB3C2`), skin-tight and smooth, with a soft
>   sheen rather than a wet-look gloss. Wide tank straps, a deep V neckline that drops below the
>   bust, and deep armholes.
> - **Leg openings:** cut very high, rising at the hips to just under the belt, down to a narrow
>   crotch.
> - **Belt:** a glossy white vinyl belt (`#D8D8D8`), about 3 cm wide, at the natural waist, with a
>   small rectangular off-white slide buckle (`#DCD7CD`) at the centre front.
>
> Overall: pale pink with a white belt.

**High-Tops and Leg Warmers** (attach `projects/aerobics-footwear/review/icon-reference.png`):

> Subject: a pair of white leather high-top sneakers worn with pink leg warmers, standing side by
> side as if on invisible legs (hollow, no legs or feet), the far one slightly behind.
>
> - **Sneakers:** smooth white leather (`#D8D8D8`) with a toe cap, a stitched overlay panel and a
>   heel counter. White flat laces criss-cross through silver eyelets (`#B0B0B0`). A padded tongue
>   top with a small plain tag stands in front of the warmer.
> - **Sole:** a chunky off-white cupsole (`#DCD7CD`) with a groove line round the side, and a thin
>   light-grey outsole band at the bottom.
> - **Leg warmers:** bulky pale pink rib-knit tubes (`#C4929E`), with a flat cuff at the top and
>   six uneven, scrunched rolls below it, flaring over the shoe collars down to the lacing.
>
> No logos, stripes or lettering on the shoes.

**Headband and Wristbands** (attach `projects/aerobics-sweatbands/review/icon-reference.png`):

> Subject: a matching set of pale pink terry-cloth sweatbands (`#CE99A7`):
>
> - **Headband:** a soft, padded ring about 4 cm wide, lying level as if round an invisible head,
>   seen from above so it reads as an oval ring.
> - **Wristbands:** two short, thick, padded tubes of the same terry, about as tall as they are
>   wide, standing upright in front of the headband.
>
> Fuzzy, matte, looped terry with soft rounded edges. No logos, stripes or lettering.

## Terry Headband and Terry Wristbands (added 2026-11-29)

Two more items hold the same pieces as the set, so a player can wear one without the other. Each needs
its own icon. The same rules apply as for the three items above.

- **Match the set's icon.** Attach the finished set icon,
  `projects/aerobics-sweatbands/art/icon/HeadbandAndWristbands.png`, with each prompt and ask for
  the same terry, pink, lighting and camera. The new icons should look as if they were cut from it.
- **Readability at 64 px:** the three icons must tell apart. The headband alone is one oval ring, the
  wristbands are two short tubes, and the set shows both together.
- **Where to save them:**
  - `projects/aerobics-headband/art/icon/TerryHeadband.png`
  - `projects/aerobics-wristbands/art/icon/TerryWristbands.png`

**Terry Headband** (attach `projects/aerobics-headband/review/icon-reference.png` and the set icon):

> Subject: one pale pink terry-cloth headband (`#CE99A7`), the same headband as in the attached set
> icon: a soft, padded ring about 4 cm wide, lying level as if round an invisible head, seen from
> above so it reads as an oval ring. Fuzzy, matte, looped terry with soft rounded edges. No
> wristbands, no logos, stripes or lettering.

**Terry Wristbands** (attach `projects/aerobics-wristbands/review/icon-reference.png` and the set
icon):

> Subject: a pair of pale pink terry-cloth wristbands (`#CE99A7`), the same wristbands as in the
> attached set icon: two short, thick, padded tubes, about as tall as they are wide, standing
> upright side by side, the right one slightly behind. Fuzzy, matte, looped terry with soft rounded
> edges. No headband, no logos, stripes or lettering.

## The Aerobics Instructor Bag

This is the container in the Tutorial Chest that holds the three items. Today it shows the vanilla
backpack icon (`Item_LOOT_GEN_Backpack_C_Posed_A`). You asked for a gym bag. As with Derethee's
basket, the outfit spills out of it, so the player can tell the set is inside before opening it.

**Container** [mine, apart from the gym bag]: a 1980s nylon barrel duffel, the round-ended gym
holdall. Its top zip is open, with white piping along its seams, black webbing carry handles and a
black shoulder strap. **Colour: turquoise (`#1E9C9C`).** The three item icons are all pale pink and
white, so the bag's colour is what sets it apart at 64 px. Turquoise is pink's complement and the
classic 1980s pairing with it, and it keeps the pink contents easy to see. If you'd rather, purple
(`#5E3A8C`) fits the period too. It also brings back the reference sheet's purple accent, but at
64 px it sits closer to the pink.

**Same delivery rules as the item icons** (one PNG, 1024 × 1024, real alpha, clear corners, no
text, no shadow, no floor), with these differences:

- **Background fallback:** if the model can't make real alpha, use a flat `#0000FF` background, not
  green: green is too close to the turquoise.
- **Framing:** the bag and what spills from it fill about 90–95% of the square together. The bag is
  the base and the larger shape. The clothes sit on top and at the open end, covering no more than
  about the front half of the bag [mine]. If they cover more, the icon reads as a fourth clothing
  item.
- **Readability at 64 px:** it must read as "a gym bag full of the outfit". The barrel shape, the
  handles and the turquoise must survive, with pale pink and white on top. Put it next to the three
  item icons at 64 px: it must not look like any of them.
- **Must not look like** the vanilla backpack, the Camp Supply Sack or a coin purse. No brand marks:
  no swoosh, no three stripes, no lettering.

**References to attach:** your own three item icons, once they're made, for the style and for the
items' designs. Don't attach Larian's icons.

**Subject line** (add it to the shared prompt, replacing "One isolated clothing item" with "One
container with its contents"):

> Subject: a 1980s turquoise nylon barrel gym bag (`#1E9C9C` in the mid-tones) with white piping
> along its seams, black webbing carry handles and a black shoulder strap, lying on its side, seen
> from slightly above and in front, its top zip open. Spilling from the opening, the same items as
> the attached icons: the pale pink leotard (`#EFB3C2`) with its white belt, draped over the front
> edge; one white leather high-top sneaker with its pale pink scrunched leg warmer, leaning out of
> the open end; and the pale pink terry headband (`#CE99A7`) hooked over a handle. The bag is the
> larger shape; the clothes sit on top. No logos, no lettering, no body.

For purple instead, replace "turquoise" and `#1E9C9C` with "purple" and `#5E3A8C`. Its background
fallback is `#00FF00`, because blue is too close to the purple.

**Where to save it:** `projects/aerobics-leotard/art/container-icon/AerobicsInstructorBag.png`.
The bag belongs to `aerobics-leotard`, whose `loot.json` defines it. The build makes it
`Item_LOOT_AerobicsLeotard_Bag`. Its in-game name stays "Aerobics Instructor Bag" for now. Renaming
it (say, to a gym bag) is for the text stage.

## After generating

- Look at each icon at 64 px, and check its corners are transparent.
- Check every piece against the in-game item. The leotard's belt is white, not purple. The pink is
  pale, not hot pink. The shoes carry no logos, and each warmer has its rolls.
- Keep only the final PNGs in the repo; drafts stay out. I strip each PNG's metadata as it arrives
  (`python outfit.py strip-metadata`).
- The conversion follows Bagception's lessons, which the build applies: resize on premultiplied
  alpha, bleed colour into the clear pixels, and compress with texconv.
