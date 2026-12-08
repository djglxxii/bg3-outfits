# Hello Owlie Outfit: the mod.io thumbnail

Made the way Mosh Pit's was (`projects/mosh-pit/thumbnail-brief.md`), 2026-11-30.

- **File:** `projects/hello-owlie/art/modio/HelloOwlieOutfit-items-1920x1080.png` (1920 x 1080); a 320 x 180 copy to
  look at in `projects/hello-owlie/review/thumbnail-320.png`.
- **Tagline:** "Part owl. Part bear. All pink." (the user, 2026-11-30: "yes your choice is perfect").
- **Left third:** one painting, `projects/hello-owlie/art/promo/thumbnail-hero.png`, from one paint pass over the user's
  in-game screenshot (button prompts covered, set on black at 1024 x 1536, with an enlarged head crop). Prompt:
  `reference/game/hello-owlie/refpack/prompts/thumb-hero.txt`; two candidates for $0.14, the first kept (the second
  has a lantern where the picture fades into the panels). $2.25 of the outfit's $10 spent.
- **Backdrop (mine):** a snowy camp clearing at dusk with rosy lanterns, for the snow boots.
- **Everything else** is set by script: `python tools/compose_thumbnail.py --spec=projects/hello-owlie/thumbnail.json`.
  The frame is Derethee's cover's pixels, the item pictures are the three inventory icons, the lettering is Palatino
  Linotype. The title band's glow and the tagline's stones are pink here (`glow`, `gem` in the spec; mine).
- **Items:** tall panel "Hello Owlie Top, Shorts and Jacket" (the leader line runs to it from her jacket), then
  "Hello Owlie Top and Shorts" and "Hello Owlie Boots".

The user on the thumbnail, 2026-11-30: "Yes, keep it".

## Where the painting differs from the game

- The boot soles have a lugged tread and a small heel; the model's sole is a plain thick slab (the screenshot's soles
  were under the button prompts, so the painting had nothing to copy there).
- The item pictures' differences are in `icon-brief.md`.

## The Marvelous Designer jacket (1.0.0.30, 2026-12-07)

Only the jacket was repainted: one masked edit of `thumbnail-hero.png` (torso and sleeves; prompt
`prompts/thumb-hero-jacket-md.txt`) with the jacket's textured front render as the second image, two candidates for
$0.13, the second blended back into the old painting through the mask feathered 10 px, so her face, the boots and the
backdrop keep their pixels. The curls below her ears came back looser than the tight spirals above. Then the cover was
set again by `tools/compose_thumbnail.py` with the new jacket icon. $2.50 of the outfit's $10 spent.