# Crosswind bodysuit: build sheet, version 1 (approved 2026-12-17)

The translation pass (stage 4 of `process-flow.md`) of the tailor's patterns 1 to 3 for the Crosswind suit top
(`crosswind-bodysuit-pattern-1.md` for the body below the neck, `-2.md` for the neckline and back armhole, `-3.md` for
the collar). One session, resumed for each round (f0fb16be). Body Type 1 (HUM_F), the body the tailor was measured on,
arms 34 degrees below level. Heights above the floor in cm; "round from CF" is measured along the body. Design:
`projects/crosswind/reference/source/suit-top-bodysuit-turnaround.png`; one stretch leather-look cloth, every colour
and texture painted (the user). No machinist: a tight garment is a body shell (the user, 2026-12-17).

## The numbers that define the look

| Part | Numbers (from the tailor) |
| --- | --- |
| Neckline | on the neck base: 158.0 at CB, 157.3 at the shoulder seam (5.6 from centre), 156.8 at the side of the neck, 153.0 at CF; 39.6 round; leaves CF and CB square, front and back meet at 90 + 90 degrees at the neck point |
| Collar (pattern 3) | top of the edge band at 157.7 CF, 158.2 at 30 degrees round, 159.0 at 60, 159.9 at the side, 161.15 at 135, 161.5 CB (Larian's Nightsong heights); stand 3.7 tall at CF, 2.5 at CB, plus a 1.0 edge band leaning 15 degrees out; stand top 0.45 off the neck, top edge 0.71 to 0.84 off |
| Armholes (pattern 1, back edge as pattern 2) | free edge of the band: top on the shoulder ridge at 154.0, 11 from centre; front edge 12.6 to 13.6 from centre between 152 and 142 (13.2, 14.6, 17.0 round from CF at 152, 146, 142); bottom at the side seam at 140.5, 0.6 under the armpit, 4.4 behind the ankle line; back edge 11.8 to 14.2 round from CB between 152 and 142; the edge meets the shoulder seam square, so the top is round; strap 4.4 of body + 2.5 of band from the collar to the edge |
| Armhole bands | 2.5 wide all round, on the edge |
| Legs | front: from the side at 116 (7 under the waist) over the hip bones at 114.8 to 115.6 (12 to 14.5 from CF), then 8.3 from CF at 111.5, 5.6 at 106, 3.4 at 100, 2.1 at 97; back: 15.6 from CB at 113.5, 13.1 at 102, 12.3 at 100, 10.8 at 98, 5.4 at 96; covers most of the seat, the lower outer curve of each cheek bare |
| Crotch | 3.0 wide, its seam under the body at 95.8, 3.75 behind the bottom of CF |
| Zip | CF, from the collar top (157.7) down to 146; 13.7 long |
| Fit | skin tight everywhere: the cloth rests 0.45 off the body; across the bust it spans between the bust points (a stretch suit bridges the cleavage) |

## The four bins

| Bin | Elements |
| --- | --- |
| **Keep as shape** | the body as one closed surface, its openings cut to the tailor's lines (neckline, armhole free edges, leg lines, crotch); the collar stand and its flared edge band; thickness: an inner layer and rolled edges at every opening (`docs/garment-review.md` §3) |
| **Fake as shape** | nothing |
| **Paint** | all colour blocks from your image (yellow centre panels, grey sides, green bands, the collar's bright green edge), drawn by code; the armhole bands' colour and their seam line; the shoulder, side, crotch and collar seams; the bust darts as short seam lines; the zip and its pull; the chest's crossed stitching, the zip-pocket slit, our own mark for the emblem; the leather grain and wear at the texture stage |
| **Drop** | the bust compression (the tailor takes 6.6 off the bust girth by stretch; a game shell cannot sit inside the body, so it rests 0.45 off), seam allowances, the bands and collar as separate cut pieces (one surface each), the collar's CF seam, the sample room's "zip and paint on the form", the head off for dressing |

## Route for each part

| Part | Route | What it gets or does |
| --- | --- | --- |
| Body | **body shell** in Blender | the torso and hips as one closed shell 0.45 off the body, spanning the cleavage; the tailor's front and back pieces laid on it (open point 1) and the openings cut to their outlines; inner layer and rolled edges; the opening check measures each built edge against the tailor's outline, in mm |
| Collar | **direct modelling** from the pattern | a ruled band from the neckline up to the stand top line, then the 1.0 edge band at 15 degrees out, at the heights above; thickness and a rolled top edge; its own piece, joined to the body at the neckline as Larian's Nightsong collar is |
| Everything painted | **paint**, stage 6 | colour blocks by code from your image; leather grain and wear by the image model only after we discuss it (AGENTS.md) |
| All of it | assembly and review (stages 8 and 9) | skinned to the body (the collar to the neck and upper spine); the garment review with the fresh-eyes reviewer; the human and elf idle, walk, run and sprint pose checks |

## Open points (answered: the user approved the sheet with the proposals as written, 2026-12-17)

1. **How the tailor's lines go onto the shell.** Proposed [mine]: flatten the shell's front and back halves into the
   tailor's own frames (fold at the centre line, the waist at 0), anchor each outline at the points the tailor
   places on the figure (neck point, shoulder end, underarm at 140.5, the leg line's side end at 116, the crotch), and
   keep the tailor's curve between the anchors, scaled to fit them. Each opening is then a shape from the pattern,
   not from the body, and is checked against that curve in mm.
   **Changed by the user, 2026-12-17**, after flattening failed three times (the front would not flatten without
   -27/+30% strain; handbook, "laying a blind tailor's pattern lines on the figure"): "go with cutting the openings as
   shapes with the tailor's numbers". Built that way: the neck an oval cylinder, the armhole one plane fitted to the
   tailor's armhole edge, the leg line through the tailor's positions, the collar's top and foot as ovals
   (`tools/create_crosswind_bodysuit.py`, `tools/create_crosswind_collar.py`; the numbers and what they miss by in
   `projects/crosswind-clothes/review/audit.md`). The neckline sits under the tailor's (151.1 CF, 155.2 side, 156.9
   CB against 153.0, 156.8, 158.0): HUM_F's body mesh ends there. The user accepted the body's neckline dip, the bust
   shelf and the armhole foot at 138.6 ("fix nothing and move on").
2. **The armhole's depth.** The tailor puts its bottom 0.6 under the armpit (our v3 leotard: 2.6 under). Proposed:
   build it as drawn and let the pose loops judge; if the armpit clips, resume the tailor's session for a deeper one.
3. **The bust.** Proposed: no compression (bin Drop); the cloth spans between the bust points, as the v3 leotard's
   taut copy did.
4. **The v3 leotard.** The 7 faults the fresh-eyes reviewer found on it are still waiting for your word. Proposed:
   this build replaces it, so those findings are closed as superseded; v3 stays in the workbench as `v1_` pieces.
5. **The pieces file.** After approval, v11: the suit top is this bodysuit with its own collar (the separate
   shorter collar piece goes), routes as above.
