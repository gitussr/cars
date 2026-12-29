# Black Hound SUV: repair after cutting the doors

One job, then stop. Token budget: at most 35 commands, 5 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports, reviews or backups. Output under 60 lines per command. One Blender at a time, each command under 8 minutes.

The user has approved how the four doors open (65 degrees, front hinges, mirrors on the front doors): keep that. But the CLOSED car is no longer the same, outside and inside. That was the most important rule. Attached: `fix_outside.png` (left the approved car, right after the cut) and `fix_panels.png` (left the approved cabin, right after the cut).

Work in new files: copy `doors_suv.py` to `doors2_suv.py`, start again from `suv_colour.blend`, end in `suv_doors2.blend`, including the wheel from `wheel_suv.py`. Everything existing stays READ ONLY.

## Outside, all must look as in the left pictures
1. Base of the A post beside the mirror: the post ends in the air, a loose rail end lies on the wing, small open hole. Post, wing and scuttle must meet as before.
2. Front upper corner of the roof above the front door: torn, open hole, crumpled trim. Clean closed roof edge and gutter as before.
3. Sill below the doors: it was lowered, now a wide dark slot shows under both doors. Outer sill back to its old height and shape. If the door needs room, cut the hidden inside of the sill, not what is seen.
4. Rear wheel arch, front half: a flat plate now stands out into the arch in front of the tyre. Remove it, arch liner as before.
5. Roof side rail over the doors: keep the old visible line; a gap of at most 3 mm where the door frame parts from the roof.
Rule: give the doors room by changing hidden parts, by the thin gaps, or by moving the hinge axis a little outward and forward, never by lowering or removing visible body.

## Inside, doors shut, all must look as in the left pictures
6. A glossy black shell lies over the door panels: it mirrors the gauges and hides part of the panel, its grooves and its stitching. Panel surface matte black as before, the shell behind it.
7. Black gap between dashboard end and front door, and between A post trim and door top: panel and waist rail must run on to the dashboard as before. If the door needs a parting line there, a thin one.

## Doors
8. Rear doors shut: belt shoulder and belt rail touch the C pillar piece. Part them with a gap of about 2 mm.
9. Front doors: smallest clearance to the wing during the swing is only 0.14 mm: at least 2 mm.
10. Sweep check again every 5 degrees from 0 to 65 for each door (neighbour shut and open), print the smallest clearance per door.

## Wheel
11. Leather darker and richer: it renders light orange tan, the user wants DARK COCOA BROWN (as seen in the cockpit picture about sRGB 74, 46, 33 in the mid tones, no orange, still clearly brown and not black), with visible fine grain. Cross stitches finer: thread half as thick, natural cream, not glowing white. No stitches over the cream band at the top.

## Check
Outside: `blender -b --factory-startup --python work/suv-interior/check_outside.py -- suv_doors2.blend after`, then `python work/suv-interior/check_outside_diff.py before after`. The first cut gave 21253 / 3715 / 20865 changed pixels. Target: under 2500 / 1000 / 2500, only thin lines at the gaps, no patches. Look at `outside_check/diff_q.png` and `diff_side.png` yourself.

Pictures: `cockpit_brown2.png` (1600x900, same camera and light as `cockpit.png`), and the three wireframes again as `doors_open_wire2.png`, `doors_side_wire2.png`, `doors_top_wire2.png`.
End with a summary under 12 lines: the numbers from the check, clearances, and honestly what still looks wrong.
