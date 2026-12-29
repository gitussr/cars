# Black Hound SUV: clean holes in the steel spokes

One tiny repair, then stop. Token budget: at most 8 commands, 2 builds, 2 render rounds. Read only this file and `steel_suv.py`. Output under 30 lines per command.

The steel in the attached `steel_close.png` is right. Wrong: each spoke's outer hole (near the clamp) has a small square notch or tab beside it, and the hole edges are uneven.

- Start from `suv_steel.blend` (READ ONLY like all existing files). New script `steel2_suv.py`, saves `suv_steel2.blend`, in `work/suv-interior/`.
- Rebuild the geometry of the three spokes only if that is the simplest: same outline, thickness, position and same six hole centres and sizes, but every hole a clean true circle with at least 48 sides, no notch, tab, slot or stray face, and an even rounded edge of 0.6 to 0.8 mm on holes and outer edges, clean normals. Same `Spoke_Steel` material and faint brushed grain. Still one mesh with the steering wheel, or a child of it.
- Measure it: no loose or doubled faces, hole edges circular within 0.1 mm, bevel width.
- In the driver's view the spokes look a little dark: a slightly lighter steel base (about 0.72 0.73 0.75) is welcome, still clearly polished metal.
- Everything else unchanged, no light added.

Pictures, 1600x900, same as before: `cockpit_steel2.png` and `steel_close2.png`.
End with under 6 lines: measured values and honestly what still looks wrong.
