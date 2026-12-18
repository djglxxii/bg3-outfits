# Close-fitting cloth: what a second skin should follow

**Check first that the garment is one of these.** Most clothing hangs: it is held by what it rests on and is
taut across hollows, and laying it on the skin is a fault (the user, 2026-11-29: "some outfits yes the material
can be skin tight, like the leotard. but most clothing will hang"). A crop top, shorts, a tee or a skirt goes by
`modelling.md`, "First: what object is it?", part 3. A glove is one of the tight ones.

For garments that lie on the skin with nothing between: leotards, bodysuits, leggings, swimwear, tight
tops, briefs. A snug sleeved top is drafted as a stretch-knit bodice, not cut down from a woven garment
(`pattern-drafting.md` §4). A loose garment hides the body. A close one shows every decision about which of the body's
forms it follows, so this guide goes stage by stage through what to follow, what to smooth away and how the
edges run. It adds to the stage guides (`modelling.md`, `skinning.md`, `uv-layout.md`, `texturing.md`).

The worked example is the Aerobics leotard (`tools/create_aerobics_leotard.py`, plan and review sheets under
`projects/aerobics/review/`), taken from 1.0.0.1 to 1.0.0.23 through the user's in-game notes. Where a rule
was seen in game, it says so. The HUM_F measurements are in `docs/outfit-art-workflow.md` §1, "Body
landmarks (HUM_F)". On another body, measure them again.

Contents: 1. What the cloth follows · 2. The bust · 3. The crotch · 4. Outlines and cuts · 5. Edges ·
6. A belt or trim over it · 7. Solver notes · 8. Skin, UVs and textures · 9. Check and show

## 1. Choose per region what the cloth follows

**A fixed offset copies whatever the body's mesh has, facets and small forms included.** Choose per region:
the skin itself at the elastic edges, a smoothed *fit body* over small forms (nipples), and a smooth
envelope over broad, soft areas (the belly, the mound).

**Rest broad areas on an envelope.** On Aerobics 1.0.0.3 the lower belly showed soft blobs in game. HUM_F's
belly is faceted: its flat faces sit 4° off its smooth normals on average, up to 10°. The shell, held 3 mm
off those faces, kept half of that and hugged two slight lobes. The blobs showed with no maps, and the bare
body in the same grey gloss was smooth, so the cause was the mesh [measured]. Phong tessellation of the body
only softened them. What worked (`belly_fit`; the user in game on 1.0.0.4: "The belly looks smooth in game
now"):
- Cast a grid of rays from one point inside, and work on the skin's distance along them. Stay inside the
  leg opening: past it the rays reach the thigh and the distance jumps.
- **Smooth with a local quadratic fit, not a blur** (`local_quadratic`, a 2D Savitzky–Golay fit). A
  Gaussian blur rides over a curve (0.7 mm on the belly) and up at a region's edge (7 mm). The quadratic
  fit is exact for slopes and curves, edges included.
- A 25 mm window gives one broad highlight; at 15 mm the lobes still showed [mine]. The cost is 1.1 mm of
  offset (median), 2.6 mm at most.

**Other mods get smoothness from density.** Their close-fitting cloth has about the body's own density over
the belly (19–40 vertices in a 12 × 12 cm box, edges 15–27 mm), too coarse to trace the facets. The leotard
had 262 at 8 mm (`docs/third-party-mod-study.md`, "Close-fitting cloth over the belly"). Where a garment
needs dense mesh for detail elsewhere, rest the dense parts on an envelope or keep them as coarse as the
body.

**A garment made of the body's own faces copies its modelled forms.** The Sock Hop bloomers, the body's thigh faces just
off the skin, kept its mound: 13 mm proud of the groin creases, a rim folding to 99°, a pouch from the front. Moving the
surface failed three ways (lifting toward the neighbours, letting it give inward too, a membrane). The belly's envelope
worked (`tools/create_sock_hop_bloomers.py`, stage 3e; shown to the user, not judged in game on its own):
- a chart of rays from one point inside the pelvis, so the creases can't drain anywhere;
- a window wider than the form (30 mm on a 60 mm mound; at 18 mm it stayed 4 mm proud), keeping 40% of the excess,
  blurred at half the window, to round the rim [mine];
- only the hits that run on continuously (above z 0.93, within 12 cm): below that the rays run inside the thigh and the
  distance jumps;
- the weight tapered inside the chart, so its edges move nothing, and the move spread to the vertices the rays can't reach
  (a harmonic fill; the rim's fold went from 116° to 102°);
- `ml.blur_masked` on the masked excess: the crotch's lift (§3) overshot 45–87 mm where the region is narrow against the
  window.

Weld a body copy's split seams first (`remove_doubles`), and lay a turned edge's facing on the skin at its offset (a
straight one went into the thigh: 49 crossings).

**Bridging a groove is right.** Cloth spans the spine, the cleavage and the seat cleft. Shadowheart's camp
top bridges the spine about 13 mm; the leotard about 9.5.

## 2. The bust
**First decide whether the torso is hidden; Larian hides it under most garments and gives the garment its own chest.**
Measured on 291 of Larian's Body Type 1 garments at rest (`docs/developer-handbook.md`, 2026-12-18, "What Larian does at the bust, armhole and neck"; data in `reference/game/catalog/_study/bust-arm-neck/`):
- 157 switch the `Torso` off (138 the shoulders, 118 the upper arms). On those the cloth at the fullest point of the
  bust is 5.4 mm inside the nude skin (median; a quarter 16 mm or more inside) and 21 mm off the skin at the centre
  front, level with its own bust points: one straight front with no cleft (the body's is 36 mm deep) [measured].
- Garments worn over the visible body (tops, bodices, bras) sit 5.8 mm off the bust (p10 2.4) and still bridge: the
  centre dips 14 mm behind the cloth's bust points [measured].
- Under the bust neither kind turns in: 8-10 mm off the skin 6 cm below the fullest point, 5-7 mm at 10 cm
  [measured].
- Edges over the bust are 18.5 mm on the first kind and 13.4 mm on the second (medians) [measured].

The same shape holds on the studied mods' garments made for this body (62 parts of 45 garments from 12 mods; fits for
fuller busts left out): 5.6 mm off the fullest point, 21.6 mm off the skin at the centre front, 8.7 mm off 6 cm under
the bust and 5.0 mm at 10 cm (medians), with the body's weights [measured]. So three things are constant whoever made
the garment: about 6 mm of air at the bust on a visible body, a front that bridges the centre, and cloth that meets
the ribs gradually under the bust. Hiding the torso under a flatter chest is Larian's alone (9 of those 62).
So for a top that covers the bust: mask the torso when the garment covers the whole region, build the chest as the
garment's own form (bridged across the centre, filled under the bust, as coarse as the body), and keep the dome and
clearance work below for garments that leave the body drawn. Nothing of ours has been built this way yet; the
numbers are Larian's, at rest.


**Nipples under tight cloth are a dome on a fit body, not smoothing.** The body stays drawn under a camp
body, so the cloth must clear the real tip. HUM_F's stands 3.9 mm over a 5 mm blur of the breast and is
about 8 mm wide. The user asked for "some slight nipple formation but nothing overt".
- Round the tip, blur the skin's distance along rays (5 mm) and add a Gaussian dome (12 mm) just tall
  enough to clear the tip (`fit_body`, `NIP_*`). The least rise is relief + clearance − offset.
- Cast those rays from one fixed origin. Per-row origins jump up to 2 mm between rows and ripple the blur.
- To go below the least rise, lift the cloth's offset broadly round it (+0.7 mm, 25 mm wide); the dome drops
  by as much, to 0.75 mm [mine].
- Sample the cloth finer over the tip (3 mm against 6), with a vertex on the apex. Any push that keeps body
  points under the cloth must ask for the same clearance the dome was built for.

Dead ends: Taubin smoothing of the body moved the underbust fold 8.8 mm; smoothing the cloth slid the dense
nipple vertices sideways; a radial press-in left a cone.

**The forward-most point isn't the nipple.** HUM_F's most forward vertex is (±0.065, 0.159, 1.369); the nipple
is (±0.0885, 0.158, 1.3895), the vertex standing farthest out of the ring 8–14 mm round it, 4.8 mm out of a
cubic fitted there [measured].

**The breast has a corner at the nipple.** Its profile is straight above and round below, so cloth at an even
offset looks pointed. Blur 12 mm and add back the loss blurred by 24 mm: only the corner is rounded. A plain
blur sinks the whole tip by 6.5 mm, and lifting that back with a narrow bump makes a new cone (`ROUND`, `blur`
in `tools/create_y2k_tee.py`).

**Offer a faint outline on a close top, small.** The user asked for one on the tee ("a very ever so slight
outside of the nipple in the top") and on the leotard. The tee's rises 1.6 mm over 8 mm across [mine] and shows
only in raking light. It's their call: ask.

**The drawing's depth follows its own bust.** A cut keyed as fractions of the torso's depth jumps where the
body's depth peaks (the nipple). Draw it as a curve in absolute coordinates (§4).

To span the cleavage instead of showing it, see `modelling.md`, "A fitted top that bridges".

**A new close knit top: re-run the tee generator with new numbers first, and keep the shipped surface where the design
doesn't change it** (`made-before.md`, "Close knit tops"; Tangerine Tide tee, 2026-12-12 and 2026-12-14).

## 3. The crotch

The user looks here first, and two versions failed review before one "looks much more natural".

**Three things make it read female.**
- **A steady V outline from the front.** A line that runs parallel for 4 cm and then rounds in reads as a
  pouch ("makes it look like a male is wearing it"). Keep widening from the crease to the hip. The reference
  mod's panties go 44.7 → 52 → 56 mm half-width at 33, 48 and 58 mm above the bottom; the pouch stayed at
  41–44 mm from 30 to 65 mm. One low key from the sheet caused it.
- **One smooth surface over the vulva.** At the cloth's offset the labia came through as two lobes, a dimple
  and a ridge. Blur the skin's distance on the crotch chart's rays (11 mm, inside the leg line only), lift
  it by the local excess of skin over blur so it clears everything, and fade back to the skin within
  2–8 mm of the leg line, so the elastic edge still sits in the crease (`crotch_fit`). The envelope stands
  2–3 mm off the mound.
- **A gusset that covers to the groin crease**, the crease between crotch and thigh. On HUM_F's flat
  underside (about 19 mm wide) the vulva reaches past it. The edge runs 2.5 mm inside the crease from
  y −0.015 forward [mine], and keeps the sheet's narrow V behind.

The outline and the surface are what read; the section's depth didn't. Putting the edge down on the thigh
wall, at the reference's rise, flared the bottom corners into a stronger bulb. **Compare a reference's shape
with its own body first:** that mod cuts its body open under the panel and is about 10 mm fuller at the
pelvis.

**Finding the crease.** In frontal slices, cast rays from inside the pelvis, turning out from straight down.
The crease is the last skin point before the rays pass over it into the thigh (`crease_point`). A
"nearest the origin" test fired on the midline groove and the labia.
- Limit the chart's rays at the crease, or one lands on the thigh as far down as the knee.
- Skip clearance pushes whose ray points toward the thigh's wall (U·n < 0.3): they ran the gusset down
  between the legs. A check that pushes cloth out over body points must count only skin facing out along
  its ray (n·d ≥ 0.2), or it reads the thigh as skin under the cloth.

**Tight shorts span the notch at the front and the cleft at the back.** Laid at an offset, denim followed the body's
front notch (a V up the centre, 10–35 mm deep) and its seat dipped into the cleft. Read horizontal sections to see
it: front-to-back ones looked right. Span each row to its convex hull across the centre line, the front and back
panels as height fields y = f(x, z), in passes, never past the hull.
- Leave the fork rows alone. Where a ray down the centre line misses the body (it passes between the thighs), the
  front really turns into the gap; spanning those rows pulled the walls into a cupped dimple.
- Hold the hems still (mesh rings from the boundary), or fringe sewn on them comes through.
- Dead ends: a 3D hull pushed slice by slice left bumps; a one-sided Laplacian fill moved 2 mm
  (`tools/fit_hello_owlie_crotch.py`).

**On a masculine body, tight shorts need a modelled pouch.** The base body has none: the genitals are a separate
mesh. Larian's HUM_M underwear stands only 5–10 mm proud of where the shorts lay; laid under the denim it read as a
swollen lower belly, and following its facets made lumps. A smooth mound of its own reads right: 84 mm wide, 67 tall,
16 mm proud at its fullest, its lower half rounding under, the gusset's floor held still [mine; passed in game with
Hello Owlie 1.0.0.32 on Body Type 2].

**A one-piece needs two charts.** Horizontal rays from the torso axis, with a fan over the shoulders, hold
the torso. Rays from an axis at the crotch, swept under it, hold the strip below. They share one junction
row, and each is triangulated with a constrained Delaunay in its own coordinates. HUM_F's crotch is a narrow
ridge, so the gusset follows it 1.5 mm inside: 16 mm wide under the crotch, narrowing to 6 mm into the seat
cleft [mine]. A wider one hangs over the thigh creases.
- **A brief under a skirt: cut it from a piece that already passed in game.** The Aerobics leotard's shell cut flat at
  z 1.042, with 5 mm cords angled up over the hip bones to z 1.105 under the belt, gave the leg line and turned edges at
  once ("That looks perfect"); a sheet projected from the pelvis by rays had stray shards and a notch at the cleft.
  The game's elf thong is the example for how low it sits: its cloth is 1.047 high in the front middle and its string
  rides up to 1.11–1.13 at the hips [measured, `reference/game/vanilla/underwear/`]. Mask `Private_Parts` and
  `ModestyLeaf` with the panties, or the body shows past a narrow brief once the character's underwear is off.

## 4. Outlines and cuts

**Make the garment whole, then cut its openings as shapes** (AGENTS.md; the user, 2026-12-17). A neckline is an oval
cylinder (a centre, two radii and a lean) through the garment, taut across the throat's hollow, so it is an oval from
above and rises over the shoulders with the cloth; an armhole one leaning plane, a window a rounded rectangle, a leg line a
plane or a curve drawn in one view. Each is placed by its own few numbers, chosen from the design, and cuts the
finished shell; no point of an edge is read off the body or pressed onto the skin. Where the arm leaves the torso,
close the shell over the gap first, as a sleeve cap would (the Hello Owlie tank, `tools/create_hello_owlie_crop_top.py`),
so a plane cut there takes an oval out of whole cloth instead of following the armpit's folds. Measure each edge
against its plane and oval before showing it (`docs/garment-review.md` §1). The rest of this section (curves drawn
then projected, the Aerobics and Harlequin outlines) is how the older leotards were made: their edges follow the body
where the body turns, as the first Crosswind armhole did (12.6 mm off its plane, a hook at the back armpit). Don't
use it for a new opening.

The Crosswind leotard (`tools/create_crosswind_leotard.py`, v3, 2026-12-17) does this on the leotard charts: the
whole garment is the tank's tube (torso without arms, gaps closed, EDGE_OFF off the skin along the normal, and a
taut copy, each row's convex hull, for the neck); each edge is where its shape cuts it; the chart vertices on an edge
are held at those points through the relaxation (`HELD`), and `opening_errors` measures the built edge against its
shape (0.00 mm). On HUM_F a neck oval hugging the throat meets it above where the body mesh ends at the front
corners (z 1.518 front, 1.524 at 30 deg); size the oval to stay under that end (a 45 mm collar covers the rest).
Ease the tube along the skin's normal, not the ray: along slanted rays the armhole edge sat 2 mm off the skin and its
turned rim came within 0.3 mm.

**A membrane, so the garment holds its own shape** (`tools/create_crosswind_bodysuit.py --membrane`, 2026-12-17;
measured in Blender, not seen in game; `projects/crosswind-clothes/review/audit.md`, "Membrane bodysuit"):
- One convex hull per level bridges only hollows that run round the body. The hollow at the base of the throat dips
  both ways, and a neck edge on the hulls followed it (the user: "the neck U"). A membrane over the radial grid spans
  it: each point moves along its ray to its neighbours' average, weighted by 1 / spacing², never inside the skin's
  offset. The neck front came 5 mm higher and the nipple dent went.
- The membrane changes only what the cut shapes follow. An edge held by keys on the skin keeps the cloth beside it in
  the body's hollows.
- "It cannot be like a hard shell" (the user): add a pull toward the skin's offset against the tension. A give of
  about λh²/L² follows curves wider than L (λ the step, h the spacing): the six-pack shows at 0.0015, less at 0.0007.
- A radial grid from one centre can't make a gusset: its lowest rays run between the thighs, and a whole-membrane
  build failed at the crotch three times. Lay the membrane on an even mesh over the torso, or sew a separate gusset
  panel [mine, untried].

**Draw what the eye reads as one line as one smooth curve** (armholes, necklines, leg lines), in absolute
coordinates, then project it on the skin. Take only its ends and tangents from the sheet: a Hermite arc in
the side view, from the armhole's bottom forward to along the strap (`ARM_ARC`), in place of depth fractions
that dipped 2 cm. "Should be a smooth rounded area" (the user).

**Measure an outline's curvature before a review.** A spline through every key read off a low-resolution
sheet turns sharply at each misread one. On rows 5 mm apart, one key 4 mm off its neighbours put a corner at
the hip: the turning angle over 10 mm peaked at 21°/cm in front and 31°/cm behind, against 3–5°/cm elsewhere.
One Hermite arc over the keys (`HIP_ARC`) brought it to 7°/cm, within 1–4 mm of the sheet. Look for spikes.

**Coverage and the drawn arc can conflict; measure rows before describing it.** The drawn figure's crotch is
narrower than the body's, so matching the sheet's line there would uncover skin. Holding the edge inside the
crease for cover made the bottom 7 cm 6–9 mm wider per side than the drawing and lost its arc. Read the
outline row by row against the sheet (sub-pixel, the exported mesh's front view), and show the user the
options with their cover: they chose one (`projects/aerobics/review/groin-options.png`). An overlay at a
glance misled.

**Larian keeps cloth out of the armpit and drops the sleeve seam.** On its garments the nearest cloth to the armpit
point (x 0.159, y 1.403 in the catalogue's frame) is 39 mm away (median); cloth that comes within 35 mm stands 8 mm
off the skin and 10 mm below the point. A separate sleeve's top edge runs from the shoulder (14 cm out, y 1.53)
down to y 1.36, about 4 cm under the armpit, and is welded to the body piece or tucked up to 10 mm under its edge
(34 sleeves). The shoulder top carries 9.5 mm of air [measured, rest pose, one landmark] (`docs/developer-handbook.md`, 2026-12-18, "What Larian does at the bust, armhole and neck"). Set an armhole's
lowest point and a sleeve's underarm by these before fitting anything into the armpit's folds.
## 5. Edges

- **A turned edge's facing takes two segments.** One straight step from rim to depth (8 mm) crossed the shell
  where the cloth curves fast across the edge (4 pairs at the groin). Two facing points, at half and full
  depth, each a fixed thickness under the shell's nearest point, cleared them (`TURN_*`).
- **A thicker edge grows inward or outward; decide before saving.** The user asked for 2 mm edges (rim
  radius 0.5 → 1.0 mm). With the outer cloth held, the lining's closest approach to the skin fell from 1.9
  to 0.91 mm, at the places that move. Lifting the outer cloth 1 mm within 10 mm of the edge
  (`--edge-off=4.5`) kept 1.9 mm, and the user chose it (in game on 1.0.0.9: "I think this looks good").
- **An edge nobody sees can keep its old size.** Between the thighs the gusset is 16–21 mm wide, and two
  thicker, lifted edges gave the run's thighs more to press through (body crossings 6 → 36 in one frame, 22
  → 50 in another). Keeping the thin edge on the leg line below z 0.98 m (`THIN_Z` [mine]) put every pose
  back. Any texture step that mirrors the edge's size must take the same rule (`FACING_THIN` in
  `tools/texture_aerobics_leotard.py`).
- Aim a section render at points the generator reports (its closest lining points). Sections aimed by guess
  showed only skin.

## 6. A belt or trim over it

- **Measure the gap along the normal, not along the ring.** A belt's rings stand out along horizontal rays,
  but cloth flaring 30° toward the hips turns 1.1 mm along the ring into 0.95 mm along the normal, under the
  1 mm gate. Set the ring gap to gate ÷ cos(tilt).
- **A cinch belongs to the garment beneath.** Make it the last step of that garment's own generator, keyed
  to the belt's band, after the pushes that would undo it, easing back over 6 mm [mine] and never closer
  than 1.5 mm to the skin. Build the belt on the cinched garment, and rerun them in that order. Gathers at
  a belt's edge read as streaks at 0.45 mm deep, and the user asked for softer (0.2 mm).
- **Read hardware from the sheet's detail panel, place it by how it works.** The worn views put the buckle's
  lower edge under the band; the detail panel shows a frame 1.2× the band's height centred on it, which a
  frame the belt runs through must be. The user chose centred. A slider wrapped round the band gets its
  thickness from its drawn height: band + 2 × (gap + thickness).

### A collar, stock or band at the neck
- **Larian's collars stand off the neck: 13 mm (median of 50, a quarter under 7 and a quarter over 20), weighted to
  the chest, the two scapulas and the neck as the skin beside them** [measured] (`docs/developer-handbook.md`, 2026-12-18, "What Larian does at the bust, armhole and neck"; data in `reference/game/catalog/_study/bust-arm-neck/`).


- **Close the garment; don't cover the hole.** An opening that a covering piece has to hide is a fault of the garment
  (`docs/garment-review.md` §3). A stand collar built with its ends 24 degrees off the centre showed skin beside the
  jabot in game; lifting the jabot covered 0.983 of it. Re-spreading the last columns at each end to meet at the
  centre, drawn to mirror images, closed it; welded into one band, it fastens at the back with painted hooks.
- **Measure the slot under every collar or band, round the whole neck:** the distance from its base to the garment
  below, not only at the opening it was built to close. A stock laid over a shirt but never seated on it left a slot
  of 3.8-8.7 mm at 29-77 degrees on one side. It shows only near profile and in the idle
  (`references/working-with-the-user.md`, the screenshot's camera and pose).
- **Classify what each ray sees first.** Skin seen under the band's base is the fault; skin over its top is the neck.
- **Seat a band by moving its base down the garment below,** each column drawn back until it crosses nothing at rest
  and keeps 0.5 mm [mine] clear (`tools/seat_harlequin_m_stock.py`). The measure is `layerlib.BandFrame`,
  `layerlib.band_slot` and `layerlib.band_cover` (worked example `tools/measure_harlequin_m_stock_seat.py`).
- **Place a band round a neck by section, not by rays.** Rays from the neck's axis meet a collar's layers in an order
  that changes with height. Cut the layers with the half-plane at each azimuth, mark each cell of a radius-height grid
  with the first surface above it, and search the band section's placement (centre, tilt, length) clear of every
  segment; smooth round the neck with the same test (`layerlib.cut_section`, `segment_distance`, `first_above` and
  `place_section`; worked example `band_fit` in `tools/create_harlequin_m_cravat.py`). A
  knot's back must clear the fullest neck over its whole height and +-15 degrees.
- **When a band keeps crossing the collar, make the collar the band.** A cravat band over a stand collar failed three
  weight schemes and a partial delete. The collar itself, unchanged, given the stock's material, added no pose
  crossings at all, because nothing new sits on it.
- **A detail the base mesh can't hold is a design question.** A cravat could not pass between the stand and fall of a
  game shirt's open spread collar (about 300 crossings however it was placed). Replacing the two collar parts with a
  plain standing collar cleared it in two runs. Offer the design change after the third failed fix.
- **Stacked frills move by column.** Moving a frill's vertices one by one folded its layers through each other
  (1,087 self-crossings). Make every move a function of the place on the body only (arc at a fixed radius, and
  height). Min/max-filter bounds before smoothing them, so they stay bounds. Then scale the piece's width to the room
  it has, rather than squeeze it: 56 left. Squeezed frills go sharp: smooth an edge vertex only along the edge, and
  soften flat slivers instead of cutting them.
- **Asymmetry inherited from a game mesh's neckline is a fault on a symmetric garment.** Mirror-check it.
- **Moving a hanging piece down moves it into the body's hollows.** Re-check hull depth after any shift (4.5 to 6.0 mm
  over the pecs after a 4 mm drop).

- **A stand collar over a wide neckline is a funnel made of two shapes** (`tools/create_crosswind_collar.py`,
  2026-12-17; measured in Blender, not seen in game). Its top is an oval in a plane leaning back, fitted once to
  stand a set distance off the neck. Its foot is where an oval cylinder on the neckline's own axis, made wider, cuts
  the garment. A plane can't place the foot: over the shoulders the strap is 3.5 cm wide and slopes away, so "1 cm
  under the edge" ran off it.
  - An edge band "15 degrees out" means out from upright, not from the stand's line: on a funnel leaning 25 degrees
    in it still pointed in, and creased at the silhouette as two spikes. Turn the band over its height, as an arc.
  - Put the head mesh in the clearance check: a top 7.5 mm off the neck touched the jaw at the side (0.8 mm); 12 mm
    keeps 2.7 (`reference/game/vanilla/monocles/heads/HUM_F_NKD_Head_B`).
  - Faces wound inward on both layers read as "0% back layer" in `check_garment --construction`: check one face's
    normal after building a band by hand.

## 7. Solver notes

- **Relax along the cloth's normal.** A membrane step that moves each vertex along its ray by the umbrella
  offset's component *along the ray* lets the tangential part through where the ray is slanted (24° at the
  nipple held the apex 0.4 mm too high and inflated the bridging). Project the offset on the cloth's vertex
  normal and divide by the ray's cosine, floored at 0.7. The p95 offset went from 10.9 to 9.5 mm.
- Spread clearance push-outs over 6 mm (`POKE_SPREAD`), so they don't stand one face up.
- Weigh the back's vertical edges 0.35 of its horizontal ones (`V_BACK`), so the cloth follows the small of
  the back instead of bridging it.
- **Elastic edges keep their least offset and take no membrane step.** Free, a V's point stood 18 mm off the
  sternum and a scoop's bottom 14.5 mm off the spine.
- **Don't even out a graded patch.** Laplacian passes pull a finer patch out toward the coarse side: 3
  vertices were left within 4 mm of the nipple's tip, of about 10. Leave the patch out of the evening-out
  (Poisson spacing is even enough there), and seed a vertex where the shape peaks.
- **A ring rule that only raises points never takes offset back.** Neighbour floors ("no point under its neighbours
  less 0.3 mm") and max-smoothing spread each raised point along the limb and add offset wherever the body's facets
  are widest. On a stocking's top this built a soft roll 5-8 cm tall under the band (offset 3.0 mm rising to
  4.4-5.5, the radius bending out then in): in game "like there is a band underneath the stocking". Fix with inward
  moves only, capped at the offset below the roll + 0.3 mm; smooth the radius along the limb (not the offset, which
  carries the facets) with the end row held, and smooth the move round the ring (smoothing the radius round it
  flattens the ring). After any such rule, profile the offset up the limb at four azimuths and look for an out-and-in
  bend, not only the least clearance (§9; Harlequin 1.0.0.56, `tools/smooth_harlequin_stocking_top.py`; handbook
  2026-12-11, "A roll in a stocking's top").

## 8. Skin, UVs and textures

- **Skin:** smooth the seat over the back gusset, never the gusset's thigh edges; a rigid buckle yes, a
  keeper no (`skinning.md`, "Test in poses" and "Give one weight function"). A close top with sleeves takes the body's
  weights almost unsmoothed (`skinning.md`, "Sleeved tops").
- **UVs:** split a one-piece's strap-to-crotch panels where a trim hides the cut (`uv-layout.md`, Method step 2).
- **Folds:** close cloth over a torso that barely bends is nearly flat. Broad body-field bands read as lumps
  or abs in game (`folds.md` §5, "Close-fitting cloth").
- **Gloss and fabric:** start roughness near 0.6 and bring the weave to a model mod's tilt
  (`texturing.md`, "Before you start" and §2). On smooth, plain, pale cloth draw the knit instead of scaling a scan.
- **Mirrored maps:** keep a centre-line pattern level across x = 0 (`tl.mirror_safe`).

## 9. Check and show

- Judge the shading against the bare body in the same gloss and light (`render_aerobics_review.py
  --panels=lower-front --light=front --body-cloth=1`; `--plain` renders an unsaved generator result). Split
  the layers: mesh only, body only, maps only. If the bare body is smooth and the plain mesh isn't, the mesh
  is the cause.
- Render posed shots with the game's normals (`skinning.md`, "Test in poses"), or Blender's facets read as
  lumps.
- Compare the outline with the sheet row by row, and its curvature with itself.
- Profile the offset up each limb at front, back and both sides, and look for a bend out and back in (§7).
- Measure a low-backed or backless top over every race's own body that wears the mesh, not only the workbench body:
  on Body Type 1, `TIF_F_NKD_Body_A`'s spine ridge and tail root (`other-bodies.md` §1).
- Assert cover over the nipple and the vulva with rays, at rest and in the loops.
- Show the user the front, three-quarter and crotch close-ups beside the reference mod, and the options where
  cover and the drawing conflict.
