# Supervisor review 4: paint and reflections

The front corners were approved to move on. This round covers the painted panels, the gloss-black trim and a few front-corner leftovers. Do not change wheels, tyres, mirror shape, rear lamps, rear bumper shape or cabin.

Main judges: 23, 17 and 13 for the front and side, 18 for the rear side, then 07, 03, 15, 19.

## Fix, in this order
1. **Smooth the wing surface.** In round12/detail_wing23.png the area above the front arch is blotchy, with a kink near the join to the older half of the wing. The bonnet edge and wing crown show soft lumps too. Diagnose geometry separately from lighting: render clay or a zebra/stripe reflection first, and fix the surface until stripes run smoothly from the door to the lamp and along the bonnet. Do not hide waves by roughening the paint. Check doors and rear quarter the same way: 13 has a hazy patch on the front door and 18 a bright vertical smear above the rear arch.
2. **Paint.** It reads as satin dark grey. The photos show deep glossy black with a faint cool violet tint, broad dark areas and crisp-edged reflections. The present base is partly metallic and fairly rough under the clearcoat, which probably spreads the studio light into grey haze; test that and correct it. Keep it physically plausible, since it must also work later on a wet car at night in ThreeJS (standard base colour, metalness, roughness, clearcoat). No baked-in highlights.
3. **Studio lighting for the comparisons.** If the grey haze comes from the softboxes, rearrange them to resemble the photo studio: large clean white panels with dark gaps. Do not brighten or grade the image to imitate a match. Report material and lighting changes separately, and show one view with new paint under the old lights.
4. **Gloss-black parts.** The lamp surround, blade recess and front mask look matte. In the photos they are mirror-gloss and clearly darker than the paint, with a crisp boundary. Satin and textured trim should remain distinct.
5. **Front-corner leftovers.**
   - 03: the front is still too upright; the shoulder below the light blade should reach the traced outline and widen towards the wheels.
   - The diagonal wing cut stops short of the arch. In 23 it runs from the blade tip area all the way to the arch lip, and is a thin constant gap, not a tapering scratch.
   - The ledge at the lamp foot should be wider and catch light as a flat facet.
   - The top projector lenses should merge into one bright cluster, not read as white discs.

## Checks and delivery
- All quads, overall dimensions unchanged, no badges. Silhouette mismatch must not rise in any view.
- Stripe-reflection renders of the front wing, bonnet and body side, before and after.
- Photo / before / after crops: front wing from 23, front corner from 17, body side from 13, rear side from 18.
- New renders in compare/round13 onwards, refreshed compare/side_XX.png, updated report.md with honest remaining differences.
- work/body/v4 is the state before this round. Never change v2, v3 or v4.
- One Blender at a time, one view per run. Save build_body.py and body.blend in a working state after each numbered fix.
