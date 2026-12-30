# Roof and shoulder measurement audit — no geometry changes

**Branch:** `experiment/body-shape-mask-carve-2026-12-30`  
**Control model:** `checkpoint/current-look-2026-12-30`  
**Control model blob SHA:** `80584bd5d3237df8c094f6893bdc253d10329cfd`  
**Mode:** Reference measurement and mismatch inspection only. No candidate model was created or edited.

## Source verification

All three approved references were opened again. The five-view reference is the measurement authority; the two three-quarter images remain qualitative because no perspective camera solve has been performed.

| Reference | SHA |
|---|---|
| `REFERENCE_01_FIVE_VIEW.jpg` (2688 × 1512) | `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c` |
| `REFERENCE_02_FRONT_THREE_QUARTER.jpg` | `df89451812c4cd5be7cbe72edba5921a4b6b098d` |
| `REFERENCE_03_REAR_THREE_QUARTER.jpg` | `7f733a2053369bc3f68199dc77a9b341c3ad3d6f` |

## Calibration correction

The previous side-view crop ended at image row 1295. The actual reference car continues below that row, so the previous 318-pixel vertical measurement cut off the lower tyres and underbody. The former side vertical scale of 318/29 = 10.9655 px/block must not be used for new roof/shoulder comparisons.

A fresh reference-only measurement was made with the side crops extended to row 1318. A grayscale threshold of 225 with a 7×7 morphological close gave stable outer masks. Thresholds 200, 215 and 225 produced the same side x-endpoints; threshold 238 included low-contrast floor/shadow pixels and expanded the mask, so it was not used for this refined pass.

### Side longitudinal calibration

The known wheelbase remains 54 blocks (rear wheel z=21.5, front wheel z=75.5). Orange wheel-ring centres were re-used from the original approved reference analysis.

| Side panel | Wheelbase scale | Silhouette x bounds | Front z limit | Rear z limit |
|---|---:|---:|---:|---:|
| Left | 12.6574 px/block | 101–1285 px | 97.147 | 3.605 |
| Right | 12.6667 px/block | 1402–2586 px | 97.013 | 3.540 |
| Mean | 12.6621 px/block | — | **97.080** | **3.572** |

The two side views agree within 0.14 blocks at the front limit and 0.07 blocks at the rear limit. The refined reference body span is approximately **93.508 blocks**. This is a more conservative mask measurement than the earlier threshold-238 estimate.

### Top-view calibration

Using the refined side-derived z limits and the top-panel mask bounds:

| Measurement | Refined value |
|---|---:|
| Top mask bounds | x=1575–2588 px, y=229–736 px |
| Top longitudinal scale | **10.8333 px/block** |
| Top transverse scale | **11.2667 px/block** |
| High-z/front end | image x=1575 px |
| Low-z/rear end | image x=2588 px |

The longitudinal transform is anchored to the mean side-view end limits, rather than assuming a 94-block body length. The transverse transform uses the 45-block grid width. This is a panel-specific orthographic calibration, not a perspective camera solve.

### Side vertical calibration

The full side masks have bounds:

- Left: y=977–1317 px.
- Right: y=979–1317 px.
- Mean top/bottom bounds: y=978–1317 px.

The control model occupies y=0 through y=27, which is a 28-block outer height. The envelope-based vertical scale is therefore **339/28 = 12.1071 px/block**. This is a corrected envelope calibration, not an independent physical ruler. It should be used for the next profile comparison instead of the old cropped 10.9655 px/block value.

## Roof profile mismatch

The two side references agree closely. The following samples average the left and right upper silhouette contours. The model column is the maximum occupied y plus one, expressed as the top edge of its highest voxel.

| z | Reference upper edge (blocks) | Model upper edge (blocks) | Ref − model |
|---:|---:|---:|---:|
| 33 | 28.00 | 26 | +2.00 |
| 35 | 27.92 | 28 | -0.08 |
| 39 | 27.92 | 28 | -0.08 |
| 43 | 27.92 | 28 | -0.08 |
| 47 | 27.92 | 28 | -0.08 |
| 49 | 27.92 | 26 | +1.92 |
| 51 | 27.92 | 24 | +3.92 |
| 53 | 27.92 | 22 | +5.92 |
| 55 | 27.92 | 21 | +6.92 |
| 57 | 26.56 | 19 | +7.56 |
| 59 | 25.15 | 18 | +7.15 |
| 61 | 23.67 | 18 | +5.67 |
| 63 | 22.22 | 18 | +4.22 |
| 65 | 20.78 | 18 | +2.78 |
| 67 | 19.74 | 21 | -1.26 |
| 69 | 19.50 | 25 | -5.50 |
| 71 | 19.70 | 26 | -6.30 |
| 73 | 24.37 | 26 | -1.63 |
| 75 | 25.07 | 26 | -0.93 |

**Interpretation:** The main roof plateau from approximately z=35–47 is already close. The largest apparent discrepancy is immediately forward of it: z=49–65, where the model's upper profile falls below the reference by roughly 3–8 blocks. The profile then has a model-only high ridge around z=69–71. This indicates that the next inspection should focus on the transition from the cabin roof into the forward shoulder/bonnet region—not a broad roof lowering or whole-body carve.

The model geometry contributing to the high z=69–71 ridge includes:
- Armour token `hp7061c` at x=17, y=25, z=70, spanning 6×1×12.
- Metal token `gl6914e` at x=16, y=21, z=69, spanning 1×4×14.
- Metal token `hn69621` at x=17, y=23, z=69, spanning 6×2×1.

These coordinates identify candidate inspection regions only. They do not authorise changing those parts.

## Top-view shoulder/body-width mismatch

The top silhouette was sampled at 4-block z intervals. Width is measured in grid blocks. The comparison uses the baseline armour projection only; protected non-armour details remain unchanged and must be assessed separately.

| z | Reference width | Armour width | Model − reference |
|---:|---:|---:|---:|
| 4 | 33.37 | 41 | +7.63 |
| 8 | 38.43 | 41 | +2.57 |
| 12 | 38.34 | 41 | +2.66 |
| 16 | 41.89 | 43 | +1.11 |
| 20 | 41.89 | 43 | +1.11 |
| 28 | 41.89 | 43 | +1.11 |
| 32 | 40.56 | 45 | +4.44 |
| 36 | 40.56 | 39 | -1.56 |
| 40 | 39.50 | 39 | -0.50 |
| 48 | 39.50 | 45 | +5.50 |
| 52 | 39.50 | 39 | -0.50 |
| 56 | 39.50 | 39 | -0.50 |
| 60 | 45.00 | 45 | 0.00 |
| 64 | 40.12 | 41 | +0.88 |
| 68 | 41.09 | 43 | +1.91 |
| 72 | 41.09 | 43 | +1.91 |
| 76 | 41.09 | 43 | +1.91 |
| 80 | 41.09 | 43 | +1.91 |
| 84 | 41.09 | 39 | -2.09 |
| 88 | 39.32 | 41 | +1.68 |
| 92 | 38.70 | 39 | +0.30 |
| 96 | 22.81 | 37 | +14.19 |

**Interpretation and uncertainty:**

- The clearest possible width corrections are at the end taper (z≈4 and z≈96) and the shoulder band around z≈68–80.
- The core armour width at z≈36–56 is generally close to the reference (about 39–40 blocks), except for a local wide slice at z=48 that needs inspection.
- Some complete-model widths are extended by chrome/metal/other protected details. A mask threshold can miss bright reflective edges, so width differences must not be “fixed” by deleting protected materials.
- The very large z=96 difference is a high-priority measurement target, but its exact location must be cross-checked against the front/rear landmarks before any edit.

## Go/no-go

**No-go for a new geometry candidate yet.** The vertical and top orthographic calibration is now materially better, but the mask is still automated and the front/rear panel scales remain estimated. The three-quarter views have no calibrated camera fit. The roof and shoulder regions identified above need matching-landmark inspection and material-aware contour overlays before editing.

No model file, candidate file, viewer, checkpoint, main progress record, live website, or protected GLB was changed during this measurement pass. No preview was created.
 

## Verified material-aware overlay pass — 30 December 2026

This section supersedes the preliminary profile values above where the two differ. It was produced by running the **exact committed** `analyze_reference_masks.py` script (commit `3a19f3cb0865427c672d77abdfa480063e87eb98`, blob `0faff2ccbe6ff12fc64add560dbb4c0905868767`) against the checkpoint model and approved five-view image.

### Reproducible run

```bash
python analyze_reference_masks.py --model checkpoint-voxel-model.json --reference REFERENCE_01_FIVE_VIEW.jpg --output-dir outputs
```

- Exit code: 0.
- Five-view image Git blob SHA: `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c`.
- Model SHA: `80584bd5d3237df8c094f6893bdc253d10329cfd`.
- Stored tokens: a463, b17, c86, d82, e5, f97, g70, h243, i29, j23 = 1,115.
- Unique full-model occupied cells: 19,597.
- Malformed/out-of-bounds tokens: 0.
- The script writes separate material overlays and difference maps for top, left and right views, plus calibration and machine-readable profile reports. It does not edit the source model.

### Overlay interpretation

Material overlays include all ten part categories. Green outlines are the reference mask; magenta outlines are the full-model projection. Difference maps use red for extra model pixels and blue for missing reference pixels, outside a 2-pixel tolerance.

| View | Model-only extra pixels | Reference-only missing pixels |
|---|---:|---:|
| Top | 67,114 | 85 |
| Left | 24,789 | 25,670 |
| Right | 24,579 | 25,389 |

These are raster diagnostics from automated masks, not quality grades. The top projection's large extra area is consistent with the visible excess width in several longitudinal bands.

### Corrected roof/forward transition profile

The reference profile was sampled in both side panels and averaged; the two sides agree closely. Values below compare the upper silhouette in grid-block coordinates (model top edge is max occupied y + 1).

| z | Reference upper edge | Model upper edge | Reading |
|---:|---:|---:|---|
| 35–47 | 27.92 | 28 | Main roof plateau matches closely |
| 49 | 27.92 | 26 | Model 1.92 blocks low |
| 51 | 27.92 | 24 | Model 3.92 blocks low |
| 53 | 27.92 | 22 | Model 5.92 blocks low |
| 55 | 27.83–27.92 | 21 | Model about 6.9 blocks low |
| 57 | 26.27–26.35 | 19 | Model about 7.3 blocks low |
| 59 | 24.78–24.94 | 18 | Model about 6.8–6.9 blocks low |
| 61 | 23.37–23.46 | 18 | Model about 5.4 blocks low |
| 63 | 21.89–22.05 | 18 | Model about 3.9–4.1 blocks low |
| 65 | 20.40–20.57 | 18 | Model about 2.4–2.6 blocks low |
| 67 | 19.74 | 21 | Model about 1.3 blocks high |
| 69 | 19.33 | 25 all materials; 21 armour-only | Metal raises the full silhouette; armour itself is about 1.7 blocks high |
| 71 | 19.58 | 26 | Armour about 6.4 blocks high |
| 73–81 | 24.12–25.11 | 26 | Model about 0.9–1.9 blocks high |
| 83 | 21.14 | 25 all materials; 24 armour-only | Both are high; metal adds another block |
| 85 | 18.25 | 17 | Model about 1.3 blocks low |

**Finding:** The plateau around z=35–47 is already correct. The strongest low-profile mismatch is z=49–65. The section around z=69–71 is a different, too-high ridge. At z=69, metal contributes to the extreme top edge; at z=71 the top edge is armour. A future edit must treat these as separate material-specific problems rather than one continuous “roof” adjustment.

### Corrected top-view width samples

Width is measured across x at each z station. The comparison is between the segmented reference width and the armour-only voxel envelope, so protected materials do not silently dictate an armour edit.

| z | Reference width | Armour width | Candidate issue |
|---:|---:|---:|---|
| 5 | 35.50 | 41 | About 5.5 blocks too wide |
| 7–11 | 38.34–38.43 | 41 | About 2.6 blocks too wide |
| 31 | 40.56 | 45 | About 4.4 blocks too wide |
| 33 | 37.81 | 41 | About 3.2 blocks too wide |
| 35–57 | 39.50–40.56 | 39 | Generally close |
| 61 | 43.58 | 41 | Model about 2.6 blocks narrower |
| 65 | 38.34 | 41 | About 2.7 blocks too wide |
| 69–81 | 41.09 | 43 | About 1.9 blocks too wide |
| 93 | 34.88 | 37 | About 2.1 blocks too wide |
| 95 | 26.72 | 37 | About 10.3 blocks too wide |
| 97 | 20.15 | 33 | About 12.9 blocks too wide |

**Finding:** The strongest top silhouette problem is the front nose taper at z=93–97. A secondary broader width issue exists around z=69–81. The rear-end band z=5–11 is also wider than the reference. The middle z=35–57 armour envelope should be protected from broad trimming.

### Decision

**No-go for a geometry candidate in this pass.** The measurement script and overlays are now usable, but the mask is automated; the top and vertical scales are envelope fits, and the three-quarter camera views are still uncalibrated. Material-aware overlays must be inspected before any local adjustment. No armour or non-armour voxels were edited.
