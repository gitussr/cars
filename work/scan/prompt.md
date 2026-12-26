# Task: scan the car reference photos

You are the 3D reference analyst for one hero car in a ThreeJS game called Turbobreak. The attached images are the 24 .jpg files in this folder, attached in alphabetical filename order. Inspect every image. Do not build any 3D model yet, and do not change, move or rename the photos.

Target car: the black facelift Escalade-V (standard length) shown in the white-studio photos. The supervisor counted 13 photos of that car and 11 of other versions (older front end, long ESV, tuned kits). Check this yourself and say so if you disagree. Only target-car photos may define geometry; the others are for general understanding.

Write only these two files:

1. `work/scan/references.json`
   - `images`: one entry per file with `file`, `width`, `height`, `is_target_car`, `variant`, `view` (camera direction, and which side of the CAR is visible), `parts_visible`, `usefulness` (1-5), `notes`.
   - `landmarks`: for the best target-car photos covering front, front three-quarter, side/rear-side, and rear three-quarter, approximate pixel coordinates (original image pixels, origin top left) of clearly visible points: wheel centres, tyre ground contacts, roofline points, windscreen corners, grille corners, light corners, bumper corners, door seams. Give each a `confidence` from 0 to 1. Leave out points you cannot see.
   - `coverage`: for front, rear, top, right, left, dashboard, seat, front_light, rear_light, exhaust: best photos, what is known, what must be estimated.
2. `work/scan/part-spec.md`
   A modelling brief for each part: body panels and seams, glass, grille, front lights, rear lights, bumpers, exhaust, wheels, tyres, brakes, mirrors, roof, dashboard, screens, steering wheel, console and gear selector, seats, door cards. For each: visible shape, element counts (spokes, exhaust tips, light segments and so on), materials, pivot or moving behaviour, a suggested quad topology approach, and an "Estimated" list of what the photos do not show.
   Finish with overall dimensions in metres. Label each as published (with source) or estimated from photos.

Never state something as seen if it is not visible. Real brand badges will be replaced by a fictional brand, so record only their position and size.

Validate that the JSON parses and has exactly 24 image entries. End with a short summary, including any disagreement with the 13/11 split.
