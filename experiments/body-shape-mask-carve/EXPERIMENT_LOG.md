# Body-shape mask-carving experiment log

**Branch:** \`experiment/body-shape-mask-carve-2026-12-30\`
**Baseline:** \`checkpoint/current-look-2026-12-30\` at \`ebef26ef1b3b4c47d88c4bd5478829656545a627\`
**Scope:** Isolated experiment folder only. Root \`PROGRESS.md\`, main model/viewer, saved checkpoint and live site are not part of this experiment's write scope.

## 30 December 2026 — Experiment opened

- Created a fresh branch from the saved checkpoint.
- Re-read the current master instructions, main progress record, previous experiment log, research plan, saved checkpoint model and approved reference index.
- Opened all three approved reference images again.
- Kept the two rejected loft/shell designs deleted; no old candidate model was restored.
- Selected a different method for investigation: five-view silhouette-constrained voxel carving with protected existing material details.
- Research reviewed: Open3D silhouette carving documentation and Laurentini's visual-hull limitations paper.
- **No model or viewer geometry changed.**
- **No preview or deployment created.**
- First deliverable: calibrated reference masks and a no-edit diagnostic. No body candidate may be generated until that diagnostic is checked.

## Current starting data

- Grid: 45 × 29 × 100.
- Voxel size: 0.062.
- High z is the front.
- Rear wheel centre z=21.5; front wheel centre z=75.5; wheelbase 54 blocks.
- Control model blob SHA: \`80584bd5d3237df8c094f6893bdc253d10329cfd\`.
- The checkpoint's stored part counts will be captured again by the first reproducible diagnostic; prior record: armour 463, chrome 17, orange glow 86, yellow glow 82, red glow 5, bronze 97, metal 70, tyres 243, glass 29, seats 23.

## Method constraints

The visual hull is an outer-envelope constraint only. It cannot recover all concave shapes or hidden surfaces. The five-view sheet is the authority for orthographic silhouettes. The angled images are qualitative until a valid camera calibration is solved. Existing glass, lights, chrome, tyres and other detail material surfaces must remain protected.

No candidate geometry has been created. No preview is ready.
