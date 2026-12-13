---
name: bg3-outfit-blender
description: >-
  Author Baldur's Gate 3 clothing and armour art in Blender for this repository's outfit pipeline:
  planning a garment, fitting it to the vanilla body references, transferring skin weights, UV
  unwrapping, painting BG3 texture maps (BM/NM/PM/MSK) and dye masks, exporting GLB/GR2, checking the
  mesh before export, then building, deploying and testing with outfit.py, and releasing it (item
  icons, the mod.io thumbnail and listing, the Larian Toolkit sync, Publish Local audits). Use it
  whenever the user works on an outfit's mesh, .blend, weights, UVs, textures, materials or export;
  starts a new outfit or adds a body (HUM_F, HUM_M, GTY_F...); asks for an icon or thumbnail brief,
  a mod.io listing or a Toolkit sync for an outfit; or reports clipping, stretching, invisible or
  flat-looking items in game, or Divine/GR2/build errors about meshes, even if they don't name
  Blender.
---

# BG3 outfit art in Blender

This skill sequences the repo's art pipeline and adds a pre-export check. It does not restate the
repo docs, which are the source of truth and are updated after each in-game test.

## First, every time: the garment review

**After every change to a garment's mesh, and before showing any render, clay sheet or build, review it as a real
garment.** The rules, the table, the record and the evidence are in `docs/garment-review.md`: read that file now, and
again after a context summary. A render that looks right, a clean crossing
count or a passing gate is not this review.

1. **Design: could it exist?** Could it be cut and sewn, would a garment designer do it this way, does every piece
   have a job, does it read as the garment it is meant to be, how does she put it on.
2. **Fit: does it sit as this garment would?** Hanging pieces fall from what holds them and lie on the tape-measure
   line across hollows (`mdsew.hull_depth`, at most 5 mm [mine] inside the hull); skin-tight pieces show the form
   under them; ribbons and ties hang.
3. **Construction: one row per piece.** Held by, over/under at each overlap and what holds the two there, thickness,
   edge finish, where each cord ends; then how the garment opens. Read each row off the built mesh.
4. **Fresh eyes.** Look at the raking-light close-ups yourself (`tools/render_raking.py`). The `garment-reviewer`
   agent (seamstress, tailor, costume designer) sees one item alone with the body area's measurements, never the source
   (`docs/garment-review.md` §4).

Write it in `projects/<item>/review/audit.md`: `python outfit.py audit <item> --new` for the form, `--stamp` when
every heading is answered. `outfit.py build` warns and `deploy` refuses while it is missing, unfinished or older than
the mesh. A question without a real answer is a fault: fix it before showing anything.

## Read before starting

- `AGENTS.md`: the hard rules (preserve UUIDs and handles, no Larian assets in Git, camp clothes have no AC, deploy when the user asks).
- `docs/outfit-art-workflow.md`: the stage checklist, map conventions, see-through materials, the Primal Furs skinning lessons.
- `docs/windows-workflow.md`, the "Fit and skin original art" and "Paint textures" sections: export names, settings, body prefixes, `material.json`.
- `docs/validation.md`: what has been proven in game and what has not. Read the section for the outfit you're touching.
- `references/mod-patterns.md` when planning a new outfit: what six well-made mods do (shaders, dye coverage, triangle budget, rigid parts, body coverage) and which of it needs builder work. The evidence is in `docs/third-party-mod-study.md`.
- The project's `README.md` and `outfit.json`, and any memory notes about the outfit.

If this skill and the docs disagree, follow the docs and fix the skill.

## How this skill is laid out

This file is the map: each rule in one line, each stage in a few. The full text, the numbers and the evidence are in
`references/`. Before a stage, read its section in `references/stages.md` and the stage guide it names. When a rule
here is not enough to act on, open the file it points to; don't work from the one line alone. After a context
summary, read this file again.

## Working with the user

Full text, with the user's words: `references/working-with-the-user.md`.

- One stage at a time: show the result, wait for the go-ahead.
- Agree the plan (stage 1) before modelling.
- Camp clothing is the default; never ask about armour unless the user does.
- Check hip-hung pieces against the hands before the plan promises them (`references/accessories.md` §1).
- Save the `.blend` after every step.
- Say where every number comes from; label your own choices [mine] until the user confirms them.
- Run long jobs in the background and say what is running.
- Install each checked test build without asking (game closed, backup, verify, Toolkit sync). Publishing waits for
  the user's word.
- Keep the loop short: profile any run past two minutes before the next change.
- Record what the user said, and only that. "Let's move on" is not a pass.
- Write a technique into the skill or a library, not only the outfit's script.
- Redoing an item: back up the workbench, keep the old pieces as `v1_`, freeze what reads them, keep the UUIDs.
- When a property keeps causing faults, or the base can't hold a detail, say so and offer the design change.
- When the user says a fix made no difference, believe them: prove it shipped, reproduce their picture (camera, pose).
- Don't add a part the user didn't ask for to hide a fault. Offer the smallest route first.
- Ask again how the pieces should be offered once the first build has been worn in game.
- When splitting a costume into items that work apart needs new parts, name that cost before building it.
- An outfit is finished only when checked in game on every body it supports.
- Review a garment against the form it should show, not only against defects (`docs/garment-review.md` §2).

## Lessons that hold on every outfit

Full text and evidence: `references/lessons.md`. Read it at stage 1 of every outfit.

Making the garment:
- Name the 3D object first: say what object the piece is and its few numbers, build that, then fit it.
- Find an existing example (Larian's or a mod's, searched by item name) before building a new kind of garment.
- A real garment first; draft and drape (Marvelous Designer) only when there is none.
- An outer garment (coat, jacket) is part of the item it is worn over, never its own item in another slot.
- Fix the pattern, not the vertices.
- Drape in the pose you skin: the game's rest pose, arms down.
- When the folds are the look, let a cloth tool make them.
- A separate thing is made separately, at its real size, then put on.
- Cloth hangs; it does not stick to the skin. Whole tube first, then flat-cut openings.
- A worn piece keeps its own smooth shape, not the body's facets.
- Measure a piece's own property on the built mesh before calling it right.
- What hangs falls from what holds it and moves with it: ribbons, ties, tails.
- A strap grows out of the edge piping it meets.
- Build what is detachable as its own object; paint what lies in the surface.
- Every cloth piece has thickness and closed edges (`docs/garment-review.md` §3).

Reading the reference:
- The reference is a guide, not a template: the design must match, exact edge positions give way to a sound object.
- The picture shows the garment worn, not as made: read design facts from it, never a surface.
- Rate every feature by its evidence: seen, inferred, how such garments are made, a guess, an art choice.
- Coarse to fine: construction, main sizes, edge curves, material, wrinkles.

Bodies and motion:
- Everything follows what it sits on, part by part (weights and, on another body, motion).
- What must stay under a surface is built from that surface's own vertices.
- Everything at one place moves alike: stacked layers share one weight field and one move.
- Things with their own size keep it on a body of about the same size; on a much smaller body they scale together.
- A body isn't a scaled copy of another: measure each region.

Testing:
- Measure against a baseline, never against zero.
- Test what the game does, not a stand-in for it: its own loops, the elf's and the human's both.
- Reproduce the user's own view before changing anything.
- Make an A/B in game decide something: extremes first, each named, how to read each outcome written first.
- Read what the game reads: the built DDS and GR2, not a preview.

## Tools

- **Blender**: portable 4.5 LTS only. Run `python outfit.py blender <file.blend>` (interactive) or `tools\bin\blender.cmd --background <file.blend> --python-exit-code 1 --python <script.py> -- <args>` (headless). The wrapper sets repo-local config, so the BG3 addon (`io_scene_dos2de`) and its native Divine path are present. Don't use `--factory-startup`; if you have to, rerun `tools/configure_blender.py` afterwards.
- **Blender MCP** (`mcp__blender__*`): drives the user's open Blender. The user must start it from the N panel ("MCP for Blender" tab, then "Start MCP Server"). `execute_blender_code` runs arbitrary Python in their session, so save before using it. Follow the server's own instructions: look nodes up by type, read enum values before setting them, take a viewport screenshot after changes.
- **bg3-data MCP**: use it for vanilla lookups (stats parents, root templates, equipment races). Don't use its deploy or game-restart tools here; they rewrite `modsettings.lsx`. Use `python outfit.py deploy`.
- **Vanilla assets**: `python outfit.py reference --package Models --search HUM_F_ARM_Leather` lists them. Extracts stay under `reference/game/`.

## Scripts and libraries

Stages 3 to 7 are headless scripts under `tools/` (`create_`, `skin_`, `uv_`, `texture_`, `export_`) on
the libraries in `scripts/`. The library for each stage, the conventions later stages rely on (always pass
`--`, `--save`, left-first pairs, `build-` caches, one piece list per item) and how to start a new outfit from the
nearest one: `references/pipeline-scripts.md`. Read it before writing one.

| Stage | Library | Guide |
|---|---|---|
| 2b Draft | `patternlib.py`, `mdsew.py`, `mdlib.py` | `pattern-drafting.md`, `marvelous-designer.md` |
| 3 Model | `meshlib.py`, `toplib.py`, `shoelib.py` | `modelling.md` |
| 3-4 Layers | `layerlib.py` | `modelling.md` |
| 4 Skin | `skinlib.py` | `skinning.md` |
| 5 UV | `uvlib.py` | `uv-layout.md` |
| 6 Texture | `texlib.py`, `foldlib.py` | `texturing.md`, `folds.md` |
| 7 Export | `exportlib.py`, `lodlib.py` | `blender-recipes.md` §4 |
| 11 Release | `iconref.py` | `release.md` §1 |

## Stages and their gates

Do not move past a stage until its gate passes. Every gate includes the garment review at the top of this file
(`docs/garment-review.md`); from stage 3 on, `python outfit.py audit <item>` must report it current before the
stage's result is shown. **Read the stage's full section in `references/stages.md` before starting it:** the lines
below only name the stage and its gate.

- **0. Project.** `python outfit.py new <slug> --name "<Name>" --kind <kind>`; a `bundle.json` for several items.
   Never write UUIDs or handles by hand.
- **1. Plan.** Core components first (chest, legs, hose and footwear, accessories), each looked up in `made-before.md` and the parts catalogue, the matches shown, the user picks the references; from scratch only when none. The object inventory with the user, then the pieces file written from it and checked by a fresh agent (`docs/pieces-file.md`), hangs or skin tight per garment, bodies, slot, materials, layers,
   dye channels, masks, shader, map size, the route for each cloth garment, an example for each new kind of piece.
   Gate: the user confirms the plan.
- **2. Reference scene.** `python outfit.py reference --bodies HUM_F --blend`; the workbench in
   `reference/game/workbench/<outfit>.blend`, on the reference body's own armature.
- **2b. Draft** (only a cloth garment with no real garment to start from). Measure, draft, pattern sheet, sew and
   show alone, put on and adjust, bring in thick. Gate: the user approves the sheet, the drape alone, the drape worn.
- **3. Model.** `references/modelling.md`. Gate: each piece's own property measured, zero crossings, clearances in
   range, `check_garment.py` clean, the garment review current, the user approves the clay.
- **4. Skin.** `references/skinning.md`. Gate: no new clipping or crossings in the pose tests and the game's own
   loops, against rest, on the human's and the elf's loops both, in one run
   (`anim_poses.loop_files`).
- **5. UV.** `references/uv-layout.md`. Gate: zero overlap, zero-area faces and flips; density at or above the floor.
- **6. Textures and material.** `references/texturing.md` (or `painted-textures.md`), `art/material.json`. Gate:
   the texture report clean, the NM carries cloth, review renders saved, the user approves.
- **7. Export.** `scripts/exportlib.py`, then `tools/make_lods.py`. Gate: `check_garment.py` has no FAIL in the
   export scene, the GLB reads back as expected, each WARN explained.
- **8. Build.** Bump the version, `python outfit.py build <slug>`. Gate: the build succeeds and the listing has
   the banks. A garment-review warning here is a fault to fix, not to pass over.
- **9. Deploy and test in game.** `python outfit.py deploy <slug>`, game closed. It refuses without a current
    garment review; `--skip-audit` only on the user's word. The user checks it in game.
- **10. Record.** `docs/validation.md`, the project README, the handbook: what the user actually confirmed.
- **11. Release.** `references/release.md`. Briefs, listing, Toolkit sync, Publish Local audit. The user publishes.

Adding a body to a finished outfit: `references/other-bodies.md`, and the section of that name in
`references/stages.md`.

## Checks

`scripts/check_garment.py` is read-only; it restores the pose and never saves. Its options and how to read its
results: `references/stages.md`, "The pre-export check".

- **Pre-export** (`--garment HUM_F_ARM_<Module>_Body`): structure, material and UVs, weights, geometry, fit and
  eight test poses. FAIL breaks the builder, Divine or the game; WARN is a documented risk to explain to the user.
  A workbench scene fails the export-trap checks by design; they must pass in the export scene.
- **Construction** (`--construction --pieces A,B,C --hanging A [--cords C]`), on the workbench pieces before they
  are joined: the measurable rows of the garment review. Per piece: the share with a back layer and its thickness,
  raw open edges (an edge lying on another piece is reported as a seam), how far a hanging piece lies inside the
  body's tape-measure line, and cord ends that reach nothing. All warnings: each goes into `review/audit.md` with
  its answer. Its limits are [mine]. A cord finished in one piece with its knot, and a piece round one limb, are
  not judged well by it; say so in the review.

```powershell
tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python .claude\skills\bg3-outfit-blender\scripts\check_garment.py -- --construction --pieces <A,B,C> --hanging <A> --json projects\<item>\review\construction-check.json
```

## Limits of this pipeline

The builder makes skinned meshes that share one material per body, with their distance versions (LODs) when the mesh file holds them (`docs/windows-workflow.md`, "Distance versions (LODs)"; right in game on Y2K 1.0.0.20, though the game's switching between levels isn't proven). Meshes named by a suffix can take a second material: see-through glass (`glass_suffix`; Y2K's lenses, working in game), the wearer's own skin (`skin_suffix`; the Sock Hop legs, working in game, with a tiefling twin from `SKIN_TWINS`) and a two-sided copy of the item's material (`two_sided_suffix`) (`docs/windows-workflow.md`, "Paint textures"). It copies the parent's full race map, replacing only the fitted bodies (merged 2026-11-20), and gives a fitted race that has a `DefaultParent` the zero `ParentRace` entry the game needs (2026-11-24). In game on Derethee 1.0.0.26–1.0.0.28, elf, tiefling and half-elf females wore the HUM_F mesh, and other bodies the parent's vanilla look. It packs the mod.io logo from one PNG in `art/modio/` and syncs the build into a Larian Toolkit workspace (`python outfit.py toolkit`). It makes a custom inventory icon from one PNG in `art/icon/`, and one for a `loot.json` container from `art/container-icon/` (`docs/windows-workflow.md`, "Custom inventory icons"; built 2026-11-20, working in game since Derethee 1.0.0.26), or keeps the vanilla icons without them. Bodies that read the same texture files share one DDS set (merged 2026-11-20), so a refitted body costs only its GR2s. It maps meshes flagged Cloth for the game's cloth simulation (`docs/windows-workflow.md`; built 2026-11-19, swinging in game since Dorothy 1.0.0.8), with the garment's own cloth colliders from `art/cloth_collider.json` (arm capsules working in game since Dorothy 1.0.0.10), its `ClothParams` from `art/cloth.json` and a proxy named `<mesh>_Proxy` (the Sock Hop skirt, passing in game since 1.0.0.15; `references/cloth.md`). Whether a body has cloth is its GLB's choice, so one item can have cloth on some bodies and not on others (Derethee's half-orc). It does not make:
- several materials per item, apart from the suffixed ones above
- forced dye presets
- virtual-texture or VertCut shaders

Don't promise these. Each needs builder work first (`bg3outfits/`). `references/mod-patterns.md` §2 says how the studied mods do each one. Cloth meshes with LODs are untested, and the builder refuses them. For research, the installed universal-modder plugin has a field note on these:
`~/.claude/plugins/marketplaces/universal-modder/knowledge/games/baldur-s-gate-3/custom-outfits-visuals-materials-cloth-icons.md`.
It uses a different, Collada-based pipeline, so treat it as leads to verify, not settings to copy.

## References

Stage guides (read the one for the stage you are on):
- `references/stages.md`: every stage, what to settle, its gate; the pre-export check.
- `references/made-before.md`: released outfits' pieces, by kind. Stage 1 looks here first.
- `references/modelling.md`, `skinning.md`, `uv-layout.md`, `texturing.md`: stages 3 to 6.
- `references/pattern-drafting.md`, `marvelous-designer.md`: stage 2b, drafting and draping; `docs/drape-tools.md`
  for the tools' quirks.
- `references/painted-textures.md`: stage 6 when the look comes from the user's image model.
- `references/release.md`: stage 11, icons, thumbnail, listing, Toolkit sync, Publish Local audit.
- `references/pipeline-scripts.md`: the per-outfit scripts, the libraries and their conventions.

Rules and how the user works:
- `docs/garment-review.md`: the garment review. The only place its rules are written.
- `references/lessons.md`: the lessons above in full, with their evidence.
- `references/working-with-the-user.md`: the working rules above in full.

By kind of garment (read at stage 1 when the outfit has one):
- `references/close-fitting.md`: skin-tight garments (leotards, leggings, tight tops).
- `references/trousers.md`: trousers and wide legs.
- `references/cloth.md`: parts the game simulates, from tails to full skirts.
- `references/footwear.md`: shoes, boots and heels.
- `references/accessories.md`: glasses, chains, headwear, jewellery, hip-hung gear.
- `references/straps-and-hardware.md`: straps looped on rings, chains of eye pins, clips and tabs, and what they cost.
- `references/other-bodies.md`: carrying a finished outfit to another body.

Technique:
- `references/garment-details.md`: the checklist of small details that make clothing read as cloth (stages 1 and 6).
- `references/folds.md`: creases where the body bunches the cloth, stages 3 to 6.
- `references/reference-matching.md`: replicating an outfit from a picture; `docs/reference-pack-workflow.md` for
  the reference pack; `docs/pieces-file.md` for the pieces file written at intake.
- `references/mod-patterns.md`: what well-made mods do, and which of it needs builder work.
- `references/blender-recipes.md`: tested bpy snippets (weights, posing, the export scene, LODs).
- `references/failure-modes.md`: symptom, cause, fix. Read it as soon as something goes wrong.

Read-only scripts (system Python): `scripts/inspect_build.py` (GLBs, DDS headers, the deployed pak),
`scripts/nm_bands.py` and `scripts/nm_region.py` (a normal map's folds and weave, per panel or body region).
