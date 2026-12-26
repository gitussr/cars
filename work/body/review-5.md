# Supervisor review 5: rebuild the headlight corner

**The user rejected the headlight corner.** Polishing the present parts is not enough. Rebuild the lamp, its housing, the black surround, the upper blade and the ledge as one designed assembly. Leave everything else alone: the paint, bonnet, painted wing surface, bumper centre, wheels and rear are not part of this round. The wing may change only where it meets the surround.

Start with compare/supervisor_corner_v5.png. Each pair is photo then v5: top left 03, top right 07, bottom 17. Compare with photos 17, 23, 03 and 07 at the same crops.

## Main faults
1. **The lamp faces the wrong way.** In 03 the photo lamp is a broad unit, clearly visible from the front, about as wide as one third of its height, with both the white bar and the inner lens column visible. Ours is a thin sliver because its face turns too far to the side. Turn it to face more forward and wrap only its outer edge round the corner.
2. **Wrong outline.** Ours is a leaf shape with a pointed top and rounded foot. The photo housing is a faceted polygon: a slanted top edge that drops inboard, a nearly straight outer edge, an angled inner edge with a definite corner at upper and lower ends, and a short flat foot. Straight segments and tight corners, no soft curves.
3. **Lean.** In 17 and 23 our white bar tilts too much. Measure its angle in each photo and match it within 2 degrees. It is also too short: match the measured top and bottom positions.
4. **No real housing.** The photo has nested layers: an outer black bezel with a bright bevelled edge, a second step parallel to it, then a deep dark well. The ribbed black panel inboard lies inside its own angular frame. Ours is a lens on a smooth sheet with loose scratches beside it. Model the frames, steps and recessed ribs as geometry.
5. **Dripping white reflection.** The surround has a compound curve that turns a studio card into a branching drip in 17, 23 and 07, plus a long curved streak in 03. Rebuild it from a few clean, nearly flat planes with crisp creases, as in the photos. Verify with stripes: straight or evenly curved on each plane, no loops, islands or branches. Do not hide this by moving lights or adding roughness.
6. **Upper blade.** The photo shows a thick, layered piece: a bright top edge, a dark glass box below it, a second thin line, and a slanted outer end that closes down to the lamp's top corner. Below it is a glossy angled brow. Ours is only two thin lines.
7. **Ledge and lower join.** Under the lamp the photo has a broad flat facet, lit as one clean wedge, whose inboard edge runs diagonally into the bumper pocket frame. Ours has lumpy fragments, small ragged pieces at the inboard end and a broken edge near the arch. Replace them with one clean facet.
8. **Lamp contents.** White bar: one slim, even, bright vertical bar. Outboard: a clear guide with fine horizontal ribs. Inboard: a column of small square-ish faceted lenses, seen as separate bright blocks from the front in 03, merging into sparkle at the top in 17 and 23. Remove the single white blob and the row of scallops.

## Method
- Before modelling, record in report.md the pixel positions of the housing corners, white-bar ends, blade tip and ledge corners in 03, 07, 17 and 23, and solve their 3D positions through the fitted cameras. Build from those points and report the reprojection error for each one. The present lamp was shaped by eye, which is why it drifted.
- Then plain clay from 17, 23, 03 and 07 beside the photos. Do not add lenses or materials until the clay outlines and planes match.
- Then stripes, then lamp contents and materials.
- Mirror both sides and check that the far lamp stays inside the body in 17 and 23.

## Checks and delivery
- Photo / v5 / new crops at high magnification from 17, 23, 03 and 07, and one closer beauty view of the lamp.
- Judge the crops harshly yourself and keep iterating while any fault above is still visible. Do not stop after one pass.
- All quads, dimensions unchanged, no badges; silhouette mismatch must not rise in any view.
- Renders in compare/round26 onwards; refresh compare/side_XX.png; honest remaining differences in report.md.
- work/body/v5 is the state before this round. Never change v2 to v5.
- One Blender at a time, one view per run. Save build_body.py and body.blend in a working state at each step.
