# Drafting a cloth garment from the body's measurements (stage 2b)

A real garment is not sewn on a person. It is drafted from measurements, cut flat, sewn, put on, and adjusted. Make
ours the same way. The user, 2026-12-04: "Imagine in real life, when jeans or shirts are created. No one is sewing the
jeans or shirt on a person. They are created from measurements, etc and then the person puts them on and adjustments
are made. This is how we should craft our outfits."

Why this stage exists: outfits went well when an existing garment gave the pattern decisions (Larian's
`HUM_F_CLT_Jacket_C` for Hello Owlie, Larian's doublet for Dragon Officer), and struggled when there was none. With no
example, pieces were built as surfaces on the body, and every fix was a patch: the Kunoichi top took four starts
(handbook 2026-12-04, from "A halter wrap top sewn and draped" to "Garments made to measure"). A drafted block is an
example for any garment. Library: `scripts/patternlib.py`. Sewing and draping: `marvelous-designer.md` §8.

Status: new on 2026-12-04. The Kunoichi top (1.0.0.3), drafted by moulage (§4), sewn and draped in MD, was seen in game
on Body Type 1 with placeholder maps. The user: "It looks more natural, like the clothing is actually resting on the
body rather than being ... "painted" on" (`docs/validation.md`, "Kunoichi Outfit: the top made to measure, 1.0.0.3 seen
in game"). Not yet seen on other races or textured. Add each result here, with its evidence.

## 1. What goes through this stage

- **Only when there is no real reference clothing.** First look for a garment of a similar shape in Larian's or a
  well-made mod's clothing, and cut it (`modelling.md`, "Start from a garment the game already wears"). Drafting and
  Marvelous Designer are not required; they are for a garment nothing existing resembles. The user, 2026-12-04:
  "MD isn't required, I think it should only be used when we have no real reference clothing."
- **Drafted, when no example exists:** a cloth garment: tops, dresses, skirts, trousers, jackets, sleeves, and a collar or facing sewn to a
  neckline (the user: "the collar is part of the top and not some separate thing").
- **Not drafted:** footwear (`footwear.md`), hardware, belts, straps, jewellery, cords (`accessories.md`,
  `modelling.md`): separate things made at their own size and then put on. Skin-tight pieces made from the body's
  own faces (stirrup leggings, `close-fitting.md`) stay as they are.
- Stage 1 picks the route per garment, and says which example was looked for when it drafts.

## 2. The construction, at stage 1

For each cloth garment, write its construction under its entry in `objects.md`, and go through it with the user:
- its panels, each with the block it starts from (`patternlib`, §4) or the example it takes numbers from;
- its seams: which edge sews to which, and where an edge is eased or gathered into a shorter one;
- what is cut in one with a panel (a facing, a fold-back cuff, half a collar band) and what is a separate piece;
- where it is taut (negative ease, pulled over the body) and where it hangs (positive ease), per area;
- what holds it up (shoulders, bust, waist, hips, a tie) and what is closed or tied;
- its fabric: weight and stretch, which decide the MD preset and how much it clings.

Rate each point by its evidence as for the object inventory (seen, inferred, how such garments are made, a guess).

### A kind of garment we have not made: look up how it is really cut

Do this before writing the construction, when the garment has no game example and none of ours resembles it (the
user, 2026-12-10; not yet tried on an outfit). Marvelous Designer drapes whatever pattern it gets, so a guessed
pattern gives a guessed garment. Find a real pattern or a tailoring reference for that kind of garment, and take
from it what would otherwise be a guess:
- **the piece shapes**, above all the curves: sleeve head, armhole, a collar's neck edge, the flare of a coat skirt;
- **the ease** at chest, waist, hip and upper arm, as a difference from the body's girth;
- **where the fullness goes**: darts, pleats, gathers, a vent, and where each sits;
- **the fixed sizes**: collar stand height, lapel width, cuff depth, button overlap, hem depth;
- **what is stiffened** (a collar stand, a lapel, a placket): those pieces take a stiffer fabric in MD;
- **the fabric's weight and thickness**: the MD preset to start from and the shell's thickness.

Leave out seam allowances, the sewing order, linings and pockets that never show, and size tables (§3 measures the
game's body). Write the fixed sizes as each piece's `targets` in `pieces.json` and the rest in the construction, each
number with its source: the pattern's name and where it was read. A number from memory is [mine].

The pattern is where the draft starts, not the result. It was cut for a real body with real ease, and the game's
bodies are stylised: grade it to §3's measurements, and let the drape and the game decide. It ranks below an
existing game garment, which is already fitted, skinned and proven in game (§1).

Places to look, none checked yet [mine]: museum pattern projects that publish patterns taken from surviving garments,
open pattern libraries with DXF files (MD imports DXF), parametric pattern tools that draft from measurements, period
tailoring manuals. At first use, record here what the source gave, its file format and its licence. Before anything
from it ships, confirm the licence covers a mesh made from the pattern and whether it asks for a credit line.

## 3. Measure

Measure the body the garment is made for, in the game's rest pose, and write `projects/<slug>/pattern/
measurements.json`: each girth and length in mm, and where each height came from (a landmark, a vertex, a render).
- **Girths** with `patternlib.measurements(verts, faces, {name: height})`: a tape round the body spans hollows, so a
  girth is the perimeter of the convex hull of the body's slice at that height. Drop what the tape doesn't go round
  (the arms beside the bust, the other leg) with `keep=`.
- **Lengths** between landmarks along the body's surface (shoulder to bust apex, nape to waist, waist to hip line,
  waist to knee), measured on the surface, not straight through it.
- The usual set: neck base, bust, underbust, natural waist, high hip, hip, thigh, upper arm, wrist; shoulder width,
  armhole depth, nape to waist, waist to hip, waist to knee, waist to floor.

## 4. Draft

Each panel is a `patternlib.Piece`: its outline in mm, counter-clockwise, with each edge named by the points it runs
between and a corner at every edge's ends (MD sews whole lines only, and splits an outline only at corners). Seams are
`patternlib.Seam`s between named edges.
- **Two ways to draft a panel.** A tailor drafts flat from a block, or drapes on a dress form (moulage) and takes the
  piece off flat. Both start from the body's measurements; neither builds the garment as a surface on the body.
  - **From a block,** for a standard shape: `band` (waistband, binding, collar stand) and `skirt_panel` (straight to
    flared) exist. Add a block the first time a garment needs it (a bodice front and back, a set-in sleeve, a trouser
    leg), with the numbers it takes and where its shape came from, and move it into `patternlib` the second time it is
    used (SKILL.md, "Starting a new outfit").
  - **By moulage,** for a fitted shape no block covers (a wrap or halter panel over the bust). The dress form is the
    body's sections at each height with the hollows bridged (the cleavage), plus the ease (2-4 mm on the Kunoichi top
    [mine]). Draw each seam line on the form, cut the form's surface along them, and flatten the piece. Add a dart
    where the cloth can't lie flat, ending short of the apex (1.5 cm there [mine; tailors stop 1.5-2.5 cm short]), until
    every edge is within about ±2% of its length on the form. The Kunoichi wrap panel flat with no dart was -9.6 to
    +9.8% off the form (p5-p95: the bust's excess, which bunched); one side dart brought it to -1.7 to +1.8%, -2.9 to
    +2.7% after the outline was trued; an under-bust dart added nothing. Then true the outline: keep the corners the
    seams need, smooth the rest. `patternlib.flatten` does all of it (its `Dart`s, the unwrap, the grain,
    `true_outline`); `md_outline` and `mirror_outline` write the pieces for MD, and `strain_table` shows where a piece
    fights the form. The worked example is `tools/kunoichi_md_pattern.py`: it keeps only the top's own pieces on the
    form (`panel_on_form`, `band_on_form`) and their corners (sheet `projects/kunoichi/review/made-pattern-sheet.png`).
  - **Flatten with Blender's minimum-stretch unwrap at `iterations=400`.** It stops at 10 by default: the same panel
    then read ±6.5% with blobs that looked like a fault of the dart.
- **From an example garment: its UV islands are its pattern.** Larian cuts a garment's UV islands as a tailor cuts
  pieces: `HUM_F_CLT_Jacket_C` has two fronts, a back in two halves, a one-piece sleeve in an upper and a lower island,
  the collar in two halves, facings and linings apart. Weld the islands by position, cut at your own lines, and take
  each piece off flat (`tools/hello_owlie_md_jacket_prep.py`).
  - **Relax the flat piece to its 3D lengths.** Flattened alone, the two sides of one seam came out up to 13% apart
    (a sleeve's cap 30 mm short of its armhole): a coat is not developable at the bust, the shoulder and the elbow.
    Springs pulling the outline's edges to their 3D lengths, the inside at a quarter of the stiffness, brought the
    seams within about 2% and the cloth within ±4% (`relax`). Subdivide each piece once first and refuse any step
    that folds a triangle. Don't true the outline again after the relax: it undid the seams (up to 32 mm).
  - **Re-cut the outline before MD sees it.** A flattened outline zigzags (edges 0.2 mm beside 21 mm, turns up to
    117°) and MD's tracer starts a new line at every sharp turn: 19–76 lines a piece, and half the seams could not sew
    one to one. Resample each run between corners, smooth it with its ends held, mesh the inside afresh, and notch
    every corner 1.5 mm so the tracer splits there and nowhere else. Then all 23 seams sewed at 95–100%.
  - **Draft what flattening can't give.** A set-in sleeve: cap = armhole + ease (`draft_sleeve`), placed by a
    thin-plate map onto the old sleeve; the flattened one stayed 38 mm short. A folded piece (a collar with stand and
    fall in one island) flattens with area errors of −28% to +11%: draft it. Rib bands (collar, hem, cuffs) drafted
    as rectangles on their seam line import every time; a flattened curved strip never did.
  - **An example's panels carry its design.** A lapel jacket's fronts don't make a stand-collar jacket: the fronts are
    cut in a deep V and stop 43–51 mm short of the centre front, so a rib collar sewn to them fell open like a lapel.
    Build the missing cloth in 3D on the body before flattening (the neckline from the shoulder's neck point, the
    centre front on the bust's tape line, the hem carried across), lofted from the old edge (`extend_front`).
    Extending the flat piece past its edge flew 60–110 mm off.
- **A front with no bust dart can't take a high neck.** At a 30 mm front drop the cloth above the bust crumpled at the
  neck; 42 mm hangs clean for a crew neck, and under a stand collar 20 and 28 mm folded the fronts over where 35 held
  [measured, Hello Owlie jacket]. Bring a collar's seam up the neck with a dart or a shaped front, not with the drop
  alone. Redraw a flattened neckline as one cubic, square to the shoulder and the centre front, at its length on the
  body (`neck_curve`).
- **A stand collar on a jacket worn open is drafted to rise at its ends.** The open fronts carry the band's ends about
  50 mm forward of the neck, and a straight band leans out with them and lies flat: in game "no actual collar ... no
  physical collar flap". A band that lies flat reads as paint. What stood it round the neck: a 40 mm rise toward the
  ends (quadratic), the top edge 0.75 of the neckline's length, the front drop at 35 mm. A 20 mm rise changed nothing.
- **Cut a rib cuff to the wrist, not to the sleeve.** Cut at the sleeve's 175 mm on a 117–140 mm wrist it stood off and
  slid onto the hand. At 145 mm it grips at the wrist edge and the sleeve blouses over it, as the source's does
  (`marvelous-designer.md` §9 for how MD takes the smaller size).
- **A band that looks twice as tall at the front** is often the same band seen face-on down a sloping neckline.
  Measure it before cutting it shorter.
- **A collar drafted from measurements leans in.** The Kunoichi half collar (nape to the neckline) came out 14.4 cm on
  its lower edge, 13.0 on its upper, 2.7 cm high. Laid on a field round the neck, the same collar flared like a funnel:
  the flare came from the field, not from the necks (the largest of the 31 heads' necks and the median agree within
  1 cm up to 157.7 cm).
- **A stand over a neckline of several panels is one piece:** a shallow annular sector, tapered, its lower edge the
  neckline's length with notches at the panels' seams, open at the centre back. Four collar strips sewn end to end
  puckered at their side seams on two fits; the one stand did not (Might Maiden, MD only, not seen in game;
  `marvelous-designer.md` §8, "Collars, sleeves, a bodice's join").
- **A cascade that falls from a casing to a point is a ring sector.** The inner arc is the casing's length; the
  outer/inner ratio sets the flare (3.5 hung flat, 7 matched the reference's flare in satin); each column cut to its
  own drop gives the point (Gladiatrix drapes, MD only, not seen in game).
- **A snug long-sleeved top is its own stretch-knit pattern, not a trimmed woven one.** A woven doublet trimmed down
  for a second-skin top clipped at the shoulders, bust and cuffs, and a newly cut shoulder join made long, distorted
  seam triangles. Draft it as a set-in sleeve leotard bodice and join it to the lower part at the waist. On the fuller
  form the bust was reshaped locally (1,014 mm, +88 mm) while the sleeve and neckline stayed the same on both forms
  (Might Maiden, `projects/might-maiden/pattern/measurements.json`; construction after Jalie's published set-in sleeve
  bodice description; not seen in game). `close-fitting.md` §1 says which garments are close.
- **Where block shapes come from:** a pattern-drafting text's standard method; an example garment's mesh, flattened
  (the shape and the seam lines, not the size); or GarmentCode (`github.com/maria-korosteleva/GarmentCode`, MIT
  licence, 2026-12-04). GarmentCode is a programmable, parametric pattern library; which pieces it has, how it takes a
  body, and whether it runs on Windows without its own simulator are not checked. Check it
  before drafting a sleeve or collar from scratch; keep its copyright notice with anything taken from it.
- **Ease per area, in cm,** labelled as mine until the user confirms it. Negative where the garment is pulled taut: a
  panel flattened from a fitted surface is not a tight cut (the Kunoichi panels bunched until cut 8% shorter).
- `Pattern.check` reports each seam's two lengths. A difference is a problem unless the seam is named as eased or
  gathered, and then the sheet shows how much.

**Subtract arcs the short way round.** A tape loop's origin can lie between two landmarks: direct subtraction put a
back's neck and shoulder tip at -738 and -641 mm; the signed shortest arc gave +314 and +273
(`tools/harlequin_m_md_waistcoat_pattern.py`). Sampling an under-layer from the side also catches the torso where a
sleeve ends: check the armhole curve where the sample changes surface.

**Take the cut from the placement when the piece wraps something curved.** A drawn flat placed on the body was
squeezed 13-57%. Lay the piece in 3D uncompressed, then flatten that (ARAP: each triangle's best rotation, then a
Laplacian solve by conjugate gradients in numpy, started from the drawn flat; about 2 minutes for 4,000 points;
`flatten_grid` in `tools/harlequin_m_md_cravat_pattern.py`). What is left is the surface's own double curvature
(strain p5 -4.7%, p95 +5.0%). A turn tighter than half the piece's width folds its inner edge over itself.

**Draft a skirt's hem level.** A hem squared by lifting lines curves the waist edges and the skirt hangs as a cone.
15 mm of centre-back flare folded in under the seat; 5 mm did not (`projects/tangerine-tide/pattern/drape-v1.json`).
A fitted knit tee's proportions are in `marvelous-designer.md` §8, "A fitted knit tee on the game body".

**Bust shaping on a stiff front goes in a seam.** On a leather jacket a dart ending near the bust point let the
drape cup each bust point; the redraft carries the shaping in a curved seam over the outer bust, a front strip and a
side-front, with no darts (`marvelous-designer.md` §11; measured in MD, not seen in game). A full bust adjustment
changes the side seams and armholes, so the back and sleeves are drafted to match, not the front alone.

**Cutting a form from the body's mesh** (moulage; `tools/dojo_pattern.py`, 2026-12-16):
- Weld HUM_F's split vertices first (`remove_doubles`, 0.2 mm; 250 of them): unwelded, the shoulder fell apart
  into front and back parts after the armhole cut.
- Slice the body by its faces (`patternlib.slice_points`), never by vertices near a height: its leg rings are
  sparse, some vertex slices were empty, and a waist ring came out 495 mm round where it is 662.
- Walk a boundary in loop order to measure along it; points sorted by x double back on a jagged cut.
- Keep a cut line on the surface it cuts and true it (30 rounds of neighbour averaging, seam lines fixed). An edge
  that comes from a front/back switch instead of a zero crossing is a sawtooth.

**Laying a flat pattern's lines on the figure is not solved over the bust** (three attempts, stopped;
`tools/crosswind_bodysuit_lines.py`). A warp from the flat piece straight into 3D cut through the torso. Flat to flat
(the figure's half taken off flat by `patternlib.flatten`, lines lifted back) worked on the back, within 1-2 cm; the
front's flat creased over the bust (-27% to +30%), so lines landed on the wrong layer. A smoothed copy was worse.
Cut the region above and below the bust first, or place the lines another way [mine].

## 5. The pattern sheet

`patternlib.sheet(pattern, path)` draws every piece at 1 px per mm, each seam's two edges in one colour with its
number and lengths, unsewn edges grey, the grain, a 100 mm bar, the seam table and the design numbers. Show it to the
user before anything is sewn: it is where a wrong panel is cheapest to fix. Write the pattern beside it
(`patternlib.to_json` to `projects/<slug>/pattern/<garment>.json`), so the MD script builds what the user saw.

## 6. Sew, look at it alone, put it on

`marvelous-designer.md` §8: build the pieces from the JSON, sew by named edges matched by position, drape on the body
in the game's rest pose with the arms where the game has them, settle. Show the garment alone first (the user looks
at it in MD), then on the body.

## 7. Adjust by the numbers

A change goes into the pattern's numbers (a neckline's depth, a panel's ease, a length, a dart), then sew and drape
again. Moving the drape's vertices is for the last small touch only, never the fix. Each review says how far the
adjusting moved the garment from the pattern: which numbers changed, by how much, and why. Measure the drape itself the
same way each time:
- how far each piece moved from where it was drafted (median and worst, and where the worst is);
- its stretch against the pattern (p5-p95);
- its clearance off the body, and anything inside the skin;
- the heights that matter (a collar's top, a hem) against the draft.

The Kunoichi top's drape a, for scale: panels moved a median 4 mm, at most 12-14 mm; stretch -2.3 to +2.7%; nothing
inside the skin; the collar 4.5 mm off the neck behind and its top at 160.4 cm (drafted 160.1). The largest move, 28 mm,
was the under band at the cleavage, pushed in under the other panel (`mdsew.measure_drape`, run by
`tools/kunoichi_md_made.py measure`; sheet `projects/kunoichi/review/made-on-body-a.png`).

**Recut at the stations the drape shows.** Trace the settled edge back to its flat UVs and change the cut there: a
5-6 mm pinch 50 mm from the underarm and a 6 mm bulge at 145 mm were two faults, each fixed at its own station, with
the shoulder ends, seam lengths and back pieces unchanged. A third cut that moved only the upper back armholes made
things no better: stop and look at what the remaining high point rests on.

**Measure a seam in both directions and trim its ends.** A registered edge that runs past its partner reads as a gap
(3.75 mm at one end; 0 mm throughout after 5 mm was trimmed from each end).

**A drape that rides up, clings or moulds the body is the pattern's fit.** Read the stretch by piece and the ease
at each girth before changing fabric, friction or stiffness (`marvelous-designer.md` §10).

**A tilt against the floor is not yet a fault.** A skirt measured 2.4 cm higher at the back band and 3.4 cm at the
back hem, went back to the tailor for it, and in game the user saw it "fairly level": the eye judges a band against
the body's waist and seat, and about 6 degrees front to back doesn't show [in game, Pattern Test Skirt]. Look at it
on the body from the side before calling it one.

**The user's look at the drape in Marvelous Designer is a gate of its own** ("Looks natural. I see no obvious
problems.", 2026-12-09): carry that outline into the finished garment, and narrow a neighbour before changing it.

## 8. Into the game

The drape goes on as any piece does: thickness, clearance and crossings (`marvelous-designer.md` §5 and §8), then
stages 4-7. A garment of several sewn pieces is welded into one sheet and thickened per vertex (`meshlib.thick_sheet`),
and its UVs are cut by piece and by side (`uv-layout.md`, "A thick drape"). Its skinning, cords and export faults are in
`skinning.md`, `modelling.md` and `failure-modes.md` as for any piece. Keep the pattern JSON and the sheet in the project; the drape OBJ and the
MD project stay under `reference/game/<outfit>/md*/`.
