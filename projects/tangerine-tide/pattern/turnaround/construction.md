# Tangerine Tide | Copper skirt, fitting draft 01

[Pattern sheet](skirt-pattern.png) · [Flat pieces](skirt.json) · [Seam lengths](seams.svg) · [Checks](skirt-checks.json) · [Rest measurements](measurements.json)

This is the 14 December copper redesign. The earlier slit pattern one directory up is historical. No cloth has been sewn or draped for this draft.

## How to read the sheet

The outer pieces lie face up. The numbered areas are the 16 visible faces. Each concealed return uses two 18 mm legs. Each panel begins and ends with a half return so the two side seams meet in valleys. Front face 4 and rear face 5 sit on the centre lines. Press clockwise in sheet order from front 1 through 7, then back 1 through 9, returning to front 1. The last rear fold covers the right zip and stays free of the teeth. The remaining ridges are held for 20 mm below the band.

The 627 mm front top folds down to 375 mm and the 714 mm back to 390 mm. The two intake differences on the raw seam sheet are intentional. Use the face intervals in waist_map_mm left to right on the flat sheet. The named top outline itself runs in the opposite direction. Register the three layers at each return before joining the waistband. Never distribute the 576 mm as loose gathering. The crest and placement at a side seam sit 18 mm from its valley.

## Fit decisions to verify in cloth

- The [approved inventory](../../reference/pack/objects.md) sets a 30 mm high band, level hem, 255 mm vertical drop below the band and 20 mm shorter lining. The [construction file](../../reference/pack/pieces.json) supplies the counts, return depth, closure and working girths.
- Front body arcs at the upper and lower band edges are approximately 344 and 369 mm on the [HUM_F section table](../body-sections.json). The first draft uses 350 and 375 mm including tuck and ease. The back carries the balance. The side seam measures 31.94 mm along the slope. The band and facing share the seam line. Add stay tape and the separate 15 mm double-layer hook extension at the front right end. Finish the rear end to take the bar.
- The flat sector gives 263.7 mm along a fold, from the vertical drop and change in circumference divided by 2π. This first approximation gives 1,062 mm at the hip, 6 mm above the 1,056 mm target. The 1,186 mm finished hem excludes the hidden returns. Check the level and sweep after settling. The 150 mm zip runs along the sloping edge, so its lower stop may sit about 5 mm higher than the nominal height.
- The lining opens at the same right seam. Its projected girth matches the shell through the stitched zone. Below that, the folds need to give up to about 1 mm each for the lining and a trial 8 mm total clearance. This arithmetic checks circumferences only. Check local tension and walking room in the drape.
- The front band mark comes from projecting the accepted test bridge centre onto the body tape at 116.5 cm. It is 101.4 mm along the band from centre front toward her left. Keep the 100 mm bridge and backing on the outer band. Confirm its position against the test in 3D before attaching the pouch.
- All dimensions are sewing lines. No seam allowances. Hem turnings are additional for physical cutting. The panel split, truing and line shapes are design choices for this first fitting.

## Workshop notes

The [earlier fold trial](../../../../docs/pattern-from-description/skirt-md-report-1.md) opened its pleats when sewn as independent strips. Test a single internal ridge and valley with their placement line before sewing both panels. Avoid the [previously hung import path](../../../../docs/pattern-from-description/skirt-md-report-2.md). Check the first drape alone before wearing it on the avatar.

Rebuild with `python tools/draft_tangerine_copper.py` and `python tools/draw_tangerine_copper_pattern.py`, then strip metadata from the sheet.

The user approved the flat pattern on 14 December 2026. Next check a single internal pleat before sewing the full skirt.
