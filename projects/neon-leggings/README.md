# Neon Leggings and Sneakers

Original HUM_F teal leggings and white sneakers combined into one camp-footwear
item (VanityBoots), paired with the adjacent Neon Leotard project. No leg warmers
or other accessories are included.

See the [pair's preview, dye regions and validation notes](../neon-leotard/README.md).

```powershell
python outfit.py build neon-leggings
python outfit.py blender projects/neon-leggings/art/source/HUM_F.blend
```

This directory is the authored footwear source for the single
[Neon Campwear bundle](../neon-campwear/README.md). Build and deploy `neon-campwear`
to install both pieces and **Neon Campwear Bag** together in `NeonCampwear.pak`.
The separate NeonLeggings mod is retired. This is a first prototype: game loading, dyes,
foot/leg hiding and real animation clipping still require in-game verification.
