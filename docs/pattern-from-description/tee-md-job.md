# Tee: the job given to the blind Marvelous Designer agent

Sent 2026-12-13. A separate headless `claude -p` run from an empty folder outside the repository, connected to
Marvelous Designer and nothing else, Opus 5.5 at `high` effort. `<workroom>` is a temporary folder holding the
fitting figure (`tools/make_fitting_figure.py`).

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the tailor's pattern below, exactly as drafted, and put it on the fitting figure.

The cloth is a soft cotton jersey with a little elastane: a light, stretchy T-shirt knit that recovers when stretched. The bands are the same jersey in a contrasting colour.

The rule of this workroom: you do not alter the garment to make it fit. Make every piece to the tailor's points, sew what the tailor says is sewn, put it on the figure and let it settle. If a piece cannot be made as drafted, a seam cannot be sewn as written, or the garment does not go on or does not sit as the tailor says it should, stop there and report the fault exactly: which piece, which edge, what you measured. The fault goes back to the tailor. Do not correct it yourself.

WORKSHOP NOTES (how this bench behaves; read before you start)

The program
- Marvelous Designer 2025.2, already open with an empty project, reached through your tools. Look up any call you are
  unsure of in the documentation tools before using it, and check the scene after every change.
- Pattern points are entered in millimetres. The tailor's pattern is in centimetres.
- This machine has no NVIDIA card. Only the CPU simulation works: the GPU one raises a dialog and moves nothing. Make
  sure the simulation is set to CPU before you simulate, and again after loading any project.
- Some calls open a pop-up dialog that blocks the program. A watcher is running that closes them. If a call times
  out, its outcome is unknown: reconcile it before doing anything else, and never simply retry.
- Make a checkpoint before any step you might need to undo.

The fitting figure
- File: <workroom>/fitting-figure.obj. Metres, Y up, standing on the floor at y = 0, facing +Z. Import it as an avatar with
  scale 1000 and axes X 0, Y 1, Z 2, and ask for arrangement points.
- It stands with the arms held out to the sides, about 34 degrees below level. Every height in the tailor's pattern
  is a height above the floor on this figure.

Making up
- A new piece has no place in 3D until it is arranged round the figure. Before simulating, check that every piece is
  clear of the figure, on the correct side of it, and right side out.
- Sewing joins whole lines. An outline divides into lines only at corner points, so put a corner wherever a seam
  starts or stops (a notch, a dart end, an underarm point) and use curve points between corners.
- Check each seam's direction so no seam is twisted, and check that both sides of every seam are the lengths the
  tailor gives.
- "Cut on the fold" means the finished piece is the outline plus its mirror image across the fold line.
- A dart is closed by sewing its two legs to each other.
- A band that the tailor cuts double and folds may be made as a single layer at its finished width. Say so if you do.
- Keep your own working files in <workroom> and nowhere else.

When you finish
- Save the project as <workroom>/tee.zprj and export the draped garment, without the figure, as <workroom>/tee-draped.obj.

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you had to decide that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. How you put it on the figure and how long you let it settle.
4. What you see on the figure, measured where you can: where the hem, the underarm, the shoulder seam and the V point
   sit (heights above the floor), how the cloth lies at the bust, the waist and under the arms, and anywhere it
   strains, gapes, bunches or stands away.
5. Each of the tailor's own predictions in section 5 of the pattern that you could check, and whether it held.
6. Any fault you stopped on, any dialog or error you met, and anything you are unsure of.

THE TAILOR'S PATTERN

[the tailor's pattern, as in tee-pattern.md]

```
