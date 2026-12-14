# Garment review: Tangerine Tide Bo Staff

The questions and rules: docs/garment-review.md. Not a garment: a held weapon, the first we have made (2026-12-14).
Most fit questions don't apply; answered as they do. Mesh: `tools/create_tangerine_tide_staff.py`, maps:
`tools/texture_tangerine_tide_staff.py`, renders: `review/tex3/`.

## Design

- What it is, in plain words: a bo staff. A straight hardwood pole, 1.904 m long, round, tapering from 38 mm thick at
  the middle to 33 mm near the ends, with rounded (domed) ends and a 36 cm leather-cord wrap at the middle for the
  hands. The user's example picture shows a plain dark reddish-brown staff; the wrapped grip is the user's choice
  ("wrapped grip", 2026-12-14).
- Its part of the costume: an optional extra, a weapon in the main-hand slot. The costume makes sense without it.
  Its stats are vanilla's quarterstaff (WPN_Quarterstaff, by `using`), its template's parent Larian's
  WPN_HUM_Quarterstaff_A_0; only the look is ours.
- Could it be made; what of: turned and sanded hardwood, a leather cord wound over the middle and tied off. Yes.
- Would a maker do it this way; what each part is for: the taper and domed ends are how bo staffs are turned (balance,
  no splintering ends); the wrap gives the hands grip where they hold it.
- When she moves, what keeps each part in place: one rigid object; the cord is glued and bound at its ends (two to
  three tight straight turns, drawn).
- Where each part ends: the staff's ends are vanilla's (z -1.363 and +0.541 from the weapon's root); the grip is
  centred on the hand's attachment dummy (z -0.411, the staff's middle), inside Larian's grip-zone guide (z -0.814 to
  -0.008). Length and centring are vanilla's so the game's holds and sheath fit; the wrap's length is mine.

## Fit

- Which pieces hang and which are skin tight: neither; it is held. It hangs on vanilla's own Dummy_Sheath and
  Dummy_Attachment dummies, copied from WPN_HUM_Quarterstaff_A_0, so it sits in the hand and on the back where
  Larian's quarterstaff does.
- Where each hanging piece leaves the body and what it bridges: not applicable.
- What each skin-tight piece shows of the form under it: not applicable.
- Ease, length and where the edges fall: 38 mm at the middle against vanilla's 33-55 mm (gnarled, average about
  44 mm) and Larian's 44 mm grip guide, so the closing hand may show a few mm of air in game; to check in game.
- Each joint a piece crosses: none. Whether the hands close round it, and whether it clips her body or clothes when
  sheathed, are game checks (the hold and sheath are vanilla's).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Staff | held | the hand (Dummy_Attachment), the back when stowed (Dummy_Sheath) | the wrap lies over it | solid wood, 33-38 mm round | domed ends, 12 mm | z -1.363 and +0.541 |
| Grip wrap | lies on the staff | wound tight, bound at both ends | over the staff; its ends are three straight binding turns | raised 1.6 mm, a 4 mm cord in a close helix (drawn, the raise modelled) | 3 mm bevel at each end | z -0.591 to -0.231 |

## Opening

Nothing opens or fastens; it is one rigid piece. No closed rings.

## Independent review

Not run: the garment-reviewer judges how a garment fits a body, and this is a held object with vanilla's holds. My own
look at `review/tex3/` (whole, grip, raking grip, both ends): straight, even taper, clean domes, the cord's turns
read; one faint tone line in the wood about 5 cm above the bottom end, at close range only. The in-game test decides
the hand fit and the sheathed position.

## Darker wood and its own icon (14 December)

The user: "make it a darker wood, and give it its own icon". Texture only: the wood at about half the swatch's light,
a touch warmer, and the cord near-black so the grip still reads (`review/tex4/`). The icon: an image-model painting
from `review/icon-reference.png`, its wood darkened afterwards to match (`art/icon/TangerineTideStaff.png`).

<!-- audited-meshes
WPN.gltf 4f53d0b0be18fd36e91186f49c903b0328d79e0021fbea8dd91b67e2cd789d45
-->
