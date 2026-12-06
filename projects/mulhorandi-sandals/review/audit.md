# Garment review: Mulhorandi Priestess Sandals

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit mulhorandi-sandals --stamp`.

Build 1.0.0.24 (2026-12-06), audited after the fact at the user's request (the outfit predates the garment review).
The faults it found and what was done are below.

Build 1.0.0.25 (2026-12-06, the user: "I'll go with your recommendations"): each ankle band is open 16 mm at the back,
its ends closed; the ankle strap has a small gold buckle (frame and prong) on the outside of the ankle. The strap
numbers against the lifted foot are unchanged (the toe post's -6.3 mm, by design). Renders: `review/renders-1025/`.
Workbench `reference/game/workbench/mulhorandi-priestess-sandals.blend`; `review/construction-check.json`;
ankle bands posed through every loop of both sets that wear HUM_F (human and elf idle, walk, run, sprint; scratch
driver, 2026-12-06): 0 vertices under the skin in every sample.

## Design

- What it is, in plain words: flat sandals, a sole with a beaded rim, a toe post, a beaded T-strap up the instep, a
  beaded strap round the ankle, side straps from the heel's rim to the ankle strap, and a wide rigid gold band above
  each ankle.
- Its part of the costume: the bottom half (camp shoes), the footwear with the ankle bands fitted with it.
- Could it be made; what it is made of: leather sole and straps with beads, gold sheet bands. Built on Larian's sandal
  pattern: the body's own feet drawn again 12 mm up on a 9 mm sole (`MP_Foot`, the feet masked).
- Would a designer do it this way: yes.
- When she moves: straps on the foot's weights, the bands rigid on the shin's bone; 0 under the skin in all loops.

## Fit

- Hangs or tight: straps tight on the foot (pressed 1 mm in, the user's 1.0.0.7 fix); ankle bands rigid with room.
- Hull depth: not applicable.
- Skin-tight form: the straps follow the foot.
- Ease and edges: ankle band 38 mm tall, 65 mm above the ankle joint.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Sole | under the foot | the straps | under the lifted foot | 9 mm | beaded rim | - |
| Toe post, T-strap, ankle strap, side straps | tight | the sole's rim and each other | a bead at every junction (1.0.0.7) | 34% two faces, 4.6 mm (round straps) | closed | the sole and the junction beads; the ankle strap through its buckle |
| Buckle | on the strap | the ankle strap through it | over the strap's beads | 1.2 mm bars, closed | closed | its prong across the frame |
| Ankle band | rigid | the lower shin | - | 2 mm, closed | closed, the ends at the opening too | open 16 mm at the back |
| Foot skin piece | - | the leg (Larian's sandal pattern) | - | the skin | open at the leg join, by design (two 217 mm loops) | - |

## Opening

The ankle strap opens at its buckle on the outside of the ankle. The ankle band is an open band, 16 mm apart at the
back, sprung over the leg above the ankle (1.0.0.24: closed, too small to pass the heel).

## Independent review

2026-12-06, garment-reviewer agent, from the 1.0.0.24 clay renders in `review/renders-1024/` of the regalia, jewels, crown and sandals projects (no off-body views), the source front and Back A pictures. Nothing was changed; each fault is open until the user decides.

- The ankle strap and ankle band are closed loops too small to pass over the heel, with no clasp, hinge or gap: fixed
  in 1.0.0.25 (buckle, open band).
- The ankle band floats clear of the leg above the ankle bones; with nothing holding it, it would drop onto them.
  **Question for the user**, open: the band's place and size were the user's pick and passed in game; it could be
  lowered onto the ankle bones or narrowed to rest on the shin's taper.
- Could not judge the toe post and how the bead straps meet the sole (a low front view and a close-up would settle it).
- Difference from the source: one wide band where the source has two narrow rings (the user's pick).

1.0.0.25 (2026-12-06), garment-reviewer agent, a fresh one, from the 1.0.0.25 clay renders in `review/renders-1025/` of the regalia, jewels, crown and sandals projects (told the renders are mirror-handed), the source front and Back A pictures. No new construction fault in what 1.0.0.25 changed; it confirmed the skirt's rolled hem and finished opening edges.
- Toe post: the T-strap seems to end in a bead on the big toe. It does not: the post runs from that bead down between
  the first and second toes into the sole (`create_mulhorandi_sandals.py`, the post cord from the web to the sole); the
  toes hide it from above. Passed in game (1.0.0.7).
- Could not judge: the buckle (too small at this scale; it is a frame and prong on the strap's outside); the band's
  gap against the leg: 16 mm on a 68 mm band, it stays on.
- Difference from the source: one wide band, open at the back, where the source has two closed rings (the user's pick
  of one band; the opening is this build's).

The user's decision, 2026-12-06: "I think the set of changes complete the outfit. I approve. I dont see any need to make more changes." The open questions above are closed as they stand: the ankle bands keep their place and size.

<!-- audited-meshes
HUM_F.glb 834d099dc2bed7e86d8dc5c1228965b21719eb8ffa00c1581610657f0a7f2202
-->
