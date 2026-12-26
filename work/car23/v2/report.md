# Car 23 · Exterior wireframe correction

124,695 quads across 91 meshes. Every mesh has zero triangles and zero n-gons.

## Measurements in millimetres

| Dimension | measurements.md | Model |
|---|---:|---:|
| Length × width × height | 4760 × 1940 × 1320 | 4760.0 × 1940.0 × 1320.0 |
| Front / rear overhang | 850 / 1167 | 1094.0 / 1039.0 |
| Wheelbase | 2743 | 2627.0 |
| Front / rear track | 1600 / 1580 | 1566 / 1532 |
| Front / rear tyre diameter × width | 680 × 275 / 700 × 305 | 740 × 346 / 748 × 386 |
| Front / rear rim diameter × width | 381 × 254 / 381 × 279 | 474 × 302 / 474 × 332 |
| Ground clearance excluding wheels | 110 | 110.0 |

Blender wheel centres in mm (X, Y, Z) are front (±783, +1313.5, 370) and rear (±766, −1313.5, 374). Left is negative X. The origin is midway between axles at ground level.

## Drawing conflicts

- At 4760 mm overall, side_left gives hub centres at about 512 and 1676.5 px between ends at 27 and 2137 px. Mirrored side_right gives about 1699 and 539 px between 2159 and 60 px. Both give about 2627 mm spacing. The left view sets the overhangs.
- The drawings stretch differently with each axis scaled to the fixed envelope. The wheels stay circular, with diameters between the side and end estimates. Six spokes and five lugs per wheel follow the brief.
- Side view controls the screen, scoop and wing chord. Plan controls the panel taper and open rear window. The rear drawing sets the two banks of three fins, overriding the five in the table.

## Visible differences, largest first

- The wing extends farther forward over the boot than in plan, to show the long chord in profile. The endplates are closer to the side drawing than the narrower front view.
- The lower nose and rear bumper returns still show pointed edges in three-quarter views. The rear fins hang lower than in profile to match the rear drawing. The splitter and wing brackets have simpler sections.
- The windscreen is shorter in plan. The header corners are thicker and the open windows reveal fewer tubes than the drawings. The side scoops and pillar vents are shallow.
- The arch feet turn down more abruptly, and grid spacing tightens at the shoulders. Tread, fasteners and lamp lenses have less detail.
- Separate quad surfaces have open boundaries and some overlaps where trim meets bodywork.
- The open windows show cage tubes only. Interior, underbody, lettering, numbers, emblems and plate text are intentionally absent.

## Mesh census

Counts are quads / triangles / n-gons per named mesh. Each mesh in a group has the stated count.

- Fender_FL, Fender_FR **1702/0/0** · Rivets_FL, Rivets_RL, Rivets_FR, Rivets_RR **924/0/0** · Fender_RL, Fender_RR **1658/0/0**
- Door_L, Door_R, Disc_FL, Disc_FR, Disc_RL, Disc_RR **792/0/0** · Shoulder_L, Shoulder_R **1056/0/0** · Door_Trim_L, Door_Trim_R **1026/0/0**
- Hood **1800/0/0** · Hood_Seam **828/0/0** · Shoulder_Deck **640/0/0**
- Cowl, Rear_Deck **144/0/0** · Hood_Louvres **832/0/0** · Belt **1022/0/0**
- Trunk **532/0/0** · Trunk_Seam **396/0/0** · Roof **4924/0/0**
- Window_Trim **3856/0/0** · C_Louvres_L, C_Louvres_R **480/0/0** · Nose **2294/0/0**
- Front_Bumper **2000/0/0** · Grille **3098/0/0** · Intake_Uprights **336/0/0**
- Headlamp_L, Headlamp_R **680/0/0** · Auxiliary_L, Auxiliary_R **290/0/0** · Tail_Panel **2196/0/0**
- Taillight_L1, Taillight_L2, Taillight_L3, Taillight_R1, Taillight_R2, Taillight_R3 **340/0/0** · Fuel_Cap **400/0/0** · Rear_Bumper **4066/0/0**
- Plate_Recess **637/0/0** · Splitter **5224/0/0** · Splitter_Stays **784/0/0**
- Diffuser_L, Diffuser_R **1782/0/0** · Spoiler **2880/0/0** · Endplate_L, Endplate_R **588/0/0**
- Wing_Mount_L, Wing_Mount_R **1448/0/0** · Hood_Scoop **1104/0/0** · Scoop_Ramp **320/0/0**
- Hood_Pins **860/0/0** · Wipers **420/0/0** · Mirror_L, Mirror_R **522/0/0**
- Tyre_FL, Tyre_FR, Tyre_RL, Tyre_RR **6528/0/0** · Rim_FL, Rim_FR, Rim_RL, Rim_RR **2490/0/0** · Lugs_FL, Lugs_FR, Lugs_RL, Lugs_RR **390/0/0**
- Hub_FL, Hub_FR, Hub_RL, Hub_RR **160/0/0** · Caliper_FL, Caliper_FR, Caliper_RL, Caliper_RR **192/0/0** · Side_Scoop_L, Side_Scoop_R **261/0/0**
- Rocker_L, Rocker_R **220/0/0** · Side_Exhaust_L, Side_Exhaust_R **3088/0/0** · Roll_Cage **3828/0/0**
