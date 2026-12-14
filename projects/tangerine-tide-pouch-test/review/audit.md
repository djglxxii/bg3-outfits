# Tangerine Tide | Pouch fit test 01 from copper study 03 | 14 December

[Study review](../../tangerine-tide-clothes/review/audit.md) · [Current measurements](../../tangerine-tide/review/copper-blockout/proportions.json) · [Movement](../../tangerine-tide/review/copper-blockout/checks.json)

## Design

Camp clothes, HUM_F. Stretch jersey pullover, waist-supported woven skirt, briefs and attached left pouch. This separate study checks volumes only. Its level Pop Princess stand-in has 16 faces after combining adjacent pleats. Use the approved draped pattern for the finished skirt. Blue stripes are temporary material guides.

## Fit

In rest pose the closed tee clears the body by at least 1.38 mm at sampled vertices and clears the skirt by 1.22 mm. The straight tee hem sits 12.4 mm under the band in this study. The intended 50 mm tuck needs the actual pattern. The first stretched tuck crossed skin. The skirt spans the seat, widening to 449 by 321 mm, hem 89.5 cm. No rest crossings between skirt and body, briefs, bag or tee. Glossy tiles show regular pressed folds and a smooth chest, with some horizontal shading at the waist. Check underarm and neck with the final bindings.

Temporary weights, 685 frames at 15 Hz across both rigs plus shared sneaks. Hands clear the pouch. Hand against skirt in 13 walk frames. Leg region intersects pouch assembly in 10 sprint frames and skirt in 354 frames, including 301 sneak frames. This is a failed motion check. Bare skin was included under the skirt. Recheck actual visible skin and cloth with the eventual hem treatment.

## Construction

| Volume | Support, overlap, thickness and edge in study 03 |
| --- | --- |
| Tee | Shoulder-supported Y2K variant with integrated short sleeves. Closed returns on V, cuffs and straight hem. Binding colour and final seam work pending. |
| Skirt | Band encloses pleat heads, over jersey. Closed to the donor inner surface at the hem. Separate short lining and side closure pending. |
| Briefs | Stretch against hips under skirt. Existing single-surface Larian lower half with fitted front, rolled edges. Gusset finish pending. |
| Mount | 12 mm deep rounded bridge touches waistband and bag. Stand-in for stitched bridge and two loops. |
| Bag | 18 mm rounded body suspended from bridge, clear of skirt at rest. Gusset represented by volume. |
| Flap | 4 mm plate over bag. Hinge and snap pending. |
| Keepers | Two solid 9 mm rounded blocks cross rings and flap. Folded ends pending. |
| Rings | Two closed 6 mm round sections, 74 mm outside, retained at crowns. No loose cords. |

Export copy only. Nine vertices on the upper left edge of the briefs moved by at most 0.80 mm to eliminate four intersecting triangle pairs. Reimported GLB against the rest body and skirt returned zero crossings for both. Raking views show uneven highlights near the folded edge, hidden under the skirt. All ten mesh reports have zero failed checks. The test samples the existing Pop Princess B swatches, with deliberate UV sharing. Two cancelled tangents at the briefs edge use perpendicular unit directions for the flat normal swatch. There are no production maps or final closures in this test.

## Opening

Pullover and stretch briefs. The test waistband is continuous. The hidden right zip and hook, working pocket flap and snap must be tested at construction. This mesh cannot establish dressing clearance.

## Independent review

Study 03, 2026-12-14. The independent reviewer found a continuous waistband with no visible opening. A 753 mm band needs roughly 32% stretch to pass a 996 mm seat. The user confirmed retaining the concealed right zip and hook for detailed construction. The tee spans the bust naturally, skirt bridges seat and thighs and hem reads level. Stretch openings, brief fit and edges, tee finishes, pouch attachment and pocket access, seated and raised-arm behaviour remain unverified. The user wants to judge pouch contact in game and accepts some clipping. Keep the study placement for that check. This test isolates the camp clothes. Only the hidden briefs changed at export. The boots are excluded.

The independent review of test01 briefs found no established fault. The pull-on cut and broad hip support look plausible. Stretch over the hips (about 27% needed), centre-front clearance, inside edge finish and behaviour in sitting or long strides remain unverified.

The user accepted the left hip pouch in Pouch Fit Test 01 on 14 December 2026. Keep the Study 03 placement and ring spacing. Minor clipping is acceptable. This decision covers the pouch only.

## Test 02: the new tee and skirt, 14 December

The user: "take them to the in-game test as they are". `tools/export_tangerine_tide_test.py` swaps in the untucked tee
(TT_Tee, the Y2K surface kept, hem 118.2 cm) and the 16-pleat Pop Princess skirt (TT_Skirt, band top 115.5 cm, hem 88 cm),
skinned with the Pop Princess weights (`tools/skin_tangerine_tide_clothes.py`); the study's briefs as before; the pouch
moved down 18.2 mm with the band (`tools/fit_tangerine_tide_pouch_to_skirt.py`). Their garment reviews, the fresh-eyes
findings and the user's decisions are in [the clothes review](../../tangerine-tide-clothes/review/audit.md) (16-pleat
skirt; untucked tee). Test swatch UVs; six tee faces have no UV area (test projection only). Tee pose check
(`stage4-tee-poses.json` in the clothes review): the skin meets only the tee's inner layer at the underarm in the walk
(hidden behind the outer layer); the outer layer alone crosses the skin in 2 of 18 walk/run frames, under 4 mm at the
armpit. Fold pairs at the underarm as the Pop Princess covered tee. To judge in game.

In game, 14 December (test 1.0.0.2 / boots 1.0.0.1), the user: "This looks good to me."

## Test 03: rings on the skirt, real UVs and painted textures, 14 December

The pouch is dropped and the rings and tabs are on the skirt (reviewed in
[the clothes review](../../tangerine-tide-clothes/review/audit.md), "Rings on the skirt"). `tools/export_tangerine_tide_test.py
--real` keeps the stage-5 UVs and copies the clothes item's image-model textures with the painted wear the user approved
("apply the skirt wear, then do the boots and tee"). One mesh change since test 02: the briefs were laid back under the
16-pleat skirt (`tools/fit_tangerine_tide_briefs_under.py`): they crossed its leather in 692 triangle pairs at the hips,
showing as orange patches in the textured close-up. Now 2.5 mm inside the leather and 1.2 mm off the skin, moved at most
6.3 mm, 0 crossings with the leather or the body; they still pass the skirt's lining, which is hidden under the leather.
Design, fit and construction of the briefs are otherwise unchanged (hidden under the skirt; no fresh-eyes review alone, as
before). Export check: the briefs keep Larian's UV layout, 5 faces of which collapse in UV space (hidden; as the
Harlequin coat's Larian layout). To judge in game: the textures and wear, and the briefs never showing through.

## Test 04: 14 mm rings, briefs weights, smoother tee, 14 December

From the user's notes on test 03 ("The boots are perfect"): rings widened to a 14 mm band, the briefs given the skirt's
weights where they lie under it, the tee's jersey smoothed. Garment review, motion numbers and fresh eyes in
[the clothes review](../../tangerine-tide-clothes/review/audit.md), "Rings widened to 14 mm; briefs weights; jersey
smoothed". To judge in game: the briefs in the sneak and sprint (fewer crossings, not none), the rings, the tee.

## Test 05: rings at 70 degrees and the braided belt, 14 December

Garment review in [the clothes review](../../tangerine-tide-clothes/review/audit.md), "Rings at 70 degrees; the braided
belt". To judge in game: the belt and its braid, the rings at the side against the hands in the walk.

## Test 06: the buckle made to fasten, 14 December

See [the clothes review](../../tangerine-tide-clothes/review/audit.md), "The buckle made to fasten".

## Test 08: V-neck stitching, 14 December

See [the clothes review](../../tangerine-tide-clothes/review/audit.md), "V-neck stitching". Texture only.

<!-- audited-meshes
HUM_F.glb 1ea1a3c73205dd2ae1938f037c7a87856d882adbc4227cef303362457b61fd65
-->
