# Tangerine Tide | Copper boot study 03 | 14 December

## Design

HUM_F camp shoes, mid-calf pull-on leather Western boots. Dragon Officer upper and sole volumes used for the proportion check. Riding boot foot cut, tooling and pull tabs remain for the actual build.

## Fit

Peak 39.4 cm, scalloped down front and back. External tape at 20 cm improved from 317 to 334 mm, 347 mm at 25 cm. The calf is roomier at the top. Glossy tiles show horizontal changes at ankle and upper calf. One pair intersection in elf walk across [685 motion samples](../../tangerine-tide/review/copper-blockout/checks.json). No motion pass. Renders omit covered lower legs below 28.5 cm in memory only.

## Construction

| Volume | Support, overlap, thickness and edge in study 03 |
| --- | --- |
| Upper pair | Shaped by instep and foot. Turned donor rim with short facing. Open inner edges at facing and lasting margin, 548 boundary edges. Full lining, side pulls and tooling pending. |
| Sole and heel pair | Closed donor welt, outsole and heel stack seated into upper. Combined depth up to 45.7 mm. Heel joins ground, arch lifts. No lacing or straps. |

## Opening

Pull on through dipped shaft. Minimum heel tape near 310 mm. Outer girths do not establish a lined passage. Verify with last and lining before accepting.

## Independent review

Study 03, 14 December. The independent reviewer found no established fault. The scalloped tops and firm shafts read naturally. Check internal length and the minimum inside girth through the bend, since only 24 mm separates the sampled outside tape from the bare heel diagonal. Section the pale line at the heel seat, inspect the inside facing, and check heel slip and ankle folds at toe-off. No shipping mesh stamp.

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
