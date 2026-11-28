# Sock Hop Outfit thumbnail validation

2026-11-27. The user generated it from the [thumbnail brief](../thumbnail-brief.md) and its four references: the style
reference, the character file (`thumbnail-character.png`, from the user's pose screenshot) and the two item icons.

## Final artifact

[SockHopOutfit-items-1920x1080.png](../art/modio/SockHopOutfit-items-1920x1080.png) is 1920 × 1080, opaque RGB PNG with an
sRGB chunk, 2,385,514 bytes [measured], below the 8 MB limit. It is the only file in the bundle's `art/modio/`. `python
outfit.py strip-metadata` found nothing to strip, and `--check projects docs` reports 0. Drafts are in the ignored
`temp/sock-hop/thumbnail/`.

## Text check

Read letter by letter at full size [reviewed]:

- `Sock Hop Outfit`
- `Two pieces. One poodle.`
- `Sock Hop Dress`
- `Sock Hop Mary Janes`

The item names match the manifests. No other text, logo, signature or UI. The title clears the top border by 4 px [measured:
the border's gold runs in rows 4–7, the letters start at row 12], close to Y2K's few pixels; nothing touches.

## Visual check

Compared with the character file and both icons [reviewed]:

- **Her:** platinum curly pigtails, blue eyes, light freckles, a slight smile, small drop earrings. Her pointed elf ears show
  at the hair, where the screenshot's pigtails cover them; she is an elf (Serelith), so this is not a change of person.
- **On her:** the scarf tied at the front with one knot and two short ends above the fur collar; the pink off-shoulder top
  with cap sleeves; the wide belt with a rectangular buckle; the dotted skirt ending well above the knee with lace at the hem
  only; one poodle on the picture's right, its studded collar and pink leash up to the belt; ribbed sock cuffs with lace
  ruffles; Mary Janes with one strap and the buckle on each outer side. Nothing else is worn. The black reads against the warm
  camp backdrop.
- **Leader line:** a thin gold line from the poodle's collar to the dress panel.
- **Dress panel:** matches its icon: one poodle, one belt and buckle, the scarf floating above the collar, smaller dots on the
  scarf, lace at the hem.
- **Shoe panel:** matches its icon side by side (`temp/sock-hop/thumbnail/cmp-shoes.png`): block heels, platforms, round toes,
  one strap and a brass buckle on each outer side, ribbed cuffs, eyelet ruffles.
- **320 × 180:** the title reads; the character, the dress and the shoes are recognisable.

## Build

The logo goes into 1.0.0.31, rebuilt before Publish Local (1.0.0.31 was never installed or published), and the Toolkit sync
copies it to the project's `thumbnail.png`.

## The shipped cover: Shadowheart (2026-11-27)

Everything above is the Serelith cover. A cover of Shadowheart, from the rewritten brief and her screenshot
(`thumbnail-character.png`), replaced it at the same path and shipped in 1.0.0.36 (commit 9c1eed8). No validation was
recorded for it at the time. The handbook entry "Check what a thumbnail borrows from its layout reference" names the two
faults to look for, a backdrop copied from Derethee's and a second gold pin on the dress panel; the ignored drafts show both
on the Serelith cover's drafts and similar ones on this cover's first draft. This section was written afterwards, during
the handbook fold, from the final image and the ignored drafts in `temp/sock-hop/thumbnail/` (`shadowheart-draft-1.png`
to `-3.png`, `shadowheart-edit-prompt.txt`).

- **File** [measured]: 1920 × 1080, RGB PNG, 2,524,514 bytes; its only ancillary chunk is an ICC profile (no text). The same
  bytes as the ignored `shadowheart-master.png`. The only file in `art/modio/`. `python outfit.py strip-metadata --check`
  on it reports 0.
- **Text** at full size [reviewed]: `Sock Hop Outfit`, `Two pieces. One poodle.`, `Sock Hop Dress`, `Sock Hop Mary Janes`;
  the labels match the manifests. The first draft had a stray mark on the "k" of the right label; the final's is clean.
- **Her, against the screenshot** [reviewed]: not mirrored. Her head is turned toward the picture's right and she looks off
  that way; the bent left arm is on the picture's right, the hanging right arm on its left; silver hair in a high knot with
  the ornament and the braid; a calm face, lips closed. One poodle, on the picture's right of the skirt.
- **Backdrop against the style reference** [reviewed]: the first draft put a lantern low at the left edge with the chest
  under it, as Derethee's cover has them. The edit pass asked for a new camp behind her. The final has a wine-red tent with
  a gold-fringed valance at the upper left, two lanterns hanging high, the chest low at the far left behind ferns, and a
  rug over flagstones. The chest's corner is still near Derethee's; tent, chest and rug are the standard backdrop's props.
- **Gold pin** [reviewed]: in the first draft the leader line ran on into the dress panel and ended at a gold dot on the
  panel's poodle too. In the final the gold dot is on the worn poodle's collar only (#FFCA22 at its centre [measured]),
  and the line ends at the dress panel's left border. Where the panel's leash meets the collar there is a small
  copper-brown clasp, about 10 × 12 px [measured], which the dress icon doesn't draw. It isn't the leader's gold; whether
  it is what the removal left can't be told from the image.
- **320 × 180** [reviewed]: the title reads; she, the dress and the shoes are recognisable.

Not checked here: the panels piece by piece against the icons (the Serelith section's checks weren't repeated), the
title's clearance from the border, and how the drafts were judged when they were made.

## Refreshed Shadowheart cover (2026-11-27)

The [replacement PNG](../art/modio/SockHopOutfit-items-1920x1080.png) is 1920 × 1080, RGB with an sRGB chunk, and
2,507,311 bytes [measured]. The final needed one targeted ImageGen retouch to end the leader line at the dress panel
border. The tool's 1671 × 941 retouch was resized directly to the delivery dimensions. The draft, retouch, prompts
and 320 × 180 preview are in the ignored `temp/sock-hop/thumbnail/` under `sock-hop-cover-*`.

- At full size, `Sock Hop Outfit`, `Two pieces. One poodle.`, `Sock Hop Dress` and `Sock Hop Mary Janes` match the brief.
  The title is readable at 320 × 180, and the character, dress and shoes are recognisable.
- Shadowheart's braid, ornament, picture-right gaze, closed mouth and raised hand follow the screenshot. The render
  softens some facial detail. The worn scarf has one front knot and two short ends. Both depictions of the dress show
  one leashed poodle and lace at the hem. The shoe panel matches the icon's pair, hollow ribbed cuffs, eyelet ruffles,
  single buckled straps and block heels. The leader starts at the worn poodle and ends at the dress panel border.
- The repo PNG, packed logo and Toolkit thumbnail match by SHA-256. The metadata check across `projects` and `docs`
  reports zero files. The Toolkit was synced locally at 1.0.0.37 with PublishHandle 6558386, and the post-sync dry run
  found all 44 copied files matched.
