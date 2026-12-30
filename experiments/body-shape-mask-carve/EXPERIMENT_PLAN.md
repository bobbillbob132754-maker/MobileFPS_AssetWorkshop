# Body-shape mask-carving experiment

**Status:** No-edit five-view calibration completed. Candidate 01 end-trim test saved and passed initial offline checks; it is not a final body fix and is not preview-ready.
**Branch:** `experiment/body-shape-mask-carve-2026-12-30`
**Control:** `checkpoint/current-look-2026-12-30` at `ebef26ef1b3b4c47d88c4bd5478829656545a627`
**Purpose:** Test a large body-shape correction without touching the saved working car, the live viewer, or the normal project progression.

## Isolation rules

- All work for this test belongs in `experiments/body-shape-mask-carve/` on this branch.
- Treat `web-viewer/voxel-model.json` and `web-viewer/index.html` as read-only control files. Do not edit either path for this experiment.
- Do not change main, the saved checkpoint, the existing full-body-overhaul branch, the live website, or the protected detailed GLB.
- Keep the experiment's own `EXPERIMENT_LOG.md`; do not update the repository-root `PROGRESS.md` for this test.
- Use only the three approved reference images in `reference/`.
- No preview deployment until the candidate passes geometry, material-visibility, reference and seven-view whole-car regression checks.
- No merge or publish. The exact user command `PUBLISH` remains mandatory for any future live release.

## New method: five-view silhouette-constrained voxel carving

This is deliberately different from the rejected cross-section/loft shell method.

1. Segment the car silhouette separately in each panel of the five-view image. Keep the panel crops, wheel landmarks, ground line, pixel scale, origin, and uncertainty visible in the calibration record.
2. Calibrate side and top panels independently using the fixed wheel centres (rear z=21.5, front z=75.5; wheelbase 54 blocks). Calibrate front and rear panels independently using the existing model's width/height landmarks and verify against the reference. Do not reuse one pixel scale across the composite sheet.
3. Convert the five measured silhouettes into grid-space masks. The front/rear three-quarter references are qualitative depth checks only unless a valid multi-landmark camera fit and error are calculated.
4. Project existing voxel cells into all five masks to form a silhouette-consistent allowed-volume mask (an orthographic visual-hull constraint). This is a constraint, not a finished body model.
5. First run a **no-edit diagnostic**: report which existing armour cells violate the masks, which non-armour material cells conflict with the masks, and which reference-silhouette regions are missing from the current car. Do not delete protected details to make a mask fit.
6. Only after the diagnostic is understood, create an experimental candidate that trims or adjusts armour cells while preserving every non-armour part list exactly. Any new armour cells must be justified by measured reference regions, remain behind/protect all visible material details, and avoid material overlaps and occlusion.
7. Compare the original and candidate with the reusable voxel audit tool, corrected orthographic renderer, aligned overlays, red/blue difference map, material exposed-face diagnostics, and matching-camera front/rear three-quarter renders.
8. Reject any candidate that reduces visible glass, lights, chrome, tyres, spoiler or other unedited details, even if the outer silhouette moves closer.

## Why this method is worth testing

Open3D documents silhouette carving as removing voxels whose projected boundary points fail the silhouette mask. This gives a reproducible way to constrain a voxel volume using measured images. It does not, by itself, solve hidden depth or concave detail.

Research references:
- Open3D VoxelGrid silhouette carving: https://www.open3d.org/docs/0.17.0/python_api/open3d.geometry.VoxelGrid.html
- Open3D voxelization and the difference between surface voxelization and multi-view carving: https://www.open3d.org/docs/latest/tutorial/geometry/voxelization.html
- Laurentini, “The Visual Hull Concept for Silhouette-Based Image Understanding” (1994), DOI: https://doi.org/10.1109/34.273735. Silhouettes cannot recover every concave surface feature.

## Hard safety gates

- No candidate geometry until the reference masks and calibration are validated.
- No material part may be silently deleted, moved, or hidden.
- Existing detail parts are protected; if they conflict with a reference mask, report the conflict and inspect it rather than automatically removing the detail.
- Keep the exact 45 × 29 × 100 grid, 0.062 voxel size, half-model storage, and existing viewer mirror rule.
- Validate tokens, bounds, overlaps, duplicates, connected regions, mirror output, exposed faces, and all seven whole-car views.
- If the masks are ambiguous or alignment is uncertain, stop and report the uncertainty instead of guessing.

## First deliverable

A calibration and mask diagnostic report only. It must include:
- Exact image SHAs and pixel dimensions.
- Five panel crops and per-panel pixel-to-grid transforms.
- Reference mask coverage and obvious segmentation errors.
- Existing-model cells inside/outside each mask by material.
- Protected-detail conflicts.
- A before-state orthographic contact sheet.
- A clear go/no-go decision before any candidate geometry is created.


## Calibration and candidate status

- The side-view wheelbase anchors independently measure the body envelope at z≈3.4..97.5 (about 94 blocks), while the existing grid remains 100 blocks long.
- Candidate 01 tests only armour at z=0..2 and z=98. All other material parts remain untouched.
- Candidate 01 passed token, bounds, overlap, protected-material and initial seven-view software-render regression checks. It is a narrow first step, not the full shape solution.
- Front/rear/top and vertical panel calibration remains estimated; no perspective camera solve has been performed.
- A broad “remove cells outside any one silhouette” carving attempt was simulated and rejected because it removed 17.1% of armour and fragmented the main shell.
- Keep candidate 01 isolated. No preview, merge or publish until later body-shape passes and full regression are complete.
- The next in-memory shoulder-trim rule (x<=2 or x>=42, z=3..10 / 90..97) was rejected: it left top IoU unchanged, reduced both side IoUs, and increased the armour component count. No Candidate 02 file was created. Do not repeat that rule.
- Before further geometry, improve/independently inspect the front/rear/top and vertical mask calibration and inspect exact side/top silhouette outlier locations.
