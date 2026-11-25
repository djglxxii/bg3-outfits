# Y2K Street Outfit — Shadowheart turnaround

Superseded: the user rejected the Shadowheart renderings and selected a different
character from four screenshots. Use the [current screenshot-based sheet](Y2K-Street-360-Tpose-prompt.md).

The user subsequently supplied a different face/fringe reference. See the
[v2 face revision](Y2K-Shadowheart-360-Tpose-v2-edit.md) for the edited likeness.
This record describes the original native Blender renders, which are preserved.

Created 2026-11-25 with the repository's native Blender character-render workflow.
This is a render of game assets and authored outfit meshes; no image-generation
prompt or screenshot reconstruction was used.

| File | Size | Treatment |
| --- | --- | --- |
| `Y2K-Shadowheart-360-Tpose.png` | 3840 × 1536 | Four orthographic native-mesh renders, labelled FRONT, LEFT, BACK, RIGHT |
| `Y2K-Shadowheart-360-Tpose-1920x1080.png` | 1920 × 1080 | Whole sheet resized to 1920 × 768, centred with 156 px black bars |

Character: **Echo Shadowheart**, from the latest save at the time of inspection,
`Garlorn-4525126131040__AutoSave_0`, 2026-11-25 08:51 Eastern Standard Time.
Her native Shadowheart head and black braided hair are resolved through the
installed More Hirelings Companions visual. Her saved selections are Pallid -1
skin, Black Neutral hair and Elf Green A eyes. Makeup uses index 8, intensity 0.8.

Outfit: current `HUM_F.glb` from `y2k-tee`, `y2k-jeans` and `y2k-accessories`, with
their current preview albedo/normal maps and authored physical maps. These show
the authored default white tee, grey cargo jeans, white/taupe sneakers, brown
oval sunglasses and gold waist chain. Pose: horizontal straight arms and native
Neutral_B facial pose. The character and clothes are identical between views;
only the orthographic camera and its matching studio lights move.

Renderer: portable Blender 4.5.14, Cycles HIP, 128 samples, denoising, AgX Medium
High Contrast at -0.25 exposure. The source scene, scripts, per-view renders,
face preview, resolved presets, source hashes and measurements live under ignored
`reference/game/y2k-promo/`; `provenance.json` is the detailed source record.
`render_turnaround.py -- --final` renders the native views using the portable
Blender wrapper; `finish_sheet.py` composes the master and letterboxed copy.

See the [save identity and validation record](../../review/Shadowheart-capture.md).
Both outputs are opaque sRGB PNGs with metadata stripped. Full-body framing and
direction/scale consistency were checked; 85 repository unit tests passed.
User likeness review remains pending.

Blender lighting, skin, hair, eyes and lens shading approximate BG3, with static
hair springs and cloth. This artwork is not an in-game capture or proof of fit,
animation or body coverage in game. The saved game and installed mods were not
changed.
