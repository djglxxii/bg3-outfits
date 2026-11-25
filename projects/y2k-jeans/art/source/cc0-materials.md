# CC0 source materials for the cargo jeans and sneakers

In `reference/cc0/` (ignored by Git; re-fetch from the links below). All are CC0, so textures derived from them may ship in the mod.
Credit isn't required. Only grain, relief and roughness variation are used: every part's colour comes from its dye channel, apart
from a small warm or cool tint on the denim (stage-1 plan §17). `tools/texture_y2k_jeans.py` reads them.

| Use | Source and asset | Physical size (w × h) | Maps read | Local folder |
|---|---|---|---|---|
| Denim: weave and slub | Poly Haven [`denim_fabric_06`](https://polyhaven.com/a/denim_fabric_06), fetched 2026-11-24 | 254 × 254 mm; drawn at 381 mm, turned a quarter | 2k: `disp` png, `diff` jpg (as variation), `rough` jpg | `reference/cc0/polyhaven_denim_fabric_06/` |
| Toe, straps, patch: leather grain | Poly Haven [`leather_white`](https://polyhaven.com/a/leather_white), fetched 2026-11-22 | 300 × 300 mm | 2k: `disp` png | `reference/cc0/polyhaven_leather_white/` |
| Suede | ambientCG [`Leather039`](https://ambientcg.com/view?id=Leather039), fetched 2026-11-24 | none given; drawn at 180 mm (mine) | 2K JPG: Displacement, Color (as variation) | `reference/cc0/ambientcg_leather039/maps/` |
| Soles: rubber micro-relief | ambientCG [`Rubber004`](https://ambientcg.com/view?id=Rubber004), fetched for Dorothy's boots | listed 75 × 75 mm | 2K PNG: Displacement | `reference/cc0/ambientcg_Rubber004/` |

**Procedural:** the wash, whiskers, wrinkles, puckers, stitching, buttonhole, bar tacks, hem roping, air mesh, collar knit, lace
herringbone, punched eyelets and the tread. They're drawn per texel from 3D position, tagged lines and the meshes' own coordinates.

**Badge lettering:** `shared/badge/badge-natural20.png`, drawn by `tools/draw_badge.py` in Inter Black (SIL Open Font License 1.1). Only the drawn letters
ship, not the font.
