# Garment review: Harlequin Costume (HUM_M)

The questions and rules: docs/garment-review.md. Build 1.0.0.48 (2026-12-10): the Whitburn frock coat over the
trousers. The 1.0.0.47 review (shirt, cravat, waistcoat, trousers) is kept in
`projects/harlequin/retired/suit-1.0.0.47/audit-HUM_M.md`; its trouser rows still hold (the trousers are unchanged).

Workbench `reference/game/workbench/harlequin-m.blend` (backup before this change: `harlequin-m-pre-whitburn.blend`),
built by `tools/create_harlequin_m_whitburn.py` then `tools/cloth_harlequin_m_whitburn.py`; UVs
`tools/uv_harlequin_m.py` + `uv_harlequin_m_badge.py`; maps `tools/texture_harlequin_m_painted.py`; export
`tools/export_harlequin_m_whitburn.py`. Numbers: `reference/game/harlequin-bt2/whitburn-coat/` (`build-1048.json`,
`cloth-1048.json`, `export-1048.json`, `poses-1048-skirt.json`, `poses-coat/`, `poses-v1top/`). Renders:
`projects/harlequin/review/bt2/whitburn-1048/` (textured, close-ups, `parts/` clay and piece colours, `raking/`,
`cloth-preview/`).

## Design

- What it is, in plain words: a belted, knee-length purple frock coat (Larian's Lady Whitburn coat,
  HUM_M_CLT_MiddleClass_Body_A_2, cut from and lengthened), with harlequin-diamond lapels, cuffs and shoulder flaps and
  gold piping, worn open over Whitburn's long gold waistcoat, a black shirt front, stand collar and jabot; under it the
  1.0.0.47 motley trousers, waistband and belt. Route: cut from Larian's garment (the user, 2026-12-10: "go with knee
  length V1 and cloth skirts").
- Its part of the costume: camp clothes, Body Type 2's visual of the Harlequin Costume (the whole top and the
  trousers); the riding boots are the camp shoes, the monocle the Finery.
- Could it be cut and sewn; what each piece is made of: yes, as Larian modelled it: wool-satin shell, black lining
  (self-fabric purple facings at the fronts, slits, vent and hem), bound edges, set-in sleeves with turned-back cuffs,
  a back yoke, shoulder flaps, a leather belt with loops and a cast buckle; the waistcoat gold lamé with metal buttons.
  The skirts are Larian's own panels continued 166 mm downward (rows added in the panels, not cloth generated round
  the body).
- Would a garment designer do it this way; what each piece is for: the shell covers, the lining finishes the inside,
  the bindings finish the edges, the vent and side slits let the legs move, the belt holds the coat in at the waist,
  the flaps and cuffs carry the motley. The black hanging belt tabs at the hips (Larian's "belt loops") are the one
  piece whose job is unclear (see Independent review).
- When he moves, what keeps each resting or lapped piece in place: the coat hangs from the shoulders and is held at
  the waist by the belt; the skirts below the belt are game cloth (held above z 0.98, eased to free by 0.92, wholly
  free below, the Gortash coat's settings); the underlap of the vent lies under the vent's left edge; the waistcoat
  and shirt are skinned under the coat.
- Where each piece ends, and whether the source shows that end or it is a guess: the hem at 0.50 m, knee length, the
  user's pick from the mock-up (shown); the sleeves and cuffs end at Larian's wrist; the waistcoat front at Larian's
  length.

## Fit

- Which pieces hang and which are skin tight: the coat skirts hang (cloth); the coat body, sleeves, waistcoat and
  shirt front are fitted (skinned, Larian's). The trousers are fitted (1.0.0.47).
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): the skirts leave the body at the
  belt and hang over the hips and thighs, bridging the hollows between the legs at the back (vent) and sides. At rest
  every simulated vertex and the two rings round them clear the body's colliders by 3 mm (pushed out up to 18 mm at
  the hips, where Larian's coat lay inside the pelvis capsule; `cloth-1048.json`, `pushed_out`).
- What each skin-tight piece shows of the form under it: the coat body follows the chest and back as Larian's.
- Ease, length and where the edges fall: knee length (0.50 m), flared in four harmonics round the hips; the coat's
  waist eased up to 13.6 mm over the trousers' belt and waistband and Whitburn's belt up to 14 mm over the coat.
- Each joint a piece crosses, and whether it creases there and how: elbow (sleeve, Larian's weights; no painted
  creases yet), hip and knee (the skirts: cloth, legs weighted per Gortash's coat skirt below the belt). Skinned skirt
  shape against the legs (what the cloth's drive pulls toward; the colliders push it out in game), every frame at
  30 fps: walk 5.1 mm (human) / 4.2 (elf), run 57.1 / 57.1, sprint 60.0 / 65.6, idle 0 / 0. The mock-up with Larian's
  rigid weights: legs through the skirt 103-145 mm. Upper body (coat, collar, jabot) against 1.0.0.47's top, deepest
  vertex inside the visible body: rest 11.9 vs 17.0 mm; human idle/walk/run/sprint 14.1/14.9/15.2/38.2 vs
  16.7/16.4/17.6/19.1; elf 14.0/13.5/14.8/49.8 vs 17.3/16.7/16.9/40.8. The sprint's worst is the long waistcoat
  front at the belly (z 1.03-1.14) as the body bends; 1.0.0.47's waistcoat did the same (40.8 mm, elf).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Coat body, sleeves, back yoke (Larian's) | fitted | shoulders, skinned | yoke over the back, sewn at its top; sleeves set in | shell (Larian's single surface) | bound (yoke binding) | wrist, waist |
| Lapels, collar | fitted | sewn to the fronts and neck | over the coat fronts, sewn at the roll line | shell + binding | gold lapel binding | neck, roll line |
| Shoulder flaps | rest on the shoulder | sewn at the shoulder seam | over the sleeve head | flap + trim | gold trim | upper arm |
| Cuffs | fitted | sewn to the sleeve | over the sleeve end, buttons on the vent | cuff + binding | gold binding | wrist |
| Coat skirts (shell) | hang (cloth) | the waist, under the belt | under the belt (belt eased 1.5 mm clear), over the waistcoat and trousers | shell + lining 3 mm in | bound: front edges, side slits, vent, hem (two strips parted 1 mm) | 0.50 m hem |
| Lining | hangs with the shell | sewn to the shell at the edges | 3 mm inside the shell; purple facings at the edges | 1 layer | turned under the bindings | hem |
| Vent underlap | hangs (cloth) | sewn to the left back panel | under the right vent edge | 1 layer, lining 3 mm in | raw edge under the vent (not bound: see review) | hem |
| Coat belt, loops, buckle | fitted | the waist, through the loops | over the coat (1.5 mm clear); loops hang from it | leather band | cut leather | front, buckle |
| Waistcoat (long front) | fitted | shoulders, buttons | under the coat, over the shirt and trousers | front + inner copy 1.5 mm in | gold binding | Larian's length below the belt |
| Shirt front, collar band, stand collar | fitted | neck, waistcoat | under the waistcoat and coat | single | stand collar rolled (Larian's) | neck, waist |
| Jabot | hangs from the stock | the stock | over the shirt front | thickened frills (1.0.0.47's) | rolled | chest |
| Trousers, waistband, belt, buckle (1.0.0.47) | fitted | waist | under the coat; the belt with the badge is now covered by the coat | as 1.0.0.47 | as 1.0.0.47 | inside the boots |

## Opening

The coat opens down the front (it is worn open, as Larian's) and is put on like any coat, arms into the sleeves; the
belt buckles at the front (a frame buckle, Larian's, no strap end modelled). The waistcoat buttons down the front; the
shirt and stock open at the back of the neck (1.0.0.47). No rigid closed ring passes over the head or hands: the cuffs
are open at the vent, the belt opens at the buckle.

## Independent review

2026-12-10, garment-reviewer on the 1.0.0.48 renders only (textured, close-ups, clay, piece colours, raking tiles,
the walking cloth stand-in), with the one-line source description.

- Back yoke sides hanging loose beside the arm: Larian's yoke as shipped; kept (cut from Larian, changed as little as
  possible). Watch in game.
- Black pointed hip flaps with no binding, no clear job: Whitburn's belt tabs as shipped, painted black leather per the
  brief. Open for the user: recolour (purple with gold edge) or keep.
- Shards under the belt at the back: FIXED. They were the trousers' belt and waistband coming through the coat's waist;
  the shell now clears them by 2 mm (151 vertices, up to 13.6 mm) and Whitburn's belt was eased out over the shell
  (shell x trousers' belt: 977 crossing pairs before, 0 after).
- Buckle with no strap end or keeper: Larian's belt as shipped; kept.
- Vent underlap hem unbound: texture only; not fixed in this build (open).
- Shoulder-cap binding not following the cut edge, gold hooks over the diamonds; cuff buttons either side of a painted
  T: texture; not fixed in this build (open).
- Faceted streaks and pinches on the skirts: the first textured render had a sawtooth along the added rows; FIXED
  before the review by relaxing the panels (band dihedral angle p99 31 to 12 degrees) and welding the slivers. What
  remains in the raking tiles is Larian's low-poly hips. Slivers along the vent edges: the bindings, parted 1 mm.
- Jabot crumpled, stand collar ragged ends, lapel notch sliver: the 1.0.0.47 jabot (approved in game) and Larian's
  collar and lapels as shipped; kept.
- Skirt shredded at the slit in the walking stand-in: Blender's solver with a partial pin standing in for the game's
  drive (not calibrated); the game's own run decides.
- Badge: the trousers' belt with the d20 badge is covered by the coat (not moved, per the brief).

## 2026-12-11 · 1.0.0.50: the skirts held higher and heavier

The user saw 1.0.0.49 in game: "the lower part of the greatcloak is far too loose. it's flapping around like thin
cloth"; approved "go ahead with the cloth fix". Changed: the cloth paint and the weights' consequences only, plus the
settings. Hold .98 -> .87 and ease .22 -> .20 (tools/cloth_harlequin_m_whitburn.py): the proxy's red is 0 above 0.870 m
(its held rings reach 0.969), graded to 1 at 0.671 m, 491 of its 731 vertices free or graded; the drawn shell is red 1 below 0.819 m
(2,126 simulated vertices of 5,981, was 3,461). Settings (art/cloth.json "CoatSkirt"): spring 100, AnimDriveDampingForce
500, Damping .10 x3, StiffnessFrequency 100, LinearStiffness 5, copied from Sock Hop's felt skirt (passed in game); the
rest as 1.0.0.48.
- Geometry: the chain was rerun from create (it refuses a second cloth run). A rerun at the old hold reproduced
  1.0.0.49's positions exactly (0.0 mm). At the new hold the shell moves only between 0.80 and 1.10 m, by up to 18 mm
  (the collider push-out now fades in from the new hold: the rows the game no longer simulates need none); the coat's
  belt and waistcoat by under 1 mm. The UVs were laid out again (same layout code), so the maps were rewritten from the
  saved paintings of 1.0.0.49 (no image calls).
- Held rows at rest: no held ring inside the colliders; graded rows 0 mm inside, deepest 0 (free cloth clear of them).
- Skinned shape against the legs (anim_poses loops, human and elf), skirt in leg, mm: walk 5.1 / 4.2, run 57.1 / 57.1,
  sprint 60.0 / 65.6, idle 0 / 0: identical to 1.0.0.48 (5/4, 57/57, 60/66, 0/0); the weights did not change, so the
  legs do not go through the held part by any more than before. Legs through the shape: unchanged (walk 117, run 135,
  sprint 149 human).
- Construction, fit and design rows: unchanged. The simulated rows now begin 11 cm lower; nothing in the
  rows above the old hold is free any more, so the hanging cloth hangs from the belt line as a coat skirt does.

<!-- audited-meshes
HUM_M.glb b3c371972f9f26c5a5d5f7ec77c6a513e2360ed6ac1bbf8a9cdd325157e94782
-->
