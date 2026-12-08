# Hello Owlie Outfit inventory icons: brief for the image model

Three item icons and the container's, made through the image API at the user's word (2026-11-30: "use the gpt-image
API to generate the icons"), with the rules and the shared prompt of `projects/mosh-pit/icon-brief.md`. Calls are logged
in `reference/game/hello-owlie/refpack/calls.jsonl` with their prompts beside them (`prompts/icon-*.txt`), against the
outfit's $10 cap: four calls, $0.26; $2.11 spent in all.

## Delivered

| Icon | File | Attached to the call |
|---|---|---|
| Hello Owlie Top and Shorts | `projects/hello-owlie-top/art/icon/HelloOwlieTop.png` | `projects/hello-owlie-top/review/icon-reference.png` |
| Hello Owlie Top, Shorts and Jacket | `projects/hello-owlie-jacket/art/icon/HelloOwlieJacket.png` | `projects/hello-owlie-jacket/review/icon-reference.png` |
| Hello Owlie Boots | `projects/hello-owlie-boots/art/icon/HelloOwlieBoots.png` | `projects/hello-owlie-boots/review/icon-reference.png` |
| Hello Owlie Gift Bag (container) | `projects/hello-owlie-top/art/container-icon/HelloOwlieGiftBag.png` | `projects/hello-owlie/art/mascot/owlie-head.png` and the jacket item's reference |

The references are renders of the in-game models alone, with their own maps (`tools/render_hello_owlie_icon_refs.py`).
Each picture came back with real alpha (`--background=transparent`), was fitted by `tools/fit_icons.py`
(1024 x 1024 RGBA, corners at alpha 0, fill 0.92 at alpha 16 and up) and stripped of metadata. Sheet with the 64 px
copies: `projects/hello-owlie/review/icons-v1.png`.

## Subjects

The colours are read off the reference renders (median of the pink and of the white pixels): top `#E0B0C2`, jacket
`#D8ACC0`, boots `#F3C3D1`, white `#FFF9FF`.

- **Top and Shorts:** the pink crop top with the owlbear cub patch above white denim cut-offs with heart cut-outs, the
  pink eyelet belt, and the garters with heart charms down to the thigh bands. No jacket.
- **Top, Shorts and Jacket:** the same with the cropped jacket worn open over it; the jacket is the largest shape and
  what tells the two icons apart at 64 px. The prompt asked for the sleeves relaxed at the sides (the reference has
  them spread).
- **Boots:** the pair side by side, fur cuffs, pom-poms, the cub's face on each foot.
- **Container:** the user picked the gift bag of six ideas (2026-11-30: "Gift Bag sounds good"): a glossy paper bag in
  deep raspberry pink (`#E0558F`, mine: stronger than the pale pink items so it differs by colour), white rope
  handles, a white bow, the cub's face printed on the front, tissue paper and the outfit peeking out. It sits in the
  dusty pink slot frame (`#CE84A2`, `icon_frame` in `projects/hello-owlie-top/loot.json`).

The user on the sheet, 2026-11-30: "Yes, keep them".

## What came back that is not the outfit's

- The bag's contents show a pink laced shoe; the outfit's boots have no laces. At 64 px it reads as pink cloth.
- The icons' jacket has a plain collar and its heart panels sit a little differently from the model's; the top's
  garter charms are single hearts where the model has double hearts.

## The Marvelous Designer jacket (1.0.0.30, 2026-12-07)

The user: "redo the icon and thumbnail with the new jacket". The jacket item's reference was rendered again from the MD
workbench (`tools/render_hello_owlie_icon_refs.py --item=jacket` on `hello-owlie-mdtest.blend`); prompt
`prompts/icon-jacket-md.txt` (the stand collar, the zip up it, no lapels); two candidates for $0.13, the second fitted
(fill 0.920). Its stripes carry no hearts, as on the model.