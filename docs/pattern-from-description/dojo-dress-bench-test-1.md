# Kimono-style dress: bench test 1, why the front rides up (2026-12-16)

The user, after machinist run 4: "do #3, I'd like to figure out what is causing this ... it's like something else
is causing the material to ride up". Done by me in MD on a copy of run 3's project (`scratchpad/bench/b3.zprj`),
starting each test from run 3's settled drape and simulating 1,000 to 1,500 more steps on CPU. Measured from the
exported garment with `scratchpad/bench/m.py` (CF and CB waist, crossing, V at 140) and `strain.py` (cloth stretch
per piece against its flat pattern, from the export's texture coordinates and the fabric files' scales).

## Settings found in the project

Avatar: skin offset 3 mm, kinetic friction 0.6, static 0.8 (the machinists raised kinetic from 0.05). Simulation
quality came back on load as GPU (0, 1); set to CPU for every test. Shrinkage 100 % on every piece.

## Results

| Test | CF waist | CB waist | Crossing | V at 140 | Neck top |
|---|---|---|---|---|---|
| Run 3 as saved | 123.97 | 122.85 | 131.8 | 10.45 | 157.48 |
| Control, 1,500 more steps | 123.99 | 122.87 | 131.8 | 10.5 | 157.49 |
| Gravity 0, 1 g, 3 g | identical to control | | | | |
| Friction 0.05 | 124.21 | 123.19 | 132.0 | 11.26 | 157.80 |
| Friction 0.05, gravity 0 or 3 g | 124.17-124.18 | 123.12 | 132.0 | 11.1 | 157.74 |
| Friction 0.05, no neck band | 124.16 | 123.13 | 132.0 | 11.12 | 156.8 |
| Friction 0.05, bodice 3 % taller | 123.91 | 122.67 | 131.8 | 10.92 | 158.13 |
| Friction 0.05, bodice 3 % wider | 124.32 | 123.34 | 132.1 | 10.44 | 157.90 |

A free square of the same cloth fell to the floor in 200 steps, so gravity works.

Stretch of each piece against its flat pattern, area-weighted mean (run 3; runs 1 and 4 alike):

| Piece | Across | Along (vertical) |
|---|---|---|
| Inner Front | +3.4 % | +0.9 % |
| Side Front | +1.3 % | +2.9 % |
| Back | +0.9 % | +1.8 % |
| Lower band | +1.4-2.0 % | +1.0 % |
| Panels | +0.1 % | +0.2-0.3 % |

Run 4 (the tailor's +0.7 over the bust, +2.83 round): Side Front still +2.5 % along, Inner Front +2.2 % across,
back +1.2 % along. Run 1: Side Front +2.0 % along.

## What it shows

- Nothing outside the dress pushes it up. Its weight doesn't matter at all (no change from 0 to 3 g), the neck band
  doesn't, and the figure's friction holds it down, not up: with the friction lowered it climbs further.
- The bodice is under tension everywhere, in every run, and the panels are slack. A stretched bodice on a curved
  body pulls itself towards the shortest path: the front waist climbs the slope of the bust, the V edges pull
  outward, and the back neck is pulled down (155.8 against 158). That is the "something else": the bodice's own
  pull, like a top a size too small riding up.
- The pull is mostly lengthwise in the Side Front and back (shoulder to waist) and across in the Inner Front. Adding
  3 % of height on the settled drape let the back and neck move and the front drop only 0.3; tests from a settled
  drape are blunt, so the size of the shortage is not measured yet.

## Test 1: the figure against the pattern (no MD)

Sections of the fitting figure (`workroom3/fitting-figure.obj`) in vertical planes, the outer surface bridged where
cloth would bridge (convex hull), then offset 0.45. Script `scratchpad/bench/fig.py`.

| Path | Body, bridged, +0.45 | Pattern 6 (runs 3) | Pattern 7 (run 4) |
|---|---|---|---|
| Front, waist 123 to J (143), 6.0 / 6.5 / 7.5 cm out | 22.39 / 22.45 / 22.72 | 22.86 | 23.37 |
| of which 123 to 130 | 7.33 to 7.45 | 7.10 | 7.10 |
| Centre back, waist 123 to 156 | 33.93 (34.25 at 3 cm out) | 33.70 | 33.70 |
| Side seam, 123 to the armhole | 12.13 (surface) | 12.19 | 12.20 |

The tailor's lengths are not short below the bust or at the side; the back is short by 0.2 to 0.5.

Where the drape stretches, by height (run 3): the Side Front lengthwise rises from 0 to 1 % below 132 to 2.6-3.4 %
over the bust and 4.3-8.1 % from 142 up to the strap; the back 1.8-3.2 % from 132 to 154; the Inner Front across
6.0-6.5 % at 130 to 132. So the pull is from the bust over the shoulder, and across under the bust.

## Test 2: more cloth, on the settled drape (friction 0.05)

| Test | CF waist | CB waist | Crossing | V at 140 | Neck top |
|---|---|---|---|---|---|
| Side Fronts and backs 5 % taller, 3,000 steps | 123.69 | 122.50 | 131.6 | 10.97 | 158.54 |
| Inner Fronts 6 % wider, 2,000 steps | 124.31 | 123.27 | 132.1 | 11.35 | 157.87 |
| Fronts 4 % wider and Side Fronts, backs 5 % taller | 123.84 | 122.56 | 131.7 | 10.23 | 158.60 |
| All bands and neck band in the soft satin | 124.19 | 123.23 | 131.9 | 11.83 | 157.77 |

More length over the shoulder brings the back neck up to 158.5 (its drafted place), but the front waist drops only
0.3 and the V and crossing don't close. More width in the Inner Front opens the V further. Softer bands make no
difference. MD's API here has no call to remove a seam, so the crossover's sewing (the machinist's own translation:
the left band's edge sewn to lines it placed on the right side) could not be tested by removal.

## Test 3: rebuilt without the crossover stitching, draped from flat

The user: "rebuild it without the crossover stitching and re-drape". Run 3 rebuilt in MD by replaying the
machinist's own build calls from its session (`scratchpad/bench/replay/`, workrooms `bench/wr5` and `bench/wr6`):
same pieces, fabrics, particle distances, friction, arrangement, 1,800 steps, neck band added, to 6,000 steps on CPU.
The control is the same replay with the two crossover seams kept, to show the replay matches run 3.

| Drape | CF waist | CB waist | Crossing | V at 140 | Neck top |
|---|---|---|---|---|---|
| Run 3 as delivered | 123.97 | 122.85 | 131.8 | 10.45 | 157.48 |
| Replay with crossover (control) | 123.59 | 122.30 | 131.3 | 8.32 | 157.00 |
| Replay without crossover | 124.54 | 122.83 | 128.1 | 13.21 | 157.44 |

Stretch without the crossover: Inner Front 1.5 % across (2.6 % with it), Side Front 1.9 % along (3.7 %), back 1.3 %
along (2.4 %). Sheet `projects/dojo/md/bench-crossover-sheet.png`, renders `render-bench-ctl/`, `render-bench-nocross/`.

**The crossover is not what pins the front up.** Without it the front waist sits 1 cm higher, the fronts fall open
(the V 5 cm wider, the crossing 3 cm lower) and the bodice is under less tension. The stitching holds the front
closed and the front down; it is doing its job. What still pulls the front up is lengthwise tension from the bust
over the shoulder (Side Front 4-8 % along from 142 up to the strap, back neck held low): test 1 measured only the
front below J, not J over the shoulder to the back, and test 2 brought the back neck to its drafted height with 5 %
more length there. That stretch is the next lead.

## Outcome

The user accepted the control replay at gate 7 (2026-12-16: "what is sitting in MD right now looks fine to me"; "yes,
take this drape and start Blender assembly"). Saved as `scratchpad/bench/wr6/dress-ctl.zprj`; drape
`projects/dojo/md/drape-bench-ctl-600.obj`. The over-shoulder shortage stays a note for a future version, untested
by the tailor. Takeaways for other outfits: the handbook entry of 2026-12-16 "why a close-fitting MD drape rides up".
