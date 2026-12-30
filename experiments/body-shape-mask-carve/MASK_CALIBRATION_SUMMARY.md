# Reference mask calibration summary

**Experiment branch:** experiment/body-shape-mask-carve-2026-12-30
**Control:** checkpoint/current-look-2026-12-30
**Date:** 30 December 2026
**Mode:** No-edit reference measurement and diagnostic; candidate 01 is a separate test file.

## Approved reference

- Image: reference/REFERENCE_01_FIVE_VIEW.jpg
- Git blob SHA: c17391523f9ec96fb59563d09eb35fe7c1fc3c3c
- Native dimensions: 2688 × 1512 pixels
- Segmentation method: grayscale threshold below 238, 7×7 morphological closing, then fill the largest external contour over 500 pixels in each manually bounded panel crop.
- Segmentation is an automated first mask, not pixel-perfect manual tracing. Each panel must be visually inspected before any larger shape change.

## Side-view wheelbase calibration

The orange wheel-ring centres were detected independently in both side panels. The known wheelbase is 54 blocks between rear z=21.5 and front z=75.5.

| View | Rear wheel centre (px) | Front wheel centre (px) | Scale |
|---|---:|---:|---:|
| Left side | (1058.5, 1226.5) | (375.0, 1226.5) | 12.6574 px/block |
| Right side | (1629.5, 1226.5) | (2313.5, 1226.0) | 12.6667 px/block |

The two longitudinal scales differ by less than 0.01 px/block.

Using the side-panel outer silhouette endpoints and these wheel-centre anchors gives:

| View | Front limit z | Rear limit z | Body length |
|---|---:|---:|---:|
| Left side | 97.46 | 3.45 | 94.02 blocks |
| Right side | 97.41 | 3.38 | 94.03 blocks |

This is the strongest measurement from this pass. Both sides independently indicate a body envelope around z=3.4–97.5, about 94 blocks long, within the existing 100-block grid. This is why candidate 01 only tests armour at the extreme end slices; it does not apply a full visual-hull carve.

## Panel crops and estimated transforms

| View | Image crop (x1,y1,x2,y2) | Mask bounds (x1,y1,x2,y2) | Calibration confidence |
|---|---|---|---|
| Front | 95,245,790,705 | 127,312,743,704 | Estimated from 45×29 grid and silhouette bounds |
| Rear | 800,245,1510,705 | 848,313,1471,704 | Estimated from 45×29 grid and silhouette bounds |
| Top | 1530,205,2625,780 | 1570,224,2591,743 | Estimated from 45×94 body length and 45-block width |
| Left side | 60,935,1340,1295 | 97,976,1287,1294 | z scale measured from 54-block wheelbase; y scale estimated |
| Right side | 1340,935,2680,1295 | 1400,976,2591,1294 | z scale measured from 54-block wheelbase; y scale estimated |

Front/rear width and height scales, top width scale, and vertical side scale remain estimates. The front/rear/top panels are not treated as camera-calibrated. The three-quarter references remain qualitative; no multi-landmark perspective camera solve or reprojection error was calculated.

## Baseline silhouette overlap diagnostics

These are raster mask diagnostics under the transforms above, not calibrated quality grades.

| View | IoU | Model precision | Reference recall |
|---|---:|---:|---:|
| Front | 0.8923 | 0.9116 | 0.9767 |
| Rear | 0.8727 | 0.8921 | 0.9757 |
| Top | 0.8479 | 0.8480 | 0.9999 |
| Left side | 0.7872 | 0.9157 | 0.8487 |
| Right side | 0.7865 | 0.9140 | 0.8493 |

The top projection is close to full reference coverage but includes extra projected model area. Side projections show a more mixed outline mismatch. Do not interpret the scores as proof of a final shape or as a universal fit metric: several panel transforms are estimated.

## Protected detail findings

At a 5-pixel outside-mask threshold, the checkpoint's side-view tyre projections and glass projections largely remain within the segmented masks. Some chrome, bronze, glow and metal cells project beyond one or more silhouettes. Those parts are protected and are not automatically removed. Any disagreement is a conflict to inspect, not permission to change the detail.

The starting model has 1,115 stored tokens, zero malformed or out-of-bounds tokens, 19,597 unique full-model occupied cells, and two pre-existing cross-part overlap cells.


## Revised top and vertical calibration — 30 December 2026

See [ROOF_SHOULDER_MEASUREMENT_AUDIT.md](ROOF_SHOULDER_MEASUREMENT_AUDIT.md) for the full station-by-station evidence.

- **Important correction:** The earlier side-view crop ended at row 1295 and clipped the bottom of the reference car. Its 318-pixel vertical span and 10.9655 px/block value are superseded for roof/shoulder comparisons.
- A new side crop extends to row 1318. With grayscale threshold 225 and a 7×7 close, stable mask bounds are left x=101..1285, y=977..1317; right x=1402..2586, y=979..1317.
- The two wheelbase-anchored side measurements give a mean front limit z=97.080, rear limit z=3.572, and body span 93.508 blocks.
- The refined top mask bounds are x=1575..2588 and y=229..736. Its calibrated scales are 10.8333 px/block longitudinally and 11.2667 px/block across the 45-block width.
- The full side envelope maps to 339 pixels across the model's occupied y=0..27 range (28 blocks): 12.1071 px/block. This is an envelope calibration, not an independent physical ruler.
- The profile audit identifies a likely roof-to-forward-shoulder mismatch around z=49..65 and a high model ridge at z=69..71. Top-width candidates for closer inspection are z=4..12, z=68..80 and z=96. The middle armour width around z=36..56 is mostly close, apart from a local wide slice at z=48.
- These are measurement findings only. No geometry candidate was created. The angled references remain uncalibrated.
- The original `analyze_reference_masks.py` still contains the earlier crop/threshold settings; do not treat a fresh run of that older script as using this revised calibration until it is updated and separately tested.


## Verified analysis-script update — 30 December 2026

- Replaced the previous analysis implementation with a tested read-only material-aware roof/shoulder analyser. Commit: `3a19f3cb0865427c672d77abdfa480063e87eb98`; blob SHA: `0faff2ccbe6ff12fc64add560dbb4c0905868767`.
- Corrected side crops now include through row 1317; threshold 225 and 7×7 morphological close are used. Corrected top and side pixel-to-grid transforms are calculated from wheelbase and side silhouette envelope.
- Fixed the top-view projection mapping so z is horizontal and x is vertical.
- Outputs: material overlays and red/blue difference maps for top, left and right; corrected calibration JSON; roof and top-width profile data; model/token integrity counts.
- Exact committed script execution succeeded with 1,115 stored tokens, 19,597 unique full-model cells, zero malformed/out-of-bounds tokens, and the reference SHA matching the approved image.
- The roof plateau z=35–47 matches closely. The main low-profile mismatch is z=49–65. A separate high ridge appears z=69–71; metal contributes at z=69, while armour dominates at z=71.
- Top width flags strongest excess at z=93–97, with a secondary shoulder band z=69–81 and a rear band z=5–11. The middle z=35–57 armour envelope is mostly close.
- **Supersedes the earlier script's crop/threshold/transform settings** for roof/shoulder measurement. The previous script used the clipped crop ending at row 1295 and must not be used for calibrated roof profiling.
- No model geometry or candidate changed. The report and overlay results remain diagnostic; top/vertical scales are envelope fits and the perspective views are not calibrated.
