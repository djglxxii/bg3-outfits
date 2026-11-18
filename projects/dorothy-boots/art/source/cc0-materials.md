# CC0 source materials for the Dorothy boots

Fetched on 2026-11-18 to `reference/cc0/` (ignored by Git; re-fetch from the links
below). All four are CC0, so textures derived from them may ship in the mod. Credit is
not required; the mod README may still name the sources.

Only the PNG maps were kept. The ambientCG zips also hold a `.blend`, `.usdc`, `.mtlx`
and `.tres`; those were not extracted, and the zips were deleted.

| Use | Source and asset | Physical size | Maps kept | Local folder |
|---|---|---|---|---|
| Upper: main grain | Poly Haven [`leather_red_03`](https://polyhaven.com/a/leather_red_03) ("even, smooth, new, lustrous") | 300 × 300 mm | 4k PNG: `nor_gl`, `rough`, `disp` (16-bit) | `reference/cc0/polyhaven_leather_red_03/` |
| Upper: pebbled grain, the alternative | Poly Haven [`leather_red_02`](https://polyhaven.com/a/leather_red_02) ("smooth, creased, wrinkled") | 600 × 600 mm | 4k PNG: `nor_gl`, `rough`, `disp` (16-bit) | `reference/cc0/polyhaven_leather_red_02/` |
| Wear: scuffs and scratches | ambientCG [`Leather014`](https://ambientcg.com/view?id=Leather014) ("old, scratched, scuffs, used") | not listed | 2K PNG: Color, Displacement (16-bit), NormalGL, NormalDX, Roughness | `reference/cc0/ambientcg_Leather014/` |
| Sole: rubber | ambientCG [`Rubber004`](https://ambientcg.com/view?id=Rubber004) (black, fine speckle) | listed 75 × 75 | 2K PNG: Color, Displacement (16-bit), NormalGL, NormalDX, Roughness | `reference/cc0/ambientcg_Rubber004/` |

- **Poly Haven:** the maps came from `https://api.polyhaven.com/files/<id>` (4k, png).
  The MD5s matched the API's.
- **ambientCG:** `https://ambientcg.com/get?file=<id>_2K-PNG.zip`.

**Relief, measured from the normal maps:**
- **`leather_red_03`** has a mean surface tilt of 2.1° (95th percentile 4.6°). It is a
  fine, even grain that reads as smooth, polished leather.
- **`leather_red_02`** has a mean tilt of 10.4° (95th percentile 24°). It is a strong
  pebble grain with cells about 8–9 mm across at true scale. Its "creased" tag refers
  to the drape in its preview, not to the normal map.
- **Flex creases** at the instep and ankle will be procedural, placed where the pose
  tests bend the upper.

**Notes for stage 6:**
- BG3 wants DirectX-green normals (`bg3-ag`). The Poly Haven `nor_gl` maps are OpenGL
  green, so invert G when combining them, or use ambientCG's NormalDX.
- The source colour is irrelevant for dyed parts. The BM stays near-greyscale (shading
  and detail only), and the dye sets the colour.
- Eyelets, hooks, rivets and laces are only a few texels across. They get procedural
  roughness and metalness, and a procedural weave or twist, not a scanned texture.
- **Texel density.** `leather_red_03` at 4k over 300 mm is about 13,700 texels/m. A
  4096 boot atlas will be well under that, so the grain won't be the limit.
