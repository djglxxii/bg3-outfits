# MD jacket drapes: review notes

Before the item's audit.md exists (it is made with the test item's project), the drape reviews go here.

## Drape k (2026-12-07), garment-reviewer, renders in drape-k/

Faults found, and what was done in drape n:
1. Collar "twice as tall at the front, the neckline scooped 10 cm below the neck": the band is 50 mm all round
   (measured); its front runs down a neckline 35-40 mm below the hollow of the neck. Front drop 55 -> 42 mm (30 crumpled
   the fronts at the neck, drape m). The source's collar also falls open into a V on the chest.
2. Blue back seen inside the collar: the back's neck edge meets the collar's at the same height (measured, 0-4 mm); it is
   the jacket's inside below the collar seam. The lining and neck facing cover it in the Blender stage.
3. Cuffs flared and stood off the wrist: cut 176 mm round on a 117-140 mm wrist. Now 145 mm (width shrinkage), the
   sleeve gathered into them. Fixed.
4. Back dimple at the left shoulder blade: caught on the crop top's back hem binding. Open: smoothed in the Blender stage.
5. Small spikes at seam joins (collar/shoulder, cuff seam, underarm, hem band end): open, checked when the pieces are
   welded and thickened.
6. Fronts following the underside of the bust: open, measured (hull depth) in the Blender stage.
7. Hem band ends twisting out: band Strengthened (as the collar). Ends lie flat in drape n.
8. Sleeve-head puckers: 5 mm ease; left as it is (a real set-in sleeve carries more).
Misread by the reviewer: left/right views "arms down" are the A-pose seen side-on.
Differences from the source it listed: fronts closer together, sleeves less full (now gathered into the cuffs), hem band a
little above the navel (cropped hem kept), colour blocks, owls and zip not yet added.

## Drape n (2026-12-07), garment-reviewer, renders in drape-n/

1. Collar ends meet at the centre front, closing over the throat: they sit 10-17 mm apart up to the neck. Fronts placed
   40 mm apart (drape p) changed nothing: the collar draws them together round the neck. Left as it is: an unzipped
   collar's ends fall where the zip is. The source's stand apart (a difference, for the user).
2. Collar top not level, a flap at the right end (neck_back): open, checked when thickened.
3. Back dimple: the jacket caught on the crop top's back strap (x 87-106 mm, 3 mm proud, z 1440-1460). The user asked
   for it to be fixed (2026-12-07): smoothed in the Blender stage, checked before showing.
4. Fronts seen from behind at the lower sides, side seam swinging back; buckle at the side below the underarm; drag
   lines from the underarm across the front: open, judged on the thickened mesh.
5. Cuffs "a loose tube with a gap at the wrist": by area 156 mm mean against a 140 mm wrist, the wrist edge 118-134 mm
   (grips). Cuffs Strengthened (drape t); the sleeve blouses over them.
6. Hem band standing off at the sides: cut 0.80 of the hem (was 0.85); hugs in drape t.

Drape t (current): front drop 42 mm, hem band 0.80, collar, hem band and cuffs Strengthened, cuffs cut 145 mm. Renders in
drape-t/.

Drapes after 1.0.0.27 in game (2026-12-07; the user: "there is no actual collar anymore", and their example, a bomber
whose rib stand collar stands round the neck with the zip running up it):
- u (1.0.0.27): the collar's fronts folded out flat onto the chest.
- v: collar ends rising 20 mm (the band curved up at its ends, as a mandarin collar is cut): no change.
- w: v + MD's neoprene scuba for the collar: barely changed; the open fronts carry the ends ~50 mm forward of the neck.
- x: rise 40 mm, top edge 0.75 of the neckline, front drop 35 mm, scuba: stands round the neck (`drape-x/`). Built as
  1.0.0.28's first try; the review found the front ends deep on the chest, a 3.7 mm step at her left collar end, the
  cuffs (175 mm) standing clear of the wrist.
- y: x with front drop 20 mm, cuffs 155: the fronts fold over at the neck, the collar splits (`drape-y/`).
- z: front drop 28 mm: the same (`drape-z/`). No bust dart, so 35 mm is the shallowest neckline these fronts take.
- xc (current): x with cuffs 155 mm, snug at the wrist (`drape-xc/`). The collar's end moved flush with the front's
  edge in Blender (`create_hello_owlie_jacket_mdtest.py`, collar_ends).
- xd (current): xc with the cuffs' wrist edge 0.85 of their top, not 0.96: the third review saw the cuff's
  opening flare off the wrist (`drape-xd/`).
