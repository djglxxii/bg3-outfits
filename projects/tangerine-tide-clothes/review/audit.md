# Tangerine Tide | Copper proportion study 03 | 14 December

[Earlier review](audit-previous-2026-12-12.md) · [Current measurements](../../tangerine-tide/review/copper-blockout/proportions.json) · [Movement](../../tangerine-tide/review/copper-blockout/checks.json)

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

## Opening

Pullover and stretch briefs. The test waistband is continuous. The hidden right zip and hook, working pocket flap and snap must be tested at construction. This mesh cannot establish dressing clearance.

## Independent review

Study 03, 2026-12-14. The independent reviewer found a continuous waistband with no visible opening. A 753 mm band needs roughly 32% stretch to pass a 996 mm seat. The user confirmed retaining the concealed right zip and hook for detailed construction. The tee spans the bust naturally, skirt bridges seat and thighs and hem reads level. Stretch openings, brief fit and edges, tee finishes, pouch attachment and pocket access, seated and raised-arm behaviour remain unverified. The user wants to judge pouch contact in game and accepts some clipping. Keep the study placement for that check. No shipping mesh stamp.

## 16-pleat skirt, 14 December (copper redo)

Built by `tools/create_tangerine_tide_skirt.py` (the Pop Princess Modest skirt's recipe, 16 pleats, 6 segments a face):
12,288 triangles, no self crossings, body crossings only the lining and closed edges under the outside at the waist,
the same counts as the Pop Princess skirt that passed in game (`stage3-skirt.json`). Renders and raking close-ups:
`skirt16/`.

Fresh eyes (garment-reviewer, 2026-12-14): faults: no opening shown (band 690-750 mm against a 996 mm hip); lining
joined to the hem, which would lock real pleats. Could not judge: pleat depth (12 mm), the band's ease, bending and
sitting. Sound: band snug on the high hip, pleats hang from it, level hem, back bridges the seat, all pleats one way.

The user: "paint the zip, leave the lining and pleats for now. I will inspect in-game. I just mostly want the pleat
realistic look, but they do not actually have to work independent of each other." The concealed right-side zip and hook
are painted at stage 6; the closed hem and 12 mm depth stay.

## Untucked tee, 14 December (copper redo)

The user: a slight gap of skin between the tee and the skirt, the tee not tucked. Built by
`tools/create_tangerine_tide_tee.py -- --keep-y2k --hem=118.2 --tuck=119.2 --press=100,101 --hem-paint=120.7`: the
shipped Y2K tee's surface kept where it exists (as the Pop Princess covered tee), the V recut, rows grown plumb below
the cut hem to 118.2 cm (2 cm above the skirt's band top at 116.2 cm), the waist join smoothed. 80,634 triangles, no
crossings, at least 1.0 mm off the skin, thickness at least 0.8 mm (5.9% under 2 mm). Renders: `untucked/`.

The first untucked build (the script's torso reshaping on) had "bubbles" above the bust (the user) and a waist that
clung (fresh eyes); three tweaks to the reshaping failed; `--keep-y2k` removed both. Fresh eyes on this build: no
faults. Could not judge: the dip between the breasts (the Y2K tee's own shape, passed in game), the garment's girths,
raised arms, faceted shading on the back of the left sleeve and a small kink at the hem's side corners in close-up.
