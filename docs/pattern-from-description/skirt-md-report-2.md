# Skirt: the machinist's second report (run 9)

Returned 2026-12-13 by the blind machinist (high effort, workshop notes version 8) after 30 minutes, 20 of them
waiting on a hung program. Nothing was put on the figure. Recorded as given.

---

I've stopped. Marvelous Designer hung during the fold proof and hasn't answered for over 20 minutes. I have no tool that can restart it, so nothing is on the figure and nothing is saved or exported: `skirt2.zprj` and `skirt2-draped.obj` don't exist.

## The fault
Following note 5B, I cleared the scene with `utility_api.NewProject()`, which returned in 0.1 s with no pieces, no figure and quality still (0, 0). I then called `pattern_api.ImportPatternJSON(".../workroom9/probe/pleattest_b.json")` on that empty scene, a 5-piece test file. The call never returned. Its receipt (operation `8a7d1529…`) still reads RUNNING, and `ping` times out too.

So the note that the import is safe "only into an empty project" doesn't hold: it froze an empty project as well. It may be stuck on a dialog the watcher didn't close. Someone needs to look at the program window and restart it if needed. I haven't retried anything.

## What I did before it stopped
**1. Checked the last machinist's file against the tailor's pattern.** I wrote the whole draft as code (`workroom9/draft.py`: 54 pieces, 88 seams, each seam defined by the corners it joins).
- All 17 faces, all 16 underlays and D match the tailor's points exactly.
- **Every return is cut as a mirror image of the draft**, for example LR1 sits at x −3.12 to −6.47 instead of +3.12 to +6.47.
- **A1 has no 1.0 lap, and A2 has no 2.5 underlap.**
- **Every seam is set flat (angle 180, strength 5).** That is why the pleats opened.

Because of the first two points I was building fresh rather than starting from the file.

**2. Built and sewed the test pleat** (LP1, LR1, LU2, LP2, plus a 10.11 × 2.5 cm hanger strip, H, to hang it from). Lengths as built in cm, against the tailor:

| Line | As built | Tailor |
|---|---|---|
| L0 stitched / free | 8.522 / 11.016 | 8.52 / 11.02 |
| L1 stitched / free | 8.561 / 11.056 | 8.56 / 11.05 |
| L2 stitched / free | 8.681 / 11.116 | 8.68 / 11.11 |
| LR1 inner seam edge / LU2 inner seam edge | 11.073 / 11.073 | — |
| H segments / face tops | 5.056 / 5.045 | — |

Each return's fold edge equals its face's fold edge, and every seam pairs start to start.

**3. Set the folds in the file** (`pleattest_b.json`): face-to-return at angle 0, return-to-underlay at 360, both strength 100, everything else flat. The import of this file is what hung. **Which setting folds a return behind its face is still unproven.**

## Decisions I had made, for your approval
- **Liberty 1:** each panel cut into face, return and underlay.
- **Liberty 2:** the 1 cm strips are left out above the release, including D's ±1.00 strips. So the two P8 faces are sewn straight to each other at centre back, and D starts at the release.
- **Liberty 3:** the band is one layer.
- **Liberty 4:** the zip and the hook and bar are left out, and the zip pleat is made like the others.
- **Band laps:** I would keep A1's 1.0 lap and A2's 2.5 underlap. Each band end would be sewn to a line drawn across the other band piece at the P4 fold, since a lap can't be glued here. That sewing call is untested.
- **Band closure:** with the hook and zip gone, sewing A1's overlap end to A2 at the left P4 fold stands in for them. The tailor didn't draft this.
- **Measurement differences:** D's free edges are 11.04 against the tailor's 11.06. A1's band sections are 5.056 against face tops of 5.045.

## Questions 2 to 6
Not reached: no seams on the full skirt, nothing on the figure, no settling, no measurements, and no pleat directions.

## What I need from you
Restart the program, or close whatever dialog is open. I'd then prove the fold on the same test file before building the skirt. If the import hangs again, the folds can't be set on this bench as the notes describe, and I'll report that as the fault.

## Bench notes
- `execute_python` refuses `utility_api.NewProject()` unless it's run with `allow_potentially_modal=True`. Run that way, it showed no dialog.
- **`pattern_api.ImportPatternJSON(path)` hung straight after `NewProject()` on an empty scene.** Run it alone in its own call, and have someone watching the screen.
- There is no gravity getter: utility_api only has `SetSimulationGravity`, so the default can't be read back. Hang a test from a piece frozen with `pattern_api.SetPatternFreeze(i, True)` instead (untested).
- `CreatePatternWithPoints` returns the new piece's index. Curve points (type 2) are saved as "Polyline" in the pattern file.
- `ExportPatternJSON` gives the scene's pieces new short IDs.
- Untested calls that exist: `pattern_api.FlipPatternPiece(i, bHorizontally, bEach)`, `SetPatternLayer`, `SetAddlThicknessCollision`, and a 7-argument `AddSeamlinePairGroup` (for one internal line; argument order unknown).
- `SetArrangementPosition` takes whole numbers only.
- Quality was already (0, 0) when this session started.