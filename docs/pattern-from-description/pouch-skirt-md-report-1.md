# Pocket skirt: the machinist's report, run 1

Returned 2026-12-15 by the blind machinist after `pouch-skirt-md-job-1.md`. 9.5 minutes, 48 tool calls. Recorded as given. Its files are kept in `reference/game/pattern-from-description/pocketskirt-run1/` (ignored).

---

I made up and draped the skirt, but it does not sit as the pattern says, so I'm reporting a fault. The band rides about 2 cm high at the back and sides. The skirt hangs off the hips, stands well off the front and back, and the hem comes out 2.8 cm higher at the back than at the front. I made no adjustments on the figure. The garment is complete, saved as `pocketskirt1.zprj`, and exported in metres as `pocketskirt1-draped.obj` (five pieces, no figure).

## 1. What I built
All pieces are as drafted. The cloth is `V2_Leather_Full_Grain.zfab`, coloured orange (RGB 1.0, 0.45, 0.0), with the mesh at 8 mm on every piece.

| Piece | Lines as built (cm) |
|---|---|
| Skirt front | side 24.33 / top 38.11 / side 24.33 / hem 58.48 |
| Skirt back | side 24.34 / top, left half 21.10 / top, right half 21.10 / side 24.34 / hem 65.50 |
| Band front | top 36.24 / side 4.20 / bottom 38.14 / side 4.20 |
| Band back, wearer's right | top 18.19 / side 4.20 / bottom 21.04 / centre back 4.20 |
| Band back, wearer's left | mirror of the right half, same lengths |

Things I decided that the pattern did not say:
- **Match point:** I put a corner on the skirt back's top at centre back (0, 24.60), on the drafted curve. That splits the 42.2 top into two lines of 21.10, one for each band back half, since only whole lines can be sewn.
- **Band back halves:** the drafted half (centre back at x = 0, side at +x) is the wearer's right. The left is its mirror with the point order reversed. The band is single layer at 4.2 cm, as drafted.
- **Band back arcs:** I built them only through the three given points. They came out 0.4 mm shorter than the true arcs (18.23 / 21.08).
- **Skirt front top:** it is not concentric with the hem (it is about 1.4 mm off a circle), so it isn't a true cone section. I built it through the given points as drafted.
- **Leather thickness:** the program has no setting for it. The leather file is 0.5 mm and 300 g/m² by its own information, not the 1.1 mm you asked for.

## 2. Seams (side A / side B, cm)
All are whole lines, joined top to top or centre to centre, and none came out turned. I checked each one against `list_sewings`, and in the draped export every pair of corners closes with no gap.

| Seam | Side A | Side B |
|---|---|---|
| Band side, wearer's left (front / back L) | 4.197 | 4.203 |
| Band side, wearer's right (front / back R) | 4.197 | 4.203 |
| Band centre back (back R / back L) | 4.200 | 4.200 |
| Skirt side, wearer's left | 24.333 | 24.335 |
| Skirt side, wearer's right | 24.333 | 24.335 |
| Skirt front top to band front bottom | 38.109 | 38.141 |
| Skirt back top, left half to band back L | 21.101 | 21.038 |
| Skirt back top, right half to band back R | 21.101 | 21.038 |

## 3. Putting it on and settling
I imported the figure with `ImportOBJ`; its girths match your table exactly from 117 down to 97. Placements, all Curved at orientation 180:
- **Skirt front:** point 98 at (50, 99, 50). It started with the centre-front hem at 89.9, the side hems at 96.0 and the top at 113.6.
- **Skirt back:** point 95 at (0, 99, 50). It started with the centre-back hem at 89.4 and the side hems at 97.1.
- **Band front:** point 62 at (50, 32, 30). The top started at 117.3 at centre front.
- **Band back halves:** point 45, at (88, 35, 30) for the right and (12, 35, 30) for the left. The top started at 117.0 at centre back.

Before simulating, nothing was inside the figure, every piece was on its correct side and facing out, and no band was upside down. I set the figure's friction to 0.6 and ran on CPU for 6,000 steps.

It did **not** meet the stop rule. The best run had 99% of points moving under 0.14 mm. Then the front slipped about 2 mm between 5,400 and 6,000 steps (the band's centre-front top went from 117.3 to 117.1 and the centre-front hem from 89.9 to 89.7). The back and sides were still to within 1 mm.

## 4. What it does on the figure
Touching reads about 0.5 cm here because of the figure's 3 mm collision skin.

**Heights (cm):**

| | Centre front | Sides | Centre back |
|---|---|---|---|
| Band top | 117.1 | 118.9 | 119.0 |
| Band bottom | 112.9 | 115.0 | 115.4 |
| Hem | 89.7 | 91.6 / 91.7 | 92.5 |

The back of the garment rose from where I placed it: the band by 2 cm and the back hem by 3 cm. The sides dropped 4 cm and caught on the hips.

**Air between skirt and figure (cm):**

| Height | Front | Sides | Back |
|---|---|---|---|
| 113 | 0.96 | 0.57 / 0.53 | 3.00 |
| 100 | 6.37 | 0.79 / 0.81 | 2.77 |
| Hem | 8.6 (at 89.7) | 2.45 (at 91.7) | 8.8 (at 92.5) |

- **Sides:** the skirt rests on the hips the whole way from 117 down to 100.
- **Back:** the band stands about 3 cm off the back, and the skirt never touches the seat (1.6–2.8 cm off between 100 and 106).
- **Front:** it touches the stomach only at 113–117, then stands out 3.7 cm at 106 and about 6 cm at 100–102.
- **Strain:** within ±1% everywhere, up to about +2% across the top of the skirt front. It doesn't strain, gape or buckle; it rests on the hips and stomach.
- **Hem shape:** at the hem the skirt is about 42 cm wide by 35.5 cm deep, close to round, where the figure is oval.

## 5. Against the table and "how it is expected to sit"

| Height | Expected skirt girth | Measured girth | Minus 2.8 skin | Expected air | Measured air | Held? |
|---|---|---|---|---|---|---|
| 117 | 72.4 | 76.3 | 73.5 | 0.21 | 1.14 | No: band is 2 cm high at back and sides |
| 113 | 80.5 | 84.3 | 81.5 | 0.30 | 1.24 | No: band seam is at 115.0–115.4 at sides and back |
| 110 | 86.2 | 89.8 | 87.0 | 0.38 | 1.31 | Girth yes; air spread wrong |
| 106 | 93.7 | 97.3 | 94.5 | 0.50 | 1.60 | Girth yes; air spread wrong |
| 102 | 101.3 | 104.7 | 101.9 | 0.75 | 2.06 | Girth yes; air spread wrong |
| 100 | 105.1 | 108.4 | 105.6 | 1.05 | 2.43 | Girth yes; air spread wrong |
| 97 | 110.8 | 113.9 | 111.1 | 1.78 | 3.44 | Girth yes; air spread wrong |
| 94 | 116.4 | 119.2 | 116.4 | 2.89 | 4.92 | Girth yes; air spread wrong |
| 90 | 124.0 | — | — | 4.47 | — | No: the hem reaches 90 only across the front |

After allowing for the skin, the girths are within about 1 cm of yours. What's wrong is where the cloth sits, not how much of it there is.

- Band level, top at 117 and lower edge at 113: **held at the front only.**
- Hem level at 90: **no.** It runs from 89.7 at centre front to 92.6 at the back.
- Touches the front of the stomach: **yes,** at 113–117.
- Touches the top of the seat: **no.**
- Hangs clear from about 100 down: **front and back yes; sides no.** The sides still touch at 100 and are only about 1.2 cm off at 97.
- Hem 4–6 cm off at front and back: **no,** 8.4–8.8. Hem 3–4 cm off at the sides: **no,** 2.45.

## 6. Faults and uncertainties
- **Fault:** the garment does not sit as the pattern says (items 4 and 5), and it did not meet the stop rule by 6,000 steps.
- **Cause unknown.** It could be the pattern, or the bench: the leather file is thinner and probably stiffer than your 1.1 mm leather, and the 3 mm skin and 0.6 friction may be holding the sides on the hips. Under the workroom rule I didn't try another friction setting or cloth to find out.
- No dialogs or program errors.

## 7. Bench notes
- `V2_Leather_Full_Grain.zfab` has no texture pictures: `ExportOBJ` writes only the `.obj` and `.mtl`. Texture scale confirmed at 1.000 (skirt front texture height 282.9 mm against 282.9 drafted).
- `fabric_api.DeleteFabric(i)` removes an extra loaded fabric and returns True. `GetFabricInfo(i)` gives only roll width and colour chips, no physical data. The `.zfab` is a zip holding a binary `.fab`.
- Skirt on point 98/95 at Y = 99, offset 50: the hem starts at 89.4–89.9 at centre, but the side hems start 6–7 cm higher because the piece curves upward at the sides in 2D.
- Band halves on point 45: X = 12 puts the piece at the wearer's left, X = 88 at the wearer's right. A curved half's side end starts higher by its arc's rise (about 6 cm here). Y = 35 put the centre-back top at 117.0; on point 62, Y = 32 put the centre-front top at 117.3.
- `create_checkpoint` becomes the active project path; `save_project` sets it back.
- In exports, sewn corners from both pieces sit on the same point (gap 0.0), so `locate` can check seam closure directly.
- Speed: about 8,100 garment points simulate 400 steps in about 3.8 s on CPU.
- A run that looks settled can slip: 99% of points went from under 0.14 mm to 1.57 mm in one 400-step run, late in the settle. Track named point heights as well as movement.
- For air in a given direction, cast rays from the centre of the figure's convex hull at that height. The table's "air" equals (skirt girth − figure girth) / 2π.

Everything is in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/534681699194/scratchpad/workroom/`:
- `pocketskirt1.zprj`
- `pocketskirt1-draped.obj` (with its `.mtl`)
- `pattern_cm.json` and `seam_list.json` (the outlines and seam list I built from)
- `tools.py`, `settle.py`, `measure.py` (measuring and settling scripts)