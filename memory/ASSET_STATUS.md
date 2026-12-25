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
- **Latest completed model audit:** the unified whole-exterior source pass (`d7b9f3732237f49f8063ef2fd353aa2901306f4e`) plus the full-body emissive balance (`f30705a8b29ccfbbbb99324ad47557a5b5511beb`) passed Blender build run `51824640492`. The generated GLB and editable Blender source were committed as `feaedfc6d17f06492e2a46d1476c6e1d1c28e042`. Audit: **52,938 vertices, 55,602 faces, 26 material batches, 12 materials, four named wheel pivots**, bounds **3.485 × 2.023 × 6.0479 m**. GLB hierarchy/geometry, world-space bounds and 1920×1080 studio preview validation all passed. The height is 0.032 m above the former 1.991 m baseline because of the taller layered rear wing; width and length remain effectively unchanged.
- **Integrated exterior pass:** front fascia now has layered carbon/graphite/emerald planes and shoulder/jaw ribs; continuous upper side shoulder and lower sill connectors tie the front shoulder into the door and rear haunch; arch transition ties meet the over-fender armour; rear wing has a carbon core, graphite crown, titanium leading edge and carbon trailing edge. The rear valance, framed twin exhaust pods, diffuser, door armour and recessed rear-quarter intake are retained. The low/wide wedge silhouette, wheelbase, turbine wheels and hood V remain the design anchors.
- **Lighting/VFX polish:** source commit `57cee0fd64e094d308de596900d05622050f5d3d` reduces the static emerald/mint/white material emission, lowers showcase bloom, suppresses ambient perimeter motes at idle, reduces active particle scale/drift and narrows the boost plume. Idle views now keep particles off the silhouette while retaining the emerald energy circuits and stronger boost response.
- **Godot 4.8 validation:** run `51825210614` passed against exact branch head `57cee0fd64e094d308de596900d05622050f5d3d`: project/GDScript import, startup, standalone VFX showcase, integrated vehicle showcase, drive-test smoke test, all **13 image captures** (five overall angles, top/roof, wheel/side/rear details and four boost states), reusable VFX/package audit and artifact upload. Both vehicle scenes confirmed the imported Blender GLB and four named wheel pivots. Review artifact: `17864236506`; Blender review artifact: `17864081974`.
- **Whole-asset visual review:** final 13-view board confirms the side armour, wheel arches, roof, rear valance/diffuser and aero read as one coordinated exterior. The idle mote clutter is removed from the silhouette, body panels are more legible under the moderated emission, and boost remains visibly emerald. Preserve this design language; do not start another isolated tweak cycle.
- **Remaining gates:** user art-direction approval and real-device profiling on the Snapdragon 8 Elite Gen 5. CI is not a substitute for target-phone performance/thermal testing. Keep VEH-001 `in_progress` until those gates are completed; do not mark it ready solely from CI success.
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
- **Remaining gates:** visual/art-direction approval and real-device profiling on the target phone. Latest Godot 4.8 workflow `51825210614` passed the VFX showcase, integrated car, drive test, 13 captures and VFX/package audit; keep VFX-001 `in_progress` until user visual approval and device profiling.

## Integration notes

- VEH-001's root scene instances `assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn`; that scene references `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`. Both files are now in the VEH-001 install manifest.
- The vehicle controller loads the GLB dynamically from `IMPORTED_MODEL_PATH`. The current scene sets `prefer_imported_model = true`; if the GLB is missing or cannot be imported, the controller logs an error and returns without constructing the legacy procedural visual. Keep the GLB in the install manifest and do not describe that legacy code as an automatic fallback.
- Root README, asset README and showroom documentation now describe the Blender builder, editable `.blend`, runtime `.glb` and VFX dependencies. The obsolete model-overlay ZIP instructions were removed.
