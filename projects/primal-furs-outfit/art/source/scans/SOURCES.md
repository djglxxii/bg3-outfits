# Texture scan sources

These are CC0 (public domain) scans, used as source material for Primal Furs
textures. No attribution is required. All three were downloaded on 2026-10-12 at
2K resolution.

| Folder | Asset | Use | Licence |
| --- | --- | --- | --- |
| `Leather039/` | [ambientCG Leather 039](https://ambientcg.com/view?id=Leather039) | Light suede base for the hide | [CC0](https://docs.ambientcg.com/license/) |
| `brown_leather/` | [Poly Haven Brown Leather](https://polyhaven.com/a/brown_leather) | Darker mottling and crease detail | [CC0](https://polyhaven.com/license) |
| `curly_teddy_natural/` | [Poly Haven Curly Teddy Natural](https://polyhaven.com/a/curly_teddy_natural) | Fur underlayer colour and texture | [CC0](https://polyhaven.com/license) |

- **Poly Haven:** each file matched the MD5 published by the Poly Haven files API.
- **ambientCG:** the `Leather039_2K-JPG.zip` archive passed its integrity check.
  Only its colour, OpenGL normal, roughness and displacement images were kept.
- **Normal maps** here are OpenGL-style (`nor_gl`, `NormalGL`). BG3 expects
  DirectX-style green, so invert green when baking game maps (see
  [the art workflow](../../../../../docs/outfit-art-workflow.md#4-texture-maps)).
