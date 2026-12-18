# Straps and hardware: loops, rings, chains and clips

For anything where a strap meets a piece of hardware and the two must really join: garters, harness straps, D-rings
and O-rings, chains of eye pins, clips, tabs on belt loops. It adds to `modelling.md` ("Straps on a surface", "Rigid
hardware", "A strap that meets a garment's edge grows out of its piping") and `accessories.md` §10. Read it at stage 1
when the outfit has such parts, because they cost triangles (§6), and again before the garment review: these are the
joins a fresh reviewer finds first, parts that "meet only in projection" and closed bands with a slider that does
nothing. Worked examples: the Harlequin harness and garter (`tools/create_harlequin_straps.py`) and the Hello Owlie
garters (`tools/create_hello_owlie_garters.py`), both rebuilt after their garment reviews (1.0.0.16 and 1.0.0.26).

Small hardware set into a surface (eyelets, rivets, hinges, a flush zip) is painted, not built: `garment-details.md`
§4. This file is for what is large and comes off.

Contents: 1. A strap's end · 2. Rings and what hangs from them · 3. A band folded round a ring · 4. Tabs and laps ·
5. Which item owns it, and its weights · 6. Cost · 7. Checks

## 1. A strap's end

- **A strap ends looped round a bar and stitched back on itself.** Each piece of hardware is a wire loop the strap can
  pass through (`loop_end`, `Hoop`). A strap that stops at a ring's edge, or a ring drawn on the strap, is the fault
  the review names.
- **Two straps on one ring need room for both loops.** Two 8 mm straps looped on an 11 mm ring need about 55° between
  them [measured]. At 31° their loops overlapped, and the hip strap had to be rerouted.
- **Find the bar along the strap's own normal.** Where a lane of the strap meets the ring is found by going up the
  strap path's normal to the ring's plane, not by dropping the skin point straight onto that plane. A ring sitting
  3.7 mm up and tilted away from the thigh put the bar millimetres off, and the loop went through the wire (74–82
  pairs) while its twin on the other end, built the same way, was clear (`bar_on`, `path.lifted_bars`).
- **A hoop crossing a strap at an angle is wider along the lane.** At 30° on an 8 mm band, 0.3 mm more clearance
  cleared the last pairs (`extra_clr`).
- **Lay a strap by the surface's own normal.** Radial rays from an axis err where the surface is oblique (`surf()` in
  `tools/create_harlequin_boots.py`).
- **Keep a strap's own family out of what it rides over.** A strap told to ride "over every strap built so far" rode
  over the other leg's band, 30 mm off the skin (`band_trees`).
- **A taut strap is measured square to its own path,** not against the body's hull at each height
  (`docs/garment-review.md` §2).

**A buckle must fasten.** A frame lying on an unbroken strap fastens nothing, and the reviewer says so. As made: the
chape (tab) folds round the bar the prong hinges on. The strap comes in under the far bar, rises through the frame,
goes over the chape's bar and the chape, and into the keeper. The prong shows from the strap's hole to its one tip on
the far bar; its hinge end is hidden under the strap. Build the prong as a straight rod in space (following the
band's curve, it bowed). The keeper is a closed loop round strap and tab, not a folded sheet
(`tools/create_harlequin_m_boots.py`, `strap_lift`; `projects/harlequin/review/bt2/audit-boots.md`).

## 2. Rings and what hangs from them

- **A chain of eye pins alternates planes:** each eye stands square to the loop it hangs from.
- **Place each eye from the lowest point of the ring above it,** measured along the chain's own line, not from the
  ring's nominal foot. A D-ring leaning 4.5° put its curve 12 crossings into the first eye (`d_pts`).
- **Hang a leaning piece from its tip.** Something leaning is shorter along its own axis than the line between its
  ends: a diamond 30 mm along its axis, centred on the midpoint of a line leaning 28°, stopped 2.1 mm short of its bail.
- **A pendant has a bail,** and the link it hangs from is closed. A "floating" pendant was those two things missing,
  not its offset from the neck.
- **Run `orient_closed` on every closed part after building.** A part placed in a mirrored frame comes out inside out
  (`modelling.md`, "Symmetry: left first").

- **Size a pendant for the drop it has.** Under a choker's front edge the chest comes forward at once: on HUM_F any
  pendant longer than about 19 mm had to lean out to clear it, and a 34 degree lean read as wrong. At 0.7 size, with no
  jump ring, it hangs plumb 8.4 mm clear. Measure a hanging piece's lean from plumb, not from the cloth behind it.
  Check every vertex against the chest: a side render's outline there is the breast, not the sternum.
- **Sink a loop 0.5 mm into the cast piece it belongs to.** Sitting 0.05 mm above the tip it read as loose ("no
  loop"). Weld generated rings and spheres (indexed), or every edge they share counts as a crossing.
- **A slider with a centre bar carries a doubled strap:** inside height = 2 x 2 x the strap's thickness + the bar (a
  3 mm strap: 15 mm, not 5).

## 3. A band folded round a ring

- **Build it in the ring's own frame.**
- **The folded-back layer is an offset of the main layer along the main layer's normal,** eased out to the ring's
  radius only at the wrap. A copy shifted in z crossed the main layer 96 times.
- **Rivets sit on the flat,** not on the curve of the fold.
- **Bend stations 1 mm apart only where a strap bends over hardware;** 3 mm elsewhere (§6).

## 4. Tabs and laps

- **Lap a strap tab over a belt loop by about 8 mm, past the loop's cut end, and rivet it through.** At 3 mm the
  reviewer saw "a sliver under a raw end", and with no fastening modelled it could not judge the join at all.
- **Keep the tab straight.** Bent to follow the loop's curved foot it crossed itself at the fold. A straight tab that
  touches over its top 3 mm, riveted there, is clean.
- **Put a tab's height back after pushing it out.** Pushed along a leaning normal it also drops: one hung 1.4 mm below
  its belt loop, joined to nothing, and the reviewer saw it.
- **A clip's button clears the cloth it grips at rest.** Lift it until it does (45 pairs against a stocking welt; the
  export refused).

- **A closed band needs a way on, even where it barely shows.** A choker as a closed ring "cannot pass over a head":
  open it at the back with an underlap and a hook round a bar, the hardware rigid on the band's centre-back weights.
- **A concealed closure is still drawn:** its closed seam, lap and pull. With no line below the belt, the reviewer
  could not see how a fitted skirt goes on over the hips.

## 5. Which item owns it, and its weights

- **Hardware that grips cloth takes that cloth's weights.** A garter clip and its button share the welt's skin weights
  at their joint centre. At their own centres they drifted apart and crossed each other, and the clip met the welt in
  the idle. A buckle with a strap through it follows the strap the same way (`skinning.md`).
- **A piece moved to another item is checked against that item's meshes for the first time.** The per-item checks had
  never compared a garter's clip with the stocking it grips until both were in one mesh.
- **One item owns everything that lies on a reshaped body region.** Items mask body parts, not each other's meshes, so
  a calf reshaped for one item's heels can't lie under another item's strap. That, and where the source puts the
  piece, decide which item it belongs to (`stages.md`, stage 1).
- **On another body,** hardware threaded on a strap rides the strap, and a ring end moves as a hinge
  (`other-bodies.md` §3).

## 6. Cost

Undersides and looped ends nearly doubled a harness: 38.6k to 71.7k triangles on the Harlequin Motley, 47.4k to 86.4k
on the Hello Owlie top (most of it the crop top's inside and bindings, and the garter hardware) [measured]. What
brought the Motley back: five lanes across a strap instead of nine, six-sided wire, 3 mm stations. Say the cost at the
plan (`stages.md`, stage 1, "Triangles").

A badge on a studded belt goes under the hardware: the user wanted the eyelets "punching through the badge" rather
than a gap in the row (Hello Owlie 1.0.0.28).

## 7. Checks

- Crossings between every strap, its hardware and the body, on both sides of the body (`ml.crossings`): a mirrored
  piece that clears her left can cross her right.
- Each join side-on and from above, and a cut-away where no outside view shows it (`docs/garment-review.md` §3, §4).
- The game's loops for anything that grips or hangs: the synthetic poses did not show a clip meeting its welt.

Evidence: `projects/harlequin-motley/review/audit.md`, `projects/harlequin-boots/review/audit.md`,
`projects/hello-owlie-top/review/audit.md`; the handbook entries of 2026-12-06 and 2026-12-07 under Review, Modelling
and Items.
