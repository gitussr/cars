# Turbobreak exterior | Review 6, wheels

## Round 46 | Wheel assemblies

[Blender master](body.blend) / [Build script](build_body.py) / [Per-object counts](topology.csv) / [Source at this checkpoint](compare/round46/build_snapshot.txt)

High magnification, left to right **photo, v6, round 46**. Start with [rear 18](compare/round46/review_wheel18.png), [front 23](compare/round46/review_wheel23.png) and [detail 20](compare/round46/review_wheel20.png). The crops use the same sub-frustum for both models. The original photographs are enlarged from their 736 by 981 frames. The comparison camera for 20 is separate from the eight scene cameras.

### Final review files

[Six wheel comparisons](compare/round46/wheels.png) / [Eight full frames](compare/round46/review_sheet.png) / [Numerical checks](compare/round46/verified.txt) / [Raw alpha checks](compare/round46/coverage.txt)

The rows in the wheel sheet are [18](compare/round46/review_wheel18.png), [20](compare/round46/review_wheel20.png), [23](compare/round46/review_wheel23.png), [17](compare/round46/review_wheel17.png), [13](compare/round46/review_wheel13.png) and [07](compare/round46/review_wheel07.png). The strip assembly checks the reference and v6 pixels against the round 39 files and the last column against this round's rendered arrays. Final reflected bands are in [18](compare/round46/review_stripe18.png) and [20](compare/round46/review_stripe20.png).

### Remaining differences in order of importance

1. The spoke shoulders have a wider, more regular flare than my picks. The bright tips on the inside of the lip are particularly regular in 18. The sidewall has less of the hard white sheen seen on the photographic shoulder. The rear tyre sits about six pixels lower at the centre of the footprint in 18. I kept the fitted cameras and the prescribed centres and dimensions.
2. Less of the front brake is visible through the upper openings in 23 and 07. The brake in 20 has three main red areas like the reference, with smoother edges. The vent count and shapes of the hidden carriers are estimates. The rear brake is closer to the red area in 18 but its two exposed covers still read separately.
3. The cut edges have more contrast than v6, with lower peak highlights than the photos. The painted door just forward of the rear wheel in 18 is substantially lighter than in the photo. Its material and the lights are untouched. The unbranded centre intentionally lacks the bright emblem. The arch surface and tread are cleaner and more uniform than the reference. The 20 crop matches the hub more closely than the upper edge of the arch and the marker.
4. The rig test checks parenting and motion. It does not certify clearance at full steering lock, mesh closure or game engine performance. There are hidden intersections and open backs. The high-resolution tyres account for 39,104 casing quads per instance before rings and lettering.

### Saved scene

[wheel_check.py](wheel_check.py) reopened the master. The [counts](topology.csv) cover **915 mesh objects, 370,856 quads, zero triangles and zero n-gons**. Counting shared data just once gives **156,370 quads**. There are 73 linked parts per corner in addition to the three fixed arch pieces. The greatest measured departure from planarity on either spoke was under 0.05 micrometres. The cage still measures 5.410 by 2.060 by 1.938 m without the mirrors. The nominal casing radius is 418.8 mm and width is 285 mm. Fine embossed relief stands proud. The contact length within 0.1 mm of ground ranged from 93.3 to 93.7 mm at rest and after 0.72 rad of added spin. The front uprights were also turned 0.18 rad in memory. Calipers followed steering and stayed fixed under spin.

All 632 objects outside the rolling stock collection matched the incoming transforms. The check also compared mesh coordinates, face indices, subdivision levels, material names, lights and camera optics. The build source before and after collection 05 matches v6 byte for byte apart from the default iteration number. The eight round 38 photo pairs match the v6 copies byte for byte.

### Image measurements

I used the original outline polygons, filled mask and union error in [compare.py](compare.py). [Raw v6](compare/round38/metrics.json) and [final](compare/round46/metrics.json) counts give a mean of **4.1012% to 4.0847%**. No view regressed. The changes are small relative to tracing uncertainty.

|Frame|Boundary|v6 %|46 %|Change in mismatched pixels|
|---|---|---:|---:|---:|
|[03](compare/side_03.png)|[Trace](compare/overlay_03.png)|4.5558|4.5487|-15|
|[07](compare/side_07.png)|[Trace](compare/overlay_07.png)|5.0786|5.0613|-34|
|[13](compare/side_13.png)|[Trace](compare/overlay_13.png)|4.4271|4.4041|-38|
|[15](compare/side_15.png)|[Trace](compare/overlay_15.png)|3.3908|3.3681|-74|
|[17](compare/side_17.png)|[Trace](compare/overlay_17.png)|3.9509|3.9297|-40|
|[18](compare/side_18.png)|[Trace](compare/overlay_18.png)|3.3718|3.3669|-15|
|[19](compare/side_19.png)|[Trace](compare/overlay_19.png)|4.6597|4.6356|-49|
|[23](compare/side_23.png)|[Trace](compare/overlay_23.png)|3.3747|3.3629|-35|

All eight final alpha channels matched round 45 byte for byte. For the leak test I projected the wheel plane at 110 mm outboard. I sampled the disc from 10 to 300 mm radius and the upper arch at 432 to 454 mm radius, deduplicating image pixels within each region. None of the 84,592 samples in seven views fell below half alpha in the raw renders. The same test found four transparent rim pixels in v6, all in 13. This checks camera sightlines, not the paths of indirect light.

The [review script](wheel_review.py) measures display luma from 0 to 255 within a fixed ellipse annulus and an adjacent paint rectangle for each view. Each cell gives the wheel mean, paint mean and 95th percentile within the wheel. This includes openings and brake parts. In 13 the wheel mean is close to the photo. In 17 the wheel is darker relative to the paint. In 23 it is lighter relative to the paint.

|Photo|Reference|v6|46|
|---|---|---|---|
|13|78 / 52 / 186|72 / 55 / 135|78 / 55 / 164|
|17|83 / 86 / 186|73 / 85 / 139|74 / 85 / 158|
|23|72 / 86 / 183|68 / 76 / 144|69 / 76 / 160|
|07|66 / 90 / 174|68 / 102 / 138|70 / 102 / 154|
|18|96 / 11 / 206|73 / 50 / 143|71 / 50 / 171|

For a brake visibility check I counted pixels where R exceeds 55, twice G and 1.5 times B in the same original-frame rectangle. This responds to brightness and paint colour as well as exposed area. The photo of 20 is judged from the crop.

|Photo|x,y and width x height|Reference|v6|45|46|
|---|---|---:|---:|---:|---:|
|18|395,687 + 55 x 62|106|463|389|133|
|23|143,643 + 39 x 90|460|102|161|202|
|17|443,661 + 26 x 82|64|46|48|72|
|13|298,639 + 37 x 72|199|122|170|230|
|07|258,640 + 32 x 98|235|42|63|93|

### Reproduction

Use the bundled executables from the project root. The rolling stock is built directly in build_body.py. [wheel_fit.py](wheel_fit.py) reproduces the measurements and auxiliary camera. [wheel_view.py](wheel_view.py) accepts clay, stripe or wheel in a fresh process. Round 39 supplies the v6 columns for new comparisons. Use an unused round number to preserve this review. A normal build replaces the active master and topology table.

~~~powershell
$b = './tools/blender/blender-4.5.18-windows-x64/blender.exe'
$p = './tools/blender/blender-4.5.18-windows-x64/4.5/python/bin/python.exe'
$n = 47
New-Item -ItemType Directory "work/body/compare/round$n" -ErrorAction Stop
& $b --background --factory-startup -t 3 --python-exit-code 1 --python work/body/build_body.py -- $n
Copy-Item work/body/build_body.py "work/body/compare/round$n/build_snapshot.txt"
foreach ($v in '03','07','13','15','17','18','19','23') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/single.py -- $n $v
}
foreach ($mode in 'clay','stripe','wheel') {
  foreach ($v in '18','20','23','17','13','07') {
    & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/wheel_view.py -- $n $mode $v
  }
}
& $p -B work/body/compare.py $n
& $p -B work/body/wheel_review.py $n
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/wheel_check.py -- $n
~~~

### Changes

One set of local meshes supplies all four wheels. The paired blades use two planar bevel profiles meeting along a raised spine. The ridge changes direction at the outer shoulder. The narrow edge, undercut, flange and two inner steps enclose a dark barrel. The new hub has six perforated sectors, recessed hex heads and a plain convex cap. The wheel finish uses darker violet graphite, a coat and separate cut edges with a small emissive fill. Neither the body paint nor the studio changes for this comparison.

Each ventilated disc has two friction surfaces, 44 swept vanes and a dark bell. The rear uses a smaller disc and red piston covers in a dark carrier. The front has a longer red housing with three lobes, joining ribs and a pad seam. There is a fixed dust shield behind the barrel and a separate back and two returns inside each arch. The tyres have four continuous channels, 104 groups of fine transverse cuts, a rounded shoulder, moulded rings and a generic 285/40 R24 code. No badge was added.

### Installed shape in 18

The top pair in the saved cage has 30.4 mm across the bevels at the 103 mm station. The flange ends reach 81.8 mm at the 303 mm station. I allowed extra width for the outer flare after the first clay view looked narrow. The original picks span about 66 mm of visible face there. These are different boundaries. The two spine turns project near (374.9,658.6) and (341.3,663.9). Their distances to the picks are 1.53 and 1.44 px. The root edges miss by 1.63 to 3.38 px, the rim edges by 0.74 to 4.38 px and the lug centres by 0.51 to 1.10 px. The left and right blades sit at 22.9 and 52.1 degrees in the first sector, with 60 degree repeats. The offsets within the profile vary along the radius.

## Round 45 inspection

[Photo, v6 and new rear wheel](compare/round45/review_wheel18.png) / [Front detail](compare/round45/review_wheel20.png) / [All eight views](compare/round45/review_sheet.png) / [Checks](compare/round45/verified.txt)

The mean external mismatch fell from 4.1012% to 4.0847%. All eight silhouettes improved. The gains are small compared with uncertainty in the original hand traces. I also checked red coverage inside the brake region of each original frame at native resolution. In 18 there were 106 qualifying pixels in the photo, 463 in v6 and 389 in this build. In 23 the counts were 460, 102 and 161 respectively. The rear still showed too much painted hardware and the front needed more. The crop of 18 shows the centring and the sharp ridge ends most clearly.

## Measurements before model changes | Round 39

[Photo picks and calculations](wheel_fit.py) / [18 enlarged](compare/round39/picks.png) / [Six sectors averaged for inspection](compare/round39/fold.png) / [v6 detail 20](compare/round39/review_wheel20.png)

I used the scan index and the files named by cameras.json. The supplied first image is indexed as 19, the rear three-quarter. The square-on rear view in the earlier wheel plate is 18, filename starting dd15097d. Round 39 contains new v6 crops from the saved backup. No changes to the master at this point.

In 18 I count **12 spokes around 12 openings**, six pairs repeating every 60 degrees. Angles start aft (+Y) and increase towards +Z. I intersected camera rays with wheel-face planes, allowing the hub pick to recenter the measurement of angles. The errors below are distances to the design targets projected through the original camera, without that image correction. These are pre-build estimates, not measurements of a finished mesh. Coordinates are original pixels from upper left. Edge uncertainty of one or two pixels is several mm here.

|Feature|Photo x,y in order|Target in wheel coordinates|Distance in px|
|---|---|---|---|
|Cap centre|369,726.4|82 mm outboard|0.65|
|Lugs|388,723.4 / 376,709 / 357.2,712 / 350.2,728.6 / 362.2,743.4 / 381.4,741.4|69 mm radius, phase 7.15 degrees, 76 mm outboard|0.74 / 0.52 / 0.65 / 0.94 / 1.03 / 1.09|
|Top pair root edges|371.6,699 / 363.6,699 / 360,700.6 / 352.6,704.4|103 mm radius, 82.5 to 98.5 and 98.5 to 114.5 degrees|0.40 / 0.67 / 3.82 / 4.21|
|Same pair rim edges|382.8,645.4 / 364.4,644.8 / 345.2,646.4 / 328.4,653.6|305 mm radius, 80.5 to 92.5 and 104.5 to 116.5 degrees|1.91 / 1.36 / 1.25 / 0.80|
|Ridge turns|373.4,659 / 340.4,665|252 mm radius, 86.5 and 110.5 degrees|1.99 / 2.26|

At about 278 px/m the measured visible widths are 28.8 and 29.9 mm at the roots and 66.2 and 65.7 mm near the rim. The two outer midlines are about 25 degrees apart, then 35 to the following pair. The root picks include bevels and a dark join. The left root pick is less certain. Red shows near (416,718) behind the rear wheel and around (312,567) and (163,695) in 20 and 23, all on the aft side. The front caliper spans more openings. The backs and exact brake dimensions are estimates.

[Detail camera 20](wheel20.json) uses a separate least-squares fit to the hub and exposed rim, with weaker tyre and body cues. It is only used for previews. No original camera changed. Projecting an 82 mm cap offset gives the following check.

|Photo|Pick|Predicted|Error px|
|---|---|---|---:|
|23|200,698|194.71,702.76|7.12|
|07|304,697|300.27,694.67|4.40|
|17|432,695|430.18,692.57|3.04|
|13|283,680|283.15,679.58|0.45|
|20|371,567|372.10,567.43|1.18|

## Controls and inspections

Every corner has a local hub origin. Left is +X and right is -X. Both fronts use Y = -1.5355 and X = +/-0.8685 m. Both rears use Y = +1.5355 and X = +/-0.8650 m. All four centres are at Z = 0.4188 m.

- Turn **Steer • Front.L** and **Steer • Front.R** about local Z. The rear parents are **Upright • Rear.L** and **Upright • Rear.R**. Move these four parents for suspension travel.
- Add wheel rotation to local X of each **Spin •** child. The initial front angle is -19 degrees. The rotor, rim, lugs, cap and tyre follow it. Mirroring is on the mesh children. The four Spin axes have the same sign.
- Calipers, shields and hidden load lattices follow their upright. Tread passes through a stationary lattice at the ground. A runtime without Blender lattice evaluation will need its own contact deformation. The wheelhouse backs and returns stay with the body.

[Clay 18](compare/round41/review_clay18.png) and [clay 23](compare/round41/review_clay23.png) follow the [first clay 20](compare/round40/review_clay20.png). The reflection tests [18](compare/round41/review_stripe18.png) and [20](compare/round41/review_stripe20.png) use procedural bands in the reflected direction. The straight blade faces carry unbroken bands up to the deliberate change of slope. Fine rings in these diagnostic renders alias. A numerical check of every spoke quad measures distance of its fourth vertex to the plane of the first three. [Round 43 tests](compare/round43/verified.txt) also exercised steering and wheel rotation after reopening the file.

## Working saves

[Round 40](compare/round40/build_snapshot.txt) saved both the source and scene. Linked the wheel assemblies and fitted the hub, spoke profiles, stepped rim, brake plates, tread and arch backs. Initial form check in clay.

[Round 41](compare/round41/build_snapshot.txt) saved both the source and scene. Clay showed a broad centre and narrow shoulders. Reversed the hook towards the paired blade, widened the ends, trimmed the hub, opened out the pockets, reduced rear caliper exposure and corrected the right side size marks.

[Round 42](compare/round42/build_snapshot.txt) saved both the source and scene. The broad faces held straight stripes. Balanced the alternating opening widths seen in clay and applied the first graphite and machined metal finishes.

[Round 43](compare/round43/build_snapshot.txt) saved both the source and scene. Set front resting phase from the six nuts in 20. Raised the calipers aft, differentiated the rotor lands, added a barrel step and brightened only the cut edges. Cut finer staggered secondary sipes into the tread.

[Round 44](compare/round44/build_snapshot.txt) saved both the source and scene. The bottom-band test found losses of 5 to 45 pixels in six views along the outer shoulder. Rounded the transition between the sidewall and belt, refined the load lattice and adjusted the relief, cap dome and cut faces.

[Round 45](compare/round45/build_snapshot.txt) saved both the source and scene. Matched the rear rotor to the smaller caliper, set the carrier behind the disc, defined the pad joints and finished the outer tyre moulding. The round 44 probes had a near tie in 03 and gains in the other seven.

[Round 46](compare/round46/build_snapshot.txt) saved both the source and scene. Reduced the exposed rear red area to the piston covers. Enlarged the front casting around the larger rotor, cut a bridge seam, and moved it farther up the aft side. No changes to the rim, tyre or body.

---

# Turbobreak exterior | Review 5, lamp corners

## Round 38 | Headlight corner

[Saved master](body.blend) / [Source](build_body.py) / [Quad counts by object](topology.csv) / [Four comparisons](compare/round38/corners.png)

[Beauty detail](compare/round38/beauty.png) / [Whole-car comparisons](compare/round38/review_sheet.png) / [Installed points](compare/round38/installed.md)

Each group shows **photo, v5, round 38** from left to right. The old and new crops use the same camera rays and pixel scale. The earlier v5 renders are in round 26. The v5 full-frame plates match round 24 byte for byte.

|View|High magnification|Before optics|Stripe test before optics|Installed bar, top to bottom in pixels|Photo tilt|Model tilt|
|---|---|---|---|---|---:|---:|
|03|[Front](compare/round38/review_corner03.png)|[Clay](compare/round35/detail_clay03.png)|[Bands](compare/round35/detail_stripe03.png)|[122.94,547.37 to 124.04,658.03](compare/round38/audit03.json)|+0.75?|+0.57?|
|07|[Right](compare/round38/review_corner07.png)|[Clay](compare/round35/detail_clay07.png)|[Bands](compare/round35/detail_stripe07.png)|[378.31,580.91 to 386.35,677.06](compare/round38/audit07.json)|+3.87?|+4.78?|
|17|[Left](compare/round38/review_corner17.png)|[Clay](compare/round35/detail_clay17.png)|[Bands](compare/round35/detail_stripe17.png)|[348.24,584.38 to 342.92,677.82](compare/round38/audit17.json)|?3.42?|?3.26?|
|23|[Detail](compare/round38/review_corner23.png)|[Clay](compare/round35/detail_clay23.png)|[Bands](compare/round35/detail_stripe23.png)|[316.02,550.63 to 328.97,685.46](compare/round38/audit23.json)|+4.51?|+5.49?|

The largest absolute lean difference was **0.97?** using unrounded measurements. [lamp_audit.py](lamp_audit.py) projects the central ridge of the luminous extrusion at the upper and lower ends, using the original pinhole matrices. It also checks the opposite side in 17 and 23. With the clear cover and internal optics hidden on that side, **8,960 core samples and 1,536 cover samples per view** all projected onto solid geometry. This tests containment of the projected lamp, not physical clearance between all internal parts.

### What changed

The nearly straight vertical return is the intersection of two planes. A cut in the front wing terminates against it. The inner cheek now follows the straight side of the louvre surround. The housing has two stepped borders and a recessed back approximately 31 mm behind the aperture in Y. The neighbouring well carries 12 transverse vanes inside a separate bevelled perimeter. The leading header follows the crown shut line. The upper blade has a clipped end, stepped crown, smoked window, thin second rail and a faceted visor. A broad flat shelf ends in a diagonal and a short fold into the arch.

Each side has one opal bar, a folded clear sheet, 45 transverse guide prisms and nine individual clipped-square reflector cups. The bottom six use forward-directed emission about the car's ?Y axis. The top three have a broader spread. The optics are an appearance model. None uses a photograph, view-specific texture or light-card adjustment. The graphite brow and landing have the same 0.044 roughness as the adjacent gloss trim. The original studio, black paint, camera fits, body dimensions and blank branding areas remain in place.

### Remaining differences, worst first

1. **Ledge and pocket location.** The shelf has a single broad face, but its ends do not follow all the picks. [Installed cage measurements](compare/round38/installed.md) put the outer front fold 25.32 pixels from the 23 pick and the inboard join 25.16 pixels from the 03 pick. The elbow is 17.05 pixels inboard of the 03 mark and within 5.20 pixels in the other three views. Moving the join and ledge forward to the free fit would widen the far silhouette. These errors include uncertainty about which corner to pick in the dark transitions.
2. **Front placement.** In 03 the centre of the near bar lies about 6 pixels inboard. Its head is also 3.4 pixels low. The endpoint distances are 7.27 and 6.04 pixels. Moving the entire lamp to the independent fit would let the opposite side extend past the reference in 17 and 23. The far light is much less visible in the obliques than in the photos. The near endpoints miss by 1.39 and 1.64 pixels in 17, 0.63 and 3.48 in 23, and 1.94 and 2.77 in 07.
3. **Reflections and transitions.** The old branching white reflection across the surround is gone. A rectangular studio reflection remains on the inner face under the blade in 07 and 17. The outside return catches a pale tapered band in 23. The sharp folds read more angular than the small radii on the real part. The outer end of the ledge and the short underside next to the intake still show distinct facets. The shelf is darker and the photographic hotspot by the arch is absent.
4. **Optics.** The top three units remain easier to count than in the photographic glare. The lower six have more regular sparkles. The transverse fluting and paired blade highlights are more even. Photo 20 was used to judge detail only. The closer render uses the calibrated 23 camera.

### Saved scene and inspections

[Close beauty render](compare/round38/beauty.png) / [All eight views](compare/round38/review_sheet.png) / [Installed point errors](compare/round38/installed.md) / [Raw fitted points](lamp_points.json)

The rebuilt master contains **783 meshes and 209,128 quads**, with zero triangles or n-gons. The cage excluding mirrors remains 5.410 m long, 2.060 m wide and 1.938 m high. [verify5.py](verify5.py) checked the saved file against the topology table, eight camera transforms, 151 mirrored pairs, sightlines along both amber side markers, the build snapshot, published plates and the unrounded outline targets. It found 522 identical shared cages and transforms in the read-only v5 comparison. The front bumper adjustment is confined to Y on the upper ends with |X| above 0.68 m and Z above 0.544 m. The front wings differ along the leading contact with the surround. The bonnet, bumper centre, side panels, wheels and rear retain their original geometry. This is a collection of quad surfaces with some open backs and hidden overlaps. The counts do not establish a closed solid.

The final shell checks lift out the optical inserts. The stripes use the reflected direction on paint, polished fascia and graphite. The broad outer return and inner cheek show continuous straight or gently changing bands. Tight patterns remain at the small radii around the blade tip, the arch bead and lower wing joint. In the colour view the studio wall still appears on the face above the vanes.

|Final diagnostic|03|07|17|23|
|---|---|---|---|---|
|Shell beside reference|[Front](compare/round38/detail_shell03.png)|[Right](compare/round38/detail_shell07.png)|[Left](compare/round38/detail_shell17.png)|[Detail](compare/round38/detail_shell23.png)|
|Reflections|[Front](compare/round38/detail_stripe03.png)|[Right](compare/round38/detail_stripe07.png)|[Left](compare/round38/detail_stripe17.png)|[Detail](compare/round38/detail_stripe23.png)|

The fresh whole-body inspections are in round 38. [Front clay](compare/round38/clay_front34.png) / [Rear clay](compare/round38/clay_rear34.png) / [Side clay](compare/round38/clay_side.png) / [Overhead clay](compare/round38/clay_top.png) / [Quad cage](compare/round38/wire_front34.png)

### Silhouette check

[Original counts](compare/round24/metrics.json) / [Round 38 counts](compare/round38/metrics.json). I kept the original 736 ? 981 hand traces, camera transforms and render settings. [compare.py](compare.py) thresholds the transparent render at 128/255, fills enclosed holes, and divides pixels in exactly one mask by the area of their union. This measures the outside of the car. It cannot detect a misplaced internal lamp detail. Six views improved, the alpha channels in 15 and 18 matched byte for byte, and the mean fell from 4.112% to 4.101%. The changes are small compared with tracing uncertainty.

|Frame|Outline|v5 %|Round 38 %|Change in mismatched pixels|
|---|---|---:|---:|---:|
|[03](compare/side_03.png)|[03](compare/overlay_03.png)|4.565|4.556|?21|
|[07](compare/side_07.png)|[07](compare/overlay_07.png)|5.091|5.079|?24|
|[13](compare/side_13.png)|[13](compare/overlay_13.png)|4.433|4.427|?9|
|[15](compare/side_15.png)|[15](compare/overlay_15.png)|3.391|3.391|0|
|[17](compare/side_17.png)|[17](compare/overlay_17.png)|3.962|3.951|?21|
|[18](compare/side_18.png)|[18](compare/overlay_18.png)|3.372|3.372|0|
|[19](compare/side_19.png)|[19](compare/overlay_19.png)|4.685|4.660|?53|
|[23](compare/side_23.png)|[23](compare/overlay_23.png)|3.401|3.375|?75|

### Reproduction for review 5

Use the bundled tools from the project root. Choose a fresh number for a new pass. The normal build replaces the active master and topology table. During development [checkpoint.py](checkpoint.py) built a temporary candidate and replaced the working files only after Blender completed successfully. All diagnostic changes occur in memory. The historical reference crops are in round 26.

~~~powershell
$b = '.\tools\blender\blender-4.5.18-windows-x64\blender.exe'
$p = '.\tools\blender\blender-4.5.18-windows-x64\4.5\python\bin\python.exe'
$n = 39
& $b --background --factory-startup -t 3 --python-exit-code 1 --python work/body/build_body.py -- $n
foreach ($v in '03','07','13','15','17','18','19','23') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/single.py -- $n $v
}
Copy-Item work/body/build_body.py "work/body/compare/round$n/build_snapshot.txt"
foreach ($v in '03','07','17','23') {
  foreach ($mode in 'shell','stripe','lamp') {
    & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/lamp_view.py -- $n "$mode$v"
  }
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/lamp_audit.py -- $n $v
}
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/lamp_view.py -- $n beauty20
foreach ($v in 'clay_front34','clay_rear34','clay_side','clay_top','wire_front34') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/inspection.py -- $v $n
}
& $p -B work/body/compare.py $n
& $p -B work/body/review5.py $n
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/installed.py -- $n
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/verify5.py -- $n
~~~

## Measurement checkpoint before modelling

I marked the near lamp in each original image, using the image-left lamp for 03. Pixel origin is the top left. The housing follows the main bezel outside the clear cover. The rib frame is a separate outline. The ledge elbow is where the forward lip turns towards the pocket. Dark junctions and flare make these picks approximate. [Method and picks](lamp_fit.py) / [Solved points in metres](lamp_points.json).

I mirrored X for 03, 07 and 23, then minimized summed squared image distances with the four fixed pinhole cameras. All four observations have equal weight. Each image cell gives the measured x,y and the Euclidean reprojection error in pixels after the slash. XYZ is for the positive X side.

|Landmark|03|07|17|23|X, Y, Z in m|RMS px|
|---|---|---|---|---|---|---:|
|Outer head|110,534 / 0.79|358,571 / 1.37|363,578 / 7.52|280,532 / 5.69|0.9793, -2.0959, 1.0815|4.78|
|Inner head|141,551 / 1.65|400,584 / 0.28|325,590 / 2.99|345,555 / 1.66|0.8466, -2.2311, 1.0252|1.90|
|Upper bend|144,558 / 3.27|404,592 / 0.56|321,597 / 3.32|350,566 / 2.43|0.8347, -2.2427, 0.9942|2.65|
|Lower bend|149,630 / 2.35|411,652 / 0.52|317,657 / 3.01|361,650 / 1.45|0.8153, -2.2674, 0.7308|2.06|
|Inner foot|130,663 / 1.35|396,680 / 1.28|330,681 / 2.42|344,687 / 1.81|0.8852, -2.2666, 0.6199|1.77|
|Outer foot|107,661 / 0.56|373,681 / 0.60|350,682 / 5.26|309,692 / 3.01|0.9776, -2.2233, 0.6163|3.06|
|Bar top|116.5,544 / 1.49|378,579 / 0.68|347,585 / 2.14|316,550 / 0.90|0.9419, -2.2060, 1.0493|1.42|
|Bar base|118,658 / 2.12|384.5,675 / 0.93|341.5,677 / 2.59|326.5,683 / 1.88|0.9326, -2.2437, 0.6377|1.98|
|Blade tip|114,512 / 0.62|347,551 / 0.90|377,554 / 1.24|268,505 / 1.47|0.9776, -2.0143, 1.1615|1.11|
|Ribs head|149,553 / 3.69|410,587 / 3.52|313,594 / 2.86|368,560 / 1.97|0.8127, -2.2844, 1.0162|3.08|
|Ribs heel|159,637 / 1.47|430,656 / 0.73|299,659 / 0.84|390,657 / 1.93|0.7692, -2.3457, 0.7203|1.33|
|Ribs foot|135,666 / 0.58|416,682 / 2.94|318,685 / 1.53|368,695 / 1.30|0.8572, -2.3469, 0.6157|1.81|
|Ledge outside|97,659 / 1.96|350,682 / 2.36|373,685 / 4.19|280,695 / 0.59|1.0315, -2.1376, 0.6004|2.61|
|Ledge front|100,675 / 1.35|355,691 / 6.21|368,694 / 1.02|297,710 / 3.62|1.0147, -2.1788, 0.5586|3.69|
|Ledge elbow|141,681 / 0.28|432,693 / 4.01|293,698 / 2.58|403,711 / 0.98|0.8217, -2.4573, 0.5823|2.44|
|Ledge high|160,639 / 1.06|432,655 / 2.46|296,658 / 0.77|398,655 / 1.58|0.7627, -2.3658, 0.7253|1.60|
|Pocket join|154,657 / 1.64|446,672 / 0.72|279,672 / 5.16|414,677 / 2.65|0.7700, -2.4644, 0.6771|3.04|

Signed tilt from vertical, top to bottom, positive to image right.

|View|Photo|Free fit|
|---|---:|---:|
|03|+0.75°|+1.10°|
|07|+3.87°|+4.11°|
|17|-3.42°|-2.55°|
|23|+4.51°|+4.68°|

## Build checkpoints

1. Round 26 records the original v5 corner using the same magnified frusta as the upcoming clay and colour tests. No model changes at measurement time.

[Round 27](compare/round27/build_snapshot.txt) saved both the source and scene. Built the plain shell from the free fit with the pipe shifted inward and rearward to limit far-side overhang. Added an angular stepped aperture, louvre pocket, blade and a first ledge. No optics yet.

[Round 28](compare/round28/build_snapshot.txt) saved both the source and scene. Clay 27 showed the bumper lip crossing the bottom of both wells. Recessed the local upper ends behind the new housing and landing, leaving the bumper centre and wing intact. Widened the rib pocket and made the landing planar.

[Round 29](compare/round29/build_snapshot.txt) saved both the source and scene. Seated the diagonal against the pocket, added its underside, set back the narrow sill and relieved the inner bezel. Rechecked the blank planes before fitting any glass.

[Round 30](compare/round30/build_snapshot.txt) saved both the source and scene. Widened the louvre aperture, replaced the S-shaped paint cut with a straight edge and two planes, and made a single planar landing. Refit the header to the crown, split the blade into tiers and folded the brow. Clay only.

[Round 31](compare/round31/build_snapshot.txt) saved both the source and scene. Ray tests traced the wedge across the landing to the old painted heel. Set back only its top, flattened the main opening in plan, deepened the louvre return and resampled the blade steps. Rechecked the four clay views and cropped silhouettes.

[Round 32](compare/round32/build_snapshot.txt) saved both the source and scene. Adjusted the vanes and the inner-facing plane against the measured corners and far-side projections, closed the brow end and eased the return near the seam. The lamp floor is still empty.

[Round 33](compare/round33/build_snapshot.txt) saved both the source and scene. Returned the two ends of the ledge, inclined the flat face upwards and added a narrow rolled seat under the cover. The lower well now comes forward slightly, leaving the top under the brow.

[Round 34](compare/round34/build_snapshot.txt) saved both the source and scene. Clipped the outer corner of the landing closer to the vertical guide and folded its end into the arch instead of extending the flat face around the whole corner.

[Round 35](compare/round35/build_snapshot.txt) saved both the source and scene. The outer return was straight under stripes, but the grille-side sheet broke the bands at every transverse subdivision. Defined its inner edge in the plane of the louvre rim. Relieved the last boundary loops on the paint side, returned the joint and refined the lower projection.

[Round 36](compare/round36/build_snapshot.txt) saved both the source and scene. After the four clay and stripe checks, added the stepped trim, folded cover, white light pipe, clear fluted edge, nine individually cut square projector cells, smoked blade window and its two edge rails. Retained the v5 lights, paint and gloss fascia.

[Round 37](compare/round37/build_snapshot.txt) saved both the source and scene. Narrowed the light pipe, cut brighter ridges into the clear guide, added a forward emission lobe to the lower cells and separated the graphite landing finish. Eased the wing contact, refined the brow and restored the v5 pocket inset below the ledge, which had inherited the apron setback in a previous build.

[Round 38](compare/round38/build_snapshot.txt) saved both the source and scene. Replaced square patches in the three upper emitters with smaller staggered facets. Rebuilt the brow as a ruled visor, flattened its inboard cap and gave the landing a fine edge return.

---

# Turbobreak exterior | Review 4

[Saved scene](body.blend) / [Source](build_body.py) / [Topology per object](topology.csv) / [All eight views](compare/round24/review_sheet.png)

### Surface and finish review

|Area|Photo, v4, round 24 from left to right|Reflected stripes with v4 above round 24|
|---|---|---|
|Wing and bonnet in 23|[Front wing](compare/round24/review_wing23.png)|[Wing](compare/round24/review_stripe_wing23.png) and [bonnet](compare/round24/review_stripe_hood23.png)|
|Lamp in 17|[Front corner](compare/round24/review_corner17.png)|See the [wing from 23](compare/round24/review_stripe_wing23.png) for the painted boundary|
|Doors and arches in 13|[Side](compare/round24/review_side13.png)|[Side](compare/round24/review_stripe_side13.png)|
|Rear quarter in 18|[Rear side](compare/round24/review_rear18.png)|[Quarter](compare/round24/review_stripe_rear18.png)|

The [controlled paint and lighting study](compare/round24/paint_study.png) holds the round 15 geometry fixed. From left to right it shows the original finish and lights, the revised paint with original lights, then the revised paint with the new studio. The middle image has a sharper reflection and darker shadows. The broad white patch and thin upright stripe persist. Changing the cards made the larger difference. [Full 23 with the new paint and old lights](compare/round16/alpha_23.png) is transparent. The base, metalness, roughness and coat settings are uniform across the paint, with no highlight textures. I used slightly cool wall lights and left exposure, view transform and image compositing unchanged. The scene has no wet layer or night test.

The diagnostic shader in [detail.py](detail.py) evaluates a striped environment from the reflected viewing direction. It replaces the materials only in the diagnostic run. This isolates surface normals from roughness, studio illumination, shadow and noise reduction. The main stripe now sweeps past the wheel centre without the former break at the join. The door stripes cross the handles' vicinity without the patch seen in the old lit render. The band through the filler area now turns more gradually. The tight patterns on the arch lips and belt crease show their much smaller radii.

The incoming wing and corner colour crops are from round 12. The other two and all four incoming stripe crops were rendered from v4 in round 13. The comparison script checks that both sets use the same reference pixels. The close-ups use the fitted principal point and focal length scaled to each crop. Photo 20 was a visual reference only.

### Saved geometry and scope

The reopened scene contains **791 meshes and 216,438 quads** with zero triangles or n-gons. Each front wing has 2,492 quads, each crown 709, the bonnet 1,318 and each rear arch surround 1,388. The cage excluding mirrors measures **5.410 m long, 2.060 m wide and 1.938 m high**. Face sizes do not establish watertightness. Returns, open backs and hidden overlaps remain.

[verify.py](verify.py) checked all eight camera matrices, 155 mirrored pairs and sightlines along both amber markers. It read the v4 library separately and found 534 unchanged cages and transforms. The changed cages belong to the bonnet, wings, rear quarters, filler seam and front corner assemblies. The two new meshes are the upper projector diffusers. Wheels, tyres, mirrors, cabin, rear lamps and rear bumper geometry are unchanged. No badges were added. The fitted cameras, [reprojection errors](reprojection.json) and [hand traces](outlines.json) are unchanged.

### Remaining differences, worst first

1. **Front width in 03.** At row 520 the model and trace both span columns 111 through 624. At row 620 the model spans 101 through 633 against 95 through 640. The lower shoulder still sits 6–7 pixels inside the trace. [The fuller trial](compare/round20/alpha_03.png) came closer there but increased mismatch in 17 and 23 and exceeded the specified width at the foot. The final compromise keeps the fixed cameras, overall dimensions and all eight silhouette targets.
2. **Studio reflections.** The doors in 13 and quarter in 18 are more uniform grey-violet than the complex dark and silver shapes in the photos. The bright vertical smear across the quarter has gone. The bonnet has a broader sweep than the reference and the gloss moulding beside the lamp reflects a conspicuous branching strip in 17 and 23. The stripes still curl at the front of the arch near the marker and below the filler at the bumper transition.
3. **Lamp details.** The diagonal now runs through the arch bead, but it is a projected dark strip about 4 mm wide, without an independently open panel behind it. The dark bead gives little contrast at the end. The landing is wider and catches a narrow highlight, still darker than the original facet. The top cluster reads as one bright shape whose bottom edge is squarer than the photographic glare. The lower wells remain more regular.

### Outline results

Mean mismatch went from **4.182% to 4.112%**. Six views improved and two were unchanged. The differences are small relative to the uncertainty in a manual trace. The percentage measures the area in exactly one mask divided by their union. [compare.py](compare.py) uses the original 736 by 981 grid, a threshold of 128/255 on the transparent render and a fill of enclosed holes. The pass check compares integer counts before rounding. [Round 12 counts](compare/round12/metrics.json) / [Round 24 counts](compare/round24/metrics.json).

|Photo and render|Overlay|Round 12 %|Round 24 %|
|---|---|---:|---:|
|[03](compare/side_03.png)|[03 outline](compare/overlay_03.png)|4.679|4.565|
|[07](compare/side_07.png)|[07 outline](compare/overlay_07.png)|5.155|5.091|
|[13](compare/side_13.png)|[13 outline](compare/overlay_13.png)|4.634|4.433|
|[15](compare/side_15.png)|[15 outline](compare/overlay_15.png)|3.391|3.391|
|[17](compare/side_17.png)|[17 outline](compare/overlay_17.png)|4.018|3.962|
|[18](compare/side_18.png)|[18 outline](compare/overlay_18.png)|3.372|3.372|
|[19](compare/side_19.png)|[19 outline](compare/overlay_19.png)|4.707|4.685|
|[23](compare/side_23.png)|[23 outline](compare/overlay_23.png)|3.497|3.401|

### Reproduction

Run from the project root. Pick a fresh number above 25 to preserve the comparisons and lighting trial. Each invocation uses one background Blender process. Full frames use 12 Cycles CPU samples, colour details 10 and stripes 4 without denoising. The studio study uses the retained round 15, 16 and 18 inputs. Source snapshots are saved alongside the fixes. Rebuilds write the active master and topology table.

~~~powershell
$b = '.\tools\blender\blender-4.5.18-windows-x64\blender.exe'
$p = '.\tools\blender\blender-4.5.18-windows-x64\4.5\python\bin\python.exe'
$n = 26
& $b --background --factory-startup -t 3 --python-exit-code 1 --python work/body/build_body.py -- $n
foreach ($v in '03','07','13','15','17','18','19','23') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/single.py -- $n $v
}
foreach ($v in 'wing23','corner17','side13','rear18','stripe_wing23','stripe_hood23','stripe_side13','stripe_rear18') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/detail.py -- $n $v
}
Copy-Item work/body/build_body.py "work/body/compare/round$n/build_snapshot.txt"
& $p -B work/body/compare.py $n
& $p -B work/body/sheets.py $n
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/verify.py -- $n
~~~

## Saved checkpoints

1. Rendered [v4 stripes](compare/round13/stripe_wing23.png) before changing any shader. Replaced the split front wing with a single fan and welded shoulder, used a continuous convex side section, rebuilt the bonnet rise and loft between the bonnet and outer crease, and resampled the rear arch and filler surround. The intermediate [round 14](compare/round14/stripe_wing23.png) had a line across the fan. The [joined surface](compare/round15/stripe_wing23.png) removes it. The stripes across both doors were already straight, so their cages are unchanged. [Build 15](compare/round15/build_snapshot.txt)

2. Changed only the Obsidian material. The metallic fraction fell from 0.48 to zero, base roughness from 0.213 to 0.115 and coat roughness from 0.082 to 0.052. The base colour is linear RGB (0.0032, 0.0028, 0.0051), coat weight 1, coat IOR 1.48 and base specular level 0.10. [New paint under v4 lights](compare/round16/alpha_23.png). [Build 16](compare/round16/build_snapshot.txt)

3. Replaced the narrow upright cards, reduced world fill, separated ceiling, end walls and floor returns and kept narrow kickers. [The first wall test](compare/round17/detail_side13.png) made a strong horizontal band. [The lower, longer walls](compare/round18/detail_side13.png) give broader cool reflections. Exposure, AgX and the comparison background stayed fixed. [Build 18](compare/round18/build_snapshot.txt)

4. Assigned a dedicated dielectric gloss to the frame, front mask, lamp surround, blade, recess, landing and selected front bumper trim. Linear base (0.00065, 0.00065, 0.00083), metalness 0, roughness 0.044 and IOR 1.405. The satin ribs, tread, grille mesh, hidden cavities and shared piano-black material stayed separate. [Build 19](compare/round19/build_snapshot.txt)

5. Moved the lower shoulder forward within the width limit and lifted the bonnet arc after the 23 trace check. Projected the diagonal strip onto the subdivided wing through the bead, extended the faceted landing and linked the upper three projectors with a common luminous diffuser. Working check in round 20. [Build 20](compare/round20/build_snapshot.txt)

5a. The round 20 ledge exceeded the cage width and pushed the far corner out in 17. Pulled back the forward roll, tapered both ends of the ledge and brought the seam within the design envelope. The cage now measures 5.410 by 2.060 by 1.938 m. The first symmetry check flagged the independent seam projections. [Build 21](compare/round21/build_snapshot.txt)

5b. Mirrored a single projected parting strip. Eased the upper nose inward to address the overhang in 19, reduced the forward sweep and inclined the shelf. 155 mirrored mesh pairs and the cage bounds passed on reopening the saved scene. [Build 22](compare/round22/build_snapshot.txt)

5c. The round 22 nose was still wide from behind in 19. Brought the roll back sooner in plan, eased the fall towards the blade and lengthened the upper facet on the landing. The reopened master passed the geometry, camera, symmetry, scope and marker checks. [Build 23](compare/round23/build_snapshot.txt)

5d. Round 23 passed all eight outline checks, but [its wing stripes](compare/round23/stripe_wing23.png) contained a small closed loop under the blade. Replaced the upper section with one quadratic and kept the heel transition below the crest. [Round 24](compare/round24/stripe_wing23.png) shows the new turn of the bands. [Build 24](compare/round24/build_snapshot.txt)

5e. Tested split side panels in [round 25](compare/round25/detail_side13.png). The slot reflected as a strong, straight dark band below the handles and cut across the wing. Restored the [round 24 build](compare/round24/build_snapshot.txt) and its continuous white panels. Round 24 is the delivery set. Round 25 is a discarded lighting test.

---

# Turbobreak exterior | Review 3 - front corners only

[Saved Blender scene](body.blend) / [Repeatable build](build_body.py) / [Topology per mesh](topology.csv)

## Final comparison

Open **[corner 17](compare/round12/review_corner17.png)** and **[corner 23](compare/round12/review_corner23.png)**. Each plate shows the photo, v3 and the saved round 12 model from left to right. The old and new crops use the same camera rays, with three times the original pixel density for 17 and about 2.75 times for 23. The photos are enlarged directly. See also the [door-to-lamp reflection check](compare/round12/detail_wing23.png) and [all eight comparisons](compare/round12/review_sheet.png).

The front-view mean fell from **4.499% to 4.337%** across 03, 07, 17 and 23. The eight-view mean fell from **4.287% to 4.182%**. All four front views improved. The entire alpha channels of 15 and 18 matched the round 6 renders pixel for pixel. Changes in 13 and 19 are at the front end. These are small differences against a manual trace. Inspect the crops for recess depth, reflections and the light guides.

|View|Overlay|v3 / round 6 %|Round 11 %|Round 12 %|Change from v3 in points|
|---|---|---:|---:|---:|---:|
|[Photo 03](compare/side_03.png)|[Outline](compare/overlay_03.png)|5.001|4.679|4.679|-0.322|
|[Photo 07](compare/side_07.png)|[Outline](compare/overlay_07.png)|5.255|5.239|5.155|-0.100|
|[Photo 13](compare/side_13.png)|[Outline](compare/overlay_13.png)|4.715|4.717|4.634|-0.081|
|[Photo 15](compare/side_15.png)|[Outline](compare/overlay_15.png)|3.391|3.391|3.391|+0.000|
|[Photo 17](compare/side_17.png)|[Outline](compare/overlay_17.png)|4.134|4.103|4.018|-0.116|
|[Photo 18](compare/side_18.png)|[Outline](compare/overlay_18.png)|3.372|3.372|3.372|+0.000|
|[Photo 19](compare/side_19.png)|[Outline](compare/overlay_19.png)|4.819|4.725|4.707|-0.112|
|[Photo 23](compare/side_23.png)|[Outline](compare/overlay_23.png)|3.606|3.585|3.497|-0.109|

[Baseline counts](compare/round6/metrics.json) / [Round 11 counts](compare/round11/metrics.json) / [Final counts](compare/round12/metrics.json). I used the original 736 by 981 masks, trace polygons and comparison script. The percentage is the area in just one silhouette divided by the area in their union, multiplied by 100. The rendered mask uses alpha of at least 128 and fills enclosed holes. Full frames used 12 samples, detail frames 10. Each render ran in a separate background Blender process on the CPU.

### Remaining differences, worst first

1. In 23 a narrow, upright studio reflection remains on the paint behind the sloping black edge. The blank clay shows the continuous roll there. The softbox reflection still ripples above the arch near the transition to the retained half of the wing. The studio highlight is much stronger than the diffuse grey in the photograph. In 03 the shoulder below the blade is still a few pixels inside the trace.
2. The upper blade is darker and cleaner than in 17 and 23. Its undercut has a more even depth. The upper projector highlights are still individually legible where the photographed ones merge. The visor hides more of the lower optics and the rib spacing looks more regular.
3. The ledge at the foot is narrower and darker than the photographed facet. The amber lens sits flush and the doubled strip is gone, but the lens looks more uniform than the orange reflector in 20. Its highlight is missing the small central hotspot. The guide cover and prism use preview transmission and reflection materials.

### Saved scene and scope

I reopened the saved scene and checked **789 meshes, 208,352 quads, zero triangles and zero n-gons** against the topology table. Each front wing has 1,166 quads, each lamp housing 464, cover 320, blade 210 and amber lens 200. The body cage excluding mirrors remains 5.410 m long, 2.060 m wide and 1.938 m high. The face count does not establish watertightness. There are still separate edge returns and hidden overlapping parts.

[verify.py](verify.py) checked all eight camera matrices, 154 mirrored pairs across the nose and front wings, and six sightlines along each amber lens. It compared local vertices and object transforms with the read-only v3 library. 514 matching meshes were identical. Changed shared mesh names were confined to the nose corners, wings, lamp assemblies, leading bonnet edge and adjoining bumper cheeks. The rear, wheels, cabin, mirrors, paint and lights in the studio retain the incoming settings. Badge areas remain blank.

### Reproduction

The build saves the master and exports topology.csv. Round 7 has the incoming crops from v3 plus the first clay pass. Rounds 8 and 9 contain blank shape checks. Round 9 also has the first gloss crops after detailing. Round 10 contains six working views. Rounds 11 and 12 are complete passes. The fix snapshots in these folders record the script at the corresponding checkpoint.

Run from the project root with the bundled executables shown below. For a fresh reproduction use a new round number in place of 12. Run single.py once per photo ID and detail.py separately for corner17, corner23 and wing23. The final copy command records the script for the check. The round 7 reference crops and round 9 plain clay are retained inputs.

~~~powershell
$b = '.\tools\blender\blender-4.5.18-windows-x64\blender.exe'
$p = '.\tools\blender\blender-4.5.18-windows-x64\4.5\python\bin\python.exe'
& $b --background --factory-startup -t 3 --python-exit-code 1 --python work/body/build_body.py -- 12
foreach ($v in '03','07','13','15','17','18','19','23') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/single.py -- 12 $v
}
foreach ($v in 'corner17','corner23','wing23') {
  & $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/detail.py -- 12 $v
}
Copy-Item work/body/build_body.py work/body/compare/round12/build_snapshot.txt
& $p -B work/body/compare.py 12
& $p -B work/body/sheets.py 12
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/verify.py -- 12
~~~

### Shape checks before detailing

I used the fitted cameras from the scan, the front-light description in part-spec.md and the close view in photo 20. The two main inspection views are 17 and 23. I used 03 for the widening below the blade and 07 for the far corner. The fitted cameras, the original traces and all reprojection numbers are unchanged.

The first plain clay pass removed the abrupt upright fold. In [17](compare/round7/match_17.png) the forward arch lip died away. In [23](compare/round7/match_23.png) the crown had a small pinch. In [03](compare/round7/match_03.png) the shoulder narrowed too little towards the bonnet. I checked [the whole top](compare/round7/clay_top.png), adjusted the lip and crown, then rechecked [the plan](compare/round8/plan.png) and narrowed the upper shoulder.

The last blank pass shows [17](compare/round9/match_17.png), [23](compare/round9/match_23.png), [03](compare/round9/match_03.png) and [the corner from above](compare/round9/plan.png). These show the photo on the left and the clay on the right, except for the overhead inspection. The side now rolls over the arch into a sloped boundary. The dark sweep and the outer painted skin share one curve in plan. The shoulder below the blade still falls inside the traced front outline. I kept the original design width. The blank checks predate the aperture, the final lip and the later refinements to the upper shoulder.

## Build checkpoints

1. Replaced the vertical wing fold and short return with a radial arch fan and a slanted boundary on one plan curve. Saved the blank corner before cutting any lamps.

2. Tapered the upper shoulder and widened the lower section. The clay checks use the saved cameras and a separate orthographic plan.

2b. Restored the arch lip and matched the crown edge to the bonnet after checking the first clay and plan views. Repeated the blank clay checks in round 8.

2c. Smoothed the last change of curvature in plan and narrowed the upper outside edge. The third plain clay set is in round 9.

3. After comparing the blank clay with 17, 23 and 03 and inspecting the plan, added a tapered blade, narrow inset ribbons and a shallow black undercut. The end extends past the outer lens position.

4. Cut through the black surround. Added a leaning, faceted opening, deep return walls, backing, a curved clear cover and a narrow shelf at the foot.

5. Replaced the painted strip with a transparent prism, 58 transverse facets per side and a separate white core. Staggered the overlapping reflector cups behind an inner visor and carried the horizontal flutes onto the gloss surround.

6. Recessed the bead locally and fitted the amber lens and gasket to its radius. Moved the lens up the arch, returning its edges inward.

7. Extended the outer bonnet lip over a dark gap and added a folded landing below the lens. Drew the top of the outer bumper cheek inward beneath that edge.

7b. Corrected the sign of the marker recess on the right after the first gloss pair revealed an obscured lens. Narrowed the optics, extended the core and set back the upper cheek.

7c. Reduced the landing projection to remove the far-side spike. Raised only the leading bonnet corners, aligned the upper belt loops, added the diagonal wing cut and adjusted the aperture lean.

7d. Lifted the forward shoulder of the bonnet towards the profile in 13. Eased the belt transition and the inner shield, widened the amber lens slightly and restored the original lower pocket control points.

---

## Archived Review 2

The following notes refer to the incoming state. Its original scene and code are in [v3](v3/). For the previous comparison set use [round 6](compare/round6/review_sheet.png). The shared comparison links now point at Review 3.

[Master scene](body.blend) / [Build script](build_body.py) / [Cage counts](topology.csv) / [Camera data](cameras.json) / [Landmarks](landmarks3d.json) / [Point residuals](reprojection.json)

The eight fitted cameras and their reprojection errors are unchanged. Geometry uses metres with Z up, X towards vehicle left and the nose towards negative Y. I used the target images identified in the scan and the exterior descriptions in part-spec.md. Photo 20 supplies an additional close view of the right front lamp, wheel and mirror. There is no independent camera fit for 20. The badge areas remain blank.

## Close-up comparisons

Open a detail for the **photograph, incoming model and revised model**, left to right. The crops use the same camera transform and principal point relative to the crop. Each model image is a fresh CPU render at two or three times the pixel density of the reference. The enlarged photograph retains its original pixels. The flat background in these plates leaves openings and outlines visible.

|Detail|View|What changed and what remains visible|
|---|---|---|
|[Front lamp](compare/round6/review_headlight.png)|23 at 3x|The old projectors stood proud of the backplate. Now their cup rims and the transverse flutes sit under a curved sheet. The dark throat bends into the narrower foot. The three bright elements remain cleaner and more evenly spaced than the glare in 20 and 23. The amber marker sits lower than in 23 and has a strong secondary reflection.|
|[Front bumper](compare/round6/review_bumper.png)|03 at 2x|The flat crossbar now turns down towards the slatted pockets and the lip kicks up towards each wheel. The shoulder under the lamp catches an angular highlight. The outer pockets are still dark, the mesh pitch looks regular and slightly coarse, and the corner facet ends too sharply at the bridge.|
|[Rear lamp](compare/round6/review_taillight.png)|15 at 2x|The single red line above the bend is now a wider pale reflector with thin red edges. The two lower cores are shorter, brighter and enclosed. The upper lens reads blue-grey under these lights. The guide ends are too square and the short side marker still competes with a reflection.|
|[Rear bumper](compare/round6/review_rear.png)|15 at 2x|Separate tapered exhaust mouths replace the rounded pod. The loading ribs, dark throats and six diffuser fins read separately. The tip rims look thin, the inner fins hang low and the outboard return still has a small bright sliver beneath it.|
|[Wheel](compare/round6/review_wheel.png)|18 at 2x|The paired faces are broader and flatter, with dark seats, six bright hex heads and visible shoulder cuts. The tyre looks less smooth. The wheel still lacks some of the compound edge cuts in 20. The centre cap is plain and the rubber is more matte than the photographed tyre.|
|[Mirror](compare/round6/review_mirror.png)|17 at 3x|The larger shell fills more of the opening and has a swept base and narrow break. Its top is still rounder and the glass rim and stalk are less prominent than in the photograph.|

## Photo alignment

[All eight comparisons](compare/review_sheet.png) show the photograph, render and cyan outline from left to right. Each row in the table links to the full-resolution images. Mismatch is the percentage of union area outside the overlap of the traced and rendered silhouettes. Lower is closer. Raw counts are in [round 6 metrics](compare/round6/metrics.json).

|Photo pair|Render|Outline|Round 3 %|Round 5 %|Round 6 %|
|---|---|---|---:|---:|---:|
|[03](compare/side_03.png)|[Colour](compare/render_03.png)|[Boundary](compare/overlay_03.png)|4.346|5.127|5.001|
|[07](compare/side_07.png)|[Colour](compare/render_07.png)|[Boundary](compare/overlay_07.png)|5.277|5.255|5.255|
|[13](compare/side_13.png)|[Colour](compare/render_13.png)|[Boundary](compare/overlay_13.png)|4.756|4.775|4.715|
|[15](compare/side_15.png)|[Colour](compare/render_15.png)|[Boundary](compare/overlay_15.png)|3.201|3.465|3.391|
|[17](compare/side_17.png)|[Colour](compare/render_17.png)|[Boundary](compare/overlay_17.png)|4.763|4.414|4.134|
|[18](compare/side_18.png)|[Colour](compare/render_18.png)|[Boundary](compare/overlay_18.png)|3.410|3.161|3.372|
|[19](compare/side_19.png)|[Colour](compare/render_19.png)|[Boundary](compare/overlay_19.png)|4.176|4.882|4.819|
|[23](compare/side_23.png)|[Colour](compare/render_23.png)|[Boundary](compare/overlay_23.png)|4.098|3.633|3.606|
|**Mean**|||**4.253**|**4.339**|**4.287**|

Round 3 is the historical baseline before the previous millimetre-scale trim adjustment. Round 4 contains six fresh incoming close-ups. Round 5 is a working set from different checkpoints at 8 samples, so its mean combines different builds. I checked 17 after the front lamp, 23 after the apron, 18 after the tail lamp, 15 after the rear bumper, 13 and 19 after the side panels, and 03 and 07 after the mirrors. Round 6 uses the saved final model for all eight full-resolution views at 12 samples. Close-ups use 10 samples. I repeated the front crops after the final front-only correction. The four remaining detail crops predate that correction.

The mean rose from 4.25% to 4.29%, within the uncertainty of the hand tracing. The strongest improvements were 17 and 23, where the dots had broken the far outline. The largest regressions were 03 and 19. The front view has more visible space below the chin and a slightly different shoulder outline. The far tail in 19 runs wide and the bonnet corner is too square. This score cannot measure the new optical layers, wheel faces or bumper recesses.

[Front clay](clay_front34.png) / [Rear clay](clay_rear34.png) / [Side clay](clay_side.png) / [Top clay](clay_top.png) / [Unsubdivided cage](wire_front34.png)

## Remaining differences in round 6, worst first

1. The front still has a harder turn from wing to grille than the photograph. The blade meets the wing abruptly and the lower lamp needs a more swept, less vertical outer return. The head-on apron corners read as separate facets. The far-side projectors no longer project outside the silhouette, though the cover itself can catch a bright strip.
2. The cabin is empty and the panes are raised. Window borders and the far side are visible through the windscreen. The broad white bonnet highlights, even side reflections, fine glass noise and simulated floor shadow give a different impression of depth from the studio shots.
3. The rear corner rolls into the quarter more cleanly above the arch, but the bumper band still ends abruptly beside it in 15 and 19. The lower valance looks more angular than the reference. In 18 the spoiler has a thin tip, with a small bright underside, and the rear glass divisions remain approximate.
4. The red guides and circular front optics are more uniform than the lit parts in the photos. The mirror cutline, lug heads and handle highlights remain simplified. Caliper shape and tyre deformation are approximate. No vehicle markings are modelled.

## Saved geometry

I reopened body.blend and compared each mesh with [topology.csv](topology.csv). **707 body meshes, 205,818 quads, 0 triangles and 0 n-gons**. Each tyre uses 22,680 faces, each of the 48 spokes uses 90, each mirror housing uses 520 and the front and rear light housings use 416 and 384 respectively. The rear quarter and its arch surround now use 376 and 868 faces per side. The cage measures **5.410 m long, 2.060 m wide excluding mirrors and 1.938 m high**. Wheelbase and tracks remain 3.071, 1.737 and 1.730 m. The camera matrices match the stored fits.

The main painted skins retain Catmull-Clark modifiers. The milled wheel faces, tread and some optical details use their authored facets. Covers use thin transparent sheets with angle-dependent reflections. These are preview materials. Separate returns, open backs and overlapping concealed parts remain. The face-count check covers polygon sizes only. The tyre meshes alone account for 90,720 faces, so a lighter game asset would benefit from baked tread and separate levels of detail.

## Review 2 checkpoints

Round 4 contains magnified camera crops from the incoming master. The left image is the photograph in each detail pair. The right image uses the same rays with increased sampling density. These are separate Cycles renders.

1. Front corner rebuilt around a tapering aperture with a swept brow, cheek, returning outer edge, separate flutes and a slim daylight core. The nine optics now sit in concave reflector cups behind a Fresnel cover. Added low and vertical reflection cards for the dark trim.
2. Front apron now has deep slats in stepped pocket walls, folded outer cheeks, a continuous raised intake border, a recessed lower grille behind a bevelled centre blank and a two-level chin with raised tips. Pulled the blade forward after the first close-up showed it disappearing into the wing.
3. Rounded the screen corners and rebuilt the header and cant strips from shared roof stations. Moved the gutter ends aft, broadened the lateral taper transition and eased the end of the front bumper bridge.
4. Raised the lamp heel to bring the lower guides nearer the bumper line in 15. Added domed red channels with luminous cores under a smoked shell, a short side marker, a separate pale faceted upper reflector and two thin red edges under a clear shell.
5. Replaced round exhaust pods with individual slanted trapezoidal tips, internal throats and open angular surrounds. Added swept diffuser fins, tapered reflectors, raised loading ribs and an airfoil spoiler. Reduced reflections on the lower lamp and lifted the guide ends after checking 15.
6. Rear quarters now span the arch with concentric strips ending at a curved door cut and horizontal belt loops. Widened and lined the shut lines, lofted new pull handles and turned the bumper into the body. Extended the lower valance beside the outlets and added spoiler supports. Broadened the side softboxes.
7. Rebuilt the wheels with twelve flat-faced tapered blades, machined chamfers, six hex lugs in dark seats and stepped barrels. Modelled 84 lateral tyre channels, sidewall ridges and raised short ribs with a small contact flat. Added a painted heel below each rear lamp after the side views showed a notch.
8. Replaced the mirror boxes with wider swept pods, a split lower shell, a short repeater, a thick angled stalk, a mounting triangle and inset glass. Narrowed the wheel shoulders slightly to open the rim gaps and added rear splash shields.

After checking 03 and 07, pulled in the mirror tips, frame and handle brightwork, modelled dark subframe volumes under the car and widened the flush arch markers.
I moved the highlight on the lower lip inward by 1 mm and matched the handle strip to the design width.
A test crop exposed a split in the orange marker. Moved the bumper ends in behind it and adjusted the lens edge and upper corner vanes. Repeated the two front crops.

## Reproduction

Use the bundled tools from the project root. Each Blender invocation below opens a single background process. The build saves the scene and the topology table. Run single.py once per view using IDs 03, 07, 13, 15, 17, 18, 19 and 23. Run detail.py once per crop using headlight, bumper, taillight, wheel, mirror and rear. Run inspection.py separately for each of clay_front34, clay_rear34, clay_side, clay_top and wire_front34. The examples show one of each. The fit and traces are already on disk.

~~~powershell
$b = '.\tools\blender\blender-4.5.18-windows-x64\blender.exe'
$p = '.\tools\blender\blender-4.5.18-windows-x64\4.5\python\bin\python.exe'
& $b --background --factory-startup -t 3 --python-exit-code 1 --python work/body/build_body.py
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/single.py -- 6 17
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/detail.py -- 6 headlight
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/inspection.py -- clay_front34 6
& $p -B work/body/compare.py 6
& $p -B work/body/sheets.py
& $b --background --factory-startup -t 3 work/body/body.blend --python-exit-code 1 --python work/body/verify.py
~~~

[detail.py](detail.py) changes the frustum in memory. [single.py](single.py) renders a whole camera. [compare.py](compare.py) updates the photo pairs and cyan overlays. [sheets.py](sheets.py) checks that the reference pixels match across rounds 4 and 6 before joining each three-column comparison. [verify.py](verify.py) checks the saved scene, transforms, topology table, comparison sizes, current script snapshot and published copies. The historical snapshot in round 4 represents the incoming model. The copy in round 6 represents the current build. Keep the fit, original photos and v2 backup unchanged when rerunning these checks.

## Earlier work and camera fit

## Fitted cameras

Euclidean point errors in original pixels from reprojection.json, including outliers. fit.py uses symmetric shared points, measurement confidence, extra weight at wheels, a robust loss, dimension constraints and priors. The observations used for these statistics exclude the extra silhouette guides. All medians are below 6 px.

|Photo|Median|RMS|Maximum|
|---|---:|---:|---:|
|03|2.04|3.24|9.32|
|07|3.51|7.97|23.47|
|13|3.67|8.43|34.70|
|15|4.31|33.16|121.94|
|17|4.77|7.07|23.24|
|18|1.95|5.85|17.34|
|19|3.84|15.00|76.24|
|23|4.44|7.19|18.17|

## Review checkpoints
1. Rebuilt the front mask and corner roll, wrapped the lamp surface and split out the upper blade, ribbed throat, nine optics, fluted border and white light guide. Added direct scene saving to the build script.
2. Replaced the wavy bonnet nose with a continuous shallow crown over a backed shut line. The paired shoulder ridges now follow dedicated loops and blend down at each end. Reshaped wing caps and added blade headers.
3. Widened the lower smoked tail housings and stepped them down from the tapered upper lenses. Both main guides and the short side return now follow the same lens surface. Removed the separate line over the quarter.
4. Added a supported belt crease, a hollow above the rocker, and a stepped and tapered lower moulding split at the door cuts. Conformed the filler seam to the quarter curvature.
5. Stepped the wraparound rear bumper and diffuser, added a six-rib loading tread, slim reflectors and recessed pairs of smaller dark outlets. Extended the spoiler and modelled its returning underside and brake-light inset.
6. Replaced curved turbine spokes with six mirrored pairs of straight blades per wheel. Each blade has a raised central facet, cut-back channels and brighter edge faces. Added bead and rim steps.
7. Narrowed the roof rails and buried both tapered feet in the roof. The central rail crown retains the 1.938 m design height.
8. Added a dark metallic base with a 0.93 clearcoat weight and softbox strips on both sides and ends. Replaced opaque glazing with two thin-sheet tinted transmission mixes. Embedded the eight solved camera matrices and CPU studio in body.blend. The build exports topology.csv per mesh.

## Round 1

Eight single-view CPU renders, 4 samples at 65%. Inspected the colour previews and cyan boundaries. The lamps are clearer, but the far one projects too far in 07, 17 and 23. The lower edge hangs low in 03, 13 and 18. In 15 and 19 the outer tail, especially the far edge of the gate, projects beyond the photo. The upper glazing and bonnet reflect large white panels. The dark stand-in floor and empty cabin are visible through the glazing.

## Landmark diagnostic

The largest residual in both rear views is rear_bumper_right_shoulder. In 15 the observation is (526,632) and the projection is (417,686). In 19 they are (341,626) and (267,643). The right-hand marks are near the wheel opening on the forward part of the bumper. The left marks describe the visible rear corner. The shared mirrored landmark compromises between different positions along the wrap. As a check, projecting a right side point at (-1.005,2.02,0.75) gives (505,662) and (332,629), considerably closer to the right marks. At the same station the mirrored left point projects to (160,591) and (108,590), well inside the left outline. One mirrored pair cannot represent both. The other large residual in 15 is roof_right_mid, (531,307) versus (645,314). This is a point along an almost featureless rail, with a much smaller vertical error. Kept the measured points and original robust fit. No points were deleted from the reported errors.

Round 2 changes applied. Pulled in the outer ends of the masks and tail in plan, raised the splitter and diffuser, narrowed the daylight guide and lamp foot, adjusted the top of the windscreen, raised the six loading ribs and revised the lighting to reduce broad white highlights.

## Round 2 inspection and round 3 changes

All eight second-round images were inspected at 75% resolution, 6 samples. Mismatch fell in seven views. The narrower nose cost area in 03, and the side marker broke the outline. The front outer lamp was still too upright in 23 and 07. The wide reflection across the side made the transition at the arch stand out in 18. The lower rear cluster still looked like three equal stripes. Round 3 restores lower front width, recesses the amber marker, rolls the outer lamp edge into the wing and leans the optic assembly. Added front parking inserts and lip fillets, altered the upper pillar taper and mirror height, and rebalanced lighting, rear light widths, metal, paint and transmission. Corrected a double colour conversion in the comparison plates for both previous rounds. It did not affect alpha or measurements.

## Round 3 geometry and verification

The incoming scene had 467 meshes and 125,308 quad faces, 0 triangles and 0 n-gons. Examples include 528 on the bonnet, 446 on the roof, 614 on the liftgate, 908 per front wing, 1,076 per rear quarter and 308 per lamp housing. There are 48 individual spokes of 162 quads each. The roof and painted panels carry live Catmull-Clark modifiers. Fine grille vanes, lens details and small hardware include unsmoothed cages without a subdivision modifier. The geometry is assembled from separate sheets, returns and sweeps, with open backs and overlapping hidden edges. Quad counts are a face-type check, not a watertightness test.

## Measuring silhouette mismatch

I traced the car perimeter by hand in all eight original 736 × 981 frames. The polygons in [outlines.json](outlines.json) include mirrors, roof rails and tyres, close at the frame where cropped and exclude cast shadows. Wheel contact and the dark underside are approximate. [compare.py](compare.py) rasterizes them and compares each with the corresponding transparent Cycles render. It thresholds alpha at 128/255 and fills enclosed holes. Earlier test renders use nearest-neighbour enlargement to the photo grid. The score is 100 × the area belonging to just one mask divided by their union, equivalent to 100 × (1 − IoU). It measures the outer shape, not the distance to individual features. Tracing judgement and sampling affect the last few tenths of a percentage point.

Photo is left in each side-by-side. Cyan shows the model boundary over the original photo. A neutral background and approximate ground contact shadow are composited for presentation only. Each round retains the transparent renders and raw mismatch pixel counts in its metrics.json. The existing supervisor renders are in compare/baseline.


| Photo and render | Outline | Round 1 % | Round 2 % | Round 3 % |
|---|---|---:|---:|---:|
| [03](compare/round3/side_03.png) | [Front](compare/round3/overlay_03.png) | 4.86 | 5.71 | 4.35 |
| [07](compare/round3/side_07.png) | [Front right](compare/round3/overlay_07.png) | 6.96 | 5.25 | 5.28 |
| [13](compare/round3/side_13.png) | [Left side](compare/round3/overlay_13.png) | 5.88 | 4.81 | 4.76 |
| [15](compare/round3/side_15.png) | [Rear detail](compare/round3/overlay_15.png) | 6.46 | 3.22 | 3.20 |
| [17](compare/round3/side_17.png) | [Front left](compare/round3/overlay_17.png) | 6.55 | 4.59 | 4.76 |
| [18](compare/round3/side_18.png) | [Rear quarter](compare/round3/overlay_18.png) | 5.77 | 3.11 | 3.41 |
| [19](compare/round3/side_19.png) | [Rear right](compare/round3/overlay_19.png) | 7.27 | 4.03 | 4.18 |
| [23](compare/round3/side_23.png) | [Nose detail](compare/round3/overlay_23.png) | 5.94 | 3.72 | 4.10 |
| **Mean** | | **6.21** | **4.30** | **4.25** |

## Round 3 inspection and remaining differences, worst first

I checked the eight full-resolution comparisons and overlays, 12 samples on CPU. The last revision improved 03, 13 and 15. The other five silhouettes scored slightly worse than round 2. The mean improvement in the last pass is smaller than the tracing uncertainty. The second pass made the biggest measurable change.

1. The nose still reads squarer than the car. In 07, 17 and 23 the wing-to-blade transition is abrupt, the lamp foot is straighter, and the circular elements show too much in profile. The lower pockets and splitter lack the depth and fine facets of the photographed pieces. The bonnet edge is continuous, but the studio highlights are wide and the shoulders soften near the windscreen.
2. The glass is dark and transmissive, but all the side panes are up and there is no cabin. The see-through views and dark window frames across the windscreen differ conspicuously from 03 and 17. The top corners of the pillars look square, and the roof still shows small points near the front header.
3. In 15 and 19 the rear light guides are more uniform than the originals. The loading ribs are faint at this angle, and the lower bumper is smoother. The end of the spoiler and the outside of the diffuser look blocky in 18. Rear glass wrap and the far end of the gate are approximate.
4. The doors and quarters show long, straight studio highlights. There are local distortions above the front arch and where the lower side meets the rear bumper. Door gaps and handles are subtler than in the photos. Paint, trim and illumination are previews.
5. Wheel faces have straight paired ridges, but the spokes look thinner at their roots, the caliper and hub are simplified, and the tyres lack the loaded footprint and fine tread. There is no badging or lettering. The roof plan is estimated since no overhead reference was supplied.


## Round 3 envelope check

The first bounds check found 2.5 mm of handle brightwork beyond each side, 3 mm on the lip fillet and 1 mm on the rear bumper waist. Those three trims were moved inward after round 3. The rebuilt unsubdivided cage including the wheels and excluding the mirrors now measures **5.410 m long × 2.060 m wide × 1.938 m tall**. The wheel centres remain 3.071 m apart with 1.737 m front and 1.730 m rear track. Tyres have a nominal 0.4188 m radius and 0.285 m width. These are design and cage dimensions. Subdivision rounds the extremities slightly.

The comparison images and statistics describe the three actual rendered iterations, before that last 1–3 mm trim adjustment. The side clay view was refreshed after the adjustment. For reproducibility each compare/roundN folder contains build_snapshot.txt. These measurements refer to the incoming build.

