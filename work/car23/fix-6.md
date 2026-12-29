# Race Car 23, fix round 6: tyres, pipes, body faults

You do ONE part, named in the prompt, then stop.

## Token budget (the user's explicit order)
At most 30 commands, at most 4 builds and 3 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups (`v*`, `p1`, `l1`). Never print whole files: search for `^def` once, then read only the ranges you change. Output under 60 lines per command, at most 2 pictures per round, cropped to your part.

## Facts
- Folder `work/car23`. `build_car23.py` makes the shape: (station aft, right, up) in mm, saves `car23.blend`. `paint_car23.py` (materials, livery 01, studio) and `lights_car23.py` (lamps, beams, flames, placed from object bounds) then make `car23_painted.blend` and the pictures; it has an option to render only named views.
- Build, about 25 s: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python build_car23.py`. Paint: same command with `paint_car23.py`. Check, about 25 s: `& ../../tools/blender/blender-4.5.18-windows-x64/4.5/python/bin/python.exe check_match.py`. Never two at once (6 GB RAM). Pipe output through `Select-Object -Last 15`.
- All quads, no folded or twisted faces, mirrored left and right, object names unchanged. Keep length 4760, height 1425, wheelbase 2625, tyre diameters 784/789 mm. Never edit the checks, `ref/`, `trace/`.
- Glossy paint shows every ripple: judge the result in a painted render, not only in wireframe.
- Leave the build, `car23.blend` and `car23_painted.blend` working and in step.

## Part T: tyres and exhaust ends
The user: "tyres are absolutely flat, no patterns. make grooves."
1. Real tread cut into the mesh, not a bump map, as in the attached tread drawing: four deep continuous grooves round the tyre, with a plain centre rib; between the others slanted, slightly curved cuts in a repeating directional V pattern; separate shoulder blocks with cuts that run over the shoulder edge and onto the top of the sidewall. Grooves about 8 mm deep and 9 to 14 mm wide, cuts 5 to 7 mm wide, soft edges, about 60 repeats round the tyre with no seam. Direction mirrored left/right so the V points the right way on both sides.
2. Sidewall: raised rim-protector ring, fine concentric rings and a shallow stepped band, with small raised plain blocks as a pattern. No lettering or brand.
3. All quads, at most 24,000 per tyre. Tread must be plainly visible in the painted front34 and rear34, so use slightly lighter worn rubber on the block tops, dark grooves and satin side light. Keep it real black rubber, not grey plastic.
4. Exhaust: turn the last 200 mm of each REAR pipe end smoothly outward by about 35 degrees, so the flame clears the rear tyre and shoots out to the side and back. The user approved this change from the drawing. Pipe must not touch the tyre or flare, and overall width must not exceed 2000 mm.
5. Flame follows the new pipe direction and never touches the tyre. Seen from behind it now shows a star of crossed planes: give it volume from every angle (more planes round the axis at uneven angles, plus round soft core cards), about 450 mm long.
Pictures: `front34`, `rear34`, new close-up `tyre`, `exhaust_flame`, 1600x900.

## Part F: body faults that the gloss paint shows
1. Under the front bumper beside each small fog lamp, the body rises in a jagged, crumpled fold over the bumper's lower edge. Replace it with the drawn smooth form (`front.png`, `front34.png`): the intake slot tapers to a rounded end, the skin turns cleanly into it, chin roll below.
2. A small dent on each front wing top near the windscreen corner, and a sharp crease on the wing above and outside each headlight: smooth continuous surface, even reflections.
3. Rear bumper corners: thick slab ends standing off the body, with a sharp edge. Drawn (`rear34.png`): the bumper flows round the corner flush with the quarter panel and tapers to a small wedge.
4. Ripples below the pillar slots on the rear quarter, and the straight step between body side and shoulder strips seen from above.
5. Seen from the side just ahead of the rear tyre (`t1/paint/exhaust_flame.png`): an open black wedge between the sill end and the lower front end of the rear flare, and the flare end is a loose flat flap. Close the gap and let the flare end run cleanly into the sill. Keep the new tyres, pipe ends and flame exactly as they are.
Side outline and side curve means must not get worse. Pictures: `front34`, `front`, `rear34`, `light_front`, `light_rear`, 1600x900.

End with a summary under 12 lines: done, and what still looks wrong.
