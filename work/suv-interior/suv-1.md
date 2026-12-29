# Black Hound SUV: fit the Race Car 23 interior

You do ONE part, named in the prompt, then stop. The user wants the finished race car interior REUSED in the SUV to save time and tokens: copy and fit, do not redesign.

## Token budget (the user's explicit order)
At most 30 commands, 4 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports, reviews or backups. Never print whole files: search `^def` first, read only what you need. Output under 60 lines per command, at most 2 pictures per round.

## Facts
- Source: `work/car23/car23_interior_painted.blend` (parent `INTERIOR`, painted by `paint_interior.py`, small parts from `detail_interior.py`). SUV: `work/body/body.blend`, built by `build_body.py`. Game files with the hound: `work/hound/turbobreak-suv-garage-hound.glb` and `-drive-hound.glb`, written by `work/hound/exportG.py`. All of these are READ ONLY: never save over them. Everything new goes to `work/suv-interior/`.
- The SUV cabin is empty. Measure first: floor, front wall, door skins, roof, windscreen, wheel arches, glass. Check which way the car faces before placing anything. Left-hand drive.
- Run: `& tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python <script>`. One Blender at a time (6 GB RAM), each command under 8 minutes, low samples for drafts.
- The game is spelled TURBOBREAK. Outside of the SUV unchanged, except the glass tint below.

## User's decisions
- NO roll cage in the SUV (also no clamps, bar padding or cage feet). Doors stay shut for now; opening doors come later.
- Same colours: black, cream stitching, red details, bare metal.

## Part F: fit
New `fit_suv.py`, saves `suv_interior.blend`.
1. Dashboard: widen to the SUV by stretching only plain areas (hood, ends, space between panels); gauges, vents, switches, wheel and lettering keep their true shape. Closes to windscreen base and door panels, no gaps.
2. New floor with tread plates, front wall, wide centre console from the same parts, flat door panels for four doors (same grooves, stitching, handle, strap, TB mark), black headliner, pillar trims, load floor. Simple shapes in the same materials.
3. Seats: raise to SUV height so the driver's eye is about 150 mm below the roof lining and the view passes over the dashboard and the bonnet with the hound; wheel, pedals and shifter in reach. Second row: two copies of the same seat with leg room. No third row.
4. Every "23" becomes BLACK HOUND: passenger panel with stripes, small plate. Extinguisher moves to the side of the console.
5. Check: nothing pokes through body, glass or seats.
Wireframe pictures, 1600x900: `cockpit_wire.png` (driver's eye), `cabin_top_wire.png` (roof hidden), `side_cut_wire.png` (side view, near side hidden).

## Part C: colour pictures (after the fit has been checked)
Front glass and windscreen lighter (about 35 percent smoke), rear privacy glass about 65 percent, so the interior reads from outside but the car still looks black. Soft interior lamps, off by default. Pictures: `cockpit.png`, `rear_seats.png`, `outside_front34.png` at night as `work/hound/night_car.png`.

## Part G: game files
New GLBs here: `turbobreak-suv-garage-interior.glb` and `turbobreak-suv-drive-interior.glb`, made from the versions with hound and GT logo (`work/badge/turbobreak-suv-garage-gt.glb` and `-drive-gt.glb`, read only; if they do not exist, the hound versions) plus the interior. Nodes `Steering_Wheel`, `Shifter`, each needle, toggle and pedal separate with the pivot on the axis, all old node names (`Body`, `Wheel_*`, `Hub_*`, `Emblem_Hound`, `Emblem_Hound_Eyes`, `Emblem_GT`) kept. Garage interior at most 400,000 triangles, driving interior at most 40,000 (no hidden small parts, seats simplified). Materials baked or plain PBR so ThreeJS shows them as in Blender. Check by loading both files again.

End with a summary under 12 lines: done, and honestly what still looks wrong.
