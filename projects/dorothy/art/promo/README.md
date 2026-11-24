# Derethee promotional image

## Four-view T-pose sheet from screenshots

`Derethee-360-Tpose.png` is a generated reconstruction of four in-game screenshots,
with the character changed from a relaxed standing pose into a T-pose. Its master
is 1983 × 793; the 1920 × 1080 copy fits the full sheet on a black canvas.

The [reusable workflow](../../../../docs/screenshot-turnaround-workflow.md) records
the source screenshot order, exact original prompt, an adaptable prompt, review
steps and the 1080p export recipe. This sheet was made with image generation;
the Blender renders below use separate processes.

## Companion idle renders

`Derethee-Shadowheart-idle-1920x1080.png` and
`Derethee-Karlach-idle-1920x1080.png` show the current ensemble and red boots on
the original companion models. Shadowheart wears HUM_F and Karlach HUM_FS.
Both are 1920 × 1080, using their character-specific peaceful standing idle
animations. Lighting, character shading and static cloth approximate the game.
See [the source and validation notes](../../../../docs/companion-promotional-renders.md).

The rejected initial face materials have been replaced with colour and physical
maps evaluated from the installed skin/body/eye shaders, their original maps and
origin presets. Karlach now uses her cat-eye masks. The facial pose is native
Neutral B, without manual jaw closure. `Derethee-companion-faces-review.png`
shows close-ups for likeness review. In-game lighting and subsurface scattering
are still not reproduced exactly.

## Serelith studio reference

`Derethee-Serelith-studio-1920x1080.png` is the full-body, 1080p studio reference
requested for a fairly accurate representation of the in-game outfit. It uses
Serelith Moonspire's saved head (Seria from Elven Head Pack), curly pigtails from
Tav's Hair Salon, saved auburn/green-eye selections, and the actual authored
Derethee ensemble and red-boot meshes and texture maps.

It is a Blender reconstruction. Skin, eye, hair and jewelry shaders approximate
the game, and the static pose does not reproduce game cloth simulation. It has
been compared with the recovered saved portrait and the outfit screenshots;
Serelith herself still needs comparison in the running game.

The source scene, script, extracted assets, and provenance record remain under
ignored `reference/game/serelith/`. See `docs/serelith-capture.md`.

## Earlier generic character render

`Derethee-modio.png` is the 2560 × 1440 sRGB master. The JPEG is a smaller
upload copy of the same image. Both show the full character in a T-pose with
auburn braided pigtails, the corset ensemble and red boots.

Rendered in native portable Blender 4.5.14, using the current authored
`dorothy-outfit/art/mesh/HUM_F.glb` and `dorothy-red-boots/art/mesh/HUM_F.glb`,
their dye-mixed texture previews, and local game character assets:

- Body: `HUM_F_NKD_Body_A`, from `Models.pak`.
- Head: `HUM_F_NKD_Head_D`, from `Models.pak`.
- Hair: `HAIR_HUM_F_GnomeCut_Long_C_Spring`, from `Models.pak`, tinted auburn.
  Its two ponytail bone chains are posed outward so the braids remain visible
  behind the shoulders. The local Shared Hair bank identifies this visual as
  `e751073f-08ed-35ef-ba3c-3f31ce8ddba9`.

The source workbench, extracted game meshes and textures, local render script,
and drafts remain under ignored `reference/game/`; no game source assets are
included here. The local renderer is
`reference/game/promo-derethee/render_promo.py`, run with portable Blender against
`reference/game/workbench/dorothy.blend` and `-- --final`. It does not save the
workbench. This is a Blender promotional render, not an in-game screenshot or
an in-game fit check.
