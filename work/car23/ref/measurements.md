For your No. 23 classic American muscle racing car, I recommend establishing a fixed dimensional specification before building the 3D model.

Based on your two reference photographs, I'll use a **1960s fastback muscle-car racing configuration with a wide-body Trans-Am-style conversion**.

Important: These are estimated reconstruction dimensions, not factory measurements. The photographs don't provide a known scale.

# 1. Overall vehicle dimensions

| Parameter | Measurement |
|---|---:|
| Overall length | 4,760 mm |
| Overall width | 1,940 mm |
| Overall height | 1,320 mm |
| Wheelbase | 2,743 mm |
| Front track width | 1,600 mm |
| Rear track width | 1,580 mm |
| Ground clearance | 110 mm |
| Front overhang | 850 mm |
| Rear overhang | 1,167 mm |
| Roof length | 1,180 mm |
| Maximum body width | 1,940 mm |
| Approximate weight target | 1,250 kg |

# 2. Body panel measurements

| Component | Length | Width | Height |
|---|---:|---:|---:|
| Front bumper | 180 | 1,940 | 250 |
| Front bonnet | 1,450 | 1,600 | 80–160 |
| Front fender (each) | 900 | 250 | 650 |
| Front grille | 900 | 100 | 180 |
| Front splitter | 600 | 1,850 | 80 |
| Door (each) | 1,050 | 1,150 | 650 |
| Roof | 1,180 | 1,300 | 100 |
| Windshield | 1,100 | 1,250 | 600 |
| Rear window | 850 | 1,150 | 450 |
| Rear quarter panel | 1,000 | 350 | 650 |
| Rear bumper | 180 | 1,940 | 250 |
| Rear spoiler | 250 | 1,650 | 180 |

All dimensions are in millimetres.

# 3. Wheel and tire measurements

Your reference has particularly wide racing tires.

| Parameter | Front | Rear |
|---|---:|---:|
| Tire outer diameter | 680 mm | 700 mm |
| Tire width | 275 mm | 305 mm |
| Rim diameter | 381 mm (15") | 381 mm (15") |
| Rim width | 254 mm (10") | 279 mm (11") |
| Wheel arch diameter | 750 mm | 770 mm |
| Wheel center height | 340 mm | 350 mm |
| Lug count | 5 | 5 |

### Wheel components

| Component | Measurement |
|---|---:|
| Brake disc diameter | 300 mm |
| Brake disc thickness | 28 mm |
| Hub diameter | 140 mm |
| Center cap diameter | 65 mm |
| Lug nut diameter | 22 mm |
| Spoke count | 6 |

# 4. Engine compartment

The engine is not visible in your photographs, so this is an inferred racing configuration.

| Component | Approximate dimensions |
|---|---:|
| Engine block | 750 × 650 × 650 mm |
| Radiator | 650 × 500 × 60 mm |
| Air intake | 450 × 350 × 180 mm |
| Hood scoop | 650 × 400 × 180 mm |
| Air filter housing | 300 × 250 × 120 mm |
| Battery | 280 × 180 × 200 mm |
| Oil pan | 450 × 300 × 150 mm |

# 5. Cockpit measurements

| Component | Width | Height | Depth |
|---|---:|---:|---:|
| Racing seat | 550 mm | 950 mm | 650 mm |
| Steering wheel | 350 mm | 350 mm | 50 mm |
| Dashboard | 1,350 mm | 300 mm | 350 mm |
| Gear shifter | 100 mm | 300 mm | 100 mm |
| Pedal assembly | 450 mm | 250 mm | 350 mm |
| Roll cage tubing | 38 mm diameter | — | — |

# 6. Rear aerodynamic components

| Component | Width | Height | Depth |
|---|---:|---:|---:|
| Rear wing | 1,650 mm | 180 mm | 250 mm |
| Wing endplates | 250 mm | 300 mm | 15 mm |
| Wing supports | 40 mm | 350 mm | 40 mm |
| Rear diffuser | 1,500 mm | 120 mm | 450 mm |
| Diffuser fins | 5 pieces | 120 mm | 400 mm |
| Rear air vents | 350 mm | 120 mm | 30 mm |

# 7. Coordinate system for Blender

Let's establish a permanent coordinate system.

| Axis | Direction |
|---|---|
| X | Left / Right |
| Y | Vertical |
| Z | Front / Rear |
| Front | Negative Z |
| Rear | Positive Z |
| Centerline | X = 0 |
| Ground | Y = 0 |

Recommended wheel-center positions:

| Wheel | X | Y | Z |
|---|---:|---:|---:|
| Front Left | -800 | 340 | -1371.5 |
| Front Right | +800 | 340 | -1371.5 |
| Rear Left | -790 | 350 | +1371.5 |
| Rear Right | +790 | 350 | +1371.5 |

All coordinates are in millimetres.

---

# 8. Blender modelling scale

I recommend using millimetres while modelling, then exporting in metres for Three.js.

The resulting overall dimensions would be:

```text
Length:  4.760 units
Width:   1.940 units
Height:  1.320 units
```

For your game, the origin should be at the centre of the wheelbase and vehicle centerline, with the ground plane at Y = 0.

# 9. Suggested independent object hierarchy

```text
CAR_23
│
├── BODY
│   ├── Hood
│   ├── Roof
│   ├── Door_L
│   ├── Door_R
│   ├── Fender_FL
│   ├── Fender_FR
│   ├── Fender_RL
│   ├── Fender_RR
│   ├── Front_Bumper
│   ├── Rear_Bumper
│   └── Trunk
│
├── FRONT
│   ├── Grille
│   ├── Headlights
│   ├── Splitter
│   └── Hood_Scoop
│
├── REAR
│   ├── Spoiler
│   ├── Taillights
│   └── Diffuser
│
├── WHEELS
│   ├── Wheel_FL
│   ├── Wheel_FR
│   ├── Wheel_RL
│   └── Wheel_RR
│
├── ENGINE
├── TRANSMISSION
├── SUSPENSION
├── EXHAUST
├── CHASSIS
├── INTERIOR
└── ROLL_CAGE
```

---

## One important recommendation

Don't start modelling all components at once.

Build in this order:

1. Chassis and wheelbase.
2. Main body shell.
3. Front and rear fenders.
4. Hood, roof and doors.
5. Wheels and tires.
6. Bumpers and aerodynamic parts.
7. Interior and roll cage.
8. Engine and mechanical components.
9. Small details, rivets, bolts and decals.

**The wheelbase, wheel diameter and body proportions should be locked first.** Otherwise, you risk having beautifully modelled individual components that don't fit together.

For this project, I would treat this table as the initial dimensional specification, subject to adjustment as the wireframe reconstruction develops.


TurboBrake — 5 Premium Racing Liveries
Five distinct identities for your No. 23 muscle racing car:
1. Factory Racing — Racing red, white and black. Classic competition heritage.
2. Night Raid — Matte black, electric lime and graphite. Aggressive stealth aesthetic.
3. Gulf Heritage — Sky blue, orange and cream. Vintage endurance racing inspiration.
4. Kade Freight — Deep purple, gold and black. Corporate rival / villain aesthetic.
5. Island Crew — Tropical teal, ivory and coral. Coastal racing identity.
My favourites are Night Raid and Kade Freight. They have particularly strong visual identities for a racing game.