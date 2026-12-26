# Race Car 23 | 2D tracing report

Six drawings traced in their original pixel coordinates. Each JSON has a full-size trace_<view>.png and four <view>_zoom1 through _zoom4 crops enlarged 2x. Red dashes indicate inferred spans. Red rings mark discrete hardware centres.

| View | Named paths and sets | Measured points | Inferred points | Mean px | Max px |
|---|---:|---:|---:|---:|---:|
| side_left | 101 | 22677 | 193 | 0.3931 | 2.9954 |
| top | 125 | 25949 | 571 | 0.3834 | 2.9622 |
| front | 95 | 26046 | 490 | 0.3917 | 2.8943 |
| rear | 103 | 24002 | 983 | 0.3750 | 2.9671 |
| front34 | 120 | 25847 | 279 | 0.4283 | 2.9517 |
| rear34 | 132 | 26213 | 557 | 0.4107 | 2.9911 |

All six meet the mean <= 1 px and maximum <= 3 px targets. The maximum in side_left is within 0.005 px of the limit.
I marked the features on enlarged drawings, sampled curves about every 1.8 px, searched along normals for supported dark strokes and smoothed small changes. I reviewed the overlays and corrections at 2x.
The check uses Euclidean distance from each saved point to the nearest original pixel centre with luminance <= 110/255. verify.py independently checks all measured samples and PNGs. Dark wire mesh or text can also be close, so the figures measure ink proximity only. They cannot certify an exact match to every intended stroke.

## Inferred spans

- side_left includes the bonnet seam, both window edges, cage post, door top and waist crease.
- top includes faint ramp ribs, mirror base, cage crossbar, both wing feet, pipe behind the mirror and shoulders through the stripes.
- front includes both screen edges behind the scoop and the intake, dam and splitter behind the stays.
- rear includes pillars, glass, cage tubes, blade, boot seam and bumper behind the wing, mounts or tow eye.
- front34 includes screen, window, crease, intake, dam and splitter lip.
- rear34 includes rear glass, side window, door top, crease, shoulder, blade, deck, boot seam and bumper.

## Reading the data and limits

Each curves entry stores ordered points in px, zero-based inferred indices and per-point distance_px rounded to hundredths. An inferred distance is null. Landmark sets are separate centres. Do not join them. ellipse_guides contains the ellipse parameters and fitted full wheel contours. Angles increase clockwise in image space. For mirrored guides reflect the local axis indicated.
Only visible contours and short connections are included. Fully hidden wheel faces, obscured rivets, hidden cage ends and unseen panel returns were left out. Faint arch-end marks, tube intersections and the side vent boundaries remain less certain. Louvre and grille outlines are included without individual internal slats or mesh. No lettering, stripes, seats, ground shadows or wire grids were intentionally traced.
The .paths files are editable guide points for draw.py. A vertical bar starts a new segment and a tilde starts an inferred span. See links.md for scales, correspondence, measured conflicts and view priority. No 3D files were used or changed.
