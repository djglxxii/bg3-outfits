# Pop Princess Outfit: the mod.io thumbnail

Made the way Dragon Officer's was (`projects/dragon-officer/thumbnail-brief.md`), 2026-12-03.

- **File:** `projects/pop-princess/art/modio/PopPrincessOutfit-items-1920x1080.png` (1920 x 1080); a 320 x 180 copy
  to look at in `projects/pop-princess/review/thumbnail-320.png`.
- **Character:** Serelith Moonspire, from the user's `TestTav` save (2026-12-03: "create a thumbnail using `Serelith
  Moonspire` from the most recent TestTav save game"). Read from a copy of the newest TestTav save, "Campsite - 0h 08m",
  the original untouched (`reference/game/pop-princess/serelith/capture.py`, `capture.json`): a Body Type 1 high elf.
  Her saved portrait is the likeness reference.
- **Her head and hair are other authors' mods:** Elven Head Pack (ManuliParoni) and Tav's Hair Salon (Toarie), found
  by looking her appearance visuals up in every installed pak (`find_visuals.py`, `find_rest.py`, `visuals.json`).
  Credit both in the listing.
- **Left third:** one painting, `projects/pop-princess/art/promo/thumbnail-hero.png`, from one paint pass over two
  pictures: a render of the Peekaboo Tee and Skirt and the Leg Warmers and Mary Janes on the Body Type 1 body in the
  game's standing idle with a vanilla elf head as a placeholder (`reference/game/pop-princess/serelith/render_hero.py`,
  `hero/hero-input.png`), and her saved portrait enlarged to 1024. Prompt:
  `reference/game/pop-princess/refpack/prompts/thumb-hero.txt`; one candidate, quality high, $0.065; $1.58 of the
  outfit's $10 spent. Her head and hair were not rebuilt in Blender: they are the painting's, from the portrait and
  the prompt.
- **Tagline (mine):** "Roll for Charisma." **Backdrop (mine):** a lantern-lit festival stage at dusk, pink and violet
  bunting, timber-framed houses.
- **Everything else** is set by script: `python tools/compose_thumbnail.py --spec=projects/pop-princess/thumbnail.json`.
- **Panels:** the Peekaboo Tee and Skirt (tall, left), the Modest Tee and Skirt and the Leg Warmers and Mary Janes
  (stacked, right), each with its own item icon. The backpack is not shown: the bag is never shown as an item.

## Where the pictures differ from the game

- The painting's tee is pinker than the render's dusty mauve, and its skirt a little lighter.
- The crest's lettering is scrambled in the painting and the icons; the game's texture reads "Charisma" and "20".
