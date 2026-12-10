# Garment review: Harlequin Finery (HUM_M)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-glove --body HUM_M --stamp`.

Written 2026-12-10 from the built mesh (art/mesh/HUM_M.glb, 1.0.0.43 build), tools/create_harlequin_m_monocle.py,
projects/harlequin/review/bt2/monocle-r1/ (seat.json, create-*.json, seated/ and cord-out4/ pose checks, tex-*.png) and
art/source/pieces-HUM_M.json. Not stamped; the garment-reviewer has not looked yet.

## Design

- What it is, in plain words: a gentleman's monocle: a round gold rim with a glass lens, worn in the eye socket, and
  a doubled black silk cord from the rim's lug down to the waistcoat's lapel, bound by a small gold whipping with a
  frayed end. It is our copy of Larian's HUM_M_CLT_Headwear_Monocle, with our own colouring: a polished gold rim
  (Metal_Primary, the costume's gold), a black silk cord (Cloth_Secondary, the Finery's black) and a faint violet
  glass (fixed; glass takes no dye) where Larian's is its own. The shapes, UVs (except the cord's, moved to their own
  tile) and weights are Larian's.
- Its part of the costume (camp clothes, camp shoes, or an optional Underwear item), and for an optional item why
  the costume makes sense without it: the Harlequin Finery, the Underwear slot's optional extra. On Body Type 1 it is
  the long glove; on Body Type 2 the monocle. The suit, cravat and boots are a whole costume without it; it is the
  dandy's finishing touch.
- Could it be cut and sewn; what each piece is made of: yes, it is a real object: a drawn-wire gold rim with two
  wire gallery bows and a pierced lug, a ground glass disc in the rim's groove, a silk cord looped through the lug,
  its two strands whipped together with gold thread at the foot.
- Would a garment designer do it this way; what each piece is for: yes, as a period monocle: the galleries brace it
  against brow and cheek, the lug takes the cord, the cord stops it falling when it drops from the eye. Larian's
  design, unchanged.
- When she moves, what keeps each resting or lapped piece in place: the rim is held in the eye socket between brow
  and cheek (in game: rigid on Head_M). The cord hangs from the lug and moves with Head_M, Neck_M and Chest_M by
  Larian's own weights.
- Where each piece ends, and whether the source shows that end or it is a guess: the cord's top is a loop through the
  lug; both strands end in the whipping at 159.6-160.1 cm, the frayed tuft below it at 159.3-159.8 cm, at the
  waistcoat's lapel edge. All seen on Larian's mesh. The end hangs free, as on Larian's (no pin or buttonhole).

## Fit

- Which pieces hang and which are skin tight: rim, lens and whipping are rigid; the cord and its end hang. Nothing is
  skin tight.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): the cord leaves the lug at 181.5 cm,
  15 mm off the face, and hangs straight down in front of the jaw and the stock to the lapel; at rest it clears the
  stock by 37 mm, the shirt 22 mm, the jabot 7 mm, the waistcoat 15 mm, the body 31 mm. It touches none of them.
- What each skin-tight piece shows of the form under it: none is skin tight.
- Ease, length and where the edges fall: one rigid seat for all 28 masculine player heads that wear the HUM_M mesh
  (human 9, half-elf 6, elf/drow 7, tiefling 6): rim and lens moved (0.5, 7.0, -4.5) mm (outward, forward, down),
  pitched -7 and yawed -2 degrees about the lens centre (tools/seat_harlequin_m_monocle.py). Rim against skin, worst
  per race, before (Larian's seat) and after: human embed 5.9 / 0.0, float 0.4 / 6.5 mm; half-elf 5.7 / 0.0, 0.0 /
  6.3; elf 8.8 / 0.3, 1.1 / 5.0; tiefling 8.8 / 2.0, 0.0 / 3.3 (targets: embed at most 2 mm, float at most about 8 mm).
  Lens centre 3.1-12.4 mm off the pupils' axis (it was 1.2-8.2), lens 10-19 mm in front of the eyeball, and the
  eyelashes now stay behind the lens on every head (at Larian's seat they poked through it on most). Brows are painted
  on the head; hair, beards and horns are other visuals, not measured. The cord: its top follows the lug, its lowest
  60 mm eased 4 mm outward, knot and end with it; length kept (230.6 mm centre line, both before and after).
- Each joint a piece crosses (knee, ankle, elbow, wrist, hand, hip), and whether it creases there and how: the cord
  crosses the neck (Head_M to Neck_M to Chest_M weights, Larian's). Crossings with our suit and body, 40 frames a loop,
  human and elf idle, walk, run and sprint: 0 pairs against stock, shirt, jabot, waistcoat, body and head in every
  loop; least gap 0.9 mm (waistcoat, human walk). Larian's untouched cord in the same poses: up to 220 jabot pairs
  (human run), 182 (elf walk), 67 (elf idle), 46 waistcoat pairs (human walk).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Rim, galleries, lug (HQM_Monocle) | rigid | the eye socket, between brow and cheek (Head_M) | over the lens's edge: the lens sits in the rim's groove (96 crossing pairs, Larian's) | solid wire, 8.7 mm deep | round | closed ring; the lug on the temple side |
| Lens (HQM_Monocle_Lens, glass) | rigid | the rim's groove | under the rim at its edge | one sheet facing out (Larian's; its back is never seen against the face) | round, in the groove | closed disc |
| Cord (HQM_MonocleCord) | hangs | a loop through the lug | through the lug (the loop); under the whipping at the foot | two strands, about 1.1 mm each, alpha cards drawn both sides | round (cards) | top: the loop round the lug; foot: the whipping |
| Whipping (HQM_MonocleKnot) | rigid | tension round both strands | over the cord's strands | about 4 mm | round | closed wrap |
| Frayed end (HQM_MonocleEnd) | hangs | comes out of the whipping | under the whipping | tuft, about 4 mm | frayed | free, at the waistcoat's lapel edge |

## Opening

The monocle has no fastening: it comes out of the eye socket with a lift of the brow and the cord comes with it.
The rim is a closed ring round the lens; the cord's loop is closed through the lug. Nothing passes over the head.

## Independent review

garment-reviewer, 2026-12-10, the six `tex-*.png` in projects/harlequin/review/bt2/monocle-r1/ (no source picture):
- **The cord's lower end is fastened to nothing.** Larian's design, kept: the game's NPCs wear it with a free end.
  Offered to the user (a pin to the waistcoat); left.
- **The glass stands forward of the socket, nothing grips it; the gallery wires' contact could not be judged.** Ours in
  part: the one seat for 28 heads moved it 7 mm forward so it is never more than 2 mm inside any head's skin and the
  lashes stay behind the lens (worst float 3.3-6.5 mm by race). Larian's seat embedded 5.9-8.8 mm. To judge in game.
- **The cord leans back toward the chest.** Larian's weights (Head, Neck, Chest) and line; its lowest 60 mm moved 4 mm
  outward to clear our jabot and waistcoat (0 crossings in the eight loops; Larian's crossed them up to 220 pairs).
- **A dark block between lug and rim.** Larian's cord loop round the lug, now black like the cord. Left; to revisit if
  it shows at game distance.
- **The "knot" reads as a gold whipping.** Larian's part, gold with the hardware. Left.
- Could not judge: lens thickness in the rim, the cord tip, the lens diameter (Larian's, about 32 mm), rim facets.
- Sound: reads at once as a gold monocle on a cord; rim, lug and cord have real thickness; nothing stuck to the skin.

<!-- audited-meshes
HUM_M.glb 8ab5d2b7cf0140b5fcf090577d38510450ff8eab4edf67b16c37a0717be2899a
-->
