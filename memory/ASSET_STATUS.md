# Asset Inventory and Current Status

_Last checked against `registry/ASSET_REGISTER.csv` on 2026-12-25._

The CSV registry is the live showroom catalogue. This document provides the fuller continuity summary; update both when an asset changes.

## VEH-001 — Emerald Circuit Supercar

- **Status:** `in_progress`
- **Root scene:** `res://assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.tscn`
- **Model:** `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar_model.glb`
- **Editable Blender source:** `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.blend`
- **Source builder:** `blender/build_emerald_supercar.py`
- **Runtime controller/VFX:** `scripts/vehicles/emerald_supercar_procedural.gd`
- **Reference showcase:** `scenes/emerald_supercar_reference_showcase.tscn`
- **Drive test:** `scenes/emerald_supercar_drive_test.tscn`
- **Design:** low, wide wedge-shaped coupe; graphite/carbon stepped armour; smoked fastback canopy; gold mechanical accents; emerald/mint circuitry; turbine-style wheels with luminous rings; rear wing, diffuser and twin exhausts.
- **Latest generated model (V7):** source commit `52abd5b928b26521429405ac6adcfaa9bb85c677` passed Blender build `51845474179`; generated `.blend` and GLB were committed as `3869e21a5d1e74cb96dfd3746c873b6e0ae7bcbe`. Audit: **55,589 vertices, 58,388 faces, 26 material batches, 12 materials, four named wheel pivots**, bounds **3.485 × 1.6186 × 6.0835 m**. GLB hierarchy/geometry and 1920×1080 preview checks passed; review artifact `17871229682`. V7 compresses the static body vertically around the wheel-centre height while preserving wheel meshes and pivots.
- **Integrated exterior pass:** layered carbon/graphite/emerald fascia and shoulder/jaw ribs; continuous upper shoulder and lower sill connectors; arch transition ties; multi-layer rear wing; retained rear valance, twin exhaust pods, diffuser, door armour and rear-quarter intake. Low-wide wedge, wheelbase, turbine wheels and hood V remain the design anchors.
- **Lighting/VFX polish:** commit `57cee0fd64e094d308de596900d05622050f5d3d` reduces static emission and bloom, hides perimeter motes at idle, reduces active particle scale/drift and narrows boost plumes.
- **Godot validation status:** V7's first current-version validation exposed two real defects, both corrected on this branch. Run `51847006586` passed GLB import, startup, standalone/integrated showcases and drive smoke test, but caught a non-converging cornering lean; controller fix `5388d523f04e7da1598bdb489cb93fdf97f8869f` made roll/pitch interpolate from the current visual pose. Run `51847152476` then passed physics (20/20) and device-profile smoke test but exposed the showcase's direct-child lookup for the integrated VFX. Fix `e696195a12703b51a78ab1ecfdaf9e2f09b86b63` now finds the VFX under the imported model root. Run `51847354138` passed all Godot checks, including 20/20 physics, device-profile smoke, all 13 captures and the VFX package audit; its Android arm64 profiler job also passed. A 13-view review then exposed the roof-spine VFX route floating above the V7 canopy; it was lowered in `96f28eddaf12fb5b2582f67fd7c50ccdefe97ac9`. Run `51847643219` passed all Godot checks again with the corrected route; its Android arm64 profiler job is still running. Keep the V7 model in `in_progress` pending phone measurements and user art-direction approval.
- **Android device-profile build:** run `51833842540` passed both Godot and Android jobs. The signed arm64 APK is artifact `17867605515`, package `com.mobilefps.emeraldprofile`, SHA-256 `dcb828511e53072d3f50e58e99acaf7b586d636a92e67eaf8ba0f1372215dcf3`. It provides frame-time/FPS and rendering metrics with a 10-minute staged run.
- **Whole-asset visual review:** V7's 13-view Godot board artifact `17872367789` was downloaded and inspected across front, side, rear, top, wheel/body details and four boost states. The body renders and integrated VFX animate. The first board showed the roof energy route floating above the shortened canopy; the route was realigned in VFX commit `96f28eddaf12fb5b2582f67fd7c50ccdefe97ac9`, and the follow-up 13-view artifact `17872367789` from run `51847643219` confirms it now sits on the roof. The vehicle remains deliberately high-detail and angular; user art-direction approval remains outstanding.
- **Remaining gates:** install and run the profile APK on the Snapdragon 8 Elite Gen 5, review the copied HUD report and separately record thermal/battery observations, and obtain user art-direction approval. CI is not a substitute for target-phone measurement. Keep VEH-001 `in_progress`.
- **Runtime effects:** animated rear power cassette, segmented orbital rings, rising energy helixes, circuit pulses, ambient energy sparks/motes, charge-up lighting, boost exhaust cubes/ribbons and ground shockwave. The README records an Ultra default VFX tier and a `drive_enabled` switch for the drive test.
- **Latest source refinement:** commit `f4415536e03da9fc755d3a2f63b7173ca37e309c` keeps work exterior-focused. It removes the temporary cockpit-interior pass and restores opaque smoked glazing, then adds a deep-emerald armour material, layered hood shoulder rails, front canards, a second splitter blade with strakes, aero mirror housings/repeaters, and deeper rocker armour with interrupted emerald inlays.
- **Confirmed exterior build:** workflow run `51818021439` completed successfully for source commit `f4415536e03da9fc755d3a2f63b7173ca37e309c`. Blender generation, GLB hierarchy/geometry checks, 1920×1080 preview validation, artifact upload and generated GLB/`.blend` commit all passed.
- **Audited output for that pass:** 44,906 vertices; 46,952 faces; 26 mesh batches; 12 materials; four named wheel pivots; bounds 3.6248 × 1.991 × 6.0679. Artifact preview was visually inspected. It shows the layered front splitter, hood/sill accents and mirrors, but still needs comparison across all four sides.
- **Latest completed source build:** run `51819159110` passed for `b37c7ca7260722a265d31b1257aadd18e222842d`. The preview was inspected: the hood V armour and headlamp brows are visible. Audit: 45,626 vertices; 47,732 faces; 26 mesh batches; 12 materials; four wheel pivots; bounds 3.485 × 1.991 × 6.0465.
- **Godot 4.8 CI validation:** workflow run `51820128773` passed on commit `07caed7647de89f97d97fc92c77c9ad30001a8c2`, which contained the `40d997` GLB. Godot 4.8 project import/GDScript parse, startup, standalone VFX showcase, integrated vehicle showcase, drive test, four body-view captures plus four boost-state captures, and VFX package audit all passed. The four body-view renders were inspected.
- **Godot 4.8 validation of the over-fender GLB:** run `51821737817` passed on commit `95416c0617dc2fe3825af58b9ead1c9c1f7c0001` after the over-fender GLB was committed. Godot 4.8 installation, project/GDScript import, project startup, standalone VFX showcase, integrated supercar showcase, drive test, all nine image captures (five exterior views and four boost states), and VFX package audit passed. Both the integrated showcase and drive test confirmed `IMPORTED_EMERALD_GLB=OK; WHEEL_PIVOTS=4`.
- **Side-profile review:** added a true left-side camera to the Godot reference capture. Run `51821414426` passed the new five-angle capture set on the earlier 40d model; the image confirmed the original wheel arches were thin. The updated over-fender GLB was then reviewed in run `51821737817`: the new armour strengthens both wheel shoulders, leaves tyre/rim visibility intact and preserves the broad body silhouette. Some ambient mint motes remain visibly detached above the body; consider that a separate polish item after exterior work.
- **Over-fender build attempt:** source `27904f6d3fa3f0ab9f9ff2969bf494af328a628a` adds a second segmented armour tier around all four wheel arches: carbon backing, raised graphite/deep-emerald plates, machined caps and emerald fasteners. Run `51819822097` completed Blender generation and GLB export (48,698 vertices, 51,060 faces, 26 batches, 12 materials and four wheel pivots) but failed the geometry sanity check because the old object-AABB audit reported dimensions `[3.485, 5.2416, 6.2303]`. The workflow skipped preview validation, artifact upload and generated-file commit, so that output is not accepted as the current model.
- **Audit correction:** source commit `54659e2bde306b9a5608163ad999dda7cf00da9a` changes the bounds calculation to use actual world-transformed mesh vertices instead of rotated object bounding-box corners. Rebuild run `51821080425` passed and committed the validated export. A registry commit `95416c0617dc2fe3825af58b9ead1c9c1f7c0001` now records these metrics and triggers a fresh Godot 4.8 validation of the exact over-fender GLB; that Godot result is pending.
- **Package/integration audit:** corrected the old overlay-ZIP instructions and the incorrect static-GLB/PackedScene description. The controller loads the GLB dynamically via `GLTFDocument.append_from_file()`. VEH-001's install manifest includes both required Emerald Reactor dependency files, `emerald_reactor_vfx.tscn` and `emerald_reactor_vfx.gd`. All 11 manifest paths were checked; CSV rows have 10 fields. The corrected over-fender GLB passed Blender and Godot 4.8 validation plus five-angle visual review.
- **Current completed exterior source set:** rear valance/diffuser and exhaust frames (`5568664`), door/rear-quarter armour and intake (`f63932851d0ffe0e9f9b1fade2803b0fdbad4917`), integrated fascia/side/wing pass (`d7b9f3732237f49f8063ef2fd353aa2901306f4e`), body material emission balance (`f30705a8b29ccfbbbb99324ad47557a5b5511beb`), and final VFX/showcase tuning (`57cee0fd64e094d308de596900d05622050f5d3d`) are all committed on `vfx/emerald-energy-refinement`. Blender run `51824640492` and Godot run `51825210614` passed. Current review artifacts are `17864081974` (Blender) and `17864236506` (13-view Godot board).
- **Remaining gates:** user art-direction approval and real-device profiling on the Snapdragon 8 Elite Gen 5. CI is not a substitute for target-phone performance/thermal testing. Keep VEH-001 `in_progress` until those gates are completed; do not mark it ready solely from CI success.

## VEH-002 — Voxel Police Interceptor

- **Status:** `in_progress`
- **Root scene:** `res://godot/assets/vehicles/voxel_police_car/voxel_police_car.tscn`
- **Model:** `godot/assets/voxel_police_car.glb`
- **Editable builder:** `blender/build_voxel_police_car.py`
- **Stage setup:** `godot/scripts/stage_setup.gd`
- **Test/main scene:** `godot/scenes/main.tscn`
- **Design:** reference-led police muscle interceptor with tapered graphite hull, layered ivory/white armour, smoked sloped glazing, four detailed turbine wheel assemblies, mint circuitry and segmented red/blue lightbar.
- **Recorded checks in registry:** render and geometry audit passed; Godot 4.8 import, F5 startup and F6 showcase passed.
- **Remaining gates:** user art-direction approval and target-device profiling. Do not change status to `ready` until those gates and any remaining package audits are complete.

## VFX-001 — Emerald Reactor & Boost FX

- **Status:** `in_progress`
- **Reusable scene:** `assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn`
- **Script:** `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`
- **Standalone showcase:** `scenes/emerald_reactor_vfx_showcase.tscn`
- **Integration:** child of the Emerald Circuit Supercar scene.
- **Design:** always-on emerald pixel energy traces over hood, roof, doors, sills and rear feeds; compact chassis-mounted reactor with segmented containment rings and twin nozzle halos; boost adds tapered exhaust plumes, pixel embers and ground shockwave. Avoid a dominant floating reactor sphere.
- **Implementation notes:** MultiMesh batches are used for static ring segments and moving pixel groups; FX meshes do not cast shadows; quality tiers scale mote/ember counts; dedicated FX materials isolate animated emission.
- **Validation:** Godot 4.8 plus Android arm64 device-profile pipeline run `51833842540` passed both jobs. APK artifact `17867605515` uses the separate package `com.mobilefps.emeraldprofile`. Actual Fold device profiling, thermal/battery observations and user visual sign-off are still pending; keep VFX-001 `in_progress`.

## Integration notes

- VEH-001's root scene instances `assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn`; that scene references `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`. Both files are now in the VEH-001 install manifest.
- The vehicle controller loads the GLB dynamically from `IMPORTED_MODEL_PATH`. The current scene sets `prefer_imported_model = true`; if the GLB is missing or cannot be imported, the controller logs an error and returns without constructing the legacy procedural visual. Keep the GLB in the install manifest and do not describe that legacy code as an automatic fallback.
- Root README, asset README and showroom documentation now describe the Blender builder, editable `.blend`, runtime `.glb` and VFX dependencies. The obsolete model-overlay ZIP instructions were removed.
