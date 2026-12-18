# Pattern from a description: experimental workflow

Started 2026-12-13. An experiment, run outside the usual intake and review rules in AGENTS.md.

**The process flow (adopted 2026-12-15): `pattern-from-description/process-flow.md`.** Every run of this experiment
follows its stages and gates; an explicit go-ahead passes one gate only. It applies to this experiment alone, not to
the main outfit workflow, until the user brings it over.

## The idea

Reproduce one piece of a reference image by having a tailor draft its pattern from words and measurements alone.

1. The user supplies a reference image.
2. We choose one item from it.
3. We write a textual description of the item: what it is (shoe, boot, skirt...) and its assumed material
   (leather, suede...).
4. We measure the area of the BG3 character model the item is worn on (leg, foot...).
5. A fresh Opus 5.5 agent at `high` effort, told it is an expert tailor and garment constructor, gets only the
   description and the measurements. It never sees the image. It produces a pattern.
6. We record the pattern.
7. We write down here what worked and what did not.

One step at a time; the user decides when to move on.

**Rule for the description (the user, 2026-12-13):** the only numbers the tailor gets are the body's
measurements. The item is described in words alone ("sits on the high hip, a little below the natural waist"),
with no lengths, widths, counts or heights of its own, so the tailor does not fixate on a value and works the
item's numbers out itself.

**Show every message first (the user, 2026-12-13).** Whatever is to be sent to the tailor or the machinist
(a request, a job sheet, workshop notes, a fitting report, a follow-up question) is shown to the user as a
draft and sent only on their word. No exceptions for small follow-ups.

**Resume the tailor's session for the same garment piece (the user, 2026-12-17).** Every later message about a
piece already drafted (answers, a fault from the fitting, a redraft) goes to the run that drafted it: the same
command, flags and empty folder, plus `--resume <session id>`; every run adds `--output-format json`, which reports
the id. A fresh tailor only for a new garment piece. Record each piece's session id where its pattern is recorded.
Crosswind bodysuit: `f0fb16be-b039-4fd6-bc69-161c158a64a4`, folder `%TEMP%/tailor-room-cw`. (Replaces my proposed
"fresh tailor for a fault": the user chose resume for every round on the same piece.)

**Say it is for a display figure in one pose (the user, 2026-12-17; replaces the animatronic paragraph below).**
The user: "my concern is the tailor is trying to design around motion which isn't necessary. it needs to match our
'T' pose character model" (the rest pose: arms about 34 degrees below level). In game a garment moves by its skin
weights, never by its cut, so ease for movement buys nothing. From the Crosswind leotard on, every fresh brief carries
this paragraph instead of the animatronic one, as approved:

"It's for a display figure, not a person. The figure is shaped and measured as above and stands still in one pose:
upright, feet under the hips, arms held out to the sides about 34 degrees below level. It never moves, so allow
nothing for movement: no ease for reaching, bending, sitting or walking, and no gussets, pleats or extra length for
it. Fit it to the figure in exactly that pose. Where the cloth stretches, cut it only as close as it needs to lie
smooth on the figure. The costume is put on once and never taken off, so it needs no opening or fastening, and
nothing is worn under it. It needs no comfort, warmth or support. What matters is that it looks right in that pose,
lies smoothly over the figure, and has every line where it should sit."

"Display figure" no longer brings back the dresser's pins at the back: the sample-room paragraph forbids pinning,
trimming and altering on the form. Hanging pieces too: the game's cloth simulation moves them, the cut only has to be
right in the rest pose.

**Superseded 2026-12-17: say it is for an animatronic figure (the user, 2026-12-16).** From the next fresh brief on, every request carries
this paragraph, as approved:

"It's for an animatronic figure, not a person. The figure is shaped and measured as above, and its joints bend as a
person's do. It runs through a fixed set of motions: standing as measured, walking, running and sprinting with a long
stride. The costume is put on once and never taken off, so it needs no opening, and nothing is worn under it. It needs
no comfort, warmth or support. What matters is that it looks right and holds its shape smoothly over the figure
through those motions."

Not "a manikin" (a display form is static, and its dresser pins spare cloth at the back: the warping we ban), and
not "a moving figure" (the user: ambiguous). Why: the Dojo dress pattern 1 spent its effort on a zip, lining,
organza, bra room and a toile, none of which the game uses. The Dojo dress run under way keeps its original brief.

**Say how the sample is made (the user, 2026-12-16).** From the next fresh brief on, every request also carries the
paragraph below, after the animatronic one. It describes only the workroom and the form, never a game or a model.
It answers the Dojo dress's fitting rounds: the tailor eased a straight band onto a curved edge to be pressed in, cut
a hem long to trim on the form, leaned on a stay, linings and interfacing the bench drops, and cut the front close
on a form that keeps cloth off its surface. The 0.45 is measured: the cloth that rests on the fitting figure in
machinist runs 1 and 2 sits 4.4 to 4.6 mm off its surface (a quarter of all torso vertices, the sharp peak of their
distances; no vertex closer than 4.0), though the machinist read MD's skin offset as 3 mm.

"How the sample is made. A sample room makes the costume up exactly as you draw it and fits it on a hard copy of the
figure. It cannot press, steam, shrink, stretch or ease-shape anything. It cannot pin, trim or alter anything on the
form. So cut every edge to its final line, and make every seam join two edges of the same length, unless you say how
much to ease and where. Each part is made in a single layer of its named cloth, with no linings, interfacings, stays,
boning, tapes or fastenings. The shape has to come from the cut and the seams alone. Where a part must be firmer,
such as a collar or a band, name a firmer cloth for it. The figure's surface is hard and doesn't give, and the cloth
rests about 0.45 cm off it all over. Allow for that as you would for a thin layer worn underneath.

Before you send a pattern, true each piece. Walk every seam against its partner, and check that the balance lines on
each piece stay level and parallel, as they must on the figure."

**The role, by item (agreed with the user, 2026-12-13).** Ordinary clothing keeps the tailor role. Anything not
worn today gets: "You are an expert costume cutter and maker for stage and film, and a trained tailor, with
decades of bench experience drafting patterns to a performer's measurements." A maker, not a designer: we
supply the look and want the construction. Record which role each request used. Untested so far.

**The aim (the user, 2026-12-13):** the pattern is a blueprint made for the player model's measurements. The
item is built from it in isolation and then put on the model. This replaces crafting a garment piecemeal around
the model in Marvelous Designer or Blender. The body enters twice only: as measurements before the draft, and
as the thing the finished item is put on.

## Log

### 2026-12-13: set-up

- Process agreed as above. Waiting for the reference image.

### 2026-12-13: item chosen, description in discussion

- Reference: the user's "Copper-Haired Adventurer Turnaround Sheet" (eight T-pose views, a boots close-up).
- Item: the boots. Western pull-on boots in tan leather, mid-calf.
- Read from two crops: the boots close-up enlarged five times, and the lower legs of all eight turnaround views.
  The sheet is only 1672 x 941, so the close-up is about 190 px wide: enough for shape and construction, not
  for the stitch pattern.
- First draft of the description put to the user for discussion before any hand-off.

- The user: the image is a rough guideline. Give the tailor a generalised description and the body's
  dimensions, and let it work out the fit and construction itself. My first draft was too prescriptive
  (it named every panel, seam and edge shape, which is the tailor's job).

### 2026-12-13: Body Type 1 foot and lower leg measured

From the game's own body mesh (`reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf`, bind pose, left leg) with
`tools/measure_leg_for_pattern.py`. Girths are tape girths (the convex outline of a plane section). Heights are
above the bare sole. All in cm.

| Measurement | Value |
| --- | --- |
| Foot length, heel back to toe tip | 24.8 |
| Foot width at the ball (18 cm forward of the heel back) | 8.9 |
| Ball girth | 22.1 |
| Instep girth (13 cm forward of the heel back), foot height there | 21.8, 6.4 high |
| Toe height at the tip, at 20 cm | 1.9, 3.2 |
| Heel width (3 cm forward of the heel back) | 5.9 |
| Heel-and-instep girth, the smallest (tape from the back-bottom of the heel over the instep, 50 degrees) | 31.0 |
| Ankle joint: height, distance forward of the heel back | 8.0, 4.6 |
| Narrowest ankle: girth, height | 20.3 at 13.8 |
| Fullest calf: girth, height | 37.7 at 41.0 |
| Knee joint height | 57.0 |

Leg girth by height (width side to side x depth front to back):

| Height | Girth | Width x depth | Back of leg, forward of the heel back | Front of leg, forward of the heel back |
| --- | --- | --- | --- | --- |
| 10 | 22.4 | 6.1 x 8.7 | 0.9 | 9.6 |
| 12 | 21.0 | 5.6 x 8.0 | 0.9 | 8.9 |
| 14 | 20.4 | 5.3 x 7.7 | 0.9 | 8.5 |
| 16 | 21.0 | 5.6 x 7.7 | 0.7 | 8.4 |
| 18 | 21.8 | 5.9 x 7.9 | 0.5 | 8.4 |
| 20 | 22.8 | 6.3 x 8.2 | 0.3 | 8.5 |
| 22 | 24.3 | 6.9 x 8.6 | 0.1 | 8.7 |
| 24 | 26.0 | 7.6 x 9.1 | -0.2 | 8.9 |
| 26 | 27.8 | 8.2 x 9.7 | -0.5 | 9.2 |
| 28 | 29.7 | 8.9 x 10.3 | -0.8 | 9.5 |
| 30 | 31.5 | 9.6 x 10.9 | -1.1 | 9.8 |
| 32 | 33.4 | 10.2 x 11.5 | -1.4 | 10.1 |
| 34 | 35.0 | 10.8 x 12.0 | -1.7 | 10.3 |
| 36 | 36.3 | 11.2 x 12.3 | -1.9 | 10.5 |
| 38 | 37.3 | 11.6 x 12.6 | -2.0 | 10.6 |
| 40 | 37.6 | 11.6 x 12.7 | -1.9 | 10.8 |
| 42 | 37.4 | 11.5 x 12.6 | -1.7 | 11.0 |
| 44 | 36.6 | 11.2 x 12.3 | -1.3 | 11.1 |

Facts about the body that are not design choices:

- The foot stands flat. I had said the body fixes a heel pitch: wrong. The ankle joint stays 8.0 cm above the
  bare sole whatever the shoe, so a heel cannot lift the character; a heeled boot is built round the flat foot
  and the leg (`.claude/skills/bg3-outfit-blender/references/footwear.md`, section 1).
- A closed boot hides the foot under it (the body's `feet` region, up to about 10 cm), so the foot's exact
  surface does not have to be followed, only contained. Above that the leg is drawn and the shaft must clear it.
- The lower leg leans back: the calf's back sits up to 2 cm behind the heel's back.

### 2026-12-13: brief sent to the tailor

- Brief shown to the user first, then sent unchanged apart from one added paragraph telling the agent not to
  search files or the web and not to write files. Kept in `docs/pattern-from-description/boots-brief.md`.
- Agent: Opus 5.5, `high` effort, a fresh general-purpose agent with no other context.
- Choices in the brief: the role widened to "tailor, bootmaker and garment constructor"; the game-body facts
  (flat foot, hidden foot) left out, so it drafts a real boot and the fit to the flat foot is ours at the build;
  boot height and heel height left to the tailor; it must check its own seam lengths and inside girths.
- The user confirmed we can replace the lower leg for a heel as on Sock Hop; not needed here (closed boot,
  low heel).

### 2026-12-13: the pattern came back

- Recorded word for word in `docs/pattern-from-description/boots-pattern.md`; drawn to scale in
  `boots-pattern.png` (`tools/draw_pattern_from_description_boots.py`); the tailor's own scripts copied to
  `boots-tailor-scripts/`.
- Cost: 59.5 minutes, about 368,000 tokens, 53 tool calls. It did not draft by formula: it modelled the boot's
  inside (a last plus the shaft) in 3D in Python, flattened each piece numerically and measured the seams.
- What it decided: 3.5 cm heel; side peaks 35 cm above the floor with a 3 cm dip front and back; two-piece
  shaft with piped side seams; one-piece vamp; outside heel counter; two pull straps; turned top edge.
- My check of its coordinates (polyline lengths of the listed points):
  - Agree with its stated lengths: front side seam 25.8, front vamp-seam edge 9.3, both top scallops 10.2,
    counter 15.7 and 11.1, back side seam peak to J 25.8. Shaft girth from the flats 32.3 to 39.0, as stated.
  - Do not agree: vamp seam 7.8 from the points against 9.2 stated (the front's edge it sews to is 9.3);
    vamp lower side seam 5.1 against 6.0 (the back's is 5.4); back heel lasting edge 6.4 against 6.9.
  - Cause, found in its fine data (`edges2.pkl`, 200 points an edge): the flattened vamp edges zigzag, and the
    zigzag adds length. Sampled every 20th point the vamp seam is 7.9, not 9.3. So its own seam check passed
    on noise. The vamp seam is really about 1.4 cm short per half against the front.
  - The fault is confined to the vamp, the one double-curved piece, which the tailor itself called "the least
    certain piece". The pieces that are true cones or near it (front, back, counter) are consistent.
- It knew about the game: its notes mention "an in-game cloth simulation". The brief never said so. A subagent
  started in this repository is given the project's instructions (AGENTS.md), so "only the description and the
  measurements" was not strictly true.

### 2026-12-13: keeping the tailor ignorant

- The user: the tailor must know nothing but its role instructions and the brief.
- Plan (not yet tested): do not use the session's Agent tool. Run a headless `claude -p` from an empty folder
  outside the repository, with `--system-prompt` (the tailor role replaces the default prompt),
  `--setting-sources ""` and `--strict-mcp-config` (no project settings, instructions or MCP servers),
  `--tools ""` or Bash only, `--model opus --effort high`. Ask it a probe question first ("what do you know
  about who this is for?") to prove it is blind.

- Probe run (the user chose no tools). Command, from an empty folder outside the repository:
  `claude -p "<question>" --system-prompt "<tailor role>" --setting-sources "" --strict-mcp-config --tools ""
  --model opus --effort high`. Answer: it does not know who or what the work is for; it can call no tools
  (it could not run `echo hello`). What it still sees: that it runs on a Windows 11 machine in a temporary
  folder that is not a git repository, and the account email. Nothing about the game, the repository or
  outfits. Name the folder neutrally (`room`): the folder's name is visible to it.

### 2026-12-13: switched to the skirt

- The user: the boot is too complex and slow for this test; come back to it later. The vamp fault stays open.
- Item now: the skirt (orange pleated mini). Read from the pleats close-up, the pouch close-up and all eight
  turnaround views; my reading put to the user before any description is written for the tailor.

- The user: the ringed pouch is a separate item hanging at the hip, not part of the skirt; the image model
  probably confused the two. So the flap and split on the skirt's left side are treated as that confusion, and
  the skirt is the same all the way round.

### 2026-12-13: Body Type 1 waist, hips and thighs measured

Same body mesh, with `tools/measure_hips_for_pattern.py`. Tape girths (convex outline of a level section; below the
crotch the tape goes round both thighs). Heights above the bare sole. Front, back and side are distances from the
body's centre line (front and back measured from the ankle line). All in cm.

| Measurement | Value |
| --- | --- |
| Natural waist (smallest girth) | 61.4 at height 123.0 |
| Fullest hip girth | 99.6 at height 97.0 |
| Seat most prominent at the back | height 101.0 |
| Crotch height | 95.9 |
| Waist down to the fullest hip: straight, along centre back, centre front, side | 26.0, 27.7, 26.3, 27.2 |
| One thigh at heights 86, 88, 90, 92, 94 | 52.9, 54.2, 55.4, 56.4, 57.9 |
| Knee joint height | 57.0 |

| Height | Girth | Width | Depth | Front | Back | Side (half width) |
| --- | --- | --- | --- | --- | --- | --- |
| 124 | 61.4 | 21.0 | 16.8 | 12.3 | -4.5 | 10.5 |
| 122 | 61.9 | 21.8 | 16.5 | 12.0 | -4.5 | 10.9 |
| 120 | 64.8 | 23.6 | 16.5 | 11.7 | -4.8 | 11.8 |
| 118 | 68.9 | 25.5 | 16.7 | 11.5 | -5.2 | 12.8 |
| 116 | 73.3 | 27.1 | 17.9 | 11.7 | -6.2 | 13.6 |
| 114 | 77.0 | 28.4 | 18.7 | 11.7 | -7.0 | 14.2 |
| 112 | 80.2 | 29.5 | 19.8 | 11.5 | -8.3 | 14.8 |
| 110 | 83.8 | 30.4 | 20.6 | 11.0 | -9.6 | 15.2 |
| 108 | 87.2 | 31.4 | 21.3 | 10.5 | -10.8 | 15.7 |
| 106 | 90.6 | 32.6 | 21.6 | 9.9 | -11.8 | 16.3 |
| 104 | 93.9 | 33.9 | 21.6 | 9.2 | -12.4 | 17.0 |
| 102 | 96.6 | 35.0 | 21.3 | 8.5 | -12.8 | 17.5 |
| 100 | 98.5 | 36.0 | 21.5 | 8.6 | -12.9 | 18.0 |
| 98 | 99.4 | 36.7 | 21.2 | 8.6 | -12.6 | 18.4 |
| 96 | 99.5 | 37.1 | 20.5 | 8.6 | -11.9 | 18.6 |
| 94 | 98.3 | 37.3 | 19.1 | 8.7 | -10.4 | 18.7 |
| 92 | 97.1 | 37.1 | 18.0 | 8.7 | -9.4 | 18.6 |
| 90 | 95.9 | 36.8 | 17.8 | 8.6 | -9.2 | 18.4 |
| 88 | 94.6 | 36.4 | 17.6 | 8.6 | -9.0 | 18.2 |
| 86 | 93.6 | 36.0 | 17.4 | 8.5 | -8.9 | 18.0 |

Notes: the body is stylised (61 cm waist to a 99.6 cm hip, a 38 cm difference over 26 cm of height), and the
widest girth is low, at the top of the thighs, 4 cm below the most prominent point of the seat. The belly's front
leans forward going up (8.6 at the hip, 12.3 at the waist) because the body stands with the hips back.

### 2026-12-13: skirt brief sent to the blind tailor

- The brief is written as a customer speaking to a tailor (the user: "they are the experts; we are telling
  them, generally, what we want"). No numbers for the skirt; the body's measurements handed over as already
  taken. The list of things for the tailor to decide was removed as steering. Kept in
  `docs/pattern-from-description/skirt-brief.md`.
- Waistband placement given in words only: "on the high hip, a little below my natural waist".
- Sent 13:02 by the blind route (headless run, empty folder, no tools, Opus 5.5 high).

### 2026-12-13: the skirt pattern came back

- Recorded word for word in `docs/pattern-from-description/skirt-pattern.md`; checked and drawn by
  `tools/draw_pattern_from_description_skirt.py` (`skirt-pattern.png`).
- Cost: 20 minutes, one reply, no tools.
- What it decided: a 2.5 cm straight band, top edge 1.5 cm below the natural waist (heights 121.5 to 119.0,
  inside girth 65.0); 17 pleats (a box pleat at centre front, 8 knife pleats each side facing back, an inverted
  pleat at centre back); one panel per pleat (18 panels plus the band and its facing), seams hidden in the inner
  folds; the skirt a true cone, 66.3 folded at the band to 133 at the hem; lengths 29.0 centre front to 31.85
  centre back for a level hem at height 90.0; raw painted hem; zip in a left inner fold, hook and bar on the band.
- My check, recomputing everything from its points: all of it holds.
  - Every stated line length and every line's straightness through the stated apex: largest error 0.007 cm.
  - All 9 seams pair to equal lengths; all 8 folds equal the placement line they lie on.
  - Top arc 7.90, face 3.90, folded top 66.3, folded hem 133.1: as stated.
  - Its girth-by-height table reproduces within 0.4 cm (a cone of half-angle 20.3 degrees).
- Where it differs from the reference image, and why:
  - The band sits at the waist (119 to 121.5), not on the hip bones (about 112 to 114) as in the image. Its
    reason: a straight band cannot sit where the body widens 2 cm of girth per cm of height. "A little below
    the natural waist" let it choose the top of our range.
  - The flare is strong: hem 133 against a 99.6 hip, a skater skirt, where the image shows a gentle A-line.
    The tailor says so itself (its question 1): pleats pressed from a band that small must open over a 38 cm
    waist-to-hip difference. It offers pleats stitched closed to the hip, bringing the hem to about 120.
  - Both follow from this body's proportions plus our vague placement, not from an error in the draft.

### 2026-12-13: on to the tee

- The user: accept the skirt as recorded; go to the tee as a simpler piece to take into Marvelous Designer.
- What the image shows: a close-fitting short-sleeved V-neck tee in pale grey marl cotton jersey; a wide blue
  V neckband (round and close at the back); short set-in sleeves ending high on the upper arm with blue bands;
  hem at the high hip, meeting the skirt's band; blue stripes round the body from under the bust to the hem.
  The stripes are colouring (texture work), not pattern pieces.
- Upper body measured with `tools/measure_torso_for_pattern.py` (same mesh; arms left out of the torso girths by
  skin weight). The body mesh stops at the neck base, so there is no neck above it to measure. Arms are held
  out 34 degrees below level in the bind pose. In cm, heights above the bare sole:

| Measurement | Value |
| --- | --- |
| Fullest bust girth | 94.1 at height 140 |
| Bust points | height 137.6, 13.0 apart |
| Natural waist | 61.4 at height 123.0 |
| Neck base: width, nape height, front hollow height, girth (estimate) | 14.0, 158, 153, about 39 |
| Shoulder joints apart; shoulder tips apart (estimate); height of shoulder top | 30.4; about 35; 152 to 154 |
| Armpit height | 141 |
| Front, height 152 down to the waist over the bust (straight 29.0) | 34.2 |
| Back, height 152 down to the waist | 30.1 |
| Side, armpit to waist; waist to height 112 | 18.5; 11.8 |
| Upper arm girth 4, 8, 12, 16 cm below the shoulder joint | 31.5, 28.3, 26.3, 24.6 |
| Shoulder joint to elbow | 27.3 |
| Arm-body join (armhole) girth, rough | 36.5 |

| Height | Girth | Width | Depth | Front | Back |
| --- | --- | --- | --- | --- | --- |
| 152 | 77.9 | 33.9 | 13.4 | 3.9 | -9.6 |
| 150 | 83.1 | 32.4 | 15.3 | 5.1 | -10.2 |
| 148 | 87.4 | 33.4 | 17.2 | 6.7 | -10.5 |
| 146 | 88.4 | 32.4 | 19.2 | 8.5 | -10.8 |
| 144 | 87.8 | 28.8 | 21.2 | 10.4 | -10.8 |
| 142 | 91.7 | 29.9 | 23.5 | 13.0 | -10.5 |
| 140 | 94.1 | 28.1 | 25.5 | 15.4 | -10.1 |
| 138 | 92.0 | 26.5 | 25.4 | 15.9 | -9.5 |
| 136 | 88.0 | 25.6 | 24.2 | 15.7 | -8.6 |
| 134 | 81.2 | 24.8 | 21.7 | 14.2 | -7.4 |
| 132 | 72.9 | 24.0 | 19.6 | 13.1 | -6.5 |
| 130 | 69.6 | 23.1 | 19.0 | 13.2 | -5.8 |
| 128 | 66.6 | 22.1 | 18.3 | 13.1 | -5.3 |
| 126 | 63.4 | 21.2 | 17.4 | 12.6 | -4.8 |
| 124 | 61.4 | 21.0 | 16.8 | 12.3 | -4.5 |
| 122 to 112 | as in the skirt's table | | | | |

- Weak spots in these numbers, to say plainly: the neck girth, shoulder-tip width and armhole girth are
  estimates; above height 144 the torso girths include the shoulder caps.

- Tee request sent to the blind tailor (same route as the skirt), in the customer's voice with no numbers for
  the tee itself; the stripes left out as texture work; the three estimated measurements marked as estimates.
  Kept in `docs/pattern-from-description/tee-brief.md`.

### 2026-12-13: the tee pattern came back

- Recorded word for word in `docs/pattern-from-description/tee-pattern.md`; checked and drawn by
  `tools/draw_pattern_from_description_tee.py` (`tee-pattern.png`).
- Cost: 13.5 minutes, one reply, no tools.
- What it decided: front and back each cut on the fold; a side bust dart and a long waist dart on each side of
  the front, a waist dart on each side of the back; set-in sleeves with an asymmetric cap; a mitred V neckband
  and sleeve bands in contrast jersey, each cut shorter than the edge it sews to; negative ease (-4% bust,
  -3% waist, 0 at the hem); hem at height 112, nearly level.
- My check, recomputing from its points: every sewn pair matches its stated length to 0.01 cm (shoulders 7.68
  and 7.68, side seams 17.61/17.55 and 11.20/11.22, armhole to cap 22.49/22.53 front and 19.79/19.75 back, dart
  legs, V edge 21.83, neckline 65.8). Girths as stated: bust 90.0, waist 59.6, hem 80.2.
- Risks, known before any build:
  - The neck point. The tailor had no measurement and assumed height 155.5 at 7 cm from centre; it says so
    (its doubt 1). Our body is about 152 to 154 there. Expect the shoulders to stand 1.5 to 3 cm proud. This is
    a hole in our measurements, not in its drafting: the shoulder line table was measured but not sent.
  - Darts on a tee. The image shows none; the tailor chose them because this body drops 32.7 cm from bust to
    waist, most of it in 4 cm under the bust, and jersey alone cannot follow that. It offers princess seams as
    the alternative.
  - The arms-out pose: it warns the armhole and shoulder slope may be 1 cm off.

### 2026-12-13: correction, the tee's neck point was right

- I had told the user the tailor's assumed neck point (7 cm from centre, height 155.5) was 1.5 to 3 cm too
  high. That was my error: I read the shoulder line from mesh points in thin slabs, which is noisy (it gave
  152.0 at 8 cm). Measured properly, by cutting the mesh with planes, the top of the shoulder is:

| From centre | 5 | 6 | 7 | 8 | 9 | 10 | 12 | 14 | 16 | 17 | 18 | 20 | 22 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Height | 157.5 | 156.9 | 156.1 | 155.5 | 155.0 | 154.5 | 153.7 | 153.3 | 152.8 | 152.3 | 151.6 | 149.9 | 147.8 |

- So the body is at 156.1 where the tailor assumed 155.5, and at 152.3 where it put the shoulder point at 152.
  Both within 0.6 cm. The "shoulders may sit high" risk is withdrawn. The line "Top of the shoulder at height
  152 to 154" in the request was too coarse but did no harm.
- Lesson: measure by cutting edges with a plane, never by picking vertices near a plane.

## The blind Marvelous Designer agent (plan, agreed with the user in a fork of this session, 2026-12-13)

**Why.** An agent that knows it is building for a game starts solving game problems (clipping, hidden body
regions, triangle counts). A blind one has one goal: cut and sew the tailor's pattern as written and put it on
the figure.

**Set-up (mirrors the blind tailor).** A separate headless `claude -p` run from an empty folder outside the
repository, with `--system-prompt`, `--setting-sources ""`, `--strict-mcp-config`, Opus 5.5 at high effort.

- Role: a sample machinist and pattern cutter working in Marvelous Designer, whose job is to make up the
  tailor's pattern exactly, not to redesign it.
- Given: the tailor's pattern; the body as an avatar file under a neutral name (the game's file name,
  `HUM_F_NKD_Body_A`, would give it away); the fabric described in words.
- Tools: the Marvelous Designer connection only (an `--mcp-config` holding only that server). No files, no
  repository, no other servers.
- Rule: no adjusting the garment on the figure. If something does not fit or cannot be sewn as drafted, it
  stops and reports the fault, and the fault goes back to the tailor as a corrected draft.

**Withhold:** what it is for (the game, outfits, the mod pipeline), all of it. **Give:** how the tool behaves
(dialogs that block it, no GPU simulation on this machine, how to make a pleat fold the right way), as a short
neutral "workshop notes" sheet with nothing about the game in it.

**Cautions.** Not proven: probe it first, as with the tailor (ask what it knows and what it can reach), and
show the user the answer before any real work goes to it. It ends at the fitting room: once the draped garment
is accepted, skinning, hiding body regions and export are game work and stay with a session that knows the game.

**Probe, 2026-12-13.** Run from the empty folder with
`--mcp-config <a file holding only the marvelous-designer server> --strict-mcp-config --tools ""
--setting-sources "" --allowedTools "<the two read-only tools>"`. Its answers: it does not know who or what the
work is for; it sees the machine (Windows 11, a temporary folder, the date) and the account email, as the
tailor did; it can call the 42 Marvelous Designer tools and nothing else. Its `ping` failed only because
Marvelous Designer's listener was not running at the time. So the blind set-up works. Two things to know:
tools must be allowed by name with `--allowedTools` or a headless run cannot call them; and `execute_python`
runs code inside Marvelous Designer, which can reach the disk, so "no files" is by instruction, not enforced.

**Its own bench book (the user's idea, 2026-12-13; first entry made the same day, `docs/pattern-from-description/md-bench-book.md`, not yet folded into the workshop notes).** The blind agent keeps a diary of what it
learns about the program, so the next run does not rediscover it; the diary is folded into the workshop notes
it starts from, as our handbook is folded into our skills. How: it has no file tools, so each job sheet asks it
to end its report with "bench notes" (what worked, what failed, the exact calls), and the session that knows
the game saves them to `docs/pattern-from-description/md-bench-book.md`, checks them against the run's step log,
and folds the proven ones into the workshop notes. The book stays neutral: only how Marvelous Designer behaves.

**The session that writes the job sheets uses the faults table too** (2026-12-17). The machinist never sees it: it
names our garments, and the workshop notes are its only sheet. But before drafting a job sheet, read the tables in
the outfit skill's `references/failure-modes.md`, "Marvelous Designer", for the steps the job has, so the job
doesn't ask for something marked open there (a pleat held by a seam, a dart folded inward) without saying so. When
a report comes back with a fault, search that section before writing a follow-up. When bench notes are saved to the
bench book, add each newly solved problem as a row there, tagged "bench" with the run.

**A machinist's session can be replayed** (2026-12-16). Its `execute_python` calls are in its `stream.jsonl`: run
them again in a copy workroom, leaving out one step, for an A/B from flat. Keep a control replay with nothing left
out, to check the replay matches the delivered drape.

## The translation pass: from the tailor's pattern to a build sheet (the user, 2026-12-14)

A standing step between the tailor and any building. The tailor's pattern is advice from a design consultant, not
a blueprint to obey: it says how a real maker would proportion and construct a garment we have no example of.
Sending it straight to the machinist as "make this exactly" turned every real-world requirement into work, whether
or not the game could show it (the skirt: 54 pieces, 88 seams, two failed runs on folds). The user: "run it
through a second pass to 'smooth' over requirements that are unnecessary to translate into the game outfit. I
think this is where we tend to grind unnecessarily."

**Who does it:** the session that knows the game, not a blind agent.

**The sorting rule:** for every element of the pattern, ask whether a player would notice if it were missing or
faked. Then put it in one bin:

| Bin | Meaning | From the skirt |
| --- | --- | --- |
| Keep as shape | it changes the outline | band height, hem height and width, where the flare starts, pleat count |
| Fake as shape | looks real, is not constructed | pleats as a fixed zigzag, not folded cloth |
| Paint | small or flat detail | stitching along the folds, seam lines, the zip |
| Drop | only matters to a real maker | underlays, hidden seams, the band facing, laps, the hook, how it opens |

**What comes out:** a build sheet, a page at most: the few numbers that define the look; what is faked and what
is painted; and the route for each part (borrowed from the catalogue or a released outfit, body shell, direct
modelling, or simulation only for cloth that must hang loose). The machinist is used only when the build sheet
says a part has to drape.

**The user sees the build sheet before anything is built,** as with every message to the tailor or machinist.

Not yet tried: no build sheet has been written. The skirt pattern (`skirt-pattern-3.md`) is the first candidate.

## What to measure and send, by body area

Standing list for this workflow; add to it as each piece teaches us something.

- **Chest pieces (tee, shirt, jacket, dress top)** (the user, 2026-12-13): always send the shoulder and neck
  information. That is the shoulder line (height of the top of the shoulder every cm or two from the neck out
  to the arm), the neck point (where the neck rises from the shoulder: distance from centre and height), the
  nape and front neck hollow heights, and the neck base width. Plus the torso table, bust points, armpit
  height, front and back lengths, upper arm girths and the arm's pose. `tools/measure_torso_for_pattern.py`.
  Also (2026-12-13, after two tees rode up): where the armpit sits front to back, and the bust girth divided at
  the armpit into across-the-front and across-the-back, at two or three heights. On Body Type 1 it is 61.3 and
  32.8 at height 140; a tailor given only the girth makes the front about half.
- **Skirts and other hip pieces:** waist, fullest hip, seat, crotch height, the girth table from above the
  waist to below the hem, thighs. `tools/measure_hips_for_pattern.py`.
- **Footwear:** foot length, ball, instep, heel-and-instep girth, ankle, calf table, joint heights.
  `tools/measure_leg_for_pattern.py`.
- Always measure by cutting the mesh with a plane, never by picking vertices near one.

### 2026-12-13: the tee goes to the blind Marvelous Designer agent

- The user started Marvelous Designer; the listener answered (2025.2.143, empty project, no avatar).
- Fitting figure: `tools/make_fitting_figure.py` writes the body and a head as one OBJ named `fitting-figure.obj`
  (metres, y up, facing +z, standing on the floor so the tailor's heights apply). Nothing in it names the game.
- Job sheet and workshop notes: `docs/pattern-from-description/tee-md-job.md`. The notes carry only how the bench
  behaves (millimetres, CPU simulation only, dialogs, whole-line sewing, corners at seam ends, arrangement).
- Allowed one making-up liberty, stated in the notes: a folded band may be made as a single layer.
- The dialog watcher is running. The agent runs headless with `--allowedTools "mcp__marvelous-designer"`
  (the listener's shutdown tool disallowed), its steps streamed to a file so progress can be counted.

### 2026-12-13: the blind agent made up the tee (run 1)

- 25 minutes, 137 tool calls (71 of them its own code run inside the program, 41 reading documentation), no
  dialogs, no timeouts. Report: `docs/pattern-from-description/tee-md-report-1.md`. Picture: `tee-drape-1.png`
  (`tools/render_pattern_from_description_drape.py`).
- It built all 7 pieces at the tailor's points, sewed 37 seams (every pair within 1 mm of the tailor's lengths),
  arranged them on the figure, settled 2,130 steps, saved the project and exported the drape. First attempt.
- It kept the workroom rule: it corrected nothing and sent three faults back for the tailor:
  1. the shoulder seam's sleeve end sits 3.5 cm inside the shoulder tip and 2.4 cm above it;
  2. so the whole tee hangs 1.4 to 2.6 cm high (hem 114.6 front against 112 drafted, waist notch 125.3, V 144.4);
  3. the back stands 3.5 cm off the body at centre back at bust height.
- What the picture shows: a recognisable fitted V-neck tee with bands, clean under the arms (no bunching at the
  armpit), the bust shaped. Faults to the eye: the dart folds stand out as ridges (the simulation leaves a sewn
  dart's fold outside; real ones are pressed inside), a peak at each shoulder where the seam ends short of the
  tip, loose cloth behind the arm at the back.
- Its own biggest doubt: the cloth was the program's default, not a stretch jersey, so stretch, stand-off and
  ride-up are uncertain.
- The agent also wrote working files into the workroom through the program's scripting, as expected.

### 2026-12-13: the tee's faults go back to the tailor

- Draft shown to the user and approved; sent to a fresh blind tailor with the role unchanged. It carries the
  original request, the measurements, the shoulder line (new), the first pattern word for word, and the fitting
  told as a sample fitted on a form in test cloth with unpressed darts. Kept in
  `docs/pattern-from-description/tee-brief-2.md`.
- My note on the cause went in, labelled as possibly wrong: the seam's neck end at height 156.0 is 7 cm from
  centre on this body, not the 10 drafted, so the neck opening may be drawn in toward the neck.
- One wording fix after approval: the draft said "Two things" before a list of three; sent as "Three things".

### 2026-12-13: first fold of the bench book

- Run 1's bench notes folded into `docs/pattern-from-description/md-workshop-notes.md` (version 2), with the
  first machinist's generic helpers gathered as `md-bench-kit.py` (the tee's own points and paths removed;
  checked outside the program against run 1's saved drape: bust slice 94.1, V point found at height 144.4 with
  a 0.0 mm snap, no garment vertex inside the figure).
- Job-specific lines (which file to save as) moved out of the notes into the job sheet.
- Corrected from version 1: GPU is the default setting, with the exact call to set CPU.
- Each report now ends with bench notes, so the book grows without a follow-up question.
- Not yet tested: whether a second run is faster with these notes.

### 2026-12-13: the corrected tee pattern came back

- 33 minutes. The tailor reasoned for about 128,000 tokens, hit the limit on one turn's output before writing
  anything, was resumed automatically and answered on the second pass. Diagnosing a fitting by reasoning alone
  is much heavier than drafting (13.5 minutes).
- Pattern: `docs/pattern-from-description/tee-pattern-2.md`; drawn over the first in `tee-pattern-2.png`.
- My check (`tools/draw_pattern_from_description_tee2.py`): all 13 sewn pairs match their stated lengths to
  0.01 cm and each other to 0.06; neckline 66.86, band 63.7; girths 90.0 / 59.6 / 80.2 as stated. One soft
  number: the underbust girth, stated "about 73.6", comes to 72.6 by my reading of the same points.
- Its diagnosis differs from the machinist's and from mine. Main cause: the sleeve cap was cut for an arm
  hanging down, and the figure holds the arm out, so about 8 cm of spare cap length pushed the shoulder seam
  inward and hitched the sides up. Second: the front was too narrow under the bust and rode up. My neck-opening
  note it called "right in part".
- Changes: sleeve cap 14.4 -> 12.0 and bicep 28.6 -> 32.9; side seam 1.0 toward the back at the underarm; bust
  dart 3.8 -> 4.3; front raised 0.5 above the dart; neck end of the shoulder 10.0 -> 10.5; longer bands.
  Waist, hem, back length, shoulder points and underarm height kept.
- It calls the new cap "a compromise between an arm held out and an arm hanging down" and offers 13.5 for arms
  down. For us the arms-out fit is the one that is draped, so this is a choice to put to the user.

### 2026-12-13: the sleeve goes back for the pose it is fitted in

- The user: the pattern must be cut for how it is applied to the model. The body's rest pose has the arms out,
  the drape is frozen in that pose, and a sleeve fits only one arm position exactly (a tall cap for arms down,
  a flat cap for arms out). How it looks arms-down in game is the skinning step's work, untested here.
- Sleeve-only request, approved by the user, sent to a fresh blind tailor: `tee-brief-3.md`. Body and armholes
  locked; only the changed pieces to come back, to keep the turn small.
- **Standing line for every sleeved piece from now on**, in the customer's voice: "I will be fitted in this,
  and will wear it, with my arms held out to the sides exactly as I was measured. Please cut the sleeve for
  that position. I don't mind how it sits with the arms down."

### 2026-12-13: the arms-out sleeve came back

- 18 minutes, cut off once at the output limit again even though only the sleeve was asked for.
- Sleeve: `docs/pattern-from-description/tee-sleeve-3.md`, drawn beside the two earlier sleeves in
  `tee-sleeve-3.png`. It is not a normal sleeve: a curved fan, 7.0 long over the top (was 14.0), underseams
  4.22, lower edge 30.9, band unchanged.
- My check: cap against armhole, front 23.43 / 23.42 and back 18.82 / 18.82; notch to underarm 9.29 and 7.87;
  underseams 4.22 and 4.23; lower edge 30.90; the outline does not cross itself. One soft claim: it says the
  lower edge meets the underseams square; through its listed points the corners are 103 and 108 degrees.
- It said its "calculation tools returned no output": it had none (the step log shows no tool call), so it
  worked by hand, as it also says.
- It kept the armhole as asked, and says what it would change: raise the underarm 1 cm to the armpit, and
  shorten the front armhole 1.5 to 2 cm, which would let the sleeve be a plainer shape. Not made.
- Its least certain figure is the underseam (3.5 to 5 possible).

### 2026-12-13: the corrected tee goes to a second blind machinist

- Job sheet approved by the user: `docs/pattern-from-description/tee-md-job-2.md`. The pattern goes as two
  sheets, both word for word from the tailors (the corrected pattern, then the arms-out sleeve that replaces
  piece C), so nothing is rewritten by us.
- First run with the folded workshop notes (version 2) and the bench kit: the test of whether the bench book
  saves time. Run 1 took 25 minutes and 137 tool calls, 41 of them reading documentation.
- Before starting: Marvelous Designer cleared with `utility_api.NewProject()` (run 1's project is kept in
  `reference/game/pattern-from-description/tee-run1/`), CPU set, a fresh workroom with only the figure and the
  kit, dialog watcher running.

### 2026-12-13: the second machinist made up the corrected tee (run 2)

- 17 minutes and 84 tool calls, against 25 minutes and 137 for run 1. Documentation look-ups fell from 41 to 6.
  The notes and the kit were used. Report: `docs/pattern-from-description/tee-md-report-2.md`; picture beside
  run 1: `tee-drape-2.png`.
- Cured (measured by the machinist, seen in the picture): the shoulder peaks are gone, the shoulder seam lies
  straight with its sleeve end at 16.9 from centre and height 152.5 (run 1: 14 and 154.4); hem 112.6 front and
  112.3 back (run 1: 114.6 and 113.4); underarm 140; sleeve band square on the arm where the tailor said.
- Still out, reported for the tailor and not corrected: the back stands 3.3 to 3.5 cm off at centre back
  (the tailor expected it to go); sides about 1 cm high; V point 143.8 against 142.4; neckband top at centre
  back 156.1 against 158.
- The cloth is still the program's default (300 g/m2, stiff): no setter for stretch was found. The machinist
  found where the numbers live (inside the fabric file) but had no calibration, so left them.
- Run 2's drape is coarser than run 1's (2,089 vertices against 9,632): nobody set the mesh fineness. Two small
  dots at the bust in the picture are the figure showing through that coarse mesh, not a fault of the pattern.
- Both machinists found the tailor's soft claims by measuring: the sleeve's "square" corners are 103 and 108
  degrees, the same figures as my own check.
- Bench notes came back with the report, unasked beyond the notes' last line: added to the bench book as run 2.

### 2026-12-13: the cloth test (done by us, not by a blind agent)

- Question: are run 2's remaining faults the stiff default cloth, or the pattern? Test: the same sewn sample,
  put on the program's own jersey fabric file (`V2_Cut_Sew_Knit_Jersey_1.zfab`) at 8 mm mesh fineness (12,001
  points against 2,089), settled 2,400 steps until 99 in 100 points moved under 0.05 mm. Nothing re-sewn or
  moved. Picture: `tee-drape-2-jersey.png`. Project and measuring script kept with run 2.
- Answer: the pattern. Every position is within 0.5 cm of the default-cloth drape:

  | Point | Tailor's target | Default cloth | Jersey |
  | --- | --- | --- | --- |
  | Hem, centre front | 112 | 112.6 | 112.5 |
  | Hem, centre back | 112 | 112.3 | 112.8 |
  | Hem, side | about 112.6 | 113.8 | 113.8 |
  | Waist notch | 123 | 123.9 | 124.0 |
  | Underarm | 140 | 139.9 | 140.2 |
  | Shoulder seam, sleeve end | 17.3 / 152 | 16.9 / 152.6 | 16.9 / 152.6 |
  | Shoulder seam, neck end | 10.5 / 154.3 | 10.0 / 154.9 | 10.0 / 154.9 |
  | V point | about 142.4 | 143.8 | 143.7 |
  | Neckband top, centre back | 158 | 156.1 | 155.6 |
  | Back stand-off at 134 to 136 | gone | 3.1 to 3.2 | 3.5 to 3.2 |

- Stretch in jersey: front 5.2% across, back 3.0%, sleeve bands 12.9%, neckband 6.4%. No point inside the figure.
- What jersey did change: it hangs softer (small flutes at the hem), and the dart ridges show more. The ridges
  are a fault of the making-up in the program (a sewn dart keeps its fold outside), in either cloth, and no
  call was found to cut the dart out. This is now the most visible flaw, and it is the bench's, not the tailor's.
- My own measuring script reproduced the machinist's default-cloth figures to 0.1 cm.
- Trap found: with a fabric file loaded, an export's texture coordinates are scaled (1 unit = 156.9 mm here),
  so the bench kit's `locate` snapped 20 to 60 cm wrong until rescaled. In the notes now.
- Workshop notes folded to version 3: run 2's bench notes and this cloth test (section 5A).

### 2026-12-13: the tee starts again as a plain T-shirt

- The user: a tee is a simple garment and should not have darts. The darts came from my wording, not from the
  tailor: "close-fitting" and "follow my figure rather than hang loose", on a body that narrows 33 cm from
  bust to waist, asks for a tailored bodice. A real fitted tee spans the hollow under the bust.
- **Lesson for every request: name the kind of garment by its construction as a customer would** ("an
  ordinary T-shirt, fitted but not tailored: no darts and no shaping seams"), and say what it should not do.
  Words about fit alone ("close", "follows my figure") are read literally.
- Fresh request, approved by the user and sent: `docs/pattern-from-description/tee-brief-4.md`. It asks for
  the armholes and sleeves to be cut together for arms held out, a level hem, and the heights where the
  tailor expects each point to sit. Nothing of the earlier patterns is in it.
- The dart ridge problem in Marvelous Designer is set aside with the darts, unsolved.

### 2026-12-13: the plain tee pattern came back

- 18 minutes, no cut-off. Pattern: `docs/pattern-from-description/tee-pattern-4.md`, drawn in `tee-pattern-4.png`.
- Five pieces and only a tee's seams. Front and back are the same width at every level and share one side
  seam; the bust's extra front length (4.1 cm) goes into a higher front neck point and shoulder tip instead of
  a dart. Sleeve: a very shallow cap, 4.5 high, 36 wide at the underarm, cut with the armhole for arms out.
  Bust 90.0 (-4.4%), waist 61.0, hem 77.6 at height 114.
- My check (`tools/draw_pattern_from_description_tee4.py`): all 13 stated lengths reproduce within 0.03 cm;
  girths by height within 1 cm of its table (118: 69.2 against a stated 68.3; 114: 77.0 on the seam line,
  77.6 round the hem curve). Notch to underarm: armhole 7.58 / cap 7.70 front, 7.54 / 7.70 back, in keeping
  with its stated cap ease.
- Its questions are a real customer's: the fabric must stretch 54% to pull a 61 cm waist over a 94 cm bust;
  hem height; V depth; faint ripples expected in the side seams between waist and underarm.

### 2026-12-13: the plain tee goes to a third blind machinist

- Job sheet approved by the user: `docs/pattern-from-description/tee-md-job-4.md`. One pattern sheet, workshop
  notes version 3 (jersey fabric file and 8 mm mesh from the start), the report to name the cloth and mesh used.
- Marvelous Designer cleared (the jersey test is saved with run 2), fresh workroom, dialog watcher running.

### 2026-12-13: the third machinist made up the plain tee (run 4) and stopped on a fault

- 15 minutes, 54 tool calls, no documentation look-ups at all (run 1: 137 calls and 41 look-ups). Jersey and
  an 8 mm mesh from the start. Report: `docs/pattern-from-description/tee-md-report-4.md`; picture beside the
  darted tee: `tee-drape-4.png`.
- It stopped as the workroom rule says: the body never settled. After 17,900 steps the hem was at 117.5 to
  118.2 against 114 drafted and still creeping up 0.4 to 0.5 mm per 1,000 steps; the V seam point at 146.2
  against 142.7. It held the neckband back (the notes say to add it after the body settles), so the sample
  has no neckband.
- Held: underarm 140, both ends of the shoulder seam within 0.6 cm, sleeve band edges within 0.4 cm, skims
  under the bust.
- The telling figure: the front is stretched 17 to 21% across at the bust and the back 1 to 4%. The tailor made
  front and back the same width, but the bust is all at the front.
- To the eye it reads as a T-shirt far more than the darted one did: clean front, no ridges. Faults seen: the
  hem is high, and a fold runs across the back at the waist.
- The notes' rule "hold the neckband until the body settles" cost a complete sample here. To revise: add it
  once the shoulders have settled.

### 2026-12-13: the plain tee's fitting goes back to the tailor

- Approved by the user and sent to a fresh blind tailor: `docs/pattern-from-description/tee-brief-5.md`. It
  asks for the cause in a few lines and only the changed pieces, restates "no darts and no shaping seams",
  tells the tailor the form reads 0.45 cm proud, and leaves my own guess at the cause out.

### 2026-12-13: the corrected plain tee came back

- 10 minutes, no cut-off: asking for the cause in a few lines and only the changed pieces kept a correction
  round inside one turn (the earlier correction took 33 minutes and was cut off once).
- Pattern: `docs/pattern-from-description/tee-pattern-5.md`, drawn over the first plain pattern in
  `tee-pattern-5.png`. Front and back only; sleeves and bands as in `tee-pattern-4.md`.
- The tailor's diagnosis: (1) the body below the waist was smaller than the form, and a stretched tube on a
  widening body is squeezed toward the narrow end, upward; (2) front and back were the same width but the bust
  puts 52% of the girth in front, so the front stretched across and shortened; (3) spare side-seam length
  gathered into the back fold once it rose.
- Its changes: grip moved above the waist, 3 to 4% ease below it, front wider and back narrower at the bust
  (the side seam leans back about 1 cm), front 0.6 longer, back 0.5 shorter, side seams cut to the side's
  length, hems curved on the flat.
- My check (`tools/draw_pattern_from_description_tee5.py`): the upper points are exactly the old ones moved
  0.6 up (front) and 0.5 down (back), so the armholes, shoulders and necklines still fit the sleeves and bands.
  Side seams 17.90 / 17.49 and 9.67 / 9.66 as stated; hems 19.95 / 19.97. Front share of the girth at height
  136: 52.8%. Soft: its girth table reads up to 1 cm larger than straight widths from its points (waist 60.8
  against a stated 61.7; hem 78.4 straight, 79.8 along the curve).

### 2026-12-13: the corrected plain tee goes to a fourth blind machinist (run 5)

- Job sheet approved by the user: `docs/pattern-from-description/tee-md-job-5.md`. Two pattern sheets (the
  second replaces the front and back).
- Workshop notes version 4, approved with it: the neckband goes on once the shoulders are steady (about 2,000
  steps, my figure), settling is capped at 6,000 steps (my figure) with the still-moving points reported, and
  run 4's bench notes are folded in.

### 2026-12-13: run 5, the corrected plain tee: complete and settled, still riding up

- 14 minutes, 56 tool calls. The version 4 notes worked: the neckband went on after 1,400 steps and the whole
  garment met the stop rule in 3,000. Report: `docs/pattern-from-description/tee-md-report-5.md`; picture
  beside run 4: `tee-drape-5.png`.
- Not cured. Hem 116.2 at centre front, 116.4 at centre back, 118.6 at the sides (target 114, level); waist
  notch 127.4 (123.0); V point 145.2 (142.7); the fold across the back at 124 to 130 is still there. The front
  is stretched 20 to 24% across the bust, the back 0 to 4%, where the tailor predicted about 3% each.
- This is the second pattern on which the ride-up was not cured. Stopped to report to the user.
- **A gap in what we send, found by measuring the figure afterwards.** The armpit is not at the body's
  mid-depth: at height 140 the body runs from 10.1 cm behind the plumb line to 15.4 in front, and the armpit
  is 5.5 behind. The tape girth of 94.1 divides at the armpit into 61.3 across the front and 32.8 across the
  back (138: 62.5 / 29.5; 136: 61.7 / 26.3). Both tailors, given only girth, width and depth, made the front
  about half (45 and 46.6). The armhole fixes the top of the side seam at the armpit, so the front has to
  cover 61 cm with 45. For every chest piece: send the bust girth divided at the armpit, front and back.
- **A bench doubt, the machinist's own.** A close-fitting garment does not drop while settling: the hem stayed
  where the arrangement put it (116.1) while the shoulders came down from 163 to 155.5. So part of the high
  hem may be placement, not pattern. Not tested.

### 2026-12-13: the plain tee requested afresh with the missing measurement

- Approved by the user and sent to a fresh blind tailor: `docs/pattern-from-description/tee-brief-6.md`. It is
  `tee-brief-4.md` plus the customer's experience of the earlier shirt (same-width front and back rode up) and
  the girth divided at the armpits at heights 140, 138 and 136.
- Added to "What to measure and send" for chest pieces: where the armpit sits front to back, and the bust
  girth divided there into front and back.

### 2026-12-13: the plain tee's third draft came back

- 35 minutes and cut off once, though it was a fresh draft: the divided bust made it a harder job.
- Pattern: `docs/pattern-from-description/tee-pattern-6.md`, drawn in `tee-pattern-6.png`.
- The tailor used the new measurement at once: side seams on the armpit line, front 56 wide at the underarm
  and back 31.2 (65 / 35). Front 3.1 longer than the back; 1.9 of the front side seam eased onto the back
  under the arm; no darts. Underarm at 141. Sleeve cap 8.0 with a 1 cm underarm seam.
- It also moved the hem up to height 118 (was 114) and loosened the waist to 64.2, on its own judgement.
- My check (`tools/draw_pattern_from_description_tee6.py`): all 16 stated lengths within 0.02 cm. Soft: its
  girths read about 1.5 to 2 cm above the straight widths from its points (bust 87.2 against a stated 89.1,
  waist 62.8 against 64.2, hem 69.0 against 70.4). The front armhole is 0.4 longer than its cap, where the
  sewing note says the cap is eased in.

### 2026-12-13: the third draft goes to a fifth blind machinist (run 6)

- Job sheet approved by the user: `docs/pattern-from-description/tee-md-job-6.md`, with workshop notes
  version 5: start the hem at or a little below its drafted height (the run 5 machinist's doubt about
  placement), and run 5's bench notes folded in.

### 2026-12-13: run 6, the third draft: better, hem still not right. Third failure on this fault: stopped

- 16 minutes, 71 tool calls. Complete garment; it hit the 6,000-step cap still creeping (hem and waist 0.4 mm
  up per 200 steps). Report: `docs/pattern-from-description/tee-md-report-6.md`; picture: `tee-drape-6.png`.
- Held: side seam on the armpit line (65.5 / 34.5 against the body's 65.1 / 34.9), underarm 141.3, V point
  146.8 and 142.9 (147 and 143.3), waist ease, sleeve bands, back neckband.
- Not held: hem 116.8 at centre front, 120.75 at the sides, 118.45 at centre back (118, level): the front's
  extra length was not taken up by the bust and hangs as a 3.9 cm dip, standing 38 mm off the stomach, while
  the sides rode up 2.7 from where they were placed. Front stretched 19% and back 8% at the bust. The eased
  front side seam ripples under the arm.
- The hem was placed at its drafted height this time (sides 118.06) and still rose, so placement is not the
  cause.
- Bench effects that make every close fit read tighter than drafted, found from this report: the figure's
  collision skin adds 2.8 cm of girth (3% at the bust), and this tailor's stated girths ran 2 to 3 cm above
  its own points (bust 86.1 flat against a stated 89.1). Together a drafted -5% became 15% of stretch.
- Three patterns have now failed to give a level hem that stays put on this close fit. Stopped, with options
  put to the user.

### 2026-12-13: bench test on the third draft (mine, on the user's word): what is the bench and what is the pattern

Done in Marvelous Designer on run 6's sewn tee, nothing re-sewn. `utility_api.GetAvatarProperties(0)` showed the
figure's settings: `SkinOffsetMM` 3.0, `StaticFriction` 0.8, `KineticFriction` 0.05. Pieces carry an "additional
thickness - collision" of 2.5 mm each (`pattern_api.SetAddlThicknessCollision`).

| Test | Hem, centre front | Sides | Centre back | Creep |
| --- | --- | --- | --- | --- |
| Run 6 as the machinist left it (6,000 steps) | 116.8 | 120.75 | 118.45 | 0.4 mm per 200 steps |
| Stand-off cut to 0.5 + 1.0 mm, simulated on from there (1,200 steps) | 116.7 | 120.8 | 118.3 | slowing |
| Same stand-off, re-arranged and re-draped from scratch (4,200 steps) | 116.4 | 120.6 | 118.2 | 0.3 to 0.5 mm per 400 |
| Then kinetic friction 0.05 to 0.6 (1,600 more steps) | 116.4 | 120.7 | 118.3 | 0.1 mm in 1,600: stopped |

- **The hem's shape is the pattern's.** It does not depend on the stand-off, and it appears in the first 400
  steps of a fresh drape: the sides jump from 118.1 (as placed) to 120.5 as the pieces close onto the body.
  Sides 2.7 high, centre front 1.6 low, centre back right. My reading (mine, not the tailor's): the side seam
  starts at the armpit, 5.5 cm behind the plumb line, and has to run forward and down to a waist that is
  wholly in front of that line, so it needs more length than the straight drop it was cut to.
- **The endless creep is the bench's.** The figure's kinetic friction of 0.05 lets a tight garment slide; at
  0.6 it stops. So "did not settle" in runs 4 and 6 was not a pattern fault.
- **The stand-off is not the cause of anything seen,** though cutting it makes girths read 0.8 cm large
  instead of 2.8.
- The re-drape script is kept with run 6 (`bench_redrape.py`): freeze the neckband, re-arrange the other pieces
  from their recorded arrangement, simulate, unfreeze at 1,400.

### 2026-12-13: the third draft's fitting goes back for a level hem

- Approved by the user and sent to a fresh blind tailor: `docs/pattern-from-description/tee-brief-7.md`.
- Workshop notes version 6 (not yet sent): set the figure's kinetic friction to 0.6 before simulating.

### 2026-12-13: the level-hem correction came back

- 29 minutes, cut off once, though only the changed pieces were asked for.
- Pattern: `docs/pattern-from-description/tee-pattern-7.md`, drawn over the third draft in `tee-pattern-7.png`.
- The tailor's diagnosis matches the bench test's reading: the side seam had to swing 9 to 10 cm forward from
  the armpit line to the waist and ran out of length. Its fix: move 2.6 per half of the waist and hem width
  from back to front so the seam runs nearly straight down, no ease in the side seam, 1.6 off the centre
  front, 0.3 on the centre back, 2.9 more across the front at the bust.
- My check (`tools/draw_pattern_from_description_tee7.py`): the armholes, shoulders and necklines are the third
  draft's, moved 1.6 down (front) and 0.3 up (back), so sleeves and bands still fit. Side seams 8.00 / 8.00,
  12.05 / 12.05, 5.44 / 5.36 as stated. Waist 62.8 from its points against a stated 63.4.

### 2026-12-13: the level-hem correction goes to a sixth blind machinist (run 7)

- Job sheet approved by the user: `docs/pattern-from-description/tee-md-job-7.md`. Two pattern sheets; workshop
  notes version 6 (the figure's kinetic friction set to 0.6; run 6's bench notes folded in).

### 2026-12-13: run 7, the level-hem correction: closer, not there

- 18 minutes, 75 tool calls. It fitted the tee twice, from two starting heights, and the two ended within
  0.5 cm of each other, which settles the placement doubt: placement is not the cause. Report:
  `docs/pattern-from-description/tee-md-report-7.md`; picture beside run 6: `tee-drape-7.png`.
- Hem: 117.7 centre front, 118.0 centre back, 119.6 to 119.7 at the sides (target 118). The sides were 2.7
  high in run 6 and are 1.9 high now. Side waist notch 124.3 (123; was 125.7). Underarm 141.3, V 146.5.
- Front 16.7% and back 6.2% stretched at the bust (19 and 8 before). The front hem still stands 3.3 cm off the
  stomach at the centre, hanging from the bust. Neck points and shoulder tips still 0.9 high.
- Creep: slower at friction 0.6 but not gone, about 0.7 mm per 800 steps below the bust. My bench test's
  "it stopped" was read over too few steps; corrected here.
- The hem fault has now been through four patterns (runs 4 to 7): sides high by about 4, 4.6, 2.7 and 1.9 cm.
  It is converging, at about 45 minutes a round.

### 2026-12-13: the draped tee made into a game item

- The user asked to see run 7's tee in game. One script does the step, with no reshaping of the garment:
  `tools/drape_to_item.py` (config `projects/pattern-tee/art/source/drape.json`), then
  `tools/texture_drape_item.py pattern-tee` for plain maps, then `python outfit.py build pattern-tee`.
- What the script does: reads the machinist's OBJ into the workbench frame, welds the seams (10,367 to 9,993
  vertices; 222 open-edge segments, so every seam closed), takes 3 mm of the fitting room's stand-off out (median
  gap to the skin 4.6 to 2.3 mm, never under 2.2), adds thickness outward (1.2 mm cloth, 2.0 mm bands, rolled
  lips), lays the pattern pieces out as the UVs at one scale, copies weights from the skin
  (`skinlib.fitted_top_weights`, the Y2K tee's settings) and exports. 41,312 triangles.
- Two things it had to solve: a piece sewn to itself (a band's ends, a sleeve's underarm) has two pattern places
  at one welded vertex, so UVs are kept per OBJ vertex; and the armhole seams fold tighter than the cloth is
  thick, so 271 vertices are eased (most 3.6 mm) and thinned there until nothing crosses.
- Offline poses (the game's idle, walk, run, sprint), against the Y2K tee, which passed in game: arm through
  sleeve 6.8 mm (Y2K 5.3); torso through panel at the armpit 3.6 mm, Y2K none. Not yet seen in game.
- A blind Blender agent was considered and set aside: this step is the game work, and it is mechanical, so it
  is a script.

### 2026-12-13: the tee seen in game; the user's conclusion on tight clothing

- The user wore Pattern Test Tee in game: "everything looks pretty good except for that ridge / bunching at the
  lower back. it just makes you feel like the character needs to pull the tee down in the back."
- The ridge is in the drape itself (it shows in `tee-item-clay.png`, back view, at the waist), not in the
  skinning: the cloth gathers where the back runs in to the waist under the stand of the upper back.
- **The user's conclusion: this route "is not going to work for tight fitting clothing."** Tight garments are to
  be made as a shell of the body area, with stress lines and creases painted by the image model. The
  tailor-and-machinist route is for clothing that hangs.
- Caution on record from 2026-12-11: painted relief read as "melted wax" on a skin-tight top and shorts in
  game. Painted creases on a tight piece are tested on one piece first.

### 2026-12-13: back to the skirt: the customer's answers go to a fresh tailor

- The first skirt pattern's questions answered as a customer, with no numbers: pleats stitched closed over the
  hip and released below, a curved band set lower on the hip bones (with an escape if the figure will not carry
  it), the hem where it is, stitched fold edges, no lining. `docs/pattern-from-description/skirt-brief-2.md`.

### 2026-12-13: the tailor gets a calculator, and medium effort (the user's decision)

- **From now on a blind tailor runs at `medium` effort with a calculator and nothing else** (the user,
  2026-12-13: "build a calculator tool for it and set to medium for future requests").
- The calculator: `tools/tailor_calculator.py`, a stdio MCP server with two tools, `calculate` (arithmetic, one
  expression a line, named results) and `path_length` (a line through points). It refuses anything else. The
  run adds `--mcp-config <json naming only it> --allowedTools "mcp__calculator" --effort medium` to the blind
  tailor's command; `--tools ""` stays.
- Why: with no tools every length was worked out in its reasoning; two corrections spent about 128,000 tokens
  thinking and were cut off before writing. My earlier advice against any tool was aimed at Python (the boot
  tailor's hour of 3D modelling) and did not consider a plain calculator.
- Probe: it named its two tools, used them (9 and 66.3), said it could read no files and run no commands, and
  knew nothing of who or what the work is for.
- Comparison under way: the skirt redraft message (`skirt-brief-2.md`) sent twice, at high effort with no tools
  and at medium with the calculator.

### 2026-12-13: the skirt redraft from the high-effort tailor (no tools)

- 43 minutes, cut off twice; its answer arrived in two parts (the run's final result holds only the last part:
  the full text is the stream's assistant text joined). `docs/pattern-from-description/skirt-pattern-2.md`, drawn
  in `skirt-pattern-2.png`.
- Design: a curved band at heights 116.5 to 114.0 (5 cm lower than the first draft, and "as low as it can sit
  properly": below 114 the front falls away under the tummy); 17 faces as before; pleats stitched closed for
  12 cm to a release at 102, free and pressed for 12 cm to the hem at 90; hem girth 117.9 (was 133).
- My check (`tools/draw_pattern_from_description_skirt2.py`, points read from the file's own tables): every fold
  matches the line it lies on and every hidden seam its partner within 0.01 cm; folded girths 101.8, 104.1 and
  117.9 as stated; band edges 73.1 / 77.9 / 72.7 / 77.0 through the listed points against 73.3 / 78.1 / 72.8 /
  77.1 stated for the smooth curves.

### 2026-12-13: the tailor's tape measure, and a client's file (the user's decision)

- **The tape:** `tools/tailor_tape.py`, a second stdio MCP server beside the calculator. It reads a figure file
  written by `tools/make_tailor_figure.py` (the body in cm, floor at 0, with the arms marked; nothing in it says
  where it comes from). Tools: `landmarks`, `girth`, `girths`, `over_body`, `shoulder_line`, `arm`. Girths can
  be divided in front of and behind any plumb line, which is the measurement the tee lacked for five fittings.
- Checked against the tables already sent: waist 61.4 at 123.0, hip 99.6 at 97.0, the girths from 124 down to
  88, front 34.3 / back 30.1 / side 27.2 over the body, and the shoulder line all agree. One difference: the
  bust girth at 140 divides 59.5 / 34.6 at the armpit line where I sent 61.3 / 32.8; the tape clips the tape
  line exactly at the plumb line, so I take its figure as the better one.
- Probe (medium effort, calculator and tape): it named its eight tools, measured the waist, the back length and
  the divided bust girth correctly, said it could read no files and run no commands, and asked "What are we
  making?". The run adds `--mcp-config <json naming both> --allowedTools "mcp__calculator,mcp__tape"`.
- **The client's file:** drafted in `docs/pattern-from-description/client-file.md`, for the user to approve
  before it goes with any request.
- Open: with a tape, a request could carry only the basic measurements and leave the rest to the tailor.

- The client's file approved by the user as drafted (2026-12-13). It goes after the request in every message to
  a blind tailor from now on, with the calculator and the tape, at medium effort.

### 2026-12-13: effort test on the skirt redraft: medium with a calculator against high with none

The same message (`skirt-brief-2.md`) to two blind tailors.

| | High, no tools | Medium, calculator |
| --- | --- | --- |
| Time | 43 min | 15.5 min |
| Cut off for length | twice | never |
| Calculator calls | none | 6 |
| Cost reported by the run | 6.44 | 2.78 |
| Folds, seams, girths against its own points | within 0.01 cm | within 0.01 cm |
| Band | curved, 116.5 to 114.0 | straight front and curved back, 112.0 to 109.5 |
| Stitched / free | 12 cm / 12 cm, release at 102 | 8.5 cm / 11 cm, release at 101 |
| Hem girth | 117.9 | 118.0 |

- Medium's pattern: `docs/pattern-from-description/skirt-pattern-3.md`. My check: all nine lines' stitched and
  free lengths within 0.01 cm of stated, girths 85.7 / 106.1 / 118.0, band arcs 40.46 and 39.92 against 40.47
  and 39.93, every band end point on its arc.
- The two disagree on one judgement: how low the band can sit. High: no lower than 114 at its lower edge, or
  it slides under the tummy. Medium: top edge at 112, because the tummy overhangs it by no more than 2 mm
  there. Medium's is nearer the picture (my reading: 112 to 114). Only a fitting settles it.
- Medium's pattern is also the simpler to make up: one table of x positions shared by every panel and one of y
  positions per line, against high's two tables of per-panel points with a bend at K.
- Reading: effort was not what made the patterns sound; the calculator removed the arithmetic that high effort
  was spending its output on. One trial, one garment.

### 2026-12-13: the skirt goes to a machinist (run 8)

- The user chose the medium tailor's pattern (`skirt-pattern-3.md`) and approved the job sheet and workshop
  notes version 7. `docs/pattern-from-description/skirt-md-job-1.md`.
- Marvelous Designer has no call that presses a fold or sets a fold angle (searched `pattern_api`, `utility_api`,
  `fabric_api`). The job allows each fold to be made as a seam between separate pieces, and the lapped edges
  above the release to be sewn edge to line. Untested: the main risk of the run.
- Machinist effort: kept at high for this job on the user's word (a new problem to solve); medium to be tried
  on a routine make-up.

### 2026-12-13: run 8, the skirt: every piece and seam right, the pleats opened flat

- 26 minutes, 59 tool calls. 54 pieces and 88 seams built and checked against the pattern within 0.03 cm; it
  took all four liberties. `docs/pattern-from-description/skirt-md-report-1.md`, `skirt-drape-1.png`; project
  and drape in `reference/game/pattern-from-description/skirt-run8/`.
- **Fault it stopped on:** all 18 fold lines opened (141 to 177 degrees at the fold). The skirt stands out as a
  wide stiff flare, the front panels flipped up, girth 171 cm at the release against 106 drafted. Its cause:
  every seam made by `AddSeamlinePairGroup` carries a fold setting of 180 degrees at strength 5, with no
  setter. The pleats were folded correctly at 25 steps and opened as the seams closed.
- What held: the upper skirt's air at the sides, back and front (within about 0.4 cm of the tailor's figures).
  The band sat 0.4 to 0.5 low at the sides and back, 2.9 low at the front.
- The leather file is 0.5 mm and 300 g/m2 by its own information, not the 1 mm asked for.
- **My follow-up:** `pattern_api.ExportPatternJSON` writes each seam's `FoldData` (`iAngle`, `iStrength`), so a
  fold might be set by editing that file and reading it back with `ImportPatternJSON`. I tried it on the open
  scene (outer folds 360, inner folds 0, strength 60). The import never returned: the program stopped
  answering and the call timed out after 10 minutes, with no dialog caught by the watcher. Unproven either way.

### 2026-12-13: bench test: a fold can be set through the pattern file (my test, on the user's word)

- On an empty project: two 100 x 200 mm pieces sewn along one edge, `ExportPatternJSON`, the seam's
  `FoldData` edited, `NewProject`, `ImportPatternJSON`. The import returned at once and the setting read back
  as written. The earlier hang was the same import on a scene with 54 pieces and the figure loaded.
- Simulated with gravity off (`utility_api.SetSimulationGravity(0.0)`), 4 runs of 40 steps, angle between the
  two pieces: seam at 180 / strength 100 stayed flat (0.5, 0.5, 0.5, 0.5 degrees); at 0 / 100 it folded (0.5,
  49, 71, 86); at 360 / 100 the same amount (my measure has no sign, so which way each folds is not yet read).
- With gravity on and no figure the pieces fell to the floor and the fold (strength 60) flattened from 41 to 31
  degrees: a fold has to be judged hanging or with gravity off.
- So pleats are possible without hands: build and sew, export the pattern file, set the fold seams, read it
  back into an empty project, then bring in the figure, cloth and arrangement. Not yet done on a garment;
  what the import keeps (fabric, mesh fineness, arrangement) is not yet checked.

- Second skirt job sent (run 9), approved by the user: workshop notes version 8 (the fold method through the
  pattern file, run 8's bench notes), run 8's saved pattern file offered as a starting file, high effort.
  `docs/pattern-from-description/skirt-md-job-2.md`.

### 2026-12-13: run 9, the skirt again: the program hung on the pattern-file import, on an empty project

- 30 minutes, 26 tool calls, nothing on the figure. `docs/pattern-from-description/skirt-md-report-2.md`.
- The machinist built a 5-piece test pleat, wrote its fold seams into the pattern file, called `NewProject`
  (empty scene confirmed), then `ImportPatternJSON`: it never returned. So "only into an empty project" in
  notes version 8 is wrong. The import has now worked once (my two rectangles) and hung twice (the 54-piece
  skirt on a loaded scene; this 5-piece test on an empty one).
- It also checked run 8's file against the pattern: faces, underlays and D exact; every return cut as a mirror
  image (run 8 said so, as a decision); A1's lap and A2's underlap left off.
- Second failed attempt at holding a pleat in the simulation (fold as a plain seam; fold set through the
  pattern file).

### 2026-12-14: the user's conclusions after the skirt runs

- **Reuse first.** "in practice a huge amount of work is burned when possibly just trying to re-use existing things
  from the parts catalog might be wiser". Order: our released outfits and the parts catalogue first; the blind
  tailor and machinist only for a hanging piece with no match; a body shell for tight pieces. The tailor's
  pattern can still serve as a design sheet when altering a borrowed garment.
- **Pleats only have to look like pleats.** "You don't need to actual craft real pleat-like behavior. As long as
  it looked like pleats is all that matters." Simulating each fold (cut panels, fold seams, the pattern-file
  import) was overkill. Build the pleated look as shape and texture: folds modelled as geometry or drawn into
  the surface on a simple skirt, as our earlier pleated skirts were. The curved-edge import test is dropped.

### 2026-12-16: the Dojo dress goes to a blind tailor

- Why: our own route (a shell of the body flattened in Blender, draped in MD) left a roll under the mock wrap's V
  through four drafts (a4 to a7; handbook 2026-12-16). The user asked to try the blind tailor on the whole dress.
- Brief `pattern-from-description/dojo-dress-brief.md`, approved and sent as written ("send the brief"), with the
  client's file unchanged. Costume cutter role, medium effort, calculator and tape. The roll was not mentioned, so
  the test shows whether a drafted pattern avoids it unprompted.
- The first run under `process-flow.md` with no reuse; stages 1 and 2 passed on the user's word.

## What worked

- A generalised description plus a measurement table was enough for a complete, recognisable western boot
  pattern: sensible pieces, a real assembly order, ease reasoned level by level (2026-12-13, boots).
- Asking for named edges and point lists made the pattern checkable by us: every stated length could be
  recomputed.
- The tailor reasoned from the heel-and-instep girth (the heel has to pass down the shaft) to set the shaft's
  width. Nobody told it to.

- The blind, no-tools tailor was better than the tooled one: 20 minutes against 60, and a pattern with no
  arithmetic faults (skirt, 2026-12-13). Drafting by geometry (a cone from one apex) made its numbers exact.
- The customer's voice and no item numbers still gave a complete pattern, and the tailor raised the right
  questions back (flare, curved band, hem length) instead of guessing silently.

- Three blind drafts in a row with exact arithmetic and no tools (skirt 20 min, tee 13.5 min): the method is
  repeatable for flat-pattern garments.

- The whole chain ran blind end to end: words and measurements to a tailor, the tailor's pattern to a
  machinist, a draped garment on the body 40 minutes of machine time later, with nobody shaping cloth on the
  model. The machinist reported faults instead of fixing them.
- No bunching at the armpit, where our own dartless, deep-armhole tee bunched: evidence for the tailor's bust
  dart and high underarm (one drape, default cloth).

- The bench book paid for itself on its first use: run 2 took a third less time and 39% fewer steps than run 1
  on a harder pattern, and came back with corrections to the notes.
- A correction loop works: fitting report to tailor, corrected pattern to machinist, and the measured faults
  shrank (shoulder seam end from 3.5 cm out of place to 0.4; front hem from 2.6 cm high to 0.6).

- By its third run the machinist needed no documentation: 54 steps and 15 minutes for a full make-up.
- Naming the garment by its construction worked: the plain tee came back with a tee's seams and reads as one.

- Asking a correction round for the cause in a few lines and only the changed pieces: 10 minutes, no cut-off.
- Workshop notes version 4: a complete garment, neckband on, settled in 3,000 steps.

- Sending the bust divided at the armpit: the tailor put the side seam on the armpit line and it sat there.

## What did not work

- **Close-fitting garments** (the tee, seven fittings): the fit converges slowly, and the drape keeps a ridge
  at the lower back that reads in game as a tee needing to be pulled down. The user, 2026-12-13: not the route
  for tight clothing; use a shell of the body and painted creases.

- A close, negative-ease tee on this figure has not held a level hem in three patterns (runs 4 to 6).

- Darts inside a piece, made up in Marvelous Designer through its scripting: the fold stands outward as a
  ridge. Two machinists and our own look found no call to cut the dart out. Unsolved.

- A correction round overloads one turn of a tailor without tools: it was cut off once before writing. If it
  recurs, split it: the diagnosis first, the redraft second.

- Time: an hour for one item. The brief's demand for coordinates pushed the tailor into building a 3D model
  and flattening it, which is our build stage done in miniature, not drafting.
- Its self-check cannot be trusted on its own: the vamp's seam lengths were inflated by noise in its
  flattening. Recompute lengths from the listed points ourselves.
- A subagent started in the repository is not blind: it inherits the project instructions.
- My reading of the agent's empty transcript as a stall was wrong; the user could see it working.

- Vague placement has a price: "a little below the natural waist" put the band 7 to 8 cm higher than the
  image, and the whole silhouette followed. Words can carry placement without numbers ("on the hip bones, well
  below the waist"); ours did not.

- The measurement set decides the pattern's weak points. Where we gave an estimate or nothing (neck point,
  armhole), the tailor had to assume, and said so. Send the shoulder-line profile and a neck point next time.

## Open questions

- What form should the recorded pattern take (panel outlines as coordinates in cm, a sewing order, seam
  allowances)? To settle when the first item is chosen, so the tailor's brief can ask for it.
- What happens to the pattern afterwards (Marvelous Designer, FashionCraft, Blender)? Not decided.

### 2026-12-17: the Crosswind bodysuit brief sent to the blind tailor

- Item: the suit top, after the user replaced the waist-window leotard with
  `projects/crosswind/reference/source/suit-top-bodysuit-turnaround.png` (a sleeveless high-necked bodysuit, tall
  stand collar, cut-in bound armholes, high-cut legs, colour blocks). One stretch leather-look cloth, every colour
  and texture painted (the user: "go with whatever will be easiest for the tailor").
- The question this run tests (the user): will the tailor construct the armholes, the neck and the other openings
  properly, and does its pattern help a body-shell build in Blender (no machinist: tight garments don't drape well
  in MD)?
- First brief with the display-figure paragraph. Costume cutter role, medium effort, calculator and tape, the
  client's file after the message. Brief: `pattern-from-description/crosswind-leotard-brief.md`. Sent on the user's
  word ("okay, send it").
- Pattern 1 back after 58 minutes (12:18 to 13:16; 124+ tool calls, mostly the tape), recorded word for word in
  `pattern-from-description/crosswind-bodysuit-pattern-1.md`. Six pieces: front and back on the fold, front and back
  armhole bands, collar stand, collar top edge band. One armhole dart a side (it overrode the client's file's "no
  darts on knits", with its reason: about 40 degrees of bust shaping). Openings constructed as a cutter would: the
  neckline leaves CF and CB square, front and back meet at 100 + 80 = 180 degrees at the neck point, the armhole edge
  meets the shoulder seam square on both pieces, strap 4 cm. Every seam walked against its partner.
- It found the figure has no neck above the neck base (the tape's figure is the body mesh alone, which ends at the
  neck), so it set the collar free-standing. Measured for the answer: the neck on the HUM_F heads B to D is girth
  29.5 to 32.2 and width 9.5 to 11 between heights 158 and 160; the jaw comes forward at about 161; the back of the
  neck runs on past 166. The body's neck-base ring welded is 36.8 on the skin (its estimate: 39.3 at the cloth).
- Answers 1 (`crosswind-bodysuit-answers-1.md`) sent by RESUMING the tailor's session (the user, 2026-12-17:
  "resume the session and send the answers"): the same command and flags plus `--resume <session id>` and
  `--output-format json` (which reports the id), from the same empty folder, so it keeps the brief, its tape and
  calculator results and its pattern. The user then made it the rule: resume
  for every round on the same garment piece (see "Resume the tailor's session" above).
- Pattern 2 (the resumed reply) back in 18 minutes, 22 turns, USD 14.59 by the run's own report, recorded in
  `crosswind-bodysuit-pattern-2.md`. Redrafted the collar against the neck (8.0 at CB, 8.7 at the sides, 7.1 at CF,
  top 160.0 at CF), moved the neckline onto the true neck base (158.0 CB, 156.8 side, 153.0 CF, 39.6 round), found
  its own error (the old collar foot 37.6 was 2 cm short of the base) and moved 6 degrees of the dart into the neck.
  Neck point front 90 + back 90 degrees. The resumed session kept its earlier measurements: no re-measuring.
- Answers 2 (`crosswind-bodysuit-answers-2.md`) sent by resuming the session, on the user's word. The user chose to
  settle the collar, neck and jaw questions from Larian's own close high collars in the parts catalogue (Nightsong,
  Soul Rejuvenation top, Drow Leather, Padded V3): their top line rises from about 157.7 at CF to 161.5 at CB, 0.5 to
  1 cm off the neck. Pattern 2's collar (160.0 to 166.0) was 2.3 too tall at CF and 4.5 at CB. Lesson [mine]: the
  tailor sizes a collar to the neck as a person's; in game the head turns and nods, and Larian's heights are the
  limit.
- Pattern 3 (resumed) back in 3.5 minutes, 9 turns (the run reports USD 15.81, against 14.59 last round, so the
  figure looks cumulative for the session), recorded in `crosswind-bodysuit-pattern-3.md`. Collar only: top edge on
  the given heights (157.7 CF to 161.5 CB), 0.71 to 0.84 off the neck; stand 2.5 tall at CB, 3.8 at CF, plus the 1.0
  edge band flared 15 degrees; foot and neckline unchanged, so no body piece changed. Zip 13.7 (146 to 157.7).

Built (2026-12-17). Laying the pattern's lines on the figure by flattening failed three times, so the user chose to
cut the openings as shapes placed by the tailor's numbers. The tailor's numbers that survived into the build: the
leg line (side 116, front and back widths), the collar's heights (after answers 2, Larian's), the armhole's place
(a plane through his edge, up to 9 mm off it). What the figure refused: the neckline (HUM_F's body mesh ends 1-2 cm
under his line) and the armhole's depth (1.9 cm lower). Lesson [mine]: a tailor's lines reach a shell build as
numbers for shapes, not as curves to lay on the skin; ask the tailor for the shapes' numbers (centre, radii, plane)
directly next time.


### 2026-12-17: the Crosswind jacket brief sent to a fresh blind tailor

- Why: the jacket cut from Larian's flattened coat would not hang over Body Type 1's bust in MD (drapes e to r; the
  front pivots on the bust point). The sewing sources name the cure as a full bust adjustment. The user: "redraft the
  front with the blind tailor"; reading approved (`crosswind-jacket-reading.md`): the whole jacket body, so front,
  back and sleeves balance; collar, cuffs and hem band drafted for size, built by us as stiff bands.
- Brief `crosswind-jacket-brief.md`, sent on the user's word ("yes, send it"). Tailor role (ordinary jacket), medium
  effort, calculator and tape, the client's file after the message, a fresh session (new garment piece). Kit
  `%TEMP%/tailor-kit-cwj` (same figure as the bodysuit), room `%TEMP%/tailor-room-cwj`. The display-figure paragraph
  changed in one phrase (worn over the bodysuit); the arm measured with the tailor's tape and sent as a table.
- Pattern 1 back in 16 minutes, 45 turns, USD 3.23 (session `28d26b15-b427-4e6b-9567-5c22b3c1cbfc`), recorded word for
  word in `crosswind-jacket-pattern-1.md`. 11 shapes: front strip, side-front (curved princess through the bust
  point: the full-bust shaping), underarm panel, back, front and back yokes, sleeve, cuff, collar, hem band. My walk
  of its seams: every pair within 0.05 cm of its partner and of the tailor's own figures. It fits the jacket close
  (hem 0.45 to 0.55 off; sleeve 31 to 35 round on a 22 to 28 arm), the front edges 2.5 off centre at the bust and 4.0
  at the hem, the hem at 123.
- Answers 1 (`crosswind-jacket-answers-1.md`) sent by resuming the session, on the user's word ("yes keep the same
  session"): a wider opening (front edge over the bust point, 10 to 12 off centre at the hem), a leather jacket's
  ease, fuller sleeves, a collar taller than the suit collar and 1 to 1.5 clear of it, the suit collar's heights as
  built, armhole 39.8 kept.
- Pattern 2 (resumed) back in 8.4 minutes, 8 turns (session total USD 5.13), recorded in `crosswind-jacket-pattern-2.md`.
  All five changes made; the princess seam moved out to the outer bust (now "front seam", 9.5 to 14.2 off centre),
  because the front edge now runs over the bust point. Front edge 7.0 off centre at the bust, 11.0 at the hem; ease
  6 / 7 / 5 at bust / under-bust / waist (stand-off 1.3 to 1.6); sleeve 41 to 42 round, 4.0 long for folds, 46 per
  cent gathered into the cuff; collar 1.25 clear of the suit collar, top 163.0 at CB, 161.3 at the sides, 156.8 at
  the front corners. My walk: every seam pair within 0.05; the front neckline measures 13.73 through its points
  against 13.6 stated (collar foot 0.14 short per half, to ease or true at the build).
- Build sheet v1 approved by the user ("I approve", every open point as proposed): `crosswind-jacket-build-sheet.md`.
  Job sheet 1 (`crosswind-jacket-md-job-1.md`) sent to a fresh blind machinist on the user's word ("okay, send it"):
  high effort, MD tools only, workshop notes v8, workroom `%TEMP%/md-room-cwj` (fitting figure = the jacket drapes'
  avatar with the membrane bodysuit and suit collar, raised 0.68 so the floor is at 0); kit `%TEMP%/md-kit-cwj`;
  fresh dialog watcher logging to `reference/game/crosswind/md-dialogs-machinist`.
- Machinist report 1 back after 32 minutes, 150 turns, USD 13.03 (session `0481db11-ac80-4cb6-b18e-1875522f0cc4`),
  recorded word for word in `crosswind-jacket-md-report-1.md`; drape copied to
  `reference/game/crosswind/md-jacket/drape-mach1-600.obj` (mm, workbench heights) and `machinist-1.zprj`; render
  `projects/crosswind-clothes/review/tailor-jacket/machinist-1.png`. It kept the workroom rule and reported, did not
  fix. Faults: the fronts never meet at the throat (front neck points 23.7 apart at 159.8, already 10 apart before
  the collar; the collar pulls them up and open); back yokes stretched about 25 per cent (across-back drafted 27,
  spans about 35); armpit point 4 low; collar front corners at 163.6 against 156.8; cuffs did not gather (an unequal
  seam in one cloth stretches the short side 35 to 40 per cent instead) and slid to 31 to 43 down the arm; hem lies
  on the body; not settled at 6,000 (cuff jitter). Bench notes: no arrangement points on a figure cut above the
  knees (it made a helper with cylinder legs); bending raised by editing the .zfab; no API for thickness.
- Answers 2, the fitting report (`crosswind-jacket-answers-2.md`), sent by resuming the session on the user's word ("send it"); one small hook and eye at the throat allowed if the cut cannot hold the fronts. The user, same day: will change a simple MD window setting the API lacks, if the machinist names it.
- Pattern 3 (resumed) back in 6.5 minutes, 7 turns (session total USD 6.70), recorded in `crosswind-jacket-pattern-3.md`.
  Cause found by the tailor: its back armhole sat at 13.5 from CB where the arm needs 17.5; width moved from the
  underarm panel to the back (+4.5 at the yoke tapering to 0 at 132), back yokes 18.0, shoulder point 1.5 forward;
  armhole 37.8 (it overrode "keep 39.8": the extra length let the underarm sag); hook and eye at the throat closes
  the collar's ring; sleeve fullness in 6 pleats of 2.13 (40.0 to 27.2), cuff a cone 27.2 / 24.3 so it cannot slide.
  Front strip, side-front and hem band unchanged. My walk: every seam pair within 0.07; cuff arcs on their radii.
- Build sheet v2 approved ("okay") and job sheet 2 (`crosswind-jacket-md-job-2.md`) sent to a fresh machinist ("okay MD re-started"): pattern 3, figure with legs (`%TEMP%/md-room-cwj2`), stretch raised about 5x, program-settings paragraph, pleats, throat tack.
- Machinist report 2 (session `4226f0b4-af92-4b2a-856e-5dbe31ebde3d`, 14 minutes, USD 4.41), recorded in
  `crosswind-jacket-md-report-2.md`: pattern built and sewn (18 pieces, 73 seams, every length within 0.07 of its
  own calculation, 1.2 at most across a seam from spline curves), then STOPPED before arranging, asking for the
  stiffness to be set in the window (about 11 fields a fabric: too fiddly to hand on). Its readout of the .zfab shows
  the fabric's values in an earlier block (fSuK 64,835, fBuK_v2 23,702 ...). My check: run 1's "bend3x" file changed
  only the later blocks (900,000 and 2,827,434), not those, so run 1's firm leather was plain V2_Leather_Full_Grain;
  its collar stood anyway. Run 1's 20 to 30 per cent "stretch under its own weight" sat where the narrow back and the
  sliding cuffs pulled; my own drape n in the same file settled at about 0 per cent. So the stiffness edit is probably
  not needed.
- Answer to report 2 sent by resuming the machinist (user: "yes"): plain V2_Leather_Full_Grain for both leathers, no stiffness edit (build sheet v2 open point 9 withdrawn).
- Machinist run 2 finished (resumed, 30 minutes, 78 turns, session total USD 12.95), recorded in
  `crosswind-jacket-md-report-2b.md`; drape `reference/game/crosswind/md-jacket/drape-mach2-600.obj`,
  `machinist-2.zprj`; render `projects/crosswind-clothes/review/tailor-jacket/machinist-2.png`. Pattern 3 holds as a
  jacket: fronts tacked at 153.2, back neck 157.2 (1.7 air), back yokes stretched 6 per cent (was 25), armpit 139.5,
  front edge 10.2 / 8.0 / 9.1 off centre at bust / under-bust / hem, hem 123 at the back and sides but lying on the
  body (0 air), cuffs 31.4 to 37.0 down the arm. Faults: the collar is low and lopsided, pinched on the suit collar on
  the right, front corners turned in and together; front yoke stretched up to 60 per cent at the tack corner; pleats
  open flat (no fold method without ImportPatternJSON); not settled at 6,000 (31 per cent of the cloth still moving,
  the collar most).
