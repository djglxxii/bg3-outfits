# Harlequin Outfit inventory icons

Three item icons, one for each item, drawn to read for both body types: each item holds a different garment on Body Type 1
and Body Type 2, so the icons show the outfit's look rather than one body's pieces. The user approved the concepts on
2026-12-10 ("go with your recommendations, shared look for all three"). Items are Common (no rarity frame). The pouch
(container) icon is unchanged: `projects/harlequin-motley/art/container-icon/HarlequinPouch.png`.

## Delivered

| Item | File | Subject |
|---|---|---|
| Harlequin Costume | `projects/harlequin-motley/art/icon/HarlequinMotley.png` | a neatly folded bundle of harlequin motley |
| Harlequin Boots | `projects/harlequin-boots/art/icon/HarlequinBoots.png` | a mismatched pair standing together |
| Harlequin Finery | `projects/harlequin-glove/art/icon/HarlequinGlove.png` | a gloved hand holding a monocle by its cord |

File names stay as they were so the module, template and icon names do not change. 1024 x 1024 RGBA, corners at alpha 0,
the subject filling 0.92 of the square at alpha 16 and up, alpha below 16 cleared as the builder does, metadata stripped.
The first set (Body Type 1 pieces only) is in `projects/harlequin/retired/icons-bt1/`. Contact sheet, new beside old, at full
size and 64 px: `projects/harlequin/review/icons-r1/contact.png`.

## Shared look

The same three-quarter view from slightly above and in front, soft upper-left key light with a faint cool rim, semi-realistic
painted 3D rendering, polished gold as the accent in every icon, the subject centred and filling the square, no text, frame,
slot square, floor, shadow, body or mannequin.

## Subjects

Colours are the maps' at the default dye (`projects/harlequin-motley/art/material.json`): purple `#6E26A8`, black `#2A2A2E`,
gold `#E0A030`.

- **Harlequin Costume.** A thick, soft stack of folded satin in large purple and black diamonds with a fine gold line between
  them and gold edging, one fold turned back to show two faces. No sleeves, legs, neckline or collar: it is the cloth, not a
  garment. The diamonds are Body Type 2's trousers' pattern (`projects/harlequin/review/bt2/tex-r6/back.png`).
- **Harlequin Boots.** Two shoes together on one ground line: a gold patent high-heeled ankle shoe with a thin ankle strap and
  buckle, rising into a short purple satin stocking top with a gold band (Body Type 1, `projects/harlequin-boots/review/icon-reference.png`),
  beside a black leather riding boot, ankle high, with a strap round the ankle and a gold buckle (Body Type 2,
  `projects/harlequin/review/bt2/boots-r10/review/alone-side.png`). They differ by silhouette: tall and slender against low and sturdy.
- **Harlequin Finery.** A hand in a long black satin fingerless glove with a gold band round the open top, the fingertips and
  thumb tip showing, pinching the black silk cord of a gold-rimmed monocle (clear glass, a tiny gold knot at the cord's end)
  that hangs below the hand. The arm lies from the upper right (gold band) to the lower left (hand). The glove is Body Type 1's
  (`projects/harlequin-glove/review/icon-reference.png`); the monocle and its cord are Body Type 2's
  (`projects/harlequin/review/bt2/monocle-r1/tex-monocle-alone.png`).

## What is not the outfit's

- The boots' stocking is a short purple top only; Body Type 1's stockings are purple on one leg and black on the other and
  thigh high, which would not fit beside the boot.
- The riding boot's strap sits a little higher on the shaft and its heel is chunkier than the model's.
- The hand and the monocle's lens are the icon's own: the outfit has no hand, and the Body Type 2 monocle is worn at the eye.
- The costume's diamonds are larger and its gold lines thicker than on the trousers, so they read at 64 px.
