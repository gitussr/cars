# Race Car 23, stage 1: WIREFRAME ONLY (exterior)

The user wants the wireframe first and approves it before anything else happens. In this stage make no paint, no materials, no reflections, no liveries, no beauty renders.

Follow the user's wireframe drawings in `work/car23/ref/`. Sizes come from `ref/measurements.md` (overall size, wheelbase, tracks, wheel sizes, wheel centres and part names are fixed). Rules when sources disagree:
- `side_left`, `side_right`, `top`, `front`, `rear` decide the shape. `front34` and `rear34` are for checking. The drawings are not perfectly consistent with each other: scale each to the fixed sizes, keep left/right symmetry, and list any conflict you had to settle.
- Wheel: six spokes, five lugs, 15 inch rim, from `wheel.png` for style and measurements.md for size.
- Rear window: open, with the roll cage visible, as in `rear34` and `top`.
- No sponsor names, numbers, emblems or licence plate text. Leave a plain fuel cap. The game name is spelled Turbobreak; never copy the "TurboBrake" lettering from the drawings.

## Build
Repeatable script `work/car23/build_car23.py` that writes `work/car23/car23.blend`. Metres, Blender Z up, ground at Z=0, origin at the middle of the wheelbase, nose towards +Y, car's right side +X (this exports to ThreeJS as nose towards -Z, matching measurements.md).
Separate named objects using the hierarchy in measurements.md section 9: body shell with fastback roof and pillars, doors, bonnet with scoop, four louvre openings and pins, riveted wide arches, grille, headlights, front bumper, splitter with two stays, side exhausts, mirrors, side scoops and C-pillar louvres, rear bumper, six tail lamp units, fuel cap, diffuser fins, wing with endplates and mounts, four wheels with tyre, rim, disc and caliper, and the main roll cage tubes seen through the windows. Interior, engine and underbody come in later stages.
- All quads, no triangles or n-gons. Even, flowing grid like the drawings: lines run along the body and wrap around the arches, with closer lines at creases and openings.
- Target 60,000 to 150,000 quads for the whole exterior.

## Pictures
Clean wireframe views like the drawings: white surfaces, thin black quad edges, slightly heavier outlines and panel gaps, hidden lines removed, white background. Save in `work/car23/views/`: `left`, `right`, `front`, `rear`, `top` (orthographic) and `front34`, `rear34` (perspective), 1600 px wide PNG. Also save `compare_left.png`, `compare_top.png`, `compare_front.png`, `compare_rear.png`: drawing above, model below, same scale.

## Working limits (important: the user's Codex allowance is small)
- Lock the proportions with a rough cage first, compare left, front and top with the drawings, then add detail. At most three compare-and-correct rounds.
- Aim for no more than 60 steps in total. Combine small commands into one step, keep printed output under 40 lines, open an image only when you need it, and do not reread files you wrote.
- PC: 6 GB RAM, no usable graphics card. One Blender at a time (`tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup`), each run under about 90 seconds. Install nothing.
- Write only inside `work/car23/`, and do not change `ref/`. Leave `work/body/` alone.
- Save a working script and .blend at each step.

## Finish, then stop
Write `work/car23/report.md`, under 60 lines: quads, triangles and n-gons per object, measured size against measurements.md, conflicts settled, and visible differences from the drawings, worst first. Do not begin the next stage.
