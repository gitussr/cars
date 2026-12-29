# Race Car 23: glossy chocolate colour version

The user: "want to see glossy chocolate color version." Two looks on the same car, next to livery 01, which stays as it is.

## Token budget (the user's explicit order)
At most 20 commands, 3 render rounds. Do not open other briefs, `codex-*` logs, reports or backups. Never print whole files: read only the ranges of `paint_car23.py` you change. Output under 60 lines per command, at most 2 pictures per round.

## Rules
- Folder `work/car23`. Change only `paint_car23.py`, plus new files `liveries.json` (settings per look: name, colours, wheel and bumper finish, art images) and art in `paint/art/`. Do not edit `build_car23.py`, `lights_car23.py`, `car23.blend`, `ref/`. Livery 01, tyre lettering, lights and flames keep working exactly as now.
- One option picks the look, e.g. `-- --livery chocolate --views front34,rear34`. Without it, livery 01 as now. More looks will be added later the same way. A look other than 01 must NOT overwrite `car23_painted.blend` or livery 01's pictures.
- Run: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python paint_car23.py -- ...`. One Blender at a time, 6 GB RAM. Art with system `python` (PIL). Install nothing.

## Looks
1. `chocolate`: livery 01's layout with every red area (body, wing, mirrors, air dam) in chocolate, stripes and door panel warm cream, 23 and TURBOBREAK and the thin stripes in very dark brown instead of navy, pinstripes cream or soft gold. No red left on the body.
2. `chocolate_plain`: whole body chocolate, no stripes, numbers or door panel; only the small TURBOBREAK windscreen strip.

Paint: rich dark chocolate, like melted dark chocolate, about #3B1C10 as a start. Judge it in the render: clearly brown, never black, red, orange or purple. Deep wet gloss, strong clear coat, sharp reflections, smooth, only a very faint warm depth. Wheels warm gold-bronze, bumper and splitter gloss black, exhaust as now. Studio light as now; if the brown sinks into black, add soft light for these looks only.

## Pictures in `paint/`, 1600x900
`chocolate_front34.png`, `chocolate_rear34.png`, `chocolate_plain_front34.png`, `chocolate_plain_rear34.png`. Skip pictures already up to date; no single command over 8 minutes.

Look at them before finishing: colour, leftover red, cut or mirrored words. Summary under 10 lines: done, and what still looks wrong.
