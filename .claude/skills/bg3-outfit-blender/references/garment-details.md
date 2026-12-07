# Garment details: what makes clothing read as cloth

A garment can pass every gate and still look wrong in game: pressed flat, plastic, or with creases that
read as contour lines. This checklist holds the small details that made the difference on this repo's
outfits, and on the third-party mods the user chose as models. Go through it at stage 1, so each detail
gets a place in the plan (mesh, NM or BM). Go through it again at stage 6 before showing textures, then in
game. Each entry gives a starting number and where it came from. A number marked "mine" is a starting
point, not a fact; say so to the user.

When the user names a mod they like, measure it before designing anything. Extract it under
`reference/game/mods/`, render it beside your garment on the same body with neutral grey (same lights and
cameras), and run `scripts/nm_bands.py` on both normal maps. Dorothy's v3 folds were designed by reasoning,
and the user found them odd in game. Their v4 folds were measured from the user's model, Skirbie's
Dolphin Shorts (`docs/third-party-mod-study.md`, "Soft cloth folds"), and read far more natural in game
(1.0.0.7). The study steps are in `reference-matching.md` §8.

## 1. The whole garment

- [ ] **Faint wrinkles everywhere.** Real cloth is never pressed flat, even where nothing bends. The
  Dolphin Shorts carry long faint wrinkles over every panel: ±0.7 mm on the back, ±0.5–1 mm on the
  waistband, 30–35 mm apart. `texlib.drape_wrinkles` makes them in 3D, so they cross UV seams. Before v4,
  Dorothy's shorts were dead smooth above the hip crease. **Glossy or skin-tight cloth over a torso needs
  far less** (±0.25 mm, 0.7° tilt on the Aerobics leotard; ±0.3 mm on the studied mods): 2.6 mm read as
  lumps in game (`folds.md` §5, "Close-fitting cloth").
- [ ] **Broad, soft folds where the body bends,** few and irregular (`folds.md` §5).
  - The Dolphin front has drag folds sweeping from the crotch toward the hips, about 48 mm apart and
    −2.4 to +2.1 mm high. Its fold tilt is 8.3° mean and 15.9° at p90, and 44% of the panel is over 8°.
    The back is about a third of that.
  - Use round valleys from the two nearest curves (`foldlib.fold_heights`). Vary the depth per fold
    and wobble the width.
  - Evenly spaced creases with sharp valleys read as contour lines. Dorothy 1.0.0.6 had them 12 mm apart.
  - Dorothy v4 measured 8.6° / 15.2° / 51% on the front and 2.9° on the back.
- [ ] **Drag folds from where the cloth is pulled:** the crotch, a clip, an armpit, a knot. The body's
  compression puts folds only where it bends. The Dolphin front also fans folds from the crotch over the
  whole panel (`texlib.fan_folds`: Dorothy's 48 mm apart, 5.5 mm deep, starting 40–80 mm out).
- [ ] **No modelled folds on close-fitting cloth.** The Dolphin Shorts are a plain 2,766-triangle shell,
  with every crease in a 1024 NM. Model folds only where they change the outline: gathers, flounces,
  draped skirts and sleeves.
- [ ] **Fabric weave or knit visible in the NM:** tilt from features under 3 mm, about 6° on the Dolphin's
  knit and 2.8° on Dorothy's denim twill (1.0.0.5, no folds). 1.0.0.6's 5.7° "weave" was its sharp
  crease valleys, not cloth. Features must span at least 6–8 texels to survive mipmaps
  (`docs/outfit-art-workflow.md`, "What makes fabric read in game"). A fine knit at its real size is below a
  texel and reads as plastic: bring it to the model mod's tilt. On smooth, plain, pale cloth draw the knit (the
  Y2K tee); a scan enlarged there reads as leather grain. Elsewhere scale the scan (cotton jersey ×3 on the
  Aerobics leotard, the user's pick; `texturing.md` §2).
- [ ] **Pile, fur and fuzz have a lay.** Draw tufts along the pile and stray fibres over a fuzzy knit; a scanned
  pile without direction reads as plaster in game (`texturing.md` §2). Measure a fine scan's grain against the
  texel before choosing its scale.
- [ ] **BM nearly flat where dye applies.** Greyscale, carrying only shading: AO, faint fold shading
  (valleys −5 to −8%, ridges +2 to +3% for Dorothy) and seam lines. The Dolphin BM is almost white.
- [ ] **Roughness by material.** About 0.73 for rib knit, 0.62 for jersey, 0.55 for leather, 0.86 for
  rubber, 0.32 for metal. Spandex at 0.44 looked wet and a leotard at 0.45 too shiny in game; 0.65 was
  right. Show the user a gloss row before the first build (`texturing.md`, Targets).
- [ ] **Matching parts across items share a dye channel, default and tone,** so one dye keeps them alike
  (`texturing.md`, Targets).

## 2. Seams, edges and hems

- [ ] **Seams where the real garment has them** (side seams, inseam, centre back, yokes), with a stitch row
  (`tl.stitch`). Hems on stretch cloth take a twin needle (the Neon leggings). A soft line along each
  panel edge helps: the Dolphin BM outlines every panel in grey.
- [ ] **Turned or bound edges, not raw ones.** A rounded edge ring plus an inset facing (`modelling.md`).
  Hems and armholes get a bead or binding with stitching beside it.
- [ ] **A place for the maker's badge** (`shared/badge/README.md`), with unshared UVs: a waistband patch, a belt
  end, a boot tongue, a hem label. Every outfit with room for one, unless the user says no.
- [ ] **Edges on stiff parts stay flat.** Waistbands, plackets, bound edges and facings are doubled cloth.
  Fade folds and wrinkles to about half or less there (Dorothy: 12 mm margins, waistband and placket
  at 0.5×).
- [ ] **Cut-outs for lace, net and scallops** as real holes in BM alpha (alpha-tested shader), with colour
  filled under the clear texels.

**Paint or build** (SKILL.md, "Lessons"; the user, 2026-12-01).
- Build what is genuinely detachable: straps, buckles, rings, charms, patches, belts, and the piping round an outer edge
  (it is the silhouette, and straps grow from it).
- Paint what lies flat in the surface: centre seams, a line across a panel, an overlaid band and its edging. Built as
  strips 0.8 to 1 mm proud, their ends stopped 2 to 3 mm short of each other and showed in game as "disconnected gold
  strands", and separate strips shift against each other where the body stretches. Painted, "the painting looks good"
  (Harlequin 1.0.0.4 to 1.0.0.7; the item went from 44,408 to 38,638 triangles). How: `texturing.md` §2.
- A trim raised in the mesh needs mesh fine enough to carry it. Half a millimetre of rounded lift over triangles 4 to
  13 mm across lit in facets, and the band's highlight ended on a slant. Keep the mesh flat there and put the relief in
  the normal map, or give the trim its own edge loops (Harlequin glove, 1.0.0.8 to 1.0.0.9: "This is now perfect").
- Where it is unclear, ask, or expect the user to call it out.
- **An edge cord lies wholly beyond its edge.** A tube swept along each free-edge loop and mitred at corners; touching
  the edge exactly counted as 45 crossings, 0.4 mm beyond it none. Two cords in a slit need the slit at least two
  cords and a gap wide just under its apex (`tools/create_dragon_officer_dress_details.py`).
  Move it off the edge within the cloth's own surface, by its radius: centred on the Kunoichi skirt's edge, piping
  crossed it 3,413 times; moved so, none. One tube per edge, stopped short of each corner: at a point, stop at
  r / tan(angle / 2); at a slit's top both tubes move into the notch, so stop at (2r + 1.5 mm) / sin(angle / 2). On a
  seat that slopes out under the cord, take the largest radius over the cord's own height [measured;
  `tools/create_kunoichi_skirt.py`].
- **A skirt with slits is one cloth with one hem.** An apron, side panels and a back panel are one tube run down from
  the belt, with one closed hem curve that rises to each slit's top. Each column ends exactly on its top edge and its
  hem, so both edges are clean lines and nothing is clipped (`tools/create_kunoichi_skirt.py`).
- **An end hidden under another band is cut square,** at the middle line's crossing, its corners inside the band on
  top. A slanted end cut along the band folded its cap back through its first rows (Kunoichi top: 28 crossings, then
  0; `tools/create_kunoichi_top.py`).
- **A band folded over an edge (a U section)** takes stations at the edge loop's own corners plus every 4 mm, slivers
  under 1.2 mm dropped; at even spacing alone it cut its corners through the knit (1,389 crossing pairs, then 4). Lay
  it on smooth normals interpolated over the surface, not the face normals, and lift the cloth under it 0.6 mm faded
  over 25-35 mm: the game body has a couple of dozen facets round a thigh [measured, Kunoichi leggings;
  `tools/create_kunoichi_footwear.py`]. A two-faced knit and its rolled edge are in `footwear.md` §3.
- **A pleated or zig-zag sheet with thickness:** offset the middle line by half the thickness square to each panel,
  mitred at each fold (the offset divided by the cosine of half the fold angle). Shifting the second face sideways
  crossed the sheet with itself at every fold (Kunoichi fan leaf, 23 folds, 0.7 mm: 4,125 pairs, then 0; the mitre
  reached 1.1-2.1 mm). Close an open strip (`ml.strip_part(caps=False)`) with ladders of quads across each end,
  wound outward; wound inward they gave 96 flipped edges (`tools/create_kunoichi_accessories.py`, `fan()`).

## 3. Gathers, ties and pulls

- [ ] **Gathered frills and lace flute in and out of their mean surface,** not outward only. The
  amplitude follows from the gather: about `P/π · √(r − 1)`. The shorts' frill at P 25 mm and r 1.3 gives
  4.4 mm, and the corset lace at P 18 mm gives 3.1 mm. Keep them tight under the seam and opening toward
  the free edge.
- [ ] **Anything that holds the cloth pulls it.**
  - A garter clip lifts the welt it holds: 10 mm in Dorothy's photo, falling off over about 28 mm.
  - A ribbon cinches what it ties: 1 mm.
  - The cloth below a clip shows pull lines fanning from it. On open net, stretch the holes toward the
    clip instead; ridges don't show there.
- [ ] **Bows, ties and scarf ends:** loops stand or puff, tails at the reference's length, rigid knots (`skinning.md`).
  Ends hang from the knot to where they first land, and have bulk where they fold and knot: a single sheet reads as paper
  (`modelling.md`, "Scarves, sashes and ribbons with bulk").
- [ ] **A knot is a wrap, not a ball.** Build a knot or a bow's centre as it is tied: a core (the band's two ends
  gathered) with a loop of the band itself (its own section and width) wrapped round it, narrower where it turns over
  the top and bottom; the band narrowing and standing out a little as it gathers in; the tails leaving it gathered and
  opening below. A flattened ball read as a bead every time, and ridges carved into it as a ribbed bead (Kunoichi
  headband 1.0.0.30, passed in game; gather 55% over 24°, tails 45% opening over 35 mm [mine];
  `tools/create_kunoichi_accessories.py`, `GATHER_*`, `KNOT_WRAP_W`, `TAIL_GATHER`). Keep the old knot's outer size so
  what sits under it doesn't move.
- [ ] **Tails leave the knot already apart** (1.35 cm either side of centre on the headband); closer, they crossed below
  it. **A ribbon's slanted point is a taper of its width** from the inner edge over its last few cm (3.5), not a cut
  end: a slanted end cap folded over itself.

**Cords** (Kunoichi top, accessories and skirt, 1.0.0.9-1.0.0.30; `tools/create_kunoichi_top_cords.py`,
`tools/kunoichi_lib.py`):
- [ ] **Every cord end goes somewhere: an eyelet, a knot, a bead.** A lace turns about the hole's rim and goes in
  square, its end under the panel; the painted hole is wider than the cord (2.4 mm for a 2.2 mm cord). A bow's loop is
  cord folded back with both ends inside the knot, and tails start inside it. A tassel's head is threaded on the tail's
  end and its skirt grows out of the head. The knot sits on top of the runs it ties, its loops lifted over them
  (`into_eyelet`, `into_knot`, `over_runs`; `bow(ends_in_knot=True)`). The 1.0.0.9 audit found every end cut off; open
  edges went from 136 to 48, all hidden in tassel heads.
- [ ] **A cord that runs on past an eyelet is one tube.** Two pieces meeting at the eyelet crossed each other there.
  Where one cord crosses another it rides over it with a smooth lift of 2r + 0.6 mm (`tools/create_kunoichi_top.py`).
- [ ] **Lay a cord on normals smoothed along its length,** then push out only where it comes nearer than its clearance.
  Offset along each body facet's own normal, it stepped from facet to facet and read as lumpy; a bow's loops kinked
  the same way (`relax()` in `tools/create_kunoichi_top_cords.py`, 10 rounds).
- [ ] **A tube's faces point away from its own centre line,** not the body's axis. Oriented from the body, half the
  hip cord was wound inward (720 edges between faces facing opposite ways) and showed only as "no back layer" in the
  construction check. Count `not e.is_contiguous` edges on every piece (`kunoichi_lib.ring_cord`).
- [ ] **A cord over a hollow is taut.** Cords on the taut shell bridge the spine as a tied cord does. A cord that holds
  something (a hip cord carrying a fan) is the convex hull of everything under it, the thing it carries included
  (`ml.hull_radii`). Tassels below the waist aim at a point a few cm lower pushed clear of the body: a plumb tassel ran
  15 mm into the hip (`clear_body`, `bow(tassel_down=)`).

## 4. Hardware and closures

- [ ] **Buttons on a placket,** with the placket edge raised (0.5–1.2 mm) and a stitch row along it.
  Buttonholes or a fly line in the NM.
- [ ] **A knit's ribs or rolls in the outline** where the piece is small or smooth. NM-only ribs on an even
  band read as rubber (Aerobics wristbands; `texturing.md` §2).
- [ ] **Belts** with loops folded over the top edge, a buckle with a prong, and the tip passing through.
  Studs and rivets on base rings 0.25 mm off the cloth.
- [ ] **Metal at roughness about 0.32 and metalness 1,** with its own dye channel (Metal_Primary).

- [ ] **A zip, piping or binding that must hug a thick, rounded or layered edge is painted in that edge's
  texture,** teeth and tape with relief. Three builds of a separate zip object showed gaps in game; the user: "can we
  simply 'paint it on'?" (Hello Owlie 1.0.0.11). It is the user's exception to real depth, for a thing ON an edge.
  Measure the band in the view it is seen from, on the edge's own faces (`texturing.md`, Pitfalls).
- [ ] **Small hardware is painted: laces, eyelets, rivets, hinges** (the user: laces 2026-12-03, hinges 2026-12-06:
  "these details are so tiny they aren't worth the triangles. I would paint them on instead"). A modelled hinge took
  four fresh-eyes rounds and 112 triangles each; what it had to show is now what the painting shows (`accessories.md`
  §10; `tools/texture_mulhorandi.py`, `hinges()`, Mulhorandi 1.0.0.27).
- [ ] **A buckle with a strap threaded through it is not rigid:** each buckle point takes the nearest strap point's
  weights (`skinning.md`). One averaged set let the strap bend through bars 0.2 mm off it in every idle (Kunoichi
  sandals: 112 and 215 pairs, then 48 and 70, the lapped strap's own layers).
- [ ] **Hardware and trim sizes checked against the source before the first build.** A zip tape carried over at
  11.5 mm read as "huge"; the source's was about a quarter of that (2.9 mm).
- [ ] **A path on a garment that could run two ways is shown on a picture first.** "To the end of the collar" was the
  lapel's tip, not the neck.
- [ ] **A raised patch cut from artwork:** blur the alpha over about three cells and cut at half, or the outline is a
  staircase (`tools/ho_patch.py`). A taut strap is the upper hull of what it must clear between its ends, with rings
  and charms rigid in that line's frame.

## 5. Layers

- [ ] **Each layer clears the one under it** by at least 1 mm (frills over straps 1.5 mm), and clears it
  in every pose, not only at rest (`skinning.md`).
- [ ] **AO where layers meet:** under the belt, frills and trims, between the legs and in creases.
  Bake it with mirrored halves as occluders only (`texturing.md`).

## 6. Worked examples

The Kunoichi outfit (2026-12-03 to 12-06, every item passed in game) built most of the details above from scratch:
- **Slit skirt with piping** (`tools/create_kunoichi_skirt.py`): one tube, one hem, piping beside the edge (§2).
- **Halter wrap top** (`tools/create_kunoichi_top.py`, `VH`, `shell_left`, `angle_ladder`). Taut only where the cloth
  is: hull each column between the cloth's own edges (hem band to neckline), not from the hem to the neck; that put the
  upper chest 17-34 mm off and lifted the band off the ribs. Near the neck, blend from the hull to the snug body/neck
  surface, or the neck loop stands out like a collar (z 1.47-1.53). Where an edge runs almost parallel to the columns
  (an armhole near the shoulder), use level rows that end exactly on it. Read side edges in the side views.
- **Side lacing and cords** (`tools/create_kunoichi_top_cords.py`): §3, "Cords".
- **Fan on a hip cord, headband tails** (`tools/create_kunoichi_accessories.py`): `accessories.md` §4; knot and tails
  in §3. The headband reuses the Aerobics sweatband fit (`accessories.md`, intro).
- **Stirrup leggings and a thong sandal** (`tools/create_kunoichi_footwear.py`): `footwear.md` §3.

## 7. Checking it

- [ ] A neutral-grey render beside the model mod, from the same cameras. Compare the fold pattern, not the
  colour.
- [ ] `scripts/nm_bands.py` on both NMs, per panel: fold tilt (mean, p90, share over 8°), heights, fold
  wavelength and weave tilt. Aim within about 20% of the model's front and back.
- [ ] No steps in the height field: `texlib.height_steps` finds 0, or a stray texel, in the fold and wrinkle regions (the
  texture report's `height_steps_fold_regions`). A step draws a thin hard line that every other number
  misses.
- [ ] In game, at normal camera distance and in a dialogue close-up, walking and sitting. Note what the
  user calls odd, and add the cause and fix here.
