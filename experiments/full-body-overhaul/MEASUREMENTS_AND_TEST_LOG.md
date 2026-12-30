# Reference measurements and prototype test log

**Date:** 30 December 2026  
**Experiment branch:** `experiment/full-body-overhaul-2026-12-30`  
**Control:** `checkpoint/current-look-2026-12-30`  
**Status:** Prototype 01 generated; failed connectivity gate; not ready for an interactive preview.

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
