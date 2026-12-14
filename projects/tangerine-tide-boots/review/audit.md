# Tangerine Tide | Boots, from the Harlequin boot | 14 December

## Design

HUM_F camp shoes: mid-calf pull-on boots on a block heel and thin platform, a strap and buckle under the rim, an inner
zip (pull built, teeth painted later), over the reshaped lower leg drawn in her own skin (skin piece). The Harlequin
Outfit's released boot (`tools/create_harlequin_boots.py`) re-run by `tools/create_tangerine_tide_boots.py`. Earlier
copper studies (Dragon Officer volumes, western boots) are replaced.

## Fit

Rigid shaft standing off the leg: about 6 mm at the ankle, 10-15 mm at the rim (31 cm), 347 mm round at the strap over a
leg about 250 mm round; the ankle hollows bridged. The foot, platform and heel as the Harlequin boot (10 cm heel, 2.8 cm
platform, foot 3 degrees toe-up), which passed in game. No crossings with the leg skin or between pieces at rest.

## Construction

| Piece | Held by, overlaps, thickness, edges |
| --- | --- |
| Upper | Rigid on the shin 80% and foot 20%; shell with a rolled rim, facing turned in 8 mm; closed to the welt. |
| Sole and heel | Welt, sidewall, outsole and block heel stack under the upper; rigid with it. |
| Strap and buckle | Strap 12 mm wide round the shaft at 28.3 cm through a keeper and carrier; frame and prong over the strap. |
| Zip | Pull tab built at the top inner side; the chain painted on the upper (texture stage). |
| Leg skin | The body's own shins and knees, reshaped calf; rigid with the boot to 5 mm above its rim, the body's weights from 15 cm above. |

## Opening

Pull on through the shaft with the inner zip opened from the rim to the welt (painted); the strap unbuckled first.

## Independent review

See the sections below: each build's fresh-eyes findings and the user's decisions (toe and sole judged in game).

## Harlequin boot re-run, 14 December (copper redo)

The user: repurpose the Harlequin boot, mid-calf, keep the platform and the reshaped lower leg, suede later. Built by
`tools/create_tangerine_tide_boots.py` (a copy of `tools/create_harlequin_boots.py`): rim 0.31, block heel (stiletto
narrowing off), no stockings, the reshaped leg exported as the skin piece TT_Leg_Skin; the leg sampled to above the rim
(SHAFT_N), which removed 586 + 523 crossings of the upper and strap with the leg skin at z .28-.31. 53,302 triangles; no
crossings. Renders: `hq1/`.

Fresh eyes: faults - the shaft sinks into the hollows beside the ankle bone (5-15 cm up), and a domed bump with a dent
behind it over the toes. Could not judge: the shaft's ease against the leg's girths, how far the zip runs, the rim's
edge (top view blocked by the leg), a narrower plate under the platform, whether a keeper holds the strap's tail.
Sound: construction, proportions, heel and platform, welt, strap. Stopped: put to the user, nothing changed.

### Flared shaft (hq3)

The user: "more flare and not sit so tight to the ankle and leg? more like a boot". `--flare=7 --flare-z=0.07,0.20
--shaft-passes=300 --shaft-cap=12`: the shaft 6 mm off the ankle, about 10-15 mm at the rim; 347 mm round at the strap
(277 before); no crossings; 54,180 triangles. Renders: `hq3/`.

Fresh eyes: faults - a ridge and dip at the outer ankle (the ankle bone and the hollow in front of it), a tall round toe
dome narrower than the platform, and the outsole reading as an inset plate under the platform. Could not judge: a keeper
for the strap, the zip's painted length (it must open near the welt), the rim lining from above, the ankle when bent.
Sound: rigid shaft, ease at the rim, height, heel and welt. Stopped: put to the user, nothing changed.

### Ankle fix (hq5)

The user: "fix the ankle, judge toe and sole in game". `--shaft-passes=600 --shaft-cap=15 --shaft-z=0.07,0.09
--shaft-front=0.80,0.97` on top of the flare: the bridging starts lower and reaches the front-facing side of the ankle
(the first try, without --shaft-front, barely changed it). The ankle ridge is now a soft swell; no crossings.

Fresh eyes: the ankle and shaft sound ("nothing sinking into hollows"; the ankle crease where it bends). Faults: ridges
across the vamp and toe (the toe, left for the in-game look on the user's word); the inside of the rim faceted in the
top view, no visible thickness; a sharp V highlight down the shin in the front close-up. Could not judge: what holds
the strap, strap over the zip, the buckle's depth, the sole plate, the zip's length. Stopped: put to the user.

In game, 14 December (test 1.0.0.2 / boots 1.0.0.1), the user: "This looks good to me."

## Test 02: real UVs and suede textures, 14 December

No mesh change since 1.0.0.1, which the user passed in game ("This looks good to me"). `tools/export_tangerine_tide_boots_test.py
--real` keeps the stage-5 UVs and the image-model suede maps with the painted wear the user approved (creases at the
ankle and the front of the foot, rubbing at toe, heel and rim, the zip painted down the inner side to the welt). Export
check: 0 fails. To judge in game: the suede, the wear and the zip.

<!-- audited-meshes
HUM_F.glb f927cdd9663f9a4fbd39ad63ecfc1a0eaaa5176ee3703f68e953942a30264388
-->
