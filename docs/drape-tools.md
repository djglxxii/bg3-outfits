# Pattern-and-drape tools: what was tried

Three tools were tried on one garment, Hello Owlie's open jacket, on 2026-11-30: cut as flat panels, sewn and draped on
HUM_F. None of it shipped. This file keeps the outcome and the quirks so a later trial doesn't relearn them. The full
record is in `docs/developer-handbook.md` (entries of 2026-11-30 under Tooling, Modelling and Textures) and
`docs/validation.md`, "Hello Owlie jacket from Marvelous Designer, 1.0.0.7".

## Outcome

- **In game the draped jacket failed** (1.0.0.7; the user: "a complete total mess. The non-MD version was better"). It
  had passed every check at rest. In the game's idle it crossed itself 3,360 times; the jacket cut from one of
  Larian's, 360 [measured, `tools/check_hello_owlie_jacket_anims.py`].
- Why, as far as it was traced: 39,005 triangles of real wrinkles made with the arms out and skinned to arms-down;
  unlined sleeves on a one-sided shader; weights that had to be smoothed over 50 mm to pose at all. Larian's jackets
  are 6,851 to 10,082 smooth triangles with the folds in the normal map.
- What it was good for: construction. A collar cut in one with the front stands until its roll line is pressed, as real
  cloth does; fabric decides the hang; raised A-pose arms drag the back up, and the sag goes when the arms come down.
  Those are in the skill (`references/modelling.md`, "First: what object is it?").
- When to try one again [mine, not the user's rule]: a loose, hanging garment with no example to start from. Reduce the
  drape to a smooth shell, and pose it in the game's idle beside a Larian garment before any build
  (`.claude/skills/bg3-outfit-blender/references/modelling.md`, "Draped from a pattern").
- The user on hand steps: "if it's simple operations in MD then I'm okay doing them. but if it requires discrete
  adjustments I'd rather not have to do those."

## Marvelous Designer 2025.2 through md-mcp

- Tools in the repo: `.claude/skills/bg3-outfit-blender/scripts/mdlib.py` (weld, shell, lift off an under-layer,
  untangle), `tools/import_md_drape.py`, `tools/preview_md_drape_idle.py`. Project files are outside the repo, in
  `Documents\MarvelousDesigner-HelloOwlie\`.
- The Claude desktop app is packaged, so md-mcp's data folder lands in the package's private copy and mutating tools
  fail; set `MD_MCP_DATA_DIR` outside AppData. Start the listener from Plugins after every MD start.
- `import_avatar` refuses on 2025.2; `ImportOBJ` with scale 1000 and axes 0/1/2 takes the +z HUM_F OBJ.
- The API can't press a fold (Fold Arrangement and fold angle are GUI-only), can't set fabric physics (presets only)
  and moves vertices but not curve handles. A pressed fold survives later point moves, new pieces and a fabric change.
- Calls that open a dialog block the bridge: `ExportFabric`, `ImportPatternJSON` (it crashed MD), a pattern outline
  that crosses itself. Use `ImportZprj`, not `ImportFile`, for a project.
- A mirrored piece needs a mirrored partner (cuff and sleeve, sleeve and body), or the seam stands up as a ridge.
- Runs are not repeatable: judge a cut on two runs or a long settle. MD collides cloth vertices, not faces, with the
  avatar, so a crest can stand through sleeve triangles.
- The thin OBJ export puts sewn vertices exactly on their partners, so a merge by position welds it; its UVs are the
  pattern coordinates. A drape colours by its pattern pieces, not by weights.

## FashionCraft 0.2.5

- The avatar must face +z; agents can't import one (the user does). The GPU solver exploded every piece; the CPU
  solver draped the body. Sleeves never started round the arm on this avatar, in any pose. State goes bad after pose
  changes; save before each. The trial was stopped there.

## Blender's own cloth

- Panels placed round the body and sewn with sewing springs crumpled on the first run: the placement squashed them and
  the solver never recovered (`tools/drape_hello_owlie_jacket.py`). Not taken further.
