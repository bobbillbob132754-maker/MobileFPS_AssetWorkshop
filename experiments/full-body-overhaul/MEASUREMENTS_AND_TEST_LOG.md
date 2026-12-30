# Reference measurements and prototype test log

**Date:** 30 December 2026  
**Experiment branch:** `experiment/full-body-overhaul-2026-12-30`  
**Control:** `checkpoint/current-look-2026-12-30`  
**Status:** Prototype 01 and Prototype 02 rejected. Their model JSON files and the Prototype 02-only builder were later deleted at the user's request; audit history and reference-overlay evidence are retained.

## Reference files opened and inspected

All three approved repository images were opened from this branch. Their blob hashes match the reference files recorded in the reference index:

- `REFERENCE_01_FIVE_VIEW.jpg` — `c17391523f9ec96fb59563d09eb35fe7c1fc3c3c`
- `REFERENCE_02_FRONT_THREE_QUARTER.jpg` — `df89451812c4cd5be7cbe72edba5921a4b6b098d`
- `REFERENCE_03_REAR_THREE_QUARTER.jpg` — `7f733a2053369bc3f68199dc77a9b341c3ad3d6f`

### What the references establish

- The five-view sheet is the measurement authority for front, rear, top and both side silhouettes.
- The side views show a long, low nose and rear deck, a much narrower raised cabin/roof, and two wheel arches on each side. The roof is the highest body region.
- The top view shows a broad front/rear body, a narrower cabin, and tapered ends. It also shows that the cabin is offset along the length rather than centred on the car.
- The front angled view confirms the bonnet/nose transition, front fender volume, windscreen rake and the depth of the front corners.
- The rear angled view confirms the rear deck, cabin-to-tail transition and spoiler placement.
- The angled views are perspective images. Their apparent lengths are not treated as exact block measurements.
- The views do not establish hidden underside geometry or all far-side details. Those remain uncertain.

## Coordinate alignment

The existing model coordinate convention is retained:

- Grid: 45 wide × 29 high × 100 long.
- Voxel size: 0.062.
- High z is the front.
- Front wheel centre: z=75.5.
- Rear wheel centre: z=21.5.
- Wheelbase: 54 blocks.

The wheelbase is the fixed alignment anchor. The station values below are a first-pass interpretation of the visible side/top silhouettes, not a pixel-perfect calibrated tracing. They must be refined against aligned crops and overlays before they can be called final measurements.

## First-pass longitudinal stations

Each station gives z, estimated half-width in blocks, and estimated upper body height in grid levels. The shell bottom is provisionally y=3.

| z | Half-width | Top y | Region | Confidence |
|---:|---:|---:|---|---|
| 0 | 17.5 | 19 | Tail end | Estimated |
| 4 | 19.5 | 20 | Rear bumper/tail shoulder | Estimated |
| 12 | 20 | 21 | Rear deck | Estimated |
| 21.5 | 20 | 21 | Rear wheel centre | Wheel z fixed; width/height estimated |
| 29 | 18.5 | 22 | Rear quarter | Estimated |
| 35 | 15.5 | 25 | Rear cabin transition | Estimated |
| 41 | 13.5 | 28 | Rear roof transition | Estimated |
| 50 | 13 | 29 | Roof | Estimated |
| 59 | 13 | 29 | Roof | Estimated |
| 65 | 15 | 27 | Windscreen transition | Estimated |
| 70 | 18.5 | 22 | Bonnet/cabin transition | Estimated |
| 75.5 | 20 | 21 | Front wheel centre | Wheel z fixed; width/height estimated |
| 84 | 20 | 21 | Front bonnet | Estimated |
| 92 | 18.5 | 20 | Nose taper | Estimated |
| 97 | 16.5 | 17 | Nose | Estimated |
| 99 | 13 | 15 | Front tip | Estimated |

These values are starting control points for the prototype, not final approved measurements.

## Three-quarter landmark observations

The front three-quarter reference visibly provides these landmark groups: front bumper outer corners, grille centre, headlamp centres, front wheel centre, front wheel arch crown, windscreen lower corners, roof front edge, and bonnet-to-fender shoulder. The rear three-quarter reference provides: rear bumper outer corners, tail-lamp positions, rear wheel centre, rear wheel arch crown, rear deck edge, rear glass boundary, roof rear edge, and spoiler outer corners.

These were inspected visually, but no calibrated camera solve or six-landmark reprojection-error calculation has been completed. Therefore the angled views are qualitative depth checks only at this stage.

## Prototype 01

**File:** `experiments/full-body-overhaul/body-shell-prototype.json`  
**Source model:** checkpoint model SHA `80584bd5d3237df8c094f6893bdc253d10329cfd`

- Replaces only the armour part's stored tokens in this separate prototype file with a cross-section-derived one-voxel outer shell.
- Preserves the other material-part token lists from the checkpoint.
- Uses the existing 45 × 29 × 100 grid, 0.062 voxel size, half-width storage and current material keys.
- Includes provisional wheel-arch clearance around z=21.5 and z=75.5.
- Does not edit `web-viewer/voxel-model.json`, `web-viewer/index.html`, the saved checkpoint, main, or the protected GLB.

### Data checks

| Check | Result |
|---|---:|
| Armour tokens | 463 → 1,243 |
| Other part token lists | Unchanged |
| Shell boundary cells | 6,673 before excluding existing material cells |
| Malformed tokens | 0 |
| Out-of-bounds tokens | 0 |
| Shell cells overlapping other material cells | 0 (existing material cells were left out of the shell) |
| Stored shell connected components (6-neighbour test) | 32 |
| Largest shell component | 5,946 cells |
| Combined model occupied components | 58 |
| Largest combined component | 10,075 cells |

**Result: FAIL — connectivity / topology gate.**

The largest shell component is substantial, but 32 separate shell components and 58 total occupied components mean this prototype has not demonstrated a clean, connected body. Some small disconnected components may be pre-existing detail parts, but this has not yet been separated from new shell defects. The candidate must not be treated as a valid complete body or shown as a review-ready preview.

## Next work

1. Refine the station measurements with pixel-aligned crops of the five-view sheet and explicit wheel-centre / ground-line registration.
2. Separate intended pre-existing disconnected detail parts from newly introduced shell fragments.
3. Correct the shell-generation topology so the body surface is continuous at the voxel level.
4. Generate orthographic projections and reference overlays for front, rear, top and both sides.
5. Only after the geometry passes those checks, make a dedicated interactive preview using the exact prototype data.

No change has been made to the saved checkpoint, main progress record, main viewer, live website or protected GLB. No publish or merge has occurred.


## Measurement refinement — native image size and independent view registration

**Reference asset verification:** Read the JPEG headers directly from the exact approved files. All three are 2688 × 1512 pixels. Their Git blob SHAs remain the values listed above. The five-view sheet is a composite layout: the top panel and side panel are not drawn at the same pixel scale. A single shared pixels-per-block value would distort the body when measurements are transferred between views.

**Registration method:** Keep the known wheel centres fixed at rear z=21.5 and front z=75.5 (54 blocks apart). Register the left-side panel and top panel independently using their visible wheel centres. The side panel gives an approximate scale of 13.2 pixels/block; the top panel is approximately 10.8 pixels/block. These are visual panel-coordinate estimates, not a result from automated image segmentation. The front/rear panels are used to cross-check full width; the top panel controls longitudinal half-width changes; the side panel controls upper height and longitudinal roof/nose/tail transitions.

**Accuracy limits:** No automated pixel-edge extraction or camera reprojection solver is available in this pass. The station measurements below are refined visual estimates, not pixel-perfect traces. The wheel-centre z anchors and 54-block wheelbase are fixed. Half-width and top-height values remain estimated; hidden underside geometry remains uncertain. The angled images are still qualitative depth checks and have not been used to claim a calibrated camera fit.

### Revised longitudinal cross-section stations

The earlier draft was too narrow at the wheel/shoulder sections. The revised profile opens the main body to about 22 blocks per side, keeps the raised roof/cabin narrower at about 15 blocks per side, and retains the front/rear taper visible in the orthographic sheet.

| z | Estimated half-width | Estimated top y | Region | Confidence |
|---:|---:|---:|---|---|
| 0 | 15.0 | 18.0 | Rear-most body/tail | Low |
| 4 | 18.0 | 19.0 | Rear tail shoulder | Medium |
| 12 | 21.0 | 21.0 | Rear deck | Medium |
| 21.5 | 22.0 | 21.5 | Rear axle / quarter | z fixed; width estimated |
| 29 | 21.0 | 22.0 | Rear quarter | Medium |
| 35 | 18.0 | 25.0 | Rear cabin transition | Medium |
| 41 | 15.0 | 28.0 | Rear roof transition | Medium |
| 50 | 15.0 | 28.0 | Roof | Medium |
| 59 | 15.0 | 28.0 | Roof / front transition | Medium |
| 65 | 18.0 | 26.0 | Windscreen transition | Medium |
| 70 | 21.0 | 22.0 | Bonnet/cabin transition | Medium |
| 75.5 | 22.0 | 21.5 | Front axle / quarter | z fixed; width estimated |
| 84 | 22.0 | 21.0 | Front bonnet | Medium |
| 92 | 19.5 | 20.0 | Nose taper | Medium |
| 97 | 16.5 | 17.0 | Nose | Low |
| 99 | 13.5 | 15.0 | Front-most tip | Low |

**Cross-view checks:** Maximum half-width is constrained by the front/rear orthographic views and the top-view body envelope; the narrow cabin is constrained by the top view and side-view cabin outline. Maximum shell height remains below the grid ceiling (y=28). The width and height values are control estimates for a voxel prototype; they are not presented as measured facts from the three-quarter pictures.

## Prototype 02 — geometry method and validation

Prototype 02 is generated from a filled, interpolated cross-sectional body volume, then converted to its exposed voxel boundary. This replaces the previous direct one-voxel surface tracing. Wheel-arch pockets are cut into the outer side zone while preserving the existing tyre and detail parts. Existing non-armour parts are copied unchanged from the saved checkpoint and their occupied cells are kept clear of the new armour boundary.

The curved voxel transitions create some diagonal-only contacts. The builder adds minimal face-neighbour bridge cells where a safe path exists. Any remaining disconnected boundary is classified by its coordinates: the main outer shell must be face-connected; the separate wheel-arch inner liner is retained only as an intentional clearance surface behind the tyre. Unexplained single-cell fragments are removed. Full token, bounds, overlap, mirror and component checks are required before a preview can be considered.


## Prototype 02 outcome — data and connectivity checks

**Prototype file:** `experiments/full-body-overhaul/body-shell-prototype-02.json`  
**Prototype blob SHA:** `aa17493c6c3d8a33bac2101b2a746c03085474d7`  
**Builder:** `experiments/full-body-overhaul/build-prototype-02.mjs`  
**Source checkpoint model SHA:** `80584bd5d3237df8c094f6893bdc253d10329cfd`

### Build method

- Interpolated the revised 16 cross-section stations into a filled half-body volume.
- Cut the wheel-arch clearance pockets around the fixed axle centres z=21.5 and z=75.5.
- Extracted the exposed voxel boundary as armour, while keeping all occupied cells from the checkpoint's other material parts clear.
- Added 51 minimum bridge cells to make diagonal-only surface contacts face-neighbour contacts where a safe route existed.
- Removed one isolated surface cell at x=2, y=10, z=30 after the component report identified it as a standalone fragment.
- Greedily packed the resulting cells into valid seven-character tokens. Every cuboid dimension is capped at 35 so its size remains one base-36 character.

### Verified results

| Check | Result |
|---|---:|
| Filled half-body volume | 38,080 cells |
| New armour boundary | 7,570 cells |
| Armour tokens | 369 |
| Total stored tokens, all parts | 1,021 |
| Armour face-connected components before bridging | 54 |
| Bridge cells added | 51 |
| Final armour face-connected components | 2 |
| Largest outer-shell component | 7,402 cells |
| Separate rear wheel-arch inner surface | 168 cells |
| Armour components using 18-neighbour connectivity | 1 |
| Armour components using 26-neighbour connectivity | 1 |
| Armour overlap with existing material parts | 0 |
| Malformed tokens | 0 |
| Out-of-bounds tokens | 0 |
| Non-armour part lists changed | No |

The 168-cell surface is located behind the rear wheel region (x=4–7, y=3–15, z=15–27). It is kept separate rather than bridging through the tyre-clearance area. This is treated as the inner wheel-arch surface, not as an exterior loose fragment, but its appearance still requires a visual check. The main outer shell is one face-connected region.

The prototype retains the exact 45 × 29 × 100 grid, 0.062 voxel size, x=22 mirror plane and all non-armour material lists from the saved checkpoint. The saved half-model contains 11,536 occupied cells; applying the viewer's existing mirror rule gives 20,994 unique full-model cells. The viewer-placement estimate is 1,985 cuboid instances. These are geometry counts, not a visual-quality score.

### Review gate still outstanding

**Prototype 02 is not yet preview-ready.** The numeric geometry and token checks passed, but no generated orthographic drawings, reference overlays, difference maps, same-camera before/after screenshots, full seven-view visual regression, browser console check or Android touch test have been completed. No interactive preview has been deployed. The saved checkpoint, main model, viewer, live site and protected GLB were not changed.


## 30 December 2026 — Prototype 02 seven-view visual regression audit (REJECTED)

**Decision:** Prototype 02 fails the whole-car visual regression gate. Its model JSON and one-off builder were subsequently deleted at the user's request. Keep the audit history and visual comparison evidence, but do not preview, merge or publish this design.

### Saved visual evidence

The following five-view overlays are saved in this experiment folder and are self-contained (the approved five-view reference image is embedded):

- `checkpoint-five-view-overlay.svg` — saved checkpoint projected over the five-view reference.
- `prototype-02-five-view-overlay.svg` — Prototype 02 projected over the same reference.
- `prototype-02-difference-overlay.svg` — baseline-versus-candidate difference map; **red = Prototype 02-only projected cells (extra candidate geometry)**, **blue = checkpoint-only projected cells (geometry missing from the candidate)**.

The corrected difference map uses red for 822 candidate-only and blue for 400 checkpoint-only projected cells summed across the five orthographic panels. These are projection-cell counts, not unique 3D voxel counts and not a reference-fit score.

### Orthographic registration and limits

The five flat projections were overlaid on the actual approved five-view image. The wheel-centre anchor and 54-block wheelbase were retained. Each panel used its own estimated pixel scale: front/rear 13.2 px/block, top 10.0 px/block, and left/right 12.8 px/block, with panel-specific origins recorded in the overlay generator.

The overlay makes the model-versus-reference outline differences inspectable, but the transforms are still approximate visual registration. No automated reference segmentation, pixel-perfect landmark fit, intersection-over-union silhouette score, or inner-line alignment score was calculated. Do not report the overlay as a calibrated measurement.

### Seven-view comparison against the saved checkpoint

All five orthographic views and both oblique three-quarter views were inspected with the checkpoint and Prototype 02 rendered using the same projection/camera settings for each pair.

| View | Regression finding |
|---|---|
| Front | The new shell is broader and smoother around the nose. Some chrome-facing detail is less exposed. |
| Rear | Rear red tail-light faces are fully hidden by the new shell. The rear panel reads as a blanker, more solid surface. |
| Top | The candidate changes the shoulder/cabin and body-edge outline; the difference map shows substantial added and removed regions rather than a small refinement. |
| Left side | The body shell rises/expands around the cabin and side; the lower-side and wheel-area read is less faithful to the checkpoint. |
| Right side | The same issue appears on the mirrored side. |
| Front three-quarter | The bonnet/cabin surfaces appear more slab-like and obscure or reduce the visibility of existing surface details compared with the checkpoint. |
| Rear three-quarter | The tail-light panel is obscured; the spoiler/rear-deck details are less distinct than in the checkpoint. |

The three-quarter renders are fixed oblique software renders made with the same camera for the checkpoint and candidate. They were not camera-calibrated to the perspective reference photos, so they support a same-camera regression check, not a pixel-perfect perspective match.

### Exposed-face regression diagnostic

A separate grid-neighbour visibility diagnostic counted exposed faces by material and direction on the fully mirrored models. This is a geometry/occlusion diagnostic, not a screenshot-pixel score.

| Diagnostic | Checkpoint | Prototype 02 | Change |
|---|---:|---:|---:|
| Armour side-facing exposed faces | 2,602 | 5,019 | +92.9% |
| Armour top-facing exposed faces | 7,949 | 6,715 | -15.5% |
| Tyre top-facing exposed faces | 1,422 | 1,036 | -27.1% |
| Glass side-facing exposed faces | 336 | 233 | -30.7% |
| Chrome front/nose exposed faces | 117 | 86 | -26.5% |
| Red tail-light rear-facing exposed faces | 37 | 0 | -100% |
| Tyre rear-facing exposed faces | 1,394 | 1,106 | -20.7% |

The existing non-armour token lists were copied unchanged, but unchanged token lists did **not** preserve their visible appearance: the new armour shell occludes some of the original glass, tyre, chrome and rear-light surfaces. This is a major collateral visual regression and is sufficient to reject the candidate.

### Renderer issue found

The existing `tools/render_orthographic.py` top-view code contains an indexing error at the occupancy lookup: `volume[x, ys[-1]]` omits the z index. It was first corrected in a temporary copy for the audit, then fixed in the shared `tools/render_orthographic.py` after the user authorised keeping the reusable checks. Both checkpoint and Prototype 02 renders completed with the corrected shared tool. The generated five-view overlays were separately rebuilt from the exact token data and inspected over the approved reference.

### Final result and remaining checks

- **Prototype 02:** Rejected. Its JSON was deleted from the experiment branch at the user's request. The failed candidate is not retained as an editable model.
- **Checkpoint/main/live viewer/GLB:** Unchanged.
- **Preview:** Not created. No interactive preview or phone test was attempted.
- **Not checked:** Browser console, live viewer behaviour, Android touch/pinch, calibrated three-quarter camera fit, pixel-perfect silhouette score, and exact inner-detail alignment.
- **Next:** Stop this shell-generation approach after two failed prototype gates (Prototype 01 failed connectivity; Prototype 02 failed visual regression). Do not start Prototype 03 unless the user requests a different approach.


## User decision — keep quality-control methods, discard failed prototypes

The user approved retaining the reusable methods and deleting the rejected designs.

**Removed from this experiment branch:**
- `experiments/full-body-overhaul/body-shell-prototype.json` — Prototype 01.
- `experiments/full-body-overhaul/body-shell-prototype-02.json` — Prototype 02.
- `experiments/full-body-overhaul/build-prototype-02.mjs` — one-off builder for the rejected Prototype 02.

**Kept as evidence:** This report, the research plan, the saved checkpoint overlay, the Prototype 02 reference overlay and the corrected difference overlay. The three-view evidence refers to the deleted candidate historically; it is not a current build target.

**Kept as reusable project tooling on main:**
- `tools/voxel_regression_audit.py` — validates voxel tokens and grid bounds, applies the viewer's exact mirror rule, checks overlap/duplicates, compares full 3D occupied cells and five orthographic projections, and reports per-material exposed-face changes.
- `tools/five_view_panel_layout.example.json` — a starting panel layout clearly marked as approximate. It must be measured/calibrated before anyone claims a precise reference fit.
- `tools/render_orthographic.py` — its top-view indexing bug is corrected.

**Tool verification:** The audit completed on the saved checkpoint against the rejected Prototype 02 before deletion. It reported 11,963 candidate-only 3D cells, 10,566 checkpoint-only 3D cells and an intersection-over-union of 0.2862. The five projected views reported the expected outline deltas. Its identical-model self-test returned zero added/removed cells, zero projection deltas and IoU 1.0. The optional reference-image path generated baseline overlay, candidate overlay and difference PNGs. The corrected orthographic renderer generated both five-view contact sheets without malformed or out-of-bounds tokens. The panel layout is approximate, so those output overlays are diagnostic, not a calibrated fit score.

**Difference-map convention:** Red = candidate-only / extra geometry. Blue = baseline-only / geometry missing from candidate.
