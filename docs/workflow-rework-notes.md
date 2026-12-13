# Workflow rework: discussion notes

Notes from the discussion of 2026-12-12, kept for the rework of the outfit workflow planned after the Tangerine Tide
outfit is completed. Nothing in this file is in force. It records what was said, what was proposed and what is still
open. Labels: [user] is the user's statement or decision, [mine] is Claude's proposal or reading, [recorded] is from
the repository's own records.

## 1. The problem

- [user] "Things have gotten progressively worse" as more skills and the model and effort spawning were added.
- [user] A session will "grind and grind on a piece of work with no tangible improvement on the results".
- [user] The source image may itself cause confusion, because it is often in a different perspective from the views
  we build and check in.
- [user] When a piece has been made successfully before, we should know how to make it again, not reinvent the
  method (the Tangerine Tide tee; the boots, three from-scratch passes).

Claude's reading of the causes [mine], from the files seen in one session, not measured:

- The written rules are read less as they grow. `AGENTS.md` was 193 lines, stage 1 of the outfit skill is one
  paragraph of several thousand words, `modelling.md` is over 1,000 lines. The Tangerine Tide tee failed with the
  right rule already written.
- Every fix so far has added text. On 2026-12-12 alone: the made-before rule, the route field, the first question,
  tight-or-hanging, the intake order.
- Rules overlap and sometimes conflict (two reuse rules; "never generate cloth in code" against five passed tops
  made that way).
- Delegation loses what the main session knows. Fitting a piece is a look, judge, adjust loop, and it was split
  across a brief, a report and a check.
- Claude is weak at reading a 3D shape from one painted picture and at judging by eye whether a result matches it,
  and strong at building to stated numbers and measuring against them. With no number that says "done", the loop is
  build, compare by eye, adjust, repeat.
- What has worked is mechanical: deploy refusing without a garment review, the route check on the pieces file.

## 2. Already changed on 2026-12-12 (in force; commit `ba37d6d` and before)

Listed so the rework starts from the current state. These are not proposals.

- Made-before table of our released outfits' recipes, checked first; a `route` for every piece in the pieces file,
  checked by `outfit.py made-before --pieces`; the table is filled in at each go-live.
- "First question, every time: have we made something like this before?" at the top of `AGENTS.md`.
- Tight or hanging decides the tool, and a piece keeps one tool.
- Intake order: core components (chest wear, leg wear, hose and footwear, accessories), each looked up in the
  made-before table and the parts catalogue, the matches shown to the user, the user picks the reference items, and
  only when none is found or picked is a component made from scratch.
- No delegation of work and no model or effort selection. Two fresh-eyes checks are the only delegated activities:
  the garment reviewer and the pieces-file inspector.
- The garment reviewer is an expert seamstress, tailor and costume designer. It sees one item alone with the
  measurements of the body area, never the source picture. Its only job is whether the item fits that part of the
  body naturally and makes sense.
- A fault from the reviewer stops the session: the findings go to the user and nothing is fixed until the user says
  which stand. Three attempts remain for faults the session finds itself.
- The handbook is a diary to write to, never reading to load.

## 3. Idea: turnarounds of each part from the image model

[user] Have the image model render outfit parts, based on the source image, in easily inspected views (straight
front, side, back: a turnaround of the part).

What exists [recorded]: the reference pack paints the whole outfit on our body from the front, back and both sides,
and scripts measure it (`docs/reference-pack-workflow.md`). At about 1.3 px/mm a buckle or a neckline is a few dozen
pixels, and parts hide each other.

Where part turnarounds would help [mine]:

- Detail: a boot or a ring fills the frame.
- Hidden sides: the inside of a boot, the back of a belt, what lies under an overlap.
- Agreement before modelling: the user approves "this is the boot" as a picture, not first as clay.
- Construction: the brief can ask how it opens and what holds it.

Risks [recorded, from the pack trial, unless marked]:

- The model contradicts itself between views (bands level in one and slanted in another; arms drifting 1 to 2 cm).
  A part painted alone has no body to pin it, so more drift is likely [mine].
- What the source does not show is invented. Fine when the user chooses it, a problem when it is treated as fact.
- It is a third reference beside the source and the pack, and can disagree with both.
- It cannot measure. Sizes still come from the body and the pack.

Shape proposed [mine]:

- One sheet per core component: front, side, back and three-quarter views, plain background, scale bar. Hardware on
  its own close-up sheet.
- Painted from the source crop and the pack views.
- A design reference only: it chooses the object and its details; no heights or widths are read from it.
- The user approves or corrects each sheet; the approved sheet replaces the source crop for that part.
- Paired with the parts catalogue: the sheet shows what is wanted, the catalogue shows how one is built.
- Cost about $0.15 to $0.40 a part [mine, from the pack's roughly $0.15 a view].
- Trial on one piece the current outfit struggled with (the Tangerine Tide boot or tee). Not started.

## 4. Idea: a blueprint for each item

[user] Would it help, as part of intake, to create a full blueprint of an item: measurements, materials and so on,
as a real shoemaker or cobbler would?

[mine] Yes. It is the thing most missing. The more of an item that is fixed as numbers and named parts before
modelling, the less is guessed.

What a boot's blueprint would hold [mine]:

- The last: the game's foot and lower leg in the pose the boot holds it in (heel height, where the ankle sits).
- The sole: outline from above, thickness at toe, ball and heel, the heel's shape and height, any platform.
- The side profile: toe shape and lift, the instep's line, where the shaft starts, its height, the angle of its top.
- Girths with ease: ankle, calf, top of the shaft, as the leg's measurement plus the stand-off.
- The pattern pieces: vamp, quarters, shaft, tongue, heel counter, cuff; which exist, where seams run, which lies
  over which.
- The opening: zip, laces or pull-on, where and how long.
- Hardware: each buckle, ring and strap with its size, its height on the leg and what it holds.
- Materials: each piece's material, thickness and edge finish.
- Tolerances: how close the built boot must come to each number to pass.

Where each number comes from, stated beside it [mine]:

1. The body: measured.
2. A real item the user chose at intake from the catalogue: measured.
3. The source picture: an estimate, for design choices only (how tall, what heel, how many buckles).

So a blueprint reads "Larian's boot X, with the shaft 6 cm taller, a 2 cm platform and three buckles". This follows
the intake order in section 2.

Two additions [mine]:

- A scaled drawing made from the numbers: side, front, back and top outlines drawn by script on the body's
  silhouette, approved by the user before modelling. Drawn from one set of numbers, its views cannot contradict each
  other. The image model's part turnaround (section 3) could sit beside it for the look and materials.
- The built item measured against the blueprint by script. A failed number names what is wrong. An item that passes
  and still looks wrong means the blueprint is wrong: a question for the user, not another modelling pass.

What it would not give [mine]: surface character (creases, softness, wear), which still comes from textures and from
how the piece is made.

Cost [mine]: intake already writes an object inventory and a pieces file, and the pieces file holds part of this
(holds, counts, joins, some targets). A blueprint should replace those per item, not add a third document.

## 5. Idea: the clean-up pass

[user] A clean-up pass after Tangerine Tide is completed.

Proposed content [mine]:

1. Cut, don't add: `AGENTS.md` and stage 1 as short checklists, superseded text deleted, each conflict settled in
   one place.
2. Turn the rules that matter most into checks, and leave the rest as reference to look up.
3. Measure whether things got worse: attempts per piece to an in-game pass, early outfits against recent ones.
   This is a one-off read of the handbook's dated entries for the measurement only.
4. Bring `SKILL.md` back under its 20 KB target (20,806 bytes on 2026-12-12).

## 6. Smaller proposals not yet taken up

- Give the garment reviewer the item's own measurements at the same places as the body's, so ease is judged from
  numbers. The agent's brief allows them; nothing requires them. [mine; asked, not answered]
- Give the reviewer a posed picture or two (arms raised, mid-stride) for the movement question. [mine]
- Make a cut-away at each closure a required view for anything that opens. [mine]
- Nothing forces the "user picks the reference" step of intake; the route check cannot tell who chose. [mine]
- The parts catalogue holds 100 of Larian's 638 garments (chunks 1 and 2 of 13), so a "no match" for a Larian
  garment also needs the search by item name. More chunks only on the user's request. [recorded]

## 7. Open questions

- Is the blueprint one sheet per item (the boot, the tee) or one document for the whole outfit? [asked, not answered]
- Does the blueprint replace `objects.md` and `pieces.json`, or sit beside them?
- Are part turnarounds wanted at all once a blueprint and its scaled drawing exist, or only for look and materials?
- Which piece is the trial: the Tangerine Tide boot or the tee?
- Should any of today's changes in section 2 be cut back in the clean-up pass, now that several overlap (made-before,
  intake order, tight-or-hanging, first question)?

## 8. Idea: a "tailor" subagent that writes the blueprint

[user] Give a subagent with a tailor's role a turnaround picture of a piece and the measurements of the character
model's area, and have it emit a blueprint that closely approximates the picture, for the session to build from in
Blender and/or Marvelous Designer.

[mine] Feasible, with these points:

- The subagent has the same eyes as the session. Its gain is not better reading of pictures. It is a fresh context
  with one job, and a split between who specifies and who builds, so the builder cannot bend the specification to
  what it built.
- The main risk is false precision: an estimate from a picture written as an exact number. Every number carries its
  source (body, chosen reference item, picture) and the tailor lists questions where it would otherwise guess.
- Sizes are read as positions against body landmarks ("shaft top at mid-calf"), then turned into numbers from the
  body table. Pixels are not measured.
- Inputs: the turnaround, the body area's measurements, the measurements of the reference item the user chose at
  intake, the game's limits for that kind of item (a heel cannot lift the character), and a fixed blueprint form per
  kind of item to fill in.
- Check: a script draws the blueprint to scale, laid over the turnaround. The user approves or corrects it before
  any modelling.
- For a draped piece the blueprint is the flat pattern (pieces, seams, ease), which is harder than a boot or a tight
  piece and should not be the first trial.
- It would be a third delegated role beside the two fresh-eyes checks. The same form could be filled in by the
  session itself; the argument for a subagent is the split of roles.

## 9. Claude's recommendation (2026-12-12, asked by the user: "What do you recommend? What do you feel we are missing?")

All [mine]. The weak link is judging by eye whether what was built matches what was wanted. Each idea is worth
having only if it turns that judgement into a number, or puts it in front of the user early and cheaply.

In order of expected gain:

1. **The blueprint is a list of differences from a real item the user chose.** "Larian's boot X, shaft 6 cm taller,
   2 cm platform, three buckles", each number with its source. A real item already has sound proportions,
   construction and skinning; the picture supplies only the design choices.
2. **A silhouette gate before any detail.** A plain grey block-out of the piece, laid over the turnaround in the same
   straight-on views, shown to the user first. No seams, hardware, folds or textures until the user says the shape is
   right. Sessions have polished details on pieces whose proportions were off.
3. **A number for "done".** The built piece rendered in the blueprint drawing's views, and the outline difference
   reported in millimetres by script. A pass that still looks wrong is a blueprint question for the user.
4. **Browse sheets of all of Larian's garments, without naming parts.** Rendering the remaining 538 garments costs
   machine time and no tokens (about 13 minutes per 50 [measured, chunk 2]); naming cost about 1.5 million tokens a
   chunk. Parts are named only for a garment the user picks. Without this, "pick a reference" has 100 of 638 to pick
   from.
5. **Recipes become libraries with named settings**, so a blueprint's fields are a recipe's inputs. Today the
   made-before table points at scripts named after one outfit, copied and edited by hand.
6. **A risk line at intake**: which pieces have a reference and which are new kinds, so the user can simplify or
   swap a piece before work starts. At most one new kind of piece per outfit is a possible rule.

Not first: the tailor subagent (section 8). The independent check that counts is the user's approval of the scaled
drawing; add the tailor later if the session's own blueprints prove poor. Part turnarounds (section 3) are worth it
as the picture the drawing and the block-out are laid over, mainly for pieces with hidden sides.

What is missing most: the user's eye arrives late. It is the best instrument in the workflow and it is used on
finished pieces, where a wrong proportion costs a rebuild.

## 10. The user's observation: the earlier way worked better

[user, 2026-12-12] "Ironically working from the turn-around images I used to provide seemed to get better results,
and with the model set to an effort of medium with Opus 5.5, the results were quicker and I could iterate quicker."

[mine] This is the strongest evidence in this file, because it is the user's own before and after. It fits section
9's point that the user's eye is the best instrument, and it argues against answering the problem with more
machinery (blueprints, forms, extra agents). What the earlier way had: a turnaround supplied up front, short turns,
and the user correcting often. What was added since [recorded]: the reference pack made and measured by the session
(2026-11-29), the object inventory and pieces file with its inspector (2026-12-06), the four-question garment review
with its audit file and deploy gate (2026-12-04/05), delegation (2026-12-08, removed 2026-12-12), and the rules of
2026-12-12. Each lengthens the time between two looks by the user.

For the rework, the question to answer first: which of these steps earned their place by catching a fault that
reached the game, and which only slowed the loop. Start from the earlier loop and add back only the former.

## 11. Trace: how Y2K Street, Mosh Pit and Pop Princess were made

[user, 2026-12-12] These three gave some of the best results. Traced from git, the projects' reference folders and
the outfits' decision notes [recorded unless marked].

| | Y2K Street | Mosh Pit | Pop Princess |
| --- | --- | --- | --- |
| Dates | 2026-11-24 to 25 | 2026-11-27 to 12-01 | 2026-12-02 to 03 |
| Reference | The user's own turnaround sheet: `front`, `back`, `left`, `right` | A design pack from the user's generator (spec, 23 images); rebuilt on 11-29 from four views painted on our body | One source picture; four views painted on our body, each approved by the user |
| First look in game | Crude block-out, build 1.0.0.1, before the real model | 1.0.0.4 | Rough test 1.0.0.1 with three skirt variants (A, B, C) to choose from |
| The user's approvals in the notes | 17 | 10 | 11 |
| Released or passed at | 1.0.0.23 | 1.0.0.18 | 1.0.0.31 |

Instructions in force at the time, in bytes:

| At | `AGENTS.md` | Outfit skill `SKILL.md` | `modelling.md` |
| --- | --- | --- | --- |
| Y2K (2026-11-25) | 3,488 | 39,936 | 19,202 |
| Mosh Pit (2026-11-29) | 3,488 | 58,016 | 43,254 |
| Pop Princess (2026-12-03) | 3,488 | 70,064 | 76,131 |
| Now (2026-12-12) | 14,112 | 20,552, plus `stages.md` 38,868 | 103,779 |

Until 2026-12-05 `AGENTS.md` was a list of repository rules only: paths, builds, metadata, the handbook. It had no
process rules at all. None of the three outfits had a garment review or audit file (adopted 2026-12-04/05), a pieces
file or its inspector (2026-12-06), delegation (2026-12-08), the made-before table or a route check (2026-12-12).

What the three had in common:

- **Small stages, each shown and approved in a few words.** Y2K: 3a sneaker form, 3b jeans shell, 3c trims, 3d
  sneaker detail, 4 skin, 5 UVs, each a sheet and a "proceed".
- **A crude build in the game early.** Y2K's block-out drew "be careful around the butt and crotch area" before the
  real model existed. Pop Princess's three test skirts replaced the approved views: "the in-game read outranks the
  approved views' bell".
- **Straight-on views agreed before modelling**: the user's own sheet (Y2K) or four painted views each approved (Pop
  Princess, Mosh Pit's rebuild).
- **The user's read decided, not a self-check.** Mosh Pit 1.0.0.5: "this looks damn near perfect".

A caution [mine]: Mosh Pit was not smooth. Its first version, built from a written spec and fit diagrams, was
abandoned (`reference/deprecated-v1`), and it passed only after the rebuild as plain 3D objects from the four views.
So the lesson is not "no process". It is straight-on views, plain objects, small stages and the user's eye early.

Against that, Tangerine Tide (2026-12-11 on): the tee went through three routes and the boots through three
from-scratch passes before the user pointed at an existing boot; its bundle is still at an early version with nothing
passed in game.

