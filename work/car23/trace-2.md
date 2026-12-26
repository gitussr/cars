# Race Car 23: clean up the trace (2D only, NO Blender)

The traces in `work/car23/trace/` follow the drawings well. The remaining fault: in places the red line wobbles because snapping caught grid lines or shading. The user wants a perfect trace, and the 3D body will be built on these curves, so every wobble would become a dent. Same rules and limits on files as `trace-1.md`; `trace-v1/` is a backup, leave it alone. Reuse `draw.py`.

1. **Fair curves.** Each feature drawn as one smooth stroke must be smooth in the trace: fit it with few smooth spline segments between its real corners. Keep real corners sharp. Do not simply blur, which would shrink corners.
2. **True shapes.** Hub, centre cap, rim, tyre, lamps, fuel cap, pipe mouths and round fittings: replace the wobbly paths with their fitted circles or ellipses, except where covered. Straight drawn edges become straight or gently curved lines.
3. **Known places.**
   - side_left: hub and cap circles on both wheels, inner window edges, pillar louvres, bonnet vent marks, splitter top, rear diffuser edge.
   - top: stray lines crossing near the lower wiper and screen base, screen inner edge, side window inner edges, scoop rear and ramp edges, cage tubes.
   - front: windscreen top edge, screen lower edge near the wipers, grille lower edge, headlamp recesses, vents, splitter lower edge, tyre bottoms.
   - rear: all six tail lamp frames, arch edges, glass upper edge.
   - front34: screen edges, side window and cage lines, rim edges, bumper lower edge, splitter lip, sill.
   - rear34: glass edges behind the wing, tail lamp frames, rim edges, sill, valance beside the tyre.
4. **Check.** Rerun the distance check (mean at most 1 px, maximum 3 px) and add a wobble measure: count direction reversals or curvature spikes per curve, before and after. Look at 2x crops of the places above; the line must still lie on the drawn stroke.

Update the JSON files, `trace_<view>.png`, crops, `report.md`. Up to 35 steps, short output, save after each view, side_left and top first. Then stop.
