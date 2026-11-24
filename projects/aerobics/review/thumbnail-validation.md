# Aerobics mod.io thumbnail validation

2026-11-23 — created from [the project brief](../thumbnail-brief.md).

Final: [AerobicsInstructorOutfit-items-1920x1080.png](../art/modio/AerobicsInstructorOutfit-items-1920x1080.png).

The brief calls for an original adult instructor. The image therefore uses a
brown-haired human woman with a high ponytail and visible pink headband. Serelith's
separate T-pose sheet was not an input. The four inputs were the Derethee layout
reference and the three current item icons, used for both the worn outfit and
the standalone pieces. [Generation record and exact prompts](thumbnail-generation.json).

## Visual checks

- Gold outer border and corner ornaments, warm dark camp backdrop, full-length
  instructor at left, one tall garment panel and two stacked accessory panels.
- Pink high-cut V-neck leotard with white belt; white high-tops, pink leg warmers,
  one pink headband and two wristbands on the instructor.
- Panels contain one leotard, a pair of shoes with two warmers, and one headband
  with two wristbands; no body/mannequin, extra clothing or brand marks.
- Gold leader line starts at the belt buckle after one targeted correction.
- Item designs and default colours compared with their icons and the local
  item reference renders used for the preceding turnaround. This was an artwork
  check, not a new in-game verification.
- Inspected at 320 × 180: title remains readable, the full character and all three
  item groups remain recognisable. Preview: ignored
  `temp/aerobics/thumbnail/thumbnail-check-320x180.png`.

## Exact text checked visually

1. `Aerobics Instructor Outfit`
2. `Leotard. High-tops. Sweatbands.`
3. `Aerobics Leotard`
4. `High-Tops and Leg Warmers`
5. `Headband and Wristbands`

The title and item names also match the bundle and item manifests. The two long
item labels fit on one line at full size.

## Export checks

- PNG, 1920 × 1080, RGB/opaque, embedded sRGB profile; 2,377,935 bytes, below 8 MB.
- Native output was 1672 × 941; exported with uniform Lanczos fitting to the
  required 16:9 canvas. The fractional vertical trim is less than one source pixel.
- The sole file in `projects/aerobics/art/modio/` is the required final PNG.
- `python outfit.py strip-metadata` run on the final and temporary images;
  decoded pixels and colour profile preserved by the stripping check.
- `python outfit.py strip-metadata --check projects/aerobics/art/modio temp/aerobics/thumbnail`
  reports zero files carrying removable metadata.
- No build, deployment, listing edit or publication was performed.
