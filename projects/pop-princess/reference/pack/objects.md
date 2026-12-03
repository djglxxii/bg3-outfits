# Pop Princess Outfit: object inventory (2026-12-02)

Read from the source image (`../source/outfit.png`, 720 × 1280, front three-quarter, standing, one knee forward).
Each row is one thing to construct, the object it is, and how much of it the source shows. "Left" and "right" are the
wearer's.

Agreed with the user, 2026-12-02:
- The name is "Pop Princess Outfit". Camp clothing. Two items, no extras: the top, the skirt and the briefs as one camp
  body item (`pop-princess-clothes`), and the high-tops with the leg warmers as camp shoes (`pop-princess-shoes`). No
  high-tops-alone item and no earrings.
- Under the skirt: built-in white briefs on the skirt's dye channel; the player's underwear panties are masked.
- The top: take clues from the Y2K Street Outfit's crop tee, but it rides higher, showing some of the underside of the
  breast and no nipple (the user: "ours will need to ride higher to show some underside of the breast (no nipple)").
- The Aerobics Instructor high-tops were a "boxy, boot-like shape" (the user). Build these slim, with the newer boot
  method, not the Aerobics generator.
- The leg warmers go lower than the Aerobics ones and over the top of the high-tops, and are "more baggy": "take clues
  from the bottom area of the Y2K Street Outfit jeans -- the baggy area of the jeans was very well done" (the user).
  That hem is a cloth drop onto the shoes (`tools/drop_y2k_jeans.py`; skill `references/trousers.md` §5).

Still [mine], not confirmed: the rows below as a list; the tier count; the dye channels; the masks; the badge's place;
the item names (the shoes project is provisionally "Pop Princess High-Tops"); Body Type 1 first.

The top hangs from the shoulders and the bust and is taut across the cleavage. The skirt hangs from its waistband on the
hips and stands well off the thighs. The warmers are a stretch rib held up by the calf's taper and slouch onto the shoe.

## Item 1: the top, skirt and briefs (camp clothes, `pop-princess-clothes`)

| # | Thing | The object | Evidence |
|---|---|---|---|
| 1 | Crop tee | one fitted jersey tube from the shoulders, taut across the cleavage, cut by a plane below the nipples and above the crease under the breast; the hem hugs the lower slope of the breast | seen (front); back invented |
| 2 | Neckline | a scoop neck, wide and moderately low, with a narrow self binding | seen |
| 3 | Cap sleeves | a short set-in tube on each arm, cut flat at about a third of the upper arm, with a turned hem | seen |
| 4 | Hem binding | a narrow turned band on the crop hem; the inside shows from below between the breasts, so it needs an inner face or a two-sided shader | seen; inside inferred |
| 5 | Waistband | a shirred elastic band 3-4 cm wide, low on the hips below the navel; the puckers painted | seen |
| 6 | Yoke | a short gathered panel under the waistband, to the first tier's seam | seen |
| 7 | Ruffle tiers | three tiers, each a double ruffle (a shorter layer over a longer one), gathered onto a seam with a small heading frill; every edge a narrow rolled hem; chiffon, white | seen; the count is my reading (5-6 edges show at the side) |
| 8 | Net underlayer | a tulle edge showing below the last tier; real holes in BM alpha on the alpha-test shader | seen |
| 9 | Briefs | a white thong bikini brief modelled on the game's own: the elves' underwear (`HUM_F_CLT_Elves_Underwear_A`, its lower half), on the skirt's channel | not in the source; the user's choice and example |
| 10 | Maker's badge | moved to the shoes (row 15) | not in the source |

The chiffon's sheerness is painted: the shader cuts holes, it doesn't blend.

## Item 2: the high-tops and leg warmers (camp shoes, `pop-princess-shoes`)

| # | Thing | The object | Evidence |
|---|---|---|---|
| 11 | Leg warmers | one long chunky rib tube, longer than the leg it covers, pushed down onto the shoe so the extra length stacks into 3-4 loose irregular folds; the top 40% smooth just under the knee; the bottom flares over the shoe's top, lower behind than in front | seen (front three-quarter) |
| 12 | High-tops | a slim white high-top on a thin vulcanised sole: low rounded toe, foxing band with a thin groove, cross-hatched toe bumper | front and outer side seen; heel and collar hidden by the warmers |
| 13 | Lacing | 7-8 metal-rimmed eyelets a side, white laces with loose ends | seen |
| 14 | Collar and tongue | inside the warmers; built plainly | hidden |
| 15 | Maker's badge | faint, on the side of the shoe (the user's idea; details at stage 6) | not in the source |

## The skirt's fit (the user, 2026-12-02, after rough test 1.0.0.1)

In game the painted bell was "too puffed out from the body. there's a noticeable gap in the waistband area with the
skin. I feel like this should fall naturally from the waistline down onto the upper legs but the skirt itself is of a
thicker material." Then a photo of a snug low-rise pleated mini (`../source/skirt-fit.png`): "This might be a better
representation of what I'm going for." This in-game read outranks the approved views' bell (painted about 10 cm off the
hips at their widest). Read from the photo [rough, a low camera]: the waistband snug and low on the hips, below the
navel; the skirt follows the hips to their widest, then opens a little (an A-line of thick pressed cloth); at the hem
the sides stand 2-3 cm off the thigh.

Then (the user, 2026-12-02): "the more I think of it I think what we're going for is a very short skirt with has pleats".
So rows 6-8 (gathered yoke, chiffon ruffle tiers, net underlayer) give way to a pleated skirt: knife pleats all turned
one way, pressed, starting at the waistband and opening toward the hem, in a thick cloth [read from the photo]. No
Larian mesh or local mod has a pleated skirt to start from (Models listing, the mod study) [searched].

The user's answers (2026-12-02): white, plain (the skirt's own dye, as the approved views); the hem 8 cm below the crotch
(z 0.88, about 27 cm from the waistband's top); no example mod, "build from the photo". Mine until seen in game: about
32 knife pleats round the hem, all turned one way, about 1.2 cm deep at the hem and closed toward the waistband.

## The briefs (the user, 2026-12-02)

"for the briefs I am thinking model it after the Vanilla `Underwear`. They are thong bikini briefs that I suspect will be
hidden by our dress". The game's default human underwear (`HUM_F_CLT_Humans_Underwear_A`) is a high-waisted full brief;
the thong bikini is the elves' (`HUM_F_CLT_Elves_Underwear_A`, rendered on the workbench body 2026-12-02), so that is
the example. Its cloth is 1.047 high in the front middle and its string rides up to 1.11-1.13 at the hips
[measured earlier, `.claude/skills/bg3-outfit-blender/references/close-fitting.md` §3]: under the skirt's waistband
(about 1.155). Whether the skirt hides it in motion is checked in the block-out (the seat below the hem in the run,
the sprint and the sneak). If the build starts from Larian's mesh, the GLB holding it stays out of Git and a script
rebuilds it, as for Hello Owlie's combined item.

## The four views approved (2026-12-02)

The user: "that looks absolutely perfect" (front, back A with the warmers draped behind, both sides;
`../four-views-sheet.png`). The pack's views are `pack/front.png`, `back.png`, `left.png`, `right.png`.

Maker's badge (the user, 2026-12-02): "place it on the side of the shoe (faint badge, nothing obvious) ... we'll
discuss it when we get to that point". It replaces my waistband label: leave texels for it on the shoe's outer quarter,
below where the warmer drapes (the warmer's front edge is at 11-14 cm, the back at 4-5).

## Back picked, warmers draped behind, side views (2026-12-02)

The user, on the backs: "Both are similar, if possible though i would liek the leg warmers in the rear to drape more
over the back of the shoe." So A (level hem; my pick, they read alike), and the warmers' back edge is lowered: one
repaint of back A's legs against a mark at 5 cm [mine: just above the sole] (`prompts/back-warmers.txt`), back edge
now 3.3 cm, only the sole showing behind; composited below z 75 into back A (`pack/back.png`).

Side views (`prompts/left.txt`, `right.txt`; inputs: the side body without arms, front, back, source; marks
`marks-left.json`, `marks-right.json`). The side bodies leave the arms out (`tools/refpack_body_views.py --no-arms=1`,
new: the arms' vertices dropped, the body's region seams welded on the copy, the shoulder openings capped; the head
pasted from the earlier side render above z 156.8), so nothing hides the hip. The model painted the shoulder as a
capped armhole, not a sleeve; the cap sleeves come from the front and back. $0.80 of $10 spent.
Read off the sides [measured, `side.py` in the session scratchpad], her left / her right:
- Top hem: 132.5 / 133.1 under the bust at the front, 131.0 / 131.8 at the back.
- Skirt depth: 37.9 / 37.3 cm at z 105, 48.7 / 46.5 at 95, 53.7 / 54.1 at 90 (the Sock Hop skirt 41.8 at 95, 48.0 at
  90); it stands 17-20 cm off the front at z 90 and 15-19 off the back; hem level at about 84.
- Warmers: top 55.3 / 55.6 (the model's again; the build takes about 52 from the source); bottom edge 11.0 / 14.4 at the
  front, 5.3 / 4.0 at the back; up to 19.8 / 17.9 cm deep.

## Back options (2026-12-02; A taken)

`prompts/back-a.txt` (hem level all round) and `back-b.txt` (hem dips about 6 cm at the centre back), both on the back
body view with the approved front, the source and marks (`marks-back.json`: top hem 135, waistband top 115, front
skirt hem 86, warmer top 52). Sheet: `../back-options-sheet.png`. $0.44 of $10 spent. Drift within 2-5 mm.
- A: top hem 132.4 (2.5 cm under the front's), waistband 115.6-116.4, skirt hem 84.0 (level with the front's 84.7),
  warmer top 56.0, back edge 10.1.
- B: top hem 133.3, waistband 116.6-117.3, skirt hem 81.6 at the centre back (a 2.5-3 cm dip, not the 6 asked), warmer
  top 55.7, back edge 11.2.
Neither obeyed the warmer mark (52); the model keeps it at 56. The source outranks it. Both put the top's back hem
2-3 cm under the front's; the Y2K tee's back hem is 4 cm under its front (1.273 / 1.234) [doc], so a hem tilted down
behind is my default [mine].

## Front view on Body Type 1 (approved 2026-12-02: "that all looks great. proceed")

The bust: the Aerobics rule, slight shape, nothing overt [mine, proposed with the front; the user's "that all looks
great" answered the sheet as a whole].

The user said "proceed" to the list. The front was painted on the bare-body render (`reference/game/pop-princess/refpack`,
`prompts/front.txt`, Sunburst, 2048 x 2560 at 1.3 px/mm, mid 91.65 cm), then the warmers repainted once against a mark
at 52 cm (`prompts/front-warmers.txt`, `marks-front-warmers.json`); `out/front-composite.png` is the first picture above
z 75 and the repaint below, blended over 73-77 cm on bare thigh. Sheet: `../front-v1-sheet.png`. $0.20 of $10 spent.

Body drift [measured, `tools/refpack_drift.py`]: crown and sole within 3 mm, hands 2 mm, neck, waist, thighs and calves
within 1-3 mm.

Edges read off the front [measured], cm above the sole:
- Top: neckline 146.0 at the centre front; hem level at 134.7-135.3, 1.6-2.2 cm under the bust point (136.9; the Y2K
  tee's hem is at 127.3, so this one is 8 cm higher). Sleeves end 22.5 cm from the centre line. The painting shows the
  bust points through the jersey.
- Skirt: waistband top 114.3 at the centre front, 115.5 at 10 cm out; hem 85-87 (the crotch is at 96.0 on the body).
  Width 28.3 cm at 115, 37.1 at 110, 44.2 at 105, 51.6 at 100, 59.5 at 95 (widest), 57.5 at 90, 49.3 at 87: down to z
  100 within 1.2 cm of the Sock Hop skirt at the same heights.
- Warmers: top at 58.8 in the first picture and 56.3 in the repaint (the model moved it only 2.5 cm toward the mark);
  front edge 12.0. Widest 16.2 cm at z 20 (the leg 6.2 there); 12.5 cm at the top (the leg 9.3).

Corrections taken from the source (skill memory "source outranks pack"): the warmer top at about 52 cm, just below the
kneecap (Knee_L's head is at 56.3 [measured, skeleton]; the source's top sits at 0.93 of its knee's height [read, rough]).
The shins/knees seam (36.4-37.1) is well under it, so `shins` can be masked.

## Masks and dyes [mine]

- Clothes: no body masks (the midriff, the underside of the breast and the thighs show); masks `Underwear_Bra`,
  `Nipple Covers`, `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf`.
- Shoes: `feet`, `shins`, `Pants`.
- Dyes: top and warmers `Cloth_Primary` (pink); skirt and briefs `Cloth_Secondary` (white); shoe upper and laces
  `Leather_Primary`; sole `Leather_Secondary`; eyelets metal.

## Examples to study before building

- Top: the Y2K tee (`tools/create_y2k_tee.py`, passed in game).
- **Withdrawn 2026-12-02, after rough test 1.0.0.1:** the user: "recommending sock hop dress was probably a mistake. I
  would not model it after it." The skirt's fit now comes from the user's photo (`../source/skirt-fit.png`; see "The
  skirt's fit" below). Kept for the record:
- Skirt width: the Sock Hop skirt, cut shorter (the user, 2026-12-02: "take hints of the Sock Hop dress for how wide it
  is, of course this version will be shorter"). Its width settled in game against the idle hands (1.0.0.11-1.0.0.15).
  Read from its shipped GLB (`projects/sock-hop-dress/art/mesh/HUM_F.glb`) [measured], width x depth by height:
  z 1.15: 308 x 229 mm; 1.10: 372 x 297; 1.05: 444 x 338; 1.00: 504 x 370; 0.95: 564 x 418; 0.90: 624 x 480. It
  hangs from a belt at the natural waist (z 1.248); ours hangs lower, from a waistband on the hips, so only the profile
  below the waistband carries over. In the source the hem is about 1.9 times the waistband's width, the Sock Hop skirt
  2.0 times from z 1.15 to 0.90 [read from the source, three-quarter view, rough].
- Skirt movement: the Sock Hop dress (one graded proxy drives the skirt and petticoat; passed in game), with area wind.
  A block-out in the game's loops checks the width against the idle hands and the stride first.
- Ruffle layering: Larian has no ruffled skirt by name; `HUM_F_CLT_Bard_Skirt_A` and `HUM_F_CLT_Alfira_Skirt` for
  layers. A mod with tiered ruffles, if the user knows one.
- Warmers: the Y2K jeans' cloth drop onto the shoes.
- High-tops: the newer boot shells (`tools/create_mosh_pit_boots.py`, `tools/create_dragon_officer_boots.py`), length
  measured against the bare foot.
