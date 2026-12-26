# No. 23 | Correspondence between the six drawings

## Datums and scale

All physical coordinates below are millimetres, rounded to the nearest mm. Coordinates in parentheses marked px refer to the original raster, with x rightward and y downward. The origin along the car is the foremost splitter tip. Height is above the bottom of the tyre ink, excluding the ground shadow. Use one isotropic scale per orthographic drawing.

- Side left has x limits 27.78-2136.47 px and y limits 76.87-708.23 px. Multiply x minus 27.78 and 708.23 minus y by 2.25732564. Overall height is 1425.
- Top has x limits 29.82-1901.03 px and y limits 18.97-795.00 px. Multiply x minus 29.82 and y minus 406.985 by 2.54380855. Overall width is 1974. Positive transverse offsets point towards the near side in plan.
- For the side, the rearmost point belongs to the wing endplate. In plan the tail projection extends beyond the wing. Both extents are set to 4760 as requested. This choice accounts for part of the station drift, so do not distribute it by stretching a view.
- Follow wireframe-3.md. Take longitudinal stations and heights from side_left, transverse placement and plan outlines from top, section shape and face details from front and rear. Use front34 and rear34 for overlap, recess depth and remaining ambiguities. The four perspective views have no single physical scale.

## Station register and drawing conflicts

These are corresponding feature picks, including local extrema, rounded from the traces. Positive gaps put the top feature farther aft. Each row gives the size of the discrepancy under the shared end alignment. The side station governs unless the note below specifies a plan dimension. Sloping panels, overlaps and foreshortened features can contribute to these gaps.

| Feature | Side x px | Top x px | Side mm | Plan mm | Plan minus side mm |
|---|---:|---:|---:|---:|---:|
| Splitter tip | 27.78 | 29.82 | 0 | 0 | 0 |
| Bumper nose | 81 | 63 | 120 | 84 | -36 |
| Bonnet front lip | 99 | 119 | 161 | 227 | 66 |
| Bonnet pin | 227 | 206 | 450 | 448 | -2 |
| First vent centre | 407 | 361 | 856 | 842 | -14 |
| Second vent centre | 626 | 447 | 1350 | 1061 | -289 |
| Scoop leading opening | 494 | 336 | 1052 | 779 | -273 |
| Scoop aft foot | 731 | 561 | 1587 | 1351 | -236 |
| Front rim centre | 510.806 | 402.552 | 1090 | 948 | -142 |
| Front arch leading foot | 276 | 210 | 560 | 458 | -102 |
| Front arch trailing foot | 731 | 590 | 1587 | 1425 | -162 |
| Screen base at centre | 792 | 619 | 1725 | 1499 | -226 |
| Screen header at centre | 982 | 842 | 2154 | 2066 | -88 |
| Front door seam at shoulder | 883 | 696 | 1931 | 1695 | -236 |
| Mirror centre | 974 | 766 | 2136 | 1873 | -263 |
| Handle midpoint | 1342 | 1122 | 2967 | 2778 | -189 |
| Door rear seam at shoulder | 1381 | 1171 | 3055 | 2903 | -152 |
| Side scoop trailing edge | 1511 | 1308 | 3348 | 3251 | -97 |
| First pillar slot, front edge | 1460 | 1271 | 3233 | 3157 | -76 |
| Last slot, back edge | 1610 | 1422 | 3572 | 3541 | -31 |
| Rear rim centre | 1673.573 | 1481.596 | 3715 | 3693 | -22 |
| Rear arch leading foot | 1446 | 1281 | 3201 | 3183 | -18 |
| Rear arch trailing foot | 1887 | 1688 | 4197 | 4218 | 21 |
| Pipe forward mouth | 756 | 601 | 1644 | 1453 | -191 |
| Pipe aft mouth | 1456 | 1251 | 3224 | 3106 | -118 |
| Forward collar | 828 | 668 | 1806 | 1623 | -183 |
| Aft collar | 1368 | 1171 | 3025 | 2903 | -122 |
| Wing foot bolt, forward | 1950 | 1690 | 4339 | 4223 | -116 |
| Near endplate leading tip | 1964 | 1723 | 4371 | 4307 | -64 |
| Near endplate trailing tip | 2136.47 | 1886 | 4760 | 4722 | -38 |
| Rear bumper extremity | 2125 | 1885 | 4734 | 4719 | -15 |

## Transverse and vertical controls

Use the left and right endpoints of each plan pick when a feature is asymmetric. The listed y pairs are plan pixels. Height picks refer to the corresponding side feature. Widths are spans, including both sides where applicable.

| Feature and plan y picks (px) | Width or separation (mm) | Side height (mm) and matching face landmark |
|---|---:|---|
| Tyre extrema 19-795 | 1974 | Axle heights about 388 front and 390 rear. Use the widest tyre points below both arches. |
| Front flares 31-766, rear 35-765 | 1870 / 1857 | Front crest 861 and opening 777. Rear crest 890 and opening 797. Front and rear views show tapered lower lips. |
| Door skin 77-726 | 1651 | Sill 334, crease 791 and window base 994. Use the narrow section between the flares. |
| Mirrors 24-745 | 1834 | Shell about 973-1086 high. Align the stalks to the screen feet in front. |
| Bonnet pins 207-575 | 936 | Side pin crown 964. Match the round fittings above the lamps and the tethers across the lip. |
| Scoop shell 310-475, throat 328-460 | 420 / 336 | Crown 1102. Ramp begins on the bonnet ahead of the mouth. Use front for corner radii. |
| Windscreen outer 113-675, inside 124-661 | 1430 / 1366 | Base about 1028, header 1362. Match sloping pillars to the front opening. |
| Side window roof rails 171-602 | 1096 | Roof crown 1425 and gutter 1337. Use the rear section to round the shoulders. |
| Rear glass outer 210-575, inside 222-564 | 928 / 870 | Sloping roof from 1337 down to 1050. Rear shows the crossed cage behind the glass and the blade in front. |
| Pillar slot outer limits 142-648 | 1287 | Five slots on each visible bank. Side band about 1091-1260 high. |
| Side scoops 72-724 | 1659 | Upper rim 1001, lower edge 809. The deep rear wall is visible in front34. |
| Pipe near side 726-774 | 122 | Mouth centres 190 and 208. Collars straddle the straight barrel. |
| Wing blade 84-702, endplates 62-729 | 1572 / 1697 | Endplate upper and lower limits 1375 and 1140. Rear shows the span and front34 the small exposed end. |
| Bracket pivots 224-562 | 860 | Foot around 1021 high. Use rear34 for the pierced webs. |

## Face registration

Use these independent perspective picks in pixels, with x then y. Where the side or plan hides a face, these picks preserve the position within that face. A unique mm depth or scale cannot be recovered from these oblique projections.

| Face | Drawing landmarks (px) | Connection to scaled profiles |
|---|---|---|
| Front lights | Centres (265,566) and (1271,566), outer radii about 83 by 76 | Side lamp x 374 mm, height 619 mm. Recess sits behind the overhanging lip at height 750 mm. |
| Front grille | Outer x 361-1174, y 495-647. Inner x 383-1153 | Share the lamp recess floor and bumper top, about 511 mm high. |
| Front lower panel | Bumper y 636-713, intake x 244-1292 at y 711-769. Stays at (463,746) and (1073,746) | Bumper bottom 420 mm, dam bottom 244 mm, splitter underside 98 mm. Match the flare to the front of each arch. |
| Rear lights and cap | Left centres x 274,345,417. Right x 1119,1191,1262. All near y 551. Cap (768,552), radius about 63 | Match the triple lamps to the panel above the bumper. Use the central cap and top hinge without artwork. |
| Rear bumper and plate | Upper edge y 590 at ends and 627 centrally. Lower edge y 730. Plate cavity x 608-928, y 682-822 | Side bumper spans heights 441-639 mm. Align the cavity with the cap and centreline. |
| Diffuser boxes | x 295-582 and 954-1241. Fins near x 306,426,574 and 962,1110,1230. Lower tips y 910 | Side profile extends down to about 229 mm. Use rear34 for orientation under the valance. |
| Rear wing | Blade y 180-245, feet x 462 and 1074. Front view shows tips at x 253 and 1283 | Use plan span and foot separation. The apparent width changes with camera distance. |

## Conflicts and decisions

- The front and rear rim stations imply wheelbases of 2625 in side and 2745 in plan, a 120 mm gap. Retain the side rim stations. Using side tyre centres instead gives 2618, about 7 mm less. Side hub centres sit about 8 and 16 mm aft of the corresponding tyre centres. Keep the eventual wheels concentric.
- The fitted side tyre diameters are 790 by 778 front and 796 by 783 rear. The two axes differ by 12 and 13 mm. Use circular rolling diameters about 784 and 789. The narrow rim slivers in plan span about 458 and 469 along x versus about 517 and 521 in side, short by about 59 and 52. They are partly buried, so use side diameters.
- Front arch foot span is 1027 in side and 967 in plan, a 60 mm gap. Rear span is 996 versus 1035, a 39 mm gap. Use the side opening around each tyre and plan bulge widths.
- The screen centre run is 429 in side versus 567 in plan, a 138 mm difference. The door shoulder length is 1124 versus 1208, a gap of 84. Preserve side stations and heights, with plan curvature across each opening. Keep the rear glass inside the side roof slope.
- Scoop opening to aft foot is 535 versus 572, a 37 mm gap. The vent centres are about 494 apart in side versus 219 in plan, a 275 mm gap. The side vent picks are less distinct. Keep side stations and use top for the vent rectangles and scoop width.
- The pipe mouth spacing is 1580 versus 1653, a 73 mm gap. Collar spacing is 1219 versus 1280, a 61 mm gap. Use side spacing and plan offset. The far pipe has no equally exposed outline in plan. That is an occlusion ambiguity.
- The plate-to-plate wing width is 1697 in plan. Plan chord is 229 (x 1759-1849), and endplate length is 415 (x 1723-1886). The near side endplate spans 389, a 26 mm gap. The apparent side envelope including the far plate is 710, exceeding the plan chord by 481. Use the plan chord as specified in wireframe-3, with side height and aft position. The endplate projects 26 beyond the bumper in side but only 3 in plan, a difference of 23.
- The top tyre midpoint is y 407. The door skin midpoint is 401.5, the screen 394, rear glass 392.5, wing 395.5 and mirrors 384.5. These are about 14, 33, 37, 29 and 57 mm off the tyre axis respectively. Centre each paired span on a common axis when symmetry is intended. The JSON retains the offsets.
- Face images disagree in apparent wing width. It covers about 71% of the tyre envelope in front and 86% in rear, a 15 percentage point change. The rear image makes the elevated wing overlap the rear glass while the same blade clears the central front opening in front. These are perspective effects. Assigning an absolute mm discrepancy to them would require unprovided camera calibration. Repeated grid marks, lettering, stripes and paint edges supply no dimensions.

