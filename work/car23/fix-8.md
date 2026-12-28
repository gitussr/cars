# Race Car 23, round 8: final colour polish, all looks

The user wants the colour finished and polished before the interior goes on.

## Token budget (the user's explicit order)
At most 25 commands, 3 builds, 3 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups. Never print whole files: search first, read only the ranges you change. Output under 60 lines per command, at most 2 cropped pictures per round.

## Facts
- Folder `work/car23`. `build_car23.py` makes `car23.blend`; `paint_car23.py -- --livery 01|chocolate|chocolate_plain --views a,b` plus `lights_car23.py` paint and render, settings in `liveries.json`; livery 01 saves `car23_painted.blend`.
- Run: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python <script>`. Never two at once (6 GB RAM). Check after a shape change: `& ../../tools/blender/blender-4.5.18-windows-x64/4.5/python/bin/python.exe check_match.py`; side means must not get worse than left 11.01, right 17.90.
- All quads, no folded faces, sizes, object names, tyres, lettering, pipes, flame, lamps unchanged. Do not touch `build_interior.py` or `car23_interior.blend`.

## Do
1. Fine speckling (attached close-ups): on the bonnet between and beside the vents, and on the cowl below the windscreen. Find the true cause first (two faces in the same place, shadow terminator on dense small quads, bump or flake scale, denoiser) with one small test, then remove it. No blur trick, no duller paint.
2. Highlight on the wing top near the windscreen and mirror still slightly wavy; body side below the pillar slots faintly rippled: smooth both.
3. Paint finish of all three looks: even deep gloss, same finish on every body panel (bonnet, scoop, doors, wing, mirrors, air dam), no patch that is duller, lighter or noisier. Panel gaps clean and equally dark. Livery 01 red rich and clean, not pinkish in the highlights. Chocolate stays #351B0F.
4. Artwork: stripes run straight over the bonnet gap, scoop, roof and tail with no step; door panel, 23, words and pinstripes sharp.
Pictures, 1600x900, one view per command: livery 01 `front34`, `rear34`, `left`; `chocolate_front34`, `chocolate_rear34`, `chocolate_plain_front34`, `chocolate_plain_rear34`, `chocolate_plain_bonnet`.

End with a summary under 10 lines: done, and honestly what still looks wrong.
