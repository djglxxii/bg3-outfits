# Garment review: Hello Owlie Top, Shorts and Jacket

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit hello-owlie-jacket --stamp`.

Build 1.0.0.29 (this item 1.0.0.25), 2026-12-07: the Marvelous Designer jacket is now this item's jacket (the user, on
1.0.0.28's renders: "This looks great. I want to go with the new jacket"). It was made and reviewed as the test item
"Jacket B" (project hello-owlie-jacket-md, now out of the build); the review below is that item's, unchanged, and
its evidence folders (drapes, renders, poses, checks) are in `projects/hello-owlie-jacket-md/review/`. The mesh here is
the same drape xd, exported under this item's names; its maps are byte for byte Jacket B's. The jacket made before it
(a Larian coat refitted, with lapels) and its review are in git history (commit 9c11142).

Test item 1.0.0.1, 2026-12-07: the Hello Owlie jacket made again in Marvelous Designer (the user, 2026-12-06: "I'm
wondering if a MD rework of that item might work trying"), beside the live jacket (project hello-owlie-jacket) until it
passes in game. The item is the top item's pieces (reviewed in `projects/hello-owlie-top/review/audit.md`, unchanged
here) plus the jacket: HO_Jacket and HO_JacketMascot on the test workbench `reference/game/workbench/hello-owlie-mdtest.blend`
(`tools/make_hello_owlie_mdtest_workbench.py`). This file covers the jacket. It answers the live jacket's five open faults
(that file's "Faults"): see "Against the live jacket's faults" below.

Build 1.0.0.28 (test item 1.0.0.2), 2026-12-07, after the user saw 1.0.0.27 in game: "there is no actual collar
anymore? It looks like there's a painted texture area but no physical collar flap", and "The zip disappears around the
bust area and then resume"; their example, a bomber whose rib stand collar stands round the neck with the zip running
straight up the front and on up the collar's front end. The collar is redrafted (drape x: the band's ends rise 40 mm,
its top edge 0.75 of the neck's, the front neckline dropped 35 mm, not 42; MD's neoprene scuba for the collar so it
stands; `tools/hello_owlie_md_jacket_prep.py` collar-rise, collar-top, front-drop, `hello_owlie_md_jacket.py`
collarfab=scuba). Drapes v (rise 20) and w (rise 20 + scuba) still lay flat at the front (`drape-v/`, `drape-w/`);
x stands (`drape-x/`). After the review of x (below): a shallower front neckline to bring the collar's seam up
the neck folded the fronts over at the neck (drapes y, 20 mm; z, 28 mm: `drape-y/`, `drape-z/`; the fronts have no bust
dart), so x's 35 mm stays; drape xd is x with cuffs cut 155 mm, not 175, their wrist edge 0.85 of their top, not 0.96. In Blender the tab MD left at her left collar end (one vertex 4 mm past the corner the collar shares with the front)
is laid back on the end edge (`create_hello_owlie_jacket_mdtest.py`, collar_ends; moving the whole end across instead
opened MD's unsewn seam end into a 21.5 mm slit). The collar's rib is painted along the collar, outside and inside
(wales straight up from the seam, 3 mm apart), with a stitched seam at the neckline. The zip is painted from the real front edge: the shortest path along the edge between the
outside and the rim, from the hem band's foot to the collar's top, not the nearest point of a guessed line, each side kept to its own
half, 627 and 629 mm, the edge continuous on both
(`tools/texture_hello_owlie.py`).

Evidence: the drape notes (`drape-notes.md`: drapes k, n, t reviewed in MD), `stage3-jacket.json` (the Blender stage,
`tools/create_hello_owlie_jacket_mdtest.py`), `construction-check.json` (`--pieces HO_Jacket,HO_JacketMascot,HO_CropTop
--hanging HO_Jacket`), `renders-mesh-7/` (62 views, `tools/render_hello_owlie_garment_review.py item=jacketmd`; the arms
inside the sleeves removed, as the item masks upperarm and lowerarm), `textured-8/` (textured, at rest; `collar.png`, `collar_q.png` the collar and the zip up it), `posed-ELF_F-sprint-5/`
(textured, the elf's sprint: the collar from behind), the 1.0.0.27 posed folders `posed-ELF_F-idle/`, `posed-HUM_F-walk/`,
`posed-HUM_F-sprint/` (the body and sleeves are the same drape below the neck), `audit-poses-HUM_F.json` and
`audit-poses-ELF_F.json` (`tools/check_hello_owlie_poses.py item=jacket`: the human's and the elf's idle, walk, run and
sprint, 8 frames each) and `lods.json`. The jacket draws one-sided in game (`CHAR_BASE_AlphaTest`), so the renders'
culled back faces are what the game shows.

## Design

- What it is, in plain words: a cropped bomber jacket worn open: two fronts, a one-piece back, set-in sleeves, a rib
  stand collar, a rib hem band and rib cuffs, drafted as a pattern and sewn and draped in Marvelous Designer on her
  body (`tools/hello_owlie_md_jacket_prep.py`, `tools/hello_owlie_md_jacket.py`, drape xd). A mascot patch on the back.
  The zip is painted along each front edge from the hem band to the collar's top (as on the live jacket, the user's
  choice 2026-11-30); quilting, hearts and stitching are painted. Colours by the source: pink yoke, sleeves, collar
  and rib; white quilted body panels with pink hearts below the yoke, front and back; a white stripe down the outer arm.
- Its part of the costume: worn over the top half, one camp clothes item with the top and shorts (the user,
  2026-11-30), as the live jacket.
- Could it be cut and sewn; what each piece is made of: yes, it was: nine pattern pieces, sewn by their seam lines.
  Quilted knit shell (MD's QuiltedKnit), rib for the collar, hem band and cuffs (MD's Rib, Strengthened: a bomber's rib
  is folded double). Every body piece is lined (5 mm, `shell` THICK); the sleeves are not (a real bomber's sleeves are
  lined, but nothing of a sleeve's inside shows past the cuff and the hand in it: the triangles are kept for the body).
- Would a garment designer do it this way; what each piece is for: a standard bomber block: fronts and back for the
  body, set-in sleeves, a stand collar finishing the neck, a hem band and cuffs gathering the hem and the wrist. The
  collar stands round the neck as the user's example, its ends rising up the front edges to the top with the zip
  on them; worn open, the ends stand apart (`textured-8/collar.png`).
- When she moves, what keeps each resting or lapped piece in place: the jacket hangs from the shoulders, the collar
  sits on the neckline it is sewn to, the hem band and cuffs grip by their own cut (155 mm cuffs on a 117-140 mm
  wrist). Weights: the live jacket's (Larian's coat's) at the nearest point of its surface, evened over 30 mm
  (`tools/skin_hello_owlie.py`, default for the MD jacket since 2026-12-07). In the game's loops the sleeves' underarm and
  the body's lining under the arm cross the crop top's sides and each other (worst frame: HUM idle 880 pairs with the
  top, ELF idle 1,206; the live jacket 373 and 609), all under the arm and inside the jacket, up to 6 mm. In the elf's
  sprint the collar's back lining also crosses the crop top's back straps at the nape (1,683 pairs, 1.9 mm deep), inside
  the collar: nothing shows from behind (`posed-ELF_F-sprint-5/`). The cuffs cross the wrist in every loop (up to
  125 pairs in a frame; drape x's 175 mm cuffs about 100): `posed-ELF_F-sprint-5/torso-0.3.png` shows none of it. The posed
  renders show none of it from outside. With the arm down the sleeve's underside passes into her side under the
  jacket's own side panel (ELF idle up to 42.7 mm, 283 vertices; the live jacket 37.4 mm, 43), hidden by it. The patch
  crosses the jacket in no frame.
- Where each piece ends, and whether the source shows that end or it is a guess: hem band at z 1.17-1.21, above the
  belt (source: cropped above the waist); cuffs at the wrist (source); collar to z 1.61, standing round the neck (source and
  the user's example: a stand collar).

## Fit

- Which pieces hang and which are skin tight: the body and sleeves hang; the collar, hem band and cuffs grip.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): on or outside the tape line nearly
  everywhere: p95 -2.6 mm, 1% past 5 mm, deepest 24.4 mm at the upper back by her left shoulder blade (x +125, z
  1529), where the back rests on the shoulder it hangs from. Off the skin p5 4.5 mm, median 13.6. The back's dimple
  over the crop top's back strap (the user, 2026-12-07) is filled: 2 pits, deepest 3.3 mm, now 0.
- What each skin-tight piece shows of the form under it: the rib pieces show the neck, the wrist and the top of the
  hips' round; nothing else is tight.
- Ease, length and where the edges fall: the sleeves blouse over the cuffs; the fronts hang open 10-17 mm apart at the
  collar, widening to the hem; the hem band sits above the belt.
- Each joint a piece crosses, and whether it creases there and how: elbow: the drape's own folds at the inner elbow
  (draped with the arm bent as in the A-pose); wrist: the cuff ends there, the rib's lines painted. The shoulder: the
  sleeve head, with 5 mm ease (drape notes, k 8).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Fronts (2) | hang | the shoulder seams to the back, the collar | over the crop top; worn open, nothing fastens | shell + lining, 5 mm | front edge: shell and lining joined by a rim, the zip tape painted on it | hem band seam |
| Back | hangs | the shoulder seams | over the crop top's back; the patch over it, sewn | shell + lining, 5 mm | - (all seamed) | hem band seam |
| Sleeves (2) | hang | the armhole seam | over the arm (masked in game) | shell only (unlined; see Design) | sleeve end inside the cuff, seamed to it | cuff seam |
| Collar | tight (stands) | the neckline seam (stitched); neoprene-stiff rib, wales straight up from the seam | stands round the neck; its ends flush with the fronts' edges, the zip running on up them | rib, shell + lining 5 mm | top edge a closed fold (rim) | the front edges, at z 1.61 |
| Hem band | tight | the hem seam | above the belt, nothing under it but the bare waist | rib, Strengthened, shell + lining 5 mm | lower edge a closed fold (rim) | the front edges |
| Cuffs (2) | tight | the sleeve-end seam; cut 155 mm round, snug on the wrist | over the wrist | rib, Strengthened, shell + lining 5 mm | wrist edge a closed fold (rim) | - |
| Back patch | tight | sewn on all round (506 mm of edge on the jacket) | over the back | a plate 1.8 mm proud, its wall a rim; no back layer, its back is the jacket | a wall; the merrowed border painted | - |
| Zip | - | painted along each front edge as found on the mesh, 627 and 629 mm, hem band foot to collar top; box and slider at her left, pin at her right | - | - | - | no slider or pull: worn open |

Construction check (`construction-check.json`), 3 warnings, each answered: 5 open edge loops on HO_Jacket (1298 mm):
the lining's ends at each armhole (469, 467 mm; the sleeves are unlined) and the sleeve ends inside each cuff (174,
173 mm), all inside the jacket; the hull depth (under Fit); the patch has no back layer (it is sewn flat on the
jacket; its back is the cloth).

## Opening

Worn open, as the live jacket: the painted zip has no slider or pull, so it cannot be done up. She puts it on as any
jacket, arms into the sleeves; the cuffs (155 mm round) pass over the hand as rib stretches.

## Against the live jacket's faults

1. "Does not read as the source's padded bomber": a bomber block with rib collar, hem band and cuffs, sleeves bloused
   into the cuffs. Not padded: the shell is a quilted knit, 5 mm with its lining.
2. "Back and sleeves have no inside": the back is lined. The sleeves are not; their inside shows only past the cuff,
   where the hand is.
3. "Sleeves show the arm's muscles; fronts curve back under the bust": the sleeves hang with ease and blouse; the
   fronts hang from the collar (hull p95 -3.3 mm).
4. "No hem band": a rib hem band, modelled and painted.
5. "The patch flickers": the patch crosses the jacket in no frame of the eight loops (the live jacket: up to 136 pairs,
   1.8 mm).

## Independent review

2026-12-07, 1.0.0.28, the garment-reviewer agent, on `renders-mesh-3/` (62), `textured-5/`, `posed-ELF_F-sprint-2/`, the
source picture and the user's example described. Sound: what it is, how it opens and goes on, hang and grip, staying on
in the sprint, the zip running up each front edge. Its faults, and what was done:
1. The collar's front ends: neck height at the back, but at the front its seam sweeps down onto the chest (the front
   neckline is dropped 35 mm) and its top edge slopes down and out, so the front reads as a funnel on the collarbones
   rather than a stand; zipped it would close in a V (`close-collar-front-pieces.png`, `clay-her-left.png`). OPEN:
   put to the user, who asked for all four to be fixed. Tried: the front neckline at 20 and 28 mm (drapes y, z)
   folded the fronts over at the neck, as these fronts have no bust dart; kept at 35 mm. My own estimate, not
   measured: a real bomber's front neck drops about 7-9 cm below the shoulder's neck point, so its collar too sits
   lower at the front, and worn open its ends part.
2. The collar's end and the front edge meet with a step (her left, about 10 mm; a smaller kink at her right), and
   the painted zip jogs there (`close-collar-ends-and-zip-top-pieces.png`, `textured-5/lapels.png`, `collar.png`). Fixed: the tab at her left laid back on the end edge
   (collar_ends); her right shares its corner with the front. Where the front's edge turns up into the collar the zip
   bends, a few mm sideways on each side (`textured-8/collar.png`): left for the user to judge in game.
3. The collar's rib lines fan and cross low on the collar, and no seam line is painted where it joins the neckline
   (`textured-5/collar.png`). Fixed: wales painted along the collar, straight up from
   the seam, inside and out, and a stitched seam at the neckline (`textured-7/collar.png`).
4. The cuffs are straight tubes as wide as the sleeve's end, standing clear of the wrist; a rib cuff is cut smaller
   and snug (`close-cuff-her-right.png`). Fixed: cut 155 mm (drape xc), then its wrist
   edge tapered to 0.85 of its top (drape xd, `drape-xd/cuff_l.png`).
Could not judge: a separating zip's box at the hem (it is painted: `textured-5/torso.png`), the hem band's fold, the
lining's join at the front edge, the patch's stitching.
Differences from the source it listed: one owl on the back where the source has several; a narrower white sleeve
stripe; the collar splaying at the front; the jacket ending a little above the belt; slimmer sleeves.

Fourth pass, on drape xd as built (`renders-mesh-7/`, `textured-8/`, `posed-ELF_F-sprint-5/`), the build stamped below.
Sound: what it is, the opening (the painted box and pin seen), no cords, the fronts bridging under the bust, nothing
shifting in the sprint. OPEN, for the user to judge in game (the user asked for the first review's four faults to be
fixed; what is left of them and what is new):
1. The collar's top slopes down to the front, its front ends lower than its back: the front neckline sits 35 mm down
   because shallower ones fold the fronts (drapes y, z), so the band is lower there.
2. The zip bends a few mm sideways where the front's edge turns up into the collar, both sides.
3. The cuff still reads as a tube from the sleeve, slightly open at the wrist end (`close-cuff-her-left-end-on.png`);
   the sleeve's 223 mm end is gathered into its 155 mm top.
4. New: the cuffs' and hem band's lower edges end in a square ring where a folded rib is rounded (the rim is `shell`'s
   flat wall; the collar's top reads rounded).
5. Still open from 1.0.0.27: the sleeve stripe's ragged edges; the point at her left sleeve head.
Could not judge: the collar's fold (a section at the nape), its front-top corners (the zip's painted top or mesh),
specks near the collar seam, the front edge's finish inside, the patch's stitching.

Second pass, on drape xc with the collar's end shifted 3.7 mm (`renders-mesh-5/`, `textured-6/`,
`posed-ELF_F-sprint-3/`): the zip broke sideways at the collar seam with "a small pink tab" at her left (the shift had
opened MD's unsewn seam end; replaced by laying the tab back, below); the cuffs still a tube off the wrist (tapered,
drape xd); no slider or pin seen at the hem (they are painted: a 26 mm steel box at her left, a 10 mm pin at her right,
on the hem band's front ends); the collar's inside coarse knit where the outside is rib (fixed: rib inside too). Could
not judge: the sleeve stripe's ragged edges (OPEN since 1.0.0.27, for the user in game).

Third pass, on the tab fix and the rib inside (`renders-mesh-6/`, `textured-7/`, `posed-ELF_F-sprint-4/`): the zip still
bends a few mm at the collar seam on both sides (the front's edge turning up into the collar; OPEN, small, for the user
in game); the cuff's opening still flared (drape xd); the point at her left sleeve head (OPEN since 1.0.0.27). Sound: the
collar stands clear of the neck, the hem band ends cleanly, every edge has thickness.

The 1.0.0.27 review:




2026-12-07, the garment-reviewer agent, on `renders-mesh-2/` (62), `textured-3/`, `posed-ELF_F-idle/`, `posed-HUM_F-walk/`,
`posed-HUM_F-sprint/` and the source picture. Sound: what it is, fastening, the fronts swinging but staying on in walk
and sprint, hang and grip, length and ease, two layers with real thickness. Its faults, and what was done:
1. Shoulder points: squared peaks at both shoulders in the idle and walk renders, a spike at the sleeve head. The
   sleeve head draped in the A-pose folds up when the arm comes down. OPEN, for the user to judge in game (the live
   jacket's shoulders passed; this one's sleeve cap is MD's, with 5 mm ease).
2. The sleeve's white stripe has sawtooth edges. Its angle round the arm is now read on the smoothed sleeve (straighter
   than textured-1/2); what is left at the elbow follows the drape's folds. OPEN, small: judged in game.
3. Collar plain pink, rib only by the zip. Fixed: the collar is painted rib all round (`texture_hello_owlie.py`,
   md_collar). Its shape (a band deep at the front on the dropped neckline, ends meeting at the zip) is the one the
   user kept ("Leave the collar", 2026-12-07).
4. The zip has no slider, pin or box at the hem. Fixed: painted steel at the foot of each front edge, the box with the
   slider parked on it at her left (26 mm), the pin at her right (10 mm). The teeth stop where the hem band starts (the
   band's end lies 3-6 mm inside the painted line, so the band shows tape there): OPEN, small.
Could not judge: a dark slot at the sprint elbow and a nick at the shoulder (the sleeve's own fold, as fault 1); the hem
band's edge (a closed rim, `shell`'s rim on every open edge: stage3-jacket.json); painted panels and patch stitching
(painted by the project's rule: small hardware and panel lines are painted); collar height with the head on.
Differences from the source it listed: one patch on the back where the source has many small mascots (the user's choice,
2026-11-29); the pink yoke over white quilted fronts; quilting and hearts; a narrower white stripe on top of the sleeve
where the source has a broad front panel; the source's collar taller and softer.

<!-- audited-meshes
HUM_F.glb d400f71a9f9f5ab2af010261a040e4cd9b31c42b46fbf6043fb8a4d31272fa2b
-->
