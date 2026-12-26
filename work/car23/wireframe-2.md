# Race Car 23, stage 1 correction round (WIREFRAME ONLY)

Continue from `build_car23.py`. Same rules, output files and view style as `wireframe-1.md`, except where changed here. A backup is in `v1/`; do not touch it. The mesh is clean, but the shape does not follow the drawings closely enough. The user's instruction is to follow the wireframe drawings, and measurements.md calls its own sizes estimates subject to adjustment.

**Rule change:** where drawings and measurements.md disagree, the drawings win. Keep only overall length 4760, width 1940, height 1320 and ground clearance 110 fixed. Update the script's size checks to match. Keep six spokes, five lugs, no lettering or emblems.

## Fix, in this order
1. **Axles.** Measure wheel centres in `side_left` and check with `side_right`. My rough reading of side_left at 4760 mm overall: front overhang about 1095, wheelbase about 2610, rear overhang about 1055. Use your own careful reading. Tyres should fill the arches as drawn; enlarge them if the drawing shows that. Origin stays midway between the axles.
2. **Side proportions.** With the axles moved, re-place windscreen base, roof start and end, door cuts, side scoop, louvres, exhaust and scoop from the side drawing. In the model the cabin, scoop and door all sit too far forward (windscreen base is near x=565 of 1600 in compare_left, drawing about 650).
3. **Nose.** The drawing has a long bonnet falling in a smooth curve to a forward-leaning lip over recessed lamps, then the bumper and a deep curved air dam. The model is upright and boxy with a flat fascia.
4. **Roof and pillars.** One continuous curved surface from windscreen header over the roof into the fastback. Remove the overhanging roof lip, the hard corners at the header and rear pillar, and the flat facets. Narrow, rounded roof in front and rear views; rounded window corners.
5. **Arches and body side.** Arches should swell out of the wings and end lower behind the bumper, as in front and rear. Remove the rectangular patch seams around the wheels and the kinked arch outline; let the grid flow round the openings into the door and nose. In the front view the wings rise above the bonnet edge.
6. **Top view.** Bonnet, scoop, scoop ramp and boot are plain rectangles laid on the body. Give them the drawn tapered, curved outlines. Curve the front corners in plan. Rear window as drawn: rounded opening set in the fastback.
7. **Front parts.** Slim round-section bumper wrapping the corners; three-part lower opening with two uprights; splitter with rounded ends and upturned sides, not a flat plank. Domed headlamps in deep recesses.
8. **Rear parts.** Bumper blended into the body with the plate recess; two separate diffuser groups with three fins each and an open centre, as in `rear`; remove the flat full-width valance and its stray corner flaps. Wing endplates and curved brackets as drawn; wing chord visible in the side view.
9. **Mirrors.** Smaller, rounded, on slim stalks, position as drawn.

## Limits
As in wireframe-1.md: about 60 steps, at most three compare rounds, one Blender at a time. Do 1 to 5 before the rest and look at compare_left, compare_front and compare_top after them. If an item cannot be finished, say so in the report.

## Finish, then stop
Update all views, comparisons and `report.md` (under 60 lines), listing the axle positions used and the remaining differences honestly, worst first. No next stage.
