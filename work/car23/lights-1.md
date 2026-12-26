# Race Car 23: front lights, rear lights, exhaust flame

The user looked at the painted car and said the running lights (DLR) and rear lights are "not okay at all": front lights must be a bluish light with a beam, rear lights must be red, and the exhaust must have a flame. These three are the job; they must be convincing and clearly visible in the pictures.

## Token budget (the user's explicit order)
At most 30 commands, 4 render rounds. Do not open other briefs, `codex-*` logs, reports or backups (`v*`, `p1`), never print whole files; read only the ranges of `paint_car23.py` you change. Output under 60 lines per command, at most 2 pictures per round.

## Facts
- Folder `work/car23`. `paint_car23.py` opens `car23.blend`, paints, saves `car23_painted.blend`, renders to `paint/`. Do not edit `build_car23.py`, `rails.py`, `check_match.py`, `car23.blend`, `ref/`. Put new geometry in a new file `lights_car23.py`, called by the paint script, placed from the measured bounds of the existing objects (`Headlamp_L/R`, fogs `Auxiliary_L/R`, `Bucket_L/R`, `Taillight_L1..R3`, `Pipe_Front_*`, `Pipe_Rear_*`), so it survives a model rebuild.
- Metres, X right, Y forward, Z up. Run: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python paint_car23.py`. One Blender at a time, 6 GB RAM. Add an option to render only named views, so a draft does not render all seven.
- All new parts are separate named objects with their origin at the lamp or pipe mouth, so the game can switch them on and off: `DRL_*`, `Lens_*`, `Projector_*`, `Beam_*`, `TailGlow_*`, `Flame_L/R`. Settings (colours, strengths, on/off) in one block at the top.

## 1. Front lights
Now: flat cream discs like paper. Wanted, inside the same round lamp openings:
- Dark, deep reflector bowl with fine rings; a real projector lens in the middle (glass ball behind a chrome collar); a thin, bright DLR ring round the edge, icy blue-white (about #BFE3FF, core nearly white, blue halo); clear domed cover glass with a small highlight. The bowl must show depth: dark areas between ring and projector. Never one evenly lit disc.
- Bluish-white main beam (about 8000 K, #A9D4FF) from both projectors: a soft visible cone of light in light mist ahead of the car that fades out with distance, and a blue-white pool on the wet floor. Low, slightly down and forward. It must not hide the car's face or turn the paint blue.
- The two small fogs: the same family, small bluish LED look, dimmer. No cream or yellow left anywhere at the front.

## 2. Rear lights
Now: flat pink bars. Wanted: deep pure red (#D00000 to #FF1010), never pink or white.
- Each of the three bars per side: dark red ribbed glass, set back in its black frame, with a brighter red LED line or frame inside and visible depth. Lit parts stay saturated red after tone mapping: lower the strength and keep green and blue near zero, instead of overexposing.
- A red glow on the frame, the bumper and the wet floor behind.
- The two small round reflectors in the rear bumper: dark red glass.

## 3. Exhaust flame
- From the REAR mouth of both side pipes (`Pipe_Rear_L/R`), blowing backward and slightly outward: a short anti-lag burst about 350 to 450 mm long. Small blue-white hot core at the mouth, then yellow-orange, then ragged red-orange tips that break up; semi-transparent, turbulent, no smooth cone or cartoon drop shape. A few small sparks.
- Mouth interior glowing dull orange with heat colours (straw, purple, blue) on the last 100 mm of the pipe. Orange light on tyre, rocker and wet floor, not flooding the whole side.
- Flames must work in a game later: textured crossed planes or a small mesh with an emission and alpha texture made in Python (saved in `paint/`), no smoke simulation.

## 4. Also fix, small
- Windscreen strip: the tops of the letters of TURBOBREAK are cut off by the roof edge. Lower or shrink the word so it is complete with a margin all round.
- Tyres look like plain black rubber: add subtle sidewall rings and tread grooves by material or bump only.

## Pictures in `paint/`
Same studio, a little darker so the lights read, but the paint still clearly visible. Final, 1600x900, about 32 samples: `front34`, `front`, `rear34`, `rear`, `left`, and close-ups `light_front`, `light_rear`, `exhaust_flame`. Do not re-render `right` and `top`. Slight glare/bloom is fine, no washed-out areas.
Look at the close-ups yourself before finishing: ring blue-white with visible depth; bars truly red; flame looks like fire. Summary under 12 lines: done, and what still looks wrong.
