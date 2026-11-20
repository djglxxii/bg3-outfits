# Derethee inventory icons: brief for the image model

Three item icons: the **Derethee Corset Ensemble** (the chest piece), the **Derethee
Lace-Up Boots** and **Derethee's Red Boots**. A fourth icon, for the **Derethee Bag**
that holds them, has its own section below ("The Derethee Bag"). The method follows
Bagception's icons (`C:\src\Bagception\art\icons\README.md`, `docs/containers.md`),
which were verified in game.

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

## The Derethee Bag

The container in the Tutorial Chest that holds the three items. Today it shows the
vanilla backpack icon (`Item_LOOT_GEN_Backpack_C_Posed_A`). The idea is the outfit laid
over a container, so the player can tell the set is inside before opening it.

**Container.** I recommend a **wicker picnic basket**: a woven, honey-coloured basket
with an arched handle and a hinged lid propped open. It ties the icon to Derethee's
storybook setting: in L. Frank Baum's 1900 book, which is in the public domain,
Dorothy sets out with a little basket. Keep it a plain country basket; give it no
gingham cloth and no dog, which belong to the 1939 film's look. Its honey colour is also
the one thing that separates it from the three item icons (blue and white, brown, red).
If you'd rather have a bag, as the name says, use a soft **denim drawstring sack** in
the vest's denim, tied with a white satin bow. It matches the outfit, but at 64 px it
will read as blue and white, like the Corset Ensemble's icon.

**Same delivery rules as the item icons** (one PNG, 1024 × 1024, real alpha, clear
corners, no text, no shadow, no floor), with these differences:

- **Framing:** the basket and what spills from it fill about 90–95% of the square
  together. The basket is the base and the larger shape. The outfit sits on top and to
  the front, covering no more than about the front half of the basket [mine]. If the
  outfit covers more, the icon reads as a second Corset Ensemble.
- **Readability at 64 px:** it must read as "a container full of the outfit". The
  basket's silhouette (the handle arch and the rim) and its honey colour must survive;
  blue denim, white satin and one red accent show on top. Put it next to the
  Corset Ensemble's icon at 64 px: the two must not look alike.
- **Must not look like** the vanilla backpack, the Camp Supply Sack or a coin purse.

**References to attach:** your own icons, for style and for the outfit's design:
`projects/dorothy-outfit/art/icon/DeretheeCorsetEnsemble.png` and
`projects/dorothy-red-boots/art/icon/DeretheeRedBoots.png`. Don't attach Larian's icons.
Bagception's `art/icons/LarderPack.png` and `DyePouch.png` are the user's own art and
show how a bag with contents spilling out reads at 64 px; attach one only if the style
drifts, and say it is a style reference, not the subject.

**Subject line** (add it to the shared prompt, replacing "One isolated clothing item"
with "One container with its contents"):

The basket's colour, `#B08A4E`, is mine: a honey-tan picked to stay clear of the boots'
brown (`#452A21`) and the corset's white. The other colours are the outfit's.

> Subject: a woven wicker picnic basket in warm honey-tan (`#B08A4E` in the mid-tones)
> with an arched woven handle and a hinged lid propped open at the back, seen from
> slightly above and in front. A girl's cottage-core outfit is folded and draped over
> the front of the rim, spilling a little down the side, the same design as the
> attached Corset Ensemble icon: an open cropped mid-blue denim vest (`#466893`) with
> silver studs and white satin shoulder bows, a white satin sweetheart corset
> (`#E7DED5`) with small navy-blue embroidered flowers (`#3F516E`), and the top of
> high-waisted blue denim shorts with silver buttons and a thin dark-brown belt
> (`#452A21`). From the back corner of the basket, the toe and shaft of one glossy
> cherry-red patent boot (`#5D1517`) stick out, as in the attached Red Boots icon. A
> white satin ribbon bow is tied on the handle. The basket is the larger shape; the
> clothes sit on top. No gingham, no animal, no body.

For the denim sack instead, replace the basket sentences with: "a soft, rounded
drawstring sack of worn mid-blue denim (`#466893`), its mouth open and its drawstring
a white satin ribbon tied in a bow", and keep the rest.

**Where to save it:** `projects/dorothy-outfit/art/container-icon/DeretheeBag.png` [mine]:
the bag belongs to `dorothy-outfit`, whose `loot.json` defines it. The build makes it
`Item_LOOT_DeretheeCorset_Bag` (`docs/windows-workflow.md`, "Custom inventory icons").
The user made it on 2026-11-20 with the basket subject line; it first shipped in 1.0.0.25.

## After generating

- Look at each icon at 64 px, and check its corners are transparent.
- Keep only the final PNGs in the repo; drafts stay out (Bagception's rule).
- Bagception's lessons for the conversion:
  - Resize on premultiplied alpha, then bleed colour into the clear pixels, or a dark
    halo appears.
  - Compress with texconv, not Pillow.
  - Loose tooltip and controller icons go under `Mods/<Module>/GUI/`.
