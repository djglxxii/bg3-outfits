# Garment review: Mulhorandi Priestess Jewels

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit mulhorandi-jewels --stamp`.

Build 1.0.0.24 (2026-12-06), audited after the fact at the user's request (the outfit predates the garment review).
The faults it found and what was done are below.

Build 1.0.0.25 (2026-12-06, the user: "I'll go with your recommendations"): the collar has a closed underside (five
rows, a backing for its pieces) and its counterweight strap closed ends; each cuff is open 22 mm on the inside of the
wrist, its ends closed. The arm rings are unchanged (see Fit). The same pieces are in Mulhorandi Priestess Regalia and
Crown and Jewels. Renders: `review/renders-1025/`.

Workbench `reference/game/workbench/mulhorandi-priestess-jewels.blend`. Measurements: `review/construction-check.json`;
the collar's hull depth (`--hanging MP_Collar`); `tools/check_mulhorandi_jewels_poses.py` run with every loop of both
animation sets that wear HUM_F (human and elf idle, walk, run, sprint, 8 samples each) as well as its arm-raising
moves (scratch driver, 2026-12-06).

## Design

- What it is, in plain words: a broad beaded collar (bars, two rows of turquoise and carnelian tiles, a rim) closing
  at the nape with a counterweight down the spine; four wire rings round each upper arm; a plain gold cuff round each
  wrist.
- Its part of the costume: an optional Underwear item, worn with the Wrap. The costume makes sense without it: nothing
  in the halves ends at or is covered by the collar or the rings, and each piece rests on the body itself.
- Could it be cut and sewn; what each piece is made of: the collar is gold bars and stone tiles strung or set on a
  backing; the rings are drawn wire; the cuffs sheet gold, open (C) cuffs. The collar's pieces sit on a backing: 96% of
  it has a back layer, 2.6 mm (1.0.0.24: 9%, one surface with open edges).
- Would a garment designer do it this way; what each piece is for: decoration; the counterweight balances the collar's
  front, as on the real ones.
- When she moves, what keeps each resting piece in place: the collar rests on the shoulders on the skin's own weights,
  4 mm off; the counterweight hangs from the nape clasp; rings and cuffs are rigid on their limb's bone.

## Fit

- Which pieces hang and which are skin tight: the collar rests on the shoulders and chest; rings and cuffs are rigid
  round their limb with clearance (cuffs 3.5 mm off the wrist).
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): collar 13.5 deepest at her shoulder
  tip (x .152, z 1.527), p95 4.7, 4% past 5 mm. A rigid collar bridges the hollows above the collarbones; the user
  asked for it straighter (1.0.0.2) and then it went on the skin's weights for clipping (1.0.0.3). Look at the outer
  edge over the shoulder in the renders.
- Pose check (vertices under the skin, deepest): human idle, walk, run, sprint: collar, cuffs and rings 0 (rings 3 v,
  0.0 mm). Elf idle: the left arm rings 96-294 v and up to 4.3 mm under the skin through the whole loop; it is the
  chest's skin, not the arm's: in that idle her own left arm goes 24 mm into her side (119 arm vertices inside the
  torso), and the ring goes in with it, hidden as the arm is. Not a fault; more room made it worse (7.3 mm), so the
  rings stay as they passed in game. Elf walk and run 1 mm at most. The collar's new underside, 4 mm off the skin,
  meets the skin in the elf sprint (2.6 mm, 300 v) and arms raised (2.5 mm): inside, under the top surface, which is
  unchanged. The arm-raising moves as accepted in 1.0.0.3.
- Ease, length and where the edges fall: collar 75 mm wide in front and over the shoulders, 40 at the nape; rings at
  mid upper arm; cuffs 12 mm above the wrist joint.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Collar | rests | the nape clasp, on the shoulders | over the bandeau's back band at the counterweight (no fastening needed: it hangs) | 96% two faces, 2.6 mm: pieces on a backing | closed, the rims down to the backing | the clasp at the nape |
| Counterweight | hangs | the clasp | lies on the back | strap 8 mm, tile | closed both ends | a slim tile between the shoulder blades |
| Arm rings (4 per arm) | rigid, loose | the upper arm | - | 3.2 mm wire, closed | closed | closed rings |
| Cuffs | rigid, loose | the forearm above the wrist | - | 1.4 mm, two faces | closed, the ends at the opening too | open 22 mm on the inside of the wrist |

## Opening

The collar opens at the nape clasp. The arm rings pass over the hand and elbow. Each cuff is an open cuff: its 22 mm
gap on the inside of the wrist springs over the wrist (1.0.0.24: closed, too small to pass the hand).

## Independent review

2026-12-06, garment-reviewer agent, from the 1.0.0.24 clay renders in `review/renders-1024/` of the regalia, jewels, crown and sandals projects (no off-body views), the source front and Back A pictures. Nothing was changed; each fault is open until the user decides.

- Collar: no opening visible at the back centre (could not judge). The mesh has the clasp at the nape (region "clasp"); a close-up would show it.
- Arm rings: closed rings or a coil (could not judge): closed wire rings, which pass over the hand.
- Cuffs: no opening visible from the back of the wrist (could not judge): there was none; 1.0.0.25 opens them on the
  inside of the wrist (`arms_cuff_palm`).
- Difference from the source: the pendant is a plain drop where Back A has a long inlaid bar.

1.0.0.25 (2026-12-06), garment-reviewer agent, a fresh one, from the 1.0.0.25 clay renders in `review/renders-1025/` of the regalia, jewels, crown and sandals projects (told the renders are mirror-handed), the source front and Back A pictures. No new construction fault in what 1.0.0.25 changed; it confirmed the skirt's rolled hem and finished opening edges.
- Could not judge: what fastens the nape tab (the clasp, a box on the mesh; its catch is not modelled); whether the
  arm rings pass through each other: measured, the nearest neighbours are 0.4-2.7 mm apart, none crosses; whether the
  cuffs' gaps let them fall off: 22 mm gap on a 48 mm wrist, they stay on.
- Differences from the source: the inner row reads as a fluted band, the pendant is leaf-shaped where Back A has a long
  inlaid bar, the rings tilted and unevenly spaced (the source: "not quite level"; the user passed them).

<!-- audited-meshes
HUM_F.glb ca81096ce393d82205a8e707cbea909c6df560d02631882d5e4d36e3e57469e4
-->
