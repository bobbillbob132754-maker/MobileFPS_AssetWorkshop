# Current Work Queue

This is a prioritised queue, not a claim that work has already been performed. Re-check the live branch and registry before starting each item.

## 1. Emerald Circuit Supercar — whole-asset pass validated

- **Working method:** retain the user's requested whole-vehicle workflow. Any future modelling revision must come from a consolidated exterior review; do not resume one-small-feature-per-build iteration.
- **Scope:** complete exterior only. Cockpit/interior remains parked.
- **Visual bar and references:** Issue #6 four-view supercar reference for silhouette/construction density and Issue #5 workshop gallery for finish; preserve Emerald/graphite identity.
- **Accepted generated model:** builder commits `d7b9f3732237f49f8063ef2fd353aa2901306f4e` and `f30705a8b29ccfbbbb99324ad47557a5b5511beb`; Blender run `51824640492` passed and committed the GLB/Blender source as `feaedfc6d17f06492e2a46d1476c6e1d1c28e042`. Audit: 52,938 vertices, 55,602 faces, 26 material batches, 12 materials, four wheel pivots; bounds 3.485 × 2.023 × 6.0479 m.
- **Integrated design work:** layered front fascia and jaw/shoulder ribs; continuous shoulder/sill panels; over-fender connection ties; sculpted door and quarter armour/intake; framed exhaust pods and rear diffuser; multi-layer rear wing. Existing wheel design, wheelbase, hood V and low-wide silhouette retained.
- **Lighting pass:** commit `57cee0fd64e094d308de596900d05622050f5d3d` reduces static emissive strengths and showcase bloom, hides idle ambient motes, and makes boost particles/plumes smaller and more controlled.
- **Godot 4.8 result:** run `51825210614` passed on exact source head `57cee0fd64e094d308de596900d05622050f5d3d`: project import/parsing, startup, standalone VFX showcase, integrated supercar showcase, drive test, 13 exterior/detail/boost captures, VFX/package audit and artifact upload. Blender review artifact `17864081974`; final Godot review artifact `17864236506`.
- **Review outcome:** all main exterior sections read as one coherent vehicle in the 13-view board. Idle energy no longer adds detached mote clutter; body-panel detail is easier to read; emerald boost remains distinctive. Keep this as the latest validated whole-asset pass.
- **Device-profile app built:** workflow run `51833842540` passed both Godot 4.8 and Android arm64 jobs. APK artifact `17867605515`, package ID `com.mobilefps.emeraldprofile`, SHA-256 `dcb828511e53072d3f50e58e99acaf7b586d636a92e67eaf8ba0f1372215dcf3`. The separate APK does not replace the game or another installed app.
- **Phone test:** install and open the profile APK on the Snapdragon 8 Elite Gen 5 Fold. Keep refresh-rate and brightness settings fixed and battery saver off. Run 1 minute idle warm-up, 5 minutes driving/steering/braking/acceleration, 2 minutes repeated boost while moving, then 2 minutes idle cool-down. Tap `COPY REPORT` and paste the report into chat.
- **Captured metrics:** FPS, rolling/session averages, estimated 1% low FPS, p95/p99 frame time, engine/physics timing, draw calls, objects, primitives, video-memory use, GPU/renderer and viewport. The HUD does not read phone or battery temperature; report any Samsung thermal warning and battery/temperature observations separately.
- No on-device performance, thermal-throttling or battery-drain result is claimed until this test is run and its report reviewed.

- Keep `VEH-001` and `VFX-001` as `in_progress` until device checks and user visual approval are recorded.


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
