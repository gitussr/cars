# Black Hound: solid 3D hound emblem for the bonnet

Make a solid, sculpted 3D hound as the bonnet ornament of the black "Black Hound" SUV in the game Turbobreak. It must look like a heavy piece of polished cast metal made by a luxury car maker: powerful, proud and a little threatening. It must not look like a toy, a cartoon or a flat badge.

## The dog
- A giant hound with the build of a Great Dane crossed with a mastiff: deep chest, thick neck, tucked waist, long strong legs, heavy shoulders.
- Pose: stalking forward. Head low and pushed ahead, eyes fixed on the road, shoulders higher than the head, one front paw forward, back legs braced, tail low and straight behind. Never leaping or running, and unlike the ornament or logo of any real car or bus company.
- Head: long square muzzle, strong jaw, closed mouth with slightly lifted lips, heavy brow, deep-set eyes, short pointed ears laid back.
- Clear muscles in shoulder, chest, thigh and neck, with crisp edges where muscle groups meet, so the metal catches sharp highlights. No fur texture; a few clean carved lines at neck and chest only. Defined paws with toes.
- Correct dog anatomy: elbows, wrists, knees and hocks bend the right way. Four legs, two ears, one tail, nothing fused or floating.

## Size and place
- 240 mm nose to tail, about 130 mm high, about 70 mm wide.
- It stands on a slim, tapered metal base about 200 x 60 x 10 mm. The base follows the curve of the bonnet with no gap and no visible overlap.
- On the centre line of the bonnet, just behind its front edge, facing forward. Measure the bonnet surface on the model itself; do not guess the height.

## Metal
- Two finishes, same shape: `Hound_Silver`, bright polished chrome-silver (main version), and `Hound_Gold`, rich polished gold, not yellow plastic.
- Mirror-like on the muscles, slightly darker in the grooves so the shape reads at night. Base in the same metal with a thin black joint line.

## Model rules
- One closed, solid, watertight mesh with no holes, loose parts or faces crossing inside. All quads in the master.
- Master about 40,000 to 60,000 quads. Game copies: garage up to 30,000 triangles, driving up to 4,000 triangles, keeping the outline.
- Separate object named `Emblem_Hound`, origin at the bottom centre of the base, so it can be hidden, recoloured or replaced.

## Files
- Work only in `work/hound/`. Do not change `work/body/`, `work/car23/` or the files in `game-export/`; make copies.
- `build_hound.py` (Blender 4.5 in `tools/blender/`, run headless), `hound.blend`, `hound-silver.glb`, `hound-gold.glb`, and copies of both game cars with the silver hound fitted: `turbobreak-suv-garage-hound.glb` and `turbobreak-suv-drive-hound.glb`.
- The game files use metres, Y up, nose toward +Z. The existing name badge `Badge_Front` stays as it is.

## Work in two steps
1. **Shape first.** Build the dog in plain grey and make four pictures: left side, front, three-quarter and top. Look at them critically and correct the anatomy until it is clearly a powerful hound even as a black silhouette. Then STOP so the user can approve the shape.
2. **Only after approval:** metal, fitting on the bonnet, game files, and pictures in a dark wet-night setting: close-up in silver, close-up in gold, and the whole car from the front.

## Token budget
At most 30 commands per step. Do not open old briefs, logs, reports or backups, and never print whole files. PC has 6 GB RAM: one Blender at a time, each run under 90 seconds. No lettering and no real company logos.
