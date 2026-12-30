# Flat front-view measurement — metal strip at z=97 (no geometry change)

**Date:** 30 December 2026  
**Branch:** `experiment/body-shape-mask-carve-2026-12-30`  
**Candidate:** `candidate-02-front-taper.json`  
**Candidate blob SHA:** `aee66b4ea284f7a17061e4132c2e03b4340a0826`  
**Mode:** Measurement-only. No voxel, viewer, checkpoint or live-site geometry was changed.

## Verified sources

| Source | Blob SHA |
|---|---|
| Candidate 02 | `aee66b4ea284f7a17061e4132c2e03b4340a0826` |
| `REFERENCE_01_FIVE_VIEW.jpg` (2688 × 1512) | `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c` |
| `REFERENCE_02_FRONT_THREE_QUARTER.jpg` | `df89451812c4cd5be7cbe72edba5921a4b6b098d` |
| `REFERENCE_03_REAR_THREE_QUARTER.jpg` | `7f733a2053369bc3f68199dc77a9b341c3ad3d6f` |
| Main viewer projection logic | `ff45660e77f7bf1782d1145230f761f71e6b16a7` |
| Orthographic renderer | `5a33e2626afc8e1efdc74a59d234903b089922b5` |

All three approved references were opened again. The flat front panel in the five-view sheet is the quantitative source for this task. The front three-quarter image confirms that the car has a broad front bumper/fascia, but it was not camera-calibrated and is used only as qualitative support. The rear three-quarter view provides no direct measurement of the front strip.

## Front-panel mask and calibration

- Panel crop: x=60–789 px, y=275–714 px.
- Reference mask: grayscale threshold 225, 7×7 morphological close, largest vehicle contour.
- Measured front-view silhouette bounds: x=112–766 px, y=320–709 px.
- Candidate 02 front projection bounds: x=0–44, y=0–27 (45 columns × 28 occupied rows).
- Fitted envelope scales: **14.5556 px per x block** and **13.9286 px per y block**.
- Horizontal/vertical scale difference: **4.50%**.

The x and y scales were fitted independently to the complete silhouette envelope. This is an estimated 2D registration, not an independent physical ruler or a calibrated camera solve. Internal landmark positions and material boundaries therefore carry more uncertainty than the outer envelope fit.

A binary comparison of the complete front projection with the automated reference mask gives IoU **0.86026**, with 23,476 model-only pixels and 5,507 reference-only pixels beyond a 2-pixel tolerance. These figures are whole-front silhouette diagnostics only. They are not a score for the z=97 strip and should not be compared directly with the earlier top/side mask scores.

## How the front projection was evaluated

The viewer places voxels using the supplied z coordinate and depth, and high z is the front. The orthographic renderer's front view likewise selects the highest occupied z for each x/y location. Therefore, for every projected front-view cell, only the highest-z layer can define the visible material. A lower-z part can be present in the model but completely hidden in the flat front view.

Candidate 02 was expanded using the exact mirror formula from the viewer. For each x/y cell, the frontmost occupied z and material were retained.

## Exact result for metal part g at z=97

- Distinct mirrored metal cells at z=97: **70**.
- Cells visible as the frontmost material in the flat front projection: **0**.
- Cells hidden by a higher-z layer: **70 of 70 (100%)**.

| What covers the z=97 metal | Hidden cells |
|---|---:|
| Metal part g at z=98 | 35 |
| Chrome part b at z=98 | 35 |
| **Total** | **70** |

This is decisive: the flat front image cannot directly show the z=97 metal strip. It sees the z=98 material in front of it instead. The same 70 z=97 metal cells therefore cannot be individually matched to, or rejected against, the front reference.

## What the front view does show

The frontmost candidate projection has a broad three-row band across x=3–41 (39 grid columns) at y=5–7, but its visible material layers are at **z=98**, not z=97:

| Front row | Frontmost material and range | Count |
|---:|---|---:|
| y=5 | Metal g at z=98, x=3–41 | 39 |
| y=6 | Chrome b at z=98, x=5–39; metal g at z=98 on x=3–4 and 40–41 | 39 combined |
| y=7 | Chrome b at z=98, x=5–39; metal g at z=98 on x=3–4 and 40–41 | 39 combined |

A second metal area at y=9–11 is frontmost at z=96, with its central x range around 11–33 and nearby light details. That is also a different depth layer from the questioned z=97 strip.

The reference contains a broad neutral-grey fascia band. Its visible central horizontal section is approximately x=156–718 px (about 38.7 blocks using the fitted x scale), with its main light-grey band around y=565–594 px. This is an approximate visual landmark: texture, headlights, grille and adjacent trim merge at the edges, so it is not a hand-traced material boundary. It supports the overall broad fascia width, but it does not identify the hidden z=97 metal.

## Decision

**NO-GEOMETRY-CHANGE. Do not trim or reshape part g at z=97 based on the flat front view.**

The overall front fascia has a broad visible band of approximately the expected width, but that appearance is provided by frontmost z=98 metal/chrome layers. The entire 70-cell z=97 metal layer is occluded from the front. The front view therefore neither proves nor disproves the hidden strip's exact shape. A correction to z=97 based on this view alone would be guesswork.

Keep Candidate 02 as the existing isolated armour-layer experiment. Leave all protected materials unchanged.

## Checks and limits

- Opened all three approved reference images and re-fetched the exact Candidate 02 model.
- Re-read the viewer and orthographic projection logic to verify the high-z front-facing rule.
- Expanded mirrored voxel cells and checked each z=97 metal x/y cell against the frontmost depth layer.
- Generated and visually inspected a reference/front-projection material overlay and a front silhouette difference map. The overlay uses the independent envelope-fit x/y scales above.
- No interactive Three.js viewer, browser console, perspective camera calibration or physical Android test was performed.
- No candidate, checkpoint, active branch viewer/model, main model, root progress file, live website or protected GLB was changed.

**Next useful step:** If the hidden z=97 backing strip still needs to be judged, use a depth-aware top/side or section diagnostic for that exact layer. The flat front image is exhausted as evidence for it.
