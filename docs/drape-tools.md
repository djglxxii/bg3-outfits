# Pattern-and-drape tools: what was tried

Three tools were tried on one garment, Hello Owlie's open jacket, on 2026-11-30: cut as flat panels, sewn and draped on
HUM_F. None of that shipped. On 2026-12-03 Marvelous Designer bunched the Pop Princess leg warmers, and those passed in
game. This file keeps the outcomes and the tools' quirks so a later drape doesn't relearn them. The method, and when to
reach for a drape, is the skill's `references/marvelous-designer.md`. The full record is in
`docs/developer-handbook.md` (2026-11-30 under Tooling, Modelling and Textures; 2026-12-03 "Bunched tubes" and
"Bunching a tube in Marvelous Designer") and `docs/validation.md`, "Hello Owlie jacket from Marvelous Designer, 1.0.0.7"
and "Pop Princess Marvelous Designer warmers 1.0.0.8".

## Outcome: the warmers (passed)

- **A knit tube bunched on the leg passed in game on its first drape** (Pop Princess 1.0.0.8: "They look absoltuely
  perfect. Don't change a thing."; the second leg's own drape passed in 1.0.0.19). It replaced hand-built rolls.
- Why it worked where the jacket didn't: a simple tube whose look is its folds, made in the leg's rest pose (no arm
  pose to undo), held at one end and stopped at the other, so the folds come from length, not from a pose.
- Tools: `tools/md_tube_drape.py` (avatar, tube, drape), `tools/pop_princess_md_warmer.py` (the drape as an item),
  `tools/pop_princess_md_warmer_maps.py` (its rib maps). Drapes and avatars stay in `reference/game/<outfit>/md*/`.

## Outcome: the jacket (failed)

- **In game the draped jacket failed** (1.0.0.7; the user: "a complete total mess. The non-MD version was better"). It
  had passed every check at rest. In the game's idle it crossed itself 3,360 times; the jacket cut from one of
  Larian's, 360 [measured, `tools/check_hello_owlie_jacket_anims.py`].
- Why, as far as it was traced: 39,005 triangles of real wrinkles made with the arms out and skinned to arms-down;
  unlined sleeves on a one-sided shader; weights that had to be smoothed over 50 mm to pose at all. Larian's jackets
  are 6,851 to 10,082 smooth triangles with the folds in the normal map.
- What it was good for: construction. A collar cut in one with the front stands until its roll line is pressed, as real
  cloth does; fabric decides the hang; raised A-pose arms drag the back up, and the sag goes when the arms come down.
  Those are in the skill (`references/modelling.md`, "First: what object is it?").
- The user, 2026-12-04: turning away from MD after the jacket "was due to not understanding how to use it properly".
  MD is not required: drafted cloth garments, only those with no real reference clothing, go through MD, draped in the pose they are skinned in
  (`.claude/skills/bg3-outfit-blender/references/marvelous-designer.md` §1, §8; `references/pattern-drafting.md`).
- The user on hand steps: "if it's simple operations in MD then I'm okay doing them. but if it requires discrete
  adjustments I'd rather not have to do those."

## Marvelous Designer 2025.2 through md-mcp

Looking for a problem by what you see? The skill's `references/failure-modes.md`, "Marvelous Designer", lists the
solved ones (and the open ones) by symptom. This section is the fuller notes behind those rows.

- Tools in the repo: `.claude/skills/bg3-outfit-blender/scripts/mdlib.py` (weld, shell, lift off an under-layer,
  untangle; since 2026-12-03 also a bunched tube's steps, `pattern_uv` to `step_back`; Blender only), `scripts/mdsew.py`
  (since 2026-12-04: a drafted garment built, put on, sewn, simulated and measured through the listener; plain
  Python), `tools/import_md_drape.py`, `tools/preview_md_drape_idle.py`. Project files are outside the repo, in
  `Documents\MarvelousDesigner-HelloOwlie\`.
- The Claude desktop app is packaged, so md-mcp's data folder lands in the package's private copy and mutating tools
  fail; set `MD_MCP_DATA_DIR` outside AppData. Start the listener from Plugins after every MD start.
- `import_avatar` refuses on 2025.2; `ImportOBJ` with scale 1000 and axes 0/1/2 takes the +z HUM_F OBJ.
- The API can't press a fold (Fold Arrangement and fold angle are GUI-only), can't set fabric physics (presets only)
  and moves vertices but not curve handles. A pressed fold survives later point moves, new pieces and a fabric change.
- **Dialogs no longer hold the bridge** (2026-12-07): `scripts/md_dialog_watch.py` closes any window MD opens owned by its main window (MD titles its message boxes like the main window; the "Information" heading is drawn by Qt), saves a picture of it (PrintWindow: a screen grab of Qt's window came out black), and `mdsew.md` runs it around every call, returning what it closed as reply["dialogs"]. A provoked tracer refusal: closed in about a second, the call back in 0.5 s instead of 600. Calls made through the md-mcp tools directly are not covered: run `python .claude/skills/bg3-outfit-blender/scripts/md_dialog_watch.py` in the background for those.
- Calls that open a dialog block the bridge: `ExportFabric`, `ImportPatternJSON` (it crashed MD), a pattern outline
  that crosses itself. Use `ImportZprj`, not `ImportFile`, for a project.
- A mirrored piece needs a mirrored partner (cuff and sleeve, sleeve and body), or the seam stands up as a ridge.
- Runs are not repeatable: judge a cut on two runs or a long settle. MD collides cloth vertices, not faces, with the
  avatar, so a crest can stand through sleeve triangles.
- The thin OBJ export puts sewn vertices exactly on their partners, so a merge by position welds it; its UVs are the
  pattern coordinates, round and along each piece at unequal scales (map each piece's UV box onto its pattern size in
  mm). A drape colours by its pattern pieces, not by weights.

What the warmers added (MD 2025.2, 2026-12-03):
- **Placing a tube by import:** a mesh built in Blender imported with `ImportObjectType = 2` becomes patterns (the call
  returns False but makes them). Type 1 makes an unsimulated "Mesh" that the cloth collides with. A single-limb avatar
  has no arrangement points, so import is the way to place a tube.
- **Sewing:** the back seam with `AddSeamlinePairGroup(p, 0, p, 2, True, False)`; a piece's bottom edge (line 3) to the
  next piece's top edge (line 1).
- **Lengthening a piece:** `SetHeightShrinkagePercentage(piece, 160)` and up, 250 frames a step. Above 100% the piece
  grows and has to fold.
- **Solver:** the GPU solver stopped "due to an error"; `SetSimulationQuality(0, 0)` runs on the CPU, about 2-7 s a step.
  A whole drape with its steps takes about 20 s.
- **Particle distance** defaults to 20 mm: the limb shows through and no small fold forms. 5-8 mm.
- **Collision thickness** (`SetAddlThicknessCollision`) is what stacks rolls: 2.5 mm gave a thin scrunch, 10-15 mm fat
  stacked rolls.
- **Fabric presets:** `V2_Cut_Sew_Knit_LowGaugeKnit_1` at 85% width gripped the calf; the rib preset slumped like
  jersey. Presets live in `C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/`.
- **The folds depend on the path,** not only on the final length: keep each step, and keep the OBJ the user picks.

What the Kunoichi made top added (MD 2025.2, 2026-12-04; the method is `marvelous-designer.md` §8):
- `CreatePatternWithPoints` with point type 0 at corners and type 2 (spline) between gives one line per edge; created
  pieces have no 3D place until arrangement points or a simulation give one.
- An avatar cut above the hips gets no arrangement points (a modal "must be in a T-pose or A-pose"); the full HUM_F
  with a head gets 78.
- Importing with "trace 2D patterns from UV map" splits edges at points of its own, differently on a piece and its
  mirror, and makes the piece 0.7% smaller. Some pieces it refuses with a modal "Could not recognize UV borderline"
  that holds the bridge for its 600 s timeout.
- `pattern_api.DeletePoint`, to merge two lines, redrew the merged line 11 and 57 mm short.
- The runtime has no `AddSeamlinePairGroupPartial`, though the docs list it: sewing joins whole lines only.
- Render styles 0-2 colour each piece its own way and ignore the fabric's colour; style 3 is see-through.
- No call deletes a seamline pair; `DeleteLine(piece, i)` did not remove an internal line; pins can be removed but
  not added. `AssignFabricToPattern` takes three arguments and returned False on a loaded project:
  `pattern_api.SetPatternPieceFabricIndex` swaps a fabric in (2026-12-16).
- Fabric physics are not exposed, but a `.zfab` is a zip whose `.fab` holds named float32 values (`fSuK`/`fSvK`
  stretch, `fBuK`/`fBvK` bending, `fBucklingStiffnessU/V`, `fDensity`, `fFriction`). The file holds them twice:
  an edit in the wrong block changes nothing, so check an edited fabric by its effect on a drape (2026-12-17).
- HUM_F's mesh ends at the neck's base: give the avatar an outward-facing neck and a closed head, or a strap rides off
  or is pushed inside.

## FashionCraft 0.2.5

- The avatar must face +z; agents can't import one (the user does). The GPU solver exploded every piece; the CPU
  solver draped the body. Sleeves never started round the arm on this avatar, in any pose. State goes bad after pose
  changes; save before each. The trial was stopped there.

## Blender's own cloth

- Panels placed round the body and sewn with sewing springs crumpled on the first run: the placement squashed them and
  the solver never recovered (`tools/drape_hello_owlie_jacket.py`). Not taken further.
