# Mosh Pit Outfit: the mod.io thumbnail

The standard cover (`docs/modio-thumbnail-template.md`): the title across the top, an example character wearing the outfit
on the left, each item on its own in a gold-framed panel on the right. Three items, so Derethee's layout.

This cover was not made by handing the brief to the image model. The user, 2026-11-29: the image model "will perform many
edits causing image degradation"; they asked whether a described in-game character (Minthara) could be the model, then
chose the render-based route and the same layout as the others ("go with render-based, same layout as the others").
So it has one image-model call in it and no edit of an earlier picture:

| Part | Where it comes from |
|---|---|
| Frame, corner scrollwork, title filigree, panel outlines, rules | Derethee's cover's own pixels (`projects/dorothy/art/modio/`), its contents cleared |
| The left third: the user's drow in the outfit, the camp behind her | one painting, `projects/mosh-pit/art/promo/thumbnail-hero.png` |
| The three item pictures | the inventory icons (`projects/mosh-pit-*/art/icon/`) |
| Title, tagline, labels, gems, leader line | set and drawn by `tools/compose_thumbnail.py` (Palatino Linotype, a system font) |

Result: `projects/mosh-pit/art/modio/MoshPitOutfit-items-1920x1080.png` (1920 × 1080, 2.1 MB, metadata stripped; the only
file in that folder). The 320 × 180 copy to look at is `projects/mosh-pit/review/thumbnail-320.png`.

## The painting

The first cover used a Blender render of Minthara as the reference. The user, 2026-11-29: "no I don't like that. Let's
use this `C:\T\mosh-pit.png` as the character reference and re-create the thumbnail with that". That file is their
in-game screenshot of a drow wearing the outfit (white hair, blue-grey skin), which is also the first sight of the
outfit on a drow in game.

1. **The reference.** The screenshot, with the game's button prompts covered, set on black at 1024 x 1536, and an enlarged
   crop of her head as a second image (`reference/game/mosh-pit/refpack/thumb/user-character*.png`, local).
2. **One paint pass.** Both went to the image API once, with `projects/mosh-pit/review/thumbnail-hero-prompt.txt`: repaint
   as key art, her face, expression, hair, pose and outfit as the screenshot shows them, a camp at night behind her,
   darkening to the right. Two variants for $0.13 (`reference/game/mosh-pit/refpack/calls.jsonl`; the outfit is at $3.19
   of its $10 cap).
3. **The pick.** Variant 1: its right side is dark, where the panels sit. Variant 2 has a lantern there.
   `projects/mosh-pit/art/promo/thumbnail-hero.png` is that picture, unchanged.

The Minthara render and its paintings stay in `reference/game/minthara-promo/` and the refpack (`thumb-hero-*`), unused.

## Checked

- The outfit on her against the screenshot: five badges (the yellow one on her left chest, three pewter and one coloured on
  her right), the belt and its buckle, rips and pocket bags, the glove and strap on her right arm, the striped wrap and
  bangles on her left, the crossed wrap on her right thigh and the band on her left, four buckled straps a boot.
  Nothing added.
- The words, set by the script: "Mosh Pit Outfit"; "Three pieces. No apologies." [mine, the user may change it:
  `--tagline=`]; "Mosh Pit Crop Top and Cutoffs", "Mosh Pit Wraps and Glove", "Mosh Pit Buckle Boots" (each item's
  `name`).
- At 320 × 180 the title reads and she and every item are recognisable.
- Borrowed from the plate: the frame, panels and ornaments only. Derethee's character, items, words and backdrop are gone
  (a boot loop that crossed a panel's top line was patched).

## To change it

    python tools/compose_thumbnail.py --spec=projects/mosh-pit/thumbnail.json --tagline="..." [--hero=<another painting>] [--dot=x,y]

A different pose or character is a new render and one new paint pass; nothing else is redone.

Public text never says how the picture was made.
