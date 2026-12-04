# Kunoichi Outfit: object inventory

Source: `../source/source.jpg` (1008 × 1792, metadata stripped). Front view only. Started 2026-12-03.

The design is a homage to a well-known fighting-game costume. Public text (name, listing, tooltips) names no
character or game. The user, 2026-12-03: "use whatever that won't conflict with copyright".

Evidence key: seen · inferred (from what is seen) · made (how such garments are made) · guess · choice (art choice).
Left and right are the wearer's.

## Items (agreed with the user 2026-12-03)

| Item | Project | Slot |
|---|---|---|
| Kunoichi Top and Skirt | `kunoichi-clothes` (owns the bag) | Camp clothes |
| Kunoichi Leggings and Sandals | `kunoichi-footwear` | Camp shoes |
| Kunoichi Fan and Headband | `kunoichi-accessories` | Underwear. It draws only itself and can be worn alone. |

The user, 2026-12-03, on the fan: "maybe the fan could be an underwear item plus any other accessories that might
exist". Before that: "work in the fan so move it so it'll be out of the way but we can drop it if it poses a problem".

## Objects

| # | Thing | Object | Evidence | Item | Hangs / tight |
|---|---|---|---|---|---|
| 1 | Halter wrap top | A fitted crop shell over the bust. Two front panels cross kimono-style, her left over her right (the band from her left shoulder runs unbroken to the hem at her right side). The halter goes round the neck. The hem is a flat cut above the ribs. | seen (front) | clothes | Hangs from the bust; taut under it |
| 2 | Collar band | A white facing cut in one with each front panel and folded. It runs up into the halter strap. | seen; folded = made | clothes (part of 1) | follows 1 |
| 3 | Hem band | A white band of one width along the top's hem | seen | clothes (part of 1) | follows 1 |
| 4 | Side lacing | Red cords crossing the open side from the front panel's edge to the back. A bow at her left side has hanging ends. | seen at her left; right inferred | clothes | Cords span the gap; ends hang |
| 5 | Top's back | Not shown. Probably a bare back, with the lacing tied to a narrow band. | guess: user's choice (pack step 4) | clothes | |
| 6 | Apron skirt | A low wrap with a pointed front apron. Slits each side of the crotch show the thong. Two long side panels end in points above the knee. White piping on every edge. | seen (front) | clothes | Hangs from the hips |
| 7 | Skirt's back | Not shown | guess: user's choice | clothes | |
| 8 | Cord belt | A round white cord round the hips, tied in a bow at centre front, with two tasselled ends hanging | seen | clothes | Ends hang |
| 9 | Panel tassels | A small white tassel at each panel point (4 seen) | seen | clothes | Hang |
| 10 | Thong | A small white piece under the apron | seen (a little) | clothes | Tight |
| 11 | Stirrup leggings | One tube per leg. The top is a flat cut with white piping, about a third of the way down the thigh. The foot has open toes and an open heel. | seen | footwear | Tight |
| 12 | Thong sandals | Flat platform soles, white with a red footbed. A white Y-thong runs between the first two toes, plus a white ankle strap. | seen. The two feet disagree on the heel, so build it one way. | footwear | Flat sandal (`footwear.md` §1, like Mulhorandi) |
| 13 | Headband | A band round the forehead. Its knot and tails at the back aren't seen. | front seen; back a guess | accessories | Tails hang |
| 14 | War fan | A rigid folded fan of about 12 ribs, red leaves between wooden guards | seen | accessories | Rigid, on the pelvis |
| 15 | Fan's holder | A thin sash or cord to hold the fan when the item is worn without the skirt | made: needed for wearing it alone | accessories | |

Not built: the ponytail (hair is the player's choice).

## Fan placement (measured 2026-12-03)

The source tucks the fan at her left front hip, slanting to the outer thigh. Measured with a copy of
`tools/check_hip_gear_hands.py`, which runs the HUM_F and ELF_F idle, walk, run and sneak. The boxes are the fan's
rough bounds in the pelvis frame, in metres: |x|, y (front +), z.

| Place | Box | Least clearance to arm/hand |
|---|---|---|
| As painted (front left) | 0.05-0.21, +0.08..+0.16, 0.76-1.00 | **−25 mm** (HUM_F walk, wrist): the hand goes through it |
| Rear, diagonal across the seat | 0.00-0.14, −0.19..−0.11, 0.84-1.06 | **0 mm** (ELF_F walk, elbow) |
| Rear, along the belt | 0.00-0.15, −0.19..−0.12, 0.95-1.02 | 3 mm (ELF_F walk) |
| **Rear centre, upright** | 0.00-0.04, −0.20..−0.12, 0.80-1.08 | **+98 mm** (ELF_F walk) |

Proposed: upright at the back's centre, tucked behind the belt. Still to check: the sit (the fan's lower end against a
seat or backrest), and the hair, which hangs over that spot and doesn't collide.

## Decided 2026-12-03 (the user: "yes add the cord, skinned panels, dyes are fine")

- The fan's holder (#15) is a thin cord round the hips, part of the accessories item.
- The side panels and the apron are skinned, not game cloth.
- Dye channels: 1 red satin; 2 white trim, cords and thong; 3 the sandal soles and the fan's wood.
- Bodies: Body Type 1 first (assumed, as on every outfit so far).

## Front view on our body (pack step 2, 2026-12-03)

`reference/game/kunoichi/refpack/out/front.png`, one call, $0.11. The body drifted 1-4 mm at the arms (z 118), so it
held still. Edges read at 1.3 px/mm (z in cm above the sole):

| Edge | z |
|---|---|
| Top's hem band | about 128.5-130 |
| Cord belt at the front | about 107.5-108.5, rising to 110.5 at the sides |
| Apron point | about 73.5, with its tassel 72 |
| Side panel points | about 62.5 |
| Leggings' piped top | 77.5 |

**Correction (same day):** these heights first read 3.55 cm too high. The scale mark was placed at 95.2 cm
instead of the body render's 91.65, which puts the sole at 0. The values above are corrected. The height marks
for the back and side views were drawn with the same offset, so they land 3.55 cm under their labels: "132.5" is
128.95, "112" is 108.45, "81" is 77.45 and "66" is 62.45. Pictures and marks agree with each other, so nothing
was repainted.

The leggings are painted up to 15 mm wider than the leg at z 55-62. They will be built skin tight.

## Back chosen (pack step 4, 2026-12-03)

The user: "Let's go with A" (`../back-options-sheet.png`; `reference/game/kunoichi/refpack/out/back-a.png`).
- Top (#5): the halter ties in a small bow at the nape with short hanging ends. The back is bare. The side cords run
  across it and tie in a bow at the centre, level with the hem.
- Skirt (#7): one long pointed back panel, shaped like the front apron, with piping and a tassel at its point.
- Headband (#13): a knot at the back of the head, with two tails to the shoulder blades.
- Fan: upright at the back's centre on its own cord. It was painted about 20 cm long; the length is set at modelling.

## Side views (pack step 3, 2026-12-03)

`reference/game/kunoichi/refpack/out/left.png` and `right.png` ($0.14 each), pinned to the front and back A with height
marks labelled 132.5, 112, 81 and 66, which are at 128.95, 108.45, 77.45 and 62.45 cm (see the correction above). `../four-views-sheet.png` draws those heights across all four views. The top's hem,
the belt, the leggings' tops and the panel points agree from view to view, by eye.
- The side lacing is painted on both sides, with the bow on her left only. Her right side isn't shown in the source,
  so the lacing there is inferred.
- The fan is painted standing a few cm off the lower back. That will be modelled closer.
- The right view adds a white shape on the head. It's a painting fault on the head, which isn't ours to build.
Images so far: $0.75 of the $10 cap.

## Edge table (pack step 5, 2026-12-03)

Traced with `tools/refpack_trace_red.py` (columns at fixed x, red and white runs, `reference/game/kunoichi/refpack/trace.json`)
and read on cm grids of the side views (`tools/refpack_grid.py`). Heights in cm above the sole; x in the front/back
view. Each edge is taken from the view that faces it.

| Edge | Front | Back | Sides | Taken |
|---|---|---|---|---|
| Top's hem band (top-bottom) | 130.1-128.2 | 128.6-127.0 | about 128-126.5 | front for the front, back for the back: the hem drops 1.2-1.5 cm to the back |
| Cord belt | 107.1-107.5 at the centre, 108 at x 60, 109 at x 100, 110.5-111 at x 140 | 108.3-110.0 at the centre and x 60-100, 110-111 at x 140 | 107-110 at the front, rising to 112.5 at the back | front and back. The sides put the back about 3 cm higher; the back view faces it. |
| Belt bow's tassels | down to about 90.7 | - | about 90 | front |
| Apron point | red 73.6, tassel to 68 | - | - | front |
| Apron edge | 94-97 at x 60, 77-79 at x 25 | - | - | front |
| Back panel point | - | red 68.3, tassel to 62.7 | - | back |
| Back panel edge | - | 81-82 at x 60, 92-93 at x 100 | - | back |
| Side panel points | about 62.5 | about 62.5 | 63, tassel to 61 | all agree |
| Leggings' piped top | 77.9-77.5 | 78.0-77.7 | 78-79.5 | front and back |
| Fan | - | about 97-121, about 24 cm | 102-126 | length is my choice (27 cm), see the block-out |

No edge differs by more than 1 cm between the views that face it, apart from the two noted (the hem's drop to the
back, which can be built as it is, and the back of the belt in the side views, where the back view is taken). No remake.

## Block-out (pack step 6, 2026-12-03)

`tools/create_kunoichi_blockout.py` builds the skirt as one tube that hangs: at each angle its radius is the widest
the body reaches between the belt and that height, plus 6 mm. The apron, side panels and back panel are cut from it by
the hem lines in the edge table. A 4 mm cord lies on it at the belt. The fan is a 27 � 4-6 � 2.5 cm block upright at
the back's centre, laid on whatever is behind it. Clay against the pictures: `projects/kunoichi/review/blockout-clay.png`.

- **Stand-off at the side** (90�): 6 mm at z 1.00, 8 mm at 0.90, 20 mm at 0.80, 39 mm at 0.70. The panel hangs plumb from
  the hip, so it leaves the thigh gradually, as the pictures show. The painted panel points stand out further, about
  21 cm from the centre against the block-out's 19. That is the painting's flare; I'm keeping the plumb hang.
- **The apron and back panel** hang from the front of the hips and from the seat respectively, clear of the space
  between the thighs. In the walk and run the thighs swing into that space. This is the stage 4 question for skinned
  panels: how the apron's weights share between the thighs and the pelvis.
- **Fan**: z 0.98-1.25, leaning about 16� from upright: its foot rests on the skirt at the top of the seat, and its
  top is closer to the back. The gap to the body is 7 mm on average and 16 mm at most (over the hollow of the lower
  back). Still to check in game: the sit.

## Approved 2026-12-03 (the user: "Sounds good. Proceed")

The edge table, the block-out and the plan's details:
- The clothes item uses a two-sided shader.
- Masks: the underwear parts covered by the top and the thong. The torso stays drawn. The leggings hide the legs, and
  the toes and heels are drawn as skin pieces on the sandal soles.
- The maker's badge goes on her right side panel, just under the belt.

Stage 3 starts with the skirt.

## Stage 3: the skirt (2026-12-03)

`tools/create_kunoichi_skirt.py` (workbench `reference/game/workbench/kunoichi.blend`, collection `KN_Clothes`):
KN_Skirt, KN_SkirtPiping, KN_SkirtTassels, KN_Belt (cord, bow, tails, tassels) and KN_Brief (the Mulhorandi brief).
Clay against the pictures: `projects/kunoichi/review/skirt-clay.png`.
- Crossings: none between pieces, none within the skirt, piping or tassels. By design: KN_Belt 1,010 (the ring, the bow's
  loops and the tails run into the knot, and the tassels' loops into the tails' ends) and KN_Brief 30 (its cords end
  in its corners, as on the Mulhorandi brief, which passed in game).
- Off the skin: skirt 3.6 mm at the least (under the belt), 5.4 at p5; the belt 5.3; the brief has 5 vertices up to
  0.6 mm under the skin, at its cords' ends.
- The hem lands on the pack: apron point 73.6, side points 63.0, back point 68.3, slit tops 103.2 and 104.6 (x 82 and 111).
- Triangles: skirt 21.9k, piping 12.6k, belt 11.6k, tassels 1.9k, brief 3.2k.
- The user, 2026-12-03, on the skirt clay: "looks great". Next: the top.
