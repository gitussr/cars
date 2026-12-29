# Race Car 23, fix round 7: smooth paint, darker chocolate, last body faults

You do ONE part, named in the prompt, then stop.

## Token budget (the user's explicit order)
At most 30 commands, 4 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups. Never print whole files: search for `^def` once, then read only the ranges you change. Output under 60 lines per command, at most 2 cropped pictures per round.

## Facts
- Folder `work/car23`. `build_car23.py` makes the shape, saves `car23.blend`; `paint_car23.py` + `lights_car23.py` make `car23_painted.blend` and the pictures (options for look and named views).
- Build, about 25 s: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python build_car23.py`. Paint: same with `paint_car23.py`. Check: `& ../../tools/blender/blender-4.5.18-windows-x64/4.5/python/bin/python.exe check_match.py`. Never two at once (6 GB RAM). Pipe output through `Select-Object -Last 15`.
- All quads, no folded faces, mirrored left/right, object names and sizes unchanged. Keep tyres, lettering, pipes, flame, all looks. Never edit the checks, `ref/`, `trace/`. Side outline means must not get worse.

## Part A: no more "dripping" paint, darker chocolate (the user's order)
The user on the chocolate car: "some places colors are bit dripping. polish it more and make it bit darker." The attached close-ups show it: bright reflections break up into wavy, ragged, melting streaks, because the surface under the gloss is uneven.
1. Find the uneven places first with a reflection-stripe or curvature test render, then fix the shape in `build_car23.py`. Never hide them with rougher paint. Places seen: both front wing tops from headlight to windscreen (ragged white streaks along the bonnet gap, a bulge and pinch near the mirror); bonnet ahead of the scoop (torn patch, doubled stripe edges: look for overlapping faces); speckled paint on bonnet and wing tops near the windscreen (overlapping faces, normals or flake); wheel arch lips, with a kink at the upper front; body side below the pillar slots and round the side intake; roof edge above the door; air dam.
2. Goal: each highlight is one long, calm, even band with clean edges that follows the body line. Keep the drawn crease lines, panel gaps and overall shape.
3. Artwork edges (stripes, door panel, pinstripes, 23) crisp and straight, no bleeding or stair steps in close-up (`paint/tyre_text.png` shows stair steps on the pinstripe): use higher artwork resolution if needed, at most 4096 px per image.
4. Chocolate looks darker: body from #522D1B to about #351B0F, a dark 80 percent chocolate. Still clearly brown in the light, not black and not red. Same deep gloss. Cream, wheels and lettering unchanged. Both looks.
Pictures, 1600x900, one view per command: `chocolate_front34`, `chocolate_rear34`, `chocolate_plain_front34`, `chocolate_plain_rear34`, new close-up `chocolate_plain_bonnet` (bonnet, scoop and left wing top), and livery 01 `front34`.

## Part B: front intake, tail lamps, front colours, scoop ramp
1. Front intake beside the fog lamp: a shelf sticks out below it and ends in a blunt block, and the outer end of the opening has jagged steps. Make a smooth rounded opening end and one continuous chin surface, no shelf.
2. Tail lamps: with livery 01 the edge between lamps and rear bumper top looks ragged and glowing. Check whether bumper faces cut into the lamps or it is only lamp glow on the red gloss. Each lamp and its black frame must be whole, with a small clean gap above the bumper, and the glow soft.
3. Side effect of part A, in all looks: materials on the front are swapped. The air dam (big vertical skirt under the bumper) turned black and lost its body colour and centre stripes, while the thin splitter plate at the floor became body colour with stripes. Put it back as in `w1/paint/front34.png`: air dam body colour with stripes, splitter black. Assign by object, not by order or size.
4. Bonnet ahead of the scoop: two hard raised ridges with white streaks remain (`paint/chocolate_plain_bonnet.png`), and fine speckling between the vents and below the windscreen. Make one clean shallow ramp into the scoop and find the cause of the speckling (likely two faces in the same place).
Pictures, 1600x900: livery 01 `front34`, `rear34`, `light_front`, `light_rear`; and `chocolate_front34`, `chocolate_plain_front34`, `chocolate_plain_bonnet`.

No single command over 8 minutes. End with a summary under 12 lines: done, and what still looks wrong.
