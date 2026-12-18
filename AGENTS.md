# Working in this repository

This is a native Windows BG3 outfit workshop. Read README.md and
docs/windows-workflow.md before changing the build or art pipeline. The older
setting-up-a-repo.md describes Linux; its Wine/Proton advice does not apply here.

## First question, every time: have we made something like this before?

Ask it before starting any piece, texture, tool or page, and again whenever something goes wrong. Then look, don't
answer from memory: `.claude/skills/bg3-outfit-blender/references/made-before.md` for garment pieces, the skill's
references and `tools/` for methods and scripts, the skill's `references/failure-modes.md` for faults (problems in
Marvelous Designer have their own section there, below). Search these by heading or by word; don't read a guide whole. If we have, start from that
and say which one. If we have not, say so, and say what you searched. (The user, 2026-12-12.)

## What would a real tailor do? Make the garment as a garment: never shape it to the body

The user, 2026-12-15, after the Santa's Enchantress skirt was pulled up into a point at the centre back to cover what
the body showed: "you went the direction of modifying the clothing to match the body, you cant do that ... never ever
do this." It has happened again and again. **Never change a garment by warping, pulling, pushing or reshaping its
mesh around the character model**: no edge raised or lowered to follow a fold of the body, no band dipped into a
hollow, no vertices moved to cover or uncover skin, no surface bent to dodge a clip.

**This applies to how a garment is made, not only to how it is fixed.** The user, 2026-12-17, on the Crosswind
leotard, whose armholes and neckline were traced on the skin: "even the neck area looks like you're cutting around
rather than making a smooth oval/circular opening ... I do not understand why you keep violating this mandate." A
garment is designed and cut as a garment, then put on the body. The body only tells you its size and where it sits.

- **No edge, opening or seam may take its shape from the body.** An outline made of points pressed onto the skin, an
  armhole that follows the armpit's folds, or a neckline set at heights read off the neck all break this rule, as much
  as moving vertices does. So does a method that does this by design, even one that passed in game. Don't inherit it.
- **Make the garment whole first, then cut its openings as shapes a maker would cut.** For example: a neckline is a
  smooth oval or circle (a centre, two radii and a tilt: an oval cylinder through the garment, so it is an oval seen
  along the cut and rises over the shoulders with the cloth), an armhole is one leaning flat cut, and a window is a
  rounded rectangle. The released tanks (Mosh Pit, Hello Owlie) do this: a closed tube, its arm gaps closed like a
  sleeve cap, cut by planes. Place each shape by its own few numbers, chosen from the design.
- **Check every opening against its shape before showing it.** Measure how far its edge strays from that shape, in
  mm: a flat cut from its plane, an oval from its oval seen along the cut, a window from its rounded rectangle. An edge that wanders in and out with the body is wrong, however it looks worn.
- **Fix a fault in an opening by changing the shape's numbers.** Never adjust the edge to suit the body near it.

Every change to a garment, and every fix for something the body does to it, starts with one question, asked in
these words: **"What would a real tailor do?"** Then:

- **Look at the garment off the body first.** Render the piece alone (no body), from every side and from above, and
  describe what a tailor would see on the table. If it has a shape no one could cut, press or sew (a spike, a dent,
  an edge that follows the spine), it is wrong, however it looks worn.
- **Answer with what a maker can change**: the pattern (cut a piece taller or wider, re-draft the line and drape it
  again), the construction (a facing, a dart, a stay, a closure), the choice of garment (a different rise, length or
  cut), or another garment worn with it (a thong, a slip, a lining). Never with the mesh's shape bent to the body.
- **Say the tailor's answer to the user before doing it**, in a line: what a tailor would do and why.
- If the only fix left is to bend the garment to the body, stop and put the alternatives to the user.

## The reference image is a guide, not a spec to copy 1-to-1

The reference image supplied for an outfit is a rough guideline. A strict 1-to-1 replication may not be compatible
with Baldur's Gate 3's body models and animations, so it is not the goal. Match the look and spirit as closely as the
game allows. It is fine to drop a piece or change it substantially when the reference can't work in game (it clips
through the animations, fights the body's hidden regions, or can't be skinned). **Check with the user first**: say
which piece, why it can't work, and what you propose instead, then wait. Never drop or substantially change a piece
on your own. Where the reference can be matched, still build to it, and to the user's source image over the painted
reference pack (`source-outranks-pack`).

## How the session works: do the work yourself

The user, 2026-12-12: no delegation of work to subagents, and no choosing of models or effort for them. Sessions
ground on a piece with no real improvement while the work was split across briefs and reports. This replaces the
2026-12-08 rule (plan, delegate, check).

- **Do the work in the main session**: planning, design, modelling, drafting, scripts, renders, diagnosis.
- **Two checks by fresh eyes are the only delegated activities**: the `garment-reviewer` agent, given only the
  item's renders and the body area's measurements (garment review, question 4), and the fresh agent that checks the pieces file before Blender work
  (`docs/pieces-file.md`, "The inspector"). Neither does any of the work.
- **The pattern-from-description experiment is the one exception**, and only when the user asks for it: its blind
  tailor and machinist run as `docs/pattern-from-description.md` says, and every message to them is shown to the user
  first.
- **Check your own result** before it reaches the user: read the numbers, look at the renders, run the garment review.
- **Before a second attempt at a fault**, look up how an earlier outfit of ours solved it (`references/made-before.md`
  in the outfit skill), and look the fault up in our own table, `references/failure-modes.md` there, by the words of
  what you see.
- **A fault from the fresh-eyes reviewer is not yours to fix unasked**: stop at once and put its findings to the user
  (garment review, question 4). The three attempts below are for faults you find yourself.
- **Stop at 3 failed attempts** on one fault: stop, and tell the user the status, what was tried, and the options (an
  alternate design or route), then wait. No tangible improvement between attempts counts as a failed attempt.
- Saving the workbench `.blend` is one writer at a time.

## Intake: core components, then references the user picks, then build

The order when a new outfit source image arrives (the user, 2026-12-12):

1. **Decompose the outfit into its core components**, as they map onto Larian's character model:
   - chest wear: shirt, blouse, tee, jacket, the top of a dress
   - leg wear: skirt, shorts, trousers, the skirt of a dress
   - hose and footwear: hose, stockings, leggings, leg warmers, shoes, boots, heels
   - accessories: headwear (hat, headband), chokers, gloves, arm bands, leg bands and other ornaments attached to
     the body. Leggings can belong here instead, depending on how they join the main outfit.
2. **Look every component up before proposing how to build it**: our released outfits
   (`.claude/skills/bg3-outfit-blender/references/made-before.md`), then Larian's garments and the studied mods in the
   parts catalogue (`python tools/catalog/find.py "<word>"`, `--mod vanilla` for Larian's) and Larian's garments by
   item name (the skill's `references/modelling.md`, "Finding a game garment by the item's name").
3. **Present the closest matches to the user as the reference items to build against**: for each component, the
   candidates with their pictures, where each comes from (ours, Larian's, a mod's) and whether it may be reused or
   cut from, or only studied. Say so when a component has no match, and what was searched.
4. **The user chooses** the reference for each component. Never pick one silently. The choice is the piece's `route`
   in the pieces file.
5. **Only when nothing is found, or the user selects none,** make the component from scratch in Blender and/or
   Marvelous Designer, by the tight-or-hanging rule in stage 1 of the outfit skill.

Method: stage 1 in `.claude/skills/bg3-outfit-blender/references/stages.md`.

## Building a garment piece: our own passed recipe, a real garment, or Marvelous Designer

Before modelling any piece, its route is chosen by the user from the references found at intake (the section above).
Offer them in this order:

1. **A recipe from one of our publicly released outfits for this kind of piece** (the user, 2026-12-12, after the Tangerine Tide tee:
   "if we have successfully created a particular piece before, we should automatically know how to re-create it").
   Look the piece up in `.claude/skills/bg3-outfit-blender/references/made-before.md` first. A new design of that kind
   reruns the recipe (a copy of its script) with new numbers; a variant of the same garment lifts the shipped mesh.
   Name the outfit and the script. Each piece's route goes in the pieces file, and `python outfit.py made-before
   --pieces <pieces.json>` must pass before any piece is modelled (`docs/pieces-file.md`).
2. Cut from a similar existing garment (Larian's or another mod's, named).
3. When neither exists: a piece that hangs is drafted, sewn and draped in Marvelous Designer first, then fitted. A
   tight piece (tee, fitted top, leggings) is a shell of the body area by the method of the nearest recipe in
   `made-before.md`, with its creases painted (the user, 2026-12-13); it is not draped.

Never invent a new way to generate a cloth piece in code around the body (a grid pushed off the skin, openings cut by
fields); a recipe in `made-before.md` is not that. An outfit that is only in the repo, unreleased, is not an approved recipe
(the user, 2026-12-12). For a piece that hangs, don't rule MD out to save time (the user,
2026-12-08, after the Harlequin Body Type 2 waistcoat). When a fault appears, check how the outfits in `made-before.md`
solved it before changing route. Methods: `.claude/skills/bg3-outfit-blender/references/marvelous-designer.md` and
`pattern-drafting.md`.

**Marvelous Designer problems we have already solved are in one look-up**: `failure-modes.md` (same folder),
section "Marvelous Designer". Six tables in the order of the work: the bridge, solver and files; making and sewing
the pieces; placing them; draping and settling; measuring a drape; bringing the drape in. Each row is what you see,
the cause, the fix, and where the detail is. Use it three ways:

- **Before each step in MD, read that step's table** (a screenful: `Grep` for its `### ` heading and read to the
  next). Most rows are traps that cost a drape to find and nothing to avoid: the solver is back on the GPU after
  every load, a position call is ignored unless the style is set after it, a seam can't join part of an edge.
- **When MD does something unexpected, search the section before a second attempt**, by the words of what you see
  ("springs back", "sews nothing", "NVIDIA", the call's name). Say which row you found, or that none matched and
  what you searched. A row tagged "bench" was seen on one run: trust it, but read the result back.
- **A row marked open has no fix.** Don't retry it: tell the user and put the alternatives (another construction,
  paint it, a game mesh).

When a new MD problem is solved, add its row the same day (symptom, cause, fix, source, one line each), and when one
of the open rows is solved, rewrite it. A fix that isn't in the table will be found again the slow way.

## Textures: prefer the image model, and ask first

The user, 2026-12-11: garments textured only by our code look flat and plain, too clean beside Larian's own clothes
(the Harlequin suits against Lady Whitburn's coat). The ones that read as real cloth (Mosh Pit, Kunoichi) had
image-model textures. So prefer image-model textures to improve a garment's appearance: material swatches with grain,
small flaws and uneven sheen, and painted wear over the whole garment (creases, folds at the joints, rubbed edges,
slight grime in hollows, stitching). Not only a few folds at the joints. Patterns, piping and lines stay drawn by our
code so they stay exact. Method: `.claude/skills/bg3-outfit-blender/references/painted-textures.md`.

**Discuss it with the user first; never apply it on your own.** At the texturing stage (or when proposing a refresh of
an existing outfit), suggest it: which pieces, what kind of wear and how much (worn-in, not battered, unless the outfit
calls for it), what stays drawn by code, the estimated image-call cost, and any alternative. Wait for the user's word
before making calls or changing maps. Words: "painted on" means flat detail drawn into the texture instead of
modelled; "image-model textures" means surfaces the image model produces.

## Garment review: before showing any change to a garment

After every change to a garment's mesh, and before showing a render, a clay sheet or a build, review it from the
built mesh. A good render or a passing gate is not this check, and a question without a real answer is a fault: fix
it first. The four questions and their rules are written once, in `docs/garment-review.md`: could it exist, does it
fit as this garment would, is each piece constructed, and fresh eyes. Read its sections 1 to 4 before the first
garment change of a session; a hook prints them again after a context summary.

- **Fresh eyes** is the `garment-reviewer` agent, given one item's renders and the measurements of the body area it
  fits, never the source picture, your table or your opinion. **When it reports a fault, stop: tell the user what it
  found and change nothing** until the user has said which findings they agree with (the user, 2026-12-12).
- Write the review in `projects/<item>/review/audit.md` (`python outfit.py audit <item> --new`, then `--stamp`).
  `outfit.py build` warns and `deploy` refuses while it is missing or older than the mesh; `--skip-audit` only on
  the user's word.

## Repository rules

- Use `python`, PowerShell, pathlib and subprocess argument lists. Quote paths
  with spaces. No shell is needed to invoke Divine from Python.
- `outfit.json` and `art/` are authored source. `src/` and `dist/` are generated.
  Preserve module UUIDs, template UUIDs and localization handles across updates.
- `tools/external/`, `dirs.json`, paks and `reference/game/` are ignored. Keep
  Larian assets, third-party extracted mods and downloaded binaries out of Git.
- Always strip metadata from images, without asking: every PNG or JPEG that
  enters the repo or ships (reference sheets, review renders, icons, logos,
  gallery images, scans). Run `python outfit.py strip-metadata <files or folders>`.
  It drops C2PA, generator records, EXIF, XMP and text chunks and keeps the
  pixels and colour profile byte for byte. Before a commit, `python outfit.py
  strip-metadata --check projects docs` must report 0. The builder strips the
  publish logo as it copies it into the pak.
- Pose checks run every animation set that wears the mesh, automatically: on a HUM_F fit, the elf's own idle, walk,
  run and sprint as well as the human's (`anim_poses.loop_files` in `tools/anim_poses.py`). They differ enough to
  clip in one and not the other. A human-only result is not a pass, and a missing loop is an error, not a skip.
- Start with `python outfit.py doctor --run`. For Python/build changes, run
  `python -m unittest tests.test_outfits -v`. For changes involving conversion or
  package formats, run `python tools/smoke_test.py` too.
- Use portable Blender via `python outfit.py blender` or tools/bin/blender.cmd.
  Its BG3 exporter uses the native Divine.exe; a .cmd wrapper is not its addon path.
- Check inheritance against local game data. Do not invent root-template UUIDs,
  equipment race GUIDs, combat parents or body compatibility. Record factual
  discoveries in docs; keep full extracts only in reference/game/.
- `docs/developer-handbook.md` is a diary to write to, never reading to load (the user, 2026-12-12): don't read
  it in to find a method; the skills and docs hold what was kept. Where a skill cites a handbook entry, that names
  the evidence: act on the skill's text, and open the entry only to check that evidence. Keep it as the running record of what you learn about
  making outfits: discoveries, tips and tricks, dead ends, tooling quirks, and how
  the user likes to work. Add an entry when you learn something, not at the end of
  the task, because context summaries drop the details. Keep entries short and
  dated, and link the evidence (a validation.md section, commit, file or
  measurement) rather than copying it. The handbook is the inbox for revising the
  skills in `.claude/skills/` and the docs: when an entry is folded into one, mark
  where it went instead of deleting it. The `handbook-fold` skill is the method
  for folding; propose a fold to the user before editing the skills.
- Do not give camp clothes an AC or change their vanity slot. Armour inherits
  a verified combat parent unless the authored manifest deliberately overrides AC.
- Public LSX compiles to LSF; Mods/<Module>/meta.lsx stays LSX. English localization
  must use identical text and handles in the module XML and global LOCA.
- Never erase an unowned or linked src directory. Generated outputs must stay
  inside the selected project. LSLib skips paths with dot-prefixed ancestors, so
  use `build-` for temporary staging directories.
- Workspace setup and builds do not require changing the user's game profile.
  Deploy each test build once it is checked, without asking (the user, 2026-11-26); preserve existing
  mods, keep backups and refuse while the game is running. Publishing waits for the user's word.
- The toolchain smoke check is not evidence that an outfit works in game. Verify
  fit, skinning, materials, race/body coverage and dyes in game before calling an
  authored outfit finished.
