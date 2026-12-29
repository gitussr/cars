# Black Hound SUV: four opening doors

You do ONE part, named in the prompt, then stop.

## Token budget (the user's explicit order)
At most 35 commands, 5 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports, reviews or backups. Never print whole files: search `^def` first, read only what you need. Output under 60 lines per command, at most 2 pictures per round.

## Facts
- Start from the coloured car that `work/suv-interior/colour_suv.py` saved (`work/suv-interior/suv_colour.blend`). That file, `suv_interior.blend`, `fit_suv.py`, `colour_suv.py`, `work/body/*`, `work/hound/*`, `work/badge/*` and `work/car23/*` are READ ONLY. New: `doors_suv.py`, saves `suv_doors.blend`, everything in `work/suv-interior/`.
- Units metres, front of the car is -Y, up +Z, left is +X (check). `work/body/build_body.py`: the outer skins `Front door` and `Rear door` are already separate patches per side; the cuts follow the functions `jamb`, `join`, `backdoor`; behind them are recessed `Shut line` strips. Per side the glass row is A post, Front glass, B pillar, Rear door glass, Divider, Vent glass, C pillar, Quarter glass.
- Interior door panels lie in the collections `BH  /  Doors front` and `BH  /  Doors rear`, with fixed backing parts from `fit_suv.py` (`Door backing`, `Waist rail`).
- Race Car 23 already has opening doors: reuse its method from `work/car23/build_interior.py` (search `door`), do not redesign.
- Run: `& tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python <script>`. One Blender at a time (6 GB RAM), each command under 8 minutes, low samples for drafts.

## Part D: doors and wireframe
1. Four door objects, hinged at their FRONT edge: empties `Door_FL`, `Door_FR`, `Door_RL`, `Door_RR` with the origin on the hinge axis, everything that moves parented to them: outer skin, glass with its channel, window frame, divider and vent glass (rear), moulding, door pull, inner panel with grooves, handle, strap, TB mark, waist rail piece. The outside mirrors go with the front doors only if they are mounted on the door; say which. Cut trims that run past a door gap exactly at the gap.
2. The hinge axis lies just inside the skin, tilted only as much as the body shape needs, so that the door swings out free: front doors open to 65 degrees, rear doors to 65 degrees or as far as they go without touching (at least 55).
3. What an open door shows must be finished: door thickness with closed edges all round, a latch and a simple hinge pair, rubber seal; on the body a closed frame with sill, A, B and C pillar faces, striker and seal. No view into empty body, no paper-thin edges. The dashboard ends, seats and floor stay in the body.
4. With all doors shut the outside must look exactly as before: compare the outer skins, gaps and glass before and after (largest difference in mm).
5. Sweep check every 5 degrees, each door alone, with its neighbour shut and with its neighbour open: no contact with body, wing, wheel arch, seats, dashboard or the other door. Print the smallest clearance per door.
Wireframe pictures, 1600x900, in the style of the existing `*_wire.png` (`wire.js`): `doors_open_wire.png` (front three-quarter, all four open), `doors_side_wire.png` (left side, both open, showing the door frames), `doors_top_wire.png` (from above, all four open).
No colour pictures in this part.

## Part P: colour pictures (after the user has approved the wireframe)
Start from `suv_doors2.blend` (repaired doors plus the brown leather steering wheel). Save `suv_complete.blend`.
The user's final colour for the steering wheel leather (`Wheel_Leather_Brown`) is DARK COCOA BROWN: in the rendered cockpit picture about sRGB 74, 46, 33 in the mid tones, no orange, clearly brown and not black, fine natural cream stitching. In `cockpit_brown2.png` (attached) the wheel is still too red, like mahogany: less saturation, darker. Measure it in the picture, correct the material, and render `cockpit_cocoa.png` (1600x900, same camera and light as `cockpit.png`).
The user also wants the TOP OF THE DASHBOARD in the same dark cocoa brown leather, and the cabin must look like a rich, super expensive car:
- Cocoa leather on the whole padded dashboard top, from the windscreen down to the cream stitch line at its front edge, over the full width; the same leather on the door top rails (`Waist rail`, all four doors) so the brown runs on around the cabin. Below the stitch line everything stays black.
- Leather like in a hand-made luxury car: fine even grain, soft satin sheen (no plastic shine, no flat matte), slightly soft edges, one clean seam where panels meet, small regular cream stitches in a fine groove. No wrinkles, dents or waves in the pad surface: the faint crease lines on the dashboard top in `cockpit.png` must go.
- USER'S EXTRA WISH: a FINE LEATHER TEXTURE that can really be SEEN on both the steering wheel and the dashboard top: natural pebbled grain (cells about 0.8 to 1.5 mm, irregular, soft creases between them) as a normal/bump map plus slight roughness and colour variation, same scale on both parts, no stretching, no visible repeat. It must be readable in the driver's view at 1600x900 near the camera and clearly in a close-up. Render that close-up too: `leather_close.png` (1600x900: part of the rim with stitches in front, dashboard top with its stitch line behind, both sharp).
- Dark enough not to mirror in the windscreen. Same brown as the wheel, measured in the same picture. Bare metal parts cleanly brushed with fine highlights.
- Only the SUV; shapes, gauges, lettering, seats unchanged.
Same materials as the car and the interior: painted door edges, black seals, bare metal latch and hinges. The three wireframe pictures are not needed again. New files only: script `finish_suv.py`; `suv_doors2.blend`, `doors2_suv.py` and `wheel2_suv.py` stay READ ONLY. After building, run `check_outside.py -- suv_complete.blend final` and `check_outside_diff.py after final`: the outside must not change. Pictures 1600x900: `doors_open.png` (front three-quarter, all four open, soft cabin lamps on, night as `work/hound/night_car.png`), `doors_closed.png` (same camera, shut).
Also fix two leftovers from the colour pictures: a small dark scribble on the headlining just above the left rear headrest in `rear_seats.png` (find what it is, render that picture again), and the milky streak across the windscreen in `outside_front34.png` (a lamp reflection: move or shield that light for the glass only).

End with a summary under 12 lines: done, the opening angles and clearances, and honestly what still looks wrong.
