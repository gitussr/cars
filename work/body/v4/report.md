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

