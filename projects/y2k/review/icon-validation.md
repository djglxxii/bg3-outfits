# Y2K icon validation

2026-11-24. Artwork follows [the icon brief](../icon-brief.md), using built-in
image generation with the matching in-game item render; the tee also supplies
the shared finish/lighting reference for the other item icons. Purse inputs are
the two authored sketches and all three finished item icons.

## Delivery checks

All four generated files measured 1254 × 1254 [measured], despite requesting
1024 × 1024. Their C2PA chunks were stripped on arrival. Alpha below 16 was cleared,
following the existing builder threshold, before cropping to visible content,
resizing on premultiplied alpha and centring each subject in a 1024 px square.
The long side occupies 952 px (93.0%) with 36 px margins [measured]. Final PNGs
embed the sRGB colour profile and contain 8-bit RGBA pixels (PNG colour type 6).
Every corner is alpha 0; every outside edge is fully transparent [measured].
`python outfit.py strip-metadata --check projects docs` reported
`0 file(s) carry metadata`. `git diff --check` found no whitespace errors.

| Final | Visible alpha bounds, exclusive right/bottom [measured] |
| --- | --- |
| [Tee](../../y2k-tee/art/icon/CroppedLettuceHemTee.png) | (36, 117)–(988, 907) |
| [Jeans and sneakers](../../y2k-jeans/art/icon/CargoJeansAndSneakers.png) | (287, 36)–(737, 988) |
| [Sunglasses and chain](../../y2k-accessories/art/icon/SunglassesAndWaistChain.png) | (36, 259)–(988, 764) |
| [Purse](../../y2k-tee/art/container-icon/Y2KStreetPurse.png) | (36, 36)–(987, 988) |

## Visual review

Inspected the matching in-game model renders and each full-size final, then all
four at actual 64 × 64 on dark and light backgrounds [reviewed]. The tee reads as
a short white shirt, the jeans as tall grey cargo trousers over pale sneakers,
and the accessories as brown oval lenses over two gold rope loops. Sleeve hems
are plain, the tee's bottom is wavy, both thigh cargo pockets and knee seams show,
there is one waistband button, and the sneakers carry no logos.

The purse shows two braided silver handles, two front straps, three hexagonal
gems per strap, and a purple face with two pale eyes and four curled tentacles
[reviewed]. Its clothes emerge from the top, leaving the front clear. The tee's
grey edge and adjacent denim keep it distinct from the fur. At 64 px the face's
eyes remain visible and the overall image reads as a pink fuzzy purse containing
clothes. Compared side by side with Derethee's wicker basket and Aerobics' turquoise
gym bag at 64 px, its colour, fur and face remain distinct [reviewed].

Only the four final icon PNGs were added to authored art. Generated originals,
resizing scripts and inspection sheets remain outside the repository under
`C:/Users/djgLXXII/.codex/generated_images/01a210f0-f7c8-7403-9f75-300d66a1da2b/`.
The [prompt record](icon-prompts.md) preserves the inputs and exact generation
prompts. No manifest, delivery container, build or installation was changed;
the brief reserves container text and identity creation for the text stage.
This is an artwork review, not an in-game verification.
