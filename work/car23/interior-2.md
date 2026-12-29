# Race Car 23, interior colours

You do ONE part, named in the prompt, then stop. The user approved the interior wireframe and these colours. Do not change any shape.

## Token budget (the user's explicit order)
At most 30 commands, 4 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups. Never print whole files: search `^def` first, read only what you need. Output under 60 lines per command, at most 2 pictures per round.

## Facts
- Folder `work/car23`. `car23_interior.blend` (from `build_interior.py`) holds the unpainted body, the interior (parent `INTERIOR`) and doors `Door_L`, `Door_R` (objects, hinge = origin, open by rotation_euler.z = -65 / +65 degrees, left / right). Read it, NEVER save over it. Do not edit `build_interior.py`, `build_car23.py`, `car23.blend`, `car23_painted.blend`.
- The outside is painted by `paint_car23.py -- --livery 01|chocolate|chocolate_plain --views a,b` with `lights_car23.py`, settings in `liveries.json` (cream chocolate #F2DCB6, cream 01 #E5D4BE).
- Run: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python <script>`. One Blender at a time (6 GB RAM), low samples for drafts, one view per command, each command under 8 minutes. Pipe output through `Select-Object -Last 15`.
- The game is spelled TURBOBREAK.

## Colours, approved by the user
- Dashboard top, seats, door panels: black, with CREAM stitching. Dashboard top padded grained leather, matt. Seats: black leather bolsters, slightly different black fabric or suede on the centre pillows, real raised cream thread along the seams and welts; TB and TURBOBREAK on the headrest cream. Door panels black with cream stitch line, metal handle, black strap.
- Roll cage: cream #F2DCB6, satin powder coat; clamps dark metal with bolts.
- Gauges: black faces, white marks and numbers, red needles, thin polished bezels, clean glass that does not hide the numbers.
- Pump switch cover: red. Toggle levers polished metal, small lamps red.
- Pedals, floor tread plates, steering wheel spokes: bare metal, brushed. Wheel rim black suede with cream top marker and thin cream stitching; hub dark with metal bolts.
- Gauge panel, switch panel, console: satin black with fine texture, labels white. Passenger panel black with 23 and two stripes in cream.
- Harness: black webbing, metal buckle and adjusters, small red centre button. Shell of the seats: dark carbon weave, back brace satin black, TB cream.
- Floor and tunnel: dark grey carpet or paint. Shifter knob polished metal or cream, boot black leather. Extinguisher red with metal head and black hose. Mirror black, real reflecting glass.
Real blacks must not become one flat black patch: separate leather, suede, plastic and metal by gloss and grain, all readable in the pictures. No visible noise, no stretched textures, no glow.

## Part A: interior materials (attached: `ref/cockpit.png`, `i7/interior/cockpit.png`, `i7/interior/seat.png`)
New `paint_interior.py` with a function `apply_interior()` that later parts can import, all colours in one table at the top. It opens `car23_interior.blend`, paints the interior, gives the body a plain chocolate stand-in paint and clear glass, soft daylight from windscreen and side windows, and saves `car23_interior_painted.blend`.
Pictures, 1600x900, final quality with denoise: `interior/paint_cockpit.png` (camera as cockpit in `build_interior.py`), `interior/paint_dash.png` (as dash_front), `interior/paint_seat.png` (three-quarter, one seat alone on light grey).

## Part Q: material polish (attached: `j1/interior/paint_dash.png`, `paint_cockpit.png`, `paint_seat.png`)
Colours are right: keep them all. Only these points, in `paint_interior.py`:
1. Wheel spokes look dented around the holes: a shading fault (smooth normals over sharp edges). Flat, clean brushed metal with crisp hole edges. Check pedals and brackets for the same fault.
2. Wheel rim is brownish grey: make it black suede, a little darker, still separate from the hub.
3. Leather looks like smooth plastic or rubber. Give seat bolsters, thigh wings and dashboard top a fine visible leather grain (about 1 mm cells, true scale, no stretching) with softer, broken highlights.
4. Stitching: on the thigh wings the thread sinks into the leather and breaks off; make it continuous. Add one cream stitch line along the front edge of the dashboard top, as on the panels.
5. Harness webbing needs a fine woven look.
Same three pictures again, same cameras.

## Part X: more detail (attached: `ref/cockpit.png`, `j2/interior/paint_cockpit.png`, `j2/interior/paint_dash.png`)
The user loves the colours and asks for a bit more detailing. Keep all colours, shapes and cameras; ADD small real parts. New file `detail_interior.py` with `add_details()`, called by `paint_interior.py` after loading the car; it adds separate named objects (all quads, parent `INTERIOR`, door parts on `Door_L` / `Door_R`), so `car23_interior.blend` stays untouched. No clash with seats, wheel, levers or the doors from 0 to 65 degrees; both big gauges stay readable. In this order, stop when the budget ends:
1. Extinguisher: metal valve head with lever, pressure gauge, black hose with nozzle clipped to the side, cream label with small text. Bracket straps with latches.
2. Console and tunnel: row of screws along the edges, open tray behind the shifter, engraved shift pattern on the knob, ribbed handbrake grip with button and visible cable, seams in the trim.
3. Dashboard: vent slats with small thumb levers, thin metal frame around the vent, engraved plate TURBOBREAK 23 on the panel's free space, fine tick marks and a red zone from 8 to 10 on the RPM gauge, hood seam.
4. Under the dashboard and on the front wall: tidy black cable looms with clips, fuse box, pedal box with springs, heel plate rivets, rubber pads on the pedals.
5. Doors: cream TB mark pressed into the panel, handle with a metal lever and screws, stitched strap, rivet row at the lower edge, kick plate of brushed metal.
6. Cage: weld beads at the joints, clamp bolts, black padding with stitching on the bar near the driver's head.
7. Leather grain and belt weave a little larger and deeper so they show from the driver's seat; still natural.
Real scale, clean, nothing floating. Pictures, 1600x900: `interior/paint_cockpit.png`, `interior/paint_dash.png` same cameras; new close-ups `interior/detail_console.png` (shifter, handbrake, extinguisher) and `interior/detail_door.png` (driver's door panel and side bars).

## Part B: whole car together (attached: `paint/chocolate_rear34.png`, `i7/interior/doors_open.png`)
Bring the painted interior and the split doors into the painted outside for livery `chocolate`: door skins keep the outer paint, stripes, door number and gaps exactly as in the attached picture when closed; jambs and door edges in body colour. Save `car23_complete.blend`. The interior must read clearly through the windows and with open doors.
Pictures, 1600x900: `interior/car_doors_open.png` (three-quarter rear as attached wireframe), `interior/car_front34_open.png` (front three-quarter, driver's door open), `interior/car_closed.png` (left side, closed).

## Part L: soft cabin light (attached: `j4/interior/car_closed.png`, `j4/interior/car_front34_open.png`)
The user wants a soft light in the cabin, because it looks almost black from outside with the doors closed. In `complete_car23.py`, no shape changes to existing parts:
1. One slim roof lamp on the cage cross bar and two small lamps under the dashboard for the feet, warm white (about 3000 K), each a small real part with its own light. Gauges glow softly so the numbers read at night.
2. All in one collection `Cabin_Light` with one strength value, so the game can switch it on and off. Subtle: cage, seats and wheel readable through the glass, outside paint and headlight mood unchanged, no light leaking through body or door gaps, no noise.
Save `car23_complete.blend`. Pictures, 1600x900: `interior/car_closed.png` (same camera), `interior/car_front34_closed.png` (front three-quarter as the open one, door shut), `interior/cabin_night.png` (driver's view at night with the cabin light on).

End with a summary under 12 lines: done, and honestly what still looks wrong.
