# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Keep the current supercar pass exterior-only

- Prioritise silhouette and exterior bodywork: hood armour, fender transitions, doors, side sills, front/rear fascias, lighting, vents, wheels and aero.
- Cockpit/interior modelling is explicitly parked for now; do not add interior systems while this exterior refinement phase is active.
- The `b37c7ca` build passed and its render/audit were inspected. It adds faceted hood V armour and headlamp brows.
- The `40d997` flush-hood build passed (run `51819727552`); its render and audit were inspected.
- Godot 4.8 CI run `51820128773` passed for that generated GLB: project import/parse, startup, integrated showcase, drive test, standalone VFX showcase and eight image captures all succeeded.
- Follow-up Godot run `51820567503` passed after the registry/install-manifest correction, and run `51821204270` passed after the over-fender audit correction and memory updates. Both still validate the 40d GLB; rerun after the 27904f over-fender GLB is generated.
- Added a true left-side profile camera (`00_reference_left_side_profile.png`) to the showcase review and updated the CI expected-frame set from eight to nine captures. Validation run `51821404297` is in progress.
- The `27904f` over-fender build `51819822097` completed Blender generation/export but failed the bounds sanity check because the rotated material-batch AABBs reported a false 5.2416 m height; its preview artifact was skipped and its GLB was not accepted.
- Source commit `54659e2` changes the bounds audit to use actual world-transformed mesh vertices. Rebuild run `51821080425` is in progress; inspect its dimensions and preview before treating the wheel-arch pass as complete.
- Compare front, side and rear against Issue #6. After the arches, the next likely focus is the rear valance/diffuser and the front VFX bloom; decide from the refreshed four-view evidence.
- Preserve the Emerald/graphite identity; use the blue/magenta reference for construction and density, not to replace the established emerald palette.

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
