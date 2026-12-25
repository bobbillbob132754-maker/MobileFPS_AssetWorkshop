# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Keep the current supercar pass exterior-only

- Prioritise silhouette and exterior bodywork: hood armour, fender transitions, doors, side sills, front/rear fascias, lighting, vents, wheels and aero.
- Cockpit/interior modelling is explicitly parked for now; do not add interior systems while this exterior refinement phase is active.
- The `b37c7ca` build passed and its render/audit were inspected. It adds faceted hood V armour and headlamp brows.
- Inspect the `40d997` flush-hood build after run `51819727552` completes.
- Then inspect the queued `27904f` build for the second over-fender layer around all four wheel arches.
- Review the resulting front, side and rear views against Issue #6 before adding more details. The next likely exterior area after the arches is the rear valance/diffuser, but decide from the refreshed four-view evidence rather than adding detail blindly.
- Preserve the Emerald/graphite identity; use the blue/magenta reference for construction and density, not to replace the established emerald palette.

## 2. Reconcile supercar source and package documentation

- Inspect `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.tscn`, `scripts/vehicles/emerald_supercar_procedural.gd`, `blender/build_emerald_supercar.py` and the generated GLB/`.blend` references.
- Confirm the builder is the source of truth and that the committed editable Blender file and GLB are present and correctly referenced.
- Update the vehicle README, root README and `docs/ASSET_SHOWROOM.md` so they describe the same live workflow and no longer require a stale overlay ZIP if that ZIP is no longer needed.
- Verify install manifest paths and all scene dependencies.

## 3. Complete Emerald Circuit Supercar validation

- Run Godot 4.8 import and editor/headless parsing checks.
- Open the reference showcase and inspect the complete car, shadows, materials, emissive channels and framing.
- Capture and review front, front three-quarter, rear three-quarter and rear views against Issue #6.
- Enter the drive test; test drive, steer, brake, boost, camera and return-to-project behaviour.
- Audit model dimensions, wheel pivots, collision bounds, materials, GLB import and resource paths.
- Profile on the user's Snapdragon 8 Elite Gen 5 phone; preserve detail unless measured profiling identifies a real issue.
- Keep `VEH-001` as `in_progress` until all required gates pass.

## 4. Finish police interceptor approval

- Review the current police build against the black/white muscle-car references in Issue #5.
- Obtain the user's art-direction approval.
- Recheck the full install manifest and Godot package dependencies.
- Profile on the target phone.
- Keep `VEH-002` as `in_progress` until approval and tests are recorded.

## 5. Validate Emerald Reactor & Boost FX

- Run the `.github/workflows/validate-vfx.yml` workflow and record the actual result.
- Open `scenes/emerald_reactor_vfx_showcase.tscn` in Godot 4.8.
- Inspect idle animation, charge, ignition, sustained burst, exhaust, pixel embers, shockwave and return-to-idle.
- Verify integration with the car controller and confirm the VFX node does not take over acceleration authority.
- Profile emission, overdraw and MultiMesh tiers on the target phone.
- Keep `VFX-001` as `in_progress` until visual/device review passes.

## 6. Ongoing project hygiene

- Keep `registry/ASSET_REGISTER.csv`, asset READMEs and this memory folder in sync.
- After substantial work, update `memory/WORK_LOG.md` with date, branch, commit SHA, files changed and validation evidence.
- Before every write, verify repository, branch and HEAD. After every write, verify the resulting commit and exact changed paths.
- Keep `main` and the police-car branch untouched unless explicitly instructed to work there.
