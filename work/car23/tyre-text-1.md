# Race Car 23: white TURBOBREAK lettering on the tyres

The user: "on tyre write the game's name in white color."

## Token budget (the user's explicit order)
At most 20 commands, 3 builds, 2 small render rounds. Do not open other briefs, `codex-*` logs, reports or backups (`v*`, `p1`, `l1`, `pre6`, `t1`, `f1`). Never print whole files: search for `^def` once, then read only the ranges you change. Output under 60 lines per command.

## Facts
- Folder `work/car23`. `build_car23.py` makes the shape and saves `car23.blend`; `paint_car23.py` and `lights_car23.py` then make `car23_painted.blend` and the pictures (option to render only named views).
- Build, about 25 s: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python build_car23.py`. Paint: same command with `paint_car23.py`. Never two at once (6 GB RAM). Pipe output through `Select-Object -Last 15`.

## Do
1. Word: exactly **TURBOBREAK**, capitals, spelled T-U-R-B-O-B-R-E-A-K. No other word, number or brand.
2. On the outer sidewall of all four tyres, twice per tyre, opposite each other (top and bottom), curved round the wheel centre on the flat part of the sidewall between rim edge and shoulder blocks. Letter tops point outward, away from the wheel centre.
3. It must read correctly from left to right on BOTH sides of the car. Never mirror the left lettering to the right side.
4. Bold, wide, slightly slanted racing letters, the same style as the TURBOBREAK on the door. As tall as the flat sidewall band allows with a clear margin (aim for 45 to 60 mm); each word covers about 100 to 120 degrees of the circle, with even letter spacing.
5. Clean matt white, like painted raised tyre letters: raised about 1 mm, following the sidewall curve, no flicker, no gaps, sharp edges, not glowing. Separate objects or a separate material `Tyre_Letters`, so the colour can be changed or hidden, and turning with the wheel.
6. Flatten the small raised blocks and rings under the letters if they disturb them. Do not change tread, tyre size, rims, body, pipes or flame.

Pictures, 1600x900: `tyre_text` (new, straight side view of the front left wheel, whole tyre in frame), `tyre_text_right` (same, front right wheel), `front34`, `rear34`, `exhaust_flame`. Look at them and check spelling and direction on both sides.

End with a summary under 10 lines: done, and what still looks wrong.
