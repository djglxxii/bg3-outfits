# Garment review: Santa's Enchantress Choker

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-choker --stamp`.

## Design

- What it is, in plain words: a black velvet choker band 20 mm wide, a small velvet tab at the front holding a gold
  ring, a gold cup bell on a jump ring from it, a hook at the back.
- Its part of the costume: an optional Underwear item (also in Gloves and Choker); the costume makes sense without it.
- Could it be cut and sewn: yes: velvet ribbon over a stiffener, the tab a velvet strip folded over the band's lower
  edge and stitched, the ring and jump ring wire, the bell cast, a hook and bar at the back.
- Would a garment designer do it this way: yes (a bell choker, as the source).
- When she moves, what keeps each piece in place: the band by the hook round the neck; the tab stitched to the band;
  the ring through the tab's loop; the bell's own loop through the ring.
- Where each piece ends: the band 156.6 to 158.6 cm [pack neck band]; the bell hangs plumb 3 mm off the top of the chest.

## Fit

- Which pieces hang and which are skin tight: the band is fitted (1.5 mm off the largest of the heads' necks, leaning
  with the neck; Harlequin's recipe); the bell hangs.
- Where each hanging piece leaves the body: the bell hangs plumb from the ring, 3 mm off her chest. It is 0.7 of the
  skirt's bell (20 mm mouth, 18 mm tall): the full size could only clear her chest leaning 34 degrees (fresh eyes,
  pass 1; the user, 2026-12-15: "fix 1 and 2").
- What each skin-tight piece shows of the form under it: the band is a rigid ring.
- Ease, length and where the edges fall: band 387 mm round (the necks at the band 32.1 to 33.2 cm over the 31 heads).
- Each joint a piece crosses: the neck: the band follows the neck skin under it, averaged (Harlequin's).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Band | fitted ring | the hook at the back | under the tab at the front | 2.5 mm (velvet over a stiffener) | rounded, 0.8 mm | closed ring |
| Tab | on the band | stitched over the band's lower edge | over the band front and back, its loop under the edge | 0.8 mm, 4 mm wide | bound | 7 mm up the front, 4 mm up the back |
| Ring | hangs | through the tab's loop | in the loop | 0.8 mm wire, 5 mm inside | round wire | |
| Bell | hangs plumb | its top loop through the ring | clear of the chest by 8.4 mm | cast cup | rolled rim | 20 mm mouth |
| Band ends | | the hook and bar | open at the centre back, 1.2 mm apart | 2.5 mm | rounded, end caps | |
| Underlap | inside | runs on from the left-hand end | under the right-hand end, in the gap to the neck | 0.8 mm | | 15 mm past the join |
| Hook | rigid | its plate sewn on the right-hand end | crosses the join, curls round the bar's far side and back under it | 0.45 mm flat wire on a 0.4 mm plate | | |
| Bar | rigid | two feet sewn on the left-hand end | stands 1.3 mm off the band | 0.8 mm wire, 6 mm long | | |

## Opening

The band is open at the centre back; the hook lifts off the bar, and the underlap covers the join from inside.

## Loops (stage 4)

Human and elf idle, walk, run, sprint, sneak walk (stage4-choker-poses.json, after fix 1 and 2): nothing new in the
idles, walks and runs. The sprint: the back hook's plate (0.3 mm off the velvet) sinks into the band at the back
(human 2 triangles in 7 frames, elf 53 in 5); tried rigid, following the band point by point, a shorter plate further
off: not visible (under the hair, a fraction of a mm), left. The sneak walk (bent forward, head down): the chest comes
up through the bell (up to 21 mm): for the in-game check. Tried: the bell's weights 30% to the chest (the rings it hangs
by then twisted through each other).

## Independent review

### Fresh eyes, pass 1 (build v1, 26 renders), 2026-12-14

Faults: (1) the band is a closed ring: no break, overlap, hook or eye at the back (close-up only); (2) the bell leans
about 40 degrees forward, touching the chest at one point of its rim: would hang plumb or lie with its back along the
chest (shows at game distance in profile); (3) the tab's ends are not held: the outer end stands 1 mm off the band, the
inner runs into it (close-up); (4) the bell has no crown loop for the jump ring (close-up).
Could not judge: the band's edges, the band when the head turns, the smallest neck, the band at the neck (no head).
Sound: snug band, the hanging parts free, about 1 cm ease, at the base of the neck, the links interlock.
My notes: (3) close-section-front was rendered before the tab's legs were laid on the band's faces (only the tab
close-ups were re-rendered): the tab now lies 0.1 mm off the outer face and in the gap behind; (4) the bell has its
own top loop (the skirt bell's), through the jump ring (close-tab-and-rings-side-on); (1) the Harlequin choker's clasp
plate, the same, passed in game.
The user, 2026-12-15: "yes fix 1 and 2". Done in build v2: the band opened at the back with an underlap, a hook and a
bar; the bell at 0.7 size hangs plumb.

### Fresh eyes, pass 2 (build v2), 2026-12-15

Faults: (1) the hook lands on a flat plate with no eye or bar to catch; (2) the hook sits on the outside of the band,
a maker would put it inside or under an underlap (a small mark at the nape at mid distance); (3) the bell has no top
loop; (4) the tab's outer end stands off the band in the cut-away, its inner end runs into the band's lower edge;
(5) the plumb bell's back rim meets the upper chest (could show at game distance in the idle).
Could not judge: the flared lower edge on the neck, the back edge with the head tilted, the light rectangle inside at
the back, the band's material. Sound: close fit, the rings, the opening, the band's thickness and bevels.
My notes: (1) misread: the plate carries the hook, the bar is on the other end (close-hook-back); (3) misread: the bell's
own loop is there, small at 0.7 size; (4) stands: the cut-away still shows the outer leg off the band near its top;
(5) the build measures 3 mm, but sampled every third vertex, and the render shows the rim at the chest line;
the light rectangle is the underlap.
The user, 2026-12-15: "fix 5, leave the rest". Measured on every vertex the bell stood 3.65 mm off at rest (the side
view's chest line is the breast beside it); fixed as the reviewer offered, one link shorter: the jump ring gone, the
bell's own loop on the ring, 6 mm higher: 8.4 mm off her chest at rest; the sneak walk 7 frames (was 20), up to 18 mm.
Build v3.

### Fresh eyes, pass 3 (build v3), 2026-12-15

Faults (close-up only): (1) the tab's outer end lifts off the band's face at its tip, its inner end runs into the
band's lower edge; (2) the bell has no loop at its crown: the small ring only touches its point.
Could not judge: the band on the neck (no head), ease on the smallest neck, the back plate (eye or not), the band's
edges and thickness (the section cuts the tab), which parts are separate (the pieces renders show one colour), the chin
on the band. Sound: the band's height, the bell 8.4 mm clear and hanging straight, the rings, the opening.
My notes: (1) is pass 2's tab finding, left by the user; (2) half right: the loop is the bell's own, but it sits 0.05 mm
above the crown, not sunk into it, so it reads as loose (close-tab-and-rings-side-on); the skirt bell, approved, is
built the same way.
The user, 2026-12-15: "sink the loops, then move on to Gloves and Choker". The loop's wire sunk 0.5 mm into the tip on
all three bells (choker, skirt, stocking bells; cast as one piece: their only own crossings are loop into tip), the
skirt, boots and choker re-skinned; the loops unchanged apart from that contact (the skirt's walk and sprint numbers the
same as the backup's, santa-enchantress-pre-sunk-loops.blend).


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.

<!-- audited-meshes
HUM_F.glb 6865849047011ab10a58e5ddd84fd16117e482405cb4f96dc53c479dd491402d
-->
