# Garment review: Harlequin Suit, Body Type 2 — shirt, standing collar, cravat, waistcoat, buttons (stage 3, build top-r5)

Workbench `reference/game/workbench/harlequin-m.blend`, built by `tools/create_harlequin_m_shirt.py` (shirt, collar,
waistcoat, buttons) then `tools/create_harlequin_m_cravat.py` (2026-12-08), over the trousers
(`tools/create_harlequin_m_trousers.py`). It moves into the suit's project `review/audit.md` when that project is
created. Renders: `projects/harlequin/review/bt2/top-r5/review` (clay, pieces, close-ups, cut-aways, alone) and
`top-r5/poses` (human idle, elf idle, human sprint). Measurements: `stage3-shirt.json`, `stage3-cravat.json`,
`top-r5/audit-poses-{HUM_M,ELF_M}.json` (the whole suit item: top and trousers together), `top-r5/log-check.txt`; earlier builds in `top-r2/`, `top-r4/`.

## Design

- **Which part of the costume:** the top half of the camp clothes item "Harlequin Suit" (and of "Harlequin Suit and
  Greatcoat"): the costume's main garments with the trousers. The greatcoat comes later.
- **Could it exist:** a Regency gentleman's top: a shirt with a standing collar, a neckcloth wrapped round the collar
  and knotted at the throat, its tails hanging into the waistcoat's V; a single-breasted V-neck waistcoat, five
  buttons, two welt pockets, pointed fronts. Every piece has a job: the shirt and collar carry the cravat, the cravat
  closes the neck, the waistcoat holds the shirt flat over the torso and covers the trousers' top, the buttons close it.
- **Changed from the source (the user, 2026-12-08: "just do whatever you feel is easier"):** the source shows a high
  cravat under a turned collar. Larian's `Shirt_B` open spread collar left no room for a band under its fall (see the
  handbook, 2026-12-08), so its collar is replaced by a plain standing collar (`HQM_Collar`) and the cravat wraps over
  it: a period-correct way to wear a neckcloth.
- **Started from** Larian's `HUM_M_CLT_Shirt_B` (sleeves, cuffs, placket, with their weights); the torso laid in under
  the waistcoat, the tail tucked into the trousers. The waistcoat, collar and cravat are built here (no Body Type 2
  game waistcoat has a V neck and a pointed hem).
- **Reads as:** shirt, cravat and waistcoat (clay front and three-quarter).
- **Putting it on:** shirt on and buttoned (placket), tucked in; the cravat wrapped round the collar and knotted;
  the waistcoat on over it and buttoned.
- **Moving:** the cravat's tails hang from the knot; everything else is held by the body. Pose check on the human's and
  the elf's idle, walk, run and sprint, under Fit.

## Fit

- **Hangs or tight:** the shirt is fitted under the waistcoat (tape line + 3 mm) and hangs in the sleeves as Larian's;
  the waistcoat is fitted, on the tape line over the shirt (inner face 7.4 mm min, p10 9.7, median 17.5 mm off the
  tape line over the body), spanning the hollows; the collar stands 2 mm off the largest of 32 male necks; the cravat
  band wraps the collar 2 mm off it; the tails hang as taut spans from the knot over what stands out (placket,
  waistcoat edges), 1.5 mm off it.
- **Joints:** shoulders and elbows are Larian's sleeves (their creases kept). The waistcoat's armhole is a U 7 cm
  under the armpit (top-r4; was 5.5), under the shirt's underarm.
- **Rest:** no crossings in any piece or pair, trousers included. Cravat to the largest neck 3.2 mm min.
- **Poses** (`top-r5/audit-poses-*.json`, 33 per rig, the suit item; same as r4), most in one pose:
  - Shirt x waistcoat: 302 (human idle) / 347 (elf idle), 6 mm: the sleeve's inner side against the waistcoat's side as
    the arm comes down (arm against body). top-r2 had 621 / 665, with the shirt out through the armhole's edge in the
    sprint; none shows there now (`top-r4/poses`). Re-check in game.
  - Collar x cravat: 50-51 in one sprint frame, none in idle and walk.
  - Waistcoat x buttons: 55-74 in sprint, 3.4 mm: the buttons take the shirt's weights; give them the waistcoat's at
    the skinning stage.
  - Shirt x trousers, x waistband: the tucked tail, up to 5.9 mm in the run and sprint, under the waistcoat.
  - Own: shirt 385 (Larian's sleeve folds), waistcoat 21-31, cravat 45-127, collar 38-39, in sprint.
  - Body's own self-crossings in the same poses: up to 601 (human) / 221 (elf).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Shirt | fitted torso, hanging sleeves | shoulders; tucked into the trousers | under the waistcoat (pressed 1 mm under its inner face); inside the trousers' facing (the belt's grip) | Larian's two-sided shirt | hem tucked 85 mm under the belt line; cuffs and placket Larian's | neckline 159 front (a V), 165 side, 166 back |
| Standing collar | stands round the neck | sewn to the neckline | its base 1 mm above the shirt's edge, its outer face 2 mm inside it (the seam covered by the cravat); under the cravat | 3 mm, closed (stadium section) | rounded top and ends | its two ends at the front, 24° each side of centre, under the knot; 22 mm tall at the front, 34 mm at the back |
| Cravat band | wraps the collar | its own wrap and the knot | over the collar (2 mm), its lower edge over the collar's seam on the shirt | 6 mm folded roll, 20 mm tall all round | closed | both ends gathered into the knot |
| Cravat knot | tight round the band's ends | the band's ends tied | in front of the collar's ends and the shirt (2 mm); over the tails' tops | closed tube (superellipse) | rounded, pinched round the band | at the throat, centre 160.6 cm |
| Cravat tails (2) | hang | the knot | from under the knot over the shirt front, inside the waistcoat's V; his right over his left (2 mm) | 2 mm (two layers), cupped 1.5 mm | rolled hem (rounded lip) | cut on a slant (tops 2.2 mm under the knot): inner corners at 148.7 (his right) and 148.3 cm, the outer 8 mm lower (lowest 147.8), 5 cm above the V point |
| Waistcoat | fitted, spans hollows | shoulders; buttoned | over the shirt (1.2 mm); over the waistband, belt and buckle at the hem (1.5 mm); his left front laps 18 mm over his right | 2 mm, two layers | piped (rounded lip) on every edge | V point 142.3; pointed fronts 110.7, back 117.5 |
| Welts (2) | flat | stitched to the fronts | on the waistcoat | 1.5 mm | closed | 75 mm long, at 123.5 cm |
| Buttons (5) | rigid | sewn to his right front | on the right front, through the left front's buttonholes (painted) | 16 mm across, 4 mm domed | rounded | 119.2-139.8 cm |

**Garment check** (`top-r4/log-check.txt`): fail 5, all for later stages: LOD distance (the exporter), UV area and 2
folded UV triangles (no UVs yet), 9 weights not summing to 1 within the check's tolerance on the joined item (normalise at skinning), 6 zero-area
triangles in Larian's shirt cuff as it ships (dissolve at export). The shirt's weights were capped at 4 bones (154
vertices had 5-6, from the tuck's blend).

## Opening

Shirt: the placket (buttons painted); the collar is open at the front between its ends, closed by the cravat.
Cravat: untie the knot. Waistcoat: unbutton the five buttons; the fronts part down the V and the lap.

## Independent review

**Pass 1 (top-r2), garment-reviewer, 2026-12-08** (renders `top-r2/`, the source; no table or opinion). Found:
1. Cravat knot: a hollow barrel bead with the band through it like a cord toggle, not a tied knot.
2. Cravat tails: separate stiff flat strips cut square at the top, a small gap under the knot, joined to nothing; ends
   read as card. They should be the band's own ends coming out of the knot.
3. Cravat band: a round cord about a finger wide in front, a wide flat band at the back; should be one folded width.
4. Band's upper edge jagged at his right side.
5. Waistcoat: a square step notched into the neck edge at his left shoulder seam (also in the elf idle).
6. Shirt sleeve: a ring line round the upper arm and a line across the forearm near the elbow (Larian's sleeve).
7. Waistcoat armholes: the shirt pokes through in the sprint and from above in idle.
Could not judge: the shirt placket under the tails, buttonholes (painted), whether the band holds the collar's ends,
the cuff (framing), lining thickness. Reference differences: higher, fuller cravat; six buttons, deeper points.
Sound: the waistcoat's fit and the full sleeves; the tails hang; lengths and ease.

Status after showing the user (2026-12-08): the user picked option C for the cravat ("we can texture paint it to make
it look more realistic"): keep its shape, fix what the paint can't. Done in top-r3/r4:
- 1, 2 (knot, tails): kept as modelled; the tails now start 2.2 mm under the knot (was 3 mm, a visible gap); the
  knot's folds and the tails' softness are to be painted.
- 3 (band width): one folded width, 20 mm, all round (was 16 mm in front, 26 at the back).
- 4 (jagged edge): gone with the even width (band_fit no longer falls back to shorter sections).
- 5 (shoulder step): rounding the armhole's top corner (a smooth min, kept), raising the panel's top and redrawing the
  back neckline (reverted in r5: it cut a square notch out of the upper back, pass 2) didn't remove the 1 cm step. Three tries: shown to the user, who picked "A": leave it, hide it in the
  texture (the greatcoat item covers it).
- 6 (sleeve lines): Larian's sleeve as it ships; judge on the textured build.
- 7 (armholes): cut deeper (ARMHOLE_DROP 55 to 70 mm) and the strap narrowed (ARM_X_TOP 165 to 150 mm). Shirt x
  waistcoat over all poses: human 16,859 to 6,196, elf 14,599 to 5,790; idle worst 621 to 302 (human), 665 to 347
  (elf). What is left is the sleeve's inner side against the waistcoat's side as the arm comes down (rest positions
  x 30-36 cm, on the arm): arm against body, as the body's own skin in the same poses. The sprint's armholes show no
  shirt through them (`top-r4/poses`).
- Also: the band's back edge lowered 3 mm more (ZC) to keep the collar's seam covered at the 20 mm width.

**Pass 2 (top-r4), garment-reviewer, 2026-12-08.** Found:
1. The cravat reads as a stock with a slide: a 2 cm band at the collar's base, a barrel knot. (The user's option C:
   kept, to be painted; the user has seen it.)
2. The waistcoat's shoulder strap by the neck: jagged steps (the step of pass 1; the user's "A": painted over).
3. A square notch in the waistcoat's back neckline, showing the shirt: made by r4's neckline change. Fixed in r5 (the
   original back U restored; `top-r5/review/clay-back.png`).
Could not judge: the shirt's opening (painted), the cuffs (framing), the collar's front under the knot, the tucked hem,
the waistcoat's back at the shoulder blades in the elf idle. Sound: the shirt and waistcoat read as meant, thickness
and closed edges, the button lap, the waistcoat stays put in the sprint, the tails hang, lengths.
