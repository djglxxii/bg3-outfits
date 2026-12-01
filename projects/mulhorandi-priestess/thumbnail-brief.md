# Mulhorandi Priestess Outfit: the mod.io thumbnail

Made the way Hello Owlie's was (`projects/hello-owlie/thumbnail-brief.md`), 2026-12-01, with one change: the figure
starts from a render, not a screenshot.

- **File:** `projects/mulhorandi-priestess/art/modio/MulhorandiPriestessOutfit-items-1920x1080.png` (1920 x 1080); a
  320 x 180 copy to look at in `projects/mulhorandi-priestess/review/thumbnail-320.png`.
- **Character:** Naeris Stillbrook, from the user's newest save (2026-12-01: "I would like to use her looks"). Read
  from a copy of the save, the original untouched (`reference/game/mulhorandi-priestess/naeris/capture.py`,
  `capture.json`): a Body Type 1 elf. Her saved 300 x 300 portrait is the likeness reference.
- **Left third:** one painting, `projects/mulhorandi-priestess/art/promo/thumbnail-hero.png`, from one paint pass over
  two pictures: a render of the Regalia and the Sandals on the Body Type 1 body in the game's standing idle, with a
  placeholder elf head (`naeris/render_hero.py`, `naeris/hero/hero-input.png`), and her saved portrait enlarged. Prompt:
  `reference/game/mulhorandi-priestess/refpack/prompts/thumb-hero.txt`; one candidate, $0.07; $1.05 of the outfit's $10
  spent. Her head, hair and face were not rebuilt in Blender: the likeness is the painting's, from the portrait.
- **Tagline (mine):** "Dressed for the temple." **Backdrop (mine):** a sandstone temple forecourt at dusk.
- **Everything else** is set by script: `python tools/compose_thumbnail.py --spec=projects/mulhorandi-priestess/thumbnail.json`.
  The title band's glow and the tagline's stones are turquoise (mine).
- **Items:** the composer has three panels and the outfit has six items, so the panels show the three that together
  hold every piece: the Regalia (tall panel), the Crown and Jewels, and the Sandals. The Wrap, the Jewels and the Crown
  are parts of those and have no panel.

Open: the user's verdict; whether three panels are enough; which appearance mods (if any) her head and hair come from,
for the credits.

## Where the painting differs from the game

- The plumes stand a little closer together and the crown's band sits lower on the brow than on the model.
- The skirt's slit shows more of the hip than the game's cloth does at rest.
