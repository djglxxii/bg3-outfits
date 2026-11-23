# CC0 source materials for the high-tops and leg warmers

Fetched to `reference/cc0/` (ignored by Git; re-fetch from the links below) after the user
approved them. All are CC0, so textures derived from them may ship in the mod. Credit isn't
required. Poliigon was ruled out: its licence forbids game mods, baked textures included
(`docs/developer-handbook.md`, 2026-11-22).

Only the grain, relief and roughness variation are used. Every part's colour comes from its dye
channel (stage-1 plan §5.4), so the BM stays greyscale. `tools/texture_aerobics_footwear.py`
reads them.

| Use | Source and asset | Physical size (w × h) | Maps read | Local folder |
|---|---|---|---|---|
| Sneaker upper, eyestays, padded tongue: smooth white leather | Poly Haven [`leather_white`](https://polyhaven.com/a/leather_white), fetched 2026-11-22 | 300 × 300 mm (2048 × 2048 px) | 2k: `disp` png 16-bit, `rough` jpg | `reference/cc0/polyhaven_leather_white/` |
| Cupsole, outsole: rubber micro-relief and speckle | ambientCG [`Rubber004`](https://ambientcg.com/view?id=Rubber004), fetched for Dorothy's boots | listed 75 × 75 mm (see `projects/dorothy-boots/art/source/cc0-materials.md`) | 2K PNG: Displacement, Color | `reference/cc0/ambientcg_Rubber004/` |
| Leg warmers: the knit (stage 6 candidates, plan §12.2) | ambientCG [`Fabric031`](https://ambientcg.com/view?id=Fabric031), fetched 2026-11-23 | none given; about 410 wales × 293 rows a tile [measured, FFT]; drawn at 470 mm (stitches about 1.15 × 1.6 mm) | 2K JPG: Displacement | `reference/cc0/ambientcg_Fabric031/` |

**Procedural:** the leg warmers' rib and, in the bulkier candidates, their knit stitches (one
wale per grid column or fewer, so the knit follows the tube); the sole's dotted tread; the stitch
rows; the tag's weave; the laces' herringbone; the eyelets' plating. They're drawn per texel from
the mesh's own coordinates and tagged lines, as Dorothy's were.

## Not used

- Poly Haven [`cotton_jersey`](https://polyhaven.com/a/cotton_jersey) (the leotard's knit) was the
  first pick for the warmers; plan §12.2 replaced it with Fabric031, a wool knit.
