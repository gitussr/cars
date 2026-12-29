# Turbobreak cars

Two detailed 3D cars for **Turbobreak**, a ThreeJS driving game set at night in a heavy thunderstorm. The repository holds the finished Blender models, engine sounds calculated live in the browser, and small viewers to try them out.

![Black Hound SUV at night](game-ready/pictures/doors_closed.png)

## The cars

### Black Hound SUV

A gloss black luxury SUV with a silver hound on the bonnet. It has four opening doors, a cocoa brown leather dashboard and steering wheel, polished steel spokes and a V12 sound.

| Doors open | Cockpit |
|---|---|
| ![Black Hound SUV with its doors open](game-ready/pictures/doors_open.png) | ![Black Hound SUV cockpit](game-ready/pictures/cockpit.png) |

### Race Car 23

A chocolate and cream fastback race car with a roll cage, a rear wing, side exhausts that spit flame, two opening doors and a straight-six sound.

| Front | Doors open |
|---|---|
| ![Race Car 23 from the front](work/car23/interior/car_front34_closed.png) | ![Race Car 23 with its doors open](game-ready/pictures/car23_doors_open.png) |

## Try it

You need Python 3 and a modern browser. On Windows, double-click one of these files:

| File | What it opens |
|---|---|
| `start-turntable.bat` | The Black Hound SUV on a turntable, with light, hound and sound controls |
| `start-sounds.bat` | The sound page for both cars |

On other systems, run this in the repository folder:

```sh
python3 -m http.server 8081 --bind 127.0.0.1
```

Then open <http://localhost:8081/turntable/> or <http://localhost:8081/sound/>.

The turntable shows an earlier export of the SUV, without the interior or opening doors. Race Car 23 has no browser version yet.

## Use the cars in a game

Everything needed is in [`game-ready/`](game-ready/): both Blender files, the sounds, the hound script and reference pictures. [`game-ready/AGENTS.md`](game-ready/AGENTS.md) explains how to export the cars as GLB files and connect them to a ThreeJS game. The GLB files of the finished cars are not included yet. Exporting them needs Blender 4.5 LTS.

The full repository is large, because it keeps the work history. To download only the `game-ready` folder and the files at the top level:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/gitussr/cars.git
cd cars
git sparse-checkout set game-ready
```

## Folders

| Folder | Contents |
|---|---|
| `game-ready/` | Finished models, sounds and instructions for the game |
| `game-export/` | Earlier SUV export as GLB, with a viewer |
| `sound/` | Engine and effect sounds, with a test page |
| `turntable/` | Browser turntable for the SUV |
| `work/` | Models, scripts, pictures and notes from each stage |
