# Build the game files for two Turbobreak cars and put them into the game

You are Claude or Codex working in the game's own project (ThreeJS). The two cars are FINISHED Blender models, approved by the user, and the sounds are finished. The game files (GLB) do not exist yet. Your job: **A** make them, **B** connect them to the game.

## Save tokens
- Read this file, then the game's own code. Nothing else from the car repository is needed.
- Never open `.blend` or `.glb` as text, never print whole object lists. All important names are below.
- Do not remodel, repaint or redesign anything. If something looks wrong, tell the user.
- One agent at a time on the same files. One Blender job at a time (each car needs about 2 to 3 GB of memory).
- Write one export script per car, test with a small render or a ThreeJS page, correct, stop.

## Files here
| File | What it is |
|---|---|
| `source/suv.blend` | Black Hound SUV, complete: interior, four doors, bonnet hound, grille name |
| `source/car23.blend` | Race Car 23, complete: interior, two doors, painted. Pictures are packed inside |
| `source/gt-silver.glb` | The silver GT logo for the SUV's tailgate. NOT in `suv.blend`, add it |
| `source/old_suv_export_example.py` | Script that made the earlier SUV game file (no interior, no doors). Good for glass and wheels. It adds the grille name itself; `suv.blend` already has it (text object `Coachbuilder inscription`). An example, do not run it unchanged |
| `pictures/` | How the cars must look. Open only the one you need |
| `hound-garage.js` | Bonnet hound: silver, gold or none, and glowing eyes |
| `sound/` | Engine and effect sounds, calculated live. Keep the four files together |

Blender 4.5 LTS is needed. On the user's computer: `C:/Users/C4/Desktop/cadd/tools/blender/blender-4.5.18-windows-x64/blender.exe`. Run it with `-b --factory-startup --python script.py -- arguments`. Never save over the files in `source/`.

# Part A: make the game files

Make four files: `suv-garage.glb`, `suv-drive.glb`, `car23-garage.glb`, `car23-drive.glb`.

## Size limits (triangles)
| | Now in Blender | Garage | Drive |
|---|---|---|---|
| SUV | 2.93 million | about 1.6 million, interior at most 400,000 | about 330,000, interior at most 40,000 |
| Car 23 | 2.19 million, studio included | about 1.2 million | about 300,000 |

These are targets. Reduce hidden parts, stitches, screws, seats and tyres first; keep the outer body shape clean. Join the still parts by material, so the game draws few objects.

## Export rules
- Metres, wheels on y = 0, +Y up, **nose to +Z in the finished GLB**.
- **SUV:** its nose points to -Y in Blender, so the normal glTF export is already right.
- **Car 23:** its nose points to +Y in Blender. Turn the whole car 180 degrees about the vertical axis at the export root.
- Leave out studio, floor, walls, cameras and lights. In `suv.blend`: collections `06 / Photo stations`, `07 / Softboxes`, `BH / Views`, `BH / Cabin lights`. In `car23.blend`: collection `Studio`, all lights, `Wall trim*`, and the light effects `Beam_*`, `TailGlow_*`, `Flame_Light_*`; make lights and flame in the game instead. The collections named "lighting receivers" are real car parts: keep them.
- glTF cannot store Blender's procedural materials (16 in the SUV, 12 in car 23). Bake them to textures or replace them with plain values. Glass becomes a simple transparent material (see the example script).
- **Must stay visible:** the fine leather grain on the SUV's steering wheel and dashboard top. Bake it as a normal map (with UVs), colour dark cocoa brown, about sRGB 74, 46, 33. The user asked for this specially. In `pictures/cockpit.png` the grain was strengthened in the finished photo, not in the model, so the game needs a somewhat stronger normal map plus slight darkening in the creases to look the same from the driver's seat. `pictures/leather_close.png` shows the true model.
- Textures: at most 2048 px for garage, 1024 px for drive. Car 23's side paintings may stay 4096 px in the garage file.

## Nodes to create, same names in all four files
| Node | From (Blender) | How the game moves it |
|---|---|---|
| `Steer_FL`, `Steer_FR` | SUV: empties `Steer • Front.L/R`. Car 23: new parents at the front wheel centres | `rotation.y` = angle in radians, + is left |
| `Wheel_FL/FR/RL/RR` | SUV: empties `Spin • ...`. Car 23: empties `Wheel_*` (check that brake calipers do not spin) | `rotation.x += speed / radius * dt` |
| `Door_FL/FR/RL/RR` (SUV) | empties of the same name, hinge already right | `rotation.y`: FL and RL 0 to -65 degrees, FR and RR 0 to +65 |
| `Door_FL/FR` (car 23) | meshes `Door_L` (-0.825, 0.55, 0.64) and `Door_R`, with their children | `Door_FL` 0 to -65 degrees, `Door_FR` 0 to +65 |
| `Steering_Wheel` | see below | turns about its own column |
| `Emblem_Hound`, `Emblem_Hound_Eyes` (SUV) | same names; join `Emblem_Hound.001` to the hound. The hound needs its own material named exactly `Hound_Silver`, the eyes `Hound_Eyes`: the hound script looks for these names | through `hound-garage.js` |
| `Emblem_GT` (SUV) | `gt-silver.glb`, at (0, 1.282, -2.711) in GLB coordinates | fixed |

Wheel radius: SUV 0.419 m, car 23 front 0.392 and rear 0.395 m.

**Steering wheel, SUV:** object `D31 Steering wheel | 350 mm` with its stitches (a separate object), `D31 | Steel spokes` and the two `GT |` parts. The spokes must stay shiny polished steel (`Spoke_Steel`: metallic 1, low roughness), as in `pictures/steering_wheel.png`. Its origin is at 0,0,0, so move the pivot to the hub centre: (0.45, -0.294, 1.292) in Blender; it turns about the direction (0, 0.94, 0.342). **Car 23:** `D31   Steering wheel  |  350 mm`, pivot already right, turns about its local Y in Blender.

Optional, only if it is easy: car 23's needles (`D12 ... | pointer`, local Y), pedals (`C08`, local X) and gear lever (`C05`) have correct pivots and could be separate nodes. In the SUV the pivots of such parts sit at 0,0,0 and would have to be set first.

## Check part A
Load each GLB in ThreeJS with an environment map: nose to +Z, wheels on the floor, all doors open outward and close without gaps, no missing or black parts, triangle count within the limit. Show the user a picture of each car with doors open **before** you start part B.

# Part B: connect the cars to the game

Paint and chrome need `scene.environment` (HDRI or RoomEnvironment), otherwise the cars look black. ACES tone mapping suits them. If the game drives towards -Z, turn the car with `rotation.y = Math.PI`. The game is spelled TURBOBREAK. The SUV is called "Black Hound"; car 23 has no hound.

## Sound (full list of commands at the top of `sound/car-sound.js`)
```js
import { CarSound } from './sound/car-sound.js';
const listener = new THREE.AudioListener(); camera.add(listener);
// after the player's first click or key press, browsers need one before any sound:
await listener.context.resume();
const sound = await CarSound.create(listener.context, 'suv');      // or 'race23'
const speaker = new THREE.PositionalAudio(listener);
speaker.setNodeSource(sound.output); car.add(speaker);
sound.start();                          // cold start with the hound's growl the first time
sound.rpm(rpm); sound.throttle(0.8);    // every frame, from the game's own physics
sound.horn(true); sound.horn(false);
sound.play('door_open');                // door_shut, lock, gear_lever, hound
sound.on('flame', s => showFlame(s));   // show the exhaust flame together with its bang
sound.dispose();                        // when the car leaves the game
```
Without own engine physics: `sound.gear(1)` and `sound.throttle(x)`, then read `sound.state` for rpm, gear and km/h. The user approved the sounds: do not change them. The heartbeat stays off.

## Hound eyes
```js
import { setHound, houndEyes } from './hound-garage.js';
setHound(car, 'silver');                // 'gold' or 'none'
const eyes = houndEyes(car); eyes.start(); // engine on; eyes.stop() when off; eyes.update(dt) every frame
```

## Steps
1. Find where the game loads its car, moves it and plays sound. Read only those files.
2. Copy the four GLBs, `hound-garage.js` and `sound/` into the game's assets. `drive` file for driving, `garage` file for the garage. Never load both at once.
3. Wheels and steering, then sound, then doors (0.6 s, eased; `door_open` at the start, `door_shut` when closed), then the hound choice in the garage (SUV only).
4. Test once: both cars load, wheels turn the right way, doors open outward, sound starts after a click and stops when the car is removed, no console errors.

## Done when
Both cars can be chosen, driven, heard and opened in the garage, and the game runs as smoothly as before. Report in under 10 lines what works and what does not.
