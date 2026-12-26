# Emerald Circuit Supercar

A reusable, reference-led high-detail voxel / pixel-block supercar for Godot 4.8 Mobile.

## Asset files

- Root scene: `emerald_circuit_supercar.tscn` — `CharacterBody3D`.
- Engine-ready model: `emerald_circuit_supercar_model.glb` — glTF 2.0 binary loaded at runtime by the vehicle controller.
- Editable Blender project: `emerald_circuit_supercar.blend`.
- Authoritative model builder: `blender/build_emerald_supercar.py` at the repository root.
- Generated review outputs: `previews/emerald_circuit_supercar.png` and `previews/emerald_circuit_supercar_audit.json`.
- Runtime controller: `scripts/vehicles/emerald_supercar_procedural.gd`.
- Integrated effects child: `assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn` and `assets/vfx/emerald_reactor/emerald_reactor_vfx.gd`.
- Reference showcase: `scenes/emerald_supercar_reference_showcase.tscn` — front three-quarter camera, warm cream tiled plinth and soft warm/cool studio lighting.
- Drive test: `scenes/emerald_supercar_drive_test.tscn` — touch/keyboard controls and chase camera.

## Authoring and build

The Blender Python builder is the source of truth for the exterior model. From the repository root, run:

```bash
blender --background --python blender/build_emerald_supercar.py
```

The builder regenerates the GLB, the editable `.blend`, the studio preview and the geometry audit. The GitHub Actions workflow `.github/workflows/build-emerald-supercar.yml` runs this pipeline and checks the GLB header, hierarchy, wheel pivots, material count, geometry bounds and preview dimensions before committing generated model files to the active feature branch.

The GLB is loaded dynamically through `GLTFDocument.append_from_file(IMPORTED_MODEL_PATH, gltf_state)`; it is not a static `PackedScene` external resource in the root `.tscn`. Keep the GLB at `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar_model.glb`.

## Exterior construction

The current V14 exterior is a low, wide wedge-shaped voxel coupe built around a tapered hull, true wheel-well cut-outs and four independently articulated turbine-style wheel pivots. It retains the smoked fastback canopy, stepped fender shells, twin-chevron bonnet identity, double-row pixel headlamps, connected door/sill armour, rear haunches, segmented tailbar, twin exhausts, deep diffuser and supported rear wing. V14 adds a coordinated higher-contrast armour package across the whole exterior: carbon-backed pale-titanium bonnet chevrons and step locks; a layered bumper, recessed grille, louvres and front corner cheeks; connected upper shoulder and door armour with an emerald/mint side blade; stepped roof cooling louvres and centre spine; and a double-plane rear wing with layered endplates, rear-corner caps and diffuser edge armour. The underlying graphite/carbon structure and emerald/mint energy identity remain the visual anchors.

Static exterior meshes are batched by material for a compact exported hierarchy while wheel pivots remain separate. The Emerald / mint energy palette is integrated into the body panels rather than applied as one continuous neon outline.

## V14 build checkpoint

- V14 complete exterior source: builder commit `6feba31242fa4504b48e4b1c00064a31e225de8d`.
- Blender workflow run `51855461629` passed the original V14 generation, GLB hierarchy/geometry validation, 1920×1080 preview validation and artifact upload; generated model commit `23da39af20c45cae4d9c5f6faa1f8d681551cafe`.
- Duplicate pale-titanium material registration was removed in builder commit `05a0af1e9e0601031b45187d88b8fea48577a001`. Corrected rebuild run `51919326454` passed generation, GLB hierarchy/geometry checks, preview validation, artifact upload and generated-file commit `e0f04c57147d42d365ebbdd3ffa8dd08800810aa`; review artifact `17900903513`.
- Confirmed corrected audit: 58,406 vertices, 60,134 faces, 26 mesh batches, 12 materials, four named wheel pivots and bounds 3.446 × 1.5639 × 6.1865 m. The exported GLB is glTF 2.0 with 31 nodes and 26 mesh batches. The material list contains exactly `pale_titanium_armour`, without the accidental `.001` suffix.
- V14 Godot 4.8 workflow run `51920002760` passed project import/GDScript parsing, startup, standalone and integrated showcases, drive-test smoke, deterministic driving-physics regression, device-profile scene smoke, 13 exterior/effect captures and reusable VFX/package audit. Review artifact `17900802482` contains the nine vehicle/detail views and four VFX states. The dependent Android arm64 diagnostic build also passed in run `51920002760`; artifact `17900314093`. APK package `com.mobilefps.emeraldprofile`, 31,319,166 bytes, SHA-256 `dfba9b19404c7d5218fbfd1b370f19b39b660cba5f01ffcecd328133bf8b68a6`. APK archive integrity, checksum, apksigner, arm64-only ABI, package ID and `libgodot_android.so` checks passed. This is a diagnostic package, not actual device performance measurement. Keep the asset `in_progress` until user visual approval and target-device profiling are complete.

## Runtime and controls

The controller requires exactly four imported nodes whose names end in `WheelPivot`; these are used for wheel spin and front steering. `drive_enabled = true` enables arcade driving. Keyboard: WASD / arrows to drive and steer, Space to brake, Shift to boost. The drive test scene provides on-screen touch controls.

The root scene instances the Emerald Reactor VFX child. It reads the vehicle's boost state and owns visual effects only; gameplay acceleration remains controlled by the vehicle. Set the child scene's `effects_quality` to adjust effect density.

The scene enables `prefer_imported_model`. If the GLB is missing or fails to import, the current controller reports an error and does not automatically build the legacy procedural fallback. Keep the GLB and the VFX scene/script in the install manifest.

## Integration manifest

VEH-001's registry `install_files` list includes the vehicle root scene, GLB, Blender source, controller, showcase and drive-test scenes/scripts, plus the VFX child scene and its script. Include all these paths when installing the asset into another Godot project; do not extract a separate model-overlay ZIP.

The asset remains `in_progress` until Godot 4.8 import, visual review, drive-test interaction and target Android performance checks have been completed.
