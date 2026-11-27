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
