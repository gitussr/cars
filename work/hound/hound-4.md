# Black Hound emblem, step 2: silver and gold, on the SUV

The user approved the shape on 28 December. You do ONE part, named in the prompt, then stop.

## Token budget (the user's explicit order)
At most 25 commands, each Blender run under 90 seconds except final pictures (one picture per command, under 5 minutes), one Blender at a time (6 GB RAM). Do not open other briefs, logs, `h1/`, `h2/`, `h3/`. Never print whole files. Write only in `work/hound/`; `game-export/`, `work/body/` and `work/car23/` are read-only.

## Part M: last shape fixes, base, metal
1. Three small fixes in `build_hound.py`, nothing else on the dog changes: (a) nostrils smaller, comma-shaped, opening to the sides, nose pad not a flat disc, so that it no longer looks like a pig from the front; (b) eyelids thinner and eyes slightly smaller and deeper under the brow, more animal, less human; (c) ear edges smooth and clean.
2. Base: slim tapered metal base about 200 x 60 x 10 mm under the paws, thin black joint line at its foot. Dog 240 mm long. Paws joined to the base with no gap.
3. Two materials on the same mesh: `Hound_Silver` (bright polished chrome-silver, main) and `Hound_Gold` (rich polished gold, not yellow plastic). Mirror-like on the muscles; slightly darker in the grooves so that the shape reads at night. Must survive GLB export: metallic and roughness values, plus a small baked occlusion map or vertex colour if needed.
4. Studio pictures on dark ground with soft strip lights that draw long highlights, 1600x900: `silver.png`, `gold.png` (three-quarter, whole dog), `silver_head.png`. Save `hound_metal.blend`.
Check the metal for ripples and dents in the reflections and smooth those places.

## Part F: on the bonnet, game files
1. Game copies of the emblem, one object `Emblem_Hound`, origin at the bottom centre of the base: garage up to 30,000 triangles, driving up to 4,000, same outline, good normals. Export `hound-silver.glb`, `hound-gold.glb` (garage version).
2. Import `game-export/turbobreak-suv-garage.glb` and `turbobreak-suv-drive.glb` (metres, Y up, nose toward +Z). Measure the real bonnet surface by ray casting on the centre line just behind the front edge; the base follows its curve: no gap, no visible overlap, facing forward, level with the bonnet slope. Keep all other nodes, names, wheels and `Badge_Front` as they are.
3. Export `turbobreak-suv-garage-hound.glb`, `turbobreak-suv-drive-hound.glb` (silver) into `work/hound/`; re-import both and check node names, triangle counts and emblem position.
4. Pictures in a dark wet-night setting, 1600x900: `night_silver.png` (close-up on the bonnet), `night_gold.png` (same, gold), `night_car.png` (whole car from the front, silver).

End with a summary under 10 lines: done, and honestly what still looks wrong.
