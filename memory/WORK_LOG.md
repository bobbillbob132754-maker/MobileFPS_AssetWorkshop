# MobileFPS Work Log

Append new entries at the top. Record only confirmed changes and test results.

## 2026-12-26 — VOXEL builder join crash isolated and replaced

- Blender build run `51929849930` failed with exit code 139 after reaching `V15_STAGE=material_batches`. Its Blender 4.0.2 traceback identifies `bpy.ops.object.join()` inside `voxelize_static_body_batches()` as the crash site, before the full-body VOXEL remesh, model export or preview validation.
- The next run, `51930788587`, repeated the same segmentation fault at the same operator call, confirming that changing the remesh mode alone did not address the failure.
- Builder commit `daa4f432969ef79c60252c11ab3daf6bf4a91f6f` replaces the second whole-body object-join operation with a direct Blender Python mesh-data merge. The merge applies source world transforms, preserves material slots and per-face material indices, handles negative transform winding, and retains the separate articulated wheel assemblies. The subsequent source-surface BVH and fixed 0.07 m VOXEL remesh remain in place.
- Blender run `51931481495` reached the direct merge successfully (`42,222` merged vertices, `42,260` faces, 12 materials) and built the source BVH, then stopped with a Python API error: Blender 4.0.2 `RemeshModifier` has no `voxel_adaptivity` property. No remesh, GLB export, preview or geometry audit ran.
- Builder commit `8fd99265a4c4cd259e95bdc916104cf1402d6ed3` corrects the Blender 4.0 property name to `remesh.adaptivity`, retaining the required zero value and 0.07 m `remesh.voxel_size`. The official Blender 4.0 API lists `adaptivity` and `voxel_size` on `RemeshModifier`.
- New Blender run `51932305776` started against `8fd99265a4c4cd259e95bdc916104cf1402d6ed3`. At last check the workflow had started and its checkout/dependency/build stages were pending or running; no new model is yet confirmed.
- This remains a build-pipeline repair only. Do not update accepted V15.1 geometry metrics, GLB hashes, registry status or validation claims until a generated model and audit are inspected. Keep VEH-001 and VFX-001 `in_progress`; no changes to `main` or `asset/voxel-police-car`.

## 2026-12-26 — V15.1 Blender voxel supercar generated and audited

- V15.1 Blender build workflow `51926193062` passed generation, GLB hierarchy/geometry validation, 1920×1080 preview validation, review artifact upload and generated-file commit. Builder/palette source commit `a88ba9083bd57ed6158d4bffb487b3e95eb49e04`; generated .blend/GLB commit `22025e6c138fe2044b9dbbc04299a11aa80826ad`; Blender artifact `17904235360` (6,574,355 bytes; SHA-256 `67799f4dbfc1aab6442186dc644164faed18804561741c55cd0abe98a7bb1e5f`).
- Python audit of artifact: GLB v2, 6,126,124 bytes, 27 nodes, 22 mesh batches, 18 materials; 75,794 vertices; 80,966 faces; one unified body remesh in `BLOCKS` mode, octree depth 7, 0.07 m grid; exactly four articulated wheel pivot nodes; exactly 80 voxel particles. World bounds 3.4332 × 1.5793 × 6.3125 m.
- Direct GLB inspection confirms PBR values: `royal_blue_body` metallic 0.70, roughness 0.25, `KHR_materials_clearcoat` 0.80; `midnight_navy_trim` roughness 0.40; electric blue/cyan/magenta emissions 18/16/16; red/orange rear emission 30. GLB SHA-256 `59c0f201ffd3d708a125d37bac212075759891d7a62ec04333d7fc7c1d64897f`; .blend SHA-256 `661c42513136eb301d1db4349191c1195eea467771fc6eb6f167b4aeeaaebb35`; preview SHA-256 `9ee920438eb4c69dae77ffe73c387085beaeefa902531ca66ee7a291e0ff9d66`.
- The V15.1 preview was opened and inspected. Royal-blue body, dark navy louvres, white stepped bonnet/fender marks and red rear bar read clearly; cyan/magenta emission remains intentionally strong and some cyan pixels bloom toward white.
- Earlier V15.1 Godot run `51926218736` passed project import, showcases, drive, physics, device smoke and 13 captures; however it started before the generated V15.1 GLB commit and therefore tested the previous V15 model. Its Android arm64 artifact `17904140954` is not the matching V15.1-model APK. A registry-triggered rerun of Godot/Android against exact commit `22025e6` is pending.
- VEH-001 remains `in_progress` pending exact-GLB Godot rerun, formal user art-direction approval and real device FPS/frame-time/thermal/battery results. No changes to `main` or the police branch.

## 2026-12-26 — V14 Android arm64 diagnostic build passed

- V14 Godot workflow `51920002760` completed successfully on corrected model/registry state `194894772c38d6aea67be28ea18532c099d8b5a6`. Both jobs passed: Godot 4.8 validation and Android arm64 device-profile build.
- Android job passed Godot 4.8/Android template setup, signing configuration, profile-scene smoke test, temporary export preset creation, arm64 APK export/verification and artifact upload.
- Android artifact `17900314093` contains `emerald_circuit_android_device_profile.apk` (31,319,166 bytes), package `com.mobilefps.emeraldprofile`, SHA-256 `dfba9b19404c7d5218fbfd1b370f19b39b660cba5f01ffcecd328133bf8b68a6`. Downloaded the artifact and locally verified the outer ZIP and APK archive integrity, APK SHA-256 against the included `.sha256` file, arm64-only native libraries and presence of `lib/arm64-v8a/libgodot_android.so`. Workflow additionally passed apksigner and package-ID checks.
- This is an instrumented diagnostic package and CI/export validation, not actual Galaxy Z Fold 8 FPS/frame-time/thermal/battery data. The user still needs to install/run it and share the profile report and thermal/battery observations.
- V14 Blender, Godot and Android CI gates are now green. VEH-001 and VFX-001 remain `in_progress` pending explicit visual approval and real handset profiling; `main` and `asset/voxel-police-car` remain untouched.

## 2026-12-26 — V14 Godot 4.8 validation passed

- Registry update commit `194894772c38d6aea67be28ea18532c099d8b5a6` triggered full validation run `51920002760` against the corrected V14 GLB.
- Godot 4.8 job passed project import/GDScript parsing, startup, standalone Emerald Reactor showcase, integrated supercar reference showcase, drive-test smoke test, deterministic driving-physics regression, device-profile scene smoke test, nine vehicle/detail views plus four VFX states, reusable VFX/package audit and review-artifact upload.
- Review artifact `17900802482` (13 images; 4,442,836 bytes; SHA-256 `83882ffe3968760d911ce2b353e814e1cec5ba19d5f073ac595d4ff1792f7549`) was downloaded and inspected as a complete contact sheet. It shows front, front three-quarter, wheel detail, left-side profile, rear detail, both rear three-quarter angles, side-body detail, roof/top and charge/ignition/peak-boost/decay states.
- Initial visual review: V14 pale-titanium/carbon armour is visible across the bonnet, front, shoulders/doors, roof and rear aero while retaining the low-wide dark graphite/emerald supercar identity. Four wheels remain visible; VFX boost wake remains pixelated and integrated. User visual approval against Issue #6 remains outstanding.
- The dependent Android arm64 device-profile build is still running as of this entry. Do not claim an APK artifact, package-integrity check or handset performance result until that job completes and its output is inspected.
- VEH-001 and VFX-001 remain `in_progress`; actual Galaxy Z Fold target-device FPS/frame-time/thermal/battery profiling and explicit user sign-off remain release gates.

## 2026-12-26 — Corrected V14 Blender rebuild passed

- Corrected builder commit `05a0af1e9e0601031b45187d88b8fea48577a001` completed Blender workflow run `51919326454` successfully. Generation, GLB hierarchy/geometry validation, 1920×1080 preview validation, artifact upload and generated-file commit all passed.
- Generated editable `.blend` and runtime GLB were committed as `e0f04c57147d42d365ebbdd3ffa8dd08800810aa`. Review artifact `17900903513`.
- Re-audited the artifact ZIP with Python: GLB v2 header and declared file length are valid; 31 nodes, 26 mesh batches and exactly four named wheel pivots are present. The materials include `pale_titanium_armour` exactly once, with no `.001` suffix.
- Corrected audit: 58,406 vertices; 60,134 faces; 26 mesh batches; 12 materials; four named wheel pivots; bounds 3.446 × 1.5639 × 6.1865 m. The geometry and dimensions match the original V14 result.
- Opened and inspected the corrected 1920×1080 studio preview. The corrected model is now the Blender-verified V14 baseline.
- V14 still requires Godot 4.8 import/runtime validation, full multi-angle showcase and physics regression, user art-direction approval and actual target-device profiling. The registry update is the next trigger for Godot/Android CI.

## 2026-12-26 — V14 complete exterior generated; material naming correction underway

- V14 source commit `6feba31242fa4504b48e4b1c00064a31e225de8d` adds a coordinated armour package across the bonnet, front bumper/grille/cheeks, shoulders and doors, roof cooling louvres/spine, rear wing/endplates, rear corners and diffuser. It retains the low-wide silhouette, dark graphite/carbon structure and emerald/mint energy identity.
- Blender workflow run `51855461629` completed successfully. Generation, GLB hierarchy/geometry validation, 1920×1080 studio preview validation, review-artifact upload and generated-model commit all passed. Generated output commit: `23da39af20c45cae4d9c5f6faa1f8d681551cafe`; artifact `17876086956`.
- V14 audit: 58,406 vertices; 60,134 faces; 26 mesh batches; 12 exported materials; four named wheel pivots; bounds 3.446 × 1.5639 × 6.1865 m. The preview was opened and reviewed.
- The audit exposed a duplicate `pale_titanium_armour` declaration, which gave the exported material a `.001` suffix. Removed the duplicate in builder-only commit `05a0af1e9e0601031b45187d88b8fea48577a001`; no geometry or VFX logic was changed by this cleanup.
- Corrected Blender rebuild run `51919326454` is underway. Its generated audit/material list, preview, upload and generated-file commit must be verified before recording the naming fix as complete.
- Updated the root README and VEH-001 README to describe V14, refreshed the project-memory branch state and work queue, and marked older V7/V11 sections in the asset status as historical. V14 Godot 4.8 validation has not yet run at this work-log checkpoint. The latest completed Godot/Android validation is V13 run `51855184749`; it must not be presented as V14 validation.
- VEH-001 remains `in_progress`; user visual approval and actual target-device profiling remain outstanding. `main` and `asset/voxel-police-car` remain untouched.

## 2026-12-25 — V7 final Godot + Android CI green

- Follow-up Godot run `51847643219` completed with success on both jobs after the V7 roof-route correction `96f28eddaf12fb5b2582f67fd7c50ccdefe97ac9`.
- Godot job passed import/parse, startup, standalone and integrated VFX/showcase, drive test, all 20 deterministic physics checks, device-profile scene, all 13 review frames, VFX package audit and review-artifact upload. Review artifact `17872367789` was inspected; the roof-energy trace now follows the lowered canopy.
- Android profiler job passed Godot 4.8/Android templates, profile-scene smoke test, temporary export preset, arm64 APK export/verification and artifact upload. Artifact `17872004230` downloaded and inspected.
- APK details: `emerald_circuit_android_device_profile.apk`; 31,224,958 bytes; package `com.mobilefps.emeraldprofile`; SHA-256 `04dcd020e753bc448bb34e54952182b4305cb3fbd83359a62094dd56195eb763`. ZIP integrity passed. Native libraries present are only `lib/arm64-v8a/libc++_shared.so` and `lib/arm64-v8a/libgodot_android.so`.
- Latest profile APK is ready for the user's own phone test. No actual handset FPS, frame-time, thermal, throttling or battery results are recorded yet. The diagnostic app does not itself prove target-device performance.
- Updated `memory/ASSET_STATUS.md` and `memory/NEXT_STEPS.md` with the exact final artifact and hashes. VEH-001 and VFX-001 stay `in_progress` until target-device profiling and user art-direction approval.

## 2026-12-25 — V7 Godot validation passed; integration issues fixed; final Android rerun active

- Confirmed V7 Blender workflow `51845474179` passed generation, GLB validation, 1920×1080 preview check, artifact upload and generated-file commit `3869e21a5d1e74cb96dfd3746c873b6e0ae7bcbe`. Audit: 55,589 vertices; 58,388 faces; 26 mesh batches; 12 materials; four pivots; bounds 3.485 × 1.6186 × 6.0835 m.
- Run `51847006586` exposed two failures in the new deterministic physics regression: body roll did not reach target in either turn. Cause: interpolation started from the rest rotation every frame. Fixed roll and pitch smoothing to interpolate from the current visual pose; controller commit `5388d523f04e7da1598bdb489cb93fdf97f8869f`.
- Run `51847152476` then passed all 20 physics checks and device-profile scene smoke test, but failed in review capture because the showcase searched for `EmeraldReactorVFX` as a direct child. The vehicle intentionally reparents it beneath the imported GLB root. Updated the capture lookup to search descendants; commit `e696195a12703b51a78ab1ecfdaf9e2f09b86b63`.
- Run `51847354138` passed all Godot 4.8 steps: import/parse, startup, standalone VFX showcase, integrated vehicle showcase, drive test, 20/20 physics regression, device profile smoke test, all 13 review images, VFX package audit and artifact upload. Review artifact `17872269096` was extracted and all 13 frames inspected.
- Visual inspection found the VFX roof-spine route floating above the lowered V7 canopy because the body had been compressed but the separate VFX waypoint retained its previous height. Lowered the route in `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`; commit `96f28eddaf12fb5b2582f67fd7c50ccdefe97ac9`.
- Follow-up run `51847643219` passed every Godot step again, including the 20-check physics regression, device-profile scene smoke test, all 13 renders and the VFX package audit. Downloaded review artifact `17872367789`; front three-quarter, side, rear three-quarter and peak-boost views confirm the roof energy route now sits on the canopy rather than floating above it.
- Run `51847354138`'s Android arm64 device-profile build passed and uploaded artifact `17872851144`. APK inspected locally: ZIP integrity OK, only arm64 native libraries, Godot engine library present; size 31,224,958 bytes; SHA-256 `3ef8bd1361731a5be3e0a35939d41adb93385918b2b6526babad0f132a4675bd`; package `com.mobilefps.emeraldprofile`. This APK precedes the roof-route-only VFX adjustment; run `51847643219`'s Android profile build is the matching follow-up and was still running at the time of this entry.
- Rechecked the VEH-001 install manifest: 11 paths; nine text assets resolve in GitHub, and the binary GLB/.blend are confirmed in the generated-file commit and build artifact. Also verified root README, vehicle README, art-direction guide, pipeline guide, and memory folder documents exist. Vehicle README correctly documents dynamic GLB loading, required wheel pivots, and VFX child dependencies.
- Refreshed `memory/ASSET_STATUS.md` and `memory/NEXT_STEPS.md` with the live V7/Godot results and remaining phone/art-direction gates.
- Keep VEH-001/VFX-001 `in_progress` until the final Android rerun, real device profiling and user's visual approval. Do not touch `main` or the police-car branch.

## 2026-12-25 — Godot V7 physics regression diagnosed and corrected

- V7 Godot workflow run `51847006586` reached the deterministic physics regression. GLB loading, the four-wheel-pivot marker, project import/startup, standalone and integrated showcases, and drive-test smoke test all passed.
- Physics regression failed exactly two symmetric checks: body roll onto the outside wheels during left and right turns. Suspension compression/extension, steering direction, yaw, roll recovery, braking, reverse and top-speed checks passed.
- Root cause was in `scripts/vehicles/emerald_supercar_procedural.gd`: cornering roll/pitch interpolation used the saved rest rotation as the interpolation start on every physics frame, so it applied only one fraction of the target and did not converge. Corrected both axes to interpolate from the current visual rotation toward the target.
- Fix committed as `5388d523f04e7da1598bdb489cb93fdf97f8869f` (one controller file only). Follow-up Godot workflow run `51847152476` has started. Its final physics result, 13 captures, package audit and dependent Android profile build remain to be checked.
- Godot import also prints a non-fatal Blender-path warning while scanning the retained editable `.blend` source; it still imports the engine-ready GLB and continues through the showcase/drive checks. This warning is not the cause of the failed job.
- Keep VEH-001 `in_progress`; do not claim current V7 validation or device profiling until the follow-up completes and the phone profile is actually run.

## 2026-12-25 — V7 whole-body Blender build passed; revalidation pending

- V7 source commit `52abd5b928b26521429405ac6adcfaa9bb85c677` completed Blender workflow run `51845474179`. Generation, GLB hierarchy/geometry checks, 1920×1080 preview validation and artifact upload all passed.
- Geometry audit: 55,589 vertices; 58,388 faces; 26 material batches; 12 materials; four wheel pivots; world-space dimensions 3.485 × 1.6186 × 6.0835 m. The body was vertically compressed around the wheel-centre height; wheel meshes/pivots remained present.
- The generated editable `.blend` and runtime `.glb` were committed to the feature branch as `3869e21a5d1e74cb96dfd3746c873b6e0ae7bcbe`. Review artifact `17871229682` was downloaded and its 1920×1080 render visually inspected.
- The previous full Godot 4.8 validation `51825210614` passed on pre-V7 commit `57cee0fd64e094d308de596900d05622050f5d3d`; it must not be presented as validation of V7. Run `51833842540` passed Godot plus Android arm64 profile APK export on older commit `b5eefd8434a17b8c36b2d68d4d73653433f47d41`.
- Updated `registry/ASSET_REGISTER.csv` with the V7 metrics in commit `4272e67b98fdb4227812b1a98fe1e72b8da0cfa2`. That path is watched by `.github/workflows/validate-vfx.yml`, whose current version includes a 20-check physics regression and device-profile smoke test. At the time of this log update, no new run had yet been returned for the registry commit; verify the Actions result and record it before calling V7 Godot-validated.
- Keep VEH-001 `in_progress`. User visual approval and real Galaxy Z Fold 8 profiling remain outstanding. Do not touch `main`.

## 2026-12-25 — Android on-device profiler APK built and verified

- Added a separate device-profile scene and HUD on top of the Emerald supercar drive test. HUD records current and rolling/session FPS, p95/p99 frame-time, estimated 1% low FPS, engine/physics timing, draw calls, object/primitive counts, video memory, renderer, GPU and viewport; includes COPY REPORT and RESET controls.
- Custom feature `device_profile` starts the separate scene. Package ID `com.mobilefps.emeraldprofile` keeps this test install distinct from the game and existing apps.
- Aligned drive-test bloom with the approved showroom presentation and added a return-to-showroom guard for the custom profile main scene.
- Android export workflow corrections: use android-actions/setup-android@v4; use the official Godot 4.8 export-template download URL; enable ETC2/ASTC texture import; leave min/target SDK at Godot defaults for standard Android APK template export; isolate the aapt warning from strict package/ZIP/ABI checks.
- Final workflow run `51833842540` passed both jobs. Godot 4.8 job passed project import/parsing, startup, standalone VFX showcase, integrated car showcase, drive test, profile scene smoke test, all 13 captures, VFX/package audit and review upload. Android job passed SDK/template setup, debug keystore configuration, profile-scene smoke test, arm64 APK export, signing/package/ABI checks and upload.
- APK artifact `17867605515` downloaded for local inspection. APK size 31,077,057 bytes; archive test passed; `lib/arm64-v8a/libgodot_android.so` is present and no other ABI folders are present. Package ID `com.mobilefps.emeraldprofile`; target SDK 36; minimum SDK 24. SHA-256 `dcb828511e53072d3f50e58e99acaf7b586d636a92e67eaf8ba0f1372215dcf3`.
- This is the instrumented package only. The user has not yet installed or run it on the Galaxy Z Fold 8. No real-device FPS, thermal, throttling or battery-drain results are recorded; the HUD does not expose thermal sensors. Next step is user-run 10-minute protocol and review of copied HUD plus external thermal/battery observations.
- `main` and `asset/voxel-police-car` remain untouched.

## 2026-12-25 — Whole-vehicle exterior and illumination pass validated

- Followed the user's instruction to work on the supercar as one cohesive exterior asset instead of treating each local improvement as a separate milestone. Cockpit/interior work stayed parked.
- Unified exterior source `d7b9f3732237f49f8063ef2fd353aa2901306f4e` added sculpted front fascia planes and ribs, connected upper shoulder and lower sill surfacing, front/rear wheel-arch transition ties, and a layered rear wing. Earlier rear valance/diffuser, framed exhaust surrounds, door armour and rear-quarter intake remain part of the full design.
- Blender build `51823603798` passed geometry/bounds, GLB hierarchy and preview validation. It committed generated GLB/Blender source at `feaedfc6d17f06492e2a46d1476c6e1d1c28e042`. Audit: 52,938 vertices; 55,602 faces; 26 material batches; 12 materials; four wheel pivots; bounds 3.485 × 2.023 × 6.0479 m.
- Full-body emissive material pass `f30705a8b29ccfbbbb99324ad47557a5b5511beb` rebuilt successfully in Blender run `51824640492`; emerald, mint, wheel and white emission levels were balanced without changing geometry or the established proportions.
- Godot VFX/presentation commit `57cee0fd64e094d308de596900d05622050f5d3d` reduced idle light output and bloom, hides the perimeter motes when idle, reduces particle scale/drift, and narrows the boost plume.
- First expanded Godot capture attempt `51824145332` failed in the workflow's Python exact-frame validator due to an extra closing brace after the expected filenames; all 13 images themselves were rendered. The validator was corrected in commit `5ce5910ff2ae28c5fe7c39084a37deaed5760a82`. Corrected run `51824277273` passed, then final illumination-specific run `51825210614` passed against the updated GLB and VFX source.
- Final Godot run `51825210614` passed project import/GDScript parsing, startup, standalone VFX showcase, integrated car showcase, drive-test smoke test, all 13 captures (five overall views, roof/top, wheel/side/rear details, four boost states), VFX/package audit and review-artifact upload. Final artifact: `17864236506`; Blender artifact: `17864081974`.
- Inspected the final 13-view board. The front fascia, body sides, fender armour, roof, diffuser and wing read as one coherent Emerald/graphite vehicle. Ambient mote clutter is removed at idle and the lower bloom improves panel legibility while retaining strong emerald boost.
- `main` and `asset/voxel-police-car` remained untouched. No Snapdragon 8 Elite Gen 5 phone profiling or user art-direction sign-off has been performed; VEH-001 and VFX-001 remain `in_progress`.

## 2026-12-25 — Whole-vehicle review findings consolidated

- Reviewed the five Godot exterior angles as a single board (front, front three-quarter, left side, rear-left and rear-right three-quarter) rather than reviewing isolated feature crops.
- Strengths to preserve: low/wide wedge silhouette, stance/wheelbase, turbine wheel construction, layered hood V, and new over-fender shoulder treatment.
- Whole-car improvements to plan together: tie the broad dark front fascia more clearly into the grille/headlamp geometry; add connected sculpted panel depth through doors and rear quarters; make rear lamps, exhaust pods, corner armour and diffuser one coherent assembly; retain the fastback/roof transition; control detached ambient motes and strong continuous emissive bloom.
- Branch source `f63932851d0ffe0e9f9b1fade2803b0fdbad4917` adds a central door armour plate, recessed rear-quarter intake/louvres and connected contour bridge plates. Build run `51822379083` is queued for this newer source alongside the rear-valance run `51822258190`.
- Standing workflow now groups these observations into one integrated future exterior revision; don't keep making one small feature the completion target. Current individual builds are intermediate source checkpoints only.


## 2026-12-25 — Switch to whole-asset refinement workflow

- User requested that work focus on the complete vehicle rather than one small improvement at a time.
- Updated standing decision: evaluate the whole supercar from every angle and at realistic scale, produce one integrated art-direction/modelling brief, then group bodywork, materials, lighting and VFX changes into cohesive vehicle-wide revisions.
- The rear-valance source commit `5568664cb8848c680761f2e45f4128afe9956846` and build `51822258190` remain an interim checkpoint already underway; they are not the final definition of the next accepted asset revision.
- Next major cycle is a unified full-exterior assessment against Issue #6 and Issue #5: silhouette/proportions, front, side, rear, roof/greenhouse, wheels/arches, panel continuity, aero, materials, energy effects and presentation together.
- Keep cockpit/interior parked, retain Emerald/graphite identity, and continue full Blender/Godot/device validation gates.


## 2026-12-25 — Rear valance and diffuser refinement started

- Source commit `5568664cb8848c680761f2e45f4128afe9956846` adds an integrated rear valance bridge, graphite upper step, deep-emerald lower centre armour, machined lower edge, expanded carbon diffuser tray, trailing knife edge, diffuser endplates and machined vane caps.
- Added carbon-backed exhaust pods with open framed rails so the existing twin turbine exhaust cores remain visible; added faceted outer rear corner armour to connect the valance with the quarter panels.
- Reduced continuous tail-lamp mint emission by alternating emerald pixels with spaced mint accents.
- Blender build run `51822258190` is in progress for this source revision. No generated GLB, bounds audit or rear preview has been accepted yet.
- Last known-good model remains the over-fender GLB from build `51821080425`, Godot-validated in run `51821737817`. Exterior-only scope continues; no cockpit/interior work.


## 2026-12-25 — Over-fender and seated hood armor passed Blender and Godot validation

- Corrected source commit `54659e2bde306b9a5608163ad999dda7cf00da9a` rebuilt successfully in Blender workflow `51821080425`. The geometry, GLB hierarchy, studio preview and generated-file commit steps all passed.
- Final world-space vertex audit: 48,698 vertices; 51,060 faces; 26 material batches; 12 materials; four named wheel pivots; dimensions 3.485 × 1.991 × 6.0465 m. The earlier 5.24 m height failure was an audit bug caused by transforming the corners of a rotated local bounding box; the corrected audit evaluates actual transformed mesh vertices.
- The generated GLB and editable Blender project were committed as `645671cdb96ad0363bdde36c10f31b5eb0df6632`.
- Downloaded and inspected the Blender preview. The additional segmented over-fender armor is present around all four wheel arches; the corrected broad V hood armor sits closer to the bonnet.
- Godot 4.8 validation run `51821737817` passed on the exact over-fender GLB (run `51821414426` was the preceding side-capture validation on the earlier 40d GLB): script import/parse, project startup, standalone VFX, integrated supercar showcase, drive test, all nine captures (front, front three-quarter, left-side profile, rear-left/rear-right three-quarter, and four VFX states), and VFX/package audit.
- The integrated showcase and drive logs both confirmed `IMPORTED_EMERALD_GLB=OK; WHEEL_PIVOTS=4`. No import, pivot, runtime or capture error was reported.
- Final branch-head validation runs `51821878532` and `51822072116` passed after registry metadata updates: all nine captures, the integrated GLB marker, drive test and package audit remained green. Final review artifact from the latest run: `17862337740`.
- Downloaded and inspected the Godot review artifact from run `51821737817`. The new arch armour reads as a stronger stepped shoulder in the side profile, with the tyre/rim faces still visible and no change to the audited overall dimensions. The rear-quarter view still leaves the lower valance and diffuser as the next area to develop. Ambient mint motes remain visibly detached above the body.
- Updated the VEH-001 registry validation record in final commit `e504bb1ad37c86ef18c45d43f5897cf9de7e38ef`; the subsequent branch-head Godot run `51822072116` also completed successfully.
- Snapdragon 8 Elite Gen 5 on-device profiling has not yet been performed. Continue prioritising visual quality/detail; measure actual device performance before considering any reductions. Exterior-only modelling scope remains active; cockpit/interior work stays parked. `main` remains untouched.


Append new entries at the top. Record only confirmed changes and test results.

## 2026-12-25 — Over-fender model rebuilt, audited and committed

- Corrected source commit `54659e2bde306b9a5608163ad999dda7cf00da9a` rebuilt successfully in workflow `51821080425`. Blender generation, GLB hierarchy/geometry validation, preview validation, artifact upload and generated model commit all passed.
- Latest audit: 48,698 vertices; 51,060 faces; 26 material batches; 12 materials; four named wheel pivots; dimensions 3.485 × 1.991 × 6.0465 m.
- Preview visually inspected. The new segmented carbon/graphite/deep-emerald over-fenders are visible around all four wheel openings; the previous side-body dimensions and broad silhouette remain inside the same audited bounds.
- Generated `.blend` and `.glb` committed by Actions as `645671cdb96ad0363bdde36c10f31b5eb0df6632`.
- Updated VEH-001 registry metrics in commit `95416c0617dc2fe3825af58b9ead1c9c1f7c0001`. Registry update commit `95416c0617dc2fe3825af58b9ead1c9c1f7c0001` triggered Godot 4.8 validation run `51821737817` against the exact new GLB; all steps passed.
- Godot side-profile review framework is now in place and passed as run `51821414426` for the previous 40d GLB. Need review the over-fender side capture after its new Godot validation.


## 2026-12-25 — Side-profile review added and validated

- Added `00_reference_left_side_profile.png` to `scripts/emerald_supercar_reference_showcase.gd`, with a camera at `Vector3(-8.8, 2.65, 0.0)` for a true lateral view of side sills and wheel arches.
- Updated `.github/workflows/validate-vfx.yml` to require this fifth exterior view in addition to the existing front and three-quarter views and four boost states (nine captures total).
- First validation run `51821404297` captured all nine images but failed the exact-file assertion because its workflow copy predated the expected-list update. The corrected combined revision passed as run `51821414426`: Godot import/startup, standalone VFX, integrated showcase and drive test, all nine images, VFX audit and artifact upload succeeded.
- Downloaded and inspected the new left-side profile. It makes the current thin arch lip and fender-to-side transition easier to judge; it also highlights a few detached ambient mint motes above the body. The over-fender addition should address the arch silhouette; mote cleanup is deferred until exterior pass review.


## 2026-12-25 — Over-fender geometry audit failure traced and corrected

- Build run `51819822097` for source `27904f6d3fa3f0ab9f9ff2969bf494af328a628a` completed Blender generation and GLB export. Reported audit: 48,698 vertices; 51,060 faces; 26 material batches; 12 materials; four wheel pivots; dimensions `[3.485, 5.2416, 6.2303]`.
- The workflow failed the height sanity check (expected 1.6–2.5 m) at the old `obj.bound_box` corner transformation. GLB hierarchy, materials and wheel pivots had already passed earlier assertions. Preview validation and artifact upload were skipped; the generated model was not committed and is not accepted.
- Source commit `54659e2bde306b9a5608163ad999dda7cf00da9a` replaces object-AABB measurements with bounds calculated from actual mesh vertices transformed into world space. Rebuild run `51821080425` is underway; no result from the corrected audit is recorded yet.
- Keep the 40d model as the latest validated GLB until the corrected over-fender build passes. No change to cockpit scope or other assets.


## 2026-12-25 — Flush hood build and Godot 4.8 validation passed

- Blender build run `51819727552` completed successfully for source `40d9972e55b57ad66a0bc8fb1f2c8b4b104f7735`. The GLB hierarchy/geometry audit, studio preview validation, artifact upload and generated GLB/`.blend` commit passed.
- Audit for this build: 44,282 vertices; 46,276 faces; 26 mesh batches; 12 materials; four named wheel pivots; dimensions 3.485 × 1.991 × 6.0465. Inspected the 1920×1080 render; the hood V backing, emerald blade and mint inlay sit closer to the bonnet surface than the prior source.
- Godot 4.8 validation run `51820128773` completed successfully on the branch state with the `40d997` GLB: project import/GDScript parsing, project startup, standalone Emerald VFX showcase, integrated car showcase, drive test, four exterior reference views, four boost-state frames, and VFX package audit all passed.
- After the install-manifest correction, Godot validation run `51820567503` also completed successfully on commit `f3ddad8edfcd427899014df68f257b723cad4e33`, confirming project import/startup, both supercar scenes, the VFX showcase and review capture still pass with the updated registry and manifest.
- Inspected all four Godot CI exterior views. The car silhouette and side/rear details are coherent. The emissive V channels and tail lamps bloom strongly in the head-on view, and the VFX mote layer shows some detached bright cubes around the vehicle; these are visual-review observations for a later polish pass, not build failures. Device performance profiling has not been performed.
- New source commit `27904f6d3fa3f0ab9f9ff2969bf494af328a628a` adds layered over-fender armour around all four wheel openings. Its build run `51819822097` is in progress; generated model validation and review render are pending.
- Exterior-only scope remains active; cockpit/interior modelling remains parked. VEH-001 remains `in_progress`.


## 2026-12-25 — Hood integration refined; wheel-arch armour added

- Build run `51819159110` completed successfully for source commit `b37c7ca7260722a265d31b1257aadd18e222842d`. Blender generation, GLB hierarchy/geometry checks, preview validation, artifact upload and GLB/Blender source commit all passed.
- Downloaded and inspected that build's review image. Audit: 45,626 vertices; 47,732 faces; 26 mesh batches; 12 materials; four wheel pivots; bounds 3.485 × 1.991 × 6.0465. This output contains the layered hood V armour and headlamp brows.
- Commit `40d9972e55b57ad66a0bc8fb1f2c8b4b104f7735` seats the hood V backing, deep-emerald blade and mint inlay closer to the bonnet surface. Build run `51819727552` was in progress at last check, with Blender generation still running.
- Commit `27904f6d3fa3f0ab9f9ff2969bf494af328a628a` adds segmented over-fender carbon backing, raised graphite/deep-emerald plates, machined caps and mint fasteners around all four wheel openings. Its build is queued behind run `51819727552`.
- Exterior-only scope remains active; cockpit/interior work stays parked. No Godot 4.8 import/runtime test or target-device profiling has yet been performed for the latest source revisions. VEH-001 remains `in_progress`.

## 2026-12-25 — Earlier exterior build passed

- Exterior build workflow `51818021439` completed successfully for source commit `f4415536e03da9fc755d3a2f63b7173ca37e309c`.
- Successful steps: Blender-authored vehicle generation; GLB hierarchy/geometry validation; studio preview image validation; review artifact upload; generated GLB commit.
- Downloaded and inspected the review package. Audit: 44,906 vertices; 46,952 faces; 26 mesh batches; 12 materials; four wheel pivots; dimensions 3.6248 × 1.991 × 6.0679. The render was inspected against Issue #6. These metrics belong to the f441553 build only.
- Newer source commit `b37c7ca7260722a265d31b1257aadd18e222842d` adds segmented faceted emerald armour following the hood V plus sculpted headlamp brows. Its build `51819159110` is in progress; the refreshed output must be inspected before additional modelling.
- Exterior remains the active scope; cockpit/interior work remains parked.
- Godot 4.8 import/runtime and target-phone testing have not yet been performed for these outputs. VEH-001 remains `in_progress`.

## 2026-12-25 — Exterior bodywork refinement resumed

- User clarified that the current asset-improvement phase should focus on the exterior/bodywork; cockpit and interior additions are parked.
- Reviewed the existing 1920×1080 Blender review render and the four-view supercar reference in GitHub issue #6.
- The baseline preview shows the main exterior structure and wheel modules, while the reference emphasises strongly layered front aero, hood shoulders, mirrors, and continuous side/rocker treatment.
- Commit `f4415536e03da9fc755d3a2f63b7173ca37e309c` removes the cockpit-interior-only sub-builder and restores opaque smoked glass. It adds a deep-emerald armour material, layered hood shoulder rails and pixel inlays, front canards, a second splitter blade with vertical strakes, aero mirrors with emerald repeaters, and deeper rocker armour/pinstripes.
- Build workflow run `51818021439` was queued for this source revision. Generated GLB, editable Blender file, preview render and audit are not yet verified for the exterior-focused source. Do not mark the pass complete until that run succeeds and its outputs are inspected.
- Branch remains `vfx/emerald-energy-refinement`. `main` and `asset/voxel-police-car` remain untouched.

## 2026-12-25 — Memory folder established

- Repository: `bobbillbob132754-maker/MobileFPS_AssetWorkshop`
- Working branch: `vfx/emerald-energy-refinement`
- Base HEAD before this memory write: `0e62c9c3ad5b2630b763a516eb555add29a0f2d7`
- Branch comparison verified: VFX branch was 97 commits ahead of main and 54 commits ahead of `asset/voxel-police-car`; the latter was 43 commits ahead of main.
- Confirmed project configuration: Godot 4.8, Mobile renderer, main scene `res://scenes/asset_showroom.tscn`.
- Read the root README, project rules, art direction, asset pipeline, showroom guide, asset template, current registry, supercar README, VFX README, Blender README and project configuration.
- Created the `memory/` continuity folder because neither working branch contained an `AGENT_MEMORY.md` or existing memory/continuity folder.
- Recorded the current three registered assets, known validation gates, reference links, user priorities and documentation inconsistencies.
- No existing project files, assets, branches or history were intentionally changed as part of creating these notes.
- Validation of this memory write: GitHub returned successful commits for all six files; a subsequent read of the branch's `memory/` directory confirmed all six Markdown files are present. The last file-creation commit was `1b77f86df46e8cf79c91560f2e3ab6ebae1d40f1`. No Godot or asset-runtime validation was part of this documentation-only change.

## Earlier known milestones

- `main` last verified at `cb5c1438dc34bce0c7b1e7f9aa1cb69bec464d17`: documented the Blender studio render script and showcase framing.
- `asset/voxel-police-car` last verified at `844b84f38d41646db9b73432304fc509b7e95d44`: “Generate rebuilt voxel police interceptor”. Its registry records geometry/render audit and Godot 4.8 import, F5 startup and F6 showcase checks as passed; user approval and device profiling remain.
- `vfx/emerald-energy-refinement` latest known pre-memory commit: `0e62c9c3ad5b2630b763a516eb555add29a0f2d7`, refining the Emerald coupe roof, hood V, front grille and editable Blender source.

## 2026-12-25 — V9 complete exterior replacement toward reference parity

- User asked for larger, coordinated improvements and faster progress toward the Issue #6 reference standard. The iteration strategy has changed: whole-asset silhouette and all major exterior systems are designed together; small isolated cosmetic passes are no longer treated as milestones.
- Replaced the incremental V5–V8 builder pipeline in blender/build_emerald_supercar.py with a clean V9 main pipeline. It creates the four wheel modules, preserves their independent pivots, removes the prior static body meshes, and rebuilds the complete exterior: low-wedge hull, wheel-well cuts and continuous fender shells, sculpted bonnet V, integrated front fascia/splitter, connected shoulder/door/sill surfacing, long smoked fastback canopy, rear haunches/deck/tail lamps/diffuser/twin exhausts and low broad wing.
- V9 source commit: b957ee7f7b2ebfab60457c223feacec9dc3c4a79. First geometry generation in workflow 51851236840 succeeded; its audit recorded 36,110 vertices, 36,182 faces, 25 mesh batches, 11 materials, four named wheel pivots, dimensions 3.41 × 1.554 × 6.275 m. It failed the old 1.6 m minimum height assertion, not Blender generation or GLB export.
- Follow-up source commit 1bbc78b6218136bed2d5f89c569cfcfa643a9848 darkens the graphite/blue-tinted metal palette and corrects the rear exhaust cylinder/torus orientation. Workflow commit 6e03ebb93ed0296e6870e91b2f53d0664cefe64c adjusts the geometry validation guard to the lower V9 coupe range (1.45–2.0 m).
- Latest corrected build run 51851370325 is the authoritative build. At this log update it is still running; download and inspect its Blender review artifact after success. The generated GLB must then pass the Godot 4.8 workflow and the complete four-side review. Do not claim target-phone profiling; it remains a separate gate.
- The V9 design is a substantial source rebuild, but it is not yet visually approved or ready. VEH-001 and VFX-001 remain in_progress; main and asset/voxel-police-car remain untouched.


## 2026-12-25 — V9 rebuild completed; V10 whole-asset voxel craft pass started

- Corrected V9 build workflow 51851370325 completed successfully: Blender generation, GLB hierarchy/geometry validation, preview validation, artifact upload and generated file commit all passed. Audit: 36,110 vertices, 36,182 faces, 25 mesh batches, 11 materials, four named wheel pivots; dimensions 3.41 × 1.554 × 6.1565 m. Blender review artifact 17874337348.
- Visually inspected the V9 preview against Issue #6. It improves the lower/wider wedge, reduces the stacked-block clutter and connects the major body masses, but the bonnet, door and front fascia still read too smooth and sparse compared with the reference's dense, deliberately layered voxel construction. This is not user-approved or reference-level yet.
- Started V10 commit a3400a46e99d8209dbfeb47d2a8962aec454a3ae. This is a complete coordinated surface-craft pass, not an isolated micro-detail pass: extra hood shoulder plates and paired louvre banks, split multi-row pixel headlamps and nose/jaw armour, a stronger door shell and inner recess, repeated door fasteners/circuit pixels, integrated rear-quarter intake, tiered arch crown caps, roof/canopy pixel rails, rear haunch upper/lower faceting, tailbar pixel row, and wing root/endplate treatment. It also darkens the blue-black graphite/metal hierarchy for more contrast.
- V10 workflow run 51851925191 has started. Await its Blender geometry audit and visual review artifact before further changes. If the Blender output passes, update registry/metrics to trigger Godot 4.8 validation and inspect the complete front/side/rear capture board.
- Godot runtime validation and target-device performance for V9/V10 are not yet recorded. Keep VEH-001 and VFX-001 in_progress. main and asset/voxel-police-car remain untouched.

## 2026-12-25 — V10 complete Godot review; V11 hero-identity pass started

- V10 builder commit a3400a46e99d8209dbfeb47d2a8962aec454a3ae passed Blender workflow 51851925191. Generated .blend and GLB committed; audit: 44,946 vertices, 45,700 faces, 25 mesh batches, 11 materials, four named wheel pivots, dimensions 3.41 × 1.554 × 6.1565 m. Blender artifact 17874880866.
- Registry commit 71d3287dfae5e0639b1ac175ecfd77a6cb119f2d records V10 audit/description and triggered Godot workflow 51853024898.
- Godot run 51853024898 passed all steps: import/parse, startup, standalone VFX showcase, integrated supercar reference showcase, drive test, deterministic driving physics regression, device-profile scene smoke test, nine vehicle/detail views, four VFX states, package audit and review upload. Artifact 17874962232, 13 PNGs.
- Visually inspected Godot front, front three-quarter, side profile, rear detail/three-quarter, side-body detail, front wheel detail and top view against Issue #6. Improved lower-wide wedge, wheel detail, continuous rear lighting, and side/rear silhouette. Remaining differences from target are the thin hood chevrons, understated front lamp signature, and a broad/flat centre door panel; the reference uses thick, stepped, luminous armour rails and denser panel hierarchy. V10 is not yet reference-level/user-approved.
- V11 builder commit 7b2b1efa88516a072084e7679748652df4aa003d adds broader twin-chevron hood rails, central hood energy crest, a more substantial double-row headlamp matrix and brow return, an additional layered door shell with diagonal energy blade, stepped door ribs and integrated sill, stronger arch-crown plates and rear haunch blades, and brighter emerald/mint materials.
- V11 Blender build workflow 51853404710 is queued. Review its audit and Blender preview first; if valid, update registry metrics to trigger Godot 4.8 validation and inspect the complete 13-view board. No target Android FPS/thermal/battery test has been run for V10/V11. VEH-001 and VFX-001 remain in_progress. main and asset/voxel-police-car remain untouched.

## 2026-12-25 — V11 Blender and Godot validation passed; V12 boost-pixel effect identified

- V11 builder commit 7b2b1efa88516a072084e7679748652df4aa003d passed Blender workflow 51853404710; source/GLB generation, geometry/hierarchy validation, preview validation, artifact upload and generated-file commit succeeded. Artifact 17874493923. Audit: 53,354 vertices, 54,776 faces, 25 mesh batches, 11 materials, four named wheel pivots, bounds 3.41 × 1.554 × 6.164 m.
- V11 registry commit 007336ce6dff4504f58d0823a26d019332c1c078 triggered Godot workflow 51853987113. Godot 4.8 passed all steps: import/parse, startup, standalone VFX showcase, integrated showcase, drive test, deterministic driving physics, device-profile scene smoke test, nine body/detail views, four VFX states, VFX package audit and upload. Artifact 17875510197, 13 captures. Follow-up registry validation note commit f9fd5011394ffbd2abf26df2d08f0e67e8c9fdda records the result.
- Visually inspected V11 front three-quarter, front, side, rear, top, wheel detail and peak boost. The stronger hood V chevrons, brighter double-row headlamps, diagonal door blade and stepped sill show correctly in game. Silhouette/profile/rear remain stable. The front and side now read closer to the reference's layered pixel car, while user approval remains pending.
- Peak boost still reads too much like two continuous emerald beams rather than the reference's separated, glowing voxel exhaust fragments and long pixel wake. Next substantial V12 pass should space the segmented plume cubes more clearly, extend the wake and ember field, and strengthen the segmented ground shockwave. Preserve MultiMesh batching and keep gameplay acceleration/boost authority unchanged. This is the identified next pass; no V12 source change is recorded yet.
- VEH-001 and VFX-001 remain in_progress. Actual phone FPS/thermal/battery profiling and user art-direction approval are still required. main and asset/voxel-police-car remain untouched.

## 2026-12-25 — V12 and V13 boost-effect passes validated in Godot 4.8

- V12 source commit 82b21a7eb8750fa5cdc30156608f7bb4b48ba218 updated the segmented exhaust, ember travel/count and ground shockwave. Godot 4.8 run 51854393257 passed import/parse, startup, standalone VFX, integrated vehicle showcase, drive test, deterministic physics, device-profile smoke, 13 visual captures and VFX package audit; artifact 17874574494.
- The V12 dependent Android arm64 profile build also passed and uploaded diagnostic artifact 17875243381. This is an APK export/build check, not an actual handset FPS/thermal/battery profile.
- Inspected V12 peak boost. While the plumes were shorter and more segmented, they still read too much like narrow parallel ribbons. V13 was started to add a visibly dispersed voxel wake around the nozzles.
- V13 source commit 22007922cf2deebbbe0a95828178b609a74dd3f3 adds two dedicated MultiMesh batches (voxel wake fragments and mint hot-core pixels), broader lateral/vertical spread, longer/larger ember particles, and a larger shockwave.
- V13 Godot 4.8 run 51854704511 passed import/parse, startup, standalone and integrated showcase, drive test, deterministic driving physics, device-profile scene smoke, nine body/detail views, four VFX states, VFX package audit and upload. Artifact 17875721415, 13 images. Inspected peak boost and ignition: both nozzles now create visibly separated pixel blocks with a fuller trailing wake and a more pronounced ground energy effect. All existing vehicle and gameplay checks remained green.
- The V13 Android arm64 profile build is still in progress. Actual target-phone profiling and user visual approval are still pending. Keep VEH-001 and VFX-001 in_progress; main and asset/voxel-police-car remain untouched.

## 2026-12-25 — V13 Android arm64 diagnostic build passed

- V13 Godot 4.8 workflow 51854704511 passed all tests and review capture/audit steps. Its dependent Android arm64 diagnostic build also completed successfully.
- Android artifact 17875022409 contains emerald_circuit_android_device_profile.apk. Downloaded and inspected the package: APK size 31,093,886 bytes; SHA-256 122647a23e53f49fbbfdf2a5d164716c985fd99e9c8e47aa41407b71f4ca3337; package com.mobilefps.emeraldprofile. The ZIP/APK archive integrity test passed. Native libraries are only lib/arm64-v8a/libc++_shared.so and lib/arm64-v8a/libgodot_android.so.
- This is a build and package-integrity check only; it is not evidence of actual Galaxy Z Fold 8 FPS, frame-time, temperature, throttling or battery consumption. The user still needs to install/run the diagnostic profile and share its copied HUD report and thermal/battery observations. VEH-001 and VFX-001 remain in_progress pending user visual approval and handset profiling.


## 2026-12-26 — VOXEL build repair tracking and whole-car exterior brief

- Builder fix `daa4f432969ef79c60252c11ab3daf6bf4a91f6f` replaces Blender's second static-body `bpy.ops.object.join()` with direct Python mesh-data assembly. Failed run `51931481495` confirmed the merge built 42,222 vertices, 42,260 faces and 12 material slots and successfully created the source BVH.
- Builder fix `8fd99265a4c4cd259e95bdc916104cf1402d6ed3` sets Blender 4.0's supported `RemeshModifier.adaptivity` property to 0.0 (voxel size remains 0.07 m). The new workflow run `51932305776` was checked repeatedly: GitHub continued to report the Blender generation step as `in_progress`, with no published artifacts or accessible job logs yet. No new GLB, `.blend`, preview or audit is accepted until its completion and inspection.
- Added `memory/EXTERIOR_REDESIGN_BRIEF.md` as the coordinated Issue #6 whole-vehicle revision specification: graphite/carbon/gunmetal body hierarchy, emerald/mint integrated energy, connected front-to-rear armour, door/sill/rear-quarter construction, preserved wheel assemblies and warm ivory tiled studio presentation. Cockpit/interior remains out of scope.
- Added the build-validator requirement to replace the old royal-blue/cyan/magenta/red-orange material assertions when the Blender material palette is revised. The existing geometry, hierarchy, bounds, particle and image-dimension checks must remain.
- Updated `memory/NEXT_STEPS.md`, `memory/ASSET_STATUS.md` and this memory index/work log. Documentation commits on the active feature branch include `4c96f858290e1df37816da8f5cde8487d3a88542`, `e086e0b04477197b771de88edb4a244684af72ae`, `b0c76a8ee5d4d96dc3e0d5fc95864da704c9e349`, `d6770a1ecf55a44281e4be721f71895c8fe89558` and `8be0d9207f81af14032b13e3d9349815c47eccaf`.
- Verified `main` remains at `cb5c1438dc34bce0c7b1e7f9aa1cb69bec464d17` and `asset/voxel-police-car` remains at `844b84f38d41646db9b73432304fc509b7e95d44`. VEH-001 remains `in_progress`; historical V15.1 remains the last accepted model.


## 2026-12-26 — V15 VOXEL visual rejection; V16 graphite/emerald BLOCKS build launched

- V15 VOXEL workflow `51932305776` completed successfully for builder source `8fd99265a4c4cd259e95bdc916104cf1402d6ed3`. Manual merge, source BVH, Blender 4.0 VOXEL remesh, GLB hierarchy/geometry and preview validation passed; artifact `17906381442`. Audit: 36,570 vertices, 36,502 faces, 22 batches, 18 materials, four pivots, 80 particles; bounds 3.4139 × 1.5506 × 6.2849 m.
- Preview was downloaded and inspected. The geometry was too faceted to read as crisp stepped BLOCKS, and palette/stage still diverged from the authored direction. This is a technically successful but visually rejected experiment. No Godot validation was run against this exact GLB.
- V15.1 BLOCKS remains the last accepted visual checkpoint. Historical V15.1 run 51928631777 produced 75,794 vertices and 80,966 faces from the same 42,222-vertex/42,260-face/12-material static source, with the BLOCKS remesh completing almost immediately.
- V16 builder/workflow source commit `dddcac8c3d90c101841030ffc0f16990c90a1e04` restores BLOCKS octree depth 7 while retaining the safe manual mesh-data merge. It adds canonical graphite/carbon/gunmetal and emerald/mint materials; PBR palette assertions; connected door handle/hinges/ribs, continuous rocker rail, front/rear cooling pockets, rear-haunch plates, wing stays and lightbar bezel; restrained energy particles; and warm ivory ceramic studio staging without broad fog glow.
- Blender workflow `51934104268` is now in progress against that exact V16 commit. The registry and memory track the rejected V15 VOXEL experiment honestly. main and asset/voxel-police-car remain untouched. V16 visual review, exact-GLB Godot checks, user sign-off and target-device profiling remain pending.


## 2026-12-26 — V16 syntax correction and V15 Godot verification

- First V16 attempt workflow `51934104268` checked out source commit `dddcac8c3d90c101841030ffc0f16990c90a1e04` and failed before running Blender because a duplicated partial `def register(` line caused a Python SyntaxError at builder line 108. No geometry, GLB or preview was generated by that run.
- Corrected the duplicate declaration and verified clean function definitions in commit `9fde7f77fb0a17e49c89568ffd89a24a8b997863`. The corrected build workflow `51934221329` checked out this exact commit and reached Blender generation after setup/dependency install. It remains in progress; no artifact/audit yet.
- Godot workflow `51934182794` completed successfully for the preceding V15 VOXEL package: project import/GDScript parse, startup, standalone VFX, integrated supercar showcase, drive test, deterministic driving physics, device-profile smoke, all 13 image captures and reusable VFX audit passed. This is validation of the V15 VOXEL trial only, not V16. V15's visual review remains rejected; do not use this Godot pass as visual approval or as exact-V16 validation.


## 2026-12-26 — V17 Issue #6 voxel-grid body-shape rebuild (source committed; generated validation pending)

- Builder source commit `8243c2a5beaf00928f04d9b365cc2995dec6c281` replaces the smooth V9 central hull with a new indexed exposed-face mesh generated directly from occupied 0.07 m grid cells. The station profile narrows to a V-wedge at the nose, broadens across the front shoulders, and expands at the rear haunches. Wheel-well cells are cut around the existing four wheel centres.
- The four named wheel pivots are preserved and their centres move outward from ±1.22 m to ±1.31 m. Static body geometry is widened by 7%; cockpit/roof meshes are raised around the beltline; the rear deck uses 11 cooling louvres instead of 9; and the rear wing, endplates and support stays are thickened.
- Existing graphite/carbon/gunmetal and emerald/mint PBR definitions and ivory tiled stage are unchanged. Outer headlamp pixels now use the existing `white_headlight` material.
- The prior V16 workflow `51934221329` did complete Blender generation, but the audit failed because `white_headlight` was not actually used. It reported 77,451 vertices, 83,194 faces, 19 batches, 14 materials, four wheel pivots and 3.4793 × 1.8791 × 6.3125 m dimensions. That output was not committed or accepted.
- V17 source is committed to `vfx/emerald-energy-refinement`; Actions run `51938083142` (run 52) is currently in Blender generation after successful checkout and dependency installation. Preview/audit checks and exact-GLB Godot validation are pending. `main` and `asset/voxel-police-car` remain untouched.
- The Issue #6 image attachment URL is present in the issue body, but the raster itself could not be inspected in this session. Shape work follows `docs/ART_DIRECTION.md` and the user's explicit geometry requirements; direct 1:1 visual approval remains outstanding.


## 2026-12-26 — Issue #6 image review, V17 rejection and V18 refinement

- The user supplied the actual four-view Issue #6 image (front, front three-quarter, rear three-quarter and rear) at 1536×1024. It is now the direct visual reference; no further reliance on inferred issue text is needed.
- V17 workflow `51938083142` passed Blender generation, GLB hierarchy/geometry and 1920×1080 preview validation. Generated model commit `48979473b9e4f4747d821edb6d21a375a7ab6aea`; review artifact `17907998058`. Audit: 22,346 source grid cells, 9,154 exposed quads, 81,912 vertices, 88,626 faces, 19 batches, 15 materials, four wheel pivots, 3.7697 × 1.8537 × 6.3834 m.
- Visual inspection against the newly supplied image rejects V17: body reads too flat and elongated, roof is an oversized slab that hides the glasshouse, front end is too square, wheel arches need stronger shoulder flares, and roof/rear deck louvres overlap into a cluttered top surface. Keep V15.1 as last accepted visual checkpoint.
- V18 source commit `94f4dfc640638d4c8ec03576a116f800546bc809` makes a coordinated correction: +0.145 m arch flare profile (up from +0.075 m), deletes old solid roof shell/inset and overlapping roof/deck louvre sets, adds compact smoked roof glass with edge rails/cross-braces, and adds one nine-row stepped louvre bank beginning behind the cockpit.
- Keep the graphite/carbon/gunmetal + emerald/mint Emerald Circuit colours, ivory tiled stage, and exactly four wheel pivots. V18 source commit `94f4dfc640638d4c8ec03576a116f800546bc809` is being built in Actions run `51939694862` (run 53); checkout passed and dependency installation was in progress. Preview/audit, Godot checks and visual acceptance are pending. Do not accept without inspecting the next generated preview against the four-view reference.


## 2026-12-26 — V19 removes duplicate canopy layers and consolidates fastback louvers

- V17's actual review render was extracted from artifact `17907998058` and compared with the user's four-view Issue #6 reference. V17 is rejected visually despite passing its Blender/GLB/preview checks: its roof is obscured by stacked legacy crowns/louvres/deck shells; the overall upper body appears cluttered and flat.
- V18's run `51939694862` remains reported in progress at the Blender generation step, with no artifacts and live job logs unavailable. Its code cleanup only removed a small subset of older roof layers.
- V19 source commit `7cf99793b8c4698fcdeccf11f501711090c1283d` expands the cleanup to explicitly remove V8/V9/V10/V14 canopy crowns, spines, rails, roof louvres and overlapping rear-deck shells/cooling rows. It retains the V9 smoked windshield/side/rear glazing and uses the compact V18 roof-glass panel; a single 11-row stepped fastback louvre bank begins behind the cockpit and runs toward the wing.
- V19 retains the 0.07 m voxel hull, stronger arch flare, Emerald Circuit graphite/carbon/gunmetal + emerald/mint identity, ivory tiled preview stage, and exactly four wheel pivots. Actions run `51940097108` (run 54) is running; checkout passed and Blender/rendering dependency installation is in progress. Preview/audit, Godot validation and visual acceptance remain pending.


## 2026-12-26 — Issue #6 blue reference becomes VEH-001 end goal

- Compared the blue four-view reference attached to the session with the image embedded in GitHub Issue #6. They show the same four-panel composition; raster sizes differ (1536×1024 attachment, 1248×832 Issue #6). The top-right front-three-quarter view is the tie-breaker where the views disagree.
- The blue Issue #6 design supersedes all earlier graphite/carbon/gunmetal + emerald/mint VEH-001 palette notes. The goal includes royal/electric blue bodywork, black trim, grey-white stepped V stripes, cyan headlights, red square nose light, magenta/pink wheel rings and side strips, red/pink rear bar, orange exhaust cubes with purple/blue centre trail, pink/blue floating cubes, blue hexagonal roof holograms, red/pink roof lights and mirror lighting, on a grey tiled studio.
- Stage 1 V2 is plain neutral-grey geometry from a new Blender Python source builder and separate output files: one grid cube size, mirrored construction, square faces, exposed-face culling and static meshes batched by material. No old vehicle body reuse, remesh, voxel filter, paint or effects. Keep the four named pivots and current controller/boost logic; do not switch live scenes before approval.
- Stage 1 requires fixed front/side/rear/top/front-three-quarter views, side-by-side reference comparisons and outline overlays. Side/top must be labelled as inferred because Issue #6 contains no true side/top views. Wait for the user's explicit approval before Stage 2.
- After approval add the target palette/effects and Godot runtime animation; ask whether to retain the unpictured rear reactor.
- Created recovery branch backup/pre-issue6-rebuild-2026-12-26 at d1ea064ce6e9439eec9261fedb0eb3ba0f0f0800. The available GitHub connector does not expose Git tag creation, so this is a recoverable branch pointer, not a tag.
- V19 Blender workflow run 51940097108 subsequently completed successfully, committing the V1 generated files in 31b35d390655638c94c06b262c1674b29534f85f. Its build still represents the older graphite/emerald vehicle and is not the Issue #6 blue V2.