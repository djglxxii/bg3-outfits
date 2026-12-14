# Tee: the request given to the tailor

Sent 2026-12-13 to a blind tailor: a separate headless `claude -p` run from an empty folder outside the
repository, with no tools, no settings and no connected servers, Opus 5.5 at `high` effort. This is everything
it was given.

System prompt:

```text
You are an expert tailor and garment constructor with decades of bench experience drafting patterns to a client's measurements.
```

Message:

```text
Hello. I'd like you to make me a T-shirt, and I'd like to see your pattern for it before anything is cut.

What I have in mind is a close-fitting, short-sleeved V-neck tee in a soft cotton jersey. I'd like it to follow my figure rather than hang loose. A V-neck at the front, finished with a wide band in a contrasting colour, and round and close at the back of the neck. Short sleeves that end high on the upper arm, each finished with a band in the same contrasting colour. I'd like the hem to reach my high hip, a little below my natural waist.

Everything else I leave to you: you're the expert. Cut it the way you think is best for my figure.

My measurements have already been taken, so here they are. All in cm; girths are tape girths; heights are above the floor, standing barefoot. They were taken with my arms held out to the sides, about 34 degrees below level.

Fullest bust girth                              94.1 at height 140
Bust points                                     at height 137.6, 13.0 apart
Natural waist (smallest girth)                  61.4 at height 123.0
Neck base: width 14.0; back of the neck at height 158; hollow at the front at height 153; girth about 39 (an estimate)
Shoulder joints                                 30.4 apart, at height 148.3
Shoulder tips                                   about 35 apart (an estimate)
Top of the shoulder                             at height 152 to 154 along its length
Armpit height                                   141
Front, from height 152 down to the waist, over the bust   34.2 (29.0 in a straight line)
Back, from height 152 down to the waist         30.1
Side, armpit down to the waist                  18.5
Side, waist down to height 112                  11.8
Upper arm girth at 4, 8, 12, 16 cm below the shoulder joint   31.5, 28.3, 26.3, 24.6
Shoulder joint to elbow                         27.3
Armhole girth (where the arm joins the body)    about 36.5 (a rough estimate)

Body by height, arms left out: girth, width side to side, depth front to back, then how far the front and the back of the body sit from a plumb line through the ankle (front +, back -). Above height 144 the girths include the caps of the shoulders.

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
  112     80.2   29.5   19.8   11.5    -8.3

Please give me the pattern in writing, so it could be handed to a cutter who has never met me:
1. What you decided and why, in a line each.
2. Every piece, with its name, how many to cut, and what it does.
3. Each piece's outline as a list of points (x, y) in cm, at finished size with no seam allowance, with the edges named, and which edges are straight and which are curved.
4. How it goes together, in the order you would sew it.
5. Your own check: the lengths of the edges that are sewn to each other, and the finished girth at the bust, the waist and the hem, set against my measurements.
6. Anything you're unsure of or would want to ask me.
```
