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
- **Model metrics recorded in registry:** 42,470 vertices, 44,320 faces, 25 material batches, 11 materials and four named wheel pivots.
- **Runtime effects:** animated rear power cassette, segmented orbital rings, rising energy helixes, circuit pulses, ambient energy sparks/motes, charge-up lighting, boost exhaust cubes/ribbons and ground shockwave. The README records an Ultra default VFX tier and a `drive_enabled` switch for the drive test.
- **Latest source refinement:** commit `f4415536e03da9fc755d3a2f63b7173ca37e309c` keeps work exterior-focused. It removes the temporary cockpit-interior pass and restores opaque smoked glazing, then adds a deep-emerald armour material, layered hood shoulder rails, front canards, a second splitter blade with strakes, aero mirror housings/repeaters, and deeper rocker armour with interrupted emerald inlays.
- **Confirmed exterior build:** workflow run `51818021439` completed successfully for source commit `f4415536e03da9fc755d3a2f63b7173ca37e309c`. Blender generation, GLB hierarchy/geometry checks, 1920×1080 preview validation, artifact upload and generated GLB/`.blend` commit all passed.
- **Audited output for that pass:** 44,906 vertices; 46,952 faces; 26 mesh batches; 12 materials; four named wheel pivots; bounds 3.6248 × 1.991 × 6.0679. Artifact preview was visually inspected. It shows the layered front splitter, hood/sill accents and mirrors, but still needs comparison across all four sides.
- **Newer source revision:** commit `b37c7ca7260722a265d31b1257aadd18e222842d` adds segmented faceted carbon/emerald/mint armour following the hood V and sculpted emerald/machined headlamp brows. Its build workflow run `51819159110` is currently in progress; do not treat the previous pass output as containing these newest additions.
- **Validation still required:** confirm run `51819159110` completes and inspect its refreshed preview/audit; then perform Godot 4.8 import/runtime checks, four-direction visual review, drive-test interaction and real-device profiling. Registry status remains `in_progress`.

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
- **Remaining gates:** VFX workflow/CI validation, visual approval and real-device profiling.

## Important documentation discrepancies to resolve

The current branch contains some documentation that does not fully agree with the current registry/source direction. Do not propagate the stale statements as implementation facts:

1. `assets/vehicles/emerald_circuit_supercar/README.md` still describes a separate model-overlay ZIP and the older `generate_emerald_circuit_supercar.py` source workflow. The latest registry instead lists `blender/build_emerald_supercar.py`, the in-repository `.blend` source and the imported GLB. The latest commit also explicitly adds saving the `.blend` file.
2. `docs/ASSET_SHOWROOM.md` describes VEH-001 as generated from native Godot mesh primitives without external GLB files, while the current asset README and registry describe an imported GLB with a Blender source. Verify the actual scene/script references and update documentation to match the intended current implementation.
3. The root README still tells users to extract the older overlay ZIP before testing the car. Revisit this after confirming the final package dependencies.

These are documentation consistency issues to reconcile against the actual branch files, not permission to make assumptions or replace the model workflow.
