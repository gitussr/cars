# Race Car 23: interior wireframe

You do ONE part, named in the prompt, then stop. WIREFRAME AND SHAPE ONLY: no paint, textures or lighting. The user approves the wireframe before any colour.

## Token budget (the user's explicit order)
At most 30 commands, 4 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups. Never print whole files: search for `^def` once, read only what you need. Output under 60 lines per command, at most 2 pictures per round.

## Facts
- Folder `work/car23`. The outside is made by `build_car23.py` into `car23.blend`: do NOT edit either, nor the paint or light scripts (part C may add door splitting, see there). Coordinates (station aft, right, up) in mm; length 4760, wheelbase 2625, roof about 1425 high.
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

## Part C: cage, console, pedals, doors (`ref/cockpit.png`)
1. Roll cage of 38 mm tube with clamps, following pillars and roof, clear of doors and heads. Floor with tread plate, tunnel, console with vent, shifter with round knob and stepped boot (separate object), handbrake, three drilled pedals (separate, hinged), extinguisher with bracket, mirror.
2. Doors: split each outer door along its existing gaps into its own object with the hinge axis at the front edge, opening 65 degrees with no clash; give it inner panel, handle, pull strap, thickness and a finished frame on the body. The closed door must look exactly as now from outside. Do this in `build_interior.py` on a copy of the body.
Pictures: `interior/cockpit.png` again, `interior/doors_open.png`.

End with a summary under 12 lines: done, and honestly what still looks wrong.
