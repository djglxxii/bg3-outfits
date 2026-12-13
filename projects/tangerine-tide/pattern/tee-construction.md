# Tangerine Tide tee: construction (knit block)

Method (2026-12-12, the coordinator's change): a knit T-shirt block drafted from the body's measurements, front and
back alike and cut smaller than the body; the jersey's stretch takes the bust and Marvelous Designer's drape works it
out. The first draft (the body's surface taken off flat) is superseded: it put the bust into the flat pieces as shear
(a winged front armhole, side seams 27-30 mm apart). Made by `python tools/tangerine_tide_tee_pattern.py draft`;
numbers in tee-self-check.json, measurements in tee-measurements.json.

Fabric assumed: cotton jersey with about 5 % elastane, comfortable stretch 40-50 % across the grain, 20-30 % along it.

## Pieces (outer layer; outlines end at the fold of each turned edge)

| Piece | Cut | Size | Notes |
| --- | --- | --- | --- |
| front | 1 on the fold (CF) | 42.5 x 44.8 cm | the back's block + V, deeper armhole scoop (no extra length over the bust since drape v6b) |
| back | 1 on the fold (CB) | 39.3 x 44.8 cm | round back neck, 20 mm deep; swayback: the hem 7 mm higher at the CB |
| sleeve_L, sleeve_R | 1 + mirror | 35.5 x 14.9 cm | knit sleeve block, both cap halves one S-curve, cap height 83.6 |

Grain straight up each fold and each sleeve's centre; the stretch across. Front hem straight; the back hem rises 7 mm
at the CB (the swayback wedge, below), level when worn.
Turned under, not drawn: body hem 20 mm (to z 115.9), sleeve hems 15 mm (pieces.json), V and back neck 10 mm.

## Widths: the cloth's stretch round the body

Pattern girth at each height = the dress form's girth (the tape, bridged under the bust) / (1 + stretch), the keys
joined by a monotone curve; front half = quarter girth + 8 mm, back half = quarter girth - 8 mm at every height (the
front 52 % of the bust; the two side seams the same curve).

| Height | Tape | Form | Pattern | Stretch vs form | vs tape |
| --- | --- | --- | --- | --- | --- |
| bust 139.6 | 936 | 940 | 818 | 15.0 % | 14.5 % |
| stripe 1, 133.3 | 776 | 810 | 794 | 2.0 % | -2.3 % |
| underbust 132.0 | 729 | 777 | 769 | 1.0 % | -5.3 % (bridges) |
| stripe 2, 130.1 | 698 | 731 | 709 | 3.0 % | -1.6 % |
| stripe 3, 126.8 | 646 | 665 | 633 | 5.0 % | 2.0 % |
| waist 123.0 | 614 | 615 | 580 | 6.0 % | 5.8 % |
| hem band top 120.0 | 648 | 648 | 611 | 6.0 % | 6.0 % |
| waistband top 117.9 | 691 | 691 | 649 | 6.5 % | 6.5 % |
| hem 115.9 | 735 | 735 | 690 | 6.5 % | 6.5 % |

Largest stretch at any height (every 5 mm, hem to underarm): 15.1 %. Across back: 2 % in from the body's arc (half
156.8, 18 mm in from the shoulder point half way down the armhole); across front 6 mm narrower (150.8), the front
armhole scooped deeper.

## Seams

| Seam | Edges | Lengths (mm) |
| --- | --- | --- |
| 1, 2 side, hem to 134 | front side_lower to back side_lower | 204.0 / 204.0 |
| 1b, 2b side, 134 to underarm | front side_upper to back side_upper | 70.1 / 70.1 |
| 3, 4 shoulder | front to back | 97.9 / 97.9 |
| 5, 7 armhole front | front armhole to cap_front | 214.4 / 214.4 (cap ease 0) |
| 6, 8 armhole back | back armhole to cap_back | 187.5 / 187.5 |
| 9, 10 sleeve | underarm_front to underarm_back | 68.1 / 68.1 |

The side seam is still split at z 134 (a notch). Drape v6 (2026-12-12): the front's 10 mm of eased length is gone
(FBA_LEN 0), and both side seams are 8 mm shorter between the waist (z 123, nothing) and the underarm (8 mm), the
underarm point lowered on the flat and the armhole deepened to match (SIDE_TAKE), so the side is under light lengthwise
tension when the hem is held in the waistband. Swayback: 7 mm out of the centre back between the hem and z 128,
tapering to nothing at the side seams (SWAY_CB, SWAY_Z).

## Neck and shoulder (from the body, 2026-12-12; TT_Tee's wide scoop dropped)

Measured on the body: side neck point (where the neck's base ring is widest and the shoulder's top line starts)
x 55, z 157.1; shoulder point (where the shoulder's top turns down to the arm, the acromion's end) x 162, z 152.8,
20.5 mm further out than TT_Tee's, so the sleeve seam now sits on the shoulder's edge; neck base at the CB z 155.5.
Neck point 20 mm out from the side neck point along the shoulder line [mine; 15 asked, but this body's neck base is
only about 11 cm across]: the neck opening is 14.2 cm across on the body, 16.3 cm on the flat pieces (the back wraps
round). Shoulder seam 97.9 mm, 17.7 deg on the flat (19.3 deg on the body). The neck and shoulder points are placed on
the flat back where the back came off the body (its nearest grid triangle); the front's are the back's (the 10 mm
extra length they were raised by until drape v6a is gone). Back neck: one smooth cubic, 20 mm deep, square to the fold at the CB, leaving the neck
point at the V's angle to the shoulder seam (105.2 deg); that puts its CB edge at z 156.65 on the body,
about 11 mm up the neck from its base (at the neck base the depth would be about 32 mm). Armhole depth on the flat
164.9 mm (underarm to shoulder point; 156.9 before the side was shortened in drape v6c).

## Painted neck band

Blue, 20 mm wide square to the neck edge, all round the neck: along both V edges on the front and the back neck on the
back. Its inner edge meets each shoulder seam 20.7 mm (front) and 21.7 mm (back) from the neck point: 0.9 mm apart at
each shoulder. tee.json notes.painted_neck_band holds each piece's outer edge (the neck edge) and inner edge as
polylines in pattern coordinates (mm), +X neck point round to the -X neck point.

## V-neck

Straight edges on the flat piece from the neck points to the CF: 163 mm across at the top, 32.8 deg to the fold. The
painted band's point is at the centre front's length on the body from the hem to z 143.5, shortened by the V's stretch
allowance (V_LEN_ALLOW -0.034, tuned on the drape: drape v1 put the band point at 143.9 with 0): 285.2 mm up the fold
(was 295.2); the 20 mm band sits 20 / sin(32.8 deg) = 36.9 mm below the V point, so the V point is 322.1 mm up the
fold (was 332.1). On drape v4 (the v1-v4 avatar) the band point landed at 143.6 cm and the V point at 146.6; on drape
v5i (the bra form, 2026-12-12) at 143.2 and 145.8: the form's cleavage bridge lowers the V by about 4-6 mm; about
-0.027 would lift it back to 143.5. Drape v6 holds the hem at 115.9, which pulls the front down: v6a (-0.026)
142.95, v6b (no eased length) 143.30, v6c (-0.034, side 8 mm shorter) 143.16 band point, 145.74 V point; about
-0.045 would be next. The source's V is narrow and deep, starting at the neck's base and reaching the
chest above the bust: this matches it in kind.

## Sleeve

Width at the underarm line 355.4 (arm 314.6, +13 %, 6.5 mm off the arm); hem 317.3 (arm 270.2 at 106 mm along the
arm, +17.4 %, 7.5 mm off); centre length 149.0 from the new shoulder point; cap height 83.6 (66.7 until drape v6c: the
armhole, deepened 8 mm at the underarm, is now 402 mm round against a 355 mm sleeve; the cap is solved to it), sleeve
seam 68.1.

## Left and right

Each piece is built from one half and mirrored; mirror differences 0.00 mm.
