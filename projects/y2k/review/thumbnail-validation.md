# Y2K Street Outfit thumbnail validation

2026-11-25. Created from the [thumbnail brief](../thumbnail-brief.md) with the
five specified references. The [prompt record](thumbnail-prompt.md) contains
their roles, order and exact generation prompt.

## Final artifact

[Y2KStreetOutfit-items-1920x1080.png](../art/modio/Y2KStreetOutfit-items-1920x1080.png)
is 1920 × 1080, opaque RGB PNG with an embedded sRGB profile, 2,482,260 bytes
[measured], below the 8 MB limit. It is the sole file in the bundle's `art/modio/`.
The generated original was 1672 × 941; uniform scaling fitted it to 1919 × 1080
and a single near-black column completed the 1920 px canvas without stretching
or cropping the gold frame. Generated metadata was stripped on arrival, and the
final was checked again using `python outfit.py strip-metadata`.

Drafts, native output and 320 × 180 inspection copy remain in ignored
`temp/y2k/thumbnail/`. The tool's original also remains under the Codex generated
images directory. No build, game installation, Toolkit sync or publication ran.

## Text check

Read letter by letter at full size [reviewed]:

- `Y2K Street Outfit`
- `Cropped tee. Cargo jeans. Cool shades.`
- `Cargo Jeans and Sneakers` — wrapped after `Jeans`.
- `Cropped Lettuce-Hem Tee`
- `Sunglasses and Waist Chain`

The item names agree with the authored manifests. No extra text, logo, signature
or UI appears.

## Visual check

Compared with the original screenshot collage and current jeans render, then
the tee and accessories icons [reviewed]. The elf's bun, pointed ears, blue/silver
earrings and tattoo on her left neck are visible. Her complete outfit is shown
from bun to soles, with both legs and cargo pockets distinct and hands above the
pockets. Her thin gold chain is on bare skin, dipping below the navel; there is
no belt, necklace, navel piercing or extra garment. Sunglasses remain in front of
her eyes. The tee has plain sleeve hems and a wavy lower edge.

Both the character's and panel's jeans have straight loose grey legs, round
waist buttons, tan stitching, flap cargo pockets, knee seams and stacked hems
over white/taupe sneakers. The gold leader dot sits on her anatomical left cargo
pocket flap (viewer right), and the line reaches the jeans panel. The three item
panels contain only their respective items; no mannequin or skin is drawn.
The accessories show brown oval lenses, thin metal frames and two loops of
twisted gold rope chain. The worn chain follows the fine screenshot proportions,
while the panel retains the icon's enlarged readable depiction.

At actual 320 × 180 [reviewed], the title is readable and the character, jeans,
tee and sunglasses/chain set remain recognizable. The warm blurred camp and gold
frame follow the layout reference. User visual acceptance remains pending.

## Second check and retouch (2026-11-25, accepted)

Checked again side by side with the user's screenshots, at full size and at 320 x 180. The text, the item counts and the
outfit agree. Three flaws were retouched on the delivered pixels with `temp/y2k/thumbnail/retouch.py` (ignored); nothing
else was changed:

- the second line of "Cargo Jeans and Sneakers" moved down 9 px, because the "g" touched the "S";
- the title moved down 5 px, because the "f" of "Outfit" ran into the gold border, which was made whole there;
- a faint 3 px mark on the front of the tee smoothed away.

The user chose the retouched image. It replaces the one above under the same name: 1920 x 1080, sRGB, 2,368,827 bytes,
MD5 50f7dad7ab9cf90c1a6e6467bb3da6b9, no metadata. The delivered one is kept in the ignored
`temp/y2k/thumbnail/Y2KStreetOutfit-delivered.png` (MD5 5df0a2906304590490fffd4638710a30).
