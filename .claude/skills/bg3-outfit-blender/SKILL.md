---
name: bg3-outfit-blender
description: >-
  Author Baldur's Gate 3 clothing and armour art in Blender for this repository's outfit pipeline:
  planning a garment, fitting it to the vanilla body references, transferring skin weights, UV
  unwrapping, painting BG3 texture maps (BM/NM/PM/MSK) and dye masks, exporting GLB/GR2, checking the
  mesh before export, then building, deploying and testing with outfit.py. Use it whenever the user
  works on an outfit's mesh, .blend, weights, UVs, textures, materials or export; starts a new outfit
  or adds a body (HUM_F, HUM_M, GTY_F...); or reports clipping, stretching, invisible or flat-looking
  items in game, or Divine/GR2/build errors about meshes, even if they don't name Blender.
---

# BG3 outfit art in Blender

This skill sequences the repo's art pipeline and adds a pre-export check. It does not restate the
repo docs. They are the source of truth, and they are updated after each in-game test.

## Read before starting

- `AGENTS.md`: the hard rules (preserve UUIDs and handles, no Larian assets in Git, camp clothes have no AC, deploy only on request).
- `docs/outfit-art-workflow.md`: the stage checklist, map conventions, see-through materials, the Primal Furs skinning lessons.
- `docs/windows-workflow.md`, the "Fit and skin original art" and "Paint textures" sections: export names, settings, body prefixes, `material.json`.
- `docs/validation.md`: what has been proven in game and what has not. Read the section for the outfit you're touching. Some art folders are left in a mixed state on purpose (Neon).
- `references/mod-patterns.md` when planning a new outfit: what six well-made mods do (shaders, dye coverage, triangle budget, rigid parts, body coverage) and which of it needs builder work. The evidence is in `docs/third-party-mod-study.md`.
- The project's `README.md` and `outfit.json`, and any memory notes about the outfit.

If this skill and the docs disagree, follow the docs and fix the skill.

## Working with the user

- Go one stage at a time. Show the result (a render, the check report, a number) and wait for the go-ahead before the next stage. The user has asked for this pace on previous outfits.
- Agree on the plan (stage 1) before modelling. Bodies, slot and dye channels change everything downstream.
- Save the `.blend` after every step. Blender has crashed mid-session before and lost unsaved work.
- An outfit is not finished until it has been checked in game on every body it supports. A clean build or check report is not that check. Don't call an item done on its own evidence.

## Tools

- **Blender**: the portable 4.5 LTS only. Run `python outfit.py blender <file.blend>` (interactive) or `tools\bin\blender.cmd --background <file.blend> --python-exit-code 1 --python <script.py> -- <args>` (headless). The wrapper sets repo-local config, so the BG3 addon (`io_scene_dos2de`) and its native Divine path are present. Don't use `--factory-startup`; if you have to, rerun `tools/configure_blender.py` afterwards.
- **Blender MCP** (`mcp__blender__*`): drives the user's open Blender. The user must start it from the N panel ("MCP for Blender" tab, then "Start MCP Server"). `execute_blender_code` runs arbitrary Python in their session, so save before using it. Follow the server's own instructions: look nodes up by type, read enum values before setting them, take a viewport screenshot after changes.
- **bg3-data MCP**: use it for vanilla lookups (stats parents, root templates, equipment races). Don't use its deploy or game-restart tools here; they rewrite `modsettings.lsx`. Use `python outfit.py deploy`.
- **Vanilla assets**: `python outfit.py reference --package Models --search HUM_F_ARM_Leather` lists them. Extracts stay under `reference/game/`.

## Stages and their gates

Do not move past a stage until its gate passes.

**0. Project.** Run `python outfit.py new <slug> --name "<Name>" --kind <camp|camp-boots|leather|chainmail|plate|robe|gloves|head|cloak>`. Never write UUIDs or localization handles by hand. For several items in one mod, add a `bundle.json` (see `projects/neon-campwear`, `projects/primal-furs`).

**1. Plan.** Agree on these with the user:
- the bodies to support
- the slot
- each part and its material (knit, leather, fur...)
- how it layers with other items
- which parts take which dye channel
- which body regions the garment hides (`mask_slots`)

Mask only regions the mesh actually covers. Otherwise the body vanishes with nothing drawn there.

Settle these in the plan too (`references/mod-patterns.md` §1):
- **Shader.** Use `CHAR_BASE_AlphaTest_2S` when the camera can see inside the garment (skirts, open sleeves, collars, hoods). The studied mods use two-sided shaders even for opaque cloth.
- **Dye regions.** Give every part a dye channel unless the user wants it fixed. The studied mods leave no texel undyed.
- **Other bodies.** The builder maps only fitted bodies, and the fallback for the others is unverified, so tell the user which races will need a check. For several bodies, plan one topology refitted per body, so one texture set serves all.

Gate: the user confirms the plan.

**2. Reference scene.** Run `python outfit.py reference --bodies HUM_F --blend`, then build a working scene in `reference/game/workbench/<outfit>.blend`. That folder is git-ignored, because the scene contains the vanilla body. Use the reference body's own `Armature`. Its bones carry the vanilla export order, and a new armature would not. Gate: the body and armature open, and the armature is in Pose Position.

**3. Model.** Follow `docs/outfit-art-workflow.md` §2:
- 4–7 mm off the body, and at least 1–2 mm between layers
- fabric bridges hollows and does not sink into them
- no gaps or floating trims
- edges of about 1 cm at joints
- fit to body landmarks, not to the reference image's scale
- spend triangles on silhouette and hard trim. Bake wrinkles, seams and weave into the NM. The studied Char mods use 3,000–9,000 triangles per piece; this repo's garments have run at 22,000–46,000.

Gate: `check_garment.py` reports no self-intersecting faces, and the rest-pose offsets look right (below).

**4. Skin.** Transfer weights from the body directly beneath each part. Use the Data Transfer recipe in `references/blender-recipes.md`. Then:
- smooth the weights across hanging panels (skirts, flaps)
- bind stiff parts (heels, soles, hat brims, circlets, buckles, plates) to one bone with one influence (recipes §2a)
- limit each vertex to 4 influences and normalize
- parent the garment to the armature, with one Armature modifier

Gate: the check script's pose tests (walk, stride, sit, arms raised and forward, pelvis tilt, twist and contrapposto) show no new clipping compared with rest. Show the user the worst pose.

**5. UV.** Follow §3:
- every face has UV area
- no overlaps when detail is baked
- at least 1,300 texels/m at 2048
- seams placed by hand where the garment has real seams

Gate: the check script reports zero-area faces, overlap % and density.

**6. Textures and material.** Follow §4:
- BM is sRGB, with AO baked in. Where dye applies it is greyscale: the studied mods' BMs have saturation ≤ 0.02 and carry shading and detail only.
- NM uses `bg3-ag` packing with DirectX green. Invert Blender's green.
- PM is R metal, G roughness, B white.
- MSK holds the dye channels.
- Body pieces at 2048. Hats, shoes and gloves at 1024, small trims at 512.

Put `shader`, `normal_encoding`, `colors` and `mask_slots` in `art/material.json`. Use `CHAR_BASE_AlphaTest_2S` for fur or fringe, and fill the colour under clear alpha. Preview with the Standard view transform (AgX washes colours out) through a material that flips green. Gate: review renders at front, back and three-quarter views, plus close-ups, saved under `projects/<slug>/review/`.

**7. Export.** Export from a scene holding only the garment and its armature, both visible. Use the export recipe in `references/blender-recipes.md`. Write `projects/<slug>/art/mesh/<BODY>.glb` (one format per body). The committed `art/source/<BODY>.blend` must not contain the vanilla body. Gate: `check_garment.py` reports no FAIL in the export scene.

**8. Build.** Run `python outfit.py build <slug>`, then `python outfit.py list projects/<slug>/dist/<Module>.pak`. Bump `version` before every test deployment, so the Mod Manager shows which build is loaded. Gate: the build succeeds and the listing has the visual, material and texture banks under `Content/[PAK]_<Module>/`.

**9. Deploy and test in game.** Only when the user asks, and only with BG3 closed: `python outfit.py deploy <slug>`. Items arrive in the tutorial chest; an old save may need a fresh one. Ask the user to check on every supported body:
- visible when worn
- fit while walking, running, sitting and in combat
- body hiding
- each dye channel
- close-up in a dialogue camera

**10. Record.** Add what was learned to `docs/validation.md` and the project README: facts verified in game, open problems, current file state. Add new failure causes to `references/failure-modes.md` here.

## The pre-export check

`scripts/check_garment.py` is read-only. It restores the pose and never saves.

It checks:
- **Structure:** one Armature modifier, the armature visible, unique bone export order, no other unparented meshes on the same skeleton in the scene, and `ls_properties` set to LOD 0, distance 0, not rigid, no cloth.
- **Material and UVs:** one material, UV area on every face, overlaps, texel density.
- **Weights:** every vertex weighted, at most 4 influences, normalized.
- **Geometry:** degenerate and self-intersecting faces. Vertex and triangle counts are reported as metrics.
- **Fit**, when a `*_NKD_Body` mesh is in the file: rest offsets, faces turned toward the body, and clipping in eight test poses.

Run it headless:

```powershell
tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python-exit-code 1 --python .claude\skills\bg3-outfit-blender\scripts\check_garment.py -- --garment HUM_F_ARM_<Module>_Body --json projects\<slug>\review\garment-check.json
```

Run it in the live session through the Blender MCP:

```python
ns = {"__name__": "bg3_check_garment"}
exec(open(r"C:\src\Outfits\.claude\skills\bg3-outfit-blender\scripts\check_garment.py").read(), ns)
print(ns["format_report"](ns["check"]("HUM_F_ARM_<Module>_Body")))
```

How to read the results:
- **FAIL** means the builder, Divine or the game is known to break on it. Fix it before exporting.
- **WARN** is a documented risk that can be deliberate. Two examples:
  - A rolled rim or a two-sided fur card faces the body on purpose.
  - Clipping under a masked body region doesn't show in game.

  Explain each warning to the user rather than "fixing" it blindly.
- **Pose tests** count vertices more than 1.5 mm inside the body. Compare each pose with rest. A jump in one pose usually means weights from the wrong bone. In the past, a skirt weighted to the spine let the seat come through in the idle stance.
- **Workbench vs export scene:** a workbench scene usually FAILs the export-trap checks (hidden armature, loose parts bound to the same skeleton). That's expected. Those checks must pass in the export scene.

## Limits of this pipeline

The builder makes one skinned mesh with one material per body, a single LOD and the vanilla inventory icon. It does not make:
- cloth physics
- several meshes or materials per item, including skin pieces under footwear
- race-map entries for bodies you didn't fit
- custom icons
- forced dye presets
- virtual-texture or VertCut shaders

Don't promise these. Each needs builder work first (`bg3outfits/`). `references/mod-patterns.md` §2 says how the studied mods do each one. LOD chains aren't on this list: the studied mods ship a single LOD at distance 0, as the builder does. For research, the installed universal-modder plugin has a field note on these:
`~/.claude/plugins/marketplaces/universal-modder/knowledge/games/baldur-s-gate-3/custom-outfits-visuals-materials-cloth-icons.md`.
It uses a different, Collada-based pipeline, so treat it as leads to verify, not settings to copy.

## References

- `references/blender-recipes.md`: tested bpy snippets for weight transfer, weight smoothing, rigid parts, posing, the export scene and GLB export, and preview.
- `references/failure-modes.md`: symptom → cause → fix, for in-game, Divine, builder and Blender problems. Read it as soon as something goes wrong.
- `references/mod-patterns.md`: what well-made Toolkit mods do, split into what works in today's pipeline and what needs builder work.
