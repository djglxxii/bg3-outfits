# CC0 source materials for the aerobics leotard

The scans live in `reference/cc0/` (ignored by Git; re-fetch from the links below). They are
CC0, so textures derived from them may ship in the mod, and credit isn't required. Poliigon was
ruled out: its licence forbids game mods, baked textures included (`docs/developer-handbook.md`,
2026-11-22).

Only the weave, relief and roughness variation are used. Every part's colour comes from its dye
channel (stage-1 plan §5.4), so the BM stays greyscale.

## What ships (1.0.0.10)

| Use | Source | Physical size | Maps read, 2k | Local folder |
|---|---|---|---|---|
| Leotard: the knit | Poly Haven [`cotton_jersey`](https://polyhaven.com/a/cotton_jersey) (fetched 2026-11-18) | 263.6 mm tile, drawn at 3× (790.8 mm) | `disp` png 16-bit, `diff` jpg, `rough` jpg | `reference/cc0/polyhaven_cotton_jersey/` |
| Belt, buckle, slider: pebbled vinyl | procedural (Worley cells, `PEBBLE` in `tools/texture_aerobics_leotard.py`) | 1.3 mm cells | none | none |

**Agreed with the user:**
- **The knit:** cotton jersey at 3× its real size, 6° mean slope (2026-11-23, "Let's go with x3").
  At its real size the weave was finer than a texel and the cloth read as plastic.
- **Roughness:** leotard 0.65 (2026-11-23; 0.45 through 1.0.0.4), belt 0.25 (2026-11-23; 0.45
  through 1.0.0.5).
- **Default colours:** the Faerun Colors mod's Heartwarder dye (2026-11-23). Only its two colour
  values are used; no file from that mod ships.

## Tried and not shipped

- Poly Haven [`bi_stretch`](https://polyhaven.com/a/bi_stretch) (polyester activewear,
  264.6 × 264.4 mm), fetched 2026-11-22 and used through 1.0.0.6. At its real size it added a
  0.19° slope, too fine to see. It is still reachable with `--weave=bi`.
- Poly Haven [`crepe_satin`](https://polyhaven.com/a/crepe_satin) was on the shortlist for the
  belt; the procedural pebble replaced it.
- ShareTextures `mesh_fabric_74` and `fabric_118` were looked at (2026-11-23) and not used:
  an open net, and a coarse grey fabric.
