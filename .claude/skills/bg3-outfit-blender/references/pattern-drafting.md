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

Status: new on 2026-12-04, first used on the Kunoichi top. Nothing drafted this way has been seen in game yet. Add
each result here, with its evidence.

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
- **Start from a block.** `band` (waistband, binding, collar stand) and `skirt_panel` (straight to flared) exist. Add a
  block the first time a garment needs it (a bodice front and back, a halter or wrap panel, a set-in sleeve, a
  trouser leg), with the numbers it takes and where its shape came from, and move it into `patternlib` the second time
  it is used (SKILL.md, "Starting a new outfit").
- **Where block shapes come from:** a pattern-drafting text's standard method; an example garment's mesh, flattened
  (the shape and the seam lines, not the size); or GarmentCode (`github.com/maria-korosteleva/GarmentCode`, MIT
  licence, 2026-12-04). GarmentCode is a programmable, parametric pattern library; which pieces it has, how it takes a
  body, and whether it runs on Windows without its own simulator are not checked. Check it
  before drafting a sleeve or collar from scratch; keep its copyright notice with anything taken from it.
- **Ease per area, in cm,** labelled as mine until the user confirms it. Negative where the garment is pulled taut: a
  panel flattened from a fitted surface is not a tight cut (the Kunoichi panels bunched until cut 8% shorter).
- `Pattern.check` reports each seam's two lengths. A difference is a problem unless the seam is named as eased or
  gathered, and then the sheet shows how much.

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
adjusting moved the garment from the pattern: which numbers changed, by how much, and why.

## 8. Into the game

The drape goes on as any piece does: `mdlib` (thickness: outer and inner layer and closed edges; the pattern's own
UVs; clearance; crossings), then stages 4-7. Keep the pattern JSON and the sheet in the project; the drape OBJ and the
MD project stay under `reference/game/<outfit>/md*/`.
