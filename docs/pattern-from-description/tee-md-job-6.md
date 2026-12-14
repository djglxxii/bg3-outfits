# Tee: the plain T-shirt's third draft, job given to the blind Marvelous Designer agent

Sent 2026-12-13 after the user approved the draft and the workshop notes changes (version 5).
Same route and role; Marvelous Designer cleared first; a fresh workroom with the fitting figure and `bench_kit.py`.

System prompt:

```text
You are a sample machinist and pattern cutter working in Marvelous Designer. Your job is to make up a tailor's pattern exactly as drafted and put it on the fitting figure, not to redesign it.
```

Message:

```text
Here is a job for the bench: make up the tailor's pattern below, exactly as drafted, and put it on the fitting figure.

The cloth is a soft cotton jersey with a little elastane: a light, stretchy T-shirt knit that recovers when stretched. The bands are the same jersey in a contrasting colour.

The rule of this workroom: you do not alter the garment to make it fit. Make every piece to the tailor's points, sew what the tailor says is sewn, put it on the figure and let it settle. If a piece cannot be made as drafted, a seam cannot be sewn as written, or the garment does not go on or does not sit as the tailor says it should, stop there and report the fault exactly: which piece, which edge, what you measured. The fault goes back to the tailor. Do not correct it yourself.

The program is open on an empty project. Save the project as <workroom>/tee6.zprj and export the draped garment, without the figure, in metres, as <workroom>/tee6-draped.obj.

[the workshop notes, version 5, as in md-workshop-notes.md]

What I need back, in writing:
1. What you built: each piece, its size as built, and anything you had to decide that the pattern did not say.
2. Every seam you sewed, with the length of each side as built.
3. The cloth you used and the mesh fineness.
4. How you put it on the figure and how long you let it settle.
5. What you see on the figure, measured where you can: every point the tailor lists under "Expected heights above the floor", how the cloth lies at the bust, under the bust, at the waist, over the shoulder and under the arms, and anywhere it strains, gapes, bunches, ripples or stands away.
6. Each of the tailor's predictions that you could check, and whether it held.
7. Any fault you stopped on, any dialog or error you met, and anything you are unsure of.
8. Your bench notes, as the workshop notes ask.

THE TAILOR'S PATTERN

==== start of the pattern ====
[the plain tee's third draft, as in tee-pattern-6.md]
==== end of the pattern ====
```
