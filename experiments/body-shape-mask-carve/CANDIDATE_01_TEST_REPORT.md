# Candidate 01 — end-trim test report

**Branch:** experiment/body-shape-mask-carve-2026-12-30
**Candidate file:** experiments/body-shape-mask-carve/candidate-01-end-trim.json
**Source checkpoint model SHA:** 80584bd5d3237df8c094f6893bdc253d10329cfd
**Candidate model version:** 1.0-body-shape-mask-carve-candidate-01
**Decision:** Promising narrow experiment candidate; full-body overhaul is not complete. No preview deployed.

## Exact change

The side-view wheelbase measurement and silhouette endpoints agree independently on a target body length of about 94 blocks, from z≈3.4 to z≈97.5. Candidate 01 tests the minimum integer-end trim implied by that measurement:

- Removed armour cells at z=0,1,2 and z=98 only.
- Kept armour at z=3 through z=97.
- Did not add any voxel cells.
- Kept all non-armour token lists (chrome, orange glow, yellow glow, red glow, bronze, metal, tyres, glass and seats) byte-for-byte unchanged.
- Kept the 45×29×100 grid, 0.062 voxel size, half-model storage and exact viewer mirror rule.

| Measure | Checkpoint | Candidate 01 |
|---|---:|---:|
| Armour stored tokens | 463 | 436 |
| Total stored tokens | 1,115 | 1,088 |
| Mirrored viewer placements | 2,216 | 2,165 |
| Unique full-model occupied cells | 19,597 | 18,946 |
| Malformed tokens | 0 | 0 |
| Out-of-bounds tokens | 0 | 0 |
| Cross-part overlap cells | 2 | 2 |

The trim removes 335 stored half-model armour cells and 651 unique full-model cells. No geometry was added. Full-model occupancy IoU against the checkpoint is 0.9668.

## Five-view silhouette comparison

Diagnostic IoU/precision/recall, using the same initial masks and panel transforms:

| View | Before IoU | Candidate IoU | Result |
|---|---:|---:|---|
| Front | 0.8923 | 0.8923 | Unchanged |
| Rear | 0.8727 | 0.8727 | Unchanged |
| Top | 0.8479 | 0.8500 | Slight improvement |
| Left side | 0.7872 | 0.7969 | Improvement |
| Right side | 0.7865 | 0.7964 | Improvement |

The voxel projection diagnostic shows no changed pixels in front or rear; 11 baseline-only pixels disappear in the top view and 30 in each side view. No candidate-only projection pixels are added.

The score changes are small. They support an end-trim experiment, not a claim that the entire body now matches the reference. The side longitudinal calibration is strongest; other scales remain estimated.

## Material visibility and geometry checks

- Armour face-connected components: 283 before, 277 after; largest component 7,581 before and 7,557 after. This is not a new disconnected-shell problem; several small end fragments are removed.
- Existing protected material token lists are identical.
- Exposed-face diagnostics show no decrease for protected materials. Some additional faces become exposed: chrome +2 bottom; orange glow +6 top/bottom and +8 each side; yellow glow +9 top/bottom and +1 each side; red glow +21 top/bottom and +9 each side; bronze +6 top/bottom, +2 front and +3 each side; metal +39 top and +4 each side. Tyre, glass and seat exposed-face counts do not change.
- The two pre-existing overlap cells remain unchanged.

## Seven-view visual regression

The checkpoint and candidate were rendered with matching software projections/camera settings:

- Front: unchanged; grille, headlamps and front bumper remain visible.
- Rear: unchanged in the orthographic view; rear lights remain visible.
- Top: only a slight end-outline reduction.
- Left side: a small reduction at the extreme longitudinal ends.
- Right side: same small end-outline reduction.
- Front three-quarter: no visible collateral loss to bonnet, grille, lights, wheel or side details in the same-camera comparison.
- Rear three-quarter: rear armour edge is slightly shorter; red tail lights, spoiler, rear deck and nearby visible details remain present.

The three-quarter comparisons are fixed oblique software renders, not camera-calibrated matches to the perspective reference photos.

## Decision and remaining checks

Candidate 01 is retained as an isolated experiment file for further work. It is not a finished mass body-shape fix and is not ready for user review.

- No preview deployment or publish.
- No live viewer, main model, saved checkpoint, GLB, or root/main progress file changed.
- Not checked: browser console, interactive viewer orbit/zoom/reset, Android touch/pinch, calibrated perspective camera fit, or pixel-perfect landmark reprojection.
- Next experiment should investigate the remaining roof/side body silhouette disagreement separately, preserving all protected detail materials and repeating the same seven-view regression. Do not apply a broad all-view carve: the dry run that removed every armour cell outside any one mask removed 17.1% of armour and fragmented the body.


## Follow-up dry run: shoulder trim rejected

A separate in-memory end-shoulder trim (outer x columns x≤2 or x≥42, only near z=3..10 and z=90..97) was tested against Candidate 01. It removed 111 armour cells but left top IoU unchanged and reduced side IoU from 0.7969/0.7964 to 0.7853/0.7844. Armour components increased from 277 to 282. A wider 5-pixel threshold degraded side scores further.

No candidate-02 file was created; this trim rule is rejected. Candidate 01 remains the only saved candidate. Further work must improve panel calibration and inspect the remaining outlier clusters before any new shape edit.
