# CC0 source materials for the Dorothy clothes

Fetched on 2026-11-18 to `reference/cc0/` (ignored by Git; re-fetch from the links
below), after the user approved the list. All three are CC0 (Poly Haven), so textures
derived from them may ship in the mod. Credit is not required; the mod README may still
name the sources.

Only the weave, relief and roughness are used. The colour of every part comes from its
dye channel (stage-1 plan §4.4), so the BM stays greyscale.

| Use | Source and asset | Physical size (w × h) | Maps kept, 2k | Local folder |
|---|---|---|---|---|
| Shorts, vest, belt loops: twill, slub | Poly Haven [`denim_fabric_04`](https://polyhaven.com/a/denim_fabric_04) | 272.9 × 269.3 mm (2048 × 2021 px) | `diff` jpg 4.0 MB, `disp` png 16-bit 7.6 MB, `rough` jpg 4.2 MB | `reference/cc0/polyhaven_denim_fabric_04/` |
| Corset, ribbons, bows: satin surface | Poly Haven [`crepe_satin`](https://polyhaven.com/a/crepe_satin) | 263.2 × 267.9 mm (2048 × 2085 px) | `diff` jpg 3.2 MB, `disp` png 16-bit 8.0 MB, `rough` jpg 4.0 MB | `reference/cc0/polyhaven_crepe_satin/` |
| Stockings: knit | Poly Haven [`cotton_jersey`](https://polyhaven.com/a/cotton_jersey) | 263.6 × 263.8 mm (2048 × 2050 px) | `diff` jpg 3.0 MB, `disp` png 16-bit 7.9 MB, `rough` jpg 4.0 MB | `reference/cc0/polyhaven_cotton_jersey/` |
| Belt: leather grain | Poly Haven [`leather_red_03`](https://polyhaven.com/a/leather_red_03), already fetched for the boots | 300 × 300 mm | 4k `disp`, `rough` | `reference/cc0/polyhaven_leather_red_03/` (see `projects/dorothy-boots/art/source/cc0-materials.md`) |

- **Download:** `https://api.polyhaven.com/files/<id>`, the 2k `jpg` diffuse and
  roughness and the 2k `png` displacement.
- **Not square:** each map's pixel size follows the asset's physical size, so detail is
  scaled by the width (about 7.5–7.8 px per mm).

**Notes for stage 6** (`tools/texture_dorothy_outfit.py`):
- **Scale.** At the stage-5 densities (`review/uv-report.json`: visible cloth about 4,580
  texels/m, the corset front 5,720, the stockings 3,200), every source is finer than the
  atlas. Each source is box-blurred by one pixel before sampling, so it doesn't alias.
- **Denim.** Its 0.7 mm twill wale is near the atlas's limit. It reads as a soft
  diagonal, with slub from the diffuse's luminance.
- **Procedural parts.** Lace eyelets, scallops, embroidery, stitching, the stocking net
  and the elastic ribs aren't scanned. They're drawn per texel from 3D lines and
  measured in mm.
