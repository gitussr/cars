# Task: fitted cameras and the exterior body (milestone 1)

You are the 3D modeller for the hero car in the ThreeJS game Turbobreak. Your supervisor checked your scan in `work/scan/references.json` and `work/scan/part-spec.md`; the landmarks line up with the photos. Use both files. The attached images are photos 03, 07, 13, 15, 17, 18, 19 and 23, in that order.

Blender 4.5.18 (bundled Python has numpy): `tools/blender/blender-4.5.18-windows-x64/blender.exe`. Always run it with `--background --factory-startup`. This PC has 6 GB RAM, integrated graphics and about 11 GB free disk: run one Blender at a time, render with Cycles on CPU at 736x981 or smaller with low samples, and keep renders under about 90 seconds each. Install nothing. Only write inside `work/body/`. Do not touch the photos.

## Step 1: cameras
Solve one pinhole camera per photo together with shared 3D landmark positions (least squares, confidence weighted, robust to outliers). Use left/right symmetry and fix the published wheelbase, tracks, length, width, height and tyre size. Coordinates: metres, Blender Z up, car nose towards -Y, ground at Z=0, origin midway between the axles on the centreline. Write `cameras.json`, `landmarks3d.json`, and the per-photo reprojection error in pixels. Investigate any photo with a median error above 6 px. Report the real numbers.

## Step 2: body model
Write a repeatable script `build_body.py` that creates `body.blend`. Build real surfaces that follow the solved landmarks and the photo outlines, not boxes with bevels. Include, as separate named objects: bonnet, front wings, four doors, rear quarters, roof, rails, liftgate, spoiler, front and rear bumpers, sills and steps, windscreen, side glass, rear glass, pillars, grille frame and repeating mesh, front light housings, rear light housings, mirrors, and four complete wheels (12 spokes, tyre, disc, red caliper). Include crisp panel gaps with returned edges, wheel arches with correct lips, the belt line, the bonnet shoulders and the liftgate plate recess.
- All-quad cage suited to Catmull-Clark subdivision, with support loops at creases. Count quads, triangles and n-gons per object and report them.
- Smooth reflections on the large black panels matter most. Check them with a striped or softbox reflection render and fix lumps.
- No Cadillac or V badges, crests or lettering. Leave smooth badge areas for a fictional brand.
- Interior, final materials and textures come later. Use simple gloss black paint, dark glass, rubber and graphite.

## Step 3: compare and correct
For each of the 8 photos, render through its solved camera and save in `compare/`: photo and render side by side, and the render outline drawn over the photo. Look at the images yourself, list the worst mismatches, fix them, and repeat for at least three full rounds. Also save `clay_front34.png`, `clay_rear34.png`, `clay_side.png`, `clay_top.png` and `wire_front34.png` (cage edges).

## Finish
Write `work/body/report.md`: reprojection errors, silhouette mismatch per photo (how you measured it), quad counts, what was corrected in each round, and the remaining visible differences, worst first. Be honest: say plainly where it does not look like the photo. If you run short of time, leave a working `body.blend` with the comparisons and say what is unfinished.
