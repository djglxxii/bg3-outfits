---
name: bg3-character-render
description: >-
  Render a Baldur's Gate 3 character wearing one of this repository's outfits, in Blender, for
  promotional images: an origin companion (Shadowheart, Karlach...) or the user's own character read
  from a save. Covers choosing the character and the body, extracting their head, hair, body parts,
  materials and idle animation from the installed game (virtual textures included), reading a save's
  appearance read-only, baking skin, face and eye colour from the game's own shaders, posing from the
  game's idle and face poses, hiding the body regions the outfit masks, lighting, rendering, the likeness
  review, and recording provenance. Use it whenever the user asks for a promo image, a render or picture of
  a companion or their character wearing an outfit, the example character for a mod.io thumbnail or gallery,
  or a fix to such a render's face, eyes, skin or pose, even if they don't name Blender.
---

# BG3 characters wearing an outfit, rendered in Blender

This skill turns an authored outfit and a game character into a still image: the character's own
head, hair and body parts from the installed game, the outfit's own meshes and textures, posed with
the game's idle animation and rendered in Blender. Derethee's renders are the worked examples:
Shadowheart and Karlach in camp idle (`docs/companion-promotional-renders.md`), and the user's own
character Serelith from a save (`docs/serelith-capture.md`). Facts about the game data are in
`references/character-data.md`.

A render is a Blender reconstruction. It shows the outfit's art on a real character; it is not a game
capture, and it is never evidence of fit, skinning, cloth or body coverage in game. Say so in every
record, and don't present it as a screenshot.

**Gallery pictures and turnarounds are in-game shots now** (the `bg3-ingame-photos` skill, 2026-12-06). The user
found the Blender faces looked wrong, and players read generated pictures as fake: don't offer a render with a face
for a mod page unless the user asks for one.

## Working with the user

- Agree first on: the character, the outfit items and their dyes, the pose (camp idle, or a neutral
  studio stance with the arms clear of the clothes), the framing (full body; a face close-up for the
  likeness review), the size (1920 × 1080 for mod.io) and the background.
- Show the face close-up before the final render. Likeness is what the user judges hardest: they
  rejected the first companion faces, which used flat skin tints and the wrong makeup atlas
  (2026-11-20). Faces baked from the game's own shaders replaced them.
- Run long renders in the background and say what is running. A 128-sample Cycles frame at
  1920 × 1080 takes minutes; previews run at 24 samples and half size.
- **Judge the character on the outfit before the head work.** Render the body in the outfit's colours with the
  character's skin first, and show it. The user turned Nym Orlith down for Pop Princess after her head, hair and skin
  were rebuilt: "I don't like her skin tone with this outfit" (2026-12-03). The order is my suggestion [mine].
- **Ask how accurate the picture must be before reconstructing a head.** For a mod.io cover the user took a painted
  figure made from a body render and the character's saved portrait ("these thumbnails don't have to be accurate"):
  one paint pass, no head, hair or shader work (the outfit skill's `references/release.md` §1).
- The user's thumbnail format puts an example character wearing the outfit beside each item on its own,
  named (`docs/windows-workflow.md`, "Release on mod.io"). A render can supply that character.

## Ground rules

- **Read-only on the game and saves.** Never change a save, the profile (`modsettings.lsx`), the Mods
  folder or a pak. Copy a save's `.lsv` before reading it.
- **Extracts stay local.** Everything taken from the game or from other authors' mods goes under the
  ignored `reference/game/` (`companion-promo/`, `serelith/`, `save-inspection/`). Nothing extracted
  goes into Git; finished images go to `projects/<slug>/art/promo/`.
- **Other authors' assets.** A player character often wears mod heads or hair (Serelith: Elven Head
  Pack, Tav's Hair Salon). Before an image with them is published, tell the user and credit those mods, by the
  name and author in each mod's own files (the outfit skill's `references/release.md` §2).
- **Record provenance.** Write `provenance.json` beside the scene: source paths and hashes for the
  outfit files, the extracted assets and their packages, the pose and its time, the renderer and
  samples, the limitations, and what was checked.

## Stages

Go one stage at a time and show the result.

**1. Character.** Decide whose body the outfit sits on:
- A human-shaped origin on Body Type 1 (Shadowheart, a half-elf) uses the HUM_F reference body and
  the outfit's `HUM_F.glb`.
- Karlach uses her own tiefling Body Type 3 body (`TIF_FS_NKD_Body_A`), tail and body metalwork, with
  the outfit's `HUM_FS.glb`.
- The user's own character: read the save (stage 2) for race, body type, head, hair, colours and
  makeup.
- A game NPC: find her visual from her name (`references/character-data.md` §3a).

A body the outfit isn't fitted to shows the vanilla look in game. Don't render the outfit on it.

**2. Assets.** Extract into the character's folder under `reference/game/`, converting GR2 to glTF
(`-e flip-uvs`) and animations to DAE with Divine (`references/character-data.md` §1):
- the character banks: origin presets, the head bank, the hair bank, the body bank
- meshes: head, hair, and any body parts (horns, tail, metalwork)
- the idle animation (`<RACE>_Rig_<Name>_DFLT_IDLE_Still_Peace_01`) and the head's neutral face pose
  (`<PREFIX>_Head_<Name>_Rig_DFLT_EMOT_Pose_Neutral_B`)
- the textures the materials bind, including virtual textures through LSLib (§2)

For a save, identify the character from three places that must agree before anything is extracted:
the party position in `SaveInfo.json`, the character and creator in `Globals.lsf`, and the
character-creation name and appearance owner in its NewAge component data (§3). The save's own
portrait is the likeness reference.

**3. Materials.**
- **The outfit:** the texture script's preview albedo (the dye mix applied) and preview normal from
  the item's `reference/game/workbench/build-<outfit>-tex/` cache, with `art/textures/PM.png` (R metal,
  G roughness). Cut alpha at 0.5 for cut-out shaders.
- **Skin, face and eyes: bake them from the game's own shaders**, with the character's material and
  origin presets, into colour and physical maps (§4). Don't tint flat colours by eye. The face
  shader binds the shared (SHR) makeup atlas, not the universal one; the eye shader binds its own
  region, parts and iris-normal maps (Karlach's cat eyes).
- **Normal maps in `bg3-ag` packing:** X from alpha, Y from 1 − green (DirectX to OpenGL), and blue
  straight into Blender's normal map. The game decodes blue as `2B − 1`; an extra `0.5 + 0.5B` remap
  put bright artefacts on Karlach's face.
- **Atlases:** the body tattoo atlas is 4 columns by 5 rows, the head makeup atlas 4 by 4; makeup uses
  the head's first UV map; the eyelash texture's green channel is its opacity (§5).
- Hair, horns and metalwork can stay simplified; name what was simplified in the provenance.

**4. Body and pose.**
- Hide the body regions the outfit's items mask, as the game does: remove faces whose `COLOR_0`
  green codes are all in the masked set (Derethee: knees 15, shins 36, feet 150).
- Pose every rig from the idle at a chosen time (1 s for Derethee), parents first
  (`companion-promo/pose.py`; the tracked `tools/anim_poses.py` does the same for the reference bodies,
  with root motion removed; the outfit skill's `references/blender-recipes.md` §3a). Pose the
  head rig with the neutral face pose added under `Head_M`. A native neutral pose needs no manual jaw
  fix.
- A character's own world idles (`<RIG>_WRLD_DFLT_CUST_<Name>_...`) have more attitude than the camp idle, but may look
  away or at the floor throughout: turn the head to another pose's about its own joint, carrying everything under it.
  Larian's key-art poses (`KeyArt_<RIG>_<Name>_Pose_A`) are action poses and hide an outfit (Minthara, 2026-11-29;
  `reference/game/minthara-promo/render_minthara.py`, `headfrom=`).
- Stand the boots on the floor: move the whole group by the lowest boot vertex.
- Hair springs and cloth stay static. A studio stance with the arms slightly clear of the outfit
  avoids arm-into-garment contact that the game's cloth would solve.

**5. Light and render.** Derethee's companion setup, to start from (`render.py`):
- a dark neutral cyclorama, world colour (0.40, 0.44, 0.50) at strength 0.25
- key, fill and rim disk area lights (330, 165 and 240 W)
- an orthographic three-quarter camera; full body at 1920 × 1080, face at 720 × 720
- Cycles on the GPU (HIP on this machine), 128 samples and denoising for finals, 24 at half size for
  previews; AgX Medium High Contrast at −0.25 exposure

The outfit skill's review renders use the Standard view transform, because AgX washes colours out.
Compare the outfit's colours in the promo render with its approved review render before the final.

**6. Review.**
- Faces first: the face close-up beside the portrait or a game screenshot the user supplies.
- Then the full frame: dimensions, opacity, the whole body in frame, the outfit's dyes as approved,
  no skin showing where the items mask it, no clipping visible at this pose.
- Show the user, and record what they approved.

**7. Record.** Update the character's doc in `docs/` (what was rendered, from which sources, the
limits) and the scene's `provenance.json`. Add a handbook entry for anything learned about the game's
characters, materials or shaders.

## The scripts (local, not yet in Git)

The Derethee renders were made with scripts that live beside their extracts in the ignored
`reference/game/` folders. They are research code with the characters' names and texture hashes
written in; read them as worked examples, and copy into a new folder for another character.

| Script | What it does |
| --- | --- |
| `companion-promo/prepare.py` | extracts the character banks to LSX and indexes their records |
| `companion-promo/extract_assets.py` | extracts meshes and idle animations; GR2 to glTF and DAE |
| `companion-promo/read_vt.ps1` | lists and exports virtual-texture tiles through LSLib's .NET API |
| `companion-promo/prepare_shader_assets.py` | resolves shader defaults, character overrides and origin presets to textures |
| `companion-promo/bake_face_shader.py` | evaluates the installed deferred shaders into colour and physical maps |
| `companion-promo/pose.py` | samples an animation DAE through the glTF joint hierarchy |
| `companion-promo/render.py` | assembles the scene, poses it and renders (`--karlach`, `--head`, `--final`) |
| `serelith/build_studio.py` | the player character's studio scene |

When the companion work is finished, these should move into `tools/` with the names and hashes made
arguments, so the method survives a cleanup of `reference/game/`. Ask the user first.

## Limits

- Lighting, subsurface scattering, hair and eye refraction are Blender approximations of BG3's.
- The face shader interpreter covers the straight-line instructions of the installed shaders it was
  written for; a different shader version needs checking.
- The eye maps are baked from a front view, with no parallax or animated emission.
- Whether the camp's animation controller picks the sampled idle hasn't been checked in game.
