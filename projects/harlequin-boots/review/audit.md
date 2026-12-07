# Garment review: Harlequin Heels and Stockings

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-boots --stamp`.

Build 1.0.0.15 (Publish Local, 2026-12-01), reviewed after the fact on 2026-12-06: the item passed in game ("The legs
look great") before the garment review existed, and the user asked for it to be run through. Nothing was changed for
this review. Not stamped: the faults below marked OPEN wait for the user's word (fix, or leave as passed in game).

Evidence: `construction-check.json`, `renders-1015/` (40 views, `tools/render_harlequin_garment_review.py`),
`audit-poses-HUM_F.json` and `audit-poses-ELF_F.json` (`tools/check_harlequin_boots_poses.py`, now with `rig=`), and
cross-sections cut on the workbench pieces (2026-12-06).

## Design

- What it is, in plain words: patent ankle boots on a low platform and a stiletto heel, with a buckled strap round
  the ankle and a short zip on the inner side, worn over opaque thigh-high stockings, each topped with a wide band.
- Its part of the costume: the bottom half, the camp shoes: the footwear and the stockings fitted inside it. The
  Motley's garters come down to the stocking tops.
- Could it be cut and sewn; what each piece is made of: the upper is patent leather lasted to a moulded sole with a
  platform and heel; the strap is leather, the buckle metal, the zip set in the inner side; the stockings are an
  opaque knit with a wide welt. The strap cannot be opened as built (fault 2).
- Would a garment designer do it this way; what each piece is for: the zip lets the foot into a close ankle boot; the
  strap closes the collar round the ankle; the welt holds the stocking up, with the garters.
- When she moves, what keeps each resting or lapped piece in place: the boot is rigid on the foot (ankle and toe
  bones), its collar on the shin; the stocking keeps the leg's weights (reshaped knee and calf: Knee 0.8, Ankle 0.2
  in the boot). The game hides the feet, shins and knees under this item. In the game's loops, human and elf (most new
  crossing pairs per loop): the stocking against the thigh above it, walk 316/359, run 569/553, sprint 721/657; the
  stocking's own folds behind the knee, walk 130/140, run 229/243, sprint 398/355; idle 0 on both. No crossings
  between the feet, none of the bare feet. The elf's loops show nothing the human's do not. Soles against the floor,
  standing frames: idle -15.6 to +0.3 mm (elf -9.3 to -0.4). Passed in game on all five races (2026-12-01).

## Fit

- Which pieces hang and which are skin tight: the stockings are skin tight; the boots are rigid, close on the foot
  and ankle.
- Where each hanging piece leaves the body and what it bridges: nothing hangs.
- What each skin-tight piece shows of the form under it: the stocking is a tube over the leg, 3.2 mm off the skin at
  the median (p95 5.8), following the thigh, knee and calf. Its top does not grip: the welt's rim stands 1.6 to 6.5 mm
  off the thigh (median 3.6; front 4.2, outside 3.8, back 1.8, inside 2.8), open, so it reads as a stiff flared cuff
  with a gap you can look down into (fault 1).
- Ease, length and where the edges fall: stocking top at z 0.849, level; the welt 42 mm tall, 0.8 mm proud of the
  leg below it. Boot collar at z 0.247-0.259, the strap at 0.220-0.237, the heel 100 mm. The collar stands 2.0-3.4 mm
  off the stocking all round, as a boot does.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Upper (HQ_BootUpper) | rigid | lasted to the sole (its lower edge 0.35 mm from the sole all round, 650 mm) | over the stocking's foot and ankle; under the strap and the zip | one layer over the hidden foot; at the collar turned in 9 mm, 1.5 mm thick | collar turned (its raw end inside, against the stocking); lower edge in the sole | the collar |
| Sole, platform, heel (HQ_BootSole) | rigid | the upper | under the upper | closed solids (no raw edges) | - | the stiletto's tip |
| Ankle strap (HQ_BootStrap) | rigid | nothing but its own closed ring: no carrier holds it to the shaft | over the upper (its two edges 0.24 mm from it); over the zip | an arch on the upper, 12 mm wide, no underside (it lies on the upper everywhere, so none shows) | closed on the upper | nowhere: an endless ring with no tail, tip or keeper (fault 2) |
| Buckle (HQ_BootBuckle) | rigid | laid on the strap | over the strap | closed frame, 1.5 mm | - | no prong; the strap passes behind both windows (fault 2) |
| Zip (HQ_BootZip) | rigid | on the upper (0.3 mm), inner side, z 0.096-0.223, the pull tab at the collar | over the upper; under the strap | a raised strip on the upper, not set into a slit (fault 3) | closed on the upper | a step above the sole; the pull tab |
| Stocking (HQ_Stocking) | tight | its own stretch; the welt; the Motley's garters | under the boot's collar (2-3 mm inside it) and running 57 mm down inside the boot to z 0.190 | one layer, no inner face; the leg under it is hidden below the knee, the thigh's skin is under it above | top: a bevel 1 mm deep, then a raw rim standing off the thigh (fault 1); bottom: inside the boot | inside the boot |

Construction check (`construction-check.json`), 7 warnings, each answered:
- HQ_BootUpper thin (6% back layer) and 2 open loops at the collar: the upper covers a hidden foot, and the open loops
  are the inner ends of the turned collar. Right as it is.
- HQ_BootSole thin (10%): a closed solid, 6-30 mm through; the check looks 8 mm behind a face. Right as it is.
- HQ_BootStrap and HQ_BootZip thin (0%, 3%): arches closed on the upper. Right as built; see faults 2 and 3 for what
  they lack.
- HQ_Stocking thin (0%) and 4 open loops: the lower two are inside the boots. The upper two are the welt's rims,
  standing off the thigh: fault 1.

Faults (OPEN: none fixed, the item passed in game as it is; in the order I would fix them):
1. The stocking's top stands off the thigh as a stiff open cuff, a single sheet with a hairline rim, 1.6-6.5 mm of
   gap. An elastic welt grips: its top edge sits on the skin or slightly into it, and shows a folded edge.
2. The ankle strap is an endless ring and the buckle a frame laid on it: no prong, tail, tip or keeper, and nothing
   holds the strap to the shaft. It also crosses the zip, so the boot could not be opened.
3. The zip is a raised strip on the upper that ends in a step above the sole, not a zip set into a slit with a stop.
4. The upper follows the Achilles hollow and the ankle bone as a sock would; patent leather over a heel counter would
   bridge them (the reviewer's reading of two views; the boot's shape passed in game, so put as a question).

## Opening

The boot opens at the zip on the inner side, from 96 mm above the floor to the collar, and the strap buckles round the
ankle on the outer side (fault 2: as built the strap does not open). The stockings pull on.

## Independent review

2026-12-06, the garment-reviewer agent, 40 renders of 1.0.0.15 (`renders-1015/`) and the source picture. Its faults,
and what was done (nothing is changed yet; each waits for the user):
1. Ankle strap an endless ring, buckle a flat frame without a prong. Confirmed: fault 2.
2. The closed strap crosses the zip, so the shaft cannot spread. With fault 2.
3. Nothing holds the strap to the shaft. With fault 2.
4. The zip reads as a raised stripe ending in a step. Confirmed on the mesh: fault 3.
5. The stocking band stands off the thigh like a stiff flared cuff with a gap at its top. Confirmed by measurement:
   fault 1.
6. The band's top edge is a hairline, a paper-thin sheet where it stands clear. With fault 1.
7. The upper follows the Achilles hollows and ankle bone like a sock. Fault 4, as a question.
Could not judge: whether the garter clip grips the band (it does not: the Motley's review, fault 3); zip teeth and
seams (painted in the texture); the sole's underside; the stocking's inner face (there is none); the collar rim's
faceting; the ankle in motion (pose checks above).
Differences from the source it listed: a strap with a tail, keeper and pronged buckle; two straps on one boot; a
rounder almond toe; a taller platform and thicker heel; a closer shaft with creases; a snug band that slants higher on
the outer thigh. The shapes were agreed at the clay stage (the user, 2026-12-01: "I kinda like the clay model as
shown").
