# Derethee inventory icons: brief for the image model

Three icons: the **Derethee Corset Ensemble** (the chest piece), the **Derethee Lace-Up
Boots** and **Derethee's Red Boots**. The Derethee Bag keeps the vanilla backpack icon.
The method follows Bagception's icons (`C:\src\Bagception\art\icons\README.md`,
`docs/containers.md`), which were verified in game.

## What to deliver

- **Image:** one PNG per item, **1024 × 1024**, 8-bit RGBA, sRGB.
- **Background:** real transparent alpha, with every corner pixel at alpha 0. If the
  model can't make real alpha, use a flat `#00FF00` background, with no shadow and
  no gradient. Green appears in none of the three items, and is farther than
  magenta from the red boots' highlights.
- **Framing:** the item is centred and fills about 90–95% of the square along its
  longer side, with a thin even margin.
- **Consistency:** all three use the same camera and the same lighting. Make them in
  one session with the shared prompt below.
- **Not wanted:** text, logos, a frame, a slot square, a rarity border, a floor, a
  cast shadow, a watermark, a mannequin, a stand, or any body, skin, legs or feet.
  The game draws its own slot and rarity frame.
- **Readability:** shrink each icon to 64 × 64 before accepting it. The three must
  read as different things by silhouette and colour alone: blue and white, brown,
  and red.
- **Where to save them** (the build turns each into the game's icon files; see
  `docs/windows-workflow.md`, "Custom inventory icons"):
  - `projects/dorothy-outfit/art/icon/DeretheeCorsetEnsemble.png`
  - `projects/dorothy-boots/art/icon/DeretheeLaceUpBoots.png`
  - `projects/dorothy-red-boots/art/icon/DeretheeRedBoots.png`

## Reference images to attach

Renders of the actual in-game models are each project's
`review/icon-reference.png`, with a 64 px copy beside it. They show the item alone on
transparency, in the requested camera and lighting
(`tools/render_dorothy_icon_refs.py`). Give the model the matching render with each
prompt, and ask it to keep that item's design, proportions and colours while
painting it in the icon style. Don't attach the original turnaround sheet or photo:
they show a real person.

## Shared prompt (every icon)

> Original semi-realistic painted 3D fantasy game item icon. One isolated clothing
> item, centred in a square, in a gentle three-quarter view from slightly above and in
> front. Faithful to the attached reference render's design, proportions and colours.
> Tactile, believable materials. Strong silhouette and broad shapes that remain
> readable at 64 x 64. Soft upper-left key light, faint cool rim light, the item's own
> colours. Genuine transparent alpha with no floor or background. No text, logo,
> frame, slot square, shadow, watermark, mannequin, body, skin, or copied BG3 icon.

## Subject lines (add one to the shared prompt)

Colours are the in-game mid-tones, the same targets the textures were tuned to.
Highlights will paint lighter.

**Derethee Corset Ensemble** (attach `projects/dorothy-outfit/review/icon-reference.png`):

> Subject: a cottage-core camp outfit shown as if worn by an invisible figure (hollow
> inside, no body), seen from the shoulders down to mid-thigh:
>
> - **Vest:** a cropped mid-blue denim vest (`#466893`), open at the front and edged
>   with small silver studs, with white satin ribbon bows tied on each shoulder.
> - **Corset:** a white satin bustier corset (`#E7DED5`) with a sweetheart neckline,
>   embroidered with small navy-blue flowers (`#3F516E`).
> - **Shorts:** high-waisted mid-blue denim shorts with a row of silver fly buttons, a
>   thin dark-brown leather belt (`#452A21`) with a silver buckle, and a white lace
>   frill showing under the hem.
> - **Stockings:** below the shorts, white garter straps run to the lace tops of white
>   thigh-high stockings, each tied with a light-blue satin ribbon bow (`#6E90AD`).
>
> Overall the colours are worn denim blue, white satin and light-blue ribbon.

**Derethee Lace-Up Boots** (attach `projects/dorothy-boots/review/icon-reference.png`):

> Subject: a pair of dark satin-brown leather lace-up ankle boots (`#452A21`) standing
> side by side, the far boot slightly behind, both toes pointing to the lower right.
>
> - **Sole:** a chunky lugged platform sole in dark-brown rubber (`#332114`), with a
>   light taupe stripe (`#73695C`) and a ribbed welt band around it.
> - **Lacing:** antique-brass eyelets and speed hooks (`#B39E73`), and dark-brown
>   braided laces.
> - **Back and side:** a short pull tab at the back, and two small straps with brass
>   rivets on the outer side.
>
> Soft satin sheen, not glossy.

**Derethee's Red Boots** (attach `projects/dorothy-red-boots/review/icon-reference.png`):

> Subject: a pair of glossy cherry-red patent-leather pull-on boots (`#5D1517` in the
> mid-tones) standing side by side, the far boot slightly behind, both toes pointing to
> the lower right.
>
> - **Shaft:** straight, mid-calf height, with a smooth round opening.
> - **Toe and heel:** a rounded almond toe and a 6 cm block heel covered in the same
>   red patent.
> - **Sole:** a thin black sole and a black heel tip (`#0A0909`).
> - **Finish:** a mirror-like patent finish with crisp white highlights, faint soft
>   creases across the ankle front, and no laces, buckles or zips.

## After generating

- Look at each icon at 64 px, and check its corners are transparent.
- Keep only the final PNGs in the repo; drafts stay out (Bagception's rule).
- Bagception's lessons for the conversion:
  - Resize on premultiplied alpha, then bleed colour into the clear pixels, or a dark
    halo appears.
  - Compress with texconv, not Pillow.
  - Loose tooltip and controller icons go under `Mods/<Module>/GUI/`.
