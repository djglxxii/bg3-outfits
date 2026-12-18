# Garment review

The one place the garment-review rules are written. `AGENTS.md` carries the questions, the skill and the memory
notes point here; change the rules here and nowhere else.

**When:** after every change to a garment's mesh, and before showing a render, a clay sheet or a build. It applies to
every outfit, at every stage, and to changes another tool or session made. A render that looks right, a clean
crossing count or a passing gate is not this review.

**Where it is written:** `projects/<item>/review/audit.md`, one per item that has its own mesh. `python outfit.py
audit <item> --new` writes the blank form, `--stamp` records the meshes it covers. An item that carries garments cut
for different bodies (the Harlequin Costume: Body Type 1's bodysuit, Body Type 2's suit) may keep one review per body:
`--body HUM_M` with `--new` or `--stamp` works on `review/audit-HUM_M.md`, which covers `art/mesh/HUM_M.*`, and
`audit.md` covers the other meshes. `outfit.py build` warns and
`outfit.py deploy` refuses when the file is missing, unfinished or older than the mesh (see "The record", below). After
a context summary a hook (`.claude/hooks/garment_review.py`) prints sections 1 to 4 of this file back into the session.

A question without a real answer is a fault. Fix it before showing anything; don't show it with a caveat.

## 1. Design: could it exist?

Look at the garment as a garment maker would, off the body and on it.

- **Off the body first, and "What would a real tailor do?"** (AGENTS.md; the user, 2026-12-15). Render the piece
  alone, no body, from every side and from above, and say what a tailor would see on the table. A shape no one could
  cut, press or sew (a point, a dent, an edge following the spine or a fold of the body) is a fault however it looks
  worn. A change made by bending the mesh to the body, rather than by the pattern, the construction or another
  garment, is a fault: the Santa's Enchantress waistband pulled up to a point at the centre back (1.0.0.3, reverted).
- **Is every opening a shape a maker would cut?** (AGENTS.md; the user, 2026-12-17). The garment is made whole, then
  each neckline, armhole, window and leg line is cut as a shape set by its own few numbers: a neck an oval or circle
  (centre, radii, tilt), an armhole one leaning plane, a window a rounded rectangle. An edge made of points pressed
  onto the skin, or set at heights read off the body, is a fault even when it looks right worn; so is a method that
  draws edges that way by design. Measure each opening's edge from the built mesh: its largest distance from its
  shape (a flat cut from its plane, an oval cut from its oval seen along the cut, a window from its rounded
  rectangle in its view), in mm, and write it in the review (`tools/create_crosswind_leotard.py`, `opening_errors`). An edge that wanders with the body
  (the first Crosswind leotard's armhole: 12.6 mm off any plane, out and in over the back armpit fold) fails.

- **Which part of the costume is it?** An outfit is one costume, split across the character sheet's camp slots so
  that it fills them, and it is designed and reviewed as one costume. Where a piece can stand alone, it also ships as
  a camp clothes item of its own for players who want single pieces (the user, 2026-12-14; not every slot can be
  split). The camp clothes item is
  the top half: the costume's main garments. The camp shoes item is the bottom half: the footwear and whatever is
  fitted with it (leg warmers, stockings, the Y2K jeans whose hems bunch over the sneakers). Underwear-slot items
  are optional extras: headwear, jewellery, gloves. The two halves are made for each other, and a piece fitted over
  another goes in that piece's item.
- **Is the optional piece really optional?** Make a piece an Underwear-slot item only when the costume makes sense
  without it: nothing in the halves leans on it, ends at it or is covered by it. A piece the costume needs belongs
  in the half it sits on (the Sock Hop scarf, whose ends lie on the dress's collar, went into the dress). The
  optional item rests on the body itself, so it doesn't float when worn without the costume. Render and review each
  item alone as well: a gap an optional piece happens to cover is still a gap in the item under it.
- **Is an outer garment in the same item as what it is worn over?** A coat, greatcoat or jacket is built into the
  item with the layer under it, never made as a separate item in another slot and fitted over: the game cannot
  hide the other item's layer, and the outer piece comes out bulky.
- **Could this be cut and sewn from real cloth, leather or cord?** Name what each piece is made of and how it was
  made (cut flat and sewn, knitted, moulded, braided).
- **Would a garment designer do it this way?** Each piece has a reason to be there: it covers, holds, closes,
  supports or decorates. A piece with no job, a seam where no maker would put one, a strap that carries nothing, a
  shape that only exists to hide a fault: say so and fix the design.
- **Does it read as the garment it is meant to be?** Name the garment in plain words (a wrap skirt, a halter top)
  and check that someone seeing only the render would say the same. Judge it as a game camera sees it, worn and
  moving, not only against the picture: count the hanging tips and what dangles from them. The first Kunoichi skirt
  matched its picture and read as a jester's costume.
- **Where does each piece end, and on what evidence?** An end the source picture cannot show is a guess: say so, and
  end it where the garment's kind does (a wrap's outer panel crosses to the far side and ends there). An end with
  nothing to hold it is suspect.
- **How does she put it on and take it off?** Where the opening is, what fastens it, and that her head, arms and
  hips pass through.
- **What happens when she moves?** Whatever is only resting, lapped or tucked stays put for a reason you can name.
  Check it in the game's loops for every race that wears the mesh: elves idle and run differently from humans, so
  the pose check runs both (`anim_poses.loop_files`).

## 2. Fit: does it sit on the body the way this garment would?

- **Say for each piece whether it hangs or is skin tight.** Stage 1 decides this; the review checks the mesh agrees.
- **A piece that hangs** is held by what it rests on (shoulders, bust, hips) and falls from there. Say where it
  leaves the body and what it bridges. Across a hollow (the small of the back above the seat, between the breasts,
  under the bust, between the thighs) hanging cloth, and anything pulled round the body (a drawstring, a waistband,
  a belt, a strap), lies on the tape-measure line: the body section's convex hull, not the skin. Measure it:
  `mdsew.hull_depth` gives each point's depth inside the hull at its height. More than 5 mm [mine] inside is a
  fault, unless the row names what holds it in (a seam, a dart, a tie). Build the support on the hull too: a channel
  or waistband set a fixed distance off the skin traces the hollow. What the hull at each height gets wrong:
  - With only the arms cut away, the A-pose hands still stand at hip height (z 1.08–1.16), and every point there reads
    30–56 mm inside. Cut the hands away too, or ignore those heights.
  - A strap running diagonally crosses many heights, and each reads its edge as far off. Measure a strap square to its
    own path.
  - An open front that tucks back under the bust passes, because it lies on the hull of the ribs below (43 mm on Hello
    Owlie's jacket). "Falls plumb from what holds it" is its own measure: the edge's depth (y) against the bust
    point's.
  - Hollows that run up and down the body (between the trapezius ridges, before the armpit, the Achilles dip) are
    not hollows in any one section. Look for them in the renders; the fix is in the skill's `references/modelling.md`,
    "Bridging hollows".
  - Where the body mesh stops (no neck above z 1.515 on HUM_F), every offset reads as air.
- **A piece that is skin tight** shows the form under it. Measure what the cloth does over the body part beneath,
  at its design offset: a check that finds no hollow can still pass cloth that bridges a form it should follow.
- **Ease and proportion suit the garment.** The amount of room, the length and where the edges fall are what this
  kind of garment has on a person of this build, not whatever the construction happened to give. Where a waistline
  rises at the back, the back is cut longer by the rise, so the hem stays level.
- **Ribbons, ties, tails and scarf ends hang** from what holds them and lie only on what they reach.
- **A collar, stock or band sits on the garment below it.** Measure the slot under its base round the whole neck,
  from profile as well as the front, and in the idle of every race that wears it: skin seen under the base is a
  fault (the skill's `references/close-fitting.md` §6).
- **A piece keeps its own smooth shape.** It does not copy the body's facets or the skin's dips.
- **Where a piece crosses a joint, say whether it creases there, and show it if it does.** A close or skin-tight
  piece over a knee, ankle, elbow, wrist, hand or the crook of the hip gathers where the joint bends: stockings and
  leggings behind the knee and over the front of the ankle, a long glove in the crook of the elbow, at the wrist and
  across the back of the hand. Name each joint the piece crosses and what it does there (creases, how deep, which
  side), or why not (a stiff boot shaft, a hanging skirt that folds by its drape). The creases sit where the body
  folds, found from the bend (`foldlib.body_field`, as the Kunoichi leggings' knit creases in `texture_kunoichi.py`)
  or painted over a lit render (`references/painted-textures.md` §6). Painted creases do not move with the joint, so
  keep them soft and shallow (the user picked the Kunoichi leggings' 1x over 1.8x, 2026-12-06). The user, 2026-12-06:
  "Should a particular piece of clothing show creases around knees, ankles, elbows, hands, etc."

## 3. Construction: one row per piece

Every panel, band, hem, strap, cord, bow and piece of hardware gets a row. Read each row off the built mesh, not off
the plan: which pieces share vertices (welded = sewn), which layer is outermost where two overlap, where each cord's
ends really are.

| Piece | Hangs or tight | Held by (seam, stitch, knot, eyelet, fastener) | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish (turned, bound, rolled) | Ends at (cords, straps, tails) |
| --- | --- | --- | --- | --- | --- | --- |

- **Held by.** Something real holds every piece, and it shows from every side. "It sits there" is not an answer.
  The holder is a piece the part really meets on the built mesh: measure from its knot or end to the nearest garment
  surface before writing the row. Answer this before refining a drape or a texture.
- **Overlaps.** Wherever two pieces overlap, name what fastens them at the overlap itself (a seam, stitching, a lace
  through both layers, a hook, a button, a tie), or the top layer is held at both ends. Layer order alone is not an
  answer; a seam elsewhere on the piece is not either. A layer that ends at an opening is held by that opening's
  closure: run it to the edge and fasten through it.
- **Openings.** An opening that another piece has to cover is a fault of the garment. Close it the way a real one
  closes; don't move the cover.
- **Joins.** Look at every join side-on and from above, not only from the front. A strap short of its ring, a
  pendant off its link or a clip that stops at an edge can meet only in projection. Cut a section across each open
  edge (heights off the skin): it tells a turned hem from a raw sheet in one line.
- **Thickness.** Every cloth piece has an outer face, an inner face and a closed edge. Give the measured thickness
  and the share of the piece with a back layer. A single zero-thickness sheet is a fault.
- **Edge finish.** Every edge is turned, bound, rolled or piped, and closed. A strap that meets a garment grows out
  of that garment's edge piping; it is not laid on the cloth or hidden by a clasp.
- **Ends.** Every cord, lace, strap and tail ends somewhere: a knot, an eyelet, a bow, a tassel, a buckle.

Then one line for the garment: **how it opens and closes.** Trace every fastening point with the body hidden. A
rigid closed ring (a girdle, a cuff, a band on a chain) says what it passes over (hand, heel, hips, head) or where it
opens. Where the closure holds the drape, simulate with that closure in place, not with the hems frozen.

An outfit that has a `pieces.json` (`docs/pieces-file.md`) starts this table from its rows, then reads each row off the
mesh as above; `tools/pieces_vs_mesh.py` lists the loose parts and heights of each named mesh for the comparison. Where
the mesh and the file differ, say which is right and correct the other.

**Measure the rows that can be measured** before filling them in, on the workbench pieces:

    tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python .claude\skills\bg3-outfit-blender\scripts\check_garment.py -- --construction --pieces <A,B,C> --hanging <A> --json projects\<item>\review\construction-check.json

The `no local dents on dense cloth` row of `check_garment` (a WARN; `tools/check_dents.py` runs it alone, rule and numbers
[mine] in `dentlib.py`) lists spots out of line with the cloth round them, 2.5 mm or more on a mesh with edges under
8 mm; each gets an answer in the table (fixed, or why it is the garment's own shape). Marvelous Designer imports run it
from `mdlib.thicken`.

It reports, per piece, the share with a back layer and its thickness, raw open edges (an edge lying on another piece
is reported as a seam), how far each `--hanging` piece lies inside the tape-measure line, and cord ends that reach
nothing. Every warning gets an answer in the table: fixed, or why it is right as it is. Its limits (10% back layer,
5 mm hull depth, 4 mm cord reach, 1 mm seam reach) are [mine]. It cannot tell a cord finished in one piece with its
knot from a cord cut off in the air, and it does not measure a piece round one limb against the hull. It finds
candidates; the questions above are still yours to answer. Known false alarms: a solid thicker than the reach (a
fan's sticks) reads as no back layer; a closed ring reads as a cord with two ends; a lace ending through its eyelet
can sit just past the cord reach; a tassel's threads are free ends; cut cord ends inside a knot and the hidden ends
of turned hems are open loops. Each still gets its answer in the table.

## 4. Fresh eyes

Before the garment is shown to the user, someone who did not build it looks at it. Start the `garment-reviewer`
agent (`.claude/agents/garment-reviewer.md`; in a session that started before the file existed, a general-purpose
agent given that file as its brief). Its role is an expert seamstress, tailor and costume designer, and its only job
is to say whether the item fits naturally on the part of the body it is made for and makes sense as a garment: can
it be put on, what holds it, could it be made (the user, 2026-12-12). It reviews one item at a time, on its own, and
never sees the source picture: likeness to the source is the session's and the user's to judge. Give it:

- review renders of the current build only, each labelled with its build: clay, front, back, both sides, one view
  with a colour per piece (so it can see what is a separate piece), a close-up of every overlap, closure and cord
  end (side-on and from above as well as from the front), and the garment alone off the body where one exists.
  Render the close-ups as the game draws the item, so read its shader from `art/material.json` first. A one-sided
  item is rendered with back-face culling on, and an open underside shows as a hole. A two-sided (`_2S`) item shows
  its inner faces in game: culled, a strap whose outer face points at the body vanishes and the reviewer calls it
  missing, and a boot shaft reads as a void. No older builds and no before/after sheets: in the first trial, mixed
  builds left the reviewer unable to say which cord ends were current;
- a cut-away of any join that no outside view can show: the orthographic camera's near clip set at the join, culling
  off; or the pieces in front hidden (`cut=True` and `hide=[...]` in `tools/render_hello_owlie_garment_review.py`).
  Colour a section by layer, not by piece: in one colour the reviewer read a boot cuff's backing, 0.6 mm off the
  shaft, as a loose cuff with a slot into it, and withdrew the fault once each layer had its colour;
- (not for the reviewer since 2026-12-12: the session looks at these itself before it starts the reviewer)
  **raking-light glossy close-ups of every dense cloth piece**, front, back and both sides, in 28 cm tiles: a glossy
  mid-grey material, one low light (17 degrees off the surface) from above and then from the side, the mesh's own
  normals (`python tools\\bin\\blender.cmd --background <blend> --python tools\\render_raking.py -- objects=A,B
  out=projects\\<item>\\review\\raking`; `rakelib.py`, 48 tiles of the Harlequin waistcoat in 7 s). Even-lit clay at
  whole-garment scale hid a 5.5 mm dimple at a dart's foot on the Harlequin BT2 waistcoat; the game's moving highlight
  on glossy cloth showed it (2026-12-10), and in these tiles it is a dark crack with a bright rim. Look for dents, dimples, puckers and ridges in them. They find pinches a
  mesh that passes every intersection and thickness check still has. Judge at game distance: a finding that shows
  only in the close-ups (about 10x game size) is not chased;
- which way the renders are mirrored, if they are (workbench renders can be mirror-handed);
- which pieces to review, when the pictures show others too;
- one line naming the item and where on the body it is worn ("a cropped knit tee, shoulders to the waist"). Not the
  source or reference picture, and not what it was meant to look like;
- **the measurements of that part of the body**, in a short table: the tape girths at each height the item goes round
  (bust, under-bust, waist, hip, thigh, calf, ankle, upper arm, wrist, neck, as they apply), the lengths between
  them, and for an item pulled on, the widest thing it must pass (head, shoulders, hips, heel, hand). Take them from
  the body the item is fitted to: `docs/outfit-reference-brief.md`, "The body's numbers" for HUM_F, or
  `patternlib.measurements(verts, faces, {name: height})` for another body or height (a tape spans hollows, so a
  girth is the convex hull's perimeter). Say which body they are.

Do not give it the audit table, the plan, this file or your opinion of the result: its brief holds the questions,
and this file's evidence list would tell it where the builder has gone wrong before. It answers from the pictures
alone and lists what it could not judge. A "could not judge" means a missing view or measurement: supply it and ask again.

**When the reviewer reports a fault, stop and tell the user (the user, 2026-12-12).** Do not fix it, and do not try
again: sessions ground through fix after fix with no real improvement. Give the user each finding as the reviewer
put it (the piece, the picture or measurement, what it would do instead), say which you agree with and which you
think is the render or the measure, and wait. The user decides which findings stand; only those are fixed. Copy the
findings into the audit under "Independent review", with the user's word on each and what was done.

**Before fixing a fault, measure it again a second way.** Three of Harlequin's 15 after-the-fact faults were partly
or wholly the measure: a "1 mm crotch" was the facing's ends measured instead of the outer edge, straps "standing
off" came from the hull at each height (§2), and a "floating" pendant hung where the body mesh has no neck. The real
faults behind them were different ones (a neck in the cloth standing 6 mm off the skin, a missing bail).

Each pass finds the last round's faults fixed and a new, smaller set: four passes on the Hello Owlie jacket. Fix only
what the user agreed to; every finding goes to the user first.

The reviewer judges pictures. It does not replace the measurements above or the look in game.

## The record

`review/audit.md` has five headings, in this order: `## Design`, `## Fit`, `## Construction`, `## Opening`,
`## Independent review`. `outfit.py audit <item>` reports what is missing; `--stamp` writes the SHA-256 of each
file in `art/mesh/` into the file once every heading has an answer. A changed mesh no longer matches its stamp, so
the audit is due again: update the rows the change touched, have the changed places looked at again, stamp.

- `outfit.py build` prints a warning for each item whose audit is missing, unfinished or out of date.
- `outfit.py deploy` refuses. `--skip-audit` is for the user's word only (an old outfit redeployed unchanged, a
  maps-only test item); say in the report that it was used and why.
- Items with no mesh of their own (a bag, an item that wears its parent's visuals) and collections need none.
- Outfits finished before 2026-12-05 have no audit file. Write one the next time their mesh changes.

## Evidence

Each rule was asked for by the user after a fault. The detail is in `docs/developer-handbook.md` and
`docs/validation.md`.

- 2026-12-04, Kunoichi 1.0.0.8: "you absolutely need to audit what you've changed to confirm that it structurally
  makes sense. What you had created previously could not exist in reality." A binding welded into the hem band it
  should lap over, a lace that stopped short of its cord, a collar with no opening.
- 2026-12-04, Kunoichi 1.0.0.10, a wrap band's free end lapped over the hem: "what is holding these together here?
  Velcro?", then "If a garment has overlapping pieces, always consider what is holding them in place." The audit
  had passed it on layer order alone.
- 2026-12-05, the Kunoichi skirt's back: "Why would the rear panel follow the buttocks crease exactly?", then "make
  that as a rule or audit check to make sure loose clothing falls off the body naturally and doesn't follow body
  contours exactly." Its channel, built 4 mm off the skin, was 17.6 mm inside the hull.
- 2026-12-04: "a common problem with your work is that you don't give things thickness. they are almost always
  paper-thin."
- 2026-11-29, the Mosh Pit top: "remember clothing doesn't stick to the skin."
- 2026-11-27, the Sock Hop scarf: "the ribbons should hang naturally down."
- 2026-12-01, the Harlequin garters, grown from the piping: "absolutely the way to do straps in the future."
- 2026-12-05, after a Nexus comment asked for the outfits to be split into modular parts: an outfit is "a full
  costume piece" broken into a top half (camp clothes), a bottom half (camp shoes) and optional pieces (underwear),
  "not intended to be modular with other outfits"; accessories only "when the body costume doesn't depend on it to
  make sense."
- 2026-12-04, the Kunoichi back band: "it's not really attached to anything." Its ends stopped at the sides behind
  the lacing; removed in 1.0.0.6. Same day, the wrap band's end: "the source side is not visible is the problem so we
  invented that attachment site" (redraped to end at the far side). A side bow placed at a height read off the pack
  sat 3 cm under the hem, on skin: "stray string tie stuck to the side" (1.0.0.12). The hem bands, released in MD
  without their lacing, moved 21-30 mm [measured]: the closures hold the drape. Handbook 2026-12-04, Design, Fit
  and Modelling entries; `docs/validation.md`, Kunoichi 1.0.0.5-1.0.0.12.
- 2026-12-05, the first Kunoichi skirt (four points, a tassel on each): "it looks like a jester's costume ... in-game
  it looks silly." Its back, raised 30 mm, then needed a longer back to keep the hem level (76.9-78.1 cm round the
  back [measured]).
- 2026-12-06, the Kunoichi skirt's back channel stood 23-25 mm past the tape line [measured]; the fan sat in the gap
  and hid it from every review with the fan on (`tools/render_kunoichi_poses.py`, `hide=`).
- 2026-12-06, after-the-fact reviews of two outfits that had passed in game. Mulhorandi: pieces built as one
  surface, rigid closed rings with no opening, pieces that touch with nothing joining them, and a reviewer misled by
  mirror-handed renders (`projects/mulhorandi-*/review/audit.md`). Harlequin: 15 faults that meet only in
  projection (a strap 4-5 mm short of its ring, a pendant off its link, a welt 1.6-6.5 mm off the thigh), found by
  side-on close-ups, sections at open edges and back-face culling (`projects/harlequin-*/review/audit.md`,
  `tools/render_harlequin_garment_review.py`).
- 2026-12-05, the user asked that these questions not be forgotten in session work: "does this garment make sense
  in the real-world. Could it actually exist, would a garment designer actually do this?", "Does the garment fit
  the body naturally for how it's designed?"
- 2026-12-10, the Harlequin Body Type 2 coat, Larian's jacket in the Underwear slot over the suit, sleeves let out
  15-38 mm [measured]: "trying to fit it over top of existing worn clothing is making it look far too bulky." Dropped.
  The user, the same day: build a coat, greatcoat or jacket as a single item with what it is worn over.
- 2026-12-09 and 10, the Harlequin Body Type 2 stock: skin showed beside the jabot (the collar's ends were 24 degrees
  off the centre and the jabot was lifted to cover them), then under the stock's base from the side in the elf idle (a
  slot of 3.8-8.7 mm [measured]). Handbook 2026-12-09, "Close the garment, don't cover the hole", and 2026-12-10,
  "reproduce the user's camera and pose".
- 2026-12-10, raking close-ups: both Might Maiden bodices cleared intersection and thickness checks, and raking light
  showed side-neck pinches where the four collar strips met (`projects/might-maiden/review/audit.md`). After five
  rounds on the Gladiatrix MD mini the user asked whether the last faults (1-3 mm pits, faceted valleys) would show at
  all; they would not at game size. The fix that helped was the cause (drape at 5 mm particles, decimate with seams
  held). Handbook 2026-12-10, "A clear bodice mesh can still have a pinched collar" and "Raking close-ups find grain
  the game camera won't show".
