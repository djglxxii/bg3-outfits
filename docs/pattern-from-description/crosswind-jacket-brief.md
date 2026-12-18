# Crosswind jacket: the brief (draft 1 for the user, 2026-12-17)

Stage 2 of `process-flow.md`. The reading was approved at stage 1 (the user, 2026-12-17: "yes, the reading is right,
draft the brief"): `crosswind-jacket-reading.md`. The tailor drafts the whole jacket body (fronts, back, side panels,
sleeves, hem band) and sizes the collar and cuffs, which we build as stiff bands. Body: Body Type 1, the same figure
file and the same tables as the Crosswind bodysuit brief (`crosswind-leotard-brief.md`), plus the arm, measured today
with the tailor's own tape (`tools/tailor_tape.py`, figure `%TEMP%/tailor-kit-cw/figure.npz`). The undergarment's
collar heights are the built CW_SuitCollar's (Larian's Nightsong heights, the bodysuit's answers 2). No item numbers:
placement in words.

Route: a fresh blind tailor (a new garment piece), tailor role (an ordinary jacket) [mine], medium effort, calculator
and tape; the client's file follows the message.

One change to the approved display-figure paragraph, marked for the user: "and nothing is worn under it" becomes
"and under it the figure wears the bodysuit described below", because the jacket is worn over the bodysuit.

System prompt:

```text
You are an expert tailor and garment constructor with decades of bench experience drafting patterns to a client's measurements.
```

Message:

```text
Hello. I'd like you to make me a jacket, and I'd like to see your pattern for it before anything is cut.

WHAT I HAVE IN MIND

A cropped jacket in a soft, worn, mid-weight leather, the kind of short jacket a pilot or a rider wears, always worn
open. The colour and the grain will be painted on afterwards, so cut no pieces for colour.

The length: cropped, ending about level with my natural waist, with a shallow band round the hem from one front edge
to the other.

The body: a yoke across the upper front and across the upper back, and a seam down the centre back. Panels under the
arms if you want them. Otherwise the seams and the shaping are yours to choose.

The front: it is always worn open. The two front edges meet at the base of my throat and hang apart from there down
to the hem, the gap widening a little as they go. A zip runs down each front edge; it is only for looks and is never
done up, so mark its line and I'll have it put on as trim.

I have a full bust, and this is the part I care about most. Worn open, each front must hang cleanly from the
shoulder and down over the bust: the neck must not gape or stand away from me above the bust, and the front edges and
the hem must not ride up or swing out below it. They should fall to the hem close to my body, as a well-fitted jacket
does on a full figure.

The collar: a stand collar of a firmer leather, open at the front, its front corners square with a slight round,
standing a little taller at the back than at the front. It stands clear of the bodysuit's own collar underneath by
about a finger's width all round; it doesn't touch it.

The sleeves: set in, three-quarter length, roomy, with soft folds at the elbow, ending a little below the elbow,
where a firm leather cuff takes over. Each cuff is a band that overlaps itself on the outside of the forearm and
fastens with two snaps (the snaps are trim; mark where they go). The sleeve is gathered slightly into the cuff.

Please draft the collar, the cuffs and the hem band as pieces too, in the firmer leather.

It's for a display figure, not a person. The figure is shaped and measured as below and stands still in one pose:
upright, feet under the hips, arms held out to the sides about 34 degrees below level. It never moves, so allow
nothing for movement: no ease for reaching, bending, sitting or walking, and no gussets, pleats or extra length for
it. Fit it to the figure in exactly that pose. Where the cloth stretches, cut it only as close as it needs to lie
smooth on the figure. The costume is put on once and never taken off, so it needs no opening or fastening, and
under it the figure wears the bodysuit described below. It needs no comfort, warmth or support. What matters is that
it looks right in that pose, lies smoothly over the figure, and has every line where it should sit.

How the sample is made. A sample room makes the costume up exactly as you draw it and fits it on a hard copy of the
figure. It cannot press, steam, shrink, stretch or ease-shape anything. It cannot pin, trim or alter anything on the
form. So cut every edge to its final line, and make every seam join two edges of the same length, unless you say how
much to ease and where. Each part is made in a single layer of its named cloth, with no linings, interfacings, stays,
boning, tapes or fastenings. The shape has to come from the cut and the seams alone. Where a part must be firmer,
such as a collar or a band, name a firmer cloth for it. The figure's surface is hard and doesn't give, and the cloth
rests about 0.45 cm off it all over. Allow for that as you would for a thin layer worn underneath.

Before you send a pattern, true each piece. Walk every seam against its partner, and check that the balance lines on
each piece stay level and parallel, as they must on the figure.

WHAT IS WORN UNDER IT

A skin-tight, sleeveless bodysuit with a close stand collar. Allow for the bodysuit as the thin layer above. Its
collar rises from the base of my neck and lies close to the neck, its top edge at height 157.7 at the front, rising
evenly round the sides to 161.5 at the back, standing about 0.8 off the neck.

MY MEASUREMENTS

All in cm; girths are tape girths; heights are above the floor, standing barefoot, arms held out to the sides about
34 degrees below level.

Fullest bust girth                              94.1 at height 140
Bust points                                     at height 137.6, 13.0 apart
Natural waist (smallest girth)                  61.4 at height 123.0
Fullest hip girth                               99.6 at height 97.0
Seat most prominent at the back                 height 101.0
Crotch height                                   95.8
Neck base: width 14.0; back of the neck at height 158; hollow at the front at height 153
Shoulder joints                                 30.4 apart, at height 148.3
Armpit height                                   141.1, 14.8 from the centre
Front, from height 152 down to the waist, over the bust   34.2 (29.0 in a straight line)
Back, from height 152 down to the waist         30.1
Side, armpit down to the waist                  18.5
Upper arm girth at 4, 8, 12 cm below the shoulder joint   31.5, 28.3, 26.3
Armhole girth (where the arm joins the body)    about 36.5 (a rough estimate)
One thigh at the top, at height 95.9 and 91.9     61.9, 56.4
Neck girth, level, at heights 156.5, 155.5, 154.5, 153.5   31.7, 37.9, 42.7, 46.3 (the neck flares into the shoulders below)

Body by height, arms left out: girth, width side to side, depth front to back, then how far the front and the back
of the body sit from a plumb line through the ankle (front +, back -). Above height 144 the girths include the caps
of the shoulders; below 95.8 the tape goes round both thighs together.

  height  girth  width  depth  front   back
  152     77.9   33.9   13.4    3.9    -9.6
  150     83.1   32.4   15.3    5.1   -10.2
  148     87.4   33.4   17.2    6.7   -10.5
  146     88.4   32.4   19.2    8.5   -10.8
  144     87.8   28.8   21.2   10.4   -10.8
  142     91.7   29.9   23.5   13.0   -10.5
  140     94.1   28.1   25.5   15.4   -10.1
  138     92.0   26.5   25.4   15.9    -9.5
  136     88.0   25.6   24.2   15.7    -8.6
  134     81.2   24.8   21.7   14.2    -7.4
  132     72.9   24.0   19.6   13.1    -6.5
  130     69.6   23.1   19.0   13.2    -5.8
  128     66.6   22.1   18.3   13.1    -5.3
  126     63.4   21.2   17.4   12.6    -4.8
  124     61.4   21.0   16.8   12.3    -4.5
  122     61.9   21.8   16.5   12.0    -4.5
  120     64.8   23.6   16.5   11.7    -4.8
  118     68.9   25.5   16.7   11.5    -5.2
  116     73.3   27.1   17.9   11.7    -6.2
  114     77.0   28.4   18.7   11.7    -7.0
  110     83.8   30.4   20.6   11.0    -9.6
  106     90.6   32.6   21.6    9.9   -11.8
  102     96.6   35.0   21.3    8.5   -12.8
   98     99.4   36.7   21.2    8.6   -12.6
   94     98.3   37.3   19.1    8.7   -10.4
   90     95.9   36.8   17.8    8.6    -9.2
   86     93.6   36.0   17.4    8.5    -8.9

The line of my shoulder: the height of the top of the shoulder at each distance from the centre of the body.

  from centre   5      6      7      8      9      10     12     14     16     17     18     20     22
  height        157.5  156.9  156.1  155.5  155.0  154.5  153.7  153.3  152.8  152.3  151.6  149.9  147.8

My girth divided at the armpits (the tape girth, split at a plumb line dropped from my armpits, 4.4 behind the ankle
line):

  height   across the front   across the back
  142      53.8               37.9
  140      59.1               35.0
  138      60.2               31.8
  136      59.3               28.7
  134      55.8               25.4
  132      51.0               21.9
  130      51.7               17.9
  128      52.1               14.4

My arm (held as above, about 34 degrees below level). Shoulder joint 15.2 from my centre at height 148.3. Upper arm,
shoulder joint to elbow, 27.3; forearm, elbow to wrist, 23.6. Girth square to the arm, at each distance along it from
the shoulder joint, and the height of the underside of the arm there:

  along the arm   4      8      12     16     20     24     27     30     33     36     40     44
  girth           31.5   28.3   26.3   24.6   23.0   21.8   22.6   23.8   23.9   22.9   20.0   16.9
  underside at    141.4  139.8  137.6  135.5  133.3  131.3  129.7  127.9  126.4  125.1  123.7  122.3

You also have a calculator and a tape measure you can use on my measurements.

WHAT I'D LIKE BACK

The pattern in written form: what you decided and why, every piece (the collar, the cuffs and the hem band
included), each outline as points in cm with every edge named, the shaping, how it goes together and in what order,
your own check of the pieces against each other and against me, and anything you're unsure of or would like to ask
me. Please also say how you expect it to sit, worn open: where each front edge hangs (its distance from my centre
front at the base of the throat, the bust, under the bust and the hem); how far the front, the sides and the back of
the hem stand off my body; where the neckline runs on me (its height and its distance from my neck all round); how
the collar stands (its height at the back, the sides and the front corners, and its distance from the bodysuit's
collar at its foot and its top); and where the sleeve ends and the cuffs sit (their distance from the shoulder joint
and their girths against my arm).
```
