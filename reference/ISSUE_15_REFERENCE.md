# Obsidian Circuit Voxel GT — Reference target

The reference target contains exactly three images. Use all three as complementary evidence; do not add extra image sources or substitute unrelated images.

## 1. Five-view orthographic reference
- **File:** `REFERENCE_01_FIVE_VIEW.jpg`
- **Original source:** [GitHub Issue #15](https://github.com/bobbillbob132754-maker/MobileFPS_AssetWorkshop/issues/15)
- **Original attachment:** https://github.com/user-attachments/assets/71cfbd1b-164d-441b-a3d5-9e3bb02a0a7c
- **Views:** front, rear, top, left side and right side.
- **Role:** primary source for flat-view proportions, wheel positions, outline and orthographic measurements.
- **Limitations:** no true angled view; hidden depth and surfaces not visible in the five projections cannot be inferred from this image alone.

## 2. Front three-quarter reference
- **File:** `REFERENCE_02_FRONT_THREE_QUARTER.jpg`
- **Source:** uploaded to the repository root on the main branch on 30 December 2026; moved unchanged into this reference folder.
- **Role:** front corner depth, bonnet/nose transitions, front wheel and arch volume, windscreen and visible side details.
- **Limitations:** perspective distortion means apparent lengths and angles are not exact orthographic measurements; far-side and hidden surfaces are not shown.

## 3. Rear three-quarter reference
- **File:** `REFERENCE_03_REAR_THREE_QUARTER.jpg`
- **Source:** uploaded to the repository root on the main branch on 30 December 2026; moved unchanged into this reference folder.
- **Role:** rear corner depth, tail/rear panel transitions, spoiler, rear wheel and arch volume, and visible side details.
- **Limitations:** perspective distortion means apparent lengths and angles are not exact orthographic measurements; far-side and hidden surfaces are not shown.

## Use rules
- The five-view image is the authority for flat-view proportions and measurements.
- Use the front and rear three-quarter images to understand depth and corner transitions, not to override measurable flat-view evidence.
- Inspect all three actual files before a reference-led CHECK or FIX. If one cannot be opened, stop and report it.
- If a detail is hidden or ambiguous in all three, label it hidden/uncertain rather than guessing.
- The first image is the same five-view reference already attached to Issue #15; keep only this one repository copy in the three-image target.


## Hood-box comparison output — 31 December 2026
- `HOOD_BOX_V1_5_OVERLAY.svg` — one self-contained marked overlay for the front/top hood-box regions only. It embeds the five-view JPG and marks the Version 1.5 model footprint in red and the approximate reference edge in green dashed lines. See the dated result in `AI_NOTES.md` and `PROGRESS.md` for scales, grid-step estimates and limitations. No geometry was changed.


## Corrected hood-box reference crop — 31 December 2026
- `HOOD_BOX_REFERENCE_CROP_RECHECK.svg` — same enlarged top-view crop shown clean and with a visual edge guide. The guide is approximate only and is not a grid-calibrated contour. The earlier `HOOD_BOX_V1_5_OVERLAY.svg` is now a SUPERSEDED warning page; do not use its green rectangle or old grid-step estimates.
