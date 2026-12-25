# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Reconcile supercar source and package documentation

- Inspect `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.tscn`, `scripts/vehicles/emerald_supercar_procedural.gd`, `blender/build_emerald_supercar.py` and the generated GLB/`.blend` references.
- Confirm the builder is the source of truth and that the committed editable Blender file and GLB are present and correctly referenced.
- Update the vehicle README, root README and `docs/ASSET_SHOWROOM.md` so they describe the same live workflow and no longer require a stale overlay ZIP if that ZIP is no longer needed.
- Verify install manifest paths and all scene dependencies.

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
