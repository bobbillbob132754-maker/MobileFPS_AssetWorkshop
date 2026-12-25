# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Whole-asset Emerald Circuit Supercar refinement

- **Working method:** treat the car as one unified asset, not a sequence of isolated small upgrades. Build a complete assessment and a single integrated exterior brief before the next major modelling pass.
- **Scope:** complete exterior, including silhouette/proportions/stance; front and rear fascia; hood and roof/greenhouse; doors and quarter panels; full side surfacing; arches, wheels and brakes; sills; mirrors; aero; lighting; material balance; emerald energy paths and VFX presentation. Cockpit/interior remains parked.
- **Visual bar:** Issue #6 four-view supercar reference for silhouette/construction density and Issue #5 gallery for overall polish; retain Emerald/graphite identity.
- **Accepted baseline:** over-fender GLB source `54659e2`, generated/committed by build `51821080425` as `645671c`; 48,698 vertices, 51,060 faces, 26 material batches, 12 materials, four wheel pivots and bounds 3.485 × 1.991 × 6.0465 m. Blender validation passed and Godot 4.8 run `51821737817` passed on that exact GLB, including the nine-view capture set and VFX/package audit.
- **Current interim checkpoint:** source `5568664` adds the rear valance/diffuser, framed exhaust surrounds, corner armour and revised tail-lamp pixel balance. Build run `51822258190` is in progress. Treat this as a rear-area checkpoint, not as the next final asset milestone.
- **Next major pass:** after that build is resolved, review front, side, rear-left/rear-right, top/roof, wheel close-ups and overall three-quarter composition as one board. Write one unified issue list, then implement the bodywork/material/VFX adjustments together in one coherent revision. Avoid one-small-feature-per-build iteration.
- **Whole-asset completion review:** inspect the full model at showcase and gameplay scale; verify wheel visibility/clearance, consistent panel layering, coherent front-to-rear design language, material separation, controlled emission/bloom, VFX attachment, and balanced visual density from every angle.
- **Validation:** Blender rebuild + geometry/bounds/material/pivot audit; GLB hierarchy and resource checks; Godot 4.8 project import/startup, vehicle showcase and drive-test smoke checks; five exterior views plus VFX states; final package/manifest audit. Then profile on the Snapdragon 8 Elite Gen 5 device. Do not claim target-device performance until measured.
- Keep `VEH-001` as `in_progress` until the integrated pass, user visual approval and device validation gates are complete.

## 2. Complete Emerald Circuit Supercar validation

- Run Godot 4.8 import and editor/headless parsing checks.
- Open the reference showcase and inspect the complete car, shadows, materials, emissive channels and framing.
- Capture and review front, front three-quarter, rear three-quarter and rear views against Issue #6.
- Enter the drive test; test drive, steer, brake, boost, camera and return-to-project behaviour.
- Audit model dimensions, wheel pivots, collision bounds, materials, GLB import and resource paths.
- Profile on the user's Snapdragon 8 Elite Gen 5 phone; preserve detail unless measured profiling identifies a real issue.
- Keep `VEH-001` as `in_progress` until all required gates pass.

## 3. Finish police interceptor approval

- Review the current police build against the black/white muscle-car references in Issue #5.
- Obtain the user's art-direction approval.
- Recheck the full install manifest and Godot package dependencies.
- Profile on the target phone.
- Keep `VEH-002` as `in_progress` until approval and tests are recorded.

## 4. Validate Emerald Reactor & Boost FX

- Run the `.github/workflows/validate-vfx.yml` workflow and record the actual result.
- Open `scenes/emerald_reactor_vfx_showcase.tscn` in Godot 4.8.
- Inspect idle animation, charge, ignition, sustained burst, exhaust, pixel embers, shockwave and return-to-idle.
- Verify integration with the car controller and confirm the VFX node does not take over acceleration authority.
- Profile emission, overdraw and MultiMesh tiers on the target phone.
- Keep `VFX-001` as `in_progress` until visual/device review passes.

## 5. Ongoing project hygiene

- Keep `registry/ASSET_REGISTER.csv`, asset READMEs and this memory folder in sync.
- After substantial work, update `memory/WORK_LOG.md` with date, branch, commit SHA, files changed and validation evidence.
- Before every write, verify repository, branch and HEAD. After every write, verify the resulting commit and exact changed paths.
- Keep `main` and the police-car branch untouched unless explicitly instructed to work there.
