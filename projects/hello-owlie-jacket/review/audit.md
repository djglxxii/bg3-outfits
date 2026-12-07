# Garment review: Hello Owlie Top, Shorts and Jacket

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit hello-owlie-jacket --stamp`.

Build 1.0.0.26 (this item 1.0.0.24), 2026-12-06. The live build 1.0.0.25 (item 1.0.0.23) passed in game on
half-elves, elves, drow, humans and tieflings before the garment review existed. Its after-the-fact review found the
faults below. The jacket's mesh is unchanged in 1.0.0.26: the user chose to try a Marvelous Designer jacket as a
separate test item instead ("I'm wondering if a MD rework of that item might work trying", 2026-12-06), keeping this
one until the new one passes in game. The top's pieces in this item changed (the crop top lined and bound, the garter
hardware rebuilt, the shorts' button): those are reviewed in the top's audit. The faults below stay OPEN for the MD
jacket to answer.

This item is the top item's pieces (reviewed in `projects/hello-owlie-top/review/audit.md`, whose faults all apply
here too) plus the jacket: HO_Jacket and HO_JacketMascot. This file covers the jacket.

Evidence: `construction-check.json` (`--pieces HO_Jacket,HO_JacketMascot,HO_CropTop --hanging HO_Jacket`),
`renders-1026/` (46 views of 1.0.0.26, `tools/render_hello_owlie_garment_review.py item=jacket`; the arms inside the sleeves
removed, as the item masks upperarm and lowerarm), `audit-poses-HUM_F.json` and `audit-poses-ELF_F.json`
(`tools/check_hello_owlie_poses.py item=jacket`: the human's and the elf's idle, walk, run and sprint), and
measurements on the workbench (2026-12-06). The jacket draws one-sided in game (`CHAR_BASE_AlphaTest`, the top's
pieces two-sided through `two_sided_suffix`), so the renders' culled back faces are what the game shows.

Build 1.0.0.28, 2026-12-07: the jacket is unchanged; the item's top pieces changed only by six belt eyelets added
through the maker's badge (the user's request; `projects/hello-owlie-top/review/audit.md`). The rest of this review
stands.

## Design

- What it is, in plain words: a cropped jacket worn open, cut from Larian's HUM_F_CLT_Jacket_C at its own thickness
  (the user, 2026-11-30, padding dropped): long set-in sleeves with turned-back cuffs, a notched collar with lapels, a
  hem ending above the belt, a large mascot patch on the back. The zip's teeth and tape are painted along the front
  edges and the lapels' lower edges (the user's choice, 2026-11-30); quilting and stitching are painted.
- Its part of the costume: worn over the top half, as one camp clothes item with it (the user, 2026-11-30: a combined
  top and jacket, and the top alone).
- Could it be cut and sewn; what each piece is made of: quilted nylon shell, a pink knit cuff, a felt or embroidered
  patch. The fronts, collar, cuffs and hem have a facing (55% of the jacket has a back layer, 4.9 mm); the back panel
  and the sleeves are one sheet with no inside (fault 2).
- Would a garment designer do it this way; what each piece is for: the jacket covers and warms; the collar and lapels
  finish the neck; the cuffs finish the sleeves; the patch decorates. Inventory rows 20 and 21 had a stand collar and
  a ribbed hem band and cuffs: the collar is Larian's notched one (mine, not confirmed by the user; the user: "the
  collar looks great now"), and no hem band is modelled (fault 4).
- When she moves, what keeps each resting or lapped piece in place: the jacket keeps Larian's weights; the patch is
  on the jacket's. In the game's loops, human and elf: the sleeve's underarm goes into the torso's side with the arm
  down (idle 21.0/37.4 mm, walk 23.7/30.7, run 24.8/23.9, sprint 25.0/24.0; already 25.5 mm at two vertices at rest)
  and the crop top's side passes through the sleeve near the armpit (idle 153/258 pairs, up to 6 mm). The armpit was
  the user's subject from 1.0.0.12 to 1.0.0.18 and passed in game ("it looks good", 1.0.0.18; all five races,
  1.0.0.21); not a fault unless seen again. In 1.0.0.26 the crop top there is two layers and a binding, so more of it
  crosses the sleeve (idle 373/609 pairs, up to 4.9/5.9 mm, against 153/258 and 6 mm in 1.0.0.25): no deeper, but to
  look at in game. At rest the crop top's binding grazes the jacket's lining at the back of each shoulder by 0.12 mm
  (23 pairs, under the jacket; declared in `tools/export_hello_owlie.py` JOINTS). The back patch crosses the jacket in every loop (up to 136 pairs, 1.8 mm:
  fault 5).

## Fit

- Which pieces hang and which are skin tight: the jacket hangs from the shoulders; the sleeves should hang from the
  shoulder with ease.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): on or outside the tape line nearly
  everywhere (deepest 21.7 mm at the back of the shoulder by the armpit, p95 -7.0, 0% past 5 mm). The back stands off
  the body (median 26.5 mm at z 1.20, 36 at 1.30, 22 at 1.40), so it does not lie on the waist as the reviewer read
  it. The fronts curve back under the bust: their edge is 13 mm in front of the bust point at z 1.40 (y 172 against
  159) and 30 mm behind it at the hem (y 129 at z 1.20, 27 mm off the belly); an open front falls nearly plumb from
  the bust (fault 3).
- What each skin-tight piece shows of the form under it: the sleeves show the deltoid, biceps, elbow and forearm, as
  a sleeve with no ease would (fault 3).
- Ease, length and where the edges fall: hem at z 1.17-1.20, above the belt (1.10-1.16); sleeves to the wrist; collar
  to z 1.60.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Jacket body and sleeves (HO_Jacket) | hangs | the shoulders | over the crop top, belt and shorts; nothing fastens them, it is worn open | fronts, collar, lapels, cuffs and hem faced (55% with a back layer, 4.9 mm); back panel and sleeves one sheet, inside not drawn (fault 2) | front edges and lapels turned into the facing; cuffs rolled; the 3 open loops (front and hem 1905 mm, each cuff 206) are the facings' inner ends, inside the jacket | - |
| Back mascot patch | tight | sewn on (its edge on the jacket, 518 mm) | over the back; the jacket comes through it in every loop (1.8 mm; fault 5) | a flat plate, no back layer | a straight wall at its edge; any merrowed border is painted | - |
| Zip | - | painted on the front edges and the lapels' lower edges | - | - | - | no slider or pull: it is never shown done up |

Construction check (`construction-check.json`), 5 warnings: the jacket's open loops (facings' inner ends, hidden
inside: right as it is); its hull depth (answered under Fit); the patch's thickness (fault 5); and the crop top's
thickness and raw edges (the top's audit, faults 1).

Faults (OPEN: none fixed, the outfit passed in game as it is; most visible first):
1. (Larian's shape) The jacket does not read as the source's padded bomber: it is close-fitting, so faults 3 and 4
   below are where that shows. Put to the user as a question, not a fix: the user chose Larian's coat at its own
   thickness after the padded and MD versions (2026-11-30).
2. The back panel and the sleeves are one sheet, and the jacket draws one-sided: their inside is not drawn. Seen from
   below the hem, through a cuff, or past the open front where the body does not block the view, the jacket is
   see-through.
3. The sleeves have no ease (they show the arm's muscles), and the open fronts curve back from the bust to the hem by
   43 mm instead of falling free.
4. No hem band: the inventory's ribbed band at the hem is neither modelled nor (as far as the clay shows) a separate
   piece; whether the texture paints one was not checked in this review.
5. The back patch is a flat plate that the jacket's surface passes through by up to 1.8 mm when the back bends (every
   loop); in game it may flicker.

## Opening

Worn open: no fastening is shown done up. The painted zip runs up both front edges and out along the lapels; it has
no slider or pull, so it cannot be closed. She puts it on as any jacket, arms into the sleeves.

## Independent review

1.0.0.26: the jacket's own mesh is unchanged, so its review stands (below). The top's pieces in this item were
reviewed again in `projects/hello-owlie-top/review/audit.md`; the renders here (`renders-1026/`, 46 views) were made
again from 1.0.0.26.


2026-12-06, the garment-reviewer agent, the 46 renders of 1.0.0.25 (`renders-1025/`) and the source picture. Its faults,
and what was done (nothing is changed yet; each waits for the user):
1. The back and sleeves have no inside: a hole in the alone views. Confirmed: fault 2.
2. The sleeves follow the arm's muscles. Confirmed: fault 3.
3. The open fronts curve back 4-5 cm under the bust. Measured: 43 mm, fault 3.
4. The back follows the torso to the hem and lies on the skin at the waist. Not confirmed: the back stands 22-36 mm
   off the body between z 1.20 and 1.40. Put to the user only if the in-game look disagrees.
Could not judge: the hem band (fault 4), the zip done up (it cannot be: Opening), the patch's edge finish (painted),
the seams (painted), and blocky shading down the centre back (the workbench normals, not the game's).
Differences from the source it listed: a notched collar where the source has a stand collar zipped to the top (mine,
not confirmed); the notch high on the shoulder and long narrow lapels; smooth turned-back cuffs where the source has
ribbed cuffs; no ribbed hem band; close-fitting where the source is a padded bomber with full sleeves (the user's
choice to drop the padding, 2026-11-30); one large back patch where the source has many small mascots (the user's
choice, 2026-11-29).

<!-- audited-meshes
HUM_F.glb 9e137190ff90ae5f8f38c384bd6e22a3ca3bcd92a3892d39ea502134a7be0234
-->
