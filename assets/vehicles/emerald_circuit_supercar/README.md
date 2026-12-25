# Emerald Circuit Supercar

A reusable, reference-led voxel supercar for Godot 4.8 Mobile.

## Asset files

- Root scene: `emerald_circuit_supercar.tscn` — `CharacterBody3D`.
- Model: `emerald_circuit_supercar_model.glb` — glTF 2.0 binary statically referenced by the vehicle root scene.
- Runtime builder/controller/VFX: `scripts/vehicles/emerald_supercar_procedural.gd`.
- Model source: `generate_emerald_circuit_supercar.py` is supplied in the separate model-overlay ZIP (Python mesh generator; requires `numpy` and `trimesh`). The generated GLB can be opened and edited in Blender.
- Blender presentation: `render_emerald_circuit_supercar_reference.py` is supplied in the overlay. Run it with Blender 4.x to create an editable studio scene and 16:9 Cycles render.
- Reference showcase: `scenes/emerald_supercar_reference_showcase.tscn` — front three-quarter camera, warm cream tiled plinth and soft warm/cool studio lighting.
- Drive test: `scenes/emerald_supercar_drive_test.tscn` — touch/keyboard controls and chase camera.

## Visual construction

The imported model uses a low, tapered stepped hull, layered carbon and graphite armour, a sloping smoked canopy, raised roof and hood plates, gold mechanical gears and dial motifs, mint pixel-circuit paths, detailed turbine-style wheels with emissive concentric rings, rear power cassette, spoiler, diffuser and twin thrust outlets. Meshes are grouped by material to avoid an unnecessarily high draw-call count while retaining distinct wheel pivots.

The Godot controller preserves four named wheel pivots for wheel spin and front steering. It adds the animated rear power cassette, segmented orbital rings, rising energy helixes, circuit pulses, ambient energy sparks, charge-up lighting, boost exhaust cubes and ground shockwave. The reference showcase uses a tighter isometric three-quarter crop and warm ceramic plinth; use its `OPEN DRIVE TEST` button for gameplay controls.

## Controls

Set `drive_enabled = true` to enable arcade driving. Keyboard: WASD / arrows to drive and steer, Space to brake, Shift to boost. The drive test scene provides on-screen touch controls.

## Integration

Instance the root scene directly. Extract the companion model-overlay ZIP into the project root first; it supplies the `.glb` and the Python generator. Keep the `.glb` in the same asset folder as the root scene; the root scene references it as a `PackedScene` resource so Godot can track it as an export dependency. A `GLTFDocument.append_from_file()` fallback remains in the controller for standalone instancing. If the compressed model is missing or cannot be imported, the script falls back to the earlier procedural body and emits a warning.

The asset remains `in_progress` until import, visual review and performance checks have been completed in Godot 4.8 on the target Android device.
