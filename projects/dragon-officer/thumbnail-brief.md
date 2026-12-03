# Dragon Officer Outfit: the mod.io thumbnail

Made the way Harlequin's was (`projects/harlequin/thumbnail-brief.md`), 2026-12-02.

- **File:** `projects/dragon-officer/art/modio/DragonOfficerOutfit-items-1920x1080.png` (1920 x 1080); a 320 x 180 copy
  to look at in `projects/dragon-officer/review/thumbnail-320.png`.
- **Character:** Maddala Deadeye, from the user's `TestTav` save (2026-12-02: "Look at the `TestTav` save game and use
  `Maddala Deadeye` as the thumbnail example"). Read from a copy of the newest TestTav save, the original untouched
  (`reference/game/dragon-officer/maddala/capture.py`, `capture.json`): a Body Type 1 human. Her saved 300 x 300
  portrait is the likeness reference.
- **Left third:** one painting, `projects/dragon-officer/art/promo/thumbnail-hero.png`, from one paint pass over two
  pictures: a render of the tunic and boots on the Body Type 1 body in the game's standing idle with a placeholder head
  (`reference/game/dragon-officer/maddala/render_hero.py`, `hero/hero-input.png`), and her saved portrait enlarged.
  Prompt: `reference/game/dragon-officer/refpack/prompts/thumb-hero.txt`; one candidate, $0.07; $1.65 of the outfit's
  $10 spent. Her head and hair were not rebuilt in Blender: they are the painting's, from the portrait and the prompt.
- **Tagline (mine):** "Dressed to command." **Backdrop (mine):** a fortress's great hall with dragon banners.
- **Everything else** is set by script: `python tools/compose_thumbnail.py --spec=projects/dragon-officer/thumbnail.json`.
- **Panels:** the Tunic and the Boots, two tall panels of equal width (the composer's two-item layout, as on Sock
  Hop's cover). The Kit Bag is not shown: the bag is never shown as an item (the user, 2026-12-03, redoing the first
  cover, which had it in a third panel).

## Where the pictures differ from the game

- The painting's cloth shows a stronger damask than the model's, and its vial is glassier.
- The tunic's icon paints the vial as clear glass; the model's bulb is opaque.
