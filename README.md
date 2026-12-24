# MobileFPS Asset Workshop

A standalone **Godot 4.8 project** for creating, testing, and packaging reusable assets for MobileFPS. This repository is independent of Gameproject and StarterCity; neither is modified here.

## Open
1. Install Godot 4.8 stable.
2. Clone/download this repository.
3. Import this folder's `project.godot` in Godot Project Manager.
4. Press F5 to run the configured preview scene.

The project uses the Mobile renderer and a 1280×720 landscape preview stage with warm studio lighting and a tiled display platform. The current preview now shows the **Emerald Circuit Supercar**, the first vehicle asset.

## First vehicle asset

- Reusable scene: `assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar.tscn`
- Body and wheel meshes: separate material-grouped GLB files in the same folder.
- Drivable test: `scenes/emerald_supercar_drive_test.tscn` (WASD / arrow keys, Space brake; touch controls on touchscreen devices).
- Design / validation notes: `docs/EMERALD_CIRCUIT_SUPERCAR.md` and `docs/VALIDATION_REPORT.md`.

Read [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md) before producing additional assets. It defines the high-detail voxel / pixel-block 3D look: layered mechanical geometry, dark graphite materials, and vivid emissive energy details. Follow `docs/ASSET_PIPELINE.md`; the vehicle is registered as in progress until Godot 4.8 and target-device tests have been completed.

## Categories
Weapons, characters, vehicles, props, environments, and VFX live under `assets/`. Blender source and exports are kept under `blender/`. Create and validate one distinct asset at a time, prioritising high visual quality, clean reusable scenes, intentional geometry/materials, mobile-conscious performance, and verified dependencies.
