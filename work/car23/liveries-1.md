# Race Car 23: more liveries and colours

The user wants more colour variations and liveries. Livery 01 "Factory Racing" exists. Add four liveries and six plain colours, all on the same car, chosen by name.

## Token budget (the user's explicit order)
At most 30 commands, 4 render rounds. Do not open other briefs, `codex-*` logs, reports or backups (`v*`, `p1`, `l1`), never print whole files; read only the parts of `paint_car23.py` you change. Output under 60 lines per command, at most 2 pictures per round (combine drafts into one contact sheet).

## Rules
- Folder `work/car23`. Change only `paint_car23.py`, plus new files `liveries.json` (all settings: name, colours, wheel and bumper finish, art images) and the art images in `paint/art/`. Do not edit `build_car23.py`, `rails.py`, `check_match.py`, `lights_car23.py`, `car23.blend`, `ref/`. Livery 01, the lights and flames must keep working exactly as now.
- `liveries.json` and the `--livery` option may already exist (chocolate looks): extend them and keep those looks. One option picks the livery, e.g. `-- --livery night_raid --views front34,rear34`. Same UVs and same texture layout for all, so the game can swap a livery by swapping images and a few colour values.
- Run: `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python paint_car23.py -- ...`. One Blender at a time, 6 GB RAM. Draw art with system `python` (PIL). Install nothing.
- TURBOBREAK is the correct spelling; the reference sheet's "TurboBrake" is wrong. Words and 23 upright and not mirrored on both sides, not cut by panel edges. Art clean at panel joints.
- No real company names or logos: no Gulf, NOS, Brembo, Sparco, Goodyear, Ford, Mercedes. "Kade" and "Island Crew" are the game's own names and are fine.

## Four liveries (attached: reference sheet 02 to 05, top to bottom)
- `night_raid`: near-black graphite body, acid lime #B6F000 jagged slashes sweeping up from sills over arches and tail, lime bonnet stripe and splitter, big white italic 23 on doors, satin black wheels with a lime lip.
- `heritage`: vintage endurance style: pale sky blue body, broad orange centre stripe with thin navy edges, orange splitter and sills, 23 in a white roundel on doors and bonnet. No oil company name; use "TURBOBREAK" in a plain orange-and-white round badge of our own design that does not copy Gulf's disc. Silver wheels.
- `kade_freight`: deep purple, golden yellow #F2A900 slashes and pinstripes, large white "KADE" with small "FREIGHT" and a simple gold diamond mark on the doors, 23 smaller on the front wing. Dark bronze wheels.
- `island_crew`: teal body, cream centre band and lower sides, sunset (coral to yellow) with black palm silhouettes on the rear quarters running onto the door, navy 23 on the doors, "ISLAND CREW" on the tail panel. Cream wheels with polished lip.

## Six plain colours (no artwork except a small TURBOBREAK windscreen strip)
`gloss_black`, `racing_red`, `pearl_white`, `electric_blue` (metallic), `british_green` (metallic, with a thin gold pinstripe), `burnt_orange` (metallic). Each with a wheel finish that suits it. Metallics need visible fine flake and depth, not plain flat colour.

## Pictures in `paint/`
- Liveries: `<name>_front34.png` and `<name>_rear34.png`, 1200x675, about 24 samples.
- Plain colours: `<name>_front34.png`, 1200x675.
- `all_liveries.png`: contact sheet of all eleven looks with names, made with PIL.
Render in batches so that no single command exceeds about 8 minutes, and skip pictures that already exist and are up to date, so a stop loses nothing.
Look at the contact sheet before finishing: spelling, mirrored text, cut words, gaps, real logos. Summary under 12 lines: done, and what still looks wrong.
