# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Keep the current supercar pass exterior-only

- Prioritise silhouette and exterior bodywork: hood armour, fender transitions, doors, side sills, front/rear fascias, lighting, vents, wheels and aero.
- Cockpit/interior modelling is explicitly parked for now; do not add interior systems while this exterior refinement phase is active.
- The `b37c7ca` build passed and its render/audit were inspected. It adds faceted hood V armour and headlamp brows.
- The `40d997` flush-hood build passed (run `51819727552`); its render and audit were inspected.
- Godot 4.8 CI run `51820128773` passed for that generated GLB: project import/parse, startup, integrated showcase, drive test, standalone VFX showcase and eight image captures all succeeded.
- Follow-up Godot runs `51820567503` and `51821204270` passed on the 40d GLB. The corrected over-fender GLB has now been generated and committed by run `51821080425` as commit `645671c`; registry commit `95416c0` records its audit and has triggered Godot validation run `51821737817` against this exact over-fender export. Confirm the result before further geometry changes.
- Added a true left-side profile camera (`00_reference_left_side_profile.png`) to the showcase review and updated the CI expected-frame set from eight to nine captures. The first run `51821404297` captured all nine frames but failed the old eight-frame exact-set assertion; corrected workflow run `51821414426` passed all Godot checks, the nine-frame capture assertion, VFX audit and artifact upload. Downloaded and inspected the side profile.
- The `27904f` over-fender build `51819822097` completed Blender generation/export but failed the bounds sanity check because the rotated material-batch AABBs reported a false 5.2416 m height; its preview artifact was skipped and its GLB was not accepted.
- Source commit `54659e2` changes the bounds audit to use actual world-transformed mesh vertices. Rebuild run `51821080425` passed: 48,698 vertices; 51,060 faces; 26 material batches; 12 materials; four wheel pivots; bounds 3.485 × 1.991 × 6.0465. The Blender preview is inspected; inspect the new Godot side-profile capture before treating the wheel-arch pass as visually complete.
- The 40d side-profile view shows the existing arch as a relatively thin segmented lip and the side profile lacks a broad over-fender shoulder; the `27904f` addition directly targets that weakness. The same view shows some ambient mint motes floating visibly clear of the body. After the over-fender build is validated, review the new side angle and decide whether to refine the rear valance/diffuser or constrain those motes and reduce excessive emissive bloom.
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
