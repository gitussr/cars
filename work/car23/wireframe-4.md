# Race Car 23, stage 1: rebuild the wireframe ON the traced curves (exterior wireframe only)

The user accepted the traces ("a bit off here and there, but it will do") and asked for the next step. The user's standard: drawing and model must match 100%. Until now the model was shaped by typed estimates and checked afterwards. Now **the traced curves themselves are the construction lines**: the build script loads `trace/*.json` and the surfaces pass through those curves.

Keep the rules of `wireframe-1.md` (all quads, object hierarchy, views, wireframe style, no lettering, numbers, stripes, emblems or paint) and sections A to D and the resume notes of `wireframe-3.md`. This file wins where they differ. Leave `ref/`, `trace/`, `trace-v1/`, `v1/`, `v2/`, `v3-partial/` unchanged.

## 1. Construction curves
- Load the curves and smooth out their small wobbles first (sub-3 px noise from grid lines): fit few-segment smooth splines between real corners; true circles for tyres, rims, hubs, lamps, cap and pipe mouths. Ignore stray cage fragments and the stray line near the lower wiper in `top`.
- Follow `trace/links.md`: side_left gives stations and heights; `top` gives widths and plan shapes, moved to the side stations part by part, never by stretching a whole view; wing chord from `top`; mean of left and right for symmetry. Length 4760, height about 1425, width about 1974.
- Combine side and plan curves into 3D rails: roof centreline and gutter, window openings, waistline crease, bonnet edge and lip, wing tops, arch openings and flare edges, sill, bumper, splitter, scoop, tail edge, wing. Build surfaces through these rails, with cross-sections from `front` and `rear`.

## 2. Surfaces
Rebuild body shell, roof and pillars, bonnet, wings, arches, nose, tail, bumpers, air dam and splitter from the rails; do not patch the old estimated profiles. Reuse good existing parts (wheels, grille, louvre slats, fasteners, cage) but refit them to the traced position and size. Closed smooth lower corners at both ends, no loose flaps, no spikes round the pillar louvres, straight bonnet lip over deep lamp recesses, slim bumper, pierced wing brackets, three-fin diffuser boxes, circumferential tyre grooves. Wheels: six spokes, five lugs.

## 3. Measure against the trace
Update `check_match.py` to compare the model's projected feature edges with the traced curves by name, not just the outer outline: mean and maximum per curve, in mm for side and top. For `top`, compare after moving each part to its side station and state the shift, so real contradictions are separate from modelling errors. Perspective views use the fitted cameras.
Targets: side curves mean at most 5 mm, maximum 15 mm. Top widths and plan shapes mean at most 8 mm, maximum 20 mm. Perspective views mean at most 1% of image width. Exclude the far wing plate in side view, inferred points and interior. Never loosen the check; report misses plainly.
Overlays: drawing pale grey, model feature edges thin red, no other lines.

## Order and limits
Side view rails and body first; build; look at `overlay_left`, `overlay_top`, `front34`, `rear34`; then front and rear shape; then parts. Up to 100 steps and five build-and-compare rounds. PC has 6 GB RAM: one Blender at a time, each run under about 90 seconds, never beside the checker. Save a working script and .blend after every round so a stop loses nothing. Look at the pictures as well as the numbers.

## Finish, then stop
Update all seven views, `compare_*`, `overlay_*`, `match.json` and `report.md` (under 70 lines): results per view, targets met or missed, remaining differences worst first. No next stage.

## Resume notes (2026-12-26, 12:55)
Stopped by the usage limit, not by an error. Continue from the current files (`build_car23.py`, `rails.py`, `check_match.py`; last build 12:52). `match.json` and the comparisons date from 12:49, `report.md` from an old round. Backup: `v4-partial/`, leave it alone. Do not re-read all briefs at length or re-plan; usage is limited, so go straight to these faults, seen by the reviewer in the latest pictures, worst first:
1. **Nose.** The wing side ends in a flat vertical wall at the front (left view x about 130) that swallows the bumper ends and lamp area. In the drawing the wing curves in to the lamp surround, the bumper wraps round the outside of the body, and below it the dam turns under. The bumper end now pokes out as a loose stub by the arch.
2. **Windscreen header.** A notch and gap between roof front edge and pillars (left x about 720 to 760, front view upper corners): the roof overhangs and the frame stands proud of it. Roof, header and pillar must be one continuous skin.
3. **Wavy lines** copied from trace noise: bonnet edge, window top and bottom, fastback edge. Fair them much more strongly; these are smooth strokes in the drawing.
4. **Tail.** The body ends in a vertical cut before the lamps, with stub ends of the bumper and loose edges at the diffuser. Follow the drawn rounded tail and the wrapped bumper.
5. **Arches.** Flares now sit well inside the tyres and pinch in at mid height in front view. In `front` and `rear` they cover the upper tyre and reach about 1870 mm across; only the lower tyre stands proud.
6. **Top.** Straight steps between body side, shoulder and deck strips; they should flow. Vents: use the drawn spacing from `top`, not the uncertain side marks.
7. Pillar louvres: neat recessed slots, no raised loops. Exhaust collar and mirror stalks attached.
Then finish the named-curve check, all pictures and the report. Save after each build.
