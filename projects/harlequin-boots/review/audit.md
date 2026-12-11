# Garment review: Harlequin Heels and Stockings

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-boots --stamp`.

Build 1.0.0.56, 2026-12-11: the stockings' thigh rows under the gold band smoothed (mesh; maps, MSK and every other piece byte-identical). The user, in game on a drow at the character sheet: "odd lumps at the upper leg", a raised ring just under the band, "like there is a band underneath the stocking". Measured on the built GR2 (= the workbench, mesh unchanged since 1.0.0.23): over the front half of the thigh the stocking's offset off the skin climbed from about 3.0 mm at z 0.70 to 4.4-5.5 mm at z 0.768-0.807 (the back stayed 2.4-3.1), and its radius bent out then back in (second difference +0.28 then -0.37 mm a row): a soft roll 5-8 cm tall. Its source is `create_harlequin_boots.py`'s ring rules round the thigh (no point under its neighbours less 0.3 mm from 6 rows under the band, then the max-smoothing), there since the welt rework of 2026-12-06. Present with the band hidden and with the maps off (layer split, `projects/harlequin/review/bt1-1056/diagnosis/`), so geometry, not the normal map; nothing of the Motley lies under the stocking (its lowest point z 0.838, on the welt). `tools/smooth_harlequin_stocking_top.py`: the thigh rows z 0.705-0.807 moved inward only (774 of 1,152 ring points a leg, p50 0.30 mm, max 2.00), the offset now about 3.4-3.8 mm at the front from z 0.737 to the band, with no out-and-in bend (second differences under 0.15 mm); the band's rows take the foot row's move eased out toward the welt, so its 0.8 mm lip and its top, fold and the garter clip's seat are as before. At least 1.3 mm off the thigh everywhere. Rest crossings 0 (pieces, body, the Motley's LOD0); the pose checks (idle, walk, run, sprint, human and elf) identical to 1.0.0.55's but one sprint frame (281 -> 279 stocking self-pairs). LODs rebuilt (13,231 / 7,000 / 5,209 triangles). Renders: `projects/harlequin/review/bt1-1056/` (`pairs/` 1.0.0.55 against 1.0.0.56 in the drow's and the human's idle). Every row below holds.

Before that: Build 1.0.0.55, 2026-12-11: maps only. The user, in game on the 1.0.0.54 test items: the boots look great; "the stockings I am not happy with ... revert the stockings back to the pre-model painting? Although I do like the slight creasing around the boots", too much splotchiness at the front of the knees and odd bulges at the top. `tools/texture_harlequin_boots.py --wear=reference/game/harlequin/refpack-tex-bt1/out --wear-boots-only`: the boot upper's painted crinkled patent exactly as the test item's (BM and PM texel for texel); the stockings the original satin (swatch, roughness 0.52, the scripted knee creases behind the knee as since 1.0.0.17), with no matte, silk, knit grain or wear tone, and of the painted wear only the ankle's gathering above the boot as relief (full below z 0.275 m, gone by 0.305; the collar tops out at 0.259), no tone and no roughness change. Outside the boot upper and that ankle band every map texel is the original's (BM and PM differ from the original only on the patent; NM also on 235,940 ankle texels). MSK and the dye defaults byte-identical to the original's. Mesh unchanged (`HUM_F.glb` the 1.0.0.54 bytes), so every row below holds. The test item is retired (`projects/harlequin/retired/bt1-wear-tests-1.0.0.54/`). Renders: `projects/harlequin/review/bt1-1055/`.

Before that: Build 1.0.0.23, 2026-12-07: the garter (drop strap, connector ring, clip and button per leg) is the Motley's again,
as through 1.0.0.19, and the Motley's thigh band is gone. The user: "remove the extra garter hardware and revert back
to what matched the original source image ... we'll accept that these items go together and aren't meant to split
apart". No piece of this item reshaped: the boot and stocking are as in 1.0.0.22 (reshaped calf, knee creases). The
garter's clip still sits on this item's welt; its rows are in `projects/harlequin-motley/review/audit.md`. At rest: no
crossings. Poses on both rigs: the stocking's pairs as in 1.0.0.22; the garter's crossings left with it.

Before that: build 1.0.0.22, 2026-12-07: the reshaped calf again (`pump` at 0.55, as through 1.0.0.19). The user: "With the new
garter clip strap in place, we can actually go back to the original modified lower leg, couldn't we? Because with this
change they effectively become detached items." Since 1.0.0.21 the Motley ends at its thigh band, so nothing of another
item lies below the thigh; the stocking, boot and garter are all this item's and are built on the one leg. `pump` moves
nothing above z 0.50, so the welt and garter are as in 1.0.0.21. At rest: no crossings. Poses on both rigs: the
stocking's pairs as in 1.0.0.19 (at most 445 with itself, 776 with the body, in crouch, kneel, sit, run and sprint),
the garter's as in 1.0.0.21; idle clear on the human, the elf's 3 pairs at her right clip at 3.0 s as before.

Build 1.0.0.21, 2026-12-07: no piece of this item reshaped. The Motley's new thigh band loops round the garter ring, so the ring's strap weights now include it, and the garter (which takes the ring's weights at the ring) moved by at most 0.018 in weight on 562 vertices; every position is identical (workbench before and after, compared vertex by vertex). Restamped.

Build 1.0.0.20, 2026-12-07: the standard leg and the garter. The user: "Let's just make a version with a standard
leg/foot and let me see how it looks. So then the stockings/garter/boot go to camp shoes." The stocking and boot are
built on the body's own leg (the reshaped calf, `pump`, at 0; it was 0.55 through 1.0.0.19), and the garter (per leg the
drop strap from the Motley's thigh ring, its connector ring, the clip and the clip's button) moved from the Motley into
this item as HQ_Garter, so the Motley stands on its own. Before that:

Build 1.0.0.19, 2026-12-06. The after-the-fact review of 1.0.0.15 (passed in game, "The legs look great") found four
faults. The user said "go ahead with your recommended fixes": the welt (fault 1) and the strap (fault 2) were fixed in
1.0.0.16. The zip (fault 3) and the upper's shape (fault 4) waited for the user's word; asked about them, the user said
"go ahead with your picks for all three" (2026-12-06): the zip painted as set into its slit, the shaft bridged over the
leg's hollows. Both are in 1.0.0.19. 1.0.0.17 added the stockings' knee creases (maps only). The 1.0.0.15 record is in
git (`21a1321`).

Evidence: `construction-check.json`, `renders-1023/` (60 views; the garter's close-ups show the Motley's garter on the welt; `renders-1020/` and `renders-1022/` before; `renders-1019/` 52 views and two textured ones, `tools/render_harlequin_garment_review.py`),
`audit-poses-HUM_F.json` and `audit-poses-ELF_F.json` (`tools/check_harlequin_boots_poses.py`, the human's and the
elf's idle, walk, run and sprint), `lods.json`, and the build report of `tools/create_harlequin_boots.py`.

## Design

- What it is, in plain words: patent ankle boots on a low platform and a stiletto heel, worn over opaque thigh-high
  stockings, each topped with a folded welt. Each boot has a buckled strap round the ankle (with a keeper and a back
  carrier) and a zip on the inner side.
- Its part of the costume: the bottom half, the camp shoes: the footwear and the stockings fitted inside it. The
  Motley's garter clips each stocking at the front; the two items are one costume (the user, 2026-12-07), and worn
  without the Motley the stockings stay up by their welts.
- Could it be cut and sewn; what each piece is made of: the upper is patent leather lasted to a moulded sole with a
  platform and heel. The strap is leather, the buckle metal, and the zip is set in the inner side. The stockings are
  an opaque knit, the welt doubled and folded.
- Would a garment designer do it this way; what each piece is for: the zip lets the foot into a close ankle boot, and
  the strap closes the collar round the ankle. The welt grips the thigh and holds the stocking up, as a hold-up's
  does, and the garter clips it at the front.
- When she moves, what keeps each resting or lapped piece in place: the boot is rigid on the foot (ankle and toe
  bones), its collar on the shin. The stocking keeps the leg's weights (the body's own leg since 1.0.0.20: Knee 0.8,
  Ankle 0.2 in the boot), and the strap and buckle keep the boot's. The Motley's garter clip
  takes the welt's own weights, so it moves with it. The game hides the feet, shins and knees under this
  item.
- In the game's loops, human and elf (most new crossing pairs per loop), the same as 1.0.0.15 in every loop (and
  1.0.0.19's identical to 1.0.0.16's: the boot is rigid on the ankle and moved only outward, away from the stocking):
  - The stocking against the thigh above it: walk 316/359, run 569/553, sprint 721/657.
  - The stocking's own folds behind the knee: walk 130/140, run 229/243, sprint 398/355.
  - Idle: 0 on both rigs.
  - No crossings between the feet, none of the bare feet. The elf's loops show nothing the human's do not.

## Fit

- Which pieces hang and which are skin tight: the stockings are skin tight; the boots are rigid, close on the foot
  and ankle.
- Where each hanging piece leaves the body and what it bridges: nothing hangs. The welt and the strap are bands round
  a limb. Each is its own smooth curve (the section's envelope, about 8-16 waves round) that touches the corners of
  what it wraps and bridges its flat faces:
  - The welt is 0.85 mm off the thigh's rays at the median, 3.48 at most, where the thigh's section itself dips in.
  - The strap is 0.31 mm off the upper's faces at the median, 1.15 at most, plus its 0.3 mm stand-off.
  - Through 1.0.0.16's first run both copied the faces under them and read as polygons from above.
- The upper over the leg's hollows (fault 4, 1.0.0.19): stiff patent bridges them. Measured on 1.0.0.16's upper,
  round each slice the hollows were under 1 mm at the back: the sock look was up the leg, the dip above the heel cup
  and the hollows round the ankle bone. The shell is now smoothed on its own mesh, lift only (each vertex may move out
  toward its neighbours' average, never in), 150 passes, capped at 7 mm, above the heel cup (from z 0.09) and not on
  the instep. The first try (60 passes, 4 mm, from z 0.115) left the ankle bone's bump and the hollow above it (the
  reviewer). Most lift now: round the outer ankle bone 4.2-7.0 mm (z 0.09-0.18), at the back 4.6 (z 0.15-0.18), the
  inner side 2.6; above z 0.18 1.3 mm at most. 2,219 vertices moved, p50 0.39 mm. No crossings. The boot still narrows from the heel cup to the
  ankle, as an ankle boot does: a straight line from heel to collar would have lifted the back 11-20 mm and the instep
  30-60. `tools/create_harlequin_boots.py`, "The shaft as stiff patent".
- What each skin-tight piece shows of the form under it: the stocking is a tube over the leg, 1.27 mm off the form at
  the least, following the thigh, knee and calf. The welt grips:
  - its inner face is 0.53-3.74 mm off the drawn thigh, median 1.44 (through 1.0.0.15 the rim stood 1.6-6.5 mm off,
    median 3.6, a flared cuff);
  - 16 of its 48 columns are lifted at most 1.0 mm to clear the drawn thigh, on both legs;
  - no crossings with it.
- Ease, length and where the edges fall: the welt's fold crown is at z 0.849, level. Round the thigh at the band it
  measures 53.4 cm, round the calf 38.2 on the reshaped calf (37.2 on the standard leg, 1.0.0.20-1.0.0.21), round the ankle 19.7 (22.3). The boot collar is at z 0.247-0.259, the strap at
  z 0.228 (12 mm wide), the heel 100 mm.
- Each joint a piece crosses, and whether it creases there and how:
  - The knee: the stockings crease behind it, since 1.0.0.17 (the user, 2026-12-06). Six soft creases per leg run
    across the back of the knee (z 0.48-0.64), placed where the body bends (`foldlib.body_field`), in the normal map
    at ±0.14 mm (p5 to p95), the Kunoichi leggings' depth that the user picked (`tools/texture_harlequin_boots.py`,
    "knit creases"). The front and sides of the knee stay smooth, as on the Kunoichi leggings.
  - The ankle: inside the boot. The boot's upper is rigid patent on a rigid sole, so it does not crease. The source's
    vamps show creases across the toes (the reviewer listed them); not added, as they were not asked for.
  - The welt: above the knee, on the thigh, which does not bend there.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Upper (HQ_BootUpper) | rigid | lasted to the sole (1299 mm of its lower edge on the sole) | over the stocking's foot and ankle; under the strap and the zip's pull (the chain is painted in it) | one layer over the hidden foot; at the collar turned in 9 mm, 1.5 mm thick | collar turned (its raw end inside, against the stocking); lower edge in the sole | the collar |
| Sole, platform, heel (HQ_BootSole) | rigid | the upper | under the upper | closed solids (no raw edges) | - | the stiletto's tip |
| Ankle strap (HQ_BootStrap) | rigid | its start sewn under the buckle's back bar on the outer side; a carrier sewn to the shaft 64 mm behind the buckle | over the upper and the zip; the tongue end in under the buckle's front bar, up through the frame over the prong's hinge, then over its own start through a keeper | closed, 1.5 mm (91% with a back layer), 12 mm wide, 280 mm long | rounded long edges; a rounded tip | the tip, past the keeper |
| Buckle (HQ_BootBuckle) | rigid | the strap's start, sewn round its back bar | over the strap's start | closed frame 15 x 17 mm, 1.6 mm, with a prong through the strap resting on the front bar | round | - |
| Zip (HQ_BootZip) | rigid | the chain is set in the upper, inner side, z 0.094-0.250, painted (no mesh since 1.0.0.19); the pull tab, the only modelled part, at the chain's top, 0.35 mm off the upper | the chain under the strap; the pull over the upper | the pull a closed tab 4.4 x 9 mm, 1.5 mm; the chain in the maps: gold teeth 2.5 mm across, a dark groove 0.55 mm each side, the patent's edges rounding down into it over 1 mm, a gold bottom stop 2.5 mm tall (fault 3) | the pull closed; the chain flush | the bottom stop, 94 mm above the floor; the pull at the top |
| Stocking (HQ_Stocking) | tight | its own stretch and the welt's grip; the Motley's garter clip at the front | under the boot's collar (1.63 mm inside it) and running down inside the boot to z 0.190; under the garter clip's loop at the front of the welt | one knit layer; the welt doubled, 1.8 mm, folded over a half-round crown and turned down 6 mm inside | the welt's fold at the top; its turned-down inner end lies against the thigh; bottom inside the boot | the welt's fold at z 0.849 |

Construction check (`construction-check.json`), 7 warnings, each answered:
- HQ_BootUpper thin (6% back layer) and 2 open loops at the collar (255 mm each): the upper covers a hidden foot. The
  open loops are the inner ends of the turned collar, against the stocking. Right as it is.
- HQ_BootSole thin (10%): a closed solid, 6-30 mm through; the check looks 8 mm behind a face. Right as it is.
- HQ_BootZip thin (9%, median 0.7 mm): the pull tab alone, a closed tab 1.5 mm thick lying on the upper; the check
  reads its flat faces. Right as it is.
- HQ_BootStrap, 1 cord end reaching nothing within 4 mm, on her right boot (x -126, y -91, z 226 mm): the strap's
  rounded tip, past the keeper, a finished end made in one piece with the strap, lying on the strap's own start. It is
  4.2 mm off the upper on both boots, in 1.0.0.16 as now; the check's nearest vertex lands either side of its 4 mm
  limit as the stations move. Right as it is.
- HQ_Stocking thin (3%) and 4 open loops:
  - The two at z 0.842 (534 mm) are the welt's turned-down inner ends, 6 mm inside the fold, against the thigh. Worn,
    the leg fills the stocking and covers them.
  - The two at z 0.190 are inside the boots.
  - Right as it is.
At rest: no crossings between pieces or with the drawn thigh.

Faults of the 1.0.0.15 review, and what was done:
1. The stocking's top a stiff open cuff: fixed. A doubled welt 1.8 mm thick with a half-round fold, its inner face
   gripping the thigh's own smooth curve (above).
2. The ankle strap an endless ring, the buckle a frame laid on it: fixed. A strap as made: its start sewn round the
   buckle's back bar, a carrier at the back, a prong, a keeper and a rounded tip. Unbuckled, it comes off the zip.
3. The zip a raised strip: fixed in 1.0.0.19 by paint, as the user's rule for small hardware has it (the user, 2026-12-06:
   "go ahead with your picks"). A tape 0.35 mm proud still read as laid on (the reviewer), so the chain is now painted
   into the upper along its centre line, with a stop at the bottom; only the pull is modelled (Construction). Its
   height eased over 0.45 mm, so the normal map has no steps.
4. The upper follows the Achilles hollow and the ankle bone: fixed in 1.0.0.19 (Fit, "The upper over the leg's
   hollows").
Triangles 63,270 to 68,478 (1.0.0.16): the strap, buckle and keeper, and the welt's fold; 67,366 in 1.0.0.19 (the
zip tape gone, 1,072 fewer; the strap 36 fewer, its stations falling differently round a shaft of another girth).

## Opening

The boot opens at the zip on the inner side, from 94 mm above the floor to the collar. First the strap is unbuckled:
pulled out of the keeper, off the prong and back through the frame, so it comes off the zip. The stockings pull on.

## Independent review

2026-12-11, the garment-reviewer agent on 1.0.0.56 (`projects/harlequin/review/bt1-1056/after/`, the stocking tops only): no bulge, roll or ridge on the thigh under the band. It listed: dark slashes across the band in the clay (in 1.0.0.55's renders the same; the band's rows above z 0.82 did not change); the band's lip standing proud of the stocking (by design, 0.8 mm, since 1.0.0.16); a sliver of another colour under the black band's inner edge in the drow's idle and a jagged dark edge 1-2 cm under the band in the textured renders (both in 1.0.0.55's renders the same; in the clay the jagged edge is the diagnosis render's per-vertex tint; in the textured renders it is not traced: the built BM's tone at the stocking's top rows is that of the rows under them, median 0.40, so it is likely the band lip's shadow under the 70 degree raking sun, unconfirmed). Nothing new to this change.

2026-12-07, the garment-reviewer agent on 1.0.0.23 (`renders-1023/`, the garter gone back to the Motley). Nothing
new to this change: the welt standing off the thigh at its top (the welt's flare, unchanged since 1.0.0.16), the prong
over the strap and the strap off the shaft at the buckle, the carrier: each answered in the reviews below and passed
in game through 1.0.0.19. Knee creases are in the maps (1.0.0.17), not in the clay. The drop strap standing up with
its loop round nothing, raised on 1.0.0.22, is gone with the garter.

2026-12-07, the garment-reviewer agent on 1.0.0.22 (`renders-1022/`, the reshaped calf again). Its faults, and the
answers: the clip's button bare inside the loop (in the clay it is the garter's mesh; it is painted as the stocking
pushed over the button, 0.35 mm over the band); one strap per stocking, at the front; the upper following the ankle's
tendons; the ankle strap standing off the upper at the sides; the prong past the frame bar: each as in the 1.0.0.20
review below and passed in game through 1.0.0.19. New since the split: worn without the Motley, the drop strap stands
up from the stocking with its top loop round nothing. Named to the user with three fixes (stay-up stockings without
the strap, a snap hook on the ring, a band of its own); the user, 2026-12-07: "let's leave it as is": this item is
the costume's bottom half, and the Motley, the item more likely mixed with other mods, stands alone.

2026-12-07, the garment-reviewer agent on 1.0.0.20 (`renders-1020/`, standard leg, the garter in this item), with
the source picture. Its faults, and the answers:
1. The upper follows the bare foot: the ankle bone, the hollow before the Achilles, the instep tendons. On the standard
   leg the bridging still runs (outer 4.6-7.0 mm, inner 2.5-5.7, back 3.0); the instep is left out on purpose (Fit).
   The user is looking at this version in game; left until then.
2. The prong stops mid-frame and stands past the bar from behind; 3. the strap's end against the keeper: as in
   1.0.0.19 (below), passed in game. Left.
4. The welt a stiff flared cuff: unchanged since 1.0.0.16 (Fit), as before.
5. The drop strap follows the thigh and bends out to the clip; 6. the clip on the welt with no cloth drawn into it;
   7. the connector a fixed link, not a slide adjuster: the garter as built in 1.0.0.16 on the Motley and passed in
   game there, moved here unchanged. Left.
Could not judge: the standard foot inside the pitched boot (the body's feet are hidden by this item; the stocking
ends inside the boot at z 0.190, 1.69 mm inside the upper at the least); the zip (painted, see renders-1019's textured
views); the button under the stocking (lifted 0.35 mm over the band); colours (texture).
Poses (both rigs, idle, walk, run, sprint): the garter's clip and button take the welt's own weights since 1.0.0.20,
which cleared the human idle (4-6 pairs at the clip before); the elf idle keeps 3 pairs at her right clip in one
frame (3.0 s), the strap's loop against the clip. The garter against the thigh in sit, crouch and kneel near the
ring, as the Motley's straps there.


2026-12-06, the garment-reviewer agent on 1.0.0.16 (`renders-1016/`), with the source picture. It ran once before and
once after the welt and strap were given their own curves.

First pass:
1. The welt has no inside face (black under the fold, seen from above). It turns down 6 mm inside, then lies against
   the thigh. Worn, the leg fills the stocking. The black is the empty stocking in the "alone" views. Right as it is.
2. The boot collar and the welt's top edge are polygons with visible corners. Confirmed for the welt and the ankle
   strap, which copied the faces under them. Fixed: each is its own smooth curve (Fit). The collar is smooth in the
   new renders.
Could not judge: the carrier's ends (sewn to the shaft, as built); the strap standing off at the sides (0.3 mm off,
up to 1.15 more where it bridges the upper's faces); the faint ripples on the stocking (the leg's own facets under a
1.27 mm tube); the zip (fault 3); what holds the stocking up (the welt's grip, and the garter at the front); the
stocking's foot (inside the boot, hidden).

Second pass:
1. The upper follows the Achilles hollows and the ankle bone like a sock. Fault 4, the question left for the user.
2. One suspender per leg, at the front: nothing holds the back of the welt. The welt grips on its own, as a hold-up's
   does; the single front garter is the design agreed at stages 1-3, as in the source.
Could not judge: the welt's inner front (0.53-3.74 mm off the thigh, above); the strap at the sides (above); the zip's
pull and its stop (fault 3); the prong's hole (under the strap, as built); the stocking's foot; the patent finish
(texture).
1.0.0.19 (`renders-1019/`), with the source picture, run twice.

First run (the shaft at 60 passes, 4 mm; the zip a 0.35 mm tape): the ankle bones still showed as bumps and the back
pinched above the heel cup; the zip read as laid on (teeth proud, a fin edge-on, no stop). Fixed: the shaft at 150
passes, 7 mm, from z 0.09 (Fit), and the chain painted into the upper with a bottom stop (fault 3).

Second run, its faults and the answers:
1. The buckle's prong lies on the strap with no hole and stops short of the far bar. The strap and buckle as built in
   1.0.0.16 (fault 2), passed in game; the prong comes up through the tongue under the frame, its hole hidden. Left.
2. The strap and keeper stand off the shaft beside the buckle. The strap is 0.3 mm off plus up to 1.15 mm where it
   bridges the upper's faces (Fit), and lifts over the buckle's back bar. Passed in game. Left.
3. The welt flares from the stocking with a gap at the top. Measured: inner face 0.53-3.74 mm off the drawn thigh,
   median 1.44 (Fit); the gap is largest where the thigh's own section dips in. Unchanged since 1.0.0.16, passed in
   game; named to the user as outside this change.
4. The front of the ankle and the instep still follow the foot, with a crease at the front of the ankle. The instep is
   left out of the bridging on purpose (SHAFT_FRONT): lifting it makes a stovepipe, and the front of an ankle boot does
   crease where the foot flexes. The ankle bones and the back are bridged (above). Named to the user.
5. The platform's underside arches across the toe, seen from the front. It is the sole's toe spring and the platform's
   groove seen end-on; the tread is flat across where it meets the floor in standing poses (the pose check's floor
   figures). Unchanged since 1.0.0.15, passed in game. Left.
Could not judge: the carrier (sewn to the shaft, as built); the stocking's inner face; the collar's thickness (turned,
1.5 mm, Construction); faint ripples on the shins (the leg's facets under a 1.27 mm tube, as before); poses (the pose
check, both rigs, same as 1.0.0.18); the zip's lower end in the lighting (a 2.5 mm gold stop, Construction).
Differences from the source: as listed below, and the source's crinkled patent against the build's fine grain
(texture, passed in game).

Differences from the source it listed: a gold welt band in the source (painted gold here); the strap nearer the
collar's top; a thinner platform; creased vamps; a different colour on each stocking (texture). The shapes were agreed
at the clay stage (the user, 2026-12-01: "I kinda like the clay model as shown").

<!-- audited-meshes
HUM_F.glb 64c067259e7314d50139779e4b62731e2daccc80892bb8735e8fe24dc57a130d
-->
