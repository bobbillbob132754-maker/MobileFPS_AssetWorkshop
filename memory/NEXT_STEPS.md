# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Emerald Circuit Supercar — V7 model built; latest Godot validation outstanding

- **Current branch:** `vfx/emerald-energy-refinement`; V7 source commit `52abd5b928b26521429405ac6adcfaa9bb85c677`; generated model commit `3869e21a5d1e74cb96dfd3746c873b6e0ae7bcbe`; registry commit `4272e67b98fdb4227812b1a98fe1e72b8da0cfa2`.
- **V7 Blender result:** run `51845474179` passed generation, GLB structure/geometry audit, preview validation, artifact upload and generated-file commit. Audit: 55,589 vertices, 58,388 faces, 26 batches, 12 materials, four wheel pivots; dimensions 3.485 × 1.6186 × 6.0835 m. Review artifact `17871229682`.
- **Current source and outputs:** `blender/build_emerald_supercar.py`, `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.blend`, and `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar_model.glb`.
- **Godot history:** run `51825210614` passed against pre-V7 commit `57cee0fd64e094d308de596900d05622050f5d3d`. Run `51833842540` passed its Godot and Android arm64 jobs against older commit `b5eefd8434a17b8c36b2d68d4d73653433f47d41`; it includes profile-scene smoke testing and APK artifact `17867605515`. Neither run validates the V7 GLB.
- **Current Godot workflow:** `.github/workflows/validate-vfx.yml` includes import/parse, startup, standalone/integrated showcases, drive test, 20-check physics regression, device-profile smoke test, 13-view/state captures, VFX/package audit and a dependent Android profile build. The registry update commit `4272e67b98fdb4227812b1a98fe1e72b8da0cfa2` was made to refresh the stale V7 audit and activate the registry path trigger. No matching new run had been returned when this note was written; check Actions before treating V7 as Godot-validated.
- **Visual scope:** continue whole-exterior assessment against Issue #6; the current V7 render shows the lowered body but still requires design review across silhouette, front fascia/bonnet, side body, wheel arches and rear/aero as a connected whole. Cockpit/interior remains parked.
- **Device gate:** the Android profiler APK exists, but the user has not yet run it on the Snapdragon 8 Elite Gen 5 Fold. Record actual FPS/frame-time/thermal/battery observations only after the phone test.
- Keep VEH-001 and VFX-001 `in_progress` until latest validation, art-direction approval and target-device checks are complete. Do not touch `main` or the police-car branch.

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
