# Sock Hop Outfit inventory icons: brief for the image model

Two item icons, for the **Sock Hop Dress** (camp clothes, the chest slot) and the **Sock Hop Mary Janes** (camp shoes, the
foot slot). A third icon, for the container that holds them, is a 1950s handbag with a poodle on it and has its own section
below. The method and the delivery rules are the ones Derethee, Aerobics and Y2K used, which worked in game.

## What to deliver

- **Image:** one PNG per icon, **1024 × 1024**, 8-bit RGBA, sRGB.
- **Background:** real transparent alpha, with every corner pixel at alpha 0. If the model can't make real alpha, use a flat
  `#00FF00` background, with no shadow and no gradient. Nothing in the set is green.
- **Framing:** the item is centred and fills about 90–95% of the square along its longer side, with a thin even margin.
- **Consistency:** all three use the same camera and the same lighting. Make them in one session with the shared prompt below.
- **Not wanted:** text, logos, brand marks, a frame, a slot square, a rarity border, a floor, a cast shadow, a watermark, a
  mannequin, a stand, or any body, skin, hair, legs or feet. The game draws its own slot and frame.
- **Readability:** shrink each icon to 64 × 64 before accepting it. They must read as different things by **silhouette** first:
  - the dress: a tall shape, a pink bodice with white fur round the shoulders over a wide black bell skirt with pink dots;
  - the shoes: a low, wide pair of glossy black heeled shoes with white frilly sock tops;
  - the purse: a pastel handbag under one arched handle, a gold clasp along its top and a pink poodle on its front.
- **Where to save them** (the build turns each into the game's icon files; `docs/windows-workflow.md`, "Custom inventory icons"):
  - `projects/sock-hop-dress/art/icon/SockHopDress.png`
  - `projects/sock-hop-shoes/art/icon/SockHopMaryJanes.png`
  - `projects/sock-hop-dress/art/container-icon/SockHopPurse.png`

## Reference images to attach

| Icon | Attach |
|---|---|
| Dress | `projects/sock-hop-dress/review/icon-reference.png` |
| Mary Janes | `projects/sock-hop-shoes/review/icon-reference.png` |
| Purse | `projects/sock-hop/review/purse-layout.png`, `projects/sock-hop/review/purse-emblem.png`, and your two finished item icons |

The item references are renders of the in-game models, alone on transparency, in the requested camera and light, with the
game's textures and default colours (`tools/render_sock_hop_icon_refs.py`; a 64 px copy is beside each). Give the model the
matching one with each prompt. Ask it to keep the item's design, proportions and colours while painting it in the icon style.

The dress is rendered as worn by an invisible figure, so the neck scarf floats above the collar, where her neck would be.
Keep it there. The shoes stand on the body 20 cm apart; their render shows them side by side as a pair, as shoes are shown
for sale.

Don't attach the turnaround sheet (it shows a person). The purse's sketches are drawn from shapes
(`tools/draw_sock_hop_purse.py`); they show where things go and their colours, not the finished look.

## Shared prompt (every icon)

> Original semi-realistic painted 3D fantasy game item icon. One isolated clothing item, centred in a square, in a gentle
> three-quarter view from slightly above and in front. Faithful to the attached reference render's design, proportions and
> colours. Tactile, believable materials. Strong silhouette and broad shapes that remain readable at 64 x 64. Soft upper-left
> key light, faint cool rim light, the item's own colours. Genuine transparent alpha with no floor or background. No text,
> logo, brand marks, frame, slot square, shadow, watermark, mannequin, body, skin, or copied game icon.

## Subject lines (add one to the shared prompt)

The colours are what the game's maps give at the default dye, measured on each material where it is neither in a fold nor
hidden (a flat render of the stage-6 maps). Highlights will paint lighter.

**Sock Hop Dress:**

> Subject: a 1950s sock hop dress, shown as if worn by an invisible figure (hollow inside, no body), from the neck scarf to
> the hem:
>
> - **Top:** a fitted pink (`#F9AEC1`) off-the-shoulder top in soft, slightly fuzzy angora knit, with short cap sleeves.
>   Matte, not shiny.
> - **Collar:** a wide, plush rolled collar of long-pile white faux fur (`#E6E5E5`) all round the off-shoulder neckline.
> - **Neck scarf:** a small black (`#211F21`) crepe-satin neck scarf with little pink dots (`#E7A1B2`), round the neck above
>   the collar, tied at the front in a small square knot with two short pointed ends. It has soft volume, a little sheen and
>   fine creases, not a flat ribbon.
> - **Belt:** a wide black leather belt (`#1A1A1A`) at the waist, with a plain black rectangular buckle at the front.
> - **Skirt:** a full black (`#211F21`) felt circle skirt that flares wide to below the knee, with pink polka dots (`#E7A1B2`)
>   in a diagonal grid. On its front, to one side, a pink felt poodle appliqué (`#F4AABC`) in profile: curly pom-pom fur, a
>   black collar with little studs, and a thin pink leash running up to the waistband. A narrow white lace edge (`#EDEDED`)
>   peeks out at the hem.
>
> One poodle only. Keep the dots smaller and closer on the scarf than on the skirt.

**Sock Hop Mary Janes:**

> Subject: a pair of 1950s Mary Jane shoes worn with white ankle socks, shown as if worn by invisible feet (the socks hollow at
> the top, no legs), standing side by side, one slightly behind the other:
>
> - **Shoes:** glossy black patent leather (`#1A1A1A`, with crisp white highlights) Mary Janes with a round toe, a chunky
>   block heel and a low platform sole. One narrow strap over the instep, fastened on the outer side with a small rectangular
>   brass buckle (`#C4B19D`).
> - **Socks:** white cotton ankle socks (`#EDEEED`) with a ribbed, folded-down cuff, and a white eyelet lace ruffle (`#E8E8E8`)
>   round the ankle, standing out above the shoe.
>
> Both shoes and both socks show. No logos, no laces, no bows.

## The purse

This is the container in the Tutorial Chest that holds the two items. Today the build gives it the vanilla backpack icon. You
asked for "a period-correct purse that has a little poodle emblem on it" (2026-11-27).

**Container:** a structured 1950s top-handle frame handbag: a trapezoid body, wider at the bottom, in smooth pastel leather,
one arched handle in the same leather, and a gold metal frame along its top that opens with a kiss-lock clasp (two small gold
balls that twist past each other). It stands open, and the outfit comes out of it.

**Colour:** three period pastels are in `purse-sketch.png`, each with its 64 px copy in the bag's dusty pink slot frame:
1 mint, 2 powder blue, 3 butter yellow [all mine]. Each stands apart from the dress's pink, black and white and from the pink
frame. **My pick is 1, mint**, which the layout shows; it is also the farthest from Derethee's and Y2K's containers. Tell me
another and I redraw the layout in it (`python tools/draw_sock_hop_purse.py --variant=blue`).

**Emblem:** a little pink felt poodle appliqué in profile, the same pink as the skirt's poodle, with a pale felt edge, a darker
pink stitched outline and a tiny black collar set with three rhinestones. It is our own drawing (`purse-emblem.png`).

**Same delivery rules as the item icons**, with these differences:

- **Framing:** the purse and what comes out of it fill about 90–95% of the square together. The purse is the larger shape. The
  clothes come out of the open top under the handle; they don't hang over the front, so that the poodle and most of the bag
  stay visible.
- **Emblem size:** the poodle is about a third of the square's width, centred on the bag's front. Its head, pom-poms and
  collar must survive at 64 px.
- **Readability at 64 px:** it must read as "a mint handbag with a pink poodle and clothes in it". Put it beside the two item
  icons, and beside Derethee's wicker basket, the Aerobics turquoise gym bag and the Y2K pink fuzzy purse: it must not look
  like any of them.
- **Must not look like** the vanilla backpack, the Camp Supply Sack or a coin purse, nor like any brand's character or logo.

**Subject line** (add it to the shared prompt, replacing "One isolated clothing item" with "One container with its contents",
and "the attached reference render's" with "the attached layout sketch's"):

> Subject: a 1950s structured top-handle frame handbag in smooth mint green leather (`#8ED3BD`, shading to `#5FA992`), with
> one arched handle of the same leather and a polished gold frame along its open top (`#D8B45C`), with a kiss-lock clasp of
> two small gold balls. Centred on its front, a felt appliqué exactly like the attached emblem: a cute pink poodle in profile
> (`#F5AEBE`) with pom-poms on its head, chest, hips, ankles and tail, a darker pink stitched outline (`#C0607F`), a pale felt
> edge and a tiny black collar with three rhinestones. Coming out of the open top, the same items as the attached icons: on
> the left, the pink fuzzy top with its white fur collar; in the middle, a fold of the black skirt with pink polka dots; on the
> right, one glossy black Mary Jane in its white frilly sock, its toe out over the rim. The bag is the larger shape. No other
> characters, no bow, no lettering, no body.

**Where to save it:** `projects/sock-hop-dress/art/container-icon/SockHopPurse.png`. The container belongs to
`sock-hop-dress`, the bundle's first item, so the build makes it `Item_LOOT_SockHopDress_Bag`. Its in-game name is still
"Sock Hop Test Bag"; I set its name and text at the text stage (my suggestion: "Sock Hop Poodle Purse"). Like every bag, it
gets the dusty pink frame (`#CE84A2`) in its slot.

## After generating

- Look at each icon at 64 px, and check its corners are transparent.
- Check every piece against the in-game item. The dress has one poodle, one belt with one buckle, short cap sleeves, the
  scarf with one knot and two ends, and lace only at the hem. The shoes have one strap and one buckle each, block heels and
  round toes, and the lace ruffle on the socks. The purse has one handle, a two-ball clasp and one poodle.
- Keep only the final PNGs in the repo; drafts stay out. I strip each PNG's metadata as it arrives
  (`python outfit.py strip-metadata`).
- The conversion follows Bagception's lessons, which the build applies: resize on premultiplied alpha, bleed colour into the
  clear pixels, and compress with texconv.
