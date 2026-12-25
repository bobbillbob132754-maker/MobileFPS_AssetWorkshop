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

The V10 exterior is a coordinated low-wedge coupe with a one-piece tapered hull, true wheel-well cut-outs, sculpted continuous fender shells, layered carbon/graphite bonnet shoulders, paired cooling banks, double-row pixel headlights, connected side shoulder/door/sill system, smoked fastback canopy, rear haunch/deck, segmented tailbar, twin turbine exhausts, deep diffuser and broad supported wing. V11 adds broad twin-chevron hood armour, a central energy crest, a stronger headlamp matrix, extra diagonal door armour and a more substantial side circuit/sill system. Emerald/mint lighting is brighter while the body remains dark blue-black graphite. Four turbine-style wheel assemblies retain independent named pivots.

Static exterior meshes are batched by material for a compact exported hierarchy while wheel pivots remain separate. The Emerald / mint energy palette is integrated into the body panels rather than applied as one continuous neon outline.

## Runtime and controls

The controller requires exactly four imported nodes whose names end in `WheelPivot`; these are used for wheel spin and front steering. `drive_enabled = true` enables arcade driving. Keyboard: WASD / arrows to drive and steer, Space to brake, Shift to boost. The drive test scene provides on-screen touch controls.

The root scene instances the Emerald Reactor VFX child. It reads the vehicle's boost state and owns visual effects only; gameplay acceleration remains controlled by the vehicle. Set the child scene's `effects_quality` to adjust effect density.

The scene enables `prefer_imported_model`. If the GLB is missing or fails to import, the current controller reports an error and does not automatically build the legacy procedural fallback. Keep the GLB and the VFX scene/script in the install manifest.

## Integration manifest

VEH-001's registry `install_files` list includes the vehicle root scene, GLB, Blender source, controller, showcase and drive-test scenes/scripts, plus the VFX child scene and its script. Include all these paths when installing the asset into another Godot project; do not extract a separate model-overlay ZIP.

The asset remains `in_progress` until Godot 4.8 import, visual review, drive-test interaction and target Android performance checks have been completed.
