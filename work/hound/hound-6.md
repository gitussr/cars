# Black Hound emblem, round 6: prominent muscles

The user on the silver hound: "hound is okay but it need more detailing, like all its muscles are not prominent yet." Attached: silver whole dog, silver head. Pose, proportions, head, base and size are approved: keep them. Make the body look like a lean, very muscular fighting-weight hound cast in metal: every muscle group readable at a glance, in silver at night.

You do ONE part, named in the prompt, then stop.

## Token budget (the user's explicit order)
At most 30 commands, each Blender run under 90 seconds except final pictures (one per command, under 5 minutes), one Blender at a time (6 GB RAM). Do not open other briefs, logs or backups (`h1`, `h2`, `h3`, `m1`, `f1`). Never print whole files. Write only in `work/hound/`.

## Part A: muscles
Now the muscles are broad soft swellings and the reflections run over them like liquid. Real muscles are long, tapered, overlapping bundles that start and end at bones, with a narrow clean valley between them. Rework in `build_hound.py`:
1. Shoulder and upper arm: shoulder blade spine as a ridge, muscles above and below it, front and rear deltoid heads, long and lateral triceps heads fanning to the elbow point, biceps in front.
2. Neck and chest: neck muscle band from behind the ear to the breastbone, trapezius rising to the withers, split between the two chest muscles, front of the chest standing out.
3. Trunk: broad back muscle sweeping from the armpit to the loin, serrated finger-like muscles over the ribs behind the elbow, five or six rib hints, two long muscle columns beside the spine with a groove between, oblique line running to the flank, tight tucked belly.
4. Hindquarters: gluteal mass, front thigh, broad biceps of the thigh split in two, hamstring edge, inner thigh; tight knee with kneecap; calf muscle in two heads running into a free-standing Achilles tendon at the hock.
5. Forearm and lower legs: three or four long extensor and flexor bundles, tendons over wrist and paw, clear wrist bones, toes with knuckles.
6. Head: cheek (jaw) muscle and temple muscle a little stronger. A few thin raised veins on shoulder, forearm and thigh, subtle.
Depth: main valleys about 1.5 to 2.5 mm on the 240 mm dog, fine ones 0.5 to 1 mm. Crisp valley, smooth full muscle belly, no lumps, no random ripples, no stringy or skinless look. Left and right follow the pose: the loaded legs show more tension.
   The user also wants the canine teeth "a bit long": make both upper canines about 60 percent longer than now, slightly curved back, thick at the root and sharp at the tip, passing in front of or outside the lower lip without cutting through it. Add shorter lower canines just ahead of them. They must be clearly visible from the side, the front and three-quarter, like a real big dog, not a sabre-tooth or vampire. All teeth joined to the closed mesh.
7. Clean up at the same time: ear tips smooth, no waviness at the wrists.
One closed watertight mesh, all quads; up to 140,000 quads in the master if the detail needs it.
Check every build with a raking side light in grey, not only in chrome: each group above must be nameable from the picture.
Then apply the existing metal (`metal.py`) with a slightly stronger darkening in the valleys, save `hound_metal.blend`.
Pictures, 1600x900: `muscle_grey.png` (three-quarter, raking light), `muscle_left.png` (grey, side), `silver.png`, `gold.png`, `silver_head.png`. In the metal pictures use narrower strip lights with dark gaps, so highlights trace the muscles instead of washing over them.

## Part L: lower legs, teeth, red eyes
The user approved the muscles: change nothing else on the body.
1. "Lower legs looks skinny and weak." Make all four lower legs strong like a mastiff's: forearm below the elbow about 30 percent thicker, wrist and front pastern about 40 percent, rear shank above the hock about 25 percent, hock joint broader, rear pastern about 40 percent. Real shape, not fat tubes: forearm muscle carried further down, flat strong bone in front, tendon standing out behind, broad square joints, upright powerful pasterns. Paws about 15 percent larger to match, toes tight and arched. Leg must flow evenly from the thigh and shoulder to the paw. Close the hole between shin and Achilles tendon to a deep groove. The hind legs seen from behind and the front legs from the front stand solid and parallel. Paws stay on the base.
2. Teeth: in chrome the canines melt into the lip. Keep their length, but separate each clearly from lip and gum with a clean dark gap, smooth cone shape, tidy lip folds around them.
3. Eyes: the user wants a red dot in each eye that lights up when the car starts. In each eye put a small round glass lens in place of the pupil, about 60 percent of the iris width, slightly domed, seated in the metal with a fine dark rim. Separate object `Emblem_Hound_Eyes`, material `Hound_Eyes`. Off: dark smoked red glass. On: deep pure red glow, brightest in the centre, with a faint red shine on the lids. Small and sinister like embers, not big round lamps or a toy.
Pictures, 1600x900: `legs_grey.png` (three-quarter, whole dog, grey), `silver.png`, `gold.png` (eyes off), `eyes_on.png` (silver head three-quarter, darker studio, eyes lit), `eyes_front.png` (head from the front, lit).

## Part G: game files again
Size on the car, decided by the user on 28 December: **320 mm nose to tail instead of 240**. Scale dog and base together by 4/3 about the bottom centre of the base (base about 267 x 91 x 13 mm); this overrides every older size. Bake the scale, so the exported object has scale 1. Fit the larger base to the bonnet curve again: front end stays behind the bonnet edge, no gap, no visible overlap.
The dog, teeth, legs and eyes come finished from part L; do not reshape them.
Eyes: export them as their own mesh node `Emblem_Hound_Eyes`, child of `Emblem_Hound`, with its own material `Hound_Eyes` (dark glassy red base, emissive colour pure deep red, emissive strength 0 in the files = off). It must survive GLB export as a separate node in all four files. The game script switches the light on. For the night pictures set the emissive strength so that the eyes glow clearly without white-out; add `night_eyes.png`: tight close-up of the head on the bonnet, silver, eyes lit.
Make the garage emblem (up to 60,000 triangles) and the driving emblem (up to 6,000) from the new master, with the fine muscle detail that the mesh loses baked into a normal map (2048 garage, 1024 driving). Then export `hound-silver.glb`, `hound-gold.glb`, `turbobreak-suv-garage-hound.glb`, `turbobreak-suv-drive-hound.glb` again with the same scripts, object and material names (`Emblem_Hound`, `Hound_Silver`, `Hound_Gold`), values and position as now. `hound-garage.js` must keep working: it only swaps colour and roughness. Re-import and check, then the same night pictures again: `night_silver.png`, `night_gold.png`, `night_car.png`.

End with a summary under 10 lines: done, and honestly what still looks wrong.
