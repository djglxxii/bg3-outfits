# Skirt: the brief given to the tailor

Sent 2026-12-13 to a blind tailor: a separate headless `claude -p` run from an empty folder outside the
repository, with no tools, no settings and no connected servers, Opus 5.5 at `high` effort. This is everything
it was given.

System prompt:

```text
You are an expert tailor and garment constructor with decades of bench experience drafting patterns to a client's measurements.
```

Message:

```text
Hello. I'd like you to make me a skirt, and I'd like to see your pattern for it before anything is cut.

What I have in mind is a pleated mini skirt in firm, smooth orange leather. I'd like it to sit on the high hip, a little below my natural waist, on a straight waistband, with pressed pleats all the way round from the waistband to the hem. It should flare gently and stand slightly away from the body, not cling. I'd like the hem level, ending at the top of the thigh, just below the seat.

Everything else I leave to you: you're the expert. Cut it the way you think is best for my figure.

My measurements have already been taken, so here they are. All in cm; girths are tape girths; heights are above the floor, standing barefoot.

Natural waist (smallest girth)          61.4 at height 123.0
Fullest hip girth                       99.6 at height 97.0
Seat most prominent at the back         height 101.0
Crotch height                           95.9
Waist down to the fullest hip: straight 26.0, along centre back 27.7, along centre front 26.3, along the side 27.2
One thigh at heights 86, 88, 90, 92, 94: 52.9, 54.2, 55.4, 56.4, 57.9
Knee joint height                       57.0

Body by height: girth, width side to side, depth front to back, then how far the front, the back and the side of the body sit from a plumb line through the ankle (front +, back -; side is the half width).

  height  girth  width  depth  front   back   side
  124     61.4   21.0   16.8   12.3    -4.5   10.5
  122     61.9   21.8   16.5   12.0    -4.5   10.9
  120     64.8   23.6   16.5   11.7    -4.8   11.8
  118     68.9   25.5   16.7   11.5    -5.2   12.8
  116     73.3   27.1   17.9   11.7    -6.2   13.6
  114     77.0   28.4   18.7   11.7    -7.0   14.2
  112     80.2   29.5   19.8   11.5    -8.3   14.8
  110     83.8   30.4   20.6   11.0    -9.6   15.2
  108     87.2   31.4   21.3   10.5   -10.8   15.7
  106     90.6   32.6   21.6    9.9   -11.8   16.3
  104     93.9   33.9   21.6    9.2   -12.4   17.0
  102     96.6   35.0   21.3    8.5   -12.8   17.5
  100     98.5   36.0   21.5    8.6   -12.9   18.0
   98     99.4   36.7   21.2    8.6   -12.6   18.4
   96     99.5   37.1   20.5    8.6   -11.9   18.6
   94     98.3   37.3   19.1    8.7   -10.4   18.7
   92     97.1   37.1   18.0    8.7    -9.4   18.6
   90     95.9   36.8   17.8    8.6    -9.2   18.4
   88     94.6   36.4   17.6    8.6    -9.0   18.2
   86     93.6   36.0   17.4    8.5    -8.9   18.0

Below the crotch the tape goes round both thighs together.

Please give me the pattern in writing, so it could be handed to a cutter who has never met me:
1. What you decided and why, in a line each.
2. Every piece, with its name, how many to cut, and what it does.
3. Each piece's outline as a list of points (x, y) in cm, at finished size with no seam allowance, with the edges named and every pleat fold line marked, and which way each folds.
4. How it goes together, in the order you would sew it.
5. Your own check: the lengths of the edges that are sewn to each other, and the finished girth at the waistband, the hip and the hem with the pleats folded, set against my measurements.
6. Anything you're unsure of or would want to ask me.
```
