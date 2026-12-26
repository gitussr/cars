# Race Car 23: paint and livery (first version)

The user accepted the shape and wants the car coloured with a livery. Do NOT change the shape: no edits to `build_car23.py`, `rails.py`, `check_match.py`, `car23.blend`, `ref/`, `trace/` or any backup.

## Token budget (the user's explicit order)
At most 30 commands and 4 render rounds. Do not open other briefs, `codex-*` logs, old reports or backups, and never print whole files. Output of each command under 60 lines. View at most 2 pictures per round.

## Result
`paint_car23.py`, run in headless Blender: opens `car23.blend`, adds materials, UVs and livery, saves `car23_painted.blend`, renders. It must work again unchanged after the model is rebuilt, so assign everything by object name and position. Keep the livery as its own images and one settings block at the top (colours, number, texture names), so other liveries can be added later.
- Blender, one at a time, never beside another heavy program (6 GB RAM): `& ../../tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python paint_car23.py`
- Folder `work/car23`. Blender metres: X right, Y forward (nose at +Y about 2.36, tail at -2.40), Z up. Length 4.760, width 1.974, height 1.425.
- System Python with PIL 12 and Windows fonts is available as `python` for drawing the livery images. Install nothing.

## Livery 01 "Factory Racing" (attached: the reference strip `paint/ref01.png`; the shape reference is our own model)
- Body gloss red #C41F1E, cream #E5D4BE, navy #0E1F3A. Clear-coat racing paint.
- Broad cream centre band with two navy stripes, continuous from splitter and nose over bonnet, scoop, roof, boot lid and tail; edges straight and aligned across all panels in the top view.
- Sides: large cream panel sweeping back from the front wing across the door, with a sharp dynamic edge into the red rear quarter, as in the reference side view. Big navy italic 23 with a thin cream outline on each door, upright and readable on BOTH sides (never mirrored), clear of the door edges and handle. "TURBOBREAK" in navy or red racing italics behind the number.
- White "TURBOBREAK" on a dark strip along the top of the windscreen. Small 23 on the wing end plates. "TB" on the grille and on the tail panel may be kept, small.
- The game's name is spelled TURBOBREAK. The references show "TurboBrake": that is wrong, never copy it.
- No real company names or logos (nothing from Goodyear, 76, Wynns, Crane, Champion, Brembo, NOS, Sparco, Gulf, Ford or Mercedes). Leave the fuel cap and plate plain; the plate may read TB 23.
- Project side art along X and top art along Z with a clean change-over at the shoulder where the colours agree; no smearing on steep faces, no gaps at panel joints. Textures at most 4096 px on the long side.

## Materials by object
- Paint: body panels, nose, doors, roof, bonnet, scoop, flares, tail, trunk, mirrors, wing blade, end plates, front dam.
- Satin black: grille, intake, louvres, splitter lip, diffuser, rocker, window trim, wipers, wing mounts, cowl, tail lamp surrounds, scoop mouth.
- Wheels: rims dark bronze-gold satin metal with a thin polished lip, tyres matt rubber (no lettering), steel discs, red calipers without text, dark lugs.
- Bumpers: the front blade satin dark chrome as in the reference, the rear bumper body colour. Exhaust brushed steel, pins and rivets steel, roll cage satin black.
- Headlamps warm lit glass with chrome rim, fogs the same but dimmer, tail lamps glowing red behind dark frames.
- Glass: dark smoked windscreen, side windows and rear window. Where a pane is missing, make a simple smooth pane in the paint script, fitted to the trim opening. The interior is empty for now: use dark enough glass and a plain dark interior blocker so nobody looks through the body. The cabin comes in the next stage, so keep panes and blocker as separate named objects (`Glass_*`, `Interior_Blocker`). The door glass must belong to the door (`Glass_Door_L/R`), because the doors will open in the next stage.
- Smooth shading with sharp edges kept by angle, no visible facets on the body and no wireframe overlay in the renders.

## Pictures in `paint/`
Dark studio garage with softly wet reflective floor and long softbox reflections showing the body lines, bright enough to judge the paint. Cycles CPU, denoised, about 32 samples, 1600x900, under about 90 seconds each; draft with 800x450 and few samples. Final: `front34`, `rear34`, `left`, `right`, `front`, `rear`, `top` .png. Set render threads to leave one core free. Save the .blend before rendering.

## Before finishing, check with your eyes
Number and words readable and not mirrored on both sides; stripes line up across nose, bonnet, scoop, roof, boot; no unpainted, black-flecked or see-through panels; spelling. Then write a summary under 12 lines: done, and what still looks wrong.
