# Race Car 23, fix round 5 (exterior wireframe only)

The user's standard is perfection: the model must look like the drawing, part by part. You do ONE part, named in the prompt, then stop. Other parts are done in separate sessions.

## Token budget (the user's explicit order)
The last session re-sent a growing context 100 times and used about 10 million input tokens. This one must stay small.
- At most 30 commands. Combine related reads and edits into one command. Think, then make all edits for a build together. At most 4 builds.
- Everything needed is here. Do NOT open: other briefs (`wireframe-*.md`, `trace-*.md`), `codex-*` logs, `report.md`, the backups `v1 v2 v3-partial v4-partial v4 v5a v5b v5c v5d trace-v1`, `ref/measurements.md`.
- Never print a whole file. `build_car23.py` is 1400 lines: list its functions once with a search for `^def`, then read only the ranges you change. Read `check_match.py` only if a check itself is broken.
- `trace/*.json` are 0.5 MB each: load them in Python and print only the few numbers you need, never the raw file. Curve names end in `.a`/`.b` for the two sides in front and rear.
- Keep every command's output under 80 lines; pipe builds and checks through `Select-Object -Last 15`.
- Look at no more than 2 pictures per build, only of your own part, cropped to it.

## Working facts
- Folder `work/car23`. Coordinates in `build_car23.py`: (station aft, right, up) in mm. `rails.py` loads the traced curves. `mark`/`line` name the edges that the checker compares.
- Build, about 25 s: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python build_car23.py`
- Check, about 25 s, only after Blender has exited: `& ../../tools/blender/blender-4.5.18-windows-x64/4.5/python/bin/python.exe check_match.py`. Writes `match.json`, `views/compare_*.png`, `views/overlay_*.png`.
- PC has 6 GB RAM: never run two of these together.
- All quads, no folded or twisted faces, left and right mirrored, separate named objects as now. Keep length 4760, height 1425, width 1974, wheelbase 2625, tyres 784/789 mm. No lettering, logos, numbers, stripes, plate text or paint.
- Lengths and heights come from the side drawing, plan shapes from the top drawing. The SHAPE of a face (nose, tail) and its proportions come from the front, rear and angled drawings.
- Leave `ref/`, `trace/` and every backup unchanged. Never loosen or edit the checks to improve a number. Do not change parts outside your own except where they join it.
- Never bend a surface to hit a pixel in a perspective view (front, rear, angled) if that makes the side or top view worse. Perspective pixel positions are a guide to proportions; the drawings disagree by some depth and pitch. Side outline and side named-curve means must not get worse than before your session.
- Judge by eye too: compare your part with the drawing after each build. Matching numbers with a wrong-looking shape is a fail.
- If a build fails at the end, restore the last working state; leave `build_car23.py` and `car23.blend` working and in step.

## Part A: front
Pixel values are on the 1600-wide `overlay_front.png` canvas, centre x = 800. Seen by the reviewer, worst first:
1. The whole face is too narrow against the tyres. Lamp centres: drawn x 278 / 1322, model 318 / 1280. Lamp recess outer ends: drawn about 157 / 1443, model about 205 / 1395. Bumper ends: drawn 107 / 1490, model 140 / 1462. Splitter ends: drawn 110 / 1490, model 160 / 1440. Dam top corners: drawn 140 / 1460, model about 205 / 1395 with a step below the flare.
2. The body between lamps and flares is too narrow and the flares are stuck on beside it as flat bands. Drawn: the wing crowns swell smoothly into full, rounded flares whose outer edge reaches x 62 / 1538 at about y 450, covering the upper tyre; they then sweep inward down to the bumper ends, exposing the lower tyre. In `front34` each flare is a wide rounded lip hugging the tyre top, not a thin upright strip.
3. Lamps: drawn as large round lamps deep inside a dark rectangular recess with rounded corners, framed by a continuous lip running over lamps and grille. The model's lamps sit almost flush beside the grille.
4. Bumper: drawn as one slim blade with a crease, curving back round the corners to a tapered end just ahead of the arch. The model has a round pipe with blunt ends.
5. Lower face: the intake is a wide slot that tapers at its ends beneath the bumper, over a rounded chin roll. The dam then flares out smoothly to the splitter and to upright side plates with rivets, in front of the tyres. The model's intake is a small rounded box and its dam meets the arch in a ragged step.
6. Bonnet scoop and ramp: drawn mouth centre y about 338, model about 258; the ramp starts at y about 458 in the drawing, with ribs flowing into the mouth. Bonnet pins: drawn x 387 / 1212, y 410; model 434 / 1165, y 355. The fall of the bonnet toward the nose and the fitted camera pitch may both contribute; find the true cause before moving parts, and keep the side-view bonnet line on its trace.

## Part B: tail
1. Side view: the body ends in a flat vertical step with lamps, plate and tow eye sticking out behind it. Drawn: the quarter panel runs on to a softly rounded tail, slightly leaning, lamps not visible in profile, and the bumper is a small wedge-shaped corner flush with the body; the lower edge rises gently to the diffuser. Follow `tail.deck`, `tail.bumper`, `tail.lower`, `silhouette` in side_left.
2. The rear bumper is a loose bar with upturned ends. Drawn: a body-width moulding that is part of the tail, with a soft crease, wrapping flush round the corners, turning up beside the lamps, with a clean notch for the plate.
3. Tail lamps: too small and shallow. Drawn: three tall thick-framed rounded rectangles per side, almost touching, in a dark recess that follows the corner of the tail.
4. Rear flares: as at the front, full and rounded, flowing out of the quarter panel and covering the upper tyre, then sweeping inward to the bumper; now flat stuck-on bands.
5. Rear window, boot lid and roof: drawn window is wider and the pillars slimmer; boot shut lines run cleanly from window corners to the tail edge; now they kink around the wing feet.
6. Plate frame, tow eye and diffuser: tidy boxes with three upright fins each, hung directly below the valance. The two loose slivers under the diffuser must go.

## Part C: wheels and side details
1. Wheels: spokes are thin, pinched and curved. Drawn (see `wheel.png` and the angled views): thick, straight, blunt spokes with a flat face and side walls, running from a solid raised hub to a deep stepped rim, with brake disc visible between. Keep six spokes and five lugs with centre cap.
2. Tyres: drawn full and round-shouldered with close circumferential grooves; now they look like stacked rings from the angled views.
3. Side scoop behind the door: drawn as a clean deep opening, tall at the front edge and tapering to the rear with a smooth rounded lip that grows out of the quarter panel; now a small frame with uneven inner edges.
4. Five pillar slots: neat, parallel, equal, recessed, with thick smooth rims; now jagged with distorted mesh around them.
5. Side exhaust: straight pipe with clean open flared mouths and two slim collars; remove the pointed fragments at its ends.
6. Mirrors: drawn as a smooth egg shape on a slim stalk rising from a small foot on the door; from the side the model shows a square-cut box.
7. Windscreen, side window frames and gutter: single clean smooth lines without jagged doubled edges at the roof corners.

## Part A2: repair of the front after Part A
Part A got the face width, lamp spacing, bumper and splitter width right: keep those. But it bent the bonnet to hit pixels in the front view. The reviewer's pixel targets for scoop, ramp and pins caused that; they are withdrawn. The good earlier bonnet is in `v4/build_car23.py`: this is the one backup you may read, only the functions you restore (compare the two files with a diff limited to `body`, `deck`, `equipment` and their helpers, output capped at 80 lines).
1. Bonnet: now sunk into a hollow in the middle, with raised wing tops beside it, and in side view there is a notch and a separate low lip at x about 80 to 180 of `compare_left`. Restore the smooth, gently crowned v4 bonnet whose side line runs in one unbroken curve down to the lip (`bonnet.edge`, `bonnet.lip`, `silhouette`), flowing across the wider wing tops and into the new wider lip without a step.
2. Scoop: now a tall hood with a small mouth low down. Drawn: a low wide scoop whose mouth fills nearly all its front face, with a thin rounded rim; ramp nearly flush with the bonnet, with soft ribs. Restore v4 proportions, with the thin rim and large mouth.
3. Pins sit on the bonnet surface, tethers lie along it to the lip.
4. Flares, front and front34: at the top the flare still starts as a step outside the wing. Blend the wing into it with one smooth swell, and make the lip roll round the tyre top. The lower end finishes behind the bumper tip without the ragged pieces now visible between flare, dam side plate and tyre (front, x about 130, y 740 to 960 of the drawing canvas).
5. Bumper: in side view it is now a thin flat blade; drawn about 35 px deep at `compare_left` scale, a full soft D section with one crease, tapered only at the ends (`bumper.upper`, `bumper.lower` in side_left).
6. Side view of the dam: the dark open box behind the stay is a loose intake frame; close it into the chin roll as drawn.

## Part D: final polish, front and tail
Keep everything that is already right; small local corrections only. Worst first:
1. Tail bumper corners flick outward like fins in `rear` and `rear34`, and stand off the body in side view. Drawn: the end turns up beside the lamps but lies flush in the quarter panel, ending in the small wedge of `tail.bumper` in side_left.
2. Flares, front and rear: where the flare leaves the wing there is still a step seen from the front, rear and angled views. Drawn: wing or quarter panel swells into the flare in one soft concave-to-convex curve; rivets sit just outside that line.
3. Headlamps sit almost flush. Drawn: lamp and rim set back in a deep box recess, recess walls visible all round, surrounding lip continuous over lamps and grille.
4. Chin: a full round roll beneath the intake slot, whose ends taper; the dam starts below that roll. Close the open intake frame seen behind the stay in side view.
5. Boot shut lines kink near the wing feet; drawn as one clean line per side from the window corner to the tail edge. Rear window still narrower than drawn, pillars too heavy.
6. Plate and tow eye still stick out in profile: seat them in the recess.
7. Mesh: find and repair twisted, folded or concave quads over the whole car (two known on the lower tail panel). Report the count before and after.
8. Only if commands remain: mirror stalk visible between egg and door foot; exhaust front mouth a clean open ring without the overlapping loop seen in front34.
Finish by rewriting `report.md` in under 40 lines with the current numbers and remaining differences.
