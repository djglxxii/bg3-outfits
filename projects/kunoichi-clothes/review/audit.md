# Garment review: Kunoichi Top and Skirt

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-clothes --stamp`.

Build 1.0.0.14 (2026-12-05). Changed in this build, the skirt only: the back channel rises 30 mm to the centre back so
it covers the top of the cleft (the user, on 1.0.0.13: "it should just barely cover the buttocks crack"); the
half-skirt is cut 30 mm longer at the centre back so its hem stays level; the channels' top edge lies closer on the
hips; the held part of the skirt keeps the thighs' weights higher up and holds to the seam (the idle clipping at the
thigh sides); the sash's spans over the open hips and its knot stand 2.5 mm off the tape line. Drape h
(`tools/kunoichi_md_skirt.py`), imported from its frame 300. The top and brief are unchanged since 1.0.0.12, when the
top passed in game.

1.0.0.16 (2026-12-05): weights only, the rest mesh unchanged (so the renders and both reviews stand). In game on an
elf the thigh came through the half-skirt's left end at mid-thigh in the idle; elves have their own idle, walk, run
and sprint, and the check had run only the human loops. The held part (to z 0.907 at the sides) now keeps the skin's
weights all the way down (HANG_TOP .84-.89, `tools/skin_kunoichi.py`). Skirt against body, held faces: elf idle 7 -> 0,
elf walk 0, run 22, sprint 307; human loops: idle/walk/run 0 as before, sit 77 -> 0, landing 139 -> 66, inspect
415 -> 325, sneak 233 -> 198, the rest unchanged. The sash in the elf loops: 365 in the idle (0 in the human idle),
behind the bow at her left hip; the bow stays outside the hip in the posed renders. Watch it.

## Design

- What it is, in plain words: a satin halter crop top that wraps across the front and laces up each side, its collar
  hooked at the nape and its open back tied across with cords; a brief; and a short skirt of two panels, a front
  panel hanging between the legs to the stocking tops and a back half-skirt over the seat, each sewn to a white
  drawstring channel round the hips, the hips open between them, the cord tied in a bow at her left hip.
- Could it be cut and sewn; what each piece is made of: the top's panels, bands and the skirt's panels are satin,
  cut flat and sewn (drafted and draped in Marvelous Designer); the channels are a folded strip of white cloth with
  the cord inside; the cords are round braided cord with knots and threaded tassels; the eyelets are metal rings
  (painted), the hook-and-eye metal. The back channel is a contoured strip (its cut unrolled from the placed band,
  area 0.998 of its place) because it climbs to the centre back; the half-skirt is an A-line sector, longer at the
  centre back by the channel's rise.
- Would a garment designer do it this way; what each piece is for: the wrap and the side lacing shape the top to the
  bust; the collar and nape hook hold it up; the back cords keep the sides from swinging out; the channels carry the
  panels on the cord; the open hips are the design (the source shows bare hips). A drawstring channel that rises at
  the back follows a tipped pelvis, as a low-rise waistband does.
- When she moves, what keeps each resting or lapped piece in place: the top's wrap end is laced through the lowest
  right eyelet (1.0.0.11); the bands are sewn to the panels; the skirt hangs from its channels, which the tied cord
  holds round the hips; below the seam the panels are cloth in game (held to z 0.97 at the sides, rising with the seam
  to 1.004 at the centre back).

## Fit

- Which pieces hang and which are skin tight: the top is fitted over the bust and hangs from it below (bridging under
  the bust); the brief is skin tight; the channels are taut on the tape line round the hips; the panels hang.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): measured on drape h, frame 300
  (`mdsew.hull_depth`): front channel 0.0 at most, back channel 1.3, front panel 0.0, back half-skirt 3.7 (p95 0.0).
  The back channel bridges the cleft and the small of the back: its seam 38 mm out from the skin at the centre back,
  its top edge 15 mm (prep's ray-cast sections). The half-skirt leaves the body at the seat's widest point and falls clear behind the thighs.
- What each skin-tight piece shows of the form under it: the brief follows the body's surface (unchanged since it
  passed in game). The top shows the bust's form; it was made to measure and seen in game ("resting on the body").
- Ease, length and where the edges fall: channels 30 mm tall; the back's top at pack 113.2 cm at the centre back,
  110 at the sides; the front's top at 110.2. The front panel ends at the stocking tops (78.7); the half-skirt's hem
  is level, its lowest point at 76.9-78.1 cm all round (measured every 20 degrees on the workbench). Open hips about 35 degrees each side. Channels' top edge off the hull: 2 mm
  [mine]. At the back channel's side ends the top edge is 10-12 mm off the skin and the seam 11-13 (the first
  1.0.0.14 drape: 13-15 and 8, an outward curl the reviewer read as a cuff); the front channel's ends 6-7 and 11-12.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Top panels | fitted, hang below the bust | the collar hooked at the nape; the side lacing | under the bands where they are sewn on; the wrap's left band laps over the right hem band, laced through the lowest right eyelet | 2 layers, 1.5 (95% with a back layer; the open edges are the bands' seams) | under the bands | the collar slit (hook and eye) |
| Top bands (hem, wrap, collar) | fitted | sewn to the panels' edges | over the panels' edges; the lapped end laced closed | 2 layers, 3.0 | turned (the lap's edge turned, 1.0.0.9) | the lapped end at her right side, in the lacing |
| Side lacing and back cords | taut | eyelets in the panels; knots | over the panels; through the eyelets | closed cord, 2.2-4.4 | round | in the eyelets, knots and tassels: 6 open tube ends, all enclosed inside knots or tassels (measured) |
| Back bow, side bow, nape bow | rigid | their knots on the cords | lifted a cord's width over the runs | closed, up to 5.7 | round | knots, threaded tassels; 2 open tube ends inside the nape knot (measured) |
| Hook and eye | rigid | the collar | over the collar slit | metal | — | its shank sewn 8.8 mm along the collar |
| Brief | tight | its own stretch; the hip cords | under the skirt and channels | 1.7 median (83% with a back layer; 234 open edges at its seams, under the skirt) | bound | — |
| Front channel | taut on the hull | the sash cord through it | over the brief; the front panel sewn to its lower edge | folded strip, 6 | folded, closed ends | the open hips, both sides |
| Back channel | taut on the hull | the sash cord through it | over the brief's back; the half-skirt sewn to its lower edge | folded strip, 6 | folded, closed ends | the open hips, both sides |
| Front panel | hangs | sewn to the front channel | over the brief, under nothing | 2 layers, 1.5 | bound, white 3 mm | the stocking tops, a straight hem |
| Back half-skirt | hangs | sewn to the back channel | over the brief and seat; under the fan | 2 layers, 1.5 | bound, white 3 mm | a level hem |
| Sash cord | taut | itself, tied; it runs in the channels | in the channels; over the brief at the open hips, 2.5 mm off the tape line (no contact at rest) | closed cord, 4 | round | the bow at her left hip, knotted ends |

Measured on the workbench 2026-12-05: the skirt and sash have no open edges.

In the game's loops (the skirt's held faces only; most pairs per loop, 1.0.0.13 -> 1.0.0.14): the skirt against the
body 0 in idle, walk and run (88, 86, 47: the idle thigh-side clipping the user saw), sit 395 -> 77, landing 287 -> 139,
inspect 617 -> 415, sprint 368 -> 308. The sash against the body 0 in idle (54), but more in every moving loop: walk
84 -> 297, run 168 -> 345, pick-up 433 -> 708, at her left hip where it leaves the front channel's end and at the bow,
following the channel's thigh weights; against the brief 12 in idle (105), more in motion. Watch it in game; the next
thing to try is the sash's open-hip spans on the pelvis's weights.

Construction check (`check_garment.py --construction`, 2026-12-05, `construction-check.json`; hanging: skirt and
top), 6 warnings, each answered:
- KN_Top on the tape-measure line, 16.9 mm deep at most, 3% of it past 5 mm: every such point is in the wrap's V
  between the breasts (x -74..80, z 1.32-1.43, 249 points) or on the collar round the neck (11 points, where the
  trunk's hull is the shoulders'). The bust part is fitted, not hanging: the crossed bands pull each front to the
  other side, so its V edge lies on the breastbone, as a surplice neckline does. Right as it is (passed in game).
- KN_TopBow, 2 open loops (8 mm each) at the nape knot, and KN_TopCords, 4 (8 mm each) at the back knot and the side
  bow's knot: the cords' cut ends, each enclosed inside its knot (rays from the loop's centre meet the knot in 13-14 of
  14 directions). Hidden; right as it is.
- KN_TopCords, 10 cord ends reaching nothing within 4 mm: six are the side laces' ends, 4.4 mm from the panel because
  they go in through their eyelets and stop under the panel's outer face (1.0.0.10; the lowest right one through the
  lapped band, 1.0.0.11): ended in an eyelet. Four are the tassels' thread skirts (73-vertex parts), whose tips are the
  tassel's own fringe. Right as they are.
- KN_Brief, one open loop, 961 mm: the pouch's whole outline (front and back triangles and the strip between the legs,
  z 0.945-1.042) is a raw edge between its two faces. It is under the front panel and the half-skirt from every side at
  rest (234 of 234 points covered), but the panels are cloth and swing. A fault, unchanged since the brief was built:
  put to the user with the offer to bind it (a rolled edge, 1.5 mm).
- KN_Sash, 2 cord ends: the bow's two tails end in overhand knots with 10-17 mm of cord below each, cut: a stopper
  knot's tail. Right as it is.
Also found with it: the sash has 32 edges between faces wound opposite ways where it enters the channels, the top's
cords 46 at the side lacing, the nape bow 16 at its knot (face winding, `bmesh` is_contiguous). All are inside knots or
channels; not fixed in this build, put to the user.

## Opening

The top opens at the nape (hook and eye, the bow) and by unlacing the sides; it goes on over the head with the back
cords untied. The skirt opens by untying the bow at her left hip: the channels slide on the cord. The brief pulls on.

## Independent review

First look (2026-12-05, drape g12, the back raised with the hem): the garment-reviewer saw 27 renders of that build and
the two source pictures. Its faults and what was done:
1. A valley at the centre back of the half-skirt and a peak in the hem between the thighs: the hem rose with the
   seam. Fixed: the half-skirt is cut longer by the rise, so the hem is level (drape h).
2. The channel ends curl outward like a stiff cuff: their top edge stood 13-15 mm off the hip, the seam 8. Fixed: the
   top edge on the hull at its own height + 2 mm; now 10-12 against 11-13.
3. The top's back tie (four cords into a two-loop bow): unchanged since the top passed in game (1.0.0.12); put to the
   user as a question.

Second look (2026-12-05, drape h, this build): the 33 renders in `renders-1014/` (clay on the body, alone, one colour
per piece, the brief alone front, back and side, close-ups of the bow, tails, both open hips, the back channel's
centre, top and both ends, the front channel and panel, both half-skirt ends, the hem from behind, the side lacing,
back ties, nape, front lap and the brief's hip cord) and the two source pictures. Faults, put to the user as questions
on 2026-12-05:
1. A vertical valley runs down the half-skirt's centre back, and the hem arches up between the thighs (about 1 cm:
   78.1 cm at the centre against 77.0 either side). Measured, the cloth does not follow the cleft: at most 3.7 mm
   inside the tape line, p95 0.0. The fold is the satin's own. In game the panel is cloth below z 0.97-1.00, so its
   rest folds are where it starts. Question: does it show in game?
2. The half-skirt's ends and the channel's ends don't line up, leaving a step. Measured: the panel runs 1.4 degrees
   (about 4 mm) past the channel at her left and is flush at her right. What shows is the 6 mm channel meeting the
   1.5 mm panel. Question: close them flush (the channel's end turned down over the panel's top corner)?
3. The top's cups pull into points at the bust apex with pinch wrinkles: a maker would add a bust dart or ease the
   fullness into the under-bust band. The top is unchanged since it passed in game (1.0.0.12). Question: worth a dart?

Could not judge: the nape bow's anchor under the collar; what holds the front lap end (it is laced through the lowest
right eyelet, 1.0.0.11); how the brief goes on (its hip cords are unbroken: stretch cord); the brief's edges and the
base of its back triangle; whether the panels' hems are turned (they are bound, 3 mm white, in the textures).

Sound: it reads as a halter wrap crop top and a two-panel tie skirt over a string brief; the openings; the side
lacing, halter and sash hold the pieces; the panels hang and the brief is tight; the back channel spans the small of
the back; tassels, beads and bow tails hang.

Differences from the reference it listed: a front panel with a square hem instead of a draped one with pointed hems;
the sash tied at her left hip with beads (the source: front left, tassels); a standing collar with a hook and bow
instead of a narrow halter band; crossed lacing instead of plain ties; the half-skirt wraps toward the front of the
hips.

<!-- audited-meshes
HUM_F.glb b9d86c2b2f657992403fc54eba9c20ecf14b44e7f191ec9beb953a47e4526612
-->
