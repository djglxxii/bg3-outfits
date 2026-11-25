# Y2K Street Outfit inventory icons: brief for the image model

Three item icons, for the **Cropped Lettuce-Hem Tee** (camp body), the **Cargo Jeans and Sneakers** (camp shoes) and the
**Sunglasses and Waist Chain** (Underwear slot). A fourth icon, for the container that holds them, is a fuzzy purse and has
its own section below. The method and the delivery rules are Derethee's and Aerobics', which worked in game.

## What to deliver

- **Image:** one PNG per icon, **1024 × 1024**, 8-bit RGBA, sRGB.
- **Background:** real transparent alpha, with every corner pixel at alpha 0. If the model can't make real alpha, use a flat
  `#00FF00` background, with no shadow and no gradient. Nothing in the set is green.
- **Framing:** the item is centred and fills about 90–95% of the square along its longer side, with a thin even margin.
- **Consistency:** all four use the same camera and the same lighting. Make them in one session with the shared prompt below.
- **Not wanted:** text, logos, brand marks, a frame, a slot square, a rarity border, a floor, a cast shadow, a watermark, a
  mannequin, a stand, or any body, skin, hair, legs or feet. The game draws its own slot and rarity frame.
- **Readability:** shrink each icon to 64 × 64 before accepting it. They must read as different things by **silhouette** first:
  - the tee: a short, wide, all-white shape with a scalloped lower edge;
  - the jeans: a tall grey shape with boxy thigh pockets, white shoes at the bottom;
  - the sunglasses: two dark ovals over a gold loop;
  - the purse: a fuzzy pink-and-white box under a tall silver handle, with a purple face on it.
- **Where to save them** (the build turns each into the game's icon files; `docs/windows-workflow.md`, "Custom inventory icons"):
  - `projects/y2k-tee/art/icon/CroppedLettuceHemTee.png`
  - `projects/y2k-jeans/art/icon/CargoJeansAndSneakers.png`
  - `projects/y2k-accessories/art/icon/SunglassesAndWaistChain.png`
  - `projects/y2k-tee/art/container-icon/Y2KStreetPurse.png`

## Reference images to attach

| Icon | Attach |
|---|---|
| Tee | `projects/y2k-tee/review/icon-reference.png` |
| Jeans and sneakers | `projects/y2k-jeans/review/icon-reference.png` |
| Sunglasses and chain | `projects/y2k-accessories/review/icon-reference.png` |
| Purse | `projects/y2k/review/purse-layout.png`, `projects/y2k/review/purse-emblem.png`, and your three finished item icons |

The item references are renders of the in-game models, alone on transparency, in the requested camera and light, with the
game's textures and default colours (`tools/render_y2k_icon_refs.py`; a 64 px copy is beside each). Give the model the
matching one with each prompt. Ask it to keep the item's design, proportions and colours while painting it in the icon style.

The sunglasses and the chain sit far apart on the body, so their render shows them as a set. The chain is coiled in two
loops, with its real thickness and length. It is too thin for 64 px, so its subject line asks for a thicker one.

Don't attach the turnaround sheet (it shows a person) or the purse photo you sent me (it shows a brand's character). The
purse's two sketches replace it; I drew them from shapes (`tools/draw_y2k_purse.py`).

## Shared prompt (every icon)

> Original semi-realistic painted 3D fantasy game item icon. One isolated clothing item, centred in a square, in a gentle
> three-quarter view from slightly above and in front. Faithful to the attached reference render's design, proportions and
> colours. Tactile, believable materials. Strong silhouette and broad shapes that remain readable at 64 x 64. Soft upper-left
> key light, faint cool rim light, the item's own colours. Genuine transparent alpha with no floor or background. No text,
> logo, brand marks, frame, slot square, shadow, watermark, mannequin, body, skin, or copied game icon.

## Subject lines (add one to the shared prompt)

The colours are what the game's maps give at the default dye, measured on the part of each material that is neither in a
fold nor hidden. Highlights will paint lighter.

**Cropped Lettuce-Hem Tee:**

> Subject: a fitted white cropped T-shirt (`#E3E2E8`), shown as if worn by an invisible figure (hollow inside, no body), from
> the neck to just under the bust line:
>
> - **Cloth:** soft, matte cotton jersey with a few soft horizontal folds under the bust. Not shiny, not leathery, not ribbed.
> - **Neck:** a round crew neck with a narrow ribbed neckband.
> - **Sleeves:** short cap sleeves with a plain stitched hem.
> - **Lower edge:** a lettuce hem, a small wavy, ruffled edge with a fine rolled overlock. It ends above the waist.
>
> Plain white: no print, no pocket. Paint the folds and edges in cool light grey, so that the white keeps its form.

**Cargo Jeans and Sneakers:**

> Subject: a pair of very baggy washed grey cargo jeans stacked over chunky sneakers, shown as if worn by invisible legs
> (hollow, no body), from the waistband to the soles:
>
> - **Denim:** washed mid grey (`#808284`), faded to `#8E8F90` on the thighs and knees, `#47484B` deep in the folds, with a
>   faint cool cast. Fine visible twill. Light whiskers at the hips. Tan topstitching (`#A59988`).
> - **Cut:** fitted at the hips and seat, then very wide straight legs. A curved seam across each knee. The hems pile up in
>   thick soft folds over the shoes.
> - **Pockets:** a boxy cargo pocket with a flap on the outside of each thigh, two curved front pockets, belt loops, one dull
>   silver button (`#9F9B94`) and small rivets.
> - **Sneakers:** chunky dad sneakers. White leather panels (`#D3D4D5`), taupe suede overlays (`#9D918A`), off-white flat
>   laces, and a thick sculpted off-white sole (`#DDD9D3`).
>
> Both legs and both shoes show. No logos on the shoes.

**Sunglasses and Waist Chain:**

> Subject: a matching set of a pair of sunglasses and a gold waist chain. The sunglasses stand open on an invisible surface,
> seen from the front, filling about 85% of the square's width. The chain lies round their front in two loose loops:
>
> - **Sunglasses:** small, narrow oval lenses in a thin gunmetal wire frame (`#6D6663`), with round hinge knobs, clear nose
>   pads and thin straight temples that hook at the ends. The lenses are dark brown tinted glass (`#402416`) with one soft
>   highlight each, the chain showing faintly through them.
> - **Chain:** a thin two-strand twisted rope chain in polished yellow gold (`#E5C68F`, with warm darker shadows).
>
> Draw the wire frame and the chain about twice as thick as in the reference, and the temples shorter in perspective, so that
> they read at 64 x 64. Put the cool rim light along the frame, so that it stays visible on a dark background. The lenses are
> painted solid (no transparency in the image).

## The purse

This is the container in the Tutorial Chest that holds the three items. Today it would show the vanilla backpack icon
(`Item_LOOT_GEN_Backpack_C_Posed_A`). You asked for a fuzzy purse like your photo, without its emblem and with a mind flayer
head instead, and picked sketch 1: half white fur, the deep purple head, no robe collar (2026-11-24).

**Container:** a small barrel-shaped handbag in pink-and-white faux fur, with two tall silver braided handles and two silver
straps down the front, three pink gems on each. From your photo: the fur, the handles, the straps and the gems. Mine: the
white patches as hearts in rows, the gems cut as hexagons (a nod to the d20), the dark stitching round the emblem, and a plain
pink area behind it so that the purple stands out from the white.

**Emblem:** a cute embroidered mind flayer face: a tall ridged purple skull, two large pale glowing eyes, pink cheeks and four
curling tentacles. It is our own drawing (`purse-emblem.png`).

**Same delivery rules as the item icons**, with these differences:

- **Framing:** the purse and what spills from it fill about 90–95% of the square together. The purse is the larger shape. The
  clothes come out of the open top between and beside the handles; they don't hang over the front, so that the emblem and at
  least two thirds of the fur stay visible.
- **White on white:** half of the fur is white, and so is the tee. In the layout the tee stands against the grey jeans and the
  purse's dark inside, with a grey shadow line where it meets the fur. At 64 px it must not melt into the fur.
- **Emblem size:** about a quarter of the square's width, between the straps. Its eyes must survive at 64 px.
- **Readability at 64 px:** it must read as "a pink fuzzy purse with a purple face and clothes in it". Put it beside the three
  item icons, and beside Derethee's wicker basket and the Aerobics turquoise gym bag: it must not look like any of them.
- **Must not look like** the vanilla backpack, the Camp Supply Sack or a coin purse, nor like any brand's character: no cat
  face, no bow, no whiskers.

**Subject line** (add it to the shared prompt, replacing "One isolated clothing item" with "One container with its contents",
and "the attached reference render's" with "the attached layout sketch's"):

> Subject: a small barrel-shaped Y2K handbag in plush long-pile faux fur, hot pink (`#D2487F`) with rows of white hearts
> (`#EFE7E6`), about half pink and half white, its top open. Two tall arched braided silver handles, and two glossy silver
> straps (`#C9CBD2`) running down the front from the handles, each set with three faceted hexagonal pink gems (`#E77AA8`).
> Centred on the front between the straps, on plain pink fur, an embroidered felt badge exactly like the attached emblem: a
> cute mind flayer face with a tall ridged purple skull (`#6C3E9E`), two large pale glowing eyes (`#CFF3F0`), pink cheeks and
> four curling tentacles, with a dark plum stitched outline and a thin pale pink edge. Coming out of the open top, the same
> items as the attached icons: on the left, folded washed grey jeans with a cargo pocket; in the middle, the white cropped tee,
> its wavy hem showing; on the right, one chunky white and taupe sneaker, toe up. The dark oval sunglasses are hooked over the
> front rim, and the gold chain hangs in a loop over the rim at the right. The bag is the larger shape. No other characters, no
> bow, no lettering, no body.

**Where to save it:** `projects/y2k-tee/art/container-icon/Y2KStreetPurse.png`. The container will belong to `y2k-tee`, the
bundle's first item, so the build makes it `Item_LOOT_Y2KTee_Bag`. Its in-game name is "Y2K Street Handbag" (your rename,
2026-11-25; first "Y2K Street Purse"). I create the container itself (`loot.json`, its text and handles) at the text stage.

## After generating

- Look at each icon at 64 px, and check its corners are transparent.
- Check every piece against the in-game item. The tee is plain, with one wavy hem at the bottom and plain sleeve hems. The
  jeans have one cargo pocket per thigh, one button and a knee seam on each leg. The sneakers carry no logos. The lenses are
  oval and brown, not black. The purse has two handles, two straps, six gems and a face with two eyes and four tentacles.
- Keep only the final PNGs in the repo; drafts stay out. I strip each PNG's metadata as it arrives
  (`python outfit.py strip-metadata`).
- The conversion follows Bagception's lessons, which the build applies: resize on premultiplied alpha, bleed colour into the
  clear pixels, and compress with texconv.
