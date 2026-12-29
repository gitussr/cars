# Black Hound SUV: silver "GT" logo on the tailgate

One small job, then stop. Token budget: at most 18 commands, 3 builds, 2 render rounds of one picture. Do not open other briefs, logs, reports or backups. Output under 40 lines per command.

## What the user asked
A "GT" logo at the rear of the SUV, in the centre, in Google's Saira font, silver.

## Design
- Font file: `work/badge/font/Saira[wdth,wght].ttf` (OFL licence, downloaded from google/fonts). Upright, wide and heavy: wght about 800, wdth 125. Make the instance with system Python's fontTools (`python`, not `python -I`) and keep the true letter outlines; only the letter spacing is yours.
- Solid metal letters, 3D: about 8 to 10 mm deep, crisp bevel of about 1.2 mm, flat polished face, thin dark joint line under each letter like the hound has. Two separate letters, no plate, no frame.
- Place: on the car's centre line (x = 0), on the plain painted strip of the tailgate between the rear window and the number plate recess (see the attached picture). Measure that strip on the mesh and make the letters as large as looks right with clear margin above and below: about 55 to 65 percent of the strip height. If the strip is too low for a logo that reads from 8 m away, say so and use the best position on the centre line; never cover the plate, seams, lamps or glass.
- Follow the surface: every letter sits on the paint, tilted with the tailgate and following any curve, no visible gap and no floating.
- Silver: the same values as `Hound_Silver` (base 0.85 0.889 0.945, metal 1, roughness 0.188), its own material `GT_Silver`, so the hound's gold choice does not change the logo.

## Files
- Sources, READ ONLY: `work/hound/turbobreak-suv-garage-hound.glb` and `work/hound/turbobreak-suv-drive-hound.glb`. Axes in the GLB: +Y up, the front of the car is +Z, the rear is -Z. `work/hound/exportG.py` and `fitF.py` show how the hound was appended to a GLB without touching the old data (functions `save`, `hit`, `read`); reuse the method, do not edit them.
- New script `work/badge/build_badge.py`, new files `work/badge/turbobreak-suv-garage-gt.glb` and `work/badge/turbobreak-suv-drive-gt.glb`: old bytes, nodes, materials and names kept exactly, plus one node `Emblem_GT` as a child of `Turbobreak_Car`. Garage at most 6,000 triangles, drive at most 1,200. Also a loose `work/badge/gt-silver.glb`.
- Run Blender: `& tools/blender/blender-4.5.18-windows-x64/blender.exe --background --factory-startup --python-exit-code 1 --python <script>`. One at a time.

## Checks in the script
Reads "GT" and not mirrored when seen from BEHIND the car (camera at -Z looking to +Z, so the G is at +X in GLB axes); centred on x = 0 within 0.5 mm; largest gap to the paint under 0.1 mm; nothing sunk so that the face disappears; margins to window edge and recess in mm; closed mesh with outward normals; old nodes unchanged after loading both files again.
Picture: `work/badge/gt_close.png`, 1200x800, low samples, from behind and slightly to the side.

End with under 10 lines: letter height, position, margins, triangles, and honestly what looks wrong.
