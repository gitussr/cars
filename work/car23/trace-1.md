# Race Car 23: exact trace of the drawings (2D only, NO Blender in this run)

The user looked at `views/overlay_left.png` and said the red lines do not match the drawing: "trace it perfectly". So far the model was shaped by estimated numbers and compared afterwards. Now trace the drawings first; the next run will build the model on these traced curves.

The PC is short of memory. **Do not start Blender in this run**, do not change `build_car23.py`, `car23.blend`, `views/`, `ref/` or the backups. Work in `work/car23/trace/`. Use light Python (numpy and Pillow; the system `python` has both), one image at a time.

## Trace
For `side_left`, `top`, `front`, `rear`, `front34`, `rear34` in `ref/`, trace the real drawn lines, in original image pixels, as named ordered curves with enough points to follow every bend:
- outer silhouette (body, tyres, wing, splitter, mirrors, exhaust; without ground shadow), taken from the ink itself;
- wheels: tyre, rim, hub as fitted circles or ellipses; arch opening, arch outer edge, each rivet centre;
- bonnet lip and edge, bonnet shut line, scoop, ramp, louvres, pins; windscreen, side and rear window openings (outer and inner frame); roof edge, gutter and pillars; door cut, handle, waistline crease; side scoop; pillar louvres; grille, lamp rims and recesses, bumper upper and lower edges, lower intake, air dam, splitter, stays; tail lamps, fuel cap, rear bumper, plate recess, diffuser boxes and fins; wing blade, endplates, brackets; exhaust pipe, collars and mouths; visible roll cage tubes.
Lines hidden by lettering or stripes: continue them smoothly and mark those points as inferred. Do not trace lettering, stripes, shadows, seats or grid lines.

Method: place rough points by looking at enlarged crops, then snap them automatically to the centre of the dark drawn line nearby. Snapping must never jump to a grid line or lettering, so inspect it in the zoomed crops. Do not copy anything from the current model outline.

## Check
Save per view `trace/<view>.json` (curves in px, plus the scale to mm for side and top) and `trace/trace_<view>.png`: drawing in pale grey at full original size, trace in thin red. Also 3 to 4 zoomed crops (2x) of the hardest areas per view, for your own checking.
Measure the distance from every traced point to the drawn line. Target: mean at most 1 px and maximum 3 px, excluding inferred points. Snapping alone can give a good score on a wrong line, so also look at every picture and correct wrong or missing lines.

## Links between views
Write `trace/links.md`: how the same features correspond between side, top, front and rear (lengths from side, widths from top), in mm at length 4760, and every place where the drawings really contradict each other, with the size of the gap. State which one the model should follow, per the priority in wireframe-3.md.

Finish with `trace/report.md` (under 50 lines): errors per view, inferred curves, anything not traced. Up to 70 steps, short printed output. Save after each view, side_left first. Then stop.
