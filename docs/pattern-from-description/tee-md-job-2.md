# Tee: the second job given to the blind Marvelous Designer agent

Sent 2026-12-13 after the user approved the draft. Same route and role as the first job; Marvelous Designer cleared
to an empty project first; a fresh workroom holding only the fitting figure and `bench_kit.py`.

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the tailor's pattern below, exactly as drafted, and put it on the fitting figure.

The cloth is a soft cotton jersey with a little elastane: a light, stretchy T-shirt knit that recovers when stretched. The bands are the same jersey in a contrasting colour.

The rule of this workroom: you do not alter the garment to make it fit. Make every piece to the tailor's points, sew what the tailor says is sewn, put it on the figure and let it settle. If a piece cannot be made as drafted, a seam cannot be sewn as written, or the garment does not go on or does not sit as the tailor says it should, stop there and report the fault exactly: which piece, which edge, what you measured. The fault goes back to the tailor. Do not correct it yourself.

The pattern comes in two parts. The first is the whole pattern. The second is a later sheet from the tailor that replaces the sleeve, piece C, and nothing else: use the second sheet's sleeve, and ignore the first sheet's sleeve and the rows about it in the first sheet's check.

The program is open on an empty project. Save the project as <workroom>/tee2.zprj and export the draped garment, without the figure, in metres, as <workroom>/tee2-draped.obj.

[the workshop notes, version 2, as in md-workshop-notes.md]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you had to decide that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. How you put it on the figure and how long you let it settle.
4. What you see on the figure, measured where you can: where the hem, the underarm, the shoulder seam (both ends) and the V point sit, how the cloth lies at the bust, the waist, over the shoulder and under the arms, and anywhere it strains, gapes, bunches or stands away.
5. Each of the tailor's own predictions ("Where it should sit", and the sleeve sheet's section 4) that you could check, and whether it held.
6. Any fault you stopped on, any dialog or error you met, and anything you are unsure of.
7. Your bench notes, as the workshop notes ask.

THE TAILOR'S PATTERN, FIRST SHEET

==== start of the first sheet ====
[the corrected pattern, as in tee-pattern-2.md]
==== end of the first sheet ====

THE TAILOR'S PATTERN, SECOND SHEET: THE SLEEVE

==== start of the second sheet ====
[the sleeve sheet, as in tee-sleeve-3.md]
==== end of the second sheet ====
```
