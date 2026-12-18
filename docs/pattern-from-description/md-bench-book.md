# The Marvelous Designer bench book

The blind Marvelous Designer agent's own notes on how the program behaves through its tools, for the next run to
start from (`../pattern-from-description.md`, "Its own bench book"). Neutral by rule: only how the bench behaves,
nothing about what the garments are for. Entries are added after each run and checked against that run's step log
before being folded into the workshop notes.

## Run 1, 2026-12-13 (a fitted tee: 7 pieces, 37 seams, darts, bands)

As written by the agent when asked at the end of its run. Its helper scripts are kept with the run
(`reference/game/pattern-from-description/tee-run1/`). Spot-checked against the step log: the refused tools, the
arrangement calls, the CPU setting and the JSON import all appear there as described.

**Folded 2026-12-13** into `md-workshop-notes.md` (version 2), every section; the generic helper code into
`md-bench-kit.py`. Left open there as UNSURE: cloth stretch settings, turning a dart's fold inward, whether
arrangement point numbers are stable.

---


My own helper scripts are in `workroom/`: drafts.py, build.py, seams.json, probe.py, garment.py, meas.py, inside.py, strain.py and disp.py. Read build.py for the exact creation calls before you write your own.

## Start-up
- **Simulation is GPU by default.** `utility_api.GetSimulationQuality()` returned `(0,1)`. Set CPU with `utility_api.SetSimulationQuality(0,0)` and read it back as `(0,0)`. Do this before every simulation and after any project load or checkpoint restore.
- Some API calls need arguments the docs don't make obvious. For example, `fabric_api.GetFabricCount()` fails without its argument: `GetFabricCount(True)` gives the fabrics in use and `GetFabricCount(False)` gives all fabrics. Check with `inspect_md_api` before calling.
- `execute_python` returns whatever you assign to `result`. You can `exec(open(path).read(), g)` your own helper files from the workroom.

## Tools that refused, and what to use instead
| Tool | Problem | Use instead |
|---|---|---|
| `import_avatar` | NotImplementedError ("OBJ avatar object type mapping requires verification") | `import_api.ImportOBJ(path, op)` with `op = ApiTypes.ImportExportOption()`; `ImportObjectType=0, scale=1000, axisX=0, axisY=1, axisZ=2, bAddArrangementPoints=True, bAutoTranslate=False, bAdd=True` |
| `fabric_material` | only verified on MD 2026 | `fabric_api.SetFabricPBRMaterialBaseColor(idx, 0, r, g, b, a)` (0..1), then read back |
| `AddSeamlinePairGroupPartial` | missing in 2025.2 | put a corner point where the seam must split and sew whole lines |
| MaterialProperties / stretch settings | not exposed | none found. The cloth stays on MD default physics; say so in the report |
| `create_checkpoint` | output too large to display | the ID is in the saved tool-result file; read it from there |

## Making pieces
- Points are `[x_mm, y_mm, type]`: 0 = corner, 2 = spline.
  - **Spline points lie on the drawn curve.** It behaves like a Catmull-Rom curve: I measured 17.572 cm in MD against 17.565 by my own calculation.
  - MD reports these pieces as "Polyline".
- **Line numbering:** line *i* runs from corner *i* to corner *i+1*, counting from the first point you enter. Choose the start point on purpose and write down which line is which.
- **Cut on the fold:** build the full outline (the half plus its mirror, in loop order) in Python. My helpers are `full_from_half` and `mirrored_ccw` in drafts.py.
- **A mirrored pair** (such as sleeves) is the mirrored outline with its point order reversed, so it still runs counter-clockwise.
- After creating a piece, read it back with `get_pattern_info` / `get_pattern_topology` and check every line length against the draft before sewing.
- **Darts inside a piece:** made as closed internal shapes (ShapeType 1), with the legs sewn together. They close, but the fold **stands out on the right side**: 1.0–1.5 cm deep at the front. *Unsure* how to make the fold go inward. Converting the shape to a hole (ShapeType 2) through JSON could not be verified.
- **Do not use `ImportPatternJSON` on a working scene.** It replaced all the patterns and left the project path NULL.

## Sewing
- `pattern_api.AddSeamlinePairGroup(pA, lineA, pB, lineB, dirA, dirB)`. The overload for internal shapes is `(pA, childA, lineA, pB, childB, lineB, dirA, dirB)`.
- Ends are paired start to start. `dir=False` runs that line from its end instead.
- To check for twist, decode `list_sewings`. LengthParam there is a fraction of the whole outline's perimeter, not of the line.
- MD marks dart-leg seams `bIsTurned=true`; this is normal.
- Write all the seams as a list in a file (mine is seams.json) and check every pair's lengths and direction against it.
- When deleting and recreating a piece, its index and lines change. Sew it again and check it again.

## Arranging
- `SetArrangement(p, pointIndex)` sets the point, but **positions do nothing until** `SetArrangementShapeStyle(p, "Curved")` is called. After that, use `SetArrangementPosition(p, X, Y, offset)` and `SetArrangementOrientation(p, 0 or 180)`.
- Offsets are capped. On Neck_Collar, 150 was ignored (it stayed at 70), but 100 worked. Read the value back.
- Point indices that worked on this figure: 60 Body_Front_Center_2, 43 Body_Back_Center_2, 19/18 Arm_Outside_1_R/L, 21/20 Arm_Outside_2_R/L, 77 Neck_Collar. *Unsure* whether they stay the same on another import; list the points again.
- Orientation found:
  - Front piece: 2D +x → world +X (wearer's left).
  - Back piece: 2D +x → world −X.
  - On arm points, 2D +y points toward the body.
  - A sleeve drafted with its front to +x is the **right** sleeve.
- **Before simulating:** export the garment and count the vertices inside the figure (my inside.py ray test).
  - Default offsets put 19–79 vertices inside the figure; offsets of 80–90 cleared them.
  - Also check that the bands aren't upside down: mine were until set to orientation 0.
- A neckband laid on Neck_Collar passed through the bodice. What worked: delete the band, settle the body, then recreate it, sew it, arrange it and settle again.

## Simulating and measuring
- `simulate` with `steps=200` at a time took about 1 s per 100 steps on the CPU.
- Between runs, export and compare displacement (disp.py). I stopped when the maximum movement was below 0.02 mm per 200 steps. I needed 1,330 steps, then 800 more.
- Export for measuring: `export_api.ExportOBJ(path, op)` with `bExportGarment=True, bExportAvatar=False, bSingleObject=False, bThin=True, axes 0/1/2`, no axis inversions.
  - `scale=1.0` gives mm; `scale=0.001` gives metres to match the figure.
  - The path must be new. ExportOBJ also writes an .mtl file.
- Each exported piece is its own object.
  - The `vt` values are the piece's own 2D coordinates in mm, centred on its bounding box. **They do not include the layout offset you used when creating it.**
  - Get the centre from the piece's known extreme points, then find any drafted point in 3D by its nearest vertex (garment.py `locate`).
  - Wasted time: I once added the layout offset and every point snapped about 50 cm wrong. Always print the snap distance.
- Strain: per triangle, compare 3D length to `vt` length along u (across the grain) and v (along the grain) (strain.py).
- **Watch for dart folds in girth slices.** A slice through a dart counts the fold's cloth in the cut length and shows the fold as a "gap". Leave those zones out or subtract the folds.
- Pair seam points carefully when checking closure. I paired the wrong corners of the underseam once and reported a false 22 mm gap.

## Saving
- Checkpoints are saved outside the workroom (in the MCP cache) and become the active project path.
- The final save is the `save_project` tool to a new absolute path. It verifies with byte size and sha256.

## Order of work next time
1. Check the environment and set CPU.
2. Import the figure through `import_api.ImportOBJ` and slice it to check the tailor's measurements.
3. Walk the paper pattern in Python and confirm every length in the tailor's checks.
4. Decide every corner a seam needs, including match points where partial sewing would otherwise be needed.
5. Build all pieces from a single script. Check lengths and checkpoint.
6. Sew from a written seam list, check lengths and direction, and checkpoint.
7. Set up fabrics: create, colour, assign and set the grain, then read them back.
8. Arrange the pieces, export, check that nothing is inside the figure, that each piece is on the correct side and right side out, and checkpoint. Keep any piece that would pass through others for a second stage.
9. Settle on CPU in steps of 200 until it stops moving, and checkpoint.
10. Measure from exports in a probe folder, set CPU again, save, export, then report.

## Unsure
- Whether default physics behaves anything like a stretch jersey.
- How to make internal dart folds go inward.
- Whether the arrangement point indices stay the same on another import.
- Whether the two-stage neckband changes how the neck sits.
- Whether the GPU dialog would really have appeared. I never ran on GPU.

## Run 2, 2026-12-13 (the corrected tee, with workshop notes version 2 and the bench kit)

As written by the agent at the end of its report. **Folded 2026-12-13** into `md-workshop-notes.md` (version 3),
together with our own cloth test (the jersey fabric file, mesh fineness 8 mm, the texture-coordinate scale). It corrects version 2 in
three places: the order of the arrangement calls, the settling floor, and what distance counts as touching.

---

- **CPU:** `GetSimulationQuality()` already read (0, 0) on this fresh start. 200 steps take about 0.5 s, not 2 s.
- **Offsets:** an offset only takes effect if `SetArrangementShapeStyle(p, "Curved")` is called *after* `SetArrangementPosition(p, X, Y, 85)`. Calling `SetArrangement` again resets the offsets to their defaults.
- **Sleeve bands on Arm_Outside_2:** they come out upside down at the default orientation of 180. `SetArrangementOrientation(p, 0)`, then position, then style, puts them right.
- **Neckband on Neck_Collar after the body has settled:** it works. Its ends overlap by about 6 cm at first but slide apart cleanly.
- **Fabric files:**
  - `fabric_api.ExportZFab(path, index)` writes a fabric file, and `fabric_api.AddFabric(path)` loads one and returns its index.
  - The physics are stored by name in the `.fab` inside the file (fSuK and fSvK 100000, fHK 5000, fBuK 100, fBvK 600, fDensity 0.0003, fThickness 0.5).
  - No setter exists in this version.
- **Darts:** `CreateInternalShapeWithPoints` returns the dart's child index, and `GetLineLength(piece, child, line)` reads its lines.
- **Taping:** `SetPatternPieceSeamtaping(piece, line, True)` cannot be read back. The V edges still stretched about 3%.
- **Settling floor:** 0.02 mm cannot be reached here. The floor is about 0.05 mm for the top 1%, with single vertices flicking at the dart tips.
- **Contact distance:** the figure's skin offset is 3 mm (avatar property SkinOffsetMM). About 4.5 mm from the surface means touching, and every girth reads about 2.8 cm large.
- **Long replies:** checkpoint replies and `get_pattern_topology` on a full piece are too long to display. Read the checkpoint ID from the saved reply file with `execute_python`.

## Run 4, 2026-12-13 (the plain T-shirt, with workshop notes version 3)

As written by the agent at the end of its report. Folded into workshop notes version 4.

---

- `utility_api.GetSimulationQuality()` read (0, 0) on a fresh start this time. Set it anyway.
- `CreatePatternWithPoints` returns −1 silently on a self-crossing outline. Check the return, and run a crossing test first.
- The program's curve through the tailor's points reproduces the drafted lengths within 0.02 mm. A straight run followed by curve points in the same line does not bow.
- Texture scale for V2 Jersey_1 is 156.89 mm per unit. Measure it from a piece's height: the mesh misses sharp corners, so the body's width gives 156.77. The scaled loader is `helpers.py` → `load_scaled`.
- Fabric weight can be read from the .zfab's bytes (it is a zip): search for "Weight".
- Every seam between outlines drawn counter-clockwise was `AddSeamlinePairGroup(a, la, b, lb, True, False)`.
- Each point's default X/Y from `GetArrangementList()` with offset 85: no points inside.
  - Sleeves on 18/19 at 180 came out correct.
  - Bands on 20/21 at 0 came out correct.
- `ExportOBJ` also writes five texture PNGs beside the OBJ.
- A body on this figure may never meet the 0.05 mm stop rule. Track named points (hem, neck) to see whether it is drifting rather than settling.

## Run 5, 2026-12-13 (the corrected plain T-shirt, with workshop notes version 4)

As written by the agent at the end of its report. Folded into workshop notes version 5.

---

- **Simulate and compare in one call:** `utility_api.Simulate(400)` runs inside `execute_python`, so simulating, exporting and comparing can go in one call. Quality stays at (0, 0).
- **Texture-coordinate scale:** 156.89 mm per unit for V2_Cut_Sew_Knit_Jersey_1, the same across and along. Texture coordinates are centred on the piece's 2D bounding box, so drafted point = vt × 156.89 + bounding-box centre. `pattern_api.GetBoundingBoxOfPattern(i)` gives the width and height in mm.
- **Colour read-back:** `fabric_api.GetFabricPBRMaterialBaseColor(i, 0)` reads the colour back. `AddFabric` returns the new fabric's index.
- **Arrangement point numbers:** they were the same on this import.
- **Arrangement values:** X and Y read back as percent-like numbers ("50", "75"). The back's default X is "0", yet the piece lands centred.
- **Neckband placement that worked:** on 77 Neck_Collar, orientation 180, (50, 50, 70), Curved, after the body has settled. The centre back went behind, the ends to the front, the fold up, nothing passed through, and it closed in 400 steps.
- **Settling time:** a close-fitting body settled in about 1,000 steps, not 2,000.
- **Placement sets the hem:** a close fit does not drop during settling, so the arrangement height effectively decides where the hem ends up.
- **Helper scripts left in the workroom:** `pieces.py`, `analyze.py`, `track.py`, and `clearance.py` (distance from cloth to the figure's surface; 4.5 mm means touching).

## Run 6, 2026-12-13 (the plain T-shirt, third draft, with workshop notes version 5)

As written by the agent at the end of its report. Folded into workshop notes version 6.

---

- `utility_api.GetSimulationQuality()` already read (0, 0) on this session before I set it. Set it anyway.
- `pattern_api.GetBoundingBoxOfPattern(i)` returns only `{"Height", "Width"}`. The box centre is `pattern_api.GetPatternPiecePos(i)`, which includes your layout offset. Drafted point = vt × 156.888 + (pos − layout offset). Width and height gave the same scale on every piece.
- `GetLineLength(piece, line)` returns 0.0, with no error, for a line number past the last one.
- Arrangement Y on points 60 and 43: 1 unit = 5.48 mm of height, integers only. The point numbers 60 / 43 / 18–21 / 77 were the same again on this import.
- Neckband placement 77 / 180 / (50, 50, 70) / Curved confirmed: centre back went to the back and the top edge up. Its seams were `AddSeamlinePairGroup(band, k, body, line, True, False)`, with band line 0 on the wearer's **left** V edge.
- Nearest-vertex paths overstate 3D lengths by 10–15%. Map 2D points to 3D through barycentric coordinates in the texture triangles instead (in `tee6_tools.py`).
- For true girth stretch: slice the 3D garment at a height and carry the cut back to 2D through the triangle barycentrics, to get the flat length of the same line.
- Sewn seam points coincide exactly in an export.
- `fabric_api.GetFabricInformation(i)` reads a fabric's content and weight.
- A checkpoint's ID is at the top of its truncated reply.
- On this tight tee, the difference between centre-front and side hems settled long before the 0.05 mm rule could be met. Track that difference.

**Checkpoints, in order:**
- 8b3a911e (pieces)
- dbbef2b7 (sewn)
- 5ff09883 (cloth)
- e5357bd1 (arranged)
- b3133d5f (body at 1,400 steps)
- 4523e743 (6,000 steps)

## Run 7, 2026-12-13 (the level-hem correction, with workshop notes version 6)

As written by the agent at the end of its report. Folded into the workshop notes, version 7.

---

- **Back arrangement:** point 43's default X is 0. Use `SetArrangementPosition(back, 0, 73, 85)`; X = 50 puts the back in front of the figure, mirrored. On points 43 and 60, one unit of Y is about 5.5 mm.
- **Checkpoint restore:** `restore_checkpoint` can report FAILED while loading correctly. Afterwards fabric numbers drop by one and quality returns to (0, 1). Run `utility_api.SetSimulationQuality(0,0)`, then re-read the fabric numbers.
- **Clockwise outlines:** pieces entered clockwise keep their entry order. Line i still starts at point i.
- **Texture scale:** with Jersey_1 it is exactly 156.888 mm per unit on every piece. Drafted point = (vt − vt-box centre) × 156.888 + drafted-box centre.
- **Mesh and speed:** at 8 mm this tee is about 10,400 vertices, and 400 steps take about 6 s.
- **Settling:** this close-fitting tee crept upward for the full 6,000 steps even at friction 0.6, and two different starting heights ended within 0.5 cm of each other. Track the hem heights, not just how far points move.
- **Stand-off:** finding centre front with a 6 mm band around x = 0 gave spurious readings. Slice the garment and the figure instead.

## Run 8, 2026-12-13 (the pleated leather skirt, with workshop notes version 7)

As written by the agent at the end of its report. Folded into the workshop notes, version 8.

---

- **Arranging:** the 2D layout position (`SetPatternPiecePos`) is ignored. X is a whole-number percentage of the way round a body-wide cylinder: 50 is the front, 25 the wearer's left, 0 and 100 the back. An X outside 0–100 or a Y above 100 is silently reset to the default (X 50, Y 80).
- **Points 95–100 (Leg_Skirt_\*):** all one cylinder. Its centre is at z = +17.5 mm, half-widths 126 + 2·offset (sideways) and 84.5 + 2·offset (front to back) in mm. The piece's box centre lands at about 105 + 9.45·Y mm, so the highest it reaches is about 1,050 mm.
- **Points 45 and 62 (waist):** one shared cylinder, narrow at the sides (±89 mm at offset 0). Box centre height is about 984 + 5.48·Y mm.
- **2D y points up.** Enter a tailor's downward y as −10·y mm.
- **V2_Leather_Full_Grain** exports its texture coordinates in plain millimetres (scale 1.000), not scaled as note 5A says.
- **Every seam from `AddSeamlinePairGroup`** gets FoldData angle 180, strength 5 (visible in `list_sewings`). There is no setter, so a fold made as a seam opens out flat. Pleats cannot be held on this bench.
- **Deleting a piece** is `pattern_api.DeletePatternPiece(i)`.
- **Long replies:** `list_sewings` and `create_checkpoint` replies are too long to display. Read the saved reply file with `json.load` inside `execute_python`.

## Run 9, 2026-12-13 (the skirt again, with workshop notes version 8)

As written by the agent at the end of its report. Not yet folded into the workshop notes.

---

- `execute_python` refuses `utility_api.NewProject()` unless it's run with `allow_potentially_modal=True`. Run that way, it showed no dialog.
- **`pattern_api.ImportPatternJSON(path)` hung straight after `NewProject()` on an empty scene.** Run it alone in its own call, and have someone watching the screen.
- There is no gravity getter: utility_api only has `SetSimulationGravity`, so the default can't be read back. Hang a test from a piece frozen with `pattern_api.SetPatternFreeze(i, True)` instead (untested).
- `CreatePatternWithPoints` returns the new piece's index. Curve points (type 2) are saved as "Polyline" in the pattern file.
- `ExportPatternJSON` gives the scene's pieces new short IDs.
- Untested calls that exist: `pattern_api.FlipPatternPiece(i, bHorizontally, bEach)`, `SetPatternLayer`, `SetAddlThicknessCollision`, and a 7-argument `AddSeamlinePairGroup` (for one internal line; argument order unknown).
- `SetArrangementPosition` takes whole numbers only.
- Quality was already (0, 0) when this session started.

## Dojo dress run 1, 2026-12-16 (the kimono-style dress, with workshop notes version 8)

Saved, not folded (build sheet v2, open point 5). From `dojo-dress-md-report-1.md` section 7, as given:


1. **OBJ export field names:** in this version (MD 2025.2.143) the axis flips are `bInvertX/Y/Z`; `bAxisInvertX` is rejected. Working call:
   `export_obj(path, {"bExportGarment":true,"bExportAvatar":false,"bSingleObject":false,"bThin":true,"scale":0.001,"axisX":0,"axisY":1,"axisZ":2,"bInvertX":false,"bInvertY":false,"bInvertZ":false})`.
   To list the valid fields: `dir(ApiTypes.ImportExportOption())`.
2. **CPU check:** `utility_api.GetSimulationQuality()` returns `(0, 0)` and is the read-back for `SetSimulationQuality(0, 0)`.
3. **Arrangement:**
   - An offset above the point's limit (110 on point 60) makes MD silently ignore the whole Position call.
   - On points 43 and 95, a higher X moves the piece toward the wearer's left; X = a and 100 − a mirror.
   - Y on point 76 (Neck_Back) barely moves the piece: 50 → 0 moved it about 11 mm.
4. **Seams:**
   - Outline to internal line: `AddSeamlinePairGroup(pA, lineA, pB, childB, lineB, dirA, dirB)`. The internal line comes from `CreateInternalShapeWithPoints(piece, pts, False)` as child 0.
   - Such seams list with pattern index `None` and `bIsTurned True`; check them from the raw entries.
   - Two seams on one outline edge are accepted.
5. **Export texture coordinates:** they are scaled differently across and along the piece — satin 52.49 / 34.54 mm per unit, Memory 55.46 / 50.12. Drafted point = (u·su + cx, v·sv + cy) with (cx, cy) from `GetPatternPiecePos`.
6. **Fabric stiffness:** readable from the `.fab` inside the `.zfab` zip. Each value is a 4-byte float straight after its key name (`fBuK_v2`, `fBvK_v2`, `fSuK`, `fSvK`, `fLeftShearK_v2`).
7. **Long tool replies:** `create_checkpoint` and `list_sewings` replies can be too long to display. Read the saved reply file inside `execute_python` instead.

The scripts and measurement files are in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom`.
## Dojo dress run 2, 2026-12-16 (the kimono-style dress, shaped bands, with workshop notes version 8)

Saved, not folded. From `dojo-dress-md-report-2.md` section 7, as given:


- **Simulation quality:** `utility_api.SetSimulationQuality(0,0)` sets CPU. The scene started on GPU (0,1).
- **Arrangement, points 60 and 43:**
  - X is a percentage of a full turn: angle = (50 − X) × 3.6°, with X below 50 toward the wearer's left and 0 or 100 at the back.
  - Radius = 90 + 2 × offset mm.
  - Centre height = 1261 + 5.5 × (Y − 50) mm.
- **Arrangement, points 98 and 95:** centre height = 105 + 9.45 × Y mm.
- **Arrangement, point 77 (neck collar):** X = 0 is the front and X = 50 the back. Y barely moves it: Y = 0 put the CB corner at 157.7, Y = 60 at 159.4.
- **Seams on internal lines:**
  - `CreateInternalShapeWithPoints(piece, pts, False)` makes an open internal line as child 0.
  - The overload `AddSeamlinePairGroup(pA, lineA, pB, childB, lineB, dirA, dirB)` sews an outline to it. These seams come back "turned".
  - A line can carry two seams. The notes say darts come back turned; mine did not.
- **Measuring and checking:**
  - `GetLineLength(piece, child, line)` reads internal lines in mm.
  - `pattern_api.GetBoundingBoxOfPattern(i)` returns `{'Height': str, 'Width': str}`.
  - Texture coordinates are scaled differently along and across. Satin is 52.49 mm per unit across and 34.54 along; Memory is 55.46 across and 50.12 along.
- **`create_checkpoint`:** its reply is too long to read directly. Read the saved reply file in Python to get the checkpoint id.
- **bench_kit.py:** its `locate` overwrites a function of the same name if the kit is loaded second, so load the kit first.
## Dojo dress run 3, 2026-12-16 (the kimono-style dress, Side Front v3, with workshop notes version 8)

Saved, not folded. From `dojo-dress-md-report-3.md` section 7, as given:

- **Texture scale differs between u and v with these fabric files.** Satin is 52.49 mm per unit across and 34.544 along; memory is 55.46 across and 50.12 along. Use su = Width / u-range and sv = Height / v-range from `pattern_api.GetBoundingBoxOfPattern(i)`. Then drafted point = (vt − vt-box centre) × (su, sv) + `GetPatternPiecePos(i)`. Snaps came out 0.0 mm. A single scale snapped 10 to 66 mm off.
- **Open sewing lines inside a piece:** `pattern_api.CreateInternalShapeWithPoints(piece, [(x,y,0),...], False)` returns child 0. Sew an outline line to it with `AddSeamlinePairGroup(pieceA, lineA, pieceB, child, 0, dirA, dirB)`. The listing then shows the seam as turned.
- **Three-layer seams work:** calling `AddSeamlinePairGroup` twice on the same line is accepted.
- **Spline curves (type 2) are never shorter than straight lines between the same points.** Compare a tailor's stated lengths with straight-line sums first; it finds drafting faults before any sewing.
- **Y on points 60 and 43:** a piece's 2D box centre lands at about 987 + 5.47 × Y mm. The skirt formula (105 + 9.45 × Y on point 98) is confirmed.
- **X spacing:** about 16 mm per X unit on point 60 and about 14 mm on point 43, at offset 85. On point 43, raising X toward 100 moves a back toward CB. Because the CB edge slopes, X 94/6 already crossed the two backs at the top; 93/7 cleared.
- **`create_checkpoint`** always overflows the display. Read the saved reply file and pull the id with the regex `"checkpoint_id":\s*"([^"]+)"`.
- **Friction 0.6 did not stop the creep** on this close-fitting dress. It was still rising about 0.1 mm per 100 steps at 6,000 steps.

Other working files (seam list, piece definitions, measuring scripts) are in `C:/Users/djgLXXII/AppData/Local/Temp/claude/s/317989334024/scratchpad/workroom3`.
## Dojo dress, my bench test after run 4, 2026-12-16 (not a machinist run)

Saved, not folded. From `dojo-dress-bench-test-1.md`:

- **Step a close-fitting drape in long blocks** and export at the end. The same build, simulated 1,800 steps, neck
  band added, then 4,200 in one call, sat lower and closed better than run 3's 400-step chunks with an export after
  each (front waist 123.6 against 124.0; V at 140 8.3 against 10.5). One comparison.
- **Friction raised to 0.6 or 0.8 hides tension.** If a tight garment creeps upward, read its stretch against the
  pattern (`md_strain.py` in the outfit skill's scripts) before raising friction.
- **Settled tests:** `SetHeightShrinkagePercentage(i, 105)` and `SetWidthShrinkagePercentage` add cloth to a piece
  on the settled drape. A loaded `.zprj` comes back on GPU quality (0, 1); set (0, 0) before simulating.
