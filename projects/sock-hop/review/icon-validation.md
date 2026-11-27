# Sock Hop icon validation

2026-11-27. The artwork follows [the icon brief](../icon-brief.md). The user generated it with their image model from the
in-game item renders (`projects/sock-hop-dress/review/icon-reference.png`, `projects/sock-hop-shoes/review/icon-reference.png`)
and, for the purse, the layout and emblem sketches (`purse-layout.png`, `purse-emblem.png`, drawn by
`tools/draw_sock_hop_purse.py`). The purse is mint, sketch 1.

## Delivery checks

Metadata was stripped on arrival (`python outfit.py strip-metadata`: none was found). All three files measured
1024 × 1024, 8-bit RGBA, with an sRGB chunk [measured]. Every corner is alpha 0. Each has about 4,000 pixels with alpha 1–15,
which the icon builder clears (below 16), as it did for Y2K. `python outfit.py strip-metadata --check projects docs` reported
`0 file(s) carry metadata`.

| Final | Visible alpha bounds (alpha > 16) [measured] | Long side |
| --- | --- | --- |
| [Dress](../../sock-hop-dress/art/icon/SockHopDress.png) | (101, 35)–(929, 1001) | 94% |
| [Mary Janes](../../sock-hop-shoes/art/icon/SockHopMaryJanes.png) | (41, 66)–(984, 954) | 92% |
| [Purse](../../sock-hop-dress/art/container-icon/SockHopPurse.png) | (82, 40)–(941, 983) | 92% |

## Visual review

Compared each with its in-game render, then all three at 64 × 64 in a dark slot, the purse also beside Derethee's basket, the
Aerobics gym bag and the Y2K purse in the bags' dusty pink frame [reviewed].

- **Dress:** one poodle (pom-pom fur, a studded black collar, the leash up to the waistband), one belt with one rectangular
  buckle, short cap sleeves, the white fur collar, the scarf with one knot and two ends floating where the neck would be,
  smaller dots on the scarf than on the skirt, lace only at the hem. At 64 px it reads as a pink-and-black dress with a poodle.
- **Mary Janes:** a pair; one strap and one brass buckle on each outer side, block heels, platforms, round toes, ribbed
  folded cuffs and eyelet lace ruffles. At 64 px they read as black heels with white socks.
- **Purse:** mint frame bag, one handle, a gold frame with a two-ball kiss-lock, one felt poodle with three rhinestones on its
  collar; the pink top with its fur collar, the polka-dot skirt and one Mary Jane in its sock come out of the top, the front
  left clear. At 64 px it reads as a mint handbag with a pink poodle and clothes in it, apart from the other outfits' bags by
  shape and colour.

## Build

1.0.0.29 (`projects/sock-hop/dist/SockHopOutfit.pak`, 28,637,885 bytes, SHA-256 a64054dd3239fb69...). The build made
`Item_ARM_SockHopDress`, `Item_ARM_SockHopShoes` and `Item_LOOT_SockHopDress_Bag` at 144 px (controller), 380 px (tooltip) and
the low-resolution set, and the root templates name them. Decoded from the DDS, the bag's slot icon carries the dusty pink
frame (206, 132, 162) [measured]. Deployed with BG3 closed: the installed pak matches the build; only the Sock Hop entry's
version changed (41 mods). The bag is still named "Sock Hop Test Bag" until the text stage. Awaiting the in-game look.

## In game and text (2026-11-27)

The user on 1.0.0.29: "yes that looks great. finalize the icons and tooltip text". The icons are final. 1.0.0.30
(`SockHopOutfit.pak`, 28,638,079 bytes, SHA-256 fd5ed61ae99f658a...) carries the final text under the existing handles:
the bag is "Sock Hop Poodle Purse" ("Open this purse to find the Sock Hop Dress and the Sock Hop Mary Janes."), the dress's
tooltip reads as it ships (angora top, fur collar, satin scarf, felt skirt), the shoes' is unchanged, and the Mod Manager
text (244 characters, also the mod.io summary) names the items, Body Type 1 and its races, and the purse. Deployed with BG3
closed: the installed pak matches the build; only the Sock Hop entry's version changed (41 mods).
