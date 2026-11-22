# Derethee companion promotional renders

Requested on 2026-11-20: separate Shadowheart and Karlach images wearing the current
ensemble and red boots, preferably in their normal camp idle stance. Both images
are 1920 × 1080 PNGs under `projects/dorothy/art/promo/`:

- `Derethee-Shadowheart-idle-1920x1080.png`
- `Derethee-Karlach-idle-1920x1080.png`

These are local Blender reconstructions using the original companion head/hair
meshes and authored outfit meshes. Shadowheart uses HUM_F; Karlach uses HUM_FS
with her original tiefling body, horns, tail and body metalwork. Meshes and
character textures were extracted from this installation's packages into ignored
`reference/game/companion-promo/`. No extracted assets belong in Git.

The sampled animations are the character-specific
`HEL_F_Rig_Shadowheart_DFLT_IDLE_Still_Peace_01` and
`TIF_FS_Rig_Karlach_DFLT_IDLE_Still_Peace_01`, at 1 second. These establish a
peaceful standing idle; their exact selection by the camp's animation controller
has not been verified in the running game. Facial poses start with each head's
`DFLT_EMOT_Pose_Neutral_B`, with no manual jaw adjustment. The boots are placed
on the floor.

The ensemble and boots use the current authored GLBs, dye-mixed albedo previews,
OpenGL normal previews and physical maps. The source scene and renderer remain
in the ignored reference folder, together with source hashes in `provenance.json`.
Virtual texture extraction through LSLib recovered the original hair-accessory
and mouth maps. Karlach's body tattoo selection is index 4, intensity 0.8, on the
four-column, five-row body atlas. Character hair and eye colours follow the
installed origin material presets.

## Face correction after user review

The user rejected the initial faces. Those images used simplified skin tinting,
the wrong makeup atlas, a circular pupil for Karlach, and manual jaw closure.
Backups of the rejected images and scenes remain in ignored
`reference/game/companion-promo/pre-face-fix/`.

The revised renderer evaluates the installed `CHAR_Skin_Head_v3`,
`CHAR_Skin_Body` and companion eye deferred pixel shaders using extracted texture
maps, companion material overrides and origin presets. The local NumPy evaluator
is `bake_face_shader.py`; its output maps are under `baked-faces/`, `baked-bodies/`
and `baked-eyes/`. Body virtual textures are sampled from the extracted original
layers, bypassing only the runtime page-table lookup and residency feedback.
The interpreter retains the colour, makeup, pigmentation and physical-map
calculations. Eye colour is baked at a front-facing view, without view-dependent
parallax. Karlach uses her actual cat-eye masks. Face/body colours now use the
same game preset calculations. Native AG normal decoding was corrected as well.

Some missing legacy default bindings remain neutral fallbacks: an inactive
wrinkle map, white non-skin base and inactive body dirt override. These are
recorded by `prepare_shader_assets.py`; they are not replaced with invented art.

Lighting and subsurface scattering still approximate BG3. Karlach's tail and body
metalwork use simplified materials. Hair springs and garment cloth simulation
are static. These images do not establish in-game fit, animation or body coverage;
the game, save files, profile and mod packages were not changed.

Validation: both final PNG dimensions and opacity checked, full-body framing
visually inspected, and 70 repository unit tests passed. The render scenes use
portable Blender 4.5.14, Cycles HIP, 128 samples and denoising.
