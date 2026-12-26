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
- Reference showcase: `scenes/emerald_supercar_reference_showcase.tscn` — front three-quarter camera, reflective dark-navy plinth, cool blue/cyan/magenta lighting and restrained glow.
- Drive test: `scenes/emerald_supercar_drive_test.tscn` — touch/keyboard controls and chase camera.

## Authoring and build

The Blender Python builder is the source of truth for the exterior model. From the repository root, run:

```bash
blender --background --python blender/build_emerald_supercar.py
```

The builder regenerates the GLB, the editable `.blend`, the studio preview and the geometry audit. The GitHub Actions workflow `.github/workflows/build-emerald-supercar.yml` runs this pipeline and checks the GLB header, hierarchy, wheel pivots, material count, geometry bounds and preview dimensions before committing generated model files to the active feature branch.

The GLB is loaded dynamically through `GLTFDocument.append_from_file(IMPORTED_MODEL_PATH, gltf_state)`; it is not a static `PackedScene` external resource in the root `.tscn`. Keep the GLB at `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar_model.glb`.

## Exterior construction

The current V15.1 exterior is a low, wide royal-blue voxel supercar built around the established tapered coupe hull, true wheel-well cut-outs and four independently articulated turbine-style wheel pivots. The whole static exterior is joined and remeshed once in Blender `BLOCKS` mode at octree depth 7; the 0.07 m lattice yields crisp voxel faces, with discrete 0.98-scale cube accents. The exterior retains the fastback canopy, connected door/sill armour, layered wheel arches, supported rear wing, diffuser and twin exhausts. Its signature is now a glossy royal-blue body (Metallic 0.70 / Roughness 0.25 / Clearcoat 0.80), dark navy trim and louvres, white stair-step bonnet/fender armour, angled cyan/blue LED pixels, magenta/purple stepped side and wheel-ring lights, one red/orange rear light bar, and 80 small emissive cube particles around the rear exhausts, roof and sides.

The static body remesh preserves material regions from the original surfaces. Four wheel assemblies remain separate from the remesh so their pivots and runtime articulation are retained. The mesh is batched by material for export; the Blender render uses a dark navy world at strength 0.20, a reflective floor and a `FOG_GLOW` compositor node.

## V15.1 build checkpoint

- V15 unified body-voxel source commit: `dbecd5c9952c87e8a2ed185146bbde342b9f34d6`; V15.1 visual-balance source commit: `a88ba9083bd57ed6158d4bffb487b3e95eb49e04`. The Godot showcase lighting retune is in commit `dee406064bd449ff4439c40f29f3ce43491528fe`.
- Blender workflow run `51926193062` passed full generation, GLB hierarchy/geometry validation, 1920×1080 preview validation, artifact upload and generated-file commit. Generated model commit: `22025e6c138fe2044b9dbbc04299a11aa80826ad`. Review artifact `17904235360` (6,574,355 bytes; SHA-256 `67799f4dbfc1aab6442186dc644164faed18804561741c55cd0abe98a7bb1e5f`).
- V15.1 audit: 75,794 vertices, 80,966 faces, 22 mesh batches, 18 materials, 27 GLB nodes, four exact wheel pivot nodes, 80 emissive voxel particles, dimensions 3.4332 × 1.5793 × 6.3125 m. One joined static exterior body is remeshed in `BLOCKS` mode at depth 7 and 0.07 m grid spacing.
- Exported GLB: 6,126,124 bytes; SHA-256 `59c0f201ffd3d708a125d37bac212075759891d7a62ec04333d7fc7c1d64897f`. Editable Blender source: 7,365,212 bytes; SHA-256 `661c42513136eb301d1db4349191c1195eea467771fc6eb6f167b4aeeaaebb35`. Preview PNG: 1920×1080, SHA-256 `9ee920438eb4c69dae77ffe73c387085beaeefa902531ca66ee7a291e0ff9d66`.
- The exported GLB PBR values were inspected directly: `royal_blue_body` base color (0.012, 0.035, 0.42), Metallic 0.70, Roughness 0.25 and `KHR_materials_clearcoat` 0.80; `midnight_navy_trim` Roughness 0.40. Emission strengths are 18 (blue), 16 (cyan), 16 (magenta/purple) and 30 (red/orange rear). Wheel centres/spoke inlays use non-emissive blue metal; the segmented magenta rim ring remains emissive.
- The Blender preview was downloaded and visually inspected. It shows the royal-blue voxel body, white step markings, navy louvres, red rear bar, magenta wheel rings and cyan/magenta particles. The neon remains deliberately strong; some cyan highlights bloom toward white.
- Godot workflow `51926218736` passed project import/parse, startup, both showcases, drive test, deterministic physics regression, device-profile smoke, all 13 review captures, VFX audit and artifact upload. However it was triggered before the generated GLB commit and therefore validated the previous V15 model, not the exact V15.1 GLB. Its Android arm64 profiling APK artifact `17904140954` is likewise a pre-V15.1-model build. The registry update is the trigger for a fresh Godot/Android run against commit `22025e6`; that exact-model result remains pending.
- Keep VEH-001 `in_progress` until exact-GLB Godot revalidation, explicit user visual approval and actual target-device FPS/frame-time/thermal/battery profiling are complete.


## Runtime and controls

The controller requires exactly four imported nodes whose names end in `WheelPivot`; these are used for wheel spin and front steering. `drive_enabled = true` enables arcade driving. Keyboard: WASD / arrows to drive and steer, Space to brake, Shift to boost. The drive test scene provides on-screen touch controls.

The root scene instances the Emerald Reactor VFX child. It reads the vehicle's boost state and owns visual effects only; gameplay acceleration remains controlled by the vehicle. Set the child scene's `effects_quality` to adjust effect density.

The scene enables `prefer_imported_model`. If the GLB is missing or fails to import, the current controller reports an error and does not automatically build the legacy procedural fallback. Keep the GLB and the VFX scene/script in the install manifest.

## Integration manifest

VEH-001's registry `install_files` list includes the vehicle root scene, GLB, Blender source, controller, showcase and drive-test scenes/scripts, plus the VFX child scene and its script. Include all these paths when installing the asset into another Godot project; do not extract a separate model-overlay ZIP.

The asset remains `in_progress` until Godot 4.8 import, visual review, drive-test interaction and target Android performance checks have been completed.
