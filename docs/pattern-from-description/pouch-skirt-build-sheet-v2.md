# Pleated skirt with a front pocket: build sheet, version 2 (approved)

The translation pass (stage 4 of `process-flow.md`) of `pouch-skirt-pattern-2.md`, 2026-12-15. Body Type 1 (HUM_F),
the body the tailor was measured on. Heights above the floor in cm; "left" is the wearer's left.

Approved by the user at gate 5, 2026-12-15, with the proposals for open points 1 to 3.

Version 1's routes (skirt modelled directly in Blender, no MD) were never approved; that build is kept in
`projects/pouch-skirt-test/` as a record only. Version 2 takes the user's decision: "send it to MD but do not have it
craft the individual pleats. this is what cause huge issues previously. So the pleats need to be faked at some
stage." No reuse look-up in this experiment.

## The numbers that define the look

| Part | Numbers (from the tailor) |
| --- | --- |
| Band | level, 113 to 117 (4.2 deep); girth 72.4 at the top, 80.5 at the bottom; close to the body |
| Skirt | close over the hip, leaves the body at about 100; level hem at 90; length along the skirt 23.6 at centre front, 24.4 at the sides, 24.6 at centre back; girth 80.5 at the band, 124 at the hem |
| Pleats | 22 knife pleats plus the pocket; visible width 3.3 at the band, 5.1 at the hem; all turn the same way round (at the front they face the wearer's left); stitched shut for the first 3 cm below the band |
| Pocket face | brown, front left; centre-front edge 4.9 left of centre front at the band, 6.5 at the hem; side edge 14.4 and 20.0; ends 1.0 above the hem, leaving an orange strip; lies flat |
| Rings | on the pocket's centre line; upper 88 mm outside / 72 inside, centre 5.6 below the band; lower 106 / 90, centre 16.5 below; 8 mm wide, 2 mm proud |

## The four bins

| Bin | Elements |
| --- | --- |
| **Keep as shape** | band; the skirt's hang and level hem (from the MD drape); the pocket face as a flat panel; both rings as solid frames |
| **Fake as shape** | the pleats: a fixed zigzag added onto the draped surface in Blender at assembly, laid out by the tailor's numbers above; the pocket as one flat panel with no inside |
| **Paint** | stitching on every fold edge, the band edges and round the pocket face; the pocket opening and its bar tacks; seam lines; the painted hem edge; both leathers (textures discussed at the texture stage) |
| **Drop** | the fold-unders of every pleat; the zip and the hook and eye; the band facing, stiffener and suede lining; the pocket back, lining, felt discs, backing rings, studs and nuts; the panel split; all allowances and skiving |

## Route for each part

| Part | Route | What it gets or does |
| --- | --- | --- |
| Skirt | **MD machinist**, no pleats | The tailor's panels with every fold-under removed: one plain flared skirt with the visible widths (82.3 round at the band, 125.8 at the hem) and the tailor's lengths, sewn to the band and draped on the figure. No folds, no pleat lines, no pocket. |
| Band | **MD machinist**, with the skirt | The tailor's band (front and back, outer only), so the skirt hangs from what really holds it. If it does not lie close on the drape, a body shell replaces it (a new sheet version). |
| Pleats | **Fake as shape**, at assembly (stage 8) | The zigzag on the drape: the 22 pleats and the pocket by the tailor's layout, folds standing out from the draped surface, stitched-shut zone flat. |
| Pocket face | **Direct modelling**, at assembly | A flat brown panel set into the pleat row on the drape, under pleat 13's fold. |
| Rings | **Direct modelling**, at assembly | Two frames on the pocket face, formed to it. |
| All of it | skinned at assembly | to the hips and thighs; then the human and elf walk, run and sprint pose checks (stage 9). |

## Open points (each needs your answer before approval)

1. **Fold depth of the fake pleats.** The real fold under each pleat is 3.0 cm; the fake only needs to read as
   pleats. Proposed: start shallow and judge it in the render at stage 9.
2. **Band.** Proposed: made in MD with the skirt, as above; a body shell only if the MD band does not lie close.
3. **Movement.** The tailor estimates a sprint needs about 150 round the hem, against 132 that real pleats give;
   fixed pleats give none. Proposed: skinned first; simulated cloth for the part below about 100 only if the sprint
   fails, and that would be a new sheet version.
4. **Before stage 6:** Marvelous Designer needs a restart by you; I start the dialog watcher.
