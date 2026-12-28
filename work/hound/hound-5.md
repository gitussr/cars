# Black Hound emblem: gold game cars too

The user wants BOTH finishes. The silver game cars exist: `work/hound/turbobreak-suv-garage-hound.glb` and `turbobreak-suv-drive-hound.glb`.

At most 10 commands, each Blender run under 90 seconds, one at a time (6 GB RAM). Do not open other briefs, logs or backups, never print whole files. Write only in `work/hound/`; `game-export/` is read-only.

1. Make `turbobreak-suv-garage-hound-gold.glb` and `turbobreak-suv-drive-hound-gold.glb`: identical to the silver files except that `Emblem_Hound` uses `Hound_Gold` (same values as in `hound-gold.glb`). Same emblem mesh, position, node names, wheels, `Badge_Front`. Reuse the export script of part F with a finish option.
2. Re-import all four cars and print for each: node count, triangle count, emblem material name, emblem position. Silver and gold must match in all but the material.
3. If `night_car_gold.png` does not exist, make it: same view and settings as `night_car.png`, gold emblem, 1600x900.

Summary under 8 lines: done, and what still looks wrong.
