# Black Hound SUV: visible fine leather texture and GT logo on the steering wheel

Two small things in one job, then stop. Token budget: at most 22 commands, 4 builds, 3 render rounds of one or two pictures. Do not open other briefs, logs, reports or backups. Output under 40 lines per command.

The user: "I want the fine leather texture on both the steering wheel and the dashboard top." In `cockpit_cocoa.png` (attached) both look like smooth plastic: the grain cannot be seen.

- Start from `suv_complete.blend` and the materials made in `finish_suv.py` (both READ ONLY like all existing files). New script `leather_suv.py`, saves `suv_final.blend`, all in `work/suv-interior/`.
- Natural pebbled leather grain on the wheel rim, the dashboard top and the door top rails: irregular small cells (about 1 to 1.8 mm on the dashboard, 0.8 to 1.2 mm on the rim) with soft creases between them, a few finer wrinkles, as bump plus slight change of roughness and colour in the creases. Same leather on all parts, even scale, no stretching at the ends or on the curved front edge, no visible repeat.
- Strong enough to be seen: in the driver's view the surface must clearly read as leather where light falls on it, and in the close-up every cell must show. Still fine and expensive, not crocodile, not orange peel. If the denoiser or the soft focus wipes it out, use more samples, denoise with albedo and normal passes, and keep dashboard and rim in focus.
- Colour stays dark cocoa brown, about sRGB 74, 46, 33 in the picture. The front roll of the dashboard top renders too orange (about 100, 50, 15): bring it to the same cocoa. Rim and dashboard must match.
- The edge where brown meets black along the stitch line is ragged on the right side: make it one clean line under the stitches.

## GT logo in the middle of the steering wheel
- The user wants the "GT" initials in the middle of the steering wheel, the same logo as on the tailgate (attached `gt_close.png`): reuse the letter shapes from `work/badge/build_badge.py` (Saira, weight 800, width 125; loose model `work/badge/gt-silver.glb`), same material values (base 0.85 0.889 0.945, metal 1, roughness 0.188), own material `GT_Silver`.
- On the black hub button, exactly centred, upright when the wheel stands straight, facing the driver, not mirrored. Letters about 55 percent of the button's width, raised about 1.2 mm with a fine bevel, following the button's curve with no gap and no floating. The button stays black; a thin silver ring at its edge, about 1 mm, so it looks like an expensive emblem.
- The logo and ring turn with the steering wheel: parent them to the same object or group as the hub. At most 1,500 triangles.
- Everything else in the car unchanged.

Pictures, 1600x900: `cockpit_leather.png` (same camera and light as `cockpit_cocoa.png`) and `leather_close.png` (part of the rim with stitches in front, dashboard top with its stitch line behind, both sharp) and `hub_close.png` (wheel centre with the GT logo filling half the picture, sharp).
Compare crops of both parts at full size yourself before you finish. End with under 8 lines: measured colours, logo size and centring error in mm, and honestly what still looks wrong.
