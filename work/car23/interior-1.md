# Race Car 23: interior wireframe

You do ONE part, named in the prompt, then stop. WIREFRAME AND SHAPE ONLY: no paint, textures or lighting. The user approves the wireframe before any colour.

## Token budget (the user's explicit order)
At most 30 commands, 4 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups. Never print whole files: search for `^def` once, read only what you need. Output under 60 lines per command, at most 2 pictures per round.

## Facts
- Folder `work/car23`. The outside is made by `build_car23.py` into `car23.blend`: do NOT edit either, nor the paint or light scripts (part O splits the doors on a copy, see there). Coordinates (station aft, right, up) in mm; length 4760, wheelbase 2625, roof about 1425 high.
- New file `build_interior.py`: appends the body from `car23.blend`, measures the real inner space (floor, bulkhead, door skins, roof, windscreen), builds the interior to fit inside and saves `car23_interior.blend`. One function per part, so later parts keep earlier ones.
- Run: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python build_interior.py`. One Blender at a time (6 GB RAM), each run under 90 seconds. Pipe output through `Select-Object -Last 15`.
- All quads, clean flow, real thickness, no intersections with the body or glass. Left-hand drive. Moving parts are separate objects with origin on their axis.
- The game is spelled TURBOBREAK. The seat drawing's "TURBOBRAKE" is wrong: never copy it. The drawings' gauge numbers contain errors: use the numbers below.

## Part D: dashboard and steering wheel (`ref/dashboard.png`, `ref/cockpit.png`)
1. Dashboard 1350 x 300 x 350 mm across the car under the windscreen: padded hood with a rolled lip over the gauges, flat gauge panel with screws, twin air vent with slats, switch panel, passenger panel with raised 23 and two slanted stripes.
2. Gauges, each a separate object with bezel, recessed face, raised marks and numbers, needle as its own object pivoting on its centre: big RPM x1000, 0 to 10; speed km/h, 0 to 280 in steps of 40; OIL bar 0 to 10; TEMP C 50 to 130; FUEL E to F; VOLTS 10 to 16; one small clock.
3. Four toggle switches IGN, FUEL, FAN1, FAN2 with small lamps, and PUMP with a red-type flip cover; each lever and the cover are separate objects on their hinge.
4. Steering wheel 350 mm, three flat spokes with holes, six-bolt hub with round centre, grip rings and top marker, on a column; turns as one object.
Pictures, 1600x900, wireframe over light grey: `interior/dash_front.png` (as `ref/dashboard.png`), `interior/cockpit.png` (as `ref/cockpit.png`).

## Part E: dashboard corrections (attached: `ref/dashboard.png`, then our `i1/interior/dash_front.png` and `cockpit.png`)
Gauges, numbers, switches and wheel details are good: keep them.
1. The dashboard is a flat box. Give it the drawn depth: a thick padded top that rolls forward over the gauges as a hood (about 90 mm overhang at the gauges, 60 mm over the vent), swells up over the driver and the passenger side, and steps back below to the panels. Top runs forward to the windscreen base, closing the black gap; ends meet the door panels.
2. Steering wheel hides the RPM gauge. As drawn, the wheel is centred between RPM and speed gauge, its top rim passes above the gauges and the big gauges are read through it. Move and tilt the wheel (rake about 20 degrees) and gauge cluster accordingly; check from the driver's eye, about 1150 mm above the ground.
3. Pump cover lower end and lever shape as drawn; wheel grip rings without loose edges.
Pictures as in part D.

## Part S: seats (`ref/seat.png`)
Racing seat 550 x 950 x 650 mm as drawn: shell, padded bolsters, sewn cushion rows, two harness holes with frames, back brace with X shape, side brackets, slider rail. Five-point harness with adjusters and round buckle lying on the seat. Raised TB mark and TURBOBREAK on the headrest. Two seats, fitted to floor and roof, driver centred on the wheel.
Pictures: `interior/seat.png` (three-quarter), `interior/seat_views.png` (front, back, side).

## Part R: seat corrections (attached: `ref/seat.png`, then our `i3/interior/seat.png` and `seat_views.png`)
Branding, back brace, brackets, rails, buckle and harness adjusters are good: keep them.
1. The seat is lopsided: one shoulder bolster was cut away for the cage and has a sharp corner. Make the seat exactly symmetric with full, round shoulder bolsters as drawn. Win the clearance by moving the whole seat inward, or narrowing it evenly (520 mm minimum), never by denting one side.
2. Lap belts and crotch strap vanish into the cushions, and a stray piece sticks out beside the right thigh bolster. Belts must lie on top, visible from buckle to where they go down beside the cushion, following the surface.
3. Thigh bolsters look like separate sausages: blend them into the seat front and backrest base as drawn, with a seam. Seat front one rounded roll with two seams, not a box between two posts.
4. Backrest cushions: rows divided into soft pillows with one vertical seam each side, following the bolsters, not plain cylinders. Smooth the stepped outline of the shell edge and bolsters.
Same two pictures as part S, both seats updated, clearance checked again.

## Part C: cage, console, pedals, leftovers (attached: `ref/cockpit.png`, then our `i2/interior/cockpit.png` and `i4/interior/seat.png`)
1. Roll cage of 38 mm tube with clamps, following pillars and roof, clear of doors and heads. Floor with tread plate, tunnel, console with vent, shifter with round knob and stepped boot (separate object), handbrake, three drilled pedals (separate, hinged), extinguisher with bracket, mirror.
2. Dashboard leftovers from part E: the VOLTS gauge is cut by the right wheel spoke (move it up/right beside FUEL as drawn, TEMP and OIL clear of the rim); two open gaps at the windscreen base corners beside the raised centre; wide flat body surfaces at both sides cover the dashboard's upper corners as seen from the driver's eye: find what they are and finish them as door top or dashboard end, without changing the outside.
3. Seats, shape is good, keep it. The passenger seat sits 152 mm behind the driver's because of a cage tube: route the new cage so both seats stand level, unless that is impossible; then say why. Lap belts still sink into the cushion: lay them visibly on top, from the buckle over the cushion to the side.
Doors are part O, not now. Pictures: `interior/cockpit.png` and `interior/dash_front.png` again, `interior/cabin_top.png` (from above, roof hidden, both seats, console, pedals).

## Part O: doors (attached: `ref/side_left.png`, `ref/cockpit.png`)
Doors: split each outer door along its existing gaps into its own object with the hinge axis at the front edge, opening 65 degrees with no clash; give it inner panel, handle, pull strap, thickness and a finished frame on the body. The closed door must look exactly as now from outside. Do this in `build_interior.py` on a copy of the body.
Inner panel as drawn at the left of `cockpit.png`: flat panel with grooves, handle in a frame, pull strap with bolts. Side cage bars must stay clear of the door in every position.
Then, only if budget is left: close the two small triangular gaps at the windscreen base left and right of the raised centre of the dashboard.
Pictures: `interior/doors_open.png` (three-quarter, both open), `interior/doors_closed.png` (left side, closed).

## Part P: last wireframe round (attached: `ref/cockpit.png`, then our `i6/interior/cockpit.png` and `dash_front.png`)
The user APPROVED the interior wireframe. Change only these four things; everything else stays exactly as it is.
1. Roll cage: add the diagonal side bars as drawn, both sides, same 38 mm tube with clamps, in the door openings between the front leg and the main hoop, plus the short braces by the front legs. Leave room to get in, keep handles, pull straps, seats, pedals and gauges clear, and no contact with the doors at any angle from 0 to 65 degrees.
2. The dashboard's left end covers the edge of the TEMP gauge ("50"). Move OIL and TEMP a little inward or slim the end so both whole dials show from the driver's eye, still clear of the wheel rim.
3. Close the small gaps at the windscreen base: two triangles beside the raised centre and the openings at the outer corners by the door tops.
4. The clock is partly behind the wheel rim: move or shrink it so the whole dial shows, not overlapping the RPM gauge.
Keep the clash and door sweep checks passing. Pictures: `interior/cockpit.png`, `interior/dash_front.png`, `interior/cabin_top.png`, `interior/doors_open.png`, all with the doors part built in.

End with a summary under 12 lines: done, and honestly what still looks wrong.
