# Kunoichi Outfit inventory icons

Three item icons made through the image API, with the shared prompt of `projects/mosh-pit/icon-brief.md` (the user,
2026-12-06: "icons were never built I don't think"). Calls are logged in `reference/game/kunoichi/refpack/calls.jsonl`
with their prompts beside them (`prompts/icon-*.txt`), against the outfit's $10 cap: four calls, $0.25; $2.27 spent in
all.

## Delivered

| Icon | File | Attached to the call |
|---|---|---|
| Kunoichi Top, Skirt and Fan | `projects/kunoichi-clothes/art/icon/KunoichiClothes.png` | `projects/kunoichi-clothes/review/icon-reference.png` |
| Kunoichi Leggings and Sandals | `projects/kunoichi-footwear/art/icon/KunoichiFootwear.png` | `projects/kunoichi-footwear/review/icon-reference.png` |
| Kunoichi Headband | `projects/kunoichi-accessories/art/icon/KunoichiHeadband.png` | `projects/kunoichi-accessories/review/icon-reference.png` |
| Kunoichi Bag (container) | `projects/kunoichi-clothes/art/container-icon/KunoichiPouch.png` | the Top, Skirt and Fan's reference, for its colours |

The references are renders of the workbench models alone with their stage-6 previews (`tools/render_kunoichi_icon_refs.py`):
the Top, Skirt and Fan from the front quarter (the back quarter and both sides were tried; the wrap top reads only from
the front, and the fan's top still shows behind the waistband), the leggings as they stand, the Headband from behind and
above so the knot and tails show. Each picture came back with real alpha (`--background=transparent`), was fitted by
`tools/fit_icons.py` (1024 x 1024 RGBA, corners at alpha 0, fill 0.92 at alpha 16 and up) and stripped of metadata.
Sheet with the 64 px copies: `projects/kunoichi/review/icons-v1.png`. In the pak since 1.0.0.32.

## What came back that is not the outfit's

- The satin is painted glossy, the leggings most of all (they read as latex); the built satin is matte (roughness 0.80).
- The Headband's tails are cut on a slant; the prompt asked for straight ends. The model's are slanted too, as the
  reference shows, so the icon is right and the prompt was wrong.

## The container

The user picked a drawstring pouch of four ideas (2026-12-06: "Drawstring pouch"; the others a furoshiki bundle, a
lacquered box, the backpack): a kinchaku in the outfit's red satin, a white band at its base and white piping on its rim,
a white cord tied in a bow with two red tassels like the top's laces. It sits in the dusty pink slot frame (`#CE84A2`,
`icon_frame` in `projects/kunoichi-clothes/loot.json`). It is red like the items; the shape and the pink frame set it
apart. Sheet: `projects/kunoichi/review/icons-v2-pouch.png`. In the pak since 1.0.0.33.
