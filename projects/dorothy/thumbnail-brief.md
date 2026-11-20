# Derethee Outfit mod.io thumbnail: brief for the image model

One landscape image for the mod.io page, the game's mod manager and the Toolkit. The
method follows Bagception's (`C:\src\Bagception\docs\publishing\modio-description.md`
and `art/modio/Bagception-Promo-1920x1080.png`): one painted fantasy scene with the
mod's name worked into it. The style here is whimsical storybook fantasy. The
composition borrows the habits of The Wizard of Odd's YouTube shorts
(<https://www.youtube.com/@wizzardofodd/shorts>), where Derethee and her outfit come
from.

## What to deliver

- **Image:** one PNG, **1920 × 1080** (16:9), sRGB, under 8 MB.
  - mod.io's logo must be JPG, JPEG or PNG, at most 8 MB and at least 512 × 288, and it
    recommends "a high resolution image with a 16 / 9 ratio". It makes 320 × 180,
    640 × 360 and 1280 × 720 thumbnails from it. (Read 2026-11-20 from the `logo` field
    of <https://docs.mod.io/restapi/docs/add-mod-media>; GIF is no longer listed.)
  - Three of the four Toolkit-built CHAR_ mods studied here ship 1920 × 1080.
    Bagception's is 1672 × 941. Anything 16:9 and at least 1672 px wide will do.
- **Readability:** shrink it to **320 × 180** before accepting it. At that size the
  title must read, Derethee must stand out from the background, and the red boots and
  blue denim must show.
- **Safe area:** keep the title, Derethee's face and her boots inside the central
  90% of the frame, in case a page crops the edges. That margin is my estimate.
- **Not wanted:**
  - Baldur's Gate 3 or Larian logos, or anything else that looks like official art.
  - A watermark, a frame, or a UI mock-up.
  - Any text besides the title and the tagline.
- **Where to save it:** `projects/dorothy/art/modio/`, as the only file there; the
  build ships it (see "After generating"). Since 1.0.0.29 the current image is not
  this brief's scene: the user chose `Derethee-items-explained-1920x1080.png`
  (Derethee dressed beside the three named items) on 2026-11-20. The scenes this brief
  produced are kept in `art/promo/`, which is untracked, and in Git history: the
  first, `Derethee-thumbnail-1920x1080.png` (d3d6cf5), and
  `Derethee-thumbnail-zoomed-1920x1080.png`, a closer edit with Derethee larger in the
  frame, which shipped from 1.0.0.25 to 1.0.0.28 (a141797) and is now a gallery image. `art/promo/Derethee-modio.png` is a
  different image: a Blender render of the meshes on a different head and hairstyle.

## Reference image to attach

Attach only `projects/dorothy/art/promo/Derethee-360-Tpose.png`, the T-pose sheet
reconstructed from in-game screenshots of the character.
- The **FRONT** view sets her face and the outfit's front.
- The **LEFT**, **BACK** and **RIGHT** views show the hair's braid and the vest's
  solid back panel.

Don't attach frames from the shorts. Take their ideas, below, not their pictures:
copying a frame would copy the channel's work and its actress's likeness.

## What the shorts do, and how the thumbnail uses it

Observed on 2026-11-20, from the titles of the channel's 31 shorts and the
thumbnails of about the first 16:

| In the shorts | In the thumbnail |
| --- | --- |
| Derethee is the subject: front and centre, wide-eyed, delighted or startled | Derethee full-length, left of centre, the largest thing in the frame |
| A green crystal Emerald City of tall spires on the horizon, often at dusk | The city glowing on the right horizon |
| A red-and-cream striped hot-air balloon drifting by the city | The balloon small in the sky beside the city |
| A gold road, lanterns, carnival string lights, campfire glow | A golden brick road winding from her feet to the city, lit by lanterns |
| Deep twilight-blue skies against warm practical light | The same contrast: blue dusk sky, warm amber lantern light, emerald glow |
| A comic companion or menace beside her: a green witch on the road behind her, a scarecrow, a tin man, odd creatures, hopeful princes | A mischievous green witch sneaking up behind her on a broom, while Derethee hasn't noticed |

The witch is the joke the shorts keep telling: "Where magic meets the unexpected" is
the channel's tagline. She should be playful, not frightening.

**Keep the witch original.** The Emerald City, the yellow brick road and a balloon
come from L. Frank Baum's 1900 book, which is in the public domain. The 1939 film's
designs are not: its Wicked Witch's costume and face, its ruby slippers and its
flying monkeys. Neither is the Elphaba of *Wicked*. Paint a storybook witch of our
own (below), and don't name either character in the prompt. Derethee's boots are
smooth patent leather, not sequins, which keeps her clear of the film too.

## Layout

- **Derethee:** left of centre, head to boot soles in frame, about 80% of the image
  height [mine]. She stands in three-quarter view toward the viewer on the road, her
  weight on one leg. One hand is lifted in delight toward the city. Her arms are held
  away from her body, so the corset front, the vest's open edges and the belt all
  show. Her face is bright and wide-eyed, like the shorts' close-ups.
- **The city and the balloon:** at the right horizon, at the end of the road.
- **The witch:** mid-ground, right of Derethee and just behind her, about a third of
  Derethee's height [mine], gliding low over the road on her broom. She overlaps no
  part of the outfit.
- **The title, "Derethee Outfit":** across the upper right, over the sky, in gilded
  storybook lettering. Under it, on a small ribbon banner, the tagline **"Corset ·
  Denim · Red Boots"** (my wording; change it if you like).
- **Light:** soft warm key light from the lanterns and a golden glow on Derethee's
  face; a cool blue rim light from the dusk sky; an emerald glow from the city;
  sparkles and fireflies kept light.

## Prompt

> Whimsical storybook fantasy illustration for a game mod's title image, 16:9
> landscape, 1920 x 1080. Painterly, rich and saturated, with soft glow and gentle rim
> light. Playful and enchanting, not dark or scary. Painted with care, like the cover
> of a fairy-tale picture book.
>
> **Main subject:** the young woman from the attached character sheet, keeping her
> exact face from the FRONT view: fair, lightly freckled skin, blue-grey eyes, small
> silver earrings and auburn hair. Her hair: a central braid along the top and back
> of the head, and two LOW tied side sections falling over her shoulders, with no
> buns. She is full-length, standing left of centre on a winding golden brick road,
> in a three-quarter view toward the viewer, her weight on one leg. One hand is
> raised in delight toward a glowing city in the distance. Her face is bright,
> wide-eyed and smiling, full of wonder. Her arms are held clear of her body so the
> outfit reads.
>
> **Her outfit, exactly as on the sheet, with nothing added or changed:**
> - **Vest:** an open, cropped mid-blue denim vest (#466893) with small silver studs
>   along both curved front edges and a solid denim back. White satin bows are tied
>   on the shoulder seams, with thin hanging tails.
> - **Corset:** an ivory-white sweetheart bustier corset (#E7DED5) with small
>   navy-blue embroidered flower vines (#3F516E).
> - **Shorts:** high-waisted fitted blue denim shorts (not a skirt), a straight row of
>   six silver buttons down the front, a thin dark-brown belt (#452A21) with a small
>   silver buckle, and white lace ruffles under both hems.
> - **Stockings:** white garter straps with silver clips run to the lace tops of white
>   thigh-high stockings. Pale-blue ribbon bands and bows (#6E90AD) sit on the front
>   of the stocking tops, with hanging tails.
> - **Boots:** glossy deep cherry-red smooth patent-leather mid-calf pull-on boots
>   (#5D1517 in the mid-tones, bright white highlights), with rounded almond toes,
>   block heels about 6 cm high, and thin black soles. No laces, zips, buckles,
>   sequins or glitter.
>
> **Setting:** dusk in an enchanted land. The golden brick road winds from her feet
> back to the right horizon, where a city of tall glowing emerald-green crystal spires
> rises. A small red-and-cream striped hot-air balloon drifts in the sky beside the
> spires. Old iron lanterns with warm amber flames stand along the road. There are
> wildflowers in the verges, fireflies, a few twinkling stars and a deep twilight-blue
> sky.
>
> **Second character:** a mischievous storybook witch of original design, with
> leaf-green skin, a long crooked nose and a big sly grin. She wears a tall, floppy,
> patched plum-purple hat with a crooked tip, a tattered moss-and-plum shawl and
> striped stockings, and rides a twiggy broom. She glides low over the road
> mid-ground, just behind and to the right of Derethee, about a third of her height,
> sneaking up with a finger to her lips. Derethee hasn't noticed. Comic, not
> frightening. She overlaps none of the outfit.
>
> **Title text:** across the upper right, over the sky, the words "Derethee Outfit"
> in gilded storybook lettering, spelled exactly like that. Beneath them, on a small
> cream ribbon banner, "Corset · Denim · Red Boots". No other text.
>
> **Avoid:** logos, watermarks, frames, UI, extra people, extra text, a black witch
> costume, a black pointed hat, flying monkeys, ruby or sequined shoes, gingham, any
> change to the outfit, a different face or a different hairstyle.

If the model can't spell the title cleanly, generate the scene without the title and
banner (leave the upper right as open sky), then add the lettering in an image editor.

## After generating

- **Check the outfit** against the T-pose sheet, piece by piece: the vest's studs and
  shoulder bows, the corset's embroidery, the six buttons, the belt, the lace, the
  garters, the stocking bows, and the red boots with black soles. A thumbnail that
  shows a different outfit misleads the people who download the mod.
- **Check the face and hair** against the FRONT and BACK views.
- **Look at it at 320 × 180.**
- **Keep only the final image** in the repo. Drafts stay out, as with the icons.
- **Credit:** keep The Wizard of Odd's credit in the mod.io description
  (`projects/dorothy/README.md`). The image itself needs no credit line.
- **The Toolkit's copies:** the build packs the image as
  `Mods/<Folder>/mod_publish_logo.png`, as every studied mod ships it, and
  `outfit.py toolkit` also copies it to `Projects/<Folder>/thumbnail.png`, as
  Bagception keeps it. The mod.io page image is uploaded separately on the website
  (Bagception's note).
