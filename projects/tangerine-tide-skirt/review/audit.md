# Tangerine Tide | Copper proportion study 03 | 14 December

> The Tangerine Tide Skirt is cut from the Tee and Skirt item for players who copy it to another slot (the user, 2026-12-14). Its pieces are the same meshes, exported unchanged with `tools/export_tangerine_tide_test.py --pieces=`, so the garment review below, written for the Tee and Skirt, covers it.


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

## Rings on the skirt, 2026-12-14 (pouch dropped)

The user dropped the hip pouch and asked for rings on the skirt, both sides, flat, enlarged, decorative only.
Built by `tools/create_tangerine_tide_rings.py`: two 90 mm flat rings (6 x 2 mm band) a hip at 55 deg, each held by
a 12 mm, 1 mm brown leather tab folded round its top bar (down past the bar, round it, back up onto itself) and
sewn flat to the outer pleat face; the upper tab at the waistband seam. Rings and tabs carry the skirt's own weights
per vertex. Shaped to a smoothed hip: middle about 3 mm off the skirt, edges up to about 15 mm where the ring spans
the hip and pleat steps; the user: "keep them as they are, judge in game". Crossings: none with skirt, tee, body or
each other. Movement (`tools/check_tangerine_tide_rings.py`, human and elf idle, walk, run, sprint, sneak): hands
and forearms touch the rings in no frame; thigh contacts with the rings in sprint and sneak are no more than the
skirt's own at that spot. Renders: `review/rings6/`.

Fresh eyes (garment-reviewer, renders and hip measurements only): no faults. Could not judge, with answers:
- Tab loop: it is closed; the tab doubles back behind the bar onto itself (built so, not visible in the close-ups).
- Lower tab near a pleat fold would stop the pleat opening: the pleats are skinned, not simulated, and never open in
  game; the user asked for the realistic look only, not working pleats (2026-12-14).
- Hands at 55 deg: the movement check shows no hand contact in any loop.
- Sitting: the lower ring lies on the thigh above the hem; to judge in game.

## Rings widened to 14 mm; briefs weights; jersey smoothed (14 December)

The user, after test 1.0.0.3: "The boots are perfect"; rings "more like the 2nd ring" (a broader band), chose "14mm" from
`ring-band-options.png`; "the briefs are clipping through the skirt, and noticeably in the back while sneaking"; the tee
"looks a little rougher than I would like".
- Rings: band 14 x 2.5 mm (was 6 x 2), 90 mm across, same tabs and placement; 0 crossings with the skirt, tabs, tee and
  body. UV: one texel of overlap between two neighbouring faces of a ring (plain steel), accepted.
- Briefs: weights blended to the skirt's at the nearest point of its leather (`tools/skin_tangerine_tide_briefs.py`, full
  within 8 mm, own beyond 30 mm; positions unchanged). `tools/check_tangerine_tide_briefs_motion.py`: idle, walk and run,
  human and elf, from a crossing in nearly every frame to none; sneak from 130 of 134 frames (394 pairs most, 77% at the
  back) to 88 (73 most); sprint about half the frames, at the front of the thigh. Wider blend (20/60 mm) no better; more
  room inside the leather (4.5 mm) cut the sneak to 38 frames but put the briefs into the skin in 210 places at rest, so
  not kept (three tries, the first kept). Sneak idle (crouched): the skirt folds into her lap there and crosses the
  body itself.
- Tee: jersey swatch tone contrast 0.4 of the swatch's, knit relief 0.010 mm per SD (was 1.0, 0.025) [mine].
- Fresh eyes (rings14 renders): one fault, no opening: the user's decision stands (the concealed right zip and hook are
  painted, "paint the zip"). Could not judge: ring flatness (the rings are curved to the hip, the user: "keep them as they
  are, judge in game"), tab turn-back (each tab folds behind its bar, as built), hands (the motion check: no contact in
  any loop), sitting (in game).

## Rings at 70 degrees; the braided belt (14 December)

- Rings moved from 55 to 70 degrees from the front (the user: "move the rings more to the side"; "keep 70"). Motion check
  (`tools/check_tangerine_tide_rings.py` on a copy): hands touch a ring in 2 of 30 human walk frames, none in any other
  loop, human or elf (at 55: none); thighs reach a ring in the sprint and sneak where they already pass the skirt. 65
  degrees: a tab into the pleats at rest. Fresh eyes (rings70): no opening (the user's painted right zip stands; at 70
  degrees the zip is about 20 degrees behind the rings); fingers over the rings in the clay A-pose (the game's loops:
  the 2 walk frames above). The user chose 70.
- Belt (the user: "add the belt with code-drawn braid"): `tools/create_tangerine_tide_belt.py`, a copy of the Aerobics
  belt recipe (passed in game). Design: a 22 mm braided leather belt on the 31 mm waistband, a frame buckle at the centre
  front with the end passing over its centre bar, five 10 mm belt loops sewn to the band (+-0.24 and +-0.62 of the half
  length from the front, and the centre back). Fit: 0.8 mm off the band (taut on its convex hull, pushed out where the
  band bulges); weights the skirt's own at each vertex, so it moves with the band. Construction: belt 2.5 mm thick,
  rounded section; buckle frame 2 mm, 0.5 mm off the belt; loops 2 mm, wrapping the belt, ends tucked to the band.
  0 crossings with the skirt, tee, rings, tabs, body and each other. Braid drawn in the texture (strands at +-45
  degrees, 5 mm pitch, 0.35 mm relief), tan Leather_Secondary; loops Leather_Primary; buckle Metal_Primary.
- Fresh eyes on the belt: running when the user asked for the build ("go ahead, build and install for in-game test");
  its findings go to the user before any change.

## The buckle made to fasten (14 December)

Fresh eyes on the belt (belt1): the buckle read as a solid plate (my texture painted the belt's end steel) and nothing
held it shut (no prong, no free end). The user: "fix both if minor". Now: a centre bar across the frame, a prong lying
on the belt's end, the end (1 mm leather, braided) running from under the left bar out past the frame to a pointed tip
48 mm from the centre, held by a 10 mm keeper 28 mm from the centre; the frame raised over the end. 0 crossings, the
buckle's own parts included (0.3 mm gaps where the centre bar and prong meet the frame). The end is textured as braid.
Fresh eyes on this (belt2): running when the user asked for the build ("go ahead, build and install for in-game
test"); its findings go to the user before any change.

Fresh eyes on the fastened buckle (belt2), told to the user: the end is a 1 mm strip on a closed band (a real belt's
end is the belt itself); the tip reads steel in clay (the clay shades the whole buckle object; textured it is braid);
nothing shows where the end stops. The user: "fix 3 in the texture, leave 1". The end is now 15% darker, its cut edges
dark and a dark line runs along its outline on top (texture only, no mesh change); the construction of the end is left
for the in-game look.

## V-neck stitching (14 December)

The user: "would it be worthwhile adding some very light stitching around the V neck ... Would a real V tee have
this?" (yes: a sewn-on neckband is held by a twin-needle coverstitch). The texture script's neck rows had never been
drawn (its filter stopped at 14 mm from the edge; the rows sit at 15.5 and 18.5 mm). Now drawn, 3.2 mm pitch, 1.1 mm
thread, a slightly lighter thread on the band with a little relief (12,582 texels). A mitre seam at the V's point was
tried twice and did not show in the renders; dropped. Texture only, no mesh change (`review/neck1/compare.png`).

<!-- audited-meshes
HUM_F.glb 5c7632ce0fe24f3b8a9ea5bfc3ec945442cfc6f0db0b616f6fca6fee923d6e5b
-->
