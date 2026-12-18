# The pieces file: an outfit's construction, written down before it is built

**Status: adopted for the next new outfit** (the user, 2026-12-06: "Yes, next outfit"), after a trial on the finished
Kunoichi Outfit. Evidence: `docs/developer-handbook.md`, 2026-12-06, "A parts file checked before the build". The idea
is from the `blender-by-parts` skill in `github.com/cth9191/blender-to-web`: write the object down as one file of
pieces and joins, have someone who built nothing check it, then check the built model against it.

`projects/<slug>/reference/pack/pieces.json` holds, for the whole outfit: every piece, what holds it, how many of each
thing there are, where two pieces meet and what fastens them there, where every cord ends, and how each item opens.
These are the garment review's construction questions (`docs/garment-review.md` §3), asked at intake instead of after
the build. On Kunoichi a fresh reader of the file found the faults that builds 1.0.0.9 to 1.0.0.11 were made to fix.

`objects.md` stays: it is the inventory the user reads and agrees, with their words and the decisions. The pieces
file is written from it once it is agreed. Where the two differ after that, fix both; the user's word outranks both.

## When

1. **Intake** (`docs/reference-pack-workflow.md`, step 1). After the user agrees the inventory, write the pieces
   file: pieces, `route`, `held_by`, `count`, `joins`, `ends`, `opens`. A `null` is a question. Each piece's `route`
   is written with the made-before table open (the outfit skill's `references/made-before.md`): find the piece's kind
   there first, and say the routes to the user with the inventory. Put every `null` and every
   construction question to the user in the same pass ("how many eyelets a side?", "what holds the fan?").
   For a drafted garment of a kind we have not made, a real pattern or tailoring reference answers some of them
   first: its fixed sizes go in `targets`, each with its source in `evidence_note` (the outfit skill's
   `references/pattern-drafting.md` §2).
2. **Pack** (step 7). Add `stations` and each piece's `targets` from the traced edges, by script where one writes
   the targets JSON.
3. **Before Blender.** Run `python outfit.py made-before --pieces <the file>`: it must report no fault (a piece with
   no route, a recipe the table does not hold, a kind the table holds passed over without a reason). No modelling,
   drafting or Marvelous Designer work starts on a piece before that. Then run the inspector (below). Fix the file with its findings, raise `file_version` with a line
   saying what changed, and put what only the user can decide in `open_questions` and to the user.
4. **During the build.** A change of design changes the file first.
5. **After the build.** `tools/pieces_vs_mesh.py` lists what the workbench holds for each named mesh; compare counts
   and heights with the file. The audit's construction table starts from the file's rows and is then read off the
   mesh as before. Measured facts and build history go in the audit, not here.

## Format

Heights are cm above the sole. Sizes are mm. Left and right are the wearer's. Keys in order:

| Key | Holds |
| --- | --- |
| `outfit`, `file_version`, `source` | the name; what changed in this version; which pictures it was written from |
| `stations` | named heights: a number, or `[low, high]` for a band or an extent. Pieces refer to them by name |
| `items` | per project slug: `name`, `slot`, `half` (top, bottom, optional extra), `bodies`, `variants` |
| `pieces` | one entry per piece, keyed by a short id (below) |
| `joins` | every place two pieces overlap or touch (below) |
| `opens` | per item slug, the ordered steps to take it off; putting on is the reverse |
| `open_questions` | what waits for the user |
| `not_built` | what the source shows and the outfit leaves out, with why |

A piece:

```json
"fan_cord": {
 "what": "Hip cord holding the fan, knotted at her back left",
 "object": "round cord with an overhand knot and two short tails",
 "item": "kunoichi-clothes",
 "mesh": "KN_FanCord",
 "evidence": "made", "evidence_note": "needed to wear the fan",
 "route": {"by": "ours", "kind": "Belts, straps and hardware", "from": "tools/create_harlequin_straps.py"},
 "fit": "taut",
 "held_by": [{"by": "tension", "to": "body:hips"}, {"by": "knot", "to": "fan_cord"}],
 "count": {"knots": 1, "tails": 2, "stopper_knots": 2},
 "thickness": {"closed": true, "mm": 5},
 "edge": "round",
 "ends": ["both ends meet in the knot", "each tail ends in a stopper knot"],
 "targets": {"height": "fan_cord_line", "tail_mm": [40, 55]}
}
```

- `evidence`: one of seen, inferred, made (how such garments are made), guess, choice, user. Anything more goes in
  `evidence_note`.
- `route`: how the piece will be made. The user picks it from the reference items shown at intake (`AGENTS.md`, "Intake", 2026-12-12); it is decided with the made-before table open (the user, 2026-12-12: a piece we
  have made before is looked up, not re-invented). `by` is one of: `ours` (a recipe from a released outfit: `from` is
  a script in the table's rows for that kind; a new design reruns it with new numbers), `cut` (from Larian's or a
  mod's garment, named in `from`), `md` (drafted and draped in Marvelous Designer), `with` (made as part of another
  piece or only painted on it: `from` is that piece's id), `tailor` (the blind tailor experiment, only on the user's
  word: `from` is the path of the approved build sheet, `docs/pattern-from-description/<piece>-build-sheet.md`). `kind` is the table section looked in, by its heading. A
  `cut` or `md` piece of a kind the table has recipes for says in `why_not_ours` why none of them serves.
- `fit`: hangs, tight, taut or rigid. A piece that does two (fitted over the bust, hanging below) is two entries or
  says which part does which in `fit_note`.
- `held_by`: a list of `{"by", "to"}`. `by` is one of seam, stitch, knot, eyelet, fastener, fold, rivet, glue,
  tension, stretch. `to` is a piece id or `body:<landmark>`. Every chain must reach the body. "It sits there" and a
  cord that just "stops" are not holds.
- `count`: always an object of names and whole numbers, per side or per foot where that applies
  (`"eyelets_per_side": 3`). `null` means nobody has decided yet.
- `thickness`: `{"layers": n, "mm": x}` for cloth, `{"closed": true, "mm": x}` for cords, straps and solids.
  `"mm": [a, b]` means it varies from a to b.
- `edge`: turned, bound, rolled, piped, folded or round, with its width if it has one.
- `ends`: one line per end of every cord, lace, strap, band and tail.
- `targets`: station names and the piece's own sizes (width, length), each a number.
- `mesh`: the workbench object it will be, once named. `cloth: true` if the game simulates it.

A join:

```json
{"over": "fan", "under": "skirt_back_half", "where": "over the back channel, centre back",
 "held": {"by": "tension", "to": "fan_cord"}}
```

`over` and `under` are piece ids; add `.part` for a part of one (`top_panels.left`). Layer order alone is not a join:
`held` says what fastens the two at the overlap itself.

## Checks when writing the file

From the first file the inspector read cold (Tangerine Tide, 2026-12-11):
- Every ring's inside size against what passes through it (a 32 mm ring, 24 mm inside, for a 25 mm strap).
- Every closed boot's opening: a buckle opens nothing on a rigid tube.
- Hardware is sized on the object, not from the painted views (one flat ring read 9 cm edge-on and 5 cm face-on).
- Check the inspector's own reading of the picture against an enlarged crop: it miscounted stripes and swapped left
  and right.

From the Dojo and Crosswind files (2026-12-16 and 17), arithmetic the inspector had to do for us:
- A guard or gusset behind a zip is sewn to one edge only: sewn to both, the zip can't open. Then check the opening
  against what passes through it (a 350 mm stand collar over a head of about 560 mm).
- One panel sewn to both crossed fronts closes a wrap into a ring that can't come off; and something besides the sash
  must hold the crossover.
- A strap riveted at both ends with sliders on it is written as separate lengths.
- A piece held "by tension to the belt" has no hold when the belt is in another item: each item holds its own pieces.
- Check the inspector's route advice too: it assumed a leotard had legs.

## The inspector

One fresh agent (general-purpose), after the file is written and before any modelling. It is one of the two
delegated activities, with the fresh-eyes garment review (the user, 2026-12-12). Give it the pieces file,
the pack's views and the made-before table, and nothing else: no audits, plans, scripts or opinions. It changes nothing. Ask it to check, with
the reasoning or arithmetic written out:

1. Held: is every piece held by something real, and does each chain reach the body? What would slide, spin, fall or
   gape on a moving person?
2. Joins: which overlaps does the file imply but not record?
3. Ends: are both ends of every cord, strap and tail accounted for?
4. Counts and numbers: what is missing, and what disagrees (stations against targets, stack thicknesses, strap widths
   against buckles, cords against channels)?
5. Could each piece be made from real material, and can she put each item on and take it off by the `opens` steps?
6. Every place a modeller would have to guess, most important first.
7. Routes, read against the made-before table: for each piece, is there a row of its kind that would serve and is
   not the one chosen? Does each `why_not_ours` hold up? Is any `with` piece really a piece of its own?

It reports a verdict (ready, or fix first), the findings most serious first with a suggested fix as replacement text
or numbers, and what it could not check. It has no body measurements, so it cannot judge heights against the body;
the pack's measuring does that. A second look after large fixes is a new agent, not the same one.

## Example and limits

- `projects/kunoichi/reference/pack/pieces.json` is the trial, written after the build in a looser form of this
  format (free-text `held_by`, mixed `count` shapes). Use the format above, not its shapes.
- The pieces files written before 2026-12-12 (Kunoichi, Gladiatrix, Might Maiden, Tangerine Tide) have no routes;
  the check reports every piece of theirs. Add routes when one of them is next worked on.
- Not built: a script that compares counts with the mesh by itself, and any gate in `outfit.py audit`. Both wait until
  one outfit has been through intake with the file.
- What did not transfer from the other skill: a fixed box of space per piece, one builder agent per piece, and blind
  A/B judging. Cloth takes its shape from the body, pieces hang on each other, and the last judge is the user in game.
