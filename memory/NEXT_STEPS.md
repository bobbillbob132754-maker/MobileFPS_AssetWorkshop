# Current direction override — 2026-12-25

The user wants substantial, bundled visual jumps toward the Issue #6 benchmark, not slow isolated detail passes. The active strategy is a whole-vehicle exterior redesign: silhouette/proportions, bonnet/fascia, integrated arches/doors/sills, fastback glazing, rear haunch/deck, diffuser/wing, materials and emerald details should be designed and reviewed together. Keep cockpit/interior out of scope. Preserve existing wheel pivots and runtime integration. Do not declare a pass finished from Blender generation alone; inspect the preview, then the four-way Godot board and relevant runtime tests.

V9–V11 whole-asset redesign is complete and V11 is Godot 4.8 validated. V11 Blender workflow 51853404710 passed; artifact 17874493923; audit 53,354 vertices, 54,776 faces, 25 batches, 11 materials, four pivots, dimensions 3.41 × 1.554 × 6.164 m. V11 Godot workflow 51853987113 passed every check; review artifact 17875510197.

V12 and V13 boost-effect changes are now implemented in assets/vfx/emerald_reactor/emerald_reactor_vfx.gd. V12 commit 82b21a7eb8750fa5cdc30156608f7bb4b48ba218 passed Godot run 51854393257 and Android arm64 diagnostic build (artifact 17875243381). V13 commit 22007922cf2deebbbe0a95828178b609a74dd3f3 adds separate MultiMesh voxel-wake and hot-core pixels per nozzle, more plume dispersion, a longer ember trail and larger segmented ground shockwave. V13 Godot run 51854704511 passed every check and uploaded review artifact 17875721415. Peak/ignition frames now show separated voxel fragments rather than two continuous exhaust beams.

Next gate: the V13 Android diagnostic APK build is complete and ready for the user to install on the Galaxy Z Fold 8. The APK is 31,093,886 bytes, package com.mobilefps.emeraldprofile, SHA-256 122647a23e53f49fbbfdf2a5d164716c985fd99e9c8e47aa41407b71f4ca3337; artifact 17875022409. The user still needs to run it and share actual FPS/frame-time/thermal/battery measurements. Obtain explicit visual approval against Issue #6 before changing asset status. Keep cockpit/interior out of scope and preserve current gameplay boost/acceleration authority. No V13 handset performance has been measured yet.

---

# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Emerald Circuit Supercar — V10 Godot-validated; V11 Blender build pending; target-device/user review remains

- **Current branch and commits:** `vfx/emerald-energy-refinement`; V7 Blender source `52abd5b928b26521429405ac6adcfaa9bb85c677`; generated .blend/GLB `3869e21a5d1e74cb96dfd3746c873b6e0ae7bcbe`; registry metrics `4272e67b98fdb4227812b1a98fe1e72b8da0cfa2`; physics interpolation fix `5388d523f04e7da1598bdb489cb93fdf97f8869f`; integrated VFX lookup fix `e696195a12703b51a78ab1ecfdaf9e2f09b86b63`; V7 roof-route alignment `96f28eddaf12fb5b2582f67fd7c50ccdefe97ac9`.
- **V7 Blender result:** run `51845474179` passed. Audit: 55,589 vertices, 58,388 faces, 26 mesh batches, 12 materials, four wheel pivots; bounds 3.485 × 1.6186 × 6.0835 m. Artifact `17871229682`. Generated files remain `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.blend` and `..._model.glb`.
- **Godot results:** run `51847354138` passed all Godot steps (import/parse, startup, standalone and integrated showcases, drive test, 20/20 physics checks, device-profile smoke test, 13 captures and VFX package audit). Run `51847643219` also passed all Godot steps after the roof-route alignment. Latest Godot review artifact: `17872367789` (13 frames).
- **Android profile build:** run `51847643219` passed the dependent arm64 Android profiler APK job and uploaded artifact `17872004230`; ZIP integrity, arm64-only native libraries and `libgodot_android.so` were checked. APK size 31,224,958 bytes; SHA-256 `04dcd020e753bc448bb34e54952182b4305cb3fbd83359a62094dd56195eb763`; package `com.mobilefps.emeraldprofile`. This is a diagnostic profile build, not the game package and not evidence of actual handset performance.
- **Live file audit:** VEH-001 registry lists 11 install files; all nine text paths resolve and the binary GLB/.blend are confirmed by the V7 generated-file commit and Blender artifact. The root README, car README, art-direction guide and asset-pipeline doc exist. The vehicle README correctly documents runtime GLB loading via `GLTFDocument.append_from_file()`, four wheel pivots and VFX dependencies.
- **Visual review:** the V7 render has improved ride height but remains an angular, densely armoured voxel supercar rather than a smooth sports coupe. The 13-view board confirms all sides and boost states render. The detached roof-energy line was lowered by VFX commit `96f28ed`; the follow-up board shows it aligned to the roof. Continue whole-body review against Issue #6—silhouette, bonnet/fascia, connected side body, arch transitions, haunches and rear aero together—not isolated cosmetic details. Keep cockpit/interior out of scope.
- **Next checks:** inspect the final Android profile workflow/artifact for run `51847643219`; then the user can install/run the diagnostic APK on the Snapdragon 8 Elite Gen 5 phone and share its copied HUD report plus separate thermal/battery observations. Obtain user art-direction approval. Keep VEH-001 `in_progress` until those gates pass.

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
