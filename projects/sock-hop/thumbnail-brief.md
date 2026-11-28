# Sock Hop Outfit mod.io thumbnail: brief for the image model

This brief is filled in from the standard template, `docs/modio-thumbnail-template.md`. Its model is Derethee's
items image.

## Before generating (not for the image model)

- **Nothing to attach.** The brief names the four files the model reads and where to save the result. The image tool takes
  five at most.
- **Where it differs from the standard brief:**
  - **The character is Shadowheart,** from your revised pose image (`C:\T\sock-hop-pose.png`, saved 2026-11-27 17:03,
    copied unchanged to `projects/sock-hop/reference/front.png` in place of the earlier one of Serelith, its metadata
    stripped). `projects/sock-hop/review/thumbnail-character.png` is that screenshot with two of the game's button glyphs
    at the bottom edge painted over in the backdrop's colour (neither touched her), and beside it her face with the scarf
    and collar, and her shoes and socks, enlarged. It was made by the ignored
    `temp/sock-hop/thumbnail/make_character_sheet.py`.
  - **Her pose and expression are your screenshot's, unchanged.** You asked for exactly that (2026-11-27: "Don't suggest
    any alterations to her demeanor. just keep the same pose and face expression"), so the brief describes them as they
    are and asks the model to keep them. The earlier brief's slight smile is gone.
  - **She is named** in the brief, and told apart from her dark-haired look, so the model keeps her silver hair and the
    screenshot's face.
  - **Direction, corrected 2026-11-27.** This brief said she turns and looks toward the picture's left. The screenshot
    has her head and her bent arm on the picture's right, so the direction words now follow it. The prompt followed
    the screenshot too, and so does the shipped cover (1.0.0.36).
  - **Two items, two tall panels,** the template's two-item layout. The Mary Janes are low and wide, so the brief asks for
    them large and centred in their panel, not small at its top.
  - **Black on near-black.** The skirt, belt and shoes are black and the template's canvas is near-black brown, so the brief
    asks for a warm rim light on them and a lighter backdrop behind her skirt. Y2K's grey jeans needed the same care.
- **The icons match the outfit as it ships,** but for the scarf's sheen. Both were drawn from renders of the models (the
  scarf of 1.0.0.27, the +25 mm toe of 1.0.0.28). The scarf is matte since 1.0.0.34, so the brief asks for it matte. The
  bloomers turned black in 1.0.0.34 too; neither the icon nor the thumbnail shows them. The icon has no legs to show where the hem falls, and the icon
  brief's "to below the knee" was wrong. On her the brief takes the length from the screenshot: a hand's width above the
  knee.
- **Choices that are mine:**
  - **The tagline:** "Two pieces. One poodle."
  - **The leader line:** from the poodle's collar to the dress panel.
  - **The backdrop:** the standard camp at night, for a series that matches. A lantern-lit dance floor would also suit the
    name; say so if you want it.
  - **The file name** below.

  The colours are the in-game mid-tones from the icon brief, each measured at the default dye. The screenshot looks warmer
  because of the game's light.
- **After generating:** the template's checks apply (Part 1, "After generating"). On her, check that she is the
  screenshot's Shadowheart: silver hair with the braid and the hair ornament, her face, her calm look off to the
  picture's right, and her raised left hand. Then check the scarf (one knot at the front, two short ends), the single
  poodle on the picture's right, the lace at the hem only, and the socks' ruffles.
- **Credits.** Shadowheart wears no appearance mods, so this page has no credit line for Elven Head Pack and Tav's Hair
  Salon (the user, 2026-11-27: "drop the credit line for this page").
- **Once the image is in:** strip it, then rebuild and sync. The build packs it as the Mod Manager logo and the Toolkit sync
  copies it to the project's `thumbnail.png`. Publish Local doesn't need it; Publish does. It replaces the Serelith
  thumbnail at the same path. Release 1.0.0.34 is built and its Toolkit sync is waiting for the game to close: if the new
  image is in by then, rebuild 1.0.0.34 with it first, so one sync carries both.

## The brief (send this part)

> **Create one finished promotional thumbnail for a Baldur's Gate 3 clothing mod: 1920 × 1080 pixels, 16:9
> landscape, sRGB.** It is the mod's cover on mod.io and its card in the game's Mod Manager. It introduces the
> outfit: an example character wearing it on the left; each item of the outfit shown on its own and named, on the
> right; the mod's title at the top.
>
> **Reference files.** Read these four images from the Outfits repository (`C:\src\Outfits`). The paths are relative
> to it.
>
> - **The style and layout reference:** `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png`. It is
>   a finished thumbnail for a different outfit. Copy its layout, gold frame, panels, lettering, colours and
>   lighting. Copy none of its content: not its character, clothes, items, words or backdrop.
> - **The character, wearing the outfit:** `projects/sock-hop/review/thumbnail-character.png`. On the left is a
>   full-length screenshot of her from the front; on the right, her face with the neck scarf and collar, and her shoes
>   and socks, enlarged. Take from it her identity, her pose, her expression, and how each piece fits and sits on her.
>   Ignore the black background and the dim light.
> - **This outfit's items,** one icon per item, in the order listed under "The items":
>
>   1. Sock Hop Dress: `projects/sock-hop-dress/art/icon/SockHopDress.png`
>   2. Sock Hop Mary Janes: `projects/sock-hop-shoes/art/icon/SockHopMaryJanes.png`
>
>   Use them for the item panels. Keep each item's design, proportions, counts and colours exactly. On the character,
>   where an icon and the screenshot differ, follow the screenshot.
>
> **Canvas and frame**
>
> - A very dark, warm, near-black brown background (#110D05 to #1A1008), lit as if by candlelight.
> - A thin gold border inset about 6 px from all four edges, with ornate baroque gold scrollwork in each corner.
>
> **Left: the example character** (the left third, about 0–640 px across)
>
> - Shadowheart, the adult half-elf woman in the character image, exactly as she appears there and recognisably the
>   same person: her face, her slim build, her fair skin, her green eyes and her dark, defined eyebrows. This is her
>   silver-haired look, not her dark-haired one. Her silver-white hair is swept back from her face into a high knot at the
>   crown, held by an ornate silver hair ornament; a long, thick braid falls behind her right shoulder, and loose strands
>   frame her face on both sides. Her pointed half-elf ears show through her hair.
> - She wears the complete outfit and no other clothing, every piece exactly as in the screenshot:
>   - the fitted pink angora top, off the shoulder, with short cap sleeves; her shoulders and collarbones are bare above
>     it;
>   - the white faux-fur collar, a thick plush roll all round the off-shoulder neckline and over the tops of her arms;
>   - the black neck scarf with small pink dots, tied snugly round her throat above the collar, its small knot at the
>     front and two short pointed ends angled down and out;
>   - the wide black belt at her natural waist, with a plain black rectangular buckle;
>   - the black felt circle skirt with pink polka dots, flaring from the belt to a hand's width above her knees, with a
>     narrow white lace edge at the hem. One pink poodle is on the front of the skirt on her left side (the right of the
>     picture), facing the centre, its thin pink leash running up to the belt;
>   - white ankle socks with ribbed, folded cuffs and white eyelet lace ruffles round the ankles;
>   - the glossy black patent Mary Janes, with round toes, block heels, low platforms, and one strap over each instep.
> - Full length, from the top of her hair about 25 px below the image's top edge to her soles about 40 px above
>   the bottom edge. She fills about 95% of the image height, centred about 370 px from the left edge.
> - Her pose and her expression are exactly the screenshot's; keep both as they are. She stands facing the viewer,
>   turned very slightly toward the right of the picture, her feet close together with the toes forward. Her right arm (on
>   the picture's left) hangs straight down beside the skirt, the hand relaxed. Her left arm (on the picture's right) is
>   bent at the elbow, the forearm raised in front of her waist just beside the belt, the hand loosely curled. Her head
>   is turned slightly toward the right of the picture, and she looks off to that side, past the viewer. Her face is calm
>   and composed, lips closed, as in the screenshot.
> - Semi-realistic, like a high-quality in-game character render: natural skin, real fabric, accurate materials.
> - Behind her: a camp at night, in soft focus. It has a tent of deep red and gold fabric, warm hanging lanterns,
>   a wooden chest, ferns and leafy branches, and a patterned rug over flagstones. Keep it in soft focus and low,
>   warm light, so she stands out sharply against it. It darkens to near-black toward the right, where the panels
>   sit.
> - **The black must read.** A warm rim light runs along the edges of the skirt, the belt and the shoes, and the backdrop
>   behind her skirt and legs is a warm mid-brown, clearly lighter than the skirt. The skirt's pink dots, the shoes' white
>   highlights and the skirt's outline stay crisp.
> - One thin gold leader line starts at a small gold dot on the poodle's collar. It curves gently to the left edge of the
>   Sock Hop Dress panel.
>
> **Right: title, tagline and item panels** (about 645–1810 px across)
>
> - **Title** (about 15–105 px from the top, centred over the panels): "Sock Hop Outfit". Use large gilded old-style
>   serif lettering, mixed case and bevelled, from pale highlights (#FEE7B3) through gold (#F6CD86) to amber
>   (#E19F4B). Gold filigree scrolls sweep out from both sides. A dark crimson glow (#230505) sits behind the
>   words.
> - **Tagline** (about 115–155 px from the top): "Two pieces. One poodle.", in a smaller cream serif (#F3E6BA). It sits
>   between two small crimson gems (#C6131C), each set in a gold diamond.
> - **A thin gold rule** about 180 px from the top, under the tagline, with a small gem at its centre.
> - **Item panels**, from about 205 to 1020 px down:
>   - **Layout:** two tall panels side by side, each about 570 px wide and the full height: the Sock Hop Dress on the
>     left, the Sock Hop Mary Janes on the right.
>   - Each panel is a rounded rectangle with corners of about 20 px radius, outlined by a thin gold line. Its
>     inside is a dark brown (#1A1008) with a soft vignette.
>   - In each panel, the item is shown alone and large, as if worn by an invisible body. The dress is hollow and fills
>     the panel's upper part from the scarf to the hem. The pair of shoes stands side by side, one a little behind the
>     other, drawn large across the panel's width and centred in its upper two-thirds. There is no body, skin,
>     mannequin or stand.
>   - Light the items with a soft warm key light from the upper left and a warm rim light, with no floor and no cast
>     shadow. The black skirt, belt and shoes keep clear highlights and edges against the dark panel.
>   - Under each item, its name in a cream serif (#F8E9C5), letters about 40 px tall, centred, on one line. Under the
>     name, a short thin gold rule with a small crimson gem at its centre.
>
> **The items**
>
> 1. **Sock Hop Dress** (the left panel; icon `projects/sock-hop-dress/art/icon/SockHopDress.png`). A 1950s sock hop
>    dress, hollow, from the neck scarf to the hem:
>    - **Top:** a fitted pink (#F9AEC1) off-the-shoulder top in soft, slightly fuzzy angora knit, with short cap sleeves.
>      Matte, not shiny.
>    - **Collar:** a wide, plush rolled collar of long-pile white faux fur (#E6E5E5) all round the off-shoulder neckline.
>    - **Neck scarf:** a small black (#211F21) crepe-satin neck scarf with little pink dots (#E7A1B2), floating above the
>      collar where the neck would be, tied at the front in a small square knot with two short pointed ends. It is matte,
>      not shiny, with soft volume and fine creases. Its dots are smaller and closer than the skirt's.
>    - **Belt:** a wide black leather belt (#1A1A1A) with a plain black rectangular buckle at the front.
>    - **Skirt:** a full black (#211F21) felt circle skirt with pink polka dots (#E7A1B2) in a diagonal grid. On its front,
>      to one side, one pink felt poodle appliqué (#F4AABC) in profile: curly pom-pom fur, a black collar with little
>      studs, and a thin pink leash running up to the waistband. A narrow white lace edge (#EDEDED) at the hem.
> 2. **Sock Hop Mary Janes** (the right panel; icon `projects/sock-hop-shoes/art/icon/SockHopMaryJanes.png`). A pair of
>    1950s Mary Jane shoes worn with white ankle socks, as if on invisible feet, the socks hollow at the top:
>    - **Shoes:** glossy black patent leather (#1A1A1A, with crisp white highlights), round toes, chunky block heels and
>      low platform soles. One narrow strap over each instep, fastened on the outer side with a small rectangular brass
>      buckle (#C4B19D).
>    - **Socks:** white cotton ankle socks (#EDEEED) with a ribbed, folded-down cuff, and a white eyelet lace ruffle
>      (#E8E8E8) round the ankle, standing out above the shoe.
>
> **Text.** Use exactly these words and no others:
>
> - the title, "Sock Hop Outfit";
> - the tagline, "Two pieces. One poodle.";
> - the item names "Sock Hop Dress" and "Sock Hop Mary Janes".
>
> Spell each one exactly as written, with the same capitals and punctuation.
>
> **Avoid:**
>
> - Baldur's Gate 3, Larian or any other logo, watermark or signature;
> - UI buttons, prices and any text that isn't listed above;
> - extra items, extra people, and any change to an item's design, colour or count;
> - a second poodle, a poodle on the back or on both sides, or the leash missing;
> - any change to her pose, her expression, her hair or her face from the screenshot, including a smile or a look at the
>   viewer;
> - clothing or accessories on the character beyond the items and her description, such as a cardigan, gloves,
>   stockings or tights, glasses, a necklace, a bag, or ribbons or bows in her hair;
> - the scarf tied at the side, with long trailing ends, or with a satin shine;
> - saddle shoes, laces, or bows on the shoes;
> - a petticoat showing below the hem beyond the narrow lace edge;
> - the screenshot's black background;
> - bright or busy scenery behind the panels;
> - cast shadows under the items.
>
> **Delivery**
>
> - Save the finished image as `projects/sock-hop/art/modio/SockHopOutfit-items-1920x1080.png`: a 1920 × 1080 PNG,
>   sRGB, at most 8 MB. Create the folder; the image must be the only file in it. Keep drafts in
>   `temp/sock-hop/thumbnail/`, outside Git.
> - Before saving, check every word letter by letter. Look at the image at 320 × 180: the title must read, and
>   the character and every item must be recognisable.
> - After saving, strip its metadata from the repository root:
>   `python outfit.py strip-metadata projects/sock-hop/art/modio/SockHopOutfit-items-1920x1080.png`.
