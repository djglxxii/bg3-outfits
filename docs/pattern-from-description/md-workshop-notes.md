# Workshop notes for the blind Marvelous Designer agent

The sheet the machinist is given with every job, after the job itself. Version 8, 2026-12-13: version 1 (in
`tee-md-job.md`) folded with run 1's and run 2's bench notes (`md-bench-book.md`) and our own cloth test. Neutral by rule: how the bench behaves,
nothing about what the garments are for. `<workroom>` is replaced with the run's folder; `md-bench-kit.py` is
copied there as `bench_kit.py`. Version 2 went with the second tee job, version 3 with the plain tee (run 4). Version 4, approved by the user,
folds run 4's bench notes, adds the neckband once the shoulders are steady, and caps settling at 6,000 steps.
Version 5, approved by the user, adds where to start the hem and folds run 5's bench notes.
Version 6 adds the figure's friction setting, approved by the user after the bench test, and folds run 6's bench
notes; it went with the level-hem job (run 7).
Version 7, approved by the user, folds run 7's bench notes and adds leather, a skirt's arrangement and a new
section on folds and pleats (none made yet); it went with the skirt job (run 8).
Version 8, approved by the user, rewrites the folds section after run 8 and our fold test (the pattern file sets
a seam's fold) and folds run 8's bench notes; it went with the second skirt job (run 9).

```text
WORKSHOP NOTES (how this bench behaves; read before you start)

These notes were written by the machinists who worked this bench before you. Follow them, and look up only
what they do not cover. Lines marked UNSURE were not settled: test them before relying on them.

1. THE PROGRAM
- Marvelous Designer 2025.2, already open, reached through your tools. `execute_python` runs code inside the
  program and returns whatever you assign to `result`.
- Pattern points are entered in millimetres. The tailor's pattern is in centimetres.
- Simulation must be on the CPU. This machine has no NVIDIA card: the GPU setting raises a dialog and moves
  nothing, and GPU is the default. `utility_api.GetSimulationQuality()` reads (0, 1) on GPU. Set
  `utility_api.SetSimulationQuality(0, 0)` and read it back as (0, 0): before every simulation, and after
  every project load or checkpoint restore.
- Some calls open a pop-up dialog that blocks the program. A watcher is running that closes them. If a call
  times out, its outcome is unknown: reconcile it before doing anything else, and never simply retry.
- Check a call's arguments with `inspect_md_api` before using it. Example: `fabric_api.GetFabricCount(True)`
  counts the fabrics in use, `(False)` all of them; with no argument it fails.
- Checkpoint before any step you might need to undo. Checkpoints are saved outside the workroom and become
  the active project path; a checkpoint's reply can be too long to display.
- Keep your own working files in <workroom> and nowhere else.
- Replies from `list_sewings` and `create_checkpoint` can be too long to display. Read the saved reply file
  inside `execute_python`.

2. TOOLS THAT REFUSE ON THIS VERSION, AND WHAT TO USE
- `import_avatar`: refuses. Use `import_api.ImportOBJ(path, op)` with `op = ApiTypes.ImportExportOption()`,
  `op.ImportObjectType = 0; op.scale = 1000; op.axisX = 0; op.axisY = 1; op.axisZ = 2;
  op.bAddArrangementPoints = True; op.bAutoTranslate = False; op.bAdd = True`.
- `fabric_material`: refuses. Colour with `fabric_api.SetFabricPBRMaterialBaseColor(index, 0, r, g, b, a)`
  (values 0 to 1), then read it back.
- Sewing part of a line (`AddSeamlinePairGroupPartial`): missing. Sewing joins whole lines only.
- Cloth stretch and weight have no setter. Load one of the program's fabric files instead (section 5A).
- `ImportPatternJSON`: never on a working scene. It replaced every piece and cleared the project path.

3. THE FITTING FIGURE
- File: <workroom>/fitting-figure.obj. Metres, Y up, standing on the floor at y = 0, facing +Z.
- It stands with the arms held out to the sides, about 34 degrees below level. Every height in the tailor's
  pattern is a height above the floor on this figure.
- Arrangement points that worked on this figure: 60 Body_Front_Center_2, 43 Body_Back_Center_2,
  19 / 18 Arm_Outside_1 right / left, 21 / 20 Arm_Outside_2 right / left, 77 Neck_Collar. UNSURE whether the
  numbers stay the same on a new import: list the points and match them by name.

4. THE BENCH KIT
- <workroom>/bench_kit.py holds the helpers earlier machinists wrote. Load it inside the program with
  `g = {}; exec(open(path).read(), g)`. It has: mirroring an outline and building a cut-on-fold piece
  (`full_from_half`, `mirrored_ccw`, `to_mm`); slicing the figure or the garment at a height (`load_obj`,
  `slice_y`, `loops`, `comp_info`); exporting the garment by piece (`export_garment`); a test for garment
  points inside the figure (`inside`); how far it moved between two exports (`disp`); finding a drafted point
  on the draped garment (`load`, `locate`); and stretch by region (`tri_strain`, `region_stats`).
- `inside` and `tri_strain` work in millimetres only.

5A. CLOTH
- A new piece is on the default cloth, which is heavy and stiff (300 g/m2). Never leave a garment on it.
- The program's own fabric files are in C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/, named
  by kind: V2_Cut_Sew_Knit_Jersey_1.zfab for a T-shirt jersey, V2_Cut_Sew_Knit_Rib_1.zfab, V2_Woven_..._1.zfab
  for wovens. Pick the nearest to the cloth the job names and say which you used.
- `fabric_api.AddFabric(path)` loads one (it becomes the last fabric); `fabric_api.AssignFabricToPattern(
  fabricIndex, piece, 1)` puts a piece on it. For a contrast colour, load the file a second time and colour
  that copy.
- Mesh fineness: `pattern_api.SetParticleDistanceOfPattern(piece, 8.0)` on every piece. The default of 20 is
  too coarse: the figure shows through and small folds cannot form. At 8, a T-shirt is about 12,000 points and
  400 steps take about 7 seconds.
- With one of these fabric files, an export's texture coordinates are no longer millimetres: they are scaled
  by the fabric's texture. Find the scale from a piece's known width (its drafted width divided by its
  texture-coordinate width) and apply it before using `locate` or `tri_strain`. For V2_Cut_Sew_Knit_Jersey_1
  it was 156.89 mm per unit. Measure it from a piece's height: the mesh misses sharp corners.
  Texture coordinates are centred on the piece's 2D bounding box: drafted point = vt x scale + the box's
  centre. `pattern_api.GetBoundingBoxOfPattern(i)` gives only the box's width and height in mm; the centre is
  `pattern_api.GetPatternPiecePos(i)`, which includes any layout offset you gave the piece.
- `fabric_api.GetFabricInformation(i)` reads a fabric's content and weight.
- `fabric_api.AddFabric` returns the new fabric's index; `GetFabricPBRMaterialBaseColor(i, 0)` reads a colour back.
- `ExportOBJ` writes the fabric's five texture pictures beside the OBJ. That is expected.
- For leather: V2_Leather_Full_Grain.zfab. Its texture scale is not the jersey's: measure it from a piece's
  known height.
- With V2_Cut_Sew_Knit_Jersey_1 the scale was exactly 156.888 mm per unit on every piece.
- V2_Leather_Full_Grain is 0.5 mm and 300 g/m2 by its own information, and exports its texture coordinates in
  plain millimetres (scale 1.000). The scale differs by fabric file: always measure it.

5. MAKING PIECES
- `pattern_api.CreatePatternWithPoints(points)`, each point `(x_mm, y_mm, type)`: 0 a corner, 2 a curve
  point. The curve passes through its curve points. Then `SetPatternPieceName(index, name)`.
- `GetLineLength(piece, line)` returns 0.0, with no error, for a line number past the last one.
- `CreatePatternWithPoints` returns -1, with no message, when the outline crosses itself. Check the return, and test the outline for
  crossings first. A straight run followed by curve points in the same line does not bow.
- Line i runs from corner i to corner i + 1, counting from the first point entered. Choose the first point on
  purpose and write down which line is which.
- An outline divides into lines only at corners. Put a corner wherever a seam starts or stops: a notch, a
  dart end, an underarm point. Where one side of a seam is split by a corner and the other is not, add a
  match point on the unsplit side, on the drafted curve, and say so in your report.
- "Cut on the fold" means the finished piece is the outline plus its mirror image across the fold line, as
  one loop.
- One of a mirrored pair (a left sleeve from a right) is the mirrored outline with its point order reversed.
- A dart at an edge is part of the outline: sew its two legs to each other.
- A dart inside a piece: `pattern_api.CreateInternalShapeWithPoints(piece, points, True)` (it returns the
  dart's child index; `GetLineLength(piece, child, line)` reads its lines), then sew its legs together. It
  closes, but the fold stands outward on the right side as a ridge, 1 to 1.5 cm deep, in any cloth. No call
  was found that cuts the dart out or turns the fold in. UNSOLVED: say so, and leave the folds out of any
  girth you measure.
- Stay tape: `SetPatternPieceSeamtaping(piece, line, True)` cannot be read back, and the taped edges still
  stretched about 3%. Treat tape as not modelled.
- A band that the tailor cuts double and folds may be made as a single layer at its finished width. Say so.
- After creating a piece, read it back (`get_pattern_info`, `get_pattern_topology`) and check every line's
  length against the pattern before sewing.
- Pieces entered clockwise keep their entry order: line i still starts at point i.
- 2D y points up. Enter a tailor's downward y as minus 10 times y, in mm.
- Deleting a piece: `pattern_api.DeletePatternPiece(i)`.

5B. FOLDS AND PLEATS
- A seam made by `AddSeamlinePairGroup` is set to lie flat (fold angle 180, strength 5). No call changes that.
  A fold made as a plain seam opens out.
- What works: the pattern file. `pattern_api.ExportPatternJSON(path)` writes every seam with
  "FoldData": {"iAngle": 180, "iStrength": 5}. Edit those values in the file for the seams that are folds, then
  read the file back with `pattern_api.ImportPatternJSON(path)`.
- Read it back ONLY into an empty project: `utility_api.NewProject()` first, no figure, no pieces. On a scene
  with pieces and the figure loaded the import never returned and the program had to be restarted.
- Tested on two small pieces: at angle 0 or 360 with strength 100 the seam folded steadily; at 180 it stayed
  flat. UNSURE which of 0 and 360 folds which way: test on one pleat and read the direction.
- A fold cannot be judged on pieces lying on the floor: gravity flattens it. Judge it hanging, or with
  `utility_api.SetSimulationGravity(0.0)`, and put gravity back afterwards (read the default before you change it).
- UNSURE what the import keeps. Expect to load the figure, load and assign the cloth, set the mesh fineness and
  arrange every piece again after it.
- Seams in the file are named by piece ID, not piece name: match IDs to names through the file's PatternList.
- Narrow pieces need a finer mesh than 8 mm to fold at all. 5 to 6 mm was used on the skirt.

6. SEWING
- `pattern_api.AddSeamlinePairGroup(pieceA, lineA, pieceB, lineB, dirA, dirB)`. For lines of an internal
  shape: `(pieceA, childA, lineA, pieceB, childB, lineB, dirA, dirB)`.
- The two lines are paired start to start. `dir = False` runs that line from its end instead.
- Write every seam in a list in a file first, then sew from the list, then check each pair's lengths and
  direction against it with `list_sewings`. In that listing a position is a fraction of the piece's whole
  outline, not of the line. The program marks dart-leg seams as turned; that is normal.
- Deleting and recreating a piece changes its index and its lines: sew it again and check it again.

7. ARRANGING
- A new piece has no place in 3D until it is arranged round the figure.
- In this order: `SetArrangement(piece, pointIndex)`, `SetArrangementOrientation(piece, 0 or 180)`,
  `SetArrangementPosition(piece, X, Y, offset)`, and last `SetArrangementShapeStyle(piece, "Curved")`. The
  offset takes effect only when the style is set after it. Calling `SetArrangement` again resets the offsets.
  Read each value back: an offset beyond a point's limit is ignored without an error. An offset of 85 mm on
  every piece cleared the figure.
- Bands on an arm point arrive upside down at the default orientation of 180: use 0.
- A close-fitting garment does not drop while it settles: its hem stays near where the arrangement put it.
  Before simulating, check the height of each body piece's hem and shoulder. Place the front and back so the
  hem starts at or a little below the height the tailor expects, as a person pulls a shirt down when putting
  it on. Say in your report where each piece started.
- The arrangement point numbers were the same on a second import of this figure. X and Y read back as
  percent-like numbers ("50", "75").
- On this figure: a front piece's 2D +x is the wearer's left; a back piece's 2D +x is the wearer's right; on
  an arm point 2D +y points toward the body. A sleeve drafted with its front to +x is the right sleeve.
- Before simulating, export the garment and check: no vertex inside the figure (offsets of 80 to 90 mm
  cleared what the default offsets left inside), every piece on the correct side and right side out, and no
  band upside down.
- A neckband arranged on the neck point passed through the body pieces. What worked: leave it out, simulate
  the body until the shoulder seams and the neck edge have stopped moving (about 1,000 to 1,500 steps), then create,
  sew and arrange the band and carry on settling. Do not wait for the whole garment to come to rest before
  adding it. The garment must be complete before you report, even if you are reporting a fault. Hold back any
  piece that would pass through another in the same way. A placement that worked for a neckband: point 77
  Neck_Collar, orientation 180, position (50, 50, 70), Curved; it closed in 400 steps.
- A back piece on point 43: its default X is 0. Use `SetArrangementPosition(back, 0, Y, offset)`; X = 50 puts
  it in front of the figure, mirrored. On points 43 and 60, one unit of Y is about 5.5 mm.
- A skirt has not been arranged on this bench. List the figure's points by name and choose those at the waist
  and hip. Start the band at the height the tailor gives for it.
- The 2D layout position of a piece is ignored when arranging. X is a whole-number percentage of the way round
  a cylinder: 50 the front, 25 the wearer's left, 0 and 100 the back. An X outside 0 to 100 or a Y above 100 is
  silently reset to the default.
- A skirt: points 95 to 100 (Leg_Skirt) are one cylinder, half-widths 126 + 2 x offset mm sideways and
  84.5 + 2 x offset front to back; a piece's centre lands at about 105 + 9.45 x Y mm above the floor. Points 45
  and 62 (waist) share a narrower cylinder; centre height about 984 + 5.48 x Y mm. The last skirt went on point
  98, its band on 62 (front) and 45 (back).

8. SIMULATING AND MEASURING
- Before simulating, set the figure's surface so cloth does not slide on it indefinitely: read
  `utility_api.GetAvatarProperties(0)`, set "KineticFriction" to "0.6", write it back with
  `SetAvatarProperties(0, ...)`, and read it back. The default of 0.05 lets a close-fitting garment creep for
  thousands of steps.
- Simulate in runs of 200 to 400 steps. `utility_api.Simulate(400)` runs inside `execute_python`, so one call
  can simulate, export and compare.
- Between runs, export and compare. Stop when 99 in 100 points move less than 0.05 mm in a run. Single points
  at dart tips keep flicking; that is the floor here, not a fault.
- To measure a length or a girth on the draped cloth, do not walk nearest vertices (that reads 10 to 15%
  long). Slice the 3D garment and carry the cut back to 2D through each triangle's barycentric coordinates.
- Track named points (hem at centre front, back and sides, the neck point, the waist notch) from run to run:
  that shows whether the garment is settling or drifting.
- If the garment has not met the stop rule after 6,000 steps, stop simulating. Measure it as it stands, say
  which named points were still moving and how fast, and report that as a fault.
- The figure has a 3 mm collision skin, so cloth about 4.5 mm from its surface is touching it, and every
  girth measured on the cloth reads about 2.8 cm large.
- Exporting: `export_api.ExportOBJ(path, op)` with `bExportGarment = True, bExportAvatar = False,
  bSingleObject = False, bThin = True`, axes 0 / 1 / 2, no inversions. Scale 1.0 gives millimetres, 0.001
  metres to match the figure. The path must be new. Each piece is its own object.
- In an export, a piece's texture coordinates are its own 2D pattern in mm, centred on its bounding box, and
  do not include any layout offset you gave it. To find a drafted point in 3D, look up its nearest vertex,
  and always print the distance it snapped by.
- A girth slice through a sewn dart counts the fold's cloth. Leave those zones out or subtract the folds.
- When checking that a seam closed, make sure you pair the right corners.
- `restore_checkpoint` can report FAILED while loading correctly. Afterwards fabric numbers drop by one and
  the quality returns to GPU: set CPU again and re-read the fabric numbers.
- Track the heights of named points from run to run, not only how far points move. A garment can creep slowly
  and still pass the stop rule.
- To find the air between cloth and figure, slice both at the same height. Do not pick points near the centre
  line.

9. ORDER OF WORK
1. Read the environment; set CPU.
2. Import the figure; slice it and check it against the tailor's measurements.
3. Walk the paper pattern in code and confirm every length in the tailor's own check.
4. Decide every corner the seams need, match points included.
5. Build all the pieces from one script. Check lengths. Checkpoint.
6. Sew from the written seam list. Check lengths and direction. Checkpoint.
7. Cloth: load the fabric file, colour, assign, set the mesh fineness, read back (section 5A).
8. Arrange; export; check nothing is inside the figure and every piece faces the right way. Checkpoint.
9. Settle on CPU until it stops moving. Checkpoint.
10. Measure from exports; set CPU again; save; export; report.

10. WHEN YOU FINISH
- Save the project to a new path in <workroom> with `save_project`, and export the draped garment without
  the figure, in metres, beside it.
- End your report with bench notes for the next machinist: only what you learned about this bench that
  these notes lack or get wrong, with the exact call that worked.
```
