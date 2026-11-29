"""Review sheet for the Aerobics Instructor Outfit's pieces in the workbench (Workbench engine, never saves).

    python tools/render_aerobics_review.py --out=<sheet.png> --pieces=AER_Leotard[,AER_Belt,...] [--panels=leotard|belt]
        [--before=tools/create_aerobics_leotard.py[,more.py]] [--heat=AER_Leotard]
        [--region-tint=AER_Leotard:1=r,g,b/2=r,g,b] [--blend=reference/game/workbench/aerobics.blend]
        [--checker=<cells> --panels=uv] [--textured=<dir> --pm=<PM.png> [--samples=48] [--grey=<f>]
        [--light=front] [--body-cloth=1] [--plain=<r>] --panels=textured|shading|groin-seat|lower-front]

Runs the portable Blender itself (the scripts in --before run first in the same session, so a generator's
unsaved result can be reviewed), renders each panel, then composes the sheet with Pillow and labels each panel.
--heat colours that piece by its offset off the skin: 1 mm red, 2.5 yellow, 4 green, 5.5 cyan, 7 blue.
Panels from one sheet row share a height. A seventh view value cuts the scene with the camera's near clip at that
distance in front of the target (the A-pose arm beside the torso).
--textured=<dir> renders the pieces in Cycles with three area lights and a preview material: preview_albedo.png (the
dye-mixed colour) and preview_normal.png (OpenGL) from <dir>, roughness and metalness from --pm=<PM.png>
(tools/texture_aerobics_leotard.py writes all three; render_dorothy_review.py's method). Near-cut views are skipped
there: Cycles draws a near-clip section as the inside of a closed solid. --grey=<f> swaps the dye colour for a grey:
the albedo's luminance times f (0.5 is about the user's dark test dye), so folds and lines show as they do in game.
--light=front swaps the three-light rig for a small key just above the camera (the in-game character panel);
--light=feet lowers it onto the feet and lower legs, with a faint light from below for the tread (the footwear);
--light=head raises it to the head (the sweatbands);
--light=even lights the waist and the feet alike (two suns and a brighter world), to compare two items' colours;
--textured2=<dir> --pm2=<PM.png> --pieces2=<a,b,...> puts a second item's maps on those pieces (--panels=belt-shoes);
--body-cloth gives the bare body the cloth's grey gloss (pass --pieces without the garment to see its shape).
--plain=<roughness> draws the pieces with no maps at all (a generator's unsaved result has no UVs yet).
--select=<name>[|<name>] renders only the panels whose names contain one of these; --denoise=0 turns Cycles'
denoiser off (with more --samples, to tell a denoiser smudge from the maps).
--head=<stem> adds one of the heads the HUM_F fit is worn with (reference/game/workbench/build-aerobics-sweatbands/heads/
<stem>.gltf: its face and ears), treated like the body (the sweatbands: --panels=sweatbands --head=HUM_F_NKD_Head_B).
--cut-body=150[,36] deletes the body's faces wholly in those hide-region codes (150 feet, 36 shins), as the item's
masks hide them in game (the sneakers: --panels=sneakers --cut-body=150; the warmers: --panels=warmers
--cut-body=150,36).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGION_DEFAULT = {"AER_Leotard": {1: (0.86, 0.24, 0.52), 2: (0.72, 0.18, 0.44), 3: (0.97, 0.78, 0.88),
                                  4: (0.25, 0.35, 0.9)},
                  "AER_Belt": {1: (0.42, 0.22, 0.78)},
                  "AER_Buckle": {1: (0.56, 0.36, 0.92), 2: (0.36, 0.18, 0.70)},
                  "AER_Slider": {1: (0.56, 0.36, 0.92)},
                  # the sneakers: base upper, overlay panel (a cooler white), its step wall, the collar roll
                  "AER_SneakerUpper": {1: (0.93, 0.93, 0.91), 2: (0.84, 0.88, 0.97), 3: (0.50, 0.53, 0.62),
                                       4: (0.96, 0.89, 0.80)},
                  "AER_SneakerSole": {5: (0.97, 0.97, 0.95), 6: (0.40, 0.40, 0.43), 7: (0.66, 0.66, 0.64),
                                      8: (0.55, 0.45, 0.38)},
                  "AER_SneakerFacings": {9: (0.86, 0.90, 0.98)},
                  "AER_SneakerEyelets": {11: (0.42, 0.42, 0.48)},
                  "AER_SneakerLaces": {12: (1.0, 1.0, 1.0)},
                  "AER_SneakerTongue": {17: (0.95, 0.95, 0.93), 10: (0.97, 0.97, 0.95)},   # padded top, its tag
                  # (off-white like the cupsole, the user's pick 2026-11-23)
                  # the leg warmers: rolls, cuff (a deeper pink), the turned top edge and lining, the bottom's
                  "AER_LegWarmer": {13: (0.93, 0.42, 0.60), 14: (0.82, 0.30, 0.50), 15: (0.98, 0.74, 0.84),
                                    16: (0.70, 0.26, 0.46)}}

# name: (direction from target to camera, target, ortho scale, resolution, colour mode[, near cut])
PANEL_SETS = {
    "leotard": [
        ("front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("offset front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "VERTEX"),
        ("offset back", (0, -1, 0), (0, 0, 1.22), 0.72, (400, 620), "VERTEX"),
        ("neckline", (0.15, 1, 0.35), (0, 0.08, 1.42), 0.26, (380, 380), "MATERIAL"),
        ("armhole, arm cut", (1, 0.1, 0.05), (0.12, 0.0, 1.40), 0.28, (380, 380), "MATERIAL", 0.05),
        ("shoulder from above", (0.2, 0.05, 1), (0.1, -0.02, 1.50), 0.24, (380, 380), "MATERIAL"),
        ("scoop", (0.15, -1, 0.2), (0, -0.07, 1.36), 0.30, (380, 380), "MATERIAL"),
        ("hip and leg line", (1, 0.25, 0.05), (0.13, 0.0, 1.10), 0.30, (380, 380), "MATERIAL"),
        ("groin", (0.35, 1, -0.1), (0.04, 0.06, 1.02), 0.20, (380, 380), "MATERIAL"),
        ("crotch from below", (0, 0.45, -0.89), (0, 0.0, 0.96), 0.18, (380, 380), "MATERIAL"),
        ("seat", (0.25, -1, -0.05), (0.03, -0.08, 1.03), 0.26, (380, 380), "MATERIAL"),
        ("cleft from below", (0.1, -0.7, -0.7), (0, -0.06, 0.98), 0.14, (380, 380), "MATERIAL"),
        ("section x 0 (side)", (1, 0, 0), (0, 0, 1.18), 0.62, (380, 380), "MATERIAL", 0.0),
    ],
    # The leg-opening rework (2026-11-22): the groin and hip close up, front to side.
    "groin": [
        ("front", (0, 1, 0), (0, 0, 1.04), 0.30, (380, 380), "MATERIAL"),
        ("front, from below", (0, 1, -0.35), (0, 0.02, 1.00), 0.24, (380, 380), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.05), (0.03, 0.0, 1.05), 0.32, (380, 380), "MATERIAL"),
        ("groin", (0.35, 1, -0.1), (0.04, 0.06, 1.02), 0.20, (380, 380), "MATERIAL"),
        ("side, hip", (1, 0.12, 0.03), (0.10, 0.0, 1.07), 0.32, (380, 380), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.05), (0.03, 0.0, 1.07), 0.34, (380, 380), "MATERIAL"),
        ("crotch from below", (0, 0.45, -0.89), (0, 0.0, 0.96), 0.18, (380, 380), "MATERIAL"),
    ],
    # Stage 3b. "{FY}" and "{BY}": the belt's front and back centre y, read from stage3b-belt.json.
    "belt": [
        ("front", (0, 1, 0), (0, 0, 1.20), 0.40, (400, 400), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.20), 0.40, (400, 400), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 1.20), 0.40, (400, 400), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.20), 0.40, (400, 400), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.20), 0.40, (400, 400), "MATERIAL"),
        ("buckle", (0, 1, 0.04), (0, "{FY}", 1.2025), 0.075, (380, 380), "MATERIAL"),
        ("buckle from above", (0.55, 0.65, 0.55), (0, "{FY}", 1.2025), 0.075, (380, 380), "MATERIAL"),
        ("buckle from below", (0.35, 0.75, -0.55), (0, "{FY}", 1.2025), 0.075, (380, 380), "MATERIAL"),
        ("section x 0, front", (1, 0, 0), (0, "{FY}", 1.2025), 0.06, (380, 380), "MATERIAL", 0.0),
        ("slider", (0, -1, 0.04), (0, "{BY}", 1.2025), 0.075, (380, 380), "MATERIAL"),
        ("slider from the side", (0.75, -0.6, 0.25), (0, "{BY}", 1.2025), 0.075, (380, 380), "MATERIAL"),
        ("section x 0, back", (1, 0, 0), (0, "{BY}", 1.2025), 0.06, (380, 380), "MATERIAL", 0.0),
        ("belt edge at the side", (1, 0.15, -0.45), (0.115, 0.0, 1.20), 0.10, (380, 380), "MATERIAL"),
    ],
    # Stage 5, with --checker=<cells>: the seams and the texel density on the garment.
    "uv": [
        ("front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "TEXTURE"),
        ("side", (1, 0, 0), (0, 0, 1.22), 0.72, (400, 620), "TEXTURE"),
        ("back", (0, -1, 0), (0, 0, 1.22), 0.72, (400, 620), "TEXTURE"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "TEXTURE"),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "TEXTURE"),
        ("side seam, arm cut", (1, 0.05, 0.05), (0.12, 0.0, 1.27), 0.26, (380, 380), "TEXTURE", 0.05),
        ("shoulder seam from above", (0.2, 0.05, 1), (0.1, -0.02, 1.50), 0.20, (380, 380), "TEXTURE"),
        ("neckline", (0.15, 1, 0.35), (0, 0.08, 1.40), 0.24, (380, 380), "TEXTURE"),
        ("crotch from below", (0, 0.45, -0.89), (0, 0.0, 0.96), 0.18, (380, 380), "TEXTURE"),
        ("seat and gusset seam", (0.1, -0.7, -0.7), (0, -0.06, 0.98), 0.16, (380, 380), "TEXTURE"),
        ("buckle", (0, 1, 0.04), (0, "{FY}", 1.2025), 0.075, (380, 380), "TEXTURE"),
        ("slider", (0, -1, 0.04), (0, "{BY}", 1.2025), 0.075, (380, 380), "TEXTURE"),
    ],
    # With --textured: the torso's shading up close, lit like the game's character light (key high on the left
    # front), to tell the mesh's own shading from the NM's (2026-11-22, the in-game abdomen banding).
    "shading": [
        ("torso front", (0.0, 1, 0.05), (0, 0.06, 1.24), 0.36, (420, 520), "MATERIAL"),
        ("torso three-quarter", (0.55, 0.8, 0.1), (0.02, 0.06, 1.24), 0.36, (420, 520), "MATERIAL"),
        ("torso side, grazing", (1, 0.25, 0.05), (0.02, 0.04, 1.22), 0.40, (420, 520), "MATERIAL"),
        ("lower front", (0.15, 1, -0.05), (0, 0.07, 1.08), 0.30, (420, 520), "MATERIAL"),
    ],
    # With --textured (and --grey for the user's dark test dye): the groin and seat up close, for the in-game
    # patterns there (2026-11-22, 1.0.0.2: blotches over the groin, a line down the seat's centre).
    "groin-seat": [
        ("groin, front", (0, 1, -0.05), (0, 0.07, 1.04), 0.26, (420, 420), "MATERIAL"),
        ("groin, three-quarter", (0.55, 1, -0.05), (0.02, 0.06, 1.04), 0.26, (420, 420), "MATERIAL"),
        ("seat, back", (0, -1, 0.08), (0, -0.09, 1.07), 0.28, (420, 420), "MATERIAL"),
        ("seat, back three-quarter", (-0.45, -1, 0.1), (0, -0.09, 1.07), 0.28, (420, 420), "MATERIAL"),
    ],
    # With --textured --grey --light=front: the abdomen below the bust to the groin, as the in-game character panel
    # shows it (2026-11-22, 1.0.0.3: "below the belt I don't understand what we're seeing").
    "lower-front": [
        ("lower front", (0.12, 1, 0.06), (0, 0.08, 1.15), 0.36, (420, 520), "MATERIAL"),
        ("three-quarter, +x side", (0.55, 1, 0.06), (0.02, 0.07, 1.15), 0.36, (420, 520), "MATERIAL"),
        ("three-quarter, -x side", (-0.45, 1, 0.06), (-0.02, 0.07, 1.15), 0.36, (420, 520), "MATERIAL"),
    ],
    # With --textured: the leotard's gloss, whole and up close, one row per roughness candidate (2026-11-23, the
    # user: "I want it less shiny").
    "gloss": [
        ("front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("torso three-quarter", (0.55, 0.8, 0.1), (0.02, 0.06, 1.24), 0.36, (420, 620), "MATERIAL"),
    ],
    # With --textured: the belt's gloss (2026-11-23, the user: "Perhaps make the belt shinier").
    "belt-gloss": [
        ("front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("belt, three-quarter", (0.7, 0.7, 0.12), (0.02, 0.0, 1.20), 0.36, (420, 620), "MATERIAL"),
        ("belt and buckle", (0.25, 1, 0.1), (0.02, "{FY}", 1.2025), 0.12, (420, 420), "MATERIAL"),
        ("slider", (0.3, -1, 0.15), (0, "{BY}", 1.2025), 0.09, (420, 420), "MATERIAL"),
    ],
    # With --textured: the maker's badge on the back keeper (plan §27, 1.0.0.27). The workbench is mirror-handed: flip the
    # sheet left to right to read it as the game shows it.
    "badge": [
        ("keeper", (0, -1, 0.15), (0, "{BY}", 1.2025), 0.075, (640, 640), "MATERIAL"),
        ("keeper from the side", (0.6, -0.8, 0.2), (0, "{BY}", 1.2025), 0.09, (520, 520), "MATERIAL"),
        ("back", (0, -1, 0.05), (0, 0, 1.20), 0.40, (520, 520), "MATERIAL"),
    ],
    # With --textured: the leotard's fabric texture from far to texel-sized close-ups (2026-11-23, the user: "add
    # some texturing to the leotard so it doesn't look like plastic"). The close-ups are about 0.29 mm a pixel.
    "knit": [
        ("front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("torso three-quarter", (0.55, 0.8, 0.1), (0.02, 0.06, 1.24), 0.36, (420, 620), "MATERIAL"),
        ("hip close-up", (0.6, 0.8, 0.05), (0.09, 0.05, 1.12), 0.12, (420, 420), "MATERIAL"),
        ("under the arm, side seam", (1, 0.05, 0.05), (0.12, 0.0, 1.30), 0.14, (420, 420), "MATERIAL"),
    ],
    # With --textured (and --grey): the side seam from the armhole to the leg line (2026-11-23, in game: "a slight
    # zigzag seam running down both sides underneath the arms").
    "side-seam": [
        ("under the arm, side", (1, 0.05, 0.05), (0.12, 0.0, 1.30), 0.14, (420, 420), "MATERIAL"),
        ("side, from the front", (0.8, 0.6, 0.05), (0.11, 0.02, 1.28), 0.16, (420, 420), "MATERIAL"),
        ("side, from the back", (0.8, -0.6, 0.05), (0.11, -0.02, 1.28), 0.16, (420, 420), "MATERIAL"),
        ("below the belt, side", (1, 0.05, 0.0), (0.13, 0.0, 1.17), 0.10, (420, 420), "MATERIAL"),
    ],
    # With --textured (or --plain on a generator's unsaved result): the turned edges close up, looking along the cloth
    # so the rim's thickness shows (2026-11-23, the user: try 2 mm edges instead of 1 mm).
    "edges": [
        ("neckline", (0.25, 1, 0.55), (0.05, 0.14, 1.395), 0.07, (420, 420), "MATERIAL"),
        ("front armhole", (0.75, 0.75, -0.1), (0.12, 0.07, 1.39), 0.07, (420, 420), "MATERIAL"),
        ("leg opening at the hip", (0.75, 0.6, -0.2), (0.12, 0.05, 1.12), 0.08, (420, 420), "MATERIAL"),
        ("leg opening at the seat", (0.55, -1, -0.25), (0.06, -0.11, 1.06), 0.08, (420, 420), "MATERIAL"),
    ],
    # Workbench sections through the turned edges (region tints: shell pink, band deeper pink, rim pale, facing blue),
    # 40 mm across, so a 1 mm rim is about 10 px (2026-11-23, the 2 mm edge trial).
    "edge-sections": [
        ("section across the front neckline", (0.72, 0.1, 0.69), (0.048, 0.149, 1.392), 0.04, (420, 420), "MATERIAL", 0.0),
        ("section across the seat leg line", (0.7, 0.0, 0.7), (0.058, -0.113, 1.066), 0.04, (420, 420), "MATERIAL", 0.0),
        ("section across the back armhole", (0.0, -0.3, 1.0), (0.112, -0.084, 1.374), 0.04, (420, 420), "MATERIAL", 0.0),
        ("the strap end-on, from the front", (0.0, 1.0, 0.0), (0.099, -0.034, 1.539), 0.04, (420, 420), "MATERIAL", 0.0),
    ],
    # Stage 3c: the sneakers (left shoe at x 0.10), with --cut-body=150. Rows: whole views, angled views, close-ups.
    "sneakers": [
        ("outer side", (1, 0, 0), (0.10, 0.02, 0.11), 0.34, (560, 440), "MATERIAL"),
        ("inner side (right shoe cut away)", (-1, 0, 0), (0.10, 0.02, 0.11), 0.34, (560, 440), "MATERIAL", 0.07),
        ("front", (0, 1, 0), (0, 0.02, 0.11), 0.36, (480, 440), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0.02, 0.11), 0.36, (480, 440), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.3), (0.10, 0.02, 0.10), 0.30, (420, 420), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.3), (0.10, 0.0, 0.10), 0.30, (420, 420), "MATERIAL"),
        ("from above", (0.0, 0.3, 1.0), (0.10, 0.02, 0.10), 0.32, (420, 420), "MATERIAL"),
        ("from below", (0.0, 0.05, -1.0), (0, 0.02, 0.0), 0.36, (420, 420), "MATERIAL"),
        ("lacing", (0.3, 1, 0.8), (0.10, 0.01, 0.13), 0.13, (400, 400), "MATERIAL"),
        ("toe and cupsole", (0.75, 0.6, 0.12), (0.115, 0.12, 0.035), 0.10, (400, 400), "MATERIAL"),
        ("heel counter", (0.55, -1, 0.15), (0.10, -0.10, 0.07), 0.12, (400, 400), "MATERIAL"),
        ("section x 0.10 (the bare foot inside)", (1, 0, 0), (0.10, 0.02, 0.11), 0.34, (400, 400), "MATERIAL", 0.0),
    ],
    # Stage 3c: as the sheet's views see the feet, from about 18 degrees above (its camera is at chest height),
    # for comparing outlines with the sheet's crops.
    "sneakers-sheet": [
        ("outer side, 18 deg above", (1, 0, 0.33), (0.10, 0.02, 0.11), 0.34, (560, 440), "MATERIAL"),
        ("inner side, 18 deg above", (-1, 0, 0.33), (0.10, 0.02, 0.11), 0.34, (560, 440), "MATERIAL", 0.07),
        ("front, 18 deg above", (0, 1, 0.33), (0, 0.02, 0.11), 0.36, (480, 440), "MATERIAL"),
    ],
    # Stage 3d: the leg warmers over the sneakers (left leg at x 0.10), with --cut-body=150,36. Pass the leotard's
    # pieces too for the two whole-figure panels.
    "warmers": [
        ("whole figure, front", (0, 1, 0), (0, 0, 0.80), 1.70, (300, 640), "MATERIAL"),
        ("whole figure, side", (1, 0, 0), (0, 0, 0.80), 1.70, (300, 640), "MATERIAL"),
        ("outer side", (1, 0, 0), (0.10, 0.0, 0.21), 0.46, (440, 640), "MATERIAL"),
        ("inner side (right leg cut away)", (-1, 0, 0), (0.10, 0.0, 0.21), 0.46, (440, 640), "MATERIAL", 0.07),
        ("front", (0, 1, 0), (0, 0, 0.21), 0.50, (480, 640), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 0.21), 0.50, (480, 640), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.3), (0.10, 0.0, 0.21), 0.42, (420, 520), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.3), (0.10, -0.03, 0.21), 0.42, (420, 520), "MATERIAL"),
        ("from above, into the cuff", (0.0, 0.35, 1.0), (0.10, -0.05, 0.30), 0.26, (420, 520), "MATERIAL"),
        ("section x 0.10, from outside", (1, 0, 0), (0.10, -0.05, 0.25), 0.30, (420, 520), "MATERIAL", 0.0),
        ("section through the leg, front to back", (0, 1, 0), (0.10, -0.058, 0.25), 0.30, (420, 520), "MATERIAL", 0.0),
        ("bottom edge over the laces", (0.25, 1, 0.45), (0.10, -0.01, 0.18), 0.13, (420, 420), "MATERIAL"),
        ("bottom edge over the collar", (0.45, -1, 0.3), (0.10, -0.11, 0.17), 0.13, (420, 420), "MATERIAL"),
        ("the rolls", (1, 0.25, 0.15), (0.15, -0.06, 0.27), 0.15, (420, 420), "MATERIAL"),
    ],
    # Stage 3d: the warmer tucked behind the tongue, close on the left leg.
    "warmers-tuck": [
        ("front", (0, 1, 0), (0, 0, 0.21), 0.50, (480, 640), "MATERIAL"),
        ("left front", (0, 1, 0), (0.10, 0.0, 0.20), 0.20, (440, 440), "MATERIAL"),
        ("left front, 18 deg above", (0, 1, 0.33), (0.10, 0.0, 0.20), 0.20, (440, 440), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.3), (0.10, 0.0, 0.20), 0.22, (440, 440), "MATERIAL"),
        ("outer side", (1, 0, 0), (0.10, 0.0, 0.21), 0.30, (440, 520), "MATERIAL"),
        ("section through the tongue, from outside", (1, 0, 0), (0.096, -0.03, 0.21), 0.16, (440, 440), "MATERIAL",
         0.0),
    ],
    # Stage 3d: from about 18 degrees above, as the sheet's camera sees the legs.
    "warmers-sheet": [
        ("outer side, 18 deg above", (1, 0, 0.33), (0.10, 0.0, 0.21), 0.46, (440, 640), "MATERIAL"),
        ("right side (both legs), 18 deg above", (-1, 0, 0.33), (0.0, 0.0, 0.21), 0.46, (440, 640), "MATERIAL"),
        ("front, 18 deg above", (0, 1, 0.33), (0, 0, 0.21), 0.50, (480, 640), "MATERIAL"),
    ],
    # Stage 5 for the footwear, with --checker=<cells> --cut-body=150,36: the seams and the texel density on the shoes
    # and warmers (left leg at x 0.10). The overlay's side cuts sit at y 0.021 outside and 0.053 inside.
    "footwear-uv": [
        ("outer side", (1, 0, 0), (0.10, 0.0, 0.21), 0.46, (440, 640), "TEXTURE"),
        ("inner side (right leg cut away)", (-1, 0, 0), (0.10, 0.0, 0.21), 0.46, (440, 640), "TEXTURE", 0.07),
        ("front", (0, 1, 0), (0, 0, 0.21), 0.50, (480, 640), "TEXTURE"),
        ("back", (0, -1, 0), (0, 0, 0.21), 0.50, (480, 640), "TEXTURE"),
        ("three-quarter", (0.7, 0.7, 0.3), (0.10, 0.0, 0.21), 0.42, (420, 520), "TEXTURE"),
        ("back three-quarter", (0.7, -0.7, 0.3), (0.10, -0.03, 0.21), 0.42, (420, 520), "TEXTURE"),
        ("from below", (0.0, 0.05, -1.0), (0, 0.02, 0.0), 0.36, (420, 420), "TEXTURE"),
        ("lacing and padded top", (0.3, 1, 0.6), (0.10, 0.01, 0.15), 0.16, (420, 420), "TEXTURE"),
        ("overlay's outer side cut", (1, 0.15, 0.2), (0.14, 0.03, 0.05), 0.14, (420, 420), "TEXTURE"),
        ("overlay's inner side cut", (-1, 0.15, 0.2), (0.06, 0.05, 0.05), 0.14, (420, 420), "TEXTURE", 0.05),
        ("heel: back seams", (0.3, -1, 0.2), (0.10, -0.11, 0.08), 0.14, (420, 420), "TEXTURE"),
        ("warmer's back seam", (0.15, -1, 0.1), (0.10, -0.06, 0.28), 0.24, (420, 520), "TEXTURE"),
        ("top edge from behind, close", (0.25, -1, 0.6), (0.10, -0.065, 0.39), 0.09, (420, 420), "TEXTURE"),
        ("toe and cupsole", (0.75, 0.6, 0.12), (0.115, 0.12, 0.035), 0.10, (420, 420), "TEXTURE"),
    ],
    # Stage 6 for the footwear, with --textured=<dir> --pm=<PM.png> --light=feet --cut-body=150,36 (left leg at x 0.10).
    "footwear-textured": [
        ("front", (0, 1, 0), (0, 0, 0.21), 0.50, (480, 620), "MATERIAL"),
        ("outer side", (1, 0, 0), (0.10, 0.0, 0.21), 0.46, (440, 620), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 0.21), 0.50, (480, 620), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.3), (0.10, 0.0, 0.21), 0.42, (420, 620), "MATERIAL"),
        ("shoe, outer side", (1, 0.0, 0.12), (0.10, 0.03, 0.08), 0.26, (420, 420), "MATERIAL"),
        ("toe and vamp", (0.45, 1, 0.55), (0.10, 0.10, 0.06), 0.13, (420, 420), "MATERIAL"),
        ("lacing and padded top", (0.3, 1, 0.6), (0.10, 0.04, 0.16), 0.12, (420, 420), "MATERIAL"),
        ("heel counter", (0.55, -1, 0.2), (0.10, -0.10, 0.07), 0.13, (420, 420), "MATERIAL"),
        ("overlay stitching", (1, 0.35, 0.2), (0.145, 0.06, 0.05), 0.06, (420, 420), "MATERIAL"),
        ("cupsole and groove", (1, 0.5, 0.05), (0.15, 0.06, 0.02), 0.07, (400, 400), "MATERIAL"),
        ("tread, from below", (0.0, 0.05, -1.0), (0.10, 0.02, 0.0), 0.32, (400, 400), "MATERIAL"),
        ("tag and laces", (0.25, 1, 0.35), (0.10, 0.06, 0.20), 0.06, (400, 400), "MATERIAL"),
        ("warmer: the rolls", (1, 0.25, 0.15), (0.15, -0.06, 0.27), 0.15, (400, 400), "MATERIAL"),
        ("warmer: knit close", (1, 0.4, 0.1), (0.16, -0.02, 0.30), 0.06, (400, 400), "MATERIAL"),
        ("warmer: back seam and top", (0.15, -1, 0.3), (0.10, -0.065, 0.36), 0.10, (400, 400), "MATERIAL"),
    ],
    # Stage 6 for the footwear: the warmers' knit from the whole leg to a few stitches (the candidates sheet).
    "footwear-knit": [
        ("outer side", (1, 0, 0), (0.10, 0.0, 0.24), 0.40, (360, 480), "MATERIAL"),
        ("the rolls", (1, 0.25, 0.15), (0.15, -0.06, 0.27), 0.15, (420, 480), "MATERIAL"),
        ("cuff and top edge", (0.8, 0.6, 0.25), (0.14, 0.0, 0.37), 0.09, (420, 480), "MATERIAL"),
        ("knit close", (1, 0.4, 0.1), (0.16, -0.02, 0.30), 0.05, (420, 480), "MATERIAL"),
    ],
    # With --textured (the leotard) --textured2/--pm2/--pieces2 (the footwear) --light=even: the belt beside the shoes
    # (2026-11-23, the user: "change the color of the belt to match the same color as the shoes").
    "belt-shoes": [
        ("front", (0, 1, 0), (0, 0, 0.86), 1.80, (420, 900), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 0.86), 1.80, (420, 900), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 0.86), 1.80, (420, 900), "MATERIAL"),
        ("belt and buckle", (0.25, 1, 0.1), (0.02, "{FY}", 1.2025), 0.12, (420, 420), "MATERIAL"),
        ("slider", (0.3, -1, 0.15), (0, "{BY}", 1.2025), 0.09, (420, 420), "MATERIAL"),
        ("shoe, outer side", (1, 0.0, 0.12), (0.10, 0.03, 0.08), 0.26, (420, 420), "MATERIAL"),
        ("lacing and padded top", (0.3, 1, 0.6), (0.10, 0.04, 0.16), 0.12, (420, 420), "MATERIAL"),
    ],
    # The sweatbands (stage 6, with --head=HUM_F_NKD_Head_B --textured=... --light=head): the headband on the head,
    # the left wristband in the A-pose
    "sweatbands": [
        ("head, front", (0, 1, 0), (0, 0.0, 1.745), 0.29, (420, 420), "MATERIAL"),
        ("head, three-quarter", (0.75, 0.7, 0.1), (0, 0.0, 1.745), 0.29, (420, 420), "MATERIAL"),
        ("head, back three-quarter", (0.75, -0.7, 0.1), (0, 0.0, 1.745), 0.29, (420, 420), "MATERIAL"),
        ("headband, close", (0.2, 1, 0.1), (0.0, 0.07, 1.77), 0.09, (420, 420), "MATERIAL"),
        ("wrist, back of hand", (0, 0.15, 1), (0.535, 0.006, 1.22), 0.17, (420, 420), "MATERIAL"),
        ("wrist, thumb side", (0, 1, 0.15), (0.535, 0.006, 1.22), 0.17, (420, 420), "MATERIAL"),
        ("wrist, palm side (seam)", (0, 0.15, -1), (0.535, 0.006, 1.22), 0.17, (420, 420), "MATERIAL"),
        ("wristband, close", (0.25, 0.6, 1), (0.53, 0.01, 1.235), 0.075, (420, 420), "MATERIAL"),
    ],
    # The sweatbands' surface candidates, one row per material (2026-11-23, in game the knit read "like rubber"; the
    # user: "more of a fuzzy material"): close, at the seams, and from about play distance (1.9 mm a pixel)
    "sweatbands-compare": [
        ("headband, three-quarter", (0.75, 0.7, 0.1), (0, 0.0, 1.745), 0.29, (360, 360), "MATERIAL"),
        ("headband, close", (0.2, 1, 0.1), (0.0, 0.07, 1.77), 0.09, (360, 360), "MATERIAL"),
        ("headband, back (seam)", (0, -1, 0.1), (0, -0.08, 1.735), 0.12, (360, 360), "MATERIAL"),
        ("wrist, thumb side", (0, 1, 0.15), (0.535, 0.006, 1.22), 0.17, (360, 360), "MATERIAL"),
        ("wristband, close", (0.25, 0.6, 1), (0.53, 0.01, 1.235), 0.075, (360, 360), "MATERIAL"),
        ("wrist, palm side (seam)", (0, 0.15, -1), (0.535, 0.006, 1.22), 0.17, (360, 360), "MATERIAL"),
        ("at a distance", (0.6, 1, 0.15), (0.28, 0.0, 1.47), 0.70, (360, 360), "MATERIAL"),
    ],
    # Stage 6, with --textured=<dir> --pm=<PM.png>: the maps on the garment.
    "textured": [
        ("front", (0, 1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("side", (1, 0, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("back", (0, -1, 0), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("back three-quarter", (0.7, -0.7, 0.12), (0, 0, 1.22), 0.72, (400, 620), "MATERIAL"),
        ("neckline binding", (0.15, 1, 0.35), (0.03, 0.08, 1.40), 0.16, (380, 380), "MATERIAL"),
        ("strap and shoulder seam", (0.35, 0.1, 1), (0.1, -0.02, 1.50), 0.14, (380, 380), "MATERIAL"),
        ("side seam", (1, 0.05, 0.05), (0.12, 0.0, 1.27), 0.20, (380, 380), "MATERIAL"),
        ("hip and leg line", (1, 0.25, 0.05), (0.13, 0.0, 1.10), 0.24, (380, 380), "MATERIAL"),
        ("groin and drag", (0.35, 1, -0.1), (0.04, 0.06, 1.03), 0.20, (380, 380), "MATERIAL"),
        ("crotch from below", (0, 0.45, -0.89), (0, 0.0, 0.96), 0.16, (380, 380), "MATERIAL"),
        ("seat", (0.25, -1, -0.05), (0.03, -0.08, 1.05), 0.24, (380, 380), "MATERIAL"),
        ("belt and buckle", (0.25, 1, 0.1), (0.02, "{FY}", 1.2025), 0.12, (380, 380), "MATERIAL"),
        ("slider", (0.3, -1, 0.15), (0, "{BY}", 1.2025), 0.09, (380, 380), "MATERIAL"),
        ("scoop", (0.15, -1, 0.2), (0, -0.07, 1.33), 0.22, (380, 380), "MATERIAL"),
    ],
}


def opts(argv):
    return dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)


# ----------------------------------------------------------------------------------------- Blender side
def render_in_blender(o):
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    out_dir = Path(o["render-to"])
    out_dir.mkdir(parents=True, exist_ok=True)
    pieces = [bpy.data.objects[n] for n in o["pieces"].split(",")]
    views = PANEL_SETS[o.get("panels", "leotard")]
    belt_json = ROOT / "projects/aerobics/review/stage3b-belt.json"
    if belt_json.exists():
        b = json.loads(belt_json.read_text(encoding="utf-8"))["belt"]
        fy, by = b.get("front_centre_y", 0.07), b.get("back_centre_y", -0.09)
    else:
        fy, by = 0.07, -0.09

    def resolve(c):
        return fy if c == "{FY}" else by if c == "{BY}" else c

    views = [(v[0], v[1], tuple(resolve(c) for c in v[2])) + tuple(v[3:]) for v in views]
    if o.get("select"):
        # --select=<name>[|<name>...]: only the panels whose names contain one of these (a re-render to check one)
        views = [v for v in views if any(s.strip() in v[0] for s in o["select"].split("|"))]
    scene = bpy.context.scene
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    skins = [body]                                  # the body, and a head with --head
    if o.get("head"):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
                                               / f"{o['head']}.gltf"))
        keep = {f"{o['head']}_Mesh", f"{o['head']}_Ears_Mesh"}
        for ob in [ob for ob in bpy.data.objects if ob not in before]:
            if ob.name in keep:
                skins.append(ob)
            elif ob.type == "MESH":
                bpy.data.objects.remove(ob, do_unlink=True)
    for ob in scene.objects:
        ob.hide_render = ob.type == "MESH" and ob not in skins and ob not in pieces
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_shadows = False
    types = [i.identifier for i in sh.bl_rna.properties["color_type"].enum_items]
    vertex_mode = "ATTRIBUTE" if "ATTRIBUTE" in types else "VERTEX"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.045, 0.045, 0.05)
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    skin = (0.72, 0.55, 0.47, 1.0)
    cut_codes = [float(c) for c in filter(None, o.get("cut-body", "").split(","))]
    if cut_codes:
        import bmesh
        col = body.data.color_attributes[0]
        code = np.zeros(len(body.data.vertices))
        for loop in body.data.loops:                 # BYTE_COLOR reads back ~151 for the vanilla code 150
            code[loop.vertex_index] = col.data[loop.index].color[1] * 255
        hide = np.zeros(len(code), bool)
        for c in cut_codes:
            hide |= np.abs(code - (c + 0.5)) < 2.5
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bm.verts.ensure_lookup_table()
        gone = [f for f in bm.faces if all(hide[v.index] for v in f.verts)]
        bmesh.ops.delete(bm, geom=gone, context="FACES_ONLY")
        bm.to_mesh(body.data)
        bm.free()
        print("OUT cut", len(gone), "body faces in codes", cut_codes)
    for slot in (sl for ob_ in skins for sl in ob_.material_slots):
        if slot.material:
            slot.material.diffuse_color = skin

    checker_cells = int(o.get("checker", 0))
    if checker_cells:
        # every piece gets a checker of <cells> squares across the map, its squares tinted by which eighth of the
        # map they lie in (render_dorothy_review.py): even squares mean even density, squares that don't line up
        # mark a UV seam
        sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
        import uvlib
        checker = uvlib.checker_material("AER_ReviewChecker", checker_cells)
        for ob in pieces:
            for slot in ob.material_slots:
                slot.material = checker
        plain = bpy.data.materials.new("AER_ReviewSkin")   # texture mode would draw the body's own images
        plain.diffuse_color = skin
        for slot in (sl for ob_ in skins for sl in ob_.material_slots):
            slot.material = plain

    textured = o.get("textured")

    def textured_material(name, folder, pm):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

        def tex(path, colorspace):
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(str(Path(path).resolve()))
            node.image.colorspace_settings.name = colorspace
            return node
        albedo = tex(Path(folder) / "preview_albedo.png", "sRGB")
        if "plain" in o:
            # the mesh alone, no maps (works on a generator's unsaved result, which has no UVs yet): a flat grey at
            # --grey times 0.95 (the BM's cloth tone), roughness --plain, no normal map
            bsdf.inputs["Base Color"].default_value = (float(o.get("grey", 0.5)) * 0.95 * 0.3,) * 3 + (1.0,)
            bsdf.inputs["Roughness"].default_value = float(o["plain"])
        elif "grey" in o:
            # a grey dye: the albedo's luminance (the BM's tone and AO) times --grey, as the user's dark test dye
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = float(o["grey"])
            nt.links.new(albedo.outputs["Color"], bw.inputs["Color"])
            nt.links.new(bw.outputs["Val"], mul.inputs[0])
            nt.links.new(mul.outputs["Value"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
        if "plain" not in o:
            split = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(tex(pm, "Non-Color").outputs["Color"], split.inputs["Color"])
            nt.links.new(split.outputs[0], bsdf.inputs["Metallic"])
            nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(tex(Path(folder) / "preview_normal.png", "Non-Color").outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    if textured:
        # --textured2=<dir> --pm2=<PM.png> --pieces2=<a,b,...>: a second item's maps on those of the pieces (each
        # item has its own atlas), to show two items side by side under the same light
        second = set(filter(None, o.get("pieces2", "").split(",")))
        mats = [textured_material("AER_ReviewTextured", textured, o.get("pm"))]
        if second:
            mats.append(textured_material("AER_ReviewTextured2", o["textured2"], o["pm2"]))
        for ob in pieces:
            for slot in ob.material_slots:
                slot.material = mats[-1] if ob.name in second else mats[0]
        sk = bpy.data.materials.new("AER_ReviewSkinCycles")
        sk.use_nodes = True
        b = next(n for n in sk.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = skin
        b.inputs["Roughness"].default_value = 0.6
        if "body-cloth" in o:
            # the bare body in the cloth's grey gloss (roughness 0.45), to show which highlights its own shape makes
            b.inputs["Base Color"].default_value = (0.1, 0.1, 0.1, 1.0)
            b.inputs["Roughness"].default_value = 0.45
        for slot in (sl for ob_ in skins for sl in ob_.material_slots):
            slot.material = sk
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = int(o.get("samples", 48))
        # --denoise=0 renders without the denoiser (it smudges fine relief on white surfaces at low sample counts)
        scene.cycles.use_denoising = o.get("denoise", "1") != "0"
        scene.world.color = (0.16, 0.16, 0.17)
        rig = (("key", (0.9, 0.9, 1.6), 40.0, 0.8), ("fill", (-1.0, 0.6, 1.0), 12.0, 0.8),
               ("rim", (0.2, -1.2, 1.4), 25.0, 0.8))
        aim = (0, 0, 1.2)
        if o.get("light") == "front":
            # the in-game character panel: a small key just above the camera, highlights on the front of the torso
            rig = (("key", (0.15, 1.5, 1.45), 30.0, 0.35), ("fill", (-1.0, 0.8, 1.2), 6.0, 0.8),
                   ("rim", (0.2, -1.2, 1.4), 15.0, 0.8))
        if o.get("light") == "head":
            # the same three lights, raised to the head (the sweatbands: headband and wrists both lit from above)
            rig = (("key", (0.9, 0.9, 2.1), 40.0, 0.8), ("fill", (-1.0, 0.6, 1.8), 12.0, 0.8),
                   ("rim", (0.2, -1.2, 2.0), 25.0, 0.8))
            aim = (0, 0, 1.55)
        if o.get("light") == "feet":
            # the same three lights, lowered and aimed at the feet and lower legs (the footwear)
            rig = (("key", (0.9, 0.9, 0.75), 30.0, 0.8), ("fill", (-1.0, 0.6, 0.45), 9.0, 0.8),
                   ("rim", (0.2, -1.2, 0.6), 18.0, 0.8), ("under", (0.3, 0.6, -0.6), 4.0, 0.8))
            aim = (0, 0, 0.15)
        if o.get("light") == "even":
            # the same light from the waist to the floor, to compare colours on two items at different heights: a
            # sun (the same irradiance everywhere) as the key, a weak opposite sun as the fill and a brighter world
            rig = ()
            scene.world.color = (0.30, 0.30, 0.31)
            for name, source, power in (("sun key", (-0.6, 1.0, 0.9), 3.0), ("sun fill", (0.9, 0.7, 0.2), 0.8)):
                sun = bpy.data.lights.new("AER_Review_" + name, "SUN")
                sun.energy, sun.angle = power, 0.2
                so = bpy.data.objects.new("AER_Review_" + name, sun)
                so.rotation_euler = Vector(source).to_track_quat("Z", "Y").to_euler()   # it shines along its -Z
                scene.collection.objects.link(so)
        for name, loc, power, size in rig:
            light = bpy.data.lights.new("AER_Review_" + name, "AREA")
            light.energy, light.size = power, size
            lo = bpy.data.objects.new("AER_Review_" + name, light)
            lo.location = loc
            lo.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            scene.collection.objects.link(lo)
        views = [v for v in views if len(v) < 7]

    tints = {} if checker_cells or textured else dict(REGION_DEFAULT)
    for spec in filter(None, o.get("region-tint", "").split(";")):
        piece, regions = spec.split(":", 1)
        tints[piece] = {int(k): tuple(float(c) for c in rgb.split(",")) for k, rgb in
                        (r.split("=") for r in regions.split("/"))}
    for ob in pieces:
        attr = ob.data.attributes.get("AER_Region")
        colours = tints.get(ob.name)
        if attr is None or colours is None:
            continue
        base = len(ob.data.materials)
        for k, rgb in colours.items():
            m = bpy.data.materials.new(f"AER_Review_{ob.name}_{k}")
            m.diffuse_color = rgb + (1.0,)
            ob.data.materials.append(m)
        for poly, d in zip(ob.data.polygons, attr.data):
            if d.value in colours:
                poly.material_index = base + list(colours).index(d.value)

    heat_name = o.get("heat", pieces[0].name)
    heat = bpy.data.objects[heat_name]
    body.data.calc_loop_triangles()
    bv = [body.matrix_world @ v.co for v in body.data.vertices]
    bvh = BVHTree.FromPolygons(bv, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
    stops = [(0.0, (0.85, 0.05, 0.05)), (0.25, (0.95, 0.85, 0.1)), (0.5, (0.15, 0.8, 0.2)),
             (0.75, (0.1, 0.75, 0.85)), (1.0, (0.15, 0.25, 0.95))]
    cols = []
    for v in heat.data.vertices:
        co = heat.matrix_world @ v.co
        p, n, _, _ = bvh.find_nearest(co)
        t = min(1.0, max(0.0, ((co - p).dot(n) * 1000 - 1.0) / 6.0))
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                f = (t - t0) / (t1 - t0)
                cols.append(tuple(a + (b - a) * f for a, b in zip(c0, c1)) + (1.0,))
                break
    attr = heat.data.color_attributes.new("AER_Heat", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.array(cols, np.float32).ravel())
    heat.data.color_attributes.active_color_name = attr.name
    grey = body.data.color_attributes.new("AER_Grey", "FLOAT_COLOR", "POINT")
    grey.data.foreach_set("color", np.tile(np.array(skin, np.float32), len(body.data.vertices)))
    body.data.color_attributes.active_color_name = grey.name

    cam_data = bpy.data.cameras.new("AER_ReviewCam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("AER_ReviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    listing = []
    for i, view in enumerate(views):
        name, direction, target, scale, (rx, ry), mode = view[:6]
        d = Vector(direction).normalized()
        scene.render.resolution_x, scene.render.resolution_y = rx, ry
        cam_data.ortho_scale = scale
        cam_data.clip_start = 4 - view[6] if len(view) > 6 else 0.1
        cam.location = Vector(target) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        if not textured:
            sh.color_type = vertex_mode if mode == "VERTEX" else mode
        path = out_dir / f"{i:02d}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        listing.append({"name": name, "file": path.name, "height": ry})
    (out_dir / "views.json").write_text(json.dumps(listing), encoding="utf-8")
    print("OUT rendered", len(listing), "panels to", out_dir)


# ----------------------------------------------------------------------------------------- compose
def compose(o, render_dir):
    from PIL import Image, ImageDraw

    listing = json.loads((render_dir / "views.json").read_text(encoding="utf-8"))
    heights = list(dict.fromkeys(v["height"] for v in listing))
    gap, bg = 8, (31, 31, 33)
    rows = []
    for h in heights:
        panels = []
        for v in [v for v in listing if v["height"] == h]:
            im = Image.open(render_dir / v["file"]).convert("RGB")
            ImageDraw.Draw(im).text((8, 6), v["name"], fill=(235, 235, 235))
            panels.append(im)
        w = sum(p.width for p in panels) + gap * (len(panels) - 1)
        row = Image.new("RGB", (w, h), bg)
        x = 0
        for p in panels:
            row.paste(p, (x, 0))
            x += p.width + gap
        rows.append(row)
    width = max(r.width for r in rows)
    sheet = Image.new("RGB", (width, sum(r.height for r in rows) + gap * (len(rows) - 1)), bg)
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + gap
    out = Path(o["out"]).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("OUT sheet", out, sheet.size)


def main():
    try:
        import bpy  # noqa: F401
        in_blender = True
    except ImportError:
        in_blender = False
    if in_blender:
        o = opts(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
        render_in_blender(o)
        return
    o = opts(sys.argv[1:])
    out = Path(o["out"]).resolve()
    render_dir = ROOT / "reference/game/workbench" / f"build-aerobics-{out.stem}-panels"   # ignored by Git
    blend = ROOT / o.get("blend", "reference/game/workbench/aerobics.blend")
    cmd = [str(ROOT / "tools/bin/blender.cmd"), "--background", str(blend), "--python-exit-code", "1"]
    for script in filter(None, o.get("before", "").split(",")):
        cmd += ["--python", str(ROOT / script)]
    cmd += ["--python", str(Path(__file__).resolve()), "--", f"--render-to={render_dir}"]
    cmd += [f"--{k}={v}" for k, v in o.items() if k not in ("out", "blend", "before")]
    res = subprocess.run(cmd, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        if line.startswith("OUT"):
            print(line)
    if res.returncode != 0:
        print(res.stdout[-4000:], res.stderr[-4000:])
        sys.exit(res.returncode)
    compose(o, render_dir)


if __name__ == "__main__":
    main()
