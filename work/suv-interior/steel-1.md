# Black Hound SUV: shiny steel spokes on the steering wheel

One very small job, then stop. Token budget: at most 9 commands, 2 builds, 2 render rounds. Do not open other briefs, logs, reports or backups. Output under 30 lines per command.

The user: "The middle of the wheel has 3 bars, those look like plastic toys. Make them shiny steel." See the attached `cockpit_leather.png`: the three spokes are flat, pale grey and dull.

- Start from `suv_final.blend` (READ ONLY like all existing files). New script `steel_suv.py`, saves `suv_steel.blend`, in `work/suv-interior/`. The spokes are part of the mesh `D31 Steering wheel | 350 mm`.
- The three spokes become real polished stainless steel: own material `Spoke_Steel` used by nothing else, metallic 1, neutral steel base about 0.62 0.63 0.65, roughness about 0.12 to 0.18, a very faint brushed grain along each spoke. Bright highlights beside dark reflections: clearly metal, not white, not grey paint, no flat even tone.
- Real metal also needs edges that catch light: give the spokes and the edges of their holes a fine rounded edge, about 0.6 to 1 mm, with clean normals. Keep their outline, thickness, holes and position.
- The dark clamps where the spokes meet the rim look like plastic too: make them satin black metal, same shape.
- If the wheel hub's ring of screws shares the old material, the screws become the same steel; the hub stays dark and the GT logo stays as it is.
- Leather, stitches, GT logo and everything else unchanged. No light added to the saved file.

Pictures, 1600x900, same light and exposure as `cockpit_leather.png`, using the photo setup in `leather_suv.py`: `cockpit_steel.png` (same driver camera) and `steel_close.png` (whole hub and all three spokes filling the picture, sharp). The steel must look good in both without retouching the picture.
End with under 6 lines: what changed and honestly what still looks wrong.
