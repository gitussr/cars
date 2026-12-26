# Race Car 23, stage 1 matching round (WIREFRAME ONLY)

The user's words: "drawing and model must match 100%". Continue from `build_car23.py` under the rules of `wireframe-1.md` and `wireframe-2.md`, except where changed here. `v1/` and `v2/` are backups; do not touch them or `ref/`.

## A. True proportions first (the earlier comparisons were wrong)
The comparison sheets stretched each drawing separately on each axis, which squashed the side drawing by about 8%. Never do that again: **scale every drawing uniformly**.
- side_left ink box is 2110 x 633 px, side_right 2100 x 631: both length/height 3.33, while the old spec 4760/1320 gives 3.61.
- Keep length 4760 mm. Then height is about 1428 mm. Plan drawing is about 1872 x 777 px, so width is about 1976 mm. Confirm with your own reading, excluding ground shadow.
- Wheels, tyres, windows, everything else come from the drawings at that scale. Tyres are true circles; the side drawings show roughly 775 to 800 mm. Ground clearance as drawn.
- Update size checks. The drawings now set all sizes, not measurements.md.

## B. Compare properly
- `side_left`, `side_right`, `top`: orthographic, one uniform scale, aligned at the wheel centres and ground (top: centreline and ends).
- `front`, `rear`, `front34`, `rear34` are perspective drawings, so an orthographic render can never match them. Fit a camera to each (position, direction, focal length) from clear landmarks: wheel centres, lamp centres, grille corners, roof corners, plate, splitter and wing ends. Render the model from that camera.
- Save for all seven views in `views/`: `compare_<view>.png` (drawing above, model below, same scale) and `overlay_<view>.png` (drawing in pale grey, model outline and panel edges in red on top).
- Write `check_match.py` and `match.json`: per view, mean and maximum distance between drawn and model outer silhouette, and per-landmark error, in mm (px for perspective views). Ignore lettering, shadow, seats and other interior.

## C. Targets
- Side and top: outline mean error at most 8 mm, maximum 25 mm. Landmarks within 15 mm: wheel centres, tyre and rim size, arch openings, window corners, door cuts, side scoop, louvres, scoop, bonnet lip, bumper, splitter, exhaust, wing, mirrors, handle.
- Perspective views: outline mean error at most 1% of image width, landmarks within 1.5%.
- When drawings contradict each other: side_left sets lengths and heights, top sets widths and plan outlines, front and rear set cross-section shape and face details, the 34 views decide the rest. Never fake one view by distorting another. List each true contradiction with its size.

## D. Shape faults to remove
1. Spiky, jagged surfaces at the lower corners behind the front bumper and behind the rear bumper and diffuser. All corners closed and smooth.
2. Wing far too deep in plan. The side drawing shows the far endplate in perspective; the chord comes from `top`. Drawn pierced A-shaped brackets, endplates tapered as in `rear34`.
3. Arches square and stuck on from front and rear. They must be round, swell from the wing and taper inwards toward the bottom, as drawn, with the tyre standing proud below.
4. Headlamps: domed, in deep dark recesses, bonnet lip overhanging them. The air dam curves under the bumper and flares into upturned splitter sides.
5. Side scoop: a real deep opening shaped as in side_left. Pillar louvres: recessed framed slots.
6. Rear: bumper with raised upturned ends, plate recess, two three-fin diffuser boxes, plain fuel cap with hinge.
7. Roof narrower with rounded shoulders and slim, rounded pillars and headers. Windscreen depth in plan as drawn.
8. Bonnet scoop with rounded shoulders and ribbed ramp ahead of it.
9. Wheels: six spokes and five lugs, deep dish and thick spokes from `wheel.png`, plus tread grooves from the car drawings.

Grid: even all-quad flow like the drawings, target 100,000 to 180,000 quads. No lettering, numbers, stripes, emblems or plate text.

## Order and limits
A and B first, then fix the largest measured errors, then D, then measure again. Up to 100 steps and five compare rounds, one Blender at a time, each run under about 90 seconds, short printed output. Save a working script and .blend after each round, so a usage stop loses nothing.

## Finish, then stop
Update all views, comparisons, overlays and `report.md` (under 70 lines): match table per view, targets met or missed, contradictions, remaining differences worst first. Report missed targets plainly; do not loosen the check. No next stage.

## Resume notes (2026-12-26, 11:45)
The run was stopped by low PC memory, not by an error. Continue from the current files; do not redo sections A and B. `build_car23.py` and `check_match.py` were edited at 11:43, after the last build at 11:39, so rebuild and measure first. Backup: `v3-partial/` (leave alone). Reviewer's list from the 11:39 pictures, worst first:
1. Top outline mean error 34.8 mm against 8. In plan the roof pinches in too much and the windscreen is too short and too far back; compare with `top`.
2. Lower corners behind the front bumper still have open, ragged ends (front, front34), and the panel under the rear bumper ends in a loose flap beside the tyre (rear34).
3. Spikes and distorted grid radiating from the pillar louvres (rear34, front34, top).
4. Bonnet lip and shoulders droop at the corners; the drawing has a straight lip over deep, dark lamp recesses.
5. Bumper too thick with blunt ends; wing brackets and diffuser boxes too thin.
6. Tyre tread: the drawings show circumferential grooves; the cross blocks are too strong.
Keep memory use low: close each Blender process before starting the next, and never run the checker beside Blender.
