# Garment review: Harlequin Finery (HUM_M)

The questions and rules: docs/garment-review.md. Build 1.0.0.37 is a FIRST IN-GAME LOOK at the coat's shape, in a plain
texture, at the user's request (2026-12-10: "those cuffs look pretty huge from the clay images. I'll need to see them
in-game to have a final opinion"). Open faults are listed under "Known and left"; the coat is not finished.

Route: cut from a real game garment, Larian's `HUM_M_CLT_Jacket_C` (Ramona Flintsplitter's coat), changed as little as
possible (the user, 2026-12-10). Scripts: `tools/create_harlequin_m_coat.py` (steps fit, sleeves-smooth, front),
`tools/export_harlequin_m_coat.py`. Renders: `projects/harlequin/review/bt2/coat-r4/` (clay), `coat-tex-r2/`.

## Design

- What it is, in plain words: a mid-calf greatcoat with a turn-down collar, a row of ten buttons on one front, and
  sleeves with turned-back, two-button cuffs, worn open over the Harlequin suit.
- Its part of the costume: the optional Underwear item for Body Type 2 (Body Type 1's is the glove). The suit (shirt,
  jabot, waistcoat, trousers, boots) is complete without it; the coat is an outer layer put on over it.
- Could it be cut and sewn; what each piece is made of: yes, it is Larian's coat: two fronts, a back with a waist seam
  and a centre vent, a collar on a stand, two-piece sleeves, turned-back cuffs; satin outside, lined in the skirt.
- Would a garment designer do it this way; what each piece is for: the cut is Larian's. Ours: the sleeves let out so a
  full shirt sleeve fits inside them, as a coat worn over a poet shirt needs.
- When he moves, what keeps each resting or lapped piece in place: the coat hangs from the shoulders and collar; the
  cuffs are sewn turn-backs held by their buttons; the fronts hang free (Larian's fronts never meet: 79-382 mm apart).
- Where each piece ends, and whether the source shows that end or it is a guess: hem at 0.28 m above the floor
  (Larian's, mid-calf; the user's source shows ankle length and lapels, set aside as "a rough guideline"); cuffs end
  35-37 mm short of the shirt cuff's end, so the shirt cuff and ruffle show below.

## Fit

- Which pieces hang and which are skin tight: all of it hangs. Nothing is skin tight.
- Where each hanging piece leaves the body and what it bridges: Larian's surface, moved outward only, by a smooth
  field: 26.3 mm at most (back collar, over the stock and the waistcoat's back neck), 12-18 mm on the torso, 7.6 mm at
  the top of the skirt. The skirt hangs from the waist seam clear of the legs at rest (0 leg crossings at rest).
- What each skin-tight piece shows of the form under it: none.
- Ease, length and where the edges fall: at least 1.5 mm [the fitter's] between suit and coat at rest on the torso and
  from 12 cm below the shoulder joint to the cuff. Sleeve radius (median, mm, Larian -> ours): 86 -> 104 at 10 cm,
  77 -> 94 at 20, 61 -> 87 at 30, 53 -> 86 at 34, 47 -> 79 at 40: one taper of about 0.7 mm/cm, no step. Cuff: one
  38 mm offset; its wide part 113-137 mm from the arm's axis (Larian's about 55).
- Each joint a piece crosses: elbow (Larian's weights; the sleeve creases at the bend in the idles, no ring step in
  coat-r4's elbow close-ups), wrist (the cuff stops above it), hip and knee (the skirt: Larian's skirt weights; in the
  walk, run and sprint the thigh comes through the skirt 20-44 mm, the same to the decimal on Larian's untouched coat).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Body (fronts, back, skirt) | hangs | shoulders, collar | over the waistcoat, belt, trousers and boot tops; nothing joins them, it is an overcoat | skirt and fronts two walls (Larian's facing and lining); upper back single wall inside (Larian's, hidden when worn) | front edges rolled into the facing; hem turned | hem 0.28 m; fronts open |
| Collar | hangs/stands | neck seam | over the stock at the back (clears it), beside the jabot in front (clears it 11-30 mm his left, 6-24 mm his right) | two walls (stand and fall) | turned | collar points |
| Sleeves | hang | armhole seam | over the shirt sleeves | single wall above the cuff (Larian's) | sewn into the cuff | cuff |
| Cuffs | hang | sewn to the sleeve end, 2 buttons each | over the shirt cuff, which shows 35-37 mm below | two walls 5.1 mm apart | turned back | above the wrist |
| Buttons (10 front, 4 cuff) | rigid | sewn to the cloth, moved rigidly with it | on the cloth | solid | - | - |

## Opening

Open down the whole front; he puts it on like any coat, arms through the sleeves. Larian's ten front buttons have no
buttonholes modelled and the fronts do not meet: it is worn open (Larian's design). No rigid closed rings.

## Known and left (for the in-game look)

1. The shirt comes through at each sleeve head and armpit: 32 vertices, up to 30.8 mm at rest; 40-44 mm in the loops.
   One attempt to clear it needed the armholes moved 42-52 mm, which reshapes the coat's body; left. Options: a deeper
   armhole, or a slimmer shirt sleeve head.
2. Cuffs about twice Larian's width, set by the shirt's wrist ruffle (70-74 mm from the axis at 43-48 cm).
3. Coat self-crossings: 471 at rest (Larian's 439), 1,133-1,600 in the loops (Larian's 815-1,528): the wider sleeves
   against the coat's side with the arms down.
4. Thigh and boot through the skirt in run and sprint: Larian's, unchanged.
5. Plain texture: one purple satin, gold buttons, flat normals. Piping, lining colour and folds are not painted yet.

## Independent review

garment-reviewer, 2026-12-10, on coat-r3 (before the sleeve smoothing), every render in that folder:
- Back skirt splits and breaks at knee height in run and sprint; trouser leg through the coat below the seat: Larian's
  skirt and weights, identical on the untouched coat (item 4). Left.
- Shirt through at both underarms: item 1. Left for the user's decision.
- Upper sleeves show the shoulder and biceps under them instead of hanging as a tube: partly answered by coat-r4's
  offset (21 mm at the sleeve head, radius one taper); to judge in game.
- A hard ring step below each elbow, forearm telescoped into the upper sleeve: FIXED in coat-r4 (radius 60 -> 86 mm at
  34 cm; the six elbow close-ups show no step). Not seen again by a fresh reviewer yet.
- Upper back unlined inside, button row to the hem: Larian's. Left.
- Could not judge: buttonholes (none modelled), the back waist ridge (Larian's waist seam and vent), a hollow in the
  skirt by the boot.
- Differences from the source (lapels, piping, ankle length, plain cuffs): set aside by the user, 2026-12-10.

<!-- audited-meshes
HUM_M.glb 0ea213f227d74bb580d00916c14deb8de31345c49a92014c98008525229e1862
-->
