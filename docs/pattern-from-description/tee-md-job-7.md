# Tee: the level-hem correction, job given to the blind Marvelous Designer agent

Sent 2026-12-13 after the user approved the draft. Workshop notes version 6 (kinetic friction 0.6).
Same route and role; Marvelous Designer cleared first; a fresh workroom with the fitting figure and `bench_kit.py`.

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the tailor's pattern below, exactly as drafted, and put it on the fitting figure. The pattern comes as two sheets. The second sheet replaces the front and the back of the first, and changes one sewing step; the sleeves, the neckband and the sleeve bands are made from the first sheet.

The cloth is a soft cotton jersey with a little elastane: a light, stretchy T-shirt knit that recovers when stretched. The bands are the same jersey in a contrasting colour.

The rule of this workroom: you do not alter the garment to make it fit. Make every piece to the tailor's points, sew what the tailor says is sewn, put it on the figure and let it settle. If a piece cannot be made as drafted, a seam cannot be sewn as written, or the garment does not go on or does not sit as the tailor says it should, stop there and report the fault exactly: which piece, which edge, what you measured. The fault goes back to the tailor. Do not correct it yourself.

The program is open on an empty project. Save the project as <workroom>/tee7.zprj and export the draped garment, without the figure, in metres, as <workroom>/tee7-draped.obj.

[the workshop notes, version 6, as in md-workshop-notes.md]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you had to decide that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. The cloth you used and the mesh fineness.
4. How you put it on the figure and how long you let it settle.
5. What you see on the figure, measured where you can: every point the tailor lists under "Expected heights above the floor", how the cloth lies at the bust, under the bust, at the waist, over the shoulder and under the arms, and anywhere it strains, gapes, bunches, ripples or stands away.
6. Each of the tailor's predictions that you could check, and whether it held.
7. Any fault you stopped on, any dialog or error you met, and anything you are unsure of.
8. Your bench notes, as the workshop notes ask.

THE TAILOR'S PATTERN, FIRST SHEET

==== start of the first sheet ====
[the third draft, as in tee-pattern-6.md]
==== end of the first sheet ====

THE TAILOR'S PATTERN, SECOND SHEET: THE CORRECTED FRONT AND BACK

==== start of the second sheet ====
[the corrected front and back, as in tee-pattern-7.md]
==== end of the second sheet ====
```
