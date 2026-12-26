# Car 23 | Exterior wireframe on traced curves

Saved in `car23.blend`. The 98 meshes contain 156,563 quads. The model measures 4760.0 x 1974.1 x 1425.2 mm against 4760 x 1974 x 1425 mm. Wheelbase is 2624.7 mm. Lowest tyre vertices are at ground level.
Front and rear tyre diameters are 784.2 and 789.4 mm. The corresponding rims measure 517.5 and 521.4 mm. Flare spans are 1870.0 and 1858.2 mm. The blade chord is 229.0 mm. Each wheel has six spokes and five lugs.

## Match results

**The model misses the full match target.** The mean for each curve uses the measured trace samples. The view mean weights each curve by its sample count. The peak is the largest individual error. The outline is a separate two-way comparison.

| View | Unit | Named edges mean / peak | Curves met | Outline mean / peak | Outline | Landmarks missed |
|---|---|---:|---:|---:|---|---:|
| left | mm | 7.39 / 276.94 | 32 / 83 | 11.61 / 123.91 | Missed | 9 / 46 |
| right | mm | No trace | n/a | 16.30 / 129.66 | Missed | 26 / 46 |
| top | mm | 21.78 / 160.36 | 18 / 106 | 25.26 / 106.79 | Missed | 48 / 69 |
| front | px | 27.18 / 148.77 | 22 / 82 | 14.47 / 55.53 | Met | 18 / 33 |
| rear | px | 25.65 / 155.10 | 30 / 88 | 21.77 / 105.01 | Missed | 24 / 30 |
| front34 | px | 23.20 / 318.63 | 53 / 106 | 15.64 / 63.94 | Met | 17 / 35 |
| rear34 | px | 26.64 / 279.38 | 56 / 119 | 23.46 / 87.85 | Missed | 19 / 34 |

Side curve limits are 5 mm mean and 15 mm peak. Plan limits are 8 and 20 mm. Orthographic outline limits are 8 and 25 mm with 15 mm for landmarks. Perspective mean limits are 15.36 px end-on and 17.74 px oblique, with landmark limits of 1.5% of image width.
All six trace sets have named measurements in `match.json`. The separate right drawing has no JSON trace, so it has independent outline and landmark checks only. The checker excludes inferred samples, interior traces, the stray plan wiper arm and the opposite wing projection in side view.
Each plan feature uses the translation in its `shift_mm` field. Positive values move the trace aft and down the page. Raw means and registered results are both retained. The table uses registered plan landmarks. The unshifted plan misses 66 of 69 landmarks. Outlines and overlays retain one scale and the complete car in each view.

## Largest remaining differences

1. The bonnet vents are 219 mm apart in plan and about 494 mm apart in the side marks. Using the plan spacing puts the second vent 182.8 mm off on average in side view. Both far plan vent curves pass. The bonnet shut line also misses by up to 259.4 mm where its measured edge ends early.
2. The rear oblique B-pillar trace is 153.4 px away on average. The rear roof edges, glass feet and wing supports differ in overlap. Rear glass base position misses by 98.8 mm after plan registration. The rear outline fails in both rear views.
3. The front scoop ramp sits too high in the fitted front view, with 118.9 px mean error. The front oblique dam trace peaks at 318.6 px. The bumper wraps and the recesses remain shallower in appearance than the drawing.
4. The plan plate projection misses by 94.7 mm on average. Side duct inner edges miss by 55 to 58 mm. The upper tyre shoulders still show outside the flare in the end views. The left front and rear arch openings pass at 0.7 / 6.4 mm and 1.2 / 10.4 mm mean / peak.
5. Side rear bumper mean error is 22.1 mm. The plate and tow eye remain visible in profile. The roof edge misses by 6.9 / 21.4 mm and the side window outer edge by 4.2 / 15.3 mm.
6. Blender validated the quad meshes. A separate diagonal check flagged 16 locally twisted or concave faces, mostly at the rear quarters and ducts. Seven faces have a collinear corner. No face has zero total area. Separate panel seams are not welded across objects.

## Drawing conflicts and construction

Side rim centres govern. Plan wheelbase is 120 mm longer. The front and rear plan rims are foreshortened by about 59 and 52 mm. The side tyres differ by 12 to 13 mm between axes, so the model uses circles.
The front arch is 60 mm shorter in plan and the rear arch 39 mm longer. Screen run differs by 138 mm, door length by 84 mm and exhaust spacing by 73 mm. The independent longitudinal shifts include +142 / +22 mm at the axles, +226 mm at the screen base, +88 mm at the header, +273 mm at the scoop and +14 mm for both vents.
Plan endplate length exceeds the side by 26 mm. The apparent side wing span along the car exceeds the blade chord by 481 mm because the far plate projects forward. End-on drawings show the wing at about 71% and 86% of tyre width. The model uses symmetric plan widths. Further original picks are in `trace/links.md`.

## Quad counts by mesh

Each listed mesh has zero triangles and zero n-gons. Counts are per object.

- `Auxiliary_L` 310, `Auxiliary_R` 310, `Belt` 1360, `Bucket_L` 1056, `Bucket_R` 1056, `C_Louvres_L` 1040
- `C_Louvres_R` 1040, `Caliper_FL` 192, `Caliper_FR` 192, `Caliper_RL` 192, `Caliper_RR` 192, `Cowl` 114
- `Diffuser_L` 2504, `Diffuser_R` 2504, `Disc_FL` 792, `Disc_FR` 792, `Disc_RL` 792, `Disc_RR` 792
- `Door_L` 792, `Door_R` 792, `Door_Trim_L` 1806, `Door_Trim_R` 1806, `Endplate_L` 958, `Endplate_R` 958
- `Fender_FL` 2312, `Fender_FR` 2312, `Fender_RL` 2370, `Fender_RR` 2370, `Front_Bumper` 2616, `Fuel_Cap` 560
- `Grille` 2640, `Headlamp_L` 720, `Headlamp_R` 720, `Hood` 1856, `Hood_Louvres` 944, `Hood_Pins` 944
- `Hood_Scoop` 1212, `Hood_Seam` 852, `Hub_FL` 160, `Hub_FR` 160, `Hub_RL` 160, `Hub_RR` 160
- `Intake_Uprights` 336, `Lugs_FL` 390, `Lugs_FR` 390, `Lugs_RL` 390, `Lugs_RR` 390, `Mirror_L` 544
- `Mirror_R` 544, `Nose` 3864, `Pipe_Front_L` 200, `Pipe_Front_R` 200, `Pipe_Rear_L` 200, `Pipe_Rear_R` 200
- `Plate_Recess` 805, `Rear_Bumper` 5214, `Rear_Deck` 114, `Rim_FL` 2898, `Rim_FR` 2898, `Rim_RL` 2898
- `Rim_RR` 2898, `Rivets_FL` 924, `Rivets_FR` 924, `Rivets_RL` 1056, `Rivets_RR` 1056, `Rocker_L` 255
- `Rocker_R` 255, `Roll_Cage` 3828, `Roof` 5514, `Scoop_Ramp` 1010, `Shoulder_Deck` 710, `Shoulder_L` 1080
- `Shoulder_R` 1080, `Side_Exhaust_L` 3544, `Side_Exhaust_R` 3544, `Side_Scoop_L` 384, `Side_Scoop_R` 384, `Splitter` 7222
- `Splitter_Stays` 784, `Spoiler` 3072, `Tail_Panel` 3884, `Taillight_L1` 668, `Taillight_L2` 668, `Taillight_L3` 668
- `Taillight_R1` 668, `Taillight_R2` 668, `Taillight_R3` 668, `Trunk` 722, `Trunk_Seam` 672, `Tyre_FL` 7408
- `Tyre_FR` 7408, `Tyre_RL` 7408, `Tyre_RR` 7408, `Window_Trim` 6144, `Windscreen` 720, `Wing_Mount_L` 1452
- `Wing_Mount_R` 1452, `Wipers` 468
