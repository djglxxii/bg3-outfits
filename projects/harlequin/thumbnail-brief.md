# Harlequin Outfit: the mod.io thumbnail

Made the way Mulhorandi's was (`projects/mulhorandi-priestess/thumbnail-brief.md`), 2026-12-01.

- **File:** `projects/harlequin/art/modio/HarlequinOutfit-items-1920x1080.png` (1920 x 1080); a 320 x 180 copy to look
  at in `projects/harlequin/review/thumbnail-320.png`.
- **Character:** TestTav, from the user's `TestTav` save (2026-12-01: "Look at the TestTav save and character and see if
  you can create an appropriate thumbnail with that character"). Read from a copy of the newest TestTav save, the
  original untouched (`reference/game/harlequin/testtav/capture.py`, `capture.json`): a Body Type 1 tiefling. Her saved
  300 x 300 portrait is the likeness reference.
- **Left third:** one painting, `projects/harlequin/art/promo/thumbnail-hero.png`, from one paint pass over two
  pictures: a render of the three items on the Body Type 1 body in the game's standing idle with a placeholder head
  (`reference/game/harlequin/testtav/render_hero.py`, `hero/hero-input.png`), and her saved portrait enlarged. Prompt:
  `reference/game/harlequin/refpack/prompts/thumb-hero.txt`; one candidate, $0.07; $1.19 of the outfit's $10 spent. Her
  head, horns, hair and tail were not rebuilt in Blender: they are the painting's, from the portrait and the prompt.
- **Tagline (mine):** "Half and half." **Backdrop (mine):** the wings of an old theatre at night.
- **Everything else** is set by script: `python tools/compose_thumbnail.py --spec=projects/harlequin/thumbnail.json`.
  The title band's glow and the tagline's stones are purple (mine).
- **Items:** the Motley (tall panel), the Heels and Stockings, the Glove.

## Where the painting differs from the game

- The band across the front is drawn a little shorter and steeper than the model's.
- The boots' ankle strap sits at the rim; the model's is a little under it. The zip is not shown.
- Her tail is the painting's own: the outfit was not looked at on a tiefling's tail in game.
