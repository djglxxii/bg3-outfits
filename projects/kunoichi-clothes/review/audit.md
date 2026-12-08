# Garment review: Kunoichi Top, Skirt and Fan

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

1.0.0.24 (2026-12-06): the fan and its hip cord join this item (the user: the fan is part of the costume, "call it Top,
Skirt and Fan"); until now they were the Fan and Headband, an Underwear item. Nothing of the fan moved: the same mesh,
weights and maps (its own set, `layer_suffix` "_Fan", the Headband's atlas). Why: without the fan the back channel
stands 2.5-3.5 cm off the small of the back (its outer face 23-25 mm past the tape line at z 1.10-1.12;
`projects/kunoichi/review/skirt-back-standoff.png`), a gap the fan fills; as an optional extra the skirt had to look
right without it. Tieflings draw `TIF_F.glb`, this item without the fan and cord, since her tail would pass through the
fan; the tail covers the standoff there (the user, 2026-12-06). Pieces other than the fan are unchanged.

1.0.0.25 (2026-12-06): the fan opened and the hip cord tied (the user: "go with A", the fan opened about 15-20 degrees
so the ribs show as a stepped wedge with the red leaf between them, as in the source; "go ahead with the knot on the
hip cord"). The fan is rebuilt: 12 sticks (two guards, ten inner sticks) stacked on one rivet and spread 18 degrees,
with a pleated paper leaf over their upper 60%; painted wood, leaf and metal (its first real texture: until now it
was one brown fill). The hip cord is tied in an overhand knot at her back just to her left of the fan, with two short
tails ending in stopper knots. The skirt, top and brief are unchanged.

1.0.0.26 (2026-12-06): maps only. The fan's sticks dark walnut (the user: "make the sticks dark wood so the leaf stands
out"; `WOOD` in `tools/texture_kunoichi.py`, Leather_Primary 0.063/0.030/0.017). The meshes are 1.0.0.25's: re-exported
for the maps, the GLBs differ only in the tangents of 3 vertices (0.0001 at most, in Body and Skirt), which the
exporter does not repeat exactly from one run to the next; positions, normals, UVs, weights and indices identical.

1.0.0.31 (2026-12-06): maps and UVs only. The fan's maps ship at 1024, half the Headband's 2048 atlas they are cut
from (the user: "let's do the fan maps at 1024"; `half_png` in `tools/export_kunoichi.py`, 2x2 means). Re-exported, so
the fan's UVs move to the atlas as the Headband reflowed it in 1.0.0.29 (the 1.0.0.30 pak still carried the 1.0.0.26
UVs with the 1.0.0.26 maps, a matching pair). Positions, normals and weights identical to 1.0.0.30 in both GLBs;
Body and Skirt differ only in tangents (1e-4); the fan's 13056 triangles have the same corners, some now pointing at
another copy of a seam vertex, as its UV seams moved. Every one of the fan's 13056 triangles samples the same dye
channel as before; the 1024 maps against the 2048 at the same UVs: median 0, p95 13 levels. Renders and reviews stand.

1.0.0.36 (2026-12-08): the back half-skirt reshaped onto the game's body colliders, as test D of 1.0.0.35, which the user picked in game ("yes D is better. let's switch to that"; seen on elf and tiefling too). The meshes are D's, byte for byte in positions, weights and cloth paint; the workbench is saved with the reshape (backup `kunoichi-pre-backD.blend`). D's review, as it was written for the test item:

**Seat test D (2026-12-08, build 1.0.0.35):** the user, on 1.0.0.34: the back "seems to cup her buttocks but in
reality the garment should just hang". This item is the Top, Skirt and Fan with one change: the back half-skirt's
mesh (and its proxy, vertex for vertex) reshaped by `tools/kunoichi_skirt_back_d.py` so that from the seat down it
hangs on the game's own body cloth colliders (+3 mm) instead of 13-32 mm inside them. Why: the game pushes free cloth
out of those colliders, which put a step at the held edge and a pouch over each thigh; drawn where the game would put
it, there is nothing to push. The push is horizontal, fades in from the channel seam (none) to the seat's fullest point
(z 1.00, all), is full within 50 degrees of the centre back and gone by 75 (the half-skirt's sides, where her hands
pass, keep their shape), and leaves the cloth within 6 mm of the fan and its cord's tails as it is (fading in over the
next 20 mm). Weights and cloth paint are made by `tools/skin_kunoichi.py` on the new shape, as for the Top, Skirt and
Fan (the paint is by height, and the push changes no heights). Everything else is that item's, so the review below is
that item's, with these answers for the changed piece:

- Design: unchanged; the back half-skirt is the same cut, hung differently.
- Fit: the back half-skirt hangs. It runs out from the back channel like an A-line and falls straight from the seat's
  fullest point: at 6.5 cm off the centre line y -13.3 -> -15.2 cm at z 1.00, -12.3 -> -14.8 at 0.88, -11.3 -> -14.4 at
  the hem (0.76); at 10 cm -12.8 -> -14.9 at 0.88; at the centre back (the fold) unchanged, -18.4 at 0.88. Its inner face
  stands 23 mm off the skin at the seat's fullest point (4 mm on the Top, Skirt and Fan), 26 mm at z 0.97: the cost of
  the game's colliders, which stand 13-17 mm out from her seat there. It no longer follows the underside of the seat
  inward (the cupping). Inside the colliders by more than 1 mm, below z 1.00 and within 50 degrees of the centre back:
  475 vertices (31.6 mm at most) -> 10 (5.9 mm), all beside the fan, where it holds the cloth.
- Construction: unchanged (the same piece, layers, 1.5 mm thickness, bound edges, channel seam); the outer face and
  binding move with the inner face, so the thickness is kept. At rest the skirt crosses nothing of its own, the fan or
  the cord, and the body's pieces 108 pairs as on the Top, Skirt and Fan (the export's gate).
- In the game's loops (`tools/check_kunoichi_seat.py`, the held and graded back against the body, most pairs in a frame,
  human and elf): idle 13, walk 106, run 0, sprint 0, elf idle 7, elf walk 14, elf run 0, elf sprint 1, sneak 20, sneak
  walk 83 (80), sneak end 28, sit 45, pick-up 33 (39), landing 44: the same as the Top, Skirt and Fan's, at the same
  places (the half-skirt's ends at her sides and the centre fold, which did not move). A first try that pushed the sides
  out too made the elf walk's hand cross the half-skirt's right end, 14 -> 104 pairs, all the hand's faces: hence the
  fade by angle.
- Renders: `renders-1035/` (moved here from the test project).

## Design

- What it is, in plain words: a satin halter crop top that wraps across the front and laces up each side, its collar
  hooked at the nape and its open back tied across with cords; a brief; and a short skirt of two panels, a front
  panel hanging between the legs to the stocking tops and a back half-skirt over the seat, each sewn to a white
  drawstring channel round the hips, the hips open between them, the cord tied in a bow at her left hip; and a closed
  folding war fan, opened a little, carried upright at the centre of her back, held by a white cord round her hips and
  tied in a knot beside it (in this item since 1.0.0.24; opened and tied 1.0.0.25).
- Which part of the costume it is: the top half, the costume's main garments, the fan with them (an outfit is one
  costume: the fan is no longer an optional extra). On tieflings without the fan (`TIF_F.glb`).
- Could it be cut and sewn; what each piece is made of: the top's panels, bands and the skirt's panels are satin,
  cut flat and sewn (drafted and draped in Marvelous Designer); the channels are a folded strip of white cloth with
  the cord inside; the cords are round braided cord with knots and threaded tassels; the eyelets are metal rings
  (painted), the hook-and-eye metal. The fan: wooden sticks (lacquered dark red), a brass rivet through their tails,
  a pleated paper leaf glued over the inner sticks' upper part and to the two guards. The back channel is a contoured strip (its cut unrolled from the placed band,
  area 0.998 of its place) because it climbs to the centre back; the half-skirt is an A-line sector, longer at the
  centre back by the channel's rise.
- Would a garment designer do it this way; what each piece is for: the wrap and the side lacing shape the top to the
  bust; the collar and nape hook hold it up; the back cords keep the sides from swinging out; the channels carry the
  panels on the cord; the hip cord carries the fan and is tied off in a knot, so it comes off; the open hips are the design (the source shows bare hips). A drawstring channel that rises at
  the back follows a tipped pelvis, as a low-rise waistband does.
- When she moves, what keeps each resting or lapped piece in place: the top's wrap end is laced through the lowest
  right eyelet (1.0.0.11); the bands are sewn to the panels; the skirt hangs from its channels, which the tied cord
  holds round the hips; below the seam the panels are cloth in game (held to z 0.97 at the sides, rising with the seam
  to 1.004 at the centre back). The fan is pressed against her back by the taut hip cord that crosses it, and moves on
  the back channel's weights (rigid: Root_M 0.70, Spine1_M 0.21, the hips' twist bones 0.09); the cord on the
  channels' and the skin's weights. Open (independent review, 2026-12-05): one pass of the cord would let a real fan
  turn and slip when she bends or sits. The knot is on the cord's weights where it is tied; its tails lie on the skirt's
  back and move with it (handed over from the knot's set to the skirt's 5-25 mm below the knot: on the knot's set the
  skirt came through them in every loop, 35-576 pairs; now 0 in the idle, walk and run, human and elf).

## Fit

- Which pieces hang and which are skin tight: the top is fitted over the bust and hangs from it below (bridging under
  the bust); the brief is skin tight; the channels are taut on the tape line round the hips; the panels hang.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): measured on drape h, frame 300
  (`mdsew.hull_depth`): front channel 0.0 at most, back channel 1.3, front panel 0.0, back half-skirt 3.7 (p95 0.0).
  The back channel bridges the cleft and the small of the back: its seam 38 mm out from the skin at the centre back,
  its top edge 15 mm (prep's ray-cast sections). The half-skirt leaves the body at the seat's widest point and falls clear behind the thighs.
- The hip cord lies on the hull of what it crosses (body, skirt, sash and fan): over the fan and across the small of
  the back without dipping, at least 1.7 mm off the skin (2.5 mm off the hull [mine]); 2.4 mm inside the hull at most.
  The fan pack 98-120 cm, leaning 19.1 degrees top in, its face 14 mm off what it rests on (mean), 42 mm at most;
  27.4 mm off the skin at least. Opened 18 degrees it is about 8 cm across the guards' tops. The knot at her back left
  ((0.065, -0.111, 1.125), 62 degrees round from her left side toward the back, clear of where her hands rest; at -8
  degrees it lay under her resting hand), its ball 5 mm out and 1.5 mm up from the cord's line, clear of the channel's
  top edge; tails 4.0 and 5.5 cm, 9 mm apart.
- What each skin-tight piece shows of the form under it: the brief follows the body's surface (unchanged since it
  passed in game). The top shows the bust's form; it was made to measure and seen in game ("resting on the body").
- Ease, length and where the edges fall: channels 30 mm tall; the back's top at pack 113.2 cm at the centre back,
  110 at the sides; the front's top at 110.2. The front panel ends at the stocking tops (78.7); the half-skirt's hem
  is level, its lowest point at 76.9-78.1 cm all round (measured every 20 degrees on the workbench). Open hips about 35 degrees each side. Channels' top edge off the hull: 2 mm
  [mine]. At the back channel's side ends the top edge is 10-12 mm off the skin and the seam 11-13 (the first
  1.0.0.14 drape: 13-15 and 8, an outward curl the reviewer read as a cuff); the front channel's ends 6-7 and 11-12.
- How the cloth is held (1.0.0.23, 2026-12-06): pinned above z 0.97 (rising to 1.007 at the centre back with the
  channel), then the proxy blends to free over 12 cm all round, front and back. Behind it was 25 cm until 1.0.0.22: the
  seat and thigh came through the back in the sneak walk, seen in game; the user tried 12 and 4 cm and took 12 ("the
  best looking physics in the way it moves"). Mesh unchanged; only the proxy's paint and the drawn mesh's free rows.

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
| Fan sticks (2 guards, 10 inner) | rigid | the rivet through their tails | stacked in layers on the rivet, guards outermost; the leaf glued over the inner sticks' upper part (their tops 1.5 mm inside it) | guards 2.0, inner 1.2; stack 16 | rounded edges (stadium section), round tails below the rivet | the guards at the leaf's top; the inner sticks inside the leaf |
| Fan leaf | rigid, pleated | glued to the inner sticks and the guards' inner faces | between the guards; 23 folds alternately at the back and the front of the inner stack | 0.7, square to each panel, mitred folds | closed edges top and bottom (the leaf's own thickness, capped) | the guards' inner faces |
| Rivet | rigid | through the stick stack | its heads stand 0.8 mm proud of each guard | metal, 5 mm across | domed heads | both guards |
| Fan (as a whole) | rigid | the hip cord across its back | over the back channel and the half-skirt's top, under the hip cord; the cord's tension holds it | 17.6 at the rivet | — | its pivot end, down |
| Hip cord (the fan's) | taut | its own tension round the hips, tied | over the skirt's channels' top and over the fan; over the brief's hip string at the open hips (sunk 0.9 mm into it at x +-15 cm, z 1.10: 80 crossing pairs, both cords 4-5 mm) | closed cord, 5 mm | round | its two ends meet in the knot |
| Hip cord knot and tails | knot rigid on the cord; tails hang (straight from the knot to the channel's edge, then plumb: drawn as a hung cord, after the fourth look's Z-bends) | the knot | the ball over the cord's two ends (inside it); the tails over the skirt's back, lying on it | knot 9.5 mm; cord 5 mm | the tails end in stopper knots with a short cut tuft below | the stopper knots, 4.0 and 5.5 cm below the knot |
| Sash cord | taut | itself, tied; it runs in the channels | in the channels; over the brief at the open hips, 2.5 mm off the tape line (no contact at rest) | closed cord, 4 | round | the bow at her left hip, knotted ends |

Measured on the workbench 2026-12-06 (1.0.0.25): the fan is 14 closed parts (12 sticks, the leaf, the rivet), 0 open
edges, 0 faces wound against their neighbours; its own crossings at rest are 2209 triangle pairs, all by design (the
rivet through the stack, the inner sticks' tops inside the leaf), and the cord's 249 (the ring's ends inside the knot
ball, the tails' tops inside the ball and their stopper knots); none between fan and cord, none with the skirt. The
export gate counts these (`JOINTS_FAN` 2458). Triangles: fan 6280 (the sticks' rows every 30 mm; 11720 with rows
every 6 mm, the same shape), cord with knot 6776; the item's Fan mesh 13056 (1.0.0.24: 7996).

Measured on the workbench 2026-12-05: the skirt and sash have no open edges. The fan and its cord (the Fan and
Headband's review, 2026-12-05): no open edges; at rest they cross nothing of the skirt or the body. Joined to this item
(1.0.0.24) the export counts them against the top's other pieces too: 152 triangle pairs, all the hip cord over the
brief's hip string at the open hips (above); millimetre-sized, left as it is. In the game's loops (1.0.0.14): the cord
against the skirt 0 in idle, walk, run and sprint, sneak 206, sit 80; against the body more where the hip flexes at her
right open hip (landing 88, pick-up 116, inspect 152, sprint 104); the fan against the held skirt 25 in the sprint, 12-13
in the sneak walk and jump. Passed in game with the skirt since 1.0.0.16. Opened (1.0.0.25, human and elf loops): the
fan against the held skirt 79 (human) and 53 (elf) pairs in 4 frames of the sprint, 35 in the sneak walk, 43-44 in the
jump and assist, at its right guard where the cord crosses it (the closed fan: 25, 21, 12, 13); the cord against the
skirt 0 in idle, walk and run, and in the sprint 222 (human) and 310 (elf) in 5-7 frames, all at the front panel's
lower part (z 0.87-0.93) flying up in the skinned check, which the game moves as cloth; the knot and tails nowhere
through the skirt in the posed renders (idle, run, sprint, sneak walk). The cord's own crossings rise from 249 at rest
by 80-100 pairs in motion, all inside the tails where their stopper knots sit (the tails bend between the knot's
weights and the skirt's); unseen in the posed renders.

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
Construction check of the fan and its cord (2026-12-06, 1.0.0.25, `construction-check-fan.json`), 1 warning,
answered: KN_FanCord, 3 cord ends reaching nothing within 4 mm, all in the tails below the knot. Two are the tails'
cut tufts below their stopper knots (z 1.058 and 1.073), a stopper knot's tail as the sash's; the third (z 1.091) is
the upper stopper knot, a ball threaded on its tail 3.5 mm off its line, read as an end. Right as they are. The fan:
99% with a back layer (the leaf 0.7 mm and the sticks 1.2-2.0 apart, median 1.1), no raw edges.
Also found with it: the sash has 32 edges between faces wound opposite ways where it enters the channels, the top's
cords 46 at the side lacing, the nape bow 16 at its knot (face winding, `bmesh` is_contiguous). All are inside knots or
channels; not fixed in this build, put to the user.

## Opening

The top opens at the nape (hook and eye, the bow) and by unlacing the sides; it goes on over the head with the back
cords untied. The skirt opens by untying the bow at her left hip: the channels slide on the cord. The brief pulls on.
The fan's hip cord unties at the knot at her back left (1.0.0.25); the fan slides out from under it.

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

Third look (2026-12-06, build 1.0.0.24, the fan joined to this item): the garment-reviewer saw the 39 renders in
`renders-1024/` (as the second look's, plus the fan in its hip cord from behind, the side and above, the hip cord at the
front and her left, and the hip cord over the brief's hip string) and the source pictures. Nothing new in the fan's
move: its faults are the Fan and Headband's of 2026-12-05, in pieces unchanged since (put to the user then, open):
1. One pass of the hip cord holds the fan: it would pivot out and slide down; a maker would wrap it twice or tie the
   fan's pivot end to the cord with a loop.
2. The hip cord shows no knot or ends: a closed ring she could not put on; a maker would tie it off, for example into
   the sash bow at her left hip.
Skirt faults it found again: the half-skirt's centre groove and the hem's arch between the thighs (second look, 1);
new: sharp creases in the satin just under the back channel (close-back-channel-end-her-left,
close-fan-in-hip-cord-back), drape h's own, unchanged since 1.0.0.14, and the skirt passed in game in 1.0.0.16. It
could not judge: the cord inside the channels (a section), the top's side edges and the half-skirt's ends (grazing
close-ups), the fan's texture, the brief's stretch, the bust points under even light. The tiefling mesh (`TIF_F.glb`)
is this item without the fan and cord, as the 1.0.0.23 renders showed it (`projects/kunoichi/review/skirt-back-standoff.png`).
These faults are put to the user with the build (2026-12-06).

Fourth look (2026-12-06, build 1.0.0.25, the opened fan and the tied hip cord): the garment-reviewer saw the 44
renders in `renders-1025/` (the third look's, plus the rivet from behind and her right, the leaf's top edge, and the
hip cord's knot from behind and the side) and the source pictures. New faults and what was done:
1. The hip cord's tails bent in a sharp Z about 1 cm below the knot, like bent wire: each tail was pushed out point by
   point where the channel's top edge stood out. Now drawn as a hung cord (straight from the knot to the edge it rests
   on, plumb below it; `hang` in `tools/create_kunoichi_accessories.py`), re-rendered. Follow-up look on the new
   close-ups and posed frames (idle, run, sprint, sneak walk): the tails "read as cord", curving smoothly over the
   channel; left, a mild outward turn where each leaves the knot's ball, which a cord coming out of a knot makes.
2. Asked: where the cord passes the fan's guards it seemed to step. Seen from above (`fan-above`, posed renders): it
   runs straight across the fan's face and bends only at the two guards, as a taut cord over a rigid object; the
   reviewer agreed ("sound").
Standing from before, put to the user (open): the fan held by one pass of the cord (Q6); the half-skirt's valley under
the fan's pivot and the hem's arch between the thighs (Q8); the headband's ball knot and board-straight tails (Q2, Q9;
the Headband's review). It could not judge in grey: whether the knot ball reads as a knot and the pointed tail tips as
cut ends, whether the leaf reads pleated, and the fan's colours (the textured views show sticks and leaf in close
reds; the source's sticks are dark wood). Its differences from the reference are the third look's.

Differences from the reference it listed: a front panel with a square hem instead of a draped one with pointed hems;
the sash tied at her left hip with beads (the source: front left, tassels); a standing collar with a hook and bow
instead of a narrow halter band; crossed lacing instead of plain ties; the half-skirt wraps toward the front of the
hips.

Fifth look (2026-12-08, test D, build 1.0.0.35): the garment-reviewer saw the 44 renders in `renders-1035/` and the
source pictures, without this table. It found nothing new in the reshaped back; its faults are earlier looks' in parts
D did not move, each put to the user before:
1. A vertical valley down the half-skirt's centre back and the hem arched up between the thighs (second look, 1).
   Measured on D's proxy: the centre is a fold that stands out, not a valley that sinks in: y -20.5 cm at the centre at
   z 0.80 against -14.2 beside it (A: -12.6), -17.9 against -14.1 at 0.90. D brings the flanks out toward the fold, so
   the shadow at each side of it is shallower than A's. The hem's heights are unchanged (the push is horizontal).
2. A horizontal roll about 3 cm under the back channel (third look, "sharp creases just under the back channel"): drape
   h's own, above where D's push starts to matter; unchanged.
3. The half-skirt's top corners stand about 1 cm past the channel ends at both open hips (second look, 2): unchanged.
4. The fan held by one pass of the hip cord (Q6): unchanged.
Could not judge: the crease's spikes at the back channel's left end (drape h's, as 2), the top's side edges and lap end
(made-to-measure top, passed in game), the brief's stretch and strings at the open hips, the channel ends where the cord
comes out: all unchanged by D. Differences from the reference: as before.

<!-- audited-meshes
HUM_F.glb 645b439c7627189d415aa2fa995c3844770003ad2c94ae8a6239d9c0edaa7b14
TIF_F.glb fa447ef5c900c2a296fddf8d8eb559b808c826c16dd7881cc7da32b48788fce5
-->
