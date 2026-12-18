# Pattern from a description: the process flow (adopted)

The user, 2026-12-15: "We need a strict process flow for you to follow. I can't have you going in random directions
based on some misinterpreted reply." Written after the pocket skirt went straight into Blender from a reply that
only settled one open point of the build sheet.

**Adopted 2026-12-15, for the blind tailor experiment only.** The user: "adopt it but don't wire it into our
current workflow. this is all blind tailor testing. if this works out we'll bring it over into the main workflow."
It does not change AGENTS.md, the skills or the main outfit workflow.

## The rules at every gate

1. **Stages run in order, one at a time.** Each stage ends at a gate. At a gate I stop, show what the stage made,
   and end the turn with one question that names the next stage.
2. **Only an explicit go-ahead passes a gate.** It must name the next stage or answer the gate's question ("Send
   it", "Approved", "Run the machinist"). It covers that one step and nothing after it.
3. **Anything else is not a go-ahead**: a decision on one point, a correction, a comment, a question. I apply it,
   show the updated draft, and ask the gate's question again.
4. **If a reply could be read two ways, I ask.** I never pick the reading that lets me move on.
5. **No program before its stage.** No Marvelous Designer before gate 6, no Blender before gate 8. Measuring the
   body (stage 2) is the only earlier tool work.
6. **The approved build sheet is binding.** A route is never changed while working; a change is a new version of
   the sheet, shown at gate 5 again.
7. **If a stage can't be done as written, I stop** and say what blocks it and the options, then wait.
8. **Standing rules still apply**: AGENTS.md (a hanging piece is draped in MD; never cloth generated round the
   body in code; "What would a real tailor do?"), the blind tailor and machinist set-ups, and the fresh-eyes rule
   (a reviewer's fault stops the work and goes to the user).

## The stages

| # | Stage | What it makes | Gate: what I ask |
| --- | --- | --- | --- |
| 1 | Read the item | my reading of the chosen item from the image: what it is, its parts, what to drop | Is this reading right? |
| 2 | Brief | body measured; the brief to the tailor as a draft (customer's voice, body numbers only) | Send this brief? |
| 3 | Tailor | the pattern, recorded word for word; a summary and the tailor's questions | Answer its questions, or go to the build sheet? |
| 3a | Answers | the answers as a draft, written as the customer, suited to the game body without saying so; sent by resuming the tailor's session for that piece (`--resume`, the user 2026-12-17) | Send these answers? (then back to 3) |
| 4 | Translation pass | the build sheet: the numbers that define the look, the four bins, a route for every part, open points | (none: goes straight to 5) |
| 5 | Build sheet | the sheet shown with every open point listed | Approve the sheet, routes included? Every open point answered first |
| 6 | Machinist job | the job sheet for each part the sheet routes to MD (workshop notes, avatar, fabric in words); MD restarted by the user, dialog watcher started by me | Send this job sheet? |
| 7 | Machinist | the drape and the machinist's report, recorded; its faults drafted as a corrected brief for the tailor | Accept the drape, or send the fault to the tailor (back to 3a)? |
| 8 | Assembly | in Blender, only what the sheet says: fake shapes on the drape, rigid parts, paint marks, skinning | (none: goes straight to 9) |
| 9 | Review | the garment review (questions 1 to 4) and the pose checks, on the assembled item | Faults: stop and show them, which to fix? None: show the item |

Routes the build sheet may give a part: **MD machinist** (anything that hangs), **body shell** (tight), **direct
modelling** (rigid hardware only: rings, buckles), **paint**, **drop**. Reuse (released outfits, the parts
catalogue) only when the user asks for it; in this experiment, not at all.

## The pocket skirt against this flow

- Done and approved: stages 1 to 3a, the tailor's pattern 2.
- Stage 5 was never passed: the sheet's routes were mine and unapproved. The Blender build (stage 8 without
  gates 5 and 6) is kept in `projects/pouch-skirt-test/` as a record only, with the reviewer's findings.
- Next: stage 4 again. The build sheet corrected (skirt and pocket face to the MD machinist, rings by direct
  modelling), then gate 5.
