# Harlequin Outfit inventory icons

Three item icons made through the image API (the user, 2026-12-01: "feel free to use the image API if any painting will
enhance the outfit"; "move on to release work"), with the shared prompt of `projects/hello-owlie/icon-brief.md`. Calls are
logged in `reference/game/harlequin/refpack/calls.jsonl` with their prompts beside them (`prompts/icon-*.txt`), against
the outfit's $10 cap: five calls, $0.27; $1.12 spent in all.

## Delivered

| Icon | File | Attached to the call |
|---|---|---|
| Harlequin Motley | `projects/harlequin-motley/art/icon/HarlequinMotley.png` | `projects/harlequin-motley/review/icon-reference.png` |
| Harlequin Heels and Stockings | `projects/harlequin-boots/art/icon/HarlequinBoots.png` | `projects/harlequin-boots/review/icon-reference.png` |
| Harlequin Glove | `projects/harlequin-glove/art/icon/HarlequinGlove.png` | `projects/harlequin-glove/review/icon-reference.png` |
| Harlequin Pouch (container) | `projects/harlequin-motley/art/container-icon/HarlequinPouch.png` | the Motley's reference, for its colours |

The references are renders of the in-game models alone, with their own maps (`tools/render_harlequin_icon_refs.py`; the
stockings as a pair, the glove turned upright). Each picture came back with real alpha (`--background=transparent`), was
fitted by `tools/fit_icons.py` (1024 x 1024 RGBA, corners at alpha 0, fill 0.92 at alpha 16 and up) and stripped of
metadata. Sheet with the 64 px copies: `projects/harlequin/review/icons-v1.png`.

## What came back that is not the outfit's

- The Motley's icon shows the shoulder straps crossing in front of the neckline; on the model they cross at the back.
- The boots' ankle strap is drawn as two bands; the model has one strap with a buckle.
- The glove's first icon stood upright and was a sliver at 64 px; the user had it redone lying diagonally (2026-12-01:
  "redo the glove icon diagonally"), from the reference turned 42 degrees. Its finger openings are drawn as short finger
  stubs.

## The container

The user picked the drawstring pouch of four ideas (2026-12-01: "Go with the drawstring pouch"): satin in purple and
black diamonds with gold piping, a gold cord and beads, a glimpse of the dotted purple at its mouth. It sits in the dusty
pink slot frame (`#CE84A2`, `icon_frame` in `projects/harlequin-motley/loot.json`). Sheet: `projects/harlequin/review/icons-v2.png`.
