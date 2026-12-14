# mod.io thumbnail: brief template for the image model

Every outfit's mod.io thumbnail follows one standard (the user, 2026-11-20 and 2026-11-23):

- the mod's title across the top;
- an example character wearing the outfit on the left;
- each item on the right, shown on its own in a gold-framed panel and labelled with its in-game name. Only worn
  items get a panel (the user, 2026-12-03: "only render worn items in the mod.io thumbnail image"). Pieces that are also
  split into their own camp clothes items get no panels of their own: the costume's item shows them (the user,
  2026-12-14, Tangerine Tide's Tee and Skirt). The bag or
  container the items come in, and anything else not worn, gets none (Dragon Officer's first cover had its Kit Bag in
  a panel and was redone; Sock Hop's shows its two items only).

The model is `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png`. The layout, colours and sizes
below were measured from it (2026-11-23).

This file has two parts:

- **Part 1** is for whoever fills the brief in. Don't send it to the image model.
- **Part 2** is the brief itself. Copy it to `projects/<bundle>/thumbnail-brief.md` and replace every `{{FIELD}}`.
  Then hand it to the image model. It names the files to read (the style reference and the outfit's icons) and
  where to save the result, so nothing needs attaching.

## Part 1. Filling it in

### The fields

| Field | What goes in it | Derethee's value |
|---|---|---|
| `{{MOD_TITLE}}` | The mod's name, exactly as in `bundle.json`. It ends in "Outfit". | Derethee Outfit |
| `{{TAGLINE}}` | 3–6 words on what's in the set. Short enough for one line, about 40 characters at most. | One ensemble. Two boot styles. |
| `{{CHARACTER}}` | An original character, described in words: a build that matches the bodies the outfit is fitted for (Body Type 1 is slim, Body Type 3 strong), and hair and expression that suit the outfit. Keep the hair off anything it would hide, such as a headband or a collar. These are your choices: label them as yours. | Derethee: auburn hair with a central braid and two low tied side sections, fair freckled skin, blue-grey eyes, small silver earrings |
| `{{WORN}}` | How each item sits on her body. The icons show the items off the body, so say where each goes, in the items' order: "the headband across her forehead", "the leg warmers scrunched over the shoes". | the vest open over the corset; the stockings held by garters; the red boots |
| `{{BACKDROP}}` | The scene behind the character. Keep the standard unless the outfit belongs somewhere else. Armour might stand on a battlefield, for example. | The standard camp at night (below) |
| `{{LEADER_POINT}}`, `{{LEADER_ITEM}}` | Where the gold leader line starts on the character, and the panel it runs to: the main garment's. | the corset front; Derethee Corset Ensemble |
| `{{PANEL_LAYOUT}}` | The layout sentence for the number of items (next table). | the three-item layout |
| `{{ITEM_LINES}}` | One block per item: its panel, its exact in-game name, its icon's path, and its description with colours. | — |
| `{{ICON_FILES}}` | Each item's icon path, one numbered line per item in the items' order: the item's name, then the one PNG in `projects/<item>/art/icon/`. | 1. Derethee Corset Ensemble: `projects/dorothy-outfit/art/icon/DeretheeCorsetEnsemble.png` (and the two boots) |
| `{{OUTPUT_FILE}}` | Where the image model saves the result: the bundle's `art/modio/`, named `<Mod>-items-1920x1080.png`. | `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png` |
| `{{BUNDLE}}` | The bundle's folder name, for the drafts folder. | `dorothy` |

**The standard backdrop:** a camp at night in soft focus. It has a tent of deep red and gold fabric, warm hanging
lanterns, a wooden chest, ferns and leafy branches, and a patterned rug over flagstones. Arrange it the outfit's own
way, not as in the style reference [mine].

**Item descriptions.** Take them from the project's icon brief, which already lists each piece's cut, material,
counts and mid-tone hex colours (`projects/<bundle>/icon-brief.md`, the subject lines). Name the things a model
tends to change: counts (six buttons), what an item does not have ("no logos, stripes or lettering") and how
pieces stack (the tongue in front of the warmer).

**Names.** Each label is the item's `name` from its `outfit.json`, character for character. Leave the container out:
it is how players get the set, not part of the outfit.

### Panel layouts

The panel area runs from about x 645 to 1810 and y 205 to 1020: about 1165 × 815 px.

| Items | Layout sentence for `{{PANEL_LAYOUT}}` |
|---|---|
| 1 | One large panel fills the whole panel area. |
| 2 | Two tall panels side by side, each about 555 px wide with a 56 px gap, the main garment on the left. The composer builds this layout when the spec lists two items (Dragon Officer's cover). |
| 3 | Derethee's layout: one tall panel on the left, about 490 px wide and the full height, for the main garment. Two panels stacked on the right, each about 615 px wide and 400 px tall, with a 12 px gap. |
| 4 | Four equal panels in a 2 × 2 grid, each about 575 × 400 px, the main garment top left. The composer builds this layout when the spec lists four items (Pop Princess's cover, 2026-12-03). |
| 5–6 | Six panel spaces in a 3 × 2 grid, each about 380 × 400 px, the main garment top left. For five items, leave the last space empty. Check that the labels still read at full size. |

A variant of an item that isn't shown gets a short note in parentheses under its label, in italics: the item's optional fourth field in the composer's spec, as Pop Princess's "(also as the Modest Tee and Skirt)" under the Peekaboo panel (the user, 2026-12-03).

More than six items won't fit. Group pieces that are worn together into one panel, as Derethee's ensemble groups
its vest, corset, shorts and stockings.

### Reference files

The image model reads its references from the repository, at the paths the brief names (the user, 2026-11-23:
"you'll point the image model instructions to where the location of the icons exist for that particular outfit").
It takes the outfit from the item icons, for both the panels and the character.

- **The style reference** is always `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png`.
- **The icons** are each item project's one PNG in `art/icon/`. List the folders to find the file names. If an
  item has no icon yet, make its icon first (the project's icon brief). The icons carry each item's design and
  colours, and the item lines repeat them in words.
- **Compare each icon with the model as it ships** before naming it. The thumbnail inherits what the icon shows, and a
  garment may have changed since (Y2K's jeans were slimmed after their icon). Name a fresh render from the icon's
  camera instead where they differ, and leave the icon alone.
- **Five paths at most:** the image tool refuses more. The style reference and three items are four.

Derethee's character was a particular one, and her face came from a four-view sheet made from in-game screenshots
(`docs/screenshot-turnaround-workflow.md`). Use that route only when the thumbnail must show a particular
character. Give the character one file, so that the brief stays within five: the four screenshots side by side, with
the face and neck enlarged and the game's button prompts covered (`projects/y2k/review/thumbnail-character.png`). A
redrawn turnaround sheet loses detail the screenshots have. Describe her pose from that file, each direction in the
picture's frame, and check every "left" and "right" against it before sending. When the user wants the pose kept,
the file decides (Sock Hop's brief said the picture's left; the screenshot shows the right).

Never point the model at Larian art or someone else's photos. A companion render (the `bg3-character-render` skill)
can be the example character, composited by hand. Sending such a render to the image model is the user's call: they
chose it for Mosh Pit (2026-11-29, "go with render-based"), as one paint pass over our own render of the companion
wearing the outfit, with the rest assembled by script ("Assembled by script" below). Don't do it unasked
(`.claude/skills/bg3-outfit-blender/references/release.md` §1).

### Assembled by script (Mosh Pit, 2026-11-29)

The user found that the image model "will perform many edits causing image degradation". Mosh Pit's cover has no
chained edit in it (`tools/compose_thumbnail.py`, `projects/mosh-pit/thumbnail-brief.md`):

- the frame, scrollwork, panel outlines and rules are the style reference's own pixels, with its title, tagline, items
  and left third cleared (the title band is painted new: a smoothed fill left ghosts of the old letters);
- the left third is one painting, a single API call over a picture of the character in the real outfit (the user's
  in-game screenshot, which they chose over a first try from a Blender render of a companion), with a face close-up
  as a second image; the prompt describes her and never names her, and lists the outfit's counts;
- the item pictures are the inventory icons (real alpha); the title, tagline and labels are set in a system serif, so
  they can't be misspelled; the leader line is drawn.

Each outfit has a spec for the script: `python tools/compose_thumbnail.py --spec=projects/<bundle>/thumbnail.json`
(title, tagline, painting, output, items with the tall panel first, leader dot, optional glow and gem colours). Hello
Owlie's cover was made this way (`projects/hello-owlie/thumbnail-brief.md`). In the user's screenshot, keep the feet
clear of the game's button prompts: the painting invents what they cover.

A new tagline or a different painting is a rerun of the script, not a new image.

### After generating

- **Check every piece against the icons and the game:** the outfit on the character as well as each panel's item,
  counts included. The character is drawn from the icons, so check that she wears each item where it belongs and
  wears nothing else. An image of a different outfit misleads the people who download the mod.
- **Check what it borrowed from the style reference.** Set them side by side. The brief copies the frame, panels and
  lettering; anything else in the same place is borrowed. Sock Hop's first cover took Derethee's tent, lantern and
  chest where Derethee has them; a second pass confined to the backdrop gave it its own.
- **After any retouch, check every depiction of the item.** The character and the panel show the same piece. A retouch
  of Sock Hop's leader line put a second gold pin on the dress panel.
- **Check the text letter by letter:** the title, the tagline and every label. If the model can't spell them,
  generate the image with the text left out, keeping the title area, the tagline line and each panel's label
  plate empty. Then set the words in an image editor, in a gilded old-style serif for the title and a cream serif
  for the rest.
- **Look at it at 320 × 180**, mod.io's smallest copy. The title must read there, and the character and every item
  must be recognisable. The labels needn't read at that size.
- **Delivery:** a PNG, 1920 × 1080, at most 8 MB. Strip its metadata as it arrives (`python outfit.py
  strip-metadata <file>`).
- **Save it** as the only file in the bundle's `art/modio/` folder (`{{OUTPUT_FILE}}`). Drafts go in the ignored
  `temp/<bundle>/thumbnail/`. The build packs the file as `Mods/<Folder>/mod_publish_logo.png`, and the Toolkit sync copies it to
  `Projects/<Folder>/thumbnail.png` (`docs/windows-workflow.md`, "Release on mod.io").
- **Public text:** never say the image was AI-generated, in the listing, the release notes or the credits.

## Part 2. The brief (send this part)

> **Create one finished promotional thumbnail for a Baldur's Gate 3 clothing mod: 1920 × 1080 pixels, 16:9
> landscape, sRGB.** It is the mod's cover on mod.io and its card in the game's Mod Manager. It introduces the
> outfit: an example character wearing it on the left; each item of the outfit shown on its own and named, on the
> right; the mod's title at the top.
>
> **Reference files.** Read these images from the Outfits repository (`C:\src\Outfits`). The paths are relative
> to it.
>
> - **The style and layout reference:** `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png`. It is
>   a finished thumbnail for a different outfit. Copy its layout, gold frame, panels, lettering, colours and
>   lighting. Copy none of its content: not its character, clothes, items, words or backdrop.
> - **This outfit's items,** one icon per item, in the order listed under "The items":
>
>   {{ICON_FILES}}
>
>   Use them for both the item panels and the outfit the character wears. Keep each item's design, proportions,
>   counts and colours exactly.
>
> **Canvas and frame**
>
> - A very dark, warm, near-black brown background (#110D05 to #1A1008), lit as if by candlelight.
> - A thin gold border inset about 6 px from all four edges, with ornate baroque gold scrollwork in each corner.
>
> **Left: the example character** (the left third, about 0–640 px across)
>
> - {{CHARACTER}}
> - She wears the complete outfit and no other clothing, every piece exactly as in its icon: {{WORN}}.
> - Full length, from the top of her hair about 25 px below the image's top edge to her soles about 40 px above
>   the bottom edge. She fills about 95% of the image height, centred about 370 px from the left edge.
> - Standing relaxed and facing the viewer with a slight turn, her weight on one leg. Her arms hang a little away
>   from her body, hands open beside the thighs, so the front and sides of the outfit read clearly. A gentle
>   smile, looking at the viewer.
> - Semi-realistic, like a high-quality in-game character render: natural skin, real fabric, accurate materials.
> - Behind her: {{BACKDROP}}. Keep it in soft focus and low, warm light, so she stands out sharply against it. It
>   darkens to near-black toward the right, where the panels sit.
> - One thin gold leader line starts at a small gold dot on her {{LEADER_POINT}}. It curves gently to the left
>   edge of the {{LEADER_ITEM}} panel.
>
> **Right: title, tagline and item panels** (about 645–1810 px across)
>
> - **Title** (about 15–105 px from the top, centred over the panels): "{{MOD_TITLE}}". Use large gilded old-style
>   serif lettering, mixed case and bevelled, from pale highlights (#FEE7B3) through gold (#F6CD86) to amber
>   (#E19F4B). Gold filigree scrolls sweep out from both sides. A dark crimson glow (#230505) sits behind the
>   words.
> - **Tagline** (about 115–155 px from the top): "{{TAGLINE}}", in a smaller cream serif (#F3E6BA). It sits
>   between two small crimson gems (#C6131C), each set in a gold diamond.
> - **A thin gold rule** about 180 px from the top, under the tagline, with a small gem at its centre.
> - **Item panels**, from about 205 to 1020 px down: {{PANEL_LAYOUT}}
>   - Each panel is a rounded rectangle with corners of about 20 px radius, outlined by a thin gold line. Its
>     inside is a dark brown (#1A1008) with a soft vignette.
>   - In each panel, the item is shown alone and large in the panel's upper part, as if worn by an invisible
>     body. Garments are hollow; a pair of shoes stands side by side. There is no body, skin, mannequin or stand.
>   - Light the items with a soft warm key light from the upper left and a faint rim light, with no floor and no
>     cast shadow.
>   - Under each item, its name in a cream serif (#F8E9C5), letters about 40 px tall, centred, and wrapped to two
>     lines if it is long. Under the name, a short thin gold rule with a small crimson gem at its centre.
>
> **The items**
>
> {{ITEM_LINES}}
>
> **Text.** Use exactly these words and no others:
>
> - the title, "{{MOD_TITLE}}";
> - the tagline, "{{TAGLINE}}";
> - each item's name as given above.
>
> Spell each one exactly as written, with the same capitals and punctuation.
>
> **Avoid:**
>
> - Baldur's Gate 3, Larian or any other logo, watermark or signature;
> - UI buttons, prices and any text that isn't listed above;
> - extra items, extra people, and any change to an item's design, colour or count;
> - clothing or accessories on the character beyond the items and her description;
> - bright or busy scenery behind the panels;
> - cast shadows under the items.
>
> **Delivery**
>
> - Save the finished image as `{{OUTPUT_FILE}}`: a 1920 × 1080 PNG, sRGB, at most 8 MB. It must be the only
>   file in that folder. Keep drafts in `temp/{{BUNDLE}}/thumbnail/`, outside Git.
> - Before saving, check every word letter by letter. Look at the image at 320 × 180: the title must read, and
>   the character and every item must be recognisable.
> - After saving, strip its metadata from the repository root: `python outfit.py strip-metadata {{OUTPUT_FILE}}`.
